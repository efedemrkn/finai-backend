import random
import re
from datetime import datetime, timedelta
from typing import List

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import auth, database, models, schemas
from .analytics import generate_financial_analysis
from .assistant import answer_finance_question, parse_statement_file
from .ml_model import engine as ml_engine

models.Base.metadata.create_all(bind=database.engine)


def ensure_user_columns():
    inspector = inspect(database.engine)
    if "users" not in inspector.get_table_names():
        return
    cols = {c["name"] for c in inspector.get_columns("users")}
    with database.engine.begin() as conn:
        if "role" not in cols:
            conn.execute(
                text("ALTER TABLE users ADD COLUMN role VARCHAR DEFAULT 'user' NOT NULL")
            )
        if "is_active" not in cols:
            conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT TRUE NOT NULL"
                )
            )
        if "monthly_budget" not in cols:
            conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN monthly_budget FLOAT DEFAULT 15000.0 NOT NULL"
                )
            )
        conn.execute(
            text(
                "UPDATE users SET role = 'admin', is_active = TRUE WHERE LOWER(TRIM(username)) = 'efe'"
            )
        )


ensure_user_columns()

app = FastAPI(
    title="FinAI - Akıllı Kişisel Finans & Tahmin API",
    description="Makine Öğrenmesi Destekli Harcama Takip ve Analiz Sistemi",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def bootstrap_admin_user():
    db = database.SessionLocal()
    try:
        user = (
            db.query(models.User)
            .filter(models.User.username.ilike("efe"))
            .first()
        )
        if user and (
            getattr(user, "role", "user") != "admin"
            or getattr(user, "is_active", True) is False
        ):
            user.role = "admin"
            user.is_active = True
            db.commit()
    finally:
        db.close()


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class AdminUserUpdate(BaseModel):
    monthly_budget: float | None = None
    role: str | None = None
    is_active: bool | None = None


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    username = (user.username or "").strip()
    full_name = (user.full_name or "").strip()
    if not username or not full_name or not user.password:
        raise HTTPException(status_code=400, detail="Tüm alanlar zorunludur")

    if db.query(models.User).filter(models.User.username == username).first():
        raise HTTPException(status_code=400, detail="Bu kullanıcı adı zaten alınmış")

    try:
        hashed_pw = auth.get_password_hash(user.password)
        new_user = models.User(
            username=username,
            full_name=full_name,
            hashed_password=hashed_pw,
            role="user",
            is_active=True,
        )
        if hasattr(models.User, "monthly_budget"):
            new_user.monthly_budget = 15000.0
        db.add(new_user)
        db.commit()
        return {"message": "Hesap başarıyla oluşturuldu"}
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Bu kullanıcı adı zaten alınmış")
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Kayıt hatası: {exc}")


@app.post("/login", response_model=schemas.Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(database.get_db),
):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Kullanıcı adı veya şifre hatalı")
    if getattr(user, "is_active", True) is False:
        raise HTTPException(status_code=403, detail="Hesabınız pasife alınmış")
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me")
def get_profile(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    db.expire_all()
    row = db.execute(
        text(
            "SELECT id, username, full_name, monthly_budget, role, is_active FROM users WHERE id = :uid"
        ),
        {"uid": current_user.id},
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    mapping = row._mapping
    return {
        "id": mapping["id"],
        "username": mapping["username"],
        "full_name": mapping["full_name"],
        "monthly_budget": mapping["monthly_budget"],
        "role": mapping["role"] or "user",
        "is_active": bool(mapping["is_active"]),
    }


@app.put("/users/budget")
def update_budget(
    budget: schemas.BudgetUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    current_user.monthly_budget = budget.monthly_budget
    db.commit()
    return {
        "message": "Aylık bütçe hedefi güncellendi",
        "monthly_budget": current_user.monthly_budget,
    }


@app.put("/users/password")
def change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    if not auth.verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Mevcut şifre hatalı")
    if len(payload.new_password) < 6:
        raise HTTPException(
            status_code=400, detail="Yeni şifre en az 6 karakter olmalıdır"
        )
    current_user.hashed_password = auth.get_password_hash(payload.new_password)
    db.commit()
    return {"message": "Şifre başarıyla güncellendi"}


@app.get("/admin/overview")
def admin_overview(
    db: Session = Depends(database.get_db),
    _: models.User = Depends(auth.require_admin),
):
    users = db.query(models.User).all()
    expenses = db.query(models.Expense).all()
    incomes = db.query(models.Income).all()
    return {
        "total_users": len(users),
        "active_users": sum(1 for u in users if getattr(u, "is_active", True)),
        "admin_count": sum(1 for u in users if getattr(u, "role", "user") == "admin"),
        "total_expenses_amount": round(sum(e.amount for e in expenses), 2),
        "total_incomes_amount": round(sum(i.amount for i in incomes), 2),
        "expense_count": len(expenses),
        "income_count": len(incomes),
    }


@app.get("/admin/users")
def admin_list_users(
    db: Session = Depends(database.get_db),
    _: models.User = Depends(auth.require_admin),
):
    users = db.query(models.User).order_by(models.User.id.asc()).all()
    result = []
    for u in users:
        exp_q = db.query(models.Expense).filter(models.Expense.owner_id == u.id).all()
        inc_q = db.query(models.Income).filter(models.Income.owner_id == u.id).all()
        result.append(
            {
                "id": u.id,
                "username": u.username,
                "full_name": u.full_name,
                "role": getattr(u, "role", "user"),
                "is_active": getattr(u, "is_active", True),
                "monthly_budget": u.monthly_budget,
                "expense_count": len(exp_q),
                "expense_total": round(sum(e.amount for e in exp_q), 2),
                "income_total": round(sum(i.amount for i in inc_q), 2),
            }
        )
    return result


@app.patch("/admin/users/{user_id}")
def admin_update_user(
    user_id: int,
    payload: AdminUserUpdate,
    db: Session = Depends(database.get_db),
    admin_user: models.User = Depends(auth.require_admin),
):
    target = db.query(models.User).filter(models.User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    if payload.monthly_budget is not None:
        target.monthly_budget = payload.monthly_budget
    if payload.role in ("user", "admin"):
        target.role = payload.role
    if payload.is_active is not None:
        if target.id == admin_user.id and not payload.is_active:
            raise HTTPException(
                status_code=400, detail="Kendi hesabını pasife alamazsın"
            )
        target.is_active = payload.is_active
    db.commit()
    return {"message": "Kullanıcı güncellendi"}


@app.post("/expenses", response_model=schemas.ExpenseResponse)
def create_expense(
    expense: schemas.ExpenseCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    is_ai = False if expense.category else True
    assigned_category = (
        expense.category
        if expense.category
        else ml_engine.predict_category(expense.description)
    )

    new_expense = models.Expense(
        description=expense.description,
        amount=expense.amount,
        category=assigned_category,
        is_ai_categorized=is_ai,
        owner_id=current_user.id,
    )
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense


@app.post("/expenses/smart")
def create_smart_expense(
    payload: schemas.SmartExpenseCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    lines = [
        line.strip()
        for line in re.split(r"[,;\n]+", payload.raw_text)
        if line.strip()
    ]
    if not lines:
        raise HTTPException(status_code=400, detail="Geçerli bir harcama metni giriniz.")

    created_items = []
    for line in lines:
        try:
            desc, amount, category, confidence = ml_engine.parse_raw_text(line)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        new_expense = models.Expense(
            description=desc,
            amount=amount,
            category=category,
            is_ai_categorized=True,
            owner_id=current_user.id,
        )
        db.add(new_expense)
        db.commit()
        db.refresh(new_expense)
        created_items.append(
            {
                "id": new_expense.id,
                "description": new_expense.description,
                "amount": new_expense.amount,
                "category": new_expense.category,
                "confidence": confidence,
            }
        )

    return {"items": created_items, "count": len(created_items)}


@app.get("/expenses", response_model=List[schemas.ExpenseResponse])
def get_expenses(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.Expense)
        .filter(models.Expense.owner_id == current_user.id)
        .order_by(models.Expense.created_at.desc())
        .all()
    )


@app.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    expense = (
        db.query(models.Expense)
        .filter(
            models.Expense.id == expense_id,
            models.Expense.owner_id == current_user.id,
        )
        .first()
    )
    if not expense:
        raise HTTPException(status_code=404, detail="Harcama bulunamadı")
    db.delete(expense)
    db.commit()
    return {"message": "Harcama silindi"}


@app.post("/incomes", response_model=schemas.IncomeResponse, status_code=status.HTTP_201_CREATED)
def create_income(
    income: schemas.IncomeCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    if income.amount <= 0:
        raise HTTPException(status_code=400, detail="Gelir tutarı 0'dan büyük olmalıdır.")

    new_income = models.Income(
        source=income.source.strip(),
        amount=income.amount,
        category=(income.category or "Genel Gelir").strip(),
        is_recurring=bool(income.is_recurring),
        owner_id=current_user.id,
    )
    db.add(new_income)
    db.commit()
    db.refresh(new_income)
    return new_income


@app.get("/incomes", response_model=List[schemas.IncomeResponse])
def get_incomes(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.Income)
        .filter(models.Income.owner_id == current_user.id)
        .order_by(models.Income.created_at.desc())
        .all()
    )


@app.delete("/incomes/{income_id}")
def delete_income(
    income_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    income = (
        db.query(models.Income)
        .filter(
            models.Income.id == income_id,
            models.Income.owner_id == current_user.id,
        )
        .first()
    )
    if not income:
        raise HTTPException(status_code=404, detail="Gelir kaydı bulunamadı")
    db.delete(income)
    db.commit()
    return {"message": "Gelir kaydı silindi"}


@app.get("/cashflow/summary")
def get_cashflow_summary(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    incomes = (
        db.query(models.Income).filter(models.Income.owner_id == current_user.id).all()
    )
    expenses = (
        db.query(models.Expense)
        .filter(models.Expense.owner_id == current_user.id)
        .all()
    )

    total_income = round(sum(item.amount for item in incomes), 2)
    recurring_income = round(
        sum(item.amount for item in incomes if item.is_recurring), 2
    )
    total_expense = round(sum(item.amount for item in expenses), 2)
    net_cashflow = round(total_income - total_expense, 2)
    savings_rate = (
        round(((total_income - total_expense) / total_income) * 100, 1)
        if total_income > 0
        else 0.0
    )

    return {
        "total_income": total_income,
        "recurring_income": recurring_income,
        "total_expense": total_expense,
        "net_cashflow": net_cashflow,
        "savings_rate": savings_rate,
        "income_count": len(incomes),
        "expense_count": len(expenses),
    }


@app.post("/demo/seed")
def seed_demo_data(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    sample_items = [
        ("Migros Haftalık Alışveriş", 680.0),
        ("Starbucks Kahve", 145.0),
        ("Shell Akaryakıt", 950.0),
        ("Domino's Pizza", 340.0),
        ("Elektrik Faturası", 520.0),
        ("Türk Telekom İnternet", 390.0),
        ("Bim Mutfak Eksikleri", 290.0),
        ("Komagene Çiğ Köfte", 130.0),
        ("Otobüs Kart Dolumu", 200.0),
        ("Netflix Abonelik", 229.0),
        ("Zara Kazak", 1150.0),
        ("Eczane Vitamin", 310.0),
        ("Halı Saha Maç", 160.0),
        ("Kırtasiye Fotokopi", 95.0),
    ]
    now = datetime.utcnow()
    created_count = 0
    for _ in range(45):
        desc, base_amt = random.choice(sample_items)
        amount = round(base_amt * random.uniform(0.85, 1.25), 2)
        days_ago = random.randint(0, 60)
        cat = ml_engine.predict_category(desc)
        exp = models.Expense(
            description=desc,
            amount=amount,
            category=cat,
            is_ai_categorized=True,
            created_at=now - timedelta(days=days_ago),
            owner_id=current_user.id,
        )
        db.add(exp)
        created_count += 1
    db.commit()
    return {"message": f"{created_count} adet sunum verisi başarıyla oluşturuldu!"}


@app.get("/analytics/summary")
def get_analytics_summary(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    expenses = (
        db.query(models.Expense)
        .filter(models.Expense.owner_id == current_user.id)
        .all()
    )
    return generate_financial_analysis(expenses, current_user.monthly_budget)


@app.post("/statements/parse")
async def parse_statement_endpoint(
    file: UploadFile = File(...),
    current_user: models.User = Depends(auth.get_current_user),
):
    contents = await file.read()
    try:
        df = parse_statement_file(contents, file.filename or "statement.csv")
        return {"rows": df.to_dict(orient="records"), "count": len(df)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/assistant/ask")
def ask_assistant_endpoint(
    payload: dict,
    current_user: models.User = Depends(auth.get_current_user),
):
    question = str(payload.get("question", ""))
    expenses = payload.get("expenses", [])
    answer = answer_finance_question(question, expenses)
    return {"answer": answer}