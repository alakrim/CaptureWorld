#!/usr/bin/env python3
"""Bakes the wardrobe to assets/people/kit.bin. Groups that have not changed come from a cache."""
import sys, pickle, time, hashlib, inspect
from concurrent.futures import ProcessPoolExecutor
from field import *
ROOT=pathlib.Path(__file__).resolve().parents[3]; OUT=ROOT/"assets"/"people"/"kit.bin"; CACHE=pathlib.Path("/tmp/folk_cache")
HERE=pathlib.Path(__file__).parent; BASE=("field.py","cloth.py","visage.py","thin.py")
def group(j):
    t=time.time(); m,g=j; ps=getattr(__import__(m),g)(); return j,ps,time.time()-t
JOBS=[("visage","pieces"),("hair","pieces"),("cold","pieces")]+[("garb",g) for g in("tops","overs","waists","legs","shoes","hands")]+([("gear",g) for g in("hats","things")] if (HERE/"gear.py").exists() else [])
def stamp(j): return hashlib.md5(b"".join((HERE/f).read_bytes() for f in(*BASE,j[0]+".py"))+j[1].encode()).hexdigest()
if __name__=="__main__":
    CACHE.mkdir(exist_ok=True); got={}; todo=[]
    for m in JOBS:
        c=CACHE/f"{m[0]}_{m[1]}_{stamp(m)}.pkl"
        if c.exists(): got[m]=pickle.loads(c.read_bytes())
        else: todo.append(m)
    with ProcessPoolExecutor(3) as ex:
        for m,ps,t in ex.map(group,todo): got[m]=ps; (CACHE/f"{m[0]}_{m[1]}_{stamp(m)}.pkl").write_bytes(pickle.dumps(ps)); print(f"{m[0]} {m[1]}: {len(ps)} pieces, {t:.0f} s")
    allp=[p for m in JOBS for p in got[m]]; ref={}
    body=march(FIG.part(),.012,2600); by={p.name:p for p in allp}; hd=by["head"].arrays(); near=[(body[0],body[1],body[2]),(hd[0],hd[4],hd[1])]
    OUT.parent.mkdir(parents=True,exist_ok=True); n,z=write(OUT,allp,lambda name: near if name!="head" else near[:1],CACHE/"written.pkl"); print(len(allp),"pieces",n,"triangles",z//1024,"KB;",*[f"{p.name}:{sum(map(len,p.f))}" for p in allp])
