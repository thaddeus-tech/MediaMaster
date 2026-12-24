[app]
p4a.branch = develop
title = MediaMaster
package.name = mediamaster
package.domain = com.thaddeustech
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,json,txt,bin
source.exclude_dirs = tests,termux,.git,bin,.buildozer,__pycache__,.github
version = 1.0.0
requirements = python3,kivy,plyer,filetype,docutils,pygments,charset-normalizer==3.4.4,requests==2.32.5
orientation = portrait
fullscreen = 0

android.api = 34
android.build_tools_version = 34.0.0
android.accept_sdk_license = True
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
android.requestLegacyExternalStorage = True
android.permissions = android.permission.READ_EXTERNAL_STORAGE,android.permission.WRITE_EXTERNAL_STORAGE,android.permission.READ_MEDIA_IMAGES,android.permission.READ_MEDIA_VIDEO,android.permission.READ_MEDIA_AUDIO
android.add_assets = assets
p4a.local_recipes = p4a-recipes

[buildozer]
log_level = 2
warn_on_root = 1
