#!/bin/bash
# effect review: tools/fxsheet.sh out.jpg <melee|projectile|area|buff>   twelve elements, four moments each
[[ $("$(dirname "$0")"/check.sh) == "scripts compile" ]] || { echo "scripts do not compile"; exit 1; }; cd "$(dirname "$0")/.."; T=$(mktemp -d); for h in 0 1; do QUALITY=1 RES=${RES:-640x300} tools/play.sh $T/$h.jpg elements $2 $h & done; wait; montage $T/0.jpg $T/1.jpg -tile 2x -geometry +6+0 $1; rm -r $T
