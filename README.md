# NarrIA

App Android de texto a voz en español, hecha en Python desde el celular.

Escribe un texto, elige voz y emoción, y NarrIA genera el audio en MP3 con edge-tts, gratis.

## Funciones

- 10 voces en español: México, España, Colombia, Argentina, Perú, Chile, Venezuela y Estados Unidos.
- Emociones: neutral, feliz, triste, enojado, calmado y susurro, con etiquetas como `[feliz]` en el texto. Cada etiqueta manda en el pedazo que sigue, `[susurro]` baja el volumen y `[pausa]` mete medio segundo de silencio. También entiende etiquetas en inglés como `[whisper]`.
- Modo diálogo: una voz por línea, por ejemplo `Dalia: Hola` y `Jorge: Hola, ¿qué tal?`.
- Guarda tus audios en `Descargas/NarrIA_list` para escucharlos, compartirlos o borrarlos desde la app.

## Cómo está hecha

- `main.py`: app Android con Kivy, abre la interfaz en un WebView.
- `app.py`: servidor local Flask que genera los audios con edge-tts.
- `templates/index.html`: la pantalla de la app.
- `tts_mx.py`: versión de línea de comandos.
- GitHub Actions compila el APK con Buildozer en cada push a `main`.

## Uso

1. Escribe o pega tu texto.
2. Elige voz y emoción, o usa etiquetas y nombres de diálogo en el texto.
3. Genera el audio, escúchalo y guárdalo con el nombre que quieras.

Requiere conexión a internet para generar las voces.
