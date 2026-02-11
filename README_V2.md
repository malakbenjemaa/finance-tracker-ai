# 💰 Financial Budget Tracker V2

![Version](https://img.shields.io/badge/version-2.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

## 🚀 Nouveautés Version 2.0

Dashboard interactif de gestion financière avec **Machine Learning** intégré, prédictions intelligentes et détection d'anomalies contextuelles.

### ✨ Fonctionnalités Principales

#### 🤖 Machine Learning
- **Prédiction des dépenses** : Modèle RandomForest qui prédit les dépenses sur 6 mois en utilisant la saisonnalité (mois + jour de semaine)
- **Détection d'anomalies contextuelle** : IsolationForest qui analyse les transactions anormales selon le montant, le jour et la catégorie
- **Feature Engineering** : Exploitation complète des colonnes `Month Number`, `Weekday`, `Category`

#### 📊 Visualisations Interactives
- **Graphique d'évolution du solde** avec ligne de prédiction (pointillés)
- **Sunburst Chart** : Hiérarchie visuelle `Category → Sub-category`
- **Revenus vs Dépenses** : Timeline comparative mensuelle
- **Dépenses par catégorie** : Graphique en barres horizontal
- **Analyse par jour de semaine** : Identifie les patterns de dépenses
- **Scatter plot des anomalies** : Mise en évidence des transactions suspectes
- **Tooltips enrichis** : Affichage de `Description`, `Date`, `Weekday` au survol

#### 🎨 Design System
- **Dark Mode / Light Mode** : Switch dynamique avec persistance
- **Palette de couleurs FinTech** :
  - Primary: `#32316F` (Indigo)
  - Accent: `#06D998` (Émeraude)
  - Danger: `#EA6044` (Corail)
  - Background: `#0C1026` (Dark)
- **Animations CSS** : Effets de hover, transitions fluides
- **Typography moderne** : Google Fonts (Inter)
- **Cards KPI** : Dégradés, ombres, effets glassmorphism

#### 📈 KPIs & Métriques
- Total Revenus / Dépenses / Solde Net
- Nombre de transactions par type
- Moyennes et médianes
- Statistiques des modèles ML (scores, anomalies)
- Solde prévu à 6 mois

#### 🔍 Filtres Avancés
- Plage de dates
- Catégories multiples
- Type de transaction (Income/Expense)
- Affichage sélectif des anomalies

---

## 📁 Structure du Projet

```
finance-tracker-ai/
├── app.py                          # Point d'entrée principal
├── Dataset.csv                     # Dataset par défaut
├── requirements.txt                # Dépendances Python
├── README_V2.md                    # Documentation V2
│
└── src/
    ├── __init__.py
    ├── data_loader.py              # Chargement et nettoyage des données
    ├── ml_models.py                # Modèles ML (Predictor + Detector)
    ├── visualizations.py           # Graphiques Plotly
    └── ui_components.py            # Composants UI (CSS, KPI cards)
```

---

## 🛠️ Installation

### 1. Cloner le projet
```bash
git clone <repository-url>
cd finance-tracker-ai
```

### 2. Créer un environnement virtuel
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

---

## 🚀 Lancement

```bash
streamlit run app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse : `http://localhost:8501`

---

## 📊 Format du Dataset

Le fichier CSV doit respecter la structure suivante :

### Colonnes Requises

| Colonne         | Type     | Description                           | Exemple        |
|-----------------|----------|---------------------------------------|----------------|
| `Date`          | Date     | Date de la transaction (MM/DD/YY)    | 1/4/21         |
| `Description`   | String   | Description de la transaction         | Coffee         |
| `Debit`         | Float    | Montant débité                        | 5.00           |
| `Credit`        | Float    | Montant crédité                       | 5000.00        |
| `Category`      | String   | Catégorie principale                  | Dining Out     |
| `Sub-category`  | String   | Sous-catégorie                        | Coffee         |
| `Category Type` | String   | Type (Income/Expense)                 | Expense        |
| `Month Number`  | Integer  | Numéro du mois (1-12)                 | 1              |
| `Weekday`       | String   | Jour de la semaine                    | lun            |
| `Amount`        | Float    | Montant net (calculé automatiquement) | -5.00          |

### Spécifications Techniques
- **Séparateur** : `;` (point-virgule)
- **Encodage** : `ISO-8859-1` (pour les caractères accentués)
- **Calcul automatique** : `Amount = Credit - Debit`
- **Format de date** : `MM/DD/YY` (format US)

### Exemple de ligne CSV
```
1/4/21;Coffee at Starbucks;5;;Coffee;Dining Out;Expense;1;lun;-5
```

---

## 🤖 Modèles Machine Learning

### 1. ExpensePredictor (RandomForestRegressor)

**Objectif** : Prédire les dépenses futures sur 6 mois.

**Features utilisées** :
- `Month Number` : Capture la saisonnalité mensuelle
- `Weekday_Num` : Capture les habitudes hebdomadaires

**Méthode** :
1. Entraînement sur les dépenses historiques (Amount < 0)
2. Prédiction mensuelle = moyenne hebdomadaire × 4 semaines
3. Split train/test 80/20 pour validation

**Sortie** :
- DataFrame avec dates futures et dépenses prévues
- Métriques : train_score, test_score, feature_importance

### 2. AnomalyDetector (IsolationForest)

**Objectif** : Détecter les transactions anormales de manière contextuelle.

**Features utilisées** :
- `Amount` (valeur absolue)
- `Weekday_Num` : Une dépense de 50€ un lundi peut être normale, mais anormale un dimanche
- `Category_Encoded` : Une dépense élevée en "Entertainment" peut être normale, mais pas en "Coffee"

**Méthode** :
1. LabelEncoder pour les catégories
2. Contamination = 5% (considère 5% des transactions comme anomalies)
3. Score d'anomalie pour chaque transaction

**Sortie** :
- Colonne `is_anomaly` (True/False)
- Colonne `anomaly_score` (score négatif = anomalie)

---

## 🎨 Personnalisation de la Palette

La palette de couleurs est définie dans `src/ui_components.py` et `src/visualizations.py` :

```python
COLOR_PALETTE = {
    'primary': '#32316F',      # Indigo
    'secondary': '#0A0F27',    # Dark Blue
    'accent': '#06D998',       # Émeraude
    'danger': '#EA6044',       # Corail
    'warning': '#F0671F',      # Orange
    'purple': '#5D26B6',       # Violet
    'dark_bg': '#0C1026',      # Background Dark
    'card_bg': '#1B1F3E',      # Cards Dark
    'text_white': '#FFFFFF',   # Texte Light
    'text_light': '#C0B4B1'    # Texte Secondaire
}
```

### Modification de la palette
1. Éditez les dictionnaires `COLOR_PALETTE`
2. Les changements sont appliqués automatiquement au CSS et aux graphiques

---

## 📸 Captures d'Écran

*(Ajoutez des screenshots ici)*

---

## 🐛 Troubleshooting

### Erreur d'encodage
```python
UnicodeDecodeError: 'utf-8' codec can't decode byte
```
**Solution** : Le CSV est bien chargé avec `ISO-8859-1`, vérifiez que votre fichier n'utilise pas un autre encodage.

### Modèle ML ne s'entraîne pas
```
Pas assez de données pour entraîner le modèle (minimum 10 transactions)
```
**Solution** : Assurez-vous d'avoir au moins 10 transactions de dépenses (Amount < 0) dans votre dataset.

### Graphiques vides
**Solution** : Vérifiez vos filtres (dates, catégories) - il se peut qu'aucune transaction ne corresponde.

---

## 🔮 Roadmap V2.1

- [ ] Export PDF des rapports
- [ ] Prédictions par catégorie
- [ ] Alertes par email pour anomalies
- [ ] Comparaison de périodes (MoM, YoY)
- [ ] Intégration API bancaires
- [ ] Dashboard mobile (Streamlit Mobile)
- [ ] Multi-devises
- [ ] Objectifs budgétaires avec notifications

---

## 📝 Changelog

### Version 2.0 (2026-02-11)
- ✅ Ajout de 2 modèles ML (RandomForest + IsolationForest)
- ✅ Recalcul automatique de `Amount = Credit - Debit`
- ✅ Exploitation de `Month Number` et `Weekday`
- ✅ Graphique Sunburst pour hiérarchie des catégories
- ✅ Tooltips enrichis avec `Description`, `Date`, `Weekday`
- ✅ Dark/Light Mode avec switch
- ✅ Nouvelle palette de couleurs FinTech
- ✅ Footer fixe avec copyright
- ✅ Masquage des éléments Streamlit par défaut
- ✅ CSS avancé (animations, glassmorphism, scrollbar)
- ✅ Architecture modulaire (6 fichiers Python)

### Version 1.0 (2025)
- Dashboard basique avec graphiques statiques
- KPIs simples
- Filtres de base

---

## 👨‍💻 Auteur

**Senior Full-Stack Data Scientist & UI Designer**

---

## 📄 License

Ce projet est sous licence MIT - voir le fichier LICENSE pour plus de détails.

---

## 🙏 Remerciements

- Streamlit pour le framework
- Plotly pour les graphiques interactifs
- Scikit-learn pour les modèles ML
- Google Fonts pour la typographie

---

**© Copyright - All rights reserved | Financial Budget Tracker V2 | Powered by Machine Learning**
