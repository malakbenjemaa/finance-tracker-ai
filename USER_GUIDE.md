# Guide Utilisateur - Financial Budget Tracker

Ce guide décrit l'utilisation minimale de l'application.

Lancement
- Activer l'environnement virtuel (Windows PowerShell): `.\venv\Scripts\Activate.ps1`
- Installer dépendances: `pip install -r requirements.txt`
- Lancer: `streamlit run app_v2.py`

Données
- Format CSV attendu: `Date;Description;Debit;Credit;Sub-category;Category;Category Type;Month Number;Weekday;Amount`
- Séparateur: `;` | Encodage: `ISO-8859-1`
- Le champ `Amount` est calculé comme `Credit - Debit` si absent
- Devise par défaut: Dinar tunisien (Dt)

Fonctions principales
- KPI: Revenus, Dépenses, Solde
- Graphiques: Évolution du solde, Sunburst catégories, Revenus vs Dépenses, Détection d'anomalies
- ML: prédiction (6 mois) et détection d'anomalies (Isolation Forest)

Dépannage
- Si le CSV ne charge pas: vérifier séparateur et encodage
- Si modules manquent: `pip install -r requirements.txt`

Pour détails avancés, consultez les fichiers dans `src/`.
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
