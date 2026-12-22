"""Colouring of the sculpted skin: value gradient, soft markings, face mask, socks and paws."""
import numpy as np
import grove
from sculpt import V, norm, mix, smooth, hexc

DARK=hexc("#2a2024"); BARK=hexc("#6b4a34"); WINE=hexc("#6e1d16")

def deep(c,t=.3): return mix(c,c*c*V(.9,.8,1.0),t)
def light(c,t=.3): return mix(c,V(1,.97,.88),t)

def seg_mask(p2,a,b,w0,bend):
    """a curved teardrop from a (wide) to b (point) in a 2D projection"""
    ab=b-a; L2=ab@ab; t=np.clip(((p2-a)@ab)/L2,0,1); side=np.array([-ab[1],ab[0]])/np.sqrt(L2)
    c=a+ab*t[:,None]+side*(bend*np.sin(t*np.pi))[:,None]; d=np.linalg.norm(p2-c,axis=1)
    return smooth(.012,-.008,d-w0*(1-t)**.8), t

def pick(bid,n):
    h=0
    for ch in bid: h=(h*31+ord(ch))%9973
    return h%n

def markings(b,s,A,m,c,main,belly,acc,G,free,headw,bw):
    """designed coat patterns laid out along the spine: every mark has a place, none is random"""
    vis=b["visual"]; F=set(vis["features"]); v,n=m["v"],m["n"]; uv=np.zeros((len(v),2))
    B=sorted((np.asarray(q,float) for q in A["back"]),key=lambda q:q[2]); upright=A.get("upright"); br=A["body_r"]
    z0,z1=B[0][2],B[-1][2]; mid=(z0+z1)*.5; ln=max(z1-z0,br*1.6); z0,z1=mid-ln*.5,mid+ln*.5
    yc=np.interp(v[:,2],[q[2] for q in B],[q[1] for q in B])
    if upright: yb,yt=min(q[1] for q in B)-br,max(q[1] for q in B)+br*.4; u=(yt-v[:,1])/max(yt-yb,.1); dorsal=smooth(-.25,.35,n[:,2])
    else: u=(v[:,2]-z0)/(z1-z0); dorsal=smooth(-.35,.15,n[:,1]+(v[:,1]-yc)/br*.6)
    ax=np.abs(v[:,0]); body=free*(1-headw*.85)*(1-bw(lambda x:x.startswith(("leg","arm"))))
    glow=G if G>0 else 0.
    def lay(a,col,k=.95):
        nonlocal c
        a=np.clip(a,0,1); c=mix(c,col,(a*k)[:,None]); uv[:,0]=np.maximum(uv[:,0],a*glow)
    ink=acc if abs(acc.mean()-main.mean())>.12 else (light(acc,.45) if main.mean()<.45 else deep(acc,.8)*.8)
    kind="stripes" if "stripes" in F else "dapples" if "spots" in F else ("saddle","dorsal","plain","mask","collar")[pick(b["id"],5)]
    if kind=="collar" and vis["body"]=="sauropod": kind="plain"
    if kind=="stripes":
        # tapering bands swept back from the spine, thinning to a point down each flank
        q=u*4.3+ax/br*.45; d=np.abs(q-np.floor(q)-.5); reach=np.clip(dorsal,0,1)
        lay(smooth(.035,-.035,d-.24*reach)*smooth(.05,.45,reach)*smooth(-.06,.02,u)*smooth(1.12,1.0,u)*body,ink)
        tw=bw(lambda x:x.startswith("tail"))
        if tw.any(): lay(smooth(.3,.7,np.sin(v[:,2]*26))*smooth(.3,.7,tw),ink)
    elif kind=="dapples":
        # two rows of round dapples following the back, biggest over the shoulders
        for k,(t,lane,r) in enumerate(((.08,.55,.24),(.36,.75,.30),(.64,.65,.25),(.9,.5,.19),(.22,.12,.15),(.5,.1,.17),(.78,.1,.13),(.3,1.35,.14),(.62,1.3,.12))):
            for q in(-1,1):
                if upright: o=V(0,yt-(yt-yb)*t,B[0][2]); d=V(q*np.sin(lane),0,np.cos(lane))
                else: zz=z0+(z1-z0)*t; o=V(0,np.interp(zz,[p[2] for p in B],[p[1] for p in B]),zz); d=V(q*np.sin(lane),np.cos(lane),0)
                p=s.surf(o,d); dist=np.linalg.norm(v-p,axis=1); R=max(br*r,.028)
                lay(smooth(.010,-.010,dist-R)*(1-headw*.7),light(ink,.15))
    elif kind=="saddle":
        # a darker cape over the back with one clean scalloped edge and a light seam
        edge=(v[:,1]-yc)/br+n[:,1]*.5-.42-.12*np.abs(np.sin(u*9.4)) if not upright else n[:,2]-.35-.12*np.abs(np.sin(v[:,1]*22))
        span=smooth(-.02,.08,u)*smooth(1.0,.85,u)*body
        lay(smooth(-.04,.04,edge)*span,deep(main,.85)*.88,.9); lay(smooth(.07,.02,np.abs(edge+.1))*span,light(acc,.35),.8)
    elif kind=="dorsal":
        # one stripe down the spine with short ribs off it
        w=br*(.17+.05*np.cos(u*12)); rib=smooth(.55,.85,np.cos(u*31))*br*.28
        lay(smooth(.012,-.012,ax-w-rib)*smooth(.3,.7,dorsal)*smooth(-.05,.05,u)*free,ink,.9)
    hr=A["head_r"]; H_=np.asarray(A["head"],float); face_=headw*smooth(.25,-.1,(v[:,2]-H_[2])/hr)
    if kind=="mask":
        # a band through the eyes
        y=(v[:,1]-H_[1])/hr-.14+np.abs(v[:,0])/hr*-.16
        lay(smooth(.05,-.05,np.abs(y)-.24)*face_,deep(main,.85)*.8,.9)
    elif kind in("collar","plain"):
        # a blaze down the forehead; some also wear a collar ring
        lay(smooth(.02,-.02,ax-hr*.17*np.clip((v[:,1]-H_[1])/hr+.3,0,1))*smooth(-.02,.1,(v[:,1]-H_[1])/hr)*face_,light(belly,.3),.9)
        if kind=="collar" and not upright:
            nz=A["neck"][0][2] if len(A["neck"]) else z0
            lay(smooth(.012,-.012,np.abs(v[:,2]-(nz*.5+z0*.5)+(v[:,1]-yc)*.35)-br*.14)*(1-headw)*free,ink,.9)
    return c,uv

def paint(b,s,A,m,main,belly,acc,G,rng):
    vis=b["visual"]; F=set(vis["features"]); v,n,PW=m["v"],m["n"],m["pw"]; z=np.zeros(len(v)); pw=lambda k:PW.get(k,z)
    names=list(s.bones); W=m["w"]; Ws=W/(W.sum(1,keepdims=True)+1e-9)
    bw=lambda f:Ws[:,[i for i,x in enumerate(names) if f(x)]].sum(1) if any(f(x) for x in names) else z
    low=bw(lambda x:x.startswith("leg") and x.endswith("l")); leg=bw(lambda x:x.startswith(("leg","arm"))); headw=bw(lambda x:x in("head","jaw"))
    flame=bool({"mane_flame","tail_flame"}&F); leafy=bool({"antlers","mane_leaf"}&F)
    up=n[:,1]; H=max(v[:,1].max(),.1)
    if "mane_flame" in F and vis["body"]=="canine" and main.mean()>=.25: main=mix(main,WINE,.22)
    c=np.tile(main,(len(v),1))
    if vis["body"]=="golem": return np.tile(mix(main,DARK,.45),(len(v),1)),np.zeros((len(v),2))   # the shadowed core between the stones
    if vis["body"]=="treant":   # bark: lit ridge crests, dark valleys, darker feet
        q=np.cos(grove.ridge_phase(v)); c=c*(1+(.14*smooth(.2,.9,q)-.22*smooth(-.1,-.9,q))*smooth(.06,.3,v[:,1]))[:,None]
        c=mix(c,mix(main,DARK,.45),smooth(.5,.05,v[:,1])[:,None])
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
    t=np.clip(t,0,1)
    bel=mix(np.tile(belly,(len(v),1)),light(belly,.25),(smooth(.2,-.8,up)*.4)[:,None])
    c=mix(c,bel,smooth(.32,.68,t)[:,None])   # one clean edge between back colour and belly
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
    c,uv=markings(b,s,A,m,c,main,belly,acc,G,free,headw,bw)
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
