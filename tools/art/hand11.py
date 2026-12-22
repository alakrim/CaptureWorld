"""Hand-rebuilt beasts: six jellies with six shapes: a ribbon lantern, a lamp on stilts, a flower-skirt dancer,
a little hot-air drifter, a ribbon dancer in a ring of fire and a ring-shaped glass bloom."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import wmix, edge
from hand3 import mouth, on

def tails(M,J): return chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])

def ribbon(M,pts,widths,side,wf,cols,edgec,flut=.45,thick=.012,glow=0.,n=14):
    """a flat streamer along a spline, a second colour along its edges"""
    import locks
    sp=locks.Spine([V(*p) for p in pts]); U=np.linspace(0,1,n); K=(-1,-.55,0,.55,1); side=norm(V(*side))
    g=[];C=[];W=[]
    for u in U:
        o=sp.at(u); t=sp.tan(u); a=norm(side-t*np.dot(side,t)); wd=np.interp(u,np.linspace(0,1,len(widths)),widths)
        g.append([o+a*k*wd for k in K]); C.append([edgec if abs(k)>.8 else mix(cols[0],cols[1],u) for k in K]); W.append([wf(o) for k in K])
    g=np.array(g); C=np.array(C); W=np.array(W)
    sheet(M,g,C,W,thick,glow=glow,flut=np.array([[flut*u]*5 for u in U]),line=.9)
    for k in(0,4): edge(M,g[:,k],W[:,k],thick*.7,edgec,flut,glow)

def ring(c,R,axis,n=29,a0=0.,a1=2*np.pi):
    up=norm(axis); a=norm(np.cross(up,V(.3,.2,.9))); b=np.cross(up,a)
    return [c+(a*np.cos(t)+b*np.sin(t))*R for t in np.linspace(a0,a1,n)]

def salvine(b,s,J,M,rng):
    main,belly,acc=cols_of(b); gold=main; cream=mix(belly,hexc("#ffe8a8"),.35); teal=acc; dk=mix(gold,hexc("#4a2a08"),.6); warm=mix(gold,hexc("#ff9a3c"),.45)
    H=V(0,1.04,0)
    s.ell(H,V(.34,.36,.33),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; a=np.arctan2(x,-z); c=cmap(m,gold)
        c=paint_on(c,smooth(.30,.14,np.sqrt(x*x+(y-1.0)**2))*smooth(-.1,-.2,z),cream)
        c=paint_on(c,smooth(.90,.99,np.abs(np.sin(a*4)))*.8,warm)
        return c
    m=bake(M,s,820,.022,colour,); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wh=_one(M,"head"); wt=tails(M,J)
    # bamboo-like ribs, a teal cap with a loop, a teal foot ring and a little flame inside
    for k in range(8):
        a=(k+.5)*np.pi/4
        if np.cos(a)>.9: continue
        pipe(M,[s.surf(H,norm(V(np.sin(a)*np.cos(t),np.sin(t),-np.cos(a)*np.cos(t)))) for t in np.linspace(-1.1,1.1,9)],[.008]+[.016]*7+[.008],lambda p:wh,(warm,warm),4,line=.4,rings=14)
    for y,R,w in((1.375,.15,wh),(.705,.17,wr)):
        lump(M,V(0,y,0),V(R,.055,R),V(0,1,0),teal,w,rng,14,5,.0,.9)
        pipe(M,ring(V(0,y+.02 if y<1 else y-.02,0),R*1.02,V(0,1,0),21),[.020]*21,lambda p,w=w:w,(cream,cream),5,line=.8,rings=26)
    pipe(M,ring(V(0,1.50,0),.085,V(0,0,1),17),[.022]*17,lambda p:wh,(teal,teal),6,line=.9,rings=22)
    lump(M,V(0,.62,0),V(.075,.11,.075),V(0,1,0),hexc("#fff0a0"),wr,rng,10,7,.03,.3,.95)
    # four long ribbons and two fine threads
    for k,(x,z,L) in enumerate(((-.17,-.08,1.0),(.17,-.08,.92),(-.08,.13,.82),(.09,.14,.90))):
        q=1 if x>0 else -1
        ribbon(M,[V(x*.7,.70,z),V(x*1.5,.50,z+.02),V(x*.9+q*.05,.30,z+.10),V(x*1.7,.14,z+.14),V(x*2.0,.70-L*.66,z+.24)],[.045,.065,.05,.035,.008],(1,0,.25*q),wt,(cream,gold) if k<2 else (gold,warm),teal,.5,.011,.1)
    for x in(-.05,.05): pipe(M,[V(x,.60,0),V(x*2,.36,-.03),V(x*.5,.20,.02),V(x*3,.02,.06)],[.010,.008,.006,.004],wt,(teal,teal),4,flut=.5,line=.3,rings=14)
    pts=face(M,s,skin,H,.105,teal,"gentle",aim=(.40,-.02,-.92),lidc=dk)
    mouth(M,skin,on(s,(0,.90,0),(0,0,-1)),.038,.028,dk,hexc("#6a2a10"),hexc("#f07a5a")) if False else faces.stroke(M,skin,[s.surf(H,norm(V(x,-.50+1.6*x*x,-1))) for x in np.linspace(-.16,.16,7)],V(0,0,-1),.012,"head",dk,lift=.008)
    finish(M,s,low=.4,stroke=.35)

def panacell(b,s,J,M,rng):
    main,belly,acc=cols_of(b); orange=main; cream=belly; teal=acc; dk=mix(orange,hexc("#3a1406"),.6); deep=mix(teal,hexc("#0a3840"),.45); lamp=hexc("#fff3b0")
    H=V(0,1.36,0)
    s.ell(V(0,1.36,0),V(.36,.33,.34),"head","body",.05); s.cone(V(0,1.50,0),V(0,1.84,0),.27,.11,"head","body",.16); s.ell(V(0,1.10,0),V(.30,.12,.29),"root","body",.10)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; a=np.arctan2(x,-z); c=cmap(m,orange)
        c=paint_on(c,smooth(1.20,1.12,y),cream)
        c=paint_on(c,smooth(.33,.20,np.sqrt((x*.9)**2+(y-1.34)**2))*smooth(-.1,-.2,z),cream)
        pane=smooth(.55,.75,np.cos(a*6))*smooth(1.55,1.60,y)*smooth(1.76,1.70,y); c=paint_on(c,pane,lamp)
        return c
    m=bake(M,s,1700,.024,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wh=_one(M,"head")
    # the lamp's roof, finial and brim
    lump(M,V(0,1.86,0),V(.17,.07,.17),V(0,1,0),deep,wh,rng,14,6,.0,.9)
    M.crystal(V(0,1.90,0),V(0,1,0),.20,.062,"head",teal,WHITE,.8,6)
    for y,R in((1.555,.305),(1.16,.34)):
        pipe(M,ring(V(0,y,0),R,V(0,1,0)),[.028]*29,lambda p:wh if y>1.3 else wr,(teal,teal),6,line=.9,rings=40)
    for k in range(10):
        a=2*np.pi*(k+.5)/10; p=V(np.sin(a)*.33,1.13,np.cos(a)*.33)
        leaf(M,p,norm(V(np.sin(a)*.45,-1,np.cos(a)*.45)),V(np.sin(a),0,np.cos(a)),.17,.075,wr,cream,teal,orange,flut=.3,droop=.0)
    # four jointed stilts, standing wide like a wading crab
    for qx,qz in((-1,-1),(1,-1),(-1,1),(1,1)):
        hip=V(qx*.18,1.08,qz*.14); knee=V(qx*.56,1.06,qz*.36); ankle=V(qx*.52,.45,qz*.42); tip=V(qx*.62,.035,qz*.50)
        pipe(M,[hip,(hip+knee)*.5+V(0,.09,0),knee],[.080,.062,.055],lambda p:wr,(cream,orange),8,line=1.0,rings=10)
        pipe(M,[knee,(knee+ankle)*.5+V(qx*.02,0,0),ankle],[.056,.040,.034],lambda p:wr,(orange,orange),7,line=1.0,rings=9)
        pipe(M,[ankle,tip],[.036,.014],lambda p:wr,(deep,deep),6,line=1.0,rings=5)
        for j,c in((knee,teal),(ankle,cream)): lump(M,j,V(.072,.072,.072),V(0,1,0),c,wr,rng,10,7,.0,1.0)
    # two long healing arms, soft, with leaf-shaped hands
    for q,name in((-1,"tail1"),(1,"tail1")):
        pts=[V(q*.28,1.14,-.14),V(q*.50,.90,-.34),V(q*.40,.64,-.54),V(q*.22,.66,-.70)]
        wf=chain(M,[J["root"],V(q*.45,.86,-.36),V(q*.30,.62,-.62)],["root","tail1","tail2"])
        pipe(M,pts,[.070,.055,.040,.030],wf,(cream,teal),8,flut=.2,line=1.0,rings=18)
        for d in((0,-.2,-1),(-q*.7,-.1,-.7),(q*.6,-.3,-.6)):
            leaf(M,pts[-1],norm(V(*d)),V(0,1,0),.19,.06,_one(M,"tail2"),teal,mix(teal,WHITE,.45),deep,flut=.2,droop=.1,line=.9)
    for x in(-.10,.02,.12): pipe(M,[V(x,1.05,.05),V(x*1.6,.80,.10),V(x*.8,.55,.06),V(x*2,.34,.12)],[.022,.016,.011,.006],tails(M,J),(cream,teal),5,flut=.5,line=.5,rings=14)
    pts=face(M,s,skin,H,.098,teal,"calm",aim=(.40,-.03,-.92),lidc=dk)
    for p in pts: brow(M,skin,p,.098,deep,-.10,H,1.22)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.55+1.4*x*x,-1))) for x in np.linspace(-.17,.17,7)],V(0,0,-1),.012,"head",dk,lift=.008)
    finish(M,s,low=.35,stroke=.35)

def daisel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); cream=mix(main,hexc("#ffe49a"),.3); pink=belly; leafg=acc; dk=mix(pink,hexc("#4a0a28"),.6); gold=hexc("#ffcb3a"); skinc=hexc("#ffecd2"); deep=mix(pink,hexc("#d4407a"),.5)
    H=V(0,1.20,0)
    s.ell(H,V(.25,.23,.23),"head","body",.05); s.cone(V(0,.99,0),V(0,.78,0),.085,.13,"chest","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,skinc); c=paint_on(c,smooth(.99,.95,y),leafg)
        for q in(-1,1): c=paint_on(c,smooth(.085,.04,np.linalg.norm(v-V(q*.15,1.12,-.17),axis=1))*.8,pink)
        return c
    m=bake(M,s,900,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # an upturned bellflower for a hat: five deep petals curling out at the tips
    lump(M,V(0,1.38,.03),V(.255,.15,.245),V(0,1,.15),pink,wh,rng,16,8,.02,.9)
    for k in range(6):
        a=2*np.pi*k/6+np.pi/6; out=V(np.sin(a),0,-np.cos(a))
        leaf(M,V(0,1.43,.03)+out*.17,norm(out+V(0,-.30+(.45 if np.cos(a)>.5 else 0),0)),V(0,1,0),.30,.15,wh,pink,mix(pink,WHITE,.6),deep,flut=.2,droop=-.22)
    pipe(M,[V(0,1.51,.03),V(.02,1.62,.02),V(.09,1.68,-.02)],[.032,.022,.014],lambda p:wh,(leafg,leafg),6,line=.9,rings=8); lump(M,V(.10,1.69,-.02),V(.040,.040,.040),V(0,1,0),gold,wh,rng,8,6,.0,1.0,.4)
    # the skirt: two tiers of petals flaring as it spins
    for tier,n,y,L,W,lift,col,tip in((0,9,.82,.50,.17,-.42,cream,pink),(1,7,.89,.33,.14,-.55,pink,cream)):
        for k in range(n):
            a=2*np.pi*(k+.5*tier)/n; out=V(np.sin(a),0,np.cos(a)); w=wmix(M,(("root",.6),("tail1",.4)))
            leaf(M,V(0,y,0)+out*.08,norm(out+V(0,lift,0)),V(0,1,0),L,W,w,col,tip,mix(col,deep,.4),flut=.3,droop=-.10)
    pipe(M,ring(V(0,.87,0),.12,V(0,1,0),21),[.030]*21,lambda p:wr,(leafg,leafg),6,line=.8,rings=26)
    # two dancing arms, one raised, holding pollen puffs
    for q,pts in((-1,[V(-.09,.95,0),V(-.30,.95,-.04),V(-.44,1.12,-.08),V(-.46,1.32,-.08)]),(1,[V(.09,.95,0),V(.32,.86,-.06),V(.52,.86,-.12),V(.66,1.00,-.14)])):
        pipe(M,pts,[.040,.030,.024,.020],lambda p:wc,(leafg,skinc),6,line=1.0,rings=14)
        lump(M,pts[-1],V(.070,.070,.070),V(0,1,0),gold,wc,rng,10,7,.10,.9,.35)
        for d in((q*.3,1,0),(q,.2,0),(-q*.4,.8,-.4)): pipe(M,[pts[-1],pts[-1]+norm(V(*d))*.14],[.008,.006],lambda p:wc,(cream,cream),4,flut=.4,line=0,rings=4); lump(M,pts[-1]+norm(V(*d))*.14,V(.022,.022,.022),V(0,1,0),gold,wc,rng,6,4,.0,.3,.6)
    # pollen threads below
    wt=tails(M,J)
    for k,(x,z) in enumerate(((-.15,0),(-.05,.10),(.07,-.06),(.16,.05),(0,-.02))):
        L=.62+.12*(k%2); pts=[V(x*.6,.76,z),V(x*1.2,.54,z+.03),V(x*.7,.34,z+.08),V(x*1.6,.76-L,z+.14)]
        pipe(M,pts,[.020,.013,.009,.005],wt,(leafg,cream),5,flut=.5,line=.5,rings=14); lump(M,pts[-1],V(.035,.042,.035),V(0,1,0),gold if k%2 else pink,_one(M,"tail3"),rng,8,6,.0,.6,.45)
    pts=face(M,s,skin,H,.092,leafg,"bright",aim=(.44,-.06,-.90),lidc=dk)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.50+1.3*x*x,-1))) for x in np.linspace(-.20,.20,7)],V(0,0,-1),.012,"head",dk,lift=.008)
    finish(M,s,low=.4,stroke=.3)

def cindle(b,s,J,M,rng):
    main,belly,acc=cols_of(b); violet=main; cream=mix(belly,hexc("#ffdcae"),.3); gold=acc; dk=mix(violet,hexc("#14042a"),.6); deep=mix(violet,hexc("#4a1c8a"),.45); hot=hexc("#ff8a2a")
    H=V(0,1.16,0)
    s.ell(H,V(.42,.40,.40),"head","body",.05); s.cone(V(0,1.02,0),V(0,.72,0),.30,.11,"head","body",.14)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; a=np.arctan2(x,-z); c=cmap(m,violet)
        c=paint_on(c,smooth(-.15,.15,np.cos(a*7+np.pi))*smooth(.72,.8,y),deep)
        c=paint_on(c,smooth(.36,.24,np.sqrt(x*x+(y-1.12)**2))*smooth(-.15,-.25,z),cream)
        c=paint_on(c,smooth(1.44,1.50,y)+smooth(.86,.80,y),gold)
        return c
    m=bake(M,s,1500,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wh=_one(M,"head")
    pipe(M,ring(V(0,.73,0),.13,V(0,1,0),21),[.035]*21,lambda p:wr,(gold,gold),6,line=1.0,rings=26)
    # the warm flame it carries under its mouth, and the little charred bowl that holds it
    for x,z in((-.11,0),(.11,0),(0,.11)): pipe(M,[V(x,.72,z),V(x*.55,.56,z*.55)],[.012,.010],lambda p:wr,(dk,dk),4,line=.4,rings=4)
    lump(M,V(0,.52,0),V(.12,.07,.12),V(0,1,0),hexc("#6a4030"),wr,rng,12,6,.04,1.0)
    lump(M,V(0,.63,0),V(.075,.105,.075),V(0,1,0),hot,wr,rng,10,7,.08,.3,.95); lump(M,V(0,.61,-.02),V(.042,.07,.042),V(0,1,0),hexc("#fff2a0"),wr,rng,8,6,.03,0.,.95)
    # a smoke ring rising over its head, and sparks
    for k,p in enumerate(ring(V(.02,1.80,.02),.23,V(.08,1,-.55),13)[:-1]):
        r=.074 if k%2 else .060; lump(M,p,V(r,r*.85,r),V(0,1,0),cream,wh,rng,8,5,.08,.6,.2)
    for x,y in((-.08,1.68),(.10,2.05),(-.36,1.88),(.40,1.72)): M.crystal(V(x,y,0),V(0,1,0),.075,.022,"head",gold,WHITE,.9,4)
    # curled steering threads
    wt=tails(M,J)
    for q,x,z in((-1,-.22,0),(1,.22,0),(-1,-.08,.18),(1,.08,.18)):
        pts=[V(x*.8,.84,z),V(x*1.6,.58,z+.02),V(x*2.0,.34,z+.06)]
        for k in range(7):
            t=k*1.0; R=.10*(1-k/9); pts.append(V(x*2.0+q*(R*np.sin(t)+.05),.34-.04*k/6-R*(1-np.cos(t))*.7,z+.08))
        pipe(M,pts,[.038,.026,.018,.014,.009,.005],wt,(violet,gold),6,flut=.4,line=.8,rings=26)
    pts=face(M,s,skin,H,.120,gold,"bright",aim=(.40,-.05,-.92),lidc=dk)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.48+1.4*x*x,-1))) for x in np.linspace(-.17,.17,7)],V(0,0,-1),.014,"head",dk,lift=.008)
    finish(M,s,low=.4,stroke=.35)

def pyrelle(b,s,J,M,rng):
    main,belly,acc=cols_of(b); violet=main; rose=mix(belly,hexc("#ff9ec8"),.3); gold=acc; dk=mix(violet,hexc("#0e0220"),.6); hot=hexc("#ff7a2a"); skinc=mix(belly,WHITE,.15); light=mix(violet,hexc("#b070ff"),.5)
    H=V(0,1.52,-.03)
    s.ell(H,V(.215,.205,.20),"head","body",.05); s.cone(V(0,1.34,0),V(0,1.14,0),.085,.14,"chest","body",.08); s.ell(V(0,1.12,0),V(.15,.12,.13),"root","body",.09)
    s.cone(V(0,1.08,0),J["tail1"]+V(0,-.08,.02),.13,.09,"root","body",.08); s.cone(J["tail1"]+V(0,-.08,.02),J["tail2"]+V(.08,-.02,.06),.09,.050,"tail1","body",.05); s.cone(J["tail2"]+V(.08,-.02,.06),J["tail3"]+V(-.04,0,.12),.050,.008,"tail2","body",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,violet)
        d=np.sqrt((x/.20)**2+((y-1.50)/.19)**2); c=paint_on(c,smooth(1.0,.88,d)*smooth(-.08,-.13,z),skinc)
        c=paint_on(c,smooth(.45,.8,np.sin(y*19+x*8))*smooth(1.05,.90,y),rose); c=paint_on(c,smooth(.45,.20,y),gold)
        return c
    m=bake(M,s,1100,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # flame hair swept up
    for d,L,W,c in(((0,1,.25),.52,.12,(violet,gold)),((-.55,.85,.3),.42,.10,(violet,hot)),((.55,.85,.3),.42,.10,(violet,hot)),((-1,.35,.35),.30,.085,(light,rose)),((1,.35,.35),.30,.085,(light,rose)),((0,.55,1),.42,.11,(light,gold))):
        d=norm(V(*d)); p=H+d*.16+V(0,.02,.03)
        leaf(M,p,d,V(0,0,-1),L,W,wh,c[0],c[1],mix(c[0],dk,.3),flut=.45,droop=-.10)
    # ribbon arms thrown wide: one sweeping up, one down, like a dancer mid-turn
    for q,pts in((-1,[V(-.09,1.28,0),V(-.40,1.22,-.02),V(-.68,1.34,-.04),V(-.80,1.64,.0),V(-.66,1.90,.08),V(-.42,1.96,.14)]),(1,[V(.09,1.28,0),V(.42,1.30,-.02),V(.72,1.10,-.04),V(.86,.80,.02),V(.74,.52,.10),V(.48,.44,.18)])):
        wf=chain(M,[pts[0],V(q*.55,1.25 if q<0 else 1.2,0),pts[-2]],["chest","chest","tail1"])
        ribbon(M,pts,[.028,.055,.085,.095,.060,.008],(0,.6,-1) if False else (.35*q,1,-.2),wf,(violet,rose),gold,.35,.014,.15,20)
    # the ring of fire it draws round its waist
    ax=V(.28,1,-.22); C=V(0,1.06,0); R=ring(C,.56,ax,37)
    pipe(M,R,[.030]*37,lambda p:wr,(hot,hot),6,glow=.85,flut=.1,line=.6,rings=56)
    pipe(M,ring(C,.56,ax,37),[.012]*37,lambda p:wr,(hexc("#fff2a0"),hexc("#fff2a0")),4,glow=.95,line=0,rings=56) if False else None
    for k in range(14):
        p=R[int(k*36/14)]; o=norm(p-C); t=norm(np.cross(ax,o))
        leaf(M,p,norm(o*.55-t*.8+norm(ax)*.35),norm(ax),.24 if k%2 else .16,.060,wr,hot,gold,hexc("#d8401a"),flut=.5,droop=.0,line=.6)
    pts=face(M,s,skin,H,.085,gold,"proud",aim=(.44,-.04,-.90),lidc=dk)
    for p in pts: brow(M,skin,p,.085,dk,.14,H,1.25)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.52+1.2*x*x,-1))) for x in np.linspace(-.17,.17,7)],V(0,0,-1),.010,"head",dk,lift=.008)
    finish(M,s,low=.4,stroke=.3)

def medupe(b,s,J,M,rng):
    main,belly,acc=cols_of(b); lime=main; pale=mix(belly,hexc("#d8ff9a"),.3); violet=acc; dk=mix(violet,hexc("#10021c"),.5); deep=mix(lime,hexc("#3a8a2a"),.45)
    C=V(0,1.00,0); R=.40
    A=np.linspace(0,2*np.pi,17)
    for a,b_ in zip(A,A[1:]):
        pa=C+V(np.sin(a)*R,np.cos(a)*R,0); pb=C+V(np.sin(b_)*R,np.cos(b_)*R,0)
        s.cone(pa,pb,.135+.055*max(0,np.cos(a)),.135+.055*max(0,np.cos(b_)),"head" if pa[1]>C[1]-.1 else "root","body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,lime); r=np.sqrt(x*x+(y-1.0)**2)
        c=paint_on(c,smooth(.36,.28,r),violet); c=paint_on(c,smooth(.075,.02,np.abs(r-.43))*smooth(.0,-.08,z),pale)
        a=np.arctan2(x,y-1.0); c=paint_on(c,smooth(.45,.52,r)*smooth(.6,.9,np.sin(a*9))*.8,deep)
        return c
    m=bake(M,s,2000,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wh=_one(M,"head")
    # beads of charge round the glass ring, a thread of current across the hole
    for k in range(12):
        a=2*np.pi*(k+.5)/12
        if np.cos(a)>.55: continue
        d=V(np.sin(a),np.cos(a),0); lump(M,C+d*(R+.135+.02),V(.050,.050,.050),d,violet,wh if np.cos(a)>-.2 else wr,rng,9,6,.0,1.0,.5)
    pipe(M,[C+V(x,y,0) for x,y in((-.29,.02),(-.14,.10),(-.04,-.06),(.08,.07),(.17,-.05),(.29,.0))],[.016]*6,lambda p:wr,(pale,WHITE),4,glow=.95,flut=.2,line=.4,rings=16)
    for x,y,d in((-.34,1.48,(-.5,1,0)),(0,1.59,(0,1,0)),(.34,1.48,(.5,1,0))): M.crystal(V(x*.9,y-.03,0),norm(V(*d)),.20,.045,"head",violet,pale,.6,4)
    # zigzag stinging threads
    wt=tails(M,J)
    for k,(x,z,L) in enumerate(((-.34,0,.62),(-.20,.08,.80),(-.06,-.06,.70),(.09,.07,.84),(.22,-.05,.66),(.35,.02,.56))):
        y=.80-.06*np.cos(x*3); pts=[V(x,y,z)]
        for i in range(1,6): pts.append(V(x+(.055 if i%2 else -.055)+x*i*.05,y-L*i/5,z+.03*i))
        for i in range(5): pipe(M,[pts[i],pts[i+1]],[.022*(1-i/7),.022*(1-(i+1)/7)],wt,(violet if i%2 else lime,violet),5,flut=.3,line=.8,rings=4)
        lump(M,pts[-1],V(.030,.030,.030),V(0,1,0),pale,_one(M,"tail3"),rng,7,5,.0,.3,.9)
    ey=[]
    for q in(-1,1):
        p=skin.cast(V(q*.15,1.385,-.19),V(0,0,-1),.3); ey.append(p); faces.eye(M,skin,p,norm(V(q*.12,.12,-1)),.095,violet,"eyes","bright",V(0,1.2,.1),dk)
    s.bones["eyes"]=(np.mean(ey,0),"head")
    faces.stroke(M,skin,[skin.cast(V(x,1.265+1.6*x*x,-.17),V(0,0,-1),.3) for x in np.linspace(-.07,.07,6)],V(0,0,-1),.012,"head",dk,lift=.008)
    finish(M,s,low=.4,stroke=.3)

HAND=dict(salvine=salvine,panacell=panacell,daisel=daisel,cindle=cindle,pyrelle=pyrelle,medupe=medupe)
