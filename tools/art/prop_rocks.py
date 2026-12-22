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

def block(M,c,half,rng,col,yaw=0,pitch=0,roll=0,bevel=.16,cuts=3,moss=0.,paint=(-.55,.5),jit=.13,soft=True,faces=None):
    """col(pos,normal)->rgb. moss>0 lays a ragged green lid on the faces that look up. returns top edge points"""
    R=_rot(yaw,pitch,roll); c=np.asarray(c,float); faces=polyhedron(half,rng,cuts,jit) if faces is None else faces; b=bevel*min(half)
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

# ---- weathered outcrops: a few broad interlocking masses sunk into the ground, each under one slanted plane
def faces_of(planes,inside):
    hs=np.array([np.r_[n,-d] for n,d in planes]); pts=HalfspaceIntersection(hs,np.asarray(inside,float)).intersections
    out=[]
    for n,d in planes:
        on=pts[np.abs(pts@n-d)<1e-6]
        if len(on)<3: continue
        _,ix=np.unique(on.round(3),axis=0,return_index=True); on=on[ix]
        if len(on)<3: continue
        c=on.mean(0); a=norm(on[0]-c); q=np.cross(n,a); out.append((n,on[np.argsort(np.arctan2((on-c)@q,(on-c)@a))]))
    return out

def mass(rng,rx,rz,h,slope,sides=6,taper=.22,cuts=2,deep=.6):
    """planes of one mass standing on the origin: irregular sides that draw in towards the top, one top plane
    sloping by `slope` (dx,dz), a shoulder or two knocked off"""
    top=norm(V(slope[0],1,slope[1])); planes=[(V(0,-1,0),deep),(top,top[1]*h)]
    a0=rng.uniform(0,6.3)
    for i in range(sides):
        a=a0+i*2*np.pi/sides+rng.uniform(-.22,.22); n=norm(V(np.cos(a)/rx,0,np.sin(a)/rz)); r=1/np.sqrt((n[0]/rx)**2+(n[2]/rz)**2)
        n=norm(n+V(0,taper*rng.uniform(.3,1.6),0)); planes.append((n,np.dot(np.abs(n)*V(1,0,1),V(1,1,1))*0+r*np.hypot(n[0],n[2])*rng.uniform(.9,1.1)+n[1]*h*.25))
    for i in range(cuts):
        a=rng.uniform(0,6.3); n=norm(V(np.cos(a),rng.uniform(.75,1.3),np.sin(a)))
        reach=max(rx*abs(n[0]),rz*abs(n[2]))*.8+n[1]*h*.78
        planes.append((n,reach))
    return faces_of(planes,(0,h*.25,0))

def crack(M,rng,face,R,c,col_v=.3):
    """a dark seam running down one face"""
    n,on=face; w=on@R.T+c; nn=R@n; mid=w.mean(0); down=norm(V(0,-1,0)-nn*np.dot(V(0,-1,0),nn)); side=np.cross(nn,down)
    top=mid+(w[np.argmax(w[:,1])]-mid)*.8+side*rng.uniform(-.3,.3); L=(top[1]-w[:,1].min())*rng.uniform(.45,.75)
    pts=[top+down*L*t+side*rng.uniform(-.1,.1) for t in (0,.35,.65,1.)]; wid=[.008,.035,.025,.002]
    P=[];F=[]
    for i,(p,wd) in enumerate(zip(pts,wid)): P+=[p+nn*.012-side*wd,p+nn*.012+side*wd]
    for i in range(3): a=i*2; F+=[(a,a+1,a+3),(a,a+3,a+2)]
    P=np.array(P); N=np.tile(nn,(len(P),1)); M.add(P,M._orient(P,np.array(F),N),N,[V(col_v,col_v,col_v)]*len(P),(0,0))

def turf(M,rng,face,R,c,spill,lift=.04):
    """a turf cap lying on the top plane and hanging over one side. Its normals point straight up, which is
    what the rock shader reads as "grass lies here"."""
    n,on=face; w=on@R.T+c; nn=R@n; mid=w.mean(0); k=len(w)
    ring=[];lip=[]
    for i in range(k):
        for t in (0,.34,.67):
            q=mix(w[i],w[(i+1)%k],t); out=norm((q-mid)*V(1,0,1)); over=np.dot(out,norm(V(spill[0],0,spill[1])))
            inset=.04 if over>.25 else rng.uniform(.14,.34)
            q=mix(q,mid,inset)+nn*lift
            ring.append(q)
            hang=max(0,over-.2)
            lip.append(q+out*(.07+.1*hang)*(1 if over>.25 else .2)-V(0,(rng.uniform(.18,.55)*hang*1.3) if over>.25 else .03,0))
    m=len(ring); up=V(0,1,0); white=V(.95,.95,.95)
    P=np.array(ring+[mid+nn*(lift*3)]); M.add(P,M._orient(P,np.array([(m,i,(i+1)%m) for i in range(m)]),np.tile(up,(m+1,1))),np.tile(up,(m+1,1)),[white]*(m+1),(0,0))
    Q=np.array(ring+lip); F=[]
    for i in range(m):
        j=(i+1)%m; F+=[(i,j,m+i),(j,m+j,m+i)]
    outn=np.array([norm((p-mid)*V(1,0,1)+V(0,.5,0)) for p in Q]); F=M._orient(Q,np.array(F),outn); M.add(Q,F,np.tile(up,(len(Q),1)),[white]*len(Q),(0,0))

def outcrop(M,rng,parts,stones,h,coarse,cracks=1,seed=1):
    """parts: (x,z, rx,rz,height, slope, yaw,pitch,roll, turf spill or None). stones: (angle,dist x,dist z,size)"""
    col=light(h); g=np.random.default_rng(seed)
    for k,(x,z,rx,rz,hh,slope,yaw,pitch,roll,spill) in enumerate(parts):
        faces=mass(g,rx,rz,hh,slope,6,.22,1 if coarse else 2); R=_rot(yaw,pitch,roll); c=V(x,0,z)
        block(M,c,(rx,hh/2,rz),rng,col,yaw,pitch,roll,bevel=.17,soft=not coarse,paint=(0,0),faces=faces)
        if spill is not None:
            top=max(faces,key=lambda f:(R@f[0])[1]-.0*len(f[1])); turf(M,g,top,R,c,spill,.05 if rx<1 else .09)
        if not coarse:
            sides=sorted((f for f in faces if abs((R@f[0])[1])<.5),key=lambda f:-len(f[1]))
            for j in range(min(cracks,len(sides))): crack(M,g,sides[(j*2+k)%len(sides)],R,c)
    if not coarse:
        for a,dx,dz,r in stones:
            faces=mass(g,r,r*.8,r*.95,(g.uniform(-.3,.3),g.uniform(-.3,.3)),5,.35,1,r*.3)
            block(M,V(np.cos(a)*dx,0,np.sin(a)*dz),(r,r*.5,r*.8),rng,col,g.uniform(0,3),bevel=.26,paint=(0,0),faces=faces)

def rock_a(M,rng,coarse=False):
    outcrop(M,rng,[(-.12,0,.86,.66,.74,(.3,.12),.3,0,0,(-1,.4)),(.66,.22,.44,.36,.42,(-.25,.2),-.4,0,0,None)],
            [(2.4,1.05,.8,.16),(4.4,.8,.75,.12),(.5,1.1,.9,.1)],.9,coarse,1,31)
def rock_b(M,rng,coarse=False):
    outcrop(M,rng,[(-.15,-.05,1.45,1.1,1.75,(.26,.08),.15,0,-.05,(-1,.5)),(1.05,.34,.76,.7,1.05,(.36,-.14),-.5,0,.12,None),(-.55,.8,.78,.55,.62,(-.2,.45),.6,.05,0,None)],
            [(.9,1.55,1.3,.3),(2.3,1.7,1.25,.2),(4.2,1.35,1.2,.24),(5.5,1.7,1.15,.14)],2.2,coarse,1,12)
def rock_c(M,rng,coarse=False):
    # a group of slabs all heeled over the same way
    outcrop(M,rng,[(-.35,-.15,2.0,1.35,3.2,(.3,.06),.12,.02,-.26,(-1,.3)),(1.45,.35,1.35,1.1,2.25,(.36,0),-.1,-.03,-.3,(1,.6)),
                   (-1.75,.6,1.1,.85,1.55,(.25,.35),.5,.08,-.2,(-.6,1)),(.35,1.3,1.15,.75,.95,(-.3,.4),-.45,.1,-.1,None)],
            [(.5,3.0,2.1,.5),(1.3,2.6,2.2,.3),(2.7,2.9,2.0,.4),(4.3,2.4,2.0,.5),(5.3,2.8,2.0,.25)],4.2,coarse,2,44)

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
