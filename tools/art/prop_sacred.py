"""Altars (a ring of carved standing stones round a floating bondstone facet), bondstones, hand tools."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *

UP=V(0,1,0)
def flat(M,pts,cols,out=None,glow=0.,paint=None):
    """one flat convex polygon; `out` says which side is its face"""
    P=np.array(pts,float); n=norm(np.cross(P[1]-P[0],P[2]-P[0]))
    if len(P)>3: n=norm(np.cross(P[2]-P[0],P[3]-P[1]))
    if out is not None and np.dot(n,out)<0: n=-n
    N=np.tile(n,(len(P),1)); F=np.array([(0,i,i+1) for i in range(1,len(P)-1)])
    cols=[cols]*len(P) if np.ndim(cols)==1 else cols
    M.add(P,M._orient(P,F,N),N,np.clip(cols,0,1),(glow,0),uv2=paint if paint else V(*M.paint))

def prism_ring(M,rings,colfn,cap=True,glow=0.,topcol=None):
    """faceted solid through rings of equal size (each an array of points)"""
    for a,b in zip(rings,rings[1:]):
        mid=(a.mean(0)+b.mean(0))/2; n=len(a)
        for i in range(n):
            j=(i+1)%n; q=[a[i],a[j],b[j],b[i]]; out=np.mean(q,0)-mid
            flat(M,q,[colfn(p,out) for p in q],out,glow)
    if cap:
        top=rings[-1]; c=top.mean(0)
        for i in range(len(top)):
            j=(i+1)%len(top); flat(M,[c,top[i],top[j]],topcol if topcol is not None else colfn(c,UP)*1.08,UP,glow)

# ---- altar
THEMES={"verdant_vale":("#7af08a","#e8ffc0"),"whisperwood":("#4ae8b0","#d0fff0"),"mirror_lakes":("#6ac8ff","#e0f8ff"),"sunscar_dunes":("#ffb840","#fff0c0"),
 "gloomfen":("#b0e850","#f0ffc8"),"stormcrest":("#b8a0ff","#fff6a0"),"frostveil":("#8ae8ff","#ffffff"),"cinderlands":("#ff6a28","#ffd880"),
 "sunken_coast":("#38e0d8","#ffd8c8"),"hollow_deep":("#c070ff","#f0d8ff")}
RING=[(i*2*np.pi/7+.22,3.45) for i in range(7)]   # world.gd puts a solid at each of these

def standing(M,rng,a,q,h,c0,c1):
    out=V(np.cos(a),0,np.sin(a)); side=V(-out[2],0,out[0]); base=out*q
    def ring(y,w,d,lean):
        o=base-out*lean+V(0,y,0)
        return np.array([o+side*w*sx+out*d*sz+V(0,rng.uniform(-.03,.03),0) for sx,sz in ((-1,-.55),(-.55,-1),(.55,-1),(1,-.55),(1,.55),(.55,1),(-.55,1),(-1,.55))])
    rows=((-.6,.54,.34,0),(.35,.5,.31,.02),(h*.55,.46,.27,.12),(h*.86,.4,.23,.22),(h,.22,.14,.28))
    def col(p,n):
        v=mix(hexc("#77706e"),hexc("#b8b0a4"),np.clip(p[1]/h,0,1))*(1+.06*np.sin(p[1]*4+p[0]*2))
        return mix(v,hexc("#6c8a48"),smooth(.45,-.1,p[1])*.8+smooth(h*.8,h,p[1])*.55)
    M.paint=(-.6,.7); prism_ring(M,[ring(*r) for r in rows],col); M.paint=(0,0)
    # carved marks on the face that looks to the centre, and a smaller one behind
    for sgn,scale in ((-1,1.),(1,.55)):
        def at(u,y):   # surface point at height y
            ys=[r[0] for r in rows]; d=np.interp(y,ys,[r[2] for r in rows]); lean=np.interp(y,ys,[r[3] for r in rows])
            return base-out*lean+V(0,y,0)+out*sgn*(d+.025)+side*u
        def stroke(u0,y0,u1,y1,wd=.045):
            du,dy=u1-u0,y1-y0; l=np.hypot(du,dy)+1e-6; pu,py=-dy/l*wd*scale,du/l*wd*scale
            flat(M,[at(u0+pu,y0+py),at(u1+pu,y1+py),at(u1-pu,y1-py),at(u0-pu,y0-py)],hexc(c0),out*sgn,.75)
        y=h*.56; s=.2*scale; k=int(rng.integers(0,3))
        for u0,y0,u1,y1 in ((0,1.6,1,0),(1,0,0,-1.6),(0,-1.6,-1,0),(-1,0,0,1.6)): stroke(u0*s,y+y0*s,u1*s,y+y1*s)
        if k==0: stroke(0,y-s*.7,0,y+s*.7)
        elif k==1: stroke(-s*.45,y,s*.45,y)
        else: stroke(-s*.35,y-s*.35,s*.35,y+s*.35)
        if sgn<0:
            for i in range(3): stroke(-.11,h*.3-i*.17,.11,h*.3-i*.17+(.07 if (i+k)%2 else -.07),.028)

def gem(M,c,r,up,down,n,c0,c1,glow,yaw=0.):
    """a floating cut stone: two facet rings, bright at the heart"""
    ang=np.arange(n)*2*np.pi/n+yaw
    ring=lambda y,k,off=0.: [c+V(np.cos(a+off)*r*k,y,np.sin(a+off)*r*k) for a in ang]
    a,b=ring(up*.22,.82),ring(-down*.12,1.,np.pi/n); top,bot=c+V(0,up,0),c-V(0,down,0)
    pale,deep=hexc(c1),hexc(c0)
    for i in range(n):
        j=(i+1)%n; t=1.0 if i%2 else .86
        for tri,cols in (((top,a[i],a[j]),(pale,deep,deep)),((a[i],b[i],a[j]),(deep,pale,deep)),((b[i],b[j],a[j]),(pale,pale,deep)),((bot,b[j],b[i]),(deep*.7,pale,pale))):
            flat(M,list(tri),[np.clip(x*t,0,1) for x in cols],np.mean(tri,0)-c,glow*(1. if i%2 else .7))

def altar(theme):
    c0,c1=THEMES.get(theme,("#6ff0e0","#e0fffa"))
    def f(M,rng):
        g=np.random.default_rng(5)
        def slab(y0,y1,R,n,shade,turn):
            ang=np.arange(n)*2*np.pi/n+turn; rr=R*g.uniform(.95,1.05,n)
            ring=lambda y,k: np.array([V(np.cos(a)*q*k,y,np.sin(a)*q*k) for a,q in zip(ang,rr)])
            col=lambda p,nn: mix(hexc("#6e6668"),hexc("#aaa296"),.5+.5*nn[1] if np.linalg.norm(nn) else .5)*shade
            prism_ring(M,[ring(y0,1.02),ring(y1-.05,1.),ring(y1,.96)],col,cap=False)
            top=ring(y1,.96); inner=ring(y1+.01,.6)
            for i in range(n):   # paving stones, each its own tone
                j=(i+1)%n; flat(M,[top[i],top[j],inner[j],inner[i]],hexc("#a49c90")*shade*g.uniform(.86,1.1),UP)
                flat(M,[V(0,y1+.01,0),inner[i],inner[j]],hexc("#b4aca0")*shade*g.uniform(.92,1.06),UP)
        M.paint=(-.6,1.); slab(-.9,.1,3.95,18,.9,0.); slab(-.2,.26,2.5,12,1.02,.2); slab(.1,.44,1.15,8,.94,.4); M.paint=(0,0)
        for R,y,w,n in ((3.05,.125,.07,48),(1.75,.285,.06,32)):   # inlaid light
            for i in range(n):
                if i%8==7: continue
                a,b=i*2*np.pi/n,(i+1)*2*np.pi/n; p=lambda q,rr: V(np.cos(q)*rr,y,np.sin(q)*rr)
                flat(M,[p(a,R-w),p(b,R-w),p(b,R+w),p(a,R+w)],hexc(c0),UP,.6)
        for i,(a,q) in enumerate(RING):
            standing(M,g,a,q,(3.3,2.5,2.9,2.3,3.1,2.6,2.8)[i],c0,c1)
            d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0])
            flat(M,[d*3.05+s*.05+V(0,.13,0),d*1.82+s*.03+V(0,.13,0),d*1.82-s*.03+V(0,.13,0),d*3.05-s*.05+V(0,.13,0)],hexc(c0),UP,.45)
        gem(M,V(0,2.05,0),.52,1.05,.8,6,c0,c1,.8)
        for i in range(6):
            a=i*1.047+.5; p=V(np.cos(a)*(.95+.12*(i%2)),1.55+.28*((i*5)%4),np.sin(a)*(.95+.12*(i%2)))
            gem(M,p,.085,.2,.14,4,c0,c1,.9,a)
        for i in range(5):   # the cradle under the gem
            a=i*1.2566; d=V(np.cos(a),0,np.sin(a))
            limb(M,[d*.75+V(0,.4,0),d*.82+V(0,.82,0),d*.55+V(0,1.12,0)],[.14,.09,.02],lambda p,n: mix(hexc("#6e6668"),hexc("#b8b0a4"),p[1]),5,cap=False)
        flat(M,[V(np.cos(i*.785)*.42,.455,np.sin(i*.785)*.42) for i in range(8)],hexc(c1),UP,.75)
    return f

# ---- bondstones: about a hand's width, origin at the middle
def band(M,R,tilt,w,col,glow=0.,n=20,spin=0.):
    ax=norm(V(np.sin(tilt)*np.cos(spin),np.cos(tilt),np.sin(tilt)*np.sin(spin))); u=norm(np.cross(ax,V(.3,.1,1))); v=np.cross(ax,u)
    p=lambda a,h,k: (u*np.cos(a)+v*np.sin(a))*R*k+ax*h
    for i in range(n):
        a,b=i*2*np.pi/n,(i+1)*2*np.pi/n
        flat(M,[p(a,-w,1.),p(b,-w,1.),p(b,0,1.09),p(a,0,1.09)],col*.82,p((a+b)/2,0,1),glow)
        flat(M,[p(a,0,1.09),p(b,0,1.09),p(b,w,1.),p(a,w,1.)],col*1.15,p((a+b)/2,0,1),glow)

def stone_rough(M,rng):
    """a river pebble with light in its veins, lashed with cord"""
    v,f=ico(1); d=norm(v); P=d*.15*(1+.12*rng.uniform(-1,1,len(v)))[:,None]*V(1,.9,1)
    for tri in f:
        q=P[tri]; c=q.mean(0); tone=rng.uniform(.9,1.12)
        flat(M,list(q),mix(hexc("#6c6660"),hexc("#aaa294"),.5+c[1]*3)*tone,c)
    for tilt,spin in ((.5,0.),(-.62,1.9)): band(M,.155,tilt,.014,hexc("#8a5a34"),0.,14,spin)
    for i,dd in enumerate(((.5,.2,1),(-1,-.1,.4),(.2,.9,-.6),(.6,-.4,-.8))):
        gem(M,norm(V(*dd))*.145,.034,.045,.04,4,"#38c8b0","#d0fff4",.85,i)

def stone_carved(M,rng):
    """a cut blue stone in two silver rings"""
    gem(M,V(0,0,0),.145,.175,.175,8,"#2a6ab8","#b8f4ff",.5)
    for tilt,spin in ((.16,0.),(1.57,.4)): band(M,.162,tilt,.016,hexc("#d8d8d0"),.1,20,spin)
    for s in (-1,1): gem(M,V(0,s*.19,0),.038,.05,.05,4,"#48e0ff","#ffffff",.9)

def stone_runed(M,rng):
    """a violet heart in a turning cage of gold"""
    gem(M,V(0,0,0),.125,.17,.17,6,"#6a30b0","#f0b0ff",.75)
    for tilt,spin in ((.35,0.),(1.57,0.),(1.57,1.57)): band(M,.182,tilt,.011,hexc("#e8b848"),.12,20,spin)
    for d in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
        gem(M,V(*d)*.195,.024,.034,.034,4,"#e070ff","#ffe8ff",1.)

def stone_firstborn(M,rng):
    """a warm white pearl of light held in golden leaves"""
    v,f=ico(2); d=norm(v); M.add(d*.12,f,d,[mix(hexc("#ffd890"),hexc("#fffaf0"),.5+.5*x[1]) for x in d],(.7,0))
    gold=hexc("#e8b040")
    for s,off in ((-1,0.),(1,.63)):
        for i in range(5):
            a=i*1.2566+off; o=V(np.cos(a),0,np.sin(a)); t=V(-o[2],0,o[0])
            base=V(0,s*.135,0); l,r_=o*.14+t*.07+V(0,s*.075,0),o*.14-t*.07+V(0,s*.075,0); tip=o*.185+V(0,-s*.035,0)
            flat(M,[base,l,tip],[gold*.8,gold*1.1,hexc("#fff0b0")],o+V(0,s,0),.15); flat(M,[base,tip,r_],[gold*.8,hexc("#fff0b0"),gold*.92],o+V(0,s,0),.15)
    band(M,.19,.45,.008,hexc("#ff9a48"),.6,24)

# ---- tools: grip at the origin, handle up +Y, working edge towards -Z
def slab_shape(M,outline,thick,cols,edge=None):
    """a forged head: outline in (z,y), thick in x, thinning to `edge` share at the flagged points"""
    pts=[(z,y,t) for z,y,t in outline]; cz=np.mean([p[0] for p in pts]); cy=np.mean([p[1] for p in pts]); mid=V(0,cy,cz)
    body,lit=cols
    for s in (-1,1):
        ring=[V(s*thick*t,y,z) for z,y,t in pts]; hub=V(s*thick*1.15,cy,cz)
        for i in range(len(ring)):
            a,b=ring[i],ring[(i+1)%len(ring)]
            flat(M,[hub,a,b],[body,lit if pts[i][2]<.4 else body*1.05,lit if pts[(i+1)%len(ring)][2]<.4 else body*.92],V(s,0,0))
    for i in range(len(pts)):
        (z0,y0,t0),(z1,y1,t1)=pts[i],pts[(i+1)%len(pts)]
        q=[V(-thick*t0,y0,z0),V(-thick*t1,y1,z1),V(thick*t1,y1,z1),V(thick*t0,y0,z0)]
        flat(M,q,lit if t0<.4 and t1<.4 else body*1.12,np.mean(q,0)-mid)

def tool(kind):
    def f(M,rng):
        L=.64 if kind!="hammer" else .44
        wood=lambda p,n: mix(hexc("#6e4628"),hexc("#b8895a"),np.clip(p[1]/L,0,1))*(1+.12*np.sin(p[1]*34+p[0]*90))
        limb(M,[V(0,-.12,.008),V(0,.1,.006),V(0,L*.62,-.01),V(0,L+.015,0)],[.027,.021,.019,.022],wood,7)
        lump(M,V(0,-.125,.008),.033,lambda p,n: hexc("#5a3824"),rng,1,.04,squash=.7)
        for i in range(6):   # leather wrap round the grip
            y=-.07+i*.033; band(M,.026,.2,.012,hexc("#8a3a2c" if i%2 else "#6e2c24"),0.,8,i*2.1) if False else limb(M,[V(0,y,.007),V(0,y+.026,.007)],[.0275,.0262],lambda p,n: hexc("#8c4030" if i%2 else "#62281e"),8,cap=False)
        steel=(hexc("#7c8894"),hexc("#eef6fa"))
        if kind=="axe":
            y=L-.06
            slab_shape(M,[(.05,y+.055,1),(-.03,y+.05,1),(-.11,y+.085,.8),(-.2,y+.14,.1),(-.235,y+.04,.08),(-.23,y-.05,.08),(-.17,y-.14,.1),(-.1,y-.075,.8),(-.03,y-.045,1),(.05,y-.05,1),(.085,y,1)],.03,steel)
        elif kind=="pick":
            y=L-.04
            slab_shape(M,[(.0,y+.07,1),(-.12,y+.055,.8),(-.23,y+.0,.5),(-.31,y-.09,.05),(-.21,y-.035,.6),(-.1,y-.005,.9),(0,y-.025,1),(.1,y-.005,.9),(.21,y-.035,.6),(.31,y-.09,.05),(.23,y+.0,.5),(.12,y+.055,.8)],.028,steel)
        else:
            y=L
            ring=lambda z,w: np.array([V(np.cos(a)*w,y+np.sin(a)*w,z) for a in np.arange(8)*np.pi/4+np.pi/8])
            for i,(z0,w0,z1,w1,c) in enumerate(((-.115,.05,-.1,.064,"#d8e2e8"),(-.1,.064,-.05,.058,"#8a94a0"),(-.05,.066,.05,.066,"#6c7480"),(.05,.058,.085,.05,"#8a94a0"))):
                a,b=ring(z0,w0),ring(z1,w1)
                for j in range(8):
                    q=[a[j],a[(j+1)%8],b[(j+1)%8],b[j]]; flat(M,q,hexc(c),np.mean(q,0)-V(0,y,(z0+z1)/2))
            flat(M,list(ring(-.115,.05)),hexc("#c8d2da"),V(0,0,-1)); flat(M,list(ring(.085,.05)),hexc("#8a94a0"),V(0,0,1))
        limb(M,[V(0,L-.1,-.002),V(0,L-.07,-.002)],[.029,.029],lambda p,n: hexc("#e0b050"),8,cap=False)
    return f
