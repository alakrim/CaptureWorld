"""Trees and bushes: a tapered trunk with roots, limbs running into rounded tufts of leaf cards over a
small dark core. Near and far versions share the tuft layout and the colour ramp so nothing pops.

Vertex channels of every prop mesh, for whoever moves them (wind):
  UV.y     bend weight: 0 where it is rooted or stiff, up to 1 at free tips (leaf cards, fronds, blades).
  UV.x     own light (glow), not for wind.      UV2  leaf-atlas coordinate or paint mode, see prop_kit.py.
  COLOR.a  LOD marker.
  No channel is free for a per-clump phase: take it from the model-space position instead,
  e.g. phase = dot(floor(VERTEX * 0.8), vec3(2.1, 1.3, 3.7)), which is steady within one tuft."""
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

# ---- broadleaf crowns: separate rounded clumps of leaves, each lit as one ball of its own (sunny on top,
# shaded beneath), with sky and boughs between the outer ones. Leaf cards lie flat on a small leafy core
LIT=norm(V(-.55,.72,.42))
def leaf_clump(M,rng,c,r,stops,far,cards,y0,y1,cell="leaf",squash=.76,tint=1.):
    c=np.asarray(c,float); q=V(1,squash,1)
    def color(d,sh=0.):
        t=.46+.38*d[1]+.20*float(np.dot(d,LIT))+.14*((c[1]+d[1]*r*squash-y0)/(y1-y0)-.5)+sh
        return np.clip(ramp(stops,t)*(1+.04*noise3(c+d*r,1.3))*tint,0,1)
    lit=lambda d: norm(d+V(0,.22,0))
    v,f=ico(0)
    k=(.80 if far==2 else .74 if far else .70)*r*(1+rng.uniform(-.14,.14,len(v)))
    P=c+v*k[:,None]*q; i=f.reshape(-1); T=P[i]; F=np.arange(len(i)).reshape(-1,3)
    fn=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]); bad=np.einsum("ij,ij->i",fn,(T[0::3]+T[1::3]+T[2::3])/3-c)<0; F[bad]=F[bad][:,::-1]
    uv=np.array([cell_uv(cell,*((.5,.22),(.27,.68),(.73,.68))[j%3]) for j in range(len(i))])
    M.add(T,F,np.array([lit(d) for d in v])[i],np.array([color(d,-.06) for d in v])[i],(0,.1),uv2=uv,occ=.2)
    h=r*(.66 if far==2 else .56 if far else .42)
    for j,d in enumerate(fib(cards,rng)):
        d=norm(d+rng.normal(0,.16,3))
        if d[1]<-.7 and j%2: continue
        p=c+d*r*q*rng.uniform(.78,.93); face=norm(d/q+rng.normal(0,.22,3))
        up=V(0,1,0)+rng.normal(0,.5,3); up=norm(up-face*np.dot(up,face)); side=np.cross(up,face)
        w=h*rng.uniform(.85,1.15); Q=[p+side*x*w+up*y*w for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
        D=[norm((x-c)/(q*r)) for x in Q]; sh=rng.uniform(-.05,.05)
        flip=rng.random()<.5; uvq=[cell_uv(cell,(1-u) if flip else u,v_) for u,v_ in ((0,0),(1,0),(1,1),(0,1))]
        quad(M,Q,[lit(x) for x in D],[color(x,sh) for x in D],uvq,.2,both=False,occ=.2)
def clumps_of(rng,c,rx,up,down,r,ring,inner=3):
    """where the clumps of a crown sit: one heart, a ring round the middle, a few above, one on top"""
    c=V(*c); a0=rng.uniform(0,6.3); out=[(c+V(0,up*.22,0),r*1.18)]
    for i in range(ring):
        a=a0+i*2*np.pi/ring+rng.uniform(-.2,.2); y=(-.42 if i%2 else .02)*down+rng.uniform(-.25,.25)
        out.append((c+V(np.cos(a)*(rx-r*.8),y,np.sin(a)*(rx-r*.8))*V(1,1,1),r*rng.uniform(.82,1.04)))
    for i in range(inner):
        a=a0+.6+i*2*np.pi/inner+rng.uniform(-.25,.25)
        out.append((c+V(np.cos(a)*rx*.48,up*rng.uniform(.45,.62),np.sin(a)*rx*.48),r*rng.uniform(.8,1.0)))
    out.append((c+V(rng.uniform(-.3,.3),up-r*.62,rng.uniform(-.3,.3)),r*.86))
    return out
def crown(M,rng,far,cl,stops,cards,cell="leaf",tint=1.,squash=.76):
    y0=min(c[1]-r*squash for c,r in cl); y1=max(c[1]+r*squash for c,r in cl)
    for k,(c,r) in enumerate(cl):
        h=rng.uniform(-1,1)
        leaf_clump(M,rng,c,r,stops,far,max(3,int(round(cards*(r/np.mean([x for _,x in cl]))**1.6))),y0,y1,cell,squash,tint*np.array([1+.06*h,1+.015*h,1-.07*h]))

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

# A broadleaf crown is one full mass of many overlapping leafy lobes: deep green and cool below and away from
# the sun, warm yellow-green on top, its edge ragged with cut-out leaf cards. The boughs are inside it.
OAKS=(  # three habits: crown centre, half widths (across, up, down), lobe size, lean
    dict(c=(0,6.4,0),rx=4.45,up=3.9,down=3.7,r=1.55,lean=.18),
    dict(c=(.4,6.2,0),rx=4.9,up=3.5,down=3.4,r=1.55,lean=-.22),
    dict(c=(-.1,6.9,0),rx=3.9,up=4.6,down=4.1,r=1.5,lean=.08))
OAK_C=["#335236","#42683c","#567f3e","#7e9c44","#bcbc54"]
def lobes_of(rng,c,rx,up,down,r,n):
    """lobes spread over an uneven egg, and a great dark one at its heart"""
    c=V(*c); out=[(c+V(0,-.2,0),min(rx,up)*(.62 if n>12 else .74),True)]
    for d in fib(n,rng):
        d=norm(d+rng.normal(0,.12,3)); k=r*rng.uniform(.82,1.14)*(.86 if d[1]<-.45 else 1.)
        reach=V(rx-k*.72,(up if d[1]>0 else down)-k*.66,rx-k*.72)*rng.uniform(.88,1.06)
        out.append((c+d*reach,k,False))
    return out
def full_crown(M,rng,far,cl,c,rx,up,down,stops,cards,cell="leaf"):
    c=V(*c); R=V(rx,max(up,down),rx)
    for lc,r,heart in cl:
        warm=rng.uniform(-1,1); tint=V(1+.07*warm,1+.02*warm,1-.08*warm)
        def color(p,d,sh=0.):
            u=(p-c)/R; t=.40+.17*d[1]+.12*float(np.dot(d,LIT))+.34*u[1]+.16*float(np.dot(u,LIT))+sh-(.16 if heart else 0.)
            return np.clip(ramp(stops,t)*(1+.05*noise3(p,1.3))*tint,0,1)
        nrm=lambda p,d: norm(d*.65+(p-c)/R*.75+V(0,.3,0))
        v,f=ico(0); k=r*(.9 if heart else .76 if not far else .60)*(1+rng.uniform(-.14,.14,len(v))); P=lc+v*k[:,None]*V(1,.82,1); i=f.reshape(-1); T=P[i]; F=np.arange(len(i)).reshape(-1,3)
        fn=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]); bad=np.einsum("ij,ij->i",fn,(T[0::3]+T[1::3]+T[2::3])/3-lc)<0; F[bad]=F[bad][:,::-1]
        uv=np.array([cell_uv(cell,*((.5,.22),(.27,.68),(.73,.68))[j%3]) for j in range(len(i))])
        M.add(T,F,np.array([nrm(P[j],v[j]) for j in range(len(v))])[i],np.array([color(P[j],v[j],-.07) for j in range(len(v))])[i],(0,.1),uv2=uv,occ=.2)
        if heart: continue
        h=r*(.86 if far==2 else .80 if far else .48)
        for j,d in enumerate(fib(cards,rng)):
            d=norm(d+rng.normal(0,.18,3))
            if np.dot(d,norm(lc-c))<-.45: continue          # the side turned into the crown is never seen
            p=lc+d*r*V(1,.82,1)*rng.uniform(.8,1.02); face=norm(d+rng.normal(0,.4,3))
            u_=V(0,1,0)+rng.normal(0,.5,3); u_=norm(u_-face*np.dot(u_,face)); side=np.cross(u_,face)
            w=h*rng.uniform(.82,1.2); Q=[p+side*x*w+u_*y*w for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
            sh=rng.uniform(-.06,.07); flip=rng.random()<.5; uvq=[cell_uv(cell,(1-a) if flip else a,b_) for a,b_ in ((0,0),(1,0),(1,1),(0,1))]
            quad(M,Q,[nrm(x,norm(x-lc)) for x in Q],[color(x,norm(x-lc),sh) for x in Q],uvq,.22,both=False,occ=.2)

def oak_of(v,leaves=None,moss=None):
    def mk(far):
        def f(M,rng):
            o=OAKS[v]; lean=o["lean"]; shape=np.random.default_rng(40+v); env=(o["c"],o["rx"],o["up"],o["down"])
            cl=lobes_of(shape,*env,o["r"]*(1.6 if far==2 else 1.32 if far else 1.),5 if far==2 else 10 if far else 22); tips=[c for c,r,h in cl[1::3]]
            trunk=[V(0,-.45,0),V(.02,.35,0),V(lean*.6,1.6,.06),V(lean*.2,2.9,0),V(-lean*.4,4.8,-.06),V(lean,7.4,-.1)]
            col=bark("#5e4236","#96704a",moss="#567a2e",moss_amt=.5 if far else 1.5)
            M.paint=(-.9,.22)
            if far==2: limb(M,[trunk[0],trunk[-3]],[.55,.35],col,3,cap=False)
            else:
                rad=[.82,.54,.45,.36,.22,.08]
                if far: limb(M,trunk,rad,col,5,cap=False)
                else:
                    pts=spline(trunk,3); limb(M,pts,np.interp(np.linspace(0,1,len(pts)),np.linspace(0,1,len(rad)),rad),col,10,ridge=.12,rng=rng,cap=False)
                    roots(M,rng,6,.54,1.25,col)
                for k,c in enumerate(tips[:3 if far else 6]):      # heavy boughs fork low and are lost in the leaves
                    a=V(lean*.4,shape.uniform(2.2,3.4),0); m=mix(a,c,.5)+V(0,.5,0)
                    limb(M,[a,m,c] if far else spline([a,m,c],2),[.28,.15,.04] if far else np.linspace(.3,.05,5),col,3 if far else 6,cap=False)
            M.paint=(0,0)
            full_crown(M,shape,far,cl,*env,leaves or OAK_C,4 if far==2 else 8 if far else 24)
            if moss and far!=2:      # Whisperwood: beards of pale moss under the boughs, and a few lights asleep in them
                g=np.random.default_rng(90+v); c=V(*o["c"])
                for i in range(12 if far else 30):
                    a=i*2.39996; q=np.sqrt((i+.5)/(12 if far else 30)); y=-o["down"]*np.sqrt(max(0,1-q*q*.8))*.8
                    p=c+V(np.cos(a)*o["rx"]*q*.9,y,np.sin(a)*o["rx"]*q*.9)
                    strand(M,g,p,g.uniform(.7,1.9),.34 if far else .17,hexc(moss[0]),hexc(moss[1]),2 if far else 4,.5)
                if not far:
                    for i in range(9):
                        a=i*2.39996+1.; q=g.uniform(.35,.9); p=c+V(np.cos(a)*o["rx"]*q,-o["down"]*g.uniform(.5,.95),np.sin(a)*o["rx"]*q)
                        lump(M,p,.09,lambda p_,d: hexc("#d8ffc8"),g,0,.1,glow=.8)
        return f
    return mk
oak,oak_b,oak_c=oak_of(0),oak_of(1),oak_of(2)
WOOD_C=["#1c3a3c","#27504a","#356a50","#5a8e52","#a0b860"]
mossoak=oak_of(2,WOOD_C,("#5a7c58","#b0c8a0"))

BIRCH_L=["#34543a","#486c3e","#638a40","#88a64a","#b8c660"]
def birch(far):
    def f(M,rng):
        shape=np.random.default_rng(52); env=((0,6.6,0),2.85,3.9,3.5)
        cl=lobes_of(shape,*env,1.05*(1.6 if far==2 else 1.32 if far else 1.),5 if far==2 else 9 if far else 20); tips=[c for c,r,h in cl[1::3]]
        white,shade,moss=hexc("#eeeadc"),hexc("#cfcabc"),hexc("#62803a")
        def col(p,n):
            q=mix(white,shade,smooth(-.2,.8,-n[0]))*(1+.04*noise3(p,2.3))
            return mix(q,moss*(1+.2*noise3(p,5.)),smooth(.55,.05,p[1]+.22*noise3(p,4.,1.)))
        trunk=[V(0,-.45,0),V(-.02,.3,0),V(.2,2.1,.06),V(.08,4.2,.02),V(.02,6.4,-.04),V(.3,8.4,0)]; rad=[.38,.25,.19,.155,.1,.04]
        at,wide=trunk_and_boughs(M,rng,far,trunk,rad,tips,col,(-.12,.6),(4,.55),8)
        full_crown(M,shape,far,cl,*env,BIRCH_L,4 if far==2 else 7 if far else 23,"small")
        if far: return
        dark=hexc("#3e3934")
        for k in range(16):   # lenticels: short dark dashes across the bark
            y=rng.uniform(.6,3.2); a=k*2.4; o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); r=float(wide(y))*1.06; w=r*rng.uniform(.45,.85); h=rng.uniform(.018,.045); c=at(y)+o*r
            P=np.array([c-s*w-o*r*.22,c+V(0,h,0),c+s*w-o*r*.22,c-V(0,h,0)]); N=np.tile(o,(4,1)); M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,[dark]*4,(0,0),occ=0.)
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
        shape=np.random.default_rng(61)
        cl=clumps_of(shape,(0,13.0,0),9.2,8.0,4.6,2.7,8,5)+[(V(np.cos(a)*3.6,13.4+1.2*np.sin(a*3),np.sin(a)*3.6),2.6) for a in (.5,2.6,4.7)]; tips=[c for c,r in cl]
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
        stops=["#1e3c34","#2c5240","#416c42","#688c46","#b0b454"]
        env=((0,13.2,0),9.6,8.2,5.0); g=np.random.default_rng(62)
        lobes=lobes_of(g,*env,3.4 if far==2 else 2.9 if far else 2.45,7 if far==2 else 16 if far else 36)
        full_crown(M,g,far,lobes,*env,stops,4 if far==2 else 9 if far else 30)
        if far==2: return
        sage,pale=hexc("#31522f"),hexc("#5c8044")
        for k in range(10 if far else 30):   # beards of moss under the crown
            a=k*2.4; q=rng.uniform(.35,.9); d=norm(V(np.cos(a)*q,-.75,np.sin(a)*q))
            c_,r_=cl[1+k%8]
            strand(M,rng,c_+d*r_*V(.8,.6,.8),rng.uniform(.5,1.4),.9 if far else .55,sage,pale,2 if far else 4)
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
        trunk=lambda t: V(2.1*abs(t)**1.9-.3*np.sin(t*np.pi),7.0*t,0)
        ts=np.linspace(-.05,1,5 if far else 23); pts=np.array([trunk(t) for t in ts])
        rr=np.linspace(.3,.16,len(pts))
        if not far: rr=rr*(1+.2*(np.arange(len(pts))%2)); rr[0]*=1.45; rr[1]*=1.15   # ringed
        M.paint=(-.4,1.6)
        limb(M,pts,rr,lambda p,n: ramp(["#7a5c3e","#a68258","#c8a674"],p[1]/7.)*(1+.2*np.sin(p[1]*13.5)),5 if far else 8,cap=False)
        M.paint=(0,0); top=trunk(1.)+V(0,.05,0)
        green=["#1f5038","#3a7c3a","#74ac3c","#d0d052"]
        # fronds of three ages: young ones stand, grown ones arch, old ones hang; (count, length, rise, fall, shade)
        ages=((7,4.5,1.0,1.25,0.),(5,3.2,1.6,1.0,-.14),(6,4.2,.4,1.5,.1),(2,2.8,-.25,.7,.6))
        if far==2: ages=((7,4.4,.8,1.3,0.),)
        elif far: ages=((6,4.3,.9,1.3,0.),(4,3.0,1.5,1.0,-.1))
        k=0
        for cnt,L,rise,fall,dark in ages:
            for i in range(cnt):
                a=k*2.39996+rng.uniform(-.25,.25); k+=1; d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); l=L*rng.uniform(.86,1.14)
                m=3 if far==2 else 4 if far else 8; up=rise*rng.uniform(.8,1.2)
                path=[top+d*l*t*(1-.12*t)+V(0,l*(up*t-fall*t*t)*.55,0) for t in np.linspace(.02,1,m)]
                w=[l*.30*np.sin(np.pi*(.14+.82*t))+.02 for t in np.linspace(0,1,m)]
                cols=[ramp(["#8a6a34","#a8883e","#c4a858"],.2+.7*t) if dark>.3 else ramp(green,.15+.75*t+rng.uniform(-.08,.08)-dark) for t in np.linspace(0,1,m)]
                nr=[norm(d*.45*(j/m)+V(0,1,0)) for j in range(m)]
                if far: ribbon(M,path,[s]*m,[x*1.2 for x in w],cols,nr,list(np.linspace(0,.4,m)),"frond")
                else:   # two halves folded down from the rib, so it shows its breadth from the side
                    for q in (-1,1): half_ribbon(M,path,norm(s*q+V(0,-.6,0)),w,cols,[norm(x+s*q*.5) for x in nr],list(np.linspace(0,.4,m)),q)
                    limb(M,path[:-1],np.linspace(.055,.015,m-1),lambda p,n: hexc("#9aa63c"),3,cap=False)
        if not far:
            for k,a in enumerate((0,1.0,2.1,3.1,4.2,5.0,5.7)):
                lump(M,top+V(np.cos(a)*(.28+.1*(k%2)),-.25-.25*(k%2),np.sin(a)*(.28+.1*(k%2))),.24,lambda p,d: ramp(["#4a3020","#80582e","#b08844"],d[1]*.5+.5),rng,1,.04)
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

# ---- bushes: round domes of leaves in one green, soft light on top, dark only down at the foot
BUSH_C=["#27432c","#345a30","#4c7836","#709840","#a2ba54"]
BUSH_P=[(V(0,.64,0),.62),(V(.60,.46,.14),.50),(V(-.58,.44,-.2),.52),(V(.1,.38,.56),.47),(V(-.12,.38,-.54),.45),(V(-.56,.24,.40),.38),(V(.62,.24,-.40),.36),(V(.28,.80,.18),.38),(V(-.30,.74,.16),.36)]
BERRY_P=[(V(0,.6,0),.57),(V(.5,.38,.14),.47),(V(-.46,.40,-.16),.48),(V(0,.32,.46),.42),(V(.05,.28,-.45),.36)]
def bush_dome(M,rng,c,r,stops,far,cards,top,sub):
    """one lobe of a bush, made like a lobe of a crown: a small leafy heart and cut-out cards that fray its edge"""
    c=np.asarray(c,float); q=V(1,.88,1); mid=V(0,.2,0)
    def color(p,d,sh=0.):
        h=np.clip(p[1]/top,0,1); t=.02+.52*smooth(0.,.75,h)+.24*d[1]+.14*float(np.dot(d,LIT))+.12+sh
        return np.clip(ramp(stops,t)*(1+.04*noise3(p,2.3)),0,1)
    lit=lambda p,d: norm(d*.6+norm(p-mid)*.55+V(0,.35,0))
    v,f=ico(0); P=c+v*(r*(.78 if far else .62)*(1+rng.uniform(-.18,.18,len(v))))[:,None]*q; P[:,1]=np.maximum(P[:,1],.02); i=f.reshape(-1); T=P[i]; F=np.arange(len(i)).reshape(-1,3)
    fn=np.cross(T[1::3]-T[0::3],T[2::3]-T[0::3]); bad=np.einsum("ij,ij->i",fn,(T[0::3]+T[1::3]+T[2::3])/3-c)<0; F[bad]=F[bad][:,::-1]
    uv=np.array([cell_uv("leaf",*((.5,.22),(.27,.68),(.73,.68))[j%3]) for j in range(len(i))])
    M.add(T,F,np.array([lit(c+d*r,d) for d in v])[i],np.array([color(P[j],v[j],-.08) for j in range(len(v))])[i],(0,.08),uv2=uv,occ=.1)
    for d in fib(cards,rng):
        d=norm(d+rng.normal(0,.2,3))
        if d[1]<-.35: continue
        p=c+d*r*q*rng.uniform(.82,1.12); p[1]=max(p[1],.12); face=norm(d+rng.normal(0,.45,3))
        up=V(0,1,0)+rng.normal(0,.6,3); up=norm(up-face*np.dot(up,face)); side=np.cross(up,face)
        w=r*(.66 if far else .46)*rng.uniform(.8,1.2); Q=[p+side*x*w+up*y*w for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
        for x in Q: x[1]=max(x[1],0.)
        D=[norm((x-c)/(q*r)) for x in Q]; sh=rng.uniform(-.06,.08)
        uvq=[cell_uv("leaf",u,v_) for u,v_ in ((0,0),(1,0),(1,1),(0,1))]
        quad(M,Q,[lit(x,y) for x,y in zip(Q,D)],[color(x,y,sh) for x,y in zip(Q,D)],uvq,.18,both=False,occ=.08)
def bush_body(M,rng,parts,stops,per,far=False):
    top=max(c[1]+r*.88 for c,r in parts)
    for k,(c,r) in enumerate(parts):
        if far and k>6: break
        bush_dome(M,rng,c,r*(1.1 if far else 1),stops,far,6 if far else int(round(per*r**1.3)),top,0)
def blooms(M,rng,parts,n,cols,r):
    for i in range(n):
        c,rr=parts[i%len(parts)]; d=norm(V(np.cos(i*2.4),rng.uniform(.25,1.),np.sin(i*2.4))); p=c+d*rr*V(1,.88,1)*1.06
        for k in range(2):     # a spray of little blossoms, never one flat chip
            off=rng.uniform(-1,1,3)*r*2.2; off-=d*float(np.dot(off,d))
            octa(M,p+off,r*rng.uniform(.6,.9),lambda pp,dd: ramp(cols,dd[1]*.5+.5),rng,.05,squash=.8,glow=.05)
def bush(M,rng,far=False):
    bush_body(M,rng,BUSH_P,BUSH_C,34,far)
    if not far: blooms(M,rng,BUSH_P,4,["#d8c470","#fff0b0","#fffef2"],.034)
def bush_far(M,rng): bush(M,rng,True)
def bush_horizon(M,rng):     # the middle distance: three little domes, 24 triangles
    for c,r in ((V(0,.62,0),.82),(V(.72,.4,.1),.56),(V(-.66,.42,-.12),.6)):
        octa(M,c,r*1.05,lambda p,d: ramp(BUSH_C,np.clip(.25+.45*d[1]+.2*p[1],0,1)),rng,.16,squash=.85)
def berries(M,rng,n,r,per):
    """hanging bunches of round berries, each with its own small shine; per 1 is the far step's single bead"""
    v,f=ico(0); lit=norm(V(.4,.75,.5))
    for i in range(n):
        c,rr=BERRY_P[i%4]; d=norm(V(np.cos(i*2.4),rng.uniform(.05,.9),np.sin(i*2.4))); p=c+d*rr*V(1,.8,1)*1.08
        side=norm(np.cross(d,V(0,1,0)))
        for k in range(per):
            ox,oy=((0,0),(-.9,-.55),(.9,-.5),(-.05,-1.15),(.15,.75),(-.4,-1.8))[k]
            q=p+side*ox*r*1.15+V(0,oy*r*1.15,0)+d*rng.uniform(-.5,.6)*r
            P=q+v*r*rng.uniform(.88,1.12)
            if per==1: octa(M,q,r*1.3,lambda pp,dd: ramp(["#7a1030","#d8264a","#ff5a5a","#ffb0a0"],dd[1]*.55+.45),rng,.02,glow=.1); continue
            col=np.array([ramp(["#5c0a2c","#a81440","#e8304c","#ff6a58","#ffd8cc"],np.clip(.30+.30*x[1]+.62*max(0.,float(np.dot(x,lit)))**3,0,1)) for x in v])
            M.add(P,M._orient(P,np.array(f),v),v,col,(.08,.08),occ=.0)
def berrybush(M,rng): bush_body(M,rng,BERRY_P,BUSH_C,42); berries(M,rng,11,.047,6)
def berrybush_far(M,rng): bush_body(M,rng,BERRY_P,BUSH_C,0,True); berries(M,rng,6,.1,1)
