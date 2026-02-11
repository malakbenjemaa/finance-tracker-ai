"""
Configuration centrale pour Financial Budget Tracker V2.
Personnalisez ici les paramètres globaux de l'application.
"""

# ============================================================================
# PALETTE DE COULEURS
# ============================================================================

COLOR_PALETTE = {
    # Couleurs principales
    'primary': '#32316F',           # Indigo
    'secondary': '#0A0F27',         # Dark Blue
    'accent': '#06D998',            # Émeraude (gradient start)
    
    # Couleurs d'état
    'danger': '#EA6044',            # Corail (pour dépenses, alertes)
    'warning': '#F0671F',           # Orange (gradient end)
    'success': '#06D998',           # Vert émeraude
    
    # Couleurs supplémentaires
    'purple': '#5D26B6',
    'coral': '#E64156',             # Rouge corail (gradient end)
    'indigo': '#121833',
    
    # Backgrounds
    'dark_bg': '#0C1026',           # Background principal dark
    'card_bg': '#1B1F3E',           # Background des cartes
    'background': '#0A0F25',        # Alternative background
    
    # Texte
    'text_white': '#FFFFFF',        # Texte principal (dark mode)
    'text_light': '#C0B4B1',        # Texte secondaire (dark mode)
    'gray': '#7D7A8D',              # Texte grisé
}

# Palettes alternatives (décommentez pour utiliser)
# COLOR_PALETTE_BLUE = {
#     'primary': '#0A0F27',
#     'accent': '#424961',
#     'danger': '#EA6044',
#     # ...
# }


# ============================================================================
# PARAMÈTRES MACHINE LEARNING
# ============================================================================

ML_CONFIG = {
    # RandomForest Predictor
    'predictor': {
        'n_estimators': 100,        # Nombre d'arbres dans la forêt
        'max_depth': 10,            # Profondeur max des arbres
        'random_state': 42,
        'prediction_months': 6      # Nombre de mois à prédire
    },
    
    # Isolation Forest Detector
    'detector': {
        'contamination': 0.05,      # 5% des transactions considérées comme anomalies
        'random_state': 42,
        'min_samples': 20           # Minimum de transactions pour entraîner
    }
}


# ============================================================================
# PARAMÈTRES UI/UX
# ============================================================================

UI_CONFIG = {
    # Mode par défaut au démarrage
    'default_dark_mode': True,
    
    # Pagination du tableau
    'default_table_rows': 50,
    'table_row_options': [50, 100, 200, 500, "Tout"],
    
    # Graphiques
    'chart_height_default': 400,
    'chart_height_large': 600,
    
    # KPI Cards
    'kpi_icons': {
        'revenus': '💵',
        'depenses': '💳',
        'solde': '💰',
        'transactions': '📈',
        'ml_predictor': '🤖',
        'ml_detector': '🔍',
        'prediction': '🔮'
    }
}


# ============================================================================
# PARAMÈTRES DE DONNÉES
# ============================================================================

DATA_CONFIG = {
    # Fichier par défaut
    'default_csv': 'Dataset.csv',
    
    # Format CSV
    'csv_separator': ';',
    'csv_encoding': 'ISO-8859-1',
    
    # Colonnes requises
    'required_columns': [
        'Date', 'Description', 'Debit', 'Credit',
        'Category', 'Sub-category', 'Category Type',
        'Month Number', 'Weekday', 'Amount'
    ],
    
    # Mapping des jours de semaine
    'weekday_mapping': {
        'lun': 1, 'mon': 1, 'monday': 1, 'lundi': 1,
        'mar': 2, 'tue': 2, 'tuesday': 2, 'mardi': 2,
        'mer': 3, 'wed': 3, 'wednesday': 3, 'mercredi': 3,
        'jeu': 4, 'thu': 4, 'thursday': 4, 'jeudi': 4,
        'ven': 5, 'fri': 5, 'friday': 5, 'vendredi': 5,
        'sam': 6, 'sat': 6, 'saturday': 6, 'samedi': 6,
        'dim': 7, 'sun': 7, 'sunday': 7, 'dimanche': 7
    },
    
    # Ordre d'affichage des jours
    'weekday_order': ['lun', 'mar', 'mer', 'jeu', 'ven', 'sam', 'dim']
}


# ============================================================================
# MESSAGES & LABELS (i18n ready)
# ============================================================================

MESSAGES = {
    'fr': {
        'title': '💰 Financial Budget Tracker V2',
        'subtitle': 'Dashboard Intelligent avec Machine Learning & Prédictions',
        
        # Headers
        'kpis_header': '📊 Indicateurs Clés de Performance',
        'ml_header': '🤖 Modèles Machine Learning',
        'charts_header': '📈 Analyses Visuelles Interactives',
        'anomalies_header': '🔍 Détection d\'Anomalies Contextuelles',
        'transactions_header': '📋 Détails des Transactions',
        
        # KPIs
        'total_revenus': 'Total Revenus',
        'total_depenses': 'Total Dépenses',
        'solde_net': 'Solde Net',
        'transactions': 'Transactions',
        'solde_prevu': 'Solde Prévu (6 mois)',
        
        # Messages
        'no_data': '⚠️ Aucune donnée à afficher. Veuillez vérifier vos filtres ou charger un fichier.',
        'loading': '🔄 Chargement et préparation des données...',
        'ml_training': '🤖 Entraînement des modèles Machine Learning...',
        'success_load': '✅ {n} transactions chargées',
        'no_anomalies': '✅ Aucune anomalie détectée dans les transactions filtrées !',
        
        # Footer
        'footer': '© Copyright - All rights reserved | Financial Budget Tracker V2 | Powered by Machine Learning'
    },
    
    'en': {
        'title': '💰 Financial Budget Tracker V2',
        'subtitle': 'Intelligent Dashboard with Machine Learning & Predictions',
        # ... (ajouter les traductions anglaises)
    }
}

# Langue active
ACTIVE_LANGUAGE = 'fr'


# ============================================================================
# FONCTIONS HELPER
# ============================================================================

def get_message(key: str, **kwargs) -> str:
    """
    Récupère un message traduit avec formatage optionnel.
    
    Args:
        key: Clé du message
        **kwargs: Variables pour le formatage
        
    Returns:
        Message traduit et formaté
    """
    msg = MESSAGES.get(ACTIVE_LANGUAGE, {}).get(key, key)
    if kwargs:
        return msg.format(**kwargs)
    return msg


def get_color(color_name: str) -> str:
    """
    Récupère une couleur de la palette.
    
    Args:
        color_name: Nom de la couleur
        
    Returns:
        Code hexadécimal de la couleur
    """
    return COLOR_PALETTE.get(color_name, '#000000')


# ============================================================================
# VALIDATION DE LA CONFIGURATION
# ============================================================================

def validate_config():
    """
    Valide que tous les paramètres de configuration sont corrects.
    """
    errors = []
    
    # Vérifier que les couleurs sont au format hexadécimal
    for color_name, color_value in COLOR_PALETTE.items():
        if not isinstance(color_value, str) or not color_value.startswith('#'):
            errors.append(f"Couleur invalide pour '{color_name}': {color_value}")
    
    # Vérifier les paramètres ML
    if ML_CONFIG['predictor']['n_estimators'] < 10:
        errors.append("n_estimators doit être >= 10")
    
    if not 0 < ML_CONFIG['detector']['contamination'] < 0.5:
        errors.append("contamination doit être entre 0 et 0.5")
    
    if errors:
        raise ValueError(f"Erreurs de configuration:\n" + "\n".join(errors))
    
    return True


# Validation au chargement du module
validate_config()
