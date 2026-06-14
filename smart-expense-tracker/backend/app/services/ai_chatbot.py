import re
from datetime import datetime

class AIFinanceChatbot:
    def __init__(self):
        self.context = {}
    
    def get_response(self, user_query, user_data):
        query = user_query.lower()
        expenses = user_data.get('expenses', [])
        total = sum(e['amount'] for e in expenses) if expenses else 0
        income = user_data.get('income', 0)
        savings = income - total
        
        if "why overspend" in query or "why did i overspend" in query:
            return self._analyze_overspending(expenses)
        elif "where spend" in query or "spending breakdown" in query or "where did i spend" in query:
            return self._spending_breakdown(expenses)
        elif "save money" in query or "saving tip" in query or "how to save" in query:
            return self._saving_tips(expenses, income)
        elif "budget advice" in query or "recommend budget" in query:
            return self._budget_advice(expenses, income)
        elif "health score" in query or "financial health" in query:
            savings_rate = (savings / income * 100) if income > 0 else 0
            return f"Your Financial Health Score is {savings_rate:.0f}/100. {'Excellent!' if savings_rate >= 30 else 'Good' if savings_rate >= 20 else 'Needs improvement'}"
        elif "prediction" in query or "future spend" in query or "next expense" in query:
            avg_expense = total / len(expenses) if expenses else 0
            return f"Based on your pattern, your next expense may be around ₹{avg_expense:.0f}"
        else:
            return self._general_advice(expenses, income, savings)
    
    def _analyze_overspending(self, expenses):
        if not expenses:
            return "No expenses yet. Start tracking to get insights!"
        from collections import defaultdict
        cat_totals = defaultdict(float)
        for e in expenses:
            cat_totals[e['category']] += e['amount']
        top_cat = max(cat_totals, key=cat_totals.get)
        top_amount = cat_totals[top_cat]
        return f"📊 Your highest spending is {top_cat}: ₹{top_amount:.0f}. Consider setting a budget for this category."
    
    def _spending_breakdown(self, expenses):
        if not expenses:
            return "Add expenses to see your breakdown!"
        from collections import defaultdict
        cat_totals = defaultdict(float)
        for e in expenses:
            cat_totals[e['category']] += e['amount']
        total = sum(cat_totals.values())
        breakdown = ", ".join([f"{cat}: ₹{amt:.0f} ({amt/total*100:.0f}%)" for cat, amt in cat_totals.items()])
        return f"📊 Your spending breakdown: {breakdown}"
    
    def _saving_tips(self, expenses, income):
        if not expenses:
            return "Start tracking to get personalized saving tips!"
        total = sum(e['amount'] for e in expenses)
        savings_rate = ((income - total) / income * 100) if income > 0 else 0
        tips = []
        if savings_rate < 20:
            tips.append("💡 Aim to save at least 20% of your income")
        from collections import defaultdict
        cat_totals = defaultdict(float)
        for e in expenses:
            cat_totals[e['category']] += e['amount']
        if cat_totals.get('Food', 0) > income * 0.15:
            tips.append("🍔 Reduce food delivery expenses by cooking at home")
        if cat_totals.get('Shopping', 0) > 3000:
            tips.append("🛍️ Try a 30-day no-buy challenge for shopping")
        return "\n".join(tips) if tips else "🌟 Great job! Your spending pattern looks healthy!"
    
    def _budget_advice(self, expenses, income):
        if income == 0:
            return "Please set your monthly income first to get budget advice"
        total = sum(e['amount'] for e in expenses) if expenses else 0
        remaining = income - total
        return f"💰 You have ₹{remaining:.0f} remaining. Recommended: Food 15%, Transport 10%, Shopping 10%, Savings 20%"
    
    def _general_advice(self, expenses, income, savings):
        if not expenses:
            return "👋 I'm your AI Finance Assistant! Ask me: 'Why did I overspend?', 'Where did I spend?', 'Saving tips', or 'Health score'"
        if savings > 0:
            return f"👍 Great work! You've saved ₹{savings:.0f} this month. Keep tracking!"
        return "⚠️ You've spent more than your income. Ask me for saving tips!"
