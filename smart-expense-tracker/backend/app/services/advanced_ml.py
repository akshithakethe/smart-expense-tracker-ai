import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import os
from datetime import datetime, timedelta

class AdvancedMLModels:
    def __init__(self):
        self.expense_predictor = None
        self.fraud_detector = None
        self.pattern_cluster = None
        self.recommendation_model = None
        self.scaler = StandardScaler()
        self.models_path = "ml_models/"
        
    # ============ 1. EXPENSE PREDICTION (ML Forecasting) ============
    def train_expense_predictor(self, expenses):
        """Train Random Forest model to predict future expenses"""
        if len(expenses) < 30:
            return {"status": "error", "message": "Need at least 30 expenses for training"}
        
        df = pd.DataFrame(expenses)
        df['date'] = pd.to_datetime(df['date'])
        df['day'] = df['date'].dt.day
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.dayofweek
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        features = ['day', 'month', 'day_of_week', 'is_weekend']
        X = df[features].values
        y = df['amount'].values
        
        self.expense_predictor = RandomForestRegressor(n_estimators=100, random_state=42)
        self.expense_predictor.fit(X, y)
        
        os.makedirs(self.models_path, exist_ok=True)
        joblib.dump(self.expense_predictor, self.models_path + "expense_predictor.pkl")
        
        predictions = self.expense_predictor.predict(X)
        mae = mean_absolute_error(y, predictions)
        r2 = r2_score(y, predictions)
        
        return {
            "status": "success",
            "mae": round(mae, 2),
            "r2_score": round(r2, 3),
            "accuracy": round((1 - mae/y.mean()) * 100, 1) if y.mean() > 0 else 0
        }
    
    def predict_future_expenses(self, days=7):
        """Predict expenses for next N days"""
        if self.expense_predictor is None:
            if os.path.exists(self.models_path + "expense_predictor.pkl"):
                self.expense_predictor = joblib.load(self.models_path + "expense_predictor.pkl")
            else:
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
            pred = self.expense_predictor.predict(features)[0]
            predictions.append({
                "date": future_date.strftime("%Y-%m-%d"),
                "predicted_amount": round(max(0, pred), 2),
                "day_type": "Weekend" if future_date.weekday() >= 5 else "Weekday"
            })
        
        return predictions
    
    # ============ 2. FRAUD DETECTION (Anomaly Detection) ============
    def train_fraud_detector(self, transactions):
        """Train Isolation Forest for fraud detection"""
        if len(transactions) < 20:
            return {"status": "error", "message": "Need at least 20 transactions"}
        
        df = pd.DataFrame(transactions)
        df['amount_normalized'] = (df['amount'] - df['amount'].mean()) / (df['amount'].std() + 1)
        df['hour'] = pd.to_datetime(df['date']).dt.hour
        df['amount_velocity'] = df['amount'].rolling(window=3, min_periods=1).mean().fillna(df['amount'])
        
        features = df[['amount_normalized', 'hour', 'amount_velocity']].fillna(0).values
        
        self.fraud_detector = IsolationForest(contamination=0.1, random_state=42)
        self.fraud_detector.fit(features)
        
        joblib.dump(self.fraud_detector, self.models_path + "fraud_detector.pkl")
        
        df['fraud_score'] = self.fraud_detector.score_samples(features)
        
        return {
            "status": "success",
            "transactions_analyzed": len(transactions),
            "suspicious_count": int((df['fraud_score'] < -0.1).sum())
        }
    
    def check_transaction(self, amount, hour, avg_amount):
        """Check if a transaction is fraudulent"""
        if self.fraud_detector is None:
            if os.path.exists(self.models_path + "fraud_detector.pkl"):
                self.fraud_detector = joblib.load(self.models_path + "fraud_detector.pkl")
            else:
                return {"is_fraud": False, "confidence": 0}
        
        amount_norm = (amount - avg_amount) / (avg_amount + 1)
        features = np.array([[amount_norm, hour, amount]]).reshape(1, -1)
        
        prediction = self.fraud_detector.predict(features)[0]
        score = self.fraud_detector.score_samples(features)[0]
        
        is_fraud = prediction == -1
        confidence = min(95, max(50, int((1 - abs(score)) * 100))) if is_fraud else 100 - int(abs(score) * 50)
        
        return {
            "is_fraud": is_fraud,
            "confidence": confidence,
            "risk_level": "High" if is_fraud and confidence > 70 else "Medium" if is_fraud else "Low"
        }
    
    # ============ 3. SPENDING PATTERN ANALYSIS (Clustering) ============
    def analyze_spending_patterns(self, expenses):
        """Use K-Means clustering to identify spending patterns"""
        if len(expenses) < 10:
            return {"error": "Need more data"}
        
        df = pd.DataFrame(expenses)
        df['date'] = pd.to_datetime(df['date'])
        df['hour'] = df['date'].dt.hour
        df['day_of_week'] = df['date'].dt.dayofweek
        
        features = df[['amount', 'hour', 'day_of_week']].values
        features_scaled = self.scaler.fit_transform(features)
        
        n_clusters = min(4, max(2, len(expenses) // 10))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        df['cluster'] = kmeans.fit_predict(features_scaled)
        
        patterns = []
        for i in range(n_clusters):
            cluster_data = df[df['cluster'] == i]
            if len(cluster_data) > 0:
                patterns.append({
                    "pattern_id": i,
                    "size_percentage": round(len(cluster_data) / len(df) * 100, 1),
                    "avg_amount": round(cluster_data['amount'].mean(), 2),
                    "common_time": f"{int(cluster_data['hour'].mode().iloc[0])}:00" if not cluster_data['hour'].mode().empty else "Various",
                    "primary_category": cluster_data['category'].mode().iloc[0] if not cluster_data['category'].mode().empty else "Mixed"
                })
        
        joblib.dump(kmeans, self.models_path + "pattern_cluster.pkl")
        
        return {"patterns": patterns, "total_patterns": n_clusters}
    
    # ============ 4. SMART RECOMMENDATIONS ============
    def generate_recommendations(self, expenses):
        """Generate smart saving recommendations"""
        if len(expenses) < 20:
            return []
        
        df = pd.DataFrame(expenses)
        recommendations = []
        
        category_spending = df.groupby('category')['amount'].sum().sort_values(ascending=False)
        total = df['amount'].sum()
        
        for category, amount in category_spending.head(3).items():
            if amount > total * 0.3:
                recommendations.append({
                    "type": "High Spending Alert",
                    "category": category,
                    "message": f"⚠️ High spending in {category}: ₹{amount:.0f}",
                    "suggestion": f"Set a monthly budget of ₹{amount * 0.7:.0f} for {category}",
                    "priority": "High"
                })
        
        df['hour'] = pd.to_datetime(df['date']).dt.hour
        night_spending = df[df['hour'] >= 20]['amount'].sum()
        if night_spending > total * 0.25:
            recommendations.append({
                "type": "Night Spending Alert",
                "message": f"🌙 Late-night spending: ₹{night_spending:.0f}",
                "suggestion": "Try to avoid purchases after 8 PM",
                "priority": "Medium"
            })
        
        return recommendations
    
    # ============ 5. ADVANCED FINANCIAL HEALTH SCORE ============
    def calculate_advanced_health_score(self, income, expenses, savings_goals, monthly_bills):
        """Calculate enhanced ML-based financial health score"""
        total_expenses = sum(e['amount'] for e in expenses)
        savings_rate = (income - total_expenses) / income if income > 0 else 0
        
        savings_score = min(40, savings_rate * 100)
        diversity_score = min(30, len(set(e['category'] for e in expenses)) * 6)
        consistency_score = self._calculate_consistency_score(expenses)
        emergency_score = 30 if savings_rate >= 0.3 else 20 if savings_rate >= 0.2 else 10 if savings_rate >= 0.1 else 5
        
        total_score = savings_score + diversity_score + consistency_score + emergency_score
        
        if total_score >= 80:
            status = "Excellent"
            advice = "Keep up the great financial habits!"
        elif total_score >= 60:
            status = "Good"
            advice = "Small improvements can make a big difference"
        elif total_score >= 40:
            status = "Fair"
            advice = "Focus on increasing savings rate"
        else:
            status = "Needs Improvement"
            advice = "Consider creating a strict budget"
        
        return {
            "score": round(total_score, 2),
            "status": status,
            "advice": advice,
            "savings_rate": round(savings_rate * 100, 1),
            "factors": {
                "savings": round(savings_score, 1),
                "diversity": round(diversity_score, 1),
                "consistency": round(consistency_score, 1),
                "emergency": round(emergency_score, 1)
            }
        }
    
    def _calculate_consistency_score(self, expenses):
        if len(expenses) < 10:
            return 15
        amounts = [e['amount'] for e in expenses]
        mean = np.mean(amounts)
        if mean == 0:
            return 15
        cv = np.std(amounts) / mean
        if cv < 0.5:
            return 25
        elif cv < 1:
            return 15
        else:
            return 5
