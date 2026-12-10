import traceback
import os
import urllib.request
from kivy.app import App
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.core.window import Window
from kivy.clock import Clock
from threading import Thread

Window.clearcolor = (1, 1, 1, 1)
LOG_PATH = '/storage/emulated/0/Download/tts_debug.txt'

def log_msg(msg):
    try:
        with open(LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(str(msg) + '\n')
    except:
        pass

class NarrIAApp(App):
    def build(self):
        log_msg("--- INICIANDO NARRIA ---")
        try:
            import app as flask_app
            log_msg("app.py importado correctamente.")
            
            def run_flask():
                try:
                    # Se agrega threaded=True para evitar bloqueos
                    flask_app.app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False, threaded=True)
                except Exception as e:
                    log_msg(f"Error FATAL en Flask: {traceback.format_exc()}")
            
            Thread(target=run_flask, daemon=True).start()
            log_msg("Hilo de Flask iniciado.")
            
            Clock.schedule_once(self.show_webview, 8)
            
            layout = FloatLayout()
            icono = Image(source='icon.png', size_hint=(None, None), size=(250, 250), pos_hint={'center_x': 0.5, 'center_y': 0.5})
            layout.add_widget(icono)
            return layout
            
        except Exception as e:
            log_msg(f"Error al cargar app.py: {traceback.format_exc()}")
            return Image(source='icon.png')

    def show_webview(self, dt):
        log_msg("Verificando si Flask responde...")
        try:
            # Probamos si el servidor Flask responde
            req = urllib.request.urlopen('http://127.0.0.1:5000', timeout=5)
            log_msg(f"Servidor responde con código: {req.getcode()}")
        except Exception as e:
            log_msg(f"ADVERTENCIA: El servidor no responde: {e}")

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
                    WebViewClient = autoclass('android.webkit.WebViewClient')
                    
                    webview = WebView(activity)
                    webview.setBackgroundColor(0xFFF8FAFC)
                    webview.getSettings().setJavaScriptEnabled(True)
                    webview.getSettings().setDomStorageEnabled(True)
                    webview.getSettings().setAllowFileAccess(True)
                    
                    # Sensor para saber si la página carga o falla
                    class MyWebViewClient(WebViewClient):
                        def onPageFinished(self, view, url):
                            log_msg(f"PÁGINA CARGADA: {url}")
                            
                        def onReceivedError(self, view, errorCode, description, failingUrl):
                            log_msg(f"ERROR WEBVIEW: {description} (Código {errorCode}) en {failingUrl}")
                    
                    webview.setWebViewClient(MyWebViewClient())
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
