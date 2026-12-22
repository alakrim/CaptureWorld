#!/bin/bash
# photograph the first hour of play: tools/fresh.sh outdir : a new Warden from the title, photographing every hint
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); mkdir -p "$1"; timeout 590 xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-1280x720} res://scenes/fresh.tscn -- "$@" 2>&1 | grep -E 'ERROR|beasts|at:' | grep -v -E 'variant_size|br\b|vsync|cleanup' | head -90; rm -rf "$XDG_DATA_HOME"
