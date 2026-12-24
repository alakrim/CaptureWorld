#!/bin/bash
# screenshot of the real game: tools/play.sh out.jpg scenario [args]   scenarios: title village wild fight bond menu at ride talk budget
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); timeout ${TIME:-150} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-1280x720} res://scenes/play.tscn -- "$@" 2>&1 | grep -E 'ERROR|SCRIPT|beasts|budget|at:|\[[0-9]\]|tris|^all' | grep -v -E 'variant_size|br\b|vsync|cleanup' | head -40; rm -rf "$XDG_DATA_HOME"
