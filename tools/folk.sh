#!/bin/bash
# people from the maker as a picture: tools/folk.sh out.png <all|name,...> [face|full|both] [pixels a cell]
cd "$(dirname "$0")/.."; timeout ${TIME:-120} xvfb-run -a -s "-screen 0 1280x800x24" godot --path . --audio-driver Dummy --resolution 640x400 res://scenes/folk.tscn -- "$@" 2>&1 | grep -E '^folk|ERROR|SCRIPT|at:|WARNING' | grep -v -i -E 'alsa|audio|resources still' | head -${LINES_MAX:-24}
