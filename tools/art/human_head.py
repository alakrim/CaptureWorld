"""The people's joints, heads, faces and hair. Hair is sculpted as soft tufts that grow from a whorl and end in points."""
import numpy as np
from sculpt import *
import faces, eyes

# joint places are shared by everyone: the motion code measures its steps from the legs
BONES=dict(root=((0,.92,0),None),spine=((0,1.03,.004),"root"),chest=((0,1.18,.006),"spine"),neck=((0,1.42,.01),"chest"),head=((0,1.5,0),"neck"),
    leg0u=((-.1,.88,0),"root"),leg0l=((-.11,.48,-.01),"leg0u"),leg1u=((.1,.88,0),"root"),leg1l=((.11,.48,-.01),"leg1u"),
    coll0=((-.035,1.365,.0),"chest"),coll1=((.035,1.365,.0),"chest"),                    # collar bones: a shoulder travels with its arm
    arm0=((-.178,1.35,0),"coll0"),arm0b=((-.212,1.10,.012),"arm0"),arm1=((.178,1.35,0),"coll1"),arm1b=((.212,1.10,.012),"arm1"),
    eyes=((0,1.585,-.095),"head"),hand0=((-.224,.862,-.008),"arm0b"),hand1=((.224,.862,-.008),"arm1b"),
    foot0=((-.112,.095,.012),"leg0l"),foot1=((.112,.095,.012),"leg1l"),toe0=((-.116,.030,-.085),"foot0"),toe1=((.116,.030,-.085),"foot1"),   # the ankles: a boot can stand flat and roll over its toes
    lids=((0,1.585,-.095),"head"))                                        # says that closed lids lie behind the eyes
HC=V(0,1.602,-.004)
X=hexc

def mul(c,k): return np.clip(np.asarray(c)*k,0,1)

def rig():
    s=Sculpt()
    for k,(p,q) in BONES.items(): s.bone(k,V(*p),q)
    return s

def piece(M,s,tris,cell,col,line=1.):
    """bake a sculpt and colour it: col(v, n, part) -> colours"""
    m=s.bake(tris,cell); c=col(m["v"],m["n"],np.array(m["part"])); M.add(m["v"],m["f"],m["n"],c,(0,0),w=m["w"],line=line); return m

def head(M,o):
    s=rig(); sk=o["skin"]; w=o.get("face",1.); male=o.get("male",True); jaw=o.get("jaw",1.08 if male else .92)
    s.ell(HC+V(0,.012,.002),V(.101*w,.110,.110),"head","skin",.02); s.ell(V(0,1.566,-.030),V(.078*w,.058,.072),"head","skin",.040)
    for q in(-1,1): s.cone(V(q*.058*w*jaw,1.553,-.012),V(q*.013*jaw,1.514,-.080),.028,.0165*jaw,"head","skin",.030)      # a jaw that runs to a small chin
    s.cone(V(0,1.587,-.108),V(0,1.563,-.121),.0045,.0085,"head","skin",.016)
    for q in(-1,1): s.ell(V(q*.104*w,1.580,.008),V(.016,.031,.021),"head","ear",.012)
    nk=o.get("neck",1.); s.cone(V(0,1.39,.016),V(0,1.53,.008),.060*nk,.047*nk,"neck","neck",.022)
    def col(v,n,P):
        c=np.tile(sk,(len(v),1))
        for q in(-1,1):
            d=np.linalg.norm((v-V(q*.062*w,1.553,-.085))*V(1,1.5,.6),axis=1); c=mix(c,X("#f08878"),(smooth(.040,.004,d)*.40)[:,None])
            d=np.linalg.norm(v-V(q*.112*w,1.580,.004),axis=1); c=mix(c,X("#d8836a"),(smooth(.024,.008,d)*.6)[:,None])
        tip=np.linalg.norm(v-V(0,1.563,-.124),axis=1); c=mix(c,X("#f08878"),(smooth(.02,.004,tip)*.35)[:,None])
        under=smooth(.1,-.7,n[:,1])*smooth(1.535,1.50,v[:,1]); c=mix(c,mul(sk,V(.80,.68,.68)),(under*.75)[:,None])       # the shade under the chin
        return mix(c,mul(sk,V(.80,.70,.70)),(smooth(1.505,1.46,v[:,1])*.75)[:,None])
    m=piece(M,s,1300,.0068,col); M.a[-1]=M.a[-1]*(1-.8*smooth(.034,.012,np.linalg.norm(m["v"]-V(0,1.566,-.118),axis=1)))      # no ink round the nose
    skin=faces.Skin(s,m["v"],m["f"]); hair=o["hair"]; old=o.get("old")
    for q in(-1,1):
        d=norm(V(q*.430,-.130,-1)); p=s.surf(HC,d); nn=norm(s.grad(p[None])[0]*.5+V(0,0,-1))
        eyes.draw(M,skin,p,nn,(.0262 if male else .0285)*(.84 if old else 1.)*o.get("eye",1.),o["iris"],"eyes",o.get("mood","gentle" if not male or old else "calm"),V(0,p[1],0),dict(kind="person",coat=sk,lash=mix(mul(hair,.30),X("#241418"),.5),her=not male))
        by=1.634 if not old else 1.624      # brows
        pts=[V(q*x,by+y,-.12) for x,y in(((.018,-.005),(.036,.003),(.056,.005),(.074,-.005)) if male else ((.020,-.002),(.038,.004),(.056,.005),(.072,-.003)))]
        faces.stroke(M,skin,pts,norm(V(q*.3,0,-1)),(.0040 if male else .0028)*o.get("browk",1.),"head",mul(hair,.62) if not old else mul(hair,.88),.004)
    faces.stroke(M,skin,[V(x,1.533+abs(x)*.16,-.115) for x in np.linspace(-.021,.021,7)],V(0,0,-1),.0026,"head",mix(X("#7c2e2c"),sk,.12),.003)
    faces.stroke(M,skin,[V(x,1.521,-.11) for x in np.linspace(-.009,.009,4)],V(0,0,-1),.0022,"head",mul(sk,V(.84,.72,.70)) if male else X("#dc7c74"),.003)
    faces.stroke(M,skin,[V(x,1.555,-.12) for x in(-.006,.0,.006)],V(0,0,-1),.0022,"head",mul(sk,V(.74,.58,.56)),.0025)
    return s

class Hair:
    """tufts laid over the skull s. a: angle in degrees round the head (0 front, 90 her left, 180 nape), e: height in degrees"""
    def __init__(h,s,col,seed=5): h.s=s; h.S=rig(); h.col=col; h.T=[]; h.rng=np.random.default_rng(seed); h.n=0
    def at(h,a,e,off=0.):
        a,e=np.radians(a),np.radians(e); d=V(np.sin(a)*np.cos(e),np.sin(e),-np.cos(a)*np.cos(e)); return h.s.surf(HC,d,.4)+d*off
    def cap(h,c,r,k=.02,tone=.94): h.S.ell(V(*c),V(*r),"head","cap%d"%len(h.T),k); h.T.append((V(*c)+V(0,r[1],0),V(*c)-V(0,r[1],0),tone))
    def path(h,P,R,k=.010,tone=1.):
        """a tuft along bezier points P with radii R at 0, a third, two thirds and the point"""
        P=[np.asarray(p,float) for p in P]; ts=np.linspace(0,1,6); B=lambda t:P[0]*(1-t)**3+P[1]*3*t*(1-t)**2+P[2]*3*t*t*(1-t)+P[3]*t**3; q=[B(t) for t in ts]; r=np.interp(ts,(0,.33,.67,1.),R); name="t%d"%len(h.T)
        for i in range(5): h.S.cone(q[i],q[i+1],r[i],r[i+1],"head",name,k if i==0 else min(k,.008))
        h.T.append((q[0],q[-1],tone*h.rng.uniform(.93,1.07)))
    def tuft(h,a0,e0,a1,e1,r=.030,end=.006,lift=.012,to=None,tone=1.,tip=.0035):
        P=[h.at(a0,e0,-.004),h.at(a0+(a1-a0)*.35,e0+(e1-e0)*.35,lift),h.at(a0+(a1-a0)*.72,e0+(e1-e0)*.72,lift*.9),h.at(a1,e1,end)]
        if to is not None: P[3]=np.asarray(to,float); P[2]=mix(h.at(a1,e1,lift),P[3],.45)
        h.path(P,(r*.86,r,r*.62,tip),tone=tone)
    def grow(h,M,tris=1250,cell=.0056):
        S=h.S; col=h.col; T=h.T
        def paint(v,n,P):
            D=np.full((len(v),len(T)),9.); 
            for q in S.prims: i=int("".join(x for x in q.part if x.isdigit())); D[:,i]=np.minimum(D[:,i],q.d(v))
            o=np.argsort(D,1); k=o[:,0]; gap=np.take_along_axis(D,o[:,1:2],1)[:,0]-np.take_along_axis(D,o[:,:1],1)[:,0]
            A=np.array([t[0] for t in T])[k]; B=np.array([t[1] for t in T])[k]; tone=np.array([t[2] for t in T])[k]; ab=B-A; t=np.clip(((v-A)*ab).sum(1)/((ab*ab).sum(1)+1e-9),0,1)
            z=(.74+.44*t)*tone*(1-.46*smooth(.009,.0,gap)); d=norm(v-HC); ring_=np.exp(-((d[:,1]-.62)/.13)**2)*smooth(-.2,.5,d[:,1])
            c=col*z[:,None]; return np.clip(mix(c,np.clip(col*1.55+.05,0,1),(ring_*.30*(.5+.5*np.sin(np.arctan2(d[:,0],-d[:,2])*13)))[:,None]),0,1)
        piece(M,S,tris,cell,paint,line=.62)

def fringe(h,ends,r=.024,part=8,top=66,lift=.014,end=.010):
    for a,e in ends: h.tuft(part+(a-part)*.30,top,a,e,r,end,lift,tone=1.04)

def hairdo(M,s,o):
    style=o["style"]; h=Hair(s,o["hair"],o.get("seed",5)); old=o.get("old")
    if style in("bald",): return
    if style=="crop":        # close to the skull, squared at the temples
        h.cap((0,1.650,.018),(.110,.082,.112)); h.cap((0,1.600,.040),(.104,.080,.080),.03,.88)
        for a in(-34,-12,12,34): h.tuft(a*.6,74,a,40,.026,.004,.008)
        for q in(-1,1): h.tuft(q*88,44,q*78,-6,.018,.001,.006,tone=.9)
        return h.grow(M,650)
    if style=="short":       # swept back from the brow, short at the sides and the nape
        h.cap((0,1.652,.022),(.104,.082,.102)); h.cap((0,1.606,.044),(.092,.064,.072),.03,.84)
        for k,a in enumerate((180,154,206,130,230)): h.tuft(180+(a-180)*.8,30,a,(-22,-14,-18,-6,-8)[k],.030,.014,.010,tone=.88)
        for q in(-1,1): h.tuft(q*70,50,q*104,8,.026,.012,.012,tone=.94); h.tuft(q*62,40,q*84,2,.017,.004,.008,tone=.90)
        for a0,a1,e1,r in((-34,-70,58,.026),(-12,-30,80,.028),(12,34,80,.028),(34,72,58,.026),(-50,-96,40,.026),(50,98,40,.026)): h.tuft(a0,38,a1,e1,r,.018,.022,tone=1.06)
        for a in(150,180,210): h.tuft(a,76,a,24,.034,.016,.016)
        return h.grow(M,900)
    if style=="tonsure":     # soft hair round a bare crown
        for k in range(11): a=70+22*k; h.tuft(a,22,a+4,-24-7*(k%2),.018+.006*np.sin(np.pi*k/10),.003,.004,tone=.95+.08*(k%2))
        for q in(-1,1): h.tuft(q*72,20,q*66,-10,.012,.002,.004)
        return h.grow(M,700)
    h.cap((0,1.648,.024),(.106,.088,.104)); h.cap((0,1.594,.040),(.094,.080,.074),.03,.80)
    if style=="tousled":
        for k,(a,e) in enumerate(((180,-46),(150,-38),(210,-42),(122,-26),(238,-30))): h.tuft(180+(a-180)*.8,22,a,e,.036,.026,.012,tone=.84)                # nape: points that kick out over the collar
        for k,a in enumerate((165,197,134,228,106,254)): h.tuft(180+(a-180)*.55,60,a+(9 if k%2 else -9),(-14,-22,-10,-16,-6,-12)[k],.040,(.040,.034)[k%2],.022,tone=.97)   # the back, thick locks that lift at the ends
        for q in(-1,1): h.tuft(q*100,52,q*80,-20,.026,.012,.014,tone=.93)
        for a0,e0,a1,e1,r,end in((150,74,62,26,.034,.034),(205,72,-66,24,.036,.036),(176,62,146,18,.038,.042),(184,60,206,12,.040,.044),(170,76,98,22,.034,.036),(190,76,-104,24,.034,.036)): h.tuft(a0,e0,a1,e1,r,end,.028,tone=1.06)
        for a,e,r,end in((-70,-4,.022,.014),(-47,12,.026,.018),(-23,16,.027,.020),(-1,9,.024,.016),(20,19,.026,.020),(43,13,.025,.018),(66,-2,.022,.014)): h.tuft(10+(a-10)*.28,68,a,e,r,end,.022,tone=1.04)
        h.tuft(186,62,-20,66,.032,.020,.026,tone=1.08); h.tuft(180,44,166,60,.022,.046,.020,tone=1.02)      # wind-blown on top
    elif style=="long":
        for k,x in enumerate((-1,-.6,-.2,.2,.6,1)):       # falls down the back, the ends in points
            a=180+x*78; h.tuft(180+x*50,40,a,-30,.040,.02,.014,to=V(x*.128,1.262+.03*abs(x)+.022*(k%2),.092-.050*abs(x)),tone=.90)
        for q in(-1,1):
            h.tuft(q*70,56,q*88,-34,.026,.01,.012,to=V(q*.112,1.335,-.056),tone=1.0); h.tuft(q*100,52,q*106,-20,.034,.02,.012,to=V(q*.136,1.36,.018),tone=.95)
        for a0,a1,e1 in((168,70,20),(192,-70,20),(172,140,10),(188,220,10),(180,180,4)): h.tuft(a0,68,a1,e1,.040,.010,.016,tone=1.02)
        fringe(h,((-60,-4),(-38,12),(-16,18),(6,13),(28,20),(48,10),(64,-6)),.0235,14)
    elif style=="tail":
        for a in(-150,-110,-70,70,110,150,180): h.tuft(a*.75,60,a,14,.036,.004,.012,tone=.95)
        base=h.at(180,26,.020)
        for x,L,r in((-.030,.27,.030),(.034,.25,.030),(.0,.33,.036)): h.path((base,base+V(x*1.2,.035,.075),base+V(x*2.0,-L*.45,.105),base+V(x*1.6,-L,.060)),(r*.7,r,r*.95,.004),tone=.98)
        fringe(h,((-62,-2),(-40,13),(-18,20),(4,14),(26,21),(48,11),(66,-2)),.0235,-16)
        for q in(-1,1): h.tuft(q*78,40,q*76,-26,.016,.004,.008,to=V(q*.098,1.505,-.056))
        h.tuft(178,62,40,60,.030,.024,.030,tone=1.08); h.tuft(184,62,-46,62,.030,.026,.030,tone=1.05)
    elif style=="bun":
        for a in(-150,-115,-80,-50,50,80,115,150,180): h.tuft(a*.55,58,a+(180-abs(a))*.2*np.sign(a or 1),10 if abs(a)>60 else 18,.034,.002,.012,tone=.97)
        for q in(-1,1): h.tuft(q*14,68,q*62,8,.027,.006,.016,tone=1.05); h.tuft(q*20,60,q*72,-12,.022,.006,.012); h.tuft(q*82,36,q*80,-24,.013,.004,.006,to=V(q*.104,1.515,-.052))
        c=h.at(180,52,.040)
        for k in range(5): a=2*np.pi*k/5; h.path((c+V(np.cos(a)*.020,np.sin(a)*.020,-.03),c+V(np.cos(a)*.046,np.sin(a)*.046,.0),c+V(np.cos(a+1.2)*.036,np.sin(a+1.2)*.036,.034),c+V(np.cos(a+2.2)*.010,np.sin(a+2.2)*.010,.044)),(.022,.026,.024,.012),tone=1.04)
    h.grow(M)

def beard(M,s,o):
    big=o["beard"]; h=Hair(s,o["hair"],3)
    for x,y,L in((-.074,1.552,.55),(-.050,1.528,.85),(-.020,1.516,1.1),(.020,1.516,1.1),(.050,1.528,.85),(.074,1.552,.55)):
        p=s.surf(HC,norm(V(x,y-HC[1]-o.get("bdrop",0)*.4,-.12)),.4); h.path((p+V(0,.012,.006),p+V(x*.10,-.020,-.012),p+V(x*.05,-.060*L*big,-.012),p+V(-x*.15,-.115*L*big,.0)),(.020,.026,.020,.004))
    for q in(-1,1): h.path((V(q*.003,1.5455,-.119),V(q*.020,1.546,-.129),V(q*.040,1.536,-.118),V(q*.056,1.518,-.102)),(.007,.009,.0075,.003)); h.tuft(q*72,-16,q*54,-34,.015,.004,.006)      # moustache, and the join to the ears
    h.grow(M,650,.0058)
