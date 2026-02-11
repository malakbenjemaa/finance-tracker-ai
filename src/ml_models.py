"""
Module Machine Learning pour prédictions et détection d'anomalies.
Utilise RandomForest pour les prévisions et IsolationForest pour les anomalies.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from datetime import datetime, timedelta
from typing import Tuple, List
import warnings
warnings.filterwarnings('ignore')


class ExpensePredictor:
    """
    Modèle de prédiction des dépenses basé sur RandomForest.
    Utilise Month Number et Weekday pour capturer la saisonnalité.
    """
    
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.is_trained = False
        self.feature_names = ['Month Number', 'Weekday_Num']
        self.last_date = None  # Stocke la dernière date du dataset
    
    def train(self, df: pd.DataFrame) -> dict:
        """
        Entraîne le modèle sur les données historiques.
        
        Args:
            df: DataFrame avec les données historiques
            
        Returns:
            Dict avec les métriques d'entraînement
        """
        # Préparation des features
        expense_df = df[df['Amount'] < 0].copy()
        
        if len(expense_df) < 10:
            return {'error': 'Pas assez de données pour entraîner le modèle (minimum 10 transactions)'}
        
        # Stocker la dernière date du dataset pour les prédictions
        self.last_date = df['Date'].max()
        
        # Features: Month Number, Weekday
        X = expense_df[self.feature_names].values
        y = expense_df['Amount'].abs().values
        
        # Split train/test
        if len(X) > 20:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
        else:
            X_train, X_test, y_train, y_test = X, X, y, y
        
        # Entraînement
        self.model.fit(X_train, y_train)
        self.is_trained = True
        
        # Évaluation
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test) if len(X) > 20 else train_score
        
        return {
            'train_score': float(train_score),
            'test_score': float(test_score),
            'n_samples': len(expense_df),
            'feature_importance': dict(zip(
                self.feature_names,
                self.model.feature_importances_.tolist()
            ))
        }
    
    def predict_future(self, months_ahead: int = 6) -> pd.DataFrame:
        """
        Prédit les dépenses pour les N prochains mois à partir de la dernière date du dataset.
        
        Args:
            months_ahead: Nombre de mois à prédire
            
        Returns:
            DataFrame avec les prédictions
        """
        if not self.is_trained or self.last_date is None:
            return pd.DataFrame()
        
        # Génération des dates futures à partir de la dernière date du dataset
        start_date = self.last_date
        future_dates = []
        predictions = []
        
        for i in range(1, months_ahead + 1):
            future_date = start_date + timedelta(days=30 * i)
            month_num = future_date.month
            
            # Prédiction pour chaque jour de la semaine
            weekly_predictions = []
            for weekday in range(1, 8):
                X_pred = np.array([[month_num, weekday]])
                pred = self.model.predict(X_pred)[0]
                weekly_predictions.append(pred)
            
            # Moyenne hebdomadaire * 4 = estimation mensuelle
            monthly_pred = np.mean(weekly_predictions) * 4 * 7
            
            future_dates.append(future_date)
            predictions.append(monthly_pred)
        
        return pd.DataFrame({
            'Date': future_dates,
            'Predicted_Expense': predictions
        })


class AnomalyDetector:
    """
    Détecteur d'anomalies contextuel utilisant IsolationForest.
    Prend en compte Amount, Weekday et Category pour détecter les transactions anormales.
    """
    
    def __init__(self):
        self.model = IsolationForest(
            contamination=0.05,  # 5% des transactions considérées comme anomalies
            random_state=42,
            n_jobs=-1
        )
        self.label_encoder = LabelEncoder()
        self.is_trained = False
    
    def train(self, df: pd.DataFrame) -> dict:
        """
        Entraîne le détecteur d'anomalies.
        
        Args:
            df: DataFrame avec les transactions
            
        Returns:
            Dict avec les métriques
        """
        if len(df) < 20:
            return {'error': 'Pas assez de données pour la détection d\'anomalies (minimum 20 transactions)'}
        
        # Encodage des catégories
        df_encoded = df.copy()
        df_encoded['Category_Encoded'] = self.label_encoder.fit_transform(df_encoded['Category'])
        
        # Features: Amount (abs), Weekday_Num, Category_Encoded
        X = df_encoded[['Amount', 'Weekday_Num', 'Category_Encoded']].values
        X[:, 0] = np.abs(X[:, 0])  # Valeur absolue du montant
        
        # Entraînement
        self.model.fit(X)
        self.is_trained = True
        
        # Prédiction sur les données d'entraînement
        predictions = self.model.predict(X)
        n_anomalies = (predictions == -1).sum()
        
        return {
            'n_samples': len(df),
            'n_anomalies': int(n_anomalies),
            'anomaly_rate': float(n_anomalies / len(df) * 100)
        }
    
    def detect_anomalies(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Détecte les anomalies dans le DataFrame.
        
        Args:
            df: DataFrame avec les transactions
            
        Returns:
            DataFrame avec colonne 'is_anomaly' ajoutée
        """
        if not self.is_trained or len(df) == 0:
            df_result = df.copy()
            df_result['is_anomaly'] = False
            df_result['anomaly_score'] = 0.0
            return df_result
        
        df_result = df.copy()
        
        # Encodage des catégories (gestion des nouvelles catégories)
        df_result['Category_Encoded'] = df_result['Category'].apply(
            lambda x: self.label_encoder.transform([x])[0] 
            if x in self.label_encoder.classes_ 
            else -1
        )
        
        # Features
        X = df_result[['Amount', 'Weekday_Num', 'Category_Encoded']].values
        X[:, 0] = np.abs(X[:, 0])
        
        # Détection
        predictions = self.model.predict(X)
        scores = self.model.score_samples(X)
        
        df_result['is_anomaly'] = predictions == -1
        df_result['anomaly_score'] = scores
        df_result = df_result.drop('Category_Encoded', axis=1)
        
        return df_result


def train_all_models(df: pd.DataFrame) -> Tuple[ExpensePredictor, AnomalyDetector, dict]:
    """
    Entraîne tous les modèles ML sur le dataset.
    
    Args:
        df: DataFrame avec toutes les données
        
    Returns:
        Tuple (predictor, detector, metrics)
    """
    metrics = {}
    
    # Entraînement du prédicteur
    predictor = ExpensePredictor()
    predictor_metrics = predictor.train(df)
    metrics['predictor'] = predictor_metrics
    
    # Entraînement du détecteur d'anomalies
    detector = AnomalyDetector()
    detector_metrics = detector.train(df)
    metrics['detector'] = detector_metrics
    
    return predictor, detector, metrics
