from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from models.database import User, Expense, Budget, get_db
from services.ai_services import AIExpenseTracker

router = APIRouter()
ai_service = AIExpenseTracker()

# ============ AUTHENTICATION ============

@router.post("/auth/register")
async def register(username: str, email: str, password: str, db: Session = Depends(get_db)):
    existing = db.query(User).filter((User.username == username) | (User.email == email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    user = User(username=username, email=email, hashed_password=password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User created", "user_id": user.id}

@router.post("/auth/login")
async def login(username: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == username).first()
    if not user or user.hashed_password != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful", "user_id": user.id, "username": user.username}

# ============ EXPENSES ============

@router.post("/expenses/add")
async def add_expense(user_id: int, amount: float, description: str, merchant: str, date: str = None, db: Session = Depends(get_db)):
    category = ai_service.categorize_expense(description, merchant, amount)
    expense_date = datetime.strptime(date, "%Y-%m-%d") if date else datetime.now()
    expense = Expense(user_id=user_id, amount=amount, description=description, merchant=merchant, category=category, date=expense_date)
    db.add(expense)
    db.commit()
    return {"message": "Expense added", "expense_id": expense.id, "category": category}

@router.get("/expenses/{user_id}")
async def get_expenses(user_id: int, limit: int = 50, db: Session = Depends(get_db)):
    expenses = db.query(Expense).filter(Expense.user_id == user_id).order_by(Expense.date.desc()).limit(limit).all()
    return [{"id": e.id, "amount": e.amount, "category": e.category, "description": e.description, "merchant": e.merchant, "date": e.date.strftime("%Y-%m-%d")} for e in expenses]

@router.delete("/expenses/{expense_id}")
async def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted"}

# ============ BUDGET ============

@router.post("/budget/set")
async def set_budget(user_id: int, category: str, monthly_limit: float, month: int, year: int, db: Session = Depends(get_db)):
    existing = db.query(Budget).filter(Budget.user_id == user_id, Budget.category == category, Budget.month == month, Budget.year == year).first()
    if existing:
        existing.monthly_limit = monthly_limit
    else:
        db.add(Budget(user_id=user_id, category=category, monthly_limit=monthly_limit, month=month, year=year))
    db.commit()
    return {"message": f"Budget set for {category}: ₹{monthly_limit}"}

@router.get("/budget/{user_id}")
async def get_budgets(user_id: int, month: int, year: int, db: Session = Depends(get_db)):
    budgets = db.query(Budget).filter(Budget.user_id == user_id, Budget.month == month, Budget.year == year).all()
    return {b.category: b.monthly_limit for b in budgets}

# ============ USER & DASHBOARD ============

@router.put("/user/income/{user_id}")
async def update_income(user_id: int, monthly_income: float, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.monthly_income = monthly_income
    db.commit()
    return {"message": f"Income updated to ₹{monthly_income}"}

@router.get("/dashboard/{user_id}")
async def get_dashboard(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    current_month = datetime.now().month
    expenses = db.query(Expense).filter(Expense.user_id == user_id, func.extract('month', Expense.date) == current_month).all()
    total = sum(e.amount for e in expenses)
    categories = {}
    for e in expenses:
        categories[e.category] = categories.get(e.category, 0) + e.amount
    
    recent = []
    for e in expenses[-5:]:
        recent.append({
            "description": e.description,
            "amount": e.amount,
            "category": e.category,
            "date": e.date.strftime("%Y-%m-%d")
        })
    
    return {
        "monthly_income": user.monthly_income if user else 0,
        "total_expenses": total,
        "savings": (user.monthly_income if user else 0) - total,
        "categories": categories,
        "recent_expenses": recent
    }

# ============ AI FEATURES ============

@router.get("/ai/financial-health/{user_id}")
async def financial_health(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    expenses = db.query(Expense).filter(Expense.user_id == user_id).all()
    total_expenses = sum(e.amount for e in expenses)
    savings_rate = ((user.monthly_income - total_expenses) / user.monthly_income * 100) if user.monthly_income > 0 else 0
    
    if savings_rate >= 30:
        score = 90
        status = "Excellent"
    elif savings_rate >= 20:
        score = 75
        status = "Good"
    elif savings_rate >= 10:
        score = 60
        status = "Fair"
    else:
        score = 40
        status = "Needs Improvement"
    
    return {"score": score, "status": status, "savings_rate": round(savings_rate, 1)}

# ============ ML ENDPOINTS ============

@router.get("/ml/health/{user_id}")
async def ml_health(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    expenses = db.query(Expense).filter(Expense.user_id == user_id).all()
    total_expenses = sum(e.amount for e in expenses)
    savings_rate = ((user.monthly_income - total_expenses) / user.monthly_income * 100) if user.monthly_income > 0 else 0
    if savings_rate >= 30:
        score = 90
    elif savings_rate >= 20:
        score = 75
    elif savings_rate >= 10:
        score = 60
    else:
        score = 40
    return {"score": score, "savings_rate": round(savings_rate, 1), "total_expenses": total_expenses, "monthly_income": user.monthly_income}

@router.get("/ml/predict/{user_id}")
async def ml_predict(user_id: int, db: Session = Depends(get_db)):
    expenses = db.query(Expense).filter(Expense.user_id == user_id).all()
    if len(expenses) < 3:
        return {"error": "Need at least 3 expenses", "current_count": len(expenses)}
    amounts = [e.amount for e in expenses]
    avg_expense = sum(amounts) / len(amounts)
    import random
    next_prediction = avg_expense * random.uniform(0.8, 1.2)
    return {"predicted_next_expense": round(next_prediction, 2), "average_expense": round(avg_expense, 2), "total_expenses": sum(amounts), "number_of_transactions": len(expenses)}

@router.get("/ml/recommend/{user_id}")
async def ml_recommend(user_id: int, db: Session = Depends(get_db)):
    expenses = db.query(Expense).filter(Expense.user_id == user_id).all()
    user = db.query(User).filter(User.id == user_id).first()
    total_expenses = sum(e.amount for e in expenses)
    savings_rate = ((user.monthly_income - total_expenses) / user.monthly_income * 100) if user.monthly_income > 0 else 0
    recommendations = []
    if savings_rate < 20 and user.monthly_income > 0:
        recommendations.append({"type": "Savings Alert", "message": f"Savings rate is {savings_rate:.0f}%", "suggestion": "Save at least 20% of income", "priority": "High"})
    if not recommendations:
        recommendations.append({"type": "Good Job", "message": "Healthy spending pattern!", "suggestion": "Keep tracking", "priority": "Low"})
    return {"recommendations": recommendations}

# ============ TEST ENDPOINT ============

@router.get("/test")
async def test():
    return {"message": "API is working!"}