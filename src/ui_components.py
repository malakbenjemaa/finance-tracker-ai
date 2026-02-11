"""
Module des composants UI réutilisables.
Gère le CSS personnalisé, les cartes KPI et les widgets.
"""
import streamlit as st
from typing import Optional


# Palette de couleurs
COLOR_PALETTE = {
    'primary': '#32316F',
    'secondary': '#0A0F27',
    'accent': '#06D998',
    'danger': '#EA6044',
    'warning': '#F0671F',
    'purple': '#5D26B6',
    'coral': '#E64156',
    'indigo': '#121833',
    'dark_bg': '#0C1026',
    'card_bg': '#1B1F3E',
    'text_light': '#C0B4B1',
    'text_white': '#FFFFFF',
    'gray': '#7D7A8D',
    'background': '#0A0F25'
}


def inject_custom_css(dark_mode: bool = True):
    """
    Injecte le CSS personnalisé avec support Dark/Light mode.
    """
    if dark_mode:
        css = f"""
        <style>
            /* Import Google Fonts */
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
            
            /* Reset et style global */
            * {{
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            }}
            
            /* Background principal */
            .stApp {{
                background: linear-gradient(135deg, {COLOR_PALETTE['dark_bg']} 0%, {COLOR_PALETTE['secondary']} 100%);
            }}
            
            /* Sidebar */
            [data-testid="stSidebar"] {{
                background: linear-gradient(180deg, {COLOR_PALETTE['card_bg']} 0%, {COLOR_PALETTE['indigo']} 100%);
                border-right: 1px solid {COLOR_PALETTE['gray']};
            }}
            
            [data-testid="stSidebar"] * {{
                color: {COLOR_PALETTE['text_white']} !important;
            }}
            
            /* Titres */
            h1, h2, h3, h4, h5, h6 {{
                color: {COLOR_PALETTE['text_white']} !important;
                font-weight: 700 !important;
            }}
            
            h1 {{
                font-size: 2.5rem !important;
                background: linear-gradient(90deg, {COLOR_PALETTE['accent']} 0%, {COLOR_PALETTE['purple']} 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }}
            
            /* Texte général */
            p, span, div {{
                color: {COLOR_PALETTE['text_light']} !important;
            }}
            
            /* Cards KPI personnalisées */
            .kpi-card {{
                padding: 1.75rem;
                border-radius: 16px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
                margin-bottom: 1.5rem;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                border: 1px solid rgba(255, 255, 255, 0.1);
                backdrop-filter: blur(10px);
            }}
            
            .kpi-card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 20px 40px rgba(0, 0, 0, 0.7);
                border-color: {COLOR_PALETTE['accent']};
            }}
            
            .kpi-card.revenus {{
                background: linear-gradient(135deg, {COLOR_PALETTE['accent']} 0%, #048A6F 100%);
            }}
            
            .kpi-card.depenses {{
                background: linear-gradient(135deg, {COLOR_PALETTE['danger']} 0%, {COLOR_PALETTE['coral']} 100%);
            }}
            
            .kpi-card.solde {{
                background: linear-gradient(135deg, {COLOR_PALETTE['primary']} 0%, {COLOR_PALETTE['purple']} 100%);
            }}
            
            .kpi-card.neutral {{
                background: linear-gradient(135deg, {COLOR_PALETTE['gray']} 0%, #5A5777 100%);
            }}
            
            .kpi-icon {{
                font-size: 2.5rem;
                margin-bottom: 0.5rem;
                opacity: 0.9;
            }}
            
            .kpi-title {{
                font-size: 0.85rem;
                font-weight: 600;
                opacity: 0.95;
                margin-bottom: 0.5rem;
                text-transform: uppercase;
                letter-spacing: 1px;
                color: {COLOR_PALETTE['text_white']} !important;
            }}
            
            .kpi-value {{
                font-size: 2.25rem;
                font-weight: 800;
                margin: 0;
                line-height: 1.2;
                color: {COLOR_PALETTE['text_white']} !important;
            }}
            
            .kpi-subtitle {{
                font-size: 0.75rem;
                opacity: 0.8;
                margin-top: 0.5rem;
                color: {COLOR_PALETTE['text_white']} !important;
            }}
            
            /* Boutons */
            .stButton>button {{
                border-radius: 12px;
                font-weight: 600;
                padding: 0.75rem 2rem;
                border: none;
                background: linear-gradient(135deg, {COLOR_PALETTE['accent']} 0%, {COLOR_PALETTE['primary']} 100%);
                color: white !important;
                transition: all 0.3s ease;
                box-shadow: 0 4px 15px rgba(6, 217, 152, 0.3);
            }}
            
            .stButton>button:hover {{
                transform: translateY(-2px);
                box-shadow: 0 8px 25px rgba(6, 217, 152, 0.5);
            }}
            
            /* Widgets */
            .stDateInput, .stSelectbox, .stMultiSelect {{
                background-color: {COLOR_PALETTE['card_bg']} !important;
                border-radius: 10px !important;
            }}
            
            /* Graphiques */
            .stPlotlyChart {{
                background-color: {COLOR_PALETTE['card_bg']} !important;
                border-radius: 16px !important;
                padding: 1rem !important;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4) !important;
                border: 1px solid rgba(255, 255, 255, 0.05) !important;
            }}
            
            /* Dataframe */
            [data-testid="stDataFrame"] {{
                background-color: {COLOR_PALETTE['card_bg']} !important;
                border-radius: 12px !important;
                border: 1px solid rgba(255, 255, 255, 0.1) !important;
            }}
            
            /* Metrics Streamlit */
            [data-testid="stMetricValue"] {{
                font-size: 2rem !important;
                font-weight: 700 !important;
                color: {COLOR_PALETTE['text_white']} !important;
            }}
            
            [data-testid="stMetricLabel"] {{
                color: {COLOR_PALETTE['text_light']} !important;
            }}
            
            /* Footer fixe */
            .footer {{
                position: fixed;
                bottom: 0;
                left: 0;
                right: 0;
                background: linear-gradient(90deg, {COLOR_PALETTE['dark_bg']} 0%, {COLOR_PALETTE['indigo']} 100%);
                color: {COLOR_PALETTE['text_light']};
                text-align: center;
                padding: 1rem;
                font-size: 0.85rem;
                border-top: 1px solid rgba(255, 255, 255, 0.1);
                z-index: 999;
                backdrop-filter: blur(10px);
            }}
            
            .footer a {{
                color: {COLOR_PALETTE['accent']};
                text-decoration: none;
                font-weight: 600;
            }}
            
            .footer a:hover {{
                text-decoration: underline;
            }}
            
            /* Masquer les éléments Streamlit par défaut */
            #MainMenu {{visibility: hidden;}}
            footer {{visibility: hidden;}}
            header {{visibility: hidden;}}
            
            /* Animations */
            @keyframes fadeInUp {{
                from {{
                    opacity: 0;
                    transform: translateY(20px);
                }}
                to {{
                    opacity: 1;
                    transform: translateY(0);
                }}
            }}
            
            .animated {{
                animation: fadeInUp 0.6s ease-out;
            }}
            
            /* Scrollbar personnalisée */
            ::-webkit-scrollbar {{
                width: 10px;
                height: 10px;
            }}
            
            ::-webkit-scrollbar-track {{
                background: {COLOR_PALETTE['dark_bg']};
            }}
            
            ::-webkit-scrollbar-thumb {{
                background: {COLOR_PALETTE['primary']};
                border-radius: 5px;
            }}
            
            ::-webkit-scrollbar-thumb:hover {{
                background: {COLOR_PALETTE['accent']};
            }}
            
            /* Badge */
            .badge {{
                display: inline-block;
                padding: 0.35rem 0.75rem;
                border-radius: 20px;
                font-size: 0.75rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            
            .badge-success {{
                background: {COLOR_PALETTE['accent']};
                color: white;
            }}
            
            .badge-danger {{
                background: {COLOR_PALETTE['danger']};
                color: white;
            }}
            
            .badge-warning {{
                background: {COLOR_PALETTE['warning']};
                color: white;
            }}
        </style>
        """
    else:
        # Light mode CSS
        css = """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
            
            * {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            }
            
            .stApp {
                background: linear-gradient(135deg, #F9FAFB 0%, #FFFFFF 100%);
            }
            
            h1 {
                color: #1F2937 !important;
                font-weight: 700 !important;
            }
            
            .kpi-card {
                padding: 1.75rem;
                border-radius: 16px;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
                margin-bottom: 1.5rem;
                transition: all 0.3s ease;
            }
            
            .kpi-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 8px 30px rgba(0, 0, 0, 0.15);
            }
            
            .footer {
                position: fixed;
                bottom: 0;
                left: 0;
                right: 0;
                background: #FFFFFF;
                color: #6B7280;
                text-align: center;
                padding: 1rem;
                font-size: 0.85rem;
                border-top: 1px solid #E5E7EB;
                z-index: 999;
            }
            
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
        </style>
        """
    
    st.markdown(css, unsafe_allow_html=True)


def render_kpi_card(
    title: str,
    value: str,
    icon: str = "💰",
    card_type: str = "neutral",
    subtitle: Optional[str] = None
):
    """
    Affiche une carte KPI stylisée.
    
    Args:
        title: Titre de la carte
        value: Valeur principale
        icon: Emoji/icône
        card_type: Type ('revenus', 'depenses', 'solde', 'neutral')
        subtitle: Texte secondaire optionnel
    """
    subtitle_html = f'<div class="kpi-subtitle">{subtitle}</div>' if subtitle else ''
    
    html = f"""
    <div class="kpi-card {card_type} animated">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        {subtitle_html}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_footer():
    """
    Affiche le footer fixe en bas de page.
    """
    footer_html = """
    <div class="footer">
        © Copyright - All rights reserved | Financial Budget Tracker V2 | Powered by Machine Learning
    </div>
    """
    st.markdown(footer_html, unsafe_allow_html=True)


def render_badge(text: str, badge_type: str = "success"):
    """
    Affiche un badge stylisé.
    
    Args:
        text: Texte du badge
        badge_type: Type ('success', 'danger', 'warning')
    """
    return f'<span class="badge badge-{badge_type}">{text}</span>'


def format_currency(amount: float, currency: str = "Dt") -> str:
    """
    Formate un montant en devise.
    
    Args:
        amount: Montant à formater
        currency: Symbole de la devise
        
    Returns:
        String formatée
    """
    if amount is None:
        return f"0,00 {currency}"
    
    formatted = f"{amount:,.2f}".replace(",", " ").replace(".", ",")
    return f"{formatted} {currency}"


def render_ml_metrics_card(metrics: dict):
    """
    Affiche les métriques du modèle ML.
    """
    if 'predictor' in metrics and 'error' not in metrics['predictor']:
        pred_metrics = metrics['predictor']
        st.markdown(f"""
        <div class="kpi-card neutral animated">
            <div class="kpi-icon">🤖</div>
            <div class="kpi-title">Modèle de Prédiction</div>
            <div class="kpi-subtitle">
                Score Train: {pred_metrics['train_score']:.2%} | 
                Score Test: {pred_metrics['test_score']:.2%}<br>
                Échantillons: {pred_metrics['n_samples']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    if 'detector' in metrics and 'error' not in metrics['detector']:
        det_metrics = metrics['detector']
        st.markdown(f"""
        <div class="kpi-card neutral animated">
            <div class="kpi-icon">🔍</div>
            <div class="kpi-title">Détection d'Anomalies</div>
            <div class="kpi-subtitle">
                Anomalies détectées: {det_metrics['n_anomalies']} ({det_metrics['anomaly_rate']:.1f}%)<br>
                Échantillons analysés: {det_metrics['n_samples']}
            </div>
        </div>
        """, unsafe_allow_html=True)
