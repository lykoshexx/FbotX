[app]
title = fbotx
package.name = fbotx
package.domain = org.fbotx
source.dir = .
source.include_exts = py,json,npz,png
source.exclude_dirs = .github,bin,.buildozer
version = 1.0
requirements = python3,kivy==2.3.0,numpy
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/icon.png
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
