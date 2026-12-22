#!/bin/bash
# animation review sheet: tools/motion.sh out.png <beast id|warden>
cd "$(dirname "$0")/.."; xvfb-run -a -s "-screen 0 2200x2000x24" godot --path . --audio-driver Dummy --resolution 2000x${H:-1560} res://scenes/motion.tscn -- "$@" 2>&1 | grep -E 'ERROR|\.gd' | head -12
