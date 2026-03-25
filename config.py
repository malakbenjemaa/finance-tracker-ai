"""
Configuration centrale — Financial Budget Tracker.
Modifiez ce fichier pour ajuster le comportement global de l'application
sans toucher au code applicatif.
"""

# ─────────────────────────────────────────────────────────────────────────────
# PALETTE DE COULEURS
# ─────────────────────────────────────────────────────────────────────────────

COLOR_PALETTE = {
    # Couleurs principales
    "primary":   "#32316F",   # Indigo
    "secondary": "#0A0F27",   # Bleu nuit
    "accent":    "#06D998",   # Emeraude

    # Couleurs d'état
    "danger":    "#EA6044",   # Corail — dépenses, alertes
    "warning":   "#F0671F",   # Orange
    "success":   "#06D998",   # Vert émeraude

    # Couleurs supplémentaires
    "purple":    "#5D26B6",
    "coral":     "#E64156",
    "indigo":    "#121833",

    # Arrière-plans
    "dark_bg":   "#0C1026",   # Fond principal dark
    "card_bg":   "#1B1F3E",   # Fond des cartes
    "background": "#0A0F25",  # Fond alternatif

    # Texte
    "text_white": "#FFFFFF",  # Texte principal (mode sombre)
    "text_light": "#C0B4B1",  # Texte secondaire (mode sombre)
    "gray":       "#7D7A8D",  # Texte discret

    # Grille
    "grid":      "rgba(125, 122, 141, 0.15)",
}


# ─────────────────────────────────────────────────────────────────────────────
# PARAMÈTRES MACHINE LEARNING
# ─────────────────────────────────────────────────────────────────────────────

ML_CONFIG = {
    # ── RandomForest — ExpensePredictor ──────────────────────────────────────
    # Prédit les dépenses futures via 4 features cycliques (sin/cos mois + weekday).
    # Validation : TimeSeriesSplit pour respecter l'ordre temporel.
    "predictor": {
        "n_estimators":       150,   # Nombre d'arbres dans la forêt
        "max_depth":           8,    # Profondeur maximale des arbres
        "min_samples_leaf":    3,    # Feuilles minimum par nœud (régularisation)
        "random_state":       42,
        "n_splits_cv":         3,    # Folds TimeSeriesSplit
        "prediction_months":   6,    # Horizon de prédiction (mois)
        "min_samples_train":  10,    # Seuil minimal de transactions pour s'entraîner
    },

    # ── IsolationForest — AnomalyDetector ────────────────────────────────────
    # Détecte les transactions atypiques par isolation aléatoire.
    # La contamination est calibrée automatiquement via la règle IQR (1.5 × IQR)
    # au lieu d'une valeur arbitraire fixe.
    "detector": {
        "contamination_auto":  True,  # Calibration IQR automatique (recommandé)
        "contamination_fixed": 0.05,  # Valeur de repli si calibration désactivée
        "contamination_min":   0.01,  # Borne inférieure de la contamination
        "contamination_max":   0.15,  # Borne supérieure de la contamination
        "random_state":        42,
        "min_samples":         20,    # Minimum de transactions pour s'entraîner
    },

    # ── IntentClassifier — TF-IDF + Cosinus ──────────────────────────────────
    # Classifie l'intention des messages utilisateur.
    # Architecture : TF-IDF (n-grammes de caractères) + similarité cosinus
    # sur centroïdes par intent. Validation : LOOCV sans data leakage.
    # Confiance : marge normalisée (best_score - second_score) / best_score.
    "classifier": {
        "ngram_range":    (2, 5),   # N-grammes de caractères
        "analyzer":       "char_wb",
        "sublinear_tf":   True,
        "retrain_threshold": 10,    # Corrections avant proposition de ré-entraînement
        "min_examples_per_intent": 5,  # Seuil d'alerte corpus insuffisant
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# PARAMÈTRES UI / UX
# ─────────────────────────────────────────────────────────────────────────────

UI_CONFIG = {
    # Mode au démarrage
    "default_dark_mode":    True,

    # Tableau des transactions
    "default_table_rows":   25,
    "table_row_options":    [25, 50, 100, "Tout"],

    # Graphiques
    "chart_height_default": 400,
    "chart_height_large":   560,

    # Bande de confiance sur les prédictions de solde (± X %)
    "forecast_confidence_band_pct": 15,

    # Chatbot
    "chat_max_history":     100,    # Nombre maximum de messages conservés en session
}


# ─────────────────────────────────────────────────────────────────────────────
# PARAMÈTRES DE DONNÉES
# ─────────────────────────────────────────────────────────────────────────────

DATA_CONFIG = {
    # Fichier par défaut
    "default_csv":   "Dataset.csv",

    # Format CSV
    "csv_separator": ";",
    "csv_encoding":  "ISO-8859-1",

    # Devise
    "currency_symbol": "Dt",
    "currency_position": "suffix",   # "prefix" ou "suffix"

    # Colonnes requises dans le CSV
    "required_columns": [
        "Date", "Description", "Debit", "Credit",
        "Category", "Sub-category", "Category Type",
        "Month Number", "Weekday", "Amount",
    ],

    # Mapping jours de la semaine → numéro (1 = lundi)
    "weekday_mapping": {
        "lun": 1, "mon": 1, "monday": 1,    "lundi":    1,
        "mar": 2, "tue": 2, "tuesday": 2,   "mardi":    2,
        "mer": 3, "wed": 3, "wednesday": 3, "mercredi": 3,
        "jeu": 4, "thu": 4, "thursday": 4,  "jeudi":    4,
        "ven": 5, "fri": 5, "friday": 5,    "vendredi": 5,
        "sam": 6, "sat": 6, "saturday": 6,  "samedi":   6,
        "dim": 7, "sun": 7, "sunday": 7,    "dimanche": 7,
    },

    # Ordre d'affichage canonique des jours
    "weekday_order": ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"],
}


# ─────────────────────────────────────────────────────────────────────────────
# CHEMINS DE PERSISTANCE
# ─────────────────────────────────────────────────────────────────────────────

PATHS_CONFIG = {
    "log_dir":         "logs",
    "inference_log":   "logs/inference_log.csv",
    "corrections":     "logs/corrections.json",
    "dark_logo":       "dark.png",
    "light_logo":      "light.png",
}


# ─────────────────────────────────────────────────────────────────────────────
# MESSAGES (prêts pour internationalisation)
# ─────────────────────────────────────────────────────────────────────────────

MESSAGES = {
    "fr": {
        # En-têtes de section
        "header_summary":      "Résumé budgétaire",
        "header_analytics":    "Analyses",
        "header_transactions": "Transactions du mois",
        "header_assistant":    "Assistant financier",
        "header_models":       "Modèles",

        # KPIs
        "kpi_balance":         "Solde net",
        "kpi_income":          "Revenus",
        "kpi_expense":         "Dépenses",
        "kpi_savings_rate":    "Taux d'épargne",
        "kpi_forecast":        "Prévision mois prochain",

        # Statuts
        "status_normal":       "Normal",
        "status_anomaly":      "Anomalie",
        "status_ok":           "Aucune anomalie détectée ce mois.",
        "status_no_data":      "Aucune donnée à afficher.",

        # Assistant
        "chat_placeholder":    "Votre question...",
        "chat_welcome": (
            "Bonjour. Posez une question sur votre budget : "
            "solde, dépenses, revenus, épargne, comparaison, anomalies, "
            "prévision ou plan 30 jours."
        ),
        "feedback_correct":    "Correct",
        "feedback_wrong":      "Corriger",

        # Footer
        "footer": (
            "Tous droits réservés © 2026 — "
            "Malak Ben Jemaa, Lina Mrad — "
            "Module IA dans l'ingénierie des systèmes"
        ),
    },
}

# Langue active
ACTIVE_LANGUAGE = "fr"


# ─────────────────────────────────────────────────────────────────────────────
# FONCTIONS HELPER
# ─────────────────────────────────────────────────────────────────────────────

def get_message(key: str, **kwargs) -> str:
    """
    Retourne un message traduit dans la langue active.

    Args:
        key:    Clé du message définie dans MESSAGES.
        **kwargs: Variables optionnelles pour le formatage.

    Returns:
        Message traduit et formaté, ou la clé elle-même si introuvable.
    """
    msg = MESSAGES.get(ACTIVE_LANGUAGE, {}).get(key, key)
    return msg.format(**kwargs) if kwargs else msg


def get_color(name: str) -> str:
    """
    Retourne le code hexadécimal d'une couleur de la palette.

    Args:
        name: Nom de la couleur (ex. 'accent', 'danger').

    Returns:
        Code hexadécimal ou '#000000' si la couleur est introuvable.
    """
    return COLOR_PALETTE.get(name, "#000000")


def get_ml_param(model: str, param: str):
    """
    Retourne un hyperparamètre ML par chemin modèle / paramètre.

    Args:
        model: Clé de modèle ('predictor', 'detector', 'classifier').
        param: Nom du paramètre.

    Returns:
        Valeur du paramètre ou None si introuvable.
    """
    return ML_CONFIG.get(model, {}).get(param)


# ─────────────────────────────────────────────────────────────────────────────
# VALIDATION
# ─────────────────────────────────────────────────────────────────────────────

def validate_config() -> bool:
    """
    Vérifie l'intégrité de la configuration au chargement du module.

    Raises:
        ValueError: Si un paramètre est invalide.

    Returns:
        True si la configuration est valide.
    """
    errors: list[str] = []

    # Couleurs — format hexadécimal attendu
    for name, value in COLOR_PALETTE.items():
        if not isinstance(value, str) or not value.startswith("#"):
            errors.append(f"Couleur invalide '{name}' : {value!r}")

    # Paramètres RandomForest
    if ML_CONFIG["predictor"]["n_estimators"] < 10:
        errors.append("predictor.n_estimators doit être >= 10.")
    if ML_CONFIG["predictor"]["max_depth"] < 1:
        errors.append("predictor.max_depth doit être >= 1.")

    # Paramètres IsolationForest
    det = ML_CONFIG["detector"]
    if not 0 < det["contamination_fixed"] < 0.5:
        errors.append("detector.contamination_fixed doit être dans ]0, 0.5[.")
    if det["contamination_min"] >= det["contamination_max"]:
        errors.append("detector.contamination_min doit être < contamination_max.")

    # Paramètres classificateur
    clf = ML_CONFIG["classifier"]
    if clf["retrain_threshold"] < 1:
        errors.append("classifier.retrain_threshold doit être >= 1.")

    if errors:
        raise ValueError("Erreurs de configuration :\n" + "\n".join(f"  - {e}" for e in errors))

    return True


# Validation automatique au chargement du module
validate_config()