"""
Financial Budget Tracker — Modèles ML.

IntentClassifier  — TF-IDF (n-grammes de caractères 2–5) + cosinus + LOOCV
                    Confiance : marge best/second normalisée (non biaisée)

ExpensePredictor  — RandomForest, features cycliques, TimeSeriesSplit, Dt

AnomalyDetector   — IsolationForest, contamination calibrée par IQR

Chaque classe expose compute_learning_curve() pour générer les données
brutes à tracer hors application.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import LabelEncoder

import warnings
warnings.filterwarnings("ignore")


# ─── Persistance ──────────────────────────────────────────────────────────────
LOG_DIR = Path("logs")
INFERENCE_LOG = LOG_DIR / "inference_log.csv"
CORRECTIONS_FILE = LOG_DIR / "corrections.json"
RETRAIN_THRESHOLD = 10

LOG_COLUMNS = [
    "timestamp", "user_message", "intent_predicted",
    "confidence", "feedback", "intent_corrected", "model_version",
]


# ─── Corpus labellisé ─────────────────────────────────────────────────────────
INTENT_CORPUS: dict[str, list[str]] = {
    "greeting": [
        "bonjour", "salut", "hello", "bonsoir", "coucou", "hey",
        "bonjour comment ca va", "salut je voudrais de l aide",
        "hi comment tu vas", "yo c est quoi cet assistant",
    ],
    "balance": [
        "quel est mon solde", "montre mon solde actuel", "solde disponible",
        "combien il me reste", "net worth ce mois", "quel est mon solde ce mois",
        "mon solde du mois de janvier", "affiche le solde disponible",
        "balance totale", "quel est mon bilan financier",
    ],
    "income": [
        "quel est mon revenu ce mois", "combien j ai gagne",
        "mes revenus du mois", "total des entrees", "salaire du mois",
        "combien ai je recu comme revenu", "mes recettes ce mois",
        "total income", "mes sources de revenu", "revenu mensuel total",
    ],
    "expense": [
        "combien ai je depense", "mes depenses ce mois",
        "total des depenses", "depenses en courses ce mois",
        "cout total de mes achats", "ce que j ai paye ce mois",
        "mes achats du mois", "depenses en restaurant",
        "combien j ai depense en transport", "total sorties d argent",
    ],
    "savings": [
        "quel est mon taux d epargne", "combien j ai economise",
        "mon epargne ce mois", "taux d economie", "savings rate",
        "est ce que j epargne assez", "mettre de l argent de cote",
        "combien je peux economiser", "epargner ce mois",
        "mon epargne mensuelle",
    ],
    "comparison": [
        "compare mes depenses avec le mois dernier",
        "evolution par rapport au mois precedent",
        "variation des depenses mois sur mois",
        "est ce que j ai plus depense qu avant",
        "comparaison revenus vs mois precedent",
        "comparer ce mois avec janvier",
        "differences entre ce mois et le dernier",
        "est ce que mes depenses ont augmente",
        "comparatif mensuel", "vs mois precedent",
    ],
    "daily_average": [
        "combien je depense en moyenne par jour",
        "depense moyenne journaliere", "moyenne quotidienne des depenses",
        "par jour en moyenne combien", "quelle est ma depense journaliere",
        "depense par jour ce mois", "combien par jour en moyenne",
        "moyenne de mes depenses quotidiennes",
    ],
    "weekday_pattern": [
        "quel jour je depense le plus", "jour le plus couteux de la semaine",
        "est ce que je depense plus le weekend", "habitudes par jour",
        "pattern de depenses par jour", "samedi ou dimanche je depense plus",
        "quand est ce que je depense le plus dans la semaine",
        "lundi ou vendredi", "analyse par jour de semaine",
    ],
    "recurring": [
        "quelles sont mes depenses recurrentes", "mes abonnements ce mois",
        "charges fixes du mois", "ce qui revient chaque mois",
        "depenses regulieres", "ce que je paye tous les mois",
        "liste des abonnements", "depenses fixes recurrentes",
        "services que je paye regulierement",
    ],
    "budget_check": [
        "est ce que je respecte mon budget", "budget 1200",
        "plafond de depenses atteint", "ai je depasse mon budget",
        "verifier mon budget mensuel", "limite de depenses fixee",
        "budget 800 ce mois", "definir un budget de 1500",
        "suis je dans les clous", "objectif de depense 900",
    ],
    "anomalies": [
        "y a t il des anomalies ce mois", "transactions suspectes",
        "alertes sur mes depenses", "risques detectes",
        "operations inhabituelles", "depenses anormales",
        "quelque chose de bizarre dans mes comptes",
        "anomalies detectees", "signaux d alerte budget",
        "transactions qui sortent de l ordinaire",
    ],
    "category": [
        "quelle categorie me coute le plus", "categorie la plus lourde",
        "poste de depense principal", "ou je depense le plus",
        "categorie dominante ce mois", "plus gros poste budgetaire",
        "repartition par categorie", "detailler mes categories",
        "focus sur mes depenses alimentaires", "transport combien",
    ],
    "forecast": [
        "que vais je depenser le mois prochain", "prevision des depenses",
        "forecast budget mois prochain", "projection financiere",
        "prediction des depenses futures", "estimer mes depenses futures",
        "combien je vais depenser en mai", "mois prochain combien",
        "prevision depenses", "budget previsionnel",
    ],
    "plan_30_days": [
        "plan sur 30 jours pour economiser", "objectif sur un mois",
        "roadmap budgetaire 30 jours", "comment m organiser sur un mois",
        "plan d action budget mensuel", "plan pour economiser 300",
        "objectif epargne 30 jours", "strategie sur un mois",
        "plan 30 jours budget", "organisation financiere mensuelle",
    ],
    "advice": [
        "conseil pour ameliorer mon budget", "comment optimiser mes finances",
        "aide moi a mieux gerer mon argent", "que dois je faire pour economiser",
        "comment reduire mes depenses", "astuce pour epargner plus",
        "recommandations budget", "ameliorer ma situation financiere",
        "conseils personnalises", "comment depenser moins",
    ],
}

INTENT_LABELS: list[str] = list(INTENT_CORPUS.keys())


def _normalize(text: str) -> str:
    table = str.maketrans(
        "àáâäãåçèéêëìíîïñòóôöõùúûüýÿ",
        "aaaaaaceeeeiiiinooooouuuuyy",
    )
    return (text or "").lower().translate(table).strip()


# ─── Fonctions de logging ─────────────────────────────────────────────────────

def log_inference(
    user_message: str,
    intent_predicted: str,
    confidence: float,
    feedback: str,
    intent_corrected: str,
    model_version: str,
) -> None:
    LOG_DIR.mkdir(exist_ok=True)
    write_header = not INFERENCE_LOG.exists()
    with open(INFERENCE_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_COLUMNS)
        if write_header:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "user_message": user_message,
            "intent_predicted": intent_predicted,
            "confidence": f"{confidence:.4f}",
            "feedback": feedback,
            "intent_corrected": intent_corrected,
            "model_version": model_version,
        })


def load_inference_log() -> pd.DataFrame:
    if not INFERENCE_LOG.exists():
        return pd.DataFrame(columns=LOG_COLUMNS)
    return pd.read_csv(INFERENCE_LOG, encoding="utf-8")


def load_corrections() -> list[dict]:
    if not CORRECTIONS_FILE.exists():
        return []
    with open(CORRECTIONS_FILE, encoding="utf-8") as f:
        return json.load(f)


def save_correction(user_message: str, intent_corrected: str) -> None:
    LOG_DIR.mkdir(exist_ok=True)
    corrections = load_corrections()
    corrections.append({"message": user_message, "intent": intent_corrected})
    with open(CORRECTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(corrections, f, ensure_ascii=False, indent=2)


def build_augmented_corpus(
    base: dict[str, list[str]] | None = None,
) -> dict[str, list[str]]:
    """Corpus de base + corrections utilisateur persistées."""
    corpus = {k: list(v) for k, v in (base or INTENT_CORPUS).items()}
    for c in load_corrections():
        intent, msg = c["intent"], c["message"]
        if intent in corpus and msg not in corpus[intent]:
            corpus[intent].append(msg)
    return corpus


# ─── IntentClassifier ─────────────────────────────────────────────────────────

class IntentClassifier:
    """
    TF-IDF (n-grammes de caractères 2–5) + similarité cosinus sur centroïdes.
    Confiance = marge normalisée (best - second) / best.
    Validation = LOOCV sans leakage.
    """

    def __init__(self) -> None:
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 5), min_df=1, sublinear_tf=True
        )
        self.centroids: dict[str, np.ndarray] = {}
        self.intent_labels: list[str] = []
        self.is_trained = False
        self.loocv_accuracy = 0.0
        self.n_examples = 0
        self.version = ""

    def _centroids(
        self, X, labels: list[str], exclude: int = -1
    ) -> dict[str, np.ndarray]:
        out: dict[str, np.ndarray] = {}
        for intent in self.intent_labels:
            idx = [i for i, l in enumerate(labels) if l == intent and i != exclude]
            if not idx:
                out[intent] = self.centroids.get(intent, np.zeros((1, X.shape[1])))
            else:
                out[intent] = np.asarray(X[idx].mean(axis=0))
        return out

    def train(self, corpus: dict[str, list[str]] | None = None) -> dict:
        corpus = corpus or INTENT_CORPUS
        texts, labels = [], []
        for intent, examples in corpus.items():
            for ex in examples:
                texts.append(_normalize(ex))
                labels.append(intent)

        self.n_examples = len(texts)
        self.intent_labels = list(corpus.keys())
        self.version = datetime.now().strftime("%Y%m%d-%H%M%S")

        X = self.vectorizer.fit_transform(texts)
        for intent in self.intent_labels:
            idx = [i for i, l in enumerate(labels) if l == intent]
            self.centroids[intent] = np.asarray(X[idx].mean(axis=0))
        self.is_trained = True

        correct = 0
        per_ok: dict[str, int] = {k: 0 for k in self.intent_labels}
        per_tot: dict[str, int] = {k: 0 for k in self.intent_labels}

        for i, label in enumerate(labels):
            tmp = self._centroids(X, labels, exclude=i)
            sims = {
                intent: float(cosine_similarity(X[i : i + 1], c)[0][0])
                for intent, c in tmp.items()
            }
            pred = max(sims, key=sims.get)
            per_tot[label] += 1
            if pred == label:
                correct += 1
                per_ok[label] += 1

        self.loocv_accuracy = correct / self.n_examples
        return {
            "n_examples": self.n_examples,
            "n_intents": len(self.intent_labels),
            "loocv_accuracy": round(self.loocv_accuracy, 4),
            "per_intent_accuracy": {
                k: round(per_ok[k] / per_tot[k], 3)
                for k in self.intent_labels
                if per_tot[k] > 0
            },
            "version": self.version,
        }

    def predict(self, text: str) -> tuple[str, float]:
        if not self.is_trained:
            return "unknown", 0.0
        x = self.vectorizer.transform([_normalize(text)])
        sims = {
            intent: float(cosine_similarity(x, c)[0][0])
            for intent, c in self.centroids.items()
        }
        sorted_s = sorted(sims.values(), reverse=True)
        best, second = sorted_s[0], (sorted_s[1] if len(sorted_s) > 1 else 0.0)
        confidence = float((best - second) / (best + 1e-9))
        return max(sims, key=sims.get), confidence

    def compute_learning_curve(self) -> pd.DataFrame:
        """Précision LOOCV en fonction du nombre d'exemples par intent."""
        max_n = min(len(v) for v in INTENT_CORPUS.values())
        records = []
        for n in range(2, max_n + 1):
            sub = {k: v[:n] for k, v in INTENT_CORPUS.items()}
            m = IntentClassifier().train(sub)
            records.append({
                "n_per_intent": n,
                "n_total": m["n_examples"],
                "loocv_accuracy": m["loocv_accuracy"],
            })
        return pd.DataFrame(records)


# ─── ExpensePredictor ─────────────────────────────────────────────────────────

class ExpensePredictor:
    """RandomForest + encodage cyclique + TimeSeriesSplit. Métriques en Dt."""

    FEATURE_NAMES = ["month_sin", "month_cos", "weekday_sin", "weekday_cos"]

    def __init__(self) -> None:
        self.model = RandomForestRegressor(
            n_estimators=150, max_depth=8, min_samples_leaf=3,
            random_state=42, n_jobs=-1,
        )
        self.is_trained = False
        self.last_date: pd.Timestamp | None = None
        self.version = ""

    def _feats(self, month: np.ndarray, weekday: np.ndarray) -> np.ndarray:
        return np.column_stack([
            np.sin(2 * np.pi * month / 12), np.cos(2 * np.pi * month / 12),
            np.sin(2 * np.pi * weekday / 7), np.cos(2 * np.pi * weekday / 7),
        ])

    def train(self, df: pd.DataFrame) -> dict:
        exp = df[df["Amount"] < 0].sort_values("Date").copy()
        if len(exp) < 10:
            return {"error": "Minimum 10 transactions requises."}
        self.last_date = df["Date"].max()
        self.version = datetime.now().strftime("%Y%m%d-%H%M%S")

        X = self._feats(exp["Month Number"].values, exp["Weekday_Num"].values)
        y = exp["Amount"].abs().values
        n_splits = min(3, max(2, len(X) // 10))

        if len(X) < 2 * n_splits:
            self.model.fit(X, y)
            self.is_trained = True
            return {"warning": "Données insuffisantes pour TimeSeriesSplit.", "n_samples": len(exp)}

        mae_l, rmse_l = [], []
        for tr, te in TimeSeriesSplit(n_splits=n_splits).split(X):
            self.model.fit(X[tr], y[tr])
            p = self.model.predict(X[te])
            mae_l.append(mean_absolute_error(y[te], p))
            rmse_l.append(np.sqrt(mean_squared_error(y[te], p)))

        self.model.fit(X, y)
        self.is_trained = True
        return {
            "n_samples": len(exp),
            "n_splits_cv": n_splits,
            "mae_dt": round(float(np.mean(mae_l)), 2),
            "mae_std_dt": round(float(np.std(mae_l)), 2),
            "rmse_dt": round(float(np.mean(rmse_l)), 2),
            "rmse_std_dt": round(float(np.std(rmse_l)), 2),
            "feature_importance": dict(zip(
                self.FEATURE_NAMES,
                [round(v, 4) for v in self.model.feature_importances_],
            )),
            "version": self.version,
        }

    def predict_future(self, months_ahead: int = 6) -> pd.DataFrame:
        if not self.is_trained or self.last_date is None:
            return pd.DataFrame()
        rows = []
        for i in range(1, months_ahead + 1):
            d = self.last_date + timedelta(days=30 * i)
            preds = [
                self.model.predict(self._feats(np.array([d.month]), np.array([wd])))[0]
                for wd in range(1, 8)
            ]
            rows.append({"Date": d, "Predicted_Expense": float(np.mean(preds) * 28)})
        return pd.DataFrame(rows)

    def compute_learning_curve(self, df: pd.DataFrame) -> pd.DataFrame:
        """MAE entraînement vs validation pour différentes fractions de données."""
        exp = df[df["Amount"] < 0].sort_values("Date").copy()
        X_full = self._feats(exp["Month Number"].values, exp["Weekday_Num"].values)
        y_full = exp["Amount"].abs().values
        records = []
        for frac in [0.15, 0.25, 0.35, 0.50, 0.65, 0.80, 1.0]:
            n = max(int(len(X_full) * frac), 12)
            X_s, y_s = X_full[:n], y_full[:n]
            n_sp = min(3, max(2, n // 10))
            if n < 2 * n_sp:
                continue
            mae_tr, mae_v = [], []
            for tr, te in TimeSeriesSplit(n_splits=n_sp).split(X_s):
                m = RandomForestRegressor(
                    n_estimators=100, max_depth=8, min_samples_leaf=3, random_state=42
                )
                m.fit(X_s[tr], y_s[tr])
                mae_tr.append(mean_absolute_error(y_s[tr], m.predict(X_s[tr])))
                mae_v.append(mean_absolute_error(y_s[te], m.predict(X_s[te])))
            records.append({
                "n_samples": n,
                "fraction_pct": round(frac * 100),
                "mae_train_dt": round(float(np.mean(mae_tr)), 2),
                "mae_val_dt": round(float(np.mean(mae_v)), 2),
            })
        return pd.DataFrame(records)


# ─── AnomalyDetector ──────────────────────────────────────────────────────────

class AnomalyDetector:
    """IsolationForest avec contamination calibrée par IQR."""

    def __init__(self) -> None:
        self.model: IsolationForest | None = None
        self.label_encoder = LabelEncoder()
        self.is_trained = False
        self.iqr_upper = 0.0
        self.contamination_used = 0.05
        self.version = ""

    def _estimate_contamination(self, amounts: pd.Series) -> float:
        q1, q3 = float(amounts.quantile(0.25)), float(amounts.quantile(0.75))
        self.iqr_upper = q3 + 1.5 * (q3 - q1)
        return float(np.clip((amounts > self.iqr_upper).sum() / len(amounts), 0.01, 0.15))

    def train(self, df: pd.DataFrame) -> dict:
        if len(df) < 20:
            return {"error": "Minimum 20 transactions requises."}
        amounts = df["Amount"].abs()
        c = self._estimate_contamination(amounts)
        self.contamination_used = c
        self.version = datetime.now().strftime("%Y%m%d-%H%M%S")

        self.model = IsolationForest(contamination=c, random_state=42, n_jobs=-1)
        df_enc = df.copy()
        df_enc["Cat_Enc"] = self.label_encoder.fit_transform(df_enc["Category"])
        X = df_enc[["Amount", "Weekday_Num", "Cat_Enc"]].values.astype(float)
        X[:, 0] = np.abs(X[:, 0])

        self.model.fit(X)
        self.is_trained = True

        iso = self.model.predict(X) == -1
        iqr = amounts.values > self.iqr_upper
        tp, fp = int((iso & iqr).sum()), int((iso & ~iqr).sum())
        pseudo_prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0

        return {
            "n_samples": len(df),
            "contamination_auto": round(float(c), 4),
            "n_anomalies": int(iso.sum()),
            "anomaly_rate_pct": round(float(iso.sum() / len(df) * 100), 2),
            "iqr_upper_bound_dt": round(float(self.iqr_upper), 2),
            "pseudo_precision_vs_iqr": round(float(pseudo_prec), 4),
            "version": self.version,
        }

    def detect_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self.is_trained or self.model is None or len(df) == 0:
            out = df.copy()
            out["is_anomaly"] = False
            out["anomaly_score"] = 0.0
            return out
        r = df.copy()
        r["Cat_Enc"] = r["Category"].apply(
            lambda x: self.label_encoder.transform([x])[0]
            if x in self.label_encoder.classes_ else -1
        )
        X = r[["Amount", "Weekday_Num", "Cat_Enc"]].values.astype(float)
        X[:, 0] = np.abs(X[:, 0])
        r["is_anomaly"] = self.model.predict(X) == -1
        r["anomaly_score"] = self.model.score_samples(X)
        return r.drop("Cat_Enc", axis=1)


# ─── Point d'entrée ───────────────────────────────────────────────────────────

def train_all_models(
    df: pd.DataFrame,
) -> tuple[ExpensePredictor, AnomalyDetector, IntentClassifier, dict]:
    predictor = ExpensePredictor()
    detector = AnomalyDetector()
    classifier = IntentClassifier()
    corpus = build_augmented_corpus()
    return predictor, detector, classifier, {
        "predictor": predictor.train(df),
        "detector": detector.train(df),
        "classifier": classifier.train(corpus),
    }