#!/bin/bash
# Which shader programs are built, and when: tools/programs.sh [scene,scene...] [seconds a scene]   (runs the benchmark, Mesa only)
# Anything built after the benchmark has begun is a stop on a phone. FULL=1 lists every program, not only the late ones.
cd "$(dirname "$0")/.."; D=$(mktemp -d); export MESA_SHADER_CAPTURE_PATH=$D/p MESA_SHADER_CACHE_DIR=${TMPDIR:-/tmp}/programs_cache MESA_SHADER_CACHE_MAX_SIZE=1G XDG_DATA_HOME=$D/x; mkdir -p $D/p $D/x; export QUALITY BENCH_SECONDS=${2:-1}
timeout ${TIME:-110} xvfb-run -a -s "-screen 0 1920x1080x24" stdbuf -oL godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${SIZE:-844x390} -- --bench=${1:-meadow,fight} --bench-print 2>&1 | while IFS= read -r l; do echo "$(date +%s.%N) $l"; done > $D/log
python3 tools/programs.py $D/p $D/log ${FULL:-0}; [ -n "$KEEP" ] && cp -rp $D "$KEEP"; rm -rf "$D"
