#!/bin/bash
# drawing calls of the interface, piece by piece, with a picture of it on plain ground: tools/hud_draws.sh outdir      SCENES=calm,fight
cd "${REPO:-$(dirname "$0")/..}"; export XDG_DATA_HOME=$(mktemp -d) SCENES=${SCENES:-calm,fight}; mkdir -p "$1"
timeout ${TIME:-110} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-1280x590} res://scenes/hud_draws.tscn -- "$1" 2>&1 | grep -E 'HUD|SCRIPT|Parse|ERROR|at:' | grep -vE 'variant_size|vsync|cleanup|resources still'; rm -rf "$XDG_DATA_HOME"
