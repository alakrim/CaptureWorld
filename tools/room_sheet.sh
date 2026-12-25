#!/bin/bash
# rooms as the game shows them: tools/room_sheet.sh out.png room[:yaw[:pitch[:dist]]] ...   (RES=WxH a picture, COLS, NIGHT=1, RAW=1 straight from the baked files)
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); timeout ${TIME:-100} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --audio-driver Dummy --resolution ${RES:-900x506} res://scenes/room_sheet.tscn -- "$@" 2>&1 | grep -E 'ERROR|SCRIPT|at:' | grep -v -i -E 'alsa|audio|vsync|still in use' | head -12; rm -rf "$XDG_DATA_HOME"
