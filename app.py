from flask import Flask, render_template, request, jsonify, send_from_directory
import asyncio
import re
import uuid
import os
import time
import shutil
import base64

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
    "neutral": {"rate": "+0%",  "pitch": "+0Hz",  "volume": "+0%"},
    "feliz":   {"rate": "+15%", "pitch": "+5Hz",  "volume": "+5%"},
    "triste":  {"rate": "-10%", "pitch": "-10Hz", "volume": "-10%"},
    "enojado": {"rate": "+20%", "pitch": "+10Hz", "volume": "+15%"},
    "calmado": {"rate": "-15%", "pitch": "-5Hz",  "volume": "-10%"},
    "susurro": {"rate": "-20%", "pitch": "-15Hz", "volume": "-45%"}
}

# Etiquetas en ingles (como las del guion de Memo) -> emocion de NarrIA.
# Las que no estan aqui se quitan del texto y no se leen en voz alta.
ALIAS_EXPRESIONES = {
    "whisper": "susurro", "happy": "feliz", "sad": "triste",
    "angry": "enojado", "calm": "calmado", "thoughtful": "calmado",
    "encouraging": "feliz", "energetic": "feliz", "serious": "calmado",
}
ETIQUETAS_PAUSA = {"pausa", "pause", "short pause", "pausa corta"}

# Medio segundo de silencio en MP3 (24 kHz, igual que edge-tts) para [pausa].
SILENCIO_MP3 = base64.b64decode(
"""SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjYyLjEyLjEwMgAAAAAAAAAAAAAA//OEwAAAAAAAAAAA
AEluZm8AAAAPAAAAFwAADbAAGBgYGCMjIyMtLS0tLTg4ODhCQkJCTU1NTU1XV1dXYmJiYmxsbGxs
d3d3d4GBgYGMjIyMjJaWlpahoaGhq6urq6u2tra2wMDAwMvLy8vL1dXV1eDg4ODq6urq6vX19fX/
////AAAAAExhdmM2Mi4yOAAAAAAAAAAAAAAAACQCoAAAAAAAAA2wHvPj5AAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAA//NkxAAAAANIAAAAAExBTUVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVV
VVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVV
VVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAA
AFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANI
AAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwA
AANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//Nk
xHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4x
MDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1F
My4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVM
QU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVV
VVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVVVVVVVVVMQU1FMy4xMDBVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV//NkxHwAAANIAAAAAFVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVVV
VVVVVVVVVVVVVVVVVVVV"""
)

def extraer_expresiones(texto):
    patron = r'\[(\w+)\]'
    expresiones = re.findall(patron, texto.lower())
    texto_limpio = re.sub(patron, '', texto).strip()
    return texto_limpio, expresiones


def partir_por_etiquetas(texto, emocion_defecto):
    """Parte una linea en pedazos segun sus etiquetas [emocion] y [pausa].

    Devuelve lista de (texto, emocion) y (None, 'pausa') para silencios.
    Las etiquetas desconocidas se quitan y nunca se leen en voz alta.
    """
    pedazos = []
    emocion_actual = emocion_defecto
    posicion = 0
    for m in re.finditer(r'\[([^\]]+)\]', texto):
        antes = texto[posicion:m.start()].strip()
        if antes:
            pedazos.append((antes, emocion_actual))
        etiqueta = m.group(1).strip().lower()
        if etiqueta in ETIQUETAS_PAUSA:
            pedazos.append((None, 'pausa'))
        elif etiqueta in EXPRESIONES:
            emocion_actual = etiqueta
        elif etiqueta in ALIAS_EXPRESIONES:
            emocion_actual = ALIAS_EXPRESIONES[etiqueta]
        posicion = m.end()
    resto = texto[posicion:].strip()
    if resto:
        pedazos.append((resto, emocion_actual))
    return pedazos

async def generar_fragmento(texto, voz_id, rate, pitch, salida, volume='+0%'):
    import edge_tts
    communicate = edge_tts.Communicate(texto, voz_id, rate=rate, pitch=pitch, volume=volume)
    await communicate.save(salida)


def ruta_segura(carpeta, filename):
    """Devuelve la ruta solo si filename es un .mp3 simple dentro de carpeta.

    Rechaza diagonales, '..' y cualquier intento de salir de la carpeta,
    para que borrar/compartir/descargar nunca toquen archivos de fuera.
    """
    if not filename or not isinstance(filename, str):
        return None
    if filename != os.path.basename(filename):
        return None
    if not re.fullmatch(r'[\w\s\-\(\)]+\.mp3', filename, flags=re.IGNORECASE):
        return None
    base = os.path.realpath(carpeta)
    ruta = os.path.realpath(os.path.join(base, filename))
    if os.path.commonpath([base, ruta]) != base:
        return None
    return ruta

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
        
        match = re.match(r'^([a-zA-ZáéíóúÁÉÍÓÚñÑ]+)\s*:\s*(.*)$', linea)
        if match:
            nombre_voz = match.group(1).lower()
            if nombre_voz in NOMBRES_DIALOGO:
                voz_actual = NOMBRES_DIALOGO[nombre_voz]
                texto_actual = match.group(2)

        if not texto_actual: continue
        for pedazo, expr in partir_por_etiquetas(texto_actual, emocion_defecto):
            if expr == 'pausa':
                fragmentos.append({'silencio': True})
                continue
            ajustes = EXPRESIONES.get(expr, EXPRESIONES['neutral'])
            fragmentos.append({
                'texto': pedazo,
                'voz': VOCES_DISPONIBLES.get(voz_actual, VOCES_DISPONIBLES['femenina']),
                'rate': ajustes['rate'],
                'pitch': ajustes['pitch'],
                'volume': ajustes['volume']
            })

    if not fragmentos:
        return jsonify({'error': 'El texto no contiene diálogos válidos'}), 400

    filename_final = f"{uuid.uuid4().hex[:8]}.mp3"
    filepath_final = os.path.join(AUDIO_DIR, filename_final)
    archivos_temporales = []

    try:
        for i, frag in enumerate(fragmentos):
            temp_filename = f"temp_{uuid.uuid4().hex[:6]}.mp3"
            temp_filepath = os.path.join(AUDIO_DIR, temp_filename)
            if frag.get('silencio'):
                with open(temp_filepath, 'wb') as f_sil:
                    f_sil.write(SILENCIO_MP3)
            else:
                asyncio.run(generar_fragmento(frag['texto'], frag['voz'], frag['rate'], frag['pitch'], temp_filepath, frag['volume']))
            archivos_temporales.append(temp_filepath)

        with open(filepath_final, 'wb') as f_out:
            for temp_file in archivos_temporales:
                with open(temp_file, 'rb') as f_in:
                    f_out.write(f_in.read())
                os.remove(temp_file)
    except Exception as e:
        for temp_file in archivos_temporales:
            try: os.remove(temp_file)
            except OSError: pass
        try: os.remove(filepath_final)
        except OSError: pass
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
    data = request.get_json(silent=True) or {}
    filename = data.get('filename')
    nuevo_nombre = data.get('nuevo_nombre', 'audio_narria.mp3')
    if not filename: return jsonify({'error': 'No se especificó el archivo'}), 400

    nuevo_nombre = re.sub(r'[^\w\s-]', '', nuevo_nombre).strip()
    if not nuevo_nombre.endswith('.mp3'): nuevo_nombre += '.mp3'

    origen = ruta_segura(AUDIO_DIR, filename)
    if not origen: return jsonify({'error': 'Nombre de archivo no válido'}), 400
    if not os.path.exists(origen): return jsonify({'error': 'El archivo original no existe'}), 404

    try:
        ruta_destino = ruta_segura(SAVED_DIR, nuevo_nombre)
        if not ruta_destino: return jsonify({'error': 'Nombre de archivo no válido'}), 400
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
    data = request.get_json(silent=True) or {}
    filename = data.get('filename')
    if not filename:
        return jsonify({'error': 'No se especificó el archivo'}), 400

    filepath = ruta_segura(SAVED_DIR, filename)
    if not filepath:
        return jsonify({'error': 'Nombre de archivo no válido'}), 400
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'El archivo ya no existe o no se encontró'}), 404
    except PermissionError:
        return jsonify({'error': 'Android bloqueó el borrado. Debes activar el permiso de "Acceso a todos los archivos" en los ajustes de tu teléfono.'}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/compartir_audio', methods=['POST'])
def compartir_audio():
    data = request.get_json(silent=True) or {}
    filename = data.get('filename')
    filepath = ruta_segura(SAVED_DIR, filename)
    if not filepath:
        return jsonify({'error': 'Nombre de archivo no válido'}), 400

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
