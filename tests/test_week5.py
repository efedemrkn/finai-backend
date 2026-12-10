from datetime import datetime, timedelta
from types import SimpleNamespace

from app.analytics import (
    build_budget_alerts,
    forecast_next_month_expense,
    generate_financial_analysis,
)
from app.assistant import answer_finance_question


def test_forecast_next_month_expense_with_multiple_months():
    now = datetime.utcnow()
    prev_month = now.replace(day=15) - timedelta(days=32)
    expenses = [
        SimpleNamespace(amount=4000.0, category="Market", description="Market", created_at=prev_month),
        SimpleNamespace(amount=6000.0, category="Eğlence", description="Sinema", created_at=now),
    ]
    result = forecast_next_month_expense(expenses, projected_end_of_month=6500.0)
    assert result["predicted_amount"] > 0
    assert result["lower_bound"] <= result["predicted_amount"] <= result["upper_bound"]
    assert result["trend"] in {"Artış Eğilimi", "Azalış Eğilimi", "Dengeli"}


def test_build_budget_alerts_thresholds():
    alerts = build_budget_alerts(
        monthly_budget=10000.0,
        total_this_month=8500.0,
        budget_usage_pct=85.0,
        projected_end_of_month=11200.0,
        wants_pct=50.0,
        anomalies_count=1,
    )
    assert len(alerts) >= 3
    assert any(a["title"] == "Bütçenin %80'ine Ulaşıldı" for a in alerts)
    assert any(a["title"] == "Ay Sonu Bütçe Aşımı Riski" for a in alerts)


def test_generate_financial_analysis_includes_week5_fields():
    now = datetime.utcnow()
    expenses = [
        SimpleNamespace(
            id=1,
            amount=1200.0,
            category="Market",
            description="Migros Alışveriş",
            created_at=now,
        )
    ]
    analysis = generate_financial_analysis(expenses, monthly_budget=15000.0)
    assert "next_month_forecast" in analysis
    assert "budget_alerts" in analysis


def test_assistant_gives_saving_and_category_insights():
    sample_expenses = [
        {"description": "Restoran Akşam Yemeği", "amount": 1500.0, "category": "Eğlence"},
        {"description": "Market Alışverişi", "amount": 2500.0, "category": "Market"},
        {"description": "Kafe Kahve", "amount": 500.0, "category": "Eğlence"},
    ]
    reply = answer_finance_question("Nasıl tasarruf yapabilirim?", sample_expenses)
    assert "tasarruf" in reply.lower()
    assert "4,500.00" in reply