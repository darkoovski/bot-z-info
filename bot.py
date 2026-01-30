import os
import requests
import google.generativeai as genai
import time

# Pobieranie kluczy z bezpiecznych ustawień GitHub Secrets
GEMINI_KEY = os.getenv("GEMINI_KEY")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

genai.configure(api_key=GEMINI_KEY)

def generuj_materialy():
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash", 
        tools=[{"google_search": {}}]
    )
    
    prompt = """
    Jesteś dyrektorem kreatywnym kanału 'Sekundy ze Świata'. 
    1. Znajdź 3 najważniejsze wydarzenia z ostatnich 24h (Polska i Świat).
    2. Dla KAŻDEGO tematu przygotuj:
       - 4 PROPOZYCJE TYTUŁÓW (PL): różny kąt psychologiczny (strach, ciekawość, zysk, news).
       - SKRYPT (PL): na ok. 4 minuty czytania (mocny hook, budowanie napięcia).
       - 4 PROMPTY DO IDEOGRAMA (EN): różniące się od siebie koncepcje wizualne, styl YouTube thumbnail, mocne kolory, text overlay.
    
    Użyj separatora: SEPARATOR_TEMATU między tematami.
    """
    
    response = model.generate_content(prompt)
    return response.text.strip()

def wyslij_na_telegram(tekst):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    # Jeśli tekst jest za długi, tniemy go na mniejsze paczki
    if len(tekst) > 4000:
        for i in range(0, len(tekst), 4000):
            payload = {"chat_id": CHAT_ID, "text": tekst[i:i+4000]}
            requests.post(url, json=payload)
            time.sleep(1)
    else:
        payload = {"chat_id": CHAT_ID, "text": tekst, "parse_mode": "Markdown"}
        requests.post(url, json=payload)

def start():
    print("Uruchamiam redakcję...")
    try:
        raport = generuj_materialy()
        tematy = raport.split("SEPARATOR_TEMATU")
        for temat in tematy:
            if len(temat.strip()) > 50:
                wyslij_na_telegram(temat.strip())
                time.sleep(2)
        print("Materiały wysłane!")
    except Exception as e:
        print(f"Błąd: {e}")

if __name__ == "__main__":
    start()