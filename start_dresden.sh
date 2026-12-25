#!/bin/bash
# Startet Dresden (Godot 4.7). Fenster-Größe/Vollbild: mit --fullscreen oder --resolution 1920x1080 ergänzen.
# Für den Steam Controller: in Steam als Nicht-Steam-Spiel hinzufügen (Eintrag "Dresden") und dort
# Steam Input mit dem Layout "Gamepad" aktivieren – dann kommt der Controller als echtes Gamepad an.
cd "$(dirname "$0")/godot" || exit 1
GODOT="$(command -v godot 2>/dev/null)"
[ -x "$GODOT" ] || GODOT="$HOME/.local/bin/godot"
# Kartendaten: Liegen keine unter godot/data/tiles, gelten die des installierten Spiels
KARTE="$HOME/Library/Application Support/Godot/app_userdata/Dresden/data"
if [ -z "$MAP44_DATA" ] && [ ! -d data/tiles ] && [ -d "$KARTE/tiles" ]; then export MAP44_DATA="$KARTE"; fi
exec "$GODOT" --path . "$@"
