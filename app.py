"""
Financial Budget Tracker - Dashboard interactif pour le suivi financier.
Point d'entrée principal de l'application Streamlit.
"""
import streamlit as st
import pandas as pd
from datetime import datetime, date
from pathlib import Path

from src.loader import load_data, filter_data
from src.analytics import calculate_kpis, plot_expenses_by_category, plot_revenue_by_category, plot_timeline
from src.utils import inject_custom_css, format_currency, render_kpi_card


# Configuration de la page
st.set_page_config(
    page_title="Financial Budget Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Injection du CSS personnalisé
inject_custom_css()

# Titre principal
st.title("💰 Financial Budget Tracker")
st.markdown("---")

# Sidebar pour les filtres
with st.sidebar:
    st.header("🔍 Filtres")
    
    # Upload du fichier CSV
    uploaded_file = st.file_uploader(
        "Charger un fichier CSV",
        type=['csv'],
        help="Format attendu: CSV avec séparateur ';' et décimales avec ','"
    )
    
    # Chemin par défaut si aucun fichier uploadé
    default_filepath = "Dataset.csv"
    
    # Détermination du fichier à utiliser
    if uploaded_file is not None:
        # Sauvegarde temporaire du fichier uploadé
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            filepath = tmp_file.name
    else:
        # Utilisation du fichier par défaut s'il existe
        if Path(default_filepath).exists():
            filepath = default_filepath
        else:
            filepath = None
    
    # Chargement des données
    if filepath is not None:
        try:
            df = load_data(filepath)
            
            if df.empty:
                st.warning("⚠️ Le fichier est vide ou ne contient pas de données valides.")
                st.stop()
            
            # Filtres de date
            st.subheader("📅 Période")
            min_date = df['date'].min().date()
            max_date = df['date'].max().date()
            
            date_range = st.date_input(
                "Sélectionner une plage de dates",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                help="Sélectionnez la période à analyser"
            )
            
            # Filtres de catégories
            st.subheader("📂 Catégories")
            all_categories = sorted(df['categorie'].unique().tolist())
            selected_categories = st.multiselect(
                "Sélectionner les catégories",
                options=all_categories,
                default=all_categories,
                help="Choisissez les catégories à inclure dans l'analyse"
            )
            
            # Application des filtres
            if isinstance(date_range, tuple) and len(date_range) == 2:
                filtered_df = filter_data(df, date_range=date_range, categories=selected_categories)
            else:
                filtered_df = filter_data(df, categories=selected_categories)
            
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement: {str(e)}")
            st.info("💡 Assurez-vous que le fichier CSV respecte le format attendu:\n"
                   "- Séparateur: point-virgule (;)\n"
                   "- Décimales: virgule (,)\n"
                   "- Colonnes: Date, Description, Categorie, Montant")
            st.stop()
    else:
            st.info("👆 Veuillez charger un fichier CSV ou placer 'Dataset.csv' à la racine du projet.")
        st.stop()

# Corps principal de l'application
if 'filtered_df' in locals() and not filtered_df.empty:
    # Calcul des KPIs
    kpis = calculate_kpis(filtered_df)
    
    # Affichage des KPIs en cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        render_kpi_card(
            "Total Revenus",
            format_currency(kpis['total_revenus']),
            "revenus"
        )
    
    with col2:
        render_kpi_card(
            "Total Dépenses",
            format_currency(kpis['total_depenses']),
            "depenses"
        )
    
    with col3:
        render_kpi_card(
            "Solde",
            format_currency(kpis['solde']),
            "solde"
        )
    
    with col4:
        render_kpi_card(
            "Transactions",
            f"{kpis['nombre_transactions']:,}",
            "neutre"
        )
    
    st.markdown("---")
    
    # Section des graphiques
    st.header("📊 Analyses Visuelles")
    
    # Graphique temporel
    st.subheader("Évolution dans le Temps")
    fig_timeline = plot_timeline(filtered_df)
    st.plotly_chart(fig_timeline, use_container_width=True)
    
    # Graphiques par catégorie
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Dépenses par Catégorie")
        fig_expenses = plot_expenses_by_category(filtered_df)
        st.plotly_chart(fig_expenses, use_container_width=True)
    
    with col2:
        st.subheader("Revenus par Catégorie")
        fig_revenue = plot_revenue_by_category(filtered_df)
        st.plotly_chart(fig_revenue, use_container_width=True)
    
    # Tableau des transactions récentes
    st.markdown("---")
    st.subheader("📋 Transactions Récentes")
    
    # Préparation du tableau pour l'affichage
    display_df = filtered_df.head(100).copy()
    display_df['date'] = pd.to_datetime(display_df['date']).dt.strftime('%d/%m/%Y')
    display_df['montant'] = display_df['montant'].apply(lambda x: format_currency(x))
    display_df = display_df.rename(columns={
        'date': 'Date',
        'description': 'Description',
        'categorie': 'Catégorie',
        'montant': 'Montant'
    })
    
    st.dataframe(
        display_df[['Date', 'Description', 'Catégorie', 'Montant']],
        use_container_width=True,
        hide_index=True
    )
    
    # Statistiques supplémentaires
    with st.expander("📈 Statistiques Détaillées"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Moyenne des Dépenses", format_currency(kpis['moyenne_depenses']))
            st.metric("Moyenne des Revenus", format_currency(kpis['moyenne_revenus']))
        
        with col2:
            if kpis['total_depenses'] > 0:
                ratio = (kpis['total_revenus'] / kpis['total_depenses']) * 100
                st.metric("Ratio Revenus/Dépenses", f"{ratio:.1f}%")
            
            if kpis['nombre_transactions'] > 0:
                avg_transaction = kpis['solde'] / kpis['nombre_transactions']
                st.metric("Transaction Moyenne", format_currency(avg_transaction))

else:
    st.warning("⚠️ Aucune donnée à afficher. Veuillez vérifier vos filtres ou charger un fichier.")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #6B7280; padding: 1rem;'>"
    "Financial Budget Tracker - Dashboard FinTech Moderne"
    "</div>",
    unsafe_allow_html=True
)
