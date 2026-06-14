import re

class AIExpenseTracker:
    
    def categorize_expense(self, description, merchant, amount):
        """Auto-categorize expenses based on keywords"""
        keywords = {
            'Food': ['swiggy', 'zomato', 'restaurant', 'cafe', 'pizza', 'starbucks', 'mcdonalds', 'kfc'],
            'Transport': ['uber', 'ola', 'metro', 'bus', 'fuel', 'petrol', 'taxi', 'train', 'auto'],
            'Shopping': ['amazon', 'flipkart', 'myntra', 'mall', 'zara', 'shopping', 'ajio', 'nykaa'],
            'Entertainment': ['netflix', 'prime', 'hotstar', 'cinema', 'movie', 'spotify', 'youtube'],
            'Bills': ['electricity', 'water', 'gas', 'wifi', 'broadband', 'rent', 'bill', 'mobile'],
            'Healthcare': ['pharmacy', 'doctor', 'hospital', 'medicine', 'clinic', 'health'],
            'Groceries': ['grocery', 'vegetables', 'fruits', 'dairy', 'bigbasket', 'dmart', 'reliance']
        }
        
        text = f"{description} {merchant}".lower()
        
        for category, words in keywords.items():
            if any(word in text for word in words):
                return category
        return 'Other'
    
    def predict_next_month_expenses(self, historical_data):
        """Predict next month's expenses"""
        if len(historical_data) < 3:
            return None
        
        total = sum(e['amount'] for e in historical_data[-3:])
        avg = total / 3
        return round(avg, 2)
    
    def detect_overspending(self, current_spending, budgets):
        """Detect overspending alerts"""
        alerts = []
        for category, spent in current_spending.items():
            if category in budgets:
                budget = budgets[category]
                if spent > budget:
                    alerts.append(f"⚠️ Overspent in {category}: ₹{spent} (Budget: ₹{budget})")
                elif spent > budget * 0.8:
                    alerts.append(f"⚠️ Close to limit in {category}: {int((spent/budget)*100)}% used")
        return alerts
    
    def recommend_budget(self, income, history):
        """Suggest budget allocation"""
        return {
            'Food': income * 0.15,
            'Transport': income * 0.10,
            'Bills': income * 0.20,
            'Shopping': income * 0.10,
            'Entertainment': income * 0.05,
            'Healthcare': income * 0.05,
            'Groceries': income * 0.15,
            'Other': income * 0.10,
            'Savings': income * 0.10
        }
    
    def calculate_financial_health(self, income, expenses):
        """Calculate financial health score"""
        total_expenses = sum(e['amount'] for e in expenses)
        if income == 0:
            return {'score': 0, 'status': 'Set income first'}
        
        savings_rate = (income - total_expenses) / income
        
        if savings_rate >= 0.3:
            score = 90
            status = "Excellent"
        elif savings_rate >= 0.2:
            score = 75
            status = "Good"
        elif savings_rate >= 0.1:
            score = 60
            status = "Fair"
        else:
            score = 40
            status = "Needs Improvement"
        
        return {'score': score, 'status': status, 'savings_rate': f"{savings_rate*100:.1f}%"}
    
    def process_voice_command(self, text):
        """Parse voice commands"""
        patterns = [
            r'add (\d+) (?:rupees?|rs) for (.+)',
            r'spent (\d+) on (.+)',
            r'(\d+) (?:rupees?|rs) (?:for|on) (.+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                amount = float(match.group(1))
                description = match.group(2)
                return {
                    'success': True,
                    'amount': amount,
                    'description': description,
                    'category': self.categorize_expense(description, '', amount)
                }
        
        return {'success': False, 'message': 'Could not understand. Try: "add 500 for food"'}