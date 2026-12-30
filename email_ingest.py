from datetime import datetime, timedelta
import email
from email.header import decode_header
import hashlib
import html
import imaplib
import os
from pathlib import Path
import re
import sqlite3
import pandas as pd

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

SEEN_MAIL_FILE = Path("data/seen_emails.txt")
ATTACH_DIR = Path("data/email_attachments")
DB_PATH = Path("expenses.db")

CATEGORY_RULES = {
    "MIGROS": "Market",
    "BIM": "Market",
    "A101": "Market",
    "YEMEKSEPETI": "Yemek",
    "GETIR": "Market",
    "NETFLIX": "Abonelik",
    "SPOTIFY": "Abonelik",
}


def auto_categorize(text: str) -> str:
    upper = (text or "").upper()
    for key, cat in CATEGORY_RULES.items():
        if key in upper:
            return cat
    return "Diğer"


def decode_mime(value: str) -> str:
    parts = decode_header(value or "")
    out = []
    for data, enc in parts:
        if isinstance(data, bytes):
            out.append(data.decode(enc or "utf-8", errors="ignore"))
        else:
            out.append(str(data))
    return "".join(out)


def _strip_html(raw_html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", raw_html)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract_body(msg) -> str:
    plain_text = ""
    html_text = ""
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            disp = str(part.get("Content-Disposition", ""))
            if "attachment" in disp:
                continue
            payload = part.get_payload(decode=True) or b""
            decoded = payload.decode(part.get_content_charset() or "utf-8", errors="ignore")
            if ctype == "text/plain" and not plain_text:
                plain_text = decoded
            elif ctype == "text/html" and not html_text:
                html_text = _strip_html(decoded)
    else:
        payload = msg.get_payload(decode=True) or b""
        decoded = payload.decode(msg.get_content_charset() or "utf-8", errors="ignore")
        if msg.get_content_type() == "text/html":
            html_text = _strip_html(decoded)
        else:
            plain_text = decoded
    return plain_text or html_text


def parse_pdf_transactions(pdf_path: Path) -> list[dict]:
    if PdfReader is None:
        return []
    reader = PdfReader(str(pdf_path))
    full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    rows = []
    pattern = re.compile(r"(\d{2}[./]\d{2}[./]\d{4})\s+(.+?)\s+(-?\d+[.,]\d{2})")
    for tarih, aciklama, tutar_raw in pattern.findall(full_text):
        tutar = float(tutar_raw.replace(".", "").replace(",", "."))
        rows.append({
            "tarih": tarih,
            "aciklama": aciklama.strip(),
            "tutar": tutar,
            "kategori": auto_categorize(aciklama),
            "kaynak": f"mail_pdf:{pdf_path.name}",
        })
    return rows


def _insert_into_db(rows: list[dict]) -> None:
    if not DB_PATH.exists() or not rows:
        return
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = {r[0] for r in cur.fetchall()}
    if "expenses" in tables:
        cols = {c[1] for c in cur.execute("PRAGMA table_info(expenses)").fetchall()}
        for r in rows:
            amount = abs(float(r["tutar"]))
            desc = r["aciklama"]
            if {"amount", "category", "date"}.issubset(cols):
                if "description" in cols:
                    exists = cur.execute(
                        "SELECT 1 FROM expenses WHERE amount = ? AND category = ? AND description = ? AND date = ? LIMIT 1",
                        (amount, r["kategori"], desc, r["tarih"]),
                    ).fetchone()
                    if not exists:
                        cur.execute(
                            "INSERT INTO expenses (amount, category, description, date) VALUES (?, ?, ?, ?)",
                            (amount, r["kategori"], desc, r["tarih"]),
                        )
                else:
                    exists = cur.execute(
                        "SELECT 1 FROM expenses WHERE amount = ? AND category = ? AND date = ? LIMIT 1",
                        (amount, r["kategori"], r["tarih"]),
                    ).fetchone()
                    if not exists:
                        cur.execute(
                            "INSERT INTO expenses (amount, category, date) VALUES (?, ?, ?)",
                            (amount, r["kategori"], r["tarih"]),
                        )
        conn.commit()
    conn.close()


def _extract_description(subject: str, body: str) -> str:
    if "-" in body:
        tail = body.split("-", 1)[1].strip()
        if tail:
            return tail[:80]
    return subject[:80] or "E-posta Harcaması"


def sync_bank_emails(
    target_csv: str = "data/transactions.csv",
    imap_host: str = "imap.gmail.com",
    subject_filter: str = "Ekstre",
    days_back: int = 30,
    max_emails: int = 25,
    timeout: int = 15,
    only_unseen: bool = False,
) -> int:
    user = os.getenv("MAIL_USER")
    password = os.getenv("MAIL_PASS")
    if not user or not password:
        raise RuntimeError("MAIL_USER ve MAIL_PASS ortam değişkenleri tanımlı değil.")

    ATTACH_DIR.mkdir(parents=True, exist_ok=True)
    SEEN_MAIL_FILE.parent.mkdir(parents=True, exist_ok=True)
    seen_ids = set(SEEN_MAIL_FILE.read_text(encoding="utf-8").splitlines()) if SEEN_MAIL_FILE.exists() else set()

    since_date = (datetime.now() - timedelta(days=days_back)).strftime("%d-%b-%Y")

    mail = imaplib.IMAP4_SSL(imap_host, timeout=timeout)
    try:
        mail.login(user, password)
        mail.select("INBOX")

        criteria = ("UNSEEN", "SINCE", since_date) if only_unseen else ("SINCE", since_date)
        status, data = mail.search(None, *criteria)
        if status != "OK" or not data or not data[0]:
            return 0

        msg_nums = data[0].split()[-max_emails:]
        new_rows = []

        for num in msg_nums:
            h_status, h_data = mail.fetch(num, "(BODY.PEEK[HEADER.FIELDS (MESSAGE-ID SUBJECT)])")
            if h_status == "OK" and h_data and h_data[0]:
                hdr = email.message_from_bytes(h_data[0][1])
                msg_id = (hdr.get("Message-ID") or "").strip()
                if msg_id and msg_id in seen_ids:
                    continue

            f_status, msg_data = mail.fetch(num, "(RFC822)")
            if f_status != "OK" or not msg_data or not msg_data[0]:
                continue

            raw_bytes = msg_data[0][1]
            msg = email.message_from_bytes(raw_bytes)
            msg_id = (msg.get("Message-ID") or "").strip()
            uid_key = msg_id or hashlib.sha256(raw_bytes).hexdigest()
            if uid_key in seen_ids:
                continue

            subject = decode_mime(msg.get("Subject", ""))
            body = extract_body(msg)
            attachments_found = 0

            for part in msg.walk():
                filename = part.get_filename()
                if not filename:
                    continue
                filename = decode_mime(filename)
                ext = Path(filename).suffix.lower()
                if ext not in {".csv", ".xlsx", ".pdf"}:
                    continue

                save_path = ATTACH_DIR / f"{hashlib.md5(uid_key.encode()).hexdigest()[:8]}_{filename}"
                save_path.write_bytes(part.get_payload(decode=True) or b"")
                attachments_found += 1

                if ext == ".csv":
                    df = pd.read_csv(save_path)
                    for _, r in df.iterrows():
                        desc = str(r.get("aciklama", r.get("description", "")))
                        new_rows.append({
                            "tarih": str(r.get("tarih", r.get("date", ""))),
                            "aciklama": desc,
                            "tutar": float(r.get("tutar", r.get("amount", 0))),
                            "kategori": auto_categorize(desc),
                            "kaynak": f"mail_csv:{filename}",
                        })
                elif ext == ".xlsx":
                    df = pd.read_excel(save_path)
                    for _, r in df.iterrows():
                        desc = str(r.get("aciklama", r.get("description", "")))
                        new_rows.append({
                            "tarih": str(r.get("tarih", r.get("date", ""))),
                            "aciklama": desc,
                            "tutar": float(r.get("tutar", r.get("amount", 0))),
                            "kategori": auto_categorize(desc),
                            "kaynak": f"mail_xlsx:{filename}",
                        })
                elif ext == ".pdf":
                    new_rows.extend(parse_pdf_transactions(save_path))

            if attachments_found == 0 and (
                subject_filter.lower() in subject.lower() or "harcama" in body.lower()
            ):
                match = re.search(r"(\d+(?:[.,]\d{1,2})?)\s*(?:TL|₺)", body, re.IGNORECASE)
                if match:
                    tutar = float(match.group(1).replace(".", "").replace(",", "."))
                    desc = _extract_description(subject, body)
                    new_rows.append({
                        "tarih": pd.Timestamp.today().strftime("%Y-%m-%d"),
                        "aciklama": desc,
                        "tutar": tutar,
                        "kategori": auto_categorize(subject + " " + body),
                        "kaynak": "mail_body",
                    })

            seen_ids.add(uid_key)
    finally:
        try:
            mail.logout()
        except Exception:
            pass

    SEEN_MAIL_FILE.write_text("\n".join(sorted(seen_ids)), encoding="utf-8")

    if not new_rows:
        return 0

    target = Path(target_csv)
    target.parent.mkdir(parents=True, exist_ok=True)
    new_df = pd.DataFrame(new_rows)
    if target.exists():
        merged = pd.concat([pd.read_csv(target), new_df], ignore_index=True)
    else:
        merged = new_df
    merged.to_csv(target, index=False)
    _insert_into_db(new_rows)
    return len(new_rows)