"""Takes out triangles nothing outside can ever see (walls inside walls, tiles under another roof)."""
import numpy as np
from sculpt import norm

def prune(M,dirs=160,low=-.6):
    """a face stays if, from any of four points on it, some ray on its lit side gets away.
    low = how steeply downward an eye may still look along such a ray"""
    v=np.concatenate(M.v); f=np.concatenate(M.f); nv=np.concatenate(M.n)
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; e1,e2=b-a,c-a
    fn=np.cross(e1,e2); fn=norm(fn); fn=np.where((np.sum(fn*nv[f[:,0]],1)<0)[:,None],-fn,fn)
    i=np.arange(dirs)+.5; y=1-2*i/dirs; r=np.sqrt(1-y*y); t=i*2.39996
    D=np.c_[np.cos(t)*r,y,np.sin(t)*r]; D=D[D[:,1]>low]
    bary=np.array(((1/3,1/3,1/3),(.9,.05,.05),(.05,.9,.05),(.05,.05,.9)))
    keep=np.zeros(len(f),bool)
    for k in range(len(f)):
        dk=D[D@fn[k]>.04]; dk=dk[np.argsort(-(dk@fn[k]+.6*dk[:,1]))]
        P=bary@np.array((a[k],b[k],c[k]))+fn[k]*.004
        s,step=0,2
        while s<len(dk):
            d=np.repeat(dk[s:s+step],len(P),0); s+=step; step=16; o=np.tile(P,(len(d)//len(P),1))
            p=np.cross(d[:,None,:],e2[None]); det=np.einsum("rtk,tk->rt",p,e1)
            flat=np.abs(det)<=1e-5*np.linalg.norm(p,axis=2)*np.linalg.norm(e1,axis=1); det=np.where(flat,1.,det)      # a ray along a face does not hit it
            tv=o[:,None,:]-a[None]; u=np.einsum("rtk,rtk->rt",tv,p)/det
            q=np.cross(tv,e1[None]); w=np.einsum("rk,rtk->rt",d,q)/det; dist=np.einsum("rtk,tk->rt",q,e2)/det
            hit=(u>-1e-4)&(w>-1e-4)&(u+w<1+1e-4)&(dist>1e-4)
            hit[:,k]=False; hit&=~flat&(d@fn.T>0)      # a face covers only what lies behind it: from its back it is not drawn
            below=(d[:,1]<0)&(o[:,1]>0)&(o[:,1]+d[:,1]*3.<0)   # would end in the ground close by
            if (~(hit.any(1)|below)).any(): keep[k]=True; break
    n=0
    for j in range(len(M.f)):
        m=len(M.f[j]); q=keep[n:n+m]; n+=m
        M.f[j]=M.f[j][q]; M.two[j]=M.two[j][q]
    return int((~keep).sum())
