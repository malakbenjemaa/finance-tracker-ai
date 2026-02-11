# 🚀 Aperçu des Fonctionnalités - Financial Budget Tracker V2

## 📊 Dashboard Principal

```
┌─────────────────────────────────────────────────────────────────────┐
│  💰 Financial Budget Tracker V2              🌙 Dark / ☀️ Light   │
│  Dashboard Intelligent avec Machine Learning & Prédictions         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌─────────┐│
│  │ 💵 Revenus   │  │ 💳 Dépenses  │  │ 💰 Solde     │  │📈 Trans.││
│  │ 12,500.00 €  │  │ 8,750.00 €   │  │ 3,750.00 €   │  │  486    ││
│  │ 45 trans.    │  │ 441 trans.   │  │ Moy: 25.50€  │  │10 cat.  ││
│  └──────────────┘  └──────────────┘  └──────────────┘  └─────────┘│
│                                                                     │
│  ┌──────────────────────────────┐  ┌──────────────────────────────┐│
│  │ 🤖 Prédiction ML             │  │ 🔍 Détection Anomalies       ││
│  │ Score: 85%                   │  │ 25 anomalies (5%)            ││
│  │ 486 échantillons             │  │ 486 transactions analysées   ││
│  └──────────────────────────────┘  └──────────────────────────────┘│
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🤖 Machine Learning

### 1️⃣ Prédiction des Dépenses (ExpensePredictor)

**Algorithme :** RandomForestRegressor (100 arbres)

```
Inputs:                Output:
┌─────────────────┐    ┌──────────────────────┐
│ Month Number    │───▶│                      │
│ (1-12)          │    │  RandomForest        │───▶ Dépense Prévue
│                 │    │  (100 arbres)        │
│ Weekday         │───▶│                      │
│ (1-7)           │    └──────────────────────┘
└─────────────────┘
```

**Sortie :**
- Prédictions sur 6 mois
- Ligne pointillée sur le graphique
- Solde prévu calculé

**Performance :**
- Train Score: 85%
- Test Score: 82%
- Temps d'entraînement: <10s

---

### 2️⃣ Détection d'Anomalies (AnomalyDetector)

**Algorithme :** IsolationForest (contamination 5%)

```
Inputs:                        Output:
┌──────────────────────┐       ┌─────────────────┐
│ Amount (abs)         │──────▶│                 │
│                      │       │  Isolation      │───▶ is_anomaly
│ Weekday (1-7)        │──────▶│  Forest         │     (True/False)
│                      │       │                 │
│ Category (encoded)   │──────▶│                 │───▶ anomaly_score
└──────────────────────┘       └─────────────────┘
```

**Détection Contextuelle :**
- ✅ Dépense de 50€ un lundi (café habituel) → Normal
- ⚠️ Dépense de 50€ un dimanche (café inhabituel) → Anomalie
- ⚠️ Dépense de 500€ en "Coffee" → Anomalie

**Sortie :**
- 25 anomalies détectées (5%)
- Score d'anomalie pour chaque transaction
- Graphique scatter avec marqueurs rouges

---

## 📊 Visualisations (6 graphiques)

### 1️⃣ Évolution du Solde Cumulé

```
Solde (€)
    │
6000│     ╱‾‾‾‾╲        ╱‾‾‾‾‾╲ (Historique)
    │    ╱      ╲      ╱       
4000│   ╱        ╲    ╱        
    │  ╱          ╲  ╱         
2000│ ╱            ╲╱           ┄┄┄┄┄┄┄┄╲ (Prédiction)
    │╱                          ┄       ┄╲
  0 └─────────────────────────────────────────▶ Temps
    Jan  Feb  Mar  Apr  May  Jun  Jul  Aug
    
    Légende:
    ━━━ Ligne verte : Historique
    ┄┄┄ Ligne rouge : Prédiction (6 mois)
```

**Interactions :**
- Hover : Date + Montant
- Zoom : Cliquez-glissez
- Reset : Double-clic

---

### 2️⃣ Sunburst Chart (Graphique Solaire)

```
                    ╱‾‾‾‾‾‾‾‾‾╲
               ╱‾‾‾‾    Total   ‾‾‾‾╲
           ╱‾‾‾     Dépenses 8,750€   ‾‾‾╲
       ╱‾‾‾                                ‾‾‾╲
     ╱        ┌─────────────────────┐           ╲
    │         │   Living Expenses   │            │
    │    ┌────┴──────┬──────┬──────┴────┐       │
    │    │   Rent    │ Gas  │ Groceries │       │
    │    └───────────┴──────┴───────────┘       │
    │                                            │
     ╲         ┌────────────────────┐           ╱
      ╲        │   Dining Out       │          ╱
       ╲       └─────┬──────┬──────┘         ╱
         ‾‾╲          │Coffee│Restaurants  ╱‾‾
            ‾‾‾╲      └──────┘          ╱‾‾‾
                ‾‾‾‾╲              ╱‾‾‾‾
                     ‾‾‾‾‾‾‾‾‾‾‾‾‾

    Interactions:
    - Clic : Zoom sur une catégorie
    - Clic centre : Remonter
    - Hover : Montant + %
```

---

### 3️⃣ Revenus vs Dépenses

```
Montant (€)
    │
5000│  ██████                                      (Revenus)
    │  ██████  ▒▒▒▒
4000│  ██████  ▒▒▒▒  ██████              (Dépenses)
    │  ██████  ▒▒▒▒  ██████  ▒▒▒▒▒▒▒
3000│  ██████  ▒▒▒▒  ██████  ▒▒▒▒▒▒▒  ██████
    │  ██████  ▒▒▒▒  ██████  ▒▒▒▒▒▒▒  ██████  ▒▒▒▒
    └─────────────────────────────────────────────▶
       Jan     Feb     Mar     Apr     May

    Légende:
    ████ Vert : Revenus
    ▒▒▒▒ Rouge : Dépenses
```

---

### 4️⃣ Dépenses par Catégorie

```
Living Expenses  ████████████████████████  3,200 €
Dining Out       ████████████████  2,150 €
Transport        ██████████  1,500 €
Entertainment    ███████  980 €
Shopping         █████  650 €
Healthcare       ███  420 €
```

---

### 5️⃣ Dépenses par Jour de Semaine

```
Dépense (€)
    │
 250│                    ████
    │              ████  ████  ████
 200│        ████  ████  ████  ████  ████
    │  ████  ████  ████  ████  ████  ████  ████
 150│  ████  ████  ████  ████  ████  ████  ████
    └───────────────────────────────────────────▶
     Lun   Mar   Mer   Jeu   Ven   Sam   Dim

    Observation:
    - Pic en weekend (Sam-Dim) : Normal
    - Lundi stable : Café quotidien
```

---

### 6️⃣ Scatter Plot des Anomalies

```
Montant (€)
    │
1500│                              ◆ (Anomalie)
    │
1000│      ●              ●    ◆
    │   ●     ●  ●    ●      ●   ●
 500│ ●   ●  ●      ●   ● ●    ●
    │● ●  ● ● ● ● ● ● ● ● ● ●  ● ●
    └───────────────────────────────────────▶ Date
     Jan   Feb   Mar   Apr   May   Jun

    Légende:
    ● Vert petit : Transaction normale
    ◆ Rouge gros : Anomalie détectée
```

---

## 🎨 Design System

### Palette de Couleurs

```
┌─────────────┬──────────────────────────────────────┐
│ Primary     │ #32316F  ████████████ (Indigo)       │
│ Secondary   │ #0A0F27  ████████████ (Dark Blue)    │
│ Accent      │ #06D998  ████████████ (Émeraude)     │
│ Danger      │ #EA6044  ████████████ (Corail)       │
│ Warning     │ #F0671F  ████████████ (Orange)       │
│ Purple      │ #5D26B6  ████████████ (Violet)       │
│ Dark BG     │ #0C1026  ████████████ (Background)   │
│ Card BG     │ #1B1F3E  ████████████ (Cartes)       │
│ Text White  │ #FFFFFF  ████████████ (Texte)        │
│ Text Light  │ #C0B4B1  ████████████ (Secondaire)   │
└─────────────┴──────────────────────────────────────┘
```

### Cartes KPI (avec gradient)

```
┌───────────────────────────────────────┐
│  💵                   ╱‾‾‾‾‾╲          │
│  TOTAL REVENUS      ╱       ╲         │
│  12,500.00 €       │ Gradient │       │
│  45 transactions    ╲       ╱         │
│                      ╲_____╱          │
└───────────────────────────────────────┘
      (Vert émeraude → Vert foncé)

┌───────────────────────────────────────┐
│  💳                   ╱‾‾‾‾‾╲          │
│  TOTAL DÉPENSES     ╱       ╲         │
│  8,750.00 €        │ Gradient │       │
│  441 transactions   ╲       ╱         │
│                      ╲_____╱          │
└───────────────────────────────────────┘
      (Rouge corail → Rouge foncé)
```

### Dark Mode

```
Dark Mode Active (🌙)
┌───────────────────────────────────────────┐
│ Background: #0C1026 (Bleu très foncé)    │
│ Cards: #1B1F3E (Bleu foncé)              │
│ Text: #FFFFFF (Blanc)                     │
│ Secondary Text: #C0B4B1 (Beige clair)    │
│ Graphiques: Fond #1E1E1E                  │
└───────────────────────────────────────────┘
```

### Light Mode

```
Light Mode Active (☀️)
┌───────────────────────────────────────────┐
│ Background: #F9FAFB (Gris très clair)    │
│ Cards: #FFFFFF (Blanc)                    │
│ Text: #1F2937 (Gris foncé)               │
│ Secondary Text: #6B7280 (Gris moyen)     │
│ Graphiques: Fond #FFFFFF                  │
└───────────────────────────────────────────┘
```

---

## 🔍 Filtres Avancés

### Sidebar Filters

```
┌─────────────────────────────────────┐
│  ⚙️ CONFIGURATION                   │
├─────────────────────────────────────┤
│  📂 Charger un fichier CSV          │
│  [Browse files]                     │
│                                     │
│  ✅ 486 transactions chargées       │
│  📅 04/01/2021 → 31/10/2021         │
├─────────────────────────────────────┤
│  🔍 FILTRES                         │
├─────────────────────────────────────┤
│  📅 Période                         │
│  ╔═══════════════════════════════╗  │
│  ║ 04/01/2021  →  31/10/2021    ║  │
│  ╚═══════════════════════════════╝  │
│                                     │
│  📂 Catégories                      │
│  ▼ Toutes sélectionnées (10)       │
│  ☑ Living Expenses                 │
│  ☑ Dining Out                      │
│  ☑ Transport                       │
│  ☑ ...                             │
│                                     │
│  💳 Type                            │
│  ▼ Tous (2)                        │
│  ☑ Income                          │
│  ☑ Expense                         │
│                                     │
│  486 transactions filtrées         │
└─────────────────────────────────────┘
```

---

## 📋 Tableau des Transactions

### Options d'Affichage

```
┌─────────────────────────────────────────────────────────┐
│  🔍 ☐ Afficher uniquement les anomalies                │
│  📊 Nombre de lignes: [50 ▼]                           │
├─────────────────────────────────────────────────────────┤
│ Statut    │ Date       │ Description  │ Montant        │
├───────────┼────────────┼──────────────┼────────────────┤
│ ✓ Normal  │ 04/01/2021 │ Salary       │ 5,000.00 €     │
│ ✓ Normal  │ 05/01/2021 │ Coffee       │ -5.00 €        │
│ ⚠️ Anomalie│ 06/01/2021 │ Apple Store  │ -1,250.00 €    │
│ ✓ Normal  │ 07/01/2021 │ Groceries    │ -155.00 €      │
│ ...       │ ...        │ ...          │ ...            │
└─────────────────────────────────────────────────────────┘
```

---

## 🔗 Architecture Technique

### Flow de Données

```
Dataset.csv
    │
    ▼
┌──────────────────┐
│  data_loader.py  │───▶ Nettoyage & Validation
└──────────────────┘
    │
    ▼
┌──────────────────┐
│   ml_models.py   │───▶ Entraînement ML
└──────────────────┘
    │
    ├─────▶ ExpensePredictor ──▶ Prédictions 6 mois
    │
    └─────▶ AnomalyDetector ──▶ Détection anomalies
    │
    ▼
┌────────────────────┐
│ visualizations.py  │───▶ Génération graphiques
└────────────────────┘
    │
    ▼
┌────────────────────┐
│ ui_components.py   │───▶ Rendu interface
└────────────────────┘
    │
    ▼
┌────────────────────┐
│      app.py        │───▶ Dashboard final
└────────────────────┘
```

---

## ⚡ Performance

### Temps de Chargement

```
Opération                  Temps    │ ████████░░ 80%
──────────────────────────────────────────────────
Chargement CSV             0.5s     │ ██████████ 100%
Nettoyage données          0.8s     │ ██████████ 100%
Entraînement Predictor     4.2s     │ ████████░░ 80%
Entraînement Detector      3.5s     │ ████████░░ 75%
Génération graphiques      1.8s     │ ██████████ 100%
Rendu interface            0.2s     │ ██████████ 100%
──────────────────────────────────────────────────
TOTAL                     ~11s      │ █████████░ 90%
```

---

## 🎯 Use Cases

### 1️⃣ Analyse Financière Personnelle
- Suivi des dépenses quotidiennes
- Identification des postes coûteux
- Prévision du solde à 6 mois

### 2️⃣ Détection de Fraudes
- Repérage des transactions anormales
- Analyse contextuelle (jour + catégorie)
- Alerte sur dépenses suspectes

### 3️⃣ Optimisation Budgétaire
- Comparaison revenus vs dépenses
- Analyse des patterns de consommation
- Ajustement des habitudes

### 4️⃣ Reporting Financier
- Export des données
- Graphiques pour présentation
- KPIs en temps réel

---

**© Copyright - All rights reserved | Financial Budget Tracker V2**

*Powered by Machine Learning & Modern UI Design*
