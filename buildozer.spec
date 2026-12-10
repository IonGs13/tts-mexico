[app]
title = NarrIA
package.name = ttsmexico
package.domain = org.ttsmexico
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,html,js,css,xml
version = 1.6

# Lista completa de dependencias (No tocar, ya funcionan)
requirements = python3,kivy,flask==2.2.5,werkzeug==2.2.3,openssl,pyjnius,android,edge-tts,aiohttp,certifi,multidict,yarl,aiosignal,frozenlist,attrs,async-timeout,charset-normalizer==2.1.1,idna,aiohappyeyeballs,propcache,typing_extensions

orientation = portrait
fullscreen = 1
android.permissions = INTERNET, ACCESS_NETWORK_STATE, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE, MANAGE_EXTERNAL_STORAGE
android.archs = arm64-v8a, armeabi-v7a

android.extra_manifest_application_arguments = ./extra_manifest_application_arguments.xml

# --- CONFIGURACIÓN DE ICONOS Y PANTALLA DE CARGA ---
icon.filename = icon.png

# 1. Usamos tu imagen como pantalla de carga nativa
presplash.filename = icon.png
presplash.color = #FFFFFF

# 2. Ocultamos el texto "Loading..." por defecto de Kivy
android.loading_label = ""

# 3. Forzamos el uso del lanzador personalizado para evitar el logo de Kivy
android.use_custom_launcher = True

# Configuración de Android estable (No tocar)
android.api = 33
android.ndk = 25b
android.build_tools_version = 35.0.0

android.skip_update = False
android.accept_sdk_license = True
p4a.branch = v2024.01.21
