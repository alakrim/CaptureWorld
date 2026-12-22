"""Painted light baked into vertex colours: soft occlusion where parts meet, a gentle top-to-bottom gradient.
Occlusion is traced through a voxel copy of the finished mesh, so locks, horns and shells shade the body too."""
import numpy as np
from sculpt import norm, smooth

def _sphere(n):
    i=np.arange(n)+.5; y=1-2*i/n; r=np.sqrt(1-y*y); a=i*2.39996323
    return np.stack([r*np.cos(a),y,r*np.sin(a)],1)

def occlusion(v,n,f,reach=.34,cell=None,rays=72):
    """0 = open, 1 = fully closed in"""
    lo=v.min(0); ext=(v.max(0)-lo).max(); h=cell or max(ext/120,.009); lo=lo-h*3
    dim=np.ceil((v.max(0)-lo)/h).astype(int)+4; grid=np.zeros(dim,bool)
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    cnt=np.clip((area/(h*h)*5).astype(int)+4,4,600); t=np.repeat(np.arange(len(f)),cnt); rng=np.random.default_rng(1)
    r1=np.sqrt(rng.random(len(t)))[:,None]; r2=rng.random(len(t))[:,None]
    p=a[t]*(1-r1)+b[t]*(r1*(1-r2))+c[t]*(r1*r2); idx=((p-lo)/h).astype(int); grid[idx[:,0],idx[:,1],idx[:,2]]=True
    D=_sphere(rays); steps=[h*2.6]
    while steps[-1]<reach: steps.append(steps[-1]+max(h,steps[-1]*.22))
    o=v+n*h*1.6; dots=n@D.T; wgt=np.where(dots>.2,dots,0.); hit=np.zeros((len(v),rays)); done=wgt<=0
    for s in steps:
        vi,di=np.nonzero(~done)
        if len(vi)==0: break
        q=((o[vi]+D[di]*s-lo)/h).astype(int); inside=((q>=0)&(q<dim)).all(1); q=np.clip(q,0,dim-1)
        ground=(o[vi,1]+D[di,1]*s)<0
        got=(grid[q[:,0],q[:,1],q[:,2]]&inside)|ground
        hit[vi[got],di[got]]=1-.55*min(1.,s/reach); done[vi[got],di[got]]=True
    return (hit*wgt).sum(1)/(wgt.sum(1)+1e-9)

def smooth_verts(x,v,f,times=2):
    """average over mesh neighbours, welding split vertices first so seams stay seamless"""
    _,w=np.unique(np.round(v,4),axis=0,return_inverse=True); w=w.ravel(); m=w.max()+1; e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=w[e]; e=np.concatenate([e,e[:,::-1]])
    cnt=np.bincount(w,minlength=m); y=np.bincount(w,x,m)/cnt
    for _ in range(times):
        acc=np.bincount(e[:,0],y[e[:,1]],m); deg=np.bincount(e[:,0],minlength=m); y=np.where(deg>0,y*.45+.55*acc/np.maximum(deg,1),y)
    return y[w]

def shade_of(c):
    """the colour a surface takes in shadow: deeper, more saturated, a little cool, never grey"""
    m=c.max(1,keepdims=True)+1e-6; sat=(c/m)**1.45
    return sat*m*np.array([.70,.60,.74])

def light(M,skip=("eyes",),strength=1.0,reach=.34,glowing_keeps=.65,soften=None,low_shade=1.0):
    """bake into M.c in place (call after every morph)"""
    v,n,c,uv,j,w,f=M.arrays(); n=norm(n); ao=occlusion(v,n,f,reach); ao=smooth_verts(ao,v,f,2)
    k=smooth(.10,.78,ao)*strength*(1-uv[:,0].clip(0,1)*glowing_keeps)
    if soften is not None: k=k*np.where(np.linalg.norm(c-soften,axis=1)<.12,.45,1.)
    top=v[:,1].max(); ny=n[:,1]
    out=c*(1-k[:,None])+shade_of(c)*k[:,None]
    low=(1-smooth(-.75,.35,ny))*.55+(1-smooth(0,max(top*.55,.3),v[:,1]))*.45; low*=(1-uv[:,0].clip(0,1)*.7)*low_shade
    out=out*(1-low[:,None]*.34)+shade_of(out)*low[:,None]*.34
    hi=smooth(.25,1.,ny)*(1-k); out=out+(1-out)*hi[:,None]*np.array([.13,.11,.04])
    if skip:
        ids=[M.names.index(x) for x in skip if x in M.names]; sw=(w*np.isin(j,ids)).sum(1)>.5; out[sw]=c[sw]
    out=np.clip(out,0,1); i=0
    for q in range(len(M.c)): m=len(M.c[q]); M.c[q]=out[i:i+m]; i+=m
