#!/usr/bin/env python3
"""Bakes the Warden and the villagers to assets/props/<name>.glb. Usage: build_humans.py [name ...]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from build_props import OUT, X
from sculpt import *
from locks import lock, add
import faces, paint

# joint places are shared by everyone: the motion code measures its steps from the legs
BONES=dict(root=((0,.92,0),None),chest=((0,1.12,0),"root"),neck=((0,1.42,.01),"chest"),head=((0,1.5,0),"neck"),
    leg0u=((-.1,.88,0),"root"),leg0l=((-.11,.48,-.01),"leg0u"),leg1u=((.1,.88,0),"root"),leg1l=((.11,.48,-.01),"leg1u"),
    arm0=((-.178,1.37,0),"chest"),arm0b=((-.212,1.11,.012),"arm0"),arm1=((.178,1.37,0),"chest"),arm1b=((.212,1.11,.012),"arm1"),
    eyes=((0,1.585,-.095),"head"),hand1=((.228,.83,-.02),"arm1b"),
    foot0=((-.112,.095,.012),"leg0l"),foot1=((.112,.095,.012),"leg1l"))   # the ankles: a boot can stand flat and roll over its toes
HC=V(0,1.602,-.004)

def mul(c,k): return np.clip(np.asarray(c)*k,0,1)

def rig():
    s=Sculpt()
    for k,(p,q) in BONES.items(): s.bone(k,V(*p),q)
    return s

def weights(s,pts):
    """the same soft-min skinning bake() uses, for hand-built pieces"""
    names=list(s.bones); D=np.stack([q.d(pts) for q in s.prims],1); W=np.exp(-(D-D.min(1,keepdims=True))/.028); B=np.zeros((len(pts),len(names)))
    for j,q in enumerate(s.prims): B[:,names.index(q.bone)]+=W[:,j]
    return B

def piece(M,s,tris,cell,col):
    """bake a sculpt and colour it: col(v, n, part) -> colours"""
    m=s.bake(tris,cell); c=col(m["v"],m["n"],np.array(m["part"])); M.add(m["v"],m["f"],m["n"],c,(0,0),w=m["w"]); return m

def solid(M,s,tris,cell,color,shade=.0):
    return piece(M,s,tris,cell,lambda v,n,P: np.clip(np.tile(color,(len(v),1))*(1+shade*n[:,1:2]),0,1))

def wrap(M,s,a,b,ts,angles,off,col,skin=None,flare=None,closed=False,reach=.42,thick=.0,edge=None):
    """a sleeve of cloth laid around sculpt s along the axis a->b: vests, belts, cuffs, skirts.
    angles: 0 = front (-Z), pi/2 = +X. off and flare may be functions of (i, angle)."""
    a,b=np.asarray(a,float),np.asarray(b,float); ax=norm(b-a); fw=norm(V(0,0,-1)-ax*np.dot(V(0,0,-1),ax)); sd=V(1,0,0); sd=norm(sd-ax*np.dot(sd,ax)-fw*np.dot(sd,fw))
    P=[];N=[];C=[]; na=len(angles)
    for i,t in enumerate(ts):
        o=a+(b-a)*t
        for g in angles:
            d=fw*np.cos(g)+sd*np.sin(g); p=s.surf(o,d,reach); k=off(i,g) if callable(off) else off; r=np.dot(p-o,d)+k
            if flare: r=flare(i,g,r)
            P.append(o+d*r); N.append(d); C.append(col(i,g) if callable(col) else col)
    P=np.array(P); F=[]
    for i in range(len(ts)-1):
        for k in range(na if closed else na-1):
            q,r=i*na+k,i*na+(k+1)%na; F+=[(q,r,q+na),(r,r+na,q+na)]
    N=np.array(N); F=np.array(F); w=weights(skin or s,P)
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,N[F].mean(1))<0; F[bad]=F[bad][:,::-1]
    M.add(P,F,N,np.array(C),(0,0),w=w)
    if edge is not None:   # piping along the two open ends
        for row in ([P[i*na] for i in range(len(ts))],[P[i*na+na-1] for i in range(len(ts))]):
            tube(M,s,row,[edge[1]]*len(row),edge[0],skin,4)
    return P.reshape(len(ts),na,3)

def tube(M,s,pts,rads,col,skin=None,sides=5,bone=None):
    k=Mesh(["root"]); k.tube(pts,rads,"root",col,col,sides); v,n,c,uv,_,_,f=k.arrays()
    if bone: M.add(v,f,n,c,uv,bone)
    else: M.add(v,f,n,c,uv,w=weights(skin or s,v))

def pad(M,c,half,col,bone,p=4.,seg=12,ring=8,col2=None,yaw=0.,pitch=0.):
    """a rounded box (bags, pouches, buckles)"""
    seg=max(6,int(round(seg*.62))); ring=max(3,int(ring*.62)); c=np.asarray(c,float); h=np.asarray(half,float); P=[];N=[];C=[]
    cy,sy,cx,sx=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch); R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    for i in range(ring+1):
        a=np.pi*i/ring
        for k in range(seg):
            b=2*np.pi*(k+.5)/seg; o=V(np.sin(a)*np.cos(b),np.cos(a),np.sin(a)*np.sin(b)); r=(np.sum(np.abs(o)**p))**(-1/p); q=o*r
            P.append(c+R@(q*h)); N.append(R@norm(np.sign(q)*np.abs(q)**(p-1)/h)); C.append(mix(col,col2 if col2 is not None else col,i/ring))
    F=[]
    for i in range(ring):
        for k in range(seg):
            x,y=i*seg+k,i*seg+(k+1)%seg; F+=[(x,y,x+seg),(y,y+seg,x+seg)]
    P=np.array(P); M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0),bone)

# ------------------------------------------------------------------ head
def head(M,o):
    s=rig(); sk=o["skin"]; w=o.get("face",1.)
    s.ell(HC+V(0,.006,0),V(.101*w,.111,.111),"head","skin",.02); s.ell(V(0,1.562,-.024),V(.074*w,.062,.080),"head","skin",.045)
    s.cone(V(0,1.556,-.05),V(0,1.515,-.074),.032,.0145*w,"head","skin",.035)
    s.cone(V(0,1.585,-.108),V(0,1.562,-.119),.005,.0085,"head","skin",.018)
    for q in(-1,1): s.ell(V(q*.103*w,1.578,.008),V(.016,.031,.022),"head","ear",.012)
    s.cone(V(0,1.40,.012),V(0,1.52,.004),.052,.045,"neck","neck",.022)
    def col(v,n,P):
        c=np.tile(sk,(len(v),1))
        for q in(-1,1):
            d=np.linalg.norm((v-V(q*.064*w,1.552,-.085))*V(1,1.5,.6),axis=1); c=mix(c,X("#f08878"),(smooth(.042,.004,d)*.42)[:,None])
            d=np.linalg.norm(v-V(q*.112*w,1.578,.004),axis=1); c=mix(c,X("#d8836a"),(smooth(.024,.008,d)*.6)[:,None])
        tip=np.linalg.norm(v-V(0,1.563,-.122),axis=1); c=mix(c,X("#f08878"),(smooth(.02,.004,tip)*.3)[:,None])
        return mix(c,mul(sk,.8),(smooth(1.50,1.45,v[:,1])*.6)[:,None])
    m=piece(M,s,900,.0075,col); M.a[-1]=M.a[-1]*(1-.8*smooth(.034,.012,np.linalg.norm(m["v"]-V(0,1.566,-.118),axis=1)))      # no ink round the nose
    skin=faces.Skin(s,m["v"],m["f"]); hair=o["hair"]
    mood="gentle" if o.get("old") or o.get("male",True) else "bright"
    for q in(-1,1):
        d=norm(V(q*.425,-.125,-1)); p=s.surf(HC,d); nn=norm(s.grad(p[None])[0]*.5+V(0,0,-1))
        faces.eye(M,skin,p,nn,.0262 if not o.get("old") else .0205,o["iris"],"eyes",mood,V(0,p[1],0),mul(hair,.45),X("#fbf6f0"),person=True)
        # brows
        by=1.631 if not o.get("old") else 1.618
        pts=[V(q*x,by+y,-.12) for x,y in((.018,-.004),(.036,.004),(.056,.004),(.072,-.006))]
        faces.stroke(M,skin,pts,norm(V(q*.3,0,-1)),.0060 if o.get("male",True) else .0040,"head",mul(hair,.7) if not o.get("old") else mul(hair,.92),.004)
    faces.stroke(M,skin,[V(x,1.532+abs(x)*.14,-.115) for x in np.linspace(-.022,.022,6)],V(0,0,-1),.0028,"head",mix(X("#8a3a34"),sk,.15),.003)
    if not o.get("male",True): faces.stroke(M,skin,[V(x,1.526,-.11) for x in np.linspace(-.012,.012,4)],V(0,0,-1),.0036,"head",X("#d8706c"),.003)
    return s

# ------------------------------------------------------------------ hair
def sph(d): return norm(np.asarray(d,float))

def lockon(M,s,root,end,width,cols,lift=.028,flick=.02,end_pos=None,bend=0.,bone="head",off=.012):
    """a lock lying over the skull from direction root to direction end"""
    a,b=sph(root),sph(end); side=norm(np.cross(a,b)) if np.linalg.norm(np.cross(a,b))>.05 else V(1,0,0)
    def at(t,o):
        d=sph(a*(1-t)+b*t+side*bend*np.sin(np.pi*t)); p=s.surf(HC,d,.4); return p+d*o
    p0=at(0,off*.6); p1=at(.36,off+lift); p2=at(.72,off+lift*.8); p3=at(1.,off+flick)
    if end_pos is not None: e=np.asarray(end_pos,float); p2=mix(p2,e,.5)+sph(p2-HC)*.02; p3=e
    lock(M,(p0,p1,p2,p3),width*1.08,sph(a+b),bone,cols,0,0,"flame",rings=5,th=.36,line=(0.,.4))

def hairdo(M,s,o):
    h=o["hair"]; style=o["style"]; rng=np.random.default_rng(o.get("seed",5))
    def cols(k=1.):
        if style=="tousled": k*=rng.uniform(.96,1.04); return (mul(h,.80*k),mul(h,.98*k),mul(h,1.22*k))
        k*=rng.uniform(.9,1.1); return (mul(h,.74*k),mul(h,1.0*k),mul(h,1.34*k))
    # the close cap under the locks
    U=12; W=22; P=[];N=[];C=[];keep=[]
    for i in range(U+1):
        a=np.pi*i/U
        for j in range(W):
            b=2*np.pi*j/W; d=V(np.sin(a)*np.sin(b),np.cos(a),-np.sin(a)*np.cos(b))
            front=smooth(-.2,-.75,d[2]); line=mix(-.56,.56,front)+(.16 if abs(d[0])>.86 and d[2]<.2 else 0)
            if style=="bald": line=max(line,.74)
            if style=="crop": line+=.22
            if style=="tousled": line=mix(-.52,.56,front)+(.14 if abs(d[0])>.80 and d[2]<.28 else 0)
            keep.append(d[1]>line and (style!="tonsure" or d[1]<.66)); p=s.surf(HC,d,.4); P.append(p+d*.009); N.append(d); C.append(mul(h,.82+.22*max(0,d[1])))
    F=[]
    for i in range(U):
        for j in range(W):
            x,y=i*W+j,i*W+(j+1)%W
            for t in((x,y,x+W),(y,y+W,x+W)):
                if all(keep[q] for q in t): F.append(t)
    P=np.array(P);N=np.array(N);F=np.array(F); used=np.unique(F); idx=-np.ones(len(P),int); idx[used]=np.arange(len(used)); P,N,C,F=P[used],N[used],np.array(C)[used],idx[F]
    M.add(P,M._orient(P,F,N),N,C,(0,0),"head")
    if style in("bald","crop"): return
    if style=="tonsure":   # a ring of soft hair round a bare crown
        for k in range(14):
            a=-2.45+4.9*k/13 ; end=(np.sin(a)*.93,-.05 if abs(a)<1.2 else -.42,-np.cos(a)*.9)
            if abs(a)<.7: a_=np.pi+a*2.6; end=(np.sin(a_)*.85,-.45,-np.cos(a_)*.8); lockon(M,s,(np.sin(a_)*.7,.55,-np.cos(a_)*.6),end,.03,cols(),lift=.016,flick=.014)
            else: a_=np.pi+(a-.2*np.sign(a))*.9; lockon(M,s,(np.sin(a_)*.7,.55,-np.cos(a_)*.6),(np.sin(a_)*.9,-.35,-np.cos(a_)*.85),.03,cols(),lift=.016,flick=.014)
        return
    if style=="tousled": return tousled(M,s,o,cols,rng)
    whorl=(0,.93,.36)
    # back and sides, two layers of thick locks
    long=style=="long"
    for k,x in enumerate(np.linspace(-1,1,9)):
        a=x*2.45; end=(np.sin(a)*.9,-.02 if abs(x)>.6 else -.12,-np.cos(a)*.9)
        lockon(M,s,(np.sin(a)*.18,.95,.2-np.cos(a)*.1),end,.036,cols(),lift=.02,flick=.022,bend=.05)
    for k,x in enumerate(np.linspace(-1,1,8)):
        a=np.pi+x*1.55
        end=(np.sin(a)*.8,-.62,-np.cos(a)*.75)
        ep=V(np.sin(a)*.125,1.29+.04*abs(x),.055-np.cos(a)*.075) if long else None
        lockon(M,s,(np.sin(a)*.6,.55,-np.cos(a)*.6),end,.037,cols(.92),lift=.02,flick=.026,end_pos=ep,bend=.05)
    if long:
        for x in(-1,-.5,0,.5,1):
            lockon(M,s,(x*.5,.3,.9),(x*.6,-.7,.7),.042,cols(.86),lift=.02,end_pos=V(x*.11,1.215+.03*abs(x),.115-.02*abs(x)))
    # fringe swept across the brow
    sweep=o.get("sweep",.22)
    for x,y,wd in((-.78,.20,.026),(-.52,.38,.030),(-.24,.47,.032),(.06,.44,.033),(.36,.50,.030),(.64,.36,.029),(.85,.16,.025)):
        if o.get("old"): y+=.34
        lockon(M,s,(x*.35-sweep*.5,.93,-.22),(x+sweep*.35,y,-.82),wd,cols(1.06),lift=.026,flick=.016,bend=-.08,off=.012)
    for q in(-1,1):   # locks in front of the ears
        lockon(M,s,(q*.62,.68,-.3),(q*.93,-.30,-.34),.021,cols(),lift=.016,flick=.01,end_pos=V(q*.108,1.45 if long else 1.53,-.058) if long else None)
    # crown, a little unruly
    for k,a in enumerate((-2.6,-1.6,-.5,.7,1.8,2.9)):
        lockon(M,s,whorl,(np.sin(a)*.8,.62,-np.cos(a)*.8),.038,cols(1.04),lift=.024,flick=.018 if k%2 else .026,bend=.12)
    if style=="tail":
        base=V(0,1.63,.115); pad(M,base,V(.028,.028,.024),o.get("trim",mul(h,.5)),"head",2.4,8,6)
        for x in(-1,0,1): lock(M,(base,base+V(x*.03,.02,.085),base+V(x*.07,-.11,.13),base+V(x*.075,-.27,.09)),.042,V(x*.3,.3,1),"head",cols(),0,0,"flame",rings=7,th=.55)
    if style=="bun":
        pad(M,V(0,1.655,.108),V(.055,.05,.048),mul(h,1.05),"head",2.3,10,8,mul(h,.82))
        for a in(-1.2,0,1.2): lockon(M,s,(np.sin(a)*.6,.5,.7),(np.sin(a)*.1,.55,1),.03,cols(),lift=.03)

def tousled(M,s,o,cols,rng):
    """short wind-blown hair: thick tufts that lift off the head and end in points, ears and nape free"""
    def tuft(a,e0,e1,w,flick,k=1.,lift=.03,bend=0.):
        """from elevation e0 to e1 (sine) at the angle a (0 = front, pi = back)"""
        c0,c1=np.sqrt(max(0,1-e0*e0)),np.sqrt(max(0,1-e1*e1)); lockon(M,s,(np.sin(a)*c0,e0,-np.cos(a)*c0),(np.sin(a+bend*.6)*c1,e1,-np.cos(a+bend*.6)*c1),w,cols(k),lift=lift,flick=flick,bend=bend)
    def fall(a,e0,y,rad,w,k=1.,lift=.02,bend=0.):
        """a tuft that leaves the skull and hangs down to the height y"""
        c0=np.sqrt(max(0,1-e0*e0)); lockon(M,s,(np.sin(a)*c0,e0,-np.cos(a)*c0),(np.sin(a),-.3,-np.cos(a)),w,cols(k),lift=lift,flick=.0,bend=bend,end_pos=V(np.sin(a)*rad,y,.006-np.cos(a)*rad))
    for k,x in enumerate(np.linspace(-1,1,7)):            # broad points that fall over the nape down to the collar
        fall(np.pi+x*1.05,.12,1.418-.020*(k%2)+.030*abs(x),.104,.060,.82,.020,.08*(-1)**k)
    for k,x in enumerate(np.linspace(-1,1,8)):            # choppy layer over it, long and short in turn
        fall(np.pi+x*1.75+.08*(-1)**k,.55,1.488-.034*(k%2)+.030*abs(x),.128+.010*(k%2),.056,.92,.026,.12*(-1)**k)
    for k,x in enumerate(np.linspace(-1,1,7)):            # upper layer, its points between the lower ones
        a=np.pi+x*2.1+.2; tuft(a,.93,.04+.20*(k%2),.050,.020+.018*((k+1)%2),1.0,.032,.22*(-1)**(k+1))
    for k,a in enumerate((-2.7,-1.4,-.2,1.2,2.4)):        # crown
        tuft(a+.2,.985,.52,.050,.026,1.08,.034,.26)
    for x,y,z in((.030,1.772,.030),(-.045,1.758,.052)): lockon(M,s,(x*2,.98,.10),(x*5,.90,.30),.024,cols(1.12),lift=.030,flick=.02,end_pos=V(x*1.8,y,z))      # two tufts that never lie down
    sweep=o.get("sweep",.22)
    for x,y,wd in((-.78,.20,.026),(-.52,.38,.030),(-.24,.47,.032),(.06,.44,.033),(.36,.50,.030),(.64,.36,.029),(.85,.16,.025)):
        if o.get("old"): y+=.34
        lockon(M,s,(x*.35-sweep*.5,.93,-.22),(x+sweep*.35,y,-.82),wd,cols(1.06),lift=.026,flick=.016,bend=-.08,off=.012)
    for q in(-1,1):   # locks in front of the ears
        lockon(M,s,(q*.62,.68,-.3),(q*.93,-.30,-.34),.021,cols(),lift=.016,flick=.01,end_pos=V(q*.108,1.45 if long else 1.53,-.058) if long else None)
    # crown, a little unruly
    for k,a in enumerate((-2.6,-1.6,-.5,.7,1.8,2.9)):
        lockon(M,s,whorl,(np.sin(a)*.8,.62,-np.cos(a)*.8),.038,cols(1.04),lift=.024,flick=.018 if k%2 else .026,bend=.12)
    if style=="tail":
        base=V(0,1.63,.115); pad(M,base,V(.028,.028,.024),o.get("trim",mul(h,.5)),"head",2.4,8,6)
        for x in(-1,0,1): lock(M,(base,base+V(x*.03,.02,.085),base+V(x*.07,-.11,.13),base+V(x*.075,-.27,.09)),.042,V(x*.3,.3,1),"head",cols(),0,0,"flame",rings=7,th=.55)
    if style=="bun":
        pad(M,V(0,1.655,.108),V(.055,.05,.048),mul(h,1.05),"head",2.3,10,8,mul(h,.82))
        for a in(-1.2,0,1.2): lockon(M,s,(np.sin(a)*.6,.5,.7),(np.sin(a)*.1,.55,1),.03,cols(),lift=.03)

def tousled(M,s,o,cols,rng):
    """short wind-blown hair: thick tufts that lift off the head and end in points, ears and nape free"""
    def tuft(a,e0,e1,w,flick,k=1.,lift=.03,bend=0.):
        """from elevation e0 to e1 (sine) at the angle a (0 = front, pi = back)"""
        c0,c1=np.sqrt(max(0,1-e0*e0)),np.sqrt(max(0,1-e1*e1)); lockon(M,s,(np.sin(a)*c0,e0,-np.cos(a)*c0),(np.sin(a+bend*.6)*c1,e1,-np.cos(a+bend*.6)*c1),w,cols(k),lift=lift,flick=flick,bend=bend)
    for k,x in enumerate(np.linspace(-1,1,5)):            # nape: close to the skull, three soft points
        tuft(np.pi+x*1.15,.05,-.62+.16*abs(x)+.05*(k%2),.050,.004,.78,.010,.10*(-1)**k)
    for k,x in enumerate(np.linspace(-1,1,6)):            # broad masses round the back of the head, ends kicked outwards
        a=np.pi+x*1.85; tuft(a,.62,-.26+.14*(k%2)+.12*abs(x),.064,.034+.020*(k%2),.90,.024,.20*(-1)**k)
    for k,x in enumerate(np.linspace(-1,1,6)):            # upper masses, between the lower ones
        a=np.pi+x*2.1+.25; tuft(a,.93,.08+.16*(k%2),.068,.044+.022*((k+1)%2),1.0,.034,.24*(-1)**(k+1))
    for k,a in enumerate((-2.7,-1.4,-.2,1.2,2.4)):        # crown, two cowlicks
        tuft(a+.2,.985,.56,.062,.036+.030*(k in(1,4)),1.08,.036,.26)
    sweep=o.get("sweep",.22)
    for x,y,wd in((-.80,.22,.028),(-.54,.34,.032),(-.26,.42,.034),(.04,.40,.034),(.34,.48,.032),(.62,.36,.030),(.86,.20,.026)):   # fringe
        lockon(M,s,(x*.35-sweep*.5,.93,-.22),(x+sweep*.35,y,-.82),wd,cols(1.06),lift=.034,flick=.022,bend=-.10,off=.012)
    for q in(-1,1): lockon(M,s,(q*.66,.62,-.36),(q*.95,-.06,-.36),.021,cols(.95),lift=.016,flick=.014)

def beard(M,s,o):
    h=o["hair"]; big=o["beard"]
    for x,y,L in((-.072,1.545,.7),(-.048,1.522,1.0),(-.018,1.512,1.15),(.018,1.512,1.15),(.048,1.522,1.0),(.072,1.545,.7)):
        d=sph(V(x,y-o.get("bdrop",0),-.13)-HC); p=s.surf(HC,d,.4)
        lock(M,(p-d*.006,p+V(x*.1,-.025,-.018),p+V(x*.05,-.075*L*big,-.012),p+V(-x*.15,-.125*L*big,.004)),.026,sph((x*5,0,-1)),"head",(mul(h,.88),h,mul(h,1.14)),0,0,"flame",rings=5,th=.5)
    for q in(-1,1):
        p=s.surf(HC,sph((q*.12,-.40,-1)),.4)
        lock(M,(p+V(-q*.012,.004,-.004),p+V(q*.016,.008,-.012),p+V(q*.036,-.006,-.006),p+V(q*.052,-.028,.004)),.011,V(0,0,-1),"head",(h,h,mul(h,1.1)),0,0,"flame",rings=5,th=.5)

# ------------------------------------------------------------------ body
def hand(M,q,i,skin,glove,size=1.):
    k0=len(M.v); s=rig(); b=f"arm{i}b"; w=V(q*.224,.862,-.008)
    s.ell(w+V(0,-.026,-.004),V(.021,.040,.033),b,"glove",.014)
    for k,z in enumerate((-.027,-.009,.009,.025)):
        a=w+V(0,-.052,z); m=a+V(-q*.004,-.030+.004*abs(k-1),-.001); e=m+V(-q*.016,-.018,0)
        s.cone(a,m,.0105,.0095,b,"glove" if glove is not None else "skin",.006); s.cone(m,e,.0095,.0082,b,"skin",.004)
    t=w+V(-q*.006,-.014,-.030); s.cone(t,t+V(-q*.010,-.030,-.014),.0135,.011,b,"glove",.01); s.cone(t+V(-q*.010,-.030,-.014),t+V(-q*.016,-.052,-.012),.0105,.0088,b,"skin",.004)
    piece(M,s,170,.0048,lambda v,n,P: np.where((P=="glove")[:,None],glove if glove is not None else skin,skin))
    for j in range(k0,len(M.v)): M.v[j]=w+(M.v[j]-w)*size

def arms(M,o):
    sk=o["skin"]; sh=o["shirt"]; under=o.get("under"); w=o.get("bulk",1.); glove=o.get("glove")
    for i,q in enumerate((-1,1)):
        sho,elb,wri=V(q*.178,1.365,0),V(q*.212,1.11,.012),V(q*.224,.868,-.006)
        short=o.get("short"); s=rig(); s.ell(sho+V(q*.004,-.014,0),V((.052 if short else .058)*w,.064,.058*w),f"arm{i}","sleeve",.03)
        if short: s.cone(sho+V(0,-.02,0),mix(sho,elb,.42),.049*w,.047*w,f"arm{i}","sleeve",.03)
        else: s.cone(sho+V(0,-.02,0),elb+V(0,.02,0),.052*w,.043*w,f"arm{i}","sleeve",.03)
        s.ell(sho+V(-q*.032,-.004,0),V(.042,.04,.044),"chest","sleeve",.04)
        solid(M,s,180,.011,sh)
        f=rig(); f.cone(elb,mix(elb,wri,.4),.0345*w,.040*w,f"arm{i}b","a",.02); f.cone(mix(elb,wri,.4),wri,.040*w,.024*w,f"arm{i}b","b",.02); f.cone(elb+V(0,.05,0),elb,.040*w,.036*w,f"arm{i}","c",.015)
        if short:
            u=rig(); u.cone(sho,elb,.041*w,.036*w,f"arm{i}","u",.02); u.cone(elb,wri,.036*w,.03*w,f"arm{i}b","u",.02)
            tube(M,u,[mix(sho,elb,t) for t in(.30,.50,.62,.76,.90,1.02,1.10)],np.array([.034,.040,.0375,.041,.0365,.038,.036])*w,mul(under,.96),sides=9)
        tube(M,f,[mix(elb,wri,t)+(V(0,.035,0) if t<0 else 0) for t in(-.02,.0,.2,.42,.68,.88,1.04)],np.array([.026,.036,.040,.039,.031,.024,.022])*w,under if under is not None else sk,sides=8)
        g=[2*np.pi*k/10 for k in range(10)]
        # rolled cuff above the elbow
        if short:   # the sleeve opens wide and ends in a leather hem
            wrap(M,s,sho,elb,[.16,.34,.50,.64],g,lambda k,a:(.004,.011,.020,.031)[k]+.004*np.cos(3*a+k),lambda k,a:mul(sh,(1.0,1.03,.98,.9)[k]),s,closed=True)
            wrap(M,s,sho,elb,[.605,.63,.695,.705],g,lambda k,a:(.026,.037,.039,.010)[k]+.004*np.cos(3*a+3),lambda k,a:mul(o.get("vtrim",mul(sh,.7)),(.9,1.1,1.0,.5)[k]),s,closed=True)
        else: wrap(M,s,sho,elb,[.70,.76,.84,.90],g,lambda k,a:(.008,.022,.021,.007)[k],lambda k,a:mul(sh,(.86,1.06,1.0,.8)[k]),f,closed=True)
        if o.get("bracer") is not None:
            br=o["bracer"]
            wrap(M,f,elb,wri,[.24,.28,.58,.90,.95],g,lambda k,a:((.004,.021,.015,.012,.002) if short else (.001,.008,.008,.007,.001))[k],lambda k,a:mul(br,(.8,1.05,1.0,.95,.75)[k]),f,closed=True)
            for t in(.42,.76): wrap(M,f,elb,wri,[t-.03,t+.03],g,.0215 if short else .0115,mul(br,.6),f,closed=True)
            pad(M,f.surf(mix(elb,wri,t),V(q,0,-.25))+V(q*(.02 if short else .01),0,-.002),V(.006,.012,.009),X("#c8a050"),f"arm{i}b",3,8,4)
        hand(M,q,i,sk,glove,1.24 if short else 1.)

def legs(M,o):
    pc=o["pants"]; w=o.get("bulk",1.)**.6*(.8 if o.get("robe") is not None else 1); boot=o["boot"]
    s=rig()
    s.ell(V(0,.935,.004),V(.132*w,.105,.098*w),"root","p",.04); s.cone(V(0,.95,0),V(0,.99,0),.112*w,.106*w,"root","p",.04)
    for i,q in enumerate((-1,1)):
        hip,knee,low=V(q*.082*w,.89,.004),V(q*.107,.49,-.012),V(q*.112,.315,.002)
        s.cone(hip,knee,.084*w,.054*w,f"leg{i}u","p",.035); s.cone(knee,low,.055*w,.066*w,f"leg{i}l","p",.03); s.ell(low+V(0,.02,0),V(.07*w,.042,.07*w),f"leg{i}l","p",.02)
        if o.get("adventurer"):
            s.ell(mix(hip,knee,.34)+V(q*.012,0,-.004),V(.083*w,.15,.088*w),f"leg{i}u","p",.04); s.ell(knee+V(0,.012,-.018),V(.054*w,.05,.050*w),f"leg{i}l","p",.03)
            s.ell(low+V(0,.058,.004),V(.081*w,.030,.083*w),f"leg{i}l","p",.012); s.ell(low+V(0,.102,.006),V(.074*w,.026,.076*w),f"leg{i}l","p",.016)
        s.ell(V(q*.07,.915,.05),V(.066*w,.072,.058*w),"root","p",.04)
    def cloth(v,n,P):
        k=1-.14*smooth(.02,.0,np.abs(v[:,0])-.006)*(v[:,1]<.86)
        if o.get("adventurer"):   # painted folds: behind the knee, under the seat, where the cloth bunches
            y,z=v[:,1],v[:,2]; back=smooth(-.02,.05,z)
            k=k*(1-.30*back*np.maximum(0,np.sin(y*120+np.abs(v[:,0])*22))*smooth(.075,.0,np.abs(y-.50)))*(1-.26*back*smooth(.022,.0,np.abs(y-.845+np.abs(v[:,0])*.30)))*(1-.34*smooth(.010,.0,np.abs(y-.392))-.30*smooth(.009,.0,np.abs(y-.436)))*(1+.10*smooth(.0,.05,np.abs(v[:,0])-.10))
        return np.tile(pc,(len(v),1))*k[:,None]
    piece(M,s,620 if o.get("adventurer") else 420,.0115,cloth)
    for i,q in enumerate((-1,1)):
        if o.get("adventurer") and q>0:   # a pouch strapped to the thigh
            t0,t1=V(q*.088,.79,.004),V(q*.094,.66,-.002); lt=o["belt"]; g=[2*np.pi*k/12 for k in range(12)]
            for y in(.745,.665): wrap(M,s,V(q*.093,y+.013,.002),V(q*.094,y-.013,.0),[0,.2,.8,1],g,lambda k,a:(.002,.009,.009,.002)[k],lambda k,a:mul(lt,(.7,1.0,.95,.7)[k]),s,closed=True,reach=.3)
            pad(M,V(q*.196*w,.70,.022),V(.026,.062,.044),mul(lt,1.16),f"leg{i}u",4,12,8,mul(lt,.86)); pad(M,V(q*.203*w,.742,.022),V(.028,.026,.049),mul(lt,1.36),f"leg{i}u",4,12,6); pad(M,V(q*.231*w,.722,.022),V(.006,.012,.009),X("#d8b058"),f"leg{i}u",3,8,4)
        elif o.get("cargo",True) and not o.get("adventurer"):
            y=.66; x=q*.172*w; pad(M,V(x,y,-.004),V(.019,.066,.048),mul(pc,1.12),f"leg{i}u",4,12,6); pad(M,V(x+q*.008,y+.055,-.004),V(.02,.019,.054),mul(pc,1.3),f"leg{i}u",4,12,4); pad(M,V(x+q*.028,y+.048,-.004),V(.005,.008,.008),X("#c8a050"),f"leg{i}u",3,8,4)
        b=rig(); ankle=V(q*.112,.095,.012)
        slim=1.02 if o.get("adventurer") else 1.; toe=-.022 if o.get("adventurer") else 0.
        b.cone(V(q*.112,.34,.002),V(q*.112,.22,.006),.064*w*slim,.052*w*slim,f"leg{i}l","shaft",.02); b.cone(V(q*.112,.22,.006),ankle,.052*w*slim,.046*w*slim,f"leg{i}l","shaft",.02)
        b.ell(V(q*.113,.064,-.006),V(.056*slim,.052,.072),f"foot{i}","foot",.03); b.cone(V(q*.113,.06,-.03),V(q*.120,.048,-.11+toe),.055*slim,.045*slim,f"foot{i}","foot",.035); b.ell(V(q*.115,.026,-.04+toe*.5),V(.064*slim,.026,.122-toe*.6),f"foot{i}","sole",.012)
        piece(M,b,220,.0095,lambda v,n,P: np.where((v[:,1]<.032)[:,None],mul(boot,.45),np.where((P=="foot")[:,None]&(v[:,2:3]<-.085),mul(boot,.82),boot))*(1+.1*n[:,1:2]))
        g=[2*np.pi*k/11 for k in range(11)]
        if o.get("adventurer"):   # a deep folded top, a little lower in front
            wrap(M,b,V(q*.112,.375,.002),V(q*.112,.215,.004),[0,.06,.45,.80,.84],g,lambda k,a:(.012,.028,.031,.033,.006)[k]+.004*np.cos(2*a),lambda k,a:mul(boot,(1.1,1.62,1.45,1.30,.6)[k]),closed=True)
        else: wrap(M,b,V(q*.112,.36,.002),V(q*.112,.26,.004),[0,.12,.55,.62],g,lambda k,a:(.006,.017,.013,.002)[k],lambda k,a:mul(boot,(1.45,1.3,1.18,.8)[k]),closed=True)
        for y in((.165,.115) if o.get("adventurer") else (.215,.125)):
            wrap(M,b,V(q*.112,y+.015,.006),V(q*.112,y-.015,.008),[0,1],g,.006,mul(boot,.6),closed=True)
            pad(M,b.surf(V(q*.112,y,.007),V(q,0,-.45))+V(q*.007,0,-.003),V(.007,.015,.012),X("#c8a050"),f"leg{i}l",3,8,4)

def torso(M,o):
    sh=o["shirt"]; w=o.get("bulk",1.); male=o.get("male",True)
    s=rig()
    s.ell(V(0,1.28,.002),V(.148*w,.135,.096*w**.6),"chest","s",.055); s.ell(V(0,1.11,.004),V((.105 if not male else .112)*w,.12,.078*w),"chest","s",.06)
    s.cone(V(0,1.0,.004),V(0,1.1,.004),.108*w,.094*w,"root","s",.05); s.cone(V(-.135,1.352,.006),V(.135,1.352,.006),.056,.056,"chest","s",.05)
    s.cone(V(0,1.37,.012),V(0,1.43,.012),.07,.053,"chest","s",.045)
    if not male:
        for q in(-1,1): s.ell(V(q*.05,1.25,-.052),V(.052,.05,.05),"chest","s",.045)
    solid(M,s,480,.011,sh,.06)
    return s

def collar(M,s,o,col):
    """a soft folded collar or scarf"""
    def ring(y,rx,rz,dip,n=13): return [V(np.sin(a)*rx,y-dip*max(0,np.cos(a))**3,.012-np.cos(a)*rz) for a in np.linspace(-np.pi-.22,np.pi+.22,n)]      # the ends overlap at the nape, so no seam shows
    if o.get("scarf"): tube(M,s,ring(1.447,.058,.064,.028),[.023]*13,col,bone="chest",sides=5)
    else:      # a tall collar, folded over: high at the nape, open at the throat
        tube(M,s,ring(1.474,.062,.066,.052),[.022]*13,mul(col,.94),bone="chest",sides=6); tube(M,s,ring(1.446,.082,.086,.052),[.026]*13,col,bone="chest",sides=6)
    if o.get("scarf"):
        tube(M,s,ring(1.425,.078,.082,.045),[.027]*13,mul(col,.88),bone="chest",sides=5)
        for dx,L in((-.02,.2),(.035,.15)): lock(M,(V(dx,1.385,-.082),V(dx*1.3,1.33,-.125),V(dx*1.8,1.33-L*.6,-.12),V(dx*2.6,1.33-L,-.118)),.032,V(0,0,-1),"chest",(mul(col,.82),col,mul(col,1.08)),0,.12,"fur",rings=6,th=.22)
    else:
        for q in(-1,1): lock(M,(V(q*.035,1.437,-.052),V(q*.07,1.43,-.092),V(q*.082,1.395,-.11),V(q*.072,1.36,-.112)),.034,V(q*.2,.3,-1),"chest",(col,mul(col,1.03),mul(col,1.07)),0,0,"leaf",rings=6,th=.16)

def vest(M,s,o):
    ve=o["vest"]; trim=o.get("vtrim",mul(ve,.6))
    open_=[.58,.56,.52,.44,.36,.34,.5,.75]; ys=[.99,1.05,1.12,1.19,1.26,1.33,1.385,1.42]
    pts=[]; na=15
    for i,(y,op) in enumerate(zip(ys,open_)):
        pass
    a=V(0,.99,.006); b=V(0,1.42,.01); ts=[(y-.99)/.43 for y in ys]
    P=[];N=[];C=[]; 
    for i,y in enumerate(ys):
        for g in np.linspace(open_[i],2*np.pi-open_[i],na):
            d=V(np.sin(g),0,-np.cos(g)); o_=V(0,y,.008)
            p=s.surf(o_,d,.45); r=np.dot(p-o_,d)
            if i>=6: r=min(r,(.17 if i==6 else .085)/max(.55,abs(d[0])+.55*abs(d[2])))
            P.append(o_+d*(r+(.020 if i<6 else .019))); N.append(d); C.append(mul(ve,(.74,.92,1.0,1.02,1.05,1.08,1.1,1.02)[i]))
    P=np.array(P);F=[]
    for i in range(len(ys)-1):
        for k in range(na-1): q=i*na+k; F+=[(q,q+1,q+na),(q+1,q+na+1,q+na)]
    M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0),w=weights(s,P))
    for k in(0,na-1): tube(M,s,[P[i*na+k] for i in range(len(ys))],[.009]*len(ys),trim,sides=3)
    tube(M,s,[P[k] for k in range(na)],[.008]*na,trim,sides=3)
    for y in(1.07,1.15,1.23): p=s.surf(V(0,y,.008),V(np.sin(-.5),0,-np.cos(-.5))); pad(M,p+V(-.004,0,-.02),V(.009,.009,.006),X("#c8a050"),"chest",2.4,8,4)

def belt(M,s,o,legs_s):
    lt=o["belt"]; g=[2*np.pi*k/13 for k in range(13)]; w=o.get("bulk",1.)
    core=rig(); rb=o.get("robe") is not None; core.ell(V(0,.975,.004),V((.158 if rb else .116)*w,.1,(.118 if rb else .09)*w),"root","p",.04); rb or core.cone(V(0,.95,.004),V(0,1.04,.004),.115*w,.108*w,"root","p",.04)
    wrap(M,core,V(0,.955,.006),V(0,1.02,.006),[0,.1,.9,1],g,lambda k,a:(.006,.019,.019,.006)[k],lambda k,a:mul(lt,(.7,1.0,1.06,.75)[k]),closed=True)
    pad(M,V(0,.988,-.116*w),V(.030,.028,.01),X("#e0b858"),"root",4,12,6); pad(M,V(0,.988,-.124*w),V(.016,.014,.006),mul(lt,.55),"root",4,8,4)
    if o.get("adventurer"):
        sl=lambda i,a:(.006,.020,.020,.006)[i]; tilt=[V(0,.90,.006),V(0,.945,.006)]
        P=[]; core2=core
        for g_ in np.linspace(0,2*np.pi,15): d=V(np.sin(g_),0,-np.cos(g_)); y=.945-.035*np.sin(g_); P.append(core.surf(V(0,y,.006),d)+d*.020)
        tube(M,s,P,[.014]*len(P),mul(lt,.72),bone="root",sides=4)
    for ang,sc in(((1.0,1.18),(-1.0,1.0),(-2.35,1.10),(2.05,1.22),(2.95,.92)) if o.get("adventurer") else ((.95,1.0),(-1.0,.85),(-2.05,.95),(2.2,.8))):
        d=V(np.sin(ang),0,-np.cos(ang)); p=core.surf(V(0,.935,.006),d)+d*.042
        pad(M,p,V(.036,.047,.024)*sc,mul(lt,1.14),"root",4,12,6,mul(lt,.82),yaw=-ang+np.pi)
        pad(M,p+d*.006+V(0,.030*sc,0),V(.04,.022,.027)*sc,mul(lt,1.32),"root",4,12,4,yaw=-ang+np.pi)
        pad(M,p+d*.033*sc+V(0,.018*sc,0),V(.008,.009,.006),X("#c8a050"),"root",2.5,8,4,yaw=-ang+np.pi)

def backpack(M,s,o):
    k0=len(M.v)
    lt=o["pack"]; dk=mul(lt,.56); hi=mul(lt,1.24); brass=X("#e0b858")
    pad(M,V(0,1.165,.185),V(.128,.180,.084),lt,"chest",3.4,20,12,mul(lt,.76))
    pad(M,V(0,1.300,.190),V(.138,.060,.094),hi,"chest",3.4,18,8,mul(lt,1.04))                 # top flap
    pad(M,V(0,1.235,.272),V(.118,.046,.014),mul(lt,1.10),"chest",4,14,6,mul(lt,.98)); tube(M,s,[V(x,1.192+.004*abs(x)/.1,.283) for x in(-.112,-.05,0,.05,.112)],[.0065]*5,dk,bone="chest",sides=4)
    pad(M,V(0,1.075,.272),V(.088,.076,.030),mul(lt,.98),"chest",3.6,14,8,mul(lt,.74))         # front pocket
    pad(M,V(0,1.130,.286),V(.094,.034,.026),hi,"chest",3.6,14,6,mul(lt,1.08)); pad(M,V(0,1.112,.314),V(.012,.018,.006),brass,"chest",3,8,4)
    for q in(-1,1):
        tube(M,s,[V(q*.060,1.352,.215),V(q*.062,1.330,.278),V(q*.062,1.25,.292),V(q*.062,1.165,.290)],[.012]*4,dk,bone="chest",sides=4); pad(M,V(q*.062,1.205,.301),V(.017,.019,.006),brass,"chest",4,8,4); pad(M,V(q*.062,1.205,.305),V(.008,.010,.005),dk,"chest",4,8,4)
        pad(M,V(q*.140,1.095,.185),V(.034,.082,.058),mul(lt,.92),"chest",3.4,12,8,mul(lt,.70)); pad(M,V(q*.146,1.162,.185),V(.039,.028,.063),mul(lt,1.12),"chest",3.4,12,5,mul(lt,.98)); pad(M,V(q*.180,1.140,.185),V(.006,.014,.010),brass,"chest",3,8,4)
        # shoulder straps over to the chest
        path=[V(q*.10,1.33,.125),V(q*.112,1.425,.07),V(q*.115,1.445,.0),V(q*.118,1.40,-.082),V(q*.122,1.30,-.118),V(q*.128,1.19,-.105),V(q*.15,1.09,-.04),V(q*.13,1.05,.10)]
        tube(M,s,path,[.019]*len(path),dk,bone="chest",sides=4); pad(M,V(q*.123,1.29,-.137),V(.022,.018,.007),brass,"chest",4,8,4)
    if o.get("roll",True):
        rc=o.get("bedroll",X("#c4a672")); xs=(-.176,-.164,-.095,0,.095,.164,.176); rr=(.046,.072,.075,.073,.075,.072,.046)
        tube(M,s,[V(x,1.348,.19) for x in xs],rr,rc,bone="chest",sides=12)
        for q in(-1,1):
            tube(M,s,[V(q*.179,1.348+np.cos(a)*.058*(1-a/19),.19+np.sin(a)*.058*(1-a/19)) for a in np.linspace(0,14,22)],[.0055]*22,mul(rc,.66),bone="chest",sides=3)
            tube(M,s,[V(q*.09,1.348+np.cos(a)*.080,.19+np.sin(a)*.080) for a in np.linspace(0,6.29,11)],[.012]*11,dk,bone="chest",sides=4)
    for j in range(k0,len(M.v)):   # a full pack: it grows away from the back, the shoulder straps stay where they are
        v=M.v[j]; f=smooth(.09,.17,v[:,2]); M.v[j]=np.stack([v[:,0]*(1+.13*f),v[:,1]+(v[:,1]-1.06)*.09*f,v[:,2]+(v[:,2]-.10)*.12*f],1)

def satchel(M,s,o):
    lt=o["pack"]; path=[V(.14,1.41,.0),V(.085,1.33,-.118),V(-.03,1.18,-.106),V(-.13,1.02,-.108),V(-.18,.94,-.03)]
    fat=V(1,1,o.get("bulk",1.)**1.15); path=[p*fat for p in path]
    tube(M,s,path,[.016]*5,mul(lt,.65),bone="chest"); tube(M,s,[p*fat for p in(V(.14,1.41,.0),V(.08,1.33,.125),V(-.04,1.18,.118),V(-.18,.94,.02))],[.016]*4,mul(lt,.65),bone="chest")
    pad(M,V(-.19,.87,-.005),V(.045,.085,.095),lt,"root",3.6,14,8,mul(lt,.75)); pad(M,V(-.20,.92,-.005),V(.05,.038,.1),mul(lt,1.2),"root",3.6,14,6); pad(M,V(-.248,.895,-.005),V(.006,.013,.013),X("#d8b058"),"root",3,8,4)

def robe(M,legs_s,o):
    col=o["robe"]; trim=o.get("trim",mul(col,.65)); w=o.get("bulk",1.); g=[2*np.pi*k/28 for k in range(28)]
    core=rig(); core.cone(V(0,1.03,0),V(0,.9,0),.11*w,.135*w,"root","r",.05); core.cone(V(0,.9,0),V(0,.3,0),.135*w,.16,"root","r",.05)
    sk=rig(); sk.cone(V(0,1.05,0),V(0,.86,0),.11,.13,"root","r",.05)
    for i,q in enumerate((-1,1)): sk.cone(V(q*.11,.82,0),V(q*.12,.48,0),.09,.09,f"leg{i}u","r",.05); sk.cone(V(q*.12,.48,0),V(q*.13,.2,0),.09,.09,f"leg{i}l","r",.05)
    g=[2*np.pi*k/40 for k in range(40)]; ys=[1.02,.92,.78,.62,.46,.32,.235,.215,.17]
    # eight deep pleats that open towards the hem; the valleys are painted darker, the crests catch light
    pl=lambda i,a: np.cos(a*8+.5*np.sin(a*2))*min(1.,max(0,i-.6)/3.4)
    flare=lambda i,a,r:(.160,.176,.184,.194,.207,.222,.234,.238,.236)[i]*(w**.6)*(1+.095*pl(i,a))*(1-.14*np.sin(a)**2*(i<2))*(1-.24*np.cos(a)**2)
    def paint_(i,a):
        k=(1.05,1.04,1.0,.98,.95,.93,.9,.9,.7)[i]*(1+(.20 if pl(i,a)<0 else .12)*pl(i,a)); return mul(mix(col,trim,.0) if i<6 else trim,k*(1. if i<8 else .8))
    wrap(M,core,V(0,1.02,0),V(0,.17,0),[(1.02-y)/.85 for y in ys],g,0,paint_,sk,flare=flare,closed=True)

def apron(M,s,o):
    ap=o["apron"]; na=9; ys=[1.27,1.16,1.03,.96,.8,.62,.5]; half=[.085,.10,.125,.14,.15,.155,.15]; P=[];N=[];C=[]
    zs=[-.130,-.125,-.135,-.145,-.135,-.125,-.12]
    for i,y in enumerate(ys):
        for k in range(na):
            x=(k/(na-1)-.5)*2; P.append(V(x*half[i],y,zs[i]*o.get("bulk",1.)**.6+.05*x*x)); N.append(norm(V(x*.5,0,-1))); C.append(mul(ap,(1.1,1.02,.96,1.0,.96,.9,.72)[i]))
    P=np.array(P);F=[]
    for i in range(len(ys)-1):
        for k in range(na-1): q=i*na+k; F+=[(q,q+1,q+na),(q+1,q+na+1,q+na)]
    sk=rig(); sk.cone(V(0,1.35,0),V(0,1.1,0),.12,.11,"chest","a",.05); sk.cone(V(0,1.05,0),V(0,.86,0),.11,.13,"root","a",.05)
    for i,q in enumerate((-1,1)): sk.cone(V(q*.1,.82,0),V(q*.11,.48,0),.09,.08,f"leg{i}u","a",.05)
    M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0),w=weights(sk,P))
    for q in(-1,1): tube(M,s,[V(q*.08,1.27,-.128),V(q*.075,1.40,-.09),V(q*.05,1.46,-.01),V(0,1.47,.06)],[.012]*4,mul(ap,.7),bone="chest")
    pad(M,V(0,.88,-.150*o.get("bulk",1.)**.6),V(.078,.052,.014),mul(ap,.82),"root",8,20,8)

def ring(M,c,R,r,col,bone,axis=(0,0,1),seg=12,sides=4,squash=1.):
    axis=norm(np.asarray(axis,float)); a=norm(np.cross(axis,V(.11,.95,.2))); b=np.cross(axis,a)
    M.tube([np.asarray(c)+a*np.cos(q)*R+b*np.sin(q)*R*squash for q in np.linspace(0,2*np.pi,seg+1)],[r]*(seg+1),bone,col,col,sides)

def mantle(M,col,trim,a0,a1,drop,wide,seg=20,fringe=False,back=0.):
    """a cape or shawl lying on the shoulders. a0..a1: angles covered, 0 = front; drop: how far it hangs"""
    rows=((1.466,.07,.074),(1.44,.205,.118),(1.39,wide+.012,.142),(1.385-drop*.55,wide*1.08,.156),(1.385-drop,wide*.98,.158+back))
    P=[];N=[];C=[]; na=seg+1
    for i,(y,rx,rz) in enumerate(rows):
        for k,g in enumerate(np.linspace(a0,a1,na)):
            fold=1+.06*np.cos(g*9)*(i/4)**2; hang=(.035*np.cos(g*4.5) if i==4 else 0)-(.11*max(0,-np.cos(g))**2 if i>2 else 0)
            z=np.cos(g); P.append(V(np.sin(g)*rx*fold,y+hang-(.03 if i<3 else 0)*max(0,z),.012-z*(rz*fold))); N.append(norm(V(np.sin(g),.5 if i<3 else .15,-z))); C.append(mul(col,(1.14,1.1,1.04,.95,.86)[i]))
    P=np.array(P); F=[]
    for i in range(len(rows)-1):
        for k in range(seg): q=i*na+k; F+=[(q,q+1,q+na),(q+1,q+na+1,q+na)]
    N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,C,(0,0),"chest")
    hem=[P[4*na+k]+N[4*na+k]*.006 for k in range(na)]
    M.tube(hem,[.011]*na,"chest",trim,trim,4)
    if a1-a0<6.2:
        for k in(0,seg): M.tube([P[i*na+k]+N[i*na+k]*.005 for i in range(5)],[.009]*5,"chest",trim,trim,4)
    if fringe:
        for k in range(1,na,2): M.tube([hem[k],hem[k]+V(0,-.05,0)],[.008,.003],"chest",trim,mul(trim,1.15),3)

def outfit_elder(M,o):
    wool=X("#8e4a3c"); gold=X("#e4c070"); wood=X("#7a5234"); brass=X("#e0b858")
    mantle(M,wool,gold,-np.pi,np.pi,.27,.255,24,True,.02)
    ring(M,V(0,1.335,-.138),.024,.008,brass,"chest"); M.ball(V(0,1.335,-.138),V(.018,.018,.01),"chest",X("#4fb8b0"),.4,8,5)
    for q in(-1,1):   # round spectacles
        ring(M,V(q*.045,1.588,-.129),.027,.0036,brass,"head",seg=14)
        M.tube([V(q*.072,1.59,-.125),V(q*.107,1.596,-.07),V(q*.112,1.585,.0)],[.0032]*3,"head",brass,brass,4)
        for a in(0,1): faces.stroke(M,o["_skin"],[V(q*(.072+.008*i),1.579-.006*a-i*.004*(1+a*1.5),-.108) for i in range(3)],V(q*.4,0,-1),.0016,"head",mul(o["skin"],.72),.003)
    M.tube([V(-.02,1.70,.17),V(.075,1.625,.085)],[.008,.008],"head",wood,wood,5); M.ball(V(-.028,1.706,.176),.022,"head",X("#4fb8b0"),.3,8,5)
    # a crooked staff across her back, with a little lamp
    M.tube([V(.24,.34,.20),V(.12,.8,.215),V(.02,1.2,.215),V(-.14,1.62,.20),V(-.20,1.80,.19),V(-.29,1.87,.18),V(-.37,1.82,.18),V(-.36,1.73,.18)],[.018,.022,.023,.023,.026,.024,.02,.014],"chest",wood,mul(wood,1.25),7)
    lamp=V(-.36,1.62,.18); M.tube([V(-.36,1.73,.18),lamp+V(0,.055,0)],[.004,.004],"chest",brass,brass,3)
    M.ball(lamp,V(.042,.05,.042),"chest",X("#ffd98a"),.9,10,7)
    for dy in(.052,-.052): ring(M,lamp+V(0,dy,0),.03,.009,brass,"chest",(0,1,0),10,4)

def outfit_smith(M,o):
    lea=X("#6b4028"); iron=X("#59606c"); brass=X("#d8a850"); h=o["hair"]
    for q in(-1,1):   # thick sideburns cover the edge of the cropped hair
        M.tube([V(q*.108,1.66,-.03),V(q*.122,1.60,-.028),V(q*.114,1.54,-.045),V(q*.085,1.50,-.072)],[.012,.019,.021,.012],"head",mul(h,.92),h,7,ridges=.3)
    for q in(-1,1):   # goggles pushed up on the brow
        c=V(q*.042,1.678,-.098); ring(M,c,.026,.008,brass,"head",(q*.25,.55,-1),12,5); M.ball(c+V(0,.002,.002),V(.022,.022,.012),"head",X("#7fc8d8"),.25,8,5)
    M.tube([V(np.sin(a)*.112,1.676-.02*(1-np.cos(a))*.5,.0-np.cos(a)*.112) for a in np.linspace(.6,2*np.pi-.6,15)],[.009]*15,"head",lea,lea,4)
    for q in(-1,1): M.tube([V(q*.03,1.47,-.12),V(q*.045,1.41,-.135),V(q*.038,1.36,-.142),V(q*.045,1.31,-.145)],[.026,.022,.017,.008],"head",h,mul(h,1.15),7,ridges=.45); ring(M,V(q*.04,1.385,-.14),.02,.006,brass,"head",(0,1,0),8,4)
    for k,(dy,r) in enumerate(((0,1.0),(-.04,.93),(-.076,.82))):   # a layered leather pauldron on the hammer shoulder's partner
        pad(M,V(-.232-.014*k,1.402+dy,.0),V(.072*r,.028,.095*r),mul(lea,1.15-.12*k),"arm0",2.6,14,8)
    for x in(-.26,-.205,-.232): pad(M,V(x-.006,1.425,-.052 if x!=-.232 else .06),V(.012,.012,.012),brass,"arm0",2,8,4)
    for q in(-1,1):   # long tongs and a file at the back of the belt
        M.tube([V(q*.09,1.16,.135),V(.0,.93,.15),V(-q*.055,.76,.155),V(-q*.02,.66,.155)],[.011,.014,.012,.008],"root",iron,mul(iron,1.3),6); ring(M,V(q*.09,1.19,.135),.026,.008,iron,"root",(0,0,1),10,4)
    M.ball(V(0,.93,.158),.017,"root",brass,0,8,5)

def outfit_scout(M,o):
    cloak=X("#2f6650"); trim=X("#e0b354"); wood=X("#8a5a34"); red=X("#d8583a")
    mantle(M,cloak,trim,.55,5.0,.52,.262,18,False,.05)          # thrown back off her drawing arm
    pad(M,V(0,1.39,.135),V(.085,.07,.045),mul(cloak,.85),"chest",2.3,12,8)   # the hood lying down
    ring(M,V(.07,1.435,-.075),.02,.008,X("#e0b354"),"chest")
    bow=[V(-.34,.62,.19),V(-.30,.80,.235),V(-.14,1.02,.23),V(0,1.17,.215),V(.14,1.34,.23),V(.28,1.58,.235),V(.30,1.76,.19)]
    M.tube(bow,[.008,.015,.022,.025,.022,.015,.008],"chest",wood,mul(wood,1.3),7); M.tube([bow[0],bow[-1]],[.0035,.0035],"chest",X("#f0e8d8"),X("#f0e8d8"),3)
    a,b=V(.14,.92,.205),V(-.13,1.43,.215); M.tube([a,a*.9+b*.1,a*.15+b*.85,b],[.035,.052,.058,.062],"chest",X("#8c5a3a"),X("#a8704a"),10)
    d=norm(b-a)
    for k,(x,z) in enumerate(((-.025,0),(.02,.018),(.012,-.02),(-.005,.03))):
        p=b+V(x,x*.4,z); e=p+d*(.13+.02*(k%2)); M.tube([p-d*.05,e],[.006,.006],"chest",wood,wood,4)
        for side in(V(1,.5,0),V(-1,-.5,0),V(0,0,1)): M.blade(e-d*.07,norm(d+side*.2),norm(side),.09,.022,"chest",red,mul(red,1.25),0,0,curl=.0,th=.15,rings=3,shape="feather")
    M.blade(V(.075,1.70,.045),norm(V(.5,.75,.5)),V(0,0,-1),.2,.035,"head",X("#f4efe0"),red,0,.2,curl=-.15,th=.12,rings=5,shape="feather")

def outfit_healer(M,o):
    wick=X("#c69a5a"); dark=mul(wick,.66); cloth=X("#5f8a5a"); c=V(0,1.02,.235)
    # a herb basket on his back, higher than his shoulders with what grows out of it
    prof=((.085,0),(.115,.05),(.135,.17),(.148,.31),(.155,.385))
    for i in range(len(prof)-1):
        (r0,h0),(r1,h1)=prof[i],prof[i+1]; M.tube([c+V(0,h0,0),c+V(0,h1,0)],[r0,r1],"chest",mul(wick,1.0 if i%2 else .84),mul(wick,1.08 if i%2 else .9),14)
    for r,h in((.117,.05),(.137,.17),(.157,.385)): ring(M,c+V(0,h,0),r,.013,dark,"chest",(0,1,0),18,5)
    rng=np.random.default_rng(3); top=c+V(0,.39,0)
    for k in range(11):
        a=k*2.4; rr=.04+.09*rng.random(); p=top+V(np.cos(a)*rr,-.03,np.sin(a)*rr); g=X(("#6f9f44","#8fbf52","#4f8a4a")[k%3])
        M.blade(p,norm(V(np.cos(a)*.5,1,np.sin(a)*.35+.1)),norm(V(np.cos(a),.2,np.sin(a))),.15+.09*rng.random(),.04,"chest",g,mul(g,1.3),0,.35,curl=.18,th=.12,rings=4,shape="leaf")
    for k,(x,y,z,col) in enumerate(((-.09,.14,.02,"#f2f0ff"),(.08,.18,.0,"#ffcf58"),(.01,.21,.06,"#ff86a8"),(-.02,.13,-.06,"#f2f0ff"))):
        p=top+V(x,y,z); M.tube([top+V(x*.5,-.02,z*.5),p],[.005,.004],"chest",cloth,cloth,4); M.ball(p,V(.028,.018,.028),"chest",X(col),.15,9,5); M.ball(p+V(0,.012,0),.01,"chest",X("#e8a020"),.2,6,4)
    for q in(-1,1): M.tube([c+V(q*.09,.36,-.07),V(q*.105,1.455,.04),V(q*.10,1.41,-.085),V(q*.11,1.27,-.115),V(q*.13,1.12,-.09)],[.016]*5,"chest",dark,dark,5)
    pad(M,V(0,1.415,.115),V(.10,.055,.05),mul(o["robe"],.86),"chest",2.3,12,8)   # his hood
    for q in(-1,1): M.tube([V(q*.055,1.40,-.105),V(q*.07,1.22,-.132),V(q*.075,1.04,-.128),V(q*.08,.72,-.19),V(q*.085,.46,-.215)],[.024,.03,.03,.033,.034],"chest" if False else "root",cloth,mul(cloth,.9),4)
    g=V(.15,.90,-.11); M.ball(g,.042,"root",X("#d8a24a"),0,12,8); M.ball(g+V(0,.05,0),.026,"root",X("#d8a24a"),0,10,6); M.tube([g+V(0,.065,0),g+V(.01,.095,0)],[.008,.006],"root",dark,dark,4)

def lathe(M,c,rows,bone,seg=22,wob=lambda i,a:(1.,0.)):
    """a turned shape around the upright axis. rows: (radius, height, colour); wob gives (radius factor, lift)"""
    P=[];N=[];C=[]
    for i,(r,h,col) in enumerate(rows):
        r0,h0,_=rows[max(0,i-1)]; r1,h1,_=rows[min(len(rows)-1,i+1)]; t=V(r1-r0,h1-h0,0); n=norm(V(t[1],-t[0],0))
        for k in range(seg):
            g=2*np.pi*k/seg; f,l=wob(i,g); P.append(c+V(np.sin(g)*r*f,h+l,-np.cos(g)*r*f)); N.append(V(np.sin(g)*n[0],n[1],-np.cos(g)*n[0])); C.append(col)
    F=[]
    for i in range(len(rows)-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; F+=[(a,b,a+seg),(b,b+seg,a+seg)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,C,(0,0),bone)

def outfit_carter(M,o):
    felt=X("#b98a48"); dk=mul(felt,.66); band=X("#2f7a78"); h=o["hair"]; brass=X("#e0b858"); lea=X("#6b4028")
    # a broad travelling hat, one side of the brim turned up, with a barred feather
    up=lambda i,a:(1.+.05*np.cos(2*a),(.075*max(0,np.sin(a-.25))**3-.018*max(0,-np.cos(a+.2)))*{3:1.,4:1.,2:.45,5:.45}.get(i,0))
    lathe(M,V(0,1.668,.004),((.120,.010,dk),(.128,.0,dk),(.205,-.010,mul(felt,.70)),(.262,-.018,mul(felt,.80)),(.264,-.006,mul(felt,1.14)),(.200,.008,mul(felt,1.05)),(.132,.022,felt)),"head",26,up)
    lathe(M,V(0,1.680,.006),((.134,.006,mul(felt,.8)),(.131,.055,mul(felt,1.0)),(.120,.110,mul(felt,1.1)),(.088,.146,mul(felt,1.18)),(.040,.140,mul(felt,1.02)),(.0,.128,mul(felt,.92))),"head",20,lambda i,a:(1.-.10*np.cos(a)**2*(i>1),0))
    lathe(M,V(0,1.684,.006),((.1345,.004,mul(band,.8)),(.140,.012,band),(.137,.040,mul(band,1.15)),(.130,.046,mul(band,.8))),"head",20)
    for k,(d,L,c0,c1) in enumerate(((V(.55,.62,.55),.23,"#f4e9d0","#d8583a"),(V(.35,.8,.62),.17,"#3f9a92","#f0d88a"))): M.blade(V(.128,1.705,.03),norm(d),norm(V(1,.0,-.4)),L,.036,"head",X(c0),X(c1),0,.2,curl=-.18,th=.12,rings=6,shape="feather")
    pad(M,V(.137,1.704,.012),V(.010,.017,.017),brass,"head",2.4,10,5)
    for q in(-1,1):   # a proud moustache, and hair that shows below the hat
        M.tube([V(q*.004,1.545,-.136),V(q*.032,1.540,-.142),V(q*.062,1.530,-.126),V(q*.088,1.548,-.102),V(q*.094,1.572,-.092)],[.011,.017,.014,.009,.003],"head",mul(h,1.06),mul(h,1.25),7,ridges=.4)
        M.tube([V(q*.108,1.665,-.02),V(q*.120,1.61,-.012),V(q*.110,1.55,-.02)],[.014,.021,.008],"head",mul(h,.95),h,7,ridges=.35)
    for k in range(9):   # shaggy hair falls from under the hat at the back
        a=np.pi*(.62+.76*k/8)-0; x,z=np.sin(a),-np.cos(a); L=.085+.02*(k%3); M.tube([V(x*.112,1.665,z*.112+.01),V(x*.126,1.615,z*.126+.012),V(x*.116,1.665-L-.03,z*.118+.014)],[.024,.027,.006],"head",mul(h,.82+.06*(k%2)),mul(h,1.05),7,ridges=.35)
    M.ball(V(0,1.565,-.143),V(.017,.015,.014),"head",mix(o["skin"],X("#e07a5a"),.35),0,10,7)
    # patches on the waistcoat, a watch chain, a rolled map and a coil of rope on his hip
    for x,y,c in((-.105,1.10,"#8a3f34"),(.112,1.16,"#5f8a5a")): pad(M,V(x*1.12,y,-.092),V(.028,.026,.008),X(c),"chest",4,10,4,yaw=-x*4.6)
    M.tube([V(.10,1.12,-.128),V(.05,1.07,-.150),V(-.03,1.09,-.148)],[.005]*3,"chest",brass,brass,4)
    for k in range(3): ring(M,V(.200,.86-.012*k,.03),.066-.004*k,.012,mul(X("#d8c090"),1.-.1*k),"root",(1,.15*(k-1),0),14,5)
    M.tube([V(-.10,.98,.150),V(.16,1.16,.176)],[.024,.024],"chest",X("#efe2c0"),X("#efe2c0"),8); ring(M,V(.02,1.063,.163),.026,.006,X("#c8503a"),"chest",norm(V(.26,.18,.026)),10,4)

OUTFIT=dict(elder=outfit_elder,smith=outfit_smith,scout=outfit_scout,healer=outfit_healer,carter=outfit_carter)

def human(name,o):
    """1 unit = 1 m, height about 1.74, facing -Z"""
    o=dict(o); o={k:(X(v) if isinstance(v,str) and v.startswith("#") else v) for k,v in o.items()}
    bones=rig().bones; M=Mesh(bones)
    k0=len(M.v); hs=head(M,o); face_=(M.v[k0],M.f[k0]); hairdo(M,hs,o)
    if o.get("beard"): beard(M,hs,o)
    ts=torso(M,o)
    if o.get("vest") is not None: vest(M,ts,o)
    collar(M,ts,o,o.get("collar",mul(o["shirt"],1.04)))
    arms(M,o); legs(M,o)
    if o.get("robe") is not None: robe(M,ts,o)
    belt(M,ts,o,None)
    if o.get("outfit"):
        o["_skin"]=faces.Skin(hs,face_[0],face_[1]); OUTFIT[o["outfit"]](M,o)
    if o.get("apron") is not None: apron(M,ts,o)
    if o.get("pack") is not None: (satchel if o.get("satchel") else backpack)(M,ts,o)
    # the outline thins on small parts (straps, buckles, fingers of cloth), so they do not turn into ink
    for i,v in enumerate(M.v): M.a[i]=M.a[i]*np.clip(np.sort(np.ptp(v,axis=0))[1]/.2,.22,.8)
    paint.light(M,strength=.85,reach=.16,soften=o["skin"],low_shade=.7)
    M.calm="head"; write_glb(OUT/f"{name}.glb",M,bones); return name,len(np.concatenate(M.f))

BASE=dict(boot="#7e5e42",belt="#6c4d35",pants="#554a42",male=True)
HUM=dict(
 warden=dict(adventurer=True,short=True,hair="#4e392e",skin="#f6cba6",iris="#5a7fae",style="tousled",shirt="#ece0c4",under="#6f6258",vest="#35536f",vtrim="#8a6442",glove="#544032",bracer="#806042",pack="#896646",pants="#5c4f45",collar="#ece0c4"),
 warden_b=dict(adventurer=True,short=True,hair="#2c2534",skin="#cd9069",iris="#4f9a6a",style="long",male=False,shirt="#e6e8da",under="#6c7080",vest="#76404c",vtrim="#c89a58",glove="#40302c",bracer="#785846",pack="#867258",pants="#3f4652",scarf=True,collar="#c8a058",bulk=.92),
 npc_elder=dict(outfit="elder",hair="#e8e2da",skin="#eabc98",iris="#6a7a6a",style="bun",old=True,male=False,shirt="#4f4a74",robe="#5e5a86",trim="#e4c070",cargo=False,collar="#d8c8a0",scarf=True,bulk=1.04,belt="#8a5a36",face=1.04),
 npc_smith=dict(outfit="smith",hair="#a8401c",skin="#d99c72",iris="#6a4a2a",style="crop",beard=.85,bdrop=.024,shirt="#8f9aa8",pants="#3c3a40",apron="#7a4a2e",bracer="#54382a",glove="#3c2a22",bulk=1.3,face=1.14,sweep=.05),
 npc_scout=dict(outfit="scout",hair="#e8a83c",skin="#f6d2b2",iris="#3f8a68",style="tail",male=False,shirt="#f0e9d8",under="#6a7a5a",vest="#8a5a3a",vtrim="#e0c078",bracer="#86603e",glove="#54402c",pants="#4a5648",scarf=True,collar="#c8663c",bulk=.88,trim="#c8663c",boot="#5c3a28"),
 npc_carter=dict(outfit="carter",adventurer=True,short=True,hair="#c9beaa",skin="#e2ab80",iris="#4a7a6a",style="crop",beard=0,scarf=True,shirt="#efe3c8",under="#9a8466",vest="#c08a34",vtrim="#7a4a2a",glove="#5a3c28",bracer="#7a4a2e",pants="#54503f",collar="#2f7a78",pack="#9a6438",satchel=True,bulk=1.26,face=1.12,belt="#5e3a24",boot="#6a4228"),
 npc_healer=dict(outfit="healer",hair="#6a4428",skin="#ac7452",iris="#5a6a3a",style="tonsure",old=False,beard=.45,bdrop=.022,scarf=True,shirt="#7f5a40",robe="#9a6a48",trim="#e8d8a8",cargo=False,collar="#d8c8a8",bulk=1.14,face=1.1,belt="#e8d8a8"),
)
if __name__=="__main__":
    a=[n for n in sys.argv[1:] if n in HUM] or list(HUM)
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(human,a,[{**BASE,**HUM[n]} for n in a])])
