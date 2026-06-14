from datetime import datetime

class GamificationEngine:
    def __init__(self):
        self.badges = {
            "first_expense": {"name": "🌟 First Step", "description": "Added your first expense"},
            "7_day_streak": {"name": "🔥 7-Day Streak", "description": "Tracked expenses for 7 consecutive days"},
            "30_day_streak": {"name": "💪 30-Day Warrior", "description": "Tracked expenses for 30 consecutive days"},
            "savings_master": {"name": "💰 Savings Master", "description": "Saved 30% or more of your income"},
            "category_explorer": {"name": "🗺️ Category Explorer", "description": "Used 5+ different categories"},
        }
    
    def calculate_streak(self, expenses):
        if not expenses:
            return 0
        dates = sorted(set([e.date.date() for e in expenses]))
        streak = 1
        current = 1
        for i in range(1, len(dates)):
            if (dates[i] - dates[i-1]).days == 1:
                current += 1
                streak = max(streak, current)
            else:
                current = 1
        return streak
    
    def get_earned_badges(self, expenses, income, total_expenses):
        earned = []
        if len(expenses) >= 1:
            earned.append(self.badges["first_expense"])
        
        streak = self.calculate_streak(expenses)
        if streak >= 7:
            earned.append(self.badges["7_day_streak"])
        if streak >= 30:
            earned.append(self.badges["30_day_streak"])
        
        if income > 0 and (income - total_expenses) / income >= 0.3:
            earned.append(self.badges["savings_master"])
        
        categories = set(e.category for e in expenses)
        if len(categories) >= 5:
            earned.append(self.badges["category_explorer"])
        
        return earned
    
    def get_next_badges(self, expenses, income, total_expenses):
        next_badges = []
        streak = self.calculate_streak(expenses)
        if streak < 7:
            next_badges.append({"badge": "🔥 7-Day Streak", "progress": f"{streak}/7 days"})
        elif streak < 30:
            next_badges.append({"badge": "💪 30-Day Warrior", "progress": f"{streak}/30 days"})
        
        if income > 0:
            savings_rate = (income - total_expenses) / income * 100
            if savings_rate < 30:
                next_badges.append({"badge": "💰 Savings Master", "progress": f"{savings_rate:.0f}/30%"})
        
        categories = set(e.category for e in expenses)
        if len(categories) < 5:
            next_badges.append({"badge": "🗺️ Category Explorer", "progress": f"{len(categories)}/5 categories"})
        
        return next_badges
