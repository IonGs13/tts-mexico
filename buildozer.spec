[app]
title = NarrIA
package.name = ttsmexico
package.domain = org.ttsmexico
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,html,js,css,xml
version = 1.2

# Lista completa y exacta de dependencias que ya probamos que funcionan
requirements = python3,kivy,flask==2.2.5,werkzeug==2.2.3,openssl,pyjnius,android,edge-tts,aiohttp,certifi,multidict,yarl,aiosignal,frozenlist,attrs,async-timeout,charset-normalizer==2.1.1,idna,aiohappyeyeballs,propcache,typing_extensions

orientation = portrait
fullscreen = 1
android.permissions = INTERNET, ACCESS_NETWORK_STATE, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE, MANAGE_EXTERNAL_STORAGE
android.archs = arm64-v8a, armeabi-v7a

# Inyección de red para que no bloquee la conexión local
android.extra_manifest_application_arguments = ./extra_manifest_application_arguments.xml

# Configuración de Android estable
android.api = 33
android.ndk = 25b
android.build_tools_version = 35.0.0

android.skip_update = False
android.accept_sdk_license = True
p4a.branch = v2024.01.21
