"""Frostveil: firs whose dark boughs carry rounded pads of snow; crystals and ice with light inside."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_trees import skirt_cone, bark

DARK=["#1c3a44","#27484c","#335a56","#46705f"]
SNOW,SHADE,UNDER=hexc("#fbfdff"),hexc("#c2d6f0"),hexc("#7a98bc")

def pad(M,rng,base,d,s,L,W,droop,thick):
    """a soft pillow of snow lying along a bough: round nose, rounded sides, blue underneath"""
    rows=((.10,.45,.1),(.42,1.0,.0),(.76,.92,-.12),(1.0,.55,-.34)); cross=(-1.,-.62,0.,.62,1.)
    P=[];N=[];C=[]
    for i,(t,w,_) in enumerate(rows):
        y=(1-t)*L*.16-droop*L*t*t
        for x in cross:
            bulge=(1-x*x)*.85+.15*(abs(x)<1)
            jit=1+rng.uniform(-.14,.14)
            p=base+d*L*t*(jit if i==3 else 1)+s*x*W*w*jit+V(0,y+thick*bulge*(.55 if i in (0,3) else 1)-(.06*abs(x)),0)
            P.append(p); N.append(norm(V(0,1,0)+s*x*.8*abs(x)+d*(-.45 if i==0 else .7 if i==3 else 0)))
            C.append(mix(SNOW,SHADE,max(abs(x)**2*.85,(i==3)*.55)))
    F=[]
    for i in range(3):
        for k in range(4):
            a=i*5+k; F+=[(a,a+1,a+5),(a+1,a+6,a+5)]
    P=np.array(P); M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0))
    # the skirt of the pillow: a lip turned down round the nose and sides
    edge=[0,5,10,15,16,17,18,19,14,9,4]
    Q=[P[i] for i in edge]; Q+=[P[i]-V(0,thick*.75,0)+norm(P[2]*0+d*.0)*0 for i in edge]; n=len(edge)
    Nq=[norm((P[i]-(base+d*L*.5))*V(1,0,1)+V(0,.25,0)) for i in edge]*2
    F=[]
    for k in range(n-1): F+=[(k,k+1,n+k),(k+1,n+k+1,n+k)]
    Q=np.array(Q); M.add(Q,M._orient(Q,np.array(F),np.array(Nq)),Nq,[mix(SNOW,SHADE,.7)]*n+[UNDER]*n,(0,0))

def snowpine(far):
    def f(M,rng):
        height,radius=9.7,2.75
        col=bark("#3e3038","#5c4850",moss_amt=0.,height=6.)
        axis=lambda t: V(0,height*t,0)
        if far:
            limb(M,[axis(0)+V(0,-.45,0),axis(.25)],[radius*.16,radius*.13],col,3 if far==2 else 5,cap=False)
            nt=2 if far==2 else 5
            for i in range(nt):
                t=i/nt; y=.15+.75*t; rr=radius*((1-t)**.85*.9+.12)*(1.1 if far==2 else 1); top=min(1.02,y+(.55 if far==2 else .34))
                skirt_cone(M,axis(y),axis(top),rr,ramp(DARK,.35+.2*t),ramp(DARK,.7),5 if far==2 else 7,rng,.3)
                skirt_cone(M,axis(y+.035),axis(top+.012),rr*.86,mix(SNOW,SHADE,.55),SNOW,5 if far==2 else 7,rng,.22)
            return
        M.paint=(-.55,.3)
        limb(M,[axis(t)+V(0,-.45 if t==0 else 0,0) for t in np.linspace(0,.93,6)],np.linspace(radius*.15,.05,6),col,8,ridge=.1,rng=rng,cap=False)
        M.paint=(0,0)
        for i in range(5):   # the shadowed heart of the tree
            t=i/5; y=.19+.66*t; rr=radius*((1-t)**.85*.55+.08)
            skirt_cone(M,axis(y),axis(min(.99,y+.24)),rr,ramp(DARK,.1+.2*t),ramp(DARK,.35+.3*t),6,rng,.25)
        tiers=8
        for i in range(tiers):
            t=i/(tiers-1); y=.17+.72*t; rr=radius*((1-t)**.8*.88+.17); per=8 if i<3 else 7 if i<5 else 5
            for k in range(per):
                a=2*np.pi*(k+.5*(i%2)+i*.19)/per+rng.uniform(-.16,.16); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0])
                L=rr*rng.uniform(.86,1.14); p=axis(y)+V(0,rng.uniform(-.14,.14),0); droop=(.34-.16*t)*rng.uniform(.85,1.15)
                pts=[p+d*L*.05+V(0,L*.14,0),p+d*L*.62+V(0,-L*droop*.42,0),p+d*L*1.12+V(0,-L*droop*1.12,0)]
                cols=[ramp(DARK,.15+.4*t),ramp(DARK,.45+.4*t),ramp(DARK,.8+.2*t)]
                nr=[norm(d*.3+V(0,.9,0)),norm(d*.6+V(0,.8,0)),norm(d*.85+V(0,.5,0))]
                ribbon(M,pts,[s]*3,[L*.26,L*.42,L*.14],cols,nr,[0,.08,.2],"needle")
                pad(M,rng,p+V(0,.04,0),d,s,L*.94,L*.29,droop,.1+.09*L)
        for r,y,h in ((.62,.86,.085),(.42,.93,.085),(.22,.99,.07)):
            skirt_cone(M,axis(y),axis(y+h),r,mix(SNOW,SHADE,.4),SNOW,7,rng,.18)
    return f

def prism(M,rng,base,d,h,r,cols,glow,sides=6,occ=.1):
    """a crystal: dark at the root, brighter and more luminous towards the point, facet by facet"""
    d=norm(d); u=norm(np.cross(d,V(.3,.1,.9))); w=np.cross(d,u); turn=rng.uniform(0,6.3)
    lv=((0.,.8),(.34,1.),(.72,.93),(1.,0.))
    for k in range(sides):
        a,b=turn+2*np.pi*k/sides,turn+2*np.pi*(k+1)/sides
        oa,ob=u*np.cos(a)+w*np.sin(a),u*np.cos(b)+w*np.sin(b); n=norm(oa+ob)
        face_k=(1.16,.86,1.02)[k%3]
        for i in range(3):
            (t0,k0),(t1,k1)=lv[i],lv[i+1]; y0,y1=t0*h,t1*h
            if i==2: y0=t0*h
            P=[base+d*y0+oa*r*k0,base+d*y0+ob*r*k0,base+d*(y1)+ob*r*k1,base+d*(y1)+oa*r*k1]
            nn=norm(n+d*(.55 if i==2 else 0))
            c0,c1=ramp(cols,t0)*face_k,ramp(cols,t1)*face_k
            C=[np.clip(c0*1.08,0,1),np.clip(c0*.94,0,1),np.clip(c1*.94,0,1),np.clip(c1*1.08,0,1)]
            F=[(0,1,2),(0,2,3)] if i<2 else [(0,1,2)]
            Q=np.array(P); M.add(Q,M._orient(Q,np.array(F),np.tile(nn,(4,1))),np.tile(nn,(4,1)),C,np.array([(glow*(.25+.75*t),0) for t in (t0,t0,t1,t1)]),occ=occ)

def cluster(cols,glow,foot=("#3c3a52","#6a6a8a"),snow=False,great=1.):
    def f(M,rng):
        prism(M,rng,V(0,-.3,0),V(.04,1,0),3.5*great,.46*great**.7,cols,glow)
        for i in range(6):
            a=i*1.047+.3; o=V(np.cos(a),0,np.sin(a)); q=rng.uniform(.45,.85)
            prism(M,rng,o*q+V(0,-.25,0),V(0,1,0)+o*rng.uniform(.25,.65),rng.uniform(1.1,2.3)*great,rng.uniform(.18,.3)*great**.7,cols,glow*.9)
        for i in range(9):
            a=i*.7; o=V(np.cos(a),0,np.sin(a)); q=rng.uniform(.95,1.4)
            prism(M,rng,o*q+V(0,-.08,0),V(0,1,0)+o*.8+rng.normal(0,.2,3),rng.uniform(.3,.65),rng.uniform(.07,.11),cols,glow,4)
        for i in range(7):
            a=i*.9+.5; o=V(np.cos(a),0,np.sin(a))
            lump(M,o*rng.uniform(.6,1.15)+V(0,.0,0),rng.uniform(.24,.42),lambda p,d: hexc("#f4f9ff") if snow and d[1]>.35 else mix(hexc(foot[0]),hexc(foot[1]),max(0,d[1])),rng,0,.3,squash=.6)
    return f
CRYSTAL=cluster(["#2a1f6e","#4a44b8","#5c9ae0","#8ef0ff","#e8ffff"],.75)
ICE=cluster(["#4a7ab8","#7ab4e0","#b4e0f4","#e4f8ff","#ffffff"],.22,("#8aa4c4","#b8cce4"),True)
GREAT=cluster(["#1c1058","#3a2a9a","#5a6ae0","#6ae8f8","#e8ffff"],.85,("#28283e","#54547a"),False,1.7)
