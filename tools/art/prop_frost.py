"""Frostveil: firs whose dark boughs carry rounded pads of snow; crystals and ice with light inside."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_trees import skirt_cone, bark

DARK=["#1c3a44","#27484c","#335a56","#46705f"]
SNOW,SHADE,UNDER=hexc("#fbfdff"),hexc("#c2d6f0"),hexc("#7a98bc")

def pad(M,rng,base,d,s,L,W,droop,thick):
    """snow lying on a bough: a soft uneven cushion, narrower than the needles that carry it"""
    rows=((.08,.50,.40),(.30,.96,1.0),(.56,1.04,1.1),(.80,.72,.75),(.94,.22,.2)); cross=(-1.,-.6,0.,.6,1.)
    P=[];N=[];C=[]
    for i,(t,w,fat) in enumerate(rows):
        y=(1-t)*L*.14-droop*L*t*t; j=rng.uniform(.72,1.22)
        for x in cross:
            bulge=(1-x*x)**.6+.1*(abs(x)<1)
            p=base+d*L*(t+rng.uniform(-.05,.05))+s*x*W*w*j+V(0,y+thick*fat*bulge*j,0)
            P.append(p); N.append(norm(V(0,1,0)+s*x*.7+d*(-.35 if i==0 else .6 if i==4 else 0)))
            C.append(mix(SNOW,SHADE,max(abs(x)**3*.9,(i==4)*.5,(i==0)*.35)))
    F=[]
    for i in range(len(rows)-1):
        for k in range(4):
            a=i*5+k; F+=[(a,a+1,a+5),(a+1,a+6,a+5)]
    P=np.array(P); M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0))

def snowpine(far):
    def f(M,rng):
        height,radius=9.7,2.75
        col=bark("#7a6458","#9c8070",moss_amt=0.,height=6.)   # a pale trunk, seen under the skirts and between them
        axis=lambda t: V(.12*np.sin(t*4.),height*t,0)
        if far:
            limb(M,[axis(0)+V(0,-.45,0),axis(.36)],[radius*.15,radius*.11],col,3 if far==2 else 5,cap=False)
            nt=3 if far==2 else 6
            for i in range(nt):
                t=i/nt; y=.31+.6*t; rr=radius*((1-t)**.8*.86+.13)*rng.uniform(.86,1.14); top=min(1.02,y+(.38 if far==2 else .2))
                skirt_cone(M,axis(y),axis(top),rr,ramp(DARK,.3+.3*t),ramp(DARK,.7),5 if far==2 else 8,rng,.42)
                skirt_cone(M,axis(y+.045),axis(top+.012),rr*.66,mix(SNOW,SHADE,.6),SNOW,5 if far==2 else 7,rng,.34)
            return
        M.paint=(-.55,.3)
        limb(M,[axis(t)+V(0,-.45 if t==0 else 0,0) for t in np.linspace(0,.94,7)],np.linspace(radius*.15,.05,7),col,8,ridge=.1,rng=rng,cap=False)
        M.paint=(0,0)
        tiers=9
        for i in range(tiers):   # the lowest boughs hang above a walker's eyes
            t=i/(tiers-1); y=.34+.58*t; rr=radius*((1-t)**.75*.86+.16); per=7 if i<3 else 6 if i<6 else 4
            for k in range(per):
                a=2*np.pi*(k+.5*(i%2)+i*.23)/per+rng.uniform(-.25,.25); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0])
                L=rr*rng.uniform(.78,1.2); p=axis(y)+V(0,rng.uniform(-.22,.22),0); droop=(.36-.2*t)*rng.uniform(.8,1.25)
                pts=[p+d*L*.04+V(0,L*.12,0),p+d*L*.6+V(0,-L*droop*.35,0),p+d*L*1.08+V(0,-L*droop*.95,0)]
                cols=[ramp(DARK,.05+.3*t),ramp(DARK,.4+.35*t),ramp(DARK,.75+.25*t)]
                nr=[norm(d*.3+V(0,.9,0)),norm(d*.6+V(0,.8,0)),norm(d*.85+V(0,.5,0))]
                ribbon(M,pts,[s]*3,[L*.24,L*.44,L*.16],cols,nr,[0,.08,.2],"needle")
                for q in (-1,1):   # needle edges hanging from either side of the bough
                    ribbon(M,[pts[0],pts[1]+s*q*L*.2-V(0,L*.1,0),pts[2]+s*q*L*.12-V(0,L*.06,0)],[norm(s-V(0,q*.8,0))]*3,[L*.08,L*.17,L*.05],[ramp(DARK,.05),ramp(DARK,.25),ramp(DARK,.5)],nr,[0,.08,.2],"needle")
                pad(M,rng,p+V(0,.05,0),d,s,L*.92,L*.30,droop,.10+.08*L)
        for k in range(5):   # an uneven tip
            a=k*1.26; d=V(np.cos(a),0,np.sin(a)); p=axis(.93)
            ribbon(M,[p,p+d*.3+V(0,.35,0),p+d*(.5 if k%2 else .2)+V(0,.55+.2*(k%3),0)],[V(-d[2],0,d[0])]*3,[.12,.2,.03],[ramp(DARK,.5),ramp(DARK,.7),ramp(DARK,.9)],[norm(d+V(0,.8,0))]*3,[.05,.15,.25],"needle")
        skirt_cone(M,axis(.945),axis(1.04),.3,mix(SNOW,SHADE,.4),SNOW,6,rng,.3)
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
