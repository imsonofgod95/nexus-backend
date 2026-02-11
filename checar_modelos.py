import google.generativeai as genai

# ==========================================
# 🔑 PEGA TU API KEY AQUÍ ABAJO
# ==========================================
API_KEY = "AIzaSyDF6cIFkN3nnxM7kPZqFZPgE0tvRI_FL_g"
# ==========================================

genai.configure(api_key=API_KEY)

print("------------------------------------------------")
print("📡 CONECTANDO CON GOOGLE PARA VER TUS MODELOS...")
print("------------------------------------------------")

try:
    contador = 0
    # Listamos todos los modelos disponibles
    for m in genai.list_models():
        # Filtramos solo los que sirven para generar texto (generateContent)
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ MODELO DISPONIBLE: {m.name}")
            contador += 1
    
    if contador == 0:
        print("⚠️ No se encontraron modelos. Verifica tu API Key o permisos.")
    else:
        print("------------------------------------------------")
        print(f"🎉 Se encontraron {contador} modelos listos para usar.")
        print("Copie el nombre exacto (ej: models/gemini-1.5-flash) y úselo en main.py")

except Exception as e:
    print(f"❌ ERROR DE CONEXIÓN: {e}")