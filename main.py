from fastapi import FastAPI, UploadFile, File, Form, HTTPException
import google.generativeai as genai
from pydantic import BaseModel
import io
from PIL import Image
import json
import requests
from typing import Optional

# ==========================================
# 🔑 TUS LLAVES (Verifica que estén correctas)
# ==========================================
GENAI_API_KEY = "AIzaSyDF6cIFkN3nnxM7kPZqFZPgE0tvRI_FL_g"
SUPABASE_URL = "https://ooikxiokthqxcxgzzoxb.supabase.co"
SUPABASE_KEY = "sb_publishable_u0Om3mu5z8FVRwUrvvjU0A_OP40BMQI" 
# ==========================================

genai.configure(api_key=GENAI_API_KEY)

app = FastAPI(title="Nexus SmartReceipt API", version="2.0.0")

@app.get("/")
def home():
    return {"status": "online", "version": "2.0.0 (Enterprise Schema)"}

@app.post("/scan-ticket/")
async def scan_ticket(
    file: UploadFile = File(...),
    # Estos campos los enviará la App automáticamente después
    latitud: Optional[float] = Form(0.0),
    longitud: Optional[float] = Form(0.0),
    usuario: Optional[str] = Form("Usuario_Admin"), 
    tipo: Optional[str] = Form("Gasto") 
):
    """
    Procesa el ticket con Gemini 2.0 y guarda en el nuevo esquema de Supabase.
    """
    try:
        # A. Procesamiento de Imagen
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))

        # B. IA: Extracción con el nuevo esquema
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        prompt = """
        Actúa como experto financiero. Extrae del ticket:
        1. Comercio (Nombre del negocio)
        2. Fecha (Formato YYYY-MM-DD obligatorio)
        3. Hora (Formato HH:MM)
        4. Monto (Solo el número total)
        5. Dirección (Calle y ciudad si aparecen)
        6. Categoría (Una de: Alimentos, Transporte, Salud, Hogar, Entretenimiento, Servicios, Otros)
        7. Detalles (Breve descripción de lo comprado)

        Responde ÚNICAMENTE en este formato JSON:
        {"comercio": "Nombre", "monto": 0.0, "fecha": "YYYY-MM-DD", "hora": "HH:MM", "categoria": "Texto", "detalles": "Texto", "ubicacion": "Texto"}
        """
        
        response = model.generate_content([prompt, image])
        clean_text = response.text.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_text)

        # C. GUARDAR EN SUPABASE (Mapeo exacto a tus nuevas columnas)
        url_tabla = f"{SUPABASE_URL}/rest/v1/tickets"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }

        # Aquí es donde ocurre la magia del mapeo:
        nuevo_registro = {
            "usuario": usuario,      # De la App
            "tipo": tipo,            # De la App (Gasto/Ingreso)
            "fecha": data["fecha"],  # De la IA
            "hora": data["hora"],    # De la IA
            "comercio": data["comercio"],
            "monto": data["monto"],
            "ubicacion": data["ubicacion"],
            "latitud": latitud,      # Del GPS del Celular
            "longitud": longitud,    # Del GPS del Celular
            "categoria": data["categoria"],
            "detalles": data["detalles"]
        }

        # D. Envío a la Nube
        res_db = requests.post(url_tabla, json=nuevo_registro, headers=headers)

        return {
            "status": "success" if res_db.status_code in [200, 201] else "error",
            "ai_extraction": data,
            "db_response": res_db.status_code
        }

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))