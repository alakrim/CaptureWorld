"""Broad curved locks, leaves and plumes: overlapping shapes with volume, root-to-tip colour, readable from far."""
import numpy as np
from sculpt import V, norm, mix

def bezier(P,t):
    a,b,c,d=P; u=1-t
    return a*u**3+b*3*u*u*t+c*3*u*t*t+d*t**3, (b-a)*3*u*u+(c-b)*6*u*t+(d-c)*3*t*t

PROF=dict(flame=[(0,.55),(.18,.93),(.4,1.0),(.62,.78),(.82,.42),(1,0)],
          leaf=[(0,.16),(.16,.7),(.38,1.0),(.6,.82),(.8,.42),(1,0)],
          fur=[(0,.7),(.25,1.0),(.5,.85),(.75,.52),(1,0)],
          petal=[(0,.34),(.28,.86),(.58,1.0),(.84,.74),(1,0)],
          scallop=[(0,.5),(.35,1.0),(.66,.98),(.86,.74),(1,0)],
          feather=[(0,.45),(.2,.9),(.45,1.0),(.7,.9),(.9,.55),(1,0)])

def grad3(stops,t):
    a,b,c=stops
    return mix(a,b,min(1,t/.5)) if t<.5 else mix(b,c,(t-.5)/.5)

def weigh(bone,p):
    return bone(p) if callable(bone) else bone

def lock(M,P,W,up,bone,stops,glow=0,flut=0,kind="flame",rings=6,th=.34,twist=0.,line=None):
    """line: (weight at the root, weight at the tip) of the outline"""
    """P: four bezier points root..tip, W: half width, up: the side facing away from the body.
    bone: name, {name:weight} or f(point)->either. stops: root, middle, tip colours."""
    P=[np.asarray(p,float) for p in P]; prof=PROF[kind]; xs,ys=zip(*prof); up=norm(up)
    ts=np.linspace(0,1,rings); verts=[];nrm=[];col=[];uv=[];bw=[];a_=[]
    leaf=kind=="leaf"
    for i,t in enumerate(ts[:-1]):
        c,d=bezier(P,t); d=norm(d); u=up-d*np.dot(up,d); u=norm(u if np.linalg.norm(u)>.05 else np.cross(d,V(1,0,0))); r=norm(np.cross(d,u))
        if twist: a=twist*t; u,r=u*np.cos(a)+r*np.sin(a),r*np.cos(a)-u*np.sin(a)
        w=W*np.interp(t,xs,ys); base=grad3(stops,t**.72 if leaf else t)
        # a leaf is a gently cupped blade with a lit midrib; its normals stay calm so that it shades as one smooth form
        if leaf: ring=((-1,.20,.90),(-.5,.05,1.0),(0,.13,1.16),(.5,.05,1.0),(1,.20,.95),(0,-.14,.86))
        else: ring=((-1,0,.93),(0,th,1.09),(1,0,.97),(0,-th*.55,.8))
        for x,y,shade in ring:
            p=c+r*w*x+u*w*y; verts.append(p); nrm.append(norm(u*(-.2 if y<0 else 1.0)+r*(-x*.22 if y>=0 else x*.8)) if leaf else norm(r*x*.75+u*(1.0 if y>0 else -.6 if y<0 else .35)))
            col.append(np.clip(base*shade,0,1)); uv.append((glow*max(0,t-.25)/.75,flut*t*t)); bw.append(weigh(bone,p)); a_.append(1. if line is None else line[0]+(line[1]-line[0])*t)
    tip,d=bezier(P,1.); verts.append(tip); nrm.append(norm(norm(d)+up*.5)); col.append(np.asarray(stops[2])); uv.append((glow,flut)); bw.append(weigh(bone,tip)); a_.append(1. if line is None else line[1])
    F=[]; n=rings-1; m=6 if leaf else 4
    for i in range(n-1):
        for k in range(m):
            a,b=i*m+k,i*m+(k+1)%m; F+=[(a,b,a+m),(b,b+m,a+m)]
    for k in range(m): F.append(((n-1)*m+k,(n-1)*m+(k+1)%m,n*m))
    if leaf:   # a thin cupped blade: wind the whole closed shell one way (averaged normals cannot tell its sides apart)
        P_=np.array(verts); T=np.array(F); c=P_[T].mean(1); mid=P_[:n*m].reshape(n,m,3).mean(1); k=np.minimum(T.min(1)//m,n-1)
        if np.einsum("ij,ij->i",np.cross(P_[T[:,1]]-P_[T[:,0]],P_[T[:,2]]-P_[T[:,0]]),c-mid[k]).sum()<0: T=T[:,::-1]
        return add(M,verts,T,nrm,col,uv,bw,a_,False)
    add(M,verts,F,nrm,col,uv,bw,a_)

def add(M,verts,F,nrm,col,uv,bw,line=1.0,orient=True):
    """like Mesh.add but with per-vertex bone weights"""
    verts=np.array(verts); nrm=np.array(nrm); F=np.array(F); w=np.zeros((len(verts),len(M.names)))
    for i,b in enumerate(bw):
        if isinstance(b,str): w[i,M.names.index(b)]=1
        else:
            for k,x in b.items(): w[i,M.names.index(k)]+=x
    M.add(verts,M._orient(verts,F,nrm) if orient else F,nrm,np.array(col),np.array(uv),w=w,line=np.asarray(line))

def hug(s,p,need):
    """push a control point out of the body so a lock lies on the skin instead of diving into it"""
    p=np.asarray(p,float)
    for _ in range(3):
        d=float(s.sdf(p[None])[0])
        if d>=need: break
        p=p+s.grad(p[None])[0]*(need-d)
    return p

def swept(s,M,base,dirn,flow,L,W,bone,stops,lift=.28,flick=.22,side=0.,**kw):
    """an S-curved lock rooted on the skin at `base` (outward normal dirn), sweeping along `flow`"""
    n=norm(dirn); f=np.asarray(flow,float); f=norm(f-n*min(0.,np.dot(f,n))); r=norm(np.cross(f,n))
    p0=base-n*min(.03,W*.35)
    p1=hug(s,p0+norm(f*.7+n*.75)*L*lift*1.45,W*.30)
    p2=hug(s,p0+f*L*.70+n*L*.06+r*L*side,W*.34)
    p3=hug(s,p0+f*L*.98+n*L*flick+V(0,L*flick*.45,0)-r*L*side*.6,W*.22)
    lock(M,(p0,p1,p2,p3),W,n,bone,stops,**kw)

def catmull(pts,n=40):
    pts=[np.asarray(p,float) for p in pts]; P=[2*pts[0]-pts[1]]+pts+[2*pts[-1]-pts[-2]]; out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(pts[-1]); return np.array(out)

class Spine:
    def __init__(s,pts):
        s.q=catmull(pts,16); s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.q,axis=0),axis=1))]
    def at(s,u):
        x=u*s.L[-1]; return np.array([np.interp(x,s.L,s.q[:,k]) for k in range(3)])
    def tan(s,u): return norm(s.at(min(1,u+.03))-s.at(max(0,u-.03)))

def chain_weights(T,names):
    """skin a tail decoration to the tail chain: T = joint points, names[i] drives segment i"""
    T=[np.asarray(p,float) for p in T]
    def f(p):
        best=None
        for i in range(len(T)-1):
            ab=T[i+1]-T[i]; t=np.dot(p-T[i],ab)/(np.dot(ab,ab)+1e-9); c=T[i]+ab*np.clip(t,0,1); d=np.linalg.norm(p-c)
            if best is None or d<best[0]: best=(d,i,t)
        _,i,t=best; a=names[i]
        if t<.25 and i>0 and names[i-1]!=a: x=.5-t*2; return {a:1-x,names[i-1]:x}
        if t>.75 and i<len(names)-1 and names[i+1]!=a: x=(t-.75)*2; return {a:1-x,names[i+1]:x}
        return a
    return f

def plume(M,pts,rads,bone,stops,glow=0,flut=0,sides=8,rings=12,twist=1.3,groove=.14,streak=0.):
    """one soft, fluted flame-or-fur volume along a curve: the heart of a big tail"""
    sp=Spine(pts); verts=[];nrm=[];col=[];uv=[];bw=[]; ref=V(1,0,0)
    ru=np.linspace(0,1,len(rads))
    for i in range(rings):
        u=i/rings; c=sp.at(u); T=sp.tan(u); a=norm(np.cross(T,ref)); b=np.cross(T,a); rr=np.interp(u,ru,rads)
        for k in range(sides):
            q=2*np.pi*k/sides+twist*u; o=a*np.cos(q)+b*np.sin(q); g=1+groove*(1 if k%2==0 else -1)
            p=c+o*rr*g; verts.append(p); nrm.append(o); tt=u+(.07 if k%2 else -.05)
            cc=grad3(stops,float(np.clip(tt,0,1))**1.25)*(1.04 if k%2==0 else .9)
            if streak and k%4==0: cc=mix(cc,stops[2],streak*np.sin(np.pi*min(1,u*1.15)))
            col.append(np.clip(cc,0,1)); uv.append((glow*max(0,u-.3)/.7,flut*u*u)); bw.append(weigh(bone,p))
    tip=sp.at(1.); verts.append(tip); nrm.append(sp.tan(1.)); col.append(np.asarray(stops[2])); uv.append((glow,flut)); bw.append(weigh(bone,tip))
    F=[]
    for i in range(rings-1):
        for k in range(sides):
            a_,b_=i*sides+k,i*sides+(k+1)%sides; F+=[(a_,b_,a_+sides),(b_,b_+sides,a_+sides)]
    for k in range(sides): F.append(((rings-1)*sides+k,(rings-1)*sides+(k+1)%sides,rings*sides))
    add(M,verts,F,nrm,col,uv,bw)
    return sp
