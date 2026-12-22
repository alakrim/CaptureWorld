"""Trees and bushes: a tapered trunk with roots, limbs running into rounded tufts of leaf cards over a
small dark core. Near and far versions share the tuft layout and the colour ramp so nothing pops."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *

def noise3(p,f=1.7,seed=0.):
    p=np.asarray(p,float)*f+seed
    return (np.sin(p[...,0]*1.7+np.sin(p[...,2]*2.3))+np.sin(p[...,1]*2.9+np.sin(p[...,0]*1.3))+np.sin(p[...,2]*2.1+p[...,1]))/3

def bark(lo,hi,moss="#4a6030",moss_amt=1.,height=5.):
    lo,hi,moss=hexc(lo),hexc(hi),hexc(moss)
    def c(p,n):
        t=smooth(0,height,p[1]); q=mix(lo,hi,t)*(1+.10*noise3(p,3.1))
        m=smooth(.05,.55,noise3(p,1.9,2.)+.5*n[0]-.35*n[2]-p[1]*.22+.25)*moss_amt
        return mix(q,moss*(1+.15*noise3(p,5.)),m*.85)
    return c

# shade .. lit tops; aimed at #37542f / #5e7d4c / #7f9f50 on screen
OAK_C=["#45663a","#587c40","#729648","#8cae50","#a4c058"]
BIRCH_C=["#45683e","#5a8042","#729648","#8aaa4e","#a2ba5c"]
GIANT_C=["#3a5c3c","#4b7040","#638744","#7c9e4c","#94b054"]
def shade_of(stops,y0,y1,local=.76):
    def c(p,d,s):
        h=(p[1]-y0)/(y1-y0); t=local*(d[1]*.55+.45)+(1-local)*h+s
        return ramp(stops,t)*V(.95,.95,1.08)*(1+.05*noise3(p,1.3))
    return c
def hue(rng):
    """one tuft a touch yellower, the next cooler"""
    h=rng.uniform(-1,1); return np.array([1+.10*h,1+.025*h,1-.11*h])

def roots(M,rng,n,r,reach,col):
    for i in range(n):
        a=i*2*np.pi/n+rng.uniform(-.4,.4); d=V(np.cos(a),0,np.sin(a)); l=reach*rng.uniform(.75,1.2)
        limb(M,spline([d*r*.35+V(0,r*1.5,0),d*r*.95+V(0,r*.32,0),d*l+V(0,-.12,0)],2),np.linspace(r*.42,r*.07,5),col,5,cap=True,rng=rng)

FARK=V(.86,.86,.93)   # far crowns catch no shadow of their own: matched on screen to the near crown

def crown_tree(M,rng,far,masses,trunk_pts,trunk_r,col,stops,cards,cell="leaf",card=1.,root=(5,1.2),paint=(-.55,.35),far_cards=5,far_size=1.6):
    """a crown of a few separate cloud-like masses, each a main tuft with smaller ones bulging off it,
    lit on top and shaded beneath on its own, with sky between them. masses: [(centre, radius)]"""
    tp=np.asarray(trunk_pts,float)
    trunk_at=lambda y: V(np.interp(y,tp[:,1],tp[:,0]),y,np.interp(y,tp[:,1],tp[:,2]))
    rad_at=lambda y: np.interp(y,tp[:,1],np.interp(np.linspace(0,1,len(tp)),np.linspace(0,1,len(trunk_r)),trunk_r))
    y0=min(c[1]-r*.7 for c,r in masses); y1=max(c[1]+r*.7 for c,r in masses)
    M.paint=paint
    if far==2: limb(M,[trunk_pts[0],trunk_pts[-2]],[trunk_r[1],trunk_r[-2]],col,3,cap=False)
    elif far: limb(M,trunk_pts,trunk_r,col,5,cap=False)
    else:
        pts=spline(trunk_pts,3); limb(M,pts,np.interp(np.linspace(0,1,len(pts)),np.linspace(0,1,len(trunk_r)),trunk_r),col,11 if trunk_r[1]>.7 else 8,ridge=.09,rng=rng,cap=False)
        if root: roots(M,rng,root[0],trunk_r[1],root[1],col)
    if far!=2:   # a limb runs into every mass, seen through the gaps
        for c,r in masses:
            y=np.clip(c[1]-rng.uniform(1.2,1.7)*r,tp[-1,1]*.45,tp[-1,1]*.96); a=trunk_at(y); b=np.asarray(c,float)-V(0,r*.15,0)
            m=mix(a,b,.5)+V(0,-.12*np.linalg.norm((b-a)[[0,2]]),0)+rng.normal(0,.1,3); w=rad_at(y)
            limb(M,[a,m,b] if far else spline([a,m,b],2),[w*.75,w*.4,.04] if far else np.linspace(w*.72,.04,5),col,3 if far else 5,cap=False)
    M.paint=(0,0)
    for k,(c,r) in enumerate(masses):
        c=np.asarray(c,float); tint=hue(rng)*(FARK if far else 1)
        def color(p,d,sh,c=c,r=r):
            t=.5+.62*np.clip((p[1]-c[1])/(r*1.1),-1,1)*.8+.12*(c[1]-y0)/(y1-y0)+.05*d[0]+sh
            return ramp(stops,t)*V(.93,.95,1.1)*(1+.05*noise3(p,1.3))
        core=lambda p,d,c=c,r=r: ramp(stops,.2+.45*np.clip((p[1]-c[1])/r+.45,0,1))*V(.93,.95,1.1)
        a0=rng.uniform(0,6.3); n=3
        bumps=[(c,r*.82)]+[(c+V(np.cos(a0+i*2.094)*r*.72,rng.uniform(-.22,.12)*r,np.sin(a0+i*2.094)*r*.72),r*rng.uniform(.5,.64)) for i in range(n)]
        if far==2:
            octa(M,c+V(0,.05*r,0),r*1.16,lambda p,d: ramp(stops,.22+.6*np.clip(d[1]*.6+.45,0,1))*V(.93,.95,1.1)*FARK,rng,.25,.7); continue
        if far:
            leafy(M,c,r*.86,core,rng,cell,-1,squash=.7,tint=tint)
            for q,(cc,rr) in enumerate(bumps): clump(M,cc,rr,far_cards if q==0 else 2,rng,color,(c,r),far_size,cell,.15,squash=.72,tilt=.45,out=.7,tint=tint)
            continue
        leafy(M,c,r*.6,core,rng,cell,0,squash=.7,tint=tint)
        for q,(cc,rr) in enumerate(bumps):
            if q: leafy(M,cc,rr*.55,core,rng,cell,-1,squash=.72,tint=tint)
            clump(M,cc,rr,int(cards*(1.0 if q==0 else .5)*(r/1.7)**.8),rng,color,(c,r),card,cell,.3,squash=.72,tint=tint)

# ---- broadleaf crowns: rounded leaf clumps of clearly different size, stacked from low to high. Each is lit
# as one ball (normals from its own centre), yellow-green on the sunny shoulder, deep and cool underneath
LIT=norm(V(-.55,.72,.42))
def clump_ball(M,rng,c,r,stops,far,cards,card,cell,y0,y1,squash=.8,droop=0.,tint=1.):
    c=np.asarray(c,float)
    def color(p,d,sh=0.):
        t=.47+.40*float(np.dot(d,LIT))+.16*((p[1]-y0)/(y1-y0)-.5)+.14*d[1]+sh
        return ramp(stops,t)*(1+.05*noise3(p,1.3))*tint
    core=lambda p,d: ramp(stops,.20+.34*np.clip(d[1]*.6+.4,0,1))*tint
    if far==2:
        octa(M,c,r*1.08,lambda p,d: color(p,d),rng,.22,squash); return
    if far: octa(M,c,r*.50,core,rng,.3,squash)
    else: leafy(M,c,r*.56,core,rng,cell,0,squash=squash,tint=np.ones(3))
    for i,d in enumerate(fib(cards,rng)):
        d=norm(d+rng.normal(0,.20,3))
        if d[1]<-.6 and i%2: continue
        p=c+d*r*V(1,squash,1)*rng.uniform(.70,.98)
        face=norm(d+rng.normal(0,.34,3))
        up=V(0,1,0)+rng.normal(0,.7,3); up=norm(up-face*np.dot(up,face)); side=np.cross(up,face)
        h=card*.5*rng.uniform(.78,1.22)
        tall=1.
        if droop and d[1]<.1: up=norm(V(0,1,0)-face*face[1]); side=np.cross(up,face); tall=1+droop*rng.uniform(.3,1.); p=p-V(0,h*(tall-1),0)
        P=[p+side*x*h+up*y*h*tall for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
        N=[norm(norm((q-c)/V(1,squash,1))+V(0,.28,0)) for q in P]
        shade=rng.uniform(-.09,.09); col=[np.clip(color(q,norm(q-c),shade),0,1) for q in P]
        flip=rng.random()<.5; uv=[cell_uv(cell,(1-u) if flip else u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))]
        quad(M,P,N,col,uv,.22,both=d[1]<-.25 and not far)

def trunk_and_limbs(M,rng,far,trunk,rad,clumps,col,paint,root,sides=9,limbs=True):
    tp=np.asarray(trunk,float); M.paint=paint
    at=lambda y: V(np.interp(y,tp[:,1],tp[:,0]),y,np.interp(y,tp[:,1],tp[:,2]))
    wide=lambda y: np.interp(y,tp[:,1],np.interp(np.linspace(0,1,len(tp)),np.linspace(0,1,len(rad)),rad))
    if far==2: limb(M,[trunk[0],trunk[-2]],[rad[1],rad[-2]],col,3,cap=False)
    elif far: limb(M,trunk,rad,col,5,cap=False)
    else:
        pts=spline(trunk,3); limb(M,pts,np.interp(np.linspace(0,1,len(pts)),np.linspace(0,1,len(rad)),rad),col,sides,ridge=.1,rng=rng,cap=False)
        if root: roots(M,rng,root[0],rad[1],root[1],col)
    if limbs and far!=2:   # a bough runs into every clump
        for k,(c,r) in enumerate(clumps):
            c=np.asarray(c,float)
            if far and k%2: continue
            y=np.clip(c[1]-rng.uniform(.9,1.5)*r-.4,tp[1,1]+1.0,tp[-1,1]*.94); a=at(y); e=c-V(0,r*.1,0); w=float(wide(y))
            m=mix(a,e,.45)+V(0,.10*np.linalg.norm((e-a)[[0,2]]),0)+rng.normal(0,.12,3)
            limb(M,[a,m,e] if far else spline([a,m,e],2),[w*.8,w*.45,.04] if far else np.linspace(w*.8,.05,5),col,3 if far else 5,cap=False)
    M.paint=(0,0)
    return at,wide

# One crown, not a set of puffs: an egg-shaped envelope, wide below and rounded above, filled with an opaque
# mid-green hull and covered by overlapping leaf clusters. Light comes from the whole crown (70%) with a
# little of each cluster (30%), and the paint is three clear tones; nothing underneath goes black.
class Env:
    def __init__(e,c,rx,up,down,rz=None): e.c=V(*c); e.r=V(rx,up,rz or rx); e.down=down
    def at(e,d,k=1.):
        w=(1.-.20*d[1])*k; return e.c+V(d[0]*e.r[0]*w,d[1]*(e.r[1] if d[1]>0 else e.down)*k,d[2]*e.r[2]*w)
    def normal(e,p):
        q=np.asarray(p)-e.c; return norm(q/V(e.r[0],e.r[1] if q[1]>0 else e.down,e.r[2])**2)
def clusters_on(e,rng,n,size,inset=.68):
    """cluster centres spread over the envelope, larger low down, and one or two that fill the middle"""
    out=[]
    for i,d in enumerate(fib(n,rng)):
        d=norm(d+rng.normal(0,.12,3)); r=size*(1.08-.22*max(0.,d[1]))*rng.uniform(.84,1.16)
        out.append((e.at(d,inset*rng.uniform(.9,1.1)),r))
    return out
def canopy(M,rng,far,blobs,stops,cards,card,cell="leaf",hull=.66,bump=.19,tint=1.):
    """blobs: [(Env, bump directions)]. Each is a bumpy leafy hull with cards lying on it, so no card can
    float free; the paint runs over the whole crown, light only up top, cool blue-green below"""
    y0=min(e.c[1]-e.down for e,_ in blobs); y1=max(e.c[1]+e.r[1] for e,_ in blobs)
    mid=sum(e.c for e,_ in blobs)/len(blobs); span=max(max(e.r[0],e.r[1]) for e,_ in blobs)*(1.35 if len(blobs)>1 else 1.)
    area=[e.r[0]*(e.r[1]+e.down) for e,_ in blobs]
    for k,(e,bumps) in enumerate(blobs):
        B=np.array(bumps)
        def swell(d): x=np.clip((float(np.max(B@d))-.72)/.28,0,1); return x*x*(3-2*x)
        def rel(d): return hull+bump*swell(d)
        def normal(p,d):
            g=e.normal(p); near=B[int(np.argmax(B@d))]; return norm(g*.75+norm(d-near*.72)*.45*swell(d)+g*.1)
        def lit(p,g):
            n=norm(g*.72+norm((p-mid)/V(1,1.15,1))*.3); return norm(V(n[0],max(n[1],-.05)+.14,n[2]))
        def color(p,g,sh=0.):
            n=lit(p,g); t=.34+.27*float(np.dot(n,LIT))+.56*((p[1]-y0)/(y1-y0)-.52)+.10*float(np.dot(g,LIT))+sh
            return np.clip(ramp(stops,t)*(1+.05*noise3(p,1.3))*tint,0,1)
        # the hull: its own bumpy outline, every facet wearing the dense middle of the leaf picture, a tone darker
        v,f=ico(2 if not far and e.r[0]>3.5 else 0 if far and e.r[0]<2 else 1)
        big=far and e.r[0]>6
        k_=(np.array([rel(d) for d in v])+rng.uniform(-.055,.055,len(v))*(2.2 if far else 1))*(.82 if big or far==2 else 1)
        P=np.array([e.at(d,x) for d,x in zip(v,k_)]); G=np.array([normal(p,d) for p,d in zip(P,v)])
        C=np.array([color(p,g,-.10 if far!=2 else .02) for p,g in zip(P,G)]); N=np.array([lit(p,g) for p,g in zip(P,G)])
        i=f.reshape(-1); T=P[i]; F=np.arange(len(i)).reshape(-1,3)
        out=(T[0::3]+T[1::3]+T[2::3])/3-e.c; fn=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]); bad=np.einsum("ij,ij->i",fn,out)<0; F[bad]=F[bad][:,::-1]
        uv=np.array([cell_uv(cell,*((.5,.22),(.27,.68),(.73,.68))[j%3]) for j in range(len(i))])
        M.add(T,F,N[i],C[i],(0,.1),uv2=uv,occ=.25)
        n=int(round(cards*area[k]/sum(area))); R=(e.r[0]*2+e.r[1]+e.down)/4
        size=card
        if far==2: n=max(3,n*2//5); size=card*1.35     # the horizon keeps a ragged, leafy outline too
        for j,d in enumerate(fib(n,rng)):
            d=norm(d+rng.normal(0,.55/np.sqrt(n)*3,3))
            h=size*.5*rng.uniform(.82,1.18)
            p=e.at(d,rel(d)+rng.uniform(.0,.8)*h/R)
            if d[1]<-.75 and j%2: continue
            g=normal(p,d); jit=rng.normal(0,1,3); jit=norm(jit-g*np.dot(jit,g)); face=norm(g+jit*np.tan(rng.uniform(0,.55)))
            up=V(0,1,0)+rng.normal(0,.55,3); up=norm(up-face*np.dot(up,face)); side=np.cross(up,face)
            Q=[p+side*x*h+up*y*h-(V(0,h*.22,0) if y<0 else 0) for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
            sh=.09*np.sin(np.argmax(B@d)*2.4+k)+.10*(swell(d)-.5)+rng.uniform(-.045,.045)
            col=[color(q,normal(q,norm(q-e.c)),sh) for q in Q]; Nq=[lit(q,normal(q,norm(q-e.c))) for q in Q]
            flip=rng.random()<.5; uv=[cell_uv(cell,(1-u) if flip else u,v_) for u,v_ in ((0,0),(1,0),(1,1),(0,1))]
            quad(M,Q,Nq,col,uv,.2,both=face[1]<-.5 and not far,occ=.3)
def bumps_of(e,clusters): return [norm((c-e.c)/e.r) for c,r in clusters]

def trunk_and_boughs(M,rng,far,trunk,rad,tips,col,paint,root,sides=9):
    at,wide=trunk_and_limbs(M,rng,far,trunk,rad,[],col,paint,root,sides,limbs=False)
    if far==2: return at,wide
    M.paint=paint
    for k,c in enumerate(tips):
        if far and k%2: continue
        y=np.clip(c[1]-rng.uniform(1.6,3.0),trunk[2][1],trunk[-1][1]*.93); a=at(y); w=float(wide(y))
        m=mix(a,c,.45)+V(0,.09*np.linalg.norm((c-a)[[0,2]]),0)+rng.normal(0,.12,3)
        limb(M,[a,m,c] if far else spline([a,m,c],2),[w*.75,w*.42,.03] if far else np.linspace(w*.75,.04,5),col,3 if far else 5,cap=False)
    M.paint=(0,0)
    return at,wide

OAKS=(  # three habits: envelope (centre, half width, up, down, half depth), clusters
    dict(env=((0,6.8,0),4.55,4.3,3.1,4.55),n=14,lean=.18),
    dict(env=((.55,6.6,0),5.1,3.7,2.9,4.3),n=14,lean=-.22),
    dict(env=((-.1,7.2,0),3.95,4.9,3.5,3.95),n=13,lean=.08))
OAK_C=["#2e5048","#355a38","#456e32","#5f8834","#85a242"]
def oak_of(v):
    def mk(far):
        def f(M,rng):
            o=OAKS[v]; e=Env(*o["env"]); lean=o["lean"]
            shape=np.random.default_rng(40+v); cl=clusters_on(e,shape,o["n"],1.72); tips=[mix(e.c,c,.92) for c,r in cl]
            trunk=[V(0,-.45,0),V(.02,.35,0),V(lean*.6,1.7,.06),V(lean*.2,3.2,0),V(-lean*.4,5.4,-.06),V(lean,8.2,-.1)]
            col=bark("#62463a","#94714c",moss="#567a2e",moss_amt=.5 if far else 1.5)
            at,wide=trunk_and_boughs(M,rng,far,trunk,[.74,.47,.38,.31,.2,.07],tips,col,(-.9,.22),(6,1.15),12)
            if far!=2:   # the fork: two heavy boughs leaving low
                M.paint=(-.55,.35)
                for k,x in ((0,-1),(1,1)):
                    a=at(2.0+.4*k); end=e.at(norm(V(x,-.1,.5-k)),.66); m=mix(a,end,.5)+V(0,.45,0)
                    limb(M,[a,m,end] if far else spline([a,m,end],3),[.3,.18,.05] if far else np.linspace(.32,.06,7),col,4 if far else 7,cap=False)
                M.paint=(0,0)
            blob=[(e,bumps_of(e,cl))]
            if far: canopy(M,shape,far,blob,OAK_C,68,2.3,tint=V(.96,.96,.97))
            else: canopy(M,shape,far,blob,OAK_C,270,1.24)
        return f
    return mk
oak,oak_b,oak_c=oak_of(0),oak_of(1),oak_of(2)

BIRCH=(((.35,9.15,0),1.65,1.65,1.45),((-1.15,7.55,.25),1.8,1.7,1.5),((1.2,6.85,-.35),1.7,1.6,1.45),((-.2,5.55,.55),1.35,1.35,1.1))
def birch(far):
    def f(M,rng):
        shape=np.random.default_rng(52)
        blobs=[(Env(c,r,u,d),[norm(x) for x in fib(6,shape)]) for c,r,u,d in BIRCH]; tips=[e.c for e,_ in blobs]
        white,shade,moss=hexc("#eeeadc"),hexc("#cfcabc"),hexc("#62803a")
        def col(p,n):
            q=mix(white,shade,smooth(-.2,.8,-n[0]))*(1+.04*noise3(p,2.3))
            return mix(q,moss*(1+.2*noise3(p,5.)),smooth(.55,.05,p[1]+.22*noise3(p,4.,1.)))
        trunk=[V(0,-.45,0),V(-.02,.3,0),V(.2,2.1,.06),V(.08,4.2,.02),V(.02,6.4,-.04),V(.38,8.8,0)]; rad=[.36,.235,.175,.145,.095,.035]
        at,wide=trunk_and_boughs(M,rng,far,trunk,rad,tips,col,(-.12,.6),(4,.55),8)
        stops=["#355a48","#3f6638","#547c34","#749638","#9cb048"]
        if far: canopy(M,shape,far,blobs,stops,70,1.45,"small",hull=.48,bump=.22,tint=V(.96,.96,.97))
        else: canopy(M,shape,far,blobs,stops,250,.80,"small",hull=.54,bump=.24)
        if far: return
        dark=hexc("#3e3934")
        for k in range(16):   # lenticels: short dark dashes across the bark
            y=rng.uniform(.6,4.0); a=k*2.4; o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); r=float(wide(y))*1.06; w=r*rng.uniform(.45,.85); h=rng.uniform(.018,.045); c=at(y)+o*r
            P=np.array([c-s*w-o*r*.22,c+V(0,h,0),c+s*w-o*r*.22,c-V(0,h,0)]); N=np.tile(o,(4,1)); M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,[dark]*4,(0,0),occ=0.)
        for y,a,l in ((2.2,2.8,1.1),(3.2,.4,.9)):   # bare side branches, each forked
            o=V(np.cos(a),0,np.sin(a)); b=at(y); m=b+o*l*.55+V(0,l*.28,0); end=b+o*l+V(0,l*.75,0); w=float(wide(y))*.55
            limb(M,spline([b,m,end],2),np.linspace(w,.012,5),col,5,cap=False)
    return f
def strand(M,rng,p,L,w,c0,c1,n=3,sway=.45,glow=0.):
    """a beard of hanging moss"""
    drift=V(rng.uniform(-.18,.18),0,rng.uniform(-.18,.18)); a=rng.uniform(0,3.14); side=V(np.cos(a),0,np.sin(a))
    pts=[p+drift*t*t-V(0,L*t,0) for t in np.linspace(0,1,n)]
    ribbon(M,pts,[side]*n,[w*(1-.55*t) for t in np.linspace(0,1,n)],[mix(c0,c1,t) for t in np.linspace(0,1,n)],[norm(V(-side[2],.7,side[0]))]*n,[sway*t for t in np.linspace(0,1,n)],"needle",glow=glow)
def shelf(M,rng,p,out,r):
    """a glowing bracket fungus on the bark"""
    out=norm(out); s=V(-out[2],0,out[0]); n=9
    r*=1.15; p=p-out*r*.3
    rim=[p+(s*np.cos(a)+out*np.sin(a)*.85)*r for a in np.linspace(0,np.pi,n)]; top=p+out*r*.3+V(0,r*.5,0); under=p-V(0,r*.55,0)
    for i in range(n-1):
        for c,cols,g in ((top,[hexc("#8a5a3c"),hexc("#d8a866"),hexc("#f0d49a")],.08),(under,[hexc("#3a8a80"),hexc("#7ad8c0"),hexc("#9ae8d0")],.5)):
            P=np.array([c,rim[i],rim[i+1]]); N=np.cross(P[1]-P[0],P[2]-P[0]); N=norm(N*np.sign(N[1] if c is top else -N[1]))
            M.add(P,M._orient(P,np.array([(0,1,2)]),np.tile(N,(3,1))),np.tile(N,(3,1)),cols,(g,0))
HOLLOW=1.9   # bearing of the hollow round the trunk
def great_bole(M,rng,far,axis,radius,top):
    """the trunk as one ridged skin: root buttresses, deep bark grooves, moss on the shaded side, a hollow"""
    seg=10 if far else 36; ys=[-.6,.5,1.6,3.4,6.6,10.4,13.0] if far else [-.6,-.1,.3,.65,1.0,1.35,1.65,1.95,2.25,2.6,3.1,3.8,4.7,5.8,7.0,8.4,9.8,11.4,13.0]
    ys=[y for y in ys if y<=top]; P=[]; C=[]
    bark_lo,bark_hi,groove=hexc("#6a4c3a"),hexc("#9a7658"),hexc("#33241e"); moss,moss2=hexc("#4e742c"),hexc("#84a23c")
    for y in ys:
        o=axis(y); R=radius(y); flare=np.exp(-max(y,0)/1.05)
        for k in range(seg):
            a=2*np.pi*k/seg; w=a+.55*np.sin(y*.55+a*2.)
            crest=abs(np.sin(w*5.5))
            r=R*(1+flare*(.30+1.05*max(0.,np.cos(a*5+1.1))**3)+(0 if far else .17*(crest-.55)))
            q=mix(bark_lo,bark_hi,smooth(.2,.95,crest)*.8+.2*noise3(V(a*3,y,0),1.1))
            q=mix(groove,q,smooth(.02,.45,crest)) if not far else q
            damp=smooth(.05,.75,-np.sin(a)*.8+.55*noise3(V(np.cos(a)*R,y,np.sin(a)*R),1.6,4.)+.55-y*.075)
            q=mix(q,mix(moss,moss2,smooth(-.3,.6,noise3(V(a*4,y*2,1),1.3)))*(.75+.35*crest),damp*.9)
            da=np.angle(np.exp(1j*(a-HOLLOW))); g=(da/.42)**2+((y-1.85)/.72)**2
            if not far:
                if g<1.: r*=1-.62*(1-g); q=mix(hexc("#120c0a"),groove,smooth(.45,1.,g))
                elif g<2.0: r*=1+.13*(2.0-g); q=mix(hexc("#b08a64"),q,smooth(1.,2.,g))
            P.append(o+V(np.cos(a)*r,0,np.sin(a)*r)); C.append(np.clip(q,0,1))
    P=np.array(P); F=[]
    for i in range(len(ys)-1):
        for k in range(seg):
            a_,b_=i*seg+k,i*seg+(k+1)%seg; F+=[(a_,a_+seg,b_),(b_,a_+seg,b_+seg)]
    F=np.array(F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P)
    for j in range(3): np.add.at(N,F[:,j],fn)
    N=norm(N); mid=np.array([axis(p[1]) for p in P])
    if np.mean(np.sum(N*(P-mid),1))<0: N=-N; F=F[:,::-1]
    M.add(P,M._orient(P,F,N),N,C,(0,0),uv2=(-.6,.22),occ=.45)
def ivy(M,rng,axis,radius,a0):
    """a vine winding up the sunny side"""
    stem=[]; 
    for t in np.linspace(0,1,13):
        y=.1+7.4*t; a=a0+1.6*t+.35*np.sin(t*11); r=radius(y)*(1.09+.32*np.exp(-y/1.05)); stem.append(axis(y)+V(np.cos(a)*r,0,np.sin(a)*r))
    limb(M,stem,np.linspace(.09,.02,len(stem)),lambda p,n: hexc("#4a3a26"),3,cap=False)
    for i in range(80):
        t=rng.uniform(0,1); k=min(11,int(t*12)); p=mix(stem[k],stem[k+1],t*12-k); o=norm((p-axis(p[1]))*V(1,0,1))
        side=V(-o[2],0,o[0]); p=p+side*rng.normal(0,.17)+V(0,rng.normal(0,.14),0)+o*.07
        h=rng.uniform(.13,.25)*(1-.4*t); face=norm(o+rng.normal(0,.35,3)); up=V(0,1,0)+rng.normal(0,.7,3); up=norm(up-face*np.dot(up,face)); sd=np.cross(up,face)
        P=[p+sd*x*h+up*y*h for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
        col=ramp(["#3f6a30","#5c8c34","#8cb040","#b4c850"],rng.uniform(.15,.95)); uv=[cell_uv("small",u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))]
        quad(M,P,[norm(o+V(0,.6,0))]*4,[col]*4,uv,.08,both=False,occ=.15)
def giant(far):
    def f(M,rng):
        e=Env((0,13.0,0),9.0,7.9,4.8); shape=np.random.default_rng(61)
        cl=clusters_on(e,shape,22,3.05,.68); tips=[mix(e.c,c,.9) for c,r in cl]
        trunk=[V(0,-.6,0),V(.05,.6,0),V(.3,3.4,.1),V(-.15,6.6,0),V(.15,10.4,-.1),V(.3,15.6,0)]
        tp=np.array(trunk); rad=[1.55,1.12,.92,.78,.56,.22]
        axis=lambda y: V(np.interp(y,tp[:,1],tp[:,0]),y,np.interp(y,tp[:,1],tp[:,2]))
        radius=lambda y: float(np.interp(y,tp[:,1],rad))
        col=bark("#5c4236","#8c6a50",moss="#56782e",moss_amt=1.5,height=9.)
        if far==2: limb(M,[trunk[0],trunk[-2]],[1.4,.6],col,4,cap=False)
        else:
            great_bole(M,rng,far,axis,radius,13.0)
            M.paint=(-.65,.3)
            limb(M,[axis(12.6),axis(15.6)],[radius(12.6),.2],col,4 if far else 8,cap=False)
            for k,c in enumerate(tips):   # boughs into the crown
                if k%(4 if far else 2): continue
                y=np.clip(c[1]-rng.uniform(2.5,5.5),5.0,13.5); a=axis(y); w=radius(y); m=mix(a,c,.45)+V(0,.10*np.linalg.norm((c-a)[[0,2]]),0)
                limb(M,[a,m,c] if far else spline([a,m,c],3),[w*.7,w*.4,.05] if far else np.linspace(w*.72,.05,7),col,4 if far else 7,cap=False)
            for i in range(3 if far else 6):   # roots that run on beyond the buttresses
                a=(i*2*np.pi-1.1)/5+rng.uniform(-.15,.15) if not far else i*2.1; d=V(np.cos(a),0,np.sin(a)); l=rng.uniform(2.9,4.0)
                pts=[d*1.2+V(0,.95,0),d*2.1+V(0,.28,0),d*l+V(rng.uniform(-.3,.3),-.15,rng.uniform(-.3,.3))]
                limb(M,pts if far else spline(pts,3),[.45,.26,.05] if far else np.linspace(.48,.05,7),col,3 if far else 6,ridge=.1,rng=rng,cap=False)
            M.paint=(0,0)
        stops=["#27463f","#2f5034","#3d642e","#557c30","#77943c"]
        blob=[(e,bumps_of(e,cl))]
        if far: canopy(M,shape,far,blob,stops,170,3.7,tint=V(.96,.96,.97))
        else: canopy(M,shape,far,blob,stops,760,1.95)
        if far==2: return
        sage,pale=hexc("#31522f"),hexc("#5c8044")
        for k in range(10 if far else 30):   # beards of moss under the crown
            a=k*2.4; q=rng.uniform(.35,.9); d=norm(V(np.cos(a)*q,-.75,np.sin(a)*q))
            strand(M,rng,e.at(d,.88),rng.uniform(.9,2.4),.9 if far else .55,sage,pale,2 if far else 4)
        if not far:
            ivy(M,rng,axis,radius,HOLLOW+1.7)
            for a,y,r in ((HOLLOW-1.0,2.2,.55),(HOLLOW-.75,2.75,.4),(HOLLOW-1.2,3.05,.3),(3.9,4.1,.5),(4.2,4.6,.33),(2.6,1.1,.34)):
                d=V(np.cos(a),0,np.sin(a)); shelf(M,rng,axis(y)+d*radius(y)*(1+.3*np.exp(-y/1.05)),d,r)
    return f

# ---- conifers
def skirt_cone(M,base,top,r,color0,color1,sides,rng,jag=.28,sway=.1,apex_lift=0.):
    """a cone whose rim zigzags: a distant fir, or the dense inside of a near one"""
    a0=rng.uniform(0,6.3); n=sides*2
    ring_=[]
    for i in range(n):
        a=a0+i*2*np.pi/n; q=r*((1.0 if i%2==0 else 1-jag)*rng.uniform(.9,1.08))
        ring_.append(base+V(np.cos(a)*q,(-.10 if i%2==0 else .06)*r+rng.uniform(-.04,.04)*r,np.sin(a)*q))
    for i in range(n):
        P=np.array([ring_[i],ring_[(i+1)%n],top]); N=[norm(norm(p-base)*V(1,0,1)+V(0,.75,0)) for p in P[:2]]; N.append(norm(N[0]+N[1]+V(0,.6,0)))
        M.add(P,M._orient(P,np.array([(0,1,2)]),np.array(N)),N,[color0*(1 if i%2 else 1.07),color0*(1.07 if i%2 else 1),color1],(0,sway))

def pine(height,radius,tiers,per,stops,barkc=("#4a342a","#6e4e38"),lean=0.,sweep=0.):
    def mk(far):
        def f(M,rng):
            col=bark(*barkc,moss_amt=.5,height=height*.6)
            axis=lambda t: V(lean*t*t,height*t,0)
            y_first=.17
            if far:   # stacked jagged cones
                limb(M,[axis(0)+V(0,-.45,0),axis(.25)],[radius*.16,radius*.13],col,3 if far==2 else 5,cap=False)
                nt=2 if far==2 else 5
                for i in range(nt):
                    t=i/nt; y=y_first-.02+(.9-y_first)*t; rr=radius*((1-t)**.85*.9+.12)*(1.08 if far==2 else 1)
                    skirt_cone(M,axis(y),axis(min(1.02,y+(.55 if far==2 else .36))),rr,ramp(stops,.22+.25*t),ramp(stops,.62+.3*t),5 if far==2 else 7,rng,.34,apex_lift=0)
                return
            M.paint=(-.55,.3)
            limb(M,[axis(t)+V(0,-.45 if t==0 else 0,0) for t in np.linspace(0,.93,6)],np.linspace(radius*.17,.05,6),col,8,ridge=.1,rng=rng,cap=False)
            roots(M,rng,4,radius*.13,radius*.34,col)
            M.paint=(0,0)
            for i in range(5):   # a dense heart, so the silhouette stays a full cone
                t=i/5; y=y_first+.05+(.86-y_first)*t; rr=radius*((1-t)**.85*.62+.08)
                skirt_cone(M,axis(y),axis(min(.99,y+.27)),rr,ramp(stops,.16+.3*t),ramp(stops,.4+.3*t),6,rng,.25)
            for i in range(tiers):
                t=i/(tiers-1); y=y_first+(.92-y_first)*t; rr=radius*((1-t)**.85*.92+.14)
                for k in range(per):
                    a=2*np.pi*(k+.5*(i%2)+i*.17)/per+rng.uniform(-.2,.2); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0])
                    l=rr*rng.uniform(.82,1.14)*(1+sweep*d[0]); p=axis(y)+V(0,rng.uniform(-.3,.3)*height/tiers,0)
                    droop=(.46-.26*t)*rng.uniform(.8,1.2)
                    pts=[p+d*l*.05+V(0,l*.24,0),p+d*l*.6+V(0,l*(.10-droop*.5),0),p+d*l*1.05+V(0,-l*droop*.95,0)]
                    wid=[l*.26,l*.40,l*.13]
                    tw=rng.uniform(-.3,.3); sv=[norm(s+V(0,tw,0))]*3
                    base=.24+.42*t+rng.uniform(-.09,.09)
                    cols=[ramp(stops,base-.1),ramp(stops,base+.16),ramp(stops,base+.36)]
                    nr=[norm(d*.35+V(0,.9,0)),norm(d*.6+V(0,.8,0)),norm(d*.85+V(0,.55,0))]
                    ribbon(M,pts,sv,wid,cols,nr,[0,.12,.3],"needle")
            top=axis(.89); tc=ramp(stops,.8)
            for k in range(3):
                a=k*np.pi/3; s=V(np.cos(a),0,np.sin(a))
                ribbon(M,[top+V(0,-height*.02,0),axis(1.04)],[s,s],[radius*.2,radius*.04],[ramp(stops,.55),tc],[norm(V(s[2],.8,-s[0]))]*2,[.1,.25],"needle")
        return f
    return mk
PINE=pine(10.6,2.85,13,12,["#2a4c46","#355c4a","#47704c","#5f8852","#7ea05c"])
STORMPINE=pine(6.6,2.15,9,11,["#2c4c56","#3a5e62","#4c746c","#668a78","#8aa68c"],barkc=("#453840","#6a5656"),lean=1.15,sweep=.28)

# ---- palm
def palm(far):
    def f(M,rng):
        pts=np.array([V(1.7*abs(t)**1.7-.2*np.sin(t*np.pi),7.2*t,0) for t in np.linspace(-.05,1,5 if far else 15)])
        rr=np.linspace(.29,.15,len(pts))
        if not far: rr=rr*(1+.13*(np.arange(len(pts))%2)); rr[0]*=1.4; rr[1]*=1.15
        M.paint=(-.4,1.6)
        limb(M,pts,rr,lambda p,n: ramp(["#6e5236","#98744e","#bb9866"],p[1]/7.4)*(1+.13*np.sin(p[1]*9)),5 if far else 9,cap=False)
        M.paint=(0,0); top=V(1.7,7.25,0)
        n=11 if not far else 5 if far==2 else 9
        for ringi,(cnt,L,lift,dark) in enumerate(((n,3.6,.4,0.),(7,2.9,1.0,.08),(4,1.7,2.1,-.08),(3,2.6,-.35,.5)) if not far else ((n,3.9,.55,0.),) if far==2 else ((n,3.7,.5,0.),(4,2.2,1.6,0.))):
            for i in range(cnt):
                a=i*2*np.pi/cnt+ringi*.6+rng.uniform(-.2,.2); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); l=L*rng.uniform(.85,1.12)
                m=2 if far==2 else 3 if far else 6
                path=[top+d*l*t+V(0,l*(lift*t-(lift+.32)*t*t),0) for t in np.linspace(.03,1,m)]
                w=[l*.27*np.sin(np.pi*(.16+.8*t))+.02 for t in np.linspace(0,1,m)]
                cols=[ramp(["#8a6a34","#a8883e","#c4a858"],.2+.7*t) if dark>.3 else ramp(["#2c5a32","#47823a","#73a23e","#aebc4c"],.12+.8*t+rng.uniform(-.08,.08)-dark) for t in np.linspace(0,1,m)]
                nr=[norm(d*.25*(j/m)+V(0,1,0)) for j in range(m)]
                for q in ((-1,1) if not far else (0,)):   # two halves folded down from the rib
                    if far: ribbon(M,path,[s]*m,[x*1.15 for x in w],cols,nr,list(np.linspace(0,.4,m)),"frond")
                    else:
                        sv=norm(s*q+V(0,-.42,0)); 
                        half_ribbon(M,path,sv,w,cols,[norm(x+s*q*.5) for x in nr],list(np.linspace(0,.4,m)),q)
        if not far:
            for k,a in enumerate((0,1.0,2.1,3.1,4.2,5.0,5.7)):
                lump(M,top+V(np.cos(a)*(.26+.1*(k%2)),-.2-.25*(k%2),np.sin(a)*(.26+.1*(k%2))),.23,lambda p,d: ramp(["#4a3020","#80582e","#b08844"],d[1]*.5+.5),rng,1,.04)
    return f
def half_ribbon(M,pts,sv,widths,colors,normals,sway,side):
    n=len(pts); P=[];N=[];C=[];U=[];U2=[]
    for i in range(n):
        for j in (0,1):
            P.append(pts[i]+sv*widths[i]*j); N.append(normals[i]); C.append(colors[i]*(1 if j else .9)); U.append((0,sway[i])); U2.append(cell_uv("frond",i/(n-1),.5+.5*j*side))
    F=[]
    for i in range(n-1): a=i*2; F+=[(a,a+1,a+3),(a,a+3,a+2)]
    P=np.array(P); F=M._orient(P,np.array(F),np.array(N)); F=np.vstack([F,F[:,::-1]]); M.add(P,F,N,C,np.array(U),uv2=np.array(U2),occ=.4)

# ---- giant mushrooms
def cap(M,c,r,h,seg,top,rim,gill,up,far=0,glow=.5):
    """a domed cap with a wavy curled rim, pleated glowing gills beneath, leaning along `up`"""
    c=np.asarray(c,float); up=norm(up); ax=norm(np.cross(up,V(.2,0,1))); az=np.cross(ax,up); ph=rng_phase=c[0]*3+c[2]
    wave=lambda a,q: (.07*np.sin(3*a+ph)+.04*np.sin(5*a+ph*2))*q
    def ring_(q,y,a): k=1+wave(a,q)*.8; return c+(ax*np.cos(a)+az*np.sin(a))*q*r*k+up*(y*h+wave(a,q*q)*r*.55)
    prof=[(0,1.0),(.3,.97),(.62,.80),(.86,.50),(1.0,.16),(.97,-.02),(.86,-.04)] if not far else [(0,1.0),(.62,.80),(1.0,.12),(.86,-.04)]
    cols=[ramp(top,v) for v in ((0,.12,.35,.6,.85) if not far else (0,.35,.85))]+([hexc(rim)]*2 if not far else [hexc(rim)])
    glows=[0,0,0,.05,.14,.4,.4] if not far else [0,0,.2,.4]
    def sheet(pr,cl,gl,under):
        P=[];N=[];C=[];U=[]
        for i,(q,y) in enumerate(pr):
            j0,j1=max(i-1,0),min(i+1,len(pr)-1); tq,ty=(pr[j1][0]-pr[j0][0])*r,(pr[j1][1]-pr[j0][1])*h
            for k in range(seg):
                a=2*np.pi*k/seg; yy=y; col=cl[i]
                if under:
                    yy=y+(.07 if k%2 else -.05)*(q>.2)*(q<.85); col=cl[i]*(1.12 if k%2==0 else .62)
                P.append(ring_(q,yy,a)); nn=(ax*np.cos(a)+az*np.sin(a))*(-ty)+up*tq
                N.append(up*(-1 if under else 1) if q==0 else norm(nn)); C.append(np.clip(col,0,1)); U.append((gl[i]*(1.0 if not under or k%2==0 else .55),0))
        F=[]
        for i in range(len(pr)-1):
            for k in range(seg):
                a_,b_=i*seg+k,i*seg+(k+1)%seg; F+=[(a_,b_,a_+seg),(b_,b_+seg,a_+seg)]
        P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,C,np.array(U))
    sheet(prof,cols,glows,False)
    g=hexc(gill)
    sheet([(.86,-.04),(.5,.12),(.14,.26)],[g,g*.92,g*.6],[glow*.9,glow,.15],True)
def stalk(M,rng,base,top,r,far,cols=("#6a6488","#cfc4c0","#efe4d4")):
    mid=mix(base,top,.55)+V(rng.uniform(-.25,.25),0,rng.uniform(-.25,.25))*min(1,r*3)
    pts=[base+V(0,-.3,0),base+V(0,.3,0),mid,top]
    if far: limb(M,pts,[r*1.5,r*1.0,r*.66,r*.8],lambda p,n: ramp(cols,p[1]/(top[1]*.8+.01)),3 if far==2 else 6,cap=False)
    else:
        P=spline(pts,3); limb(M,P,np.interp(np.linspace(0,1,len(P)),[0,.14,.55,1],[r*1.7,r*1.02,r*.66,r*.82]),lambda p,n: ramp(cols,p[1]/(top[1]*.8+.01))*(1+.09*np.sin(np.arctan2(n[2],n[0])*9)),9,cap=False)
MUSH=(( (0,0),4.15,1.95, ["#3b2a72","#54389a","#7a52bc","#b47ad8"],"#f0b8f0","#8ce8e0",(.1,1,-.06)),
      ((1.3,.7),2.5,1.1, ["#1f4a72","#2a6a94","#3a94ac","#6ac8c4"],"#b8f4e0","#f0c8f4",(.3,1,.12)),
      ((-1.05,.8),1.7,.78, ["#6a2a68","#92367c","#bc5492","#e88cb0"],"#ffd0d8","#f8e0b0",(-.34,1,.16)))
DEEP=(( (0,0),4.6,1.8, ["#123a58","#1a5a7a","#2a8a9a","#6ad8c8"],"#c8fff0","#9ffce0",(.2,1,.05)),
      ((1.4,.6),3.0,1.15, ["#22245a","#343a8a","#4a62b8","#8aa8f0"],"#d8e8ff","#a8d0ff",(.36,1,.1)),
      ((-1.1,.8),1.9,.8, ["#12483e","#1e6a58","#38947a","#80d8b0"],"#e0ffe8","#c8ffd0",(-.34,1,.18)))
def mushtree(far,MUSH=None,glow=.5,stalks=("#6a6488","#cfc4c0","#efe4d4")):
    def f(M,rng):
        for n,((x,z),h,r,top,rim,gill,up) in enumerate(MUSH or globals()["MUSH"]):
            up=norm(V(*up)); head=V(x,h,z)+V(up[0],0,up[2])*h*.12
            M.paint=(-.3,.3); stalk(M,rng,V(x,0,z),head+V(0,r*.12,0),r*.17,far,stalks); M.paint=(0,0)
            cap(M,head,r,r*.66,6 if far==2 else 8 if far else 24 if n==0 else 16,top,rim,gill,up,far,min(1.,glow))
            if far: continue
            ax=norm(np.cross(up,V(.2,0,1))); az=np.cross(ax,up)
            for k in range(14 if n==0 else 7):   # pale freckles, raised a little off the skin
                a=k*2.4+x; q=.16+.66*((k*.618+.2)%1); y=np.interp(q,[0,.3,.62,.86,1],[1,.97,.80,.50,.16])*r*.66
                p=head+(ax*np.cos(a)+az*np.sin(a))*q*r*(1+.08*np.sin(3*a+head[0]*3+head[2]))+up*(y+r*.004+(.07*np.sin(3*a+head[0]*3+head[2])+.04*np.sin(5*a+(head[0]*3+head[2])*2))*q*q*r*.55)
                lump(M,p,r*(.035+.045*((k*.37)%1)),lambda p,d: hexc(rim),rng,0,.15,squash=.22,normal_up=1.,glow=.35)
            if n==0:
                cap(M,head-V(0,r*.62,0),r*.3,r*.22,12,["#8a7aa0","#b8aac4","#e4d8ea","#f4ecf8"],"#e0d0ec",gill,V(0,1,0),0,.2)
                for k in range(9):   # threads of light hanging from the rim
                    a=k*.698+.3; p=head+(ax*np.cos(a)+az*np.sin(a))*r*.9+up*(-.02*r)
                    L=rng.uniform(.35,.9); strand(M,rng,p,L,.012,hexc(rim),hexc(gill),2,.6,glow=.5)
                    octa(M,p-V(0,L+.03,0),.04,lambda pp,d: hexc("#e8fff8"),rng,.1,1.3,sway=.6,glow=.9)
        if far: return
        for k,(x,z,h,r) in enumerate(((.55,-.55,.34,.2),(.82,-.3,.22,.13),(-.4,-.7,.26,.15),(-.62,-.45,.16,.1))):
            stalk(M,rng,V(x,0,z),V(x*1.04,h,z*1.04),r*.24,2 if k%2 else 1)
            cap(M,V(x*1.04,h-.02,z*1.04),r,r*.8,8,["#1f6a72","#2a8a90","#48b4ac","#8ae4cc"],"#c8fce8","#b0f8e8",V(x*.2,1,z*.2),1,.7)
        for i in range(7): blades_tuft(M,rng,V(np.cos(i*.9)*.6,0,np.sin(i*.9)*.6))
    return f
def blades_tuft(M,rng,c):
    for i in range(3):
        a=rng.uniform(0,6.3); o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); h=rng.uniform(.25,.5)
        P=np.array([c-s*.035,c+s*.035,c+o*h*.45+V(0,h,0)]); M.add(P,np.array([(0,1,2),(0,2,1)]),[V(0,1,0)]*3,[hexc("#2c5038"),hexc("#2c5038"),hexc("#7ab07a")],np.array([(0,0),(0,0),(0,.4)]),occ=.1)

# ---- bushes
BUSH_C=["#456a38","#577e3e","#6e9444","#88aa4c","#a2bc56"]; BERRY_C=["#47683c","#5a7c40","#709046","#8aa84e","#a4ba58"]
BUSH_P=[(V(0,.72,0),.66),(V(.66,.46,.14),.54),(V(-.62,.44,-.2),.56),(V(.1,.36,.62),.50),(V(-.12,.34,-.6),.47),(V(-.42,.24,.5),.38),(V(.55,.22,-.45),.36)]
BERRY_P=[(V(0,.6,0),.55),(V(.5,.38,.14),.45),(V(-.46,.40,-.16),.46),(V(0,.32,.46),.40),(V(.05,.28,-.45),.34)]
def bush_body(M,rng,parts,stops,per,cell,card,far=False):
    y0=0.; y1=max(c[1]+r*.85 for c,r in parts)
    for c,r in parts:
        n=int(round(per*r**1.5)) if not far else 5
        if far: clump_ball(M,rng,c,r,stops,1,n,r*1.3,cell,y0,y1,.85,0.,hue(rng))
        else: clump_ball(M,rng,c,r,stops,0,n,card,cell,y0,y1,.85,0.,hue(rng))
def bush(M,rng,far=False): bush_body(M,rng,BUSH_P,["#2c5240","#41703a","#628e3a","#8eb040","#bed054"],66,"leaf",.52,far)
def bush_far(M,rng): bush(M,rng,True)
def berries(M,rng,n,r,per):
    for i in range(n):
        c,rr=BERRY_P[i%4]; d=norm(V(np.cos(i*2.4),rng.uniform(.05,.9),np.sin(i*2.4))); p=c+d*rr*V(1,.8,1)*1.04
        for k in range(per):
            q=p+V(rng.uniform(-.08,.08),-.07*k,rng.uniform(-.08,.08))
            octa(M,q,r,lambda pp,dd: ramp(["#7a1030","#d8264a","#ff5a5a","#ffb0a0"],dd[1]*.55+.45),rng,.02,glow=.1)
def berrybush(M,rng): bush_body(M,rng,BERRY_P,BERRY_C,70,"leaf",.5); berries(M,rng,13,.075,2)
def berrybush_far(M,rng): bush_body(M,rng,BERRY_P,BERRY_C,0,"leaf",1.,True); berries(M,rng,6,.09,1)
