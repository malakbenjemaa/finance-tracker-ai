"""
Module d'utilitaires pour le formatage et le style.
Gère le formatage des devises et l'injection CSS.
"""
import streamlit as st
from typing import Optional


def format_currency(amount: float, currency: str = "€") -> str:
    """
    Formate un montant en devise avec séparateurs de milliers.
    
    Args:
        amount: Montant à formater
        currency: Symbole de la devise (par défaut €)
        
    Returns:
        String formatée (ex: "1 234,56 €")
    """
    if amount is None:
        return f"0,00 {currency}"
    
    # Formatage avec séparateur de milliers et 2 décimales
    formatted = f"{amount:,.2f}".replace(",", " ").replace(".", ",")
    return f"{formatted} {currency}"


def inject_custom_css():
    """
    Injecte le CSS personnalisé pour le style FinTech moderne.
    """
    css = """
    <style>
        /* Style général */
        .main {
            padding-top: 2rem;
        }
        
        /* Cards pour les KPIs */
        .kpi-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1), 0 1px 3px rgba(0, 0, 0, 0.08);
            color: white;
            margin-bottom: 1rem;
            transition: transform 0.2s ease-in-out;
        }
        
        .kpi-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 12px rgba(0, 0, 0, 0.15), 0 2px 4px rgba(0, 0, 0, 0.1);
        }
        
        .kpi-card.revenus {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        }
        
        .kpi-card.depenses {
            background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%);
        }
        
        .kpi-card.solde {
            background: linear-gradient(135deg, #3B82F6 0%, #2563EB 100%);
        }
        
        .kpi-card.neutre {
            background: linear-gradient(135deg, #6B7280 0%, #4B5563 100%);
        }
        
        .kpi-title {
            font-size: 0.875rem;
            font-weight: 500;
            opacity: 0.9;
            margin-bottom: 0.5rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .kpi-value {
            font-size: 2rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.2;
        }
        
        /* Sidebar styling */
        .css-1d391kg {
            padding-top: 2rem;
        }
        
        /* Titre principal */
        h1 {
            color: #1F2937;
            font-weight: 700;
            margin-bottom: 1rem;
        }
        
        /* Graphiques */
        .stPlotlyChart {
            background-color: white;
            border-radius: 8px;
            padding: 1rem;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }
        
        /* Boutons et widgets */
        .stButton>button {
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.2s ease-in-out;
        }
        
        .stButton>button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        /* Métriques Streamlit */
        [data-testid="stMetricValue"] {
            font-size: 2rem;
        }
        
        /* Amélioration de la sidebar */
        .css-1lcbmhc .css-1outpf7 {
            padding-top: 2rem;
        }
        
        /* Section de graphiques */
        .chart-container {
            margin-top: 2rem;
            margin-bottom: 2rem;
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_kpi_card(title: str, value: str, card_type: str = "neutre"):
    """
    Rend une carte KPI stylisée.
    
    Args:
        title: Titre de la carte
        value: Valeur à afficher
        card_type: Type de carte ('revenus', 'depenses', 'solde', 'neutre')
    """
    st.markdown(
        f"""
        <div class="kpi-card {card_type}">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def get_color_for_value(value: float, threshold: float = 0) -> str:
    """
    Retourne une couleur selon la valeur (vert si positif, rouge si négatif).
    
    Args:
        value: Valeur à évaluer
        threshold: Seuil pour déterminer positif/négatif
        
    Returns:
        Code couleur hexadécimal
    """
    if value >= threshold:
        return "#10B981"  # Vert
    else:
        return "#EF4444"  # Rouge
