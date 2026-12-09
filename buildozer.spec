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
android.permissions = INTERNET, ACCESS_NETWORK_STATE, WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE, MANAGE_EXTERNAL_STORAGE
android.archs = arm64-v8a, armeabi-v7a

# Fijar API y NDK estables
android.api = 33
android.ndk = 25b
android.build_tools_version = 35.0.0
android.skip_update = True
android.accept_sdk_license = True
p4a.branch = v2024.01.21
