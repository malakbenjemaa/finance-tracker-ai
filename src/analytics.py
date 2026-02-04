"""
Module d'analyse et de calcul des KPIs financiers.
Génère les métriques et graphiques pour le dashboard.
"""
import pandas as pd
import plotly.express as px
from typing import Dict, Tuple
from datetime import datetime


def calculate_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """
    Calcule les indicateurs clés de performance (KPIs) financiers.
    
    Args:
        df: DataFrame avec colonnes 'montant' et 'date'
        
    Returns:
        Dictionnaire contenant les KPIs calculés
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
    revenus = df[df['montant'] > 0]['montant'].sum()
    depenses = abs(df[df['montant'] < 0]['montant'].sum())
    
    # Calculs des moyennes
    depenses_df = df[df['montant'] < 0]
    revenus_df = df[df['montant'] > 0]
    
    moyenne_depenses = depenses_df['montant'].abs().mean() if len(depenses_df) > 0 else 0.0
    moyenne_revenus = revenus_df['montant'].mean() if len(revenus_df) > 0 else 0.0
    
    return {
        'total_revenus': float(revenus),
        'total_depenses': float(depenses),
        'solde': float(revenus - depenses),
        'nombre_transactions': len(df),
        'moyenne_depenses': float(moyenne_depenses),
        'moyenne_revenus': float(moyenne_revenus)
    }


def plot_expenses_by_category(df: pd.DataFrame) -> px.bar:
    """
    Génère un graphique en barres des dépenses par catégorie.
    
    Args:
        df: DataFrame avec colonnes 'categorie' et 'montant'
        
    Returns:
        Figure Plotly Express
    """
    # Filtrage des dépenses uniquement (montants négatifs)
    depenses_df = df[df['montant'] < 0].copy()
    
    if depenses_df.empty:
        # Retourne un graphique vide avec message
        fig = px.bar(x=[], y=[], title="Aucune dépense à afficher")
        fig.update_layout(
            xaxis_title="Catégorie",
            yaxis_title="Montant (€)",
            height=400
        )
        return fig
    
    # Conversion des montants en valeurs positives pour l'affichage
    depenses_df['montant_abs'] = depenses_df['montant'].abs()
    
    # Agrégation par catégorie
    category_sum = depenses_df.groupby('categorie')['montant_abs'].sum().reset_index()
    category_sum = category_sum.sort_values('montant_abs', ascending=True)
    
    # Création du graphique
    fig = px.bar(
        category_sum,
        x='montant_abs',
        y='categorie',
        orientation='h',
        title="Dépenses par Catégorie",
        labels={'montant_abs': 'Montant (€)', 'categorie': 'Catégorie'},
        color='montant_abs',
        color_continuous_scale='Reds'
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Arial, sans-serif", size=12),
        xaxis=dict(gridcolor='rgba(200,200,200,0.2)'),
        yaxis=dict(gridcolor='rgba(200,200,200,0.2)')
    )
    
    return fig


def plot_revenue_by_category(df: pd.DataFrame) -> px.bar:
    """
    Génère un graphique en barres des revenus par catégorie.
    
    Args:
        df: DataFrame avec colonnes 'categorie' et 'montant'
        
    Returns:
        Figure Plotly Express
    """
    # Filtrage des revenus uniquement (montants positifs)
    revenus_df = df[df['montant'] > 0].copy()
    
    if revenus_df.empty:
        fig = px.bar(x=[], y=[], title="Aucun revenu à afficher")
        fig.update_layout(
            xaxis_title="Catégorie",
            yaxis_title="Montant (€)",
            height=400
        )
        return fig
    
    # Agrégation par catégorie
    category_sum = revenus_df.groupby('categorie')['montant'].sum().reset_index()
    category_sum = category_sum.sort_values('montant', ascending=True)
    
    # Création du graphique
    fig = px.bar(
        category_sum,
        x='montant',
        y='categorie',
        orientation='h',
        title="Revenus par Catégorie",
        labels={'montant': 'Montant (€)', 'categorie': 'Catégorie'},
        color='montant',
        color_continuous_scale='Greens'
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Arial, sans-serif", size=12),
        xaxis=dict(gridcolor='rgba(200,200,200,0.2)'),
        yaxis=dict(gridcolor='rgba(200,200,200,0.2)')
    )
    
    return fig


def plot_timeline(df: pd.DataFrame) -> px.line:
    """
    Génère un graphique temporel des revenus et dépenses.
    
    Args:
        df: DataFrame avec colonnes 'date' et 'montant'
        
    Returns:
        Figure Plotly Express
    """
    if df.empty:
        fig = px.line(x=[], y=[], title="Aucune donnée à afficher")
        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Montant (€)",
            height=400
        )
        return fig
    
    # Création d'une copie pour éviter les modifications
    timeline_df = df.copy()
    
    # Séparation revenus et dépenses
    timeline_df['revenus'] = timeline_df['montant'].apply(lambda x: x if x > 0 else 0)
    timeline_df['depenses'] = timeline_df['montant'].apply(lambda x: abs(x) if x < 0 else 0)
    
    # Agrégation par date
    timeline_df['date_only'] = pd.to_datetime(timeline_df['date']).dt.date
    daily_sum = timeline_df.groupby('date_only').agg({
        'revenus': 'sum',
        'depenses': 'sum'
    }).reset_index()
    
    # Création du graphique
    fig = px.line(
        daily_sum,
        x='date_only',
        y=['revenus', 'depenses'],
        title="Évolution des Revenus et Dépenses",
        labels={'date_only': 'Date', 'value': 'Montant (€)', 'variable': 'Type'},
        color_discrete_map={'revenus': '#10B981', 'depenses': '#EF4444'}
    )
    
    fig.update_layout(
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Arial, sans-serif", size=12),
        xaxis=dict(gridcolor='rgba(200,200,200,0.2)'),
        yaxis=dict(gridcolor='rgba(200,200,200,0.2)'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig
