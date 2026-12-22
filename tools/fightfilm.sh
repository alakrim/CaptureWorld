#!/bin/bash
# a fight filmed at phone size: tools/fightfilm.sh outdir [capture | cover [flat slope cliff backed gravemaul delvin]]
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); mkdir -p "$1"; timeout 590 xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-844x390} res://scenes/fightfilm.tscn -- "$@" 2>&1 | grep -E 'SCRIPT|beasts'; rm -rf "$XDG_DATA_HOME"
