"""Bakes assets/props/lm_*.glb (the landmarks and their moving parts). python3 tools/art/build_land.py [name ...]"""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from prop_kit import PMesh, write_prop, bake_ao
from build_props import OUT
import prop_land as L

def run(n):
    far=n.endswith("_far"); base=n[:-4] if far else n; M=PMesh()
    (L.BUILD.get(base) or L.PARTS[base])(M,np.random.default_rng(sum(map(ord,base))),far)
    if base in L.BUILD and not far: bake_ao(M,.55,1.4,.35)
    write_prop(OUT/f"lm_{n}.glb",M); return n,M.tris()
if __name__=="__main__":
    names=sys.argv[1:] or [n+s for n in L.BUILD for s in ("","_far")]+list(L.PARTS)
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(run,names)])
