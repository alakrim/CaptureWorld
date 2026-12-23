"""Hand-rebuilt beasts: a sea legend that lives under the drowned bell, a creature whose body is its water jar, and three
fliers with three outlines (a lantern ribbon, a fen needle, a storm kite)."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
import locks
from hero import leaf, bake, _one, add
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import wmix, edge
from hand3 import on, mouth
from hand5 import circle

def lathe(M,c,prof,colf,w,seg=28,gap=0.,thick=.05,inner=None,line=1.0,glow=0.,wavy=0.,lobes=0):
    """a turned shape (bell, jar): prof is (radius, height) pairs from bottom to top; gap(y) opens a doorway facing front"""
    A=np.linspace(0,2*np.pi,seg+1); P=np.array(prof,float); n=len(P)
    d=np.gradient(P,axis=0); nr=norm(np.stack([d[:,1],-d[:,0]],1))   # outward in (r,y)
    g=np.zeros((n,seg+1,3)); N=np.zeros_like(g)
    for i,(r,y) in enumerate(P):
        op=gap(y) if callable(gap) else gap
        for k,a in enumerate(A):
            t=k/seg; a_=np.pi+op+t*(2*np.pi-2*op)   # angle 0 is the back (+z), pi the front
            lob=1+wavy*(1-i/(n-1))*np.cos(a_*lobes)
            dr=V(np.sin(a_),0,np.cos(a_)); g[i,k]=c+dr*r*lob+V(0,y,0); N[i,k]=norm(dr*nr[i,0]+V(0,nr[i,1],0))
    F=[]
    for i in range(n-1):
        for k in range(seg): q=i*(seg+1)+k; F+=[(q,q+1,q+seg+1),(q+1,q+seg+2,q+seg+1)]
    for side,cf in((1,colf),(-1,inner or colf)):
        C=np.array([[cf(i/(n-1),k/seg,g[i,k]) for k in range(seg+1)] for i in range(n)])
        Q=(g-N*thick*(0 if side>0 else 1)).reshape(-1,3); NN=(N*side).reshape(-1,3)
        add(M,Q,F,NN,C.reshape(-1,3),w,glow,0.,line,geo=NN)
    return g,N

def arm(M,pts,rads,wf,col,under,tip,rng,suck=True,sides=6,flut=0.,rings=18):
    """a curling arm with a paler underside and a row of round suckers"""
    pipe(M,pts,rads,wf,(col,col,tip),sides,flut=flut,line=1.0,rings=rings)
    if suck:
        S=locks.Spine([V(*p) for p in pts])
        for u in np.linspace(.22,.86,4):
            o=S.at(u); t=S.tan(u); a=norm(np.cross(t,V(0,1,0))); d=norm(np.cross(a,t)); d=-d if d[1]>0 else d
            r=np.interp(u,np.linspace(0,1,len(rads)),rads)
            lump(M,o+d*r*.86,V(r*.40,r*.22,r*.40),d,under,wf(o),rng,6 if rings==18 else 5,3 if rings==18 else 2,.0,0.)

def thalimar(b,s,J,M,rng):
    main,belly,acc=cols_of(b); deep=mix(main,hexc("#1c4a78"),.35); foam=belly; gold=acc; dk=mix(main,hexc("#01040c"),.5); bronze=hexc("#8a7a3e"); verd=hexc("#3f9a86"); brass=hexc("#d8b45a"); skin_=mix(main,hexc("#2a7aa0"),.45)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,.92,-.20)
    s.ell(H,V(.34,.29,.30),"head","body",.05); s.ell(V(0,.66,.02),V(.34,.22,.34),"root","body",.12)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,skin_); c=paint_on(c,smooth(.74,.66,y)+smooth(.19,.08,np.sqrt(x*x+((y-.82)*1.2)**2))*smooth(-.35,-.45,z),foam)
        c=paint_on(c,smooth(.86,.97,np.sin(x*21)*np.sin(z*19)+.5*np.sin(y*27))*smooth(.8,1.0,y),gold)
        return c
    m=bake(M,s,800,.024,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the drowned bell it wears as a hood: flared mouth, waist, shoulder and crown, open in front like a cowl
    prof=((.90,.66),(.80,.76),(.66,.92),(.57,1.14),(.53,1.38),(.50,1.58),(.42,1.74),(.27,1.84),(.06,1.88))
    def col(t,u,p):
        c=mix(bronze,verd,smooth(.35,.75,np.sin(p[0]*5.1+p[1]*3.3)*np.sin(p[2]*4.3-p[1]*6.1)*.5+.5))
        if t<.08 or .80<t<.90: c=brass
        if abs(t-.36)<.05: c=brass if (int(u*44))%2==0 else mix(brass,bronze,.6)
        return c
    op=lambda y:float(np.interp(y,(.66,.92,1.14,1.36,1.52,1.62),(1.02,.86,.74,.56,.24,.0)))
    g,N=lathe(M,V(0,0,.04),prof,col,wc,22,op,.06,lambda t,u,p:mix(dk,deep,t*.6))
    for k in(0,22): pipe(M,[g[i,k] for i in range(6)],[.048]*6,lambda p:wc,(brass,brass),5,line=.9,rings=10)
    pipe(M,list(g[0]),[.052]*23,lambda p:wc,(brass,brass),5,line=1.0,rings=32)
    # the crown loop, hung with weed and a length of chain from the fallen tower
    pipe(M,[V(np.sin(a)*.17,1.90+np.cos(a)*.17,.04) for a in np.linspace(-2.0,2.0,11)],[.055]*11,lambda p:wc,(brass,brass),6,line=1.0,rings=12)
    for k in range(5):
        y=2.08-k*.0; c=V(.10+k*.085,2.02-k*.075-k*k*.012,.06)
        pipe(M,[c+(V(np.cos(a)*.05,np.sin(a)*.05,0) if k%2 else V(np.cos(a)*.05,0,np.sin(a)*.05)) for a in np.linspace(0,2*np.pi,9)],[.016]*9,lambda p:wc,(bronze,brass),3,line=.5,rings=8)
    for k,(a,L) in enumerate(((2.2,.55),(2.8,.75),(3.6,.0),(-2.3,.62),(-2.9,.45),(1.5,.40),(-1.6,.50))):
        if L==0: continue
        d=V(np.sin(a),0,np.cos(a))*.51; p=V(0,1.62,.04)+d
        pipe(M,[p,p+d*.18+V(0,-L*.4,0),p+d*.28+V(.04,-L*.7,0),p+d*.34+V(-.02,-L,0)],[.036,.026,.018,.006],lambda q:wc,(hexc("#2a6a3a"),hexc("#7ac86a")),3,flut=.4,line=.6,rings=7)
    # rings of sound spreading from the mouth of the bell
    for R,y,t,c in((1.12,.62,.022,foam),(1.34,.55,.016,gold)):
        for a0 in(-.9,1.2,3.3):
            pipe(M,[V(np.sin(a)*R,y,.04+np.cos(a)*R) for a in np.linspace(a0,a0+1.35,9)],[.004]+[t]*7+[.004],lambda p:wr,(c,c),3,glow=.85,flut=.2,line=0,rings=12)
    # eight long arms spilling from under the bell, curling up at the tips; one reaches back up to strike
    ANG=[(.096,-.166),(.233,-.069),(.233,.069),(.096,.166),(-.096,.166),(-.233,.069),(-.233,-.069),(-.096,-.166)]
    for i,(ax,az) in enumerate(ANG):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); d=norm(V(ax,0,az)); side=np.cross(V(0,1,0),d)*(1 if i%2 else -1)
        L=1.52 if i%2==0 else 1.24
        pts=[J[f"leg{i}u"],d*.62+V(0,.36,0),d*(L*.74)+V(0,.085,0),d*L+side*.20+V(0,.07,0),d*(L*.98)+side*.40+V(0,.20,0),d*(L*.84)+side*.34+V(0,.30,0)]
        arm(M,pts,[.150,.120,.085,.056,.036,.018],lambda p,u=u,l=l,d=d:u if np.dot(p,d)<.62 else l,skin_,foam,gold,rng,i in(0,1,6,7,2,5))
    pts=[V(.24,.70,-.22),V(.62,.86,-.52),V(.56,1.28,-.66),V(.30,1.52,-.54),V(.20,1.40,-.46)]
    arm(M,pts,[.10,.085,.068,.050,.030],lambda p:wh,skin_,foam,gold,rng,False)
    lump(M,pts[-1],V(.085,.085,.085),V(0,1,0),gold,wh,rng,11,7,.0,1.0,.5)
    pts_=face(M,s,skin,H,.130,gold,"proud",aim=(.46,.04,-.89),lidc=dk)
    for p in pts_: brow(M,skin,p,.130,foam,.14,H,1.22)
    g_=s.surf(H,norm(V(0,.62,-1))); M.crystal(g_-V(0,0,-.02),norm(V(0,.3,-1)),.13,.065,"head",gold,WHITE*.95,.9,6)
    for q in(-1,1): pipe(M,[s.surf(H,norm(V(q*.12,-.35,-1))),H+V(q*.16,-.20,-.33),H+V(q*.30,-.34,-.34),H+V(q*.42,-.30,-.30)],[.040,.028,.018,.005],lambda p:wh,(foam,skin_),6,flut=.3,line=.7,rings=12)
    finish(M,s,low=.3,stroke=.45)

def amphorel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); plum=main; sand=belly; coral=acc; aqua=hexc("#12647a"); dk=mix(plum,hexc("#032a2c"),.6); clay=hexc("#a8dde4"); water=hexc("#7ae0ee"); cream=mix(belly,WHITE,.3)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,1.62,-.06)
    s.ell(H,V(.30,.26,.27),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum); c=paint_on(c,smooth(.20,.11,np.sqrt(x*x+((y-1.55)*1.3)**2))*smooth(-.2,-.28,z),sand)
        c=paint_on(c,smooth(.84,.97,np.sin(x*23+z*5)*np.sin(z*21-y*9))*smooth(1.66,1.76,y),aqua)
        return c
    m=bake(M,s,640,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the jar it has become: a broad-bellied water jar with painted bands, a flared lip and two loop handles
    prof=((.10,.34),(.28,.40),(.45,.56),(.57,.80),(.58,.98),(.49,1.17),(.33,1.30),(.27,1.38),(.33,1.46),(.39,1.50))
    def col(t,u,p):
        y=p[1]; a=np.arctan2(p[0],p[2]); c=mix(clay,WHITE,smooth(.7,1.3,y)*.3)
        if y<.46: c=plum
        if .60<y<.70: c=cream if ((a/(2*np.pi)*14+(y-.60)*10)%1)<.5 else plum
        if .70<=y<.74 or .56<y<=.60 or 1.06<y<1.12: c=dk
        wave=.90+.07*np.sin(a*7)
        if abs(y-wave)<.05: c=aqua
        if 1.12<=y<1.24: c=mix(clay,sand,.5)
        if y>1.42: c=aqua
        return c
    lathe(M,V(0,0,0),prof,col,wc,20,0.,.05,lambda t,u,p:dk)
    pipe(M,[V(np.sin(a)*.39,1.50,np.cos(a)*.39) for a in np.linspace(0,2*np.pi,27)],[.040]*27,lambda p:wc,(aqua,aqua),5,line=1.0,rings=28)
    for q in(-1,1):
        pipe(M,[V(q*.30,1.36,0),V(q*.60,1.42,0),V(q*.72,1.22,0),V(q*.66,1.02,0),V(q*.52,.94,0)],[.058,.062,.062,.058,.052],lambda p:wc,(sand,clay),6,line=1.0,rings=10)
    lathe(M,V(0,0,0),((.02,1.36),(.30,1.42)),lambda t,u,p:water,wc,14,0.,.01,None,.3,.35)
    # water slopping over the lip, and drops it has called down
    for a,L in((-2.5,.30),(2.2,.22)):
        d=V(np.sin(a),0,np.cos(a)); p=d*.39+V(0,1.49,0)
        pipe(M,[p,p+d*.07+V(0,-.06,0),p+d*.09+V(0,-L,0)],[.040,.034,.022],lambda x:wc,(water,cream),4,glow=.25,flut=.25,line=.6,rings=6); lump(M,p+d*.09+V(0,-L-.03,0),V(.036,.046,.036),V(0,1,0),water,wc,rng,7,4,.0,.8,.3)
    for x,y,z,r in((-.54,1.86,0,.050),(.58,1.72,-.10,.040),(.40,2.02,.05,.032)): lump(M,V(x,y,z),V(r,r*1.35,r),V(0,1,0),water,wc,rng,7,4,.0,.9,.45)
    # a drum skin of its old clear shell, tipped back behind its head like a parasol
    c=V(0,1.92,.22); d=norm(V(0,.6,.8)); a=V(1,0,0); bb=norm(np.cross(d,a))
    ringp=[c+(a*np.cos(t)+bb*np.sin(t))*.34 for t in np.linspace(0,2*np.pi,23)]
    lump(M,c,V(.33,.12,.33),d,mix(aqua,WHITE,.45),wh,rng,14,6,.0,.8,.12)
    pipe(M,ringp,[.036]*23,lambda p:wh,(plum,plum),4,line=1.0,rings=21)
    sp=[c+d*.125+(a*np.cos(t)+bb*np.sin(t))*r for t,r in zip(np.linspace(0,11.,26),np.linspace(.0,.24,26))]
    pipe(M,sp,[.020]*26,lambda p:wh,(aqua,aqua),3,line=.4,rings=22)
    # eight arms from the base: six to walk on, two raised to drum its sides
    ANG=[(.083,-.166),(.2,-.069),(.2,.069),(.083,.166),(-.083,.166),(-.2,.069),(-.2,-.069),(-.083,-.166)]
    for i,(ax,az) in enumerate(ANG):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); d=norm(V(ax,0,az)); side=np.cross(V(0,1,0),d)*(1 if i%2 else -1)
        if i in(0,7):
            q=1 if i==0 else -1
            pts=[V(q*.16,.44,-.16),V(q*.56,.50,-.42),V(q*.70,.84,-.50),V(q*.50,1.02,-.55),V(q*.36,.96,-.58)]
            arm(M,pts,[.105,.085,.066,.050,.040],lambda p,u=u,l=l:u if p[1]<.62 else l,plum,sand,aqua,rng,True,rings=13)
            lump(M,pts[-1],V(.070,.070,.070),V(0,1,0),aqua,l,rng,7,5,.0,1.0)
            continue
        pts=[V(d[0]*.18,.46,d[2]*.18),d*.50+V(0,.34,0),d*.82+V(0,.08,0),d*1.02+side*.14+V(0,.055,0),d*1.02+side*.30+V(0,.14,0),d*.90+side*.26+V(0,.21,0)]
        arm(M,pts,[.140,.112,.080,.052,.032,.016],lambda p,u=u,l=l,d=d:u if np.dot(p,d)<.5 else l,plum,sand,aqua,rng,i in(1,6,2,5),rings=14)
    lump(M,V(0,.40,0),V(.30,.14,.30),V(0,1,0),plum,wr,rng,12,5,.0,.7)
    pts_=face(M,s,skin,H,.120,aqua,"bright",aim=(.46,.02,-.89),lidc=dk)
    mouth(M,skin,on(s,H+V(0,-.09,0),norm(V(0,-.12,-1))),.052,.040,"head",dk,hexc("#40061c"),hexc("#f07a8a"))
    for q in(-1,1):
        c=s.surf(H,norm(V(q*.68,-.30,-.66))); lump(M,c+norm(c-H)*.002,V(.052,.030,.022),norm(c-H),coral,wh,rng,7,4,.0,0.)
    for q in(-1,1):
        p=[H+V(q*.12,.22,-.02),H+V(q*.24,.40,-.05),H+V(q*.36,.42,-.10)]
        pipe(M,p,[.022,.016,.012],lambda x:wh,(plum,aqua),4,line=.8,rings=7); lump(M,p[-1],V(.042,.042,.042),V(0,1,0),coral,wh,rng,7,4,.0,1.0,.3)
    finish(M,s,low=.3,stroke=.4)

def lumivra(b,s,J,M,rng):
    main,belly,acc=cols_of(b); teal=main; cream=belly; pink=acc; dk=mix(teal,hexc("#02201e"),.55); glowc=hexc("#fff0a8"); light=mix(teal,hexc("#a8fff0"),.45)
    H=V(0,1.40,-.34)
    names=["head","neck","chest","root","tail1","tail2","tail3","tail4"]
    path=[H+V(0,-.06,.04),V(0,1.14,-.20),V(0,.82,-.10),V(0,.54,.06),V(0,.36,.34),V(0,.34,.72),V(0,.52,1.04),V(0,.86,1.14),V(0,1.10,1.02)]
    s.ell(H,V(.22,.20,.20),"head","body",.06); s.ell(H+V(0,-.05,-.17),V(.13,.09,.11),"head","snout",.05)
    bn=["head","neck","chest","root","tail1","tail2","tail3","tail4"]; rad=(.12,.13,.15,.14,.12,.095,.072,.05,.03)
    for i in range(8): s.cone(path[i],path[i+1],rad[i],rad[i+1],bn[i],"body",.04)
    def colour(v,n,m):
        c=cmap(m,teal); y=v[:,1]; z=v[:,2]
        c=paint_on(c,smooth(-.05,-.5,n[:,2]-n[:,1]*.6)*smooth(.3,.5,z*0+1),cream)
        c=paint_on(c,part(m,"snout"),cream)
        return c
    m=bake(M,s,1700,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wf=chain(M,[V(*path[0]),V(*path[2]),J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"]],["head","chest","root","tail1","tail2","tail3","tail4"])
    S=locks.Spine(path); wh=_one(M,"head"); wc=_one(M,"chest")
    # a string of lanterns down the whole long body, the light it guides lost beasts by
    for k,u in enumerate(np.linspace(.12,.93,9)):
        o=S.at(u); t=S.tan(u); d=norm(np.cross(t,V(1,0,0))); d=d if np.dot(d,V(0,-.4,-1))>0 else -d
        r=np.interp(u,np.linspace(0,1,len(rad)),rad); q=s.surf(o,d)
        lump(M,q+d*r*.12,V(r*.62,r*.62,r*.62),d,glowc if k%2==0 else mix(glowc,pink,.4),wf(o),rng,10,7,.0,.3,.95)
        for side in(-1,1): leaf(M,o+V(side*r*.85,0,0),norm(V(side*1,-.15,.35)),V(0,1,0),.30*(1-u*.5),.075*(1-u*.4),wf(o),light,mix(pink,cream,.3),teal,flut=.45,droop=.2)
    # two broad veils for wings, round and frilled, with a lit eye in each
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        root=V(q*.07,.98,-.08); U=np.linspace(0,1,15); T=(0,.35,.68,.86,1.0); g=[];C=[];W=[]
        for u in U:
            a=mix(1.45,-.85,u); R=.98-.20*u+.10*abs(np.sin(u*np.pi*4)); tip=root+V(q*np.cos(a)*R,np.sin(a)*R*.82,.10+.22*u)
            g.append([root+(tip-root)*t+V(0,.05*np.sin(np.pi*t),.04*np.sin(t*np.pi)) for t in T])
            C.append([teal if t<.2 else light if t<.6 else cream if t<.9 else pink for t in T])
            W.append([wmix(M,(("chest",1-smooth(.0,.3,t)),(w0,smooth(.0,.3,t)*(1-smooth(.45,.8,t))),(w0b,smooth(.0,.3,t)*smooth(.45,.8,t)))) for t in T])
        g=np.array(g);C=np.array(C);W=np.array(W)
        sheet(M,g,C,W,.022,glow=.18,flut=np.array([[.4*t*t for t in T]]*len(U)),line=.9)
        edge(M,g[:,-1],W[:,-1],.018,pink,.4,.5); edge(M,g[0,:],W[0,:],.024,dk,0.); edge(M,g[-1,:],W[-1,:],.018,dk,0.)
        for i in(3,7,11): pipe(M,[g[i,0],g[i,2],g[i,4]],[.018,.012,.006],lambda p,i=i:W[i,int(np.argmin(np.linalg.norm(g[i]-p,axis=1)))],(teal,light),4,line=.4,rings=9)
        c=g[5,2]; lump(M,c,V(.085,.085,.024),V(0,0,-1),pink,W[5,2],rng,12,4,.0,0.,.5); lump(M,c+V(0,0,-.022),V(.045,.045,.020),V(0,0,-1),glowc,W[5,2],rng,10,3,.0,0.,.95)
        # feelers with lamps and hanging threads of light from its grub days
        p=[H+V(q*.09,.16,-.04),H+V(q*.20,.42,-.14),H+V(q*.40,.46,-.26)]
        pipe(M,p,[.022,.014,.010],lambda x:wh,(teal,light),5,flut=.2,line=.7,rings=10); lump(M,p[-1],V(.050,.050,.050),V(0,1,0),glowc,wh,rng,9,6,.0,0.,.95)
    for i,q in enumerate((-1,1)):
        for k,(u,L) in enumerate(((.36,.34),(.55,.40),(.74,.32))):
            o=S.at(u); p=o+V(q*.07,-.05,0)
            pipe(M,[p,p+V(q*.05,-L*.5,.04),p+V(q*.03,-L,.09)],[.010,.007,.005],lambda x,w=wf(o):w,(light,light),4,glow=.5,flut=.5,line=0,rings=9)
            lump(M,p+V(q*.03,-L,.09),V(.028,.034,.028),V(0,1,0),glowc,wf(o),rng,7,5,.0,0.,.95)
    pts=face(M,s,skin,H,.098,pink,"gentle",aim=(.56,.14,-.82),lidc=dk)
    faces.stroke(M,skin,[s.surf(H+V(0,-.05,-.17),norm(V(x,-.30+.6*x*x,-1))) for x in np.linspace(-.5,.5,7)],V(0,0,-1),.010,"head",dk,lift=.006)
    finish(M,s,low=.4,stroke=.3)

def whindle(b,s,J,M,rng):
    main,belly,acc=cols_of(b); red=main; pale=belly; lime=acc; dk=mix(red,hexc("#1c0408"),.6); brick=mix(red,dk,.35)
    H=V(0,.90,-.46)
    s.ell(H,V(.19,.18,.17),"head","body",.04); s.ell(V(0,.96,-.12),V(.19,.20,.20),"chest","body",.06)
    # a swollen belly carried high behind
    s.cone(V(0,.90,.04),V(0,.82,.34),.085,.17,"root","body",.05); s.ell(V(0,.84,.48),V(.19,.19,.24),"tail1","belly",.06); s.cone(V(0,.86,.60),V(0,1.02,.96),.15,.02,"tail2","belly",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,red); c=paint_on(c,part(m,"belly")*smooth(.55,.75,np.sin(z*30)),lime)
        c=paint_on(c,part(m,"belly")*smooth(-.1,-.6,n[:,1]),pale); c=paint_on(c,smooth(.3,.8,n[:,1])*smooth(.1,-.0,z),dk)
        return c
    m=bake(M,s,1200,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wc=_one(M,"chest"); wh=_one(M,"head")
    # the needle, longer than its head and then some, with two feelers laid beside it
    a=H+V(0,-.07,-.13); tip=H+V(0,-.66,-.78)
    pipe(M,[a,(a+tip)*.5+V(0,.03,-.02),tip],[.050,.026,.004],lambda p:wh,(dk,pale),7,line=1.0,rings=14)
    lump(M,a,V(.062,.062,.062),V(0,1,0),lime,wh,rng,9,6,.0,.9)
    lump(M,tip+V(0,.02,.01),V(.022,.036,.022),V(0,1,0),lime,wh,rng,7,6,.0,0.,.8)
    for q in(-1,1):
        pipe(M,[H+V(q*.05,-.10,-.14),H+V(q*.10,-.22,-.32),H+V(q*.09,-.40,-.44)],[.024,.018,.020],lambda p:wh,(red,pale),5,line=.8,rings=8)
        p=[H+V(q*.07,.15,-.06),H+V(q*.17,.38,-.14),H+V(q*.32,.46,-.10)]
        pipe(M,p,[.014,.010,.006],lambda x:wh,(dk,lime),4,line=.4,rings=10)
        for t in(.35,.55,.75,.92):
            o=p[0]*(1-t)**2+p[1]*2*t*(1-t)+p[2]*t*t
            for d in(-1,1): pipe(M,[o,o+V(q*d*.06,.05 if d>0 else -.04,d*.02)],[.008,.003],lambda x:wh,(pale,lime),3,flut=.4,line=0,rings=4)
    # six long bent legs dangling, striped, knees higher than its back
    for i in range(6):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); q=-1 if i%2==0 else 1; k=i//2
        a=V(q*.09,.88,-.24+k*.13); knee=V(q*(.46,.54,.48)[k],(1.02,1.14,1.06)[k],(-.50,-.02,.48)[k]); ft=V(q*(.52,.62,.56)[k],(.30,.18,.34)[k],(-.66,.10,.86)[k])
        pipe(M,[a,(a+knee)*.5+V(0,.07,0),knee],[.036,.028,.028],lambda p,u=u:u,(brick,red),5,line=.9,rings=7)
        pipe(M,[knee,knee+(ft-knee)*.55+V(q*.04,0,0),ft],[.026,.018,.010],lambda p,l=l:l,(red,dk),5,line=.9,rings=8)
        lump(M,knee,V(.038,.038,.038),V(0,1,0),lime,l,rng,7,5,.0,1.0)
        lump(M,knee+(ft-knee)*.55+V(q*.04,0,0),V(.028,.028,.028),V(0,1,0),pale,l,rng,6,4,.0,1.0)
    # two narrow glassy wings raised in a V, veined
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        a=V(q*.05,1.08,-.08); tip=V(q*.66,1.74,.40); side=norm(np.cross(tip-a,V(0,0,1)))*q
        U=np.linspace(0,1,9); g=[];C=[];W=[]
        for u in U:
            o=a+(tip-a)*u; wd=.20*np.sin(np.pi*min(1,u*.92+.04))**.8
            g.append([o+V(0,0,-wd*.55),o+V(0,0,0),o+V(q*.02,-.03,wd)])
            C.append([pale,mix(pale,hexc("#c8f0ff"),.6),mix(pale,red,.35) if u<.8 else lime])
            W.append([wmix(M,((w0,1-smooth(.35,.7,u)),(w0b,smooth(.35,.7,u))))]*3)
        g=np.array(g);C=np.array(C);W=np.array(W); sheet(M,g,C,W,.012,flut=np.array([[0,0,.3]]*len(U)),line=.8)
        for k in(0,2): edge(M,g[:,k],W[:,k],.014,dk,0.)
        edge(M,g[:,1],W[:,1],.008,brick,0.)
    pts=face(M,s,skin,H,.098,lime,"fierce",aim=(.66,.20,-.72),lidc=dk)
    for p in pts: brow(M,skin,p,.098,dk,.34,H,1.22)
    for q in(-1,1): M.crystal(H+V(q*.055,-.115,-.135),norm(V(q*.1,-1,-.2)),.07,.016,"head",WHITE*.94,WHITE*.94,0,4)
    finish(M,s,low=.4,stroke=.35)

def aerovane(b,s,J,M,rng):
    main,belly,acc=cols_of(b); white=hexc("#ece6fa"); ind=mix(belly,hexc("#4a36a8"),.3); gold=acc; dk=mix(belly,hexc("#08041c"),.45); sky=mix(white,hexc("#9ad8ff"),.45)
    H=V(0,1.10,-.40)
    s.ell(H,V(.20,.19,.19),"head","body",.05); s.ell(V(0,1.06,-.10),V(.19,.20,.24),"chest","body",.10); s.cone(V(0,1.03,.04),J["tail1"],.13,.075,"root","body",.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,white); c=paint_on(c,smooth(.3,.8,n[:,1])*smooth(-.32,-.2,z),ind)
        c=paint_on(c,smooth(.55,.85,np.sin(z*34))*smooth(.02,.1,z),gold)
        return c
    m=bake(M,s,1000,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wc=_one(M,"chest"); wh=_one(M,"head")
    # four tall sails spread like a kite cross, each on a gold spar, with panels of two colours
    def sail(q,up,tipv,clew,cols):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        a=V(q*.11,1.10+(.06 if up else -.08),-.06); tip=V(q*tipv[0],tipv[1],tipv[2]); c=V(q*clew[0],clew[1],clew[2])
        U=np.linspace(0,1,11); T=np.linspace(0,1,6); g=[];C=[];W=[]
        for u in U:
            lead=a+(tip-a)*u+V(0,0,-.06*np.sin(np.pi*u))
            trail=(a+(c-a)*min(1,u*2.2)) if u<.45 else c+(tip-c)*((u-.45)/.55)
            g.append([lead+(trail-lead)*t+V(0,0,.13*np.sin(np.pi*t)*np.sin(np.pi*u)+(-.05 if t==1 and int(u*10)%2 else 0)) for t in T])
            C.append([cols[0] if t<.18 else cols[1] if (int(u*4.99))%2==0 else cols[2] for t in T])
            W.append([wmix(M,(("chest",1-smooth(.02,.2,u)),(w0,smooth(.02,.2,u)*(1-smooth(.45,.8,u))),(w0b,smooth(.02,.2,u)*smooth(.45,.8,u)))) for t in T])
        g=np.array(g);C=np.array(C);W=np.array(W)
        sheet(M,g,C,W,.020,glow=.12,flut=np.array([[.18*t*t for t in T]]*len(U)),line=.9)
        edge(M,g[:,0],W[:,0],.042,gold,0.); edge(M,g[:,-1],W[:,-1],.014,dk,.25)
        for i in(2,4,6,8): pipe(M,[g[i,0],g[i,3],g[i,5]],[.016,.010,.006],lambda p,i=i:W[i,int(np.argmin(np.linalg.norm(g[i]-p,axis=1)))],(gold,gold),4,line=.3,rings=8)
        p=g[-1,0]; M.crystal(p,norm(tip-a),.24,.048,w0b,gold,WHITE*.95,.8,4)
    for q in(-1,1):
        sail(q,True,(1.42,2.34,.78),(1.14,1.30,.72),(ind,white,sky))
        sail(q,False,(1.16,.16,.64),(.32,.24,.44),(dk,ind,mix(ind,sky,.45)))
    # the kite string: a long thin tail with bows, a bolt running down it and a tassel
    pts=[V(0,1.02,.08),J["tail1"],J["tail2"],J["tail3"],J["tail4"],J["tail4"]+V(0,.06,.46),J["tail4"]+V(0,.26,.80)]
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"]],["root","tail1","tail2","tail3","tail4"])
    pipe(M,pts,[.070,.040,.030,.026,.022,.018,.012],wf,(ind,white),6,line=1.0,rings=34)
    S=locks.Spine(pts)
    for k,u in enumerate((.30,.48,.66,.84)):
        o=S.at(u); w=wf(o); c=(gold,sky,gold,sky)[k]; L=.30-.03*k
        for q in(-1,1): leaf(M,o,norm(V(q*1,.45 if k%2 else -.2,.2)),V(0,0,-1),L,L*.34,w,c,mix(c,WHITE,.4),ind,flut=.45,droop=.05)
        lump(M,o,V(.045,.045,.045),V(0,1,0),gold,w,rng,8,5,.0,1.0,.4)
    end=pts[-1]
    for d in((0,1,.5),(-.6,.4,.7),(.6,.4,.7),(0,-.2,1),(-.35,-.6,.7),(.35,-.6,.7)): M.crystal(end,norm(V(*d)),.30,.034,"tail4",gold,WHITE*.95,.95,4)
    z=[V(0,1.18,.14),V(.06,.96,.40),V(-.07,.86,.66),V(.06,.66,.92),V(-.05,.62,1.20),V(.04,.50,1.46),V(-.02,.52,1.80)]
    for i in range(6): pipe(M,[z[i],z[i+1]],[.016,.016],wf,(gold,WHITE*.95),4,glow=.95,flut=.3,line=0,rings=3)
    # a gold crest swept back, feelers, the face
    for d,L in(((0,1,.5),.46),((-.4,.9,.6),.34),((.4,.9,.6),.34)):
        p=H+V(0,.14,.02); leaf(M,p,norm(V(*d)),V(0,0,-1),L,L*.22,wh,gold,mix(gold,WHITE,.45),ind,flut=.3,droop=.06)
    for q in(-1,1): pipe(M,[H+V(q*.10,.13,-.08),H+V(q*.30,.34,-.30),H+V(q*.56,.30,-.28)],[.016,.011,.007],lambda p:wh,(ind,gold),4,flut=.35,line=.6,rings=12)
    pts_=face(M,s,skin,H,.092,gold,"proud",aim=(.60,.10,-.79),lidc=dk)
    for p in pts_: brow(M,skin,p,.092,ind,.22,H,1.24)
    finish(M,s,low=.4,stroke=.3)

HAND=dict(thalimar=thalimar,amphorel=amphorel,lumivra=lumivra,whindle=whindle,aerovane=aerovane)
