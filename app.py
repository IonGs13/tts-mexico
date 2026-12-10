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

SAVED_DIR = '/storage/emulated/0/Download/NarrIA_list'
try:
    os.makedirs(SAVED_DIR, exist_ok=True)
except Exception:
    SAVED_DIR = os.path.join(AUDIO_DIR, 'NarrIA_list')
    os.makedirs(SAVED_DIR, exist_ok=True)

VOCES_DISPONIBLES = {
    "femenina": "es-MX-DaliaNeural",
    "masculina": "es-MX-JorgeNeural",
    "espana_f": "es-ES-ElviraNeural",
    "espana_m": "es-ES-AlvaroNeural",
    "colombia_f": "es-CO-SalomeNeural",
    "argentina_m": "es-AR-TomasNeural",
    "peru_f": "es-PE-CamilaNeural",
    "chile_f": "es-CL-CatalinaNeural",
    "venezuela_f": "es-VE-PaolaNeural",
    "usa_f": "es-US-PalomaNeural"
}

NOMBRES_DIALOGO = {
    "dalia": "femenina", "jorge": "masculina", "elvira": "espana_f",
    "alvaro": "espana_m", "salome": "colombia_f", "tomas": "argentina_m",
    "camila": "peru_f", "catalina": "chile_f", "paola": "venezuela_f", "paloma": "usa_f"
}

EXPRESIONES = {
    "neutral": {"rate": "+0%",  "pitch": "+0Hz"},
    "feliz":   {"rate": "+15%", "pitch": "+5Hz"},
    "triste":  {"rate": "-10%", "pitch": "-10Hz"},
    "enojado": {"rate": "+20%", "pitch": "+10Hz"},
    "calmado": {"rate": "-15%", "pitch": "-5Hz"},
    "susurro": {"rate": "-20%", "pitch": "-15Hz"}
}

def extraer_expresiones(texto):
    patron = r'\[(\w+)\]'
    expresiones = re.findall(patron, texto.lower())
    texto_limpio = re.sub(patron, '', texto).strip()
    return texto_limpio, expresiones

async def generar_fragmento(texto, voz_id, rate, pitch, salida):
    import edge_tts
    communicate = edge_tts.Communicate(texto, voz_id, rate=rate, pitch=pitch)
    await communicate.save(salida)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json()
    texto = data.get('texto', '').strip()
    voz_defecto = data.get('voz', 'femenina')
    emocion_defecto = data.get('emocion', 'neutral')

    if not texto:
        return jsonify({'error': 'Texto vacío'}), 400

    lineas = [l.strip() for l in texto.split('\n') if l.strip()]
    fragmentos = []
    
    for linea in lineas:
        voz_actual = voz_defecto
        texto_actual = linea
        
        # Buscar si la línea es un diálogo (Nombre: Texto)
        match = re.match(r'^([a-zA-ZáéíóúÁÉÍÓÚñÑ]+)\s*:\s*(.*)$', linea)
        if match:
            nombre_voz = match.group(1).lower()
            if nombre_voz in NOMBRES_DIALOGO:
                voz_actual = NOMBRES_DIALOGO[nombre_voz]
                texto_actual = match.group(2)

        if not texto_actual: continue

        # Extraer emociones (por si el usuario usa [feliz] en el texto)
        texto_limpio, expresiones = extraer_expresiones(texto_actual)
        if not texto_limpio: continue

        # Si hay etiqueta en el texto, esa gana. Si no, usamos la emoción del botón.
        expr = expresiones[0] if expresiones else emocion_defecto
        ajustes = EXPRESIONES.get(expr, EXPRESIONES['neutral'])
        
        fragmentos.append({
            'texto': texto_limpio,
            'voz': VOCES_DISPONIBLES.get(voz_actual, VOCES_DISPONIBLES['femenina']),
            'rate': ajustes['rate'],
            'pitch': ajustes['pitch']
        })

    if not fragmentos:
        return jsonify({'error': 'El texto no contiene contenido para leer'}), 400

    filename_final = f"{uuid.uuid4().hex[:8]}.mp3"
    filepath_final = os.path.join(AUDIO_DIR, filename_final)
    archivos_temporales = []

    try:
        for i, frag in enumerate(fragmentos):
            temp_filename = f"temp_{uuid.uuid4().hex[:6]}.mp3"
            temp_filepath = os.path.join(AUDIO_DIR, temp_filename)
            
            asyncio.run(generar_fragmento(frag['texto'], frag['voz'], frag['rate'], frag['pitch'], temp_filepath))
            archivos_temporales.append(temp_filepath)

        with open(filepath_final, 'wb') as f_out:
            for temp_file in archivos_temporales:
                with open(temp_file, 'rb') as f_in:
                    f_out.write(f_in.read())
                os.remove(temp_file)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

    return jsonify({'url': f'/audio/{filename_final}', 'filename': filename_final})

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
            filepath = os.path.join(SAVED_DIR, f)
            size_kb = round(os.path.getsize(filepath) / 1024, 1)
            fecha = time.strftime('%d/%m/%Y %H:%M', time.localtime(os.path.getmtime(filepath)))
            resultado.append({'nombre': f, 'tamano': f"{size_kb} KB", 'fecha': fecha})
        return jsonify(resultado)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/descargar_mp3', methods=['POST'])
def descargar_mp3():
    data = request.get_json()
    filename = data.get('filename')
    nuevo_nombre = data.get('nuevo_nombre', 'audio_narria.mp3')
    if not filename: return jsonify({'error': 'No se especificó el archivo'}), 400

    nuevo_nombre = re.sub(r'[^\w\s-]', '', nuevo_nombre).strip()
    if not nuevo_nombre.endswith('.mp3'): nuevo_nombre += '.mp3'

    origen = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(origen): return jsonify({'error': 'El archivo original no existe'}), 404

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
        for f in archivos: os.remove(os.path.join(AUDIO_DIR, f))
        return jsonify({'success': True, 'mensaje': 'Caché eliminada'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/eliminar_audio', methods=['POST'])
def eliminar_audio():
    data = request.get_json()
    filename = data.get('filename')
    if not filename: return jsonify({'error': 'No se especificó el archivo'}), 400
    
    filepath = os.path.join(SAVED_DIR, filename)
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'El archivo no existe'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/compartir_audio', methods=['POST'])
def compartir_audio():
    data = request.get_json()
    filename = data.get('filename')
    filepath = os.path.join(SAVED_DIR, filename)

    if not os.path.exists(filepath):
        return jsonify({'error': 'Archivo no encontrado'}), 404

    try:
        if 'ANDROID_ARGUMENT' in os.environ:
            from android.runnable import run_on_ui_thread
            from jnius import autoclass, cast
            
            @run_on_ui_thread
            def do_share():
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                Intent = autoclass('android.content.Intent')
                Uri = autoclass('android.net.Uri')
                File = autoclass('java.io.File')
                String = autoclass('java.lang.String')
                
                activity = PythonActivity.mActivity
                intent = Intent()
                intent.setAction(Intent.ACTION_SEND)
                uri = Uri.fromFile(File(filepath))
                intent.putExtra(Intent.EXTRA_STREAM, cast('android.os.Parcelable', uri))
                intent.setType("audio/mp3")
                chooser = Intent.createChooser(intent, cast('java.lang.CharSequence', String("Compartir Audio")))
                activity.startActivity(chooser)
            
            do_share()
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Compartir solo disponible en Android'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
