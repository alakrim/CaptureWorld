#!/bin/bash
# world screenshot: tools/shot.sh out.png x z yaw pitch clock height
cd "$(dirname "$0")/.."; timeout 90 xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 res://scenes/shot.tscn -- "$@" 2>&1 | grep -E 'ERROR|error|draws|at:' | grep -v -i -E 'alsa|audio|status' | head -12
