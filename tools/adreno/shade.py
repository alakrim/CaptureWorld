"""Reads the programs Mesa wrote down, has the Adreno driver compile those of the island's form, prints their cost (see shade.sh)."""
import collections, glob, os, re, subprocess, sys
src, A = sys.argv[1], sys.argv[2]; out = src + "/pairs"; os.makedirs(out); who = {}
for f in glob.glob(src + "/*.shader_test"):
    p = re.split(r"^\[(vertex|fragment) shader\]\n", open(f, errors="replace").read(), flags=re.M); d = {p[i]: re.split(r"^\[", p[i + 1], flags=re.M)[0] for i in range(1, len(p) - 1, 2)}
    if len(d) < 2: continue
    head = d["fragment"].split("precision highp")[0]; m = re.search(r"m_zz_(\w+)", d["fragment"] + d["vertex"])
    # the sun with its shadow in the first pass, and no lamp near by: what most of the picture is drawn with
    if not m or not all(k in head for k in ("BASE_PASS", "SHADOW_MODE_PCF", "DISABLE_LIGHT_OMNI")): continue
    n = os.path.basename(f).split(".")[0]; who[n] = m[1]
    for k, e in (("vertex", "vert"), ("fragment", "frag")): open("%s/%s.%s" % (out, n, e), "w").write(d[k])
P = A + "/b/src"; shim = glob.glob(P + "/**/libfreedreno_noop_drm_shim.so", recursive=True)
env = dict(os.environ, LD_LIBRARY_PATH=":".join([P + "/egl", P + "/gbm", P + "/mesa/glapi/es2api", P + "/mesa/glapi/shared-glapi", P + "/gallium/targets/dri"]), GBM_BACKENDS_PATH=P + "/gbm/backends/dri", LIBGL_DRIVERS_PATH=P + "/gallium/targets/dri",
    FD_GPU_ID=os.environ.get("CHIP", "750"), MESA_LOADER_DRIVER_OVERRIDE="msm", LD_PRELOAD=shim[0], MESA_SHADER_CACHE_DISABLE="true", GALLIUM_THREAD="0", ST_DEBUG="precompile", FD_MESA_DEBUG="shaderdb")
log = subprocess.run([A + "/cost"] + [out + "/" + n for n in who], capture_output=True, text=True, env=env).stdout; cost = collections.defaultdict(dict)
for l in log.split("\n"):
    m = re.match(r"(\d+)\t(\w+) shader: (\d+) inst, .*? (\d+) full.*?(\d+) cat5.*?(\d+) waves", l)
    if m and int(m[3]) > 1: k = cost[who[m[1]]]; k[m[2]] = max(k.get(m[2], (0,)), tuple(int(m[i]) for i in (3, 5, 4, 6)))
print("%-18s %-34s %-22s %s" % ("", "a dot: steps, look-ups, registers, groups", "a corner: steps, look-ups", "the same for the first, coarse pass"))
for n in sorted(cost):
    f, v, b = (cost[n].get(k) for k in ("FRAG", "VERT", "BVERT")); print("%-18s %-41s %-25s %s" % (n, "%6d %4d %4d %4d" % f if f else "-", "%6d %4d" % v[:2] if v else "-", "%6d %4d" % b[:2] if b else "-"))
