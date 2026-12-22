#!/usr/bin/env python3
"""Cliff faces: hewn stone pillars that stand in front of the island's scarps.
 assets/props/cliff_<height>_<variant>.glb and ..._far.glb; placed by bake_world.py, painted by shaders/rock.gdshader.
Vertex colour: R soft light and occlusion, G how much grass may lie on top. The face looks along +Z, the foot is y=0."""
import sys, pathlib, numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from sculpt import Mesh, write_glb
OUT=pathlib.Path(__file__).parents[2]/"assets/props"; W=8.0
def pillar(r,x,z,w,d,h,far,lean):
    """one block: a chiselled column with ledges, chamfered edges and a gently tilted top"""
    n=4 if far else 8; a=np.linspace(0,2*np.pi,n,endpoint=False)+np.pi/n+r.uniform(-.10,.10,n); p=np.c_[np.cos(a),np.sin(a)]; p=np.sign(p)*np.abs(p)**.62; p*=np.array([w,d])/2/np.abs(p).max(0); p*=r.uniform(.90,1.06,(n,1)); q0=r.uniform(-.55,.55)*(0 if far else 1); p=p@np.array([[np.cos(q0),-np.sin(q0)],[np.sin(q0),np.cos(q0)]])
    lv=[0.,1.] if far else sorted({0.,1.,*np.round(r.uniform(.22,.86,max(1,int(h/3.4))),2)}); tilt=r.uniform(-.16,.16,2); V=[];T=[];rows=[]; off=np.zeros(2); sc=1.
    for k,t in enumerate(lv):
        here=lambda s,y,o:np.c_[x+p[:,0]*s+o[0]+lean[0]*y/h, np.full(n,y), z+p[:,1]*s+o[1]+lean[1]*y/h]
        if far: q=here(1.,t*h,off); q[:,1]+=(p@tilt)*.5*k; rows.append(q)
        elif k==len(lv)-1:                                  # top with a worn edge
            y=h-.26; q=here(sc,y,off); q[:,1]+=(p@tilt)*.5; rows.append(q); q=here(sc-.16*min(1,1.2/min(w,d)),h,off); q[:,1]+=(p@tilt)*.5; rows.append(q)
        else:
            rows.append(here(sc*(1.06 if k==0 else 1.),t*h,off))
            if k: new=sc*r.uniform(.86,.99); o2=off+r.uniform(-.10,.10,2)-np.array([0,.05]); rows.append(here((sc+new)/2,t*h+.16,(off+o2)/2)); sc=new; off=o2
    R=len(rows); P=np.concatenate(rows+[rows[-1].mean(0,keepdims=True)]); F=[]
    for k in range(R-1):
        for i in range(n): j=(i+1)%n; a0,b0,a1,b1=k*n+i,k*n+j,(k+1)*n+i,(k+1)*n+j; F+=[[a0,a1,b1],[a0,b1,b0]]
    c=R*n; F+=[[(R-1)*n+i,c,(R-1)*n+(i+1)%n] for i in range(n)]
    return P,np.array(F)
def build(h,seed,far):
    r=np.random.default_rng(seed); parts=[]; x=-W/2-.3
    while x<W/2: w=r.uniform(1.9,4.4); parts.append([x+w/2,r.uniform(-1.3,.9),w*1.12,r.uniform(3.0,4.2),h*r.choice([1.,.96,.86,.70],p=[.4,.25,.2,.15]),np.array([r.uniform(-.35,.35),-r.uniform(.05,.12)*h])]); x+=w*.93
    for _ in range(1 if far else 2): w=r.uniform(2.0,3.4); parts.append([r.uniform(-W/2+.6,W/2-.6),r.uniform(1.2,2.0),w,r.uniform(2.0,2.8),h*r.uniform(.22,.55),np.array([r.uniform(-.2,.2),-.05*h])])
    if not far:
        for _ in range(4): w=r.uniform(.7,1.7); parts.append([r.uniform(-W/2,W/2),r.uniform(2.2,3.3),w,w*r.uniform(.8,1.1),r.uniform(.5,1.4),np.zeros(2)])
    M=Mesh(["root"]); B=np.array([[q[0],q[1],q[2],q[3],q[4]] for q in parts])
    for k,q in enumerate(parts):
        P,F=pillar(np.random.default_rng(seed*100+k),*q[:5],far,q[5]); P[:,1]-=.6*(P[:,1]<.01)*(1 if far else 1)
        t=P[F]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(fn,axis=1,keepdims=True); fn/=ar+1e-9
        if (fn*(t.mean(1)-P.mean(0))).sum(1).mean()<0: F=F[:,::-1]; fn=-fn; t=P[F]
        vn=np.zeros_like(P); [np.add.at(vn,F[:,i],fn*ar) for i in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
        v=t.reshape(-1,3); n=fn.repeat(3,0)*.72+vn[F].reshape(-1,3)*.28; n/=np.linalg.norm(n,axis=1,keepdims=True)
        s=v+n*.75; occ=np.zeros(len(v))                       # how deep a point sits between its neighbours
        for j,b in enumerate(B):
            if j!=k: e=np.maximum(np.abs(s[:,0]-b[0])-b[2]/2,np.abs(s[:,2]-b[1])-b[3]/2); occ=np.maximum(occ,np.clip(.42-e*.9,0,1)*(s[:,1]<b[4]+.15))
        lit=(1-.74*occ)*(.66+.34*np.clip(v[:,1]/min(h*.55,4.),0,1))*(.88+.12*np.clip(n[:,1]+.3,0,1)); lit*=np.random.default_rng(seed*7+k).uniform(.90,1.06)
        M.add(v,np.arange(len(v)).reshape(-1,3),n,np.c_[lit.clip(0,1),np.maximum(np.clip((n[:,1]-.55)*3,0,1)*(v[:,1]>q[4]*.8),.52*(v[:,1]>q[4]-.45)),np.zeros(len(v))],np.zeros((len(v),2)),"root")
    write_glb(OUT/f"cliff_{h}_{seed%10}{'_far' if far else ''}.glb",M); return sum(len(f) for f in M.f) if isinstance(M.f,list) else len(M.f)
if __name__=="__main__":
    print({f"{h}_{v}{'_far' if far else ''}":build(h,h*10+v,far) for h in(4,8,13) for v in(0,1) for far in(False,True)})
