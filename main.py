from kivy.app import App
from kivy.uix.label import Label
from kivy.clock import Clock
from threading import Thread
import app as flask_app

class TTSMéxicoApp(App):
    def build(self):
        # Iniciar el servidor Flask
        def run_flask():
            try:
                flask_app.app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
            except Exception as e:
                print("Error en Flask:", e)

        Thread(target=run_flask, daemon=True).start()

        self.label = Label(text="Iniciando TTS México...\nPor favor espera.")
        # Damos 4 segundos para que Flask arranque antes de abrir la página
        Clock.schedule_once(self.start_webview, 4)
        return self.label

    def start_webview(self, dt):
        try:
            from android.runnable import run_on_ui_thread
            from jnius import autoclass
            
            @run_on_ui_thread
            def create_webview():
                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                activity = PythonActivity.mActivity
                WebView = autoclass('android.webkit.WebView')
                webview = WebView(activity)
                webview.getSettings().setJavaScriptEnabled(True)
                webview.loadUrl("http://127.0.0.1:5000")
                activity.setContentView(webview)
            
            create_webview()
        except Exception as e:
            self.label.text = f"Error al abrir pantalla: {str(e)}"

if __name__ == '__main__':
    TTSMéxicoApp().run()
