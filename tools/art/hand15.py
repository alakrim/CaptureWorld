"""Hand-rebuilt beasts: three legends that have to impress (a snow canopy, a hollow burnt colossus, a stilt-legged dry
king), the mirage pair, the blind dreamer and two bugs with outlines of their own."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
import locks
from hero import leaf, bake, _one, add
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import wmix, edge
from hand3 import on, mouth
from hand14 import lathe

def ring(M,c,r,axis,tube,w,col,sides=5,n=26,glow=0.,flut=0.,line=.7,a0=0.,a1=2*np.pi,sq=1.0):
    a=norm(np.cross(axis,V(0,0,1) if abs(norm(axis)[2])<.9 else V(1,0,0))); b=norm(np.cross(axis,a))
    pts=[c+(a*np.cos(t)+b*np.sin(t)*sq)*r for t in np.linspace(a0,a1,n)]
    pipe(M,pts,[tube]*n,lambda p:w,(col,col),sides,glow=glow,flut=flut,line=line,rings=int(n*1.4))

def shard(M,o,d,L,W,w,c0,c1,glow=.2,sides=4): M.crystal(o,norm(d),L,W,M.names[int(np.argmax(w))],c0,c1,glow,sides)

def shut(M,skin,s,c,pts,col,w=.012,bone="head"):
    """a closed eye or a quiet mouth: one stroke laid on the face"""
    faces.stroke(M,skin,[s.surf(c,norm(V(x,y,-1))) for x,y in pts],V(0,0,-1),w,bone,col,lift=.007)

# ------------------------------------------------------------------ ysmirel: a canopy of frozen breath as wide as a hall
def ysmirel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); snow=mix(main,hexc("#d8d4f0"),.3); mint=belly; violet=acc; dk=mix(violet,hexc("#0c0828"),.55); ice=mix(mint,hexc("#6aa8ff"),.35)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,.82,-.30)
    s.ell(H,V(.34,.33,.30),"head","body",.05); s.cone(V(0,.96,-.14),V(0,1.55,0),.15,.22,"chest","body",.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,mix(violet,hexc("#2a2460"),.35)); d=np.sqrt((x/.27)**2+((y-.78)/.29)**2); c=paint_on(c,smooth(1.02,.92,d)*smooth(-.26,-.33,z),snow); return c
    m=bake(M,s,900,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the canopy: a shallow dome far wider than tall, scalloped at the rim
    prof=((1.10,1.42),(1.02,1.53),(.88,1.64),(.66,1.73),(.40,1.80),(.05,1.84))
    lathe(M,V(0,0,0),prof,lambda t,u,p:mix(violet,snow,smooth(.0,.45,t)) if (int(u*24)%4) else mix(violet,snow,.75),wc,36,0.,.05,lambda t,u,p:mix(ice,violet,.6*(1-t)),wavy=.10,lobes=12)
    ring(M,V(0,1.79,0),.30,V(0,1,0),.040,wc,mint,6,20,.5)
    # six arms of a snow crystal reach out past the rim, each with its side branches
    for k in range(6):
        a=k*np.pi/3+np.pi/6; d=V(np.sin(a),0,np.cos(a)); side=np.cross(V(0,1,0),d)
        pts=[d*.12+V(0,1.83,0),d*.62+V(0,1.74,0),d*1.10+V(0,1.46,0),d*1.52+V(0,1.36,0),d*1.82+V(0,1.46,0)]
        pipe(M,pts,[.070,.060,.050,.038,.012],lambda p:wc,(mint,WHITE*.95),6,glow=.4,line=1.0,rings=18)
        for o,L in((pts[2],.34),(pts[3],.26)):
            for q in(-1,1): shard(M,o,d*.75+side*q*.85+V(0,.08,0),L,.050,wc,mint,WHITE*.95,.45)
        shard(M,pts[-1],d+V(0,.5,0),.24,.062,wc,WHITE*.95,mint,.6,6)
        # a string of falling flakes under each arm's end
        for j in range(5):
            p=d*(1.18-.02*j)+V(0,1.20-j*.21,0)+side*.05*np.sin(j*1.9+k)
            lump(M,p,V(1,1,1)*(.060-.008*j),V(0,1,0),mix(WHITE*.95,mint,j/5),wc,rng,6,3,.0,.6,.35)
    # a crown of one great flake standing on the apex
    for k in range(6):
        a=k*np.pi/3; d=V(np.sin(a),np.cos(a),0); o=V(0,2.20,0)
        shard(M,o+d*.04,d,.36,.055,wc,violet,mint,.6)
        for q in(-1,1): shard(M,o+d*.20,norm(d+np.cross(d,V(0,0,1))*q),.13,.028,wc,mint,WHITE*.95,.7)
    lump(M,V(0,2.20,0),V(.10,.10,.07),V(0,0,1),WHITE*.95,wc,rng,10,6,.0,.7,.6)
    shard(M,V(0,1.80,0),V(0,1,0),.34,.040,wc,mint,violet,.4)
    # long veils of snow trailing from beneath, along the hanging joints
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    for k,(a,L,R0) in enumerate(((0.0,1.20,.42),(1.05,.95,.55),(-1.05,.95,.55),(2.1,.85,.52),(-2.1,.85,.52),(np.pi,.62,.34))):
        d=V(np.sin(a),0,np.cos(a)); side=np.cross(V(0,1,0),d); U=np.linspace(0,1,9); g=[];C=[];W=[]
        for u in U:
            o=d*(R0+.22*u*u)+V(0,1.36-L*u,0)+side*.09*np.sin(u*5+k*1.7); wd=.15*(1-u*.75)*(1+.25*np.sin(u*14))
            g.append([o-side*wd,o+d*.03,o+side*wd]); C.append([mix(snow,violet,u*.8),mix(mint,snow,.4*(1-u)),mix(snow,violet,u*.8)]); W.append([wf(o)]*3)
        sheet(M,np.array(g),np.array(C),np.array(W),.022,glow=.22,flut=np.array([[.8*u]*3 for u in U]),line=.55)
        tip=g[-1][1]; shard(M,tip,V(0,-1,0),.16,.040,W[-1][1],mint,WHITE*.95,.6)
    # the face beneath: calm, eyes shut, a third eye of light
    for q in(-1,1):
        shut(M,skin,s,H,[(q*x,.02-.10*((x-.34)/.2)**2+.05) for x in np.linspace(.14,.54,7)],dk,.020)
        shut(M,skin,s,H,[(q*x,.30+.06*np.sin((x-.12)*5)) for x in np.linspace(.12,.56,6)],mint,.016)
        for k in range(3): shut(M,skin,s,H,[(q*(.24+k*.10),-.03),(q*(.27+k*.13),-.13)],dk,.008)
    g=s.surf(H,norm(V(0,.52,-1))); shard(M,g+V(0,0,.02),V(0,.3,-1),.12,.060,wh,violet,WHITE*.95,.95,6)
    shut(M,skin,s,H,[(x,-.42+.35*x*x) for x in np.linspace(-.16,.16,6)],dk,.012)
    for q in(-1,1): pipe(M,[H+V(q*.26,.02,-.10),H+V(q*.40,-.22,-.14),H+V(q*.36,-.50,-.12),H+V(q*.44,-.72,-.08)],[.050,.036,.022,.004],lambda p:wh,(snow,mint),6,glow=.2,flut=.35,line=.6,rings=14)
    finish(M,s,low=.25,stroke=.35)

# ------------------------------------------------------------------ pyrrhion: a burnt-out colossus with one white coal in its hollow chest
def pyrrhion(b,s,J,M,rng):
    main,belly,acc=cols_of(b); char=mix(main,hexc("#120c0e"),.45); ash=belly; white=acc; ember=hexc("#ff6a1a"); hot=hexc("#ffc23a"); dk=hexc("#0a0608")
    wr=_one(M,"root"); wc=_one(M,"chest"); wn=_one(M,"neck"); wh=_one(M,"head")
    s.ell(V(0,.58,.04),V(.42,.28,.36),"root","body",.10)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"
        s.cone(V(q*.22,.62,.02),J[l],.22,.14,u,"leg",.10); s.cone(J[l],V(q*.56,.07,-.06),.15,.12,l,"leg",.06)
        for dx,dz,L in((q*.30,-.20,1),(q*.06,-.32,.9),(q*.32,.14,.8),(-q*.10,-.26,.7)):
            s.cone(V(q*.56,.09,-.06),V(q*.56+dx*L,.02,-.06+dz*L),.085,.022,l,"leg",.04)
    s.ell(V(0,1.92,-.12),V(.36,.20,.24),"head","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,char)
        c=paint_on(c,smooth(.86,.98,np.sin(y*17+x*9)*np.sin(z*13-x*21)*.5+.5*np.sin(y*31+z*11)+.4),ember)
        c=paint_on(c,smooth(.5,.9,n[:,1])*.55,ash)
        return c
    m=bake(M,s,1500,.028,colour); skin=faces.Skin(s,m["v"],m["f"])
    def bark(t,u,p):
        stripe=np.sin(u*62+p[1]*2.0)
        c=mix(char,dk,.6) if stripe>.55 else mix(char,ash,.30) if stripe<-.86 else char
        return c
    def inner(t,u,p): return mix(ember,hot,max(0,1-abs(p[1]-1.28)/.55)) if .80<p[1]<1.70 else mix(dk,ember,.35)
    prof=((.40,.62),(.44,.80),(.52,1.10),(.50,1.40),(.42,1.70),(.38,1.96),(.42,2.14))
    op=lambda y:float(np.interp(y,(.62,.84,1.05,1.30,1.55,1.70,1.80),(.0,.30,.82,.92,.66,.14,.0)))
    g,N=lathe(M,V(0,0,.02),prof,bark,wc,28,op,.09,inner)
    for k in(0,28): pipe(M,[g[i,k] for i in range(1,6)],[.075,.085,.085,.075,.060],lambda p:wc,(char,mix(char,ember,.45)),6,line=1.0,rings=14)
    # from behind: three split seams with the coal light showing through, barred by charred ribs
    R=lambda y: float(np.interp(y,[q[1] for q in prof],[q[0] for q in prof]))
    def backp(a,y,out=.0): return V(np.sin(a)*(R(y)+out),y,np.cos(a)*(R(y)+out)+.02)
    for a_,y0,y1 in((0.,.74,1.18),(-.72,.92,1.55),(.72,1.00,1.66),(-.30,1.68,2.02),(.38,.66,.90)):
        pts=[backp(a_+.07*np.sin(k*2.6),y0+(y1-y0)*k/5,.008) for k in range(6)]
        pipe(M,pts,[.014,.050,.038,.056,.034,.008],lambda p:wc,(ember,hot),5,glow=.9,line=0,rings=12)
    for y,a0_,a1_ in((.96,-1.05,.45),(1.36,-.35,1.10),(1.80,-.75,.30)):
        pipe(M,[backp(a0_+(a1_-a0_)*k/4,y+.05*(k-2),.045) for k in range(5)],[.020,.042,.046,.038,.016],lambda p:wc,(char,dk),5,line=1.0,rings=12)
    # the seat: a snapped bough grown flat behind the shoulders, its broken ends for handholds
    S0=V(0,1.36,.66)
    pipe(M,[V(0,1.02,.40),V(0,1.20,.60),S0],[.13,.14,.17],lambda p:wc,(char,mix(char,ash,.3)),7,line=1.0,rings=8)
    lump(M,S0+V(0,.03,.02),V(.34,.085,.27),V(0,1,0),mix(ash,char,.35),wc,rng,13,6,.10,1.0)
    ring(M,S0+V(0,.11,.02),.17,V(0,1,0),.022,wc,ember,4,16,.7)
    for q in(-1,1): pipe(M,[S0+V(q*.26,0,-.02),S0+V(q*.40,.14,-.06),S0+V(q*.41,.34,-.12)],[.065,.045,.008],lambda p:wc,(char,ash),6,line=1.0,rings=8)
    M.crystal(S0+V(0,.02,.24),norm(V(0,.55,1)),.30,.075,"chest",char,hot,.3,5)
    # the white coal, and the charred ribs that hold it in
    C=V(0,1.26,-.14)
    lump(M,C,V(.25,.28,.22),V(0,1,0),white,wc,rng,13,9,.10,1.0,.95)
    lump(M,C,V(.33,.36,.14),V(0,1,0),mix(hot,white,.3),wc,rng,12,8,.16,0.,.7)
    for y,q in((1.52,-1),(1.24,1),(.98,-1)):
        a=C*0+V(q*.38,y,-.32); bb=V(-q*.34,y-.14,-.36); pipe(M,[a,(a+bb)*.5+V(0,.02,-.18),bb],[.055,.040,.024],lambda p:wc,(char,dk),6,line=1.0,rings=10)
    for k in range(9):
        p=C+V(rng.uniform(-.36,.36),rng.uniform(.3,.9),rng.uniform(-.42,-.12)); lump(M,p,V(1,1,1)*rng.uniform(.018,.034),V(0,1,0),mix(hot,white,rng.random()),wc,rng,5,3,.0,0.,.9)
    # the broken top: a crown of splintered spires, the tallest off to one side
    top=V(0,2.10,.02)
    for az,L,W,lean in((np.pi*.0,.85,.17,.10),(.75,1.30,.16,.20),(-.80,.62,.15,.30),(1.55,.55,.13,.45),(-1.60,.95,.14,.22),(2.35,.48,.12,.5),(-2.4,.40,.11,.5)):
        d=V(np.sin(az),0,np.cos(az)); o=top+d*.34
        M.crystal(o-V(0,.18,0),norm(V(d[0]*lean,1,d[2]*lean)),L,W,"neck" if az else "chest",char,mix(char,ash,.55),0,5)
        M.crystal(o+V(d[0]*lean,1,d[2]*lean)*L*.82,norm(V(d[0]*lean,1,d[2]*lean)),L*.24,W*.20,"neck",ember,hot,.85,4)
    # arms: one drags its splinter fingers on the ground, one is a snapped bough raised high
    a0,a0b,a1,a1b=_one(M,"arm0"),_one(M,"arm0b"),_one(M,"arm1"),_one(M,"arm1b")
    el=J["arm0b"]; hand=V(-1.10,.34,-.16)
    pipe(M,[V(-.40,1.60,0),V(-.74,1.45,.02),el],[.17,.12,.09],lambda p:a0,(char,char),9,line=1.0,rings=12); pipe(M,[el,V(-1.12,.70,-.08),hand],[.09,.085,.10],lambda p:a0b,(char,char),9,line=1.0,rings=10)
    for dx,dz,ty in((-.22,-.12,.0),(-.02,-.26,.02),(.18,-.10,.04),(-.14,.16,.02)):
        pipe(M,[hand,hand+V(dx*.7,-.14,dz*.7),V(hand[0]+dx*1.3,ty,hand[2]+dz*1.3)],[.055,.036,.008],lambda p:a0b,(char,mix(char,ash,.4)),5,line=1.0,rings=9)
    el=J["arm1b"]
    pipe(M,[V(.40,1.64,0),V(.66,1.70,0),el],[.16,.12,.095],lambda p:a1,(char,char),9,line=1.0,rings=12); pipe(M,[el,V(1.12,2.24,-.02),V(1.10,2.62,.02)],[.095,.070,.030],lambda p:a1b,(char,mix(char,ash,.5)),8,line=1.0,rings=10)
    for a_,b_,r in((V(1.10,2.20,-.02),V(1.44,2.40,-.06),.042),(V(1.02,2.04,0),V(1.24,1.96,.14),.035),(V(1.12,2.44,0),V(.90,2.76,0),.030)):
        pipe(M,[a_,(a_+b_)*.5+V(0,.05,0),b_],[r,r*.6,.006],lambda p:a1b,(char,ash),5,line=1.0,rings=8)
    lump(M,V(1.10,2.64,.02),V(.05,.08,.05),V(0,1,0),hot,a1b,rng,6,5,.1,0.,.85)
    # a split brow over the hollow, two white slits looking down from very high
    H=V(0,1.93,-.14)
    for q in(-1,1):
        p,n=on(s,H,norm(V(q*.40,.02,-1))); lump(M,p+n*.012,V(.105,.050,.030),n,white,_one(M,"eyes"),rng,10,5,.0,.9,.95)
        p2,n2=on(s,H,norm(V(q*.40,.36,-1))); pipe(M,[p2+n2*.03+V(-q*.13,-.055,0),p2+n2*.05,p2+n2*.02+V(q*.15,.085,0)],[.030,.055,.014],lambda x:wh,(dk,char),6,line=.8,rings=9)
    finish(M,s,low=.35,stroke=.5)

# ------------------------------------------------------------------ khazrun: the dry king on six glass legs, a throne of a tail
def khazrun(b,s,J,M,rng):
    main,belly,acc=cols_of(b); sand=mix(main,hexc("#e8c890"),.25); wine=belly; bead=acc; gold=hexc("#e8b23a"); glass=mix(bead,WHITE,.45); dk=mix(wine,hexc("#160408"),.55)
    wr=_one(M,"root"); wc=_one(M,"chest"); wn=_one(M,"neck"); wh=_one(M,"head")
    H=V(0,1.62,-.32)
    s.ell(V(0,1.03,.16),V(.30,.22,.36),"root","body",.09); s.cone(V(0,1.03,-.02),V(0,1.36,-.24),.22,.17,"chest","body",.08)
    s.ell(H,V(.21,.20,.19),"head","body",.06); s.cone(V(0,1.34,-.22),H,.13,.14,"neck","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sand)
        c=paint_on(c,smooth(.2,.7,n[:,1])*smooth(-.05,.08,z),wine); c=paint_on(c,smooth(.80,.95,np.sin(z*30))*smooth(.2,.5,n[:,1])*smooth(-.05,.08,z),gold)
        c=paint_on(c,smooth(.12,.06,np.abs(x))*smooth(-.20,-.3,z)*smooth(1.50,1.40,y),wine)
        return c
    m=bake(M,s,900,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # six stilts of glass, gold at hip and knee, ending on a gold point
    for i in range(6):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); q=-1 if i%2==0 else 1; hip=J[f"leg{i}u"]; K=J[f"leg{i}l"]; f=V(q*1.02,0,(-.72,.0,.76)[i//2])
        pipe(M,[hip-V(q*.06,0,0),(hip+K)*.5+V(q*.02,.07,0),K],[.085,.070,.050],lambda p,u=u:u,(mix(bead,sand,.35),glass),6,glow=.22,line=1.0,rings=9)
        pipe(M,[K,K+(f-K)*.55+V(q*.10,0,0),f],[.052,.042,.014],lambda p,l=l:l,(glass,bead),6,glow=.3,line=1.0,rings=10)
        lump(M,K,V(.085,.085,.085),V(0,1,0),gold,l,rng,8,5,.0,1.0)
        M.crystal(K+V(0,.02,0),norm(V(q*.45,1,0)),.20,.040,f"leg{i}l",glass,WHITE*.95,.4,4)
        lump(M,f+V(0,.035,0),V(.062,.040,.062),V(0,1,0),gold,l,rng,8,4,.0,.8)
    # arms held before it like sceptres, each ending in a broad flat claw
    for i,q in enumerate((-1,1)):
        a,b_=_one(M,f"arm{i}"),_one(M,f"arm{i}b"); el=J[f"arm{i}b"]; h=V(q*.74,1.16,-.74)
        pipe(M,[V(q*.18,1.24,-.18),el],[.085,.066],lambda p,a=a:a,(sand,sand),8,line=1.0,rings=6); pipe(M,[el,h],[.064,.085],lambda p,b_=b_:b_,(sand,wine),8,line=1.0,rings=6)
        lump(M,el,V(.085,.085,.085),V(0,1,0),gold,b_,rng,8,5,.0,1.0)
        lump(M,h+V(0,.02,-.05),V(.15,.13,.17),V(0,1,0),wine,b_,rng,12,8,.03,1.0)
        for dx,dy,L,W in((q*.05,.55,.42,.085),(q*.02,-.30,.30,.065)): M.crystal(h+V(dx,dy*.10,-.14),norm(V(dx*2,dy,-1)),L,W,f"arm{i}b",wine,gold,.1,5)
    # a sun-disc collar of gold rays standing behind the head, a crown of three
    O=H+V(0,.02,.16)
    for k in range(13):
        a=(k/12-.5)*4.4; d=norm(V(np.sin(a),np.cos(a),.10)); L=.46 if k%2==0 else .30
        M.crystal(O+d*.20,d,L,.052,"head",gold,mix(gold,WHITE,.5) if k%2 else wine,.35,4)
    ring(M,O,.27,V(0,.1,1),.035,wh,gold,6,18,.2,a0=0,a1=2*np.pi)
    for x,L in((0,.30),(-.11,.20),(.11,.20)): M.crystal(H+V(x,.16,-.04),norm(V(x*1.6,1,-.2)),L,.042,"head",gold,WHITE*.95,.4,5)
    # the tail rises over everything and holds the last drop of the old sea
    pts=[J["root"]+V(0,.02,.26),J["tail1"],J["tail2"],J["tail3"],J["tail4"],V(.14,2.48,-.18)]
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"]],["root","tail1","tail2","tail3","tail4"])
    S=locks.Spine(pts)
    pipe(M,pts,[.17,.15,.13,.11,.09,.07],wf,(sand,mix(sand,wine,.6)),9,line=1.0,rings=30)
    for k,u in enumerate(np.linspace(.08,.88,9)):
        o=S.at(u); t=S.tan(u); r=np.interp(u,np.linspace(0,1,6),(.17,.15,.13,.11,.09,.07))
        ring(M,o,r*1.02,t,.024,wf(o),gold if k%2==0 else wine,3,10,line=.5)
    B=V(.06,2.26,-.38)
    lump(M,B,V(.19,.23,.19),V(0,1,0),bead,wf(B),rng,16,11,.0,1.0,.8); shard(M,B+V(0,.17,0),V(0,1,0),.18,.090,wf(B),bead,WHITE*.95,.9,6)
    lump(M,B+V(-.07,.07,-.15),V(.04,.05,.03),V(0,0,1),WHITE,wf(B),rng,7,5,.0,0.,.9)
    for a in(0,2.1,4.2):
        d=V(np.sin(a),0,np.cos(a)); pipe(M,[pts[-1],B+d*.27+V(0,.14,0),B+d*.25+V(0,-.10,0),B+d*.10+V(0,-.25,0)],[.040,.034,.024,.008],lambda p:wf(B),(gold,gold),5,line=.8,rings=12)
    pts_=face(M,s,skin,H,.088,bead,"proud",aim=(.50,.02,-.87),lidc=dk)
    for p in pts_: brow(M,skin,p,.088,wine,.26,H,1.24)
    for q in(-1,1): pipe(M,[s.surf(H,norm(V(q*.25,-.55,-1))),H+V(q*.10,-.26,-.20),H+V(q*.07,-.42,-.17)],[.034,.024,.004],lambda p:wh,(gold,sand),5,line=.7,rings=8)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ mirrit: it stands in two places at once
def mirrit(b,s,J,M,rng):
    main,belly,acc=cols_of(b); aqua=main; cream=belly; pink=acc; dk=mix(pink,hexc("#1c0828"),.6); deep=mix(aqua,hexc("#1a6a78"),.45)
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(-.22,.66,-.02)
    s.ell(H,V(.25,.26,.21),"head","body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,aqua); c=paint_on(c,smooth(1.0,.85,np.sqrt(((x+.22)/.20)**2+((y-.62)/.19)**2))*smooth(-.08,-.14,z),cream); return c
    m=bake(M,s,700,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the real one: a tall spinning-top of fused glass
    M.crystal(H+V(0,.17,.02),V(0,1,0),.66,.17,"head",aqua,pink,.3,5)
    M.crystal(H+V(0,-.17,.02),V(0,-1,0),.50,.15,"head",aqua,pink,.3,5)
    for q in(-1,1): M.crystal(H+V(q*.19,.04,.04),norm(V(q,.45,.1)),.30,.075,"head",pink,cream,.3,4); M.crystal(H+V(q*.18,-.08,.04),norm(V(q,-.55,.1)),.22,.060,"head",deep,cream,.25,4)
    # the other one: the same body again in faint light, a step aside and behind
    O=V(.42,.72,.16); ga=mix(aqua,WHITE,.55); gp=mix(pink,WHITE,.55)
    lump(M,O,V(.23,.24,.19),V(0,1,0),ga,wr,rng,14,10,.0,.2,.45)
    def spike(o,prof,c0,c1): lathe(M,o,prof,lambda t_,u,p: mix(mix(c0,c1,t_),WHITE,.22 if int(u*5)%2 else 0.),wr,5,0.,.004,line=.2,glow=.45)
    spike(O+V(0,.17,0),((.11,0),(.165,.14),(.15,.42),(.008,.62)),ga,gp)
    spike(O+V(0,-.17,0),((.008,-.47),(.13,-.30),(.14,-.10),(.10,0)),gp,ga)
    for q in(-1,1): M.crystal(O+V(q*.18,.03,.02),norm(V(q,.45,.1)),.27,.065,"root",gp,WHITE*.95,.45,4)
    for q in(-1,1): lump(M,O+V(q*.085,.02,-.195),V(.042,.056,.012),V(0,0,-1),mix(pink,deep,.3),wr,rng,10,4,.0,.2,.5)
    ring(M,O+V(0,-.10,-.19),.040,V(0,0,1),.009,wr,mix(pink,deep,.3),4,8,.5,a0=.4,a1=2.7)
    # two bands of bent light join them
    for y,sg,c in((.90,1,cream),(.44,-1,aqua)):
        pipe(M,[H+V(.10,y-.66,-.12),V(.08,y+.16*sg,-.18),O+V(-.16,y-.72+.02,-.06)],[.010,.030,.008],lambda p:wr,(c,pink),5,glow=.85,flut=.3,line=0,rings=14)
    for k,(a,y,r) in enumerate(((.6,1.20,.55),(2.4,.30,.62),(4.1,.95,.66),(5.3,.42,.58))):
        w=_one(M,"orbit" if k%2==0 else "orbit2"); p=V(np.sin(a)*r,y,np.cos(a)*r*.6)
        M.crystal(p,norm(V(np.sin(k*2.),1,0)),.14,.040,"orbit" if k%2==0 else "orbit2",pink if k%2 else aqua,cream,.5,4)
    pts=face(M,s,skin,H+V(0,-.02,0),.084,pink,"bright",aim=(.44,.02,-.90),lidc=dk)
    shut(M,skin,s,H,[(x,-.46+.4*x*x) for x in np.linspace(-.18,.18,6)],dk,.010)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ miravel: one great lens that paints false water
def miravel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rose=main; cream=belly; water=acc; gold=hexc("#f0b83c"); pale=mix(water,WHITE,.55); deep=mix(water,hexc("#0a4a78"),.45); dk=mix(rose,hexc("#22061c"),.6)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    C=V(0,1.14,0)
    s.ell(C,V(.44,.44,.15),"head","body",.02)
    def colour(v,n,m):
        x,y=v[:,0],v[:,1]; d=np.sqrt(x*x+(y-1.14)**2); c=cmap(m,pale); c=paint_on(c,smooth(.26,.34,d),water); c=paint_on(c,smooth(.36,.42,d),rose)
        c=paint_on(c,smooth(.03,.012,np.abs(y-.90-.028*np.sin(x*24)))*(d<.36),deep); c=paint_on(c,smooth(.03,.012,np.abs(y-.82-.028*np.sin(x*24+2)))*(d<.40),deep)
        return c
    m=bake(M,s,1100,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    ring(M,C+V(0,0,-.05),.47,V(0,0,1),.070,wh,gold,8,30,.1,line=1.0)
    ring(M,C+V(0,0,.07),.45,V(0,0,1),.060,wh,rose,6,26,line=1.0)
    pipe(M,[C+V(-.30,.20,-.17),C+V(-.20,.31,-.175),C+V(-.04,.355,-.17)],[.008,.028,.008],lambda p:wh,(WHITE,WHITE),4,glow=.7,line=0,rings=8)
    # horns of glass rising from the frame, a crown the lens wears on top
    for k in range(7):
        a=(k-3)*.40; d=V(np.sin(a),np.cos(a),0); L=(.30,.40,.55,.72,.55,.40,.30)[k]
        M.crystal(C+d*.50,norm(d),L,.085 if k==3 else .065,"head",water if k%2 else rose,cream,.3,5)
    for q in(-1,1):
        pipe(M,[C+V(q*.46,-.06,0),C+V(q*.74,.06,0),C+V(q*.84,.38,0),C+V(q*.70,.66,0)],[.070,.056,.036,.006],lambda p:wh,(gold,cream),7,line=1.0,rings=14)
        # two of its false lenses hang beside it
        o=C+V(q*.90,-.20,.08); ring(M,o,.13,V(0,0,1),.022,wc,gold,4,14,.4); lump(M,o,V(.11,.11,.018),V(0,0,-1),pale,wc,rng,12,4,.0,0.,.55)
        lump(M,o,V(.038,.052,.016),V(0,0,-1),deep,wc,rng,8,3,.0,0.,0.)
    # the false water pours from the lens and pools on nothing
    wf=chain(M,[C,J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    for k,(x,w0,L) in enumerate(((-.22,.085,.90),(0,.13,1.0),(.22,.085,.90))):
        U=np.linspace(0,1,10); g=[];Cc=[];W=[]
        for u in U:
            o=V(x*(1+1.1*u*u),.74-.66*u**.8,.02+.46*u*u)+V(.035*np.sin(u*8+k*2),0,0); wd=w0*(.55+.75*u)
            g.append([o+V(-wd,0,0),o+V(0,.0,-.03),o+V(wd,0,0)]); c=mix(water,pale,.5*(1+np.sin(u*13+k))*.5); Cc.append([deep,c,deep]); W.append([wf(o+V(0,.1,0))]*3)
        sheet(M,np.array(g),np.array(Cc),np.array(W),.030,glow=.2,flut=np.array([[.6*u]*3 for u in U]),line=.7)
        for j in(0,2): edge(M,np.array(g)[:,j],np.array(W)[:,j],.012,cream,.4,.4)
    for r,y,t,c in((.30,.07,.028,water),(.52,.05,.022,pale),(.74,.035,.016,cream)):
        for a0 in(.2,2.4,4.4): ring(M,V(0,y,.34),r,V(0,1,0),t,_one(M,"tail3"),c,4,9,.55,.25,0.,a0,a0+1.5,sq=.7)
    for p in((.46,.26,-.02),(-.54,.34,.20),(.20,.16,-.20)): lump(M,V(*p),V(.035,.050,.035),V(0,1,0),pale,wc,rng,7,6,.0,.8,.4)
    pts=face(M,s,skin,C+V(0,.04,0),.140,water,"proud",aim=(.40,.02,-.92),lidc=dk)
    for p in pts: brow(M,skin,p,.140,rose,.16,C,1.22)
    finish(M,s,low=.25,stroke=.3)

# ------------------------------------------------------------------ palefin: no eyes, a dome where borrowed pictures flicker
def palefin(b,s,J,M,rng):
    main,belly,acc=cols_of(b); ghost=main; white=mix(belly,hexc("#e8e0ea"),.3); rose=acc; dk=mix(rose,hexc("#1c0c2c"),.6); vio=hexc("#6a58c0"); gold=hexc("#ffd860"); aqua=hexc("#58d8d0")
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head"); wj=_one(M,"jaw")
    H=V(0,.48,-.34)
    s.ell(V(0,.48,-.10),V(.25,.26,.34),"chest","body",.10); s.ell(H,V(.26,.23,.25),"head","body",.09); s.ell(V(0,.37,-.50),V(.14,.09,.13),"jaw","body",.06)
    s.cone(V(0,.50,.08),J["tail1"],.18,.11,"root","body",.08); s.cone(J["tail1"],J["tail2"],.115,.07,"tail1","body",.05); s.cone(J["tail2"],J["tail3"],.07,.035,"tail2","body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,ghost); c=paint_on(c,smooth(.46,.34,y),white)
        c=paint_on(c,smooth(.75,.95,np.sin(z*26+np.abs(x)*8))*smooth(.0,.1,z)*smooth(.42,.52,y)*.8,rose)
        return c
    m=bake(M,s,1300,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the dome: ribs of clear shell, and inside it whatever the minds nearby are seeing
    D=V(0,.80,-.30); R=.40
    base=V(0,.66,-.30)
    ring(M,base,.31,V(0,1,0),.038,wh,rose,6,26,line=1.0)
    for az in(0,np.pi/2,np.pi/4*3,np.pi/4):
        d=V(np.sin(az),0,np.cos(az)); pts=[D+(d*np.sin(t)+V(0,np.cos(t),0))*R for t in np.linspace(-2.25,2.25,15)]
        pipe(M,pts,[.012]*15,lambda p:wh,(mix(white,aqua,.35),WHITE),4,glow=.45,line=.55,rings=24)
    lump(M,D+V(0,R+.015,0),V(.055,.040,.055),V(0,1,0),rose,wh,rng,8,5,.0,.9,.4)
    ring(M,D+V(-.17,.07,0),.30,V(0,0,1),.0,wh,WHITE,3,4,line=0)
    # pictures: a crescent moon, a little house, a leaf, a star, someone's face
    ring(M,D+V(-.14,.12,-.05),.085,V(0,0,1),.030,wh,gold,5,12,.9,a0=1.2,a1=4.9,line=0)
    hs=D+V(.13,-.02,-.08)
    lump(M,hs,V(.060,.050,.035),V(0,1,0),rose,wh,rng,4,4,.0,.6,.6); M.crystal(hs+V(0,.04,0),V(0,1,0),.09,.075,"head",vio,vio,.7,4)
    leaf(M,D+V(-.10,-.11,-.06),norm(V(1,.6,0)),V(0,0,-1),.17,.055,wh,hexc("#6ac858"),hexc("#c8f080"),hexc("#2a7a38"),flut=.2,droop=.0)
    for k in range(5):
        a=k*2*np.pi/5; M.crystal(D+V(.12,.19,.02),V(np.sin(a),np.cos(a),0),.085,.022,"head",gold,WHITE,.9,4)
    fc=D+V(.02,.02,.10); lump(M,fc,V(.085,.085,.030),V(0,0,-1),aqua,wh,rng,10,4,.0,0.,.6)
    for q in(-1,1): lump(M,fc+V(q*.030,.015,-.034),V(.014,.020,.008),V(0,0,-1),dk,wh,rng,6,3,.0,0.,0.)
    # sunken lids where eyes would be, a small dreaming smile
    for q in(-1,1): shut(M,skin,s,H,[(q*x,.10-.9*(x-.45)**2) for x in np.linspace(.27,.63,7)],dk,.016)
    shut(M,skin,s,H+V(0,-.05,0),[(x,-.36+.5*x*x) for x in np.linspace(-.30,.30,8)],dk,.012)
    # long feelers in front, with lamps to taste the water
    for q in(-1,1):
        p=[H+V(q*.14,-.10,-.20),H+V(q*.34,-.24,-.34),H+V(q*.56,-.20,-.30),H+V(q*.72,-.02,-.16)]
        pipe(M,p,[.026,.018,.012,.008],lambda x:wj,(white,rose),5,flut=.3,line=.7,rings=16); lump(M,p[-1],V(.040,.040,.040),V(0,1,0),gold,wj,rng,7,5,.0,.8,.8)
        p=[H+V(q*.08,-.16,-.18),H+V(q*.16,-.38,-.20),H+V(q*.30,-.44,-.06),H+V(q*.42,-.36,.14)]
        pipe(M,p,[.018,.012,.009,.005],lambda x:wj,(white,rose),4,flut=.4,line=.6,rings=14)
    # veils: two long side fins, a high back fin and a long split tail
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    def veil(pts_a,pts_b,wfun,glow=.1):
        U=np.linspace(0,1,9); A=locks.Spine(pts_a); B_=locks.Spine(pts_b); g=[];C=[];W=[]
        for u in U:
            a_,b_=A.at(u),B_.at(u); g.append([a_,(a_+b_)*.5,a_+(b_-a_)*(.90 if int(u*16)%2 else 1.0)]); C.append([ghost,white,rose]); W.append([wfun(a_)]*3)
        g=np.array(g);W=np.array(W); sheet(M,g,np.array(C),W,.014,glow=glow,flut=np.array([[0,.35,.9]]*len(U)),line=.8); edge(M,g[:,0],W[:,0],.014,rose,0.)
    for q in(-1,1): veil([V(q*.22,.50,-.20),V(q*.52,.52,.0),V(q*.72,.40,.30),V(q*.78,.22,.62)],[V(q*.20,.36,-.14),V(q*.30,.20,.06),V(q*.44,.12,.30),V(q*.78,.22,.62)],lambda p:wc)
    veil([V(0,.72,-.02),V(0,.96,.20),V(0,.98,.56),V(0,.86,.90)],[V(0,.70,.08),V(0,.64,.30),V(0,.56,.56),V(0,.86,.90)],wf)
    T=J["tail3"]
    veil([T+V(0,.02,-.06),T+V(0,.24,.18),T+V(0,.38,.48),T+V(0,.40,.86)],[T+V(0,0,0),T+V(0,.02,.22),T+V(0,.10,.46),T+V(0,.40,.86)],wf)
    veil([T+V(0,-.02,-.06),T+V(0,-.22,.16),T+V(0,-.40,.38),T+V(0,-.50,.70)],[T+V(0,0,0),T+V(0,-.04,.20),T+V(0,-.12,.40),T+V(0,-.50,.70)],wf)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ the bugs: a sweep with a brush for a tail, a pumice boat with oars
def _legs6(M,J,rng,feet,thick,col,knee,foot_r=None):
    for i,f in enumerate(feet):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); q=-1 if i%2==0 else 1; hip=J[f"leg{i}u"]; K=J[f"leg{i}l"]
        pipe(M,[hip-V(q*.06,0,0),(hip+K)*.5+V(0,thick,0),K],[thick*1.2,thick,thick*.75],lambda p,u=u:u,(col,col),6,line=1.0,rings=8)
        pipe(M,[K,(K+f)*.5+V(q*thick,0,0),f+V(0,thick*.4,0)],[thick*.75,thick*.6,thick*.45],lambda p,l=l:l,(col,knee),6,line=1.0,rings=8)
        lump(M,K,V(1,1,1)*thick*.95,V(0,1,0),knee,l,rng,7,5,.0,.9)
        lump(M,f+V(0,thick*.42,0),V(thick*.9,thick*.48,thick*1.15),V(0,1,0),knee,l,rng,8,4,.0,.9)

def sootick(b,s,J,M,rng):
    main,belly,acc=cols_of(b); bone=main; soot=belly; pink=acc; dk=mix(soot,hexc("#0c060c"),.55); cream=mix(bone,WHITE,.25)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,.42,-.44)
    s.ell(V(0,.40,.06),V(.23,.19,.27),"root","body",.07); s.ell(V(0,.41,-.18),V(.19,.17,.17),"chest","body",.07); s.ell(H,V(.21,.19,.18),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,bone); c=paint_on(c,smooth(.36,.28,y),soot)
        c=paint_on(c,smooth(.65,.9,np.sin(z*26))*smooth(.0,.06,z),soot); c=paint_on(c,smooth(.1,.04,np.abs(x))*smooth(.5,.62,y)*smooth(-.3,-.4,z),soot)
        return c
    m=bake(M,s,1100,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    _legs6(M,J,rng,[V((-1 if i%2==0 else 1)*.74,0,(-.46,.03,.50)[i//2]) for i in range(6)],.052,soot,pink)
    # the brush: a tall plume of bristles standing off its tail, the thing it scours with
    o=V(0,.48,.28); top=V(0,1.12,.50)
    pipe(M,[o,V(0,.80,.48),top],[.080,.052,.045],lambda p:wr,(soot,soot),7,line=1.0,rings=12)
    ring(M,V(0,.80,.475),.062,V(0,1,.35),.022,wr,pink,5,12)
    lump(M,top,V(.11,.10,.11),V(0,1,0),soot,wr,rng,10,6,.0,1.0)
    n=30
    for i in range(n):
        y=1-(i+.5)/n*1.55; r=np.sqrt(max(0,1-y*y)); a=i*2.39996; d=norm(V(np.cos(a)*r,y+.15,np.sin(a)*r))
        L=.34+.08*(i%3); p=top+d*.07
        pipe(M,[p,p+d*L*.6+V(0,.02,0),p+d*L+V(0,-.05,0)],[.026,.018,.005],lambda x:wr,(cream,pink if i%3==0 else dk if i%3==1 else cream),4,flut=.35,line=.7,rings=6)
    for q in(-1,1):
        p=[H+V(q*.08,.15,-.06),H+V(q*.20,.32,-.18),H+V(q*.36,.30,-.26)]
        pipe(M,p,[.018,.013,.011],lambda x:wh,(dk,dk),5,line=.6,rings=9)
        for k,dd in enumerate(((1,.2,-.3),(.6,.8,-.2),(.8,-.5,-.3))): shard(M,p[-1],V(q*dd[0],dd[1],dd[2]),.10,.022,wh,pink,cream,.1)
    # a broom of a moustache
    for k in range(9):
        x=(k-4)*.036; p=s.surf(H,norm(V(x*3.2,-.42,-1)))
        pipe(M,[p,p+V(x*.5,-.075,-.05),p+V(x*.9,-.15,-.035)],[.022,.016,.004],lambda y:wh,(cream,cream if k%2 else soot),4,flut=.2,line=.6,rings=6)
    pts=face(M,s,skin,H,.092,pink,"bright",aim=(.48,.14,-.87),lidc=dk)
    finish(M,s,low=.35,stroke=.35)

def pumiro(b,s,J,M,rng):
    main,belly,acc=cols_of(b); pumice=mix(main,hexc("#e8d8c0"),.35); brown=belly; ember=acc; shade=mix(pumice,brown,.45); dk=mix(brown,hexc("#14080c"),.55); hot=hexc("#ffd35a")
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,.58,-.62)
    s.ell(H,V(.22,.20,.19),"head","body",.05); s.cone(V(0,.52,-.28),H,.14,.16,"chest","body",.08); s.ell(V(0,.46,.05),V(.26,.14,.44),"root","body",.07)
    def colour(v,n,m):
        c=cmap(m,brown); c=paint_on(c,smooth(.58,.70,v[:,1])*smooth(-.55,-.65,v[:,2]),pumice); return c
    m=bake(M,s,800,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the float: a hollow boat of pumice, prow and stern turned up, pitted right through
    U=np.linspace(-1,1,13); V_=np.linspace(-1,1,7)
    def hull(u,v,lift=0.):
        w=.50*(1-abs(u)**2.6)+.03; top=.82+.34*u*u*u*u+.06*max(0,-u)**3; depth=.40*(1-u*u)**.55+.04
        x=v*w; y=top-depth*(1-v*v)**.6+lift; z=.10+u*.80
        return V(x,y,z)
    out=np.array([[hull(u,v) for v in V_] for u in U])
    C=np.array([[shade if abs(v)<.4 else pumice for v in V_] for u in U])
    sheet(M,out,C,np.tile(wr,(len(U),len(V_),1)),.070,line=1.0)
    for j in(0,len(V_)-1): pipe(M,[p for p in out[:,j]],[.060]*len(U),lambda p:wr,(pumice,pumice),6,line=1.0,rings=26)
    deck=np.array([[V(v*(.46*(1-abs(u)**2.6)),.76+.20*u**4,.10+u*.72) for v in V_] for u in U])
    sheet(M,deck,np.array([[dk if abs(v)<.7 else shade for v in V_] for u in U]),np.tile(wr,(len(U),len(V_),1)),.020,line=0.)
    for i,(u,v,r) in enumerate(((-.55,.75,.085),(-.15,.62,.11),(.30,.80,.075),(.62,.58,.095),(-.35,.90,.06),(.05,.93,.055),(.48,.92,.05))):
        for q in(-1,1):
            p=hull(u,v*q); du=hull(u+.01,v*q)-p; dv=hull(u,(v+.01)*q)-p; nn=norm(np.cross(du,dv)); nn=nn if nn[0]*q>0 else -nn
            p=p+nn*.040
            lump(M,p,V(r,r*.28,r),nn,dk,wr,rng,8,3,.06,.5); lump(M,p+nn*.014,V(r*.6,r*.20,r*.6),nn,ember,wr,rng,7,3,.0,0.,.6); lump(M,p+nn*.024,V(r*.28,r*.14,r*.28),nn,hot,wr,rng,5,2,.0,0.,.9)
    # a little heap of hot stones for cargo
    for p,r,c in(((0,.84,.26),.13,shade),((.14,.80,.44),.09,pumice),((-.12,.80,.04),.095,ember)):
        lump(M,V(*p),V(r,r*.8,r),V(0,1,0),c,wr,rng,9,6,.18,.9,.5 if c is ember else 0.)
    # two thin walking pairs; the middle pair are broad oars
    feet=[V((-1 if i%2==0 else 1)*(.84,1.08,.84)[i//2],0,(-.58,.02,.62)[i//2]) for i in range(6)]
    _legs6(M,J,rng,feet,.052,brown,ember)
    for i in(2,3):
        q=-1 if i==2 else 1; l=_one(M,f"leg{i}l"); f=feet[i]
        lump(M,f+V(q*.02,.045,0),V(.17,.040,.26),V(0,1,0),ember,l,rng,12,5,.0,1.0)
        for dz in(-.13,0,.13): pipe(M,[f+V(-q*.10,.09,dz*.4),f+V(q*.12,.085,dz*1.4)],[.012,.008],lambda p,l=l:l,(dk,dk),4,line=0,rings=4)
    for q in(-1,1):
        p=[H+V(q*.09,.15,-.05),H+V(q*.17,.34,-.12),H+V(q*.31,.40,-.10)]
        pipe(M,p,[.024,.018,.015],lambda x:wh,(dk,dk),5,line=.6,rings=9); lump(M,p[-1],V(.055,.055,.055),V(0,1,0),ember,wh,rng,8,5,.1,.8,.4)
    pts=face(M,s,skin,H,.098,ember,"bright",aim=(.50,.16,-.85),lidc=dk)
    mouth(M,skin,on(s,H+V(0,-.07,0),norm(V(0,-.3,-1))),.038,.024,"head",dk,hexc("#4a1010"),hexc("#ff9a70"))
    finish(M,s,low=.35,stroke=.4)

HAND=dict(ysmirel=ysmirel,pyrrhion=pyrrhion,khazrun=khazrun,mirrit=mirrit,miravel=miravel,palefin=palefin,sootick=sootick,pumiro=pumiro)
