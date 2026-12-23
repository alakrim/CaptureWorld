#!/bin/bash
# art review contact sheet: tools/sheet.sh out.png cols id[:pose@degrees]...
cd "$(dirname "$0")/.."; c=$2; n=$(( $# - 2 )); r=$(( (n + c - 1) / c ))
timeout ${TIME:-300} xvfb-run -a -s "-screen 0 2400x2400x24" godot --path . --resolution $((c*${CELL:-330}))x$((r*${CELL:-330}*10/11)) res://scenes/sheet.tscn -- "$@" 2>&1 | grep -E 'ERROR|SCRIPT' | grep -v -i -E 'alsa|audio' | head -12
s=${PIPESTATUS[0]}; [ $s = 124 ] && echo "sheet.sh: stopped after ${TIME:-300} s without a picture" >&2; exit $s
