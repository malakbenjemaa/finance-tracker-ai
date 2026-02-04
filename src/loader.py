"""
Module de chargement et nettoyage des données financières.
Gère le parsing du CSV avec séparateur point-virgule et décimales avec virgule.
"""
import pandas as pd
import streamlit as st
from typing import Optional
from datetime import datetime


@st.cache_data
def load_data(filepath: str) -> pd.DataFrame:
    """
    Charge et nettoie les données financières depuis un fichier CSV.
    
    Args:
        filepath: Chemin vers le fichier CSV
        
    Returns:
        DataFrame nettoyé avec colonnes standardisées
        
    Raises:
        FileNotFoundError: Si le fichier n'existe pas
        ValueError: Si le format des données est invalide
    """
    try:
        # Lecture du CSV avec séparateur point-virgule
        df = pd.read_csv(
            filepath,
            sep=';',
            encoding='utf-8',
            low_memory=False
        )
        
        if df.empty:
            raise ValueError("Le fichier CSV est vide")
        
        # Normalisation des noms de colonnes (insensible à la casse)
        df.columns = df.columns.str.strip().str.lower()
        
        # Mapping flexible des colonnes (gère différentes variantes)
        column_mapping = {}
        for col in df.columns:
            col_lower = col.lower()
            if 'date' in col_lower:
                column_mapping[col] = 'date'
            elif 'description' in col_lower or 'desc' in col_lower or 'libelle' in col_lower:
                column_mapping[col] = 'description'
            elif 'categorie' in col_lower or 'category' in col_lower or 'cat' in col_lower:
                column_mapping[col] = 'categorie'
            elif 'montant' in col_lower or 'amount' in col_lower or 'prix' in col_lower:
                column_mapping[col] = 'montant'
        
        # Renommage des colonnes
        df = df.rename(columns=column_mapping)
        
        # Vérification des colonnes requises
        required_cols = ['date', 'description', 'categorie', 'montant']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(
                f"Colonnes manquantes: {missing_cols}. "
                f"Colonnes disponibles: {list(df.columns)}"
            )
        
        # Conversion de la colonne Date en datetime
        df['date'] = pd.to_datetime(df['date'], errors='coerce', dayfirst=True)
        
        # Suppression des lignes avec dates invalides
        df = df.dropna(subset=['date'])
        
        # Conversion du montant : remplacement de la virgule par un point
        if df['montant'].dtype == 'object':
            df['montant'] = df['montant'].astype(str).str.replace(',', '.', regex=False)
            df['montant'] = df['montant'].str.replace(' ', '', regex=False)  # Suppression des espaces
        
        # Conversion en float
        df['montant'] = pd.to_numeric(df['montant'], errors='coerce')
        
        # Suppression des lignes avec montants invalides
        df = df.dropna(subset=['montant'])
        
        # Nettoyage des colonnes texte
        df['description'] = df['description'].astype(str).str.strip()
        df['categorie'] = df['categorie'].astype(str).str.strip()
        
        # Suppression des lignes vides
        df = df.dropna(subset=['description', 'categorie'])
        
        # Tri par date (plus récent en premier)
        df = df.sort_values('date', ascending=False).reset_index(drop=True)
        
        return df
        
    except FileNotFoundError:
        st.error(f"❌ Fichier non trouvé: {filepath}")
        raise
    except pd.errors.EmptyDataError:
        st.error("❌ Le fichier CSV est vide")
        raise ValueError("Fichier CSV vide")
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des données: {str(e)}")
        raise


def filter_data(
    df: pd.DataFrame,
    date_range: Optional[tuple] = None,
    categories: Optional[list] = None
) -> pd.DataFrame:
    """
    Filtre le DataFrame selon la plage de dates et les catégories sélectionnées.
    
    Args:
        df: DataFrame source
        date_range: Tuple (date_debut, date_fin) ou None
        categories: Liste des catégories à inclure ou None
        
    Returns:
        DataFrame filtré
    """
    filtered_df = df.copy()
    
    # Filtre par date
    if date_range is not None:
        date_debut, date_fin = date_range
        if date_debut is not None:
            filtered_df = filtered_df[filtered_df['date'] >= pd.Timestamp(date_debut)]
        if date_fin is not None:
            filtered_df = filtered_df[filtered_df['date'] <= pd.Timestamp(date_fin)]
    
    # Filtre par catégories
    if categories is not None and len(categories) > 0:
        filtered_df = filtered_df[filtered_df['categorie'].isin(categories)]
    
    return filtered_df
