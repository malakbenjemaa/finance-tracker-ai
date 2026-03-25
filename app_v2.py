"""
Financial Budget Tracker — Application principale.
"""

from __future__ import annotations

import re
import csv
from datetime import datetime
from pathlib import Path
import tempfile

import pandas as pd
import streamlit as st

from src.data_loader import load_and_prepare_data, get_data_summary
from src.ml_models import (
    train_all_models,
    IntentClassifier,
    INTENT_LABELS,
    log_inference,
    load_inference_log,
    save_correction,
    build_augmented_corpus,
    RETRAIN_THRESHOLD,
)
from src.visualizations import (
    plot_balance_evolution_with_prediction,
    plot_sunburst_category_hierarchy,
    plot_expenses_by_category_bar,
    plot_income_vs_expenses_timeline,
    plot_anomalies_scatter,
    plot_spending_by_weekday,
    plot_rf_learning_curve,
    plot_classifier_learning_curve,
    plot_confidence_distribution,
    plot_per_intent_accuracy,
)
from src.ui_components import (
    inject_custom_css,
    render_kpi_card,
    render_footer,
    format_currency,
)


# ─── Utilitaires texte ────────────────────────────────────────────────────────

def _normalize(text: str) -> str:
    table = str.maketrans(
        "àáâäãåçèéêëìíîïñòóôöõùúûüýÿ",
        "aaaaaaceeeeiiiinooooouuuuyy",
    )
    return (text or "").lower().translate(table).strip()


def _extract_entities(message: str, categories: list[str]) -> dict:
    n = _normalize(message)
    entities: dict = {
        "category": None, "month_ref": None,
        "amount_target": None, "year": None, "month_num": None,
    }

    if "mois dernier" in n or "le mois dernier" in n:
        entities["month_ref"] = "previous"
    elif "ce mois" in n or "mois courant" in n or "actuel" in n:
        entities["month_ref"] = "current"

    month_map = {
        "janvier": 1, "jan": 1, "january": 1,
        "fevrier": 2, "fev": 2, "february": 2, "feb": 2,
        "mars": 3, "march": 3,
        "avril": 4, "avr": 4, "april": 4, "apr": 4,
        "mai": 5, "may": 5,
        "juin": 6, "june": 6,
        "juillet": 7, "juil": 7, "july": 7,
        "aout": 8, "august": 8, "aug": 8,
        "septembre": 9, "sep": 9, "sept": 9, "september": 9,
        "octobre": 10, "oct": 10, "october": 10,
        "novembre": 11, "nov": 11, "november": 11,
        "decembre": 12, "dec": 12, "december": 12,
    }
    for label, num in month_map.items():
        if label in n:
            entities["month_ref"] = "explicit"
            entities["month_num"] = num
            break

    if m := re.search(r"\b(20\d{2})\b", n):
        entities["year"] = int(m.group(1))
    if m := re.search(r"\b(\d{2,6}(?:[.,]\d{1,2})?)\s*(?:dt|dinar)?\b", n):
        entities["amount_target"] = float(m.group(1).replace(",", "."))

    norm_cats = {_normalize(c): c for c in categories}
    for ncat, original in norm_cats.items():
        if ncat and ncat in n:
            entities["category"] = original
            break

    return entities


def _resolve_month(entities, selected, available, memory_month):
    if not available:
        return None
    match entities.get("month_ref"):
        case "current":
            return selected
        case "previous":
            if selected in available:
                idx = available.index(selected)
                return available[idx + 1] if idx + 1 < len(available) else None
        case "explicit":
            num = entities.get("month_num")
            year = entities.get("year")
            for p in available:
                if p.month == num and (year is None or p.year == year):
                    return p
    return memory_month if memory_month else selected


def _month_context(full_df, anomalies_df, month_period):
    mdf = full_df[full_df["Year_Month"] == month_period].copy()
    summ = get_data_summary(mdf)
    anom_count = int(
        anomalies_df[
            (anomalies_df["Year_Month"] == month_period) &
            (anomalies_df["is_anomaly"] == True)
        ].shape[0]
    )
    exp = mdf[mdf["Amount"] < 0]
    top_exp = exp.groupby("Category")["Amount"].sum().abs().sort_values(ascending=False)
    saving_rate = (
        (summ["solde"] / summ["total_revenus"] * 100)
        if summ["total_revenus"] > 0 else 0.0
    )
    return {
        "month_df": mdf,
        "summary": summ,
        "anomalies_count": anom_count,
        "saving_rate": saving_rate,
        "top_category": top_exp.index[0] if len(top_exp) > 0 else None,
        "top_category_value": float(top_exp.iloc[0]) if len(top_exp) > 0 else 0.0,
    }


# ─── Génération de réponse (match/case Python 3.10+) ─────────────────────────

def _generate_reply(
    user_message: str,
    full_df: pd.DataFrame,
    anomalies_df: pd.DataFrame,
    predictions_df: pd.DataFrame,
    available_months: list,
    selected_month,
    memory: dict,
    classifier: IntentClassifier,
) -> tuple[str, str, object, dict]:

    message = (user_message or "").strip()
    if not message:
        return "Aucun message reçu.", "unknown", selected_month, memory

    categories = sorted(full_df["Category"].dropna().unique().tolist())
    intent, confidence = classifier.predict(message)
    entities = _extract_entities(message, categories)
    entities["raw_message"] = message

    target = _resolve_month(entities, selected_month, available_months, memory.get("last_month"))
    if target is None:
        return (
            "Mois introuvable. Essayez : 'dépenses janvier 2026' ou 'ce mois'.",
            intent, selected_month, memory,
        )

    ctx = _month_context(full_df, anomalies_df, target)
    prev_ctx = None
    if target in available_months:
        idx = available_months.index(target)
        if idx + 1 < len(available_months):
            prev_ctx = _month_context(full_df, anomalies_df, available_months[idx + 1])

    label = target.strftime("%B %Y")
    summ = ctx["summary"]
    saving_rate = ctx["saving_rate"]
    anom_count = ctx["anomalies_count"]

    match intent:
        case "greeting":
            reply = (
                "Bonjour. Questions disponibles : solde, dépenses, revenus, "
                "épargne, comparaison, moyenne par jour, jour le plus coûteux, "
                "dépenses récurrentes, budget, anomalies, prévision, plan 30 jours."
            )

        case "balance":
            reply = f"Solde ({label}) : {format_currency(summ['solde'])}."
            if prev_ctx:
                delta = summ["solde"] - prev_ctx["summary"]["solde"]
                reply += f"\nVariation vs mois précédent : {format_currency(delta)}."
            if summ["solde"] < 0:
                reply += "\nSolde négatif — envisagez un plafond hebdomadaire sur les dépenses variables."

        case "income":
            reply = (
                f"Revenus ({label}) : {format_currency(summ['total_revenus'])} "
                f"({summ['nombre_revenus']} transaction(s)).\n"
                "Conseil : automatisez un virement d'épargne immédiatement après chaque encaissement."
            )

        case "expense":
            cat = entities.get("category")
            if cat:
                cat_exp = ctx["month_df"][ctx["month_df"]["Category"] == cat]
                cat_amt = abs(cat_exp[cat_exp["Amount"] < 0]["Amount"].sum())
                share = (cat_amt / summ["total_depenses"] * 100) if summ["total_depenses"] > 0 else 0.0
                reply = (
                    f"Dépenses '{cat}' ({label}) : {format_currency(cat_amt)} ({share:.1f}%).\n"
                    "Définissez un sous-budget mensuel pour cette catégorie avec alerte à 75 %."
                )
            else:
                reply = (
                    f"Dépenses totales ({label}) : {format_currency(summ['total_depenses'])} "
                    f"({summ['nombre_depenses']} transaction(s)).\n"
                    f"Catégorie principale : {ctx['top_category']} "
                    f"({format_currency(ctx['top_category_value'])})."
                )

        case "comparison":
            if prev_ctx is None:
                reply = f"Mois précédent indisponible pour {label}."
            else:
                n = _normalize(message)
                if any(k in n for k in ["revenu", "income", "salaire"]):
                    cur, prev_v, metric = summ["total_revenus"], prev_ctx["summary"]["total_revenus"], "revenus"
                elif any(k in n for k in ["solde", "balance"]):
                    cur, prev_v, metric = summ["solde"], prev_ctx["summary"]["solde"], "solde"
                else:
                    cur, prev_v, metric = summ["total_depenses"], prev_ctx["summary"]["total_depenses"], "dépenses"
                delta = cur - prev_v
                pct = (delta / prev_v * 100) if prev_v else 0.0
                reply = (
                    f"{metric.capitalize()} ({label}) : {format_currency(cur)} "
                    f"vs {format_currency(prev_v)} le mois précédent.\n"
                    f"Variation : {format_currency(delta)} ({pct:+.1f} %)."
                )

        case "daily_average":
            days = ctx["month_df"]["Date"].dt.day.nunique() if not ctx["month_df"].empty else 0
            avg = (summ["total_depenses"] / days) if days > 0 else 0.0
            reply = (
                f"Dépense moyenne par jour actif ({label}) : {format_currency(avg)} "
                f"sur {days} jour(s).\n"
                "Définissez un plafond quotidien à ne pas dépasser."
            )

        case "weekday_pattern":
            exp = ctx["month_df"][ctx["month_df"]["Amount"] < 0]
            if exp.empty:
                reply = f"Aucune dépense analysée par jour ({label})."
            else:
                by_day = exp.groupby("Weekday")["Amount"].sum().abs().sort_values(ascending=False)
                worst, worst_amt = by_day.index[0], float(by_day.iloc[0])
                reply = (
                    f"Jour le plus coûteux ({label}) : {worst} ({format_currency(worst_amt)}).\n"
                    "Prévoyez un budget spécifique pour ce jour."
                )

        case "recurring":
            exp = ctx["month_df"][ctx["month_df"]["Amount"] < 0].copy()
            if exp.empty:
                reply = f"Aucune dépense récurrente détectée ({label})."
            else:
                rec = (
                    exp.groupby("Description")
                    .agg(count=("Description", "count"), total=("Amount", lambda s: abs(s.sum())))
                    .reset_index()
                )
                rec = rec[rec["count"] >= 2].sort_values(["count", "total"], ascending=[False, False])
                if rec.empty:
                    reply = f"Aucune dépense récurrente détectée ({label})."
                else:
                    top = rec.iloc[0]
                    reply = (
                        f"Dépense récurrente principale ({label}) : '{top['Description']}' "
                        f"({int(top['count'])} fois, {format_currency(top['total'])}).\n"
                        "Vérifiez si cette charge est optimisable ou résiliable."
                    )

        case "budget_check":
            if amt := entities.get("amount_target"):
                memory["goal_amount"] = amt
            goal = memory.get("goal_amount")
            if goal is None:
                reply = "Aucun budget cible en mémoire. Écrivez par exemple 'budget 1200' pour définir votre plafond."
            else:
                used = summ["total_depenses"]
                remaining = goal - used
                if remaining >= 0:
                    reply = (
                        f"Budget ({label}) : {goal:.0f} Dt — dépenses {format_currency(used)} — respecté.\n"
                        f"Reste disponible : {format_currency(remaining)}."
                    )
                else:
                    reply = (
                        f"Budget ({label}) : {goal:.0f} Dt — dépenses {format_currency(used)} — dépassé.\n"
                        f"Dépassement : {format_currency(abs(remaining))}. Réduisez la catégorie dominante."
                    )

        case "savings":
            reply = (
                f"Taux d'épargne ({label}) : {saving_rate:.1f} %.\n"
                "Objectif : +5 points sur 30 jours via virement automatique en début de mois."
            )

        case "anomalies":
            reply = f"Anomalies détectées ({label}) : {anom_count}."
            if anom_count > 0:
                reply += "\nVérifiez en priorité les 3 transactions les plus élevées dans l'onglet Anomalies."
            else:
                reply += "\nAucun signal critique ce mois."

        case "category":
            if ctx["top_category"] is None:
                reply = f"Aucune dépense détectée ({label})."
            else:
                reply = (
                    f"Catégorie dominante ({label}) : {ctx['top_category']} "
                    f"({format_currency(ctx['top_category_value'])}).\n"
                    "Objectif : -10 % sur cette catégorie pour un impact maximal."
                )

        case "forecast":
            if predictions_df is not None and not predictions_df.empty:
                pred = predictions_df.iloc[0]["Predicted_Expense"]
                reply = (
                    f"Prévision dépenses mois prochain : {format_currency(pred)}.\n"
                    "Réservez 10 % de marge de sécurité dans votre budget suivant."
                )
            else:
                reply = "Prévision indisponible — relancez l'entraînement ML."

        case "plan_30_days":
            if amt := entities.get("amount_target"):
                memory["goal_amount"] = amt
            goal_amt = memory.get("goal_amount")
            goal_txt = f"{goal_amt:.0f} Dt" if goal_amt else "un objectif de réduction"
            reply = (
                f"Plan 30 jours :\n"
                f"— Semaine 1 : audit des dépenses, cible {goal_txt}.\n"
                "— Semaine 2 : réduction de 10 % sur la catégorie dominante.\n"
                "— Semaine 3 : alerte budget à 75 % et revue des anomalies.\n"
                "— Semaine 4 : bilan et ajustement de la cible."
            )

        case "advice":
            tips: list[str] = []
            if summ["solde"] < 0:
                tips.append("Solde négatif : priorisez les dépenses fixes et réduisez les variables.")
            if saving_rate < 10:
                tips.append("Épargne faible : mettez en place un virement automatique en début de mois.")
            if anom_count > 0:
                tips.append("Anomalies présentes : validez les opérations inhabituelles chaque semaine.")
            if ctx["top_category"]:
                tips.append(f"Réduisez de 10 % la catégorie {ctx['top_category']} pour l'impact maximal.")
            if not tips:
                tips.append("Situation saine : maintenez le cap et augmentez l'épargne de 2 points.")
            reply = "Recommandations :\n— " + "\n— ".join(tips[:4])

        case _:
            reply = (
                "Question non reconnue. "
                "Essayez : solde, revenus, dépenses, épargne, comparaison, "
                "moyenne/jour, jour le plus coûteux, récurrentes, budget, "
                "anomalies, catégories, prévision, plan 30 jours."
            )

    memory["last_intent"] = intent
    memory["last_month"] = target
    if entities.get("category"):
        memory["last_category"] = entities["category"]

    return reply, intent, target, memory


# ─── Configuration Streamlit ──────────────────────────────────────────────────

st.set_page_config(
    page_title="Financial Budget Tracker",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "correction_count" not in st.session_state:
    st.session_state.correction_count = len(
        [c for c in (load_inference_log().get("feedback", pd.Series(dtype=str)).tolist()
                     if not load_inference_log().empty else [])
         if c == "corrected"]
    )
if "model_version" not in st.session_state:
    st.session_state.model_version = "1.0"

inject_custom_css(dark_mode=st.session_state.dark_mode)


# ─── Sidebar ─────────────────────────────────────────────────────────────────

with st.sidebar:
    for logo, exists_check in [
        ("dark.png", st.session_state.dark_mode),
        ("light.png", not st.session_state.dark_mode),
    ]:
        if Path(logo).exists() and (
            (logo == "dark.png" and st.session_state.dark_mode) or
            (logo == "light.png" and not st.session_state.dark_mode)
        ):
            st.image(logo, width=500)
            break
    else:
        st.markdown("## Financial Budget Tracker")

    st.markdown("---")
    st.markdown("**Dashboard**")
    st.markdown("**Transactions**")
    st.markdown("---")

    st.subheader("Configuration")
    uploaded_file = st.file_uploader("Fichier CSV", type=["csv"], help="Séparateur ';'")
    default_filepath = "Dataset.csv"

    if uploaded_file:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="wb") as tmp:
            tmp.write(uploaded_file.getvalue())
            filepath = tmp.name
        st.success(f"{len(uploaded_file.getvalue()):,} octets chargés.")
    else:
        filepath = default_filepath if Path(default_filepath).exists() else None

# ─── Chargement des données ───────────────────────────────────────────────────

if filepath is None:
    st.warning("Chargez un fichier CSV pour commencer.")
    st.stop()

try:
    with st.spinner("Chargement des données..."):
        df = load_and_prepare_data(filepath)
    if df.empty:
        st.error("Le fichier ne contient pas de données valides.")
        st.stop()

    with st.sidebar:
        st.success(f"{len(df)} transactions")
        st.caption(
            f"{df['Date'].min().strftime('%d/%m/%Y')} — "
            f"{df['Date'].max().strftime('%d/%m/%Y')}"
        )
        st.markdown("---")
        st.subheader("Navigation mensuelle")
        df["Year_Month"] = df["Date"].dt.to_period("M")
        available_months = sorted(df["Year_Month"].unique(), reverse=True)
        month_options = [m.strftime("%B %Y") for m in available_months]
        selected_month_str = st.selectbox("Mois", month_options, index=0)
        selected_month = available_months[month_options.index(selected_month_str)]
        filtered_df = df[df["Year_Month"] == selected_month].copy()

        st.markdown("---")
        st.subheader("Filtres")
        all_cats = sorted(df["Category"].unique().tolist())
        sel_cats = st.multiselect("Catégories", options=all_cats, default=all_cats)
        if sel_cats:
            filtered_df = filtered_df[filtered_df["Category"].isin(sel_cats)]
        st.caption(f"{len(filtered_df)} transactions affichées")

except Exception as e:
    st.error(f"Erreur : {e}")
    st.stop()

# ─── Entraînement ML ──────────────────────────────────────────────────────────

with st.spinner("Entraînement des modèles..."):
    predictor, detector, intent_classifier, ml_metrics = train_all_models(df)
    predictions = predictor.predict_future(months_ahead=6)
    df_with_anomalies = detector.detect_anomalies(df)
    filtered_anomalies = detector.detect_anomalies(filtered_df)

st.session_state.model_version = ml_metrics["classifier"].get("version", "1.0")

# ─── Panneau métriques ML ────────────────────────────────────────────────────

with st.expander("Métriques de validation — modèles ML", expanded=False):
    mc1, mc2, mc3 = st.columns(3)

    pred_m = ml_metrics.get("predictor", {})
    det_m = ml_metrics.get("detector", {})
    cls_m = ml_metrics.get("classifier", {})

    with mc1:
        st.markdown("**RandomForest — Prédiction**")
        if "error" in pred_m:
            st.warning(pred_m["error"])
        elif pred_m.get("mae_dt") is None:
            st.warning(pred_m.get("warning", "Validation impossible"))
        else:
            st.metric("MAE (Dt)", f"{pred_m['mae_dt']:.2f} ± {pred_m['mae_std_dt']:.2f}")
            st.metric("RMSE (Dt)", f"{pred_m['rmse_dt']:.2f} ± {pred_m['rmse_std_dt']:.2f}")
            st.caption(
                f"TimeSeriesSplit — {pred_m['n_splits_cv']} folds — "
                f"{pred_m['n_samples']} transactions\n"
                "Features : sin/cos mois + sin/cos weekday"
            )

    with mc2:
        st.markdown("**IsolationForest — Anomalies**")
        if "error" in det_m:
            st.warning(det_m["error"])
        else:
            st.metric("Contamination (IQR auto)", f"{det_m['contamination_auto']:.1%}")
            st.metric("Pseudo-précision vs IQR", f"{det_m['pseudo_precision_vs_iqr']:.1%}")
            st.caption(
                f"{det_m['n_anomalies']} anomalies / {det_m['n_samples']} transactions "
                f"— seuil IQR : {det_m['iqr_upper_bound_dt']:.0f} Dt"
            )

    with mc3:
        st.markdown("**Classificateur — TF-IDF + Cosinus**")
        if "error" in cls_m:
            st.warning(cls_m["error"])
        else:
            st.metric("Précision LOOCV", f"{cls_m['loocv_accuracy']:.1%}")
            st.caption(
                f"{cls_m['n_examples']} exemples — {cls_m['n_intents']} intents\n"
                "Leave-One-Out sans data leakage"
            )
            pia = cls_m.get("per_intent_accuracy", {})
            if pia:
                best = max(pia, key=pia.get)
                worst = min(pia, key=pia.get)
                st.caption(
                    f"Meilleur : {best} ({pia[best]:.0%}) — "
                    f"Plus faible : {worst} ({pia[worst]:.0%})"
                )

# ─── Statistiques mensuelles ──────────────────────────────────────────────────

summary = get_data_summary(filtered_df)

# ─── En-tête ─────────────────────────────────────────────────────────────────

col_title, col_date, col_toggle = st.columns([3, 2, 1])
with col_title:
    st.title("Personal Finance Tracker")
    if selected_month:
        st.markdown(f"### Solde disponible — {selected_month.strftime('%B %Y')}")
with col_date:
    st.markdown(
        f"<div style='text-align:right;padding-top:20px;'>"
        f"{datetime.now().strftime('%A %d %B %Y')}</div>",
        unsafe_allow_html=True,
    )
with col_toggle:
    label = "Mode clair" if st.session_state.dark_mode else "Mode sombre"
    if st.button(label, key="mode_toggle"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

st.markdown(
    f"<h1 style='font-size:3.5rem;color:#06D998;margin:0;'>"
    f"{format_currency(summary['solde'])}</h1>",
    unsafe_allow_html=True,
)
st.markdown("---")

# ─── KPIs mensuels ───────────────────────────────────────────────────────────

st.header("Résumé budgétaire")
taux_epargne = (
    (summary["solde"] / summary["total_revenus"] * 100)
    if summary["total_revenus"] > 0 else 0.0
)

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Solde net", format_currency(summary["solde"]), "",
                    "revenus" if summary["solde"] >= 0 else "depenses", "Ce mois")
with c2:
    render_kpi_card("Revenus", format_currency(summary["total_revenus"]), "",
                    "revenus", f"{summary['nombre_revenus']} transactions")
with c3:
    render_kpi_card("Dépenses", format_currency(summary["total_depenses"]), "",
                    "depenses", f"{summary['nombre_depenses']} transactions")
with c4:
    render_kpi_card("Taux d'épargne", f"{taux_epargne:.1f} %", "",
                    "revenus" if taux_epargne > 20 else "neutral", "Ce mois")
st.markdown("---")

# ─── Sources de revenus / Graphique / Répartition dépenses ───────────────────

col_l, col_c, col_r = st.columns([1, 2, 1])

with col_l:
    st.subheader("Revenus")
    rev_df = filtered_df[filtered_df["Amount"] > 0].copy()
    if not rev_df.empty:
        for cat, amt in rev_df.groupby("Category")["Amount"].sum().sort_values(ascending=False).head(4).items():
            st.markdown(
                f"<div style='background:rgba(6,217,152,.08);padding:10px;"
                f"border-radius:8px;margin-bottom:8px;border-left:3px solid #06D998;'>"
                f"<div style='font-size:.85rem;color:#06D998;'>{cat}</div>"
                f"<div style='font-weight:700;'>{format_currency(amt)}</div></div>",
                unsafe_allow_html=True,
            )
    else:
        st.caption("Aucun revenu ce mois.")

with col_c:
    st.subheader("Revenus vs dépenses")
    st.plotly_chart(
        plot_income_vs_expenses_timeline(df, dark=st.session_state.dark_mode),
        use_container_width=True,
    )

with col_r:
    st.subheader("Répartition des dépenses")
    dep_df = filtered_df[filtered_df["Amount"] < 0].copy()
    st.markdown(
        f"<div style='text-align:center;margin:12px 0;'>"
        f"<span style='font-size:1.8rem;font-weight:700;color:#06D998;'>"
        f"{format_currency(summary['total_depenses'])}</span><br>"
        f"<span style='font-size:.85rem;color:#7D7A8D;'>Total dépenses</span></div>",
        unsafe_allow_html=True,
    )
    if not dep_df.empty:
        colors_list = ["#EA6044", "#F0671F", "#06D998"]
        for i, (cat, amt) in enumerate(
            dep_df.groupby("Category")["Amount"].sum().abs()
            .sort_values(ascending=False).head(3).items()
        ):
            pct = (amt / summary["total_depenses"] * 100) if summary["total_depenses"] > 0 else 0
            r, g, b = int(colors_list[i][1:3], 16), int(colors_list[i][3:5], 16), int(colors_list[i][5:7], 16)
            st.markdown(
                f"<div style='background:rgba({r},{g},{b},.1);padding:8px;"
                f"border-radius:6px;margin-bottom:6px;'>"
                f"<div style='font-size:.83rem;'>{cat}</div>"
                f"<div style='font-weight:700;'>{format_currency(amt)}</div>"
                f"<div style='font-size:.75rem;color:#7D7A8D;'>{pct:.1f} %</div></div>",
                unsafe_allow_html=True,
            )

st.markdown("---")

# ─── Notifications / Objectif de revenus ─────────────────────────────────────

col_notif, col_goal = st.columns(2)

with col_notif:
    st.subheader("Notifications")
    anom_month = filtered_anomalies[filtered_anomalies["is_anomaly"] == True]
    if not anom_month.empty:
        st.warning(f"{len(anom_month)} transaction(s) anormale(s) détectée(s) ce mois.")
        for _, row in anom_month.head(3).iterrows():
            st.markdown(
                f"<div style='background:rgba(234,96,68,.08);padding:10px;"
                f"border-radius:8px;margin-bottom:8px;border-left:3px solid #EA6044;'>"
                f"<div style='font-size:.83rem;font-weight:600;color:#EA6044;'>Dépense anormale</div>"
                f"<div style='font-size:.9rem;'>{row['Description']}</div>"
                f"<div style='font-weight:700;'>{format_currency(abs(row['Amount']))}</div>"
                f"<div style='font-size:.73rem;color:#7D7A8D;'>"
                f"{row['Date'].strftime('%d/%m/%Y')} — {row['Category']}</div></div>",
                unsafe_allow_html=True,
            )
    else:
        st.success("Aucune anomalie détectée ce mois.")

    st.markdown(
        f"<div style='background:rgba(93,38,182,.08);padding:10px;"
        f"border-radius:8px;margin-top:8px;'>"
        f"<div style='font-size:.83rem;color:#5D26B6;font-weight:600;'>Information</div>"
        f"<div style='font-size:.88rem;margin-top:4px;'>"
        f"Taux d'épargne ce mois : {taux_epargne:.1f} %.</div></div>",
        unsafe_allow_html=True,
    )

with col_goal:
    st.subheader("Objectif de revenus")
    if len(available_months) > 1:
        avg_inc = df[df["Amount"] > 0].groupby("Year_Month")["Amount"].sum().mean()
        cur_inc = summary["total_revenus"]
        goal_pct = (cur_inc / avg_inc * 100) if avg_inc > 0 else 0
        st.markdown(
            f"<div style='margin:12px 0;'>"
            f"<div style='display:flex;justify-content:space-between;margin-bottom:8px;'>"
            f"<span style='font-size:.88rem;'>Objectif : {format_currency(avg_inc)}</span>"
            f"<span style='font-weight:700;'>{goal_pct:.1f} %</span></div>"
            f"<div style='background:rgba(125,122,141,.2);height:20px;border-radius:10px;overflow:hidden;'>"
            f"<div style='background:linear-gradient(90deg,#06D998,#5D26B6);height:100%;"
            f"width:{min(goal_pct, 100):.1f}%;'></div></div>"
            f"<div style='text-align:center;margin-top:8px;font-size:1.4rem;font-weight:700;color:#06D998;'>"
            f"{format_currency(cur_inc)} / {format_currency(avg_inc)}</div></div>",
            unsafe_allow_html=True,
        )
    else:
        st.caption("Historique insuffisant pour calculer l'objectif.")

    if not predictions.empty and predictor.last_date:
        next_pred = predictions.iloc[0]["Predicted_Expense"]
        st.markdown(
            f"<div style='background:rgba(6,217,152,.08);padding:12px;"
            f"border-radius:8px;margin-top:12px;'>"
            f"<div style='font-size:.83rem;color:#06D998;'>Prévision mois prochain</div>"
            f"<div style='font-size:1.25rem;font-weight:700;margin-top:4px;'>"
            f"{format_currency(next_pred)}</div>"
            f"<div style='font-size:.73rem;color:#7D7A8D;margin-top:4px;'>Dépenses prévues (ML)</div></div>",
            unsafe_allow_html=True,
        )

st.markdown("---")

# ─── Onglets analyses ─────────────────────────────────────────────────────────

st.header("Analyses")

tab_evol, tab_cats, tab_pat, tab_anom, tab_models = st.tabs([
    "Évolution", "Catégories", "Patterns", "Anomalies", "Modèles",
])

with tab_evol:
    st.subheader("Évolution du solde")
    st.plotly_chart(
        plot_balance_evolution_with_prediction(df, predictions, dark=st.session_state.dark_mode),
        use_container_width=True,
    )
    if predictor.last_date and not predictions.empty:
        st.caption(
            f"Prédictions à partir du {predictor.last_date.strftime('%d/%m/%Y')} "
            f"jusqu'au {predictions['Date'].max().strftime('%d/%m/%Y')}. "
            "La bande colorée représente un intervalle de confiance de ± 15 %."
        )

with tab_cats:
    cc1, cc2 = st.columns(2)
    with cc1:
        st.subheader("Hiérarchie")
        st.plotly_chart(
            plot_sunburst_category_hierarchy(filtered_df, dark=st.session_state.dark_mode),
            use_container_width=True,
        )
    with cc2:
        st.subheader("Par catégorie")
        st.plotly_chart(
            plot_expenses_by_category_bar(filtered_df, dark=st.session_state.dark_mode),
            use_container_width=True,
        )

with tab_pat:
    st.subheader("Dépenses par jour de la semaine")
    st.plotly_chart(
        plot_spending_by_weekday(filtered_df, dark=st.session_state.dark_mode),
        use_container_width=True,
    )

with tab_anom:
    st.subheader("Anomalies détectées")
    anom_all = df_with_anomalies[df_with_anomalies["is_anomaly"] == True]
    if not anom_all.empty:
        ac1, ac2 = st.columns([2, 1])
        with ac1:
            st.plotly_chart(
                plot_anomalies_scatter(df_with_anomalies, dark=st.session_state.dark_mode),
                use_container_width=True,
            )
        with ac2:
            st.markdown(f"**{len(anom_all)} anomalies** sur l'ensemble de l'historique.")
            st.caption(
                "Détection basée sur le montant, le jour de la semaine "
                "et la catégorie (IsolationForest)."
            )
            st.markdown("**Top 5**")
            top5 = anom_all.nlargest(5, "Amount", keep="all")[
                ["Date", "Description", "Amount", "Category"]
            ].copy()
            top5["Date"] = top5["Date"].dt.strftime("%d/%m/%Y")
            top5["Amount"] = top5["Amount"].apply(lambda x: format_currency(abs(x)))
            st.dataframe(top5, hide_index=True, use_container_width=True)
    else:
        st.success("Aucune anomalie détectée sur l'historique complet.")

with tab_models:
    st.subheader("Courbes d'apprentissage")
    st.caption(
        "Ces courbes permettent de diagnostiquer le comportement des modèles "
        "et d'estimer le gain potentiel d'un corpus ou d'un jeu de données plus large. "
        "Le calcul se fait à la demande pour ne pas ralentir le chargement."
    )

    lc_col1, lc_col2 = st.columns(2)

    with lc_col1:
        st.markdown("**RandomForest — MAE selon le volume de données**")
        st.caption(
            "Un écart croissant entre entraînement et validation indique du sur-apprentissage. "
            "Des valeurs élevées convergentes indiquent du sous-apprentissage."
        )
        if st.button("Calculer — RandomForest", key="btn_lc_rf"):
            with st.spinner("Calcul en cours (TimeSeriesSplit par fraction)..."):
                st.session_state.lc_rf = predictor.compute_learning_curve(df)
        if "lc_rf" in st.session_state and not st.session_state.lc_rf.empty:
            st.plotly_chart(
                plot_rf_learning_curve(st.session_state.lc_rf, dark=st.session_state.dark_mode),
                use_container_width=True,
            )
            with st.expander("Données brutes"):
                st.dataframe(st.session_state.lc_rf, hide_index=True, use_container_width=True)

    with lc_col2:
        st.markdown("**Classificateur — Précision LOOCV selon le corpus**")
        st.caption(
            "Indique à partir de combien d'exemples par intent la précision se stabilise. "
            "Utile pour décider si l'ajout de données est prioritaire."
        )
        if st.button("Calculer — Classificateur", key="btn_lc_clf"):
            with st.spinner("Calcul LOOCV en cours..."):
                st.session_state.lc_clf = intent_classifier.compute_learning_curve()
        if "lc_clf" in st.session_state and not st.session_state.lc_clf.empty:
            st.plotly_chart(
                plot_classifier_learning_curve(st.session_state.lc_clf, dark=st.session_state.dark_mode),
                use_container_width=True,
            )

    st.markdown("---")
    st.markdown("**Précision par intent (LOOCV)**")
    pia = cls_m.get("per_intent_accuracy", {})
    if pia:
        st.plotly_chart(
            plot_per_intent_accuracy(pia, dark=st.session_state.dark_mode),
            use_container_width=True,
        )

    st.markdown("---")
    st.markdown("**Journal des inférences**")
    log_df = load_inference_log()
    if not log_df.empty:
        st.caption(f"{len(log_df)} messages enregistrés.")
        st.plotly_chart(
            plot_confidence_distribution(log_df, dark=st.session_state.dark_mode),
            use_container_width=True,
        )
        with st.expander("Voir le journal complet"):
            st.dataframe(log_df.tail(50), hide_index=True, use_container_width=True)
    else:
        st.caption("Aucun message enregistré pour l'instant.")

    # ── Ré-entraînement ───────────────────────────────────────────────────────
    if st.session_state.correction_count >= RETRAIN_THRESHOLD:
        st.markdown("---")
        st.warning(
            f"{st.session_state.correction_count} corrections accumulées. "
            f"Le classificateur peut être ré-entraîné sur le corpus enrichi."
        )
        if st.button("Ré-entraîner le classificateur", key="btn_retrain"):
            with st.spinner("Ré-entraînement en cours..."):
                augmented = build_augmented_corpus()
                new_clf = IntentClassifier()
                new_m = new_clf.train(augmented)
                intent_classifier.__dict__.update(new_clf.__dict__)
                st.session_state.model_version = new_m["version"]
                st.session_state.correction_count = 0
            st.success(
                f"Classificateur ré-entraîné. "
                f"Précision LOOCV : {new_m['loocv_accuracy']:.1%} — "
                f"{new_m['n_examples']} exemples."
            )

st.markdown("---")

# ─── Tableau transactions ─────────────────────────────────────────────────────

st.header("Transactions du mois")
tc1, tc2 = st.columns([3, 1])
with tc1:
    show_anom_only = st.checkbox("Anomalies uniquement", value=False)
with tc2:
    limit = st.selectbox("Afficher", [25, 50, 100, "Tout"], index=0)

disp = filtered_anomalies.copy()
disp["Date"] = disp["Date"].dt.strftime("%d/%m/%Y")
disp["Montant"] = disp["Amount"].apply(format_currency)
disp["Statut"] = disp["is_anomaly"].apply(lambda x: "Anomalie" if x else "Normal")
cols_show = ["Statut", "Date", "Description", "Category", "Montant", "Weekday"]
disp = disp[[c for c in cols_show if c in disp.columns]]

if show_anom_only:
    disp = disp[disp["Statut"] == "Anomalie"]
if limit != "Tout":
    disp = disp.head(limit)

st.dataframe(disp, hide_index=True, use_container_width=True)
st.caption(f"{len(disp)} transactions affichées.")

st.markdown("---")

# ─── Assistant ────────────────────────────────────────────────────────────────

st.header("Assistant financier")
st.caption(
    "Posez une question en français sur vos finances. "
    "Chaque réponse peut être évaluée pour améliorer la classification."
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": (
                "Bonjour. Posez une question sur votre budget : "
                "solde, dépenses, revenus, épargne, comparaison, anomalies, "
                "prévision ou plan 30 jours."
            ),
        }
    ]
if "chat_memory" not in st.session_state:
    st.session_state.chat_memory = {
        "last_intent": None, "last_month": selected_month,
        "last_category": None, "goal_amount": None,
    }

# Rendu de l'historique avec boutons de feedback
for i, msg in enumerate(st.session_state.chat_history):
    role = msg.get("role")
    if role not in ("user", "assistant"):
        continue

    with st.chat_message(role):
        st.markdown(msg["content"])

        if role == "assistant" and "intent" in msg:
            st.caption(
                f"Intent : {msg['intent']} — "
                f"confiance : {msg['confidence']:.0%}"
            )

        # Feedback sur le dernier message assistant non encore évalué
        is_last = (i == len(st.session_state.chat_history) - 1)
        if role == "assistant" and "intent" in msg and msg.get("feedback") is None and is_last:
            fb1, fb2, fb3 = st.columns([1, 1, 3])
            with fb1:
                if st.button("Correct", key=f"ok_{i}"):
                    st.session_state.chat_history[i]["feedback"] = "correct"
                    log_inference(
                        user_message=msg.get("user_message", ""),
                        intent_predicted=msg["intent"],
                        confidence=msg["confidence"],
                        feedback="correct",
                        intent_corrected=msg["intent"],
                        model_version=st.session_state.model_version,
                    )
                    st.rerun()
            with fb2:
                pass  # espace visuel
            with fb3:
                correction = st.selectbox(
                    "Intent incorrect :",
                    ["—"] + INTENT_LABELS,
                    key=f"sel_{i}",
                    label_visibility="collapsed",
                )
                if st.button("Corriger", key=f"corr_{i}") and correction != "—":
                    st.session_state.chat_history[i]["feedback"] = "corrected"
                    st.session_state.chat_history[i]["intent_corrected"] = correction
                    save_correction(msg.get("user_message", ""), correction)
                    log_inference(
                        user_message=msg.get("user_message", ""),
                        intent_predicted=msg["intent"],
                        confidence=msg["confidence"],
                        feedback="corrected",
                        intent_corrected=correction,
                        model_version=st.session_state.model_version,
                    )
                    st.session_state.correction_count = (
                        st.session_state.get("correction_count", 0) + 1
                    )
                    st.rerun()

user_prompt = st.chat_input("Votre question...")

if user_prompt:
    bot_reply, detected_intent, used_month, updated_memory = _generate_reply(
        user_message=user_prompt,
        full_df=df,
        anomalies_df=df_with_anomalies,
        predictions_df=predictions,
        available_months=available_months,
        selected_month=selected_month,
        memory=st.session_state.chat_memory,
        classifier=intent_classifier,
    )
    _, conf = intent_classifier.predict(user_prompt)
    st.session_state.chat_memory = updated_memory
    st.session_state.chat_history.append({"role": "user", "content": user_prompt})
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": bot_reply,
        "intent": detected_intent,
        "confidence": conf,
        "user_message": user_prompt,
        "feedback": None,
    })
    st.rerun()

render_footer()