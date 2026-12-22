"""Rocks as stacked, worn blocks: big planes with soft chamfered edges, the gaps between blocks reading as
strata and cracks. rock_a/b/c carry only neutral light and occlusion in their vertex colours (the game's
rock shader gives them stone, grass and snow); the ore knob keeps its own colours."""
import numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *

COVER=(0.,-1.)   # UV2 for moss and tufts: tinted by the land in the shader
def _rot(yaw,pitch,roll):
    cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch),np.cos(roll),np.sin(roll)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])

def polyhedron(half,rng,cuts=3,jit=.13):
    """convex block: a skewed box with a few corners and edges knocked off -> (planes, faces[(normal,corner points)])"""
    half=np.asarray(half,float); planes=[]
    for ax in range(3):
        for sg in (-1,1):
            n=np.zeros(3); n[ax]=sg; n=norm(n+rng.normal(0,jit,3)); planes.append((n,abs(n[ax])*half[ax]*rng.uniform(.9,1.08)))
    for _ in range(cuts):
        n=norm(rng.choice([-1,1],3)*rng.uniform(.3,1,3)); n[1]=abs(n[1]) if rng.random()<.75 else n[1]
        planes.append((n,np.dot(np.abs(n),half)*rng.uniform(.72,.86)))
    hs=np.array([np.r_[n,-d] for n,d in planes]); pts=HalfspaceIntersection(hs,np.zeros(3)).intersections
    faces=[]
    for n,d in planes:
        on=pts[np.abs(pts@n-d)<1e-6]
        if len(on)<3: continue
        _,ix=np.unique(on.round(4),axis=0,return_index=True); on=on[ix]
        if len(on)<3: continue
        c=on.mean(0); a=norm(on[0]-c); b=np.cross(n,a); on=on[np.argsort(np.arctan2((on-c)@b,(on-c)@a))]
        faces.append((n,on))
    return faces

def block(M,c,half,rng,col,yaw=0,pitch=0,roll=0,bevel=.16,cuts=3,moss=0.,paint=(-.55,.5),jit=.13,soft=True):
    """col(pos,normal)->rgb. moss>0 lays a ragged green lid on the faces that look up. returns top edge points"""
    R=_rot(yaw,pitch,roll); c=np.asarray(c,float); faces=polyhedron(half,rng,cuts,jit); b=bevel*min(half)
    P=[];N=[];edges=[]
    for n,on in faces:
        mid=on.mean(0)
        for p in (on if soft else on):
            d=mid-p; l=np.linalg.norm(d); P.append(p+d*(min(b/(l+1e-9),.4) if soft else 0)); N.append(n)
    P=np.array(P); N=np.array(N)
    hull=ConvexHull(P,qhull_options="QJ" if len(P)<8 else "Qt"); F=hull.simplices.copy()
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,hull.equations[:,:3])<0; F[bad]=F[bad][:,::-1]
    wp=P@R.T+c; wn=N@R.T
    tone=rng.uniform(.91,1.07)
    M.paint=paint
    M.add(wp,F,wn,np.clip([col(p,n)*tone for p,n in zip(wp,wn)],0,1),(0,0)); M.paint=(0,0)
    for n,on in faces:
        nn=R@n
        if nn[1]<.62: continue
        w=on@R.T+c; mid=w.mean(0)
        edges+=[(p,nn) for p in w]
        if moss and rng.random()<moss:
            ring=[];
            for i in range(len(w)):
                for t in (0,.5):
                    q=mix(w[i],w[(i+1)%len(w)],t); q=mix(q,mid,rng.uniform(-.02,.16))
                    ring.append(q+nn*b*.25+V(0,-rng.uniform(0,.14)*min(half)*(1 if rng.random()<.6 else 0),0))
            centre=mid+nn*min(half)*.16
            k=len(ring); Q=np.array(ring+[centre]); g0,g1=hexc("#47662a"),hexc("#728f36")
            cols=[mix(g0,g1,rng.uniform(0,.55)) for _ in ring]+[mix(g0,g1,.9)]
            qn=[norm(nn+norm(q-mid)*.55) for q in ring]+[nn]
            Fm=np.array([(k,i,(i+1)%k) for i in range(k)]); M.add(Q,M._orient(Q,Fm,np.array(qn)),qn,cols,(0,0),uv2=COVER)
    return edges

def stone(lo="#5d6072",mid="#908c84",hi="#c6bfa8",h=3.,warm="#a89c84"):
    lo,mid,hi,warm=map(hexc,(lo,mid,hi,warm))
    def col(p,n):
        t=n[1]; q=mix(mid,hi,smooth(.05,.85,t)) if t>0 else mix(mid,lo,smooth(0,-.7,t))
        q=mix(q,warm,smooth(.1,.9,n[0]*.7-n[2]*.3)*.35)
        band=np.sin(p[1]*5.3+np.sin(p[0]*1.7+p[2]*2.1)*1.3)
        return q*(1+.045*band)*(.86+.18*smooth(-.1,h,p[1]))
    return col

def blades(M,base,rng,n,L,spread=.1,c0="#47682a",c1="#a9bf4c",w=.028,ground=False):
    for i in range(n):
        a=rng.uniform(0,6.3); o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); b=np.asarray(base)+o*rng.uniform(0,spread); l=L*rng.uniform(.6,1.2)
        tip=b+o*l*rng.uniform(.25,.7)+V(0,l,0); m=mix(b,tip,.55)+V(0,l*.12,0)-o*l*.08
        P=np.array([b-s*w,b+s*w,m+s*w*.7,m-s*w*.7,tip]); N=[norm(V(o[0]*.3,1,o[2]*.3))]*5; C=[hexc(c0),hexc(c0),mix(hexc(c0),hexc(c1),.6),mix(hexc(c0),hexc(c1),.6),hexc(c1)]
        F=np.array([(0,1,2),(0,2,3),(3,2,4)]); F=np.vstack([F,F[:,::-1]]); M.add(P,F,N,C,np.array([(0,0),(0,0),(0,.25),(0,.25),(0,.55)]),occ=.1,uv2=COVER if ground else (0,0))

def skirt(M,rng,rx,rz,n,L):
    """grass around the foot"""
    for i in range(n):
        a=i*2*np.pi/n+rng.uniform(-.4,.4); blades(M,V(np.cos(a)*rx*rng.uniform(.92,1.08),-.04,np.sin(a)*rz*rng.uniform(.92,1.08)),rng,3,L*rng.uniform(.7,1.2),.12,ground=True)

def crest(M,rng,edges,n,L):
    if not edges: return
    for i in rng.choice(len(edges),min(n,len(edges)),replace=False):
        p,nn=edges[i]; blades(M,p-nn*.03,rng,2,L,.07,ground=True)

def light(h):
    """white = fully lit; a soft fall towards the foot and the undersides, faintly warm"""
    def col(p,n):
        v=.86+.12*smooth(.1,.9,n[1])-.20*smooth(0,-.7,n[1])
        v*=.84+.16*smooth(-.1,h*.8,p[1])
        v*=1+.025*np.sin(p[1]*5.3+np.sin(p[0]*1.7+p[2]*2.1)*1.3)
        return v*np.array([1.,.985,.955])
    return col

def build(M,rng,blocks,h,coarse,foot=()):
    """blocks: (centre, half size, yaw, pitch, roll). foot: (angle, distance, size) of fallen stones"""
    col=light(h)
    for b in blocks:
        c,half=b[0],b[1]; yaw,pitch,roll=(b[2:5] if len(b)>2 else (0,0,0))
        block(M,V(*c),half,rng,col,yaw,pitch,roll,cuts=1 if coarse else 2,soft=not coarse,paint=(0,0),bevel=.2)
    if not coarse:
        for a,d,r in foot:
            block(M,V(np.cos(a)*d[0],r*.35,np.sin(a)*d[1]),(r,r*.68,r*.85),rng,col,rng.uniform(0,3),rng.uniform(-.15,.15),rng.uniform(-.2,.2),cuts=1,paint=(0,0),bevel=.24)

def rock_a(M,rng,coarse=False):
    g=np.random.default_rng(3)
    build(M,g,[((-.14,.16,0),(.74,.46,.62),.3,.04,-.07),((.6,.08,.3),(.44,.34,.4),-.5,0,.14),((.34,.02,-.46),(.36,.25,.3),.9,.1,0),((-.18,.6,-.04),(.46,.2,.38),-.2,-.08,.07)],
          1.,coarse,[(2.6,(.95,.75),.18),(3.7,(.9,.7),.12),(.9,(.95,.8),.14),(5.4,(.9,.72),.1)])
def rock_b(M,rng,coarse=False):
    g=np.random.default_rng(8)
    build(M,g,[((-.08,.2,0),(1.08,.56,.86),.2,0,0),((.08,.98,-.04),(.92,.34,.78),-.12,.03,.07),((-.06,1.52,.0),(.7,.3,.6),.28,-.05,-.08),((-.18,1.98,.04),(.46,.24,.42),-.3,.08,.1),
                ((-1.04,.18,.44),(.54,.52,.5),.8,0,-.14),((.9,.3,-.35),(.42,.72,.42),.5,-.05,.14),((-.66,.55,-.45),(.4,.62,.38),1.1,0,-.09)],
          2.3,coarse,[(1.0,(1.3,1.05),.3),(1.6,(1.2,1.15),.16),(3.9,(1.3,1.0),.2),(5.7,(1.45,1.0),.25)])
def rock_c(M,rng,coarse=False):
    g=np.random.default_rng(21); bl=[]
    # columns of stacked slabs: the joints are the strata, the seams between columns the cracks
    for x,z,w,d,hs,yaw in ((-.55,.1,1.1,1.18,(1.7,1.25,.75,.7),.12),(.95,-.15,.92,1.05,(1.3,1.3,.85),-.2),(-1.85,-.4,.76,.86,(1.1,.6,.4),.4),(1.95,.5,.74,.82,(1.05,.65),.6),
                        (.35,1.05,.86,.66,(1.35,),-.45),(-1.3,.95,.72,.62,(.8,),.8),(.1,-1.05,1.0,.62,(1.6,1.0,.6),.05),(1.45,-1.0,.62,.56,(.9,),-.7)):
        y=-.9
        for i,t in enumerate(hs):
            k=1-.08*i
            t*=.8; bl.append(((x+g.uniform(-.15,.15),y+t*.9,z+g.uniform(-.15,.15)),(w*k*g.uniform(.92,1.1),t*.95,d*k*g.uniform(.92,1.1)),yaw+g.uniform(-.2,.2),g.uniform(-.05,.05),g.uniform(-.06,.06)))
            y+=t*1.82
    build(M,g,bl,6.,coarse,[(.6,(2.8,1.9),.55),(1.2,(2.5,1.95),.3),(2.5,(2.7,1.9),.45),(4.4,(2.4,1.95),.5)])

def oreknob(M,rng,coarse=False):
    g=np.random.default_rng(14)
    col=stone("#4a4658","#706a72","#a49a94",1.,"#8a6e5c")
    for c,half,yaw,roll in (((0,.25,0),(.66,.5,.6),.2,0),((.48,.1,.28),(.38,.32,.36),-.4,.1),((-.45,.08,.2),(.34,.28,.34),.9,-.1),((-.08,.66,-.05),(.36,.24,.32),.5,.08)):
        block(M,V(*c),half,rng,col,yaw,0,roll,cuts=1 if coarse else 2,soft=not coarse)
    for i in range(9):
        a=i*2.4; d=norm(V(np.cos(a),g.uniform(.35,1.1),np.sin(a))); base=V(0,.28,0)+d*V(.55,.5,.5)
        M.crystal(base,d,g.uniform(.32,.52),.11 if i%3 else .16,"root",hexc("#d9832e"),hexc("#ffe58a"),.45,5)
        if not coarse and i%2==0: M.crystal(base+V(.08,-.03,.03),norm(d+V(.5,0,.3)),.17,.055,"root",hexc("#c8702c"),hexc("#ffd070"),.3,4)
    if not coarse: skirt(M,rng,.9,.75,6,.2)
