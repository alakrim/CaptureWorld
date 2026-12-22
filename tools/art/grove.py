"""Living rock and living trees: faceted boulder golems with a glowing core, and treants with faces in the bark."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import locks, faces, drift

def _ico(sub):
    t=(1+5**.5)/2
    v=[norm(V(*p)) for p in((-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1))]
    f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(sub):
        mid={}; nf=[]
        def m(a,b):
            k=(min(a,b),max(a,b))
            if k not in mid: mid[k]=len(v); v.append(norm(v[a]+v[b]))
            return mid[k]
        for a,b,c in f:
            x,y,z=m(a,b),m(b,c),m(c,a); nf+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        f=nf
    return np.array(v),np.array(f)

def rock(M,c,R,bone,col,rng,sub=2,cuts=9,flat_front=None,moss=None,glow=0.,line=.8):
    """a boulder with flat hewn faces: a sphere trimmed by random planes, flat shaded"""
    u,f=_ico(sub); p=u.copy()
    for _ in range(cuts):
        n=norm(rng.normal(size=3)); h=rng.uniform(.72,.9); d=p@n; p=p-n*np.maximum(0,d-h)[:,None]
    if flat_front is not None: p[:,2]=np.maximum(p[:,2],-flat_front)
    p=p*rng.uniform(.95,1.05,(len(p),1))
    v=np.asarray(c,float)+p*np.asarray(R,float)
    tv=v[f].reshape(-1,3); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); keep=np.linalg.norm(fn,axis=1)>1e-9
    fn=norm(fn); bad=np.einsum("ij,ij->i",fn,u[f].mean(1))<0; fn[bad]*=-1
    F=np.arange(len(f)*3).reshape(-1,3); F[bad]=F[bad][:,::-1]
    tone=1.0+rng.uniform(-.09,.09,len(f))+.16*np.clip(fn[:,1],0,1)-.14*np.clip(-fn[:,1],0,1)
    C=np.asarray(col)[None]*tone[:,None]
    if moss is not None:
        top=(fn[:,1]+rng.uniform(-.2,.2,len(f)))>.62; C[top]=np.asarray(moss)*(1+rng.uniform(-.1,.1,top.sum()))[:,None]
    M.add(tv,F[keep],np.repeat(fn,3,0),np.clip(np.repeat(C,3,0),0,1),(glow,0),bone,line=line)
    return v,f

def disc(M,c,n,rx,ry,col,bone,glow=0.,seg=12,tilt=0.,lift=0.,skin=None,line=0.):
    """a flat oval decal (cast onto the skin when one is given)"""
    n=norm(n); up=norm(V(0,1,0)-n*n[1]); x=np.cross(up,n); ca,sa=np.cos(tilt),np.sin(tilt); x,up=x*ca+up*sa,up*ca-x*sa
    def put(a,b):
        q=c+x*a*rx+up*b*ry
        return (skin.cast(q,n,.25) if skin is not None else q)+n*lift
    P=[put(0,0)]+[put(q*np.cos(a),q*np.sin(a)) for q in(.6,1.0) for a in np.linspace(0,2*np.pi,seg,endpoint=False)]
    F=[(0,1+k,1+(k+1)%seg) for k in range(seg)]
    for k in range(seg):
        a,b=1+k,1+(k+1)%seg; F+=[(a,a+seg,b),(b,a+seg,b+seg)]
    P=np.array(P); N=np.tile(n,(len(P),1)); M.add(P,M._orient(P,np.array(F),N),N,col,(glow,0),bone,line=line)

def ember_eyes(M,pts,n,r,col,socket,skin=None,angry=.28):
    """glowing eyes in dark hollows; they blink with the eyes bone"""
    for q,c in zip((-1,1),pts):
        disc(M,c,n,r*1.55,r*1.25,socket,"eyes",0,14,-q*angry,.006,skin)
        disc(M,c,n,r*1.05,r*.66,col,"eyes",1.0,12,-q*angry,.012,skin)
        disc(M,c+V(q*-r*.1,r*.05,0),n,r*.44,r*.4,mix(col,V(1,1,1),.75),"eyes",1.0,8,0,.017,skin)

def golem(M,s,A,b,main,belly,acc,G,rng):
    F=set(b["visual"]["features"]); bid=b["id"]; k=b["visual"]["bulk"]**.35
    moss=hexc("#6fa043") if "back_moss" in F else None
    stone=main; dark=mix(main,V(.08,.06,.1),.35); pale=mix(main,belly,.45)
    small=b['visual']['size']<.7
    R=lambda c,r,bn,col=stone,sub=2,**kw: rock(M,c,V(*r),bn,col,rng,sub=1 if small else sub,**kw)
    R(V(0,.83,.01),(.45*k,.29,.31),"chest",moss=moss,cuts=12)
    R(V(0,.50,.01),(.26*k,.16,.21),"root",dark,sub=1,cuts=5)
    R(V(0,1.17,-.21),(.33,.27,.25),"head",pale,flat_front=.72,moss=moss)
    R(V(0,1.38,-.30),(.35,.105,.18),"head",dark,sub=1,cuts=4,moss=moss)
    R(V(0,.975,-.32),(.22,.09,.15),"jaw",dark,sub=1,cuts=4)
    for i,q in enumerate((-1,1)):
        R(V(q*.50*k,.96,-.01),(.23*k,.19,.21),f"arm{i}",moss=moss)
        R(V(q*.57*k,.72,-.04),(.15,.18,.15),f"arm{i}",dark,sub=1,cuts=4)
        R(V(q*.63*k,.45,-.08),(.17*k,.20,.17),f"arm{i}b",pale)
        R(V(q*.62*k,.19,-.13),(.21*k,.165,.22),f"arm{i}b",cuts=12)
        R(V(q*.19,.33,-.01),(.13,.12,.13),f"leg{i}u",dark,sub=1,cuts=4)
        R(V(q*.22,.125,-.05),(.17,.13,.20),f"leg{i}l",pale)
    # the face: ember eyes on the flat of the head, a dark seam of a mouth
    n=V(0,0,-1); z=-.21-.25*.745; eye=acc if acc.max()>.6 else mix(acc,V(1,1,1),.4)
    ember_eyes(M,[V(-.125,1.185,z),V(.125,1.185,z)],n,.085,eye,mix(main,V(0,0,0),.8),angry=.2 if b["ecology"]["temperament"] not in("docile","gentle","shy","timid") else -.12)
    disc(M,V(0,1.055,z-.004),n,.11,.02,mix(main,V(0,0,0),.75),"head",seg=10)
    if "tusks" in F:
        for q in(-1,1): M.tube([V(q*.15,.98,-.44),V(q*.2,1.02,-.51),V(q*.21,1.12,-.52)],[.045,.03,.005],"jaw",belly*.9,V(1,1,.95),6)
    if "gem_forehead" in F: M.crystal(V(0,1.34,-.46),V(0,.35,-1),.11,.065,"head",acc*.8,mix(acc,V(1,1,1),.55),.8,6)
    if bid=="morrayne":   # the frozen sunset held in the chest
        disc(M,V(0,.82,-.335),n,.19,.19,dark*.6,"chest",seg=14)
        for i,(x,y,L) in enumerate(((0,.82,.15),(-.08,.77,.10),(.08,.88,.09),(.07,.75,.07))):
            M.crystal(V(x,y,-.29),V(x*.8,(y-.82)*.8,-1),L,.075 if i==0 else .045,"chest",hexc("#ff5a3c"),hexc("#ffd36b"),1.0,6)
    elif bid=="hollopip":   # hollow stones that whistle
        for x,y,z_,r in((-.22,.92,-.29,.05),(.17,.80,-.305,.036),(.30,.96,-.27,.028)): disc(M,V(x,y,z_-.01),n,r,r,dark*.45,"chest",seg=10); disc(M,V(x,y,z_-.016),n,r*.55,r*.55,dark*.15,"chest",seg=8)
    else: M.crystal(V(0,.80,-.27),V(0,.1,-1),.13,.075,"chest",acc*.8,mix(acc,V(1,1,1),.4),.8,6)
    if "horn_single" in F and bid!="obeliskar": M.tube([V(0,1.43,-.30),V(0,1.60,-.36),V(0,1.74,-.31)],[.075,.045,.006],"head",mix(acc,dark,.3),mix(acc,V(1,1,1),.2),6,glow=.4)
    if bid=="obeliskar":   # it is the tower: a tapered pillar with lit bands
        def block(y,h,w,col,glow=0.):
            c=V(0,y,.13); P=[];N=[];Fc=[]
            for j,(nx,nz) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                nn=V(nx,0,nz); t=V(-nz,0,nx); q=[c+nn*w+t*w,c+nn*w-t*w,c+nn*w*.82-t*w*.82+V(0,h,0),c+nn*w*.82+t*w*.82+V(0,h,0)]
                m=len(P); P+=q; N+=[nn]*4; Fc+=[(m,m+1,m+2),(m,m+2,m+3)]
            P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(Fc),N),N,col,(glow,0),"chest")
        y=.98
        for i,(h,w) in enumerate(((.24,.17),(.22,.14),(.2,.115))):
            block(y,h,w,mix(main,belly,.15*i)); y+=h; block(y,.035,w*.9,acc,.9); y+=.035
        M.crystal(V(0,y,.13),V(0,1,0),.19,.1,"chest",mix(main,belly,.3),mix(belly,V(1,1,.9),.6),.2,4)
    elif "back_crystals" in F:
        for x,y,L,w in((0,1.04,.42,.09),(-.2,1.0,.30,.07),(.21,1.01,.34,.075),(-.34,.96,.2,.05),(.36,.97,.22,.05),(.08,1.02,.26,.06)):
            M.crystal(V(x*k,y,.12),V(x*1.3,1,.55),L,w,"chest",mix(acc,main,.35),mix(acc,V(1,1,1),.4),.35+G*.3,6)
    if "back_spikes" in F:
        for x,y,L in((-.3,1.02,.16),(0,1.08,.2),(.3,1.02,.16)): M.crystal(V(x*k,y,-.02),V(x,1,.1),L,.06,"chest",dark,pale,0,4)
    if "antennae" in F:
        for q in(-1,1):
            a=V(q*.15,1.44,-.3); M.tube([a,a+V(q*.07,.13,-.03),a+V(q*.19,.2,-.07)],[.016,.012,.009],"head",dark,dark,5); M.ball(a+V(q*.19,.2,-.07),.032,"head",acc,.9,7,5)

# ---- trees
def _leaves(M,c,r,bone,cols,rng,cnt=9,glow=0.,flut=.45,kind="leaf"):
    """a clump of broad leaves around a branch end"""
    for i in range(cnt):
        y=1-1.7*(i+.5)/cnt; rr=np.sqrt(max(0,1-y*y)); a=i*2.399+rng.uniform(-.3,.3); d=V(np.cos(a)*rr,y*.8+.2,np.sin(a)*rr)
        L=r*rng.uniform(1.15,1.55); p0=c+d*r*.15; drop=V(0,-L*.22,0); k=rng.uniform(.88,1.12)
        locks.lock(M,(p0,p0+d*L*.4+V(0,L*.12,0),p0+d*L*.75+V(0,L*.06,0),p0+d*L+drop),L*.3,d*.5+V(0,1,0),bone,tuple(np.clip(q*k,0,1) for q in cols),glow,flut,kind,rings=4,th=.3,line=(0.,.6))

def treant(M,s,A,b,m,main,belly,acc,G,rng):
    F=set(b["visual"]["features"]); bid=b["id"]; v,f,w=m["v"],m["f"],m["w"]; skin=faces.Skin(s,v,f); n=V(0,0,-1)
    bark=mix(main,hexc("#2a1a18"),.35); ridge=mix(main,belly,.16)
    hole=mix(main,V(.04,.02,.03),.82)
    # furrows of bark running up the trunk
    for i in range(16):
        a=i*2*np.pi/16+.2; front=np.cos(a)>.55
        y0=.22+.03*(i%3); y1=(.56 if front else 1.12)+.04*(i%2)
        pts=[]
        for t in np.linspace(0,1,6):
            y=y0+(y1-y0)*t; aa=a+.16*np.sin(t*5+i); d=V(np.sin(aa),0,-np.cos(aa)); o=V(0,y,0); p=s.surf(o,d,.6); pts.append(o+d*(min(np.linalg.norm(p-o),.29)+.004))
        drift.strand(M,np.array(pts),(.005,.017,.015,.004),.55,lambda p: V(p[0],0,p[2]),"chest" if y1>.7 else "root",ridge if i%2 else bark,bark,0,0,4,line=.2)
    # face: heavy brows, ember eyes in hollows, a knot of a nose and a crooked mouth
    eye=acc if acc.max()>.6 else mix(acc,V(1,1,1),.4)
    ember_eyes(M,[s.surf(V(q*.105,.985,0),n,.6) for q in(-1,1)],n,.078,eye,hole,skin,angry=.3 if bid!="morwarden" else -.1)
    front=lambda x,y: s.surf(V(x,y,0),n,.6)
    for q in(-1,1):
        tilt=.05 if bid!="morwarden" else -.025
        pts=[front(q*x,y)+n*.025 for x,y in((.012,1.08-tilt*.8),(.085,1.125),(.17,1.135+tilt*.8),(.24,1.09+tilt*1.3))]
        M.tube(pts,[.038,.05,.038,.01],"head",bark,ridge,6)
    M.tube([front(0,.99)+n*.02,front(0,.905)+n*.065,front(0,.87)+n*.015],[.018,.042,.018],"head",ridge,bark,6)
    mouth=[(-.14,.825),(-.08,.79),(-.02,.81),(.04,.775),(.095,.80),(.14,.84)]
    faces.stroke(M,skin,[front(x,y) for x,y in mouth],n,.03,"jaw" if "jaw" in s.bones else "head",hole,lift=.008)
    # limbs of the crown
    top=V(0,1.14,.02)
    def branch(pts,r0): M.tube([V(*p) for p in pts],np.linspace(r0,r0*.28,len(pts)),"head",bark,ridge,6)
    ends=[]
    for q in(-1,1):
        branch(((q*.06,1.12,.02),(q*.22,1.30,.04),(q*.40,1.38,.02),(q*.52,1.55,.0)),.075)
        branch(((q*.22,1.30,.04),(q*.24,1.50,.10),(q*.20,1.64,.12)),.045)
        ends+=[V(q*.52,1.55,.0),V(q*.20,1.64,.12),V(q*.40,1.38,.02)]
    branch(((0,1.14,.08),(.03,1.38,.14),(-.02,1.58,.18)),.07); ends.append(V(-.02,1.6,.18))
    if bid=="pyrrhion":
        # charred wood breaking into live flame, and one white coal in the hollow chest
        for p in ends:
            for k in range(3):
                d=norm(V(p[0]*1.1+rng.uniform(-.3,.3),1.0,rng.uniform(-.25,.35))); L=.34+.15*k
                locks.lock(M,(p,p+d*L*.3+V(.07*(k-1),0,0),p+d*L*.65-V(.08*(k-1),0,0),p+d*L),L*.2,norm(V(0,0,-1)),"head",(hexc("#8c1e10"),hexc("#ff7a14"),hexc("#ffe27a")),.85,.9,"flame",rings=5,th=.6,line=(0.,.5))
        c=front(0,.66); disc(M,c,n,.14,.17,hole,"chest",seg=16,lift=.008,skin=skin)
        disc(M,c,n,.095,.115,hexc("#ff6a10"),"chest",.8,14,lift=.016,skin=skin)
        M.ball(c+V(0,-.01,-.02),V(.062,.072,.05),"chest",hexc("#fffbe8"),1.0,10,7)
        for q in(-1,0,1):   # ribs of wood across the hollow
            a=c+V(q*.075,.15,-.02); M.tube([a,c+V(q*.11,.0,-.07),c+V(q*.07,-.15,-.02)],[.016,.02,.014],"chest",bark,bark,5)
    elif bid=="morwarden":
        # a pale stalk under a broad spore cap, with hanging curtains
        cap=V(0,1.56,.08); dome=mix(belly,main,.12)
        M.ball(cap,V(.62,.25,.55),"head",dome,0,18,9,mix(dome,V(1,.9,.95),.0))
        M.ball(cap+V(0,-.05,0),V(.55,.15,.49),"head",mix(main,acc,.35),.35,18,5)
        for i in range(11):
            a=i*2.399; r=.14+.36*np.sqrt(i/11); y=.25*np.sqrt(max(0,1-(r/.62)**2))
            M.ball(cap+V(np.cos(a)*r,y-.006,np.sin(a)*r*.88),V(.07,.028,.07)*(1.1-r*.5),"head",mix(main,V(1,1,1),.4),.15,8,4)
        for i in range(22):
            a=2*np.pi*i/22; o=V(np.sin(a),0,np.cos(a))
            if o[2]<-.55: continue
            st=cap+V(o[0]*.55,-.07,o[2]*.48); L=(.55,.8,.68)[i%3]
            P=drift.path([st,st+o*.05+V(0,-L*.35,0),st+o*.02+V(0,-L*.7,0),st+o*.08+V(0,-L,0)],9)
            drift.strand(M,P,(.02,.03,.022,.008),.25,lambda p: V(p[0],0,p[2]),"head",mix(main,belly,.25),mix(acc,main,.2),.6,.8,4,line=.4,ruffle=.25)
    else:
        moss=hexc("#5f8c35"); cols=(hexc("#2f5a2a"),moss,hexc("#a5cf55"))
        for p in ends: _leaves(M,p+V(0,.03,0),.27,"head",cols,rng,11)
        _leaves(M,top+V(0,.34,.14),.32,"head",cols,rng,12)
        # a boulder held in the chest by its own roots
        c=front(0,.64)+V(0,0,-.02); rock(M,c,V(.15,.17,.11),"chest",mix(belly,main,.25),rng,moss=moss)
        for q in(-1,1):
            for y0,y1 in((.82,.70),(.46,.57)):
                M.tube([front(q*.19,y0),c+V(q*.15,(y0-.64)*.55,-.07),c+V(q*.02,y1-.64,-.125)],[.038,.028,.008],"chest",bark,ridge,5)
