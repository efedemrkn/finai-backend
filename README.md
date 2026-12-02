# Akıllı Kişisel Finans & Karar Destek Paneli (FinAI)

**Geliştirici:** Haydar Efe Demirkan

FastAPI ve Streamlit tabanlı, harcama verilerini analiz eden, kategori tahminleri üreten ve bütçe/birikim kararlarını destekleyen yapay zeka destekli kişisel finans uygulaması.

## Canlı Ortamlar
- **Canlı Panel (Streamlit Cloud):** `[https://finai-backend-qx5g8sn4efcrrpklpwjstf.streamlit.app](https://finai-backend-qx5g8sn4efcrrpklpwjstf.streamlit.app)`
- **Backend API (Render):** `[https://finai-backend-1.onrender.com](https://finai-backend-1.onrender.com)` (Swagger dokümantasyonu: `/docs`)

## Öne Çıkan Özellikler
- **Akıllı NLP & XAI Sınıflandırma:** Tekli veya toplu harcama metinlerini kategorize etme ve güven skoru gösterme.
- **Analitik, Anomali & Sabit Giderler (`app/analytics.py`):** Dönemsel harcama özeti, 50/30/20 dengesi, finansal sağlık skoru, anomali tespiti, sabit gider takibi ve *What-If* tasarruf simülasyonu.
- **Hedef & Birikim Süresi Motoru:** Hedef tutar, mevcut birikim ve gelir-gider dengesine göre hedefe ulaşma süresini hesaplama.
- **Fiş OCR (`app/ocr.py`):** Fiş görsellerinden harcama bilgisi çıkarma ve tek tıkla kaydetme.
- **Banka Ekstresi İçe Aktarma (CSV / XLSX):** Ekstre dosyalarındaki satırları otomatik ayrıştırıp kategorize etme ve harcamalara aktarma.
- **Doğal Dilli Finans Asistanı (`app/assistant.py`):** Kullanıcının harcama kayıtları üzerinden doğal dilde soru-cevap desteği.
- **Otomatik Testler (`tests/test_finai.py`):** `pytest` ile uç nokta ve iş mantığı doğrulaması.

## Yerelde Kurulum ve Çalıştırma
```bash
# 1. Sanal ortamı aktifleştir ve bağımlılıkları kur
pip install -r requirements.txt

# 2. FastAPI backend sunucusunu başlat
uvicorn app.main:app --reload

# 3. Streamlit arayüzünü başlat
streamlit run dashboard.py