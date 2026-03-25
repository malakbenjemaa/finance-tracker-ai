"""
Financial Budget Tracker — Visualisations Plotly.

Conventions :
  - Pas d'emoji dans les titres des graphiques
  - Unité monétaire : Dt (dinar tunisien)
  - Palette cohérente dark/light
  - Grilles légères, typographie propre
  - Courbes de confiance sur les prédictions
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


# ─── Palette ──────────────────────────────────────────────────────────────────
C = {
    "accent":    "#06D998",
    "primary":   "#32316F",
    "warning":   "#F0671F",
    "danger":    "#EA6044",
    "purple":    "#5D26B6",
    "coral":     "#E64156",
    "dark_bg":   "#0C1026",
    "card_bg":   "#1B1F3E",
    "text":      "#C0B4B1",
    "white":     "#FFFFFF",
    "gray":      "#7D7A8D",
    "grid":      "rgba(125, 122, 141, 0.15)",
}

CATEGORY_COLORS = [
    C["accent"], C["primary"], C["warning"], C["danger"],
    C["purple"], C["coral"], "#4A9ECC", "#A855F7", "#10B981", "#F59E0B",
]


def _base_layout(
    title: str = "",
    height: int = 400,
    dark: bool = True,
    margin: dict | None = None,
) -> dict:
    text_color = C["white"] if dark else "#1F2937"
    bg = C["dark_bg"] if dark else "#F9FAFB"
    paper = C["card_bg"] if dark else "#FFFFFF"
    grid = C["grid"] if dark else "rgba(0,0,0,0.07)"
    margin = margin or dict(l=20, r=20, t=50, b=20)

    return dict(
        height=height,
        margin=margin,
        title=dict(
            text=title,
            font=dict(size=16, color=text_color, family="Inter, Arial, sans-serif"),
            x=0.0,
            xanchor="left",
            pad=dict(l=4),
        ),
        plot_bgcolor=bg,
        paper_bgcolor=paper,
        font=dict(family="Inter, Arial, sans-serif", size=12, color=text_color),
        xaxis=dict(
            gridcolor=grid, zeroline=False, linecolor=C["gray"],
            tickfont=dict(color=text_color),
        ),
        yaxis=dict(
            gridcolor=grid, zeroline=False, linecolor=C["gray"],
            tickfont=dict(color=text_color),
        ),
        legend=dict(
            font=dict(color=text_color, size=11),
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
        ),
        hovermode="x unified",
    )


# ─── Évolution du solde avec prédictions ─────────────────────────────────────

def plot_balance_evolution_with_prediction(
    df: pd.DataFrame,
    predictions: pd.DataFrame | None = None,
    dark: bool = True,
) -> go.Figure:
    if df.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Évolution du solde", dark=dark))
        return fig

    df_s = df.sort_values("Date").copy()
    df_s["Month"] = df_s["Date"].dt.to_period("M").dt.to_timestamp()
    monthly = df_s.groupby("Month", as_index=False)["Amount"].sum()
    monthly["Balance"] = monthly["Amount"].cumsum()

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Balance"],
        mode="lines+markers", name="Solde historique",
        line=dict(color=C["accent"], width=2.5),
        marker=dict(size=6, color=C["accent"]),
        hovertemplate="%{x|%b %Y} — %{y:,.0f} Dt<extra></extra>",
    ))

    if predictions is not None and not predictions.empty:
        last_bal = monthly["Balance"].iloc[-1]
        pred_bal = last_bal - predictions["Predicted_Expense"].cumsum()

        # Bande de confiance ±15 % autour de la prédiction
        upper = pred_bal * 1.15
        lower = pred_bal * 0.85

        fig.add_trace(go.Scatter(
            x=pd.concat([predictions["Date"], predictions["Date"][::-1]]),
            y=pd.concat([upper, lower[::-1]]),
            fill="toself",
            fillcolor="rgba(234, 96, 68, 0.10)",
            line=dict(color="rgba(0,0,0,0)"),
            showlegend=False,
            hoverinfo="skip",
            name="Intervalle de confiance",
        ))
        fig.add_trace(go.Scatter(
            x=predictions["Date"], y=pred_bal,
            mode="lines", name="Prédiction (6 mois)",
            line=dict(color=C["danger"], width=2, dash="dash"),
            hovertemplate="%{x|%b %Y} — %{y:,.0f} Dt (prévu)<extra></extra>",
        ))

    fig.update_layout(**_base_layout("Évolution du solde cumulé", height=430, dark=dark))
    return fig


# ─── Sunburst catégories ──────────────────────────────────────────────────────

def plot_sunburst_category_hierarchy(df: pd.DataFrame, dark: bool = True) -> go.Figure:
    exp = df[df["Amount"] < 0].copy()
    exp["Abs"] = exp["Amount"].abs()

    if exp.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Hiérarchie des dépenses", dark=dark))
        return fig

    rows = []
    for cat in exp["Category"].unique():
        cat_data = exp[exp["Category"] == cat]
        rows.append({"labels": cat, "parents": "Total", "values": cat_data["Abs"].sum()})
        for sub in cat_data["Sub-category"].unique():
            if sub and sub.strip():
                rows.append({
                    "labels": sub,
                    "parents": cat,
                    "values": cat_data[cat_data["Sub-category"] == sub]["Abs"].sum(),
                })
    rows.append({"labels": "Total", "parents": "", "values": exp["Abs"].sum()})

    sun_df = pd.DataFrame(rows)
    text_color = C["white"] if dark else "#1F2937"

    fig = go.Figure(go.Sunburst(
        labels=sun_df["labels"],
        parents=sun_df["parents"],
        values=sun_df["values"],
        branchvalues="total",
        marker=dict(
            colorscale=[
                [0.0, C["primary"]], [0.33, C["accent"]],
                [0.66, C["warning"]], [1.0, C["danger"]],
            ],
            line=dict(color=C["dark_bg"] if dark else "#F9FAFB", width=1.5),
        ),
        textfont=dict(color=text_color, size=11),
        hovertemplate="<b>%{label}</b><br>%{value:,.0f} Dt<br>%{percentParent:.1%}<extra></extra>",
    ))

    layout = _base_layout("Hiérarchie des dépenses", height=560, dark=dark,
                          margin=dict(l=0, r=0, t=50, b=0))
    fig.update_layout(**layout)
    return fig


# ─── Barres dépenses par catégorie ───────────────────────────────────────────

def plot_expenses_by_category_bar(df: pd.DataFrame, dark: bool = True) -> go.Figure:
    exp = df[df["Amount"] < 0].copy()
    if exp.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Dépenses par catégorie", dark=dark))
        return fig

    exp["Abs"] = exp["Amount"].abs()
    cat_sum = exp.groupby("Category", as_index=False)["Abs"].sum().sort_values("Abs")

    colors = [
        C["accent"] if i % 2 == 0 else C["primary"]
        for i in range(len(cat_sum))
    ]

    fig = go.Figure(go.Bar(
        x=cat_sum["Abs"], y=cat_sum["Category"],
        orientation="h",
        marker=dict(color=colors, line=dict(color="rgba(0,0,0,0)", width=0)),
        hovertemplate="<b>%{y}</b> — %{x:,.0f} Dt<extra></extra>",
    ))

    layout = _base_layout("Dépenses par catégorie", height=380, dark=dark)
    layout["xaxis"]["title"] = "Dt"
    fig.update_layout(**layout)
    return fig


# ─── Revenus vs dépenses (mensuel) ───────────────────────────────────────────

def plot_income_vs_expenses_timeline(df: pd.DataFrame, dark: bool = True) -> go.Figure:
    if df.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Revenus vs dépenses", dark=dark))
        return fig

    df_s = df.sort_values("Date").copy()
    df_s["Month"] = df_s["Date"].dt.to_period("M").dt.to_timestamp()

    inc = df_s[df_s["Amount"] > 0].groupby("Month")["Amount"].sum().reset_index()
    exp = df_s[df_s["Amount"] < 0].groupby("Month")["Amount"].sum().abs().reset_index()

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=inc["Month"], y=inc["Amount"], name="Revenus",
        marker_color=C["accent"],
        hovertemplate="%{x|%b %Y} — %{y:,.0f} Dt<extra>Revenus</extra>",
    ))
    fig.add_trace(go.Bar(
        x=exp["Month"], y=exp["Amount"], name="Dépenses",
        marker_color=C["danger"],
        hovertemplate="%{x|%b %Y} — %{y:,.0f} Dt<extra>Dépenses</extra>",
    ))

    layout = _base_layout("Revenus vs dépenses (mensuel)", height=380, dark=dark)
    layout["barmode"] = "group"
    fig.update_layout(**layout)
    return fig


# ─── Scatter anomalies ────────────────────────────────────────────────────────

def plot_anomalies_scatter(df: pd.DataFrame, dark: bool = True) -> go.Figure:
    if df.empty or "is_anomaly" not in df.columns:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Détection d'anomalies", dark=dark))
        return fig

    normal = df[~df["is_anomaly"]]
    anom = df[df["is_anomaly"]]
    fig = go.Figure()

    if not normal.empty:
        fig.add_trace(go.Scatter(
            x=normal["Date"], y=normal["Amount"].abs(),
            mode="markers", name="Transactions normales",
            marker=dict(size=7, color=C["accent"], opacity=0.55),
            customdata=normal[["Description", "Category", "Weekday"]].values,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "%{x|%d/%m/%Y} (%{customdata[2]})<br>"
                "%{y:,.0f} Dt — %{customdata[1]}<extra></extra>"
            ),
        ))

    if not anom.empty:
        fig.add_trace(go.Scatter(
            x=anom["Date"], y=anom["Amount"].abs(),
            mode="markers", name="Anomalies détectées",
            marker=dict(
                size=11, color=C["danger"], symbol="diamond",
                line=dict(color=C["white"], width=1.5),
            ),
            customdata=anom[["Description", "Category", "Weekday"]].values,
            hovertemplate=(
                "<b>ANOMALIE : %{customdata[0]}</b><br>"
                "%{x|%d/%m/%Y} (%{customdata[2]})<br>"
                "%{y:,.0f} Dt — %{customdata[1]}<extra></extra>"
            ),
        ))

    layout = _base_layout("Détection d'anomalies", height=430, dark=dark)
    layout["yaxis"]["title"] = "Montant (Dt)"
    fig.update_layout(**layout)
    return fig


# ─── Dépenses par jour de semaine ─────────────────────────────────────────────

def plot_spending_by_weekday(df: pd.DataFrame, dark: bool = True) -> go.Figure:
    exp = df[df["Amount"] < 0].copy()
    if exp.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Dépenses par jour", dark=dark))
        return fig

    exp["Abs"] = exp["Amount"].abs()
    order = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]
    avg = exp.groupby("Weekday", as_index=False)["Abs"].mean()
    avg["Weekday"] = pd.Categorical(avg["Weekday"], categories=order, ordered=True)
    avg = avg.sort_values("Weekday")

    fig = go.Figure(go.Bar(
        x=avg["Weekday"], y=avg["Abs"],
        marker=dict(
            color=avg["Abs"],
            colorscale=[[0, C["accent"]], [0.5, C["primary"]], [1, C["danger"]]],
            showscale=False,
        ),
        hovertemplate="<b>%{x}</b> — %{y:,.0f} Dt (moyenne)<extra></extra>",
    ))

    layout = _base_layout("Dépenses moyennes par jour de la semaine", height=380, dark=dark)
    layout["yaxis"]["title"] = "Dt (moyenne)"
    fig.update_layout(**layout)
    return fig


# ─── Courbe d'apprentissage — RandomForest ───────────────────────────────────

def plot_rf_learning_curve(lc_df: pd.DataFrame, dark: bool = True) -> go.Figure:
    """
    Trace MAE entraînement et validation en fonction du nombre de transactions.
    Un écart croissant indique du sur-apprentissage (variance).
    Des valeurs élevées convergentes indiquent du sous-apprentissage (biais).
    """
    if lc_df.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Courbe d'apprentissage — RF", dark=dark))
        return fig

    text_color = C["white"] if dark else "#1F2937"
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=lc_df["n_samples"], y=lc_df["mae_train_dt"],
        mode="lines+markers", name="MAE entraînement",
        line=dict(color=C["accent"], width=2),
        marker=dict(size=7),
        hovertemplate="n=%{x} — MAE train : %{y:.1f} Dt<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=lc_df["n_samples"], y=lc_df["mae_val_dt"],
        mode="lines+markers", name="MAE validation",
        line=dict(color=C["danger"], width=2),
        marker=dict(size=7),
        hovertemplate="n=%{x} — MAE val : %{y:.1f} Dt<extra></extra>",
    ))

    # Zone d'écart entre train et val
    fig.add_trace(go.Scatter(
        x=pd.concat([lc_df["n_samples"], lc_df["n_samples"][::-1]]),
        y=pd.concat([lc_df["mae_val_dt"], lc_df["mae_train_dt"][::-1]]),
        fill="toself",
        fillcolor="rgba(234, 96, 68, 0.08)",
        line=dict(color="rgba(0,0,0,0)"),
        showlegend=False, hoverinfo="skip",
        name="Écart biais/variance",
    ))

    layout = _base_layout("Courbe d'apprentissage — RandomForest", height=400, dark=dark)
    layout["xaxis"]["title"] = "Nombre de transactions"
    layout["yaxis"]["title"] = "MAE (Dt)"
    layout["hovermode"] = "x unified"
    fig.update_layout(**layout)
    return fig


# ─── Courbe d'apprentissage — Classificateur ─────────────────────────────────

def plot_classifier_learning_curve(lc_df: pd.DataFrame, dark: bool = True) -> go.Figure:
    """
    Précision LOOCV en fonction du nombre d'exemples par intent.
    Indique à partir de combien d'exemples le classifieur se stabilise.
    """
    if lc_df.empty:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Courbe d'apprentissage — Classificateur", dark=dark))
        return fig

    # Ligne de référence : seuil cible 80 %
    fig = go.Figure()
    fig.add_hline(
        y=0.80, line_dash="dot",
        line_color=C["warning"],
        annotation_text="Cible 80 %",
        annotation_position="bottom right",
        annotation_font_color=C["warning"],
    )
    fig.add_trace(go.Scatter(
        x=lc_df["n_per_intent"], y=lc_df["loocv_accuracy"],
        mode="lines+markers", name="Précision LOOCV",
        line=dict(color=C["accent"], width=2.5),
        marker=dict(size=8, color=C["accent"]),
        fill="tozeroy",
        fillcolor="rgba(6, 217, 152, 0.08)",
        hovertemplate=(
            "%{x} ex./intent — précision : %{y:.1%}<extra></extra>"
        ),
    ))

    layout = _base_layout(
        "Courbe d'apprentissage — Classificateur d'intention",
        height=400, dark=dark,
    )
    layout["xaxis"]["title"] = "Exemples par intent"
    layout["yaxis"]["title"] = "Précision LOOCV"
    layout["yaxis"]["tickformat"] = ".0%"
    layout["yaxis"]["range"] = [0, 1.05]
    layout["hovermode"] = "x unified"
    fig.update_layout(**layout)
    return fig


# ─── Histogramme de confiance des prédictions ────────────────────────────────

def plot_confidence_distribution(log_df: pd.DataFrame, dark: bool = True) -> go.Figure:
    """
    Distribution des scores de confiance du classificateur sur les messages réels.
    Permet de détecter si le modèle est systématiquement peu sûr sur certains intents.
    """
    if log_df.empty or "confidence" not in log_df.columns:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Distribution de la confiance", dark=dark))
        return fig

    conf = pd.to_numeric(log_df["confidence"], errors="coerce").dropna()
    fig = go.Figure(go.Histogram(
        x=conf,
        nbinsx=20,
        marker_color=C["primary"],
        marker_line=dict(color=C["dark_bg"], width=0.5),
        hovertemplate="Confiance %{x:.2f} — %{y} messages<extra></extra>",
    ))

    layout = _base_layout("Distribution de la confiance — messages réels", height=320, dark=dark)
    layout["xaxis"]["title"] = "Score de confiance"
    layout["yaxis"]["title"] = "Nombre de messages"
    layout["bargap"] = 0.05
    fig.update_layout(**layout)
    return fig


# ─── Précision par intent (barres) ───────────────────────────────────────────

def plot_per_intent_accuracy(
    per_intent_acc: dict[str, float], dark: bool = True
) -> go.Figure:
    if not per_intent_acc:
        fig = go.Figure()
        fig.update_layout(**_base_layout("Précision par intent", dark=dark))
        return fig

    intents = list(per_intent_acc.keys())
    scores = list(per_intent_acc.values())
    colors = [C["accent"] if s >= 0.70 else C["warning"] if s >= 0.50 else C["danger"]
              for s in scores]

    fig = go.Figure(go.Bar(
        x=scores, y=intents, orientation="h",
        marker=dict(color=colors),
        hovertemplate="<b>%{y}</b> — précision LOOCV : %{x:.0%}<extra></extra>",
        text=[f"{s:.0%}" for s in scores],
        textposition="outside",
        textfont=dict(color=C["white"] if dark else "#1F2937", size=10),
    ))

    layout = _base_layout("Précision LOOCV par intent", height=420, dark=dark,
                          margin=dict(l=110, r=60, t=50, b=20))
    layout["xaxis"]["title"] = "Précision LOOCV"
    layout["xaxis"]["tickformat"] = ".0%"
    layout["xaxis"]["range"] = [0, 1.15]
    layout["hovermode"] = "y unified"
    layout["yaxis"]["categoryorder"] = "total ascending"
    fig.update_layout(**layout)
    return fig