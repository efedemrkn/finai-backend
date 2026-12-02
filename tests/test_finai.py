from app.analytics import calculate_goal_projection
from app.assistant import answer_finance_question
from app.ml_model import engine


def test_ml_prediction():
    cat, conf = engine.predict_with_confidence("Migros market alışverişi")
    assert cat == "Market"
    assert conf > 0


def test_goal_projection():
    res = calculate_goal_projection(
        target_amount=12000.0,
        current_amount=2000.0,
        avg_monthly_income=15000.0,
        avg_monthly_expense=12500.0,
        extra_monthly_contribution=0.0,
    )
    assert res["remaining_amount"] == 10000.0
    assert res["estimated_months"] == 4.0


def test_assistant_top_category():
    sample_expenses = [
        {"description": "Market", "amount": 1500.0, "category": "Market"},
        {"description": "Kahve", "amount": 400.0, "category": "Yeme-İçme"},
    ]
    ans = answer_finance_question("En çok neye harcadım?", sample_expenses)
    assert "Market" in ans