#!/bin/bash
# What shaders cost on the chip of a real phone (Adreno 750; CHIP=640 and others): tools/adreno/shade.sh shaders/a.gdshader ...
# Printed for a dot: steps, texture look-ups, registers, and how many groups of dots the chip keeps at work at once (16 at
# best; the more registers, the fewer). Needs tools/adreno/setup.sh once. Some ten shaders take half a minute.
cd "$(dirname "$0")/../.."; A=${ADRENO:-$HOME/.cache/adreno}; [ -x "$A/cost" ] || { echo "first: tools/adreno/setup.sh"; exit 1; }
D=$(mktemp -d); mkdir $D/c; L=$(IFS=,; echo "$*")
XDG_DATA_HOME=$D MESA_SHADER_CACHE_DISABLE=true MESA_SHADER_CAPTURE_PATH=$D/c SHADERS=$L timeout 100 xvfb-run -a -s "-screen 0 640x360x24" godot --path . --rendering-driver opengl3_es --audio-driver Dummy --resolution 320x180 --script tools/adreno/shade.gd 2>&1 | grep -A3 "SHADER ERROR\|SCRIPT ERROR" | head -20
python3 tools/adreno/shade.py $D/c "$A"; rm -rf $D
