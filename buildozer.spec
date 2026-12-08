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
android.archs = arm64-v8a

# Fijar versiones estables y evitar que Buildozer intente actualizar a versiones inestables
android.build_tools_version = 35.0.0
android.skip_update = True
p4a.branch = v2024.01.21
