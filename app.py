from flask import Flask, render_template, request, jsonify, send_from_directory
import asyncio
import re
import uuid
import os
import time
import shutil

app = Flask(__name__)

if 'ANDROID_ARGUMENT' in os.environ:
    AUDIO_DIR = os.path.join(os.environ['ANDROID_PRIVATE'], 'audio')
else:
    AUDIO_DIR = 'audio'
os.makedirs(AUDIO_DIR, exist_ok=True)

# Carpeta pública segura
SAVED_DIR = '/storage/emulated/0/Download/NarrIA_list'
try:
    os.makedirs(SAVED_DIR, exist_ok=True)
except Exception:
    SAVED_DIR = os.path.join(AUDIO_DIR, 'NarrIA_list')
    os.makedirs(SAVED_DIR, exist_ok=True)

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

@app.route('/saved_audio/<filename>')
def serve_saved_audio(filename):
    return send_from_directory(SAVED_DIR, filename)

@app.route('/listar_audios')
def listar_audios():
    try:
        archivos = [f for f in os.listdir(SAVED_DIR) if f.endswith('.mp3')]
        archivos.sort(key=lambda x: os.path.getmtime(os.path.join(SAVED_DIR, x)), reverse=True)
        resultado = []
        for f in archivos:
            try:
                filepath = os.path.join(SAVED_DIR, f)
                size_kb = round(os.path.getsize(filepath) / 1024, 1)
                fecha = time.strftime('%d/%m/%Y %H:%M', time.localtime(os.path.getmtime(filepath)))
                resultado.append({'nombre': f, 'tamano': f"{size_kb} KB", 'fecha': fecha})
            except Exception:
                pass
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/descargar_mp3', methods=['POST'])
def descargar_mp3():
    data = request.get_json()
    filename = data.get('filename')
    nuevo_nombre = data.get('nuevo_nombre', 'audio_narria.mp3')

    if not filename:
        return jsonify({'error': 'No se especificó el archivo original'}), 400

    nuevo_nombre = re.sub(r'[^\w\s-]', '', nuevo_nombre).strip()
    if not nuevo_nombre.endswith('.mp3'):
        nuevo_nombre += '.mp3'

    origen = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(origen):
        return jsonify({'error': 'El archivo original no existe'}), 404

    try:
        ruta_destino = os.path.join(SAVED_DIR, nuevo_nombre)
        shutil.copy(origen, ruta_destino)
        return jsonify({'success': True, 'ruta': ruta_destino})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/borrar_cache', methods=['POST'])
def borrar_cache():
    try:
        archivos = [f for f in os.listdir(AUDIO_DIR) if f.endswith('.mp3')]
        for f in archivos:
            os.remove(os.path.join(AUDIO_DIR, f))
        return jsonify({'success': True, 'mensaje': 'Caché eliminada'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# NUEVA RUTA: Eliminar un audio guardado
@app.route('/eliminar_audio', methods=['POST'])
def eliminar_audio():
    data = request.get_json()
    filename = data.get('filename')
    if not filename:
        return jsonify({'error': 'No se especificó el archivo'}), 400
    
    filepath = os.path.join(SAVED_DIR, filename)
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'El archivo no existe'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
