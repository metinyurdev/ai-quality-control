import os
import json
import time
import base64
import httpx

MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.5-flash-lite",
]

def analyze_product_image(image_bytes: bytes, mime_type: str, product_group: str) -> dict:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable is not set.")

    b64_image = base64.b64encode(image_bytes).decode("utf-8")

    prompt = f"""
    Sen 3E Elektro Optik Sistemler bünyesinde çalışan bir kalite kontrol mühendisisin.
    İnceleme yapacağın ürünün grup adı: {product_group}

    Görevin, yüklenen ürün görselini endüstriyel kalite standartlarına göre analiz edip, aşağıda belirtilen 4 ana kusur grubunda olup olmadığını belirlemeltir.
    1. Yüzey Çiziği (Lens, cam veya metal yüzeylerde oluşan çizikler)
    2.Kaplama Kusuru (Optik kaplamalarda oluşan lekeler, kabarcıklar veya soyulmalar)
    3. Optik Eksen hizlamas Hatası (Lens/sensör merkezlerinin doğru hizalanmaması sonucu oluşan görüntü bozulmaları)
    4. Konektör Gevşekliği (Pin eğilmesi, tam oturmamış soketler veya gevşek bağlantılar)

    Eğer görsel temizse defect_type alanını 'Kusur Yok' ve severity alanını 'Yok' olarak döndür.
    Güven skorunu (0-100) görsel netliğine ve kusurun belirginliğine göre gerçekçi hesapla.    
    """

    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": mime_type, "data": b64_image}}
            ]
        }],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {
                    "has_defect": {"type": "BOOLEAN"},
                    "defect_type": {
                        "type": "STRING",
                        "enum": [
                            "Yüzey Çiziği",
                            "Kaplama Kusuru",
                            "Optik Eksen hizlamas Hatası",
                            "Konektör Gevşekliği",
                            "Kusur Yok"
                        ]
                    },
                    "severity": {
                        "type": "STRING",
                        "enum": ["Yok", "Düşük", "Orta", "Yüksek"]
                    },
                    "confidence_score": {"type": "NUMBER"},
                    "finding_summary": {"type": "STRING"},
                    "recommended_action": {"type": "STRING"}
                },
                "required": [
                    "has_defect",
                    "defect_type",
                    "severity",
                    "confidence_score",
                    "finding_summary",
                    "recommended_action"
                ]
            }
        }
    }

    last_error = None
    with httpx.Client(timeout=30.0) as client:
        for model in MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            for attempt in range(2):
                try:
                    response = client.post(url, json=payload)
                    if response.status_code in [429, 500, 502,503,504]:
                        time.sleep(1.5)
                        continue
                    response.raise_for_status()
                    data = response.json()
                    text_output = data["candidates"][0]["content"]["parts"][0]["text"]
                    return json.loads(text_output)
                except Exception as e:
                    last_error = e
                    time.sleep(1)

    raise RuntimeError(f"Failed to analyze product image after trying all models. Last error: {last_error}")