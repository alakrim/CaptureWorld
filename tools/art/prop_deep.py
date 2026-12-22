"""Hollow Deep: stalagmites hung with vines and pale moss, under its own blue-green mushroom trees."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_trees import strand, mushtree, DEEP, noise3

def spire(M,rng,c,h,r,lean):
    def col(p,n):
        q=mix(hexc("#2c2a40"),hexc("#6c6888"),np.clip(p[1]/4.+.2*n[1]+.15*np.sin(p[1]*6.),0,1))
        return mix(q,hexc("#a8c8b0"),smooth(.25,.7,noise3(p,2.1)+.35*n[1]))   # pale moss
    pts=[V(c[0],-.5,c[1]),V(c[0],h*.2,c[1])+lean*.15,V(c[0],h*.55,c[1])+lean*.5,V(c[0],h*.82,c[1])+lean*.8,V(c[0],h,c[1])+lean]
    # a column of dripped stone: it swells and pinches ring by ring
    P=spline(pts,3); base=np.interp(np.linspace(0,1,len(P)),[0,.25,.5,.75,1],[1.3,.8,.62,.42,.08])*r
    base=base*(1+.28*np.where(np.arange(len(P))%2,1,-1)*rng.uniform(.3,1,len(P))); base[-1]=r*.07
    M.paint=(-.65,.6); limb(M,P,base,col,8,ridge=.14,rng=rng,cap=True); M.paint=(0,0)
    return np.array(pts)
def vine_pillar(big):
    def f(M,rng):
        k=2.1 if big else 1.
        set_=((-.2,0,2.6,.75,V(.2,0,.05)),(.8,.35,1.6,.5,V(.35,0,.15)),(-.85,.45,1.1,.42,V(-.2,0,.2)),(.25,-.7,.75,.35,V(.05,0,-.15)))
        v0,v1=hexc("#2e5c50"),hexc("#a8f0c8")
        for x,z,h,r,lean in set_:
            L=spire(M,rng,(x*k,z*k),h*k,r*k,lean*k)
            for i in range(int(5 if h>2 else 3)):
                a=i*2.4+x*3; t=rng.uniform(.45,.95); y=h*k*t; c=V(np.interp(y,L[:,1],L[:,0]),y,np.interp(y,L[:,1],L[:,2]))
                o=V(np.cos(a),0,np.sin(a)); w=np.interp(t,[0,.2,.55,.82,1],[1.25,.8,.56,.3,.06])*r*k
                top=c+o*w*1.02; strand(M,rng,top,min(top[1]*.85,rng.uniform(.5,1.3)*k**.5),.05*k**.5,v0,v1,4,.35,glow=.12)
                for j in range(2):
                    q=top-V(0,rng.uniform(.1,.6),0)+o*.04; octa(M,q,.035*k**.5,lambda p,d: hexc("#c8fff0"),rng,.1,glow=.9)
        for i in range(9):
            a=i*.7; o=V(np.cos(a),0,np.sin(a))*rng.uniform(1.0,1.5)*k
            lump(M,o,rng.uniform(.14,.26)*k**.5,lambda p,d: mix(hexc("#46586a"),hexc("#c0e4cc"),max(0,d[1])),rng,0,.3,squash=.55)
    return f
GLOWCAP=mushtree(0,DEEP,.8,("#2a3a58","#6a8aa0","#b8d8d8"))
GLOWCAP_FAR=mushtree(1,DEEP,.8,("#2a3a58","#6a8aa0","#b8d8d8"))
