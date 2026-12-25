"""What stands in the rooms: furniture and household things, warm and hand-made. Fronts face -Z, y=0 is the floor. What stands
against a wall has its back at the z given in tools/world/kinds_room.json (foot); in_wall_* hang: their back is z=0, their height is in the mesh."""
from prop_room import *
from prop_cindertown import pot, HOT

OAK=(X("#7a4c2e"),X("#c08a54")); WAL=(X("#54342a"),X("#8a5a3c")); LIN=X("#f4ead2"); REDC=X("#b8432e"); BLUC=X("#2f6a94"); GRNC=X("#4f8250"); OCHC=X("#e0a540"); TEALC=X("#2f8484"); PLUM=X("#7a4a70"); BRASS=(X("#9a6a28"),X("#f0c060")); PAPER=X("#f0e2bc"); SOOT=X("#2c2830")
WD=(-.45,.22); GL=(-.10,1.); up=V(0,1,0); oak=lambda rng: mix(*OAK,rng.uniform(.3,.85)); wal=lambda rng: mix(*WAL,rng.uniform(.3,.9))
def box(M,c,h,col,yaw=0.,paint=WD,**k): obox(M,c,h,col,yaw=yaw,paint=paint,**k)
def leg(M,a,b,r,col,n=6): rod(M,a,b,r*1.15,r*.8,col,n,paint=WD)
def top_(M,rng,cx,cz,hx,hz,y,th,cols,n=4,along="x"):
    """a table top of n boards with a shadowed edge"""
    for i in range(n):
        c=mix(*cols,rng.uniform(.35,.9))
        if along=="x": z=cz-hz+2*hz*(i+.5)/n; obox(M,(cx,y-th/2,z),(hx*rng.uniform(.99,1.01),th/2,hz/n-.004),c,paint=WD)
        else: x=cx-hx+2*hx*(i+.5)/n; obox(M,(x,y-th/2,cz),(hx/n-.004,th/2,hz*rng.uniform(.99,1.01)),c,paint=WD)
def round_top(M,c,r,th,col,n=14,edge=None):
    c=V(*c); edge=col*.75 if edge is None else edge
    for i in range(n):
        a,b=i*TWO/n,(i+1)*TWO/n; f=lambda t,q,y: c+V(np.cos(t)*q,y,np.sin(t)*q); face(M,[c,f(a,r,0),f(b,r,0)],up,col*(1.05 if i%3 else .95),WD); m=(a+b)/2; face(M,[f(a,r,-th),f(b,r,-th),f(b,r,0),f(a,r,0)],V(np.cos(m),0,np.sin(m)),edge,WD)
def candle(M,p,h=.14,holder=True):
    p=V(*p); [rod(M,p,p+V(0,.02,0),.07,.06,BRASS[0]*1.2,8,paint=MET)] if holder else None
    rod(M,p+V(0,.015,0),p+V(0,h,0),.026,.024,X("#f6ecd4"),6,paint=PLS); rod(M,p+V(0,h,0),p+V(0,h+.075,0),.016,.002,X("#ffc24a"),5,paint=(0,0),cap=False,glow=1.)
def book(M,rng,p,yaw=0.,flat=True,s=1.,col=None):
    c=(REDC,BLUC,GRNC,OCHC,PLUM,TEALC,X("#6a4630"))[rng.integers(7)] if col is None else col; w,t,d=.13*s,.025*s*rng.uniform(.8,1.5),.09*s; p=V(*p)
    if flat: obox(M,p+V(0,t,0),(w,t,d),c*rng.uniform(.85,1.1),yaw=yaw,paint=PNT_); obox(M,p+V(0,t,0)+rot(yaw)@V(.012,0,0),(w*.97,t*.7,d*1.02),PAPER,yaw=yaw,paint=PLS); return t*2
    return 0
PNT_=(-.28,.4)
def spines(M,rng,x0,x1,y,z,hmax,d=.10):
    """a row of books, backs outward, one here and there leaning or missing"""
    x=x0
    while x<x1-.03:
        w=rng.uniform(.035,.075); h=hmax*rng.uniform(.68,.97); c=(REDC,BLUC,GRNC,OCHC,PLUM,TEALC,X("#6a4630"),X("#d8c69a"))[rng.integers(8)]*rng.uniform(.75,1.05)
        if rng.random()<.07: x+=w*1.6; continue
        w=min(w,x1-x); face(M,[V(x+.003,y,z),V(x+w-.003,y,z),V(x+w-.003,y+h,z),V(x+.003,y+h,z)],NF,[c*.85,c*.85,c*1.1,c*1.1],PNT_); face(M,[V(x+.003,y+h,z),V(x+w-.003,y+h,z),V(x+w-.003,y+h,z+d),V(x+.003,y+h,z+d)],up,PAPER*.95,PLS)
        if h>hmax*.75: strip(M,V(x+w*.12,y+h*.78,z-.003),V(x+w*.88,y+h*.78,z-.003),NF,.018,OCHC,PNT_)
        face(M,[V(x+w-.003,y,z),V(x+w-.003,y,z+d),V(x+w-.003,y+h,z+d),V(x+w-.003,y+h,z)],V(1,0,0),c*.7,PNT_); x+=w
def jug(M,p,s,col,n=8): pot(M,p,[(r*s,y*s) for r,y in ((.07,0),(.115,.06),(.12,.13),(.07,.22),(.06,.27),(.078,.30))],col,n,inside=col*.35)
def bottle(M,p,s,col): pot(M,p,[(r*s,y*s) for r,y in ((.05,0),(.055,.03),(.055,.14),(.02,.20),(.02,.26))],col,6); rod(M,V(*p)+V(0,.255*s,0),V(*p)+V(0,.285*s,0),.018*s,.018*s,X("#b08a5a"),5,paint=WD)
def bowl(M,p,r,col,inside=None): pot(M,p,[(r*.45,0),(r*.8,r*.25),(r,r*.62)],col,9,inside=col*.6 if inside is None else inside)
def goods(M,rng,x0,x1,y,z,h):
    """jars, boxes and bottles along a shelf"""
    x=x0+.06
    while x<x1-.05:
        k=rng.integers(5); w=rng.uniform(.10,.17); c=(TERRA,X("#3a78a4"),X("#5f8a5a"),X("#e8d6aa"),X("#c86a3a"),X("#7a5a8a"))[rng.integers(6)]*rng.uniform(.85,1.1); m=x+w/2
        if k==0: jug(M,(m,y,z),min(h/.34,1.)*rng.uniform(.8,1.),c,7)
        elif k==1: bottle(M,(m,y,z),min(h/.31,1.15)*rng.uniform(.8,1.),mix(c,X("#2f6a54"),.4)); 
        elif k==2: obox(M,(m,y+h*.26,z),(w*.48,h*.26,.10),mix(*OAK,rng.uniform(.5,1.)),paint=WD); strip(M,V(m-w*.3,y+h*.27,z-.105),V(m+w*.3,y+h*.27,z-.105),NF,.05,PAPER,PLS)
        elif k==3: rod(M,(m,y,z),(m,y+h*.5,z),w*.42,w*.42,c,8,paint=GL); rod(M,(m,y+h*.5,z),(m,y+h*.60,z),w*.46,w*.40,LIN,8,paint=CL)
        else: [rod(M,(m,y+.045*j*1.0,z),(m,y+.045*j+.03,z),w*.32,w*.5,TILEW*(1. if j%2 else .92),8,paint=GL) for j in range(int(rng.integers(2,5)))]
        x+=w+rng.uniform(.01,.05)
def cushion_(M,rng,c,h,col,yaw=0.,pitch=0.,edge=None):
    """a plump four-cornered cushion"""
    R=rot(yaw,pitch); c=V(*c); n=6; f=lambda u,v,s: c+R@V(h[0]*u,s*h[1]*(max(0,(1-abs(u)**3.2)*(1-abs(v)**3.2)))**.5,h[2]*v); L=np.linspace(-1,1,n)
    for s in (1,-1): quilt(M,[[f(u,v,s) for v in L] for u in L],lambda p,q: col*(.84+.2*max(0,q[1])),CL,lambda p: R@V(0,s,0))
def quilted(M,rng,x0,x1,z0,z1,y,cols,nx=5,nz=7,drop=.24,puff=.045,over=None):
    """a patchwork cover that hangs down on both sides and the foot"""
    X_=np.linspace(x0,x1,nx+1); Z_=np.linspace(z0,z1,nz+1); lie=(lambda x,z: 0.) if over is None else over
    pt=lambda x,z,k=0.: V(x,y+lie(x,z)-k,z)
    for i in range(nx):
        for j in range(nz):
            c=cols[(i*2+j*3+(i*j)%2)%len(cols)]*rng.uniform(.92,1.06); P=[pt(X_[i],Z_[j]),pt(X_[i+1],Z_[j]),pt(X_[i+1],Z_[j+1]),pt(X_[i],Z_[j+1])]; m=sum(P)/4+V(0,puff,0)
            for a,b in zip(P,P[1:]+P[:1]): face(M,[a,b,m],norm(np.cross(b-a,m-a)*(1 if np.cross(b-a,m-a)[1]>0 else -1)+V(0,.02,0)),[c*.86,c*.86,c*1.1],CL)
    for s,x in ((-1,x0),(1,x1)):
        for j in range(nz): d=drop*rng.uniform(.9,1.1); c=cols[(j*3+(0 if s<0 else 1))%len(cols)]; face(M,[pt(x,Z_[j]),pt(x,Z_[j+1]),pt(x+s*.05,Z_[j+1],d),pt(x+s*.05,Z_[j],d)],V(s,.1,0),[c,c,c*.72,c*.72],CL)
    for i in range(nx): c=cols[(i*2+1)%len(cols)]; face(M,[pt(X_[i],z0),pt(X_[i+1],z0),pt(X_[i+1],z0-.05,drop),pt(X_[i],z0-.05,drop)],V(0,.1,-1),[c,c,c*.72,c*.72],CL)
def bedframe(M,rng,w,L,y,head=1.15,foot=.62,col=None):
    c=lambda: mix(*WAL,rng.uniform(.5,1.)) if col is None else col*rng.uniform(.92,1.06); hz=L/2
    for s in (-1,1): leg(M,(s*w,0,hz-.06),(s*w,head,hz-.06),.055,c()); leg(M,(s*w,0,-hz+.06),(s*w,foot,-hz+.06),.05,c()); [lump(M,(s*w,h+.05,z),.07,lambda p,d: c()*1.1,rng,0,.0) for h,z in ((head,hz-.06),(foot,-hz+.06))]; obox(M,(s*w,y-.10,0),(.035,.10,hz-.06),c(),paint=WD)
    A=arch(w*.96,.36,8,1.,.8); n=len(A)
    for i in range(n-1): (a,p),(b,q)=A[i],A[i+1]; face(M,[V(a,y-.05,hz-.09),V(b,y-.05,hz-.09),V(b,head-.22+q,hz-.09),V(a,head-.22+p,hz-.09)],NF,c(),WD,both=True)
    disc_(M,(0,head-.14,hz-.115),.11,OCHC,8); disc_(M,(0,head-.14,hz-.12),.055,REDC,6); obox(M,(0,(y+foot)/2-.04,-hz+.06),(w*.97,(foot-y)/2+.05,.025),c(),paint=WD)

# ---------------- to sleep
def in_bed(M,rng):
    """a narrow bed under a patchwork quilt; the head is at +Z"""
    bedframe(M,rng,.52,2.05,.46); obox(M,(0,.45,.0),(.50,.12,.94),LIN*.96,paint=CL); cushion_(M,rng,(0,.64,.70),(.36,.12,.22),LIN*1.02,pitch=.12)
    hump=lambda x,z: .05*max(0,np.cos(x*2.6))*(1 if z<.45 else .3)+.01+.01*np.sin(z*5); quilted(M,rng,-.52,.52,-.94,.38,.585,(REDC*1.1,LIN,BLUC*1.15,OCHC,TEALC*1.1),4,6,over=hump); face(M,[V(-.52,.62,.38),V(.52,.62,.38),V(.52,.625,.52),V(-.52,.625,.52)],up,LIN*1.02,CL)
def in_bed_big(M,rng):
    """a wide bed for two, two pillows, a folded blanket across the foot"""
    bedframe(M,rng,.86,2.1,.48,1.35,.70,X("#8a5636")); obox(M,(0,.47,0),(.84,.13,.97),LIN*.96,paint=CL)
    for s in (-1,1): cushion_(M,rng,(s*.40,.67,.72),(.35,.12,.21),LIN*1.02,yaw=s*.08,pitch=.12)
    cushion_(M,rng,(.05,.76,.60),(.21,.11,.17),OCHC,yaw=.5,pitch=.45)
    hump=lambda x,z: .05*(.5+.5*np.cos(x*3.6))*(1 if z<.45 else .3)+.01; quilted(M,rng,-.87,.87,-.96,.36,.61,(BLUC*1.1,TEALC,LIN,BLUC*.9,OCHC),7,6,over=hump); face(M,[V(-.87,.64,.36),V(.87,.64,.36),V(.87,.645,.52),V(-.87,.645,.52)],up,LIN*1.02,CL)
    for k in range(3): obox(M,(0,.69+.03*k,-.70),(.70-.03*k,.018,.17-.015*k),(REDC,LIN,REDC)[k],paint=CL)
def in_bunk(M,rng):
    """two berths one over the other, a ladder at the foot, a little curtain"""
    c=lambda: mix(*OAK,rng.uniform(.3,.8))
    for x in (-.50,.50):
        for z in (-.98,.98): leg(M,(x,0,z),(x,1.95,z),.055,c())
    for y,q in ((.42,(TEALC,LIN,TEALC*.8)),(1.30,(REDC,LIN,OCHC))):
        obox(M,(0,y-.05,0),(.50,.05,.98),c(),paint=WD); obox(M,(0,y+.06,0),(.46,.07,.94),LIN*.95,paint=CL); cushion_(M,rng,(0,y+.19,.70),(.32,.10,.18),LIN); quilted(M,rng,-.48,.48,-.92,.40,y+.135,q,3,5,.16)
        for s in (-1,1): obox(M,(s*.51,y+.02,0),(.025,.10,.98),c(),paint=WD)
    obox(M,(.51,1.62,.35),(.02,.04,.62),c(),paint=WD)
    for z in (-.88,-.52): rod(M,(.60,.0,z),(.56,1.62,z),.03,.03,c(),5,paint=WD)
    for y in (.30,.62,.94,1.26): rod(M,(.59,y,-.90),(.59,y,-.50),.024,.024,c()*1.15,5,paint=WD)
    cloth(M,rng,(-.50,1.24,-1.0),(-.12,1.24,-1.0),(-.22,.42,-1.0),(-.52,.40,-1.0),BLUC*1.1,.06,(0,0,-1),4,3,LIN)
def in_nest(M,rng):
    """a wide basket with a cushion for a beast to curl up in"""
    n=16
    for j,(r0,y0,r1,y1) in enumerate(((.58,0,.70,.10),(.70,.10,.76,.21),(.76,.21,.75,.30))):
        for i in range(n): a,b=i*TWO/n,(i+1)*TWO/n; m=(a+b)/2; low=.10*(np.sin(m)<-.75)*(j==2); c=mix(X("#a8743c"),X("#e0b06a"),.25+.6*((i+j)%2)); f=lambda t,r,y: V(np.cos(t)*r,y,np.sin(t)*r); face(M,[f(a,r0,y0),f(b,r0,y0),f(b,r1,y1-low),f(a,r1,y1-low)],V(np.cos(m),.1,np.sin(m)),c,WD); face(M,[f(a,r0*.93,y0),f(b,r0*.93,y0),f(b,r1*.93,y1-low),f(a,r1*.93,y1-low)],-V(np.cos(m),-.2,np.sin(m)),c*.7,WD); (face(M,[f(a,r1*.93,y1-low),f(b,r1*.93,y1-low),f(b,r1,y1-low),f(a,r1,y1-low)],up,c*1.15,WD) if j==2 else None)
    g=lambda u,t: V(np.cos(t)*u*.70,.15+.15*np.sin(min(u,.86)/.86*1.57)**2*(.72+.28*abs(np.sin(t*4)))-(.07 if u>.95 else 0),np.sin(t)*u*.70); wedge=lambda p: (LIN*.94,REDC*.98,LIN*.94,OCHC*.95)[int((np.arctan2(p[2],p[0])%TWO)/TWO*8)%4]
    quilt(M,[[g(u,t) for t in np.linspace(0,TWO,25)] for u in (0.05,.3,.55,.78,.92,1.)],lambda p,q: wedge(p)*(.80+.25*min(1,np.hypot(p[0],p[2])/.5)),CL,lambda p: up); disc=[g(.05,t) for t in np.linspace(0,TWO,9)[:-1]]; face(M,disc,up,LIN*.75,CL)
    way=lambda t: [g(.55,t)+V(0,.03,0),g(.80,t)+V(0,.03,0),V(np.cos(t)*.755,.335,np.sin(t)*.755),V(np.cos(t)*.83,.24+.02*np.sin(t*9),np.sin(t)*.83),V(np.cos(t)*.85,.07+.03*np.sin(t*7),np.sin(t)*.85)]      # a blanket pulled half over the rim
    B=[way(t) for t in np.linspace(-.55,.55,7)]; out=lambda p: V(p[0],.3,p[2]) if np.hypot(p[0],p[2])>.76 else up
    quilt(M,B,lambda p,q: mix(TEALC,LIN,.85 if abs(((np.arctan2(p[2],p[0])+.55)*5.5)%2-1)<.35 else .12)*1.05,CL,out)
    [lump(M,(x,.20,z),.05,lambda p,d: LIN*.98,rng,0,.1) for x,z in ((.35,.2),(.40,.12))]; rod(M,(.31,.21,.24),(.44,.21,.08),.022,.022,LIN*.98,5,paint=PLS)
# ---------------- to sit and eat
def plate(M,p,food=None,rng=None):
    rod(M,p,V(*p)+V(0,.018,0),.07,.12,TILEW,10,paint=GL)
    if food is not None: lump(M,V(*p)+V(0,.045,0),V(.065,.035,.06),lambda q,d: X(food)*(.9+.2*d[1]),rng,0,.12)
def mug(M,p,col): rod(M,p,V(*p)+V(0,.10,0),.042,.045,col,7,paint=GL)
def loaf(M,rng,p,yaw=0.): 
    lump(M,V(*p)+V(0,.05,0),V(.16,.065,.075)@np.abs(rot(yaw)),lambda q,d: mix(X("#a8642c"),X("#e8b468"),d[1]*.5+.5),rng,1,.04)
def in_table(M,rng):
    """a round table with a cloth, a bowl of fruit and a candle"""
    round_top(M,(0,.76,0),.62,.05,mix(*OAK,.75),14); rod(M,(0,0.08,0),(0,.72,0),.09,.07,mix(*OAK,.4),8,paint=WD); [beam(M,[V(0,.22,0),V(np.cos(a)*.26,.12,np.sin(a)*.26),V(np.cos(a)*.42,.03,np.sin(a)*.42)],.075,mix(*OAK,.4),rng) for a in (.4,.4+TWO/3,.4+TWO*2/3)]
    n=12
    for i in range(n):
        a,b=i*TWO/n,(i+1)*TWO/n; f=lambda t,r,y: V(np.cos(t)*r,y,np.sin(t)*r); d=lambda t: .16+.05*np.cos(t*4); face(M,[V(0,.772,0),f(a,.63,.770),f(b,.63,.770)],up,LIN*(1. if i%2 else .97),CL); m=(a+b)/2
        face(M,[f(a,.63,.770),f(b,.63,.770),f(b,.655,.77-d(b)),f(a,.655,.77-d(a))],V(np.cos(m),.1,np.sin(m)),[LIN,LIN,TEALC*1.2,TEALC*1.2],CL,both=True)
    bowl(M,(.05,.775,.08),.17,X("#3a78a4")); [fruit_(M,rng,(.05+x,.775+y,.08+z),.062,c) for x,y,z,c in ((-.06,.10,0,"#d8432e"),(.06,.10,.03,"#e8a030"),(0,.11,-.06,"#8ab84a"),(.01,.16,.01,"#e05a34"))]; candle(M,(-.26,.775,-.12)); mug(M,(.34,.775,-.20),REDC); book(M,rng,(-.22,.775,.26),.6)
def in_table_long(M,rng):
    """a long board laid for four, with bread, a jug and a runner"""
    top_(M,rng,0,0,1.15,.44,.77,.06,OAK,4)
    for x in (-.88,.88): [leg(M,(x,.0,z),(x*.97,.72,z*.8),.05,wal(rng)) for z in (-.34,.34)]; obox(M,(x,.20,0),(.03,.035,.32),wal(rng),paint=WD)
    obox(M,(0,.20,0),(.88,.035,.03),wal(rng),paint=WD)
    for i in range(6): x0,x1=-1.17+2.34*i/6,-1.17+2.34*(i+1)/6; face(M,[V(x0,.775,-.13),V(x1,.775,-.13),V(x1,.775,.13),V(x0,.775,.13)],up,REDC*1.1 if i%2 else OCHC,CL)
    for s in (-1,1): face(M,[V(s*1.17,.775,-.13),V(s*1.17,.775,.13),V(s*1.18,.58,.12),V(s*1.18,.58,-.12)],V(s,0,0),OCHC*.9,CL,both=True)
    for x,z,f in ((-.62,-.29,"#c88a4a"),(.55,-.29,None),(-.55,.29,None),(.62,.29,"#8aa84a")): plate(M,(x,.775,z),f,rng); mug(M,(x+.20,.775,z*.92),(TEALC,REDC,OCHC)[rng.integers(3)])
    loaf(M,rng,(-.10,.775,.0)); jug(M,(.30,.775,.02),1.,X("#3a78a4")); candle(M,(-.45,.775,.0),.17)
def in_chair(M,rng):
    """a ladder-backed chair with a woven seat; one sits facing -Z"""
    for x in (-.19,.19): leg(M,(x,0,-.18),(x,.44,-.18),.028,oak(rng),5); rod(M,(x,0,.19),(x*1.02,1.0,.25),.03,.024,oak(rng),5,paint=WD)
    for y,b in ((.62,.21),(.78,.225),(.93,.24)): beam(M,[V(-.19,y,b+.01),V(0,y+.03,b+.05),V(.19,y,b+.01)],.055,oak(rng),rng)
    for i in range(4):
        for j in range(4): x,z=-.165+.11*i,-.165+.11*j; c=mix(X("#c09a58"),X("#e8cc8a"),.2+.7*((i+j)%2)); face(M,[V(x-.055,.455,z-.055),V(x+.055,.455,z-.055),V(x+.055,.455,z+.055),V(x-.055,.455,z+.055)],up,c,CL)
    for a,b in ((V(-.21,.43,-.2),V(.21,.43,-.2)),(V(-.21,.43,.2),V(.21,.43,.2)),(V(-.21,.43,-.2),V(-.21,.43,.2)),(V(.21,.43,-.2),V(.21,.43,.2)),(V(-.19,.2,-.18),V(.19,.2,-.18)),(V(-.19,.17,-.18),V(-.19,.17,.2)),(V(.19,.17,-.18),V(.19,.17,.2))): rod(M,a,b,.022,.022,oak(rng),4,paint=WD)
def in_stool(M,rng):
    round_top(M,(0,.46,0),.20,.05,mix(*OAK,.7),10); [leg(M,(np.cos(a)*.17,0,np.sin(a)*.17),(np.cos(a)*.11,.42,np.sin(a)*.11),.026,oak(rng),5) for a in (.5,.5+TWO/3,.5+TWO*2/3)]
    face(M,[V(np.cos(a)*.15,.466,np.sin(a)*.15) for a in np.arange(8)*TWO/8],up,REDC*1.1,CL)
def in_settle(M,rng):
    """a deep padded bench with a carved back and cushions; back at +Z"""
    c=X("#7a4a32"); obox(M,(0,.22,.02),(.92,.17,.33),c*.8,paint=WD); quilt(M,[[V(-.90+1.8*i/8,.40+.10*(1-abs(z)**4)*(.86+.14*abs(np.sin(i*np.pi/8*3))),-.30+.33*(z+1)) for z in np.linspace(-1,1,5)] for i in range(9)],lambda p,q: TEALC*(.8+.35*max(0,q[1])),CL,lambda p: up)
    for i in range(3): x=-.60+.6*i; cushion_(M,rng,(x,.76,.32),(.30,.12,.27),TEALC*1.12,pitch=1.25)
    A=arch(.92,.30,8,1.,.7); [face(M,[V(a,.3,.42),V(b,.3,.42),V(b,.86+q,.42),V(a,.86+p,.42)],NF,c*rng.uniform(.92,1.08),WD,both=True) for (a,p),(b,q) in zip(A,A[1:])]
    for s in (-1,1): obox(M,(s*.95,.42,.04),(.06,.40,.36),c,paint=WD); rod(M,(s*.95,.82,-.34),(s*.95,.82,.40),.085,.085,c*1.15,8,paint=WD); disc_(M,(s*.95,.82,-.345),.05,OCHC,7)
    cushion_(M,rng,(-.62,.66,.06),(.20,.10,.19),OCHC,yaw=.3,pitch=.9); cushion_(M,rng,(.64,.66,.05),(.19,.10,.18),REDC*1.1,yaw=-.35,pitch=.9)
# ---------------- to keep things in
def carcass(M,rng,w,h,d,cols,shelves,back=None,crown=True):
    """an open cupboard: sides, back, boards at the heights given; its back is at z=+d"""
    c=lambda: mix(*cols,rng.uniform(.3,.9)); face(M,[V(-w,.0,d-.02),V(w,0,d-.02),V(w,h,d-.02),V(-w,h,d-.02)],NF,cols[0]*.55 if back is None else back,WD)
    for s in (-1,1): obox(M,(s*w,h/2,0),(.03,h/2,d),c(),paint=WD)
    for y in shelves: obox(M,(0,y-.02,0),(w,.02,d*.97),c(),paint=WD)
    obox(M,(0,h+.02,0),(w+.06,.035,d+.03),c()*1.08,paint=WD); obox(M,(0,.06,-d+.02),(w,.06,.02),c(),paint=WD)
    if crown: A=arch(w*.9,.16,8,1.,.8); [face(M,[V(a,h+.05,-d+.03),V(b,h+.05,-d+.03),V(b,h+.05+q,-d+.03),V(a,h+.05+p,-d+.03)],NF,c(),WD,both=True) for (a,p),(b,q) in zip(A,A[1:])]; disc_(M,(0,h+.12,-d+.02),.05,OCHC,7)
def in_shelf(M,rng):
    """a tall open shelf of jars, boxes, bottles and bowls"""
    S=(.14,.58,1.0,1.40,1.78); carcass(M,rng,.78,2.02,.20,OAK,S)
    for y,h in zip(S,(.38,.36,.34,.32,.20)): goods(M,rng,-.74,.74,y,-.02,h)
    [lump(M,(x,2.12,0),V(.13,.09,.11),lambda p,d: mix(X("#c8a060"),X("#ead0a0"),d[1]*.5+.5),rng,0,.1) for x in (-.5,.45)]
def in_books(M,rng):
    """a bookcase, well used"""
    S=(.14,.54,.94,1.34,1.74); carcass(M,rng,.66,2.05,.17,WAL,S)
    for k,y in enumerate(S):
        a=rng.uniform(-.1,.25) if k in (1,3) else .62; spines(M,rng,-.62,a,y,-.10,.33 if k<4 else .27)
        if a<.5: t=0.; [t:=t+book(M,rng,(a+.18,y+t,0),rng.uniform(-.3,.3),s=.95) for _ in range(3)]; (candle(M,(a+.36,y,0),.12) if k==1 and a+.36<.55 else None)
    jug(M,(-.4,2.10,0),.9,TEALC); [obox(M,(.32,2.10+.05*j,0),(.16-.01*j,.025,.11),(REDC,BLUC)[j],paint=PNT_) for j in range(2)]
def in_cupboard(M,rng):
    """a painted cupboard with flowers on its doors; back at +Z"""
    c=TEALC*.95; obox(M,(0,.98,0),(.58,.92,.25),c,paint=PNT_); obox(M,(0,.05,0),(.54,.05,.22),c*.6,paint=PNT_); obox(M,(0,1.94,0),(.65,.05,.30),c*1.12,paint=PNT_); obox(M,(0,1.88,0),(.61,.03,.27),OCHC,paint=PNT_)
    for s in (-1,1):
        for y0,y1 in ((.18,.78),(.90,1.80)):
            face(M,[V(s*.045,y0,-.258),V(s*.53,y0,-.258),V(s*.53,y1,-.258),V(s*.045,y1,-.258)],NF,c*1.18,PNT_); P=[(s*.10,y0+.06),(s*.475,y0+.06),(s*.475,y1-.06),(s*.10,y1-.06)]; face(M,[V(x,y,-.262) for x,y in P],NF,LIN*.97,PNT_)
            for (a,b),(e,f) in zip(P,P[1:]+P[:1]): strip(M,V(a,b,-.265),V(e,f,-.265),NF,.022,OCHC,PNT_)
            cx,cy=s*.2875,(y0+y1)/2; strip(M,V(cx,y0+.10,-.266),V(cx,cy,-.266),NF,.02,GRNC,PNT_)
            for q,(dx,dy) in enumerate(((0,.07),(-.09,-.04),(.09,-.03))[:3 if y1>1 else 1]): [disc_(M,(cx+dx+np.cos(a)*.045,cy+dy+np.sin(a)*.045,-.266),.032,(REDC*1.15,BLUC*1.2,OCHC)[q],6) for a in np.arange(5)*TWO/5]; disc_(M,(cx+dx,cy+dy,-.268),.026,(OCHC,LIN,REDC)[q],6)
            for sg in (-1,1): face(M,[V(cx,cy-.12,-.266),V(cx+sg*.09,cy-.06,-.266),V(cx+sg*.02,cy-.02,-.266)],NF,GRNC*1.1,PNT_)
        lump(M,(s*.05,1.30,-.28),.028,lambda p,d: BRASS[1],rng,0,0.); lump(M,(s*.05,.5,-.28),.028,lambda p,d: BRASS[1],rng,0,0.)
    jug(M,(-.3,1.99,0),1.1,BLUC*1.1); bowl(M,(.22,1.99,0),.18,X("#c8743c"))
def in_chest(M,rng):
    """a chest with a round lid and iron straps"""
    c=X("#8a5636"); obox(M,(0,.21,0),(.44,.21,.26),c,paint=WD); A=[(np.cos(a)*.265,.42+np.sin(a)*.17) for a in np.linspace(np.pi,0,7)]
    for (z0,y0),(z1,y1) in zip(A,A[1:]): face(M,[V(-.45,y0,z0),V(.45,y0,z0),V(.45,y1,z1),V(-.45,y1,z1)],norm(V(0,z1-z0,-(y1-y0)) if True else up),mix(c,OAK[1],rng.uniform(.0,.4)),WD)
    for s in (-1,1): face(M,[V(s*.45,y,z) for z,y in A],V(s,0,0),c*.8,WD)
    for x in (-.3,.3): 
        for (z0,y0),(z1,y1) in zip(A,A[1:]): nn=norm(V(0,z1-z0,-(y1-y0))); face(M,[V(x-.035,y0,z0)+nn*.012,V(x+.035,y0,z0)+nn*.012,V(x+.035,y1,z1)+nn*.012,V(x-.035,y1,z1)+nn*.012],nn,IRONG[0]*1.6,MET)
        strip(M,V(x,.0,-.268),V(x,.42,-.268),NF,.07,IRONG[0]*1.5,MET)
    strip(M,V(-.44,.41,-.27),V(.44,.41,-.27),NF,.04,IRONG[0]*1.5,MET); obox(M,(0,.38,-.275),(.06,.075,.02),BRASS[1],paint=MET); disc_(M,(0,.375,-.297),.018,SOOT,6)
def in_records(M,rng):
    """a wall of small labelled drawers: the city's records of every beast seen; back at +Z"""
    w,h=1.05,2.25; obox(M,(0,h/2,.0),(w,h/2,.24),WAL[0]*1.1,paint=WD); obox(M,(0,h+.04,0),(w+.07,.05,.29),WAL[1],paint=WD); obox(M,(0,.05,-.02),(w+.03,.05,.25),WAL[0]*.7,paint=WD)
    for j in range(7):
        for i in range(6):
            x=-w+.05+(2*w-.10)*(i+.5)/6; y=.20+(h-.28)*(j+.5)/7; o=.10 if (i,j) in ((4,3),(1,5)) else 0.; c=mix(*OAK,rng.uniform(.45,.95)); obox(M,(x,y,-.25-o/2),(.145,.125,.012+o/2),c,paint=WD); strip(M,V(x-.07,y+.045,-.266-o),V(x+.07,y+.045,-.266-o),NF,.05,PAPER,PLS); lump(M,(x,y-.03,-.275-o),.018,lambda p,d: BRASS[1],rng,0,0.)
            if o: [obox(M,(x+u,y+.13,-.30),(.02,.05,.055),PAPER*rng.uniform(.85,1.),paint=PLS) for u in (-.08,-.02,.05)]
    A=arch(.62,.34,10,1.,.8); [face(M,[V(a,h+.09,-.2),V(b,h+.09,-.2),V(b,h+.09+q,-.2),V(a,h+.09+p,-.2)],NF,WAL[1]*1.05,WD,both=True) for (a,p),(b,q) in zip(A,A[1:])]
    [disc_(M,(u*.9,h+.21+v*.9,-.205),r*.9,OCHC,8) for u,v,r in ((0,0,.085),(-.10,.10,.038),(-.035,.145,.042),(.035,.145,.042),(.10,.10,.038))]
def in_kegs(M,rng):
    """three casks lying on a rack, taps to the front, cups under them"""
    for x in (-.62,0,.62):
        y=.62; c=.29; prof=((-.34,.25),(0,.30),(.34,.25)); n=10
        for (z0,r0),(z1,r1) in zip(prof,prof[1:]):
            for i in range(n): a,b=i*TWO/n,(i+1)*TWO/n; m=(a+b)/2; face(M,[V(x+np.cos(t)*r,y+np.sin(t)*r,z) for t,r,z in ((a,r0,z0),(b,r0,z0),(b,r1,z1),(a,r1,z1))],V(np.cos(m),np.sin(m),0),mix(*OAK,rng.uniform(.2,.8)),WD)
        for z,r in ((-.27,.268),(-.10,.298),(.12,.298)):
            for i in range(n): a,b=i*TWO/n,(i+1)*TWO/n; m=(a+b)/2; face(M,[V(x+np.cos(t)*r,y+np.sin(t)*r,z+e) for t,e in ((a,-.02),(b,-.02),(b,.02),(a,.02))],V(np.cos(m),np.sin(m),0),IRONG[1],MET)
        disc_(M,(x,y,-.335),.235,mix(*OAK,.9),10); disc_(M,(x,y,-.345),.12,(REDC,OCHC,TEALC)[int((x+.7)/.6)],8); rod(M,(x,y-.17,-.33),(x,y-.17,-.46),.02,.02,BRASS[1],5,paint=MET); rod(M,(x,y-.23,-.44),(x,y-.10,-.44),.018,.022,BRASS[1],5,paint=MET)
        mug(M,(x+.02,.30,-.43),TILEW)
    for z in (-.2,.2): obox(M,(0,.33,z),(.98,.045,.05),wal(rng),paint=WD); [obox(M,(x,.155,z),(.045,.155,.045),wal(rng),paint=WD) for x in (-.9,-.31,.31,.9)]
    obox(M,(0,.28,-.42),(.95,.018,.11),oak(rng),paint=WD)
# ---------------- to work at
def in_counter(M,rng):
    """a shop's counter with scales, a till and small wares; whoever keeps it stands at +Z"""
    n=9
    for i in range(n): x0,x1=-1.15+2.3*i/n,-1.15+2.3*(i+1)/n; c=mix(TEALC*.8,TEALC*1.15,rng.random()); face(M,[V(x0+.01,.10,-.30),V(x1-.01,.10,-.30),V(x1-.01,.92,-.30),V(x0+.01,.92,-.30)],NF,[c*.8,c*.8,c*1.08,c*1.08],WD)
    obox(M,(0,.48,.0),(1.15,.45,.285),TEALC*.55,paint=WD); obox(M,(0,.05,-.01),(1.17,.05,.30),WAL[0],paint=WD); top_(M,rng,0,0,1.24,.38,1.0,.07,OAK,3); strip(M,V(-1.15,.84,-.31),V(1.15,.84,-.31),NF,.06,OCHC,PNT_)
    p=V(-.62,1.0,.0); rod(M,p,p+V(0,.03,0),.12,.10,BRASS[0],8,paint=MET); rod(M,p+V(0,.03,0),p+V(0,.42,0),.018,.014,BRASS[1],5,paint=MET); rod(M,p+V(-.22,.37,0),p+V(.22,.41,0),.011,.011,BRASS[1],4,paint=MET)
    for s,y in ((-1,.37),(1,.41)): [rope(M,[p+V(s*.22,y,0),p+V(s*.22+dx,.14+(.04 if s>0 else 0),dz)],.004,BRASS[0]) for dx,dz in ((-.08,0),(.08,0),(0,.08))]; rod(M,p+V(s*.22,.12+(.04 if s>0 else 0),0),p+V(s*.22,.145+(.04 if s>0 else 0),0),.06,.105,BRASS[1],9,paint=MET)
    fruit_(M,rng,p+V(-.22,.18,0),.045,"#5ac0c8"); obox(M,(.12,1.06,.06),(.17,.06,.12),WAL[1],paint=WD); obox(M,(.12,1.125,.06),(.18,.012,.13),OCHC,paint=PNT_)
    for i in range(5): lump(M,(.52+.12*i,1.045,-.12+.05*(i%2)),.045,lambda q,d: (X("#e86a4a"),X("#58b0d8"),X("#e8c050"),X("#8a6ac8"),X("#6ab86a"))[i]*(.9+.25*d[1]),rng,0,.05)
    obox(M,(.76,1.015,-.10),(.34,.015,.14),WAL[1],paint=WD); book(M,rng,(.66,1.0,.18),.2,s=1.3,col=REDC)
def in_desk(M,rng):
    """a writing desk with a chart, ink, books and a candle; one sits at -Z, its back is at +Z"""
    top_(M,rng,0,0,.78,.38,.78,.05,WAL,3)
    for s in (-1,1):
        obox(M,(s*.56,.37,.02),(.19,.35,.32),WAL[1]*.95,paint=WD)
        for y in (.18,.40,.61): obox(M,(s*.56,y,-.31),(.165,.09,.012),mix(*OAK,.55),paint=WD); lump(M,(s*.56,y,-.33),.018,lambda p,d: BRASS[1],rng,0,0.)
    face(M,[V(-.42,.785,-.26),V(.24,.785,-.30),V(.27,.785,.12),V(-.40,.785,.15)],up,PAPER,PLS); [face(M,[V(x+np.cos(a)*r,.788,z+np.sin(a)*r*.7) for a in np.arange(7)*TWO/7],up,c,PLS) for x,z,r,c in ((-.16,-.08,.13,X("#a8b878")),(.08,-.02,.09,X("#d8b878")),(-.28,.05,.06,X("#8ab0a0")))]; strip(M,V(-.32,.79,-.18),V(.14,.79,.05),up,.012,REDC,PLS)
    rod(M,(.44,.78,-.10),(.44,.84,-.10),.045,.035,BLUC*.8,7,paint=GL); strip(M,V(.44,.84,-.10),V(.52,1.04,-.04),V(-.7,0,-.7),.035,LIN,CL); candle(M,(.60,.78,.12),.18); t=0.
    for _ in range(3): t+=book(M,rng,(-.58,.78+t,.14),rng.uniform(-.3,.3),s=1.1)
    obox(M,(0,.92,.35),(.76,.14,.025),WAL[1],paint=WD); obox(M,(0,1.06,.31),(.78,.02,.07),WAL[1]*1.1,paint=WD); spines(M,rng,-.72,-.20,1.08,.27,.24); jug(M,(.1,1.08,.31),.6,OCHC); [rod(M,(.34+.09*i,1.08,.31),(.34+.09*i,1.10+.02*i,.31),.036,.036,PAPER,6,paint=PLS) for i in range(3)]; [rod(M,(.33+.1*i,1.12,.31),(.36+.1*i,1.38,.33),.03,.03,PAPER*rng.uniform(.88,1.),6,paint=PLS) for i in range(3)]
def in_workbench(M,rng):
    """where bondstones are cut and mended: a vice, tools, a lamp of its own, stones in a tray"""
    top_(M,rng,0,0,1.05,.38,.88,.09,OAK,3); [obox(M,(x,.41,z),(.05,.41,.05),wal(rng),paint=WD) for x in (-.92,.92) for z in (-.28,.28)]; obox(M,(0,.22,0),(.92,.02,.30),wal(rng),paint=WD)
    obox(M,(-.72,.98,-.30),(.09,.10,.05),IRONG[1],paint=MET); obox(M,(-.72,.98,-.42),(.09,.10,.03),IRONG[1]*1.1,paint=MET); rod(M,(-.72,.95,-.45),(-.72,.95,-.56),.02,.02,IRONG[1]*1.2,5,paint=MET); rod(M,(-.82,.95,-.55),(-.62,.95,-.55),.012,.012,OAK[1],4,paint=WD)
    obox(M,(.10,.895,-.05),(.28,.015,.18),WAL[0],paint=WD)
    for i,c in enumerate(("#58b0d8","#e86a4a","#8a6ac8","#6ab86a","#e8c050","#f0f0e8")): p=V(-.06+.16*(i%3),.94,-.13+.17*(i//3)); lump(M,p,.052,lambda q,d: X(c)*(.85+.35*d[1]),rng,0,.12); 
    [rod(M,(.52,.89+.03*k,-.10+.09*k),(.86,.89+.01*k,-.16+.10*k),.018,.012,(OAK[1],IRONG[1],OAK[1])[k],5,paint=WD) for k in range(3)]; obox(M,(.53,.91,-.10),(.05,.03,.03),IRONG[1],paint=MET)
    p=V(-.35,.88,.22); rod(M,p,p+V(0,.05,0),.08,.07,BRASS[0],8,paint=MET); lump(M,p+V(0,.17,0),V(.085,.11,.085),lambda q,d: X("#ffd078"),rng,1,.0); M.uv[-1][:,0]=.7; rod(M,p+V(0,.27,0),p+V(0,.31,0),.05,.03,BRASS[1],7,paint=MET)
    barrel_(M,rng,(-.45,.24,.0),.42); obox(M,(.35,.34,0),(.24,.10,.18),oak(rng),paint=WD)
def in_loom(M,rng):
    """an upright loom with a cloth half done; the weaver sits at -Z"""
    for s in (-1,1): beam(M,[V(s*.72,0,.12),V(s*.72,1.85,.12)],.10,wal(rng),rng); beam(M,[V(s*.72,.05,-.30),V(s*.72,.08,.42)],.10,wal(rng),rng); beam(M,[V(s*.72,.62,.12),V(s*.72,.60,-.30),V(s*.72,.06,-.28)],.07,wal(rng),rng)
    for y,r in ((1.78,.07),(.62,.075)): rod(M,(-.76,y,.06),(.76,y,.06),r,r,oak(rng),8,paint=WD)
    B=(REDC,LIN,TEALC*1.1,OCHC,LIN,BLUC*1.1,REDC,LIN)
    for i in range(8): y0,y1=.68+.075*i,.68+.075*(i+1); face(M,[V(-.60,y0,-.005),V(.60,y0,-.005),V(.60,y1,-.005),V(-.60,y1,-.005)],NF,B[i],CL,both=True); [face(M,[V(x-.05,y0+.012,-.008),V(x,y1-.012,-.008),V(x+.05,y0+.012,-.008)],NF,B[(i+3)%8],CL) for x in np.linspace(-.5,.5,6)] if i%2==0 else None
    for i in range(25): x=-.60+1.2*i/24; strip(M,V(x,1.28,.0),V(x,1.76,.03),NF,.010,LIN,CL)
    rod(M,(-.72,1.42,-.03),(.72,1.42,-.03),.022,.022,oak(rng),5,paint=WD); lump(M,(.30,1.30,-.06),V(.12,.025,.03),lambda p,d: OAK[1],rng,0,0.)
    [lump(M,(-.40+.2*i,.13,-.38+.06*(i%2)),.085,lambda p,d: (REDC,OCHC,TEALC,BLUC)[i]*(.9+.25*d[1]),rng,1,.03) for i in range(4)]
def in_stove(M,rng):
    """a tiled cooking stove, a pot on it, a pipe up to where the ceiling would be; back at +Z"""
    n=5; obox(M,(0,.44,.02),(.56,.42,.31),TILEW*.86,paint=TLP); obox(M,(0,.04,.02),(.60,.05,.34),IRONG[0]*1.4,paint=MET); obox(M,(0,.885,.02),(.61,.035,.36),IRONG[0]*1.7,paint=MET)
    for i in range(n):
        for j in range(4):
            x0=-.55+1.1*i/n; y0=.10+.76*j/4
            if 1<=i<=3 and j in (1,2): continue
            c=TILEW if (i+j)%2 else mix(*SEA,.55); face(M,[V(x0+.008,y0+.008,-.297),V(x0+1.1/n-.008,y0+.008,-.297),V(x0+1.1/n-.008,y0+.182,-.297),V(x0+.008,y0+.182,-.297)],NF,c*rng.uniform(.94,1.04),TLP); (disc_(M,(x0+.55/n,y0+.095,-.301),.045,OCHC if (i+j)%2 else TILEW,6) if j!=3 else None)
    obox(M,(0,.475,-.30),(.31,.17,.02),IRONG[0]*1.6,paint=MET); face(M,[V(-.24,.36,-.323),V(.24,.36,-.323),V(.24,.59,-.323),V(-.24,.59,-.323)],NF,[X("#ff7a2a"),X("#ff7a2a"),X("#ffc860"),X("#ffc860")],(0,0),glow=.7); [strip(M,V(x,.35,-.33),V(x,.60,-.33),NF,.022,IRONG[0]*1.6,MET) for x in (-.16,-.08,0,.08,.16)]
    pot(M,(-.22,.92,.0),[(.13,0),(.18,.05),(.18,.17),(.165,.20)],IRONG[1]*.95,10,inside=X("#c8782c")); [rod(M,(-.22+s*.18,1.05,0),(-.22+s*.24,1.07,0),.016,.016,IRONG[1],4,paint=MET) for s in (-1,1)]; rod(M,(-.18,1.0,.05),(-.02,1.32,.10),.013,.013,OAK[1],4,paint=WD)
    pot(M,(.24,.92,-.05),[(.10,0),(.13,.05),(.12,.13),(.05,.17)],X("#b8562c"),8); rod(M,(.24,1.09,-.05),(.24,1.12,-.05),.02,.02,BRASS[1],5,paint=MET); rod(M,(.33,1.0,-.05),(.44,1.07,-.05),.022,.012,X("#b8562c"),5,paint=GL)
    rod(M,(.30,.92,.24),(.30,2.70,.24),.085,.085,IRONG[0]*1.6,8,paint=MET); [rod(M,(.30,y,.24),(.30,y+.05,.24),.10,.10,IRONG[1],8,paint=MET) for y in (1.0,1.75,2.4)]
def in_hearth(M,rng):
    """an open fireplace of fieldstone with a mantel and a fire; back at +Z"""
    cols=(X("#8a7c6c"),X("#c4b496"))
    def blocks(x0,x1,y0,y1,z,nx,ny):
        for j in range(ny):
            for i in range(nx): a,b=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx; y=y0+(y1-y0)*j/ny; o=rng.uniform(0,.05); obox(M,((a+b)/2+rng.uniform(-.01,.01),y+(y1-y0)/ny/2,z-o/2),((b-a)/2-.008,(y1-y0)/ny/2-.008,.10+o/2),mix(*cols,rng.uniform(.1,.95)),paint=STP)
    for s in (-1,1): obox(M,(s*.72,.62,.13),(.28,.62,.24),cols[0]*.6,paint=STP); blocks(min(s*.46,s*.98),max(s*.46,s*.98),0,1.16,-.05,2,5); face(M,[V(s*.45,0,-.12),V(s*.45,0,.34),V(s*.45,.95,.34),V(s*.45,.95,-.12)],V(-s,0,0),cols[0]*.45,STP)
    blocks(-.46,.46,.92,1.16,-.05,3,1); face(M,[V(-.46,0,.33),V(.46,0,.33),V(.46,.95,.33),V(-.46,.95,.33)],NF,X("#3a2a26"),STP); obox(M,(0,.05,-.16),(1.06,.05,.36),mix(*cols,.5),paint=STP); obox(M,(0,1.22,-.02),(1.10,.055,.27),WAL[1]*1.1,paint=WD)
    face(M,[V(-.70,1.275,.0),V(.70,1.275,.0),V(.46,2.75,.12),V(-.46,2.75,.12)],norm(V(0,.08,-1)),[X("#e8d8b4")*.86]*2+[X("#e8d8b4")]*2,PLS); [face(M,[V(s*.70,1.275,.0),V(s*.70,1.275,.36),V(s*.46,2.75,.36),V(s*.46,2.75,.12)],norm(V(s,.16,0)),X("#e8d8b4")*.72,PLS) for s in (-1,1)]
    for a,b in (((-.30,.14,.02),(.28,.17,.14)),((-.26,.17,.18),(.30,.14,.0)),((-.12,.24,.06),(.18,.27,.12))): rod(M,a,b,.055,.05,X("#5a3a28"),6,paint=WD)
    for x,z,h,w in ((-.14,.06,.42,.10),(.02,.10,.58,.12),(.16,.08,.38,.09),(-.04,.0,.30,.08),(.09,.02,.26,.07)):
        for c,k,d in ((X("#ff7a24"),1.,0.),(X("#ffd05a"),.62,-.015)): face(M,[V(x-w*k,.17,z+d),V(x+w*k,.17,z+d),V(x+w*k*.75,.17+h*k*.5,z+d),V(x+.02,.17+h*k,z+d),V(x-w*k*.8,.17+h*k*.45,z+d)],NF,c,(0,0),glow=1.,both=True)
    [lump(M,(x,.12,z),.05,lambda p,d: X("#ff6a2a"),rng,0,.2,glow=.8) for x,z in ((-.22,-.02),(.05,-.05),(.24,.04))]
    candle(M,(-.80,1.275,-.10),.2); jug(M,(.78,1.275,-.06),.95,TEALC); bowl(M,(.42,1.275,-.10),.10,OCHC); rod(M,(-.42,1.275,-.08),(-.42,1.31,-.08),.10,.10,WAL[0],8,paint=WD); lump(M,(-.42,1.40,-.08),.09,lambda p,d: X("#e6d8b0")*(.9+.2*d[1]),rng,1,.12)
    beam(M,[V(.62,.08,-.50),V(.80,.95,-.24)],.035,IRONG[1],rng,paint=MET)
# ---------------- comfort and curiosities
def in_rug(M,rng):
    """a round woven rug in rings"""
    R=((0,.16,OCHC),(.16,.34,REDC*1.1),(.34,.46,LIN),(.46,.76,TEALC*1.05),(.76,.86,OCHC),(.86,1.12,REDC*1.05),(1.12,1.22,LIN)); n=24
    for a,b,c in R: ringf(M,(0,0),a,b,n if a>.1 else 12,[c,c*.93],.018,CL)
    for i in range(12): t=i*TWO/12; f=lambda r,u: V(np.cos(t+u)*r,.022,np.sin(t+u)*r); face(M,[f(.50,0),f(.61,.13),f(.72,0),f(.61,-.13)],up,LIN,CL); face(M,[f(.90,TWO/24-.09),f(1.08,TWO/24),f(.90,TWO/24+.09)],up,OCHC,CL)
    for i in range(48): t=i*TWO/48; strip(M,V(np.cos(t)*1.22,.014,np.sin(t)*1.22),V(np.cos(t)*1.32,.008,np.sin(t)*1.32),up,.05,LIN*(.95 if i%2 else 1.),CL)
def in_rug_long(M,rng):
    """a long rug with bands and diamonds, fringed at both ends (along x)"""
    L,W=1.5,.72; g=lambda x0,x1,z0,z1,y,c: face(M,[V(x0,y,z0),V(x1,y,z0),V(x1,y,z1),V(x0,y,z1)],up,c,CL)
    g(-L,L,-W,W,.012,BLUC*1.05); g(-L+.08,L-.08,-W+.08,W-.08,.016,OCHC); g(-L+.13,L-.13,-W+.13,W-.13,.020,REDC*1.02)
    for i in range(5):
        x=-1.08+.54*i; f=lambda r,c,y: face(M,[V(x-r,y,0),V(x,y,-r*1.6),V(x+r,y,0),V(x,y,r*1.6)],up,c,CL); f(.25,LIN,.024); f(.18,TEALC*1.1,.028); f(.09,OCHC,.032)
        if i<4: [face(M,[V(x+.27-.07,.024,s*.50),V(x+.27,.024,s*.34),V(x+.27+.07,.024,s*.50)],up,OCHC,CL) for s in (-1,1)]
    for s in (-1,1): [strip(M,V(s*L,.010,z),V(s*(L+.11),.006,z+.01),up,.04,LIN,CL) for z in np.linspace(-W+.04,W-.04,16)]
def in_plant(M,rng):
    """a big-leaved plant in a glazed pot"""
    pot(M,(0,0,0),[(.15,0),(.24,.12),(.25,.26),(.20,.34),(.23,.38)],X("#3a78a4"),10,inside=X("#4a3426")); [disc_(M,(np.cos(a)*.0,0,0),0.001,OCHC,3) for a in ()]
    for i in range(11):
        a=i*2.4; r=.16+.30*(i/11)**.6; h=.62+.75*(1-i/11)+rng.uniform(-.05,.05); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); b=V(0,.36,0)+d*.05; t=V(0,h,0)+d*r; rod(M,b,t,.014,.010,GRNC*.8,4,paint=WD)
        L=.34*rng.uniform(.8,1.15); w=.13; dn=norm(d*.9+V(0,-.35-.3*i/11,0)); m=t+dn*L*.45; e=t+dn*L; q=X("#4f8a4a")*rng.uniform(.85,1.2); nn=norm(np.cross(s,dn)); nn=nn if nn[1]>0 else -nn
        for g in (-1,1): face(M,[t,m+s*g*w+V(0,.03,0),e],norm(nn+s*g*.35),[q*.8,q*1.1,q],PLS,both=True)
def in_tank(M,rng):
    """a glass tank in a bronze frame: weed, stones and three small fish"""
    obox(M,(0,.30,0),(.72,.30,.30),WAL[1],paint=WD); [obox(M,(s*.34,.31,-.305),(.29,.22,.012),mix(*OAK,.6),paint=WD) for s in (-1,1)]; obox(M,(0,.62,0),(.76,.03,.34),BRASS[0]*1.1,paint=MET); w=X("#58b8c8"); y0,y1=.65,1.22
    face(M,[V(-.68,y0,.27),V(.68,y0,.27),V(.68,y1,.27),V(-.68,y1,.27)],NF,[w*.55,w*.55,w*1.15,w*1.15],(0,0),glow=.18); face(M,[V(-.68,y0+.02,-.27),V(.68,y0+.02,-.27),V(.68,y0+.05,.27),V(-.68,y0+.05,.27)],up,X("#e8d49a"),STP)
    for s in (-1,1): face(M,[V(s*.68,y0,-.27),V(s*.68,y0,.27),V(s*.68,y1,.27),V(s*.68,y1,-.27)],V(-s,0,0),[w*.6,w*.6,w*1.05,w*1.05],(0,0),glow=.12); face(M,[V(s*.685,y0,-.27),V(s*.685,y0,.27),V(s*.685,y1,.27),V(s*.685,y1,-.27)],V(s,0,0),[w*.5,w*.5,w*.95,w*.95],(0,0),glow=.1)
    for x in (-.70,.70): [obox(M,(x,(y0+y1)/2,z),(.022,(y1-y0)/2,.022),BRASS[1],paint=MET) for z in (-.29,.29)]
    for a,b in (((-.70,-.29),(.70,-.29)),((-.70,.29),(.70,.29)),((-.70,-.29),(-.70,.29)),((.70,-.29),(.70,.29))): rod(M,(a[0],y1,a[1]),(b[0],y1,b[1]),.024,.024,BRASS[1],5,paint=MET)
    for x,h,z in ((-.52,.44,.1),(-.44,.34,.0),(-.36,.40,.14),(.46,.42,.1),(.55,.30,.02),(.10,.22,.16)): P=[V(x+.03*np.sin(q*5+x*9),y0+.04+h*q,z) for q in np.linspace(0,1,5)]; [strip(M,a,b,NF,.05*(1-.17*i),X("#5aa860")*(.75+.12*i),PLS) for i,(a,b) in enumerate(zip(P,P[1:]))]
    [lump(M,(x,y0+.08,z),r,lambda p,d: X("#a89a88")*(.9+.2*d[1]),rng,0,.15) for x,z,r in ((-.12,.12,.09),(.02,.05,.06),(.28,.12,.10))]
    for x,y,z,c,s in ((-.18,.98,-.05,"#ff8a3a",1),(.22,1.05,.05,"#f0d050",-1),(.05,.86,-.12,"#e85a7a",1)): lump(M,(x,y,z),V(.075,.045,.025),lambda p,d: X(c)*(.95+.2*d[1]),rng,1,0.); face(M,[V(x-s*.06,y,z),V(x-s*.13,y+.045,z),V(x-s*.11,y,z),V(x-s*.13,y-.045,z)],NF,X(c)*.85,PNT_,both=True); disc_(M,(x+s*.045,y+.01,z-.026),.010,SOOT,5)
def in_globe(M,rng):
    """the sky in brass rings about a small painted world"""
    [beam(M,[V(np.cos(a)*.34,0,np.sin(a)*.34),V(np.cos(a)*.12,.30,np.sin(a)*.12),V(np.cos(a)*.05,.52,np.sin(a)*.05)],.05,WAL[1],rng) for a in (.5,.5+TWO/3,.5+TWO*2/3)]; rod(M,(0,.48,0),(0,.62,0),.06,.03,BRASS[0]*1.2,7,paint=MET); c=V(0,1.08,0)
    lump(M,c,.20,lambda p,d: mix(X("#3a8ab8"),X("#7ab868"),float(np.sin(d[0]*4+1)*np.cos(d[2]*5)+.4*d[1]>.25)),rng,2,.0)
    for R,ax,col in ((.42,(0,.25,1),BRASS[1]),(.38,(1,.4,.1),BRASS[0]*1.3),(.46,(.2,1,.15),BRASS[1]*.95)):
        ax=norm(V(*ax)); u=norm(np.cross(ax,V(.3,.2,.9))); w=np.cross(ax,u); n=20
        for i in range(n): a,b=i*TWO/n,(i+1)*TWO/n; f=lambda t,r,h: c+(u*np.cos(t)+w*np.sin(t))*r+ax*h; m=(a+b)/2; o=u*np.cos(m)+w*np.sin(m); face(M,[f(a,R,-.018),f(b,R,-.018),f(b,R,.018),f(a,R,.018)],o,col,MET); face(M,[f(a,R-.012,-.018),f(b,R-.012,-.018),f(b,R-.012,.018),f(a,R-.012,.018)],-o,col*.7,MET); face(M,[f(a,R-.012,.018),f(b,R-.012,.018),f(b,R,.018),f(a,R,.018)],ax,col*1.1,MET); face(M,[f(a,R-.012,-.018),f(b,R-.012,-.018),f(b,R,-.018),f(a,R,-.018)],-ax,col*.9,MET)
    lump(M,c+V(.36,.18,-.12),.045,lambda p,d: X("#ffd870"),rng,1,0.); lump(M,c+V(-.30,-.10,.28),.032,lambda p,d: X("#e8e8f0"),rng,1,0.)
def in_lamp(M,rng):
    """a standing lamp with a paper shade"""
    rod(M,(0,0,0),(0,.04,0),.17,.15,WAL[0]*1.1,9,paint=WD); rod(M,(0,.04,0),(0,1.32,0),.022,.018,WAL[1],6,paint=WD); prof=((1.28,.10),(1.38,.20),(1.62,.22),(1.76,.13)); n=10
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(n): a,b=i*TWO/n,(i+1)*TWO/n; m=(a+b)/2; face(M,[V(np.cos(t)*r,y,np.sin(t)*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos(m),(r0-r1)*.8,np.sin(m))),X("#ffdc98") if i%2 else X("#ffd080"),(0,0),glow=.62)
    for y,r in ((1.28,.105),(1.76,.135)): rod(M,(0,y-.012,0),(0,y+.012,0),r,r,WAL[1],10,paint=WD)
def in_screen(M,rng):
    """a folding screen with painted waves and birds"""
    for i in range(3):
        x0=-.84+.56*i; z0,z1=((0,.16),(.16,0),(0,.16))[i]; a,b=V(x0,0,z0),V(x0+.56,0,z1); u=norm(b-a); nn=norm(V(u[2],0,-u[0])); nn=nn if nn[2]<0 else -nn; at=lambda s,y,o=.0: a+u*s+V(0,y,0)+nn*o
        for o,sg in ((.012,1),(-.012,-1)): face(M,[at(.03,.10,o),at(.53,.10,o),at(.53,1.68,o),at(.03,1.68,o)],nn*sg,[X("#a8d0cc"),X("#a8d0cc"),PAPER,PAPER],PLS)
        for s in (.02,.54): rod(M,at(s,0),at(s,1.76),.024,.02,WAL[0]*1.2,5,paint=WD)
        for y in (.09,1.70): rod(M,at(.02,y),at(.54,y),.02,.02,WAL[0]*1.2,5,paint=WD)
        for j in range(3): [face(M,[at(.04+.16*k,.14+.13*j,.016+.002*j),at(.20+.16*k,.14+.13*j,.016+.002*j),at(.19+.16*k,.24+.13*j,.016+.002*j),at(.12+.16*k,.31+.13*j,.016+.002*j),at(.06+.16*k,.24+.13*j,.016+.002*j)],nn,mix(*SEA,(.2,.55,.9)[j])*(1. if k%2 else 1.08),PLS) for k in range(3)]
        for k in range(2): s,y=.18+.2*k,1.10+.22*((k+i)%2); [face(M,[at(s,y,.018),at(s+g*.10,y+.05,.018),at(s+g*.03,y+.035,.018)],nn,SOOT*1.4,PLS) for g in (-1,1)]
    
def in_perch(M,rng):
    """a perch for a winged companion, with a bowl of seed"""
    rod(M,(0,0,0),(0,.05,0),.24,.20,WAL[0]*1.1,9,paint=WD); rod(M,(0,.05,0),(0,1.10,0),.035,.03,OAK[0],6,paint=WD); limb(M,[V(-.42,1.08,.02),V(-.1,1.13,0),V(.2,1.12,.02),V(.46,1.18,-.03)],[.035,.045,.042,.028],lambda p,n: mix(*OAK,.5+.4*n[1]),7); bowl(M,(.0,.62,-.14),.10,BRASS[1],X("#c8a050")); rod(M,(0,.64,0),(0,.64,-.12),.012,.012,IRONG[1],4,paint=MET)
    rope(M,[(-.30,1.08,0),(-.30,.86,0)],.008,HEMP); lump(M,(-.30,.83,0),.04,lambda p,d: REDC*1.1,rng,0,0.); [face(M,[V(x,.06,z),V(x+.05,.055,z+.02),V(x+.13,.06,z+.07),V(x+.05,.065,z+.05)],up,c,CL) for x,z,c in ((.05,-.30,TEALC*1.3),(-.24,.18,LIN))]
def in_tub(M,rng):
    """a bathing tub, full and foaming"""
    n=14; cols=OAK
    for i in range(n):
        a,b=i*TWO/n,(i+1)*TWO/n; m=(a+b)/2; f=lambda t,r,y: V(np.cos(t)*r*1.25,y,np.sin(t)*r*.85); c=mix(*cols,rng.uniform(.3,.9)); o=V(np.cos(m),.1,np.sin(m)); face(M,[f(a,.52,0),f(b,.52,0),f(b,.62,.62),f(a,.62,.62)],o,c,WD); face(M,[f(a,.56,.40),f(b,.56,.40),f(b,.58,.62),f(a,.58,.62)],-o,c*.7,WD); face(M,[f(a,.58,.62),f(b,.58,.62),f(b,.62,.62),f(a,.62,.62)],up,c*1.15,WD)
        for y in (.12,.50): r=.52+.10*y/.62+.008; face(M,[f(a,r,y),f(b,r,y),f(b,r+.006,y+.05),f(a,r+.006,y+.05)],o,BRASS[0],MET)
    face(M,[V(np.cos(i*TWO/n)*.57*1.25,.50,np.sin(i*TWO/n)*.57*.85) for i in range(n)],up,X("#7ac8cc"),GL,glow=.08); [lump(M,(x,.51,z),V(r,r*.55,r),lambda p,d: X("#f8fafa"),rng,0,.08) for x,z,r in ((-.35,.10,.13),(-.22,-.14,.10),(-.42,-.05,.09),(.30,.18,.11),(.42,.05,.08),(-.10,.22,.07))]
    [face(M,[V(.62,.66,-.18),V(.72,.66,-.16),V(.74,.34,-.14),V(.66,.34,-.18)],V(1,.1,-.2),REDC*1.1,CL,both=True)]; obox(M,(-.95,.14,-.25),(.20,.02,.16),oak(rng),paint=WD); [obox(M,(-.95+s*.15,.06,-.25),(.02,.06,.14),oak(rng),paint=WD) for s in (-1,1)]
def in_stairs(M,rng):
    """steps up along a wall to a landing with a door: the rooms above are private; the wall is at +Z, one climbs towards +X"""
    k=9; w=.42
    for i in range(k): x=-1.5+.26*i; y=.22*(i+1); obox(M,(x+.13,y-.03,0),(.145,.03,w),oak(rng),paint=WD); face(M,[V(x,y-.22,-w),V(x,y-.22,w),V(x,y,w),V(x,y,-w)],V(-1,0,0),wal(rng)*.8,WD); face(M,[V(x,0,-w+.01),V(x+.26,0,-w+.01),V(x+.26,y-.05,-w+.01),V(x,y-.05,-w+.01)],NF,mix(*OAK,.2+.5*((i%2))),WD)
    H=.22*k; obox(M,(1.19,H-.04,0),(.36,.04,w),oak(rng),paint=WD); face(M,[V(.84,0,-w+.01),V(1.55,0,-w+.01),V(1.55,H-.06,-w+.01),V(.84,H-.06,-w+.01)],NF,mix(*OAK,.35),WD); face(M,[V(1.55,0,-w),V(1.55,0,w),V(1.55,H,w),V(1.55,H,-w)],V(1,0,0),wal(rng)*.8,WD)
    for i in (0,3,6,8): x=-1.37+.26*i; y=.22*(i+1); rod(M,(x,y,-w+.04),(x,y+.82,-w+.04),.03,.025,wal(rng),5,paint=WD)
    beam(M,[V(-1.40,1.06,-w+.04),V(.72,2.82,-w+.04)],.07,WAL[1]*1.1,rng); beam(M,[V(.72,2.80,-w+.04),V(1.52,2.80,-w+.04)],.07,WAL[1]*1.1,rng); [rod(M,(x,H,-w+.04),(x,H+.82,-w+.04),.03,.025,wal(rng),5,paint=WD) for x in (1.1,1.5)]
    face(M,[V(-.10,1.04,-w-.01),V(.40,1.04,-w-.01),V(.40,.12,-w-.01),V(-.10,.12,-w-.01)],NF,WAL[0]*.9,WD); disc_(M,(.32,.6,-w-.02),.03,BRASS[1],6)
# ---------------- on the walls (z=0 is the wall)
def picture(M,x,y,w,h,col,fr=.05,ground=PAPER):
    face(M,[V(x-w,y-h,-.03),V(x+w,y-h,-.03),V(x+w,y+h,-.03),V(x-w,y+h,-.03)],NF,ground,PLS)
    for s in (-1,1): obox(M,(x+s*(w+fr*.4),y,-.03),(fr*.5,h+fr*.9,.03),col,paint=WD); obox(M,(x,y+s*(h+fr*.4),-.032),(w,fr*.5,.03),col*1.08,paint=WD)
def in_wall_map(M,rng):
    """a chart of the island in a frame"""
    picture(M,0,1.62,.62,.44,WAL[1],ground=X("#b8d4cc")); L=[(np.cos(a)*(.40+.07*np.sin(a*3+1)+.04*np.sin(a*7)),1.62+np.sin(a)*(.30+.04*np.sin(a*5))) for a in np.arange(20)*TWO/20]; C=("#8fb868","#d8bc70","#6a9a5a","#c8d4e0","#b86a50","#8a8aa0")
    for i in range(20): a,b=L[i],L[(i+1)%20]; face(M,[V(0,1.62,-.035),V(a[0],a[1],-.035),V(b[0],b[1],-.035)],NF,X(C[i*6//20]),PLS)
    disc_(M,(0,1.62,-.038),.12,X("#a0c070"),9); [disc_(M,(x,y,-.041),.022,REDC,6) for x,y in ((0,1.62),(.18,1.48),(-.2,1.70),(.08,1.40),(.22,1.74))]; strip(M,V(0,1.62,-.04),V(.18,1.48,-.04),NF,.010,SOOT,PLS); strip(M,V(0,1.62,-.04),V(-.2,1.70,-.04),NF,.010,SOOT,PLS)
def in_wall_shelf(M,rng):
    """a short shelf with cups on hooks"""
    obox(M,(0,1.52,-.12),(.55,.022,.12),oak(rng),paint=WD); [beam(M,[V(x,1.50,-.19),V(x,1.30,-.02)],.035,wal(rng),rng) for x in (-.42,.42)]; goods(M,rng,-.52,.52,1.542,-.12,.30); [mug(M,(x,1.36,-.17),c) for x,c in ((-.24,TILEW),(-.02,REDC*1.1),(.20,TEALC*1.2))]
def in_wall_picture(M,rng):
    """a painted beast leaping over the sea"""
    picture(M,0,1.60,.46,.34,BRASS[0]*1.2,.07,X("#f0c890")); [face(M,[V(x,y0,-.034-.001*k),V(x+.46,y0,-.034-.001*k),V(x+.46,y0+.13,-.034-.001*k),V(x+.23,y0+.19,-.034-.001*k),V(x,y0+.12,-.034-.001*k)],NF,mix(*SEA,.2+.3*k),PLS) for k,(x,y0) in enumerate(((-.46,1.30),(.0,1.27),(-.46,1.26)))]; disc_(M,(.24,1.76,-.034),.09,X("#fff0c0"),10)
    B=[(-.30,1.52),(-.18,1.66),(.0,1.74),(.14,1.70),(.24,1.60),(.16,1.62),(.02,1.63),(-.14,1.56)]; face(M,[V(x,y,-.039) for x,y in B[:4]+B[5:]],NF,PLUM*.9,PLS); face(M,[V(.12,1.70,-.039),V(.24,1.60,-.039),V(.16,1.62,-.039)],NF,PLUM*.9,PLS); face(M,[V(-.30,1.52,-.039),V(-.38,1.60,-.039),V(-.25,1.57,-.039)],NF,PLUM*.9,PLS); face(M,[V(-.02,1.72,-.040),V(-.08,1.84,-.040),V(.05,1.73,-.040)],NF,REDC,PLS)
def in_wall_tools(M,rng):
    """a board with tools on pegs, each in its own outline"""
    face(M,[V(-.70,1.15,-.02),V(.70,1.15,-.02),V(.70,2.0,-.02),V(-.70,2.0,-.02)],NF,OAK[1]*.95,WD); [obox(M,(0,y,-.02),(.74,.03,.03),WAL[1],paint=WD) for y in (1.13,2.02)]; [obox(M,(s*.72,1.57,-.02),(.03,.47,.03),WAL[1],paint=WD) for s in (-1,1)]
    for x,L,h,c in ((-.52,.44,(.10,.05),IRONG[1]),(-.26,.50,(.045,.10),IRONG[1]*1.2),(.02,.40,(.03,.14),IRONG[1]*1.1),(.27,.46,(.12,.035),IRONG[1])): rod(M,(x,1.88-L,-.05),(x,1.86,-.05),.018,.016,OAK[0]*1.2,5,paint=WD); obox(M,(x,1.88,-.05),(h[0],h[1],.022),c,paint=MET)
    for i in range(10): a,b=i*TWO/10,(i+1)*TWO/10; strip(M,V(.54+np.cos(a)*.11,1.66+np.sin(a)*.17,-.04),V(.54+np.cos(b)*.11,1.66+np.sin(b)*.17,-.04),NF,.035,HEMP,CL)
def in_wall_cloth(M,rng):
    """a woven hanging with a sun and mountains"""
    rod(M,(-.62,2.05,-.05),(.62,2.05,-.05),.022,.022,WAL[1],5,paint=WD); W=.54; band=lambda y0,y1,c: face(M,[V(-W,y0,-.035),V(W,y0,-.035),V(W,y1,-.035),V(-W,y1,-.035)],NF,c,CL)
    for y0,y1,c in ((.95,1.05,REDC),(1.05,1.12,OCHC),(1.12,1.86,X("#f0d8a8")),(1.86,1.93,OCHC),(1.93,2.04,REDC)): band(y0,y1,c)
    disc_(M,(0,1.58,-.038),.17,OCHC,12); [face(M,[V(np.cos(a-.1)*.20,1.58+np.sin(a-.1)*.20,-.038),V(np.cos(a+.1)*.20,1.58+np.sin(a+.1)*.20,-.038),V(np.cos(a)*.28,1.58+np.sin(a)*.28,-.038)],NF,REDC*1.1,CL) for a in np.arange(12)*TWO/12]
    for x,h,w,c in ((-.30,.34,.24,TEALC),(.28,.40,.26,BLUC),(0,.24,.22,TEALC*1.25)): face(M,[V(x-w,1.13,-.041),V(x+w,1.13,-.041),V(x,1.13+h,-.041)],NF,c,CL); face(M,[V(x-w*.28,1.13+h*.72,-.043),V(x+w*.28,1.13+h*.72,-.043),V(x,1.13+h,-.043)],NF,LIN,CL)
    [strip(M,V(x,.95,-.035),V(x,.84,-.035),NF,.035,(REDC,OCHC)[i%2],CL) for i,x in enumerate(np.linspace(-W+.03,W-.03,12))]
def in_wall_nets(M,rng):
    """a fishing net with floats and a painted oar"""
    P=[[V(-.65+1.3*i/6,2.0-.16*np.sin(np.pi*i/6)-.13*j*(1-.05*abs(i-3)),-.03) for i in range(7)] for j in range(6)]
    for j in range(5):
        for i in range(6): strip(M,P[j][i],P[j+1][i+1],NF,.012,HEMP,CL); strip(M,P[j][i+1],P[j+1][i],NF,.012,HEMP,CL)
    for i in range(7): lump(M,P[0][i]-V(0,0,.03),.055,lambda p,d: (CORAL,LIN,TEALC*1.2)[i%3]*(.9+.2*d[1]),rng,0,0.)
    rod(M,(-.55,1.08,-.07),(.35,1.92,-.07),.02,.02,OAK[1],5,paint=WD); face(M,[V(.32,1.96,-.075),V(.40,1.88,-.075),V(.66,2.10,-.075),V(.56,2.22,-.075)],NF,CORAL,PNT_,both=True)
NAMES=tuple(n for n in list(globals()) if n.startswith("in_") and callable(globals()[n])); STAND=()
