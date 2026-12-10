import streamlit as st
import streamlit.components.v1 as components
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

API_URL = "https://finai-backend-1.onrender.com"

MONTHS_TR = {
    1: "Ocak", 2: "Şubat", 3: "Mart", 4: "Nisan",
    5: "Mayıs", 6: "Haziran", 7: "Temmuz", 8: "Ağustos",
    9: "Eylül", 10: "Ekim", 11: "Kasım", 12: "Aralık"
}

st.set_page_config(
    page_title="Akıllı Kişisel Finans & Karar Destek Paneli | Haydar Efe Demirkan",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CHROME OTOMATİK ÇEVİRİ ENGELLEYİCİ (REACT DOM KORUMASI) ---
components.html(
    """
    <script>
        window.parent.document.documentElement.lang = 'tr';
        window.parent.document.documentElement.setAttribute('translate', 'no');
        window.parent.document.body.classList.add('notranslate');
    </script>
    """,
    height=0,
    width=0,
)

# --- EXECUTIVE FINTECH DESIGN SYSTEM (STRIPE / LINEAR / VERCEL INSPIRED) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #0B0E14;
        color: #F3F4F6;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .stApp {
        background:
            radial-gradient(circle at 12% 8%, rgba(99, 102, 241, 0.11), transparent 34%),
            radial-gradient(circle at 88% 12%, rgba(16, 185, 129, 0.07), transparent 32%),
            #0B0E14;
    }

    .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1440px !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #10141D 0%, #0D1017 100%);
        border-right: 1px solid #1F2533;
    }

    /* Üst Komuta Başlık Çubuğu */
    .command-header {
        background: linear-gradient(135deg, rgba(22, 27, 38, 0.96) 0%, rgba(16, 20, 29, 0.96) 100%);
        border: 1px solid #252C3D;
        border-top: 2px solid #6366F1;
        border-radius: 16px;
        padding: 20px 26px;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.35);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
    }
    .header-kicker {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.9px;
        text-transform: uppercase;
        color: #A5B4FC;
        background: rgba(99, 102, 241, 0.12);
        border: 1px solid rgba(99, 102, 241, 0.28);
        padding: 4px 10px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .live-dot {
        height: 8px;
        width: 8px;
        background-color: #10B981;
        border-radius: 50%;
        display: inline-block;
        box-shadow: 0 0 10px rgba(16, 185, 129, 0.85);
    }
    .status-pill {
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.25);
        color: #6EE7B7;
        padding: 6px 12px;
        border-radius: 10px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 8px;
    }

    /* Executive KPI Kartları */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 14px;
        margin: 18px 0 18px 0;
    }
    .kpi-card {
        position: relative;
        background: linear-gradient(165deg, #151A24 0%, #11151E 100%);
        border: 1px solid #232A3B;
        border-radius: 15px;
        padding: 18px 18px 16px 18px;
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.26);
        transition: all 0.22s ease;
        overflow: hidden;
    }
    .kpi-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--accent, #6366F1);
        opacity: 0.9;
    }
    .kpi-card:hover {
        border-color: #4F46E5;
        transform: translateY(-3px);
        box-shadow: 0 16px 32px rgba(99, 102, 241, 0.14);
    }
    .kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
    }
    .kpi-title {
        color: #9CA3AF;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.75px;
    }
    .kpi-icon {
        width: 28px;
        height: 28px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.07);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.85rem;
    }
    .kpi-value {
        font-family: 'JetBrains Mono', 'Inter', monospace;
        color: #F9FAFB;
        font-size: 1.48rem;
        font-weight: 700;
        margin-bottom: 8px;
        letter-spacing: -0.03em;
    }
    .kpi-badge {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 3px 9px;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
    }
    .badge-green { background: rgba(16, 185, 129, 0.12); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.25); }
    .badge-red { background: rgba(239, 68, 68, 0.12); color: #F87171; border: 1px solid rgba(239, 68, 68, 0.25); }
    .badge-indigo { background: rgba(99, 102, 241, 0.14); color: #A5B4FC; border: 1px solid rgba(99, 102, 241, 0.28); }
    .badge-amber { background: rgba(245, 158, 11, 0.12); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.25); }

    .mini-progress-bg {
        width: 100%;
        height: 5px;
        background: #1F2533;
        border-radius: 999px;
        margin-top: 10px;
        overflow: hidden;
    }
    .mini-progress-fill {
        height: 100%;
        border-radius: 999px;
    }

    /* Akıllı Uyarı Kartı */
    .alert-banner {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        border-radius: 12px;
        padding: 12px 16px;
        margin-bottom: 10px;
        font-size: 0.86rem;
    }
    .alert-critical {
        background: linear-gradient(90deg, rgba(239, 68, 68, 0.14) 0%, rgba(239, 68, 68, 0.04) 100%);
        border: 1px solid rgba(239, 68, 68, 0.35);
        border-left: 4px solid #EF4444;
        color: #FECACA;
    }
    .alert-warning {
        background: linear-gradient(90deg, rgba(245, 158, 11, 0.14) 0%, rgba(245, 158, 11, 0.04) 100%);
        border: 1px solid rgba(245, 158, 11, 0.35);
        border-left: 4px solid #F59E0B;
        color: #FDE68A;
    }
    .alert-info {
        background: linear-gradient(90deg, rgba(99, 102, 241, 0.14) 0%, rgba(99, 102, 241, 0.04) 100%);
        border: 1px solid rgba(99, 102, 241, 0.35);
        border-left: 4px solid #6366F1;
        color: #E0E7FF;
    }
    .alert-success {
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.12) 0%, rgba(16, 185, 129, 0.03) 100%);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-left: 4px solid #10B981;
        color: #D1FAE5;
    }

    /* Section & Chart Kartları */
    .section-card {
        background: linear-gradient(165deg, #141923 0%, #10141C 100%);
        border: 1px solid #22293A;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.24);
    }
    .section-heading {
        font-size: 0.98rem;
        font-weight: 700;
        color: #F9FAFB;
        margin: 0 0 4px 0;
    }
    .section-sub {
        font-size: 0.78rem;
        color: #9CA3AF;
        margin: 0 0 12px 0;
    }

    /* AI Yönetici Özeti Kutusu */
    .ai-insight-card {
        background: linear-gradient(135deg, rgba(22, 27, 38, 0.95) 0%, rgba(17, 21, 30, 0.95) 100%);
        border: 1px solid #252D3F;
        border-left: 3px solid #818CF8;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 10px;
        color: #E5E7EB;
        font-size: 0.88rem;
        line-height: 1.5;
    }

    /* XAI Güven Rozeti */
    .xai-badge {
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.28);
        border-radius: 10px;
        padding: 10px 12px;
        margin-top: 8px;
        font-size: 0.82rem;
        color: #E5E7EB;
    }

    /* Anomali & Sabit Gider Kartları */
    .anomaly-card {
        background: rgba(239, 68, 68, 0.07);
        border: 1px solid rgba(239, 68, 68, 0.28);
        border-left: 3px solid #EF4444;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .recurring-card {
        background: #141923;
        border: 1px solid #242B3D;
        border-left: 3px solid #818CF8;
        border-radius: 12px;
        padding: 13px 16px;
        margin-bottom: 10px;
    }

    /* Simülasyon Sonuç Kutusu */
    .sim-result-box {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.12) 0%, rgba(16, 185, 129, 0.06) 100%);
        border: 1px solid rgba(99, 102, 241, 0.34);
        border-radius: 14px;
        padding: 18px 20px;
        margin-top: 10px;
    }

    /* Sekme Tasarımı */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #121620;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #22293A;
        margin-bottom: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        padding: 9px 18px;
        color: #9CA3AF;
        font-weight: 600;
        font-size: 0.86rem;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #232A3B 0%, #1C2230 100%) !important;
        color: #F9FAFB !important;
        border: 1px solid #323B52 !important;
    }

    /* Form & Input İyileştirmeleri */
    div[data-testid="stForm"] {
        background: rgba(17, 21, 30, 0.72);
        border: 1px solid #22293A;
        border-radius: 13px;
        padding: 14px 14px 10px 14px;
    }
    div[data-testid="stExpander"] {
        background: rgba(17, 21, 30, 0.72);
        border: 1px solid #22293A !important;
        border-radius: 12px !important;
    }

    .brand-badge {
        display: inline-block;
        background: rgba(99, 102, 241, 0.14);
        color: #A5B4FC;
        border: 1px solid rgba(99, 102, 241, 0.3);
        padding: 5px 13px;
        border-radius: 999px;
        font-size: 0.73rem;
        font-weight: 700;
        letter-spacing: 0.4px;
        margin-bottom: 12px;
    }

    .stButton > button, .stDownloadButton > button {
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(165, 180, 252, 0.25) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.52rem 1rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
        box-shadow: 0 6px 18px rgba(99, 102, 241, 0.38) !important;
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

if "token" not in st.session_state:
    st.session_state.token = None
if "user_info" not in st.session_state:
    st.session_state.user_info = None
if "last_xai_results" not in st.session_state:
    st.session_state.last_xai_results = []
if "expenses_cache" not in st.session_state:
    st.session_state.expenses_cache = []
if "incomes_cache" not in st.session_state:
    st.session_state.incomes_cache = []
if "ocr_result" not in st.session_state:
    st.session_state.ocr_result = None


def get_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}


def local_goal_simulation(target_amount: float, current_amount: float, avg_income: float, avg_expense: float, extra_contrib: float) -> dict:
    remaining = max(0.0, target_amount - current_amount)
    progress = min(100.0, (current_amount / target_amount) * 100) if target_amount > 0 else 100.0
    capacity = (avg_income - avg_expense) + extra_contrib
    if remaining <= 0:
        msg = "Hedefe ulaşıldı!"
        months = 0.0
    elif capacity <= 0:
        msg = "Aylık net birikim kapasitesi pozitif değil. Giderleri azaltmak veya aylık katkı eklemek gerekiyor."
        months = None
    else:
        months = round(remaining / capacity, 1)
        msg = f"Mevcut hızla yaklaşık {months:.1f} ay içinde hedefe ulaşabilirsin."
    return {
        "remaining_amount": round(remaining, 2),
        "net_monthly_saving_capacity": round(capacity, 2),
        "estimated_months": months,
        "progress_percent": round(progress, 1),
        "status_message": msg,
    }


def build_executive_html_report(user_name: str, summary: dict, cashflow: dict) -> str:
    cat_rows = "".join([
        f"<tr><td style='padding:10px;border-bottom:1px solid #e2e8f0;'>{k}</td><td style='padding:10px;border-bottom:1px solid #e2e8f0;text-align:right;font-weight:bold;'>₺{v:,.2f}</td></tr>"
        for k, v in summary.get("category_breakdown", {}).items()
    ])
    insight_items = "".join([f"<li style='margin-bottom:8px;'>{i}</li>" for i in summary.get("insights", [])])
    forecast = summary.get("next_month_forecast", {})
    return f"""
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>Akıllı Kişisel Finans & Karar Destek Paneli - Yönetici Raporu</title>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #0f172a; max-width: 840px; margin: 40px auto; padding: 24px; }}
            .header {{ border-bottom: 3px solid #6366f1; padding-bottom: 16px; margin-bottom: 24px; display: flex; justify-content: space-between; }}
            .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }}
            .box {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; padding: 14px; }}
            .label {{ font-size: 11px; color: #64748b; text-transform: uppercase; font-weight: bold; }}
            .val {{ font-size: 20px; font-weight: bold; margin-top: 4px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
            th {{ background: #11151E; color: white; padding: 10px; text-align: left; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div>
                <h2 style="margin:0;color:#0f172a;">Akıllı Kişisel Finans & Karar Destek Paneli</h2>
                <p style="margin:4px 0 0 0;color:#6366f1;font-weight:600;font-size:13px;">Geliştirici: Haydar Efe Demirkan</p>
            </div>
            <div style="text-align:right;font-size:13px;color:#475569;">
                <b>Kullanıcı:</b> {user_name}<br>
                <b>Rapor Tarihi:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}
            </div>
        </div>
        <div class="grid">
            <div class="box"><div class="label">Bu Ay Harcama</div><div class="val">₺{summary['total_this_month']:,.2f}</div></div>
            <div class="box"><div class="label">Gelecek Ay Tahmini</div><div class="val">₺{forecast.get('predicted_amount', summary['projected_end_of_month']):,.2f}</div></div>
            <div class="box"><div class="label">Net Nakit Akışı</div><div class="val">₺{cashflow.get('net_cashflow', 0.0):,.2f}</div></div>
            <div class="box"><div class="label">Finansal Sağlık</div><div class="val">{summary['health_score']} / 100</div></div>
        </div>
        <h3>🧠 Yapay Zeka Yönetici Özeti & Bulgular</h3>
        <ul>{insight_items}</ul>
        <h3>📊 Kategori Bazlı Harcama Dağılımı</h3>
        <table>
            <thead><tr><th>Kategori</th><th style="text-align:right;">Toplam Tutar</th></tr></thead>
            <tbody>{cat_rows}</tbody>
        </table>
    </body>
    </html>
    """


# ==========================================
# 1. SPLIT-SCREEN MODERN SAAS GİRİŞ & KAYIT EKRANI
# ==========================================
if not st.session_state.token:
    st.markdown("""
    <style>
        .login-shell {
            padding-top: 10px;
            padding-bottom: 20px;
        }
        .hero-panel {
            background: linear-gradient(165deg, #151A24 0%, #10141D 100%);
            border: 1px solid #252C3D;
            border-radius: 20px;
            padding: 36px 34px;
            box-shadow: 0 24px 54px rgba(0, 0, 0, 0.42);
        }
        .dev-signature {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(129, 140, 248, 0.1);
            border: 1px solid rgba(129, 140, 248, 0.25);
            color: #E5E7EB;
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 500;
            margin-bottom: 18px;
        }
        .feature-pill {
            background: rgba(11, 14, 20, 0.72);
            border: 1px solid #222838;
            border-left: 3px solid #6366F1;
            border-radius: 12px;
            padding: 13px 16px;
            margin-bottom: 12px;
        }
        .feature-title {
            color: #F9FAFB;
            font-weight: 600;
            font-size: 0.9rem;
            margin-bottom: 3px;
        }
        .feature-desc {
            color: #9CA3AF;
            font-size: 0.8rem;
            line-height: 1.45;
        }
        .tech-tag {
            display: inline-block;
            background: #191F2C;
            color: #C7D2FE;
            border: 1px solid #2A3244;
            padding: 5px 11px;
            border-radius: 8px;
            font-size: 0.73rem;
            font-weight: 600;
            margin-right: 7px;
            margin-top: 8px;
        }
        .auth-panel {
            background: linear-gradient(165deg, #151A24 0%, #10141D 100%);
            border: 1px solid #252C3D;
            border-top: 3px solid #6366F1;
            border-radius: 20px;
            padding: 28px 26px 24px 26px;
            box-shadow: 0 24px 54px rgba(0, 0, 0, 0.42);
        }
        .auth-eyebrow {
            font-size: 0.7rem;
            color: #818CF8;
            font-weight: 700;
            letter-spacing: 0.9px;
            text-transform: uppercase;
            margin-bottom: 6px;
        }
        .auth-title {
            margin: 0 0 6px 0;
            color: #F9FAFB;
            font-size: 1.45rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }
        .auth-subtitle {
            margin: 0 0 18px 0;
            color: #9CA3AF;
            font-size: 0.84rem;
            line-height: 1.45;
        }
        .auth-divider {
            display: flex;
            align-items: center;
            text-align: center;
            color: #6B7280;
            font-size: 0.76rem;
            margin: 14px 0 12px 0;
        }
        .auth-divider::before,
        .auth-divider::after {
            content: '';
            flex: 1;
            border-bottom: 1px solid #232A3B;
        }
        .auth-divider::before { margin-right: 10px; }
        .auth-divider::after { margin-left: 10px; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div class='login-shell'></div>", unsafe_allow_html=True)
    spacer_l, col_hero, col_gap, col_auth, spacer_r = st.columns([0.16, 1.45, 0.14, 1.12, 0.16])

    with col_hero:
        st.markdown("""
        <div class="hero-panel">
            <div class="brand-badge">💠 YÖNETİM BİLİŞİM SİSTEMLERİ • LİSANS PROJESİ</div>
            <h1 style="font-size: 2.15rem; font-weight: 800; margin: 4px 0 14px 0; line-height: 1.18; color: #F9FAFB; letter-spacing: -0.025em;">
                Akıllı Kişisel Finans & <span style="color: #818CF8;">Karar Destek Paneli</span>
            </h1>
            <div class="dev-signature">
                👨‍💻 Geliştirici: <b>Haydar Efe Demirkan</b>
            </div>
            <p style="color: #9CA3AF; font-size: 0.94rem; line-height: 1.62; margin-bottom: 22px;">
                Harcama ve gelir verilerini Doğal Dil İşleme (NLP) ile anlamlandıran, nakit akışı ve bütçe uyarıları üreten ve gelecek ay gider projeksiyonları sunan yapay zeka tabanlı karar destek sistemi.
            </p>
            <div class="feature-pill">
                <div class="feature-title">🧠 Açıklanabilir Yapay Zeka (XAI) & NLP Ayrıştırıcı</div>
                <div class="feature-desc">Serbest metin, fiş görseli (OCR) veya CSV/Excel ekstreleri güven skoruyla sınıflandırır.</div>
            </div>
            <div class="feature-pill" style="border-left-color: #10B981;">
                <div class="feature-title">💰 Gelir, Nakit Akışı & Bütçe Uyarı Motoru</div>
                <div class="feature-desc">Net nakit akışı, tasarruf oranı ve %80 / %100 bütçe eşiği uyarılarını anlık sunar.</div>
            </div>
            <div class="feature-pill" style="border-left-color: #F59E0B;">
                <div class="feature-title">🔮 Gelecek Ay Tahmini & 'What-If' Simülatörü</div>
                <div class="feature-desc">Geçmiş trende dayalı gelecek ay gider tahmini, kategori kesinti simülasyonu ve hedef süresi sunar.</div>
            </div>
            <div style="margin-top: 18px; padding-top: 14px; border-top: 1px solid #222838;">
                <span class="tech-tag">⚡ Python & FastAPI</span>
                <span class="tech-tag">🤖 Scikit-Learn NLP</span>
                <span class="tech-tag">📸 OCR & Ekstre</span>
                <span class="tech-tag">📊 Plotly Analitik</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_auth:
        st.markdown("""
        <div class="auth-panel">
            <div class="auth-eyebrow">SİSTEM ERİŞİM PORTALI</div>
            <h3 class="auth-title">Karar Destek Paneline Giriş</h3>
            <p class="auth-subtitle">Devam etmek için kullanıcı bilgilerinizle oturum açın.</p>
        """, unsafe_allow_html=True)

        tab_login, tab_register = st.tabs(["🔐 Oturum Aç", "✨ Yeni Hesap"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Kullanıcı Adı", placeholder="Örn: efe")
                password = st.text_input("Şifre", type="password", placeholder="••••••••")
                submit_login = st.form_submit_button("Sisteme Giriş Yap", width="stretch")

                if submit_login:
                    try:
                        res = requests.post(
                            f"{API_URL}/login",
                            data={"username": username, "password": password}
                        )
                        if res.status_code == 200:
                            st.session_state.token = res.json()["access_token"]
                            profile_res = requests.get(f"{API_URL}/users/me", headers=get_headers())
                            st.session_state.user_info = profile_res.json()
                            st.rerun()
                        else:
                            st.error("Kullanıcı adı veya şifre hatalı.")
                    except Exception:
                        st.error("Backend API sunucusuna bağlanılamadı! Lütfen FastAPI sunucusunu kontrol edin.")

            st.markdown('<div class="auth-divider">veya sunum için tek tıkla</div>', unsafe_allow_html=True)
            if st.button("⚡ Demo Hesabıyla Hızlı Giriş (efe)", width="stretch"):
                try:
                    res = requests.post(f"{API_URL}/login", data={"username": "efe", "password": "123"})
                    if res.status_code == 200:
                        st.session_state.token = res.json()["access_token"]
                        profile_res = requests.get(f"{API_URL}/users/me", headers=get_headers())
                        st.session_state.user_info = profile_res.json()
                        st.rerun()
                    else:
                        st.warning("Demo hesabı bulunamadı, lütfen manuel giriş yapın.")
                except Exception:
                    st.error("Backend sunucusu çalışmıyor!")

        with tab_register:
            with st.form("register_form"):
                new_fullname = st.text_input("Ad Soyad", placeholder="Örn: Haydar Efe Demirkan")
                new_username = st.text_input("Kullanıcı Adı", placeholder="Kullanıcı adı belirleyin")
                new_password = st.text_input("Şifre", type="password", placeholder="Şifre belirleyin")
                submit_reg = st.form_submit_button("Hesabı Oluştur", width="stretch")

                if submit_reg:
                    res = requests.post(
                        f"{API_URL}/register",
                        json={"username": new_username, "password": new_password, "full_name": new_fullname}
                    )
                    if res.status_code == 201:
                        st.success("Hesabınız oluşturuldu! 'Oturum Aç' sekmesinden giriş yapabilirsiniz.")
                    else:
                        st.error(res.json().get("detail", "Kayıt sırasında hata oluştu."))

        st.markdown("</div>", unsafe_allow_html=True)


# ==========================================
# 2. KARAR DESTEK PANELİ ANA EKRANI
# ==========================================
else:
    user = st.session_state.user_info or {}
    now_dt = datetime.now()
    tr_period = f"{MONTHS_TR[now_dt.month]} {now_dt.year}"

    with st.sidebar:
        st.markdown(f"""
        <div style="background: rgba(22, 27, 38, 0.85); border: 1px solid #22293A; border-radius: 14px; padding: 14px 16px; margin-bottom: 14px;">
            <div style="font-size:0.68rem; color:#818CF8; font-weight:700; letter-spacing:0.9px;">HAYDAR EFE DEMİRKAN</div>
            <h3 style="margin:5px 0 6px 0; color:#F9FAFB; font-size:1.06rem; font-weight:700; line-height:1.35;">
                Akıllı Kişisel Finans & <span style="color:#818CF8;">Karar Destek Paneli</span>
            </h3>
            <div style="display:inline-flex; align-items:center; gap:6px; background:#151A24; border:1px solid #262E40; padding:4px 10px; border-radius:999px; font-size:0.78rem; color:#D1D5DB;">
                👤 <b style="color:#F9FAFB;">{user.get('full_name', 'Kullanıcı')}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### ⚡ Hızlı İşlem Girişi")
        with st.form("smart_expense_form", clear_on_submit=True):
            raw_input = st.text_area(
                "AI NLP Harcama Metni",
                placeholder="Örn: Starbucks kahve 145 TL\nveya toplu: Migros 450, Shell 850",
                height=82
            )
            add_btn = st.form_submit_button("✨ Analiz Et & Kaydet", width="stretch")
            if add_btn and raw_input:
                res = requests.post(
                    f"{API_URL}/expenses/smart",
                    json={"raw_text": raw_input},
                    headers=get_headers()
                )
                if res.status_code == 200:
                    st.session_state.last_xai_results = res.json().get("items", [])
                    st.rerun()
                else:
                    st.error(res.json().get("detail", "Hata oluştu."))

        with st.expander("💵 Gelir Kaydı Ekle"):
            with st.form("quick_income_form", clear_on_submit=True):
                inc_source = st.text_input("Gelir Kaynağı", placeholder="Örn: Maaş / Burs / Freelance")
                inc_amount = st.number_input("Tutar (₺)", min_value=1.0, step=100.0, value=15000.0)
                inc_cat = st.selectbox("Gelir Kategorisi", ["Maaş / Burs", "Freelance", "Ek Gelir", "Yatırım", "Genel Gelir"])
                inc_rec = st.checkbox("Düzenli Aylık Gelir", value=True)
                inc_btn = st.form_submit_button("Geliri Kaydet", width="stretch")
                if inc_btn and inc_source.strip():
                    inc_res = requests.post(
                        f"{API_URL}/incomes",
                        json={
                            "source": inc_source.strip(),
                            "amount": float(inc_amount),
                            "category": inc_cat,
                            "is_recurring": bool(inc_rec),
                        },
                        headers=get_headers(),
                    )
                    if inc_res.status_code in (200, 201):
                        st.success("Gelir eklendi!")
                        st.rerun()
                    else:
                        st.error(inc_res.json().get("detail", "Gelir kaydedilemedi."))

        with st.expander("📸 Fiş Fotoğrafından Oku (OCR)"):
            uploaded_receipt = st.file_uploader("Fiş görseli seçin", type=["jpg", "jpeg", "png"], key="receipt_ocr_uploader")
            if uploaded_receipt is not None and st.button("Fişi Tara", width="stretch"):
                with st.spinner("Fiş okunuyor..."):
                    files = {"file": (uploaded_receipt.name, uploaded_receipt.getvalue(), uploaded_receipt.type)}
                    ocr_res = requests.post(f"{API_URL}/ocr/scan", files=files, headers=get_headers())
                    if ocr_res.status_code == 200:
                        st.session_state.ocr_result = ocr_res.json()
                        st.success("Fiş okundu!")
                    else:
                        st.error("Fiş okunurken hata oluştu.")

            if st.session_state.ocr_result:
                o_res = st.session_state.ocr_result
                st.markdown(f"""
                <div class="xai-badge">
                    <b>{o_res.get('description', 'Fiş')}</b> — ₺{float(o_res.get('amount', 0.0)):,.2f}<br>
                    Kategori: <b style="color:#818CF8;">{o_res.get('category', 'Diğer')}</b> • Güven: <b>%{o_res.get('confidence', 0.0)}</b>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Fişi Harcama Olarak Kaydet", width="stretch"):
                    ocr_payload = {
                        "description": o_res.get("description", "Fiş Harcaması"),
                        "amount": float(o_res.get("amount", 0.0)),
                        "category": o_res.get("category", "Diğer"),
                    }
                    save_ocr = requests.post(f"{API_URL}/expenses", json=ocr_payload, headers=get_headers())
                    if save_ocr.status_code in (200, 201):
                        st.session_state.ocr_result = None
                        st.success("Fiş harcamalara eklendi!")
                        st.rerun()
                    else:
                        st.error("Fiş kaydedilemedi.")

        if st.session_state.last_xai_results:
            st.markdown("<div style='font-size:0.7rem; color:#A5B4FC; font-weight:700; margin-top:8px; letter-spacing:0.6px;'>🧠 SON XAI SINIFLANDIRMA</div>", unsafe_allow_html=True)
            for item in st.session_state.last_xai_results:
                st.markdown(f"""
                <div class="xai-badge">
                    <b>{item['description']}</b> — ₺{item['amount']:,.0f}<br>
                    Kategori: <b style="color:#818CF8;">{item['category']}</b> • Güven: <b>%{item['confidence']}</b>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        with st.expander("🎯 Aylık Bütçe & Sunum Ayarları", expanded=False):
            current_budget = float(user.get("monthly_budget", 15000.0))
            new_budget = st.number_input("Hedef Bütçe Limiti (₺)", min_value=500.0, value=current_budget, step=500.0)
            if st.button("Bütçe Hedefini Uygula", width="stretch"):
                res = requests.put(
                    f"{API_URL}/users/budget",
                    json={"monthly_budget": new_budget},
                    headers=get_headers()
                )
                if res.status_code == 200:
                    st.session_state.user_info["monthly_budget"] = new_budget
                    st.success("Bütçe güncellendi!")
                    st.rerun()

            if st.button("🎲 Demo Verisi Ekle (+45 Kayıt)", width="stretch"):
                res = requests.post(f"{API_URL}/demo/seed", headers=get_headers())
                if res.status_code == 200:
                    st.success("Sunum verileri eklendi!")
                    st.rerun()

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Güvenli Çıkış", width="stretch"):
            st.session_state.token = None
            st.session_state.user_info = None
            st.session_state.last_xai_results = []
            st.session_state.expenses_cache = []
            st.session_state.incomes_cache = []
            st.session_state.ocr_result = None
            st.rerun()

    # --- API VERİLERİNİ ÇEK ---
    summary_res = requests.get(f"{API_URL}/analytics/summary", headers=get_headers())
    expenses_res = requests.get(f"{API_URL}/expenses", headers=get_headers())

    cashflow_data = {
        "total_income": 0.0,
        "recurring_income": 0.0,
        "total_expense": 0.0,
        "net_cashflow": 0.0,
        "savings_rate": 0.0,
        "income_count": 0,
        "expense_count": 0,
    }
    try:
        cf_res = requests.get(f"{API_URL}/cashflow/summary", headers=get_headers())
        if cf_res.status_code == 200:
            cashflow_data = cf_res.json()
        inc_res = requests.get(f"{API_URL}/incomes", headers=get_headers())
        if inc_res.status_code == 200:
            st.session_state.incomes_cache = inc_res.json()
    except Exception:
        pass

    if summary_res.status_code == 200 and expenses_res.status_code == 200:
        summary = summary_res.json()
        expenses_list = expenses_res.json()
        incomes_list = st.session_state.incomes_cache
        st.session_state["expenses_cache"] = expenses_list

        # --- ÜST EXECUTIVE KOMUTA ÇUBUĞU ---
        col_banner, col_actions = st.columns([4.2, 1.15])
        with col_banner:
            st.markdown(f"""
            <div class="command-header">
                <div>
                    <div class="header-kicker">💠 KARAR DESTEK SİSTEMİ • {tr_period.upper()} ({summary['days_passed']}/{summary['days_in_month']}. GÜN)</div>
                    <h2 style="margin:0; font-size:1.5rem; font-weight:800; color:#F9FAFB; letter-spacing:-0.02em;">
                        Akıllı Kişisel Finans & Karar Destek Paneli
                    </h2>
                    <div style="color:#9CA3AF; font-size:0.83rem; margin-top:4px;">
                        Geliştirici: <b style="color:#E5E7EB;">Haydar Efe Demirkan</b> • Yapay Zeka & Davranışsal Finans Analitiği
                    </div>
                </div>
                <div style="text-align:right;">
                    <div class="status-pill">
                        <span class="live-dot"></span>XAI Engine & FastAPI Aktif
                    </div>
                    <div style="font-size:0.73rem; color:#6B7280; margin-top:6px;">
                        TF-IDF + Multinomial Naive Bayes
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_actions:
            st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
            html_report = build_executive_html_report(user.get("full_name", "Kullanıcı"), summary, cashflow_data)
            st.download_button(
                label="📄 Yönetici Raporu",
                data=html_report.encode("utf-8"),
                file_name=f"FinAI_Yonetici_Raporu_{datetime.now().strftime('%Y%m%d')}.html",
                mime="text/html",
                width="stretch"
            )
            st.caption("Tek tıkla HTML yönetici özeti indir")

        # --- 5'Lİ EXECUTIVE KPI KARTLARI ---
        change = summary["month_change_pct"]
        badge_class = "badge-red" if change > 0 else "badge-green"
        sign = "+" if change > 0 else ""

        forecast_obj = summary.get("next_month_forecast", {})
        next_pred = float(forecast_obj.get("predicted_amount", summary["projected_end_of_month"]))
        next_trend = forecast_obj.get("trend", "Dengeli")

        net_cf = float(cashflow_data.get("net_cashflow", 0.0))
        cf_badge = "badge-green" if net_cf >= 0 else "badge-red"
        cf_accent = "#10B981" if net_cf >= 0 else "#EF4444"
        sav_rate = float(cashflow_data.get("savings_rate", 0.0))

        rem = summary["remaining_budget"]
        usage_pct = float(summary.get("budget_usage_pct", 0.0))
        usage_clamped = max(0.0, min(100.0, usage_pct))
        rem_badge = "badge-green" if rem >= 0 else "badge-red"
        rem_accent = "#10B981" if usage_pct < 80 else ("#F59E0B" if usage_pct < 100 else "#EF4444")

        h_score = int(summary["health_score"])
        h_badge = "badge-green" if h_score >= 80 else ("badge-amber" if h_score >= 60 else "badge-red")
        h_accent = "#10B981" if h_score >= 80 else ("#F59E0B" if h_score >= 60 else "#EF4444")

        st.markdown(f"""
        <div class="kpi-grid">
            <div class="kpi-card" style="--accent: #6366F1;">
                <div class="kpi-top">
                    <div class="kpi-title">BU AY HARCAMA</div>
                    <div class="kpi-icon">💳</div>
                </div>
                <div class="kpi-value">₺{summary['total_this_month']:,.0f}</div>
                <span class="kpi-badge {badge_class}">{sign}%{change} geçen aya göre</span>
            </div>
            <div class="kpi-card" style="--accent: #818CF8;">
                <div class="kpi-top">
                    <div class="kpi-title">GELECEK AY TAHMİNİ</div>
                    <div class="kpi-icon">🔮</div>
                </div>
                <div class="kpi-value">₺{next_pred:,.0f}</div>
                <span class="kpi-badge badge-indigo">{next_trend}</span>
            </div>
            <div class="kpi-card" style="--accent: {cf_accent};">
                <div class="kpi-top">
                    <div class="kpi-title">NET NAKİT AKIŞI</div>
                    <div class="kpi-icon">💰</div>
                </div>
                <div class="kpi-value">₺{net_cf:,.0f}</div>
                <span class="kpi-badge {cf_badge}">Tasarruf Oranı: %{sav_rate}</span>
            </div>
            <div class="kpi-card" style="--accent: {rem_accent};">
                <div class="kpi-top">
                    <div class="kpi-title">KALAN BÜTÇE</div>
                    <div class="kpi-icon">🎯</div>
                </div>
                <div class="kpi-value">₺{rem:,.0f}</div>
                <span class="kpi-badge {rem_badge}">Kullanım: %{usage_pct}</span>
                <div class="mini-progress-bg">
                    <div class="mini-progress-fill" style="width:{usage_clamped}%; background:{rem_accent};"></div>
                </div>
            </div>
            <div class="kpi-card" style="--accent: {h_accent};">
                <div class="kpi-top">
                    <div class="kpi-title">FİNANSAL SAĞLIK</div>
                    <div class="kpi-icon">🛡️</div>
                </div>
                <div class="kpi-value">{h_score}<span style="font-size:0.95rem; color:#6B7280;">/100</span></div>
                <span class="kpi-badge {h_badge}">{summary['health_label']}</span>
                <div class="mini-progress-bg">
                    <div class="mini-progress-fill" style="width:{h_score}%; background:{h_accent};"></div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # --- AKILLI BÜTÇE UYARI ŞERİDİ ---
        budget_alerts = summary.get("budget_alerts", [])
        for alert in budget_alerts:
            lvl = alert.get("level", "info")
            css_cls = {
                "critical": "alert-critical",
                "warning": "alert-warning",
                "success": "alert-success",
            }.get(lvl, "alert-info")
            icon_txt = {"critical": "🚨", "warning": "⚠️", "success": "✅"}.get(lvl, "💡")
            st.markdown(f"""
            <div class="alert-banner {css_cls}">
                <div>{icon_txt} <b>{alert.get('title', 'Bildirim')}:</b> {alert.get('message', '')}</div>
                <div style="font-size:0.72rem; opacity:0.8; font-weight:600;">AKILLI UYARI</div>
            </div>
            """, unsafe_allow_html=True)

        # --- 3 PROFESYONEL SEKME ---
        tab1, tab2, tab3 = st.tabs([
            "📊 Yönetici Özeti & Davranış Analitiği",
            "🔮 AI Simülasyonu, Anomali & Sabit Giderler",
            "🧾 İşlem Defteri, Gelir & Asistan"
        ])

        # ==========================================
        # SEKME 1: YÖNETİCİ ÖZETİ & ANALİTİK
        # ==========================================
        with tab1:
            col_coach, col_mix = st.columns([1.45, 1])

            with col_coach:
                st.markdown("""
                <div class="section-card">
                    <div class="section-heading">🧠 AI Finansal Koç & Karar Özeti</div>
                    <div class="section-sub">Mevcut harcama hızınız, 50/30/20 dengesi ve gelecek ay projeksiyonuna göre otomatik bulgular</div>
                """, unsafe_allow_html=True)
                for insight in summary["insights"]:
                    st.markdown(f'<div class="ai-insight-card">{insight}</div>', unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

            with col_mix:
                st.markdown("""
                <div class="section-card">
                    <div class="section-heading">⚖️ 50/30/20 Harcama & Nakit Dengesi</div>
                    <div class="section-sub">Zorunlu ihtiyaçlar, kişisel istekler ve gelir-gider karşılaştırması</div>
                """, unsafe_allow_html=True)
                fig_balance = go.Figure(data=[
                    go.Bar(
                        name="Tutar (₺)",
                        x=["Toplam Gelir", "Zorunlu İhtiyaç", "Kişisel İstek", "Gelecek Ay Tahmini"],
                        y=[
                            float(cashflow_data.get("total_income", 0.0)),
                            float(summary.get("needs_total", 0.0)),
                            float(summary.get("wants_total", 0.0)),
                            next_pred,
                        ],
                        marker_color=["#10B981", "#6366F1", "#F59E0B", "#38BDF8"],
                        text=[
                            f"₺{float(cashflow_data.get('total_income', 0.0)):,.0f}",
                            f"₺{float(summary.get('needs_total', 0.0)):,.0f}",
                            f"₺{float(summary.get('wants_total', 0.0)):,.0f}",
                            f"₺{next_pred:,.0f}",
                        ],
                        textposition="outside",
                    )
                ])
                fig_balance.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E5E7EB", family="Inter"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="#1F2533", zeroline=False),
                    margin=dict(t=24, b=10, l=10, r=10),
                    height=265,
                    showlegend=False,
                )
                st.plotly_chart(fig_balance, width="stretch")
                st.markdown("</div>", unsafe_allow_html=True)

            if expenses_list:
                col_g1, col_g2 = st.columns([1.05, 1.05])

                with col_g1:
                    st.markdown("""
                    <div class="section-card">
                        <div class="section-heading">🎯 Kategori Bazlı Harcama Dağılımı</div>
                        <div class="section-sub">Bu ayki giderlerin kategorilere göre oransal dağılımı</div>
                    """, unsafe_allow_html=True)
                    cat_data = summary["category_breakdown"]
                    if cat_data:
                        fig_pie = px.pie(
                            names=list(cat_data.keys()),
                            values=list(cat_data.values()),
                            hole=0.64,
                            color_discrete_sequence=["#6366F1", "#38BDF8", "#10B981", "#F59E0B", "#A78BFA", "#F472B6", "#94A3B8"]
                        )
                        fig_pie.update_traces(textinfo="percent+label", textfont_size=11)
                        fig_pie.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#E5E7EB", family="Inter"),
                            margin=dict(t=16, b=16, l=10, r=10),
                            height=310,
                            showlegend=False,
                        )
                        st.plotly_chart(fig_pie, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

                with col_g2:
                    st.markdown("""
                    <div class="section-card">
                        <div class="section-heading">🧭 Bütçe Kullanım & Risk Göstergesi</div>
                        <div class="section-sub">Aylık hedef bütçeye göre anlık doluluk seviyesi</div>
                    """, unsafe_allow_html=True)
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number+delta",
                        value=summary["total_this_month"],
                        number={"prefix": "₺", "font": {"size": 32, "color": "#F9FAFB"}},
                        delta={"reference": summary["monthly_budget"], "increasing": {"color": "#EF4444"}, "decreasing": {"color": "#10B981"}},
                        gauge={
                            "axis": {"range": [0, max(summary["monthly_budget"] * 1.2, summary["projected_end_of_month"] * 1.1)], "tickcolor": "#9CA3AF"},
                            "bar": {"color": "#6366F1" if summary["total_this_month"] <= summary["monthly_budget"] else "#EF4444"},
                            "bgcolor": "#1F2533",
                            "borderwidth": 0,
                            "steps": [
                                {"range": [0, summary["monthly_budget"] * 0.75], "color": "rgba(16, 185, 129, 0.14)"},
                                {"range": [summary["monthly_budget"] * 0.75, summary["monthly_budget"]], "color": "rgba(245, 158, 11, 0.16)"},
                                {"range": [summary["monthly_budget"], summary["monthly_budget"] * 1.25], "color": "rgba(239, 68, 68, 0.18)"}
                            ],
                            "threshold": {
                                "line": {"color": "#EF4444", "width": 3},
                                "thickness": 0.8,
                                "value": summary["monthly_budget"]
                            }
                        }
                    ))
                    fig_gauge.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#E5E7EB", family="Inter"),
                        margin=dict(t=24, b=10, l=20, r=20),
                        height=310
                    )
                    st.plotly_chart(fig_gauge, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

                col_b1, col_b2 = st.columns(2)

                with col_b1:
                    st.markdown("""
                    <div class="section-card">
                        <div class="section-heading">📊 Dönemsel Kıyaslama: Geçen Ay vs. Bu Ay</div>
                        <div class="section-sub">Kategorilerdeki aylık harcama değişimi</div>
                    """, unsafe_allow_html=True)
                    curr_cats = summary.get("category_breakdown", {})
                    prev_cats = summary.get("prev_category_breakdown", {})
                    all_cats = sorted(list(set(list(curr_cats.keys()) + list(prev_cats.keys()))))

                    if all_cats:
                        fig_bar = go.Figure(data=[
                            go.Bar(name="Geçen Ay", x=all_cats, y=[prev_cats.get(c, 0) for c in all_cats], marker_color="#334155"),
                            go.Bar(name="Bu Ay", x=all_cats, y=[curr_cats.get(c, 0) for c in all_cats], marker_color="#6366F1")
                        ])
                        fig_bar.update_layout(
                            barmode="group",
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#E5E7EB", family="Inter"),
                            xaxis=dict(showgrid=False),
                            yaxis=dict(showgrid=True, gridcolor="#1F2533", title="Tutar (₺)"),
                            margin=dict(t=16, b=16, l=10, r=10),
                            height=280,
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                        )
                        st.plotly_chart(fig_bar, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

                with col_b2:
                    st.markdown("""
                    <div class="section-card">
                        <div class="section-heading">📅 Haftalık Harcama Yoğunluğu (Gün Bazlı)</div>
                        <div class="section-sub">Haftanın hangi günlerinde daha yüksek harcama yapıldığı</div>
                    """, unsafe_allow_html=True)
                    w_data = summary.get("weekday_breakdown", {})
                    if w_data:
                        days_list = list(w_data.keys())
                        vals_list = list(w_data.values())
                        colors = ["#818CF8" if d == summary.get("peak_day") else "#262E40" for d in days_list]
                        fig_week = go.Figure(data=[
                            go.Bar(x=days_list, y=vals_list, marker_color=colors)
                        ])
                        fig_week.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#E5E7EB", family="Inter"),
                            xaxis=dict(showgrid=False),
                            yaxis=dict(showgrid=True, gridcolor="#1F2533", title="Toplam (₺)"),
                            margin=dict(t=16, b=16, l=10, r=10),
                            height=280
                        )
                        st.plotly_chart(fig_week, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

        # ==========================================
        # SEKME 2: WHAT-IF SİMÜLATÖRÜ, ANOMALİ, SABİT GİDER & HEDEF MOTORU
        # ==========================================
        with tab2:
            col_sim, col_anom = st.columns([1.15, 1])

            with col_sim:
                st.markdown("### 🎛️ 'What-If' AI Tasarruf Simülatörü")
                st.caption("Belirli bir kategoride harcamalarınızı kıstığınızda ay sonu tahmininizin nasıl değişeceğini canlı simüle edin.")

                cat_breakdown = summary["category_breakdown"]
                if cat_breakdown:
                    target_cat = st.selectbox("Optimize Edilecek Kategori", list(cat_breakdown.keys()))
                    cut_pct = st.slider(f"'{target_cat}' Harcamalarında Kesinti Oranı (%)", min_value=5, max_value=70, value=25, step=5)

                    cat_current = cat_breakdown[target_cat]
                    saved_so_far = round(cat_current * (cut_pct / 100), 2)
                    days_passed = max(1, summary["days_passed"])
                    projected_saving = round((saved_so_far / days_passed) * summary["days_in_month"], 2)
                    new_projected_total = round(summary["projected_end_of_month"] - projected_saving, 2)

                    st.markdown(f"""
                    <div class="sim-result-box">
                        <div style="font-size:0.78rem; color:#A5B4FC; font-weight:700; letter-spacing:0.6px; margin-bottom:6px;">SİMÜLASYON SONUCU</div>
                        <div style="font-size:1.32rem; font-weight:700; color:#34D399; margin-bottom:8px;">
                            💰 Ay Sonu Ekstra Tasarruf: +₺{projected_saving:,.2f}
                        </div>
                        <div style="font-size:0.9rem; color:#E5E7EB; line-height:1.6;">
• Mevcut Ay Sonu Tahmini: <b>₺{summary['projected_end_of_month']:,.2f}</b><br>
• Simülasyon Sonrası Yeni Tahmin: <b style="color:#34D399;">₺{new_projected_total:,.2f}</b><br>
• Yıllık Projeksiyonda Net Kazanç: <b style="color:#818CF8;">₺{projected_saving * 12:,.2f}</b>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.info("Simülasyon için önce harcama kaydı ekleyin.")

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### 🔄 Sabit Gider & Abonelik Dedektörü")
                rec_items = summary.get("recurring_items", [])
                if rec_items:
                    for r in rec_items:
                        st.markdown(f"""
                        <div class="recurring-card">
                            <div style="display:flex; justify-content:space-between; font-weight:600; color:#C7D2FE;">
                                <span>📌 {r['description']} ({r['category']})</span>
                                <span>₺{r['amount']:,.2f} / ay</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("Bu ay tespit edilen sabit fatura veya abonelik kaydı yok.")

            with col_anom:
                st.markdown("### 🚨 AI Anomali & Sapma Dedektörü")
                st.caption("Standart sapma (Z-Score) analizi ile normal harcama alışkanlığınızın dışına çıkan işlemler.")

                anomalies = summary.get("anomalies", [])
                if anomalies:
                    for item in anomalies:
                        st.markdown(f"""
                        <div class="anomaly-card">
                            <div style="display:flex; justify-content:space-between; font-weight:600; color:#FCA5A5;">
                                <span>⚠️ {item['description']} ({item['category']})</span>
                                <span>₺{item['amount']:,.2f}</span>
                            </div>
                            <div style="font-size:0.82rem; color:#D1D5DB; margin-top:4px;">
                                Tarih: {item['date']} • Ortalama işlem tutarınızın <b>{item['ratio']} katı</b> büyüklüğünde olağandışı harcama.
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.success("✅ Bu ay istatistiksel sapma sınırını aşan olağandışı bir harcama tespit edilmedi.")

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("### 🔮 Gelecek Ay Tahmin Detayı")
                if forecast_obj.get("predicted_amount", 0.0) > 0:
                    st.markdown(f"""
                    <div class="sim-result-box">
                        <div style="font-size:0.78rem; color:#A5B4FC; font-weight:700; letter-spacing:0.6px; margin-bottom:6px;">{forecast_obj.get('method', 'Trend Analizi').upper()}</div>
                        <div style="font-size:1.25rem; font-weight:700; color:#F9FAFB; margin-bottom:6px;">
                            Tahmini Gider: ₺{float(forecast_obj.get('predicted_amount', 0.0)):,.2f}
                        </div>
                        <div style="font-size:0.86rem; color:#D1D5DB;">
                            Güven Aralığı: <b>₺{float(forecast_obj.get('lower_bound', 0.0)):,.2f} – ₺{float(forecast_obj.get('upper_bound', 0.0)):,.2f}</b> • Eğilim: <b>{next_trend}</b>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.info("Gelecek ay tahmini için henüz yeterli harcama verisi bulunmuyor.")

            st.markdown("---")
            st.markdown("### 🎯 Hedef & Birikim Süresi Motoru")
            with st.form("goal_simulator_form"):
                g_title = st.text_input("Hedef Adı", placeholder="Örn: Yeni Ekipman / Yedek Akçe")
                gc1, gc2, gc3 = st.columns(3)
                g_target = gc1.number_input("Hedef Tutar (₺)", min_value=100.0, step=500.0, value=15000.0)
                g_current = gc2.number_input("Mevcut Birikim (₺)", min_value=0.0, step=250.0, value=2500.0)
                g_extra = gc3.number_input("Aylık Ek Katkı (₺)", min_value=0.0, step=250.0, value=500.0)

                gc4, gc5 = st.columns(2)
                default_inc = float(cashflow_data.get("total_income") or 20000.0)
                avg_inc = gc4.number_input("Ort. Aylık Gelir (₺)", min_value=0.0, step=500.0, value=default_inc)
                avg_exp = gc5.number_input("Ort. Aylık Gider (₺)", min_value=0.0, step=500.0, value=float(summary.get("projected_end_of_month", 0.0)))

                submitted_goal = st.form_submit_button("Hedef Süresini Hesapla", width="stretch")

            if submitted_goal and g_title:
                g_data = None
                try:
                    g_res = requests.post(
                        f"{API_URL}/goals/simulate",
                        json={
                            "title": g_title,
                            "target_amount": g_target,
                            "current_amount": g_current,
                            "monthly_contribution": g_extra,
                        },
                        params={"avg_monthly_income": avg_inc, "avg_monthly_expense": avg_exp},
                        headers=get_headers(),
                        timeout=8,
                    )
                    if g_res.status_code == 200:
                        g_data = g_res.json()
                except Exception:
                    g_data = None

                if g_data is None:
                    g_data = local_goal_simulation(g_target, g_current, avg_inc, avg_exp, g_extra)

                st.progress(min(1.0, float(g_data["progress_percent"]) / 100.0))
                st.write(
                    f"**İlerleme:** %{g_data['progress_percent']} | "
                    f"**Kalan:** ₺{g_data['remaining_amount']:,.2f} | "
                    f"**Net Aylık Birikim Kapasitesi:** ₺{g_data['net_monthly_saving_capacity']:,.2f}"
                )
                st.info(g_data["status_message"])

        # ==========================================
        # SEKME 3: İŞLEM DEFTERİ, GELİR, EKSTRE & ASİSTAN
        # ==========================================
        with tab3:
            st.markdown("### 💵 Gelir Kayıtları & Nakit Akışı")
            c_cf1, c_cf2, c_cf3 = st.columns(3)
            c_cf1.metric("Toplam Gelir", f"₺{float(cashflow_data.get('total_income', 0.0)):,.2f}")
            c_cf2.metric("Düzenli Gelir", f"₺{float(cashflow_data.get('recurring_income', 0.0)):,.2f}")
            c_cf3.metric("Net Nakit Akışı", f"₺{float(cashflow_data.get('net_cashflow', 0.0)):,.2f}")

            if incomes_list:
                df_inc = pd.DataFrame(incomes_list)
                df_inc["created_at"] = pd.to_datetime(df_inc["created_at"]).dt.strftime("%d.%m.%Y %H:%M")
                df_inc["is_recurring"] = df_inc["is_recurring"].apply(lambda x: "🔁 Aylık" if x else "⚡ Tek Seferlik")
                inc_view = df_inc[["id", "created_at", "source", "category", "amount", "is_recurring"]]
                inc_view.columns = ["ID", "Tarih", "Gelir Kaynağı", "Kategori", "Tutar (₺)", "Tür"]
                st.dataframe(inc_view, width="stretch", hide_index=True)

                col_idel1, col_idel2 = st.columns([1, 3])
                with col_idel1:
                    del_inc_id = st.number_input("Silinecek Gelir ID", min_value=1, step=1, key="del_inc_id_input")
                with col_idel2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Seçili Gelir Kaydını Sil", key="del_inc_btn"):
                        d_res = requests.delete(f"{API_URL}/incomes/{int(del_inc_id)}", headers=get_headers())
                        if d_res.status_code == 200:
                            st.success(f"#{int(del_inc_id)} numaralı gelir silindi!")
                            st.rerun()
                        else:
                            st.error("Belirtilen ID'ye ait gelir bulunamadı.")
            else:
                st.info("Henüz kayıtlı gelir bulunmuyor. Sol menüdeki 'Gelir Kaydı Ekle' alanından ekleyebilirsin.")

            st.markdown("---")
            st.markdown("### 🧾 Kurumsal İşlem Defteri & Veri Yönetimi")
            if expenses_list:
                df_manage = pd.DataFrame(expenses_list)
                df_manage["created_at"] = pd.to_datetime(df_manage["created_at"])

                col_f1, col_f2, col_f3 = st.columns([1.5, 1.5, 1.2])
                with col_f1:
                    categories = ["Tümü"] + sorted(df_manage["category"].unique().tolist())
                    selected_cat = st.selectbox("Kategori Filtresi", categories)
                with col_f2:
                    search_query = st.text_input("Açıklama Ara", placeholder="Örn: Migros, Kahve...")
                with col_f3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    csv_data = df_manage[["id", "created_at", "description", "category", "amount"]].to_csv(index=False).encode("utf-8-sig")
                    st.download_button(
                        label="📥 Excel / CSV İndir",
                        data=csv_data,
                        file_name=f"Finans_Ekstre_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        width="stretch"
                    )

                filtered = df_manage.copy()
                if selected_cat != "Tümü":
                    filtered = filtered[filtered["category"] == selected_cat]
                if search_query:
                    filtered = filtered[filtered["description"].str.contains(search_query, case=False, na=False)]

                display_df = filtered[["id", "created_at", "description", "category", "amount", "is_ai_categorized"]].copy()
                display_df["created_at"] = display_df["created_at"].dt.strftime("%d.%m.%Y %H:%M")
                display_df["is_ai_categorized"] = display_df["is_ai_categorized"].apply(lambda x: "🤖 AI NLP" if x else "✍️ Manuel")
                display_df.columns = ["ID", "Tarih", "Açıklama", "Kategori", "Tutar (₺)", "Kaynak"]

                st.dataframe(display_df, width="stretch", hide_index=True)

                st.markdown("#### 🗑️ Hatalı İşlem Kaydını Sil")
                col_del1, col_del2 = st.columns([1, 3])
                with col_del1:
                    del_id = st.number_input("Silinecek İşlem ID", min_value=1, step=1)
                with col_del2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Seçili Kaydı Kalıcı Olarak Sil"):
                        del_res = requests.delete(f"{API_URL}/expenses/{int(del_id)}", headers=get_headers())
                        if del_res.status_code == 200:
                            st.success(f"#{int(del_id)} numaralı işlem silindi!")
                            st.rerun()
                        else:
                            st.error("Belirtilen ID'ye ait kayıt bulunamadı.")
            else:
                st.info("Henüz kayıtlı harcama bulunmuyor.")

            st.markdown("---")
            st.subheader("📄 Banka Ekstresi İçe Aktarma Sihirbazı (CSV / XLSX)")
            stmt_file = st.file_uploader("Ekstre dosyası seç", type=["csv", "xlsx", "xls"], key="stmt_uploader")
            if stmt_file is not None and st.button("Ekstreyi Analiz Et"):
                files = {"file": (stmt_file.name, stmt_file.getvalue(), stmt_file.type or "text/csv")}
                res = requests.post(f"{API_URL}/statements/parse", files=files, headers=get_headers())
                if res.status_code == 200:
                    parsed_rows = res.json().get("rows", [])
                    st.session_state["parsed_statement"] = parsed_rows
                    st.success(f"{len(parsed_rows)} işlem otomatik kategorize edildi.")
                    st.dataframe(parsed_rows, width="stretch")
                else:
                    st.error(res.json().get("detail", "Ekstre okunamadı."))

            if "parsed_statement" in st.session_state and st.session_state["parsed_statement"]:
                if st.button("Analiz Edilen Satırları Harcamalara Kaydet"):
                    saved_count = 0
                    for row in st.session_state["parsed_statement"]:
                        payload = {
                            "description": row["description"],
                            "amount": row["amount"],
                            "category": row["category"],
                        }
                        r = requests.post(f"{API_URL}/expenses", json=payload, headers=get_headers())
                        if r.status_code in (200, 201):
                            saved_count += 1
                    st.success(f"{saved_count} işlem harcamalara eklendi!")
                    del st.session_state["parsed_statement"]
                    st.rerun()

            st.markdown("---")
            st.subheader("🤖 Doğal Dilli Finans Asistanı")
            user_q = st.text_input("Harcamalarınla ilgili bir soru sor", placeholder="Örn: En çok neye harcadım?")
            if st.button("Asistana Sor") and user_q:
                current_expenses = st.session_state.get("expenses_cache", [])
                ask_res = requests.post(
                    f"{API_URL}/assistant/ask",
                    json={"question": user_q, "expenses": current_expenses},
                    headers=get_headers(),
                )
                if ask_res.status_code == 200:
                    st.info(ask_res.json().get("answer", ""))
                else:
                    st.error("Asistan yanıt veremedi.")