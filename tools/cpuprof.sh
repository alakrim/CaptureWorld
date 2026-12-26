#!/bin/bash
# script time by script and scene (no drawing): tools/cpuprof.sh meadow,herd      scenes as in src/ui/bench.gd
cd "${REPO:-$(dirname "$0")/..}"; export XDG_DATA_HOME=$(mktemp -d)
timeout ${TIME:-110} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 60 --audio-driver Dummy --resolution 844x390 res://scenes/cpuprof.tscn -- $1 2>&1 | grep -E 'PROF|SCRIPT|Parse|at:' | grep -vE 'resources still|cleanup'; rm -rf "$XDG_DATA_HOME"
