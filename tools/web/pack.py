#!/usr/bin/env python3
"""Turns Godot's web export (build/web) into build/play: same game, own loading page, no file above 24 MB."""
import gzip, json, pathlib, re, shutil
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[2]; S, O = R / "build/web", R / "build/play"; MAX = 24_000_000
shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); parts = {}
for name, kind, gz in [("index.wasm", "application/wasm", True), ("index.pck", "application/octet-stream", False)]:
    d = (S / name).read_bytes(); d = gzip.compress(d, 9, mtime=0) if gz else d; files = []
    for i in range(0, len(d), MAX): f = f"{name.split('.')[1]}{i // MAX}.bin"; (O / f).write_bytes(d[i:i + MAX]); files.append(f)
    parts[name] = {"files": files, "bytes": len(d), "gzip": gz, "type": kind}
for f in ["index.js", "index.audio.worklet.js", "index.audio.position.worklet.js"]: shutil.copy(S / f, O / f)
Image.open(R / "assets/title.jpg").resize((1280, 720), Image.LANCZOS).save(O / "cover.jpg", quality=80)
cfg = json.loads(re.search(r"GODOT_CONFIG = (\{.*?\});", (S / "index.html").read_text()).group(1)); cfg["ensureCrossOriginIsolationHeaders"] = False; cfg["canvasResizePolicy"] = 2
t = (R / "tools/web/index.html").read_text().replace("/*PARTS*/{}", json.dumps(parts)).replace("/*CONFIG*/{}", json.dumps(cfg)); (O / "index.html").write_text(t)
print(*(f"{f.name} {f.stat().st_size / 1e6:.1f} MB" for f in sorted(O.iterdir())), sep="\n")
