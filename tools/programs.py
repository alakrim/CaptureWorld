"""Reads the programs Mesa wrote down (see programs.sh): the shader each belongs to, its variant and when it was built."""
import glob, os, re, sys
folder, log, full = sys.argv[1], sys.argv[2], sys.argv[3] == "1"
names = {}
for p in glob.glob("shaders/*.gdshader") + glob.glob("src/ui/*.gdshader"):
    def read(q):
        s = open(q).read()
        return re.sub(r'#include "res://([^"]+)"', lambda m: read(m[1]), s)
    names[os.path.basename(p)[:-9]] = set(re.findall(r"^\s*uniform\s+\w+(?:\s+\w+)?\s+(\w+)", read(p), re.M))
marks = [(float(l.split(" ", 1)[0]), l.split(" ", 1)[1].strip()) for l in open(log) if " " in l]
rows = []
KEEP = {"USE_INSTANCING": "many", "MODE_RENDER_DEPTH": "depth", "RENDER_SHADOWS": "shadow", "RENDER_SHADOWS_LINEAR": "shadow", "APPLY_TONEMAPPING": "full-size", "USE_ADDITIVE_LIGHTING": "sun", "USE_LIGHTMAP": "lightmap"}
for f in glob.glob(folder + "/*.shader_test"):
    s = open(f, errors="replace").read()
    seen = set(re.findall(r"\bm_(\w+)", s)); head = s[s.find("#version"):]; head = head[:head.find("#ifdef")]
    have = set(re.findall(r"^#define (\w+)", head, re.M))
    best = max(sorted(names), key=lambda n: (len(names[n] & seen) - 0.5 * len(names[n] - seen) - 0.5 * len(seen - names[n]))) if seen else "-"
    if seen and len(names[best] & seen) < 1: best = "standard"
    if best in ("prop", "prop_solid", "prop_far", "prop_far_solid", "room"):
        best = "room" if "m_room_half" in s else ("prop" if "discard" in s[s.find("[fragment"):] else "prop_solid")
    if best in ("beast", "beast_solid", "folk", "folk_solid", "rock", "rock_solid", "cliff", "cliff_solid", "cliff_far", "outline", "outline_solid", "folk_outline", "folk_outline_solid"):
        best = best.replace("_solid", "") + ("" if "52.98" in s or "inked" in s and "discard" in s[s.find("[fragment"):] else "_solid")
    kind = "scene" if "MAX_FORWARD_LIGHTS" in head else ("canvas" if "canvas" in s.lower() else "other")
    flags = [w for k, w in KEEP.items() if k in have]
    if kind == "scene":
        first = "DISABLE_LIGHT_SPOT" not in have      # four forms of every shader are built when it is first met, whether needed or not
        if first: flags = ["(first four)"]
        elif "depth" not in flags:
            if "DISABLE_LIGHT_OMNI" not in have: flags.append("lamp")
            if "USE_RADIANCE_MAP" not in have: flags.append("no sky")
            if "DISABLE_FOG" in have: flags.append("no fog")
    rows.append((os.path.getmtime(f), kind, best, " ".join(flags)))
rows.sort()
stop = next((t for t, l in marks if "[bench] over" in l), 9e18)      # after that only the sharpness goes back
rows = [r for r in rows if r[0] < stop]
start = next((t for t, l in marks if "[bench]" in l), rows[-1][0])
if os.environ.get("TABLE"):
    for r in sorted({r[1:] for r in rows if "first four" not in r[3]}): print("|", *r, sep=" ")
print(len(rows), "programs,", sum(r[0] >= start for r in rows), "after the benchmark began")
events = [(t, "log", l, "") for t, l in marks if "[bench]" in l] + [r for r in rows if full or r[0] >= start]
for e in sorted(events): print("%8.2f  %-7s %-20s %s" % (e[0] - rows[0][0], e[1], e[2], e[3]))
