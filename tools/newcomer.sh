#!/bin/bash
# plays the first minutes like a stranger: tools/newcomer.sh outdir [minutes] [seconds between pictures]
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); mkdir -p "$1"; timeout ${TIME:-1500} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-844x390} res://scenes/newcomer.tscn -- "$@" 2>&1 | grep -E 'news|SCRIPT|at:|\[0\]'; rm -rf "$XDG_DATA_HOME"
