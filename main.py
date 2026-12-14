import traceback
import os
import urllib.request
from kivy.app import App
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.core.window import Window
from kivy.clock import Clock
from threading import Thread

# Fondo claro igual que la interfaz de NarrIA (azul-gris muy suave)
Window.clearcolor = (0.949, 0.969, 1, 1)
LOG_PATH = '/storage/emulated/0/Download/tts_debug.txt'

def log_msg(msg):
    try:
        with open(LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(str(msg) + '\n')
    except:
        pass


class LogoNarrIA(Widget):
    """Logo de NarrIA dibujado en azul sobre el fondo claro de la interfaz.

    Circulo con barras de sonido, chiquito y al centro, sin fondo negro.
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(size=self.dibujar, pos=self.dibujar)

    def dibujar(self, *args):
        self.canvas.clear()
        lado = min(self.width, self.height) * 0.34
        cx, cy = self.center_x, self.center_y
        radio = lado / 2
        with self.canvas:
            Color(0.082, 0.592, 0.949, 1)  # azul de la interfaz
            Line(circle=(cx, cy, radio), width=max(3, lado * 0.055))
            for desplazamiento, alto in [(-0.30, 0.14), (-0.15, 0.36), (0, 0.58), (0.15, 0.36), (0.30, 0.14)]:
                ancho = lado * 0.085
                alto_px = lado * alto
                RoundedRectangle(
                    pos=(cx + desplazamiento * lado - ancho / 2, cy - alto_px / 2),
                    size=(ancho, alto_px),
                    radius=[ancho / 2],
                )

class NarrIAApp(App):
    def on_start(self):
        # Pedir permiso de "Acceso a todos los archivos" al iniciar
        try:
            from android.runnable import run_on_ui_thread
            from jnius import autoclass
            
            @run_on_ui_thread
            def request_perm():
                Environment = autoclass('android.os.Environment')
                if not Environment.isExternalStorageManager():
                    Settings = autoclass('android.provider.Settings')
                    Uri = autoclass('android.net.Uri')
                    Intent = autoclass('android.content.Intent')
                    PythonActivity = autoclass('org.kivy.android.PythonActivity')
                    
                    intent = Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION)
                    intent.setData(Uri.parse("package:" + PythonActivity.getPackageName()))
                    PythonActivity.mActivity.startActivity(intent)
                    log_msg("Solicitando permiso de almacenamiento total...")
            
            request_perm()
        except Exception as e:
            log_msg(f"Error al pedir permisos: {str(e)}")

    def build(self):
        log_msg("--- INICIANDO NARRIA ---")
        try:
            import app as flask_app
            log_msg("app.py importado correctamente.")
            
            def run_flask():
                try:
                    flask_app.app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False, threaded=True)
                except Exception as e:
                    log_msg(f"Error FATAL en Flask: {traceback.format_exc()}")
            
            Thread(target=run_flask, daemon=True).start()
            log_msg("Hilo de Flask iniciado.")
            
            self._espera_servidor = 0
            Clock.schedule_interval(self.esperar_servidor, 0.5)
            
            layout = FloatLayout()
            layout.add_widget(LogoNarrIA(size_hint=(1, 1)))
            return layout
            
        except Exception as e:
            log_msg(f"Error al cargar app.py: {traceback.format_exc()}")
            return LogoNarrIA()

    def esperar_servidor(self, dt):
        # Revisa cada medio segundo y abre en cuanto Flask responda.
        # Maximo 30 intentos (15 segundos); despues abre de todos modos.
        self._espera_servidor += 1
        try:
            req = urllib.request.urlopen('http://127.0.0.1:5000', timeout=2)
            log_msg(f"Servidor responde con código: {req.getcode()}")
        except Exception as e:
            if self._espera_servidor < 30:
                return True
            log_msg(f"ADVERTENCIA: El servidor no responde: {e}")
        self.show_webview(0)
        return False

    def show_webview(self, dt):
        log_msg("Intentando abrir WebView...")
        try:
            from android.runnable import run_on_ui_thread
            from jnius import autoclass
            
            @run_on_ui_thread
            def create_webview():
                try:
                    PythonActivity = autoclass('org.kivy.android.PythonActivity')
                    activity = PythonActivity.mActivity
                    WebView = autoclass('android.webkit.WebView')
                    
                    webview = WebView(activity)
                    webview.getSettings().setJavaScriptEnabled(True)
                    webview.getSettings().setDomStorageEnabled(True)
                    
                    activity.setContentView(webview)
                    webview.loadUrl("http://127.0.0.1:5000")
                    log_msg("WebView inyectado en pantalla. Esperando carga...")
                except Exception as e:
                    log_msg(f"Error en create_webview: {traceback.format_exc()}")
            
            create_webview()
        except Exception as e:
            log_msg(f"Error en show_webview: {traceback.format_exc()}")

if __name__ == '__main__':
    try:
        NarrIAApp().run()
    except Exception as e:
        log_msg(f"Error FATAL: {traceback.format_exc()}")
