# 💰 Financial Budget Tracker

Dashboard financier interactif et moderne pour le suivi de vos budgets, construit avec Streamlit.

## 🚀 Installation

1. **Cloner le repository** (ou utiliser le projet existant)

2. **Installer les dépendances** :
```bash
pip install -r requirements.txt
```

## 👋 Guide de Démarrage Rapide (pour LINA)

### Étape 1 : Ouvrir le terminal dans le dossier du projet
- Ouvrez PowerShell ou l'invite de commande
- Naviguez vers le dossier du projet :
```powershell
cd C:\Users\ADMIN\finance-tracker-ai
```

### Étape 2 : Activer l'environnement virtuel
```powershell
.\venv\Scripts\activate
```
**Note** : Vous devriez voir `(venv)` apparaître au début de votre ligne de commande, ce qui confirme que l'environnement virtuel est activé.

### Étape 3 : Vérifier que les dépendances sont installées
Si c'est la première fois, installez les dépendances :
```powershell
pip install -r requirements.txt
```

### Étape 4 : Lancer le dashboard Streamlit
```powershell
streamlit run app.py
```

### Étape 5 : Accéder au dashboard
- Le terminal affichera une URL locale, généralement : `http://localhost:8501`
- Ouvrez votre navigateur et allez à cette adresse
- Le dashboard devrait s'afficher automatiquement

### ⚠️ En cas de problème

**Si l'environnement virtuel n'existe pas** :
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

**Si Streamlit n'est pas reconnu** :
```powershell
pip install streamlit
```

**Pour arrêter le serveur** :
- Appuyez sur `Ctrl + C` dans le terminal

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

### Préparation des données

1. **Placer votre fichier CSV** :
   - Soit nommé `Dataset.csv` à la racine du projet
   - Soit utiliser l'upload dans la sidebar de l'application

### Lancer l'application

**Sur Windows (PowerShell)** :
```powershell
# 1. Activer l'environnement virtuel
.\venv\Scripts\activate

# 2. Lancer Streamlit
streamlit run app.py
```

**Sur Linux/Mac** :
```bash
# 1. Activer l'environnement virtuel
source venv/bin/activate

# 2. Lancer Streamlit
streamlit run app.py
```

### Utiliser le dashboard

Une fois l'application lancée :
1. **Ouvrez votre navigateur** à l'adresse indiquée (généralement `http://localhost:8501`)
2. **Chargez vos données** :
   - Si `Dataset.csv` est présent, il sera chargé automatiquement
   - Sinon, utilisez le bouton "Charger un fichier CSV" dans la sidebar
3. **Utilisez les filtres** :
   - Sélectionnez une plage de dates dans la sidebar
   - Choisissez les catégories à analyser
4. **Explorez les visualisations** :
   - Consultez les KPIs en haut (Revenus, Dépenses, Solde)
   - Analysez les graphiques interactifs
   - Parcourez le tableau détaillé des transactions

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

## 🆘 Dépannage

### Problèmes courants

**Erreur : "streamlit n'est pas reconnu"**
```powershell
# Réinstaller Streamlit
pip install streamlit
```

**Erreur : "ModuleNotFoundError"**
```powershell
# Réinstaller toutes les dépendances
pip install -r requirements.txt
```

**Le dashboard ne se charge pas**
- Vérifiez que le fichier `Dataset.csv` est bien à la racine du projet
- Vérifiez le format du CSV (séparateur `;`, format date MM/DD/YY)
- Consultez les messages d'erreur dans le terminal

**Port déjà utilisé**
```powershell
# Utiliser un autre port
streamlit run app.py --server.port 8502
```

---
