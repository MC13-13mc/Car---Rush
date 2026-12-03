[app]
title = CAR RUSH
package.name = carrush
package.domain = org.mc13games
source.dir = .
source.include_exts = py,wav,json,txt
source.include_patterns = assets/*.wav
version = 0.4
requirements = python3,pygame
orientation = portrait
fullscreen = 0
android.minapi = 23
android.api = 35
android.archs = arm64-v8a
android.accept_sdk_license = True
p4a.bootstrap = sdl2
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
