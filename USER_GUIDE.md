# 📖 Guide Utilisateur - Financial Budget Tracker V2

## 🎯 Introduction

Bienvenue dans Financial Budget Tracker V2 ! Ce guide vous aidera à exploiter toutes les fonctionnalités de l'application.

---

## 🚀 Démarrage

### Lancement de l'Application

```bash
# 1. Activer l'environnement virtuel
.\venv\Scripts\Activate.ps1  # Windows PowerShell

# 2. Lancer l'application
streamlit run app.py
```

L'application s'ouvre automatiquement à : `http://localhost:8501`

---

## 🎨 Interface Principale

### Header
```
┌─────────────────────────────────────────────────────────┐
│ 💰 Financial Budget Tracker V2          | 🌙 Dark      │
│ Dashboard Intelligent avec ML & Prédictions             │
└─────────────────────────────────────────────────────────┘
```

- **Titre** : Nom de l'application
- **Bouton Dark/Light** : Bascule entre les modes d'affichage

---

## 🔧 Sidebar (Barre Latérale)

### Section 1 : Configuration

#### 📂 Chargement du Fichier
1. Cliquez sur **"Browse files"**
2. Sélectionnez votre fichier CSV
3. L'application valide et charge les données automatiquement

**Format accepté :**
- Séparateur : `;`
- Encodage : `ISO-8859-1`
- Colonnes requises : Date, Description, Debit, Credit, Category, etc.

#### 📊 Statistiques
```
✅ 486 transactions chargées
📅 Période: 04/01/2021 → 31/10/2021
```

### Section 2 : Filtres

#### 📅 Filtre de Période
- **Double date picker** : Sélectionnez date de début et de fin
- **Raccourcis** : Cliquez sur les dates pour ouvrir le calendrier
- **Réinitialisation** : Sélectionnez la période complète

#### 📂 Filtre par Catégories
- **Multi-select** : Sélectionnez plusieurs catégories
- **Désélectionner** : Cliquez sur la croix (×) de chaque catégorie
- **Tout sélectionner** : Par défaut, toutes sont sélectionnées

#### 💳 Filtre par Type
- **Income** : Affiche uniquement les revenus
- **Expense** : Affiche uniquement les dépenses
- **Les deux** : Affiche tout (par défaut)

#### Compteur de Filtres
```
486 transactions filtrées
```
Mise à jour en temps réel selon vos filtres.

---

## 📊 Section KPIs (Indicateurs Clés)

### Cartes de Performance

#### 💵 Total Revenus
- **Montant** : Somme de tous les revenus (Credit)
- **Sous-titre** : Nombre de transactions de revenus
- **Couleur** : Vert émeraude (gradient)

#### 💳 Total Dépenses
- **Montant** : Somme de toutes les dépenses (Debit)
- **Sous-titre** : Nombre de transactions de dépenses
- **Couleur** : Rouge corail (gradient)

#### 💰 Solde Net
- **Montant** : Revenus - Dépenses
- **Sous-titre** : Moyenne des dépenses
- **Couleur** : Vert si positif, Rouge si négatif

#### 📈 Transactions
- **Nombre** : Total de transactions affichées
- **Sous-titre** : Nombre de catégories uniques
- **Couleur** : Gris neutre

---

## 🤖 Section Machine Learning

### 🤖 Modèle de Prédiction
```
Score Train: 85.23%
Score Test: 82.15%
Échantillons: 486
```

**Interprétation :**
- **Score Train** : Précision sur les données d'entraînement
- **Score Test** : Précision sur les données de test
- **>70% = Bon modèle**

### 🔍 Détection d'Anomalies
```
Anomalies détectées: 25 (5.1%)
Échantillons analysés: 486
```

**Interprétation :**
- **5% d'anomalies** : Taux normal
- **>10%** : Dataset potentiellement problématique

### 🔮 Solde Prévu (6 mois)
- **Prédiction** : Estimation du solde dans 6 mois
- **Évolution** : Différence par rapport au solde actuel
- **Couleur** : Vert si positif, Rouge si négatif

---

## 📈 Graphiques Interactifs

### 1. Évolution du Solde Cumulé

**Fonctionnalités :**
- **Ligne verte** : Solde historique
- **Ligne rouge pointillée** : Prédiction sur 6 mois
- **Hover** : Survolez pour voir les détails
- **Zoom** : Cliquez-glissez pour zoomer
- **Reset** : Double-clic pour réinitialiser

**Interprétation :**
- Tendance à la hausse ✅ : Bonne gestion
- Tendance à la baisse ⚠️ : Attention aux dépenses

### 2. Hiérarchie des Catégories (Sunburst)

**Fonctionnalités :**
- **Cercle central** : Total des dépenses
- **Cercle intermédiaire** : Catégories principales
- **Cercle externe** : Sous-catégories
- **Clic** : Zoomer sur une catégorie
- **Hover** : Montant + Pourcentage du parent

**Navigation :**
1. Cliquez sur une catégorie pour zoomer
2. Cliquez au centre pour remonter
3. Les couleurs représentent les montants (rouge = élevé)

### 3. Revenus vs Dépenses

**Fonctionnalités :**
- **Barres vertes** : Revenus mensuels
- **Barres rouges** : Dépenses mensuelles
- **Comparaison** : Identifiez les mois problématiques

**Analyse :**
- **Barres vertes > rouges** : Mois positif ✅
- **Barres rouges > vertes** : Mois déficitaire ⚠️

### 4. Dépenses par Catégorie

**Fonctionnalités :**
- **Barres horizontales** : Plus lisible pour les longs noms
- **Tri** : Du plus petit au plus grand
- **Couleurs** : Alternance pour la lisibilité

**Utilisation :**
- Identifiez les catégories les plus coûteuses
- Ciblez les optimisations possibles

### 5. Dépenses par Jour de Semaine

**Fonctionnalités :**
- **Moyenne par jour** : Lun, Mar, Mer, Jeu, Ven, Sam, Dim
- **Gradient** : Du vert au rouge selon le montant

**Analyse :**
- **Pic en weekend** : Normal (loisirs)
- **Pic en semaine** : À investiguer

### Contrôles Communs (Tous les Graphiques)

**Barre d'outils Plotly :**
- 📷 **Camera** : Télécharger en PNG
- 🔍 **Zoom** : Zoom +/-
- 🖱️ **Pan** : Déplacer la vue
- 🏠 **Home** : Réinitialiser
- 📊 **Autoscale** : Ajuster automatiquement

---

## 🔍 Détection d'Anomalies

### Section Principale

#### Graphique Scatter
- **Points verts** : Transactions normales
- **Losanges rouges** : Anomalies détectées
- **Taille** : Les anomalies sont plus grandes

**Tooltip (au survol) :**
```
⚠️ ANOMALIE: Achat Apple Store
Date: 15/03/2021 (lun)
Montant: 1,250.00€
Catégorie: Electronics
```

#### Top 5 Anomalies
Tableau des 5 anomalies les plus importantes :
- Date
- Description
- Montant
- Catégorie
- Jour de la semaine

**Interprétation :**
- **Anomalie légitime** : Achat exceptionnel normal
- **Anomalie suspecte** : À vérifier (fraude ?)

---

## 📋 Tableau des Transactions

### Options d'Affichage

#### 🔍 Checkbox "Afficher uniquement les anomalies"
- **Coché** : Affiche seulement les transactions suspectes
- **Décoché** : Affiche toutes les transactions (par défaut)

#### 📊 Dropdown "Nombre de lignes"
- **50** : Par défaut
- **100** : Pour plus de détails
- **200** / **500** : Analyse approfondie
- **Tout** : Toutes les transactions (peut être lent)

### Colonnes du Tableau

| Colonne | Description | Exemple |
|---------|-------------|---------|
| **Statut** | Normal ou Anomalie | ✓ Normal |
| **Date** | Date de la transaction | 04/01/2021 |
| **Description** | Libellé | Coffee at Starbucks |
| **Catégorie** | Catégorie principale | Dining Out |
| **Sous-Catégorie** | Sous-catégorie | Coffee |
| **Montant** | Montant avec signe | -5,00 € |
| **Jour** | Jour de la semaine | lun |

### Interactions
- **Tri** : Cliquez sur les en-têtes de colonnes
- **Recherche** : Utilisez Ctrl+F dans votre navigateur
- **Export** : Cliquez sur le bouton "Download" (en haut à droite)

---

## 💡 Astuces & Bonnes Pratiques

### 🎯 Analyse Rapide (5 min)

1. **KPIs** : Vérifiez le solde net
2. **Graphique solde** : Tendance générale
3. **Anomalies** : Regardez s'il y en a
4. **Top catégories** : Identifiez les postes importants

### 🔬 Analyse Approfondie (30 min)

1. **Filtrer par période** : Analysez mois par mois
2. **Sunburst** : Explorez chaque catégorie en profondeur
3. **Jour de semaine** : Identifiez les patterns
4. **Anomalies** : Vérifiez chaque transaction suspecte
5. **Prédiction** : Anticipez les 6 prochains mois

### 📊 Optimisation Budget

1. **Identifiez les dépenses récurrentes** :
   - Graphique "Dépenses par Catégorie"
   - Filtrez par catégorie spécifique

2. **Trouvez les patterns** :
   - Graphique "Par Jour de Semaine"
   - Évitez les achats impulsifs (weekend ?)

3. **Détectez les excès** :
   - Section "Anomalies"
   - Questionnez chaque dépense élevée

4. **Anticipez l'avenir** :
   - Graphique "Évolution du Solde"
   - Ajustez vos habitudes si tendance négative

---

## 🔄 Workflows Recommandés

### Workflow Hebdomadaire

```
1. Charger le CSV mis à jour
2. Vérifier les KPIs de la semaine
3. Consulter les nouvelles anomalies
4. Ajuster les catégories si nécessaire
```

### Workflow Mensuel

```
1. Analyser l'évolution du solde
2. Comparer revenus vs dépenses du mois
3. Identifier les catégories problématiques
4. Planifier le mois suivant avec les prédictions
```

### Workflow Trimestriel

```
1. Analyse approfondie avec tous les filtres
2. Exporter les données pour reporting
3. Revoir les objectifs budgétaires
4. Ajuster la stratégie financière
```

---

## ❓ FAQ - Questions Fréquentes

### Comment interpréter un score de prédiction faible ?
**R :** Un score <50% indique que le modèle a besoin de plus de données historiques. C'est normal avec un petit dataset (<500 transactions).

### Pourquoi certaines dépenses ne sont pas marquées comme anomalies ?
**R :** Le modèle prend en compte le contexte (jour + catégorie). Une dépense élevée peut être normale si elle correspond au pattern habituel.

### Puis-je changer les couleurs ?
**R :** Oui ! Éditez `config.py` et modifiez le dictionnaire `COLOR_PALETTE`.

### Comment exporter mes données ?
**R :** Utilisez le bouton "Download" sur le tableau des transactions pour exporter en CSV.

### L'application est lente, que faire ?
**R :** 
1. Réduisez la plage de dates
2. Limitez le nombre de lignes dans le tableau
3. Filtrez par catégories spécifiques

### Comment ajouter de nouvelles transactions ?
**R :** Modifiez votre fichier CSV, puis rechargez-le via la sidebar.

---

## 🆘 Résolution de Problèmes

### Problème : Graphiques vides
**Solutions :**
1. Vérifiez vos filtres (dates, catégories)
2. Assurez-vous d'avoir des données dans la période sélectionnée
3. Réinitialisez les filtres

### Problème : Anomalies non détectées
**Solutions :**
1. Le modèle nécessite minimum 20 transactions
2. Vérifiez que vous avez des dépenses variées
3. Le taux est paramétré à 5% (normal)

### Problème : Prédictions incohérentes
**Solutions :**
1. Besoin de plus de données historiques (>6 mois)
2. Vérifiez la qualité des données (pas de doublons)
3. Le modèle apprend des patterns passés

---

## 📞 Support

**Documentation :**
- `README_V2.md` : Documentation complète
- `QUICKSTART.md` : Démarrage rapide
- `DEPLOYMENT.md` : Guide de déploiement

**Tests :**
```bash
python test_simple.py
```

**Communauté :**
- GitHub Issues pour les bugs
- GitHub Discussions pour les questions

---

## 🎓 Ressources Supplémentaires

### Comprendre les Modèles ML

**RandomForest (Prédiction) :**
- Combine plusieurs arbres de décision
- Capture les patterns temporels (mois + jour)
- Plus robuste que la régression linéaire

**IsolationForest (Anomalies) :**
- Isole les points atypiques
- Analyse multi-dimensionnelle
- Ne nécessite pas de labellisation

### Tutoriels Vidéo (à créer)
1. Prise en main rapide (5 min)
2. Analyse approfondie (15 min)
3. Personnalisation avancée (20 min)

---

**Bon tracking financier ! 💰📈**

*Mis à jour : 11 Février 2026*
