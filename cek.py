import google.generativeai as genai

# Masukkan API Key yang sama dengan yang ada di app.py
GEMINI_API_KEY = "AQ.Ab8RN6LCSClvILo28tnAuwX6ZDPtjRKIVgFXmhvrTIVheT3nzw"
genai.configure(api_key=GEMINI_API_KEY)

print("Mencari model yang tersedia untuk API Key ini...")
try:
    for m in genai.list_models():
        # Memfilter hanya model yang bisa digunakan untuk generate text/content
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ Model valid ditemukan: {m.name}")
except Exception as e:
    print(f"Gagal menarik data. Error: {e}")