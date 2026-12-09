[app]
title = TTS México
package.name = ttsmexico
package.domain = org.ttsmexico
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,html,js,css,xml
version = 1.0

requirements = python3,kivy,flask==2.2.5,werkzeug==2.2.3,openssl,pyjnius,android,edge-tts

orientation = portrait
fullscreen = 1
android.permissions = INTERNET, ACCESS_NETWORK_STATE, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE, MANAGE_EXTERNAL_STORAGE
android.archs = arm64-v8a, armeabi-v7a

# --- LA SOLUCIÓN AL ERROR ---
# Inyectar el archivo de seguridad de red y forzar el tráfico HTTP
android.add_manifest_replacement = android:networkSecurityConfig="@xml/network_security_config", android:usesCleartextTraffic="true"

android.api = 33
android.ndk = 25b
android.build_tools_version = 35.0.0

android.skip_update = False
android.accept_sdk_license = True
p4a.branch = v2024.01.21
