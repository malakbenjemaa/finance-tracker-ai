# 💰 Financial Budget Tracker V2

![Version](https://img.shields.io/badge/version-2.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.31-red.svg)
![ML](https://img.shields.io/badge/ML-RandomForest%20%7C%20IsolationForest-orange.svg)

> Dashboard FinTech moderne avec **Machine Learning** intégré pour la prédiction des dépenses et la détection d'anomalies.

---

## 🚀 Démarrage Rapide (30 secondes)

```bash
# 1. Activer l'environnement virtuel
.\venv\Scripts\Activate.ps1

# 2. Lancer l'application
streamlit run app.py
```

→ L'application s'ouvre automatiquement à `http://localhost:8501`

---

## ✨ Fonctionnalités Principales

### 🤖 Machine Learning
- **Prédiction des dépenses** sur 6 mois (RandomForest)
- **Détection d'anomalies contextuelles** (IsolationForest)
- Exploitation de la saisonnalité (mois + jour de semaine)

### 📊 Visualisations Interactives
- 6 graphiques Plotly (zoom, pan, hover)
- Sunburst Chart pour hiérarchie des catégories
- Tooltips enrichis (Description + Date + Weekday)

### 🎨 Design Moderne
- Dark/Light Mode avec switch
- Palette FinTech (Indigo, Émeraude, Corail)
- Animations CSS & effets glassmorphism

### 🔍 Analyses Avancées
- Filtres multiples (dates, catégories, types)
- KPIs en temps réel
- Export des données

---

## 📚 Documentation

| Document | Description | Quand l'utiliser |
|----------|-------------|------------------|
| 🎯 **[START_HERE.md](START_HERE.md)** | Point de départ | Première visite |
| 🚀 **[QUICKSTART.md](QUICKSTART.md)** | Démarrage rapide | Installation (5 min) |
| 📖 **[USER_GUIDE.md](USER_GUIDE.md)** | Guide utilisateur | Utilisation complète (30 min) |
| 📘 **[README_V2.md](README_V2.md)** | Documentation technique | Développeurs |
| ☁️ **[DEPLOYMENT.md](DEPLOYMENT.md)** | Guide de déploiement | Production |
| 📝 **[CHANGELOG_V2.md](CHANGELOG_V2.md)** | Nouveautés V2 | Historique des changements |
| 🎨 **[FEATURES_OVERVIEW.md](FEATURES_OVERVIEW.md)** | Vue d'ensemble visuelle | Comprendre les fonctionnalités |
| 📦 **[DELIVERY_NOTES.md](DELIVERY_NOTES.md)** | Notes de livraison | Résumé du projet |

---

## 📊 Captures d'Écran

### Dashboard Principal (Dark Mode)
```
┌─────────────────────────────────────────────────────────┐
│  💰 Financial Budget Tracker V2          🌙 Dark       │
│  Dashboard Intelligent avec ML & Prédictions           │
├─────────────────────────────────────────────────────────┤
│  💵 Revenus   💳 Dépenses   💰 Solde     📈 Trans.     │
│  12,500.00€   8,750.00€     3,750.00€   486           │
└─────────────────────────────────────────────────────────┘
```

### Graphiques Interactifs
- 📈 Évolution du solde + prédiction (ligne pointillée)
- 🌞 Sunburst Chart (hiérarchie des catégories)
- 📊 Revenus vs Dépenses (timeline)
- 🔍 Détection d'anomalies (scatter plot)

---

## 🛠️ Installation

### Prérequis
- Python 3.8+
- pip
- Git (optionnel)

### Étapes d'Installation

```bash
# 1. Cloner le repository (ou télécharger)
git clone <repository-url>
cd finance-tracker-ai

# 2. Créer un environnement virtuel
python -m venv venv

# 3. Activer l'environnement
# Windows PowerShell
.\venv\Scripts\Activate.ps1
# Windows CMD
venv\Scripts\activate.bat
# Linux/Mac
source venv/bin/activate

# 4. Installer les dépendances
pip install -r requirements.txt

# 5. Tester l'installation
python test_simple.py

# 6. Lancer l'application
streamlit run app.py
```

---

## 📁 Structure du Projet

```
finance-tracker-ai/
│
├── 📄 app.py                  # Point d'entrée principal
├── ⚙️ config.py               # Configuration centralisée
├── 📊 Dataset.csv             # Données exemple
├── 📋 requirements.txt        # Dépendances Python
│
├── src/                       # Code source
│   ├── data_loader.py         # Chargement & nettoyage
│   ├── ml_models.py           # Machine Learning
│   ├── visualizations.py      # Graphiques Plotly
│   └── ui_components.py       # Interface & CSS
│
├── docs/                      # Documentation
│   ├── START_HERE.md
│   ├── QUICKSTART.md
│   ├── USER_GUIDE.md
│   ├── README_V2.md
│   ├── DEPLOYMENT.md
│   ├── CHANGELOG_V2.md
│   ├── FEATURES_OVERVIEW.md
│   └── DELIVERY_NOTES.md
│
└── 🧪 test_simple.py          # Tests de validation
```

---

## 🤖 Machine Learning

### ExpensePredictor (RandomForestRegressor)
- **Objectif** : Prédire les dépenses sur 6 mois
- **Features** : Month Number + Weekday
- **Méthode** : Forêt aléatoire de 100 arbres
- **Sortie** : Ligne de prédiction sur le graphique

### AnomalyDetector (IsolationForest)
- **Objectif** : Détecter les transactions anormales
- **Features** : Amount + Weekday + Category (contexte)
- **Méthode** : Isolation des points atypiques
- **Sortie** : Marqueurs rouges sur le graphique

---

## 📊 Format du CSV

Votre fichier CSV doit respecter ce format :

```csv
Date;Description;Debit;Credit;Sub-category;Category;Category Type;Month Number;Weekday;Amount
1/4/21;Salary;;5000;Salary;Income;Income;1;lun;5000
1/5/21;Coffee;5;;Coffee;Dining Out;Expense;1;mar;-5
```

**Spécifications :**
- **Séparateur** : `;` (point-virgule)
- **Encodage** : `ISO-8859-1`
- **Format date** : `MM/DD/YY`
- **Weekday** : lun, mar, mer, jeu, ven, sam, dim
- **Amount** : Recalculé automatiquement (Credit - Debit)

---

## 🎨 Personnalisation

### Changer les Couleurs

Éditez `config.py` :

```python
COLOR_PALETTE = {
    'primary': '#VotreCouleur',
    'accent': '#VotreCouleur',
    'danger': '#VotreCouleur',
    # ...
}
```

### Ajuster les Paramètres ML

Éditez `config.py` :

```python
ML_CONFIG = {
    'predictor': {
        'n_estimators': 200,  # Plus d'arbres = plus précis
        'prediction_months': 12  # Prédire sur 12 mois
    },
    'detector': {
        'contamination': 0.10  # 10% d'anomalies
    }
}
```

---

## 🧪 Tests

### Tests Automatisés

```bash
python test_simple.py
```

**Résultats attendus :**
- ✅ Dépendances installées
- ✅ Fichiers présents
- ✅ Modules importables
- ✅ Dataset chargé (486 transactions)
- ✅ Modèles ML entraînés
- ✅ Anomalies détectées (25)

### Tests Manuels

1. Lancer l'application
2. Vérifier que le Dataset.csv se charge
3. Explorer tous les graphiques
4. Tester le Dark/Light Mode
5. Utiliser les filtres
6. Vérifier les anomalies

---

## 🚀 Déploiement

### Streamlit Cloud (Recommandé)

1. Push sur GitHub
2. Connectez-vous à [share.streamlit.io](https://share.streamlit.io)
3. Sélectionnez votre repository
4. Spécifiez `app.py` comme main file
5. Déployez !

Consultez [DEPLOYMENT.md](DEPLOYMENT.md) pour plus d'options (Heroku, AWS, Docker).

---

## 📈 Roadmap V2.1

- [ ] Export PDF des rapports
- [ ] Prédictions par catégorie
- [ ] Alertes email pour anomalies
- [ ] Comparaison de périodes (MoM, YoY)
- [ ] Intégration API bancaires
- [ ] Multi-devises
- [ ] Objectifs budgétaires

---

## 🆘 Troubleshooting

### Erreur : "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### Erreur : "FileNotFoundError: Dataset.csv"
Placez `Dataset.csv` à la racine du projet ou uploadez via la sidebar.

### Erreur : "UnicodeDecodeError"
Vérifiez que votre CSV est encodé en `ISO-8859-1`.

### Graphiques vides
Vérifiez vos filtres (dates, catégories).

---

## 🤝 Contribution

Les contributions sont les bienvenues !

1. Fork le projet
2. Créez une branche (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

---

## 📄 License

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

---

## 👨‍💻 Auteur

**Senior Full-Stack Data Scientist & UI Designer**

---

## 🙏 Remerciements

- [Streamlit](https://streamlit.io) pour le framework
- [Plotly](https://plotly.com) pour les graphiques
- [Scikit-learn](https://scikit-learn.org) pour le ML
- [Google Fonts](https://fonts.google.com) pour la typographie

---

## 📞 Support

- **Documentation** : Consultez les fichiers .md dans le projet
- **Tests** : `python test_simple.py`
- **Issues** : GitHub Issues
- **Discussions** : GitHub Discussions

---

## ⭐ Si vous aimez ce projet

Donnez-lui une étoile ⭐ sur GitHub !

---

## 📊 Statistiques

![GitHub stars](https://img.shields.io/github/stars/username/finance-tracker-ai?style=social)
![GitHub forks](https://img.shields.io/github/forks/username/finance-tracker-ai?style=social)
![GitHub issues](https://img.shields.io/github/issues/username/finance-tracker-ai)

---

**© Copyright - All rights reserved**

**Financial Budget Tracker V2 | Powered by Machine Learning**

**Bon tracking financier ! 💰📈**
