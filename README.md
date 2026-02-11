# Financial Budget Tracker V2 🚀

**Enhanced Dashboard with Machine Learning & Adaptive Dark/Light Mode**

## Overview

This Financial Budget Tracker - a complete rewrite featuring:
- 🤖 **Machine Learning Models** (Random Forest Forecasting & Isolation Forest Anomaly Detection)
- 🎨 **Adaptive UI** (Auto-detects system dark/light mode)
- 📊 **Advanced Visualizations** (Sunburst charts, ML forecasts, contextual anomaly detection)
- 🎯 **Professional Design** (Custom color palette with smooth animations)
# Financial Budget Tracker

Application Streamlit pour le suivi budgétaire personnel avec visualisations et détection d'anomalies.

Principales fonctionnalités
- Préprocessing CSV (séparateur `;`, encodage ISO-8859-1)
- Visualisations interactives (Plotly)
- Prédiction simple (6 mois) et détection d'anomalies (Isolation Forest)
- Mode clair/sombre adaptatif

Installation
1. Installer les dépendances :
```bash
pip install -r requirements.txt
```
2. Lancer l'application :
```bash
streamlit run app_v2.py
```
3. Ouvrir : `http://localhost:8501`

Données
- Format CSV attendu : `Date;Description;Debit;Credit;Sub-category;Category;Category Type;Month Number;Weekday;Amount`
- Le champ `Amount` peut être calculé automatiquement (Credit - Debit)
- Devise par défaut : Dinar tunisien (Dt)

Fichiers importants
- `app_v2.py` : point d'entrée
- `src/` : modules (visualisations, UI, chargement de données, ML)
- `Dataset.csv` : exemple / fichier par défaut

Nettoyage de dépôt
- Des fichiers de documentation supplémentaires existent (CHANGELOG_V2.md, DELIVERY_NOTES.md, etc.).
  Indiquez si vous souhaitez que je supprime certains fichiers et je proposerai une liste.

Contact
- Pour modifications supplémentaires, demandez-moi d'automatiser les changements.

Licence
- Tous droits réservés © 2026
