[app]
android.minapi = 24
android.ndk_api = 24
android.accept_sdk_license = True
title = TradePilot
package.name = tradepilot
package.domain = org.cart3r
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt
version = 1.0.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
android.permissions =
android.api = 35
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = False
android.enable_androidx = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
