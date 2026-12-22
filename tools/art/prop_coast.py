"""Sunken Coast: round-limbed corals, bleached driftwood, shells on the sand, mossy sea stacks."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_rocks import mass, block, light

def antler(M,rng,base,d,l,r,depth,cols):
    d=norm(d); m=base+d*l*.55+V(0,l*.08,0); e=base+d*l*.8+V(0,l*.42,0)
    col=lambda p,n: mix(hexc(cols[0]),hexc(cols[1]),smooth(.05,1.35,p[1]))
    limb(M,[base,m,e],[r,r*.82,r*.68],col,4,cap=False)
    if depth:
        side=norm(np.cross(d,V(0,1,0))+V(1e-4,0,0))
        for s in (-1,1): antler(M,rng,e-d*r*.3,norm(V(0,1.1,0)+d*.35+side*s*rng.uniform(.55,.95)),l*.72,r*.7,depth-1,cols)
    else:   # a round pale tip
        v,f=ico(0); R=r*.95; M.add(e+v*R,f,norm(v),[hexc(cols[2])]*len(v),(.18,0))
def brain(M,rng,c,r,c0,c1):
    v,f=ico(1); d=norm(v); wave=1+.09*np.sin(d[:,0]*11+np.sin(d[:,2]*9)*2.2)
    P=c+d*(wave*r)[:,None]*V(1,.66,1)
    M.add(P,f,d,[mix(hexc(c0),hexc(c1),smooth(.93,1.08,w)) for w in wave],(.06,0),occ=.6)
def coral(M,rng):
    for x,z,col,l in ((-.25,0,("#c8405e","#ff8a86","#ffe0d4"),.62),(.45,.35,("#d8701e","#ffb454","#fff0c0"),.46),(.2,-.45,("#7a44b0","#c088e8","#f4dcff"),.5)):
        for k in range(3):
            a=k*2.1+x*4; antler(M,rng,V(x,-.12,z),V(np.cos(a)*.6,1,np.sin(a)*.6),l*rng.uniform(.85,1.1),.095,1,col)
    brain(M,rng,V(-.6,.12,.42),.32,"#3c8c80","#a8e8c8")
    brain(M,rng,V(.72,.06,-.12),.2,"#c89a30","#ffe490")

def shells(M,rng):
    up=V(0,1,0)
    def tri(P,cols,glow=0.):
        P=np.array(P); n=norm(np.cross(P[1]-P[0],P[2]-P[0]));
        if n[1]<0: n=-n; P=P[[0,2,1]]; cols=[cols[0],cols[2],cols[1]]
        M.add(P,np.array([(0,1,2)]),[n]*3,cols,(glow,0))
    for i,(kind,x,z) in enumerate((("fan",-.7,.2),("star",.35,.55),("fan",.6,-.5),("cone",-.15,-.65),("fan",-.05,.05),("cone",.95,.25),("star",-.95,-.5),("fan",-.4,.95))):
        c=V(x,.05,z); a0=rng.uniform(0,6.3); o=lambda a: V(np.cos(a),0,np.sin(a))
        if kind=="fan":
            r=rng.uniform(.15,.25); base=hexc(("#fff2e4","#ffc8c0","#ffe4a8")[i%3])
            pts=[c+o(a0+k*.34)*r+V(0,.035 if k%2 else .008,0) for k in range(8)]
            for k in range(7): tri([c+V(0,.06,0),pts[k],pts[k+1]],[base*.75,base if k%2 else base*.86,base*.86 if k%2 else base])
        elif kind=="star":
            r=rng.uniform(.2,.28); base=hexc("#f08040" if i%2 else "#e8586a")
            for k in range(5):
                a=a0+k*1.2566; tip=c+o(a)*r-V(0,.03,0); l,rr=c+o(a-.63)*r*.36-V(0,.02,0),c+o(a+.63)*r*.36-V(0,.02,0); mid=c+V(0,.06,0)
                tri([mid,l,tip],[base*1.15,base*.85,hexc("#ffd8a0")]); tri([mid,tip,rr],[base*1.15,hexc("#ffd8a0"),base*.85])
        else:
            d=o(a0); s=V(-d[2],0,d[0]); r=rng.uniform(.08,.11); L=r*2.6; n=7
            ring=[c+s*np.cos(k*2*np.pi/n)*r+up*np.sin(k*2*np.pi/n)*r for k in range(n)]
            for k in range(n):
                col=hexc("#f4e6d0" if k%2 else "#c8987a")
                tri([ring[k],ring[(k+1)%n],c+d*L-V(0,.02,0)],[col,col,hexc("#8a5a48")]); tri([ring[(k+1)%n],ring[k],c-d*r*.6],[col*.8,col*.8,col])
    for i in range(12):
        a=i*2.4; q=rng.uniform(.3,1.3); octa(M,V(np.cos(a)*q,.015,np.sin(a)*q),rng.uniform(.02,.045),lambda p,d: hexc("#e8d8c4"),rng,.4,.5)

def driftwood(M,rng):
    """a sea-bleached trunk lying on the sand, with its torn roots"""
    def col(p,n):
        q=mix(hexc("#8a7c6c"),hexc("#dccfba"),np.clip(.5+.6*n[1],0,1))
        return q*(1+.13*np.sin((p[2]*13+n[1]*5+np.arctan2(n[1],n[0])*3)))
    trunk=[V(-1.35,.16,.1),V(-.55,.24,-.04),V(.35,.19,.02),V(1.25,.1,.3)]
    M.paint=(-.6,.4); limb(M,spline(trunk,3),np.interp(np.linspace(0,1,10),[0,.4,1],[.27,.2,.09]),col,8,ridge=.14,rng=rng,cap=True)
    for d,l in (((-.6,.55,.5),.62),((-.8,.2,-.7),.7),((-.5,.9,-.2),.5),((-1,-.1,.35),.5)):
        a=trunk[0]+V(.1,0,0); d=norm(V(*d)); m=a+d*l*.6; limb(M,[a,m,m+norm(d+V(0,.6,.1))*l*.5],[.12,.07,.012],col,5,cap=False)
    a=trunk[1]+V(.2,.1,0); limb(M,[a,a+V(.3,.42,-.3),a+V(.62,.56,-.42)],[.1,.06,.012],col,5,cap=False); M.paint=(0,0)

def rock_stack(M,rng,coarse=False):
    """a sea stack: one faceted pillar with ledges, a wide broken foot, pinched waist and a turf cap that droops"""
    col=light(4.6); g=np.random.default_rng(61); n=7 if coarse else 11
    def pillar(cx,cz,H,R,lean,prof):
        edge=g.uniform(.78,1.2,n); ang=np.arange(n)*2*np.pi/n+g.uniform(-.2,.2,n)
        rings=[]
        for k,(y,q) in enumerate(prof):
            j=edge*g.uniform(.92,1.08,n)
            rings.append(np.array([V(cx+np.cos(ang[i])*R*q*j[i]+lean*y,y*H+(g.uniform(-.09,.09) if 0<y<1 else 0),cz+np.sin(ang[i])*R*q*j[i]) for i in range(n)]))
        axis=V(cx,0,cz)
        for k in range(len(rings)-1):
            lo,hi=rings[k],rings[k+1]; tone=g.uniform(.9,1.06)
            for i in range(n):
                j=(i+1)%n; P=np.array([lo[i],lo[j],hi[j],hi[i]]); nn=norm(np.cross(P[2]-P[0],P[3]-P[1])); out=P.mean(0)-axis-V(lean*P.mean(0)[1]/H,0,0); out[1]=0
                if np.dot(nn,out)<0: nn=-nn
                N=np.tile(nn,(4,1)); M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,np.clip([col(v,nn)*tone for v in P],0,1),(0,0))
        top=rings[-1]; mid=top.mean(0)+V(0,.16*R,0); up=np.tile(V(0,1,0),(n+1,1)); white=[V(.95,.95,.95)]*(n+1)
        P=np.vstack([top+V(0,.04,0),mid]); M.add(P,M._orient(P,np.array([(i,(i+1)%n,n) for i in range(n)]),up),up,white,(0,0))
        for i in range(n):   # grass hanging over the rim in ragged tongues
            j=(i+1)%n; a_,b=top[i]+V(0,.05,0),top[j]+V(0,.05,0); out=norm((a_+b)/2-top.mean(0))
            tip=(a_+b)/2+out*.14*R-V(0,g.uniform(.12,.55)*R,0); P=np.array([a_,b,tip]); N=np.tile(V(0,1,0),(3,1))
            M.add(P,M._orient(P,np.array([(0,1,2)]),np.tile(out,(3,1))),N,white[:3],(0,0))
    pillar(-.15,0,4.6,1.0,.05,((-.1,1.5),(.1,1.22),(.13,1.0),(.34,.78),(.37,.9),(.55,.68),(.72,.72),(.75,.92),(1,.84)))
    pillar(1.3,.55,2.1,.62,-.06,((-.2,1.45),(.2,1.05),(.5,.8),(.55,.95),(1,.7)))
    for a,d,r in ((.8,1.8,.34),(2.5,1.6,.24),(4.1,1.5,.3),(5.4,1.9,.18)):
        faces=mass(g,r,r*.8,r*.95,(g.uniform(-.3,.3),g.uniform(-.3,.3)),5,.35,0 if coarse else 1,r*.3)
        block(M,V(np.cos(a)*d,0,np.sin(a)*d),(r,r*.5,r*.8),rng,col,g.uniform(0,3),bevel=.26,soft=not coarse,paint=(0,0),faces=faces)
