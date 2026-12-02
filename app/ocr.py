import io
import re
import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR
from app.ml_model import engine

ocr_engine = RapidOCR()


def parse_receipt(image_bytes: bytes) -> dict:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_array = np.array(image)

    result, _ = ocr_engine(img_array)
    if not result:
        return {
            "raw_text": "",
            "amount": 0.0,
            "date": None,
            "category": "Diğer",
            "confidence": 0.0,
            "description": "Fiş Okunamadı",
        }

    lines = [line[1] for line in result]
    full_text = "\n".join(lines)

    amount = 0.0
    amounts = re.findall(r"(\d+[.,]\d{2})", full_text)
    if amounts:
        parsed_amounts = []
        for a in amounts:
            try:
                val = float(a.replace(",", "."))
                if val < 100000:
                    parsed_amounts.append(val)
            except ValueError:
                continue
        if parsed_amounts:
            amount = max(parsed_amounts)

    date_match = re.search(r"(\d{2}[./-]\d{2}[./-]\d{4})", full_text)
    extracted_date = date_match.group(1) if date_match else None

    category, confidence = engine.predict_with_confidence(full_text)
    merchant = lines[0].strip() if lines else "Fiş Harcaması"

    return {
        "raw_text": full_text,
        "amount": amount,
        "date": extracted_date,
        "category": category,
        "confidence": confidence,
        "description": f"Fiş: {merchant[:40]}",
    }