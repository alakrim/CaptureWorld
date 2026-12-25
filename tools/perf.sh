#!/bin/bash
# where time and memory go: MODE=load|walk|shadow ROUTE="x,z;x,z" tools/perf.sh   (shadow wants x,z,yaw)
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); timeout ${TIME:-85} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-844x390} res://scenes/perf.tscn -- x y 2>&1 | grep -E 'SCRIPT|Parse|at:|perf'; rm -rf "$XDG_DATA_HOME"
