#!/bin/bash
# all headless tests, a few at a time: tests/run.sh [name ...]   (COMPILED=1 when tools/check.sh has just passed)
cd "$(dirname "$0")/.."; if [ -z "$COMPILED" ]; then E=$(tools/check.sh); [[ $E == "scripts compile" ]] || { echo "$E"; exit 1; }; fi; O=$(mktemp -d); export NET_PORT=$((20000 + $$ % 30000)); T=(${@:-rules pace aiming steps traits fights hunt_a hunt_b hunt_c hunt_d afar willing_a willing_b willing_c eco climb story bond guide first lens towns cities rooms caves finds finds_ledges decks lures trials people net})
one() { export XDG_DATA_HOME=$(mktemp -d); F="--fixed-fps 20"; [[ $1 == host || $1 == join ]] && F="--max-fps 40"; timeout ${LIMIT:-240} godot --headless --path . $F res://tests/test.tscn -- $1 > $2/$1.txt 2>&1; echo "exit $?" >> $2/$1.txt; grep -q " checks, " $2/$1.txt || echo "FAIL $1 gave no result" >> $2/$1.txt; rm -rf "$XDG_DATA_HOME"; }
for t in "${T[@]}"; do while [ "$(jobs -rp | wc -l)" -ge 3 ]; do wait -n; done; if [ $t == net ]; then (one host $O & one join $O; wait) & else one $t $O & fi; done; wait
bad=$(grep -lE '^ *FAIL|SCRIPT ERROR|, [1-9][0-9]* failed' $O/*.txt | wc -l)
for f in $O/*.txt; do grep -vE "^$|^Godot|leaked|RID|resources still|ObjectDB|at: (cleanup|clear)|Orphan" $f | cut -c1-230 | uniq -c | sed -E 's/^ +1 //' | head -${LINES_MAX:-45}; done; rm -rf $O
exit $((bad > 0))
