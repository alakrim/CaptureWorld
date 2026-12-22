"""Reads the finished cliff models and writes how far out the stone stands, by breadth and height.
world.gd uses it to set the hands and feet of climbers on the rock that is seen. Run after build_cliffs.py."""
import json,struct,pathlib,numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[2]/"assets"
NX,NY=33,32; XS=np.linspace(-4.8,4.8,NX); YS=np.arange(NY)*.5
def triangles(path):
    b=path.read_bytes(); n=struct.unpack("<I",b[12:16])[0]; g=json.loads(b[20:20+n]); data=b[28+n:]
    def acc(i):
        a=g["accessors"][i]; v=g["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0)
        t={5126:"<f4",5125:"<u4",5123:"<u2",5121:"u1",5122:"<i2"}[a["componentType"]]; k={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]; s=v.get("byteStride",0); w=np.dtype(t).itemsize*k
        if s and s!=w: return np.stack([np.frombuffer(data,t,k,o+j*s) for j in range(a["count"])])
        return np.frombuffer(data,t,a["count"]*k,o).reshape(-1,k)
    for m in g["meshes"]:
        for p in m["primitives"]:
            v=acc(p["attributes"]["POSITION"]).astype(float); f=acc(p["indices"]).reshape(-1,3) if "indices" in p else np.arange(len(v)).reshape(-1,3); yield v[f]
def relief(path):
    out=np.full((NY,NX),-9.)
    for T in triangles(path):
        for a,b,c in T:
            lo=np.minimum(np.minimum(a,b),c); hi=np.maximum(np.maximum(a,b),c)
            i0,i1=np.searchsorted(XS,lo[0]),np.searchsorted(XS,hi[0],"right"); j0,j1=np.searchsorted(YS,lo[1]),np.searchsorted(YS,hi[1],"right")
            if i0>=i1 or j0>=j1: continue
            D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(D)<1e-9: continue
            x,y=np.meshgrid(XS[i0:i1],YS[j0:j1]); u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/D; v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/D
            z=np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6),a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]),-9.); out[j0:j1,i0:i1]=np.maximum(out[j0:j1,i0:i1],z)
    return out
def write():
    R=np.stack([relief(ROOT/f"props/cliff_{h}_{v}.glb") for h in(4,8,13) for v in(0,1)]).astype("<f4"); R.tofile(ROOT/"world/cliff_relief.bin"); return R
if __name__=="__main__":
    R=write(); print(R.shape,R.nbytes); np.set_printoptions(precision=1,linewidth=220,suppress=True); print(R[2][:18:2,::3])
