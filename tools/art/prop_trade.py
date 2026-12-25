"""The second set for the rooms: what people work, play and cook with. Same rules as prop_inside: fronts face -Z, y=0 is the
floor, the back stands at the z given in tools/world/kinds_room.json, in_wall_* have their back at z=0."""
from prop_inside import *
from prop_inside import PNT_
from prop_salt import basket_
from prop_cindertown import EMB, BP
CLAY=X("#b8683e"); BREAD=(X("#a8642c"),X("#e8b468")); STONE=(X("#8a8078"),X("#c8bca8")); IRON_=X("#4a4a54")
ring=lambda n,r,y,c=(0,0): [V(c[0]+np.cos(i*TWO/n)*r,y,c[1]+np.sin(i*TWO/n)*r) for i in range(n)]
def turn_(M,p,prof,col,n=10,paint=PLS,glow=0.):
    """a turned thing from bottom to top: prof is [(radius, height)]"""
    p=V(*p); [rod(M,p+V(0,a[1],0),p+V(0,b[1],0),a[0],b[0],col(i) if callable(col) else col,n,paint=paint,cap=i==len(prof)-2,glow=glow) for i,(a,b) in enumerate(zip(prof,prof[1:]))]
def flame(M,p,s=1.): p=V(*p); rod(M,p,p+V(0,.09*s,0),.022*s,.003,X("#ffc24a"),5,paint=(0,0),cap=False,glow=1.)
def bunch(M,rng,p,L,cols,n=9,spread=.13):
    """herbs or flowers tied and hung head down from p"""
    p=V(*p); rod(M,p+V(0,.02,0),p-V(0,.05,0),.022,.028,HEMP,5,paint=CL)
    for i in range(n):
        a=i*2.4+rng.uniform(-.3,.3); r=spread*(.35+.65*((i%3)/2)); d=V(np.cos(a)*r,-L*rng.uniform(.72,1.),np.sin(a)*r*.7); c=X(cols[i%len(cols)])*rng.uniform(.85,1.12); s=norm(np.cross(d,V(0,0,1)))*L*.13
        face(M,[p,p+d*.55-s,p+d,p+d*.55+s],norm(V(np.cos(a),.15,np.sin(a)-.4)),[c*.62,c*.95,c*1.12,c*.95],CL,both=True)

# ---------------- trades
def in_wheel(M,rng):
    """a potter's wheel with a pot half pulled up, a kick wheel below, a bowl of slip"""
    c=lambda: mix(*OAK,rng.uniform(.3,.8)); y=.62
    for x in (-.55,.55):
        for z in (-.38,.38): leg(M,(x,0,z),(x*.94,y+.12,z*.94),.05,c())
    for z in (-.38,.38): beam(M,[V(-.56,.70,z),V(.56,.70,z)],.075,c(),rng)
    for x in (-.55,.55): beam(M,[V(x,.70,-.4),V(x,.70,.4)],.075,c(),rng)
    top_(M,rng,-.40,0,.17,.40,.76,.05,OAK,3,"z"); turn_(M,(.10,0,0),((.05,0),(.05,.10),(.40,.105),(.40,.17),(.05,.175),(.05,.70),(.27,.705),(.27,.745)),lambda i: STONE[1]*.9 if i in (1,2,3) else mix(*WAL,.6),14,WD)
    turn_(M,(.10,.745,0),((.13,0),(.165,.05),(.185,.13),(.15,.21),(.105,.26),(.125,.30)),lambda i: CLAY*(1.02 if i%2 else .92),12,GL); rod(M,(.10,1.045,0),(.10,1.0,0),.105,.09,CLAY*.45,12,paint=PLS,cap=False)
    bowl(M,(-.42,.76,-.18),.10,TILEW,CLAY*.8); [pot(M,(-.42,.76,.15),[(r,h) for r,h in ((.05,0),(.075,.05),(.05,.12),(.06,.15))],CLAY*1.1,8,inside=CLAY*.4)]; lump(M,(-.33,.79,-.02),.06,lambda p,d: CLAY*(.85+.25*d[1]),rng,0,.15)
    obox(M,(0,.44,-.52),(.36,.03,.14),c(),paint=WD); [leg(M,(s*.30,0,-.60),(s*.28,.42,-.55),.035,c()) for s in (-1,1)]; [leg(M,(s*.30,0,-.44),(s*.28,.42,-.49),.035,c()) for s in (-1,1)]
def in_easel(M,rng):
    """a painting still wet: a beast on a hill, and a jar of brushes on a stool"""
    c=lambda: mix(*OAK,rng.uniform(.35,.85)); [beam(M,[V(s*.42,0,-.12),V(s*.06,1.86,.12)],.05,c(),rng) for s in (-1,1)]; beam(M,[V(0,0,.62),V(0,1.80,.14)],.05,c(),rng); beam(M,[V(-.46,.74,-.10),V(.46,.74,-.10)],.07,c(),rng)
    tilt=lambda x,y,k=0.: V(x,.78+y,-.10+.11*y/.8-k); obox(M,(0,1.17,-.035),(.46,.40,.018),LIN,pitch=-.13,paint=CL)
    sheet=[(-.42,.05),(.42,.05),(.42,.77),(-.42,.77)]; nn=norm(V(0,.13,-1)); face(M,[tilt(x,y,.022) for x,y in sheet],nn,[X("#f4d8a0"),X("#f4d8a0"),X("#8ac0d0"),X("#8ac0d0")],PLS)
    face(M,[tilt(x,y,.026) for x,y in ((-.42,.05),(.42,.05),(.42,.22),(.12,.36),(-.18,.30),(-.42,.20))],nn,GRNC*1.25,PLS); d=lambda P,col,k=.030: face(M,[tilt(x,y,k) for x,y in P],nn,X(col),PLS)
    d(((-.16,.32),(.10,.35),(.16,.46),(.06,.54),(-.10,.52),(-.18,.44)),"#c8643c"); d(((.10,.50),(.18,.46),(.27,.56),(.22,.64),(.13,.62)),"#d87848",.032); [d(((x,.24),(x+.045,.24),(x+.05,.36),(x-.005,.36)),"#a84e30",.029) for x in (-.13,-.05,.05,.11)]; d(((-.17,.44),(-.30,.52),(-.33,.62),(-.24,.56),(-.15,.50)),"#d87848",.029); d(((.17,.63),(.15,.74),(.21,.65)),"#8a3e2a",.033); d(((.215,.575),(.235,.575),(.235,.60),(.215,.60)),"#2a1c1c",.036)
    [obox(M,tilt(0,y,.02),(.455,.018,.03),OAK[1]*.8,pitch=-.13,paint=WD) for y in (.03,.79)]; rod(M,(.62,0,-.05),(.62,.44,-.05),.12,.15,mix(*WAL,.6),8,paint=WD); jug(M,(.62,.44,-.05),.7,TILEW); [rod(M,(.62,.58,-.05),(.62+np.cos(a)*.07,.84+.03*i,-.05+np.sin(a)*.06),.008,.012,OAK[1],4,paint=WD) for i,a in enumerate((.3,2.2,4.1))]; [lump(M,(.62+np.cos(a)*.07,.86+.03*i,-.05+np.sin(a)*.06),(.016,.03,.016),lambda p,q: (REDC,BLUC*1.3,OCHC)[i],rng,0,0.) for i,a in enumerate((.3,2.2,4.1))]
def in_anvil(M,rng):
    """an anvil on its stump, the hammer laid down, tongs and a quenching bucket"""
    rod(M,(0,0,0),(0,.48,0),.33,.29,mix(*WAL,.55),10,paint=WD); round_top(M,(0,.485,0),.29,.02,mix(*OAK,.6),10); [strip(M,V(np.cos(a)*.315,y,np.sin(a)*.315),V(np.cos(a+.63)*.315,y,np.sin(a+.63)*.315),V(np.cos(a+.3),0,np.sin(a+.3)),.05,IRON_,MET) for a in np.arange(10)*TWO/10 for y in (.12,.38)]
    S=IRONG[1]*.95; obox(M,(0,.53,0),(.17,.045,.12),S*.8,paint=MET); obox(M,(0,.62,0),(.09,.06,.08),S*.7,paint=MET); obox(M,(.02,.73,0),(.25,.065,.11),S,paint=MET); face(M,[V(-.23,.795,-.10),V(.27,.795,-.10),V(.27,.795,.10),V(-.23,.795,.10)],up,S*1.35,MET); rod(M,(-.22,.735,0),(-.50,.765,0),.085,.015,S*1.05,7,paint=MET); obox(M,(.31,.76,0),(.06,.03,.08),S,paint=MET)
    rod(M,(.02,.82,-.13),(.18,.82,.16),.018,.018,OAK[1],5,paint=WD); obox(M,(.01,.83,-.15),(.045,.045,.085),IRON_*1.1,yaw=1.07,paint=MET)
    pot(M,(.56,0,-.10),[(.13,0),(.17,.30)],mix(*OAK,.45),9,inside=SEA[0]); face(M,ring(9,.155,.25,(.56,-.10)),up,mix(*SEA,.4),GL); [rod(M,(.56+np.cos(q)*.165,.30,-.10+np.sin(q)*.165),(.56+np.cos(q)*.05,.62,-.10+np.sin(q)*.2),.012,.012,IRON_,4,paint=MET) for q in (.5,.8)]
def in_herbs(M,rng):
    """a drying frame hung with herbs and flowers, a mortar on the shelf"""
    c=lambda: mix(*OAK,rng.uniform(.25,.75))
    for x in (-.82,.82): [beam(M,[V(x,0,z),V(x,1.92,z*.2)],.06,c(),rng) for z in (-.24,.24)]
    for y,z in ((1.90,0),(1.42,-.10)): rod(M,(-.90,y,z),(.90,y,z),.022,.022,c(),5,paint=WD)
    H=(("#4a6a30","#8a9a4a","#b0b060"),("#6a4a80","#9a6ab0","#c89ad0"),("#8a5a20","#d8a02a","#f0c84a"),("#a83a30","#d8604a","#6a7a40"),("#5a7a6a","#8ab0a0","#c0d4b8"))
    [bunch(M,rng,(-.68+.34*i,1.88,0),.36,H[i%5]) for i in range(5)]; [bunch(M,rng,(-.50+.33*i,1.40,-.10),.34,H[(i+2)%5]) for i in range(4)]
    top_(M,rng,0,0,.80,.20,.62,.045,OAK,3); [beam(M,[V(x,.60,-.18),V(x,.60,.18)],.05,c(),rng) for x in (-.80,.80)]
    turn_(M,(-.40,.62,-.02),((.06,0),(.09,.04),(.12,.14)),STONE[1],9); rod(M,(-.40,.72,-.02),(-.30,.90,.04),.022,.030,STONE[0],6,paint=PLS); [jug(M,(x,.62,.03),s,k) for x,s,k in ((.02,.62,TEALC*1.2),(.24,.75,OCHC),(.50,.6,PLUM*1.2))]; basket_(M,rng,(.32,0,-.02),.24,.24); [lump(M,(.32+np.cos(a)*.10,.24,-.02+np.sin(a)*.10),.09,lambda p,d: GRNC*(.8+.4*d[1]),rng,0,.3) for a in (0,2,4)]
def in_fishrack(M,rng):
    """a rack of smoked fish over a tray, a barrel of salt"""
    c=lambda: GREY[1]*rng.uniform(.8,1.); 
    for x in (-.72,.72): [beam(M,[V(x,0,z),V(x,1.62,0)],.055,c(),rng) for z in (-.30,.30)]
    for y,z in ((1.60,0),(1.12,-.10)):
        rod(M,(-.82,y,z),(.82,y,z),.022,.022,c(),5,paint=WD)
        for i in range(6):
            x=-.56+i*.22+(.05 if y<1.5 else 0); L=rng.uniform(.30,.38); k=mix(X("#5c7484"),X("#d08a44"),rng.uniform(.2,.95)); o=V(x,y-.03,z); P=[(0,0),(.06,-.05),(.025,-.09),(.10,-.18),(.065,-L+.06),(0,-L),(-.065,-L+.06),(-.10,-.18),(-.025,-.09),(-.06,-.05)]
            for h,q in (((0,1,2,3,4,5),1.10),((5,6,7,8,9,0),.84)): face(M,[o+V(P[j][0]*.9,P[j][1],.012*(1 if j in (3,7) else 0)) for j in h],NF,k*q,PLS,both=True)
    obox(M,(0,.07,0),(.60,.03,.24),OAK[0],paint=WD); [obox(M,(0,.11,s*.24),(.60,.05,.02),OAK[1]*.9,paint=WD) for s in (-1,1)]; [lump(M,(rng.uniform(-.5,.5),.12,rng.uniform(-.15,.15)),.045,lambda p,d: SOOT*(1+.8*d[1]),rng,0,.3) for i in range(7)]
def in_dyes(M,rng):
    """three vats of dye and the cloth that has just come out of them"""
    C=(REDC*1.05,BLUC*1.15,OCHC)
    for i,x in enumerate((-.62,0,.62)):
        turn=mix(*OAK,.4+.1*i); pot(M,(x,0,-.14),[(.23,0),(.28,.22),(.27,.50)],turn,11,inside=turn*.5); face(M,ring(11,.262,.43,(x,-.14)),up,C[i]*.95,GL); [strip(M,V(x+np.cos(a)*r,y,-.14+np.sin(a)*r),V(x+np.cos(a+.571)*r,y,-.14+np.sin(a+.571)*r),V(np.cos(a+.28),0,np.sin(a+.28)),.035,IRON_,MET) for a in np.arange(11)*TWO/11 for y,r in ((.12,.262),(.40,.282))]
    [beam(M,[V(s*.96,0,.26),V(s*.96,1.86,.30)],.06,mix(*WAL,.6),rng) for s in (-1,1)]; rod(M,(-1.02,1.84,.30),(1.02,1.84,.30),.025,.025,OAK[1],5,paint=WD)
    for i,x in enumerate((-.60,.02,.62)): w=.26; L=(1.0,.82,1.1)[i]; G=[[V(x-w+2*w*u,1.86-L*v,.30+(.045 if v else 0)+.03*np.sin(u*9+i)*v) for u in np.linspace(0,1,6)] for v in (0,.3,.65,1.)]; quilt(M,G,lambda p,q: C[i]*(1.05 if int((p[1]*5))%2 else .92),CL,lambda p: NF); G2=[[q+V(0,0,-.05-.02*k) for q in r] for k,r in enumerate(G)]; quilt(M,G2,lambda p,q: C[i]*(1.12 if q[0]>0 else .96),CL,lambda p: NF)
    rod(M,(.22,.42,-.14),(.40,1.02,-.32),.02,.02,OAK[1],5,paint=WD)
def in_saddles(M,rng):
    """two saddles on a trestle, straps and a brush below"""
    c=lambda: mix(*WAL,rng.uniform(.5,1.)); [beam(M,[V(s*.95,0,z),V(s*.88,.86,0)],.06,c(),rng) for s in (-1,1) for z in (-.32,.32)]; beam(M,[V(-1.0,.88,0),V(1.0,.88,0)],.10,c(),rng); beam(M,[V(-.92,.30,0),V(.92,.30,0)],.05,c(),rng)
    saddle(M,rng,(-.46,.72,0),X("#9a5230")); saddle(M,rng,(.46,.72,0),TEALC*1.05)
    for x,k in ((-.05,REDC),(.05,OCHC)): cloth(M,rng,(x-.06,.92,-.07),(x+.05,.92,-.07),(x+.05,.42,-.09),(x-.05,.40,-.09),k,.02,(0,0,-1),2,3)
    lump(M,(.55,.05,-.30),(.13,.05,.06),lambda p,d: OAK[1]*(.8+.3*d[1]),rng,0,0.); basket_(M,rng,(-.45,0,-.02),.22,.20)
def in_lanterns(M,rng):
    """the lantern maker's rack: paper lamps in five colours, one still bare wire"""
    c=lambda: mix(*WAL,rng.uniform(.4,.9)); [beam(M,[V(s*.92,0,z),V(s*.92,1.98,0)],.06,c(),rng) for s in (-1,1) for z in (-.22,.22)]
    for y in (1.96,1.18): rod(M,(-1.0,y,0),(1.0,y,0),.024,.024,c(),5,paint=WD)
    K=("#ffd070","#ff9a78","#f8ecc8","#8ad0c0","#d8a0d8"); 
    for i,(x,y,r) in enumerate(((-.62,1.62,.17),(-.08,1.55,.21),(.50,1.62,.17),(-.36,.84,.18),(.24,.80,.20))): rod(M,(x,y+r*1.02,0),(x,1.95 if y>1.2 else 1.17,0),.007,.007,HEMP,3,cap=False); paper_lantern(M,rng,(x,y,0),r,X(K[i]),7,0.)
    [strip(M,V(.72+np.cos(a)*.13*np.sin(b),.80+.16*np.cos(b),np.sin(a)*.13*np.sin(b)),V(.72+np.cos(a)*.13*np.sin(b+.6),.80+.16*np.cos(b+.6),np.sin(a)*.13*np.sin(b+.6)),V(np.cos(a),.1,np.sin(a)),.012,BRASS[0],MET) for a in np.arange(6)*TWO/6 for b in (.1,.7,1.3,1.9,2.5)]
    top_(M,rng,0,.0,.90,.22,.34,.04,OAK,3); [rod(M,(-.6+.3*i,.36,.02),(-.6+.3*i+.22,.36,.02),.04,.04,X(K[i])*.95,7,paint=PLS) for i in range(4)]
def in_hats(M,rng):
    """a stand with seven hats, every one for somebody else"""
    rod(M,(0,.04,0),(0,1.90,0),.035,.030,mix(*WAL,.7),7,paint=WD); [beam(M,[V(0,.24,0),V(np.cos(a)*.24,.12,np.sin(a)*.24),V(np.cos(a)*.36,.02,np.sin(a)*.36)],.05,mix(*WAL,.6),rng) for a in np.arange(4)*TWO/4+.4]
    def hat(p,a,col,band,h=.12,r=.21):
        p=V(*p); R=rot(-a)@rot(0,-.35); P=lambda t,rr,y: p+R@V(np.cos(t)*rr,y,np.sin(t)*rr); n=10
        for i in range(n):
            s,t=i*TWO/n,(i+1)*TWO/n; m=(s+t)/2; o=R@V(np.cos(m),.35,np.sin(m)); face(M,[P(s,r*.5,0),P(t,r*.5,0),P(t,r,-.02),P(s,r,-.02)],R@up,col*(.95 if i%2 else 1.04),CL,both=True); face(M,[P(s,r*.5,0),P(t,r*.5,0),P(t,r*.5,.035),P(s,r*.5,.035)],o,band,CL); face(M,[P(s,r*.5,.035),P(t,r*.5,.035),P(t,r*.40,h),P(s,r*.40,h)],o,col*1.02,CL)
        face(M,[P(i*TWO/n,r*.40,h) for i in range(n)],R@up,col*1.12,CL)
    K=((OCHC,REDC),(TEALC*1.1,LIN),(REDC,OCHC),(LIN*.95,BLUC),(PLUM*1.15,OCHC),(GRNC*1.1,X("#6a4630")))
    for i in range(6): a=-np.pi/2+(i-2.5)*1.04; y=1.62 if i%2 else 1.16; d=V(np.cos(a),0,np.sin(a)); beam(M,[V(0,y-.10,0),d*.20+V(0,y,0)],.03,OAK[0],rng); hat(d*.27+V(0,y,0),a,*K[i])
    hat((0,1.92,0),0,X("#d8b878"),REDC,.13,.24)
def in_eggs(M,rng):
    """a warm place for eggs: straw in a lined box, two of them speckled, a lamp to keep the chill off"""
    c=lambda: mix(*OAK,rng.uniform(.35,.85)); [obox(M,(0,.38,s*.30),(.62,.15,.03),c(),paint=WD) for s in (-1,1)]; [obox(M,(s*.60,.38,0),(.03,.15,.30),c(),paint=WD) for s in (-1,1)]; obox(M,(0,.26,0),(.60,.02,.30),OAK[0]*.6,paint=WD); [leg(M,(x,0,z),(x,.30,z),.045,c()) for x in (-.54,.54) for z in (-.25,.25)]
    for i in range(60): a=rng.uniform(0,TWO); r=rng.uniform(0,.95); p=V(np.cos(a)*r*.54,.42+.07*r*r+rng.uniform(0,.03),np.sin(a)*r*.25); d=rot(rng.uniform(0,TWO))@V(.12,rng.uniform(-.02,.05),0); strip(M,p-d,p+d,up,.022,mix(X("#c89a48"),X("#f0d488"),rng.random()),CL)
    face(M,[V(np.cos(a)*.56,.41,np.sin(a)*.27) for a in np.arange(12)*TWO/12],up,X("#a87c38"),CL)
    for x,z,s,k,q in ((-.24,.02,.135,"#e8dcc0","#7a5a88"),(.06,-.05,.12,"#9ad0c4","#2f6a74"),(.30,.06,.11,"#f0b890","#a84a34")): lump(M,(x,.50,z),V(s*.82,s*1.18,s*.82),lambda p,d: mix(X(k),X(q),float(np.sin(p[0]*61+p[1]*47)*np.sin(p[2]*53+p[1]*29)>.45)*.75)*(.86+.2*d[1]),rng,2,0.)
    beam(M,[V(.60,.30,.26),V(.62,1.10,.26),V(.38,1.22,.10)],.035,c(),rng); rod(M,(.30,1.10,.06),(.30,1.20,.06),.13,.05,REDC*1.05,9,paint=MET,cap=True); lump(M,(.30,1.10,.06),.06,lambda p,d: X("#ffd890"),rng,1,0.,glow=.95)
    quilted(M,rng,-.62,-.36,-.30,.30,.545,(TEALC*1.1,LIN,OCHC),2,4,.10)
# ---------------- to cook
def in_oven(M,rng):
    """a round clay oven with bread on the peel and more to come"""
    n=14; prof=((.72,.0),(.74,.42),(.70,.46),(.66,.80),(.50,1.10),(.26,1.28),(.16,1.33)); C=lambda y: mix(X("#c87848"),X("#e8b888"),min(1,y/1.2))
    for i in range(n):
        a,b=i*TWO/n,(i+1)*TWO/n; m=(a+b)/2; mouth=np.cos(m+np.pi/2)>.90
        for (r0,y0),(r1,y1) in zip(prof,prof[1:]):
            if mouth and .44<y0<.9: continue
            face(M,[V(np.cos(a)*r0,y0,np.sin(a)*r0),V(np.cos(b)*r0,y0,np.sin(b)*r0),V(np.cos(b)*r1,y1,np.sin(b)*r1),V(np.cos(a)*r1,y1,np.sin(a)*r1)],V(np.cos(m),.35,np.sin(m)),[C(y0)*.95,C(y0)*.95,C(y1),C(y1)] if y0>.43 else mix(*STONE,.3+.5*((i*7)%5)/5),PLS)
    rod(M,(0,1.30,.06),(0,2.70,.10),.13,.11,mix(*STONE,.5),8,paint=PLS); A=[(-.36,.48),(-.36,.74),(-.24,.94),(0,1.02),(.24,.94),(.36,.74),(.36,.48)]
    for (x0,y0),(x1,y1) in zip(A,A[1:]): beam(M,[V(x0,y0,-.62),V(x1,y1,-.62)],.10,mix(*STONE,.75),rng,paint=PLS)
    face(M,[V(x,y,-.40) for x,y in A],NF,EMB*.35,BP); face(M,[V(-.36,.48,-.62),V(.36,.48,-.62),V(.36,.48,-.30),V(-.36,.48,-.30)],up,EMB*.6,BP,glow=.35); [lump(M,(-.22+.11*i,.54,-.36+.03*(i%2)),.07,lambda p,d: mix(EMB,HOT,.5+.5*d[1]),rng,0,.25,glow=.85) for i in range(5)]; [flame(M,(-.12+.12*i,.58,-.38),2.) for i in range(3)]
    obox(M,(0,.44,-.78),(.46,.035,.16),mix(*STONE,.8),paint=PLS); loaf(M,rng,(-.22,.475,-.80),.3); loaf(M,rng,(.18,.475,-.78),-.2)
    rod(M,(.80,.02,-.30),(.66,1.62,-.22),.022,.022,OAK[1],5,paint=WD); obox(M,(.645,1.76,-.215),(.13,.17,.012),OAK[1]*1.1,paint=WD)
def in_cauldron(M,rng):
    """a pot on a chain over embers in a ring of stones"""
    [lump(M,(np.cos(a)*.50,.07,np.sin(a)*.50),(.13,.10,.12),lambda p,d: mix(*STONE,.4+.4*d[1]),rng,0,.15) for a in np.arange(9)*TWO/9]; [lump(M,(np.cos(a)*.16*(i>0),.07,np.sin(a)*.16*(i>0)),.09,lambda p,d: mix(EMB,HOT,.4+.5*d[1]) if i%2 else SOOT*1.4,rng,0,.25,glow=.8*(i%2)) for i,a in enumerate(np.arange(7)*TWO/6)]; [flame(M,(np.cos(a)*.10,.12,np.sin(a)*.10),2.4) for a in (0,2.1,4.2)]
    [beam(M,[V(np.cos(a)*.66,0,np.sin(a)*.66),V(0,1.62,0)],.045,IRON_*1.15,rng,paint=MET) for a in np.arange(3)*TWO/3+np.pi/6]; rod(M,(0,1.55,0),(0,.95,0),.014,.014,IRON_,4,paint=MET,cap=False)
    pot(M,(0,.36,0),[(.12,0),(.27,.08),(.33,.22),(.29,.36),(.32,.40)],IRON_*1.05,12,inside=IRON_*.5); face(M,ring(12,.285,.70),up,X("#c87a30"),GL); [lump(M,(np.cos(a)*r,.705,np.sin(a)*r),(.055,.025,.05),lambda p,d: X(k),rng,0,.1) for a,r,k in ((.4,.15,"#e8a048"),(2.4,.17,"#7a9a4a"),(4.4,.12,"#d8583c"),(5.5,.19,"#f0dca8"))]
    [rod(M,(s*.31,.72,0),(0,.96,0),.012,.012,IRON_,4,paint=MET,cap=False) for s in (-1,1)]; rod(M,(.12,.70,-.08),(.34,1.12,-.24),.015,.018,OAK[1],5,paint=WD)
def in_sacks(M,rng):
    """open sacks of spice and grain with little scoops"""
    for i,(x,z,s,k) in enumerate(((-.52,.06,1.0,"#e0a030"),(.02,.10,1.1,"#b8482c"),(.56,.04,1.0,"#7a8a3a"),(-.26,-.32,.82,"#f0e0b0"),(.30,-.32,.85,"#8a4a68"))):
        C=X("#d8c094") if i%2 else X("#c8aa78"); pot(M,(x,0,z),[(.20*s,0),(.26*s,.12*s),(.25*s,.32*s),(.20*s,.44*s),(.25*s,.48*s),(.25*s,.42*s)],C,10,inside=C*.6); lump(M,(x,.42*s,z),(.20*s,.09*s,.20*s),lambda p,d: X(k)*(.85+.3*d[1]),rng,1,.05)
        if i%2==0: rod(M,(x+.02,.50*s,z-.05),(x+.14,.62*s,z-.17),.012,.014,OAK[1],4,paint=WD)
def in_kegtable(M,rng):
    """an upended cask, two mugs and a game of stones nobody finished"""
    turn_(M,(0,0,0),((.27,0),(.34,.20),(.355,.42),(.34,.64),(.28,.84)),lambda i: mix(*OAK,.35+.12*(i%2)),12,WD); [turn_(M,(0,y,0),((r,0),(r,.045)),IRON_,12,MET) for y,r in ((.10,.315),(.30,.357),(.56,.357),(.74,.318))]; round_top(M,(0,.88,0),.42,.045,mix(*OAK,.8),12)
    mug(M,(-.24,.88,-.10),TILEW); mug(M,(.22,.88,.18),TEALC*1.2); face(M,[V(x,.884,z) for x,z in ((-.11,-.13),(.17,-.13),(.17,.13),(-.11,.13))],up,X("#e8d4a0"),WD); [obox(M,(-.075+.07*i,.887,-.095+.065*j),(.034,.002,.031),WAL[0],paint=WD) for i in range(4) for j in range(4) if (i+j)%2]; [lump(M,(-.075+.07*i,.905,-.095+.065*j),(.022,.015,.022),lambda p,d: REDC if k else LIN,rng,0,0.) for i,j,k in ((0,0,1),(2,1,0),(1,3,1),(3,2,0),(1,1,0))]
# ---------------- to know, to play, to rest
def in_scope(M,rng):
    """a brass telescope on three legs, pointing up"""
    B=BRASS[0]*1.15; [beam(M,[V(np.cos(a)*.42,0,np.sin(a)*.42),V(0,1.05,0)],.045,mix(*WAL,.7),rng) for a in np.arange(3)*TWO/3+np.pi/2]; rod(M,(0,1.0,0),(0,1.16,0),.05,.05,B,7,paint=MET); d=norm(V(.12,.62,-.78)); o=V(0,1.22,0)
    for s0,s1,r,k in ((-.42,-.05,.045,B),(-.08,.32,.060,B*.9),(.28,.74,.078,X("#7a3a2c")),(.72,.80,.092,B)): rod(M,o+d*s0,o+d*s1,r,r*1.04,k,9,paint=MET if k is not None else WD)
    face(M,[o+d*.803+np.cross(d,V(0,1,0))/np.linalg.norm(np.cross(d,V(0,1,0)))*np.cos(a)*.075+norm(np.cross(np.cross(d,V(0,1,0)),d))*np.sin(a)*.075 for a in np.arange(9)*TWO/9],d,X("#a8e0f0"),GL); rod(M,o-d*.42,o-d*.47,.055,.05,SOOT,8,paint=MET)
def in_maptable(M,rng):
    """the island in relief on a table, with flags where somebody has been"""
    c=lambda: mix(*WAL,rng.uniform(.4,.9)); [leg(M,(x,0,z),(x,.80,z),.055,c()) for x in (-.88,.88) for z in (-.48,.48)]; obox(M,(0,.80,0),(.98,.06,.58),c(),paint=WD); face(M,[V(-.90,.865,-.50),V(.90,.865,-.50),V(.90,.865,.50),V(-.90,.865,.50)],up,mix(*SEA,.55),GL)
    [obox(M,(0,.88,s*.54),(.98,.035,.04),c(),paint=WD) for s in (-1,1)]; [obox(M,(s*.94,.88,0),(.04,.035,.56),c(),paint=WD) for s in (-1,1)]
    nx,nz=15,10; hgt=lambda x,z: max(0,(1-(x/.80)**2-(z/.43)**2+.16*np.sin(x*9+1)*np.cos(z*11)))*.10+.13*np.exp(-((x-.25)**2+(z-.12)**2)/.016)+.09*np.exp(-((x+.30)**2+(z-.18)**2)/.02)+.06*np.exp(-((x-.02)**2+(z+.14)**2)/.03)-.012
    def tint(p,q):
        h=p[1]-.865; return X("#e8d49a") if h<.022 else (X("#e0b060") if p[0]>.38 else X("#7aa84a")) if h<.095 else (X("#8a8478") if h<.165 else X("#f4f4f0"))
    quilt(M,[[V(x,.865+hgt(x,z),z) for z in np.linspace(-.46,.46,nz)] for x in np.linspace(-.86,.86,nx)],tint,PLS,lambda p: up)
    for x,z,k in ((-.42,-.12,REDC),(.10,-.20,OCHC),(.52,.02,BLUC*1.3),(-.12,.20,REDC)): y=.865+hgt(x,z); rod(M,(x,y,z),(x,y+.13,z),.006,.006,OAK[0],3,cap=False); face(M,[V(x,y+.13,z),V(x+.075,y+.105,z),V(x,y+.08,z)],NF,k*1.1,CL,both=True)
def in_organ(M,rng):
    """a small organ of brass pipes with a bench before it"""
    c=lambda: mix(*WAL,rng.uniform(.4,.9)); obox(M,(0,.42,.22),(.82,.42,.24),c(),paint=WD); obox(M,(0,.92,.26),(.86,.09,.20),c(),paint=WD); obox(M,(0,.76,-.10),(.70,.03,.13),c()*1.1,paint=WD); [obox(M,(s*.74,.46,.0),(.05,.46,.20),c(),paint=WD) for s in (-1,1)]
    [obox(M,(-.60+.1*i,.80,-.12),(.043,.014,.09),LIN*1.02,paint=PLS) for i in range(13)]; [obox(M,(-.55+.1*i,.82,-.085),(.022,.014,.055),SOOT*1.3,paint=PLS) for i in range(12) if i%7 not in (2,6)]
    for i in range(11): x=-.68+.136*i; h=.55+.62*(abs(i-5)/5)**1.3; k=BRASS[0]*(1.15 if i%2 else 1.0); r=.046+.012*(abs(i-5)/5); rod(M,(x,1.0,.26),(x,1.08,.26),.018,r,k*.8,8,paint=MET,cap=False); rod(M,(x,1.08,.26),(x,1.08+h,.26),r,r,k,8,paint=MET,cap=False); face(M,[V(x-.026,1.12,.26-r-.004),V(x+.026,1.12,.26-r-.004),V(x,1.19,.26-r-.004)],NF,SOOT,PLS); face(M,ring(8,r*.95,1.08+h-.01,(x,.26)),up,SOOT,PLS)
    [beam(M,[V(s*.84,1.0,.26),V(s*.88,2.20,.26)],.07,c(),rng) for s in (-1,1)]; [lump(M,(s*.88,2.27,.26),.08,lambda p,d: OCHC*(.85+.3*d[1]),rng,1,0.) for s in (-1,1)]; disc_(M,(0,.45,-.025),.15,OCHC,10); disc_(M,(0,.45,-.03),.08,REDC,8)
    obox(M,(0,.46,-.62),(.44,.035,.15),c(),paint=WD); cushion_(M,rng,(0,.53,-.62),(.40,.05,.14),REDC*1.05); [leg(M,(x,0,-.62+z),(x,.44,-.62+z),.04,c()) for x in (-.38,.38) for z in (-.10,.10)]
def in_harp(M,rng):
    """a standing harp with a carved neck and a stool beside it"""
    c=mix(*WAL,.9); P=[V(-.34,.06,0),V(-.40,.50,0),V(-.34,1.10,0),V(-.16,1.55,0),V(.06,1.66,0),V(.28,1.50,0),V(.42,1.56,0)]; beam(M,P,.075,c,rng); beam(M,[V(.42,1.56,0),V(.36,1.0,0),V(.16,.40,0),V(-.06,.06,0)],.13,c*1.1,rng); beam(M,[V(-.42,.05,0),V(.06,.05,0)],.16,c*.9,rng); lump(M,(.47,1.60,0),(.08,.07,.07),lambda p,d: OCHC*(.85+.3*d[1]),rng,1,0.)
    for i in range(9): t=(i+.7)/9.6; a=V(-.30+.62*t,1.24+.38*np.sin(t*2.4),0); b=V(-.05+.42*t,.10+1.02*t,0); strip(M,V(a[0],a[1],-.01),V(b[0],b[1],-.01),NF,.008,LIN if i%3 else REDC*1.2,MET)
    rod(M,(-.62,0,-.30),(-.62,.42,-.30),.13,.16,mix(*OAK,.5),8,paint=WD); cushion_(M,rng,(-.62,.46,-.30),(.17,.05,.17),TEALC*1.1)
def in_hammock(M,rng):
    """a striped hammock between two posts, somebody's hat on the end"""
    [beam(M,[V(s*1.12,0,z),V(s*1.02,1.30,0)],.065,mix(*OAK,.5),rng) for s in (-1,1) for z in (-.34,.34)]; beam(M,[V(-1.10,.07,0),V(1.10,.07,0)],.07,mix(*OAK,.4),rng)
    n=10; f=lambda u,v: V(u*.86,.50+.52*u*u+.16*v*v*(1-u*u*.6),v*.38*(1-.45*u*u)); quilt(M,[[f(u,v) for v in np.linspace(-1,1,6)] for u in np.linspace(-1,1,n+1)],lambda p,q: (LIN,TEALC*1.15,LIN,OCHC)[int((p[2]+.6)*9)%4],CL,lambda p: up); quilt(M,[[f(u,v)-V(0,.02,0) for v in np.linspace(-1,1,6)] for u in np.linspace(-1,1,n+1)],lambda p,q: TEALC*.7,CL,lambda p: -up)
    [strip(M,f(s,v),V(s*1.02,1.24,0),NF,.016,HEMP,CL) for s in (-1,1) for v in (-1,-.4,.4,1)]; cushion_(M,rng,(.52,.76,0),(.20,.10,.24),REDC*1.05,pitch=0.,yaw=0.)
def in_shrine(M,rng):
    """a niche of stones with a carved beast in it, three candles and fresh flowers"""
    obox(M,(0,.32,.10),(.52,.32,.24),mix(*STONE,.6),paint=PLS); obox(M,(0,.68,.08),(.60,.045,.30),mix(*STONE,.85),paint=PLS); [obox(M,(s*.44,1.02,.14),(.08,.30,.18),mix(*STONE,.7),paint=PLS) for s in (-1,1)]
    A=[(-.44,1.30),(-.36,1.56),(-.16,1.74),(0,1.80),(.16,1.74),(.36,1.56),(.44,1.30)]; [beam(M,[V(x0,y0,.12),V(x1,y1,.12)],.17,mix(*STONE,.5+.4*(i%2)),rng,paint=PLS) for i,((x0,y0),(x1,y1)) in enumerate(zip(A,A[1:]))]
    face(M,[V(-.38,.72,.28),V(.38,.72,.28)]+[V(x*.9,y,.28) for x,y in A[::-1]],NF,mix(TEALC,LIN,.15),PLS); [star(M,(x,y,.262),.02,.05,5,(OCHC,OCHC)) if False else disc_(M,(x,y,.262),.022,OCHC,5) for x,y in ((-.24,1.40),(.22,1.46),(0,1.62),(-.14,1.56),(.28,1.28),(-.30,1.20))]
    S=lambda p,d: mix(*STONE,.55+.45*d[1])*1.08; lump(M,(0,.88,.10),(.15,.15,.13),S,rng,1,.02); lump(M,(0,1.10,.02),(.11,.10,.10),S,rng,1,.02); lump(M,(0,1.07,-.08),(.05,.04,.05),S,rng,0,0.); [rod(M,(s*.05,1.16,.03),(s*.12,1.34,.06),.035,.004,mix(*STONE,.9),5,paint=PLS) for s in (-1,1)]; [lump(M,(s*.09,.76,-.04),(.05,.04,.08),S,rng,0,0.) for s in (-1,1)]; [lump(M,(s*.045,1.115,-.075),.014,lambda p,d: SOOT,rng,0,0.) for s in (-1,1)]
    [candle(M,(x,.725,z),h,False) for x,z,h in ((-.44,-.12,.16),(-.33,-.17,.10),(.42,-.13,.13))]; [lump(M,(.24+.07*i,.76,-.14+.03*(i%2)),.04,lambda p,d: X(k)*(.85+.25*d[1]),rng,0,.2) for i,k in enumerate(("#e8705a","#f0c84a","#f4ead2"))]
def in_ship(M,rng):
    """a model ship under full sail on a small table"""
    c=lambda: mix(*WAL,rng.uniform(.4,.9)); [leg(M,(x,0,z),(x*.94,.70,z*.94),.04,c()) for x in (-.50,.50) for z in (-.20,.20)]; obox(M,(0,.72,0),(.58,.03,.27),c(),paint=WD); [obox(M,(x,.79,0),(.03,.05,.10),OAK[0],paint=WD) for x in (-.18,.18)]
    H=lambda t,s,y: V(t*.44,.84+y+.05*t*t,s*.09*(1-abs(t)**3)*(.55+.45*(y/.14))); T=np.linspace(-1,1,8)
    for s in (-1,1): quilt(M,[[H(t,s,y) for y in (0,.07,.14)] for t in T],lambda p,q: REDC*.95 if p[1]<.91 else OAK[1],WD,lambda p: V(0,.1,s))
    face(M,[H(t,1,.12) for t in T]+[H(t,-1,.12) for t in T[::-1]],up,OAK[1]*1.1,WD)
    for x,h in ((-.20,.52),(.10,.62)): rod(M,(x,.95,0),(x,.95+h,0),.010,.007,WAL[1],4,paint=WD); [quilt(M,[[V(x+w*u,y+k*v,-.05*(1-u*u)*np.sin(np.pi*v)) for v in (0,.5,1)] for u in np.linspace(-1,1,5)],lambda p,q: LIN*1.0,CL,lambda p: NF) for w,y,k in ((.15,1.0,.22),(.11,1.25,.16))]; [quilt(M,[[V(x+w*u,y+k*v,.006-.05*(1-u*u)*np.sin(np.pi*v)) for v in (0,.5,1)] for u in np.linspace(-1,1,5)],lambda p,q: LIN*.85,CL,lambda p: -NF) for w,y,k in ((.15,1.0,.22),(.11,1.25,.16))]
    face(M,[V(.12,1.02,0),V(.46,.98,0),V(.12,1.34,0)],NF,LIN*1.02,CL,both=True); face(M,[V(.10,1.57,0),V(.0,1.60,0),V(.10,1.63,0)],NF,REDC*1.1,CL,both=True); rod(M,(.40,.97,0),(.56,1.03,0),.008,.005,WAL[1],4,paint=WD)
def in_crates(M,rng):
    """three crates, one of them open and full of apples"""
    crate_(M,rng,(-.36,0,.04),1.05,.06); crate_(M,rng,(.38,0,.02),.95,-.12); crate_(M,rng,(-.28,.63,.05),.80,.35); [lump(M,(.38+.10*(i%4-1.5)+rng.uniform(-.01,.01),.62+.03*(i%2),.02+.11*(i//4-1)),.06,lambda p,d: mix(X("#a82c2c"),X("#f08040"),.4+.5*d[1]),rng,0,.06) for i in range(12)]
# ---------------- on the walls
def in_wall_clock(M,rng):
    """a clock with a slow pendulum; it is a quarter past something"""
    obox(M,(0,1.62,-.08),(.20,.36,.08),mix(*WAL,.8),paint=WD); face(M,[V(-.25,1.98,-.17),V(.25,1.98,-.17),V(0,2.16,-.17)],NF,WAL[1],WD); face(M,[V(-.25,1.98,-.17),V(0,2.16,-.17),V(0,2.16,0),V(-.25,1.98,0)],V(-.5,1,0),WAL[1]*1.15,WD); face(M,[V(.25,1.98,-.17),V(0,2.16,-.17),V(0,2.16,0),V(.25,1.98,0)],V(.5,1,0),WAL[1]*1.15,WD)
    disc_(M,(0,1.76,-.165),.155,BRASS[0]*1.2,12); disc_(M,(0,1.76,-.170),.13,LIN*1.04,12); [disc_(M,(np.sin(a)*.105,1.76+np.cos(a)*.105,-.174),.010 if i%3 else .017,SOOT,4) for i,a in enumerate(np.arange(12)*TWO/12)]; strip(M,V(0,1.76,-.176),V(.055,1.80,-.176),NF,.018,SOOT,PLS); strip(M,V(0,1.76,-.178),V(.085,1.74,-.178),NF,.012,REDC,PLS)
    face(M,[V(-.12,1.32,-.163),V(.12,1.32,-.163),V(.12,1.55,-.163),V(-.12,1.55,-.163)],NF,SOOT*1.2,PLS); strip(M,V(0,1.54,-.170),V(.04,1.40,-.170),NF,.012,BRASS[0],MET); disc_(M,(.045,1.385,-.175),.042,BRASS[0]*1.3,8)
def in_wall_garland(M,rng):
    """dried flowers and a wreath"""
    P=[V(-.72+1.44*i/12,1.98-.20*np.sin(np.pi*i/12),-.05) for i in range(13)]; [strip(M,a,b,NF,.018,HEMP,CL) for a,b in zip(P,P[1:])]; [bunch(M,rng,p,.20,(("#6a8a40","#a0b058"),("#d8604a","#f0a070"),("#d8a02a","#f4d05a"),("#7a5a9a","#b090d0"))[i%4],6,.08) for i,p in enumerate(P[1:-1:2])]
    for i in range(16): a=i*TWO/16; lump(M,(np.cos(a)*.19,1.42+np.sin(a)*.19,-.05),(.055,.055,.04),lambda p,d: ((GRNC*1.1),(GRNC*.85),(REDC*1.1))[0 if i%4 else 2]*(.85+.25*d[1]),rng,0,.2)
def in_wall_cups(M,rng):
    """a row of prizes on a shelf, the biggest one slightly bent"""
    obox(M,(0,1.50,-.12),(.62,.025,.12),oak(rng),paint=WD); [beam(M,[V(x,1.48,-.19),V(x,1.28,-.02)],.035,wal(rng),rng) for x in (-.48,.48)]
    for x,s,k in ((-.42,.8,BRASS[0]*1.2),(-.10,1.25,OCHC*1.1),(.20,.7,STONE[1]*1.1),(.44,.9,BRASS[0]*1.1)): turn_(M,(x,1.525,-.12),[(r*s,y*s) for r,y in ((.065,0),(.05,.03),(.016,.05),(.016,.11),(.06,.15),(.085,.27))],k,8,MET); [beam(M,[V(x+e*.075*s,1.525+.25*s,-.12),V(x+e*.13*s,1.525+.21*s,-.12),V(x+e*.06*s,1.525+.15*s,-.12)],.016,k,rng,paint=MET) for e in (-1,1)]
    face(M,[V(-.30,1.86,-.02),V(.30,1.86,-.02),V(.0,1.62+.02,-.02)],NF,REDC,CL); disc_(M,(0,1.79,-.03),.045,OCHC,6)
NAMES=tuple(n for n,f in list(globals().items()) if n.startswith("in_") and callable(f) and f.__module__==__name__); STAND=()
