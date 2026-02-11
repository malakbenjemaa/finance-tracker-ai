"""
Module de chargement et préparation des données.
Gère le chargement du CSV, le nettoyage et la validation des données.
"""
import pandas as pd
import streamlit as st
from pathlib import Path
from typing import Optional


def load_and_prepare_data(filepath: str) -> pd.DataFrame:
    """
    Charge et prépare le dataset avec validation complète.
    
    Args:
        filepath: Chemin vers le fichier CSV
        
    Returns:
        DataFrame nettoyé et validé
    """
    try:
        # Lecture du CSV avec encodage ISO-8859-1
        df = pd.read_csv(
            filepath,
            sep=';',
            encoding='ISO-8859-1',
            engine='python'
        )
        
        if df.empty:
            raise ValueError("Le fichier CSV est vide")
        
        # Normalisation des noms de colonnes
        df.columns = df.columns.str.strip()
        
        # Vérification des colonnes requises
        required_cols = ['Date', 'Description', 'Debit', 'Credit', 'Category', 
                        'Sub-category', 'Category Type', 'Month Number', 'Weekday', 'Amount']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            raise ValueError(f"Colonnes manquantes: {missing_cols}")
        
        # Conversion de la date en datetime (format US MM/DD/YY)
        df['Date'] = pd.to_datetime(df['Date'], format='%m/%d/%y', errors='coerce')
        
        # Suppression des lignes avec dates invalides
        initial_count = len(df)
        df = df.dropna(subset=['Date']).copy()
        if len(df) < initial_count:
            st.warning(f"⚠️ {initial_count - len(df)} ligne(s) avec date invalide ignorée(s).")
        
        # Nettoyage et conversion des colonnes Debit et Credit
        for col in ['Debit', 'Credit']:
            df[col] = df[col].fillna(0)
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.replace(',', '.').str.replace(' ', '')
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # Recalcul de Amount pour garantir la cohérence
        # Amount = Credit - Debit (revenus positifs, dépenses négatives)
        df['Amount'] = df['Credit'] - df['Debit']
        
        # Nettoyage des colonnes texte
        text_cols = ['Description', 'Category', 'Sub-category', 'Category Type', 'Weekday']
        for col in text_cols:
            df[col] = df[col].fillna('').astype(str).str.strip()
        
        # Conversion de Month Number en numérique
        df['Month Number'] = pd.to_numeric(df['Month Number'], errors='coerce').fillna(1).astype(int)
        
        # Encodage numérique du jour de la semaine
        weekday_mapping = {
            'lun': 1, 'mon': 1, 'monday': 1, 'lundi': 1,
            'mar': 2, 'tue': 2, 'tuesday': 2, 'mardi': 2,
            'mer': 3, 'wed': 3, 'wednesday': 3, 'mercredi': 3,
            'jeu': 4, 'thu': 4, 'thursday': 4, 'jeudi': 4,
            'ven': 5, 'fri': 5, 'friday': 5, 'vendredi': 5,
            'sam': 6, 'sat': 6, 'saturday': 6, 'samedi': 6,
            'dim': 7, 'sun': 7, 'sunday': 7, 'dimanche': 7
        }
        
        df['Weekday_Num'] = df['Weekday'].str.lower().map(weekday_mapping).fillna(1).astype(int)
        
        # Tri par date (plus récent en premier)
        df = df.sort_values('Date', ascending=False).reset_index(drop=True)
        
        # Ajout de colonnes temporelles pour l'analyse
        df['Year'] = df['Date'].dt.year
        df['Month'] = df['Date'].dt.month
        df['Day'] = df['Date'].dt.day
        df['Quarter'] = df['Date'].dt.quarter
        
        if df.empty:
            raise ValueError("Aucune donnée valide après nettoyage")
        
        return df
        
    except FileNotFoundError:
        st.error(f"❌ Fichier non trouvé: {filepath}")
        raise
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement: {str(e)}")
        raise


def filter_data(
    df: pd.DataFrame,
    date_range: Optional[tuple] = None,
    categories: Optional[list] = None,
    category_types: Optional[list] = None
) -> pd.DataFrame:
    """
    Filtre le DataFrame selon les critères spécifiés.
    
    Args:
        df: DataFrame à filtrer
        date_range: Tuple (date_début, date_fin)
        categories: Liste des catégories à inclure
        category_types: Liste des types de catégories (Income/Expense)
        
    Returns:
        DataFrame filtré
    """
    filtered_df = df.copy()
    
    # Filtre par date
    if date_range is not None and len(date_range) == 2:
        date_debut, date_fin = date_range
        if date_debut is not None:
            filtered_df = filtered_df[filtered_df['Date'] >= pd.Timestamp(date_debut)]
        if date_fin is not None:
            filtered_df = filtered_df[filtered_df['Date'] <= pd.Timestamp(date_fin)]
    
    # Filtre par catégories
    if categories is not None and len(categories) > 0:
        filtered_df = filtered_df[filtered_df['Category'].isin(categories)]
    
    # Filtre par type de catégorie
    if category_types is not None and len(category_types) > 0:
        filtered_df = filtered_df[filtered_df['Category Type'].isin(category_types)]
    
    return filtered_df


def get_data_summary(df: pd.DataFrame) -> dict:
    """
    Génère un résumé statistique des données.
    
    Args:
        df: DataFrame à analyser
        
    Returns:
        Dict contenant les statistiques clés
    """
    # Séparation revenus et dépenses
    revenus_df = df[df['Amount'] > 0]
    depenses_df = df[df['Amount'] < 0]
    
    total_revenus = revenus_df['Amount'].sum()
    total_depenses = abs(depenses_df['Amount'].sum())
    solde = total_revenus - total_depenses
    
    return {
        'total_revenus': float(total_revenus),
        'total_depenses': float(total_depenses),
        'solde': float(solde),
        'nombre_transactions': len(df),
        'nombre_revenus': len(revenus_df),
        'nombre_depenses': len(depenses_df),
        'moyenne_revenus': float(revenus_df['Amount'].mean()) if len(revenus_df) > 0 else 0.0,
        'moyenne_depenses': float(depenses_df['Amount'].abs().mean()) if len(depenses_df) > 0 else 0.0,
        'mediane_depenses': float(depenses_df['Amount'].abs().median()) if len(depenses_df) > 0 else 0.0,
        'date_debut': df['Date'].min(),
        'date_fin': df['Date'].max(),
        'categories_uniques': df['Category'].nunique(),
        'sous_categories_uniques': df['Sub-category'].nunique()
    }
