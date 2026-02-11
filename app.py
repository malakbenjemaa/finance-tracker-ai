"""
Financial Budget Tracker - Dashboard interactif pour le suivi financier.
Point d'entrée principal de l'application Streamlit.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date
from pathlib import Path
import tempfile
import os
import numpy as np
from sklearn.linear_model import LinearRegression

from src.utils import inject_custom_css, format_currency, render_kpi_card


def calculate_kpis_custom(df: pd.DataFrame):
    """
    Calcule les KPIs avec les colonnes en majuscules.
    """
    if df.empty:
        return {
            'total_revenus': 0.0,
            'total_depenses': 0.0,
            'solde': 0.0,
            'nombre_transactions': 0,
            'moyenne_depenses': 0.0,
            'moyenne_revenus': 0.0
        }
    
    # Séparation revenus (montants positifs) et dépenses (montants négatifs)
    revenus = df[df['Montant'] > 0]['Montant'].sum()
    depenses = abs(df[df['Montant'] < 0]['Montant'].sum())
    
    # Calculs des moyennes
    depenses_df = df[df['Montant'] < 0]
    revenus_df = df[df['Montant'] > 0]
    
    moyenne_depenses = depenses_df['Montant'].abs().mean() if len(depenses_df) > 0 else 0.0
    moyenne_revenus = revenus_df['Montant'].mean() if len(revenus_df) > 0 else 0.0
    
    return {
        'total_revenus': float(revenus),
        'total_depenses': float(depenses),
        'solde': float(revenus - depenses),
        'nombre_transactions': len(df),
        'moyenne_depenses': float(moyenne_depenses),
        'moyenne_revenus': float(moyenne_revenus)
    }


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

# Fonction de chargement des données avec mapping spécifique
@st.cache_data
def load_data_custom(filepath: str) -> pd.DataFrame:
    """
    Charge et nettoie les données avec mapping spécifique.
    Gère l'encodage ISO-8859-1 pour les caractères accentués.
    """
    try:
        # Lecture du CSV avec séparateur point-virgule et encodage ISO-8859-1
        # pour gérer les caractères accentués (é, è, etc.)
        # Utilisation de l'encodage ISO-8859-1 (latin1) au lieu de utf-8
        df = pd.read_csv(
            filepath,
            sep=';',
            encoding='ISO-8859-1',  # Gère les caractères accentués
            engine='python'  # Plus robuste pour gérer les lignes problématiques
        )
        
        if df.empty:
            raise ValueError("Le fichier CSV est vide")
        
        # Normalisation des noms de colonnes
        df.columns = df.columns.str.strip()
        
        # Mapping spécifique basé sur les colonnes exactes du CSV
        # Colonnes attendues: Date, Description, Category, Sub-category, Amount
        rename_dict = {}
        for col in df.columns:
            col_stripped = col.strip()
            col_lower = col_stripped.lower()
            
            if col_stripped == 'Date' or 'date' in col_lower:
                rename_dict[col] = 'Date'
            elif col_stripped == 'Description' or 'description' in col_lower:
                rename_dict[col] = 'Description'
            elif col_stripped == 'Category' or col_lower == 'category':
                rename_dict[col] = 'Categorie'
            elif col_stripped == 'Sub-category' or 'sub-category' in col_lower or 'subcategory' in col_lower:
                rename_dict[col] = 'Sous_Categorie'
            elif col_stripped == 'Amount' or 'amount' in col_lower or 'montant' in col_lower:
                rename_dict[col] = 'Montant'
        
        df = df.rename(columns=rename_dict)
        
        # Vérification des colonnes requises
        required_cols = ['Date', 'Description', 'Categorie', 'Montant']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(
                f"Colonnes manquantes: {missing_cols}. "
                f"Colonnes disponibles: {list(df.columns)}"
            )
        
        # Conversion de la colonne Date en datetime (format US MM/DD/YY)
        # Le format du CSV est M/D/YY ou MM/DD/YY (ex: 1/4/21 ou 01/04/21)
        df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%y', errors='coerce')
        
        # Si le format strict échoue, essai avec format flexible (format US)
        if df['Date'].isna().any():
            # Réessai avec format flexible pour gérer les variations (dayfirst=False = format US)
            mask_na = df['Date'].isna()
            df.loc[mask_na, 'Date'] = pd.to_datetime(
                df.loc[mask_na, 'Date'], 
                errors='coerce',
                dayfirst=False  # Format US MM/DD/YY
            )
        
        # Suppression des lignes avec dates invalides (sans faire planter l'app)
        initial_count = len(df)
        df = df.dropna(subset=['Date']).copy()
        if len(df) < initial_count:
            st.warning(f"⚠️ {initial_count - len(df)} ligne(s) avec date invalide ont été ignorée(s).")
        
        # Conversion du montant en numérique
        # La colonne 'Amount' peut contenir des virgules comme séparateur décimal
        # Vérification du type avant traitement
        if df['Montant'].dtype == 'object':
            # Conversion en string pour traitement si c'est un objet
            df['Montant'] = df['Montant'].astype(str)
            
            # Remplacement de la virgule par un point pour les décimales (ex: "12,50" -> "12.50")
            df['Montant'] = df['Montant'].str.replace(',', '.', regex=False)
            
            # Suppression des espaces
            df['Montant'] = df['Montant'].str.replace(' ', '', regex=False)
            
            # Suppression des caractères non numériques sauf le signe moins et le point
            df['Montant'] = df['Montant'].str.replace(r'[^\d\.\-]', '', regex=True)
        
        # Conversion en float avec gestion des erreurs
        df['Montant'] = pd.to_numeric(df['Montant'], errors='coerce')
        
        # Suppression des lignes avec montants invalides (sans faire planter l'app)
        initial_count = len(df)
        df = df.dropna(subset=['Montant']).copy()
        if len(df) < initial_count:
            st.warning(f"⚠️ {initial_count - len(df)} ligne(s) avec montant invalide ont été ignorée(s).")
        
        # Vérification que Montant est bien numérique
        if df['Montant'].dtype not in ['float64', 'int64']:
            df['Montant'] = pd.to_numeric(df['Montant'], errors='coerce')
        
        # Nettoyage des colonnes texte avec gestion des valeurs NaN
        df['Description'] = df['Description'].fillna('').astype(str).str.strip()
        df['Categorie'] = df['Categorie'].fillna('').astype(str).str.strip()
        
        # Suppression des lignes avec Description ou Categorie vides
        initial_count = len(df)
        df = df[(df['Description'] != '') & (df['Categorie'] != '')].copy()
        if len(df) < initial_count:
            st.warning(f"⚠️ {initial_count - len(df)} ligne(s) avec description ou catégorie vide ont été ignorée(s).")
        
        # Gestion de Sous_Categorie si elle existe
        if 'Sous_Categorie' in df.columns:
            df['Sous_Categorie'] = df['Sous_Categorie'].fillna('').astype(str).str.strip()
            df['Sous_Categorie'] = df['Sous_Categorie'].replace(['nan', 'None', 'NaN'], '')
        else:
            df['Sous_Categorie'] = ''
        
        # Tri par date (plus récent en premier)
        df = df.sort_values('Date', ascending=False).reset_index(drop=True)
        
        if df.empty:
            raise ValueError("Aucune donnée valide après nettoyage")
        
        return df
        
    except FileNotFoundError:
        st.error(f"❌ Fichier non trouvé: {filepath}")
        raise
    except pd.errors.EmptyDataError:
        st.error("❌ Le fichier CSV est vide")
        raise ValueError("Fichier CSV vide")
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement: {str(e)}")
        raise


def filter_data_custom(
    df: pd.DataFrame,
    date_range=None,
    categories=None
) -> pd.DataFrame:
    """
    Filtre le DataFrame selon la plage de dates et les catégories.
    """
    filtered_df = df.copy()
    
    # Filtre par date
    if date_range is not None and isinstance(date_range, tuple) and len(date_range) == 2:
        date_debut, date_fin = date_range
        if date_debut is not None:
            filtered_df = filtered_df[filtered_df['Date'] >= pd.Timestamp(date_debut)]
        if date_fin is not None:
            filtered_df = filtered_df[filtered_df['Date'] <= pd.Timestamp(date_fin)]
    
    # Filtre par catégories
    if categories is not None and len(categories) > 0:
        filtered_df = filtered_df[filtered_df['Categorie'].isin(categories)]
    
    return filtered_df


def plot_balance_evolution(df: pd.DataFrame):
    """
    Génère un graphique d'évolution du solde cumulé
    et une prévision linéaire sur les prochains mois.
    """
    if df.empty:
        fig = px.line(x=[], y=[], title="Évolution du Solde")
        fig.update_layout(height=400)
        return fig, 0.0

    # Agrégation par mois pour lisser la tendance
    trend_df = df.copy()
    trend_df = trend_df.sort_values("Date", ascending=True)
    trend_df["Mois"] = trend_df["Date"].dt.to_period("M").dt.to_timestamp("M")

    monthly = (
        trend_df.groupby("Mois", as_index=False)["Montant"]
        .sum()
        .sort_values("Mois")
        .reset_index(drop=True)
    )
    monthly["Solde_Cumule"] = monthly["Montant"].cumsum()

    # Préparation des données pour la régression linéaire
    X = monthly["Mois"].map(datetime.toordinal).to_numpy().reshape(-1, 1)
    y = monthly["Solde_Cumule"].to_numpy()

    future_months = pd.DatetimeIndex([])
    y_future = np.array([])

    if len(monthly) >= 2:
        model = LinearRegression()
        model.fit(X, y)

        # Prévision sur les 6 prochains mois calendaires
        last_month = monthly["Mois"].max()
        future_months = pd.date_range(
            last_month + pd.offsets.MonthEnd(1),
            periods=6,
            freq="M",
        )
        X_future = future_months.map(datetime.toordinal).to_numpy().reshape(-1, 1)
        y_future = model.predict(X_future)

    # Courbe historique
    fig = px.line(
        monthly,
        x="Mois",
        y="Solde_Cumule",
        title="Évolution du Solde Cumulé (Historique & Prévision)",
        labels={"Mois": "Mois", "Solde_Cumule": "Solde (€)"},
    )
    
    # Mise à jour de la couleur de la ligne historique
    fig.update_traces(
        line=dict(color='#4ECDC4', width=3),
        selector=dict(mode='lines')
    )

    # Ajout de la courbe de prévision (si disponible)
    if len(future_months) > 0:
        fig.add_scatter(
            x=future_months,
            y=y_future,
            mode="lines",
            name="Prévision (6 mois)",
            line=dict(color="#FF6B6B", dash="dash", width=3),
        )

    fig.update_layout(
        height=450,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=12, color="#FFFFFF"),
        title=dict(
            font=dict(size=16, color="#FFFFFF"),
            x=0.02,
            xanchor='left',
            pad=dict(b=10)
        ),
        margin=dict(l=70, r=50, t=80, b=60),
        xaxis=dict(
            gridcolor="rgba(255,255,255,0.1)",
            color="#FFFFFF",
            showgrid=True,
            zeroline=False
        ),
        yaxis=dict(
            gridcolor="rgba(255,255,255,0.1)",
            color="#FFFFFF",
            showgrid=True,
            zeroline=False
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0.5)",
            font=dict(color="#FFFFFF", size=11),
            bordercolor="rgba(255,255,255,0.2)",
            borderwidth=1
        )
    )

    # Solde prévu à l'horizon (dernier point prédit ou dernier solde connu)
    if len(y_future) > 0:
        solde_prevu = float(y_future[-1])
    else:
        solde_prevu = float(monthly["Solde_Cumule"].iloc[-1])

    return fig, solde_prevu


def plot_expenses_by_category_bar(df: pd.DataFrame):
    """
    Génère un graphique en barres horizontal des dépenses par catégorie.
    """
    depenses_df = df[df['Montant'] < 0].copy()
    
    if depenses_df.empty:
        fig = px.bar(x=[], y=[], title="Dépenses par Catégorie")
        fig.update_layout(height=400)
        return fig
    
    depenses_df['Montant_Abs'] = depenses_df['Montant'].abs()
    category_sum = depenses_df.groupby('Categorie')['Montant_Abs'].sum().reset_index()
    category_sum = category_sum.sort_values('Montant_Abs', ascending=True)
    
    fig = px.bar(
        category_sum,
        x='Montant_Abs',
        y='Categorie',
        orientation='h',
        title="Dépenses par Catégorie",
        labels={'Montant_Abs': 'Montant (€)', 'Categorie': 'Catégorie'},
        color='Montant_Abs',
        color_continuous_scale='Reds'
    )
    
    fig.update_layout(
        height=450,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Arial, sans-serif", size=12, color="#FFFFFF"),
        title=dict(
            font=dict(size=16, color="#FFFFFF"),
            x=0.02,
            xanchor='left',
            pad=dict(b=10)
        ),
        margin=dict(l=150, r=50, t=80, b=60),
        xaxis=dict(
            gridcolor='rgba(255,255,255,0.1)',
            color="#FFFFFF",
            showgrid=True,
            zeroline=False
        ),
        yaxis=dict(
            gridcolor='rgba(255,255,255,0.1)',
            color="#FFFFFF",
            automargin=True
        )
    )
    
    return fig


# Initialisation de filtered_df
filtered_df = None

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
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            filepath = tmp_file.name
    else:
        if Path(default_filepath).exists():
            filepath = default_filepath
        else:
            filepath = None
    
    # Chargement des données
    if filepath is not None:
        try:
            df = load_data_custom(filepath)
            
            if df.empty:
                st.warning("⚠️ Le fichier est vide ou ne contient pas de données valides.")
                st.stop()
            
            # Filtres de date
            st.subheader("📅 Période")
            min_date = df['Date'].min().date()
            max_date = df['Date'].max().date()
            
            date_range = st.date_input(
                "Sélectionner une plage de dates",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                help="Sélectionnez la période à analyser"
            )
            
            # Filtres de catégories
            st.subheader("📂 Catégories")
            all_categories = sorted(df['Categorie'].unique().tolist())
            selected_categories = st.multiselect(
                "Sélectionner les catégories",
                options=all_categories,
                default=all_categories,
                help="Choisissez les catégories à inclure dans l'analyse"
            )
            
            # Application des filtres
            filtered_df = filter_data_custom(df, date_range=date_range, categories=selected_categories)
            
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement: {str(e)}")
            st.info("💡 Assurez-vous que le fichier CSV respecte le format attendu:\n"
                   "- Séparateur: point-virgule (;)\n"
                   "- Décimales: virgule (,)\n"
                   "- Colonnes: Date, Description, Category, Sub-category, Amount\n"
                   "- Format date: MM/DD/YY")
            st.stop()
    else:
        st.info("👆 Veuillez charger un fichier CSV ou placer 'Dataset.csv' à la racine du projet.")
        st.stop()

# Corps principal de l'application
if filtered_df is not None and not filtered_df.empty:
    # Calcul des KPIs
    kpis = calculate_kpis_custom(filtered_df)
    
    # Affichage des KPIs en cards
    col1, col2, col3 = st.columns(3)
    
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
            "Solde Total",
            format_currency(kpis['solde']),
            "solde"
        )
    
    st.markdown("---")
    
    # Section des graphiques
    st.header("📊 Analyses Visuelles")
    
    # Graphique d'évolution du solde + prévision
    st.subheader("Évolution du Solde")
    fig_balance, solde_prevu_6_mois = plot_balance_evolution(filtered_df)
    st.plotly_chart(fig_balance, use_container_width=True)
    st.metric("Solde prévu dans 6 mois", format_currency(solde_prevu_6_mois))
    
    # Graphique des dépenses par catégorie
    st.subheader("Dépenses par Catégorie")
    fig_expenses = plot_expenses_by_category_bar(filtered_df)
    st.plotly_chart(fig_expenses, use_container_width=True)
    
    # Tableau des transactions
    st.markdown("---")
    st.subheader("📋 Détails des Transactions")
    
    # Préparation du tableau pour l'affichage
    display_df = filtered_df.copy()
    display_df['Date'] = pd.to_datetime(display_df['Date']).dt.strftime('%d/%m/%Y')
    display_df['Montant'] = display_df['Montant'].apply(lambda x: format_currency(x))
    
    # Renommage des colonnes pour l'affichage
    rename_dict = {
        'Date': 'Date',
        'Description': 'Description',
        'Montant': 'Montant'
    }
    
    # Ajout de Categorie si elle existe
    if 'Categorie' in display_df.columns:
        rename_dict['Categorie'] = 'Catégorie'
    
    # Ajout de Sous_Categorie si elle existe
    if 'Sous_Categorie' in display_df.columns:
        rename_dict['Sous_Categorie'] = 'Sous-Catégorie'
    
    display_df = display_df.rename(columns=rename_dict)
    
    # Sélection des colonnes à afficher (après renommage)
    columns_to_display = ['Date', 'Description', 'Montant']
    
    # Ajout de Catégorie si elle existe
    if 'Catégorie' in display_df.columns:
        columns_to_display.insert(2, 'Catégorie')
    
    # Ajout de Sous-Catégorie si elle existe et contient des données
    if 'Sous-Catégorie' in display_df.columns:
        # Vérifier si la colonne contient des valeurs non vides
        if display_df['Sous-Catégorie'].notna().any() and (display_df['Sous-Catégorie'] != '').any():
            # Insérer après Catégorie si elle existe, sinon après Description
            if 'Catégorie' in columns_to_display:
                cat_index = columns_to_display.index('Catégorie')
                columns_to_display.insert(cat_index + 1, 'Sous-Catégorie')
            else:
                desc_index = columns_to_display.index('Description')
                columns_to_display.insert(desc_index + 1, 'Sous-Catégorie')
    
    # Filtrer pour ne garder que les colonnes qui existent réellement
    columns_to_display = [col for col in columns_to_display if col in display_df.columns]
    
    st.dataframe(
        display_df[columns_to_display],
        use_container_width=True,
        hide_index=True
    )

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