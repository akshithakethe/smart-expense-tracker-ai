import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime, timedelta
import joblib
import os

class MLPredictionModel:
    def __init__(self):
        self.model = None
        self.model_path = "ml_models/expense_predictor.pkl"
        
    def train_model(self, expenses):
        """Train Random Forest model on past expenses"""
        if len(expenses) < 10:
            return {"error": "Need at least 10 expenses for training"}
        
        df = pd.DataFrame(expenses)
        df['date'] = pd.to_datetime(df['date'])
        df['day'] = df['date'].dt.day
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.dayofweek
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        features = ['day', 'month', 'day_of_week', 'is_weekend']
        X = df[features].values
        y = df['amount'].values
        
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X, y)
        
        os.makedirs("ml_models", exist_ok=True)
        joblib.dump(self.model, self.model_path)
        
        # Calculate accuracy
        predictions = self.model.predict(X)
        mae = np.mean(np.abs(y - predictions))
        accuracy = max(0, 100 - (mae / np.mean(y) * 100))
        
        return {"status": "trained", "accuracy": round(accuracy, 1), "samples": len(expenses)}
    
    def predict_future(self, days=30):
        """Predict expenses for next N days"""
        if self.model is None and os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        
        if self.model is None:
            return None
        
        predictions = []
        for i in range(days):
            future_date = datetime.now() + timedelta(days=i+1)
            features = np.array([[
                future_date.day,
                future_date.month,
                future_date.weekday(),
                1 if future_date.weekday() >= 5 else 0
            ]])
            pred = self.model.predict(features)[0]
            predictions.append({
                "date": future_date.strftime("%Y-%m-%d"),
                "predicted_amount": round(max(0, pred), 2)
            })
        
        return predictions
