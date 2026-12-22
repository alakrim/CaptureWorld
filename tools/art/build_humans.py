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
    eyes=((0,1.585,-.095),"head"),hand1=((.228,.83,-.02),"arm1b"))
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
    s.ell(HC,V(.103*w,.118,.112),"head","skin",.02); s.ell(V(0,1.562,-.022),V(.084*w,.064,.083),"head","skin",.045)
    s.cone(V(0,1.556,-.05),V(0,1.515,-.074),.038,.019*w,"head","skin",.035)
    s.cone(V(0,1.585,-.108),V(0,1.562,-.119),.006,.010,"head","skin",.016)
    for q in(-1,1): s.ell(V(q*.103*w,1.578,.008),V(.016,.031,.022),"head","ear",.012)
    s.cone(V(0,1.40,.012),V(0,1.52,.004),.052,.045,"neck","neck",.022)
    def col(v,n,P):
        c=np.tile(sk,(len(v),1))
        for q in(-1,1):
            d=np.linalg.norm((v-V(q*.064*w,1.552,-.085))*V(1,1.5,.6),axis=1); c=mix(c,X("#f08878"),(smooth(.042,.004,d)*.42)[:,None])
            d=np.linalg.norm(v-V(q*.112*w,1.578,.004),axis=1); c=mix(c,X("#d8836a"),(smooth(.024,.008,d)*.6)[:,None])
        tip=np.linalg.norm(v-V(0,1.563,-.122),axis=1); c=mix(c,X("#f08878"),(smooth(.02,.004,tip)*.3)[:,None])
        return mix(c,mul(sk,.8),(smooth(1.50,1.45,v[:,1])*.6)[:,None])
    m=piece(M,s,900,.0075,col); skin=faces.Skin(s,m["v"],m["f"]); hair=o["hair"]
    mood="gentle" if o.get("old") else "calm" if o.get("male",True) else "bright"
    for q in(-1,1):
        d=norm(V(q*.43,-.11,-1)); p=s.surf(HC,d); nn=norm(s.grad(p[None])[0]*.5+V(0,0,-1))
        faces.eye(M,skin,p,nn,.0215 if not o.get("old") else .018,o["iris"],"eyes",mood,V(0,p[1],0),mul(hair,.45),X("#fbf6f0"))
        # brows
        by=1.625 if not o.get("old") else 1.618
        pts=[V(q*x,by+y,-.12) for x,y in((.018,-.004),(.036,.004),(.056,.004),(.072,-.006))]
        faces.stroke(M,skin,pts,norm(V(q*.3,0,-1)),.0052 if o.get("male",True) else .0034,"head",mul(hair,.7) if not o.get("old") else mul(hair,.92),.004)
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
    def cols(k=1.): k*=rng.uniform(.9,1.1); return (mul(h,.74*k),mul(h,1.0*k),mul(h,1.34*k))
    # the close cap under the locks
    U=12; W=22; P=[];N=[];C=[];keep=[]
    for i in range(U+1):
        a=np.pi*i/U
        for j in range(W):
            b=2*np.pi*j/W; d=V(np.sin(a)*np.sin(b),np.cos(a),-np.sin(a)*np.cos(b))
            front=smooth(-.2,-.75,d[2]); line=mix(-.56,.56,front)+(.16 if abs(d[0])>.86 and d[2]<.2 else 0)
            if style=="bald": line=max(line,.74)
            keep.append(d[1]>line); p=s.surf(HC,d,.4); P.append(p+d*.009); N.append(d); C.append(mul(h,.82+.22*max(0,d[1])))
    F=[]
    for i in range(U):
        for j in range(W):
            x,y=i*W+j,i*W+(j+1)%W
            for t in((x,y,x+W),(y,y+W,x+W)):
                if all(keep[q] for q in t): F.append(t)
    P=np.array(P);N=np.array(N);F=np.array(F); used=np.unique(F); idx=-np.ones(len(P),int); idx[used]=np.arange(len(used)); P,N,C,F=P[used],N[used],np.array(C)[used],idx[F]
    M.add(P,M._orient(P,F,N),N,C,(0,0),"head")
    if style=="bald": return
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

def beard(M,s,o):
    h=o["hair"]; big=o["beard"]
    for x,y,L in((-.072,1.545,.7),(-.048,1.522,1.0),(-.018,1.512,1.15),(.018,1.512,1.15),(.048,1.522,1.0),(.072,1.545,.7)):
        d=sph(V(x,y,-.13)-HC); p=s.surf(HC,d,.4)
        lock(M,(p-d*.006,p+V(x*.1,-.025,-.018),p+V(x*.05,-.075*L*big,-.012),p+V(-x*.15,-.125*L*big,.004)),.026,sph((x*5,0,-1)),"head",(mul(h,.88),h,mul(h,1.14)),0,0,"flame",rings=5,th=.5)
    for q in(-1,1):
        p=s.surf(HC,sph((q*.12,-.40,-1)),.4)
        lock(M,(p+V(-q*.012,.004,-.004),p+V(q*.016,.008,-.012),p+V(q*.036,-.006,-.006),p+V(q*.052,-.028,.004)),.011,V(0,0,-1),"head",(h,h,mul(h,1.1)),0,0,"flame",rings=5,th=.5)

# ------------------------------------------------------------------ body
def hand(M,q,i,skin,glove):
    s=rig(); b=f"arm{i}b"; w=V(q*.224,.862,-.008)
    s.ell(w+V(0,-.026,-.004),V(.021,.040,.033),b,"glove",.014)
    for k,z in enumerate((-.027,-.009,.009,.025)):
        a=w+V(0,-.052,z); m=a+V(-q*.004,-.030+.004*abs(k-1),-.001); e=m+V(-q*.016,-.018,0)
        s.cone(a,m,.0105,.0095,b,"glove" if glove is not None else "skin",.006); s.cone(m,e,.0095,.0082,b,"skin",.004)
    t=w+V(-q*.006,-.014,-.030); s.cone(t,t+V(-q*.010,-.030,-.014),.0135,.011,b,"glove",.01); s.cone(t+V(-q*.010,-.030,-.014),t+V(-q*.016,-.052,-.012),.0105,.0088,b,"skin",.004)
    piece(M,s,170,.0048,lambda v,n,P: np.where((P=="glove")[:,None],glove if glove is not None else skin,skin))

def arms(M,o):
    sk=o["skin"]; sh=o["shirt"]; under=o.get("under"); w=o.get("bulk",1.); glove=o.get("glove")
    for i,q in enumerate((-1,1)):
        sho,elb,wri=V(q*.178,1.365,0),V(q*.212,1.11,.012),V(q*.224,.868,-.006)
        s=rig(); s.ell(sho+V(q*.004,-.014,0),V(.058*w,.064,.06*w),f"arm{i}","sleeve",.03); s.cone(sho+V(0,-.02,0),elb+V(0,.02,0),.052*w,.043*w,f"arm{i}","sleeve",.03)
        s.ell(sho+V(-q*.032,-.004,0),V(.042,.04,.044),"chest","sleeve",.04)
        solid(M,s,180,.011,sh)
        f=rig(); f.cone(elb,mix(elb,wri,.4),.0345*w,.040*w,f"arm{i}b","a",.02); f.cone(mix(elb,wri,.4),wri,.040*w,.024*w,f"arm{i}b","b",.02); f.cone(elb+V(0,.05,0),elb,.040*w,.036*w,f"arm{i}","c",.015)
        tube(M,f,[mix(elb,wri,t)+(V(0,.035,0) if t<0 else 0) for t in(-.02,.0,.2,.42,.68,.88,1.04)],np.array([.026,.036,.040,.039,.031,.024,.022])*w,under if under is not None else sk,sides=8)
        g=[2*np.pi*k/10 for k in range(10)]
        # rolled cuff above the elbow
        wrap(M,s,sho,elb,[.70,.76,.84,.90],g,lambda k,a:(.008,.022,.021,.007)[k],lambda k,a:mul(sh,(.86,1.06,1.0,.8)[k]),f,closed=True)
        if o.get("bracer") is not None:
            br=o["bracer"]
            wrap(M,f,elb,wri,[.32,.36,.60,.86,.92],g,lambda k,a:(.001,.008,.008,.007,.001)[k],lambda k,a:mul(br,(.8,1.05,1.0,.95,.75)[k]),f,closed=True)
            for t in(.48,.74): wrap(M,f,elb,wri,[t-.035,t+.035],g,.0115,mul(br,.6),f,closed=True)
            pad(M,f.surf(mix(elb,wri,t),V(q,0,-.25))+V(q*.01,0,-.002),V(.006,.012,.009),X("#c8a050"),f"arm{i}b",3,8,4)
        hand(M,q,i,sk,glove)

def legs(M,o):
    pc=o["pants"]; w=o.get("bulk",1.)**.6*(.8 if o.get("robe") is not None else 1); boot=o["boot"]
    s=rig()
    s.ell(V(0,.935,.004),V(.132*w,.105,.098*w),"root","p",.04); s.cone(V(0,.95,0),V(0,.99,0),.112*w,.106*w,"root","p",.04)
    for i,q in enumerate((-1,1)):
        hip,knee,low=V(q*.082*w,.89,.004),V(q*.107,.49,-.012),V(q*.112,.315,.002)
        s.cone(hip,knee,.084*w,.057*w,f"leg{i}u","p",.035); s.cone(knee,low,.058*w,.066*w,f"leg{i}l","p",.03); s.ell(low+V(0,.02,0),V(.07*w,.042,.07*w),f"leg{i}l","p",.02)
        s.ell(V(q*.07,.915,.05),V(.066*w,.072,.058*w),"root","p",.04)
    piece(M,s,420,.012,lambda v,n,P: np.tile(pc,(len(v),1))*(1-.14*smooth(.02,.0,np.abs(v[:,0])-.006)*(v[:,1]<.86))[:,None])
    for i,q in enumerate((-1,1)):
        if o.get("cargo",True):
            y=.66; x=q*.172*w; pad(M,V(x,y,-.004),V(.019,.066,.048),mul(pc,1.12),f"leg{i}u",4,12,6); pad(M,V(x+q*.008,y+.055,-.004),V(.02,.019,.054),mul(pc,1.3),f"leg{i}u",4,12,4); pad(M,V(x+q*.028,y+.048,-.004),V(.005,.008,.008),X("#c8a050"),f"leg{i}u",3,8,4)
        b=rig(); ankle=V(q*.112,.095,.012)
        b.cone(V(q*.112,.34,.002),V(q*.112,.22,.006),.064*w,.052*w,f"leg{i}l","shaft",.02); b.cone(V(q*.112,.22,.006),ankle,.052*w,.049*w,f"leg{i}l","shaft",.02)
        b.ell(V(q*.113,.064,-.006),V(.056,.052,.072),f"leg{i}l","foot",.03); b.cone(V(q*.113,.06,-.03),V(q*.118,.048,-.11),.055,.046,f"leg{i}l","foot",.035); b.ell(V(q*.114,.026,-.04),V(.062,.026,.122),f"leg{i}l","sole",.012)
        piece(M,b,220,.0095,lambda v,n,P: np.where((v[:,1]<.032)[:,None],mul(boot,.45),np.where((P=="foot")[:,None]&(v[:,2:3]<-.085),mul(boot,.82),boot))*(1+.1*n[:,1:2]))
        g=[2*np.pi*k/11 for k in range(11)]
        wrap(M,b,V(q*.112,.36,.002),V(q*.112,.26,.004),[0,.12,.55,.62],g,lambda k,a:(.006,.017,.013,.002)[k],lambda k,a:mul(boot,(1.45,1.3,1.18,.8)[k]),closed=True)
        for y in(.215,.125):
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
    def ring(y,rx,rz,dip,n=13): return [V(np.sin(a)*rx,y-dip*max(0,np.cos(a))**3,.012-np.cos(a)*rz) for a in np.linspace(0,2*np.pi,n)]
    tube(M,s,ring(1.447,.058,.064,.028),[.023]*13,col,bone="chest",sides=5)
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
    for ang,sc in((.95,1.0),(-1.0,.85),(-2.05,.95),(2.2,.8)):
        d=V(np.sin(ang),0,-np.cos(ang)); p=core.surf(V(0,.935,.006),d)+d*.042
        pad(M,p,V(.036,.047,.024)*sc,mul(lt,1.14),"root",4,12,6,mul(lt,.82),yaw=-ang+np.pi)
        pad(M,p+d*.006+V(0,.030*sc,0),V(.04,.022,.027)*sc,mul(lt,1.32),"root",4,12,4,yaw=-ang+np.pi)
        pad(M,p+d*.033*sc+V(0,.018*sc,0),V(.008,.009,.006),X("#c8a050"),"root",2.5,8,4,yaw=-ang+np.pi)

def backpack(M,s,o):
    lt=o["pack"]; dk=mul(lt,.62); hi=mul(lt,1.22); brass=X("#d8b058")
    pad(M,V(0,1.175,.195),V(.150,.175,.090),lt,"chest",3.6,20,12,mul(lt,.82))
    pad(M,V(0,1.305,.198),V(.160,.062,.098),hi,"chest",3.6,18,8,lt)                      # top flap
    pad(M,V(0,1.262,.288),V(.142,.030,.012),lt,"chest",4,14,6)
    pad(M,V(0,1.09,.292),V(.096,.078,.030),mul(lt,.95),"chest",3.6,14,8,mul(lt,.78))       # front pocket
    pad(M,V(0,1.150,.308),V(.102,.030,.024),hi,"chest",3.6,14,6)
    for q in(-1,1):
        pad(M,V(q*.070,1.255,.303),V(.016,.062,.008),dk,"chest",4,8,6); pad(M,V(q*.070,1.215,.314),V(.020,.017,.007),brass,"chest",4,8,4)
        pad(M,V(q*.160,1.085,.195),V(.038,.074,.058),mul(lt,.9),"chest",3.4,12,8,mul(lt,.74))
        pad(M,V(q*.166,1.148,.195),V(.044,.024,.064),lt,"chest",3.4,12,4)
        # shoulder straps over to the chest
        path=[V(q*.10,1.33,.135),V(q*.112,1.425,.07),V(q*.115,1.445,.0),V(q*.118,1.40,-.082),V(q*.122,1.30,-.118),V(q*.128,1.19,-.105),V(q*.15,1.09,-.04),V(q*.13,1.05,.10)]
        tube(M,s,path,[.019]*len(path),dk,bone="chest",sides=4); pad(M,V(q*.123,1.29,-.137),V(.022,.018,.007),brass,"chest",4,8,4)
    pad(M,V(0,1.145,.335),V(.012,.016,.006),brass,"chest",3,8,4)
    if o.get("roll",True):
        rc=o.get("bedroll",X("#d9c9a6")); xs=(-.18,-.165,-.10,0,.10,.165,.18); rr=(.040,.063,.067,.064,.067,.063,.040)
        tube(M,s,[V(x,1.415,.19) for x in xs],rr,rc,bone="chest",sides=9)
        for q in(-1,1):
            tube(M,s,[V(q*.182,1.415+np.cos(a)*.05*(1-a/19),.19+np.sin(a)*.05*(1-a/19)) for a in np.linspace(0,11,15)],[.0055]*15,mul(rc,.66),bone="chest",sides=3)
            tube(M,s,[V(q*.10,1.415+np.cos(a)*.072,.19+np.sin(a)*.072) for a in np.linspace(0,6.29,11)],[.012]*11,dk,bone="chest",sides=4)

def satchel(M,s,o):
    lt=o["pack"]; path=[V(.14,1.41,.0),V(.085,1.33,-.118),V(-.03,1.18,-.106),V(-.13,1.02,-.108),V(-.18,.94,-.03)]
    tube(M,s,path,[.016]*5,mul(lt,.65),bone="chest"); tube(M,s,[V(.14,1.41,.0),V(.08,1.33,.115),V(-.04,1.18,.105),V(-.18,.94,.02)],[.016]*4,mul(lt,.65),bone="chest")
    pad(M,V(-.19,.87,-.005),V(.045,.085,.095),lt,"root",3.6,14,8,mul(lt,.75)); pad(M,V(-.20,.92,-.005),V(.05,.038,.1),mul(lt,1.2),"root",3.6,14,6); pad(M,V(-.248,.895,-.005),V(.006,.013,.013),X("#d8b058"),"root",3,8,4)

def robe(M,legs_s,o):
    col=o["robe"]; trim=o.get("trim",mul(col,.65)); w=o.get("bulk",1.); g=[2*np.pi*k/28 for k in range(28)]
    core=rig(); core.cone(V(0,1.03,0),V(0,.9,0),.11*w,.135*w,"root","r",.05); core.cone(V(0,.9,0),V(0,.3,0),.135*w,.16,"root","r",.05)
    sk=rig(); sk.cone(V(0,1.05,0),V(0,.86,0),.11,.13,"root","r",.05)
    for i,q in enumerate((-1,1)): sk.cone(V(q*.11,.82,0),V(q*.12,.48,0),.09,.09,f"leg{i}u","r",.05); sk.cone(V(q*.12,.48,0),V(q*.13,.2,0),.09,.09,f"leg{i}l","r",.05)
    ys=[1.02,.92,.78,.62,.46,.32,.215,.17]
    flare=lambda i,a,r:(.160,.176,.184,.192,.204,.218,.232,.228)[i]*(w**.6)*(1+(.075*np.cos(a*9) if i>1 else 0)*min(1,i/4))*(1-.14*np.sin(a)**2*(i<2))*(1-.24*np.cos(a)**2)
    wrap(M,core,V(0,1.02,0),V(0,.17,0),[(1.02-y)/.85 for y in ys],g,0,lambda i,a:mul(col,(1.05,1.04,1.0,.98,.95,.93,.9,.7)[i]) if i<6 else trim if i==6 else mul(trim,.75),sk,flare=flare,closed=True)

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

def human(name,o):
    """1 unit = 1 m, height about 1.74, facing -Z"""
    o=dict(o); o={k:(X(v) if isinstance(v,str) and v.startswith("#") else v) for k,v in o.items()}
    bones=rig().bones; M=Mesh(bones)
    hs=head(M,o); hairdo(M,hs,o)
    if o.get("beard"): beard(M,hs,o)
    ts=torso(M,o)
    if o.get("vest") is not None: vest(M,ts,o)
    collar(M,ts,o,o.get("collar",mul(o["shirt"],1.04)))
    arms(M,o); legs(M,o)
    if o.get("robe") is not None: robe(M,ts,o)
    belt(M,ts,o,None)
    if o.get("apron") is not None: apron(M,ts,o)
    if o.get("pack") is not None: (satchel if o.get("satchel") else backpack)(M,ts,o)
    # the outline thins on small parts (straps, buckles, fingers of cloth), so they do not turn into ink
    for i,v in enumerate(M.v): M.a[i]=M.a[i]*np.clip(np.sort(np.ptp(v,axis=0))[1]/.2,.22,.8)
    paint.light(M,strength=.85,reach=.16,soften=o["skin"],low_shade=.7)
    M.calm="head"; write_glb(OUT/f"{name}.glb",M,bones); return name,len(np.concatenate(M.f))

BASE=dict(boot="#76492e",belt="#6b4128",pants="#4a3f38",male=True)
HUM=dict(
 warden=dict(hair="#4e3020",skin="#f6cba6",iris="#5a7fae",style="tousled",shirt="#e9e0cb",under="#857a70",vest="#3d5878",vtrim="#8a5a36",glove="#4a3226",bracer="#8a5a36",pack="#9a6c40",pants="#4c4038",collar="#e9e0cb"),
 warden_b=dict(hair="#2c2534",skin="#cd9069",iris="#4f9a6a",style="long",male=False,shirt="#e6e8da",under="#6c7080",vest="#76404c",vtrim="#c89a58",glove="#40302c",bracer="#7a4e34",pack="#8a7048",pants="#3f4652",scarf=True,collar="#c8a058",bulk=.92),
 npc_elder=dict(hair="#dcd8d0",skin="#eabc98",iris="#6a7a6a",style="bun",old=True,beard=1.5,shirt="#e0d5b8",robe="#687a52",trim="#c8aa68",vest="#56683f",vtrim="#c8aa68",cargo=False,collar="#d8c8a0",scarf=True),
 npc_smith=dict(hair="#8c3c22",skin="#d99c72",iris="#6a4a2a",style="short",beard=.8,shirt="#c9b893",pants="#3c3a40",apron="#7a4a2e",bracer="#54382a",glove="#3c2a22",bulk=1.22,face=1.08,sweep=.05),
 npc_scout=dict(hair="#dca84a",skin="#f6d2b2",iris="#3f8a68",style="tail",male=False,shirt="#f0e9d8",under="#6a7a5a",vest="#46795a",vtrim="#d8c078",bracer="#86603e",glove="#54402c",pack="#8a6a44",roll=False,pants="#5c5046",scarf=True,collar="#c8663c",bulk=.9,trim="#c8663c"),
 npc_healer=dict(hair="#3e2a44",skin="#ac7452",iris="#8a5ab0",style="long",male=False,shirt="#f4edf2",robe="#b79ac6",trim="#f0e0b0",vest="#8a6aa6",vtrim="#f0e0b0",pack="#c8a878",satchel=True,cargo=False,collar="#f0e0b0",bulk=.92,belt="#e0c890"),
)
if __name__=="__main__":
    a=[n for n in sys.argv[1:] if n in HUM] or list(HUM)
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(human,a,[{**BASE,**HUM[n]} for n in a])])
