import io
from typing import Any, Dict, List

import pandas as pd

NEEDS_CATEGORIES = {"Market", "Fatura", "Ulaşım", "Sağlık", "Eğitim"}


def parse_statement_file(file_bytes: bytes, filename: str) -> pd.DataFrame:
    lower = filename.lower()
    if lower.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(file_bytes))
    elif lower.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(file_bytes))
    else:
        raise ValueError("Desteklenmeyen dosya formatı. Lütfen CSV veya XLSX yükleyin.")

    if df.empty:
        raise ValueError("Yüklenen dosyada satır bulunamadı.")

    normalized = {str(col).strip().lower(): col for col in df.columns}
    desc_col = next(
        (normalized[k] for k in ("description", "aciklama", "açıklama", "detay", "islem", "işlem") if k in normalized),
        None,
    )
    amt_col = next(
        (normalized[k] for k in ("amount", "tutar", "meblag", "meblağ", "ucret", "ücret") if k in normalized),
        None,
    )
    cat_col = next(
        (normalized[k] for k in ("category", "kategori", "tur", "tür") if k in normalized),
        None,
    )

    if not desc_col or not amt_col:
        raise ValueError("Dosyada açıklama ve tutar sütunları bulunamadı.")

    result = pd.DataFrame()
    result["description"] = df[desc_col].astype(str).str.strip()
    result["amount"] = pd.to_numeric(df[amt_col], errors="coerce")
    result = result.dropna(subset=["amount"])
    result["amount"] = result["amount"].abs()
    result = result[result["description"] != ""]

    if cat_col:
        result["category"] = df.loc[result.index, cat_col].fillna("Genel").astype(str).str.strip()
    else:
        result["category"] = "Genel"

    if result.empty:
        raise ValueError("Geçerli harcama satırı ayrıştırılamadı.")

    return result[["description", "amount", "category"]].reset_index(drop=True)


def answer_finance_question(question: str, expenses: List[Dict[str, Any]]) -> str:
    q = (question or "").strip().lower()
    if not q:
        return "Lütfen harcamalarınız, kategorileriniz veya tasarruf planınızla ilgili bir soru yazın."

    if not expenses:
        return (
            "Henüz analiz edilecek harcama kaydı bulunmuyor. "
            "Sol panelden metinle harcama ekleyebilir, fiş OCR kullanabilir veya CSV/Excel ekstresi yükleyebilirsiniz."
        )

    cleaned: List[Dict[str, Any]] = []
    for item in expenses:
        try:
            amt = float(item.get("amount", 0.0))
        except (TypeError, ValueError):
            continue
        if amt <= 0:
            continue
        cleaned.append(
            {
                "description": str(item.get("description", "Harcama")).strip() or "Harcama",
                "amount": amt,
                "category": str(item.get("category", "Genel")).strip() or "Genel",
            }
        )

    if not cleaned:
        return "Geçerli tutara sahip harcama kaydı bulunamadı."

    total_spent = sum(x["amount"] for x in cleaned)
    avg_spent = total_spent / len(cleaned)
    max_item = max(cleaned, key=lambda x: x["amount"])

    by_category: Dict[str, float] = {}
    for x in cleaned:
        by_category[x["category"]] = by_category.get(x["category"], 0.0) + x["amount"]

    sorted_cats = sorted(by_category.items(), key=lambda kv: kv[1], reverse=True)
    top_cat, top_amt = sorted_cats[0]
    top_pct = (top_amt / total_spent) * 100 if total_spent > 0 else 0.0

    wants_total = sum(
        x["amount"] for x in cleaned if x["category"] not in NEEDS_CATEGORIES
    )
    wants_pct = (wants_total / total_spent) * 100 if total_spent > 0 else 0.0
    suggested_saving_15 = wants_total * 0.15

    if any(k in q for k in ("en çok", "en fazla", "hangi kategori", "kategori")):
        lines = [
            f"En yüksek harcama **{top_cat}** kategorisinde: **₺{top_amt:,.2f}** (toplamın **%{top_pct:.1f}**'i)."
        ]
        for cat, amt in sorted_cats[:4]:
            pct = (amt / total_spent) * 100
            lines.append(f"- {cat}: ₺{amt:,.2f} (%{pct:.1f})")
        return "\n".join(lines)

    if any(k in q for k in ("tasarruf", "nasıl kıs", "azalt", "öneri", "bütçe")):
        tips = [
            f"Toplam gideriniz **₺{total_spent:,.2f}** (ortalama işlem **₺{avg_spent:,.2f}**), en büyük tekil kalem ise **{max_item['description']}** (₺{max_item['amount']:,.2f}).",
            f"İstek/opsiyonel kategorilerdeki harcamalarınız **₺{wants_total:,.2f}** (%{wants_pct:.1f}). Bu alanda **%15** kısıntı yaparsanız aylık yaklaşık **₺{suggested_saving_15:,.2f}** tasarruf sağlayabilirsiniz.",
            f"İlk olarak en ağırlıklı kategori olan **{top_cat}** (₺{top_amt:,.2f}) altındaki tekrarlayan veya plansız alımları gözden geçirmek en hızlı etkiyi verir.",
        ]
        return "\n".join(f"- {t}" for t in tips)

    if any(k in q for k in ("toplam", "ne kadar", "özet", "durum", "ortalama")):
        return (
            f"Kayıtlı **{len(cleaned)}** harcamanın toplamı **₺{total_spent:,.2f}**, işlem başına ortalama **₺{avg_spent:,.2f}**'dir. "
            f"En yüksek kategori **%{top_pct:.1f}** pay ile **{top_cat}** (₺{top_amt:,.2f}), en yüksek tekil harcama ise **₺{max_item['amount']:,.2f}** ile **{max_item['description']}**'dır."
        )

    return (
        f"Mevcut **₺{total_spent:,.2f}** toplam harcamanızda öne çıkan kategori **%{top_pct:.1f}** pay ile **{top_cat}** (₺{top_amt:,.2f}). "
        f"İstek harcamalarında %15'lik bir iyileştirme aylık **₺{suggested_saving_15:,.2f}** civarında ek birikim alanı açabilir. "
        "Dilerseniz kategori dağılımı, en büyük harcamalar veya tasarruf planı hakkında daha spesifik sorabilirsiniz."
    )