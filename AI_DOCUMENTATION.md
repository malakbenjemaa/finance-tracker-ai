# Documentation IA — Financial Budget Tracker

Documentation technique des modèles d'intelligence artificielle intégrés au tableau de bord de suivi budgétaire.

Projet réalisé dans le cadre du module **"IA dans l'ingénierie des systèmes"** par **Malak Ben Jemaa** et **Lina Mrad**.

---

## Table des matières

1. [Vue d'ensemble du pipeline ML](#1-vue-densemble-du-pipeline-ml)
2. [Modèle 1 — Prédiction des dépenses (RandomForest)](#2-modèle-1--prédiction-des-dépenses-randomforest)
3. [Modèle 2 — Détection d'anomalies (IsolationForest)](#3-modèle-2--détection-danomalies-isolationforest)
4. [Modèle 3 — Classification d'intentions (TF-IDF + Cosinus)](#4-modèle-3--classification-dintentions-tf-idf--cosinus)
5. [Validation et métriques](#5-validation-et-métriques)
6. [Système d'apprentissage continu](#6-système-dapprentissage-continu)
7. [Courbes d'apprentissage](#7-courbes-dapprentissage)
8. [Limitations et perspectives](#8-limitations-et-perspectives)

---

## 1. Vue d'ensemble du pipeline ML

À chaque démarrage de l'application, trois modèles s'entraînent séquentiellement sur le jeu de données complet :

```
Dataset.csv
    │
    ├─► load_and_prepare_data()
    │       Nettoyage, parsing, calcul Amount, encodage Weekday_Num
    │
    ├─► ExpensePredictor.train()
    │       Entraîne RandomForest sur les transactions négatives
    │       Retourne MAE, RMSE (en Dt), importances de features
    │
    ├─► AnomalyDetector.train()
    │       Calcule la contamination par IQR
    │       Entraîne IsolationForest
    │       Retourne taux d'anomalies, pseudo-précision vs IQR
    │
    └─► IntentClassifier.train()
            Charge le corpus + corrections utilisateur
            Ajuste TF-IDF, calcule centroïdes, valide par LOOCV
            Retourne précision LOOCV par intent
```

Les trois modèles sont ensuite utilisés en temps réel : le `ExpensePredictor` génère une projection sur 6 mois, l'`AnomalyDetector` annote chaque transaction visible, et l'`IntentClassifier` route les questions de l'assistant.

---

## 2. Modèle 1 — Prédiction des dépenses (RandomForest)

### 2.1 Objectif

Estimer le montant total des dépenses pour les 6 mois suivant la dernière transaction enregistrée, en apprenant les patterns saisonniers et hebdomadaires depuis l'historique.

### 2.2 Algorithme — Random Forest Regressor

Un Random Forest est un **ensemble de N arbres de décision** entraînés en parallèle sur des sous-échantillons aléatoires des données (bagging). La prédiction finale est la moyenne des prédictions individuelles :

$$\hat{y} = \frac{1}{N} \sum_{k=1}^{N} T_k(\mathbf{x})$$

où $T_k(\mathbf{x})$ est la prédiction du $k$-ième arbre pour un vecteur de features $\mathbf{x}$.

Chaque arbre est construit par partitionnement récursif de l'espace des features. À chaque nœud, le split est choisi pour minimiser l'impureté MSE (Mean Squared Error) sur le sous-ensemble considéré :

$$\text{MSE}_{nœud} = \frac{1}{n} \sum_{i=1}^{n} (y_i - \bar{y})^2$$

Le bagging et la sélection aléatoire de features à chaque nœud réduisent la variance sans augmenter le biais, ce qui rend le Random Forest robuste au sur-apprentissage.

**Hyperparamètres utilisés :**

| Paramètre | Valeur | Justification |
|-----------|--------|---------------|
| `n_estimators` | 150 | Stabilité des prédictions |
| `max_depth` | 8 | Limite le sur-apprentissage |
| `min_samples_leaf` | 3 | Régularisation supplémentaire |
| `random_state` | 42 | Reproductibilité |

### 2.3 Ingénierie des features — Encodage cyclique

Les mois et les jours de la semaine sont des variables **cycliques** : décembre (12) précède janvier (1), dimanche précède lundi. Un encodage entier ordinal crée une discontinuité artificielle (12 → 1) que le modèle interprète à tort comme un grand saut.

La solution est l'**encodage sin/cos** qui projette chaque valeur sur le cercle unité :

$$\text{month\_sin} = \sin\!\left(\frac{2\pi \cdot m}{12}\right), \quad \text{month\_cos} = \cos\!\left(\frac{2\pi \cdot m}{12}\right)$$

$$\text{weekday\_sin} = \sin\!\left(\frac{2\pi \cdot d}{7}\right), \quad \text{weekday\_cos} = \cos\!\left(\frac{2\pi \cdot d}{7}\right)$$

où $m \in \{1, \dots, 12\}$ est le numéro du mois et $d \in \{1, \dots, 7\}$ le jour de la semaine.

Chaque transaction est donc représentée par un vecteur à **4 dimensions** :

$$\mathbf{x} = (\text{month\_sin},\ \text{month\_cos},\ \text{weekday\_sin},\ \text{weekday\_cos})$$

La distance euclidienne entre deux mois consécutifs est désormais uniforme, quelle que soit la position dans l'année.

**Importance des features** (indicative, issue d'une session d'entraînement typique) :

| Feature | Importance moyenne |
|---------|-------------------|
| `month_sin` | ~0.30 |
| `month_cos` | ~0.28 |
| `weekday_cos` | ~0.22 |
| `weekday_sin` | ~0.20 |

### 2.4 Prédiction sur l'horizon futur

Pour chaque mois futur $i \in \{1, \dots, 6\}$, la dépense mensuelle prévue est estimée en moyennant les prédictions sur les 7 jours de la semaine puis en extrapolant à 4 semaines :

$$\hat{D}_i = \left(\frac{1}{7} \sum_{d=1}^{7} \hat{y}(m_i, d)\right) \times 28$$

où $\hat{y}(m_i, d)$ est la prédiction du modèle pour le mois $m_i$ et le jour $d$, et $\times 28$ correspond à une approximation d'un mois de 4 semaines.

Une **bande de confiance de ±15 %** est affichée autour de la courbe prédite pour matérialiser l'incertitude du modèle.

---

## 3. Modèle 2 — Détection d'anomalies (IsolationForest)

### 3.1 Objectif

Identifier les transactions dont le montant, le jour de la semaine ou la catégorie sont statistiquement atypiques par rapport au comportement général de l'historique.

### 3.2 Algorithme — Isolation Forest

L'Isolation Forest repose sur le principe que les **anomalies sont rares et distinctes** : elles sont donc plus faciles à isoler par des partitions aléatoires de l'espace que les points normaux.

Pour chaque arbre d'isolation, l'algorithme :
1. Sélectionne aléatoirement une feature $q$.
2. Choisit un seuil de coupure $p$ uniformément dans l'intervalle $[\min(q), \max(q)]$.
3. Répète récursivement jusqu'à ce que chaque observation soit isolée.

Le **score d'anomalie** d'une observation est basé sur sa profondeur d'isolation moyenne $h(\mathbf{x})$ sur les $N$ arbres :

$$s(\mathbf{x}, n) = 2^{-\frac{\mathbb{E}[h(\mathbf{x})]}{c(n)}}$$

où $c(n) = 2H(n-1) - \frac{2(n-1)}{n}$ est la profondeur d'isolation moyenne pour un échantillon de taille $n$, et $H(k) = \ln(k) + \gamma$ est le nombre harmonique ($\gamma \approx 0.5772$, constante d'Euler–Mascheroni).

Un score $s \to 1$ indique une anomalie (isolation rapide), $s \to 0$ indique un point normal (isolation lente).

**Features utilisées :**

| Feature | Description |
|---------|-------------|
| `Amount` (valeur absolue) | Montant de la transaction |
| `Weekday_Num` | Jour de la semaine (1–7) |
| `Category_Encoded` | Catégorie encodée par `LabelEncoder` |

### 3.3 Calibration automatique de la contamination

La contamination $\epsilon$ (proportion attendue d'anomalies) est calculée automatiquement par la **règle IQR (Interquartile Range)** plutôt que fixée arbitrairement :

$$Q_1 = \text{quantile}_{25\%}(|A|), \quad Q_3 = \text{quantile}_{75\%}(|A|)$$

$$\text{IQR} = Q_3 - Q_1$$

$$\text{seuil IQR} = Q_3 + 1.5 \times \text{IQR}$$

$$\epsilon = \text{clip}\!\left(\frac{\#\{|A_i| > \text{seuil IQR}\}}{n},\ 0.01,\ 0.15\right)$$

où $A$ est le vecteur des montants absolus et $n$ le nombre de transactions. Le clipping garantit que la contamination reste dans l'intervalle $[1\%, 15\%]$ quelles que soient les données.

### 3.4 Pseudo-précision vs IQR

En l'absence de ground truth labellisée (il n'existe pas de liste de "vraies" anomalies), la qualité de la détection est estimée par la **concordance avec le seuil IQR** comme proxy objectif :

$$\text{Pseudo-précision} = \frac{\text{TP}}{\text{TP} + \text{FP}}$$

où :
- **TP** : transactions flaggées par IsolationForest **et** dépassant le seuil IQR
- **FP** : transactions flaggées par IsolationForest mais **sous** le seuil IQR

Les FP ne sont pas nécessairement de fausses alertes : IsolationForest peut détecter des anomalies contextuelles (montant normal mais jour ou catégorie inhabituels) que le seuil IQR ne voit pas. Cette métrique doit donc être interprétée comme un indicateur de cohérence partielle, pas de précision absolue.

---

## 4. Modèle 3 — Classification d'intentions (TF-IDF + Cosinus)

### 4.1 Objectif

Identifier l'intention d'un message utilisateur parmi 15 catégories prédéfinies (solde, dépenses, revenus, épargne, comparaison, etc.) pour router la question vers la logique de réponse appropriée.

### 4.2 Représentation des textes — TF-IDF

**TF-IDF** (Term Frequency — Inverse Document Frequency) transforme chaque texte en vecteur numérique en pondérant l'importance relative de chaque terme.

Le module utilise des **n-grammes de caractères** (séquences de 2 à 5 caractères consécutifs) plutôt que des mots entiers. Cela rend la représentation robuste aux fautes de frappe et aux variations morphologiques ("depense", "depenses", "depenser" partagent les mêmes n-grammes).

**TF (Term Frequency) avec lissage logarithmique :**

$$\text{TF}(t, d) = 1 + \log(f_{t,d})$$

où $f_{t,d}$ est le nombre d'occurrences du n-gramme $t$ dans le document $d$. Le `sublinear_tf=True` applique ce lissage pour éviter que les termes très fréquents dominent.

**IDF (Inverse Document Frequency) :**

$$\text{IDF}(t) = \log\!\left(\frac{1 + n}{1 + \text{df}(t)}\right) + 1$$

où $n$ est le nombre total de documents et $\text{df}(t)$ le nombre de documents contenant le n-gramme $t$. Les n-grammes présents dans tous les exemples (non discriminants) reçoivent un poids faible.

**Score TF-IDF :**

$$\text{TF-IDF}(t, d) = \text{TF}(t, d) \times \text{IDF}(t)$$

Les vecteurs sont normalisés en norme L2 pour que la similarité cosinus soit indépendante de la longueur des textes.

**Paramètres :**

| Paramètre | Valeur |
|-----------|--------|
| `analyzer` | `char_wb` (n-grammes de caractères avec bords de mots) |
| `ngram_range` | `(2, 5)` |
| `sublinear_tf` | `True` |
| `min_df` | `1` |

### 4.3 Centroïdes par intent

Le classificateur ne prédit pas en cherchant l'exemple le plus proche (k-NN), mais en comparant le message au **centroïde vectoriel** de chaque intent. Le centroïde de l'intent $c$ est la moyenne arithmétique des vecteurs TF-IDF de tous ses exemples d'entraînement :

$$\boldsymbol{\mu}_c = \frac{1}{|S_c|} \sum_{i \in S_c} \mathbf{x}_i$$

où $S_c$ est l'ensemble des indices des exemples labellisés avec l'intent $c$ et $\mathbf{x}_i$ le vecteur TF-IDF normalisé de l'exemple $i$.

### 4.4 Similarité cosinus

La classification attribue au message $\mathbf{q}$ l'intent dont le centroïde est le plus proche en termes de **similarité cosinus** :

$$\text{sim}(\mathbf{q}, \boldsymbol{\mu}_c) = \frac{\mathbf{q} \cdot \boldsymbol{\mu}_c}{\|\mathbf{q}\| \cdot \|\boldsymbol{\mu}_c\|}$$

$$\hat{c} = \arg\max_{c} \ \text{sim}(\mathbf{q}, \boldsymbol{\mu}_c)$$

La similarité cosinus est préférée à la distance euclidienne car elle est invariante à la norme des vecteurs et mesure uniquement l'alignement directionnel dans l'espace TF-IDF.

### 4.5 Score de confiance — Marge normalisée

L'ancienne formule (`best_score / total × n_intents`) produisait systématiquement 100% de confiance car le facteur multiplicatif compensait toujours le ratio. La formule actuelle est la **marge normalisée** :

$$\text{confiance} = \frac{s_1 - s_2}{s_1 + \varepsilon}$$

où $s_1$ est le score cosinus du meilleur intent, $s_2$ celui du second meilleur, et $\varepsilon = 10^{-9}$ est un terme de stabilité numérique.

Cette marge vaut :
- $\to 1$ quand le meilleur intent domine clairement (signal fort, peu d'ambiguïté)
- $\to 0$ quand deux intents ont des scores proches (question ambiguë)

**Exemples observés :**

| Message | Intent prédit | Confiance |
|---------|--------------|-----------|
| "mes dépenses ce mois" | `expense` | ~29% |
| "compare avec le mois dernier" | `comparison` | ~75% |
| "bonjour" | `greeting` | ~70% |
| "je veux savoir" | `advice` | ~2% |

### 4.6 Corpus d'entraînement

Le corpus comprend **146 exemples** répartis sur **15 intents** (environ 10 exemples par intent) :

| Intent | Exemples |
|--------|---------|
| `greeting` | "bonjour", "salut", "hello", ... |
| `balance` | "quel est mon solde", "solde disponible", ... |
| `income` | "mes revenus du mois", "combien j'ai gagné", ... |
| `expense` | "mes dépenses ce mois", "combien ai-je dépensé", ... |
| `savings` | "mon épargne ce mois", "taux d'épargne", ... |
| `comparison` | "compare avec le mois dernier", "variation mois sur mois", ... |
| `daily_average` | "dépense moyenne par jour", "combien par jour", ... |
| `weekday_pattern` | "jour le plus coûteux", "dépenses le weekend", ... |
| `recurring` | "dépenses récurrentes", "mes abonnements", ... |
| `budget_check` | "ai-je dépassé mon budget", "budget 1200", ... |
| `anomalies` | "transactions suspectes", "anomalies détectées", ... |
| `category` | "catégorie dominante", "où je dépense le plus", ... |
| `forecast` | "prévision mois prochain", "budget prévisionnel", ... |
| `plan_30_days` | "plan 30 jours", "objectif épargne", ... |
| `advice` | "conseil pour mon budget", "comment réduire", ... |

---

## 5. Validation et métriques

### 5.1 TimeSeriesSplit — ExpensePredictor

Les données financières sont temporellement ordonnées : utiliser un split aléatoire crée un **data leakage** (le modèle voit des données futures pendant l'entraînement). La validation correcte utilise `TimeSeriesSplit` avec $K$ folds :

Pour $K = 3$ folds sur $n$ observations triées chronologiquement :

| Fold | Entraînement | Test |
|------|-------------|------|
| 1 | $[1, \lfloor n/4 \rfloor]$ | $[\lfloor n/4 \rfloor + 1, \lfloor n/2 \rfloor]$ |
| 2 | $[1, \lfloor n/2 \rfloor]$ | $[\lfloor n/2 \rfloor + 1, \lfloor 3n/4 \rfloor]$ |
| 3 | $[1, \lfloor 3n/4 \rfloor]$ | $[\lfloor 3n/4 \rfloor + 1, n]$ |

Les données de test sont **toujours postérieures** aux données d'entraînement.

**MAE (Mean Absolute Error) :**

$$\text{MAE} = \frac{1}{n_{test}} \sum_{i=1}^{n_{test}} |y_i - \hat{y}_i|$$

Interprétation directe : l'erreur moyenne en Dt sur chaque transaction individuelle.

**RMSE (Root Mean Squared Error) :**

$$\text{RMSE} = \sqrt{\frac{1}{n_{test}} \sum_{i=1}^{n_{test}} (y_i - \hat{y}_i)^2}$$

Le RMSE pénalise plus fortement les grandes erreurs que la MAE. Un écart important RMSE >> MAE indique la présence de transactions ponctuelles très mal prédites (dépenses exceptionnelles hors pattern).

Les métriques sont rapportées en moyenne et écart-type sur les $K$ folds :

$$\overline{\text{MAE}} \pm \sigma_{\text{MAE}} = \frac{1}{K}\sum_{k=1}^{K} \text{MAE}_k \pm \sqrt{\frac{1}{K}\sum_{k=1}^{K}(\text{MAE}_k - \overline{\text{MAE}})^2}$$

### 5.2 Leave-One-Out Cross-Validation — IntentClassifier

Avec ~10 exemples par intent, un split train/test standard sacrifierait trop de données. La validation **LOOCV** (Leave-One-Out Cross-Validation) est donc utilisée : pour chaque exemple $i$, le centroïde de sa classe est recalculé **en excluant cet exemple**, puis la classification est effectuée :

$$\boldsymbol{\mu}_c^{(-i)} = \frac{1}{|S_c| - \mathbf{1}[i \in S_c]} \sum_{j \in S_c,\, j \neq i} \mathbf{x}_j$$

$$\hat{c}_i = \arg\max_{c} \ \text{sim}(\mathbf{x}_i, \boldsymbol{\mu}_c^{(-i)})$$

La précision LOOCV est :

$$\text{Acc}_{\text{LOOCV}} = \frac{\#\{i : \hat{c}_i = c_i\}}{n}$$

Cette procédure garantit l'absence de data leakage : l'exemple testé n'a jamais contribué à la construction du classifieur évalué.

**Précision observée sur le corpus actuel :** 64.4 % (146 exemples, 15 intents).

---

## 6. Système d'apprentissage continu

### 6.1 Boucle de feedback

```
Utilisateur pose une question
        │
        ▼
IntentClassifier.predict(message)
        │
        ▼
Réponse affichée + boutons [Correct] / [Corriger → intent réel]
        │
        ├─ Correct ──► log_inference(feedback="correct")
        │
        └─ Corriger ─► save_correction(message, intent_réel)
                        log_inference(feedback="corrected")
                        correction_count += 1
                        │
                        └─ Si correction_count >= 10
                               ► Bouton ré-entraînement visible
```

### 6.2 Corpus augmenté

La fonction `build_augmented_corpus()` fusionne le corpus statique et les corrections persistées :

```
corpus_augmenté = corpus_original ∪ {(message, intent) | corrections.json}
```

Le corpus augmenté est utilisé à chaque ré-entraînement déclenché manuellement. Les nouvelles phrases s'ajoutent comme exemples supplémentaires dans l'intent corrigé, ce qui améliore la précision LOOCV à mesure que le système accumule du feedback.

### 6.3 Journal d'inférences

Chaque appel à `IntentClassifier.predict()` depuis l'assistant est enregistré dans `logs/inference_log.csv` avec le schéma suivant :

| Colonne | Type | Description |
|---------|------|-------------|
| `timestamp` | ISO 8601 | Horodatage de l'inférence |
| `user_message` | str | Message brut de l'utilisateur |
| `intent_predicted` | str | Intent prédit par le modèle |
| `confidence` | float | Score de confiance (marge normalisée) |
| `feedback` | str | `"correct"`, `"corrected"` ou `""` |
| `intent_corrected` | str | Intent réel si correction, sinon identique au prédit |
| `model_version` | str | Horodatage de la version du modèle (`YYYYMMDD-HHMMSS`) |

Ce fichier est la source des graphiques de distribution des scores de confiance affichés dans l'onglet **Modèles**.

---

## 7. Courbes d'apprentissage

Les courbes d'apprentissage permettent de diagnostiquer le comportement des modèles et d'estimer le gain attendu de données supplémentaires. Elles sont calculées à la demande dans l'onglet **Modèles** pour ne pas ralentir le démarrage.

### 7.1 Courbe d'apprentissage — RandomForest

Le jeu de données est partitionné en fractions croissantes $f \in \{15\%, 25\%, 35\%, 50\%, 65\%, 80\%, 100\%\}$. Pour chaque fraction, un RandomForest est entraîné et évalué par TimeSeriesSplit. La courbe trace MAE entraînement et MAE validation en fonction de $n$ :

**Lecture :**
- Un écart croissant MAE_val >> MAE_train indique du **sur-apprentissage** (variance élevée) → augmenter `min_samples_leaf` ou réduire `max_depth`.
- Des valeurs élevées convergentes indiquent du **sous-apprentissage** (biais élevé) → ajouter des features ou augmenter la complexité.
- Des courbes qui convergent en se rejoignant indiquent que le modèle est bien calibré mais manque de données.

### 7.2 Courbe d'apprentissage — Classificateur

Pour chaque valeur $n \in \{2, 3, \dots, 10\}$ (nombre d'exemples par intent), un classificateur est entraîné sur le sous-corpus correspondant et évalué par LOOCV. La courbe trace la précision LOOCV en fonction de $n$.

**Lecture :**
- Une précision qui croît encore à $n = 10$ indique que l'ajout d'exemples est prioritaire.
- Une précision qui se stabilise avant $n = 10$ indique que la limite est architecturale (il faut améliorer le modèle, pas le corpus).
- La ligne pointillée à 80 % matérialise l'objectif de précision cible.

---

## 8. Limitations et perspectives

### Limitations actuelles

**Volume de données.** Avec ~486 transactions sur ~4 mois, le jeu de données est insuffisant pour que le RandomForest apprenne des patterns saisonniers robustes. Les métriques TimeSeriesSplit sont réelles mais à prendre avec réserve : 3 folds sur 4 mois signifie des périodes de test très courtes.

**Features limitées.** Le ExpensePredictor n'utilise que 4 features (encodage cyclique du mois et du weekday). Des features plus riches — moyenne mobile des 3 derniers mois par catégorie, indicateur de weekend, tendance linéaire — réduiraient significativement la MAE.

**Pseudo-précision IsolationForest.** En l'absence de transactions labellisées comme anomalies, la pseudo-précision vs IQR est un proxy, pas une mesure de précision réelle. Les "faux positifs" peuvent être de vraies anomalies contextuelles que IQR ne détecte pas.

**Taille du corpus classificateur.** 64.4 % de précision LOOCV avec 10 exemples par intent est honnête mais insuffisant pour un usage en production. La courbe d'apprentissage indique que la précision croît encore à 10 exemples : l'ajout de 10 à 20 exemples supplémentaires par intent est la priorité.

### Perspectives d'amélioration

**Features supplémentaires pour ExpensePredictor.** Moyenne mobile par catégorie, ratio dépenses/revenus du mois précédent, indicateur début/fin de mois, encoding de la catégorie dominante.

**Classificateur basé sur sentence-transformers.** Remplacer TF-IDF par des embeddings contextuels pré-entraînés (ex. `paraphrase-multilingual-MiniLM-L12-v2`) permettrait de généraliser à des formulations très différentes du corpus sans réentraînement.

**Ground truth anomalies.** Implémenter un mécanisme de validation explicite des anomalies par l'utilisateur ("cette transaction était-elle vraiment anormale ?") pour construire un jeu de données labellisé et remplacer l'IsolationForest par un classificateur supervisé.

**Tracking de drift.** Logger les métriques de validation à chaque démarrage pour détecter une dégradation progressive des performances au fil du temps (concept drift lié à l'évolution des habitudes de dépenses).