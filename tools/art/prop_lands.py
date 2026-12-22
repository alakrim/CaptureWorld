"""What grows or lies only in one land: the small signature shapes that give each country its own outline.
world.gd swaps them in for the bush, fern or stone of the scatter (REGIONAL). Each has a near and a far form.
UV.y is the bend weight for the wind (0 at the ground, 1 at the tips), UV.x its own light."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_frost import prism
from prop_cinder import embers

def bend(M,k0,h,most=1.):
    """wind weight by height for everything added since k0: nothing moves at the ground"""
    for k in range(k0,len(M.v)): M.uv[k]=np.c_[M.uv[k][:,0],np.clip(M.v[k][:,1]/h,0,1)*most]

# ---- Sunscar: dry wheels of thorn, and the ribs of something very large
THORN=["#6e4a2c","#96693a","#c29457","#e8c884"]
def drybush(M,rng,far=False):
    if far:
        for p,r in ((V(0,.42,0),.62),(V(.55,.26,.2),.36)): octa(M,p,r*.95,lambda q,d: ramp(THORN,.3+.5*d[1]+.2),rng,.5,squash=.45)
        return
    k0=len(M.v)
    for i in range(30):
        a=i*2.39996+rng.uniform(-.3,.3); up=rng.uniform(.25,1.15); d=norm(V(np.cos(a),up,np.sin(a))); l=rng.uniform(.55,.95)
        mid=d*l*.55+rng.normal(0,.09,3)+V(0,.12,0); end=d*l+rng.normal(0,.12,3); w=rng.uniform(.045,.07); h=max(.2,end[1])
        limb(M,[V(0,-.05,0),mid,end],[w,w*.65,.008],lambda p,n: ramp(THORN,np.clip(p[1]+.1,0,1)),3,sway=.5,cap=False)
        if i%2: limb(M,[mid,mid+norm(d+rng.normal(0,.9,3))*.34],[w*.55,.006],lambda p,n: ramp(THORN,np.clip(p[1]+.2,0,1)),3,sway=.8,cap=False)
    for i in range(9):
        a=rng.uniform(0,6.3); octa(M,V(np.cos(a)*rng.uniform(.2,.7),rng.uniform(.3,.75),np.sin(a)*rng.uniform(.2,.7)),.05,lambda q,d: hexc("#f0b848"),rng,.3)
    bend(M,k0,1.,.8)

BONE=["#a8906e","#d2bc94","#f0e2c0","#fff6dc"]
def bones(M,rng,far=False):
    col=lambda p,n: ramp(BONE,np.clip(.35+.45*n[1]+.25*p[1],0,1))
    spine=[V(-1.35,.05,.1),V(-.6,.34,0),V(.25,.4,-.05),V(1.05,.18,.05),V(1.5,-.1,.1)]
    limb(M,spine if far else spline(spine,3),[.09,.12,.12,.09,.05] if far else np.linspace(.13,.06,13),col,3 if far else 6,cap=False)
    for i,x in enumerate((-.75,-.2,.35,.85)):
        h=(1.25,1.55,1.4,1.0)[i]
        for q in (-1,1):
            if far and (i+q)%2==0: continue
            pts=[V(x,.3,0),V(x+.06,h*.75,q*.5),V(x+.12,h,q*.42),V(x+.2,h*(.78 if i%2 else .9),q*.08)]
            if rng.random()<.2: pts=pts[:3]
            limb(M,pts if far else spline(pts,3),[.07,.06,.045,.015][:len(pts)] if far else np.linspace(.085,.018,len(spline(pts,3))),col,3 if far else 5,cap=False)
    sk=V(-1.7,.3,.14)
    if far: octa(M,sk,.36,lambda p,d: ramp(BONE,.55+.4*d[1]),rng,.2,squash=.75); return
    lump(M,sk,.33,lambda p,d: ramp(BONE,.5+.45*d[1]),rng,1,.07,squash=.78)
    lump(M,sk+V(-.3,-.1,0),.2,lambda p,d: ramp(BONE,.45+.45*d[1]),rng,0,.1,squash=.7)
    for q in (-1,1):
        limb(M,spline([sk+V(.05,.18,q*.2),sk+V(.2,.5,q*.55),sk+V(-.1,.82,q*.66)],3),np.linspace(.085,.01,7),col,6,cap=False)
        octa(M,sk+V(-.22,.07,q*.22),.08,lambda p,d: hexc("#4a3424"),rng,.1)

# ---- Cinderlands: stumps still alight inside, and black plates of glass heaved out of the ground
def charstump(M,rng,far=False):
    col=lambda p,n: ramp(["#141014","#2c2428","#4c4048","#766a70"],np.clip(.2+.3*n[0]+.35*p[1],0,1))
    n=4 if far else 9; h=np.array([rng.uniform(.55,1.25) for _ in range(n)]); a=np.arange(n)*2*np.pi/n
    ring=lambda r,y: [V(np.cos(q)*r,y if np.isscalar(y) else y[i],np.sin(q)*r) for i,q in enumerate(a)]
    foot,mid,head=ring(.5,-.15),ring(.34,.3),ring(.27,h); core=V(0,.55,0)
    for i in range(n):
        j=(i+1)%n; o=norm(foot[i]+foot[j])*V(1,0,1)
        for lo,hi in ((foot,mid),(mid,head)):
            P=np.array([lo[i],lo[j],hi[j],hi[i]]); N=np.tile(norm(o+V(0,.2,0)),(4,1)); M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,[col(p,o) for p in P],(0,0))
        P=np.array([head[i],head[j],core]); N=np.tile(V(0,1,0),(3,1)); M.add(P,M._orient(P,np.array([(0,1,2)]),N),N,[hexc("#ff8a24"),hexc("#ff8a24"),hexc("#ffe27a")],(.9,0))
        if not far and i%3==0:
            p=norm(o)*.37; s=norm(np.cross(o,V(0,1,0)))*.045
            P=np.array([p-s+V(0,.08,0),p+s+V(0,.1,0),norm(o)*.3+V(0,rng.uniform(.4,.7),0)]); M.add(P,M._orient(P,np.array([(0,1,2)]),np.tile(o,(3,1))),np.tile(o,(3,1)),[hexc("#ffb030"),hexc("#ff6a14"),hexc("#b01c04")],(.95,0))
    if far: return
    for i in range(4):
        q=i*1.7+rng.uniform(-.3,.3); d=V(np.cos(q),0,np.sin(q)); limb(M,[d*.3+V(0,.22,0),d*.68+V(0,.1,0),d*rng.uniform(.95,1.25)+V(0,-.12,0)],[.15,.09,.02],col,5,cap=False)
    embers(M,rng,9,.55,1.3,.11)

GLASS=["#100c16","#221a2c","#3a2e48","#6a5a80","#b8a4c8"]
def slabs(M,rng,far=False):
    for i,(x,z,h,r,tx) in enumerate(((0,0,1.75,.46,.45),(.62,.25,1.15,.36,.8),(-.6,.3,.9,.34,-.7),(-.15,-.55,.7,.3,-.2),(.7,-.4,.5,.24,.6))):
        if far and i>2: break
        prism(M,rng,V(x,-.3,z),V(tx*.6,1,z*.4),h+.3,r,GLASS,0.,4 if far else 5,occ=.2)
    if not far:
        embers(M,rng,12,.5,1.35,.16)
        for i in range(5):
            q=i*1.26+rng.uniform(-.3,.3); d=V(np.cos(q),0,np.sin(q)); s=V(-d[2],0,d[0])
            ribbon(M,[d*.45+V(0,.05,0),d*.95+s*rng.uniform(-.2,.2)+V(0,.06,0),d*1.5+V(0,.03,0)],[s]*3,[.07,.045,.005],[hexc("#ffd060"),hexc("#ff7a1e"),hexc("#a01804")],[V(0,1,0)]*3,glow=.95)

# ---- Whisperwood: rings of lit toadstools, and old roots that heave up out of the moss
def toadstool(M,rng,far=False):
    caps=(["#3a2470","#6a40b0","#a878e0","#e0c0ff"],["#10505c","#1e8c90","#50ccc0","#c0fff0"])
    pal=caps[int(rng.integers(2))]
    for i,(x,z,h,r) in enumerate(((0,0,.92,.4),(.55,.2,.55,.27),(-.42,.34,.42,.22),(.12,-.5,.34,.18),(-.55,-.22,.62,.25))):
        if far and i in(2,3): continue
        lean=V(x,0,z)*.18; top=V(x,h,z)+lean
        if not far: limb(M,[V(x,-.1,z),V(x,h*.5,z)+lean*.3,top],[r*.28,r*.2,r*.17],lambda p,n: ramp(["#8a7a90","#cfc0c8","#f4ecd8"],np.clip(p[1]/h,0,1)),6,cap=False)
        n=6 if far else 10; rim=[top+V(np.cos(q)*r,-r*.22,np.sin(q)*r) for q in np.arange(n)*2*np.pi/n]; mid=[top+V(np.cos(q)*r*.62,r*.28,np.sin(q)*r*.62) for q in np.arange(n)*2*np.pi/n]; tip=top+V(0,r*.48,0)
        for k in range(n):
            j=(k+1)%n; o=norm((rim[k]+rim[j])/2-top+V(0,r*.6,0))
            for P,c,g in ((np.array([rim[k],rim[j],mid[j],mid[k]]),[.3,.3,.65,.65],.3),(np.array([mid[k],mid[j],tip]),[.65,.65,.9],.2)):
                N=np.tile(o,(len(P),1)); M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)][:len(P)-2]),N),N,[ramp(pal,t) for t in c],(g,h*.3))
            if not far:
                P=np.array([rim[k],rim[j],top+V(0,-r*.02,0)]); N=np.tile(V(0,-1,0),(3,1)); M.add(P,M._orient(P,np.array([(0,1,2)]),N),N,[ramp(pal,.85),ramp(pal,.85),ramp(pal,1.)],(.65,h*.3))
        if not far:
            for k in range(4):
                q=k*1.7+i; octa(M,top+V(np.cos(q)*r*.55,r*.37,np.sin(q)*r*.55),r*.09,lambda p,d: ramp(pal,1.),rng,.1,squash=.4,glow=.5)

def mossroot(M,rng,far=False):
    def col(p,n):
        q=ramp(["#2c1e18","#503828","#765238"],np.clip(.3+p[1]*.5,0,1)); m=smooth(.35,.85,n[1]+.25*np.sin(p[0]*5+p[2]*4))
        return mix(q,hexc("#5c8a34")*(1+.18*np.sin(p[0]*11)*np.sin(p[2]*9)),m)
    for i,(a,span,h,r) in enumerate(((.2,3.0,1.35,.24),(1.75,2.2,.8,.18),(3.6,1.7,.55,.14))):
        d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); o=V(.15*i,0,-.2*i)
        pts=[o-d*span*.5+V(0,-.3,0),o-d*span*.36+s*.15+V(0,h*.72,0),o+V(0,h,0),o+d*span*.34-s*.18+V(0,h*.62,0),o+d*span*.52+V(0,-.3,0)]
        limb(M,pts if far else spline(pts,3),[r*1.2,r,r*.85,r*.9,r*.6] if far else np.linspace(r*1.3,r*.55,13)*(1+.14*np.sin(np.arange(13)*2.3)),col,4 if far else 8,ridge=0 if far else .12,rng=rng,cap=False)
        if far: continue
        if i==0:
            for t in (.3,.45,.62,.75):      # hanging beards of moss under the great arch
                k=t*4; j=int(k); p=mix(pts[j],pts[j+1],k-j)-V(0,r*.8,0); l=rng.uniform(.3,.6)
                ribbon(M,[p,p+V(.05,-l*.6,0),p+V(-.02,-l,0.04)],[s]*3,[.07,.05,.008],[hexc("#4c7a30"),hexc("#6e9a40"),hexc("#a8c868")],[s*0+V(0,.3,1)]*3,[0,.4,1.])
