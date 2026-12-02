import io
from typing import Any, Dict, List
import pandas as pd
from app.ml_model import engine


def parse_statement_file(file_bytes: bytes, filename: str) -> pd.DataFrame:
    """CSV veya Excel banka ekstresini okuyup standart kolonlara çevirir."""
    lower_name = filename.lower()
    if lower_name.endswith(".csv"):
        try:
            df = pd.read_csv(io.BytesIO(file_bytes))
        except UnicodeDecodeError:
            df = pd.read_csv(io.BytesIO(file_bytes), encoding="latin-1")
    elif lower_name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(file_bytes))
    else:
        raise ValueError("Desteklenmeyen dosya formatı. CSV veya XLSX yükleyin.")

    if df.empty:
        raise ValueError("Yüklenen ekstre dosyası boş.")

    # Kolon isimlerini esnek eşleştirme
    col_map = {c.lower().strip(): c for c in df.columns}
    desc_col = next(
        (col_map[k] for k in col_map if any(w in k for w in ["açıklama", "aciklama", "desc", "işlem", "islem", "detay"])),
        df.columns[0],
    )
    amount_col = next(
        (col_map[k] for k in col_map if any(w in k for w in ["tutar", "amount", "miktar", "ücret", "ucret", "borç", "borc"])),
        df.columns[-1],
    )

    cleaned_rows: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        raw_desc = str(row.get(desc_col, "")).strip()
        raw_amt = row.get(amount_col, 0)

        if not raw_desc or raw_desc.lower() == "nan":
            continue

        amt_str = (
            str(raw_amt)
            .replace("TL", "")
            .replace("₺", "")
            .replace(" ", "")
            .replace(",", ".")
        )
        try:
            amount = abs(float(amt_str))
        except ValueError:
            continue

        if amount <= 0:
            continue

        category, confidence = engine.predict_with_confidence(raw_desc)
        cleaned_rows.append(
            {
                "description": raw_desc[:100],
                "amount": round(amount, 2),
                "category": category,
                "confidence": confidence,
            }
        )

    return pd.DataFrame(cleaned_rows)


def answer_finance_question(question: str, expenses: List[Dict[str, Any]]) -> str:
    """Kullanıcının harcama listesine göre doğal dilde özet yanıt üretir."""
    q = question.lower().strip()
    if not expenses:
        return "Henüz kayıtlı harcama verisi bulunmuyor. Önce harcama ekle veya ekstre yükle."

    df = pd.DataFrame(expenses)
    total_spent = float(df["amount"].sum()) if "amount" in df.columns else 0.0
    count_tx = len(df)

    by_cat = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
        .to_dict()
        if {"category", "amount"}.issubset(df.columns)
        else {}
    )

    # Belirli bir kategori soruluyor mu?
    for cat_name, cat_total in by_cat.items():
        if cat_name.lower() in q:
            pct = (cat_total / total_spent * 100) if total_spent > 0 else 0
            return (
                f"**{cat_name}** kategorisinde toplam **{cat_total:,.2f} TL** harcama görünüyorsun "
                f"(toplam giderin **%{pct:.1f}**'i)."
            )

    if any(w in q for w in ["en çok", "en fazla", "zirve", "çok harca"]):
        if not by_cat:
            return f"Toplam **{total_spent:,.2f} TL** harcama bulunuyor."
        top_cat, top_val = next(iter(by_cat.items()))
        return (
            f"En çok harcama yaptığın kategori **{top_cat}** (**{top_val:,.2f} TL**). "
            f"Toplam harcaman ise **{total_spent:,.2f} TL** ({count_tx} işlem)."
        )

    if any(w in q for w in ["ortalama", "avg"]):
        avg_val = total_spent / count_tx if count_tx else 0
        return f"İşlem başına ortalama harcaman **{avg_val:,.2f} TL** ({count_tx} işlem üzerinden)."

    cat_summary = ", ".join([f"{k}: {v:,.0f} TL" for k, v in list(by_cat.items())[:4]])
    return (
        f"Toplam **{total_spent:,.2f} TL** ({count_tx} işlem) harcama kaydın var. "
        f"Öne çıkan kategoriler -> {cat_summary}."
    )