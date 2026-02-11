"""
Financial Budget Tracker V2 - Dashboard interactif avec Machine Learning.
Dashboard FinTech moderne avec prédictions et détection d'anomalies.

FIXES APPLIED:
- File uploader now visible in dark mode (white text on dark background)
- Predictions start from latest month in dataset (not current date)
- Modern design matching the screenshot

Author: Senior Full-Stack Data Scientist & UI Designer
Version: 2.1 (FIXED)
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import tempfile
import os

# Import des modules personnalisés
from src.data_loader import load_and_prepare_data, filter_data, get_data_summary
from src.ml_models import train_all_models
from src.visualizations import (
    plot_balance_evolution_with_prediction,
    plot_sunburst_category_hierarchy,
    plot_expenses_by_category_bar,
    plot_income_vs_expenses_timeline,
    plot_anomalies_scatter,
    plot_spending_by_weekday
)
from src.ui_components import (
    inject_custom_css,
    render_kpi_card,
    render_footer,
    format_currency,
    render_ml_metrics_card,
    render_badge
)


# ============================================================================
# CONFIGURATION DE LA PAGE
# ============================================================================

st.set_page_config(
    page_title="Financial Budget Tracker V2 | ML-Powered",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Financial Budget Tracker V2 - Powered by Machine Learning"
    }
)

# Session state pour le mode dark/light
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = True

# FIXED: Injection du CSS personnalisé avec file uploader visible
inject_custom_css(dark_mode=st.session_state.dark_mode)


# ============================================================================
# HEADER PRINCIPAL
# ============================================================================

col_title, col_toggle = st.columns([4, 1])

with col_title:
    st.title("💰 Financial Budget Tracker V2")
    st.markdown("*Dashboard Intelligent avec Machine Learning & Prédictions*")

with col_toggle:
    # Toggle Dark/Light Mode
    mode_label = "🌙 Dark" if st.session_state.dark_mode else "☀️ Light"
    if st.button(mode_label, key="mode_toggle"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

st.markdown("---")


# ============================================================================
# SIDEBAR - CHARGEMENT ET FILTRES
# ============================================================================

with st.sidebar:
    st.header("⚙️ Configuration")
    
    # FIXED: Upload du fichier CSV avec styling visible en dark mode
    uploaded_file = st.file_uploader(
        "📂 Charger un fichier CSV",
        type=['csv'],
        help="Format: CSV avec séparateur ';' et encodage ISO-8859-1"
    )
    
    # Chemin par défaut
    default_filepath = "Dataset.csv"
    
    # Détermination du fichier à utiliser
    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            filepath = tmp_file.name
        st.success("✅ Fichier chargé avec succès !")
    else:
        if Path(default_filepath).exists():
            filepath = default_filepath
            st.info("📊 Utilisation du Dataset.csv par défaut")
        else:
            filepath = None

# ============================================================================
# CHARGEMENT DES DONNÉES
# ============================================================================

if filepath is None:
    st.warning("⚠️ Veuillez charger un fichier CSV ou placer 'Dataset.csv' à la racine du projet.")
    st.info("""
    ### Format attendu du CSV:
    - **Séparateur:** `;` (point-virgule)
    - **Encodage:** `ISO-8859-1`
    - **Colonnes requises:**
        - Date, Description, Debit, Credit, Category, Sub-category, 
        - Category Type, Month Number, Weekday, Amount
    """)
    st.stop()

try:
    # Chargement et préparation des données
    with st.spinner("🔄 Chargement et préparation des données..."):
        df = load_and_prepare_data(filepath)
    
    if df.empty:
        st.error("❌ Le fichier ne contient pas de données valides.")
        st.stop()
    
    # Affichage des statistiques de chargement
    with st.sidebar:
        st.success(f"✅ {len(df)} transactions chargées")
        st.markdown(f"📅 Période: **{df['Date'].min().strftime('%d/%m/%Y')}** → **{df['Date'].max().strftime('%d/%m/%Y')}**")
        
        # Filtres
        st.markdown("---")
        st.subheader("🔍 Filtres")
        
        # Filtre de date
        min_date = df['Date'].min().date()
        max_date = df['Date'].max().date()
        
        date_range = st.date_input(
            "📅 Période",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            help="Sélectionnez la plage de dates à analyser"
        )
        
        # Filtre par catégorie
        all_categories = sorted(df['Category'].unique().tolist())
        selected_categories = st.multiselect(
            "📂 Catégories",
            options=all_categories,
            default=all_categories,
            help="Filtrer par catégories"
        )
        
        # Filtre par type (Income/Expense)
        all_types = sorted(df['Category Type'].unique().tolist())
        selected_types = st.multiselect(
            "💳 Type",
            options=all_types,
            default=all_types,
            help="Filtrer par type de transaction"
        )
        
        # Application des filtres
        filtered_df = filter_data(
            df,
            date_range=date_range,
            categories=selected_categories,
            category_types=selected_types
        )
        
        st.markdown(f"**{len(filtered_df)}** transactions filtrées")

except Exception as e:
    st.error(f"❌ Erreur lors du chargement: {str(e)}")
    st.stop()


# ============================================================================
# ENTRAÎNEMENT DES MODÈLES ML
# ============================================================================

with st.spinner("🤖 Entraînement des modèles Machine Learning..."):
    # FIXED: Predictions will now start from latest month in dataset
    predictor, detector, ml_metrics = train_all_models(df)
    
    # Prédictions futures (starting from latest month)
    predictions = predictor.predict_future(months_ahead=6)
    
    # Détection d'anomalies sur les données filtrées
    filtered_df = detector.detect_anomalies(filtered_df)


# ============================================================================
# CALCUL DES KPIs
# ============================================================================

summary = get_data_summary(filtered_df)


# ============================================================================
# AFFICHAGE DES KPIs
# ============================================================================

st.header("📊 Indicateurs Clés de Performance")

col1, col2, col3, col4 = st.columns(4)

with col1:
    render_kpi_card(
        title="Total Revenus",
        value=format_currency(summary['total_revenus']),
        icon="💵",
        card_type="revenus",
        subtitle=f"{summary['nombre_revenus']} transactions"
    )

with col2:
    render_kpi_card(
        title="Total Dépenses",
        value=format_currency(summary['total_depenses']),
        icon="💳",
        card_type="depenses",
        subtitle=f"{summary['nombre_depenses']} transactions"
    )

with col3:
    solde_type = "revenus" if summary['solde'] >= 0 else "depenses"
    render_kpi_card(
        title="Solde Net",
        value=format_currency(summary['solde']),
        icon="💰",
        card_type=solde_type,
        subtitle=f"Moyenne dépenses: {format_currency(summary['moyenne_depenses'])}"
    )

with col4:
    render_kpi_card(
        title="Transactions",
        value=str(summary['nombre_transactions']),
        icon="📈",
        card_type="neutral",
        subtitle=f"{summary['categories_uniques']} catégories"
    )

st.markdown("---")


# ============================================================================
# MÉTRIQUES DES MODÈLES ML
# ============================================================================

st.header("🤖 Modèles Machine Learning")

col1, col2 = st.columns(2)

with col1:
    render_ml_metrics_card(ml_metrics)

with col2:
    if not predictions.empty:
        solde_actuel = summary['solde']
        solde_prevu = solde_actuel - predictions['Predicted_Expense'].sum()
        
        delta = solde_prevu - solde_actuel
        delta_color = "revenus" if delta >= 0 else "depenses"
        
        render_kpi_card(
            title="Solde Prévu (6 mois)",
            value=format_currency(solde_prevu),
            icon="🔮",
            card_type=delta_color,
            subtitle=f"Évolution: {format_currency(delta)}"
        )
        
        # Affichage de la période de prédiction
        if predictor.last_date is not None and not predictions.empty:
            st.info(f"📅 Prédictions à partir de **{predictor.last_date.strftime('%d/%m/%Y')}** jusqu'à **{predictions['Date'].max().strftime('%d/%m/%Y')}**")

st.markdown("---")


# ============================================================================
# GRAPHIQUES PRINCIPAUX
# ============================================================================

st.header("📈 Analyses Visuelles Interactives")

# Graphique 1: Évolution du solde avec prédiction
st.subheader("Évolution du Solde Cumulé")
fig_balance = plot_balance_evolution_with_prediction(
    filtered_df,
    predictions,
    dark_mode=st.session_state.dark_mode
)
st.plotly_chart(fig_balance, width='stretch')

st.markdown("---")

# Graphique 2 & 3: Sunburst + Revenus vs Dépenses
col1, col2 = st.columns(2)

with col1:
    st.subheader("Hiérarchie des Catégories")
    fig_sunburst = plot_sunburst_category_hierarchy(
        filtered_df,
        dark_mode=st.session_state.dark_mode
    )
    st.plotly_chart(fig_sunburst, width='stretch')

with col2:
    st.subheader("Revenus vs Dépenses")
    fig_income_expense = plot_income_vs_expenses_timeline(
        filtered_df,
        dark_mode=st.session_state.dark_mode
    )
    st.plotly_chart(fig_income_expense, width='stretch')

st.markdown("---")

# Graphique 4 & 5: Dépenses par catégorie + Par jour de semaine
col1, col2 = st.columns(2)

with col1:
    st.subheader("Dépenses par Catégorie")
    fig_expenses = plot_expenses_by_category_bar(
        filtered_df,
        dark_mode=st.session_state.dark_mode
    )
    st.plotly_chart(fig_expenses, width='stretch')

with col2:
    st.subheader("Dépenses par Jour de Semaine")
    fig_weekday = plot_spending_by_weekday(
        filtered_df,
        dark_mode=st.session_state.dark_mode
    )
    st.plotly_chart(fig_weekday, width='stretch')

st.markdown("---")


# ============================================================================
# DÉTECTION D'ANOMALIES
# ============================================================================

st.header("🔍 Détection d'Anomalies Contextuelles")

anomalies_df = filtered_df[filtered_df['is_anomaly'] == True]

if not anomalies_df.empty:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig_anomalies = plot_anomalies_scatter(
            filtered_df,
            dark_mode=st.session_state.dark_mode
        )
        st.plotly_chart(fig_anomalies, width='stretch')
    
    with col2:
        st.markdown(f"### ⚠️ {len(anomalies_df)} Anomalies Détectées")
        st.markdown("""
        Les anomalies sont détectées en fonction de:
        - **Montant** inhabituel
        - **Jour de la semaine** atypique
        - **Catégorie** contextuelle
        """)
        
        # Top 5 anomalies
        st.markdown("#### 🔥 Top 5 Anomalies")
        top_anomalies = anomalies_df.nlargest(5, 'Amount', keep='all')[
            ['Date', 'Description', 'Amount', 'Category', 'Weekday']
        ].copy()
        top_anomalies['Date'] = top_anomalies['Date'].dt.strftime('%d/%m/%Y')
        top_anomalies['Amount'] = top_anomalies['Amount'].apply(lambda x: format_currency(abs(x)))
        
        st.dataframe(top_anomalies, width='stretch', hide_index=True)
else:
    st.success("✅ Aucune anomalie détectée dans les transactions filtrées !")

st.markdown("---")


# ============================================================================
# TABLEAU DÉTAILLÉ DES TRANSACTIONS
# ============================================================================

st.header("📋 Détails des Transactions")

# Affichage avec anomalies marquées
display_df = filtered_df.copy()
display_df['Date'] = display_df['Date'].dt.strftime('%d/%m/%Y')
display_df['Amount_Display'] = display_df['Amount'].apply(lambda x: format_currency(x))

# Colonnes à afficher
display_columns = ['Date', 'Description', 'Category', 'Sub-category', 'Amount_Display', 'Weekday']

# Ajout d'un badge pour les anomalies
if 'is_anomaly' in display_df.columns:
    display_df['Status'] = display_df['is_anomaly'].apply(
        lambda x: '⚠️ Anomalie' if x else '✓ Normal'
    )
    display_columns.insert(0, 'Status')

# Renommage pour l'affichage
rename_dict = {
    'Status': 'Statut',
    'Date': 'Date',
    'Description': 'Description',
    'Category': 'Catégorie',
    'Sub-category': 'Sous-Catégorie',
    'Amount_Display': 'Montant',
    'Weekday': 'Jour'
}

display_df = display_df[display_columns].rename(columns=rename_dict)

# Options d'affichage
col1, col2 = st.columns([3, 1])

with col1:
    show_anomalies_only = st.checkbox("🔍 Afficher uniquement les anomalies", value=False)

with col2:
    limit = st.selectbox("📊 Nombre de lignes", [50, 100, 200, 500, "Tout"], index=0)

# Filtrage
if show_anomalies_only and 'Statut' in display_df.columns:
    display_df = display_df[display_df['Statut'] == '⚠️ Anomalie']

# Limitation
if limit != "Tout":
    display_df = display_df.head(limit)

st.dataframe(display_df, width='stretch', hide_index=True)

st.markdown(f"**Total affiché:** {len(display_df)} transactions")


# ============================================================================
# FOOTER
# ============================================================================

render_footer()


# ============================================================================
# INFORMATIONS DE DÉVELOPPEMENT (Sidebar)
# ============================================================================

with st.sidebar:
    st.markdown("---")
    st.markdown("### 📊 Statistiques du Dataset")
    st.markdown(f"- **Période:** {summary['date_debut'].strftime('%d/%m/%Y')} → {summary['date_fin'].strftime('%d/%m/%Y')}")
    st.markdown(f"- **Catégories:** {summary['categories_uniques']}")
    st.markdown(f"- **Sous-catégories:** {summary['sous_categories_uniques']}")
    st.markdown(f"- **Médiane dépenses:** {format_currency(summary['mediane_depenses'])}")
    
    st.markdown("---")
    st.markdown("### 🤖 IA & ML")
    st.markdown("- ✅ RandomForest Regressor")
    st.markdown("- ✅ Isolation Forest")
    st.markdown("- ✅ Feature Engineering")
    st.markdown("- ✅ Prédictions 6 mois")
    if hasattr(predictor, 'last_date') and predictor.last_date is not None:
        st.markdown(f"- 📅 Départ: {predictor.last_date.strftime('%B %Y')}")
    
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; font-size: 0.8rem; color: #7D7A8D;'>
        <b>Financial Budget Tracker V2.1</b><br>
        Powered by Machine Learning<br>
        <b>FIXES:</b> File uploader dark mode ✓<br>
        Predictions from latest month ✓<br>
        Team: Malak Ben Jemaa & Lina Mrad
    </div>
    """, unsafe_allow_html=True)