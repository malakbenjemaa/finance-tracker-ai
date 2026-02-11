"""
Module de visualisations interactives avec Plotly.
Génère des graphiques modernes avec la palette de couleurs spécifiée.
"""
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime


# Palette de couleurs FinTech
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

# Configuration de base pour tous les graphiques
def get_base_layout(title: str = "", height: int = 400, dark_mode: bool = True):
    """
    Retourne la configuration de layout de base pour les graphiques.
    """
    if dark_mode:
        return {
            'height': height,
            'title': {
                'text': title,
                'font': {'size': 20, 'color': COLOR_PALETTE['text_white'], 'family': 'Arial, sans-serif'}
            },
            'plot_bgcolor': COLOR_PALETTE['dark_bg'],
            'paper_bgcolor': COLOR_PALETTE['card_bg'],
            'font': {
                'family': 'Arial, sans-serif',
                'size': 12,
                'color': COLOR_PALETTE['text_white']
            },
            'xaxis': {
                'gridcolor': 'rgba(125, 122, 141, 0.2)',
                'color': COLOR_PALETTE['text_white'],
                'showline': True,
                'linecolor': COLOR_PALETTE['gray']
            },
            'yaxis': {
                'gridcolor': 'rgba(125, 122, 141, 0.2)',
                'color': COLOR_PALETTE['text_white'],
                'showline': True,
                'linecolor': COLOR_PALETTE['gray']
            },
            'legend': {
                'font': {'color': COLOR_PALETTE['text_white']},
                'bgcolor': 'rgba(27, 31, 62, 0.8)'
            },
            'hovermode': 'closest'
        }
    else:
        return {
            'height': height,
            'title': {
                'text': title,
                'font': {'size': 20, 'color': '#1F2937', 'family': 'Arial, sans-serif'}
            },
            'plot_bgcolor': '#F9FAFB',
            'paper_bgcolor': '#FFFFFF',
            'font': {
                'family': 'Arial, sans-serif',
                'size': 12,
                'color': '#1F2937'
            },
            'xaxis': {
                'gridcolor': 'rgba(0, 0, 0, 0.1)',
                'color': '#1F2937'
            },
            'yaxis': {
                'gridcolor': 'rgba(0, 0, 0, 0.1)',
                'color': '#1F2937'
            },
            'legend': {
                'font': {'color': '#1F2937'}
            }
        }


def plot_balance_evolution_with_prediction(
    df: pd.DataFrame,
    predictions: pd.DataFrame = None,
    dark_mode: bool = True
) -> go.Figure:
    """
    Graphique d'évolution du solde avec prédictions.
    """
    if df.empty:
        fig = go.Figure()
        fig.update_layout(**get_base_layout("Évolution du Solde", dark_mode=dark_mode))
        return fig
    
    # Agrégation mensuelle
    df_sorted = df.sort_values('Date')
    df_sorted['Month'] = df_sorted['Date'].dt.to_period('M').dt.to_timestamp()
    
    monthly = df_sorted.groupby('Month', as_index=False)['Amount'].sum()
    monthly['Balance'] = monthly['Amount'].cumsum()
    
    # Création du graphique
    fig = go.Figure()
    
    # Courbe historique
    fig.add_trace(go.Scatter(
        x=monthly['Month'],
        y=monthly['Balance'],
        mode='lines+markers',
        name='Solde Historique',
        line=dict(color=COLOR_PALETTE['accent'], width=3),
        marker=dict(size=8, color=COLOR_PALETTE['accent']),
        hovertemplate='<b>Date:</b> %{x|%B %Y}<br><b>Solde:</b> %{y:.2f}Dt<extra></extra>'
    ))
    
    # Ajout des prédictions si disponibles
    if predictions is not None and not predictions.empty:
        # Ligne de prédiction
        last_balance = monthly['Balance'].iloc[-1]
        pred_cumsum = last_balance - predictions['Predicted_Expense'].cumsum()
        
        fig.add_trace(go.Scatter(
            x=predictions['Date'],
            y=pred_cumsum,
            mode='lines',
            name='Prédiction (6 mois)',
            line=dict(color=COLOR_PALETTE['danger'], width=2, dash='dash'),
            hovertemplate='<b>Date:</b> %{x|%B %Y}<br><b>Solde Prévu:</b> %{y:.2f}Dt<extra></extra>'
        ))
    
    fig.update_layout(**get_base_layout("📈 Évolution du Solde Cumulé", height=450, dark_mode=dark_mode))
    
    return fig


def plot_sunburst_category_hierarchy(df: pd.DataFrame, dark_mode: bool = True) -> go.Figure:
    """
    Graphique Sunburst pour la hiérarchie Category > Sub-category.
    """
    if df.empty:
        fig = go.Figure()
        fig.update_layout(**get_base_layout("Hiérarchie des Catégories", dark_mode=dark_mode))
        return fig
    
    # Préparation des données (uniquement dépenses)
    expense_df = df[df['Amount'] < 0].copy()
    expense_df['Amount_Abs'] = expense_df['Amount'].abs()
    
    # Ajout d'une racine pour le sunburst
    sunburst_data = []
    
    # Niveau 1: Total
    total = expense_df['Amount_Abs'].sum()
    
    # Niveau 2: Categories
    for category in expense_df['Category'].unique():
        cat_data = expense_df[expense_df['Category'] == category]
        cat_total = cat_data['Amount_Abs'].sum()
        
        # Niveau 3: Sub-categories
        for sub_cat in cat_data['Sub-category'].unique():
            if sub_cat and sub_cat.strip():
                sub_data = cat_data[cat_data['Sub-category'] == sub_cat]
                sub_total = sub_data['Amount_Abs'].sum()
                
                sunburst_data.append({
                    'labels': sub_cat,
                    'parents': category,
                    'values': sub_total
                })
        
        sunburst_data.append({
            'labels': category,
            'parents': 'Total',
            'values': cat_total
        })
    
    sunburst_data.append({
        'labels': 'Total',
        'parents': '',
        'values': total
    })
    
    sunburst_df = pd.DataFrame(sunburst_data)
    
    # Création du graphique Sunburst
    fig = go.Figure(go.Sunburst(
        labels=sunburst_df['labels'],
        parents=sunburst_df['parents'],
        values=sunburst_df['values'],
        branchvalues="total",
        marker=dict(
            colorscale=[
                [0, COLOR_PALETTE['primary']],
                [0.25, COLOR_PALETTE['secondary']],
                [0.5, COLOR_PALETTE['accent']],
                [0.75, COLOR_PALETTE['warning']],
                [1, COLOR_PALETTE['danger']]
            ],
            line=dict(color=COLOR_PALETTE['dark_bg'], width=2)
        ),
        hovertemplate='<b>%{label}</b><br>Montant: %{value:.2f}Dt<br>Pourcentage: %{percentParent}<extra></extra>'
    ))
    
    layout = get_base_layout("🌞 Hiérarchie des Dépenses (Category → Sub-category)", height=600, dark_mode=dark_mode)
    layout['margin'] = dict(l=0, r=0, t=50, b=0)
    fig.update_layout(**layout)
    
    return fig


def plot_expenses_by_category_bar(df: pd.DataFrame, dark_mode: bool = True) -> go.Figure:
    """
    Graphique en barres des dépenses par catégorie.
    """
    expense_df = df[df['Amount'] < 0].copy()
    
    if expense_df.empty:
        fig = go.Figure()
        fig.update_layout(**get_base_layout("Dépenses par Catégorie", dark_mode=dark_mode))
        return fig
    
    expense_df['Amount_Abs'] = expense_df['Amount'].abs()
    category_sum = expense_df.groupby('Category', as_index=False)['Amount_Abs'].sum()
    category_sum = category_sum.sort_values('Amount_Abs', ascending=True)
    
    # Gradient de couleurs
    colors = [COLOR_PALETTE['accent'] if i % 2 == 0 else COLOR_PALETTE['primary'] 
              for i in range(len(category_sum))]
    
    fig = go.Figure(go.Bar(
        x=category_sum['Amount_Abs'],
        y=category_sum['Category'],
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color=COLOR_PALETTE['dark_bg'], width=1)
        ),
        hovertemplate='<b>%{y}</b><br>Montant: %{x:.2f}Dt<extra></extra>'
    ))
    
    fig.update_layout(**get_base_layout("💳 Dépenses par Catégorie", height=400, dark_mode=dark_mode))
    
    return fig


def plot_income_vs_expenses_timeline(df: pd.DataFrame, dark_mode: bool = True) -> go.Figure:
    """
    Graphique comparatif des revenus vs dépenses au fil du temps.
    """
    if df.empty:
        fig = go.Figure()
        fig.update_layout(**get_base_layout("Revenus vs Dépenses", dark_mode=dark_mode))
        return fig
    
    df_sorted = df.sort_values('Date')
    df_sorted['Month'] = df_sorted['Date'].dt.to_period('M').dt.to_timestamp()
    
    # Séparation revenus et dépenses
    monthly_income = df_sorted[df_sorted['Amount'] > 0].groupby('Month')['Amount'].sum().reset_index()
    monthly_expense = df_sorted[df_sorted['Amount'] < 0].groupby('Month')['Amount'].sum().abs().reset_index()
    
    fig = go.Figure()
    
    # Revenus
    fig.add_trace(go.Bar(
        x=monthly_income['Month'],
        y=monthly_income['Amount'],
        name='Revenus',
        marker_color=COLOR_PALETTE['accent'],
        hovertemplate='<b>Revenus</b><br>Date: %{x|%B %Y}<br>Montant: %{y:.2f}Dt<extra></extra>'
    ))
    
    # Dépenses
    fig.add_trace(go.Bar(
        x=monthly_expense['Month'],
        y=monthly_expense['Amount'],
        name='Dépenses',
        marker_color=COLOR_PALETTE['danger'],
        hovertemplate='<b>Dépenses</b><br>Date: %{x|%B %Y}<br>Montant: %{y:.2f}Dt<extra></extra>'
    ))
    
    fig.update_layout(**get_base_layout("📊 Revenus vs Dépenses (Mensuel)", height=400, dark_mode=dark_mode))
    fig.update_layout(barmode='group')
    
    return fig


def plot_anomalies_scatter(df: pd.DataFrame, dark_mode: bool = True) -> go.Figure:
    """
    Graphique scatter des transactions avec mise en évidence des anomalies.
    """
    if df.empty or 'is_anomaly' not in df.columns:
        fig = go.Figure()
        fig.update_layout(**get_base_layout("Détection d'Anomalies", dark_mode=dark_mode))
        return fig
    
    # Transactions normales
    normal_df = df[~df['is_anomaly']]
    anomaly_df = df[df['is_anomaly']]
    
    fig = go.Figure()
    
    # Points normaux
    if not normal_df.empty:
        fig.add_trace(go.Scatter(
            x=normal_df['Date'],
            y=normal_df['Amount'].abs(),
            mode='markers',
            name='Transactions Normales',
            marker=dict(
                size=8,
                color=COLOR_PALETTE['accent'],
                opacity=0.6
            ),
            customdata=normal_df[['Description', 'Category', 'Weekday']],
            hovertemplate='<b>%{customdata[0]}</b><br>' +
                         'Date: %{x|%d/%m/%Y} (%{customdata[2]})<br>' +
                         'Montant: %{y:.2f}Dt<br>' +
                         'Catégorie: %{customdata[1]}<extra></extra>'
        ))
    
    # Points anomalies
    if not anomaly_df.empty:
        fig.add_trace(go.Scatter(
            x=anomaly_df['Date'],
            y=anomaly_df['Amount'].abs(),
            mode='markers',
            name='⚠️ Anomalies Détectées',
            marker=dict(
                size=12,
                color=COLOR_PALETTE['danger'],
                symbol='diamond',
                line=dict(color=COLOR_PALETTE['text_white'], width=2)
            ),
            customdata=anomaly_df[['Description', 'Category', 'Weekday']],
            hovertemplate='<b>⚠️ ANOMALIE: %{customdata[0]}</b><br>' +
                         'Date: %{x|%d/%m/%Y} (%{customdata[2]})<br>' +
                         'Montant: %{y:.2f}Dt<br>' +
                         'Catégorie: %{customdata[1]}<extra></extra>'
        ))
    
    fig.update_layout(**get_base_layout("🔍 Détection d'Anomalies Contextuelles", height=450, dark_mode=dark_mode))
    
    return fig


def plot_spending_by_weekday(df: pd.DataFrame, dark_mode: bool = True) -> go.Figure:
    """
    Graphique des dépenses moyennes par jour de la semaine.
    """
    expense_df = df[df['Amount'] < 0].copy()
    
    if expense_df.empty:
        fig = go.Figure()
        fig.update_layout(**get_base_layout("Dépenses par Jour", dark_mode=dark_mode))
        return fig
    
    expense_df['Amount_Abs'] = expense_df['Amount'].abs()
    weekday_avg = expense_df.groupby('Weekday', as_index=False)['Amount_Abs'].mean()
    
    # Ordre des jours
    weekday_order = ['lun', 'mar', 'mer', 'jeu', 'ven', 'sam', 'dim']
    weekday_avg['Weekday'] = pd.Categorical(weekday_avg['Weekday'], categories=weekday_order, ordered=True)
    weekday_avg = weekday_avg.sort_values('Weekday')
    
    fig = go.Figure(go.Bar(
        x=weekday_avg['Weekday'],
        y=weekday_avg['Amount_Abs'],
        marker=dict(
            color=weekday_avg['Amount_Abs'],
            colorscale=[
                [0, COLOR_PALETTE['accent']],
                [0.5, COLOR_PALETTE['primary']],
                [1, COLOR_PALETTE['danger']]
            ],
            line=dict(color=COLOR_PALETTE['dark_bg'], width=1)
        ),
        hovertemplate='<b>%{x}</b><br>Dépense moyenne: %{y:.2f}Dt<extra></extra>'
    ))
    
    fig.update_layout(**get_base_layout("📅 Dépenses Moyennes par Jour de Semaine", height=400, dark_mode=dark_mode))
    
    return fig
