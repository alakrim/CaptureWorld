#!/bin/bash
# The benchmark on this machine: tools/bench.sh [scene,scene...] [seconds a scene]   (env QUALITY=0..2, SIZE=844x390)
# Without a graphics card the frames a second say nothing here; triangles, draw calls, script time and memory do.
cd "$(dirname "$0")/.."; export XDG_DATA_HOME=$(mktemp -d); export QUALITY BENCH_SECONDS=${2:-3}
timeout ${TIME:-110} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${SIZE:-844x390} -- --bench${1:+=$1} --bench-print 2>&1 | grep -v -i -E 'alsa|audio|resources still|vsync|v-sync|^Godot|^OpenGL|^$|at: (set_use|cleanup)'; rm -rf "$XDG_DATA_HOME"
