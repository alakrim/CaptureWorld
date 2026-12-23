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

def pathroot(M,rng,far=False):
    """old roots that cross a path, half sunk, furred with moss on top; low enough to step over"""
    def col(p,n):
        q=ramp(["#2c1c16","#55382a","#8a6444"],np.clip(.45+n[1]*.35+n[0]*.2,0,1)); m=smooth(.55,.9,n[1]+.35*np.sin(p[0]*4.1+p[2]*7)*np.sin(p[0]*1.7))
        return mix(q,hexc("#78a83c"),m)
    for i,(z,r,x0,x1) in enumerate(((0,.17,-3.4,3.0),(.55,.11,-1.2,3.2),(-.5,.09,-3.0,.6))):
        pts=[V(x0+(x1-x0)*t,(-.18 if t in(0,1) else r*.35+.03*np.sin(t*9+i)),z+.42*np.sin(t*8.3+i*2)) for t in (0,.14,.3,.45,.6,.76,.9,1)]
        P=spline(pts,3); limb(M,P,np.linspace(r*1.25,r*.3,len(P))*(1+.3*np.sin(np.arange(len(P))*2.1+i)),col,6,ridge=.14,rng=rng,cap=False)

# ---- Mirror Lakes: spires of blue flowers along the water, and pale stones that hold a little moonlight
SPIRE=(["#3a3a9c","#5a62d0","#8a9af0","#d8e0ff"],["#5a2c8c","#8450c0","#b88ae8","#f0dcff"],["#8a94c0","#c4cce8","#eef2ff","#ffffff"])
def lupine(M,rng,far=False):
    leaf=lambda p,n: ramp(["#2c5448","#4a7c64","#7cac88","#b4d4ac"],np.clip(.3+p[1]*.7+.25*n[1],0,1))
    for i in range(3 if far else 9):
        a=i*2.39996+rng.uniform(-.3,.3); q=(.14 if i==0 else .2+.055*i)*(1.6 if far else 1); o=V(np.cos(a)*q,0,np.sin(a)*q)
        h=rng.uniform(.7,1.25) if i else 1.4; lean=norm(o+V(0,.001,0))*rng.uniform(.04,.16); top=o+lean+V(0,h,0); base=o+lean*.45+V(0,h*.42,0)
        pal=SPIRE[0 if i%5 in(0,1,3) else (1 if i%5==2 else 2)]; w=(.18 if far else .105)*rng.uniform(.85,1.15)
        if far: limb(M,[base,mix(base,top,.35),top],[w*.5,w,.015],lambda p,n: ramp(pal,np.clip((p[1]-base[1])/(top[1]-base[1]+.01)+.2*n[1],0,1)),3,glow=.06,cap=False); continue
        limb(M,[o+V(0,-.05,0),base,top-V(0,.1,0)],[.016,.012,.006],leaf,3,cap=False)
        axis=top-base; limb(M,[base,top],[.012,.005],leaf,3,cap=False)
        for k in range(9):      # rows of little hooded bells round the stem, smaller towards the tip
            t=k/8; c=base+axis*(t*.96); size=w*(.62-.36*t)
            for n_ in range(4 if k<6 else 3):
                q=n_*np.pi/2+k*.8+rng.uniform(-.3,.3); o=V(np.cos(q),0,np.sin(q)); sd=V(-o[2],0,o[0])
                p=c+o*size*.8+V(0,rng.uniform(-.025,.025),0); cc=ramp(pal,np.clip(.18+.7*t+rng.uniform(-.14,.2),0,1))
                P=np.array([p-o*size*.5+V(0,size*.75,0),p+sd*size*.62-V(0,size*.35,0),p+o*size*.3-V(0,size*.8,0),p-sd*size*.62-V(0,size*.35,0)])
                F=np.array([(0,1,2),(0,2,3)]); M.add(P,np.vstack([F,F[:,::-1]]),[norm(o+V(0,.7,0))]*4,[cc*.82,cc,np.clip(cc*1.18,0,1),cc],np.array([(.07,.3)]*4),occ=.08)
    for i in range(4 if far else 11):
        a=i*2.39996+1.; d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); l=rng.uniform(.4,.62)
        hub=d*l*.7+V(0,.24+.11*(i%3),0); g0,g1,g2=hexc("#2e5c4a"),hexc("#548a70"),hexc("#8ab898")
        if far: ribbon(M,[d*.08+V(0,.06,0),hub,d*l*1.15+V(0,.16,0)],[s]*3,[.04,.14,.008],[g0,g1,g2],[V(0,1,0)]*3,[0,.2,.4]); continue
        ribbon(M,[d*.06+V(0,.03,0),hub],[s]*2,[.012,.008],[g0,g1],[V(0,1,0)]*2,[0,.15])
        for k in range(7):      # a hand of narrow leaflets
            q=a+k*2*np.pi/7+rng.uniform(-.15,.15); e=V(np.cos(q),0,np.sin(q)); es=V(-e[2],0,e[0]); n_=rng.uniform(.13,.21)
            ribbon(M,[hub,hub+e*n_*.6+V(0,.02,0),hub+e*n_+V(0,-.02,0)],[es]*3,[.008,.034,.003],[g0,g1,g2],[V(0,1,0)]*3,[.15,.25,.35])

MOON=["#7c86a8","#aab4cc","#d8dee8","#f8f8fc"]
def moonstone(M,rng,far=False):
    """three pale fingers of stone, leaning apart, cut with faintly lit rings"""
    for i,(x,z,h,r,tx,tz) in enumerate(((0,0,2.5,.5,.1,.04),(.85,.3,1.6,.38,.3,.12),(-.7,.35,1.15,.34,-.34,.16))):
        o=V(x,-.3,z); ax=norm(V(tx,1,tz)); ts=[0,.45,.8,1.]; pts=[o+ax*(h+.3)*t for t in ts]; rad=[r*1.1,r*.92,r*.66,r*.16]
        col=lambda p,n: ramp(MOON,np.clip(.3+.35*n[1]+.28*n[0]+.2*p[1]/2.5,0,1))*(1+.05*np.sin(p[1]*9+p[0]*4))
        limb(M,pts,rad,col,4 if far else 6,rng=rng,cap=True)
        if far: continue
        for t,k in ((.56,1),(.64,0)):      # two thin rings of light
            if i and k==0: continue
            c=o+ax*(h+.3)*t; rr=np.interp(t,ts,rad)*1.07
            P=np.array([c+V(np.cos(q),0,np.sin(q))*rr+V(0,dy,0) for dy in(0,.045) for q in np.arange(6)*np.pi/3]); N=np.tile(norm(V(0,.2,1)),(12,1))
            F=np.array([f for j in range(6) for f in((j,(j+1)%6,6+(j+1)%6),(j,6+(j+1)%6,6+j))]); N=norm((P-c)*V(1,0,1))
            M.add(P,M._orient(P,F,N),N,[hexc("#9cf0f4")]*12,(.75,0))
    if not far:
        for i in range(7):
            a=i*.9+.3; lump(M,V(np.cos(a)*rng.uniform(.7,1.2),.02,np.sin(a)*rng.uniform(.5,.9)),rng.uniform(.09,.18),lambda p,d: ramp(MOON,.35+.5*d[1]),rng,0,.3,squash=.6)

# ---- Gloomfen: curled stalks with lamps of seed, and drowned stumps crusted with violet shelves
def bogpod(M,rng,far=False):
    stalk=lambda p,n: ramp(["#1e2c24","#34503a","#5c7c44","#98a85c"],np.clip(p[1]*.6+.2*n[0],0,1))
    for i in range(3 if far else 5):
        a=i*2.39996+rng.uniform(-.3,.3); d=V(np.cos(a),0,np.sin(a)); h=2.0 if i==0 else rng.uniform(.8,1.5); r=rng.uniform(.3,.55)
        pts=[d*.08+V(0,-.05,0),d*.14+V(0,h*.62,0),d*r*.6+V(0,h,0),d*r+V(0,h*.9,0)]
        limb(M,pts if far else spline(pts,2),[.055,.04,.025,.014] if far else np.linspace(.06,.012,7),stalk,3 if far else 4,cap=False)
        tip=d*r+V(0,h*.9,0); rr=.13 if i else .18
        hot=["#d86414","#ffa424","#ffd860"] if i%3 else ["#6c28c0","#a858f0","#d8a8ff"]
        octa(M,tip-V(0,rr*1.15,0),rr*(1.35 if far else 1),lambda p,q: ramp(hot,.5+.5*q[1]),rng,.08,squash=1.35,glow=.45)
        if not far: octa(M,tip-V(0,.015,0),rr*.6,lambda p,q: hexc("#506c3c"),rng,.2,squash=.6)
    for i in range(4 if far else 9):
        a=i*2.39996+.8; d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); l=rng.uniform(.45,.75)
        ribbon(M,[d*.06+V(0,.02,0),d*l*.55+V(0,.4,0),d*l+V(0,.2,0)],[s]*3,[.07,.12*(1.4 if far else 1),.01],[hexc("#26402e"),hexc("#4c7040"),hexc("#8ca054")],[V(0,1,0)]*3,[0,.2,.4])

def mossstump(M,rng,far=False):
    def col(p,n):
        q=ramp(["#1c1814","#342c24","#544838"],np.clip(.3+.3*n[0]+.3*p[1],0,1)); m=smooth(-.1,.5,n[1]+.7*np.sin(p[0]*6+p[1]*2)*np.sin(p[2]*5+p[1]*3)+(p[1]-.6)*.5)
        return mix(q,hexc("#7c9c3c"),m)
    n=5 if far else 9
    limb(M,[V(0,-.2,0),V(.03,.35,0),V(.08,.85,.02),V(.1,1.05,.02)],[.52,.36,.31,.27],col,n,ridge=.16,rng=rng,cap=False)
    a=np.arange(n)*2*np.pi/n; ring=np.array([V(.1+np.cos(q)*.27,1.05+rng.uniform(-.08,.22),.02+np.sin(q)*.27) for q in a]); P=np.vstack([ring,[V(.1,.9,.02)]]); N=np.tile(V(0,1,0),(n+1,1))
    M.add(P,M._orient(P,np.array([(n,j,(j+1)%n) for j in range(n)]),N),N,[hexc("#4c3c28")]*n+[hexc("#14100c")],(0,0))
    for i in range(3 if far else 8):      # shelf fungus, lit from within
        q=i*2.2+.4; d=V(np.cos(q),0,np.sin(q)); s=V(-d[2],0,d[0]); y=.2+.1*((i*3)%7); r=rng.uniform(.24,.4); c=d*(.38-y*.08)+V(.05,y,0)
        P=np.array([c,c+s*r,c+d*r*.8+s*r*.7,c+d*r*1.15,c+d*r*.8-s*r*.7,c-s*r]); P[1:]+=V(0,.02,0); N=np.tile(norm(V(0,1,0)+d*.4),(6,1))
        cs=[hexc("#4c2878"),hexc("#8450c0"),hexc("#c89cf0"),hexc("#e8ccff"),hexc("#c89cf0"),hexc("#8450c0")]
        F=np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,5)]); M.add(P,M._orient(P,F,N),N,cs,(.45,0)); M.add(P-V(0,.03,0),M._orient(P,F,-N),-N,[c_*.6 for c_ in cs],(.3,0))
    if far: return
    for i in range(4):
        q=i*1.6+rng.uniform(-.3,.3); d=V(np.cos(q),0,np.sin(q)); limb(M,[d*.3+V(0,.24,0),d*.7+V(0,.12,0),d*rng.uniform(1.,1.3)+V(0,-.12,0)],[.14,.08,.02],col,5,cap=False)

# ---- Sunscar floor: tufts of straw and a few pebbles, scattered thin
def drytuft(M,rng,far=False):
    for i in range(5 if far else 9):
        a=i*2.39996+rng.uniform(-.4,.4); q=1.25*np.sqrt((i+.3)/(5 if far else 9)); b=V(np.cos(a)*q,0,np.sin(a)*q*.8); h=rng.uniform(.32,.58)
        for k in range(3 if far else 6):
            u=k*2.2+rng.uniform(-.5,.5); o=V(np.cos(u),0,np.sin(u)); s=V(-o[2],0,o[0])*(.04 if far else .024)
            P=np.array([b+o*.03-s,b+o*.03+s,b+o*h*rng.uniform(.5,.9)+V(0,h*rng.uniform(.6,1.1),0)])
            M.add(P,np.array([(0,1,2),(0,2,1)]),[V(0,1,0)]*3,[hexc("#8a6830"),hexc("#8a6830"),hexc("#ecd488")],np.array([(0,0),(0,0),(0,.2)]),occ=.1)
    if far: return
    for i in range(6):
        a=i*2.6+1.; q=rng.uniform(.3,1.5); r=rng.uniform(.05,.12)
        octa(M,V(np.cos(a)*q,r*.15,np.sin(a)*q),r,lambda p,d: ramp(["#8a5436","#b47c50","#dcae74","#f0d098"],.5+.5*d[1]),rng,.35,squash=.55)

# ---- Stormcrest: heather flattened by the wind, slates all leaning one way, and glass where lightning struck
HEATHER=(["#3a2c4c","#665086","#9674b0","#d0b0d8"],["#48304e","#7c567e","#aa769e","#dcb4c8"])
def heather(M,rng,far=False):
    leaf=["#26382c","#41583c","#68784a","#9a9c64"]
    for i,(x,z,r) in enumerate(((0,0,.62),(.68,.24,.44),(-.55,.38,.4),(.12,-.58,.34),(-.6,-.34,.28))):
        if far and i>2: break
        c=V(x,-r*.04,z); pal=HEATHER[i%2]
        def col(p,d,c=c,r=r,pal=pal):
            h=(p[1]-c[1])/(r*.6); return ramp(pal,np.clip(h*.8+.2,0,1)) if h>.1 else ramp(leaf,np.clip(.5+h,0,1))
        lump(M,c,r*.86,col,rng,0 if far else 1,.45,.2,squash=.68)
        if far: continue
        for k in range(int(r*26)):     # soft sprigs of many tiny bells, all combed one way
            a=rng.uniform(0,6.3); q=np.sqrt(rng.uniform(0,1))*r*.95; b=c+V(np.cos(a)*q,r*.5*np.sqrt(max(0,1-(q/r)**2))-.03,np.sin(a)*q)
            d=V(.11+rng.uniform(-.06,.06),rng.uniform(.14,.30),rng.uniform(-.07,.07)); t=b+d; s=V(0,0,.014)
            P=np.array([b-s,b+s,t]); M.add(P,np.array([(0,1,2),(0,2,1)]),[V(0,1,0)]*3,[ramp(leaf,.5),ramp(leaf,.5),ramp(pal,.35)],np.array([(0,.1),(0,.1),(0,.4)]),occ=.1)
            for n_ in range(4):
                p=b+d*(.45+.18*n_+rng.uniform(-.06,.06))+V(rng.uniform(-.03,.03),0,rng.uniform(-.03,.03)); w=rng.uniform(.026,.036); h=w*1.5
                yaw=rng.uniform(0,3.14); side=V(np.cos(yaw),0,np.sin(yaw))*w; cc=ramp(pal,rng.uniform(.5,1.))
                P=np.array([p+V(0,h*.5,0),p-side-V(0,h*.5,0),p+side-V(0,h*.5,0)]); M.add(P,np.array([(0,1,2),(0,2,1)]),[V(0,1,0)]*3,[cc*1.08,cc*.86,cc*.86],np.array([(0,.3)]*3),occ=.05)


SLATE=["#3a3c48","#5a5e6c","#868c98","#c4c8d0"]
def slate(M,rng,far=False):
    """thin plates of dark stone, tipped together by an age of wind, their tops broken off at a slant"""
    for i,(x,z,h,w,t) in enumerate(((0,0,1.7,.5,.16),(.55,.22,1.15,.4,.13),(-.6,.12,.85,.36,.12),(1.0,-.18,.6,.3,.1),(-.25,-.4,.5,.3,.1))):
        if far and i>2: break
        lean=V(.42+rng.uniform(-.08,.08),1,rng.uniform(-.1,.1)); o=V(x,-.2,z); sx=V(1,-.4,.1)*w; sz=V(0,0,1)*t
        top=o+lean*(h+.2); base=[o-sx-sz,o+sx-sz,o+sx+sz,o-sx+sz]; head=[top-sx*.8-sz*.7+V(0,.16,0),top+sx*.6-sz*.7-V(0,.2,0),top+sx*.6+sz*.7-V(0,.24,0),top-sx*.8+sz*.7+V(0,.12,0)]
        P0=np.array(base+head); mid=P0.mean(0)
        for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
            P=P0[list(f)]; n=norm(np.cross(P[1]-P[0],P[3]-P[0]));
            if n@(P.mean(0)-mid)<0: n=-n
            N=np.tile(n,(4,1)); cs=[ramp(SLATE,np.clip(.28+.45*n[1]+.3*n[0]+.16*(p[1]/h)+(.22 if f==(4,5,6,7) else 0),0,1)) for p in P]
            M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,cs,(0,0))
    if not far:
        for i in range(8):
            a=i*.8; lump(M,V(np.cos(a)*rng.uniform(.6,1.2),.02,np.sin(a)*rng.uniform(.4,.8)),rng.uniform(.08,.18),lambda p,d: ramp(SLATE,.35+.55*d[1]),rng,0,.35,squash=.45)

def fulgurite(M,rng,far=False):
    col=lambda p,n: ramp(["#2c3450","#56709c","#9cc4e4","#f0fcff"],np.clip(p[1]/2.1+.15*n[1],0,1))
    def branch(a,b,r0,r1,g):
        m=mix(a,b,.5)+rng.normal(0,.09,3); limb(M,[a,m,b],[r0,(r0+r1)/2,r1],col,3 if far else 5,glow=g,cap=False)
    trunk=[V(0,-.2,0),V(.12,.55,.05),V(-.06,1.1,-.02),V(.1,1.65,.06),V(0,2.15,0)]
    for i in range(4): branch(trunk[i],trunk[i+1],.2-.045*i,.155-.045*i,.12+.14*i)
    for i,(k,d,l) in enumerate(((1,V(1,.7,.2),.75),(2,V(-1,.9,-.3),.65),(3,V(.6,.9,-.7),.45))):
        e=trunk[k]+norm(d)*l; branch(trunk[k],e,.09,.015,.45)
        if not far: branch(e-norm(d)*.2,e+norm(d+V(.3,1,.5))*.3,.035,.008,.6)
    for i in range(3 if far else 7):     # the ground it split
        a=i*.95; lump(M,V(np.cos(a)*rng.uniform(.3,.65),.0,np.sin(a)*rng.uniform(.3,.65)),rng.uniform(.14,.24),lambda p,d: ramp(SLATE,.25+.5*d[1]),rng,0,.4,squash=.5)

# ---- Frostveil: rime-furred thorn with red berries, humps of drifted snow, and way-cairns with red cloth
SNOW=["#8ca0d0","#bccdec","#e4eefc","#ffffff"]
def rimebush(M,rng,far=False):
    if far:
        for p,r in ((V(0,.55,0),.6),(V(.5,.34,.2),.34)): octa(M,p,r,lambda q,d: ramp(["#6a5668","#a89cb8","#e8f0ff"],np.clip(.5+.55*d[1],0,1)),rng,.4,squash=.75)
        octa(M,V(.1,.7,.45),.16,lambda q,d: hexc("#d8303c"),rng,.2)
        return
    col=lambda p,n: ramp(["#3c2c38","#6e5868","#b8b0c8","#f4f8ff"],np.clip(p[1]*.6+.45*n[1],0,1))
    for i in range(17):
        a=i*2.39996+rng.uniform(-.3,.3); d=norm(V(np.cos(a),rng.uniform(.5,1.8),np.sin(a))); l=rng.uniform(.6,1.15)
        mid=d*l*.55+rng.normal(0,.07,3); end=d*l+rng.normal(0,.1,3)
        limb(M,[V(0,-.05,0),mid,end],[.05,.032,.008],col,3,sway=.3,cap=False)
        limb(M,[mid,mid+norm(d+rng.normal(0,.9,3))*.32],[.026,.006],col,3,sway=.4,cap=False)
        if i%2==0:
            for k in range(3): octa(M,end+rng.normal(0,.05,3),.052,lambda p,q: ramp(["#8a0c24","#d82434","#ff6a54"],.5+.5*q[1]),rng,.1,sway=.35)
    for i in range(3):
        a=i*2.2; lump(M,V(np.cos(a)*.3,.02,np.sin(a)*.3),.3,lambda p,d: ramp(SNOW,.45+.55*d[1]),rng,0,.2,squash=.4)

def snowmound(M,rng,far=False):
    for i,(x,z,r) in enumerate(((0,0,.95),(.8,.3,.55),(-.7,-.2,.45))):
        if far and i==2: break
        lump(M,V(x,-r*.08,z),r,lambda p,d: ramp(SNOW,np.clip(.4+.45*d[1]+.3*d[0],0,1)),rng,0 if far else 1,.14,squash=.5,normal_up=.3)
    if far: return
    for i in range(16):      # dead grass standing out of the drift
        a=i*2.39996; q=rng.uniform(.55,1.25); b=V(np.cos(a)*q,.02,np.sin(a)*q*.8); h=rng.uniform(.3,.6); s=V(.018,0,0)
        P=np.array([b-s,b+s,b+V(rng.uniform(-.1,.2),h,rng.uniform(-.1,.1))]); M.add(P,np.array([(0,1,2),(0,2,1)]),[V(0,1,0)]*3,[hexc("#7a5c34"),hexc("#7a5c34"),hexc("#e0c480")],np.array([(0,0),(0,0),(0,.25)]),occ=.1)

def cairn(M,rng,far=False):
    """stacked flat stones with snow on them and a strip of red cloth: someone has walked here"""
    y=-.1
    for i,(r,h) in enumerate(((.55,.36),(.44,.3),(.36,.28),(.27,.24),(.18,.22))):
        c=V(rng.uniform(-.06,.06),y+h*.5,rng.uniform(-.06,.06))
        lump(M,c,r,lambda p,d,c=c: ramp(SNOW,.5+.5*d[1]) if d[1]>.5 else ramp(["#2c2c3c","#50546a","#80849a"],np.clip(.55+.5*d[0]+.3*d[1],0,1)),rng,0 if far else 1,.14,squash=h/r*.62)
        y+=h*.72
    pole=[V(0,y-.2,0),V(.04,y+.75,0)]
    limb(M,pole,[.035,.025],lambda p,n: hexc("#5a4030"),3,cap=False)
    t=pole[1]
    for k,(dy,l) in enumerate(((0,.62),(-.2,.44))):
        ribbon(M,[t+V(0,dy,0),t+V(l*.55,dy-.04,.06),t+V(l,dy-.12,0)],[V(0,1,0)]*3,[.085,.065,.015],[hexc("#a81c2c"),hexc("#d8323c"),hexc("#f46050")],[V(0,0,1)]*3,[0,.25,.6])

def menhir(M,rng,far=False):
    """old standing stones on the moor: tall slate fingers, all heeled with the weather, banded with ochre lichen"""
    import prop_rocks as R
    def col(p,n):
        c=ramp(["#353a58","#565f80","#8089a6","#b4bccb"],np.clip(.42+.34*n[1]+.24*n[0]+.04*p[1],0,1))
        l=np.sin(p[0]*3.1+p[1]*1.7)+np.sin(p[2]*2.6-p[1]*2.9)+np.sin(p[1]*4.3+p[0])
        if l>1.05: c=mix(c,hexc("#b8a262") if p[1]>2. else hexc("#7c8660"),.45)
        return c
    for i,(x,z,w,h,yaw,lean) in enumerate(((-.5,0,.62,6.6,.2,-.07),(.95,.5,.52,4.7,-.5,.12),(.5,-1.0,.42,3.3,.9,.2),(-1.6,.7,.46,2.2,.4,-.3))):
        for k,(y0,hh,sc,jag) in enumerate(((0,.62,1.0,0),(.58,.42,.76,.07))):
            c=V(x-np.sin(lean)*h*(y0+hh*.5),h*(y0+hh*.5)-.25,z)
            R.block(M,c,(w*sc,h*hh*.56,w*.6*sc),rng,col,yaw+k*.25,0,lean+jag*(1 if i%2 else -1),cuts=0 if far else 2,soft=not far,paint=(0,0),bevel=.3,jit=.11)
    if not far:
        for i in range(7):
            a=i*.95; lump(M,V(np.cos(a)*rng.uniform(1.0,2.3),.02,np.sin(a)*rng.uniform(.8,1.8)),rng.uniform(.14,.34),lambda p,d: ramp(["#353a58","#565f80","#a8b0c2"],np.clip(.4+.6*d[1],0,1)),rng,0,.35,squash=.5)

def moorgrass(M,rng,far=False):
    """tall straw-gold moor grass with white cotton heads that toss in the wind"""
    for i,(x,z,s) in enumerate(((0,0,1.),(.7,.35,.75),(-.6,.5,.65),(.15,-.7,.7))):
        if far and i>1: break
        n=9 if far else 26
        for k in range(n):
            a=k*2.39996+rng.uniform(-.3,.3); o=V(np.cos(a),0,np.sin(a)); w=V(-o[2],0,o[0])*(.07 if far else .022); b=V(x,-.03,z)+o*rng.uniform(.02,.16)*s; h=rng.uniform(.55,1.05)*s
            m=b+o*h*.16+V(.05*h,h*.72,0); t=b+o*h*.42+V(.2*h,h*rng.uniform(.85,1.05),0)
            P=np.array([b-w,b+w,m+w*.65,m-w*.65,t]); c0,c1,c2=hexc("#6a5c2a"),hexc("#c39c40"),hexc("#f2d882")
            F=np.array([(0,1,2),(0,2,3),(3,2,4)]); M.add(P,np.vstack([F,F[:,::-1]]),[V(0,1,0)]*5,[c0,c0,c1,c1,c2],np.array([(0,0),(0,0),(0,.3),(0,.3),(0,.7)]),occ=.1)
            if not far and k%6==0: octa(M,t,.045,lambda p,d: ramp(["#c8c0b4","#f4f0e6","#ffffff"],np.clip(.6+.5*d[1],0,1)),rng,.25,squash=.8,sway=.75)

def scree(M,rng,far=False):
    """a spill of broken slate with a little bleached grass among it"""
    for i in range(5 if far else 13):
        a=i*2.39996; q=1.3*np.sqrt((i+.3)/(5 if far else 13)); c=V(np.cos(a)*q,0,np.sin(a)*q*.8); r=rng.uniform(.1,.27)*(1.4 if far else 1)
        octa(M,c+V(0,r*.18,0),r,lambda p,d: ramp(SLATE,np.clip(.35+.5*d[1]+.25*d[0],0,1)),rng,.45,squash=.5)
    if far: return
    for i in range(14):
        a=rng.uniform(0,6.3); q=rng.uniform(.2,1.4); b=V(np.cos(a)*q,0,np.sin(a)*q*.8); h=rng.uniform(.18,.34); s=V(0,0,.02)
        for k in(-1,0,1):
            P=np.array([b-s,b+s,b+V(h*rng.uniform(.5,1.1),h*rng.uniform(.6,1.),k*.1)]); M.add(P,np.array([(0,1,2),(0,2,1)]),[V(0,1,0)]*3,[hexc("#4c5c4c"),hexc("#4c5c4c"),hexc("#c0c8a0")],np.array([(0,0),(0,0),(0,.3)]),occ=.1)

# ---- Sunken Coast: pale marram tussocks, red-flowered shrubs, and coral thrown up on the sand
def marram(M,rng,far=False):
    """low wiry tussocks laid over by the sea wind, with bare sand between them"""
    for i,(x,z,s) in enumerate(((0,0,1.),(.95,.45,.8),(-.8,.7,.7),(.2,-.95,.75),(-.7,-.55,.55))):
        if i>2: break
        n=7 if far else 13
        for k in range(n):
            a=k*2.39996+rng.uniform(-.4,.4); q=rng.uniform(.02,.2)*s; o=V(np.cos(a),0,np.sin(a)); w=V(-o[2],0,o[0])*(.11 if far else .06); b=V(x,-.03,z)+o*q; h=rng.uniform(.4,.72)*s
            m=b+o*h*.22+V(.22*h,h*.80,0); t=b+o*h*.35+V(h*rng.uniform(.95,1.25),h*rng.uniform(.45,.75),0)      # bent over, all leaning off the sea
            P=np.array([b-w,b+w,m+w*.65,m-w*.65,t]); c0,c1,c2=hexc("#6a7c38"),hexc("#b0ac50"),hexc("#ecd884")
            F=np.array([(0,1,2),(0,2,3),(3,2,4)]); M.add(P,np.vstack([F,F[:,::-1]]),[V(0,1,0)]*5,[c0,c0,c1,c1,c2],np.array([(0,0),(0,0),(0,.3),(0,.3),(0,.7)]),occ=.1)

def hibiscus(M,rng,far=False):
    leaf=["#1e5c44","#2e8450","#58ac5c","#a4d474"]
    for i,(x,y,z,r) in enumerate(((0,.5,0,.62),(.55,.3,.2,.44),(-.5,.34,-.14,.46))):
        if far and i>1: break
        lump(M,V(x,y,z),r,lambda p,d: ramp(leaf,np.clip(.3+.5*d[1]+.2*d[0],0,1)),rng,0 if far else 1,.34,.25,squash=.85)
    for i in range(3 if far else 11):
        a=i*2.39996; q=rng.uniform(.15,.8); p=V(np.cos(a)*q,.95-.45*q+rng.uniform(-.04,.1),np.sin(a)*q*.75); d=norm(p-V(0,.2,0)); u=norm(np.cross(d,V(.2,1,.1))); v=np.cross(d,u); r=.17 if far else .13
        P=np.array([p]+[p+(u*np.cos(k*np.pi/5)+v*np.sin(k*np.pi/5))*r*(1. if k%2==0 else .55)+d*(.05 if k%2==0 else .02) for k in range(10)]); N=[d]*11
        pal=("#b81850","#ff4a70","#ffa0a8") if i%4 else ("#e06420","#ffa030","#ffd878")
        M.add(P,M._orient(P,np.array([(0,1+k,1+(k+1)%10) for k in range(10)]),np.array(N)),N,[hexc(pal[0])]+[hexc(pal[1] if k%2 else pal[2]) for k in range(10)],(.06,.35),occ=.05)
        if not far: octa(M,p+d*.09,.035,lambda q_,dd: hexc("#ffe060"),rng,.1,squash=1.6,glow=.2)

CORAL=(["#c84860","#f07878","#ffb4a0","#ffe4d4"],["#d87830","#f8a850","#ffd890","#fff0cc"],["#a89c90","#ded4c4","#f8f2e4","#ffffff"])
def fancoral(M,rng,far=False):
    for i,(x,z,h) in enumerate(((0,0,1.15),(.7,.25,.7),(-.55,.35,.55))):
        if far and i>1: break
        pal=CORAL[i]; col=lambda p,n,h=h,pal=pal: ramp(pal,np.clip(p[1]/h+.15*n[1],0,1))
        def grow(a,d,l,r,depth):
            b=a+d*l; limb(M,[a,mix(a,b,.5)+rng.normal(0,.03,3),b],[r,r*.85,r*.7],col,3 if far else 4,cap=depth==0 and not far)
            if depth>0:
                for s in(-1,1): grow(b,norm(d+V(s*rng.uniform(.4,.8),.15,rng.uniform(-.2,.2))),l*.78,r*.68,depth-1)
        grow(V(x,-.1,z),V(0,1,0),h*.42,.1*h,1 if far else 3)
    for i in range(2 if far else 6):
        a=i*1.3+.6; lump(M,V(np.cos(a)*rng.uniform(.6,1.1),.0,np.sin(a)*rng.uniform(.5,.9)),rng.uniform(.1,.19),lambda p,d: ramp(CORAL[2],.3+.6*d[1]),rng,0,.3,squash=.55)

# ---- Hollow Deep: curling fronds of light, split geodes, and clusters of breathing spore lamps
def glowfrond(M,rng,far=False):
    for i in range(4 if far else 8):
        a=i*2.39996+rng.uniform(-.3,.3); o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); h=rng.uniform(.8,1.6) if i else 1.9; l=rng.uniform(.35,.75)
        pts=[o*.05+V(0,-.05,0),o*l*.3+V(0,h*.7,0),o*l*.75+V(0,h,0),o*l*1.1+V(0,h*.82,0),o*l*.92+V(0,h*.66,0)]      # curled like a young fern
        pal=("#173c58","#1c8c94","#4ce8d0","#d8fff4") if i%3 else ("#3a1c60","#8c34a8","#f064d8","#ffd8fc")
        path=pts if far else spline(pts,2); n=len(path); w=np.linspace(.11,.03,n)*(1.7 if far else 1)
        ribbon(M,path,[s]*n,w,[ramp(pal,t) for t in np.linspace(.1,1,n)],[V(0,1,0)]*n,[.1*t for t in range(n)] if False else list(np.linspace(0,.5,n)),glow=.55)
        if not far: octa(M,pts[-1],.07,lambda p,d: ramp(pal,.9+.1*d[1]),rng,.1,glow=.9)

def geode(M,rng,far=False):
    """a stone broken open: dark outside, violet teeth within"""
    out=["#1c1830","#342c50","#54486c","#786a90"]
    for x,z,r,tilt in ((0,0,.75,.0),(.95,.3,.4,.4)):
        v,f=ico(0 if far else 1); v=v*(1+rng.uniform(-.2,.2,len(v)))[:,None]; keep=np.array([v[t][:,[1,2]].dot([.55,.83]).mean()<.3 for t in f]); P=np.array([x,r*.45,z])+v*r
        col=np.array([ramp(out,np.clip(.4+.5*d[1],0,1)) for d in norm(v)]); M.add(P,f[keep],norm(v),col,(0,0))
        mouth=V(x,r*.52,z+r*.16); face=norm(V(0,.55,.83)); u=V(1,0,0); w=np.cross(face,u)
        ring=np.array([mouth+(u*np.cos(k*.897)+w*np.sin(k*.897))*r*.82 for k in range(7)]); P2=np.vstack([ring,[mouth-face*r*.35]]); N=np.tile(face,(8,1))
        M.add(P2,M._orient(P2,np.array([(7,k,(k+1)%7) for k in range(7)]),N),N,[hexc("#8a50d0")]*7+[hexc("#30105c")],(.3,0))
        for i in range(3 if far else 10):
            a=rng.uniform(0,6.3); q=np.sqrt(rng.uniform(0,1))*r*.6; base=mouth+(u*np.cos(a)+w*np.sin(a))*q-face*r*.22; d=norm(face+rng.normal(0,.35,3))
            M.crystal(base,d,rng.uniform(.3,.6)*r,rng.uniform(.08,.14)*r,"root",hexc("#7c3cd8"),hexc("#f0b0ff"),.7,4)

def sporepod(M,rng,far=False):
    for i,(x,z,h,r) in enumerate(((0,0,.95,.27),(.42,.2,.6,.2),(-.36,.28,.45,.17),(.12,-.42,.7,.22),(-.4,-.25,.3,.13))):
        if far and i>3: break
        top=V(x*1.2,h,z*1.2)
        if not far: limb(M,[V(x*.4,-.05,z*.4),V(x*.8,h*.6,z*.8),top],[.04,.03,.025],lambda p,n: ramp(["#241c48","#4c3c7c","#7c68a8"],p[1]),4,cap=False)
        pal=["#8c1c6c","#e848a0","#ffa0d0","#ffe4f4"] if i%2 else ["#14608c","#28b4c8","#8cf0e4","#e8fffc"]
        v,f=ico(0 if far else 1); P=top+v*r*V(1,1.2,1)
        M.add(P,f,norm(v),np.array([ramp(pal,np.clip(.45+.5*d[1],0,1)) for d in norm(v)]),(.6,0))
        if not far:
            for k in range(6):
                a=k*1.05+i; o=V(np.cos(a),.35,np.sin(a)); octa(M,top+norm(o)*r*1.08,r*.16,lambda p,d: hexc("#fff4ff"),rng,.1,glow=.9)
    for i in range(3 if far else 7):
        a=i*.9; d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); l=rng.uniform(.4,.7)
        ribbon(M,[d*.05+V(0,.02,0),d*l*.6+V(0,.22,0),d*l+V(0,.06,0)],[s]*3,[.05,.09,.01],[hexc("#201c4c"),hexc("#343c84"),hexc("#4c9cb4")],[V(0,1,0)]*3,[0,.15,.3],glow=.1)

def footgrass(M,rng,far=False):
    """broad-bladed clumps that stand against the foot of a cliff; few blades, so that thousands cost little"""
    for i in range(5 if far else 11):
        a=i*2.39996+rng.uniform(-.3,.3); o=V(np.cos(a),0,np.sin(a)); w=V(-o[2],0,o[0])*(.06 if far else .036); b=o*rng.uniform(.02,.3)+V(0,-.03,0); h=rng.uniform(.34,.74)
        m=b+o*h*.18+V(0,h*.72,0); t=b+o*h*rng.uniform(.4,.8)+V(0,h*rng.uniform(.85,1.05),0); c0,c1,c2=hexc("#3e6428"),hexc("#6e9a36"),hexc("#b4c858")
        P=np.array([b-w,b+w,m+w*.7,m-w*.7,t]); F=np.array([(0,1,2),(0,2,3),(3,2,4)]); M.add(P,np.vstack([F,F[:,::-1]]),[V(0,1,0)]*5,[c0,c0,c1,c1,c2],np.array([(0,0),(0,0),(0,.3),(0,.3),(0,.8)]),occ=.1)

def grasstuft(M,rng,far=False):
    """a tuft of long grass that the scythe cannot reach: at the foot of walls and fences"""
    for i in range(5 if far else 26):
        a=i*2.39996+rng.uniform(-.3,.3); o=V(np.cos(a),0,np.sin(a)); w=V(-o[2],0,o[0])*(.05 if far else .02); b=o*rng.uniform(.02,.28)+V(0,-.03,0); h=rng.uniform(.3,.72)
        m=b+o*h*.18+V(0,h*.72,0); t=b+o*h*rng.uniform(.4,.8)+V(0,h*rng.uniform(.85,1.05),0); c0,c1,c2=hexc("#3e6428"),hexc("#6e9a36"),hexc("#b4c858")
        P=np.array([b-w,b+w,m+w*.7,m-w*.7,t]); F=np.array([(0,1,2),(0,2,3),(3,2,4)]); M.add(P,np.vstack([F,F[:,::-1]]),[V(0,1,0)]*5,[c0,c0,c1,c1,c2],np.array([(0,0),(0,0),(0,.2),(0,.2),(0,.45)]),occ=.1)
