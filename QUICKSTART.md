# 🚀 Quick Start Guide - Financial Budget Tracker V2

## ⚡ Démarrage Rapide (3 étapes)

### 1️⃣ Activer l'environnement virtuel

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# OU Windows CMD
venv\Scripts\activate.bat
```

### 2️⃣ Vérifier les dépendances

```bash
python -c "import pandas, sklearn, plotly, streamlit; print('✅ Ready!')"
```

Si erreur, installer les dépendances :
```bash
pip install -r requirements.txt
```

### 3️⃣ Lancer l'application

```bash
streamlit run app.py
```

✅ L'application s'ouvre automatiquement dans votre navigateur à : `http://localhost:8501`

---

## 🎯 Fonctionnalités Principales à Tester

### 1. 🤖 Machine Learning
- **Prédiction** : Consultez le graphique "Évolution du Solde" - la ligne en pointillés rouges montre les prédictions sur 6 mois
- **Anomalies** : Scrollez jusqu'à la section "Détection d'Anomalies" pour voir les transactions suspectes marquées en rouge

### 2. 🎨 Dark/Light Mode
- Cliquez sur le bouton **"🌙 Dark"** / **"☀️ Light"** en haut à droite pour basculer entre les modes

### 3. 📊 Graphiques Interactifs
- **Survolez** les graphiques pour voir les détails (Description, Date, Weekday)
- **Sunburst Chart** : Cliquez sur les segments pour zoomer dans la hiérarchie des catégories
- **Zoom** : Double-cliquez sur un graphique pour réinitialiser le zoom

### 4. 🔍 Filtres Avancés
Dans la **sidebar** (à gauche) :
- **📅 Période** : Sélectionnez une plage de dates personnalisée
- **📂 Catégories** : Filtrez par catégories spécifiques
- **💳 Type** : Filtrez Income vs Expense

### 5. 📋 Tableau des Transactions
En bas de page :
- **Checkbox "Afficher uniquement les anomalies"** : Voir seulement les transactions suspectes
- **Dropdown "Nombre de lignes"** : Ajuster la pagination

---

## 🎨 Personnalisation

### Changer la palette de couleurs

Éditez `src/ui_components.py` et `src/visualizations.py` :

```python
COLOR_PALETTE = {
    'primary': '#VotreCouleur',
    'accent': '#VotreCouleur',
    # ...
}
```

### Ajouter un nouveau graphique

1. Créez une fonction dans `src/visualizations.py`
2. Importez-la dans `app.py`
3. Appelez-la dans la section "Analyses Visuelles"

---

## 📊 Charger vos Données

### Option 1 : Fichier par défaut
Placez votre fichier `Dataset.csv` à la racine du projet.

### Option 2 : Upload manuel
Utilisez le **bouton "📂 Charger un fichier CSV"** dans la sidebar.

### Format CSV requis :
```
Date;Description;Debit;Credit;Sub-category;Category;Category Type;Month Number;Weekday;Amount
1/4/21;Coffee;5;;Coffee;Dining Out;Expense;1;lun;-5
```

**Important** :
- Séparateur : `;` (point-virgule)
- Encodage : `ISO-8859-1`
- Format date : `MM/DD/YY`

---

## 🐛 Problèmes Courants

### ❌ "ModuleNotFoundError: No module named 'sklearn'"
**Solution** :
```bash
pip install scikit-learn
```

### ❌ "Erreur lors du chargement: Colonnes manquantes"
**Solution** : Vérifiez que votre CSV contient toutes les colonnes requises (voir format ci-dessus)

### ❌ "UnicodeDecodeError"
**Solution** : Assurez-vous que votre fichier CSV est encodé en `ISO-8859-1`

### ❌ "Aucune donnée valide après nettoyage"
**Solution** : 
- Vérifiez le format des dates (MM/DD/YY)
- Vérifiez que les colonnes Debit et Credit contiennent des nombres
- Vérifiez qu'il y a des valeurs dans Description et Category

---

## 📈 Comprendre les Métriques ML

### Modèle de Prédiction
- **Score Train** : Précision sur les données d'entraînement (>70% = bon)
- **Score Test** : Précision sur les données de test (proche du train = pas de surapprentissage)
- **Feature Importance** : Montre l'importance de Month Number vs Weekday

### Détecteur d'Anomalies
- **Taux d'anomalies** : ~5% est normal (paramètre par défaut)
- **Anomalies détectées** : Nombre de transactions suspectes
- **Score d'anomalie** : Plus le score est négatif, plus la transaction est anormale

---

## 🔥 Astuces Pro

1. **Export des données** : Utilisez le bouton "Download" sur les tableaux pour exporter en CSV
2. **Screenshots** : Utilisez l'icône 📷 en haut des graphiques Plotly pour télécharger en PNG
3. **Partage** : Déployez sur Streamlit Cloud pour partager avec votre équipe
4. **Performance** : Pour de gros datasets (>10,000 lignes), réduisez la plage de dates

---

## 📱 Prochaines Étapes

1. Explorez toutes les visualisations
2. Testez les filtres avancés
3. Analysez les anomalies détectées
4. Consultez les prédictions à 6 mois
5. Personnalisez les couleurs selon vos préférences

---

## 💡 Besoin d'Aide ?

- **Documentation complète** : Voir `README_V2.md`
- **Structure du code** : Tous les modules sont dans le dossier `src/`
- **Dataset exemple** : `Dataset.csv` (488 transactions)

---

**Bon tracking financier ! 💰📈**
