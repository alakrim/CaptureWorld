#!/bin/bash
# prop review sheet: tools/props_sheet.sh out.png cols cell_metres pitch_deg yaw_deg name...   (W=px per cell)
cd "$(dirname "$0")/.."; c=$2; n=$(( $# - 5 )); r=$(( (n + c - 1) / c )); s=${W:-420}
export XDG_DATA_HOME=$(mktemp -d); timeout 150 xvfb-run -a -s "-screen 0 2560x2560x24" godot --path . --audio-driver Dummy --resolution $((c*s))x$((r*s)) res://scenes/props_sheet.tscn -- "$@" 2>&1 | grep -E 'ERROR|SCRIPT' | grep -v -i -E 'alsa|audio|vsync' | head -12; rm -rf "$XDG_DATA_HOME"
