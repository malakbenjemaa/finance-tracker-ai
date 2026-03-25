# Financial Budget Tracker

Tableau de bord de suivi budgétaire personnel développé avec Streamlit, intégrant des modèles de machine learning pour la prédiction des dépenses, la détection d'anomalies et la classification d'intentions en langage naturel.

Projet réalisé dans le cadre du module optionnel **"IA dans l'ingénierie des systèmes"** par **Malak Ben Jemaa** et **Lina Mrad**.

---

## Vue d'ensemble

L'application charge un fichier CSV de transactions bancaires, le prépare automatiquement, puis expose un dashboard interactif organisé en plusieurs sections : résumé budgétaire mensuel, visualisations analytiques, détection d'anomalies, prédiction des dépenses futures et assistant conversationnel local.

Trois modèles ML s'entraînent au démarrage sur l'historique complet :

| Modèle | Rôle |
|--------|------|
| `RandomForestRegressor` | Prédiction des dépenses sur 6 mois |
| `IsolationForest` | Détection de transactions anormales |
| `IntentClassifier` (TF-IDF + cosinus) | Classification des questions de l'assistant |

Un système de feedback utilisateur collecte les corrections d'intent, les persiste dans `logs/corrections.json` et permet un ré-entraînement incrémental du classificateur. Toutes les inférences sont tracées dans `logs/inference_log.csv` pour permettre l'analyse des courbes d'apprentissage.

---

## Structure du projet

```
.
├── app_v2.py                  # Point d'entrée Streamlit
├── config.py                  # Configuration centralisée (couleurs, ML, données)
├── Dataset.csv                # Fichier de données par défaut
├── requirements.txt           # Dépendances Python
├── src/
│   ├── data_loader.py         # Chargement et préparation du CSV
│   ├── ml_models.py           # Modèles ML + logging + corpus d'intents
│   ├── visualizations.py      # Graphiques Plotly
│   └── ui_components.py       # CSS, KPI cards, footer
├── logs/
│   ├── inference_log.csv      # Journal de toutes les inférences
│   └── corrections.json       # Corrections d'intent par l'utilisateur
└── AI_DOCUMENTATION.md        # Documentation détaillée des modèles ML
```

---

## Installation et lancement

### Prérequis

- Python 3.13
- pip

### Étapes

**1. Cloner le dépôt et se placer dans le dossier**

```bash
git clone <url-du-depot>
cd financial-budget-tracker
```

**2. Créer et activer l'environnement virtuel**

```bash
# Windows
py -3.13 -m venv venv
venv\Scripts\activate

# macOS / Linux
python3.13 -m venv venv
source venv/bin/activate
```

**3. Vérifier la version Python**

```bash
python --version
# Python 3.13.x attendu
```

**4. Installer les dépendances**

```bash
pip install -r requirements.txt
```

**5. Lancer l'application**

```bash
streamlit run app_v2.py
```

**6. Ouvrir dans le navigateur**

```
http://localhost:8501
```

---

## Format des données

Le fichier CSV doit utiliser `;` comme séparateur et l'encodage `ISO-8859-1`.

Colonnes attendues :

```
Date ; Description ; Debit ; Credit ; Sub-category ; Category ; Category Type ; Month Number ; Weekday ; Amount
```

La colonne `Amount` peut être absente — elle est calculée automatiquement (`Credit - Debit`). La devise est le **dinar tunisien (Dt)**.

---

## Modules principaux

### `src/ml_models.py`

Contient les trois classes ML, les fonctions de logging (`log_inference`, `save_correction`), le corpus d'exemples labellisés (`INTENT_CORPUS`, 146 exemples, 15 intents) et le point d'entrée `train_all_models()`.

### `src/visualizations.py`

Tous les graphiques Plotly : évolution du solde avec bande de confiance, sunburst des catégories, scatter des anomalies, courbes d'apprentissage (RF et classificateur), distribution des scores de confiance, précision par intent.

### `config.py`

Palette de couleurs, hyperparamètres ML, configuration UI et données, messages localisés. Modifiez ce fichier pour ajuster le comportement global sans toucher au code applicatif.

---

## Logs et ré-entraînement

Chaque réponse de l'assistant peut être évaluée (bouton **Correct** ou sélection de l'intent réel). Les corrections sont écrites dans `logs/corrections.json` et intégrées au corpus lors du prochain entraînement. Après **10 corrections accumulées**, un bouton de ré-entraînement apparaît dans l'onglet **Modèles**.

Le fichier `logs/inference_log.csv` contient pour chaque échange : horodatage, message, intent prédit, score de confiance, feedback, intent corrigé et version du modèle. Ce fichier est la source des courbes d'apprentissage tracées dans le tableau de bord.

---

## Droits

Tous droits réservés © 2026 — Malak Ben Jemaa, Lina Mrad.