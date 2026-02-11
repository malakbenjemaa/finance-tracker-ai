"""
Financial Budget Tracker V2.1 - Dashboard Redesign
Dashboard moderne inspiré du prototype avec navigation mensuelle et résumés budgétaires.
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import tempfile
import calendar
from datetime import datetime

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
    render_ml_metrics_card
)

# ============================================================================
# CONFIGURATION DE LA PAGE
# ============================================================================

st.set_page_config(
    page_title="Financial Budget Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Session state pour le mode dark/light
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = True

# Injection du CSS personnalisé
inject_custom_css(dark_mode=st.session_state.dark_mode)

# ============================================================================
# SIDEBAR - NAVIGATION & FILTRES
# ============================================================================

with st.sidebar:
    # Logo / Brand (image selon le thème)
    logo_light = Path("light.png")
    logo_dark = Path("dark.png")
    selected_logo = logo_dark if st.session_state.dark_mode else logo_light
    if selected_logo.exists():
        st.image(str(selected_logo), width=500)
    else:
        # Fallback texte si l'image n'existe pas
        st.markdown("## 💰 Finance Tracker")
    st.markdown("---")
    
    # Navigation
    st.markdown("### 📊 Dashboard")
    st.markdown("### 📈 Spreadsheet")
    st.markdown("---")
    
    # Upload du fichier CSV
    st.subheader("⚙️ Configuration")
    uploaded_file = st.file_uploader(
        "📂 Charger un fichier CSV",
        type=['csv'],
        help="Format: CSV avec séparateur ';'"
    )
    
    # Chemin par défaut
    default_filepath = "Dataset.csv"
    
    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            filepath = tmp_file.name
        st.success("✅ Fichier chargé !")
    else:
        if Path(default_filepath).exists():
            filepath = default_filepath
        else:
            filepath = None

# ============================================================================
# CHARGEMENT DES DONNÉES
# ============================================================================

if filepath is None:
    st.warning("⚠️ Veuillez charger un fichier CSV")
    st.stop()

try:
    with st.spinner("🔄 Chargement des données..."):
        df = load_and_prepare_data(filepath)
    
    if df.empty:
        st.error("❌ Le fichier ne contient pas de données valides.")
        st.stop()
    
    # Informations dans la sidebar
    with st.sidebar:
        st.success(f"✅ {len(df)} transactions")
        st.caption(f"📅 {df['Date'].min().strftime('%d/%m/%Y')} → {df['Date'].max().strftime('%d/%m/%Y')}")
        
        st.markdown("---")
        
        # Sélection du mois (Navigation mensuelle comme dans le prototype)
        st.subheader("📅 Navigation Mensuelle")
        
        # Extraction des mois disponibles
        df['Year_Month'] = df['Date'].dt.to_period('M')
        available_months = sorted(df['Year_Month'].unique(), reverse=True)
        
        if len(available_months) > 0:
            month_options = [f"{m.strftime('%B %Y')}" for m in available_months]
            
            # Sélection du mois (dernier mois par défaut)
            selected_month_str = st.selectbox(
                "Sélectionner un mois",
                month_options,
                index=0
            )
            
            # Trouver le mois correspondant
            selected_month = available_months[month_options.index(selected_month_str)]
            
            # Filtrer les données pour le mois sélectionné
            filtered_df = df[df['Year_Month'] == selected_month].copy()
        else:
            filtered_df = df.copy()
            selected_month = None
        
        # Filtres additionnels
        st.markdown("---")
        st.subheader("🔍 Filtres Additionnels")
        
        # Filtre par catégorie
        all_categories = sorted(df['Category'].unique().tolist())
        selected_categories = st.multiselect(
            "📂 Catégories",
            options=all_categories,
            default=all_categories
        )
        
        if selected_categories:
            filtered_df = filtered_df[filtered_df['Category'].isin(selected_categories)]
        
        st.caption(f"**{len(filtered_df)}** transactions affichées")

except Exception as e:
    st.error(f"❌ Erreur: {str(e)}")
    st.stop()

# ============================================================================
# ENTRAÎNEMENT DES MODÈLES ML (sur toutes les données)
# ============================================================================

with st.spinner("🤖 Entraînement ML..."):
    predictor, detector, ml_metrics = train_all_models(df)
    predictions = predictor.predict_future(months_ahead=6)
    df_with_anomalies = detector.detect_anomalies(df)
    filtered_df_anomalies = detector.detect_anomalies(filtered_df)

# Calcul des statistiques
summary = get_data_summary(filtered_df)
summary_all = get_data_summary(df)

# ============================================================================
# HEADER PRINCIPAL
# ============================================================================

col_title, col_date, col_toggle = st.columns([3, 2, 1])

with col_title:
    st.title("Personal Finance Tracker")
    if selected_month:
        st.markdown(f"### Available Balance - {selected_month.strftime('%B %Y')}")
    else:
        st.markdown("### Available Balance")

with col_date:
    st.markdown(f"<div style='text-align: right; padding-top: 20px;'>{datetime.now().strftime('%A, %B %d, %Y')}</div>", unsafe_allow_html=True)

with col_toggle:
    mode_label = "🌙 Dark" if st.session_state.dark_mode else "☀️ Light"
    if st.button(mode_label, key="mode_toggle"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# Solde disponible (grand)
st.markdown(f"<h1 style='font-size: 3.5rem; color: #06D998; margin: 0;'>{format_currency(summary['solde'])}</h1>", unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# SECTION 1: RÉSUMÉ BUDGÉTAIRE MENSUEL (Nouveau - inspiré du prototype)
# ============================================================================

st.header("📊 Résumé Budgétaire du Mois")

col1, col2, col3, col4 = st.columns(4)

with col1:
    render_kpi_card(
        title="Total Net Worth",
        value=format_currency(summary['solde']),
        icon="💰",
        card_type="revenus" if summary['solde'] >= 0 else "depenses",
        subtitle=f"Solde du mois"
    )

with col2:
    render_kpi_card(
        title="Revenus",
        value=format_currency(summary['total_revenus']),
        icon="💵",
        card_type="revenus",
        subtitle=f"{summary['nombre_revenus']} transactions"
    )

with col3:
    render_kpi_card(
        title="Dépenses",
        value=format_currency(summary['total_depenses']),
        icon="💳",
        card_type="depenses",
        subtitle=f"{summary['nombre_depenses']} transactions"
    )

with col4:
    # Taux d'épargne
    taux_epargne = (summary['solde'] / summary['total_revenus'] * 100) if summary['total_revenus'] > 0 else 0
    render_kpi_card(
        title="Taux d'Épargne",
        value=f"{taux_epargne:.1f}%",
        icon="📈",
        card_type="revenus" if taux_epargne > 20 else "neutral",
        subtitle="Économies ce mois"
    )

st.markdown("---")

# ============================================================================
# SECTION 2: INCOME SOURCES & SPENDINGS (comme dans le prototype)
# ============================================================================

col_left, col_center, col_right = st.columns([1, 2, 1])

with col_left:
    st.subheader("💵 Income Source")
    
    # Top sources de revenus du mois
    revenus_df = filtered_df[filtered_df['Amount'] > 0].copy()
    if not revenus_df.empty:
        income_by_cat = revenus_df.groupby('Category')['Amount'].sum().sort_values(ascending=False).head(4)
        
        for category, amount in income_by_cat.items():
            st.markdown(f"""
            <div style='background: rgba(6, 217, 152, 0.1); padding: 10px; border-radius: 8px; margin-bottom: 10px;'>
                <div style='font-size: 0.9rem; color: #06D998;'>{category}</div>
                <div style='font-size: 1.2rem; font-weight: bold;'>{format_currency(amount)}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Aucun revenu ce mois")

with col_center:
    st.subheader("📈 Income & Expenses")
    
    # Graphique Income vs Expenses (comme dans le prototype avec les courbes)
    fig_income_expense = plot_income_vs_expenses_timeline(df, dark_mode=st.session_state.dark_mode)
    st.plotly_chart(fig_income_expense, width='stretch')

with col_right:
    st.subheader("💎 Assets")
    
    # Donut chart des catégories de dépenses (comme dans le prototype)
    st.markdown(f"""
    <div style='text-align: center; margin: 20px 0;'>
        <div style='font-size: 2rem; font-weight: bold; color: #06D998;'>{format_currency(summary['total_depenses'])}</div>
        <div style='font-size: 0.9rem; color: #7D7A8D;'>Total Dépenses</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Top 3 catégories de dépenses
    depenses_df = filtered_df[filtered_df['Amount'] < 0].copy()
    if not depenses_df.empty:
        top_expenses = depenses_df.groupby('Category')['Amount'].sum().abs().sort_values(ascending=False).head(3)
        
        colors = ['#EA6044', '#F0671F', '#06D998']
        for idx, (category, amount) in enumerate(top_expenses.items()):
            percentage = (amount / summary['total_depenses'] * 100) if summary['total_depenses'] > 0 else 0
            st.markdown(f"""
            <div style='background: rgba({int(colors[idx][1:3], 16)}, {int(colors[idx][3:5], 16)}, {int(colors[idx][5:7], 16)}, 0.1); padding: 8px; border-radius: 6px; margin-bottom: 8px;'>
                <div style='font-size: 0.85rem;'>{category}</div>
                <div style='font-size: 1.1rem; font-weight: bold;'>{format_currency(amount)}</div>
                <div style='font-size: 0.75rem; color: #7D7A8D;'>{percentage:.1f}%</div>
            </div>
            """, unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# SECTION 3: NOTIFICATIONS & INCOME GOAL (comme dans le prototype)
# ============================================================================

col_notif, col_goal = st.columns([1, 1])

with col_notif:
    st.subheader("🔔 Notifications")
    
    # Détection d'anomalies du mois
    anomalies_month = filtered_df_anomalies[filtered_df_anomalies['is_anomaly'] == True]
    
    if not anomalies_month.empty:
        st.warning(f"⚠️ {len(anomalies_month)} transactions anormales détectées ce mois")
        
        for _, row in anomalies_month.head(3).iterrows():
            st.markdown(f"""
            <div style='background: rgba(234, 96, 68, 0.1); padding: 10px; border-radius: 8px; margin-bottom: 10px; border-left: 3px solid #EA6044;'>
                <div style='font-size: 0.85rem; color: #EA6044; font-weight: bold;'>Dépense Anormale</div>
                <div style='font-size: 0.9rem;'>{row['Description']}</div>
                <div style='font-size: 1.1rem; font-weight: bold;'>{format_currency(abs(row['Amount']))}</div>
                <div style='font-size: 0.75rem; color: #7D7A8D;'>{row['Date'].strftime('%d/%m/%Y')} - {row['Category']}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("✅ Aucune anomalie détectée ce mois")
    
    # Factures à payer (exemple)
    st.markdown("""
    <div style='background: rgba(93, 38, 182, 0.1); padding: 10px; border-radius: 8px; margin-top: 10px;'>
        <div style='font-size: 0.85rem; color: #5D26B6;'>💡 Astuce</div>
        <div style='font-size: 0.9rem; margin-top: 5px;'>Vous avez économisé {taux_epargne:.1f}% de vos revenus ce mois !</div>
    </div>
    """.format(taux_epargne=taux_epargne), unsafe_allow_html=True)

with col_goal:
    st.subheader("🎯 Income Goal")
    
    # Objectif de revenus (exemple: basé sur la moyenne des derniers mois)
    if len(available_months) > 1:
        avg_income = df[df['Amount'] > 0].groupby('Year_Month')['Amount'].sum().mean()
        current_income = summary['total_revenus']
        goal_percentage = (current_income / avg_income * 100) if avg_income > 0 else 0
        
        st.markdown(f"""
        <div style='margin: 20px 0;'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 10px;'>
                <span style='font-size: 0.9rem;'>Objectif: {format_currency(avg_income)}</span>
                <span style='font-size: 0.9rem; font-weight: bold;'>{goal_percentage:.1f}%</span>
            </div>
            <div style='background: rgba(125, 122, 141, 0.2); height: 24px; border-radius: 12px; overflow: hidden;'>
                <div style='background: linear-gradient(90deg, #06D998 0%, #5D26B6 100%); height: 100%; width: {min(goal_percentage, 100)}%; transition: width 0.3s;'></div>
            </div>
            <div style='text-align: center; margin-top: 10px; font-size: 1.5rem; font-weight: bold; color: #06D998;'>
                {format_currency(current_income)} / {format_currency(avg_income)}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Besoin de plus de données pour calculer l'objectif")
    
    # Prévision pour le mois prochain
    if not predictions.empty and predictor.last_date:
        next_month_pred = predictions.iloc[0]['Predicted_Expense']
        st.markdown(f"""
        <div style='background: rgba(6, 217, 152, 0.1); padding: 15px; border-radius: 8px; margin-top: 15px;'>
            <div style='font-size: 0.85rem; color: #06D998; margin-bottom: 5px;'>📊 Prévision Mois Prochain</div>
            <div style='font-size: 1.3rem; font-weight: bold;'>{format_currency(next_month_pred)}</div>
            <div style='font-size: 0.75rem; color: #7D7A8D; margin-top: 5px;'>Dépenses prévues (ML)</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# SECTION 4: GRAPHIQUES DÉTAILLÉS
# ============================================================================

st.header("📈 Analyses Détaillées")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Évolution", "🌞 Catégories", "📅 Patterns", "🔍 Anomalies"])

with tab1:
    st.subheader("Évolution du Solde avec Prédictions ML")
    fig_balance = plot_balance_evolution_with_prediction(df, predictions, dark_mode=st.session_state.dark_mode)
    st.plotly_chart(fig_balance, width='stretch')
    
    if predictor.last_date and not predictions.empty:
        st.info(f"📅 Prédictions à partir de **{predictor.last_date.strftime('%d/%m/%Y')}** jusqu'à **{predictions['Date'].max().strftime('%d/%m/%Y')}**")

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Hiérarchie des Catégories")
        fig_sunburst = plot_sunburst_category_hierarchy(filtered_df, dark_mode=st.session_state.dark_mode)
        st.plotly_chart(fig_sunburst, width='stretch')
    
    with col2:
        st.subheader("Dépenses par Catégorie")
        fig_expenses = plot_expenses_by_category_bar(filtered_df, dark_mode=st.session_state.dark_mode)
        st.plotly_chart(fig_expenses, width='stretch')

with tab3:
    st.subheader("Dépenses par Jour de Semaine")
    fig_weekday = plot_spending_by_weekday(filtered_df, dark_mode=st.session_state.dark_mode)
    st.plotly_chart(fig_weekday, width='stretch')

with tab4:
    st.subheader("Détection d'Anomalies")
    
    anomalies_all = df_with_anomalies[df_with_anomalies['is_anomaly'] == True]
    
    if not anomalies_all.empty:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig_anomalies = plot_anomalies_scatter(df_with_anomalies, dark_mode=st.session_state.dark_mode)
            st.plotly_chart(fig_anomalies, width='stretch')
        
        with col2:
            st.markdown(f"### ⚠️ {len(anomalies_all)} Anomalies")
            st.markdown("Les anomalies sont détectées en fonction de:")
            st.markdown("- **Montant** inhabituel")
            st.markdown("- **Jour de la semaine** atypique")
            st.markdown("- **Catégorie** contextuelle")
            
            st.markdown("#### 🔥 Top 5 Anomalies")
            top_anomalies = anomalies_all.nlargest(5, 'Amount', keep='all')[
                ['Date', 'Description', 'Amount', 'Category']
            ].copy()
            top_anomalies['Date'] = top_anomalies['Date'].dt.strftime('%d/%m/%Y')
            top_anomalies['Amount'] = top_anomalies['Amount'].apply(lambda x: format_currency(abs(x)))
            st.dataframe(top_anomalies, width='stretch', hide_index=True)
    else:
        st.success("✅ Aucune anomalie détectée !")

st.markdown("---")

# ============================================================================
# SECTION 5: DÉTAILS DES TRANSACTIONS
# ============================================================================

st.header("📋 Détails des Transactions du Mois")

col1, col2 = st.columns([3, 1])

with col1:
    show_anomalies_only = st.checkbox("🔍 Afficher uniquement les anomalies", value=False)

with col2:
    limit = st.selectbox("📊 Lignes", [25, 50, 100, "Tout"], index=0)

# Préparation du tableau
display_df = filtered_df_anomalies.copy()
display_df['Date'] = display_df['Date'].dt.strftime('%d/%m/%Y')
display_df['Amount_Display'] = display_df['Amount'].apply(lambda x: format_currency(x))

columns_to_display = ['Date', 'Description', 'Category', 'Amount_Display', 'Weekday']

if 'is_anomaly' in display_df.columns:
    display_df['Status'] = display_df['is_anomaly'].apply(lambda x: '⚠️ Anomalie' if x else '✓ Normal')
    columns_to_display.insert(0, 'Status')

rename_dict = {
    'Status': 'Statut',
    'Date': 'Date',
    'Description': 'Description',
    'Category': 'Catégorie',
    'Amount_Display': 'Montant',
    'Weekday': 'Jour'
}

display_df = display_df[columns_to_display].rename(columns=rename_dict)

if show_anomalies_only and 'Statut' in display_df.columns:
    display_df = display_df[display_df['Statut'] == '⚠️ Anomalie']

if limit != "Tout":
    display_df = display_df.head(limit)

st.dataframe(display_df, width='stretch', hide_index=True)
st.caption(f"**{len(display_df)}** transactions affichées")

# Footer
render_footer()
