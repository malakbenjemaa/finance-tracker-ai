# 📝 Changelog V2.0 - Financial Budget Tracker

## 🎉 Version 2.0 - 11 Février 2026

### 🚀 Nouvelles Fonctionnalités Majeures

#### 🤖 Machine Learning Intégré

**1. Prédiction des Dépenses (ExpensePredictor)**
- ✅ Modèle `RandomForestRegressor` avec 100 arbres
- ✅ Exploitation de `Month Number` (saisonnalité mensuelle)
- ✅ Exploitation de `Weekday` (habitudes hebdomadaires)
- ✅ Prédictions sur 6 mois avec ligne pointillée sur le graphique
- ✅ Métriques d'entraînement (train/test scores)
- ✅ Feature importance pour comprendre les patterns

**2. Détection d'Anomalies Contextuelles (AnomalyDetector)**
- ✅ Modèle `IsolationForest` avec contamination à 5%
- ✅ Analyse multi-dimensionnelle :
  - Montant de la transaction
  - Jour de la semaine (une dépense peut être normale un lundi, anormale un dimanche)
  - Catégorie (contexte de dépense)
- ✅ Score d'anomalie pour chaque transaction
- ✅ Graphique scatter avec mise en évidence des anomalies
- ✅ Top 5 des anomalies détectées avec détails

#### 📊 Nouvelles Visualisations Interactives

**1. Graphique d'Évolution du Solde Amélioré**
- ✅ Ligne historique (vert émeraude)
- ✅ Ligne de prédiction sur 6 mois (rouge pointillé)
- ✅ Tooltips enrichis avec date formatée

**2. Sunburst Chart (Graphique Solaire)**
- ✅ Visualisation hiérarchique `Category → Sub-category`
- ✅ Taille proportionnelle aux montants
- ✅ Dégradé de couleurs FinTech
- ✅ Interactions : clic pour zoomer, hover pour détails
- ✅ Pourcentage parent/enfant affiché

**3. Graphique Revenus vs Dépenses**
- ✅ Timeline comparative mensuelle
- ✅ Barres groupées (revenus en vert, dépenses en rouge)
- ✅ Tooltips avec montants détaillés

**4. Graphique des Dépenses par Jour de Semaine**
- ✅ Analyse des habitudes de dépenses
- ✅ Moyenne par jour (lundi → dimanche)
- ✅ Dégradé de couleurs selon le montant

**5. Scatter Plot des Anomalies**
- ✅ Points normaux (petits, verts)
- ✅ Anomalies (gros losanges rouges)
- ✅ Tooltips enrichis : `Description`, `Date`, `Weekday`, `Category`

#### 🎨 Design System Complet

**1. Dark/Light Mode**
- ✅ Switch dynamique en temps réel
- ✅ Persistance dans `st.session_state`
- ✅ Palette spécifique pour chaque mode
- ✅ Transition fluide entre les modes

**2. Palette de Couleurs FinTech Moderne**
```
Primary:    #32316F (Indigo)
Secondary:  #0A0F27 (Dark Blue)
Accent:     #06D998 (Émeraude)
Danger:     #EA6044 (Corail)
Warning:    #F0671F (Orange)
Purple:     #5D26B6 (Violet)
Dark BG:    #0C1026 (Background)
Card BG:    #1B1F3E (Cartes)
```

**3. CSS Avancé**
- ✅ Google Fonts (Inter) pour typographie moderne
- ✅ Dégradés sur cartes KPI
- ✅ Ombres et effets de profondeur
- ✅ Animations au survol (hover effects)
- ✅ Transitions fluides (cubic-bezier)
- ✅ Glassmorphism (backdrop-filter)
- ✅ Scrollbar personnalisée
- ✅ Masquage des éléments Streamlit par défaut

**4. Footer Fixe**
- ✅ Position `fixed` en bas de page
- ✅ Texte obligatoire : "© Copyright - All rights reserved"
- ✅ Design cohérent avec la palette

#### 📈 KPIs & Métriques Enrichies

**Nouveaux KPIs :**
- ✅ Solde prévu dans 6 mois (avec modèle ML)
- ✅ Métriques des modèles ML (scores, anomalies)
- ✅ Nombre de revenus vs dépenses
- ✅ Médiane des dépenses
- ✅ Catégories et sous-catégories uniques

**Cartes KPI Redesignées :**
- ✅ Icônes emoji pour chaque type
- ✅ Dégradés de couleurs
- ✅ Sous-titres informatifs
- ✅ Animations au survol
- ✅ Bordures et ombres

#### 🔧 Data Engineering Avancé

**1. Recalcul Automatique de Amount**
```python
Amount = Credit - Debit
```
- ✅ Garantit la cohérence des données
- ✅ Gestion des signes (revenus positifs, dépenses négatives)

**2. Exploitation Complète du Dataset**
- ✅ `Month Number` : Utilisé pour la prédiction
- ✅ `Weekday` : Encodage numérique (lun=1, ..., dim=7)
- ✅ `Category` : Encodage pour la détection d'anomalies
- ✅ `Sub-category` : Visualisation hiérarchique

**3. Feature Engineering**
- ✅ Ajout de `Year`, `Month`, `Day`, `Quarter`
- ✅ Ajout de `Weekday_Num` (numérique)
- ✅ `Amount_Abs` pour graphiques

#### 📦 Architecture Modulaire

**Nouvelle Structure :**
```
finance-tracker-ai/
├── app.py                 # Point d'entrée (réécrit)
├── config.py             # Configuration centralisée (nouveau)
├── requirements.txt      # Dépendances mises à jour
├── Dataset.csv           # Dataset avec nouvelles colonnes
│
├── src/
│   ├── data_loader.py       # Chargement & nettoyage (nouveau)
│   ├── ml_models.py         # Modèles ML (nouveau)
│   ├── visualizations.py    # Graphiques Plotly (nouveau)
│   └── ui_components.py     # CSS & UI (réécrit)
│
└── docs/
    ├── README_V2.md         # Documentation complète
    ├── QUICKSTART.md        # Guide rapide
    ├── DEPLOYMENT.md        # Guide de déploiement
    └── CHANGELOG_V2.md      # Ce fichier
```

#### 🔍 Filtres Avancés

**Nouveaux Filtres :**
- ✅ Filtre par `Category Type` (Income/Expense)
- ✅ Persistance de l'état des filtres
- ✅ Compteur de transactions filtrées

**Affichage Conditionnel :**
- ✅ Checkbox "Afficher uniquement les anomalies"
- ✅ Sélecteur de pagination (50, 100, 200, 500, Tout)
- ✅ Colonne "Statut" pour identifier les anomalies

---

### 🔨 Améliorations Techniques

#### Performance
- ✅ Caching optimisé avec `@st.cache_data`
- ✅ Entraînement ML instantané (<10s)
- ✅ Graphiques rendus côté client (Plotly)

#### Robustesse
- ✅ Gestion des erreurs gracieuse
- ✅ Warnings au lieu d'erreurs fatales
- ✅ Validation des données en amont
- ✅ Fallbacks pour données manquantes

#### Qualité du Code
- ✅ Docstrings complètes pour toutes les fonctions
- ✅ Type hints systématiques
- ✅ Séparation des responsabilités (modules dédiés)
- ✅ Configuration centralisée
- ✅ Code DRY (Don't Repeat Yourself)

---

### 📚 Documentation

**Nouveaux Documents :**
- ✅ `README_V2.md` : Documentation complète (700+ lignes)
- ✅ `QUICKSTART.md` : Guide de démarrage rapide
- ✅ `DEPLOYMENT.md` : Guide de déploiement (Streamlit Cloud, Heroku, AWS, Docker)
- ✅ `CHANGELOG_V2.md` : Ce fichier
- ✅ `config.py` : Configuration commentée

**Améliorations :**
- ✅ Exemples de code
- ✅ Troubleshooting section
- ✅ Screenshots (à ajouter)
- ✅ Roadmap V2.1

---

### 🧪 Tests & Validation

**Nouveau Script de Test :**
- ✅ `test_simple.py` : Validation automatique
  - Dépendances Python
  - Structure des fichiers
  - Import des modules
  - Chargement du dataset
  - Entraînement ML
  - Génération de prédictions
  - Détection d'anomalies

**Résultats des Tests :**
```
✅ 486 transactions chargées
✅ Modèles entraînés avec succès
✅ Predictor score: 11.13%
✅ 25 anomalies détectées
```

---

### 🐛 Corrections de Bugs

#### V1.0 Issues Résolus
- ✅ Encodage CSV : Passage à `ISO-8859-1`
- ✅ Format de date : Support `MM/DD/YY`
- ✅ Calcul Amount : Recalcul automatique
- ✅ Graphiques illisibles : Fond sombre + texte blanc
- ✅ Colonnes manquantes : Validation en amont

---

### 🔄 Changements Cassants (Breaking Changes)

**Attention :** Si vous migrez depuis V1.0 :

1. **Structure du CSV** : Nouvelles colonnes requises
   - `Month Number` (1-12)
   - `Weekday` (lun, mar, mer, etc.)
   - `Category Type` (Income/Expense)

2. **Modules Python** : Nouveaux imports
   ```python
   # Ancien (V1)
   from src.utils import calculate_kpis
   
   # Nouveau (V2)
   from src.data_loader import get_data_summary
   ```

3. **Configuration** : Nouvelle structure
   - Utiliser `config.py` pour personnaliser
   - Ne plus modifier directement les modules

---

### 📊 Statistiques du Projet

**Lignes de Code :**
- `app.py` : 585 lignes (vs 536 en V1)
- `src/data_loader.py` : 200 lignes (nouveau)
- `src/ml_models.py` : 250 lignes (nouveau)
- `src/visualizations.py` : 450 lignes (nouveau)
- `src/ui_components.py` : 350 lignes (réécrit)
- **Total** : ~2000 lignes de code Python

**Fichiers :**
- 8 fichiers Python de production
- 4 fichiers de documentation (Markdown)
- 2 scripts de test
- 1 fichier de configuration

**Dépendances :**
- Python 3.8+
- Streamlit 1.31.0
- Pandas 2.2.0
- Plotly 5.18.0
- NumPy 1.26.3
- Scikit-learn 1.4.0

---

### 🎯 Objectifs Atteints

- ✅ **Machine Learning** : 2 modèles (Predictor + Detector)
- ✅ **Design System** : Palette FinTech + Dark/Light Mode
- ✅ **Visualisations** : 6 graphiques interactifs dont Sunburst
- ✅ **Tooltips** : Description + Date + Weekday au survol
- ✅ **Footer** : Fixe avec copyright
- ✅ **Architecture** : Modulaire et maintenable
- ✅ **Documentation** : Complète et professionnelle

---

### 🚧 Limitations Connues

1. **Prédiction** : Score de 11% (dataset petit)
   - **Solution** : Améliorer avec plus de données historiques
   
2. **Anomalies** : Taux fixe à 5%
   - **Solution** : Rendre configurable dans `config.py`

3. **Mobile** : Responsive mais non optimisé
   - **Solution** : V2.1 avec layout adaptatif

4. **Export** : Pas de PDF/Excel
   - **Solution** : V2.1 avec boutons d'export

---

### 🔮 Prochaines Étapes (V2.1)

Voir `README_V2.md` section "Roadmap V2.1"

---

### 👨‍💻 Crédits

**Développé par :** Senior Full-Stack Data Scientist & UI Designer  
**Date de sortie :** 11 Février 2026  
**Version :** 2.0  
**Licence :** MIT  

---

### 📞 Support

Pour toute question ou bug :
1. Consulter `README_V2.md`
2. Lancer `python test_simple.py` pour diagnostiquer
3. Vérifier `QUICKSTART.md` pour les problèmes courants

---

**Merci d'utiliser Financial Budget Tracker V2 ! 💰📈**
