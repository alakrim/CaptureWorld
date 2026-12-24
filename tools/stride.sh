#!/bin/bash
# film strip of a person's steps on a plain floor: tools/stride.sh out.png "r60 g40" every cols view who  (see src/tools/stride.gd)
cd "$(dirname "$0")/.."; timeout ${TIME:-100} xvfb-run -a -s "-screen 0 1280x1024x24" godot --path . --audio-driver Dummy --resolution ${RES:-300x340} res://scenes/stride.tscn -- "$@" 2>&1 | grep -E 'ERROR|stride:|\.gd' | grep -v -E 'variant_size|vsync' | head -${LINES_:-14}
