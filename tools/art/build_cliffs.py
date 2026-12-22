#!/usr/bin/env python3
"""Cliff faces: a few big worn rock masses that stand in front of the island's scarps, in three silhouettes
(buttress, broken wall, terraced slope), with a cushion of turf over the brow and here and there scree at the foot. The far version
is only a handful of big planes: one side catches the light, one falls in shade, one grassy line along the top.
 assets/props/cliff_<height>_<variant>.glb and ..._far.glb; placed by bake_world.py, painted by shaders/rock.gdshader.
Vertex colour: R soft light and occlusion, G how much grass lies on top. The face looks along +Z, the foot is y=0."""
import sys, pathlib, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from sculpt import Mesh, write_glb
OUT=pathlib.Path(__file__).parents[2]/"assets/props"

def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
class Mass:
    """a convex block of stone: the space inside a set of planes n.p <= d"""
    def __init__(m,r,x0,x1,z0,z1,h,lean=.18,worn=True,tilt=.12):
        cx=(x0+x1)/2; w=x1-x0; m.x0,m.x1,m.h=x0,x1,h; P=[]
        def plane(n,p): n=unit(n); P.append((n,float(n@np.asarray(p,float))))
        j=lambda a: r.uniform(-a,a)
        plane((0,-1,0),(cx,-1.2,0)); plane((0,0,-1),(cx,0,z0))
        plane((j(.16),lean+j(.04),1),(cx,0,z1))                                   # the broad sloping face
        s_=.10+.03*(h>10); plane((-1,s_+j(.08),j(.22)),(x0,0,z0*.3)); plane((1,s_+j(.08),j(.22)),(x1,0,z0*.3))   # tall ones taper: masses, not posts
        plane((j(tilt),1,j(.08)+.05),(cx,h,(z0+z1)/2))                            # the top, never level
        zt=z1-lean*h
        if worn:   # the weather takes the edges: the brow, the two front corners, one long oblique break
            plane((j(.2),.75,.75),(cx,h-r.uniform(.5,1.1)*min(1.3,h/6),zt))
            s=1 if r.random()<.5 else -1
            plane((s*.8,.15+j(.1),.8),(cx+s*(w/2-r.uniform(.5,1.1)),h*.5,z1-lean*h*.5))
            plane((-s*.7,.12+j(.1),.9),(cx-s*(w/2-r.uniform(.25,.6)),h*.4,z1-lean*h*.4))
        m.P=P; m.inner=np.array([cx,min(h*.4,h-1),(z0+z1)/2-lean*h*.3])
    def hull(m):
        pts=HalfspaceIntersection(np.array([[*n,-d] for n,d in m.P]),m.inner).intersections
        return pts,outward(pts,ConvexHull(pts).simplices)
    def depth(m,s): return min(d-n@s for n,d in m.P)   # >0 inside
    def front(m,x,y): return min([(d-n[0]*x-n[1]*y)/n[2] for n,d in m.P if n[2]>.2])
    def top(m,x,z): return min([(d-n[0]*x-n[2]*z)/n[1] for n,d in m.P if n[1]>.3])
def outward(pts,simplices):
    F=simplices.copy(); c=pts[np.unique(F)].mean(0)
    for k,f in enumerate(F):
        if np.cross(pts[f[1]]-pts[f[0]],pts[f[2]]-pts[f[0]])@(pts[f].mean(0)-c)<0: F[k]=f[::-1]
    return F

def refine(pts,F,longest,times):
    """split long edges, the same way from both sides, so no cracks open"""
    pts=list(pts); F=[tuple(f) for f in F]
    for _ in range(times):
        mid={}; out=[]
        def m(a,b):
            if np.linalg.norm(pts[a]-pts[b])<=longest: return None
            k=(min(a,b),max(a,b))
            if k not in mid: mid[k]=len(pts); pts.append((pts[a]+pts[b])/2)
            return mid[k]
        for a,b,c in F:
            e=[m(a,b),m(b,c),m(c,a)]; n=sum(x is not None for x in e)
            if n==0: out.append((a,b,c))
            elif n==3: ab,bc,ca=e; out+=[(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]
            else:
                v=[a,b,c]
                while not (e[0] is not None and (n==1 or e[1] is not None)): v=v[1:]+v[:1]; e=e[1:]+e[:1]
                a_,b_,c_=v
                if n==1: out+=[(a_,e[0],c_),(e[0],b_,c_)]
                else: out+=[(e[0],b_,e[1]),(a_,e[0],e[1]),(a_,e[1],c_)]
        F=out
    return np.array(pts),np.array(F)
def wobble(p,a):
    x,y,z=p[:,0],p[:,1],p[:,2]
    return a*np.c_[np.sin(y*1.3+z*.7)+np.sin(y*.55+x*.9), .5*np.sin(x*1.1+z*1.7), np.sin(x*1.6+y*.45)+np.sin(y*1.05-x*.6)]/2

def emit(M,pts,F,R,G,flat=.72):
    t=pts[F]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(fn,axis=1,keepdims=True); fn/=ar+1e-9
    vn=np.zeros_like(pts); [np.add.at(vn,F[:,i],fn*ar) for i in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
    v=t.reshape(-1,3); n=fn.repeat(3,0)*flat+vn[F].reshape(-1,3)*(1-flat); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    M.add(v,np.arange(len(v)).reshape(-1,3),n,np.c_[np.clip(R(v,n),0,1),np.clip(G(v,n),0,1),np.zeros(len(v))],np.zeros((len(v),2)),"root")

def cushion(M,r,pts,F,m,others):
    """turf lies thick and rounded on the brow and hangs over it in blades and strands. It is built from the
    rock's own top edge, so nothing floats; a mass with no flat top gets none"""
    t=pts[F]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); area=np.linalg.norm(fn,axis=1)/2; fn/=2*area[:,None]+1e-9
    top=(fn[:,1]>.82)&(t[:,:,1].mean(1)>m.h*.6)
    if area[top].sum()<1.: return
    edges={}
    for f in F[top]:
        for k in range(3): a,b,c=f[k],f[(k+1)%3],f[(k+2)%3]; edges.setdefault((min(a,b),max(a,b)),[]).append(c)
    nxt={}; norm={}
    for (a,b),cs in edges.items():
        if len(cs)!=1: continue
        d=pts[b]-pts[a]; o=unit((-d[2],0,d[0])+np.array([1e-9,0,0]))
        if o@(pts[cs[0]]-pts[a])>0: o=-o
        if o[2]<.3: continue
        mid=(pts[a]+pts[b])/2
        if any(q.depth(mid)>.3 for q in others): continue
        a,b=(a,b) if pts[a][0]<pts[b][0] else (b,a); nxt[a]=b; norm[a]=o
    ends=set(nxt.values())
    for start in [a for a in nxt if a not in ends]:
        V=[pts[start]]; O=[norm[start]]; a=start
        while a in nxt:
            b=nxt.pop(a); n=max(1,int(np.linalg.norm(pts[b]-pts[a])/.6))
            for k in range(1,n+1): V.append(pts[a]+(pts[b]-pts[a])*k/n); O.append(norm[a])
            a=b
        V=np.array(V); L=np.linalg.norm(np.diff(V,axis=0),axis=1).sum()
        if L<1.2: continue
        O=np.array(O); O=unit_rows(O+np.r_[O[:1],O[:-1]]+np.r_[O[1:],O[-1:]])
        n=len(V); T=np.array([r.uniform(.06,.12) for _ in range(n)]); T[0]*=.2; T[-1]*=.2
        w=np.ones(n); w[0]=w[-1]=.4; up=np.array([0.,1,0])
        sec=[(-.60,-.05,.74),(-.30,1.0,.98),(-.06,.55,.80),(.04,-.3,.55)]     # a low swell that ends on the edge itself
        P=np.array([[V[i]+O[i]*u*w[i]*(1.2 if i%2 else .85)+up*v*T[i] for u,v,_ in sec] for i in range(n)]); K=len(sec)
        Fq=[]
        for i in range(n-1):
            for k in range(K-1): a=i*K+k; Fq+=[(a,a+1,a+K+1),(a,a+K+1,a+K)]
        P=P.reshape(-1,3); Fq=np.array(Fq); light=np.array([q[2] for q in sec]*n)
        g=np.cross(P[Fq[:,1]]-P[Fq[:,0]],P[Fq[:,2]]-P[Fq[:,0]])
        if g[:,1].sum()<0: Fq=Fq[:,::-1]
        idx={tuple(np.round(q,4)):l for q,l in zip(P,light)}; turfy={tuple(np.round(q,4)):g_ for q,g_ in zip(P,[1.,1.,.75,0.]*n)}   # no green wall: the front is stone under hanging blades
        emit(M,P,Fq,lambda v,nn: np.array([idx[tuple(np.round(q,4))] for q in v]),lambda v,nn: np.array([turfy[tuple(np.round(q,4))] for q in v]),flat=.0)
        blades=[]; tone=[]
        def blade(a,tip,half,side,l0,l1):
            tri=[a-side*half,tip,a+side*half]; blades.extend(tri); tone.extend([l0,l1,l0]); blades.extend(tri[::-1]); tone.extend([l0,l1,l0])
        s_=0.
        while s_<L:
            acc=0.
            for i in range(n-1):
                l=np.linalg.norm(V[i+1]-V[i])
                if acc+l>=s_ or i==n-2: break
                acc+=l
            u=np.clip((s_-acc)/(l+1e-9),0,1); q=V[i]+(V[i+1]-V[i])*u; o=unit(O[i]+(O[i+1]-O[i])*u); side=unit(np.cross(up,o)); s_+=r.uniform(.06,.10)
            if any(m_.depth(q)>.1 for m_ in others): continue
            a=q+o*.08+up*.01+side*r.uniform(-.08,.08)      # over the edge: arching out, then down
            blade(a,a+o*r.uniform(.1,.28)-up*r.uniform(.04,.34 if r.random()<.9 else .65)+side*r.uniform(-.14,.14),.022,side,r.uniform(.56,.82),r.uniform(.5,.9))
            a=q-o*r.uniform(0,.14)+side*r.uniform(-.1,.1)  # and standing along it, as the meadow stands
            blade(a,a+o*r.uniform(.0,.24)+up*r.uniform(.12,.40)+side*r.uniform(-.17,.17),.021,side,r.uniform(.56,.76),r.uniform(.82,1.0))
            a=q-o*r.uniform(.1,.55)+up*.06+side*r.uniform(-.1,.1)
            blade(a,a+o*r.uniform(-.05,.14)+up*r.uniform(.08,.28)+side*r.uniform(-.14,.14),.02,side,r.uniform(.6,.8),r.uniform(.8,1.0))
        if blades:
            B=np.array(blades)
            M.add(B,np.arange(len(B)).reshape(-1,3),np.tile(unit((0,1,.35)),(len(B),1)),np.c_[np.array(tone),np.ones(len(B)),np.zeros(len(B))],np.zeros((len(B),2)),"root")
def unit_rows(v): return v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)
def scree(M,r,x,z,s):
    P=np.array([np.array([x,s*.22,z])+unit(r.normal(0,1,3))*s*np.array([1.,.66,.85])*r.uniform(.72,1.05) for _ in range(11)])
    emit(M,P,outward(P,ConvexHull(P).simplices),lambda v,n: .66+.30*np.clip(v[:,1]/s,0,1),lambda v,n: np.zeros(len(v)),flat=.8)

def layout(kind,h,r):
    """the masses of one piece; x runs along the face, +z is out of it"""
    out=[]; j=lambda a: r.uniform(-a,a)
    def add(x0,x1,z0,z1,hh,**kw): out.append(Mass(r,x0,x1,z0,z1,hh,**kw))
    if kind=="buttress":   # one prow stepping forward between two shoulders
        add(-3.0+j(.3),2.8+j(.3),-2.8,1.5,h*1.0,lean=.17)
        add(-5.2,-.8,-2.8,.6+j(.2),h*r.uniform(.91,.96),lean=.19)
        add(.8,5.2,-2.8,.5+j(.2),h*r.uniform(.93,.98),lean=.15)
        add(.4,3.6,-1.0,1.7,h*r.uniform(.34,.45),lean=.34)
    elif kind=="wall":     # two or three broad faces parted by clefts, under one brow
        cuts=[-5.2,.2+j(1.2),5.2] if h>6 else [-5.0,-1.4+j(.6),2.0+j(.5),5.0]; n=len(cuts)-1; z=[1.1,.5,.85][:n]; r.shuffle(z)
        for k in range(n): add(cuts[k]-(.15 if k else 0),cuts[k+1]+(.15 if k<n-1 else 0),-2.8,z[k]+j(.15),h*r.uniform(.94,1.0),lean=r.uniform(.12,.22))
        add(-4.8,4.8,-2.9,.05,h*.9,lean=.14,worn=False,tilt=.04)                    # stone behind the clefts
        x=r.uniform(-3.0,.8); add(x,x+r.uniform(2.4,3.4),-.2,1.75,h*r.uniform(.28,.48),lean=.36,tilt=.4)
    else:                  # terraces: sloping steps, ledges at uneven heights
        add(-4.9,.8+j(.5),-2.8,.0,h*1.0,lean=.20)
        add(-.2+j(.4),4.9,-2.9,-.2,h*.93,lean=.22)
        add(-4.6,-.9+j(.6),-1.6,1.25,h*r.uniform(.50,.62),lean=.42,tilt=.2)
        add(-1.4+j(.5),3.9,-1.8,.95,h*r.uniform(.32,.44),lean=.40,tilt=.18)
        add(1.8+j(.4),5.0,-1.8,.55,h*r.uniform(.60,.72),lean=.36,tilt=.25)
    for k in range(2):     # blocks that jut from the face: their tops are the ledges
        x=r.uniform(-3.6,1.8); w=r.uniform(1.5,2.6); hh=h*(r.uniform(.55,.72) if k else r.uniform(.2,.34)); z=min(m.front(x+w/2,hh*.7) for m in out if m.x0-.3<x+w/2<m.x1+.3)
        add(x,x+w,z-1.6,z+r.uniform(.25,.5),hh,lean=r.uniform(.08,.18),tilt=.1)
    return out

def far_shell(M,r,h,kind):
    """afar: three broad planes leaning back, turned to and from the light, under one sloping line of turf"""
    xs=np.array([-5.0,-1.6+r.uniform(-.5,.5),1.9+r.uniform(-.5,.5),5.0])
    zs=dict(buttress=(.0,1.3,1.1,-.1),wall=(.2,1.1,.3,.9),terrace=(.1,.9,1.0,.0))[kind]
    top=h*np.array([.96,1.01,.99,.95]); lean=dict(buttress=.17,wall=.17,terrace=.30)[kind]
    def tri(P,F,light,turf):
        emit(M,np.array(P,float),np.array(F),lambda v,n: light*(.80+.20*np.clip(v[:,1]/(h*.5),0,1)),lambda v,n: np.full(len(v),turf),flat=1.)
    quad=[(0,1,2),(0,2,3)]; band=max(.45,h*.085)
    for i in range(3):
        y0,y1=top[i]-band,top[i+1]-band
        a=(xs[i],-1.0,zs[i]+lean); b=(xs[i+1],-1.0,zs[i+1]+lean)
        c=(xs[i+1],y1,zs[i+1]-lean*y1); d=(xs[i],y0,zs[i]-lean*y0)
        c2=(xs[i+1],top[i+1],zs[i+1]-lean*y1+.05); d2=(xs[i],top[i],zs[i]-lean*y0+.05)
        tri([a,b,c,d],quad,1.0 if zs[i+1]>zs[i] else .70,0.)     # turned one way it reads lit, the other in shade
        tri([d,c,c2,d2],quad,1.0,1.)                             # the turf hanging over the brow
        tri([d2,c2,(xs[i+1],top[i+1],-2.9),(xs[i],top[i],-2.9)],quad,1.0,1.)
    for i,s in ((0,-1),(3,1)):
        tri([(xs[i],-1.0,zs[i]+lean),(xs[i],top[i],zs[i]-lean*top[i]),(xs[i],top[i],-2.9),(xs[i]+s*.4,-1.0,-2.9)],[(0,1,2),(0,2,3)] if s>0 else [(0,2,1),(0,3,2)],.95 if s<0 else .65,0.)

KIND={(4,0):"wall",(4,1):"terrace",(8,0):"buttress",(8,1):"wall",(13,0):"wall",(13,1):"buttress"}
def build(h,v,far):
    r=np.random.default_rng(h*10+v+3); kind=KIND[(h,v)]; M=Mesh(["root"])
    if far: far_shell(M,r,h,kind)
    else:
        masses=layout(kind,h,r)
        for k,m in enumerate(masses):
            pts,F=m.hull(); pts,F=refine(pts,F,max(1.6,h*.18),3); pts=pts+wobble(pts,.15); tint=r.uniform(.94,1.04)
            def light(p,n,m=m,tint=tint):
                s=p+n*.8; occ=np.zeros(len(p))
                for o in masses:
                    if o is not m: occ=np.maximum(occ,np.array([np.clip(.55+o.depth(q)*.8,0,1) for q in s]))
                return (1-.62*occ)*(.62+.38*np.clip(p[:,1]/min(h*.55,4.),0,1))*(.90+.10*np.clip(n[:,1]+.4,0,1))*tint
            turf=lambda p,n,m=m: ((n[:,1]>.82)&(p[:,1]>m.h*.3)).astype(float)
            emit(M,pts,F,light,turf,flat=.9)
            if m.h>h*.5 and not (kind=="wall" and k==len(masses)-2): cushion(M,r,pts,F,m,[o for o in masses if o is not m])
        for i in range(4 if v==0 else 1):          # fallen stone here and there, not along every foot
            x=r.uniform(-4.3,4.3); front=max([m.front(x,.3) for m in masses if m.x0-.3<x<m.x1+.3] or [0.])
            scree(M,r,x,front+r.uniform(-.1,.5),r.uniform(.28,.6) if i>0 else r.uniform(.6,min(.95,.45+h*.06)))
    write_glb(OUT/f"cliff_{h}_{v}{'_far' if far else ''}.glb",M); return sum(len(f) for f in M.f) if isinstance(M.f,list) else len(M.f)
XS=np.linspace(-4.8,4.8,17)
def footprint(h,v):
    """how far out the stone reaches at walking height, across the face: world.gd stops people there"""
    r=np.random.default_rng(h*10+v+3); out=np.full(len(XS),-9.)
    for m in layout(KIND[(h,v)],h,r):
        for i,x in enumerate(XS):
            y=np.array([.5,1.0,1.5])
            zs=[m.front(x,q) for q in y]; inside=[z for z,q in zip(zs,y) if m.depth(np.array([x,q,z-.05]))>-.02]
            if inside: out[i]=max(out[i],max(inside))
    return out
if __name__=="__main__":
    np.array([footprint(h,v) for h in(4,8,13) for v in(0,1)],"<f4").tofile(OUT.parent/"world/cliff_front.bin")
    print({f"{h}_{v}{'_far' if far else ''}":build(h,v,far) for h in(4,8,13) for v in(0,1) for far in(False,True)})
