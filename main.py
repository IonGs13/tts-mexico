import traceback
import os
from kivy.app import App
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.core.window import Window
from kivy.clock import Clock
from threading import Thread

# Fondo blanco para igualar la pantalla de carga de Android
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
                    flask_app.app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
                except Exception as e:
                    log_msg(f"Error en Flask: {traceback.format_exc()}")
            
            Thread(target=run_flask, daemon=True).start()
            log_msg("Hilo de Flask iniciado.")
            
            # Aumentamos a 7 segundos para darle tiempo al servidor
            Clock.schedule_once(self.show_webview, 7)
            
            layout = FloatLayout()
            icono = Image(source='icon.png', size_hint=(None, None), size=(250, 250), pos_hint={'center_x': 0.5, 'center_y': 0.5})
            layout.add_widget(icono)
            return layout
            
        except Exception as e:
            log_msg(f"Error al cargar app.py: {traceback.format_exc()}")
            return Image(source='icon.png')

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
                    
                    # Hacer que el WebView sea opaco y tenga el color de fondo de la app
                    webview.setBackgroundColor(0xFFF8FAFC)
                    webview.getSettings().setJavaScriptEnabled(True)
                    
                    # Reemplazar la vista de Kivy por el WebView
                    activity.setContentView(webview)
                    
                    # Cargar la URL
                    webview.loadUrl("http://127.0.0.1:5000")
                    log_msg("WebView abierto exitosamente.")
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
