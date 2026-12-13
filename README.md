# AI Destekli Görsel Kalite Kontrol PoC

Bu proje; optik lens grupları, termal kamera modülleri ve gözetleme ünitelerinin son kalite kontrol süreçlerinde görsel kusur tespiti, insan döngülü (Human-in-the-Loop) doğrulama ve ERP uyumlu dijital kayıt oluşturma amacıyla geliştirilmiş bir PoC (Proof of Concept) uygulamasıdır.

- **Canlı Uygulama (Live Demo):** https://ai-quality-control-1.onrender.com

## Mimari ve Teknoloji Yığını
- **Backend:** Python 3.13, FastAPI, Uvicorn
- **Yapay Zeka Motoru:** Google Gemini Vision API (`gemini-2.5-flash` birincil, `gemini-2.0-flash` yedekli yapılandırılmış JSON şema çıktısı)
- **Veritabanı & Raporlama:** SQLite (`qc_inspections.db`) ve tek tıkla CSV / ERP dışa aktarma
- **Frontend:** FastAPI üzerinden sunulan hafif HTML5 / CSS3 / Vanilla JS operatör arayüzü

## Yerel Kurulum
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
echo "GEMINI_API_KEY=your_api_key" > .env
uvicorn main:app --reload --port 8000
```


Tarayıcıdan http://127.0.0.1:8000 adresine giderek uygulamayı kullanabilirsiniz.