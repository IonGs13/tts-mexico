import traceback
import os
from kivy.app import App
from kivy.uix.label import Label
from kivy.clock import Clock
from threading import Thread

# Ruta donde guardaremos el registro de errores
LOG_PATH = '/storage/emulated/0/Download/tts_debug.txt'

def log_msg(msg):
    try:
        with open(LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(str(msg) + '\n')
    except:
        pass

class TTSApp(App):
    def build(self):
        log_msg("--- INICIANDO APP ---")
        try:
            import app as flask_app
            log_msg("app.py importado correctamente.")
            
            def run_flask():
                try:
                    flask_app.app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
                except Exception as e:
                    log_msg(f"Error en Flask: {traceback.format_exc()}")
            
            Thread(target=run_flask, daemon=True).start()
            log_msg("Hilo de Flask iniciado.")
            
            Clock.schedule_once(self.show_webview, 4)
            return Label(text="Cargando TTS...")
        except Exception as e:
            log_msg(f"Error al cargar app.py: {traceback.format_exc()}")
            return Label(text="Error al cargar. Revisa tts_debug.txt")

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
                    webview.loadUrl("http://127.0.0.1:5000")
                    activity.setContentView(webview)
                    log_msg("WebView abierto exitosamente.")
                except Exception as e:
                    log_msg(f"Error en create_webview: {traceback.format_exc()}")
            
            create_webview()
        except Exception as e:
            log_msg(f"Error en show_webview: {traceback.format_exc()}")

if __name__ == '__main__':
    try:
        TTSApp().run()
    except Exception as e:
        log_msg(f"Error FATAL: {traceback.format_exc()}")
