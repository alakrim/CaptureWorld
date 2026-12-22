"""Reads the finished cliff models and writes how far out the stone stands, by breadth and height, and how high their
turf and ledges are, by breadth and depth. world.gd uses the first to set the hands and feet of climbers on the rock that
is seen and the second to let people stand on it. Run after build_cliffs.py."""
import json,struct,pathlib,numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[2]/"assets"
NX,NY,NZ=33,32,20; XS=np.linspace(-4.8,4.8,NX); YS=np.arange(NY)*.5; ZS=np.arange(NZ)*.5-6.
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
def raster(path,U,W,iu,iw,ih,keep=None):
    """the highest value of axis ih over a grid of the axes iu and iw"""
    out=np.full((len(W),len(U)),-9.)
    for T in triangles(path):
        if keep is not None: T=T[keep(T)]
        for a,b,c in T[:,:,[iu,iw,ih]]:
            lo=np.minimum(np.minimum(a,b),c); hi=np.maximum(np.maximum(a,b),c)
            i0,i1=np.searchsorted(U,lo[0]),np.searchsorted(U,hi[0],"right"); j0,j1=np.searchsorted(W,lo[1]),np.searchsorted(W,hi[1],"right")
            if i0>=i1 or j0>=j1: continue
            D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(D)<1e-9: continue
            x,y=np.meshgrid(U[i0:i1],W[j0:j1]); u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/D; v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/D
            z=np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6),a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]),-9.); out[j0:j1,i0:i1]=np.maximum(out[j0:j1,i0:i1],z)
    return out
def level(T):
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); return np.abs(n[:,1])>.55*(np.linalg.norm(n,axis=1)+1e-12)
def relief(path): return raster(path,XS,YS,0,1,2)
def tops(path): return raster(path,XS,ZS,0,2,1,level)
def write():
    L=[ROOT/f"props/cliff_{h}_{v}.glb" for h in(4,8,13) for v in(0,1)]
    R=np.stack([relief(p) for p in L]).astype("<f4"); R.tofile(ROOT/"world/cliff_relief.bin"); T=np.stack([tops(p) for p in L]).astype("<f4"); T.tofile(ROOT/"world/cliff_tops.bin"); return R,T
if __name__=="__main__":
    R,T=write(); print(R.shape,T.shape); np.set_printoptions(precision=1,linewidth=220,suppress=True); print(R[2][:18:2,::3]); print(T[2][:,::3])
