from kivy.app import App
from kivy.uix.label import Label
from kivy.clock import Clock
from threading import Thread
import app as flask_app # Importa tu app.py
from jnius import autoclass

class TTSMéxicoApp(App):
    def build(self):
        # 1. Iniciar el servidor Flask en un hilo aparte
        def run_flask():
            flask_app.app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
        
        Thread(target=run_flask, daemon=True).start()

        # 2. Mostrar un mensaje de carga
        self.label = Label(text="Cargando TTS México...\nEspera un momento.")
        
        # 3. Esperar 3 segundos y abrir el WebView de Android
        Clock.schedule_once(self.start_webview, 3)
        return self.label

    def start_webview(self, dt):
        try:
            # Usamos las clases nativas de Android
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity
            
            WebView = autoclass('android.webkit.WebView')
            webview = WebView(activity)
            
            # Habilitar JavaScript (necesario para tu interfaz)
            webview.getSettings().setJavaScriptEnabled(True)
            
            # Cargar la página de Flask
            webview.loadUrl("http://127.0.0.1:5000")
            
            # Reemplazar la pantalla de carga con el navegador
            activity.setContentView(webview)
        except Exception as e:
            self.label.text = f"Error: {str(e)}"

if __name__ == '__main__':
    TTSMéxicoApp().run()


