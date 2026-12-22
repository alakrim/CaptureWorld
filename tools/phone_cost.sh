#!/bin/bash
# what a frame costs on a phone: QUALITY=0 tools/phone_cost.sh   (PARTS=1 also names the dearest parts)
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); timeout 580 xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-844x390} res://scenes/phone_cost.tscn -- x y 2>&1 | grep -E 'SCRIPT|budget'; rm -rf "$XDG_DATA_HOME"
