[app]
title = TTS México
package.name = ttsmexico
package.domain = org.ttsmexico
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,html,js,css
version = 1.0
requirements = python3,kivy,flask,openssl,pyjnius,android,edge-tts
orientation = portrait
fullscreen = 1
android.permissions = INTERNET

# Arquitecturas (incluye 32 bits por si acaso, como sugiere el artículo)
android.archs = arm64-v8a, armeabi-v7a

# Forzar el uso de las herramientas estables que instalaremos manualmente
android.build_tools_version = 35.0.0
android.skip_update = True
android.accept_sdk_license = True

# Fijar la rama estable de python-for-android
p4a.branch = v2024.01.21
