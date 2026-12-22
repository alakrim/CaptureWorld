"""Colouring of the sculpted skin: value gradient, soft markings, face mask, socks and paws."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc

DARK=hexc("#2a2024"); BARK=hexc("#6b4a34"); WINE=hexc("#6e1d16")

def deep(c,t=.3): return mix(c,c*c*V(.9,.8,1.0),t)
def light(c,t=.3): return mix(c,V(1,.97,.88),t)

def seg_mask(p2,a,b,w0,bend):
    """a curved teardrop from a (wide) to b (point) in a 2D projection"""
    ab=b-a; L2=ab@ab; t=np.clip(((p2-a)@ab)/L2,0,1); side=np.array([-ab[1],ab[0]])/np.sqrt(L2)
    c=a+ab*t[:,None]+side*(bend*np.sin(t*np.pi))[:,None]; d=np.linalg.norm(p2-c,axis=1)
    return smooth(.012,-.008,d-w0*(1-t)**.8), t

def paint(b,s,A,m,main,belly,acc,G,rng):
    vis=b["visual"]; F=set(vis["features"]); v,n,PW=m["v"],m["n"],m["pw"]; z=np.zeros(len(v)); pw=lambda k:PW.get(k,z)
    names=list(s.bones); W=m["w"]; Ws=W/(W.sum(1,keepdims=True)+1e-9)
    bw=lambda f:Ws[:,[i for i,x in enumerate(names) if f(x)]].sum(1) if any(f(x) for x in names) else z
    low=bw(lambda x:x.startswith("leg") and x.endswith("l")); leg=bw(lambda x:x.startswith(("leg","arm"))); headw=bw(lambda x:x in("head","jaw"))
    flame=bool({"mane_flame","tail_flame"}&F); leafy=bool({"antlers","mane_leaf"}&F)
    up=n[:,1]; H=max(v[:,1].max(),.1)
    if "mane_flame" in F and vis["body"]=="canine" and main.mean()>=.25: main=mix(main,WINE,.22)
    c=np.tile(main,(len(v),1))
    if vis["body"]=="golem": return np.tile(mix(acc,V(1,1,.9),.15),(len(v),1)),np.tile([.85,0.],(len(v),1))   # the lit core seen between the stones
    if vis["body"]=="treant":   # bark: long streaks up the trunk, darker feet
        ang=np.arctan2(v[:,0],v[:,2]); q=np.sin(ang*11+np.sin(v[:,1]*7)*1.3+v[:,0]*9)
        c=c*(1+.11*smooth(.3,.8,q)-.14*smooth(-.3,-.8,q))[:,None]
        c=mix(c,mix(main,DARK,.45),smooth(.5,.05,v[:,1])[:,None])
        face=smooth(1.25,.8,np.sqrt((v[:,0]/.25)**2+((v[:,1]-.95)/.23)**2))*smooth(-.2,-.75,n[:,2])
        heart=belly if belly.min()>.35 else mix(main,belly,.3)
        c=mix(c,heart*(1+.07*smooth(.3,.8,q))[:,None],face[:,None])
        return np.clip(c,0,1),np.zeros((len(v),2))
    # deeper along the spine, lighter toward the underside
    back=smooth(.35,.95,up)*(1-headw*.6); c=mix(c,deep(main,.55),(back*.55)[:,None])
    under=smooth(.0,.7,-up)*(1-leg*.9)
    front=smooth(.3,.85,-n[:,2])*smooth(.30,-.02,np.linalg.norm(v-A["chest"],axis=1)-.12)
    t=np.clip(np.maximum(under,front)+pw("belly")+smooth(.35,.75,pw("muzzle")),0,1)*(1-pw("paw"))
    # pale face: cheeks, chin and muzzle below the eyes
    hc=np.asarray(A["head"]); hr=A["head_r"]
    if A.get("nose"):
        ey=hc[1]+hr*.12 - (np.abs(v[:,0]-hc[0])/hr)**1.5*hr*.12
        mask=headw*smooth(ey-hr*.02,ey-hr*.30,v[:,1])*smooth(.35,-.15,(v[:,2]-hc[2])/hr)
        t=np.maximum(t,mask)
    soft=rng.uniform(0,6.28); t=np.clip(t+np.sin(v[:,0]*31+v[:,2]*27+soft)*.12*t*(1-t)*4,0,1)
    bel=mix(np.tile(belly,(len(v),1)),light(belly,.25),(smooth(.2,-.8,up)*.4)[:,None])
    c=mix(c,bel,smooth(.15,.85,t)[:,None])
    # stockings and paws
    hound="mane_flame" in F and vis["body"]=="canine"
    if leafy: sock,paw=BARK,DARK*1.25
    elif hound and main.mean()>=.25: sock,paw=mix(belly,main,.04),mix(belly,V(1,1,1),.12)
    elif flame: sock,paw=mix(main,WINE,.55),mix(belly,main,.18)
    else: sock,paw=deep(main,.8)*.86,mix(deep(main,.8),DARK,.45)
    lowy=smooth(H*.36,H*.08,v[:,1])
    if hound: lowy=smooth(H*.29,H*.22,v[:,1]+np.sin(v[:,0]*40+v[:,2]*33)*.014)
    sk=np.clip(np.maximum(low*lowy,pw("sock")*smooth(.0,.5,1-headw)*(.35+.65*lowy)),0,1)
    c=mix(c,sock,(sk*(.97 if hound else .88))[:,None])
    pm=smooth(.3,.7,pw("paw")); c=mix(c,paw,pm[:,None])
    c=mix(c,deep(main,.45)*.9*(1+.2*up[:,None]),pw("shell")[:,None]); c=mix(c,light(belly,.25),pw("ruff")[:,None]*.85)
    uv=np.zeros((len(v),2)); free=np.clip(1-pm-smooth(.2,.8,t),0,1)
    if "stripes" in F:
        q=np.sin(v[:,2]*15+np.sin(v[:,1]*6+v[:,0]*3)*1.5+np.abs(v[:,0])*5)
        a=smooth(.45,.72,q)*free*smooth(-.1,.6,up+np.abs(n[:,0])*.3)*(1-headw*.7); c=mix(c,acc,(a*.9)[:,None]); uv[:,0]+=a*G
    if "spots" in F:
        pts=v[rng.choice(len(v),34,replace=False)]; rad=rng.uniform(.024,.062,34); d=np.min(np.linalg.norm(v[:,None]-pts[None],axis=2)-rad,1)
        a=smooth(.016,-.012,d)*free*(1-headw*.6); c=mix(c,light(acc,.12),(a*.9)[:,None]); uv[:,0]+=a*G
    if flame and not hound and "stripes" not in F:
        # flame tongues licking up and back from shoulder and hip
        p2=np.stack([v[:,2],v[:,1]],1); tongue=z.copy(); heat=z.copy()
        for bn in ("leg0u","leg2u"):
            if bn not in s.bones: continue
            hp=s.bones[bn][0]; o=np.array([hp[2],hp[1]-H*.14])
            for k,(dz,dy,w,bend) in enumerate(((.05,.34,.070,.04),(.24,.24,.055,.05),(.30,.06,.042,.035),(-.10,.22,.040,-.03))):
                a,tt=seg_mask(p2,o+np.array([dz*.1,dy*.05]),o+np.array([dz,dy])*(.85 if bn=="leg0u" else 1.0),w,bend)
                a*=smooth(.2,.6,np.abs(n[:,0]))*(1-headw); heat=np.where(a>tongue,tt,heat); tongue=np.maximum(tongue,a)
        col=mix(np.tile(light(acc,.35),(len(v),1)),acc,smooth(0,.8,heat)[:,None])
        c=mix(c,col,(tongue*(1-pm))[:,None]*.95); uv[:,0]+=tongue*G*.45
    return c,uv
