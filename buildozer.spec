[app]
title = fbotx
package.name = fbotx
package.domain = org.fbotx
source.dir = .
source.include_exts = py,json,npz,png
source.exclude_dirs = .github,bin,.buildozer
version = 1.0
requirements = python3==3.10.10,hostpython3==3.10.10,kivy==2.2.1,numpy
p4a.branch = v2023.09.16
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
