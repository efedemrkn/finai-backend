from datetime import datetime
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from email_ingest import sync_bank_emails
except Exception:
    sync_bank_emails = None

API_URL = "https://finai-backend-1.onrender.com"

MONTHS_TR = {
    1: "Ocak",
    2: "Şubat",
    3: "Mart",
    4: "Nisan",
    5: "Mayıs",
    6: "Haziran",
    7: "Temmuz",
    8: "Ağustos",
    9: "Eylül",
    10: "Ekim",
    11: "Kasım",
    12: "Aralık",
}

st.set_page_config(
    page_title="Akıllı Kişisel Finans & Karar Destek Paneli | Haydar Efe Demirkan",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded",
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

# --- OBSIDIAN & CHAMPAGNE GOLD DESIGN SYSTEM ---
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #0B0A08;
        color: #F5F2EB;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .stApp {
        background:
            radial-gradient(circle at 12% 6%, rgba(212, 175, 55, 0.08), transparent 36%),
            radial-gradient(circle at 88% 12%, rgba(180, 134, 25, 0.05), transparent 34%),
            #0B0A08;
        color: #F5F2EB;
    }

    .block-container {
        padding-top: 1.35rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1440px !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #110F0C;
        border-right: 1px solid #262119;
    }

    /* Üst Başlık Çubuğu */
    .top-header {
        background: linear-gradient(145deg, #16130F 0%, #110F0C 100%);
        border: 1px solid #2B251C;
        border-top: 2px solid #D4AF37;
        border-radius: 16px;
        padding: 20px 26px;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
    }
    .header-tag {
        display: inline-block;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #E5C158;
        background: rgba(212, 175, 55, 0.12);
        border: 1px solid rgba(212, 175, 55, 0.28);
        padding: 4px 11px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .status-chip {
        background: rgba(212, 175, 55, 0.09);
        border: 1px solid rgba(212, 175, 55, 0.28);
        color: #E5C158;
        padding: 6px 13px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 7px;
    }
    .live-dot {
        height: 8px;
        width: 8px;
        background-color: #E5C158;
        border-radius: 50%;
        display: inline-block;
        box-shadow: 0 0 8px rgba(229, 193, 88, 0.75);
    }

    /* 5'li KPI Grid */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 14px;
        margin: 18px 0 16px 0;
    }
    .kpi-card {
        background: linear-gradient(170deg, #16130F 0%, #110F0C 100%);
        border: 1px solid #29231A;
        border-top: 2px solid var(--accent, #D4AF37);
        border-radius: 14px;
        padding: 18px;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35);
        transition: transform 0.18s ease, border-color 0.18s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: #D4AF37;
    }
    .kpi-label {
        color: #A89F91;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-bottom: 8px;
    }
    .kpi-num {
        color: #FAF7F0;
        font-size: 1.5rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin-bottom: 10px;
    }
    .kpi-pill {
        display: inline-block;
        padding: 3px 9px;
        border-radius: 999px;
        font-size: 0.73rem;
        font-weight: 600;
    }
    .pill-gold { background: rgba(212, 175, 55, 0.13); color: #E5C158; border: 1px solid rgba(212, 175, 55, 0.28); }
    .pill-green { background: rgba(16, 185, 129, 0.13); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.28); }
    .pill-red { background: rgba(239, 68, 68, 0.13); color: #F87171; border: 1px solid rgba(239, 68, 68, 0.28); }
    .pill-amber { background: rgba(245, 158, 11, 0.13); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.28); }

    .bar-track {
        width: 100%;
        height: 5px;
        background: #231E17;
        border-radius: 999px;
        margin-top: 10px;
        overflow: hidden;
    }
    .bar-fill {
        height: 100%;
        border-radius: 999px;
    }

    /* Uyarı Kutuları */
    .alert-box {
        border-radius: 12px;
        padding: 12px 16px;
        margin-bottom: 10px;
        font-size: 0.86rem;
    }
    .alert-critical { background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); border-left: 4px solid #EF4444; color: #FCA5A5; }
    .alert-warning { background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); border-left: 4px solid #F59E0B; color: #FDE68A; }
    .alert-info { background: rgba(212, 175, 55, 0.09); border: 1px solid rgba(212, 175, 55, 0.28); border-left: 4px solid #D4AF37; color: #F3E5AB; }
    .alert-success { background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); border-left: 4px solid #10B981; color: #A7F3D0; }

    /* Bölüm & Kart Yüzeyleri */
    .panel-card {
        background: linear-gradient(170deg, #15120E 0%, #100E0B 100%);
        border: 1px solid #262119;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.32);
    }
    .panel-title {
        font-size: 1rem;
        font-weight: 700;
        color: #FAF7F0;
        margin: 0 0 4px 0;
    }
    .panel-desc {
        font-size: 0.82rem;
        color: #A89F91;
        margin: 0 0 14px 0;
    }

    .insight-row {
        background: #1A1611;
        border: 1px solid #2B251C;
        border-left: 3px solid #D4AF37;
        border-radius: 10px;
        padding: 12px 15px;
        margin-bottom: 10px;
        color: #EAE4D7;
        font-size: 0.88rem;
        line-height: 1.5;
    }

    .xai-box {
        background: #1A1611;
        border: 1px solid rgba(212, 175, 55, 0.3);
        border-radius: 10px;
        padding: 10px 12px;
        margin-top: 8px;
        font-size: 0.82rem;
        color: #F5F2EB;
    }

    .anomaly-box {
        background: rgba(239, 68, 68, 0.08);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-left: 3px solid #EF4444;
        border-radius: 10px;
        padding: 13px 15px;
        margin-bottom: 10px;
        color: #FCA5A5;
    }

    .recurring-box {
        background: #1A1611;
        border: 1px solid #2B251C;
        border-left: 3px solid #D4AF37;
        border-radius: 10px;
        padding: 12px 15px;
        margin-bottom: 10px;
        color: #F5F2EB;
    }

    .sim-box {
        background: linear-gradient(135deg, rgba(212, 175, 55, 0.12) 0%, rgba(26, 22, 17, 0.95) 100%);
        border: 1px solid rgba(212, 175, 55, 0.35);
        border-radius: 12px;
        padding: 16px 18px;
        margin-top: 10px;
        color: #F5F2EB;
    }

    /* Sekmeler */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #14110D;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #262119;
        margin-bottom: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        color: #A89F91 !important;
        font-weight: 600;
        font-size: 0.86rem;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #D4AF37 0%, #B88B1E 100%) !important;
        color: #0B0A08 !important;
        font-weight: 700 !important;
    }

    div[data-testid="stForm"] {
        background: #14110D;
        border: 1px solid #262119;
        border-radius: 12px;
        padding: 14px;
    }
    div[data-testid="stExpander"] {
        background: #14110D;
        border: 1px solid #262119 !important;
        border-radius: 12px !important;
    }

    .stButton > button, .stDownloadButton > button {
        background: linear-gradient(135deg, #D4AF37 0%, #B6891B 100%) !important;
        color: #0B0A08 !important;
        border: 1px solid #E5C158 !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 0.52rem 1rem !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: linear-gradient(135deg, #E5C158 0%, #C89D28 100%) !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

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


def sync_csv_to_api(target_csv: str = "data/transactions.csv") -> int:
    csv_path = Path(target_csv)
    if not csv_path.exists() or not st.session_state.token:
        return 0
    df = pd.read_csv(csv_path)
    if df.empty:
        return 0
    synced_file = Path("data/api_synced_rows.txt")
    synced_file.parent.mkdir(parents=True, exist_ok=True)
    synced = set(synced_file.read_text(encoding="utf-8").splitlines()) if synced_file.exists() else set()
    pushed = 0
    for idx, r in df.iterrows():
        key = f"{idx}|{r.get('tarih','')}|{r.get('aciklama','')}|{r.get('tutar','')}"
        if key in synced:
            continue
        payload = {
            "description": str(r.get("aciklama", "E-posta Ekstresi")),
            "amount": abs(float(r.get("tutar", 0.0))),
            "category": str(r.get("kategori", "Diğer")),
        }
        res = requests.post(f"{API_URL}/expenses", json=payload, headers=get_headers(), timeout=10)
        if res.status_code in (200, 201):
            synced.add(key)
            pushed += 1
    synced_file.write_text("\n".join(sorted(synced)), encoding="utf-8")
    return pushed


def local_goal_simulation(
    target_amount: float,
    current_amount: float,
    avg_income: float,
    avg_expense: float,
    extra_contrib: float,
) -> dict:
    remaining = max(0.0, target_amount - current_amount)
    progress = (
        min(100.0, (current_amount / target_amount) * 100)
        if target_amount > 0
        else 100.0
    )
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
    cat_rows = "".join(
        [
            f"<tr><td style='padding:10px;border-bottom:1px solid #e7dec8;'>{k}</td><td style='padding:10px;border-bottom:1px solid #e7dec8;text-align:right;font-weight:bold;'>₺{v:,.2f}</td></tr>"
            for k, v in summary.get("category_breakdown", {}).items()
        ]
    )
    insight_items = "".join(
        [f"<li style='margin-bottom:8px;'>{i}</li>" for i in summary.get("insights", [])]
    )
    forecast = summary.get("next_month_forecast", {})
    return f"""
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>Akıllı Kişisel Finans & Karar Destek Paneli - Yönetici Raporu</title>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #181512; max-width: 840px; margin: 40px auto; padding: 24px; }}
            .header {{ border-bottom: 3px solid #c59b27; padding-bottom: 16px; margin-bottom: 24px; display: flex; justify-content: space-between; }}
            .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }}
            .box {{ background: #faf8f5; border: 1px solid #e7dec8; border-radius: 10px; padding: 14px; }}
            .label {{ font-size: 11px; color: #6b6257; text-transform: uppercase; font-weight: bold; }}
            .val {{ font-size: 20px; font-weight: bold; margin-top: 4px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
            th {{ background: #181512; color: #f5e6b3; padding: 10px; text-align: left; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div>
                <h2 style="margin:0;color:#181512;">Akıllı Kişisel Finans & Karar Destek Paneli</h2>
                <p style="margin:4px 0 0 0;color:#b45309;font-weight:600;font-size:13px;">Geliştirici: Haydar Efe Demirkan</p>
            </div>
            <div style="text-align:right;font-size:13px;color:#57534e;">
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
        <h3>Yapay Zeka Yönetici Özeti & Bulgular</h3>
        <ul>{insight_items}</ul>
        <h3>Kategori Bazlı Harcama Dağılımı</h3>
        <table>
            <thead><tr><th>Kategori</th><th style="text-align:right;">Toplam Tutar</th></tr></thead>
            <tbody>{cat_rows}</tbody>
        </table>
    </body>
    </html>
    """


# ==========================================
# 1. SPLIT-SCREEN OBSIDIAN & GOLD GİRİŞ EKRANI
# ==========================================
if not st.session_state.token:
    st.markdown(
        """
    <style>
        .auth-hero {
            background: linear-gradient(165deg, #16130F 0%, #100E0B 100%);
            border: 1px solid #2B251C;
            border-top: 3px solid #D4AF37;
            border-radius: 18px;
            padding: 34px 32px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
        }
        .auth-card {
            background: linear-gradient(165deg, #16130F 0%, #100E0B 100%);
            border: 1px solid #2B251C;
            border-top: 3px solid #E5C158;
            border-radius: 18px;
            padding: 28px 26px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
        }
        .cap-item {
            background: #1A1611;
            border: 1px solid #29231A;
            border-left: 3px solid #D4AF37;
            border-radius: 12px;
            padding: 13px 15px;
            margin-bottom: 11px;
        }
        .cap-title { font-weight: 700; font-size: 0.9rem; color: #FAF7F0; margin-bottom: 2px; }
        .cap-sub { font-size: 0.8rem; color: #A89F91; }
        .stack-badge {
            display: inline-block;
            background: #1C1812;
            color: #E5C158;
            border: 1px solid #332B1F;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.74rem;
            font-weight: 600;
            margin-right: 6px;
            margin-top: 8px;
        }
    </style>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
    _, col_left, _, col_right, _ = st.columns([0.15, 1.45, 0.12, 1.1, 0.15])

    with col_left:
        st.markdown(
            """
        <div class="auth-hero">
            <div class="header-tag">Yönetim Bilişim Sistemleri • Bitirme / Portföy Projesi</div>
            <h1 style="font-size:2.1rem; font-weight:800; color:#FAF7F0; margin:0 0 10px 0; letter-spacing:-0.025em; line-height:1.18;">
                Akıllı Kişisel Finans & <span style="color:#E5C158;">Karar Destek Paneli</span>
            </h1>
            <div style="font-size:0.86rem; color:#A89F91; font-weight:600; margin-bottom:16px;">
                Geliştirici: <span style="color:#FAF7F0;">Haydar Efe Demirkan</span>
            </div>
            <p style="color:#C7BFB2; font-size:0.94rem; line-height:1.6; margin-bottom:20px;">
                Harcama ve gelir verilerini sınıflandıran, nakit akışı ve bütçe eşik uyarıları üreten, gelecek ay gider projeksiyonları sunan ve senaryo simülasyonu yapan karar destek uygulaması.
            </p>
            <div class="cap-item">
                <div class="cap-title">NLP Sınıflandırma, Fiş OCR ve Ekstre Ayrıştırma</div>
                <div class="cap-sub">Serbest metin, fiş görseli ve CSV/Excel dosyalarını kategorilere ayırır.</div>
            </div>
            <div class="cap-item" style="border-left-color:#10B981;">
                <div class="cap-title">Gelir, Nakit Akışı ve Bütçe Uyarı Sistemi</div>
                <div class="cap-sub">Net nakit akışı, tasarruf oranı ve %80 / %100 bütçe uyarılarını takip eder.</div>
            </div>
            <div class="cap-item" style="border-left-color:#E5C158;">
                <div class="cap-title">Gelecek Ay Tahmini ve 'What-If' Simülatörü</div>
                <div class="cap-sub">Geçmiş aylık eğilimlere göre tahmin üretir ve tasarruf senaryolarını gösterir.</div>
            </div>
            <div style="margin-top:14px; padding-top:12px; border-top:1px solid #262119;">
                <span class="stack-badge">FastAPI</span>
                <span class="stack-badge">Streamlit</span>
                <span class="stack-badge">Scikit-learn</span>
                <span class="stack-badge">Plotly</span>
                <span class="stack-badge">Pytest</span>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown(
            """
        <div class="auth-card">
            <div class="header-tag">Sistem Erişimi</div>
            <h3 style="margin:0 0 4px 0; color:#FAF7F0; font-weight:800;">Panele Giriş Yap</h3>
            <p style="margin:0 0 16px 0; color:#A89F91; font-size:0.84rem;">Hesabınızla oturum açın veya yeni hesap oluşturun.</p>
        """,
            unsafe_allow_html=True,
        )

        tab_login, tab_register = st.tabs(["Giriş Yap", "Kayıt Ol"])

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Kullanıcı Adı", placeholder="Örn: efe")
                password = st.text_input("Şifre", type="password", placeholder="••••••••")
                submit_login = st.form_submit_button("Sisteme Giriş Yap", width="stretch")

                if submit_login:
                    try:
                        res = requests.post(
                            f"{API_URL}/login",
                            data={"username": username, "password": password},
                        )
                        if res.status_code == 200:
                            st.session_state.token = res.json()["access_token"]
                            profile_res = requests.get(
                                f"{API_URL}/users/me", headers=get_headers()
                            )
                            st.session_state.user_info = profile_res.json()
                            st.rerun()
                        else:
                            st.error("Kullanıcı adı veya şifre hatalı.")
                    except Exception:
                        st.error("Backend API sunucusuna bağlanılamadı.")

            if st.button("Demo Hesabıyla Hızlı Giriş (efe)", width="stretch"):
                try:
                    res = requests.post(
                        f"{API_URL}/login", data={"username": "efe", "password": "123"}
                    )
                    if res.status_code == 200:
                        st.session_state.token = res.json()["access_token"]
                        profile_res = requests.get(
                            f"{API_URL}/users/me", headers=get_headers()
                        )
                        st.session_state.user_info = profile_res.json()
                        st.rerun()
                    else:
                        st.warning("Demo hesabı bulunamadı.")
                except Exception:
                    st.error("Backend sunucusuna ulaşılamadı.")

        with tab_register:
            with st.form("register_form"):
                new_fullname = st.text_input("Ad Soyad", placeholder="Örn: Haydar Efe Demirkan")
                new_username = st.text_input("Kullanıcı Adı", placeholder="Kullanıcı adı")
                new_password = st.text_input("Şifre", type="password", placeholder="Şifre")
                submit_reg = st.form_submit_button("Hesabı Oluştur", width="stretch")

                if submit_reg:
                    res = requests.post(
                        f"{API_URL}/register",
                        json={
                            "username": new_username,
                            "password": new_password,
                            "full_name": new_fullname,
                        },
                    )
                    if res.status_code == 201:
                        st.success("Hesap oluşturuldu. Giriş Yap sekmesinden devam edebilirsin.")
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
        st.markdown(
            f"""
        <div style="background:#16130F; border:1px solid #2B251C; border-top:2px solid #D4AF37; border-radius:12px; padding:14px; margin-bottom:14px;">
            <div style="font-size:0.7rem; font-weight:700; color:#E5C158; letter-spacing:0.07em;">HAYDAR EFE DEMİRKAN</div>
            <div style="font-size:1.05rem; font-weight:800; color:#FAF7F0; margin:4px 0 6px 0; line-height:1.3;">
                Akıllı Kişisel Finans & Karar Destek Paneli
            </div>
            <div style="font-size:0.8rem; color:#A89F91;">
                Kullanıcı: <b style="color:#FAF7F0;">{user.get('full_name', 'Kullanıcı')}</b>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        st.markdown("#### Hızlı Harcama Girişi (NLP)")
        with st.form("smart_expense_form", clear_on_submit=True):
            raw_input = st.text_area(
                "Harcama Metni",
                placeholder="Tek veya toplu harcama girin (tutar ve açıklama yazın).",
                height=80,
            )
            add_btn = st.form_submit_button("Analiz Et & Kaydet", width="stretch")
            if add_btn and raw_input:
                res = requests.post(
                    f"{API_URL}/expenses/smart",
                    json={"raw_text": raw_input},
                    headers=get_headers(),
                )
                if res.status_code == 200:
                    st.session_state.last_xai_results = res.json().get("items", [])
                    st.rerun()
                else:
                    st.error(res.json().get("detail", "Hata oluştu."))

        with st.expander("Gelir Kaydı Ekle"):
            with st.form("quick_income_form", clear_on_submit=True):
                inc_source = st.text_input("Gelir Kaynağı", placeholder="Gelir kaynağını girin")
                inc_amount = st.number_input("Tutar (₺)", min_value=1.0, step=100.0, value=15000.0)
                inc_cat = st.selectbox(
                    "Kategori",
                    ["Maaş / Burs", "Freelance", "Ek Gelir", "Yatırım", "Genel Gelir"],
                )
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
                        st.success("Gelir kaydedildi.")
                        st.rerun()
                    else:
                        st.error(inc_res.json().get("detail", "Gelir kaydedilemedi."))

        with st.expander("Fiş Tarama (OCR)"):
            uploaded_receipt = st.file_uploader(
                "Fiş görseli seçin", type=["jpg", "jpeg", "png"], key="receipt_ocr_uploader"
            )
            if uploaded_receipt is not None and st.button("Fişi Tara", width="stretch"):
                with st.spinner("Fiş okunuyor..."):
                    files = {
                        "file": (
                            uploaded_receipt.name,
                            uploaded_receipt.getvalue(),
                            uploaded_receipt.type,
                        )
                    }
                    ocr_res = requests.post(
                        f"{API_URL}/ocr/scan", files=files, headers=get_headers()
                    )
                    if ocr_res.status_code == 200:
                        st.session_state.ocr_result = ocr_res.json()
                        st.success("Fiş okundu.")
                    else:
                        st.error("Fiş okunurken hata oluştu.")

            if st.session_state.ocr_result:
                o_res = st.session_state.ocr_result
                st.markdown(
                    f"""
                <div class="xai-box">
                    <b>{o_res.get('description', 'Fiş')}</b> — ₺{float(o_res.get('amount', 0.0)):,.2f}<br>
                    Kategori: <b>{o_res.get('category', 'Diğer')}</b> • Güven: <b>%{o_res.get('confidence', 0.0)}</b>
                </div>
                """,
                    unsafe_allow_html=True,
                )
                if st.button("Fişi Harcamalara Ekle", width="stretch"):
                    ocr_payload = {
                        "description": o_res.get("description", "Fiş Harcaması"),
                        "amount": float(o_res.get("amount", 0.0)),
                        "category": o_res.get("category", "Diğer"),
                    }
                    save_ocr = requests.post(
                        f"{API_URL}/expenses", json=ocr_payload, headers=get_headers()
                    )
                    if save_ocr.status_code in (200, 201):
                        st.session_state.ocr_result = None
                        st.success("Fiş harcamalara eklendi.")
                        st.rerun()
                    else:
                        st.error("Fiş kaydedilemedi.")

        # --- E-POSTA OTOMATİK EKSTRE ÇEKME (IMAP) ---
        with st.expander("E-posta Otomatik Ekstre (IMAP)"):
            if sync_bank_emails is None:
                st.warning("`email_ingest.py` bulunamadı.")
            else:
                mail_user = st.text_input(
                    "Gmail Adresi",
                    value=os.getenv("MAIL_USER", ""),
                    placeholder="ornek@gmail.com",
                    key="sb_mail_user",
                )
                mail_pass = st.text_input(
                    "Uygulama Şifresi",
                    value=os.getenv("MAIL_PASS", ""),
                    type="password",
                    key="sb_mail_pass",
                )
                m_col1, m_col2 = st.columns(2)
                with m_col1:
                    mail_days = st.number_input("Gün", min_value=1, max_value=365, value=30, key="sb_mail_days")
                with m_col2:
                    mail_max = st.number_input("Maks.", min_value=1, max_value=100, value=25, key="sb_mail_max")
                mail_subj = st.text_input("Konu Filtresi", value="Ekstre", key="sb_mail_subj")
                push_api = st.checkbox("Yeni kayıtları Backend API'ye gönder", value=True, key="sb_mail_api")

                if st.button("E-postadan Ekstre Çek", width="stretch", key="sb_mail_btn"):
                    if not mail_user or not mail_pass:
                        st.error("Gmail adresi ve 16 haneli uygulama şifresi gerekli.")
                    else:
                        os.environ["MAIL_USER"] = mail_user.strip()
                        os.environ["MAIL_PASS"] = mail_pass.strip()
                        with st.spinner("E-postalar taranıyor..."):
                            try:
                                added = sync_bank_emails(
                                    target_csv="data/transactions.csv",
                                    subject_filter=mail_subj.strip() or "Ekstre",
                                    days_back=int(mail_days),
                                    max_emails=int(mail_max),
                                    timeout=15,
                                )
                                pushed = sync_csv_to_api("data/transactions.csv") if push_api else 0
                                st.success(f"{added} kayıt çekildi, {pushed} kayıt API'ye aktarıldı.")
                                st.rerun()
                            except Exception as exc:
                                st.error(f"E-posta senkron hatası: {exc}")

        if st.session_state.last_xai_results:
            st.markdown(
                "<div style='font-size:0.72rem; font-weight:700; color:#E5C158; margin-top:8px;'>SON XAI SINIFLANDIRMA</div>",
                unsafe_allow_html=True,
            )
            for item in st.session_state.last_xai_results:
                st.markdown(
                    f"""
                <div class="xai-box">
                    <b>{item['description']}</b> — ₺{item['amount']:,.0f}<br>
                    Kategori: <b>{item['category']}</b> • Güven: <b>%{item['confidence']}</b>
                </div>
                """,
                    unsafe_allow_html=True,
                )

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        with st.expander("Bütçe & Demo Ayarları"):
            current_budget = float(user.get("monthly_budget", 15000.0))
            new_budget = st.number_input(
                "Aylık Bütçe Limiti (₺)", min_value=500.0, value=current_budget, step=500.0
            )
            if st.button("Bütçeyi Güncelle", width="stretch"):
                res = requests.put(
                    f"{API_URL}/users/budget",
                    json={"monthly_budget": new_budget},
                    headers=get_headers(),
                )
                if res.status_code == 200:
                    st.session_state.user_info["monthly_budget"] = new_budget
                    st.success("Bütçe güncellendi.")
                    st.rerun()

            if st.button("Demo Verisi Ekle (+45 Kayıt)", width="stretch"):
                res = requests.post(f"{API_URL}/demo/seed", headers=get_headers())
                if res.status_code == 200:
                    st.success("Demo verileri eklendi.")
                    st.rerun()

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if st.button("Çıkış Yap", width="stretch"):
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

        # --- ÜST BAŞLIK ---
        col_h1, col_h2 = st.columns([4.3, 1.15])
        with col_h1:
            st.markdown(
                f"""
            <div class="top-header">
                <div>
                    <div class="header-tag">{tr_period} • Gün {summary['days_passed']}/{summary['days_in_month']}</div>
                    <h2 style="margin:0; font-size:1.45rem; font-weight:800; color:#FAF7F0; letter-spacing:-0.02em;">
                        Akıllı Kişisel Finans & Karar Destek Paneli
                    </h2>
                    <div style="color:#A89F91; font-size:0.84rem; margin-top:4px;">
                        Geliştirici: <b style="color:#FAF7F0;">Haydar Efe Demirkan</b> • TF-IDF + Multinomial Naive Bayes
                    </div>
                </div>
                <div class="status-chip">
                    <span class="live-dot"></span>API & Analitik Aktif
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        with col_h2:
            st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
            html_report = build_executive_html_report(
                user.get("full_name", "Kullanıcı"), summary, cashflow_data
            )
            st.download_button(
                label="Yönetici Raporu İndir",
                data=html_report.encode("utf-8"),
                file_name=f"FinAI_Rapor_{datetime.now().strftime('%Y%m%d')}.html",
                mime="text/html",
                width="stretch",
            )

        # --- 5'Lİ KPI KARTLARI ---
        change = summary["month_change_pct"]
        chg_pill = "pill-red" if change > 0 else "pill-green"
        sign = "+" if change > 0 else ""

        forecast_obj = summary.get("next_month_forecast", {})
        next_pred = float(
            forecast_obj.get("predicted_amount", summary["projected_end_of_month"])
        )
        next_trend = forecast_obj.get("trend", "Dengeli")

        net_cf = float(cashflow_data.get("net_cashflow", 0.0))
        cf_pill = "pill-green" if net_cf >= 0 else "pill-red"
        cf_accent = "#10B981" if net_cf >= 0 else "#EF4444"
        sav_rate = float(cashflow_data.get("savings_rate", 0.0))

        rem = summary["remaining_budget"]
        usage_pct = float(summary.get("budget_usage_pct", 0.0))
        usage_clamped = max(0.0, min(100.0, usage_pct))
        rem_pill = "pill-green" if rem >= 0 else "pill-red"
        rem_accent = (
            "#10B981" if usage_pct < 80 else ("#F59E0B" if usage_pct < 100 else "#EF4444")
        )

        h_score = int(summary["health_score"])
        h_pill = "pill-green" if h_score >= 80 else ("pill-amber" if h_score >= 60 else "pill-red")
        h_accent = "#10B981" if h_score >= 80 else ("#F59E0B" if h_score >= 60 else "#EF4444")

        st.markdown(
            f"""
        <div class="kpi-grid">
            <div class="kpi-card" style="--accent:#D4AF37;">
                <div class="kpi-label">Bu Ay Harcama</div>
                <div class="kpi-num">₺{summary['total_this_month']:,.0f}</div>
                <span class="kpi-pill {chg_pill}">{sign}%{change} geçen aya göre</span>
            </div>
            <div class="kpi-card" style="--accent:#E5C158;">
                <div class="kpi-label">Gelecek Ay Tahmini</div>
                <div class="kpi-num">₺{next_pred:,.0f}</div>
                <span class="kpi-pill pill-gold">{next_trend}</span>
            </div>
            <div class="kpi-card" style="--accent:{cf_accent};">
                <div class="kpi-label">Net Nakit Akışı</div>
                <div class="kpi-num">₺{net_cf:,.0f}</div>
                <span class="kpi-pill {cf_pill}">Tasarruf: %{sav_rate}</span>
            </div>
            <div class="kpi-card" style="--accent:{rem_accent};">
                <div class="kpi-label">Kalan Bütçe</div>
                <div class="kpi-num">₺{rem:,.0f}</div>
                <span class="kpi-pill {rem_pill}">Kullanım: %{usage_pct}</span>
                <div class="bar-track">
                    <div class="bar-fill" style="width:{usage_clamped}%; background:{rem_accent};"></div>
                </div>
            </div>
            <div class="kpi-card" style="--accent:{h_accent};">
                <div class="kpi-label">Finansal Sağlık</div>
                <div class="kpi-num">{h_score}<span style="font-size:0.95rem; color:#A89F91; font-weight:600;">/100</span></div>
                <span class="kpi-pill {h_pill}">{summary['health_label']}</span>
                <div class="bar-track">
                    <div class="bar-fill" style="width:{h_score}%; background:{h_accent};"></div>
                </div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        # --- BÜTÇE UYARILARI ---
        for alert in summary.get("budget_alerts", []):
            lvl = alert.get("level", "info")
            box_cls = {
                "critical": "alert-critical",
                "warning": "alert-warning",
                "success": "alert-success",
            }.get(lvl, "alert-info")
            st.markdown(
                f"""
            <div class="alert-box {box_cls}">
                <b>{alert.get('title', 'Bildirim')}:</b> {alert.get('message', '')}
            </div>
            """,
                unsafe_allow_html=True,
            )

        # --- SEKMELER ---
        tab1, tab2, tab3 = st.tabs(
            [
                "Genel Bakış & Analitik",
                "Tahmin, Simülasyon & Uyarılar",
                "İşlemler, Gelir & Asistan",
            ]
        )

        # ==========================================
        # SEKME 1: GENEL BAKIŞ & ANALİTİK
        # ==========================================
        with tab1:
            col_left_1, col_right_1 = st.columns([1.35, 1])

            with col_left_1:
                st.markdown(
                    """
                <div class="panel-card">
                    <div class="panel-title">Yönetici Özeti & Otomatik Bulgular</div>
                    <div class="panel-desc">Harcama hızı, ihtiyaç/istek oranı ve gelecek ay projeksiyonuna göre özet</div>
                """,
                    unsafe_allow_html=True,
                )
                for insight in summary["insights"]:
                    st.markdown(
                        f'<div class="insight-row">{insight}</div>',
                        unsafe_allow_html=True,
                    )
                st.markdown("</div>", unsafe_allow_html=True)

            with col_right_1:
                st.markdown(
                    """
                <div class="panel-card">
                    <div class="panel-title">Gelir, İhtiyaç, İstek & Tahmin</div>
                    <div class="panel-desc">Temel kalemlerin tutar karşılaştırması</div>
                """,
                    unsafe_allow_html=True,
                )
                fig_balance = go.Figure(
                    data=[
                        go.Bar(
                            x=[
                                "Gelir",
                                "İhtiyaç",
                                "İstek",
                                "Gelecek Ay",
                            ],
                            y=[
                                float(cashflow_data.get("total_income", 0.0)),
                                float(summary.get("needs_total", 0.0)),
                                float(summary.get("wants_total", 0.0)),
                                next_pred,
                            ],
                            marker_color=["#10B981", "#D4AF37", "#F59E0B", "#E5C158"],
                            text=[
                                f"₺{float(cashflow_data.get('total_income', 0.0)):,.0f}",
                                f"₺{float(summary.get('needs_total', 0.0)):,.0f}",
                                f"₺{float(summary.get('wants_total', 0.0)):,.0f}",
                                f"₺{next_pred:,.0f}",
                            ],
                            textposition="outside",
                        )
                    ]
                )
                fig_balance.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#EAE4D7", family="Plus Jakarta Sans"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="#262119", zeroline=False),
                    margin=dict(t=24, b=10, l=10, r=10),
                    height=265,
                    showlegend=False,
                )
                st.plotly_chart(fig_balance, width="stretch")
                st.markdown("</div>", unsafe_allow_html=True)

            if expenses_list:
                c1, c2 = st.columns(2)

                with c1:
                    st.markdown(
                        """
                    <div class="panel-card">
                        <div class="panel-title">Kategori Bazlı Dağılım</div>
                        <div class="panel-desc">Bu ayki giderlerin kategori payları</div>
                    """,
                        unsafe_allow_html=True,
                    )
                    cat_data = summary["category_breakdown"]
                    if cat_data:
                        fig_pie = px.pie(
                            names=list(cat_data.keys()),
                            values=list(cat_data.values()),
                            hole=0.62,
                            color_discrete_sequence=[
                                "#D4AF37",
                                "#E5C158",
                                "#10B981",
                                "#F59E0B",
                                "#9A7B2C",
                                "#38BDF8",
                                "#A89F91",
                            ],
                        )
                        fig_pie.update_traces(textinfo="percent+label", textfont_size=11)
                        fig_pie.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#EAE4D7", family="Plus Jakarta Sans"),
                            margin=dict(t=16, b=16, l=10, r=10),
                            height=300,
                            showlegend=False,
                        )
                        st.plotly_chart(fig_pie, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

                with c2:
                    st.markdown(
                        """
                    <div class="panel-card">
                        <div class="panel-title">Bütçe Kullanım Göstergesi</div>
                        <div class="panel-desc">Aylık hedef bütçeye göre mevcut harcama</div>
                    """,
                        unsafe_allow_html=True,
                    )
                    fig_gauge = go.Figure(
                        go.Indicator(
                            mode="gauge+number+delta",
                            value=summary["total_this_month"],
                            number={"prefix": "₺", "font": {"size": 30, "color": "#FAF7F0"}},
                            delta={
                                "reference": summary["monthly_budget"],
                                "increasing": {"color": "#EF4444"},
                                "decreasing": {"color": "#10B981"},
                            },
                            gauge={
                                "axis": {
                                    "range": [
                                        0,
                                        max(
                                            summary["monthly_budget"] * 1.2,
                                            summary["projected_end_of_month"] * 1.1,
                                        ),
                                    ],
                                    "tickcolor": "#A89F91",
                                },
                                "bar": {
                                    "color": "#D4AF37"
                                    if summary["total_this_month"] <= summary["monthly_budget"]
                                    else "#EF4444"
                                },
                                "bgcolor": "#231E17",
                                "borderwidth": 0,
                                "steps": [
                                    {
                                        "range": [0, summary["monthly_budget"] * 0.75],
                                        "color": "rgba(16, 185, 129, 0.14)",
                                    },
                                    {
                                        "range": [
                                            summary["monthly_budget"] * 0.75,
                                            summary["monthly_budget"],
                                        ],
                                        "color": "rgba(212, 175, 55, 0.15)",
                                    },
                                    {
                                        "range": [
                                            summary["monthly_budget"],
                                            summary["monthly_budget"] * 1.25,
                                        ],
                                        "color": "rgba(239, 68, 68, 0.16)",
                                    },
                                ],
                                "threshold": {
                                    "line": {"color": "#EF4444", "width": 3},
                                    "thickness": 0.8,
                                    "value": summary["monthly_budget"],
                                },
                            },
                        )
                    )
                    fig_gauge.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#EAE4D7", family="Plus Jakarta Sans"),
                        margin=dict(t=24, b=10, l=20, r=20),
                        height=300,
                    )
                    st.plotly_chart(fig_gauge, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

                c3, c4 = st.columns(2)

                with c3:
                    st.markdown(
                        """
                    <div class="panel-card">
                        <div class="panel-title">Geçen Ay vs. Bu Ay</div>
                        <div class="panel-desc">Kategori bazlı aylık kıyaslama</div>
                    """,
                        unsafe_allow_html=True,
                    )
                    curr_cats = summary.get("category_breakdown", {})
                    prev_cats = summary.get("prev_category_breakdown", {})
                    all_cats = sorted(
                        list(set(list(curr_cats.keys()) + list(prev_cats.keys())))
                    )
                    if all_cats:
                        fig_bar = go.Figure(
                            data=[
                                go.Bar(
                                    name="Geçen Ay",
                                    x=all_cats,
                                    y=[prev_cats.get(c, 0) for c in all_cats],
                                    marker_color="#3B3328",
                                ),
                                go.Bar(
                                    name="Bu Ay",
                                    x=all_cats,
                                    y=[curr_cats.get(c, 0) for c in all_cats],
                                    marker_color="#D4AF37",
                                ),
                            ]
                        )
                        fig_bar.update_layout(
                            barmode="group",
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#EAE4D7", family="Plus Jakarta Sans"),
                            xaxis=dict(showgrid=False),
                            yaxis=dict(showgrid=True, gridcolor="#262119", title="Tutar (₺)"),
                            margin=dict(t=16, b=16, l=10, r=10),
                            height=275,
                            legend=dict(
                                orientation="h",
                                yanchor="bottom",
                                y=1.02,
                                xanchor="right",
                                x=1,
                            ),
                        )
                        st.plotly_chart(fig_bar, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

                with c4:
                    st.markdown(
                        """
                    <div class="panel-card">
                        <div class="panel-title">Haftalık Harcama Dağılımı</div>
                        <div class="panel-desc">Haftanın günlerine göre toplam harcamalar</div>
                    """,
                        unsafe_allow_html=True,
                    )
                    w_data = summary.get("weekday_breakdown", {})
                    if w_data:
                        days_list = list(w_data.keys())
                        vals_list = list(w_data.values())
                        colors = [
                            "#E5C158" if d == summary.get("peak_day") else "#4A3F2E"
                            for d in days_list
                        ]
                        fig_week = go.Figure(
                            data=[go.Bar(x=days_list, y=vals_list, marker_color=colors)]
                        )
                        fig_week.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#EAE4D7", family="Plus Jakarta Sans"),
                            xaxis=dict(showgrid=False),
                            yaxis=dict(showgrid=True, gridcolor="#262119", title="Toplam (₺)"),
                            margin=dict(t=16, b=16, l=10, r=10),
                            height=275,
                        )
                        st.plotly_chart(fig_week, width="stretch")
                    st.markdown("</div>", unsafe_allow_html=True)

        # ==========================================
        # SEKME 2: TAHMİN, SİMÜLASYON & UYARILAR
        # ==========================================
        with tab2:
            col_s1, col_s2 = st.columns([1.15, 1])

            with col_s1:
                st.markdown(
                    """
                <div class="panel-card">
                    <div class="panel-title">'What-If' Tasarruf Simülatörü</div>
                    <div class="panel-desc">Seçili kategorideki harcama kesintisinin ay sonu ve yıllık etkisini hesaplayın</div>
                """,
                    unsafe_allow_html=True,
                )
                cat_breakdown = summary["category_breakdown"]
                if cat_breakdown:
                    target_cat = st.selectbox(
                        "Kategori Seçin", list(cat_breakdown.keys())
                    )
                    cut_pct = st.slider(
                        "Kesinti Oranı (%)", min_value=5, max_value=70, value=25, step=5
                    )
                    cat_current = cat_breakdown[target_cat]
                    saved_so_far = round(cat_current * (cut_pct / 100), 2)
                    days_passed = max(1, summary["days_passed"])
                    projected_saving = round(
                        (saved_so_far / days_passed) * summary["days_in_month"], 2
                    )
                    new_projected_total = round(
                        summary["projected_end_of_month"] - projected_saving, 2
                    )
                    st.markdown(
                        f"""
                    <div class="sim-box">
                        <div style="font-size:0.76rem; font-weight:700; color:#E5C158; margin-bottom:4px;">SİMÜLASYON ÇIKTISI</div>
                        <div style="font-size:1.25rem; font-weight:800; color:#34D399; margin-bottom:8px;">
                            Tahmini Ek Tasarruf: +₺{projected_saving:,.2f}
                        </div>
                        <div style="font-size:0.88rem; color:#EAE4D7; line-height:1.6;">
                            Mevcut Ay Sonu Tahmini: <b>₺{summary['projected_end_of_month']:,.2f}</b><br>
                            Simülasyon Sonrası Tahmin: <b>₺{new_projected_total:,.2f}</b><br>
                            Yıllık Olası Kazanç: <b>₺{projected_saving * 12:,.2f}</b>
                        </div>
                    </div>
                    """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.info("Simülasyon için önce harcama kaydı ekleyin.")
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown(
                    """
                <div class="panel-card">
                    <div class="panel-title">Sabit Gider & Abonelikler</div>
                    <div class="panel-desc">Fatura ve tekrarlayan abonelik niteliğindeki işlemler</div>
                """,
                    unsafe_allow_html=True,
                )
                rec_items = summary.get("recurring_items", [])
                if rec_items:
                    for r in rec_items:
                        st.markdown(
                            f"""
                        <div class="recurring-box">
                            <div style="display:flex; justify-content:space-between; font-weight:600;">
                                <span>{r['description']} ({r['category']})</span>
                                <span>₺{r['amount']:,.2f}</span>
                            </div>
                        </div>
                        """,
                            unsafe_allow_html=True,
                        )
                else:
                    st.info("Bu ay sabit fatura veya abonelik kaydı görünmüyor.")
                st.markdown("</div>", unsafe_allow_html=True)

            with col_s2:
                st.markdown(
                    """
                <div class="panel-card">
                    <div class="panel-title">Gelecek Ay Harcama Tahmini</div>
                    <div class="panel-desc">Geçmiş aylık verilerin ağırlıklı eğilimine dayalı projeksiyon</div>
                """,
                    unsafe_allow_html=True,
                )
                if forecast_obj.get("predicted_amount", 0.0) > 0:
                    st.markdown(
                        f"""
                    <div class="sim-box">
                        <div style="font-size:0.76rem; font-weight:700; color:#E5C158; margin-bottom:4px;">{forecast_obj.get('method', 'Trend Analizi')}</div>
                        <div style="font-size:1.3rem; font-weight:800; color:#FAF7F0; margin-bottom:6px;">
                            ₺{float(forecast_obj.get('predicted_amount', 0.0)):,.2f}
                        </div>
                        <div style="font-size:0.85rem; color:#C7BFB2;">
                            Aralık: <b>₺{float(forecast_obj.get('lower_bound', 0.0)):,.2f} – ₺{float(forecast_obj.get('upper_bound', 0.0)):,.2f}</b> • Eğilim: <b>{next_trend}</b>
                        </div>
                    </div>
                    """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.info("Gelecek ay tahmini için henüz yeterli veri yok.")
                st.markdown("</div>", unsafe_allow_html=True)

                st.markdown(
                    """
                <div class="panel-card">
                    <div class="panel-title">Anomali & Sapma Tespiti</div>
                    <div class="panel-desc">Ortalama işlemin belirgin üzerinde kalan kayıtlar</div>
                """,
                    unsafe_allow_html=True,
                )
                anomalies = summary.get("anomalies", [])
                if anomalies:
                    for item in anomalies:
                        st.markdown(
                            f"""
                        <div class="anomaly-box">
                            <div style="display:flex; justify-content:space-between; font-weight:700;">
                                <span>{item['description']} ({item['category']})</span>
                                <span>₺{item['amount']:,.2f}</span>
                            </div>
                            <div style="font-size:0.8rem; margin-top:4px;">
                                Tarih: {item['date']} • Ortalamanın <b>{item['ratio']} katı</b>
                            </div>
                        </div>
                        """,
                            unsafe_allow_html=True,
                        )
                else:
                    st.success("Olağandışı harcama sapması tespit edilmedi.")
                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(
                """
            <div class="panel-card">
                <div class="panel-title">Hedef & Birikim Süresi Hesaplayıcı</div>
                <div class="panel-desc">Birikim hedefine ulaşma süresini ve aylık kapasiteyi görün</div>
            """,
                unsafe_allow_html=True,
            )
            with st.form("goal_simulator_form"):
                g_title = st.text_input("Hedef Adı", placeholder="Hedef adını girin")
                gc1, gc2, gc3 = st.columns(3)
                g_target = gc1.number_input(
                    "Hedef Tutar (₺)", min_value=100.0, step=500.0, value=15000.0
                )
                g_current = gc2.number_input(
                    "Mevcut Birikim (₺)", min_value=0.0, step=250.0, value=2500.0
                )
                g_extra = gc3.number_input(
                    "Aylık Ek Katkı (₺)", min_value=0.0, step=250.0, value=500.0
                )

                gc4, gc5 = st.columns(2)
                default_inc = float(cashflow_data.get("total_income") or 20000.0)
                avg_inc = gc4.number_input(
                    "Ort. Aylık Gelir (₺)", min_value=0.0, step=500.0, value=default_inc
                )
                avg_exp = gc5.number_input(
                    "Ort. Aylık Gider (₺)",
                    min_value=0.0,
                    step=500.0,
                    value=float(summary.get("projected_end_of_month", 0.0)),
                )

                submitted_goal = st.form_submit_button("Süreyi Hesapla", width="stretch")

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
                        params={
                            "avg_monthly_income": avg_inc,
                            "avg_monthly_expense": avg_exp,
                        },
                        headers=get_headers(),
                        timeout=8,
                    )
                    if g_res.status_code == 200:
                        g_data = g_res.json()
                except Exception:
                    g_data = None

                if g_data is None:
                    g_data = local_goal_simulation(
                        g_target, g_current, avg_inc, avg_exp, g_extra
                    )

                st.progress(min(1.0, float(g_data["progress_percent"]) / 100.0))
                st.write(
                    f"**İlerleme:** %{g_data['progress_percent']} | "
                    f"**Kalan:** ₺{g_data['remaining_amount']:,.2f} | "
                    f"**Net Aylık Kapasite:** ₺{g_data['net_monthly_saving_capacity']:,.2f}"
                )
                st.info(g_data["status_message"])
            st.markdown("</div>", unsafe_allow_html=True)

        # ==========================================
        # SEKME 3: İŞLEMLER, GELİR & ASİSTAN
        # ==========================================
        with tab3:
            st.markdown(
                """
            <div class="panel-card">
                <div class="panel-title">Gelir Kayıtları & Nakit Akışı</div>
                <div class="panel-desc">Kayıtlı gelirler ve net nakit akışı özeti</div>
            """,
                unsafe_allow_html=True,
            )
            c_cf1, c_cf2, c_cf3 = st.columns(3)
            c_cf1.metric(
                "Toplam Gelir", f"₺{float(cashflow_data.get('total_income', 0.0)):,.2f}"
            )
            c_cf2.metric(
                "Düzenli Gelir",
                f"₺{float(cashflow_data.get('recurring_income', 0.0)):,.2f}",
            )
            c_cf3.metric(
                "Net Nakit Akışı", f"₺{float(cashflow_data.get('net_cashflow', 0.0)):,.2f}"
            )

            if incomes_list:
                df_inc = pd.DataFrame(incomes_list)
                df_inc["created_at"] = pd.to_datetime(df_inc["created_at"]).dt.strftime(
                    "%d.%m.%Y %H:%M"
                )
                df_inc["is_recurring"] = df_inc["is_recurring"].apply(
                    lambda x: "Aylık" if x else "Tek Seferlik"
                )
                inc_view = df_inc[
                    ["id", "created_at", "source", "category", "amount", "is_recurring"]
                ]
                inc_view.columns = [
                    "ID",
                    "Tarih",
                    "Gelir Kaynağı",
                    "Kategori",
                    "Tutar (₺)",
                    "Tür",
                ]
                st.dataframe(inc_view, width="stretch", hide_index=True)

                col_idel1, col_idel2 = st.columns([1, 3])
                with col_idel1:
                    del_inc_id = st.number_input(
                        "Silinecek Gelir ID", min_value=1, step=1, key="del_inc_id_input"
                    )
                with col_idel2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Gelir Kaydını Sil", key="del_inc_btn"):
                        d_res = requests.delete(
                            f"{API_URL}/incomes/{int(del_inc_id)}", headers=get_headers()
                        )
                        if d_res.status_code == 200:
                            st.success(f"#{int(del_inc_id)} numaralı gelir silindi.")
                            st.rerun()
                        else:
                            st.error("Gelir kaydı bulunamadı.")
            else:
                st.info("Henüz gelir kaydı bulunmuyor.")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(
                """
            <div class="panel-card">
                <div class="panel-title">Harcama Defteri</div>
                <div class="panel-desc">Filtreleme, CSV dışa aktarma ve kayıt silme</div>
            """,
                unsafe_allow_html=True,
            )
            if expenses_list:
                df_manage = pd.DataFrame(expenses_list)
                df_manage["created_at"] = pd.to_datetime(df_manage["created_at"])

                col_f1, col_f2, col_f3 = st.columns([1.5, 1.5, 1.2])
                with col_f1:
                    categories = ["Tümü"] + sorted(
                        df_manage["category"].unique().tolist()
                    )
                    selected_cat = st.selectbox("Kategori", categories)
                with col_f2:
                    search_query = st.text_input(
                        "Açıklama Ara", placeholder="Açıklamada ara..."
                    )
                with col_f3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    csv_data = (
                        df_manage[["id", "created_at", "description", "category", "amount"]]
                        .to_csv(index=False)
                        .encode("utf-8-sig")
                    )
                    st.download_button(
                        label="CSV İndir",
                        data=csv_data,
                        file_name=f"Finans_Ekstre_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        width="stretch",
                    )

                filtered = df_manage.copy()
                if selected_cat != "Tümü":
                    filtered = filtered[filtered["category"] == selected_cat]
                if search_query:
                    filtered = filtered[
                        filtered["description"].str.contains(
                            search_query, case=False, na=False
                        )
                    ]

                display_df = filtered[
                    [
                        "id",
                        "created_at",
                        "description",
                        "category",
                        "amount",
                        "is_ai_categorized",
                    ]
                ].copy()
                display_df["created_at"] = display_df["created_at"].dt.strftime(
                    "%d.%m.%Y %H:%M"
                )
                display_df["is_ai_categorized"] = display_df["is_ai_categorized"].apply(
                    lambda x: "AI NLP" if x else "Manuel"
                )
                display_df.columns = [
                    "ID",
                    "Tarih",
                    "Açıklama",
                    "Kategori",
                    "Tutar (₺)",
                    "Kaynak",
                ]

                st.dataframe(display_df, width="stretch", hide_index=True)

                col_del1, col_del2 = st.columns([1, 3])
                with col_del1:
                    del_id = st.number_input("Silinecek İşlem ID", min_value=1, step=1)
                with col_del2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("İşlemi Sil"):
                        del_res = requests.delete(
                            f"{API_URL}/expenses/{int(del_id)}", headers=get_headers()
                        )
                        if del_res.status_code == 200:
                            st.success(f"#{int(del_id)} numaralı işlem silindi.")
                            st.rerun()
                        else:
                            st.error("İşlem bulunamadı.")
            else:
                st.info("Henüz harcama kaydı bulunmuyor.")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(
                """
            <div class="panel-card">
                <div class="panel-title">Banka Ekstresi İçe Aktarma (CSV / XLSX)</div>
                <div class="panel-desc">Ekstre dosyasını yükleyip satırları kategorize edin</div>
            """,
                unsafe_allow_html=True,
            )
            mail_csv_path = Path("data/transactions.csv")
            if mail_csv_path.exists():
                try:
                    df_mail_tx = pd.read_csv(mail_csv_path)
                    if not df_mail_tx.empty:
                        st.caption(f"E-postadan çekilen son kayıtlar ({len(df_mail_tx)} satır):")
                        st.dataframe(df_mail_tx.tail(10), width="stretch", hide_index=True)
                        if st.button("E-posta CSV Kayıtlarını API'ye Gönder", key="mail_csv_push_btn"):
                            pushed_cnt = sync_csv_to_api("data/transactions.csv")
                            st.success(f"{pushed_cnt} yeni e-posta kaydı API'ye gönderildi.")
                            st.rerun()
                except Exception:
                    pass

            stmt_file = st.file_uploader(
                "Ekstre dosyası seç", type=["csv", "xlsx", "xls"], key="stmt_uploader"
            )
            if stmt_file is not None and st.button("Ekstreyi Analiz Et"):
                files = {
                    "file": (
                        stmt_file.name,
                        stmt_file.getvalue(),
                        stmt_file.type or "text/csv",
                    )
                }
                res = requests.post(
                    f"{API_URL}/statements/parse", files=files, headers=get_headers()
                )
                if res.status_code == 200:
                    parsed_rows = res.json().get("rows", [])
                    st.session_state["parsed_statement"] = parsed_rows
                    st.success(f"{len(parsed_rows)} satır ayrıştırıldı.")
                    st.dataframe(parsed_rows, width="stretch")
                else:
                    st.error(res.json().get("detail", "Ekstre okunamadı."))

            if "parsed_statement" in st.session_state and st.session_state[
                "parsed_statement"
            ]:
                if st.button("Satırları Harcamalara Kaydet"):
                    saved_count = 0
                    for row in st.session_state["parsed_statement"]:
                        payload = {
                            "description": row["description"],
                            "amount": row["amount"],
                            "category": row["category"],
                        }
                        r = requests.post(
                            f"{API_URL}/expenses", json=payload, headers=get_headers()
                        )
                        if r.status_code in (200, 201):
                            saved_count += 1
                    st.success(f"{saved_count} işlem kaydedildi.")
                    del st.session_state["parsed_statement"]
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown(
                """
            <div class="panel-card">
                <div class="panel-title">Finans Asistanı</div>
                <div class="panel-desc">Harcama dağılımı ve tasarruf önerileri hakkında soru sorun</div>
            """,
                unsafe_allow_html=True,
            )
            user_q = st.text_input(
                "Soru", placeholder="Harcamalarınız veya tasarruf önerileri hakkında soru yazın"
            )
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
            st.markdown("</div>", unsafe_allow_html=True)