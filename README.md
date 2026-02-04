# 💰 Financial Budget Tracker

Dashboard financier interactif et moderne pour le suivi de vos budgets, construit avec Streamlit.

## 🚀 Installation

1. **Cloner le repository** (ou utiliser le projet existant)

2. **Installer les dépendances** :
```bash
pip install -r requirements.txt
```

## 📋 Prérequis

- Python 3.9 ou supérieur
- Fichier CSV avec vos données financières

## 📊 Format du Dataset

Le fichier CSV doit respecter le format suivant :

- **Séparateur** : Point-virgule (`;`)
- **Décimales** : Virgule (ex: `12,50`)
- **Colonnes requises** :
  - `Date` (format date)
  - `Description` (texte)
  - `Categorie` (texte)
  - `Montant` (nombre, positif pour revenus, négatif pour dépenses)

### Exemple de format CSV :
```csv
Date;Description;Categorie;Montant
01/01/2024;Salaire;Revenus;2500,00
02/01/2024;Courses;Alimentation;-150,50
03/01/2024;Loyer;Logement;-800,00
```

## 🎯 Utilisation

1. **Placer votre fichier CSV** :
   - Soit nommé `Dataset.csv` à la racine du projet
   - Soit utiliser l'upload dans la sidebar de l'application

2. **Lancer l'application** :
```bash
streamlit run app.py
```

3. **Utiliser le dashboard** :
   - Les filtres sont disponibles dans la sidebar
   - Sélectionnez une plage de dates
   - Choisissez les catégories à analyser
   - Explorez les KPIs et graphiques interactifs

## 📁 Structure du Projet

```
finance-tracker-ai/
├── app.py                 # Point d'entrée principal
├── requirements.txt      # Dépendances Python
├── src/
│   ├── __init__.py
│   ├── loader.py        # Chargement et nettoyage des données
│   ├── analytics.py     # Calculs KPIs et graphiques
│   └── utils.py         # Utilitaires (formatage, CSS)
└── README.md
```

## 🎨 Fonctionnalités

- ✅ **KPIs en temps réel** : Revenus, Dépenses, Solde, Nombre de transactions
- ✅ **Graphiques interactifs** : 
  - Évolution temporelle des revenus/dépenses
  - Répartition par catégorie
- ✅ **Filtres avancés** : Par date et par catégorie
- ✅ **Design moderne** : Style FinTech avec cards stylisées
- ✅ **Tableau des transactions** : Vue détaillée des dernières opérations

## 🛠️ Technologies

- **Streamlit** : Framework web pour le dashboard
- **Pandas** : Manipulation des données
- **Plotly Express** : Visualisations interactives
- **Scikit-learn** : Prêt pour futures analyses ML

## 👥 Collaboration

Ce projet est conçu pour être **Git-friendly** :
- Architecture modulaire (un fichier = une responsabilité)
- Code documenté et maintenable
- Séparation claire des préoccupations

## 📝 Notes

- Les données sont mises en cache pour de meilleures performances
- Le formatage des montants utilise l'euro (€) par défaut
- Les graphiques sont interactifs (zoom, pan, hover)

## 🔮 Évolutions Futures

- Intégration de modèles ML pour la prédiction
- Export des rapports en PDF
- Connexion à des APIs bancaires
- Multi-devises

---

**Développé avec ❤️ pour un suivi financier efficace**
