#!/bin/bash
# Does the picture stay the same? Thirteen fixed views with clock and wind stopped, compared pixel by pixel.
#   tools/same.sh shots DIR            pictures of this checkout into DIR   (VIEWS="village fight" picks some)
#   tools/same.sh diff OLD NEW [SHEET] mean difference and worst 32 x 32 patch per view; the three worst side by side
#   tools/same.sh OLD_CHECKOUT OUT     both: pictures of the other checkout into OUT/old, of this one into OUT/new, then diff
cd "$(dirname "$0")/.."
shots() {
	mkdir -p "$2"; local out v; out=$(cd "$2" && pwd)
	for v in ${VIEWS:-village lantern wood border amber frost village_night lantern_night amber_night cellar deepwell fight herd}; do      # a fresh start each, so that no view leaks into the next
		(cd "$1" && export XDG_DATA_HOME=$(mktemp -d) && VIEWS=$v timeout ${TIME:-150} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-1600x740} res://scenes/same.tscn -- "$out" x 2>&1 | grep -E 'SCRIPT|Parse|at:|beasts|ERROR: stalled' | grep -v -E 'vsync|cleanup|clear \(' | head -8; rm -rf "$XDG_DATA_HOME")
	done
}
compare() {
	python3 - "$1" "$2" "${3:-$2/diff.jpg}" <<'P'
import sys, os
import numpy as np
from PIL import Image
old, new, sheet = sys.argv[1:4]
rows = []
for f in sorted(os.listdir(old)):
    if not f.endswith('.png') or not os.path.exists(os.path.join(new, f)): continue
    a = np.asarray(Image.open(os.path.join(old, f)).convert('RGB'), np.float32); b = np.asarray(Image.open(os.path.join(new, f)).convert('RGB'), np.float32)
    d = np.abs(a - b).mean(axis=2)
    h, w = d.shape
    p = d[:h // 32 * 32, :w // 32 * 32].reshape(h // 32, 32, w // 32, 32).mean(axis=(1, 3))
    y, x = np.unravel_index(p.argmax(), p.shape)
    rows.append((d.mean(), p.max(), f, x * 32, y * 32))
    print('%-20s mean %6.3f  worst patch %6.2f at %d,%d' % (f[:-4], d.mean(), p.max(), x * 32, y * 32))
rows.sort(key=lambda r: (-r[1], -r[0]))
pics = []
for r in rows[:3]:
    a = Image.open(os.path.join(old, r[2])).convert('RGB'); b = Image.open(os.path.join(new, r[2])).convert('RGB')
    diff = Image.fromarray(np.clip(np.abs(np.asarray(a, np.float32) - np.asarray(b, np.float32)) * 8, 0, 255).astype(np.uint8))
    s = (a.width // 2, a.height // 2)
    row = Image.new('RGB', (s[0] * 3 + 8, s[1]), (255, 0, 255))
    for i, im in enumerate((a, b, diff)): row.paste(im.resize(s), (i * (s[0] + 4), 0))
    pics.append(row)
if pics:
    out = Image.new('RGB', (pics[0].width, sum(p.height + 4 for p in pics)), (255, 0, 255)); y = 0
    for p in pics: out.paste(p, (0, y)); y += p.height + 4
    out.save(sheet, quality=92)
    print('worst three (old, new, difference x8):', sheet, ' ', ', '.join(r[2][:-4] for r in rows[:3]))
P
}
case "$1" in
	shots) shots . "$2";;
	diff) compare "$2" "$3" "$4";;
	*) [ -d "$1" ] && [ -n "$2" ] || { head -6 "$0"; exit 2; }
		shots "$1" "$2/old"; shots . "$2/new"; compare "$2/old" "$2/new";;
esac
