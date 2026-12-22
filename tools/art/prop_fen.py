"""Gloomfen: willows standing on stilt roots under curtains of moss, pale lantern fungus, lily pads."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_trees import strand, noise3, hue

WILLOW=["#2f4a3a","#45603e","#5e7846","#7c9050","#98a85e"]
def bark(p,n):
    q=mix(hexc("#3c342e"),hexc("#77685a"),np.clip(p[1]/4.5+.2*n[0],0,1))*(1+.14*np.sin(np.arctan2(n[2],n[0])*4+p[1]*3.))
    return mix(q,hexc("#5c7240"),smooth(.1,.7,noise3(p,1.7)+.4*n[1])*.75)

def stilts(M,rng,far,n,base_y,r,reach):
    """arching roots that lift the trunk clear of the water"""
    for i in range(n):
        a=i*2*np.pi/n+rng.uniform(-.35,.35); d=V(np.cos(a),0,np.sin(a)); l=reach*rng.uniform(.75,1.2)
        pts=[V(0,base_y+rng.uniform(.2,.8),0),d*l*.45+V(0,base_y+rng.uniform(.0,.3),0),d*l*.8+V(0,base_y*.55,0),d*l+V(0,-.3,0)]
        limb(M,pts if far else spline(pts,2),[r,r*.62,r*.45,r*.3] if far else np.linspace(r,r*.3,7),bark,3 if far else 6,ridge=0 if far else .1,rng=rng,cap=False)

SILVER=["#3e6470","#5e8c8c","#86b4a4","#b4d4bc","#e0ecd4"]
def pale_bark(p,n):
    return mix(hexc("#8a8c94"),hexc("#e4e0d8"),np.clip(p[1]/4.5+.25*n[0]+.2,0,1))*(1+.12*np.sin(np.arctan2(n[2],n[0])*4+p[1]*3.))
def willow(far,leaves=WILLOW,bark=bark,roots=True,beard=("#54704a","#aebd8c")):
    def f(M,rng):
        least=far is not True and far==2      # the horizon: a stem and three hanging crowns
        g=np.random.default_rng(4); M.paint=(-.55,.3)
        trunk=[V(0,1.0,0),V(.1,2.2,0),V(.42,3.6,.1),V(.5,5.0,0),V(.3,6.0,-.1)]
        limb(M,trunk if far else spline(trunk,3),[.4,.3,.24,.17,.08] if far else np.interp(np.linspace(0,1,13),np.linspace(0,1,5),[.44,.3,.24,.18,.08]),bark,3 if least else 5 if far else 9,ridge=.1,rng=rng,cap=False)
        if least: pass
        elif roots: stilts(M,g,far,4 if far else 7,1.1,.2,1.75)
        else: limb(M,[V(0,-.4,0),V(0,.5,0),V(0,1.15,0)],[.8,.5,.43],bark,5 if far else 9,ridge=.14,rng=rng,cap=False)
        heads=[(V(.3,6.6,-.1),1.5),(V(-2.1,5.6,.5),1.2),(V(2.6,5.4,-.3),1.25),(V(.6,5.0,2.3),1.05),(V(-.1,5.5,-2.3),1.05)]
        if least: heads=[(V(.3,6.4,-.1),2.1),(V(-1.8,5.3,.5),1.5),(V(2.2,5.2,-.2),1.55)]
        for c,r in [] if least else heads[1:]:
            a=V(.4,g.uniform(3.4,4.6),0); m=mix(a,c,.5)+V(0,1.0,0)
            limb(M,[a,m,c] if far else spline([a,m,c],2),[.14,.08,.03] if far else np.linspace(.17,.03,5),bark,3 if far else 6,cap=False)
        M.paint=(0,0)
        moss0,moss1=hexc(beard[0]),hexc(beard[1])
        for k,(c,r) in enumerate(heads):
            tint=hue(rng)
            color=lambda p,d,s,c=c,r=r: ramp(leaves,.5+.45*(p[1]-c[1])/r+s)
            core=lambda p,d: ramp(leaves,.25+.35*max(0,d[1]))
            leafy(M,c,r*.66,core,rng,"small",-1 if far else 0,squash=.55,tint=tint)
            clump(M,c,r,2 if least else 3 if far else 17,rng,color,(c,r),2.1 if least else 1.75 if far else 1.15,"small",.3,squash=.55,tint=tint)
            for i in range(1 if least else 2 if far else 13):
                a=i*2.39996+k; q=r*np.sqrt((i+.5)/(2 if far else 13))*1.05
                strand(M,rng,c+V(np.cos(a)*q,-r*.12,np.sin(a)*q),rng.uniform(1.1,2.7),.5 if far else .16,moss0,moss1,2 if far else 4,.6)
        if far: return
        if not roots: return
        for i in range(8):   # beards on the trunk and roots
            a=i*.8; strand(M,rng,V(np.cos(a)*.32+.2,rng.uniform(1.3,3.6),np.sin(a)*.32),rng.uniform(.4,.9),.09,moss0,moss1,3,.3)
    return f

def silverwillow(far):
    return willow(far,SILVER,pale_bark,False,("#6c9a96","#d8ead0"))

def lantern(M,rng,p,r,far=False):
    """a hanging bladder of pale light"""
    v,f=ico(0 if far else 1); P=p+v*r*V(1,1.25,1); d=norm(v)
    M.add(P,f,d,[mix(hexc("#d8ffd0"),hexc("#fff6c8"),max(0,-x[1])) for x in d],np.c_[np.where(d[:,1]<.3,.85,.45),np.full(len(P),.35)])
    if far: return
    for k in range(6):   # the ribbed hood over it
        a,b=k*1.047,(k+1)*1.047; o=lambda q: V(np.cos(q),0,np.sin(q))
        Q=np.array([p+V(0,r*1.75,0),p+o(a)*r*1.3+V(0,r*.45,0),p+o(b)*r*1.3+V(0,r*.45,0)]); n=norm(o((a+b)/2)+V(0,1,0)); N=np.tile(n,(3,1))
        M.add(Q,np.array([(0,1,2),(0,2,1)]),N,[hexc("#4c6a5c"),hexc("#a8d8b0"),hexc("#a8d8b0")],np.array([(0,.35),(.2,.35),(.2,.35)]))

def lantern_fungus(far):
    def f(M,rng):
        col=lambda p,n: ramp(["#3e4a48","#8a9488","#c8cdb8"],p[1]/3.6)*(1+.1*np.sin(p[1]*7))
        for x,z,h,lx,lz,r in ((0,0,3.7,1.15,.1,.34),(.45,.35,2.6,.5,.95,.27),(-.4,.2,2.9,-1.0,.2,.29),(.1,-.45,1.7,.2,-.8,.21),(-.25,-.3,1.1,-.55,-.45,.15)):
            tip=V(x+lx,h*.86,z+lz); pts=[V(x,-.3,z),V(x+lx*.05,h*.55,z+lz*.05),V(x+lx*.45,h*1.04,z+lz*.45),tip]
            limb(M,pts if far else spline(pts,3),[.12,.09,.06,.035] if far else np.linspace(.13,.03,10),col,3 if far else 7,cap=False)
            lantern(M,rng,tip+V(0,-r*1.75,0),r*(1.25 if far else 1),far)
        if far: return
        for i in range(7):   # knobs of the same stuff at the foot
            a=i*.9; o=V(np.cos(a),0,np.sin(a))*rng.uniform(.4,.95)
            lump(M,o+V(0,.1,0),rng.uniform(.1,.2),lambda p,d: mix(hexc("#6a7a64"),hexc("#d8f4c0"),max(0,d[1])),rng,0,.2,squash=.8,glow=.25)
    return f

def lilypads(M,rng):
    greens=("#4a7a3a","#5e8c40","#3e6c44","#76963e")
    for i in range(13):
        a=i*2.39996; q=2.4*np.sqrt((i+.5)/13)*rng.uniform(.8,1.2); c=V(np.cos(a)*q,rng.uniform(0,.015),np.sin(a)*q); r=rng.uniform(.2,.46); turn=rng.uniform(0,6.3); n=9
        col=hexc(greens[i%4])
        rim=[c+V(np.cos(turn+k*5.6/(n-1))*r,.008,np.sin(turn+k*5.6/(n-1))*r) for k in range(n)]   # a notch is left open
        P=np.array([c]+rim); N=np.tile(V(0,1,0),(len(P),1)); M.add(P,M._orient(P,np.array([(0,k,k+1) for k in range(1,n)]),N),N,[col*1.2]+[col]*n,(0,0))
        if i%5==1:
            for layer,(rr,lift) in enumerate(((.19,.07),(.12,.15))):
                for k in range(7):
                    b=k*.898+layer*.45; d=V(np.cos(b),0,np.sin(b)); s=V(-d[2],0,d[0])
                    Q=np.array([c+V(0,.02,0),c+d*rr*.6+s*rr*.3+V(0,lift*.6,0),c+d*rr+V(0,lift,0),c+d*rr*.6-s*rr*.3+V(0,lift*.6,0)])
                    M.add(Q,np.array([(0,1,2),(0,2,3),(0,2,1),(0,3,2)]),[V(0,1,0)]*4,[hexc("#f0a8c8"),hexc("#ffd8e8"),hexc("#fff4f8"),hexc("#ffd8e8")],(.12,0))
            lump(M,c+V(0,.08,0),.045,lambda p,d: hexc("#ffd84a"),rng,0,.1,glow=.2)
