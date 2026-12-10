import calendar
import statistics
from collections import defaultdict
from datetime import datetime
from typing import List

from . import models

SUBSCRIPTION_KEYWORDS = [
    "netflix",
    "spotify",
    "fatura",
    "internet",
    "elektrik",
    "su ",
    "doğalgaz",
    "kira",
    "turkcell",
    "vodafone",
    "telekom",
    "abonelik",
]
NEEDS_CATEGORIES = {"Market", "Fatura", "Ulaşım", "Sağlık", "Eğitim"}
DAYS_TR = [
    "Pazartesi",
    "Salı",
    "Çarşamba",
    "Perşembe",
    "Cuma",
    "Cumartesi",
    "Pazar",
]


def forecast_next_month_expense(
    expenses: List[models.Expense],
    projected_end_of_month: float = 0.0,
) -> dict:
    """Geçmiş aylık harcamalara ve ay sonu projeksiyonuna göre gelecek ay harcama tahmini üretir."""
    monthly_totals = defaultdict(float)
    for e in expenses:
        key = (e.created_at.year, e.created_at.month)
        monthly_totals[key] += float(e.amount)

    sorted_months = sorted(monthly_totals.keys())
    series = [round(monthly_totals[m], 2) for m in sorted_months]

    if not series:
        return {
            "predicted_amount": 0.0,
            "lower_bound": 0.0,
            "upper_bound": 0.0,
            "trend": "Veri Yok",
            "method": "Yeterli geçmiş veri yok",
            "summary": "Gelecek ay tahmini için henüz yeterli harcama kaydı bulunmuyor.",
        }

    if len(series) == 1:
        base = projected_end_of_month if projected_end_of_month > 0 else series[0]
        predicted = round(base, 2)
        return {
            "predicted_amount": predicted,
            "lower_bound": round(predicted * 0.85, 2),
            "upper_bound": round(predicted * 1.15, 2),
            "trend": "Dengeli",
            "method": "Ay Sonu Projeksiyon / Tek Ay Bazı",
            "summary": f"Tek aylık veriye göre gelecek ay tahmini gideriniz yaklaşık ₺{predicted:,.0f} seviyesinde öngörülüyor.",
        }

    recent = series[-4:]
    weights = list(range(1, len(recent) + 1))
    weighted_avg = sum(val * w for val, w in zip(recent, weights)) / sum(weights)

    last_val = recent[-1]
    prev_val = recent[-2]
    slope = last_val - prev_val
    raw_prediction = (weighted_avg * 0.7) + ((last_val + slope * 0.5) * 0.3)
    predicted = round(max(0.0, raw_prediction), 2)

    change_ratio = ((predicted - prev_val) / prev_val) if prev_val > 0 else 0.0
    if change_ratio > 0.08:
        trend = "Artış Eğilimi"
    elif change_ratio < -0.08:
        trend = "Azalış Eğilimi"
    else:
        trend = "Dengeli"

    spread = max(
        predicted * 0.12,
        statistics.stdev(recent) * 0.5 if len(recent) >= 2 else predicted * 0.12,
    )
    lower_bound = round(max(0.0, predicted - spread), 2)
    upper_bound = round(predicted + spread, 2)

    return {
        "predicted_amount": predicted,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "trend": trend,
        "method": "Ağırlıklı Aylık Trend Analizi",
        "summary": (
            f"Gelecek ay için tahmini harcama ₺{predicted:,.0f} "
            f"(₺{lower_bound:,.0f} – ₺{upper_bound:,.0f} aralığında, {trend})."
        ),
    }


def build_budget_alerts(
    monthly_budget: float,
    total_this_month: float,
    budget_usage_pct: float,
    projected_end_of_month: float,
    wants_pct: float,
    anomalies_count: int,
) -> List[dict]:
    """Bütçe eşikleri, ay sonu aşım riski ve harcama sinyallerine göre uyarı listesi üretir."""
    alerts = []

    if monthly_budget > 0:
        if budget_usage_pct >= 100.0:
            over_now = round(total_this_month - monthly_budget, 2)
            alerts.append({
                "level": "critical",
                "title": "Aylık Bütçe Limiti Aşıldı",
                "message": f"Bu ayki harcamalarınız (₺{total_this_month:,.0f}) ₺{monthly_budget:,.0f} bütçenizi ₺{over_now:,.0f} geçti.",
            })
        elif budget_usage_pct >= 80.0:
            alerts.append({
                "level": "warning",
                "title": "Bütçenin %80'ine Ulaşıldı",
                "message": f"Aylık bütçenizin %{budget_usage_pct}'i kullanıldı; kalan harcama alanı sınırlı.",
            })

        if projected_end_of_month > monthly_budget and budget_usage_pct < 100.0:
            over_proj = round(projected_end_of_month - monthly_budget, 2)
            alerts.append({
                "level": "warning",
                "title": "Ay Sonu Bütçe Aşımı Riski",
                "message": f"Mevcut tempoyla ay sonunda bütçenizi yaklaşık ₺{over_proj:,.0f} aşabilirsiniz.",
            })

    if wants_pct > 45.0:
        alerts.append({
            "level": "info",
            "title": "İstek Harcamaları Yüksek",
            "message": f"Harcamalarınızın %{wants_pct}'i zorunlu ihtiyaç dışı kategorilere gidiyor.",
        })

    if anomalies_count > 0:
        alerts.append({
            "level": "warning",
            "title": "Olağandışı Harcama Tespit Edildi",
            "message": f"Bu ay ortalamanın belirgin üzerinde {anomalies_count} adet harcama kaydı bulunuyor.",
        })

    if not alerts:
        alerts.append({
            "level": "success",
            "title": "Bütçe Disiplini Sağlıklı",
            "message": "Kritik bütçe aşımı veya olağandışı harcama sinyali görünmüyor.",
        })

    return alerts


def generate_financial_analysis(expenses: List[models.Expense], monthly_budget: float):
    now = datetime.utcnow()
    current_year = now.year
    current_month = now.month
    days_in_month = calendar.monthrange(current_year, current_month)[1]
    current_day = max(now.day, 1)

    prev_month = 12 if current_month == 1 else current_month - 1
    prev_year = current_year - 1 if current_month == 1 else current_year

    this_month_expenses = [
        e
        for e in expenses
        if e.created_at.year == current_year and e.created_at.month == current_month
    ]
    prev_month_expenses = [
        e
        for e in expenses
        if e.created_at.year == prev_year and e.created_at.month == prev_month
    ]

    total_this_month = round(sum(e.amount for e in this_month_expenses), 2)
    total_prev_month = round(sum(e.amount for e in prev_month_expenses), 2)

    daily_average = round(total_this_month / current_day, 2)
    projected_end_of_month = round(daily_average * days_in_month, 2)

    if total_prev_month > 0:
        month_change_pct = round(
            ((total_this_month - total_prev_month) / total_prev_month) * 100, 1
        )
    else:
        month_change_pct = 0.0

    # Kategori dağılımları
    category_totals = {}
    for e in this_month_expenses:
        category_totals[e.category] = round(
            category_totals.get(e.category, 0.0) + e.amount, 2
        )

    prev_category_totals = {}
    for e in prev_month_expenses:
        prev_category_totals[e.category] = round(
            prev_category_totals.get(e.category, 0.0) + e.amount, 2
        )

    top_category = (
        max(category_totals.items(), key=lambda x: x[1])[0]
        if category_totals
        else "Veri Yok"
    )

    remaining_budget = round(monthly_budget - total_this_month, 2)
    budget_usage_pct = (
        round((total_this_month / monthly_budget) * 100, 1)
        if monthly_budget > 0
        else 0.0
    )

    # 1. Haftanın Günlerine Göre Harcama Davranışı
    weekday_totals = {day: 0.0 for day in DAYS_TR}
    for e in this_month_expenses:
        day_name = DAYS_TR[e.created_at.weekday()]
        weekday_totals[day_name] = round(weekday_totals[day_name] + e.amount, 2)
    peak_day = (
        max(weekday_totals.items(), key=lambda x: x[1])[0]
        if total_this_month > 0
        else "Veri Yok"
    )

    # 2. 50/30/20 Kuralı (Zorunlu İhtiyaç vs. Kişisel İstek)
    needs_total = round(
        sum(e.amount for e in this_month_expenses if e.category in NEEDS_CATEGORIES), 2
    )
    wants_total = round(
        sum(
            e.amount
            for e in this_month_expenses
            if e.category not in NEEDS_CATEGORIES
        ),
        2,
    )
    needs_pct = (
        round((needs_total / total_this_month) * 100, 1)
        if total_this_month > 0
        else 0.0
    )
    wants_pct = (
        round((wants_total / total_this_month) * 100, 1)
        if total_this_month > 0
        else 0.0
    )

    # 3. Sabit Gider & Abonelik Analizi
    recurring_items = []
    for e in this_month_expenses:
        desc_lower = e.description.lower()
        if e.category == "Fatura" or any(k in desc_lower for k in SUBSCRIPTION_KEYWORDS):
            recurring_items.append(
                {
                    "description": e.description,
                    "category": e.category,
                    "amount": e.amount,
                }
            )
    recurring_total = round(sum(x["amount"] for x in recurring_items), 2)

    # 4. Finansal Sağlık Skoru (0 - 100)
    score = 100
    if monthly_budget > 0:
        projected_ratio = projected_end_of_month / monthly_budget
        if projected_ratio > 1.0:
            score -= min(45, int((projected_ratio - 1.0) * 100))
        elif projected_ratio > 0.85:
            score -= 10
    if month_change_pct > 15:
        score -= min(20, int(month_change_pct - 15))
    if wants_pct > 45:
        score -= 10
    health_score = max(15, min(100, score))

    if health_score >= 80:
        health_label = "Mükemmel Disiplin"
    elif health_score >= 60:
        health_label = "Dengeli Seyir"
    else:
        health_label = "Yüksek Risk / Aşım"

    # 5. Anomali Tespiti
    anomalies = []
    if len(this_month_expenses) >= 4:
        amounts = [e.amount for e in this_month_expenses]
        mean_val = statistics.mean(amounts)
        stdev_val = statistics.stdev(amounts)
        threshold = mean_val + (1.5 * stdev_val)
        for e in this_month_expenses:
            if e.amount > threshold and e.amount > 500:
                anomalies.append(
                    {
                        "id": e.id,
                        "description": e.description,
                        "category": e.category,
                        "amount": e.amount,
                        "date": e.created_at.strftime("%d.%m.%Y"),
                        "ratio": round(e.amount / mean_val, 1),
                    }
                )

    # 6. Gelecek Ay Tahmini & Bütçe Uyarıları
    next_month_forecast = forecast_next_month_expense(
        expenses=expenses,
        projected_end_of_month=projected_end_of_month,
    )
    budget_alerts = build_budget_alerts(
        monthly_budget=monthly_budget,
        total_this_month=total_this_month,
        budget_usage_pct=budget_usage_pct,
        projected_end_of_month=projected_end_of_month,
        wants_pct=wants_pct,
        anomalies_count=len(anomalies),
    )

    # 7. AI Yönetici Özeti
    insights = []
    if projected_end_of_month > monthly_budget and monthly_budget > 0:
        over_amount = round(projected_end_of_month - monthly_budget, 2)
        insights.append(
            f"⚠️ Mevcut günlük ₺{daily_average:,.0f} harcama hızınızla ay sonunda bütçenizi ₺{over_amount:,.0f} aşma riskiniz bulunuyor."
        )
    else:
        insights.append(
            f"✅ Harcama disiplininiz dengeli. Ay sonunda tahmini ₺{projected_end_of_month:,.0f} ile bütçe sınırınız içinde kalıyorsunuz."
        )

    if total_this_month > 0:
        insights.append(
            f"⚖️ 50/30/20 Analizi: Harcamalarınızın %{needs_pct}'i zorunlu ihtiyaçlara (₺{needs_total:,.0f}), %{wants_pct}'i kişisel isteklere (₺{wants_total:,.0f}) gitti."
        )

    if peak_day != "Veri Yok":
        insights.append(
            f"📅 Davranışsal Analiz: Hafta içinde en yüksek harcama yoğunluğunuz '{peak_day}' günlerinde (₺{weekday_totals[peak_day]:,.0f}) gerçekleşiyor."
        )

    if next_month_forecast["predicted_amount"] > 0:
        insights.append(f"🔮 {next_month_forecast['summary']}")

    return {
        "total_this_month": total_this_month,
        "total_prev_month": total_prev_month,
        "month_change_pct": month_change_pct,
        "daily_average": daily_average,
        "projected_end_of_month": projected_end_of_month,
        "monthly_budget": monthly_budget,
        "remaining_budget": remaining_budget,
        "budget_usage_pct": budget_usage_pct,
        "top_category": top_category,
        "category_breakdown": category_totals,
        "prev_category_breakdown": prev_category_totals,
        "weekday_breakdown": weekday_totals,
        "peak_day": peak_day,
        "needs_total": needs_total,
        "wants_total": wants_total,
        "needs_pct": needs_pct,
        "wants_pct": wants_pct,
        "recurring_items": recurring_items,
        "recurring_total": recurring_total,
        "health_score": health_score,
        "health_label": health_label,
        "anomalies": anomalies,
        "next_month_forecast": next_month_forecast,
        "budget_alerts": budget_alerts,
        "insights": insights,
        "days_passed": current_day,
        "days_in_month": days_in_month,
    }


def calculate_goal_projection(
    target_amount: float,
    current_amount: float,
    avg_monthly_income: float,
    avg_monthly_expense: float,
    extra_monthly_contribution: float = 0.0,
) -> dict:
    remaining = max(0.0, target_amount - current_amount)
    progress_percent = (
        min(100.0, (current_amount / target_amount) * 100)
        if target_amount > 0
        else 100.0
    )
    monthly_capacity = (avg_monthly_income - avg_monthly_expense) + extra_monthly_contribution

    if remaining <= 0:
        return {
            "remaining_amount": 0.0,
            "net_monthly_saving_capacity": round(monthly_capacity, 2),
            "estimated_months": 0.0,
            "progress_percent": 100.0,
            "status_message": "Hedefe ulaşıldı!",
        }

    if monthly_capacity <= 0:
        return {
            "remaining_amount": round(remaining, 2),
            "net_monthly_saving_capacity": round(monthly_capacity, 2),
            "estimated_months": None,
            "progress_percent": round(progress_percent, 1),
            "status_message": "Aylık net birikim kapasitesi pozitif değil. Giderleri azaltmak veya aylık katkı eklemek gerekiyor.",
        }

    months_needed = remaining / monthly_capacity
    return {
        "remaining_amount": round(remaining, 2),
        "net_monthly_saving_capacity": round(monthly_capacity, 2),
        "estimated_months": round(months_needed, 1),
        "progress_percent": round(progress_percent, 1),
        "status_message": f"Mevcut hızla yaklaşık {months_needed:.1f} ay içinde hedefe ulaşabilirsin.",
    }