[app]

title = CODM Auto Aim
package.name = codmautoaim
package.domain = org.example
source.dir = .
source.include_exts = py
version = 1.0
requirements = python3,kivy,Pillow
orientation = portrait
android.permissions = SYSTEM_ALERT_WINDOW
android.api = 30
android.minapi = 21
android.archs = arm64-v8a
android.sdk = 30
android.ndk = 25b

[buildozer]
log_level = 2
warn_on_root = 1