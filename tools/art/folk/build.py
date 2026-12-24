#!/usr/bin/env python3
"""Bakes the wardrobe to assets/people/kit.bin. Usage: build.py [part of a name ...] rebuilds only those pieces; the rest comes from the cache."""
import sys, pickle, time, hashlib, inspect
from concurrent.futures import ProcessPoolExecutor
from field import *
ROOT=pathlib.Path(__file__).resolve().parents[3]; OUT=ROOT/"assets"/"people"/"kit.bin"; CACHE=pathlib.Path("/tmp/folk_cache")
def group(m): 
    t=time.time(); mod=__import__(m); ps=mod.pieces(); return m,ps,time.time()-t
MODS=["visage"]+[m for m in("hair","garb","gear") if (pathlib.Path(__file__).parent/(m+".py")).exists()]
def stamp(m): d=pathlib.Path(__file__).parent; return hashlib.md5(b"".join((d/f).read_bytes() for f in("field.py",m+".py"))+(d/"visage.py").read_bytes()).hexdigest()
if __name__=="__main__":
    CACHE.mkdir(exist_ok=True); got={}; todo=[]
    for m in MODS:
        c=CACHE/f"{m}_{stamp(m)}.pkl"
        if c.exists(): got[m]=pickle.loads(c.read_bytes())
        else: todo.append(m)
    with ProcessPoolExecutor(3) as ex:
        for m,ps,t in ex.map(group,todo): got[m]=ps; (CACHE/f"{m}_{stamp(m)}.pkl").write_bytes(pickle.dumps(ps)); print(f"{m}: {len(ps)} pieces, {t:.0f} s")
    allp=[p for m in MODS for p in got[m]]; ref={}
    body=march(FIG.part(),.012,2600); by={p.name:p for p in allp}; hd=by["head"].arrays(); near=[(body[0],body[1],body[2]),(hd[0],hd[4],hd[1])]
    OUT.parent.mkdir(parents=True,exist_ok=True); n,z=write(OUT,allp,lambda name: near if name!="head" else near[:1]); print(len(allp),"pieces",n,"triangles",z//1024,"KB;",*[f"{p.name}:{sum(map(len,p.f))}" for p in allp])
