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

NAV_ITEMS = [
    ("Genel Bakış", "Özet, KPI & Grafikler"),
    ("İşlemler & Gelir", "Defter, OCR & Ekstre"),
    ("Tahmin & Simülasyon", "What-If, Anomali & Hedef"),
    ("Asistan & Rapor", "AI Soru-Cevap & Dışa Aktarım"),
    ("Hesap & Güvenlik", "Şifre, Bütçe & IMAP"),
]
NAV_PAGES = [item[0] for item in NAV_ITEMS]

CHART_COLORS = [
    "#3B82F6",
    "#0EA5E9",
    "#10B981",
    "#6366F1",
    "#64748B",
    "#38BDF8",
    "#94A3B8",
]

st.set_page_config(
    page_title="FinAI | Kişisel Finans & Karar Destek Paneli",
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

# --- OBSIDIAN EXECUTIVE / SLATE & INDIGO DESIGN SYSTEM ---
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #0F172A;
        color: #F8FAFC;
        font-variant-numeric: tabular-nums;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    header[data-testid="stHeader"] {
        background: transparent !important;
        border: none !important;
        height: 3.1rem !important;
    }
    header[data-testid="stHeader"] > div:first-child {
        visibility: visible !important;
    }
    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="collapsedControl"] button {
        background: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
    }

    .block-container {
        padding-top: 1.25rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1400px !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #1E293B;
    }

    /* Sekme hizalama ve aktif vurgu */
    div[data-baseweb="tab-list"] {
        gap: 6px;
        border-bottom: 1px solid #334155 !important;
    }
    button[data-baseweb="tab"] {
        background: transparent !important;
        color: #94A3B8 !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 8px 14px !important;
        font-weight: 600 !important;
        font-size: 0.86rem !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #F8FAFC !important;
        background: rgba(37, 99, 235, 0.16) !important;
    }
    div[data-baseweb="tab-highlight"] {
        background-color: #3B82F6 !important;
        height: 2px !important;
    }

    /* Profesyonel Sidebar Navigasyon */
    .nav-heading {
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #64748B;
        margin: 4px 0 8px 4px;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        display: flex;
        flex-direction: column;
        gap: 6px;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 10px;
        padding: 10px 13px;
        margin: 0 !important;
        color: #94A3B8 !important;
        font-weight: 600;
        font-size: 0.88rem;
        transition: all 0.16s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: #1E293B;
        border-color: #334155;
        color: #F8FAFC !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {
        background: linear-gradient(90deg, rgba(37, 99, 235, 0.24) 0%, rgba(30, 41, 59, 0.95) 100%);
        border: 1px solid #3B82F6;
        border-left: 3px solid #60A5FA;
        color: #EFF6FF !important;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.45);
    }

    .user-box {
        display: flex;
        align-items: center;
        gap: 10px;
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 12px;
        margin-bottom: 14px;
    }
    .avatar {
        width: 36px;
        height: 36px;
        border-radius: 8px;
        background: #2563EB;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 0.85rem;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }

    /* Üst Başlık Çubuğu */
    .top-header {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px 22px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
    }
    .header-tag {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 600;
        color: #93C5FD;
        background: rgba(59, 130, 246, 0.12);
        border: 1px solid rgba(59, 130, 246, 0.28);
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .status-chip {
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.3);
        color: #34D399;
        padding: 6px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 7px;
        white-space: nowrap;
    }
    .live-dot {
        height: 7px;
        width: 7px;
        background-color: #10B981;
        border-radius: 50%;
        display: inline-block;
    }

    /* 5'li KPI Grid */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 12px;
        margin: 16px 0 14px 0;
    }
    .kpi-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px;
    }
    .kpi-label {
        color: #94A3B8;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 6px;
    }
    .kpi-num {
        color: #F8FAFC;
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 8px;
    }
    .kpi-pill {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 600;
    }
    .pill-blue { background: rgba(59, 130, 246, 0.14); color: #93C5FD; border: 1px solid rgba(59, 130, 246, 0.28); }
    .pill-green { background: rgba(16, 185, 129, 0.14); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.28); }
    .pill-red { background: rgba(239, 68, 68, 0.14); color: #F87171; border: 1px solid rgba(239, 68, 68, 0.28); }
    .pill-amber { background: rgba(245, 158, 11, 0.14); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.28); }

    .bar-track {
        width: 100%;
        height: 5px;
        background: #0F172A;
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
        border-radius: 10px;
        padding: 11px 15px;
        margin-bottom: 10px;
        font-size: 0.85rem;
    }
    .alert-critical { background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); border-left: 3px solid #EF4444; color: #FCA5A5; }
    .alert-warning { background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); border-left: 3px solid #F59E0B; color: #FDE68A; }
    .alert-info { background: rgba(59, 130, 246, 0.09); border: 1px solid rgba(59, 130, 246, 0.28); border-left: 3px solid #3B82F6; color: #DBEAFE; }
    .alert-success { background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); border-left: 3px solid #10B981; color: #A7F3D0; }

    /* Bölüm & Kart Yüzeyleri */
    .panel-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 18px 20px;
        margin-bottom: 16px;
    }
    .panel-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0 0 4px 0;
    }
    .panel-desc {
        font-size: 0.82rem;
        color: #94A3B8;
        margin: 0 0 12px 0;
    }

    .insight-row {
        background: #0F172A;
        border: 1px solid #263349;
        border-left: 3px solid #3B82F6;
        border-radius: 8px;
        padding: 11px 14px;
        margin-bottom: 8px;
        color: #E2E8F0;
        font-size: 0.86rem;
        line-height: 1.5;
    }

    .xai-box {
        background: #0F172A;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 10px 12px;
        margin-top: 8px;
        font-size: 0.82rem;
        color: #E2E8F0;
    }

    .anomaly-box {
        background: rgba(239, 68, 68, 0.08);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-left: 3px solid #EF4444;
        border-radius: 8px;
        padding: 12px 14px;
        margin-bottom: 8px;
        color: #FCA5A5;
    }

    .recurring-box {
        background: #0F172A;
        border: 1px solid #263349;
        border-left: 3px solid #3B82F6;
        border-radius: 8px;
        padding: 11px 14px;
        margin-bottom: 8px;
        color: #E2E8F0;
    }

    .sim-box {
        background: #0F172A;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 14px 16px;
        margin-top: 8px;
        color: #F8FAFC;
    }

    div[data-testid="stForm"] {
        background: #111827;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 14px;
    }
    div[data-testid="stExpander"] {
        background: #111827;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }

    .stButton > button, .stDownloadButton > button {
        background: #2563EB !important;
        color: #FFFFFF !important;
        border: 1px solid #3B82F6 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1rem !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #1D4ED8 !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

for key, default in {
    "token": None,
    "user_info": None,
    "active_page": "Genel Bakış",
    "last_xai_results": [],
    "expenses_cache": [],
    "incomes_cache": [],
    "ocr_result": None,
    "login_mode": "user",
    "_logout_requested": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# Widget oluşmadan önce güvenli çıkış sıfırlaması
if st.session_state.pop("_logout_requested", False):
    st.session_state.token = None
    st.session_state.user_info = None
    st.session_state.last_xai_results = []
    st.session_state.expenses_cache = []
    st.session_state.incomes_cache = []
    st.session_state.ocr_result = None
    st.session_state.login_mode = "user"
    st.session_state.active_page = "Genel Bakış"


def get_headers():
    return {"Authorization": f"Bearer {st.session_state.token}"}


def get_initials(name: str) -> str:
    parts = [p for p in (name or "U").strip().split() if p]
    return "".join(p[0].upper() for p in parts[:2]) or "U"


def mask_email(addr: str) -> str:
    if "@" not in addr:
        return addr
    local, domain = addr.split("@", 1)
    if len(local) <= 2:
        return f"{local[0]}*@{domain}"
    return f"{local[:2]}***@{domain}"


def sync_csv_to_api(target_csv: str = "data/transactions.csv") -> int:
    csv_path = Path(target_csv)
    if not csv_path.exists() or not st.session_state.token:
        return 0
    df = pd.read_csv(csv_path)
    if df.empty:
        return 0
    synced_file = Path("data/api_synced_rows.txt")
    synced_file.parent.mkdir(parents=True, exist_ok=True)
    synced = (
        set(synced_file.read_text(encoding="utf-8").splitlines())
        if synced_file.exists()
        else set()
    )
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
        try:
            res = requests.post(
                f"{API_URL}/expenses", json=payload, headers=get_headers(), timeout=15
            )
            if res.status_code in (200, 201):
                synced.add(key)
                pushed += 1
        except Exception:
            continue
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
            f"<tr><td style='padding:10px;border-bottom:1px solid #e2e8f0;'>{k}</td><td style='padding:10px;border-bottom:1px solid #e2e8f0;text-align:right;font-weight:bold;'>₺{v:,.2f}</td></tr>"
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
        <title>Kişisel Finans & Karar Destek Paneli - Yönetici Raporu</title>
        <style>
            body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #0f172a; max-width: 840px; margin: 40px auto; padding: 24px; }}
            .header {{ border-bottom: 3px solid #2563eb; padding-bottom: 16px; margin-bottom: 24px; display: flex; justify-content: space-between; }}
            .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }}
            .box {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; padding: 14px; }}
            .label {{ font-size: 11px; color: #475569; text-transform: uppercase; font-weight: bold; }}
            .val {{ font-size: 20px; font-weight: bold; margin-top: 4px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
            th {{ background: #0f172a; color: #f8fafc; padding: 10px; text-align: left; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div>
                <h2 style="margin:0;color:#0f172a;">Kişisel Finans & Karar Destek Paneli</h2>
                <p style="margin:4px 0 0 0;color:#2563eb;font-weight:600;font-size:13px;">Oturum Sahibi: {user_name}</p>
            </div>
            <div style="text-align:right;font-size:13px;color:#475569;">
                <b>Rapor Tarihi:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}
            </div>
        </div>
        <div class="grid">
            <div class="box"><div class="label">Bu Ay Harcama</div><div class="val">₺{summary['total_this_month']:,.2f}</div></div>
            <div class="box"><div class="label">Gelecek Ay Tahmini</div><div class="val">₺{forecast.get('predicted_amount', summary['projected_end_of_month']):,.2f}</div></div>
            <div class="box"><div class="label">Net Nakit Akışı</div><div class="val">₺{cashflow.get('net_cashflow', 0.0):,.2f}</div></div>
            <div class="box"><div class="label">Finansal Sağlık</div><div class="val">{summary['health_score']} / 100</div></div>
        </div>
        <h3>Yönetici Özeti & Bulgular</h3>
        <ul>{insight_items}</ul>
        <h3>Kategori Bazlı Harcama Dağılımı</h3>
        <table>
            <thead><tr><th>Kategori</th><th style="text-align:right;">Toplam Tutar</th></tr></thead>
            <tbody>{cat_rows}</tbody>
        </table>
    </body>
    </html>
    """


def login_and_load_profile(username: str, password: str) -> tuple[bool, str]:
    try:
        res = requests.post(
            f"{API_URL}/login",
            data={"username": username.strip(), "password": password},
            timeout=45,
        )
        if res.status_code != 200:
            detail = ""
            try:
                detail = res.json().get("detail", "")
            except Exception:
                detail = ""
            return False, detail or "Kullanıcı adı veya şifre hatalı."
        token = res.json()["access_token"]
        st.session_state.token = token
        profile_res = requests.get(
            f"{API_URL}/users/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=45,
        )
        if profile_res.status_code == 200:
            st.session_state.user_info = profile_res.json()
        return True, ""
    except requests.Timeout:
        return False, "Backend sunucusu uyanıyor (timeout). Birkaç saniye sonra tekrar dene."
    except Exception as exc:
        return False, f"Backend API sunucusuna bağlanılamadı: {exc}"


# ==========================================
# 1. SPLIT-SCREEN GİRİŞ EKRANI
# ==========================================
if not st.session_state.token:
    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
    _, col_left, _, col_right, _ = st.columns([0.15, 1.45, 0.12, 1.1, 0.15])

    with col_left:
        st.markdown(
            """
        <div class="panel-card" style="padding:32px;">
            <div class="header-tag">Karar Destek Sistemi</div>
            <h1 style="font-size:2rem; font-weight:800; color:#F8FAFC; margin:0 0 12px 0; line-height:1.2;">
                Akıllı Kişisel Finans & Karar Destek Paneli
            </h1>
            <p style="color:#CBD5E1; font-size:0.94rem; line-height:1.6; margin-bottom:20px;">
                Harcama ve gelir verilerini sınıflandıran, nakit akışı ve bütçe eşik uyarıları üreten,
                güven aralıklı tahmin sunan ve What-If simülasyonu yapan karar destek uygulaması.
            </p>
            <div class="insight-row"><b>NLP, OCR & Ekstre:</b> Serbest metin, fiş görseli ve CSV/XLSX ayrıştırma.</div>
            <div class="insight-row"><b>Nakit Akışı & Bütçe:</b> Tasarruf oranı, net akış ve %80 / %100 uyarıları.</div>
            <div class="insight-row"><b>Tahmin & Simülasyon:</b> Gelecek ay projeksiyonu, anomali ve hedef süresi.</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown(
            """
        <div class="panel-card" style="padding:26px;">
            <div class="header-tag">Sistem Erişimi</div>
            <h3 style="margin:0 0 4px 0; color:#F8FAFC; font-weight:700;">Panele Giriş Yap</h3>
            <p style="margin:0 0 14px 0; color:#94A3B8; font-size:0.84rem;">Kullanıcı, kayıt veya yetkili girişi ile devam edin.</p>
        """,
            unsafe_allow_html=True,
        )

        tab_login, tab_register, tab_admin = st.tabs(
            ["Giriş Yap", "Kayıt Ol", "Yetkili Girişi"]
        )

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Kullanıcı Adı", placeholder="Örn: efe")
                password = st.text_input("Şifre", type="password", placeholder="••••••••")
                submit_login = st.form_submit_button("Sisteme Giriş Yap", width="stretch")

                if submit_login:
                    ok, err = login_and_load_profile(username, password)
                    if ok:
                        st.session_state.login_mode = "user"
                        st.session_state.active_page = "Genel Bakış"
                        st.rerun()
                    else:
                        st.error(err)

            if st.button("Demo Hesabıyla Hızlı Giriş (efe)", width="stretch"):
                ok, err = login_and_load_profile("efe", "123")
                if ok:
                    st.session_state.login_mode = "user"
                    st.session_state.active_page = "Genel Bakış"
                    st.rerun()
                else:
                    st.warning(err)

        with tab_register:
            with st.form("register_form"):
                new_fullname = st.text_input("Ad Soyad", placeholder="Adınız Soyadınız")
                new_username = st.text_input("Kullanıcı Adı", placeholder="Kullanıcı adı")
                new_password = st.text_input("Şifre", type="password", placeholder="Şifre")
                submit_reg = st.form_submit_button("Hesabı Oluştur", width="stretch")

                if submit_reg:
                    u = new_username.strip()
                    f = new_fullname.strip()
                    if not u or not f or len(new_password) < 4:
                        st.warning("Ad Soyad, Kullanıcı Adı ve en az 4 karakterli şifre girin.")
                    else:
                        try:
                            res = requests.post(
                                f"{API_URL}/register",
                                json={
                                    "username": u,
                                    "password": new_password,
                                    "full_name": f,
                                },
                                timeout=45,
                            )
                            if res.status_code in (200, 201):
                                st.success(
                                    "Hesap oluşturuldu. Giriş Yap sekmesinden devam edebilirsin."
                                )
                            else:
                                try:
                                    err_msg = res.json().get("detail", res.text)
                                except Exception:
                                    err_msg = res.text
                                st.error(f"Kayıt başarısız ({res.status_code}): {err_msg}")
                        except requests.Timeout:
                            st.error(
                                "Sunucu uyanıyor (timeout). Birkaç saniye sonra tekrar dene."
                            )
                        except Exception as exc:
                            st.error(f"Bağlantı hatası: {exc}")

        with tab_admin:
            with st.form("admin_login_form"):
                adm_username = st.text_input(
                    "Yönetici Kullanıcı Adı",
                    placeholder="Örn: efe",
                    key="adm_login_user",
                )
                adm_password = st.text_input(
                    "Yönetici Şifresi",
                    type="password",
                    placeholder="••••••••",
                    key="adm_login_pass",
                )
                submit_admin = st.form_submit_button(
                    "Yönetici Paneline Giriş Yap", width="stretch"
                )

                if submit_admin:
                    ok, err = login_and_load_profile(adm_username, adm_password)
                    if not ok:
                        st.error(err)
                    elif (st.session_state.user_info or {}).get("role") != "admin":
                        st.session_state.token = None
                        st.session_state.user_info = None
                        st.error("Bu hesap yönetici (admin) yetkisine sahip değil.")
                    else:
                        st.session_state.login_mode = "admin"
                        st.session_state.active_page = "Yönetici Paneli"
                        st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()


# ==========================================
# 2. OTURUM AÇIK — VERİLERİ ÇEK
# ==========================================
user = st.session_state.user_info or {}
active_name = user.get("full_name") or user.get("username") or "Kullanıcı"
is_admin = user.get("role") == "admin"
admin_console_only = is_admin and st.session_state.login_mode == "admin"

pages = ["Yönetici Paneli"] if admin_console_only else list(NAV_PAGES)
if not admin_console_only and is_admin:
    pages.append("Yönetici Paneli")
if st.session_state.active_page not in pages:
    st.session_state.active_page = pages[0]

now_dt = datetime.now()
tr_period = f"{MONTHS_TR[now_dt.month]} {now_dt.year}"

summary = None
expenses_list = []
cashflow_data = {
    "total_income": 0.0,
    "recurring_income": 0.0,
    "total_expense": 0.0,
    "net_cashflow": 0.0,
    "savings_rate": 0.0,
    "income_count": 0,
    "expense_count": 0,
}
incomes_list = []

if not admin_console_only:
    try:
        summary_res = requests.get(
            f"{API_URL}/analytics/summary", headers=get_headers(), timeout=45
        )
        expenses_res = requests.get(
            f"{API_URL}/expenses", headers=get_headers(), timeout=45
        )
    except Exception:
        st.error("Analitik verileri alınamadı. Backend sunucusunu kontrol et.")
        st.stop()

    if summary_res.status_code != 200 or expenses_res.status_code != 200:
        st.error("Oturum verileri alınamadı. Tekrar giriş yapmayı dene.")
        if st.button("Giriş Ekranına Dön"):
            st.session_state._logout_requested = True
            st.rerun()
        st.stop()

    summary = summary_res.json()
    expenses_list = expenses_res.json()
    st.session_state["expenses_cache"] = expenses_list

    try:
        cf_res = requests.get(
            f"{API_URL}/cashflow/summary", headers=get_headers(), timeout=20
        )
        if cf_res.status_code == 200:
            cashflow_data = cf_res.json()
        inc_res = requests.get(f"{API_URL}/incomes", headers=get_headers(), timeout=20)
        if inc_res.status_code == 200:
            st.session_state.incomes_cache = inc_res.json()
    except Exception:
        pass
    incomes_list = st.session_state.incomes_cache


# ==========================================
# 3. SOL MENÜ NAVİGASYONU & HIZLI GİRİŞ
# ==========================================
with st.sidebar:
    role_badge = (
        "Yetkili Konsolu (Admin)"
        if admin_console_only
        else ("Yönetici (Admin)" if is_admin else "Kişisel Finans & Karar Destek")
    )
    st.markdown(
        f"""
        <div class="user-box">
            <div class="avatar">{get_initials(active_name)}</div>
            <div>
                <div style="font-size:0.98rem; font-weight:700; color:#F8FAFC; line-height:1.25;">{active_name}</div>
                <div style="font-size:0.75rem; color:#94A3B8;">{role_badge}</div>
            </div>
        </div>
        <div class="nav-heading">Modüller</div>
        """,
        unsafe_allow_html=True,
    )

    selected_page = st.radio(
        "Sayfalar",
        pages,
        key="active_page",
        label_visibility="collapsed",
    )

    if not admin_console_only:
        st.divider()
        st.markdown("#### Hızlı Harcama Girişi (NLP)")
        with st.form("smart_expense_form", clear_on_submit=True):
            raw_input = st.text_area(
                "Harcama Metni",
                placeholder="Tek veya toplu harcama girin (tutar ve açıklama yazın).",
                height=78,
            )
            if st.form_submit_button("Analiz Et & Kaydet", width="stretch") and raw_input:
                res = requests.post(
                    f"{API_URL}/expenses/smart",
                    json={"raw_text": raw_input},
                    headers=get_headers(),
                    timeout=20,
                )
                if res.status_code == 200:
                    st.session_state.last_xai_results = res.json().get("items", [])
                    st.rerun()
                else:
                    st.error(res.json().get("detail", "Hata oluştu."))

        if st.session_state.last_xai_results:
            st.caption("SON XAI SINIFLANDIRMA")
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
    if st.button("Çıkış Yap", width="stretch"):
        st.session_state._logout_requested = True
        st.rerun()


# ==========================================
# 4. ÜST BAŞLIK
# ==========================================
if admin_console_only:
    st.markdown(
        f"""
        <div class="top-header">
            <div>
                <div class="header-tag">{tr_period} • Yetkili Girişi • Yönetici Paneli</div>
                <h2 style="margin:0; font-size:1.38rem; font-weight:700; color:#F8FAFC;">
                    FinAI Yönetici & Kullanıcı Yönetim Paneli
                </h2>
                <div style="color:#94A3B8; font-size:0.84rem; margin-top:4px;">
                    Yetkili: <b style="color:#F8FAFC;">{active_name}</b> • JWT RBAC Aktif
                </div>
            </div>
            <div class="status-chip"><span class="live-dot"></span>Admin Oturumu Aktif</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    forecast_obj = {}
    next_pred = 0.0
    next_trend = "Dengeli"
else:
    col_h1, col_h2 = st.columns([4.3, 1.15])
    with col_h1:
        st.markdown(
            f"""
            <div class="top-header">
                <div>
                    <div class="header-tag">{tr_period} • Gün {summary['days_passed']}/{summary['days_in_month']} • {selected_page}</div>
                    <h2 style="margin:0; font-size:1.38rem; font-weight:700; color:#F8FAFC;">
                        Akıllı Kişisel Finans & Karar Destek Paneli
                    </h2>
                    <div style="color:#94A3B8; font-size:0.84rem; margin-top:4px;">
                        Kullanıcı: <b style="color:#F8FAFC;">{active_name}</b> • TF-IDF + Multinomial Naive Bayes
                    </div>
                </div>
                <div class="status-chip"><span class="live-dot"></span>API & Analitik Aktif</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_h2:
        st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
        html_report = build_executive_html_report(active_name, summary, cashflow_data)
        st.download_button(
            label="Yönetici Raporu İndir",
            data=html_report.encode("utf-8"),
            file_name=f"FinAI_Rapor_{datetime.now().strftime('%Y%m%d')}.html",
            mime="text/html",
            width="stretch",
        )

    forecast_obj = summary.get("next_month_forecast", {})
    next_pred = float(
        forecast_obj.get("predicted_amount", summary["projected_end_of_month"])
    )
    next_trend = forecast_obj.get("trend", "Dengeli")


# ==========================================
# 5. SAYFA İÇERİKLERİ
# ==========================================
if selected_page == "Genel Bakış" and summary is not None:
    change = summary["month_change_pct"]
    chg_pill = "pill-red" if change > 0 else "pill-green"
    sign = "+" if change > 0 else ""

    net_cf = float(cashflow_data.get("net_cashflow", 0.0))
    cf_pill = "pill-green" if net_cf >= 0 else "pill-red"
    sav_rate = float(cashflow_data.get("savings_rate", 0.0))

    rem = summary["remaining_budget"]
    usage_pct = float(summary.get("budget_usage_pct", 0.0))
    usage_clamped = max(0.0, min(100.0, usage_pct))
    rem_pill = "pill-green" if rem >= 0 else "pill-red"
    rem_accent = (
        "#10B981" if usage_pct < 80 else ("#F59E0B" if usage_pct < 100 else "#EF4444")
    )

    h_score = int(summary["health_score"])
    h_pill = (
        "pill-green" if h_score >= 80 else ("pill-amber" if h_score >= 60 else "pill-red")
    )

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Bu Ay Harcama</div>
                <div class="kpi-num">₺{summary['total_this_month']:,.0f}</div>
                <span class="kpi-pill {chg_pill}">{sign}%{change} geçen aya göre</span>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Gelecek Ay Tahmini</div>
                <div class="kpi-num">₺{next_pred:,.0f}</div>
                <span class="kpi-pill pill-blue">{next_trend}</span>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Net Nakit Akışı</div>
                <div class="kpi-num">₺{net_cf:,.0f}</div>
                <span class="kpi-pill {cf_pill}">Tasarruf: %{sav_rate}</span>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Kalan Bütçe</div>
                <div class="kpi-num">₺{rem:,.0f}</div>
                <span class="kpi-pill {rem_pill}">Kullanım: %{usage_pct}</span>
                <div class="bar-track"><div class="bar-fill" style="width:{usage_clamped}%; background:{rem_accent};"></div></div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Finansal Sağlık</div>
                <div class="kpi-num">{h_score}<span style="font-size:0.95rem; color:#94A3B8; font-weight:600;">/100</span></div>
                <span class="kpi-pill {h_pill}">{summary['health_label']}</span>
                <div class="bar-track"><div class="bar-fill" style="width:{h_score}%; background:#3B82F6;"></div></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for alert in summary.get("budget_alerts", []):
        lvl = alert.get("level", "info")
        box_cls = {
            "critical": "alert-critical",
            "warning": "alert-warning",
            "success": "alert-success",
        }.get(lvl, "alert-info")
        st.markdown(
            f'<div class="alert-box {box_cls}"><b>{alert.get("title", "Bildirim")}:</b> {alert.get("message", "")}</div>',
            unsafe_allow_html=True,
        )

    col_left_1, col_right_1 = st.columns([1.35, 1])

    with col_left_1:
        st.markdown(
            '<div class="panel-card"><div class="panel-title">Yönetici Özeti & Otomatik Bulgular</div><div class="panel-desc">Harcama hızı, ihtiyaç/istek oranı ve gelecek ay projeksiyonuna göre özet</div>',
            unsafe_allow_html=True,
        )
        for insight in summary["insights"]:
            st.markdown(f'<div class="insight-row">{insight}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right_1:
        st.markdown(
            '<div class="panel-card"><div class="panel-title">Gelir, İhtiyaç, İstek & Tahmin</div><div class="panel-desc">Temel kalemlerin tutar karşılaştırması</div>',
            unsafe_allow_html=True,
        )
        fig_balance = go.Figure(
            data=[
                go.Bar(
                    x=["Gelir", "İhtiyaç", "İstek", "Gelecek Ay"],
                    y=[
                        float(cashflow_data.get("total_income", 0.0)),
                        float(summary.get("needs_total", 0.0)),
                        float(summary.get("wants_total", 0.0)),
                        next_pred,
                    ],
                    marker_color=["#10B981", "#2563EB", "#0EA5E9", "#6366F1"],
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
            font=dict(color="#E2E8F0", family="Inter"),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor="#334155", zeroline=False),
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
                '<div class="panel-card"><div class="panel-title">Kategori Bazlı Dağılım</div></div>',
                unsafe_allow_html=True,
            )
            cat_data = summary.get("category_breakdown", {})
            if cat_data:
                fig_pie = px.pie(
                    names=list(cat_data.keys()),
                    values=list(cat_data.values()),
                    hole=0.62,
                    color_discrete_sequence=CHART_COLORS,
                )
                fig_pie.update_traces(textinfo="percent+label", textfont_size=11)
                fig_pie.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E2E8F0"),
                    margin=dict(t=16, b=16, l=10, r=10),
                    height=300,
                    showlegend=False,
                )
                st.plotly_chart(fig_pie, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown(
                '<div class="panel-card"><div class="panel-title">Bütçe Kullanım Göstergesi</div></div>',
                unsafe_allow_html=True,
            )
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=summary["total_this_month"],
                    number={"prefix": "₺", "font": {"size": 30, "color": "#F8FAFC"}},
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
                            "tickcolor": "#94A3B8",
                        },
                        "bar": {
                            "color": "#2563EB"
                            if summary["total_this_month"] <= summary["monthly_budget"]
                            else "#EF4444"
                        },
                        "bgcolor": "#0F172A",
                        "borderwidth": 0,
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
                font=dict(color="#E2E8F0"),
                margin=dict(t=24, b=10, l=20, r=20),
                height=300,
            )
            st.plotly_chart(fig_gauge, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        c3, c4 = st.columns(2)
        with c3:
            st.markdown(
                '<div class="panel-card"><div class="panel-title">Geçen Ay vs. Bu Ay</div></div>',
                unsafe_allow_html=True,
            )
            curr_cats = summary.get("category_breakdown", {})
            prev_cats = summary.get("prev_category_breakdown", {})
            all_cats = sorted(set(curr_cats) | set(prev_cats))
            if all_cats:
                fig_bar = go.Figure(
                    data=[
                        go.Bar(
                            name="Geçen Ay",
                            x=all_cats,
                            y=[prev_cats.get(c, 0) for c in all_cats],
                            marker_color="#475569",
                        ),
                        go.Bar(
                            name="Bu Ay",
                            x=all_cats,
                            y=[curr_cats.get(c, 0) for c in all_cats],
                            marker_color="#2563EB",
                        ),
                    ]
                )
                fig_bar.update_layout(
                    barmode="group",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E2E8F0"),
                    height=275,
                    margin=dict(t=16, b=16, l=10, r=10),
                )
                st.plotly_chart(fig_bar, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

        with c4:
            st.markdown(
                '<div class="panel-card"><div class="panel-title">Haftalık Harcama Dağılımı</div></div>',
                unsafe_allow_html=True,
            )
            w_data = summary.get("weekday_breakdown", {})
            if w_data:
                days_list = list(w_data.keys())
                vals_list = list(w_data.values())
                colors = [
                    "#3B82F6" if d == summary.get("peak_day") else "#475569"
                    for d in days_list
                ]
                fig_week = go.Figure(
                    data=[go.Bar(x=days_list, y=vals_list, marker_color=colors)]
                )
                fig_week.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#E2E8F0"),
                    height=275,
                    margin=dict(t=16, b=16, l=10, r=10),
                )
                st.plotly_chart(fig_week, width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)

elif selected_page == "İşlemler & Gelir":
    st.markdown(
        '<div class="panel-card"><div class="panel-title">Gelir Kaydı Ekle & Nakit Akışı</div><div class="panel-desc">Gelir girişi ve net nakit akışı takibi</div></div>',
        unsafe_allow_html=True,
    )
    with st.form("quick_income_form", clear_on_submit=True):
        ic1, ic2, ic3, ic4 = st.columns([2, 1.2, 1.4, 1])
        inc_source = ic1.text_input("Gelir Kaynağı", placeholder="Maaş / Burs")
        inc_amount = ic2.number_input("Tutar (₺)", min_value=1.0, step=100.0, value=15000.0)
        inc_cat = ic3.selectbox(
            "Kategori",
            ["Maaş / Burs", "Freelance", "Ek Gelir", "Yatırım", "Genel Gelir"],
        )
        inc_rec = ic4.checkbox("Düzenli Aylık", value=True)
        if st.form_submit_button("Geliri Kaydet", width="stretch") and inc_source.strip():
            inc_res = requests.post(
                f"{API_URL}/incomes",
                json={
                    "source": inc_source.strip(),
                    "amount": float(inc_amount),
                    "category": inc_cat,
                    "is_recurring": bool(inc_rec),
                },
                headers=get_headers(),
                timeout=15,
            )
            if inc_res.status_code in (200, 201):
                st.success("Gelir kaydedildi.")
                st.rerun()

    c_cf1, c_cf2, c_cf3 = st.columns(3)
    c_cf1.metric("Toplam Gelir", f"₺{float(cashflow_data.get('total_income', 0.0)):,.2f}")
    c_cf2.metric("Düzenli Gelir", f"₺{float(cashflow_data.get('recurring_income', 0.0)):,.2f}")
    c_cf3.metric("Net Nakit Akışı", f"₺{float(cashflow_data.get('net_cashflow', 0.0)):,.2f}")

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
        inc_view.columns = ["ID", "Tarih", "Gelir Kaynağı", "Kategori", "Tutar (₺)", "Tür"]
        st.dataframe(inc_view, width="stretch", hide_index=True)

        col_idel1, col_idel2 = st.columns([1, 3])
        del_inc_id = col_idel1.number_input(
            "Silinecek Gelir ID", min_value=1, step=1, key="del_inc_id_input"
        )
        with col_idel2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Gelir Kaydını Sil", key="del_inc_btn"):
                d_res = requests.delete(
                    f"{API_URL}/incomes/{int(del_inc_id)}",
                    headers=get_headers(),
                    timeout=15,
                )
                if d_res.status_code == 200:
                    st.success(f"#{int(del_inc_id)} numaralı gelir silindi.")
                    st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="panel-card"><div class="panel-title">Harcama Defteri</div><div class="panel-desc">Filtreleme, CSV indirme ve kayıt silme</div></div>',
        unsafe_allow_html=True,
    )
    if expenses_list:
        df_manage = pd.DataFrame(expenses_list)
        df_manage["created_at"] = pd.to_datetime(df_manage["created_at"])
        col_f1, col_f2, col_f3 = st.columns([1.5, 1.5, 1.2])
        selected_cat = col_f1.selectbox(
            "Kategori", ["Tümü"] + sorted(df_manage["category"].unique().tolist())
        )
        search_query = col_f2.text_input("Açıklama Ara", placeholder="Açıklamada ara...")
        with col_f3:
            st.markdown("<br>", unsafe_allow_html=True)
            csv_data = (
                df_manage[["id", "created_at", "description", "category", "amount"]]
                .to_csv(index=False)
                .encode("utf-8-sig")
            )
            st.download_button(
                "CSV İndir",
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
                filtered["description"].str.contains(search_query, case=False, na=False)
            ]

        display_df = filtered[
            ["id", "created_at", "description", "category", "amount", "is_ai_categorized"]
        ].copy()
        display_df["created_at"] = display_df["created_at"].dt.strftime("%d.%m.%Y %H:%M")
        display_df["is_ai_categorized"] = display_df["is_ai_categorized"].apply(
            lambda x: "AI NLP" if x else "Manuel"
        )
        display_df.columns = ["ID", "Tarih", "Açıklama", "Kategori", "Tutar (₺)", "Kaynak"]
        st.dataframe(display_df, width="stretch", hide_index=True)

        col_del1, col_del2 = st.columns([1, 3])
        del_id = col_del1.number_input("Silinecek İşlem ID", min_value=1, step=1)
        with col_del2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("İşlemi Sil"):
                del_res = requests.delete(
                    f"{API_URL}/expenses/{int(del_id)}",
                    headers=get_headers(),
                    timeout=15,
                )
                if del_res.status_code == 200:
                    st.success(f"#{int(del_id)} numaralı işlem silindi.")
                    st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="panel-card"><div class="panel-title">Fiş OCR & Banka Ekstresi İçe Aktarma</div><div class="panel-desc">Görsel veya CSV/XLSX dosyasından otomatik kayıt oluşturma</div></div>',
        unsafe_allow_html=True,
    )
    oc1, oc2 = st.columns(2)
    with oc1:
        uploaded_receipt = st.file_uploader(
            "Fiş görseli seçin",
            type=["jpg", "jpeg", "png"],
            key="receipt_ocr_uploader",
        )
        if uploaded_receipt is not None and st.button("Fişi Tara", width="stretch"):
            files = {
                "file": (
                    uploaded_receipt.name,
                    uploaded_receipt.getvalue(),
                    uploaded_receipt.type,
                )
            }
            ocr_res = requests.post(
                f"{API_URL}/ocr/scan", files=files, headers=get_headers(), timeout=25
            )
            if ocr_res.status_code == 200:
                st.session_state.ocr_result = ocr_res.json()
        if st.session_state.ocr_result:
            o_res = st.session_state.ocr_result
            st.markdown(
                f'<div class="xai-box"><b>{o_res.get("description", "Fiş")}</b> — ₺{float(o_res.get("amount", 0.0)):,.2f} ({o_res.get("category", "Diğer")})</div>',
                unsafe_allow_html=True,
            )
            if st.button("Fişi Harcamalara Ekle", width="stretch"):
                save_ocr = requests.post(
                    f"{API_URL}/expenses",
                    json={
                        "description": o_res.get("description", "Fiş Harcaması"),
                        "amount": float(o_res.get("amount", 0.0)),
                        "category": o_res.get("category", "Diğer"),
                    },
                    headers=get_headers(),
                    timeout=15,
                )
                if save_ocr.status_code in (200, 201):
                    st.session_state.ocr_result = None
                    st.rerun()
    with oc2:
        stmt_file = st.file_uploader(
            "Ekstre dosyası seç", type=["csv", "xlsx", "xls"], key="stmt_uploader"
        )
        if stmt_file is not None and st.button("Ekstreyi Analiz Et", width="stretch"):
            files = {
                "file": (
                    stmt_file.name,
                    stmt_file.getvalue(),
                    stmt_file.type or "text/csv",
                )
            }
            res = requests.post(
                f"{API_URL}/statements/parse",
                files=files,
                headers=get_headers(),
                timeout=25,
            )
            if res.status_code == 200:
                st.session_state["parsed_statement"] = res.json().get("rows", [])
                st.dataframe(st.session_state["parsed_statement"], width="stretch")
        if st.session_state.get("parsed_statement") and st.button(
            "Satırları Harcamalara Kaydet", width="stretch"
        ):
            for row in st.session_state["parsed_statement"]:
                requests.post(
                    f"{API_URL}/expenses",
                    json={
                        "description": row["description"],
                        "amount": row["amount"],
                        "category": row["category"],
                    },
                    headers=get_headers(),
                    timeout=15,
                )
            del st.session_state["parsed_statement"]
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

elif selected_page == "Tahmin & Simülasyon" and summary is not None:
    col_s1, col_s2 = st.columns([1.15, 1])
    with col_s1:
        st.markdown(
            '<div class="panel-card"><div class="panel-title">\'What-If\' Tasarruf Simülatörü</div><div class="panel-desc">Kategori kesintisinin ay sonu ve yıllık etkisi</div></div>',
            unsafe_allow_html=True,
        )
        cat_breakdown = summary.get("category_breakdown", {})
        if cat_breakdown:
            target_cat = st.selectbox("Kategori Seçin", list(cat_breakdown.keys()))
            cut_pct = st.slider("Kesinti Oranı (%)", 5, 70, 25, 5)
            saved_so_far = round(cat_breakdown[target_cat] * (cut_pct / 100), 2)
            projected_saving = round(
                (saved_so_far / max(1, summary["days_passed"]))
                * summary["days_in_month"],
                2,
            )
            new_projected_total = round(
                summary["projected_end_of_month"] - projected_saving, 2
            )
            st.markdown(
                f'<div class="sim-box"><b>Aylık Ek Tasarruf:</b> +₺{projected_saving:,.2f}<br><b>Yeni Ay Sonu Tahmini:</b> ₺{new_projected_total:,.2f}<br><b>Yıllık Etki:</b> +₺{projected_saving*12:,.2f}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.info("Simülasyon için harcama kaydı ekleyin.")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            '<div class="panel-card"><div class="panel-title">Sabit Gider & Abonelikler</div><div class="panel-desc">Tekrarlayan fatura ve abonelik kalemleri</div></div>',
            unsafe_allow_html=True,
        )
        for r in summary.get("recurring_items", []):
            st.markdown(
                f'<div class="recurring-box"><b>{r["description"]}</b> ({r["category"]}) — ₺{r["amount"]:,.2f}</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_s2:
        st.markdown(
            '<div class="panel-card"><div class="panel-title">Gelecek Ay Harcama Tahmini</div><div class="panel-desc">Güven aralıklı aylık projeksiyon</div></div>',
            unsafe_allow_html=True,
        )
        if forecast_obj.get("predicted_amount", 0.0) > 0:
            st.markdown(
                f'<div class="sim-box"><div style="font-size:1.3rem;font-weight:700;">₺{float(forecast_obj.get("predicted_amount", 0.0)):,.2f}</div>Aralık: <b>₺{float(forecast_obj.get("lower_bound", 0.0)):,.2f} – ₺{float(forecast_obj.get("upper_bound", 0.0)):,.2f}</b> • {next_trend}</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            '<div class="panel-card"><div class="panel-title">Anomali & Sapma Tespiti</div><div class="panel-desc">Ortalamanın üzerinde kalan işlemler</div></div>',
            unsafe_allow_html=True,
        )
        anomalies = summary.get("anomalies", [])
        if anomalies:
            for item in anomalies:
                st.markdown(
                    f'<div class="anomaly-box"><b>{item["description"]}</b> ({item["category"]}) — ₺{item["amount"]:,.2f} • {item["ratio"]} kat</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.success("Olağandışı harcama sapması tespit edilmedi.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="panel-card"><div class="panel-title">Hedef & Birikim Süresi Hesaplayıcı</div><div class="panel-desc">Birikim hedefine ulaşma süresini hesaplayın</div></div>',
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
        if st.form_submit_button("Süreyi Hesapla", width="stretch") and g_title:
            g_data = local_goal_simulation(
                g_target,
                g_current,
                float(cashflow_data.get("total_income") or 20000.0),
                float(summary.get("projected_end_of_month", 0.0)),
                g_extra,
            )
            st.progress(min(1.0, float(g_data["progress_percent"]) / 100.0))
            st.info(g_data["status_message"])
    st.markdown("</div>", unsafe_allow_html=True)

elif selected_page == "Asistan & Rapor":
    st.markdown(
        '<div class="panel-card"><div class="panel-title">Finans Asistanı</div><div class="panel-desc">Harcama dağılımı ve tasarruf önerileri hakkında soru sorun</div></div>',
        unsafe_allow_html=True,
    )
    user_q = st.text_input(
        "Soru", placeholder="Harcamalarınız veya tasarruf önerileri hakkında soru yazın"
    )
    if st.button("Asistana Sor") and user_q:
        ask_res = requests.post(
            f"{API_URL}/assistant/ask",
            json={"question": user_q, "expenses": expenses_list},
            headers=get_headers(),
            timeout=20,
        )
        if ask_res.status_code == 200:
            st.info(ask_res.json().get("answer", ""))
        else:
            st.error("Asistan yanıt veremedi.")
    st.markdown("</div>", unsafe_allow_html=True)

elif selected_page == "Hesap & Güvenlik":
    st.markdown(
        '<div class="panel-card"><div class="panel-title">1. Şifre Değiştir</div><div class="panel-desc">Hesap güvenliğiniz için şifrenizi güncelleyin</div></div>',
        unsafe_allow_html=True,
    )
    with st.form("change_password_form", clear_on_submit=True):
        p1, p2, p3 = st.columns(3)
        old_pw = p1.text_input("Mevcut Şifre", type="password")
        new_pw = p2.text_input("Yeni Şifre", type="password")
        new_pw2 = p3.text_input("Yeni Şifre (Tekrar)", type="password")
        if st.form_submit_button("Şifreyi Güncelle", width="stretch"):
            if not old_pw or not new_pw:
                st.error("Tüm alanları doldurun.")
            elif new_pw != new_pw2:
                st.error("Yeni şifreler eşleşmiyor.")
            else:
                pw_res = requests.put(
                    f"{API_URL}/users/password",
                    json={"current_password": old_pw, "new_password": new_pw},
                    headers=get_headers(),
                    timeout=15,
                )
                if pw_res.status_code == 200:
                    st.success("Şifre güncellendi.")
                else:
                    st.error(pw_res.json().get("detail", "Şifre güncellenemedi."))
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="panel-card"><div class="panel-title">2. Bütçe & Demo Ayarları</div><div class="panel-desc">Aylık hedef limiti yönetin veya sunum için örnek veri ekleyin</div></div>',
        unsafe_allow_html=True,
    )
    b1, b2 = st.columns([2, 1])
    with b1:
        current_budget = float(user.get("monthly_budget", 15000.0))
        new_budget = st.number_input(
            "Aylık Bütçe Limiti (₺)", min_value=500.0, value=current_budget, step=500.0
        )
        if st.button("Bütçeyi Güncelle", width="stretch"):
            res = requests.put(
                f"{API_URL}/users/budget",
                json={"monthly_budget": new_budget},
                headers=get_headers(),
                timeout=15,
            )
            if res.status_code == 200:
                st.session_state.user_info["monthly_budget"] = new_budget
                st.success("Bütçe güncellendi.")
                st.rerun()
    with b2:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        if st.button("Demo Verisi Ekle (+45 Kayıt)", width="stretch"):
            res = requests.post(
                f"{API_URL}/demo/seed", headers=get_headers(), timeout=20
            )
            if res.status_code == 200:
                st.success("Demo verileri eklendi.")
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="panel-card"><div class="panel-title">3. E-posta Otomatik Ekstre (IMAP)</div><div class="panel-desc">Gmail üzerinden banka ekstrelerini çekip API ile eşitleyin</div></div>',
        unsafe_allow_html=True,
    )
    if sync_bank_emails is None:
        st.warning("`email_ingest.py` bulunamadı.")
    else:
        m1, m2 = st.columns(2)
        mail_user = m1.text_input(
            "Gmail Adresi",
            value=os.getenv("MAIL_USER", ""),
            placeholder="ornek@gmail.com",
            key="sb_mail_user",
        )
        mail_pass = m2.text_input(
            "Uygulama Şifresi",
            value=os.getenv("MAIL_PASS", ""),
            type="password",
            key="sb_mail_pass",
        )
        if mail_user.strip():
            st.caption(f"Bağlantı: {mask_email(mail_user.strip())}")
        m3, m4, m5 = st.columns([1, 1, 2])
        mail_days = m3.number_input(
            "Gün", min_value=1, max_value=365, value=30, key="sb_mail_days"
        )
        mail_max = m4.number_input(
            "Maks.", min_value=1, max_value=100, value=25, key="sb_mail_max"
        )
        mail_subj = m5.text_input("Konu Filtresi", value="Ekstre", key="sb_mail_subj")
        push_api = st.checkbox(
            "Yeni kayıtları Backend API'ye gönder", value=True, key="sb_mail_api"
        )
        if st.button("E-postadan Ekstre Çek", width="stretch", key="sb_mail_btn"):
            clean_user = mail_user.strip()
            clean_pass = mail_pass.replace(" ", "").strip()
            if not clean_user or not clean_pass:
                st.error("Gmail adresi ve 16 haneli uygulama şifresi gerekli.")
            else:
                os.environ["MAIL_USER"] = clean_user
                os.environ["MAIL_PASS"] = clean_pass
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
    st.markdown("</div>", unsafe_allow_html=True)

elif selected_page == "Yönetici Paneli" and is_admin:
    ov_res = requests.get(f"{API_URL}/admin/overview", headers=get_headers(), timeout=20)
    us_res = requests.get(f"{API_URL}/admin/users", headers=get_headers(), timeout=20)

    if ov_res.status_code == 200 and us_res.status_code == 200:
        ov = ov_res.json()
        users_list = us_res.json()
        users_df = pd.DataFrame(users_list)

        st.markdown(
            f"""
            <div class="kpi-grid" style="grid-template-columns: repeat(4, 1fr);">
                <div class="kpi-card">
                    <div class="kpi-label">Toplam Kullanıcı</div>
                    <div class="kpi-num">{ov['total_users']}</div>
                    <span class="kpi-pill pill-blue">Admin: {ov['admin_count']}</span>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Aktif Hesap</div>
                    <div class="kpi-num">{ov['active_users']}</div>
                    <span class="kpi-pill pill-green">Erişim Açık</span>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Sistem Harcama</div>
                    <div class="kpi-num">₺{ov['total_expenses_amount']:,.0f}</div>
                    <span class="kpi-pill pill-amber">{ov['expense_count']} kayıt</span>
                </div>
                <div class="kpi-card">
                    <div class="kpi-label">Sistem Gelir</div>
                    <div class="kpi-num">₺{ov['total_incomes_amount']:,.0f}</div>
                    <span class="kpi-pill pill-green">{ov['income_count']} kayıt</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="panel-card"><div class="panel-title">1. Kullanıcı Dizini</div><div class="panel-desc">Kayıtlı kullanıcıların rol, bütçe ve işlem özetleri</div></div>',
            unsafe_allow_html=True,
        )
        search = st.text_input("Kullanıcı ara", placeholder="Kullanıcı adı veya ad soyad")
        view_df = users_df.copy()
        if search.strip() and not view_df.empty:
            mask = view_df["username"].str.contains(
                search, case=False, na=False
            ) | view_df["full_name"].fillna("").str.contains(
                search, case=False, na=False
            )
            view_df = view_df[mask]
        st.dataframe(view_df, width="stretch", hide_index=True)

        csv_users = view_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Kullanıcı Listesini CSV İndir",
            data=csv_users,
            file_name=f"FinAI_Kullanicilar_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            '<div class="panel-card"><div class="panel-title">2. Kullanıcı Yetki, Bütçe & Durum Yönetimi</div><div class="panel-desc">Seçili hesabın rolünü, aylık bütçe limitini veya aktiflik durumunu güncelleyin</div></div>',
            unsafe_allow_html=True,
        )
        if not users_df.empty:
            with st.form("admin_user_edit_form"):
                c1, c2, c3, c4 = st.columns(4)
                target_id = c1.selectbox("Kullanıcı ID", users_df["id"].tolist())
                row = users_df[users_df["id"] == target_id].iloc[0]
                new_role = c2.selectbox(
                    "Rol",
                    ["user", "admin"],
                    index=0 if row["role"] == "user" else 1,
                )
                new_budget = c3.number_input(
                    "Aylık Bütçe (₺)",
                    min_value=0.0,
                    value=float(row["monthly_budget"] or 0.0),
                    step=500.0,
                )
                new_active = c4.checkbox("Aktif Hesap", value=bool(row["is_active"]))
                if st.form_submit_button("Değişiklikleri Kaydet", width="stretch"):
                    patch_res = requests.patch(
                        f"{API_URL}/admin/users/{int(target_id)}",
                        json={
                            "role": new_role,
                            "monthly_budget": float(new_budget),
                            "is_active": bool(new_active),
                        },
                        headers=get_headers(),
                        timeout=15,
                    )
                    if patch_res.status_code == 200:
                        st.success("Kullanıcı bilgileri güncellendi.")
                        st.rerun()
                    else:
                        st.error(patch_res.json().get("detail", "Güncelleme başarısız."))
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.error("Yönetici verileri alınamadı. Yetki veya API durumunu kontrol et.")