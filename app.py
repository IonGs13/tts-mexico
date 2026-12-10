from flask import Flask, render_template, request, jsonify, send_from_directory
import asyncio
import re
import uuid
import os
import time # IMPORTANTE para las fechas de los archivos

app = Flask(__name__)

# Detectar si estamos en Android y usar su carpeta privada segura
if 'ANDROID_ARGUMENT' in os.environ:
    AUDIO_DIR = os.path.join(os.environ['ANDROID_PRIVATE'], 'audio')
else:
    AUDIO_DIR = 'audio'

os.makedirs(AUDIO_DIR, exist_ok=True)

VOCES_MX = {
    "femenina": "es-MX-DaliaNeural",
    "masculina": "es-MX-JorgeNeural"
}

EXPRESIONES = {
    "feliz":   {"rate": "+15%", "pitch": "+5Hz"},
    "triste":  {"rate": "-10%", "pitch": "-10Hz"},
    "enojado": {"rate": "+20%", "pitch": "+10Hz"},
    "calmado": {"rate": "-15%", "pitch": "-5Hz"},
    "susurro": {"rate": "-20%", "pitch": "-15Hz"},
    "neutral": {"rate": "+0%",  "pitch": "+0Hz"}
}

def extraer_expresiones(texto):
    patron = r'\[(\w+)\]'
    expresiones = re.findall(patron, texto.lower())
    texto_limpio = re.sub(patron, '', texto).strip()
    return texto_limpio, expresiones

async def generar_mp3(texto, voz, rate, pitch, salida):
    import edge_tts
    communicate = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch)
    await communicate.save(salida)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json()
    texto = data.get('texto', '').strip()
    voz = data.get('voz', 'femenina')
    duracion = data.get('duracion')

    if not texto:
        return jsonify({'error': 'Texto vacío'}), 400

    texto_limpio, expresiones = extraer_expresiones(texto)
    if not texto_limpio:
        return jsonify({'error': 'El texto solo contiene etiquetas'}), 400

    expr = expresiones[0] if expresiones else 'neutral'
    ajustes = EXPRESIONES.get(expr, EXPRESIONES['neutral'])
    rate = ajustes['rate']
    pitch = ajustes['pitch']

    if duracion:
        palabras = len(texto_limpio.split())
        duracion_estimada = palabras / 3.0
        factor = duracion_estimada / float(duracion)
        porcentaje = int((factor - 1) * 100)
        porcentaje = max(-50, min(50, porcentaje))
        rate = f"{porcentaje:+d}%"

    voz_id = VOCES_MX.get(voz, VOCES_MX['femenina'])
    filename = f"{uuid.uuid4().hex[:8]}.mp3"
    filepath = os.path.join(AUDIO_DIR, filename)

    try:
        asyncio.run(generar_mp3(texto_limpio, voz_id, rate, pitch, filepath))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

    return jsonify({'url': f'/audio/{filename}', 'filename': filename})

@app.route('/audio/<filename>')
def serve_audio(filename):
    return send_from_directory(AUDIO_DIR, filename)

# RUTA PARA LISTAR LOS AUDIOS
@app.route('/listar_audios')
def listar_audios():
    try:
        archivos = [f for f in os.listdir(AUDIO_DIR) if f.endswith('.mp3')]
        archivos.sort(key=lambda x: os.path.getmtime(os.path.join(AUDIO_DIR, x)), reverse=True)
        resultado = []
        for f in archivos:
            try:
                filepath = os.path.join(AUDIO_DIR, f)
                size_kb = round(os.path.getsize(filepath) / 1024, 1)
                fecha = time.strftime('%d/%m/%Y %H:%M', time.localtime(os.path.getmtime(filepath)))
                resultado.append({'nombre': f, 'tamano': f"{size_kb} KB", 'fecha': fecha})
            except Exception:
                # Si un archivo da error, lo saltamos en lugar de romper toda la lista
                resultado.append({'nombre': f, 'tamano': 'Desconocido', 'fecha': 'Desconocida'})
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
