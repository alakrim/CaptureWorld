"""Hand-rebuilt beasts, third batch: the two little fish, the tube-nymph line and the water-striding spiders."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, tuft, shape, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge, wing
from hand3 import on, mouth, fan

def limb(s,J,i,foot,r,hip_at=None,knee_part="knee"):
    """a jointed arthropod leg: a thick thigh up to a knee ball, a shin down to a small foot"""
    u,l=f"leg{i}u",f"leg{i}l"; a=J[u] if hip_at is None else V(*hip_at); k=J[l]; f=V(*foot); mid=a+(k-a)*.5
    s.cone(a,mid,r*.9,r*1.15,u,"leg",.03); s.cone(mid,k,r*1.15,r*.62,u,"leg",.02); s.ell(k,V(r,r,r)*.86,l,knee_part,.012)
    bend=(k+f)*.5+V(np.sign(k[0])*r*.45,0,0); s.cone(k,bend,r*.62,r*.50,l,"leg",.015); s.cone(bend,f,r*.50,r*.34,l,"leg",.015)
    return f

def rings(x,n=10,lo=.6,hi=.85): return smooth(lo,hi,np.sin(x*n))

def circle(M,skin,s,c,d,r,col,bone,lift=.006,glow=0.,sq=1.0):
    p,n=on(s,c,d); up=norm(V(0,1,0)-n*n[1]) if abs(n[1])<.95 else V(0,0,1); x=np.cross(up,n)
    shape(M,skin,p,x,up,n,[(np.cos(a)*r,np.sin(a)*r*sq) for a in np.linspace(0,2*np.pi,9,endpoint=False)],col,bone,lift,glow)

# ------------------------------------------------------------------ flickit: a skipping stone with a big tail and two sail fins
def flickit(b,s,J,M,rng):
    main,belly,acc=cols_of(b); gold=mix(main,hexc("#ffc21a"),.3); red=acc; cream=belly; deep=mix(red,hexc("#4a0a26"),.4)
    H=V(0,.53,-.32)
    s.ell(V(0,.52,-.06),V(.19,.24,.30),"chest","body",.1); s.ell(H,V(.20,.23,.22),"head","body",.09); s.ell(V(0,.45,-.47),V(.11,.085,.10),"jaw","body",.06)
    s.cone(V(0,.52,.06),J["tail1"]+V(0,0,.04),.19,.09,"root","body",.08); s.cone(J["tail1"],J["tail2"],.095,.05,"tail1","body",.05)
    def colour(v,n,m):
        y,z=v[:,1],v[:,2]; c=cmap(m,gold); c=paint_on(c,smooth(.50,.42,y+z*.06),cream)
        band=smooth(.45,.75,np.sin((z-.18*np.abs(y-.52))*27))*smooth(-.20,-.12,z)*smooth(.42,.52,y)
        c=paint_on(c,band,red); c=paint_on(c,smooth(.66,.76,y)*smooth(.1,-.1,z+.1),red)
        return c
    m=bake(M,s,1500,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); t2=_one(M,"tail2"); t3=_one(M,"tail3")
    # the tall forked tail: a long upper blade and a shorter lower one
    fan(M,J["tail2"]+V(0,0,-.04),[(0,.95,.75),(0,.55,1),(0,.12,1)],[.56,.42,.26],V(1,0,0),t3,(red,gold),deep,.022,flut=.5,scal=.72)
    fan(M,J["tail2"]+V(0,0,-.04),[(0,-.10,1),(0,-.65,.8)],[.27,.38],V(1,0,0),t3,(red,gold),deep,.022,flut=.5,scal=.75)
    fan(M,V(0,.70,-.08),[(0,1,-.1),(0,.9,.45),(0,.55,.85),(0,.2,1)],[.24,.27,.27,.22],V(1,0,0),wc,(gold,red),deep,.018,flut=.3)
    for q in(-1,1):
        fan(M,V(q*.16,.47,-.14),[(q*.85,.35,.15),(q*.95,.05,.55),(q*.7,-.25,.8)],[.36,.40,.28],V(0,1,0),wc,(cream,red),deep,.016,flut=.45,scal=.74)
        leaf(M,V(q*.07,.34,.02),norm(V(q*.45,-.8,.55)),V(q,0,0),.20,.055,wc,gold,red,deep,flut=.5)
    pts=face(M,s,skin,H,.098,red,"bright",aim=(.80,.18,-.55),lidc=deep)
    faces.stroke(M,skin,[s.surf(V(0,.46,-.40),norm(V(x,-.10+1.6*x*x,-1))) for x in np.linspace(-.35,.35,7)],V(0,0,-1),.008,"jaw",deep,lift=.006)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ palefin: eyeless dreamer under a clear dome of borrowed pictures
def palefin(b,s,J,M,rng):
    main,belly,acc=cols_of(b); mint=mix(main,hexc("#8fd8c8"),.4); pale=mix(belly,WHITE,.2); rose=acc; teal=mix(mint,hexc("#1d5a70"),.5)
    H=V(0,.55,-.34)
    s.ell(V(0,.50,-.06),V(.26,.25,.30),"chest","body",.1); s.ell(H,V(.30,.28,.29),"head","body",.09); s.ell(V(0,.40,-.54),V(.14,.09,.10),"jaw","body",.07)
    s.cone(V(0,.50,.06),J["tail1"]+V(0,0,.05),.21,.095,"root","body",.08); s.cone(J["tail1"],J["tail2"],.10,.055,"tail1","body",.05)
    def colour(v,n,m):
        y,z=v[:,1],v[:,2]; c=cmap(m,mint); c=paint_on(c,smooth(.50,.38,y),pale); c=paint_on(c,smooth(.62,.80,y)*smooth(-.1,.15,z),teal)
        for q in(-1,1): c=paint_on(c,smooth(.09,.04,np.linalg.norm(v-V(q*.21,.47,-.55),axis=1))*.75,rose)
        return c
    m=bake(M,s,1600,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); t2=_one(M,"tail2"); t3=_one(M,"tail3")
    # the dome: a rose-rimmed bowl of dusk on the brow with little pictures floating in it
    ax=norm(V(0,1,-.45)); a=V(1,0,0); bb=norm(np.cross(a,ax)); C=H+ax*.245; dusk=hexc("#4a3a8a")
    lump(M,C,V(.215,.19,.215),ax,mix(dusk,mint,.15),wh,rng,16,9,.0,.9,.15)
    pipe(M,[C+(a*np.cos(t)+bb*np.sin(t))*.218 for t in np.linspace(0,2*np.pi,19)],[.026]*19,lambda p:wh,(rose,rose),5,line=.7,rings=30)
    def dot(th,ph,r,col):
        d=norm(a*np.sin(th)*np.cos(ph)+ax*np.cos(th)+bb*np.sin(th)*np.sin(ph)); lump(M,C+d*.205,V(r,r*.3,r),d,col,wh,rng,8,3,.0,0.,.9)
    gold=hexc("#ffe27a")
    for th,ph,r,col in((.45,-1.2,.055,gold),(.95,-2.3,.028,pale),(.90,-.4,.035,hexc("#7ff0e0")),(.20,1.5,.024,pale),(1.05,-1.45,.022,rose),(.85,2.4,.030,gold),(1.15,.7,.024,pale),(.70,-1.9,.016,pale)): dot(th,ph,r,col)
    # soft whiskers, veil fins and a round trailing tail
    for q in(-1,1):
        pipe(M,[(q*.10,.42,-.60),(q*.27,.34,-.64),(q*.38,.20,-.54),(q*.44,.24,-.40)],[.030,.020,.013,.008],lambda p:wh,(pale,rose),5,flut=.5,line=.6,rings=12)
        lump(M,V(q*.44,.245,-.40),V(.035,.035,.035),V(0,1,0),rose,wh,rng,7,5,.0,.5,.5)
        fan(M,V(q*.23,.48,-.08),[(q*.8,.45,.35),(q*1,-.05,.6),(q*.75,-.5,.6),(q*.35,-.75,.55)],[.34,.42,.36,.24],V(0,1,0),wc,(mint,rose),teal,.012,flut=.7,scal=.78)
        pipe(M,[H+V(q*.20,.12,.02),H+V(q*.37,.30,.08),H+V(q*.46,.30,.22)],[.022,.014,.010],lambda p:wh,(mint,teal),5,line=.6,rings=8)
        lump(M,H+V(q*.46,.30,.23),V(.040,.040,.040),V(0,1,0),gold,wh,rng,8,5,.0,.5,.9)
    fan(M,J["tail2"]+V(0,0,-.04),[(0,.9,.55),(0,.45,1),(0,0,1),(0,-.45,1),(0,-.9,.55)],[.46,.54,.46,.52,.40],V(1,0,0),t3,(mint,rose),teal,.022,flut=.6,scal=.80)
    for q in(-1,1):   # it has no eyes: two contented closed lids
        p=[s.surf(H,norm(V(q*(.55+x),.02-.9*x*x,-.83+x*.4))) for x in np.linspace(-.22,.22,7)]
        faces.stroke(M,skin,p,norm(V(q*.6,.1,-.8)),.013,"head",teal*.6,lift=.006)
    faces.stroke(M,skin,[s.surf(V(0,.42,-.46),norm(V(x,-.12+1.8*x*x,-1))) for x in np.linspace(-.3,.3,7)],V(0,0,-1),.008,"jaw",teal*.6,lift=.006)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ the tube-nymph line: banded bodies, feathery antennae, a drawstring jaw
def feelers(M,H,q,L,w,col,tip,rng):
    p=[H+V(q*.09,.12,-.02),H+V(q*.20,.12+L*.6,-.04),H+V(q*.36,.12+L*.85,.08),H+V(q*.50,.12+L*.80,.22)]
    pipe(M,p,[.026,.018,.012,.007],lambda x:w,(col,tip),5,line=.5,rings=14)
    for i in(1,2):
        for sg in(-1,1): leaf(M,p[i],norm(V(q*.5+sg*.3,.5-sg*.3,.4+sg*.3)),V(0,0,-1),L*.45,.035,w,tip,mix(tip,WHITE,.4),col,flut=.3)

def silgrit(b,s,J,M,rng):
    main,belly,acc=cols_of(b); tan=mix(main,hexc("#d9a860"),.3); dk=mix(tan,hexc("#4a2a1c"),.5); cream=belly; teal=acc
    H=V(0,1.08,-.45)
    tube(s,[(0,.55,.02),(0,.82,-.13),(0,.99,-.30)],[.20,.17,.19],["chest","neck","neck"],k=.07)
    s.ell(H,V(.29,.27,.25),"head","body",.07)
    def colour(v,n,m):
        y=v[:,1]; c=cmap(m,cream); c=paint_on(c,smooth(.0,.4,n[:,1]*.7+n[:,2]),teal); c=paint_on(c,rings(y,38,.55,.85)*smooth(.95,.85,y),tan)
        for q in(-1,1): c=paint_on(c,smooth(.09,.045,np.linalg.norm(v-V(q*.21,1.0,-.62),axis=1))*.7,hexc("#f08a6a"))
        return c
    m=bake(M,s,1400,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    # the house it glued together: a wide ragged tube of sand, pebbles and shells, coiling back on the ground
    path=[J["tail2"]+V(-.02,0,.22),J["tail2"],J["tail1"],V(0,.22,.14),V(0,.40,.05),V(0,.66,-.05)]
    names=["tail2","tail2","tail1","root","chest","chest"]; R=(.07,.14,.21,.27,.29,.30)
    for i in range(1,6):
        a,b_=path[i-1],path[i]
        for t in(.25,.75):
            c=mix(a,b_,t); r=mix(R[i-1],R[i],t); w_=_one(M,names[i] if t>.5 else names[i-1])
            lump(M,c,V(r,r*.55,r),norm(b_-a),tan if (i+int(t*2))%2 else mix(tan,cream,.3),w_,rng,13,6,.09,.7)
            for k in range(4):
                an=k*1.57+i*.9+t*3; u=norm(b_-a); e1=norm(np.cross(u,V(1,0,0))); e2=np.cross(u,e1); o=e1*np.cos(an)+e2*np.sin(an)
                lump(M,c+o*r*.92,V(.068,.038,.058),o,(cream,dk,teal,hexc("#e88a7a"))[(k+i)%4],w_,rng,6,4,.15,.6)
    rim=V(0,.74,-.09); u=norm(V(0,.8,-.6)); e1=V(1,0,0); e2=np.cross(u,e1)
    pipe(M,[rim+(e1*np.cos(t)+e2*np.sin(t))*(.255+.02*(i%2)) for i,t in enumerate(np.linspace(0,2*np.pi,17))],[.058]*17,lambda p:wc,(dk,dk),6,line=.9,rings=30)
    for q in(-1,1):
        feelers(M,H,q,.36,wh,teal,cream,rng)
        for k,z in enumerate((-.50,-.56)):   # little grabbing hands on the rim
            pipe(M,[(q*.17,.86,-.20),(q*(.30+.02*k),.80,z+.16),(q*(.26+.03*k),.66,z+.10)],[.045,.030,.014],lambda p:wc,(cream,teal),5,line=.7,rings=8)
    pts=face(M,s,skin,H,.108,teal,"bright",aim=(.52,.30,-.80),lidc=dk)
    for p in pts: brow(M,skin,p,.108,dk,-.14,H,1.25)
    mo=H+V(0,-.115,-.215)   # the drawstring mouth: a puckered ring with stitches round it
    pipe(M,[mo+V(np.cos(t)*.075,np.sin(t)*.052,-.012) for t in np.linspace(0,2*np.pi,13)],[.024]*13,lambda p:wh,(hexc("#e0705a"),hexc("#e0705a")),5,line=.8,rings=20)
    lump(M,mo,V(.062,.015,.044),V(0,0,-1),hexc("#3a1418"),wh,rng,10,3,.0,0.)
    for k in range(8):
        t=k*np.pi/4; d=V(np.cos(t),np.sin(t)*.7,0); M.crystal(mo+d*.085+V(0,0,-.02),norm(d+V(0,0,-.2)),.050,.009,"head",dk,dk,0,4)
    finish(M,s,low=.3,stroke=.45)

def raskjaw(b,s,J,M,rng):
    main,belly,acc=cols_of(b); olive=mix(main,hexc("#7f9a2c"),.35); dk=mix(olive,hexc("#18240c"),.55); cream=belly; orange=acc; teal=hexc("#29c2b0")
    H=V(0,1.33,-.38)
    s.ell(V(0,.58,.24),V(.19,.17,.33),"root","body",.07,pitch=-.15); s.cone(V(0,.64,0),V(0,.80,-.20),.13,.12,"chest","body",.07)
    s.cone(V(0,.80,-.20),V(0,1.12,-.33),.12,.085,"chest","body",.05); s.ell(H,V(.24,.17,.17),"head","body",.05)
    s.cone(H+V(0,-.05,-.04),H+V(0,-.19,-.15),.10,.045,"head","body",.05)
    for q in(-1,1): s.ell(H+V(q*.19,.055,-.03),V(.11,.11,.105),"head","body",.04)
    for i in range(4):
        q=-1 if i%2==0 else 1; limb(s,J,i,(q*.60,.05,-.40 if i<2 else .60),.066)
    def colour(v,n,m):
        y,z=v[:,1],v[:,2]; c=cmap(m,olive); c=paint_on(c,smooth(-.1,-.5,n[:,2])*smooth(.62,.75,y)*smooth(1.25,1.1,y),cream)
        c=paint_on(c,smooth(.0,-.4,n[:,1])*smooth(.75,.6,y),cream); c=paint_on(c,rings(z,30,.55,.8)*smooth(.60,.68,y)*smooth(.05,.2,z),dk)
        c=paint_on(c,part(m,"knee"),orange); c=paint_on(c,smooth(.20,.08,y),dk)
        return c
    m=bake(M,s,2000,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    # the jaw-arms: heavy folded scythes held under the chin, with teeth
    for q,i in((-1,0),(1,1)):
        a,a2=_one(M,f"arm{i}"),_one(M,f"arm{i}b"); sh=J[f"arm{i}"]; el=V(q*.25,.80,-.56); ha=V(q*.19,1.10,-.82)
        pipe(M,[sh,mix(sh,el,.5)+V(q*.04,0,-.03),el],[.060,.085,.055],lambda p,a=a:a,(olive,olive),7,line=.9,rings=10)
        lump(M,el,V(.070,.070,.070),V(0,1,0),orange,a2,rng,8,6,.0,.8)
        pipe(M,[el,mix(el,ha,.55)+V(0,-.02,-.06),ha],[.055,.078,.045],lambda p,a2=a2:a2,(olive,orange),7,line=.9,rings=10)
        M.crystal(ha,norm(V(-q*.15,-.55,-.75)),.24,.042,f"arm{i}b",orange,cream,0,5)
        for t in(.25,.5,.75): M.crystal(mix(el,ha,t)+V(0,.035,0),norm(V(0,1,.35)),.075,.016,f"arm{i}b",cream,cream,0,4)
    # wing buds like leaves and a saw of spines
    for q in(-1,1):
        leaf(M,V(q*.10,.74,.06),norm(V(q*.38,.14,1)),V(q*.3,1,0),.66,.135,wr,dk,teal,olive*.7,flut=.2,droop=.10,line=1.0)
        leaf(M,V(q*.08,.72,.05),norm(V(q*.70,.0,.9)),V(q*.4,1,0),.46,.095,wr,dk,orange,olive*.7,flut=.2,droop=.14,line=1.0)
        feelers(M,H,q,.30,wh,dk,teal,rng)
    for z,y,L in((.10,.74,.13),(.24,.75,.15),(.38,.72,.13),(.49,.68,.10)):
        M.crystal(V(0,y-.02,z),V(0,1,.6),L,L*.22,"root",orange,cream,0,4)
    pts=face(M,s,skin,H,.092,orange,"fierce",aim=(.86,.22,-.46),lidc=dk)
    for p in pts: brow(M,skin,p,.092,dk,.35,H,1.2)
    for q in(-1,1): M.crystal(H+V(q*.035,-.18,-.14),norm(V(-q*.25,-.8,-.5)),.11,.022,"head",dk,cream,0,4)
    finish(M,s,low=.3,stroke=.3)

def glassvane(b,s,J,M,rng):
    main,belly,acc=cols_of(b); ink=mix(main,hexc("#1a6a80"),.4); dk=mix(main,hexc("#060e1a"),.4); glass=belly; pink=acc; teal=hexc("#29c2b0")
    H=V(0,.72,-.60)
    s.ell(V(0,.67,-.24),V(.19,.19,.28),"chest","body",.08); s.ell(H,V(.24,.20,.19),"head","body",.05)
    for q in(-1,1): s.ell(H+V(q*.17,.06,-.02),V(.125,.125,.12),"head","body",.04)
    tl=[V(0,.66,-.02),J["tail2"],J["tail3"],J["tail4"],V(0,.60,2.0)]; s.cone(V(0,.66,-.12),tl[0],.17,.15,"root","body",.06)
    for i,(a,b_) in enumerate(zip(tl,tl[1:])): s.cone(a,b_,(.13,.105,.085,.07)[i],(.105,.085,.07,.04)[i],("tail1","tail2","tail3","tail4")[i],"tail",.015)
    for i in range(6):
        q=-1 if i%2==0 else 1; a=J[f"leg{i}u"]; k=J[f"leg{i}l"]+V(q*.08,.05,(i//2-1)*.10); f=V(q*.42,.24,-.62+(i//2)*.28)
        s.cone(a,k,.048,.034,f"leg{i}u","leg",.02); s.cone(k,f,.034,.016,f"leg{i}l","leg",.015)
    def colour(v,n,m):
        y,z=v[:,1],v[:,2]; c=cmap(m,ink); c=paint_on(c,smooth(.3,.9,n[:,1]),dk); c=paint_on(c,smooth(.0,-.4,n[:,1]),glass)
        c=paint_on(c,part(m,"tail")*smooth(.6,.85,np.sin(z*12.5)),pink); c=paint_on(c,part(m,"leg")*smooth(.42,.30,y),pink)
        return c
    m=bake(M,s,1600,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    # two pairs of broad glass wings: a clear pane, a dark outer third, pink tips and drawn veins
    for q in(-1,1):
        for hind,(lead,trail,x1,yk) in enumerate((((-.42,-.60,-.62,-.56,-.36),(-.02,-.06,-.14,-.22,-.30),1.90,.50),((-.06,.00,.10,.24,.50),(.66,.72,.74,.76,.62),1.55,.30))):
            ld=lambda u,l=lead:float(np.interp(u,(0,.25,.55,.8,1),l)); tr=lambda u,t=trail:float(np.interp(u,(0,.25,.55,.8,1),t))
            yy=lambda u,v,yk=yk:.84+yk*np.sin(u*1.5)-.10*v*(1-u)-hind*.06
            col=lambda u,v,x,z:pink if u>.86 else mix(ink,teal,.55) if v>.70 or u>.70 else mix(glass,WHITE,.3)
            g,W=wing(M,q,.08,x1,ld,tr,yy,col,mix(glass,teal,.3),dk,rows=(3,),nu=11,nv=7,scal=.02,teeth=4,thick=.05,flut=.2,glow=.12,at=(.0,.16,.36,.62))
            for i in(3,6): edge(M,g[i,:],W[i,:],.012,dk,.2)
    for q in(-1,1):
        feelers(M,H,q,.26,wh,dk,pink,rng)
        M.crystal(H+V(q*.07,-.13,-.11),norm(V(-q*.35,-.7,-.55)),.20,.038,"head",dk,glass,0,5)
    for k,a in enumerate((-.7,0,.7)):
        leaf(M,tl[-1]+V(0,0,-.05),norm(V(np.sin(a),.35 if a==0 else .05,np.cos(a))),V(0,1,0),.36 if a==0 else .30,.085,_one(M,"tail4"),ink,pink,dk,flut=.3,droop=.04,line=1.0)
    for z,L,w_ in((.18,.22,"tail2"),(.55,.19,"tail2"),(1.0,.16,"tail3"),(1.45,.13,"tail4")):
        M.crystal(V(0,.70,z),V(0,1,.7),L,L*.18,w_,pink,glass,.4,4)
    pts=face(M,s,skin,H,.115,pink,"proud",aim=(.82,.34,-.46),lidc=dk)
    for p in pts: brow(M,skin,p,.115,glass,.28,H,1.18)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ teelo and vellaquin: long striped legs; the grown one spreads a silk sail
def spider(M,s,J,b,rng,pal,H,T,body,footx,footz,pad):
    orange,cream,teal,dk=pal
    s.ell(V(0,J["root"][1],.20),V(*body),"root","body",.06); s.ell(V(0,J["chest"][1],-.07),V(.17,.14,.17)*T,"chest","body",.05)
    s.ell(H,V(.235,.20,.19)*T,"head","body",.05)
    feet=[]
    for i in range(8):
        q=-1 if i%2==0 else 1; feet.append(limb(s,J,i,(q*footx*(1.0 if i//2 in(0,3) else 1.12),.04,footz[i//2]),.055*T))
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,orange); leg=part(m,"leg")
        c=paint_on(c,(1-leg)*smooth(.0,-.45,n[:,1]*.8+n[:,2]*.6),cream)
        c=paint_on(c,(1-leg)*rings(z,26/T,.5,.8)*smooth(.02,.12,z)*smooth(.1,.5,n[:,1]),teal)
        c=paint_on(c,leg*smooth(.55,.85,np.sin(np.hypot(np.abs(x)-.25,y-.3)*27/T)),cream); c=paint_on(c,part(m,"knee"),teal)
        c=paint_on(c,smooth(.22,.09,y),dk)
        return c
    return colour,feet

def teelo(b,s,J,M,rng):
    main,belly,acc=cols_of(b); orange=mix(main,hexc("#ff9418"),.3); cream=belly; teal=acc; dk=hexc("#4a2430")
    H=V(0,.69,-.24)
    colour,feet=spider(M,s,J,b,rng,(orange,cream,teal,dk),H,.95,(.21,.20,.23),.66,(-.56,-.18,.20,.60),True)
    m=bake(M,s,2200,.013,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root")
    for i,f in enumerate(feet):   # round water pads
        lump(M,f+V(0,-.012,0),V(.105,.022,.105),V(0,1,0),teal,_one(M,f"leg{i}l"),rng,11,4,.0,.9)
        lump(M,f+V(0,.004,0),V(.062,.018,.062),V(0,1,0),cream,_one(M,f"leg{i}l"),rng,9,3,.0,0.)
    C=V(0,J["root"][1],.20)
    for d in((0,1,.1),(.7,.6,.4),(-.7,.6,.4),(0,.5,1)):
        circle(M,skin,s,C,d,.052,cream,"root",.006); circle(M,skin,s,C,d,.026,teal,"root",.011)
    for q in(-1,1):
        p=[H+V(q*.08,.14,-.04),H+V(q*.13,.40,-.08),H+V(q*.26,.52,.0)]
        pipe(M,p,[.020,.013,.011],lambda x:wh,(dk,dk),5,line=.5,rings=9)
        lump(M,p[-1],V(.055,.055,.055),V(0,1,0),teal,wh,rng,9,6,.0,.8)
        lump(M,H+V(q*.06,-.13,-.16),V(.050,.040,.040),V(0,0,1),cream,wh,rng,8,5,.0,.7)
    pts=face(M,s,skin,H,.112,teal,"bright",aim=(.50,.22,-.84),lidc=dk)
    for p in pts: brow(M,skin,p,.112,dk,-.14,H,1.24)
    for q in(-1,1): circle(M,skin,s,H,(q*.20,.75,-.66),.030,dk,"head",.008)
    finish(M,s,low=.3,stroke=.3)

def vellaquin(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rust=mix(main,hexc("#e8561c"),.3); cream=belly; cyan=acc; dk=hexc("#4a1c2a")
    H=V(0,.76,-.33)
    colour,feet=spider(M,s,J,b,rng,(rust,cream,cyan,dk),H,1.10,(.23,.23,.27),.88,(-.72,-.24,.28,.76),False)
    m=bake(M,s,2000,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    for i,f in enumerate(feet): M.crystal(f+V(0,.05,0),norm(V(np.sign(f[0])*.7,-.45,np.sign(f[2])*.3)),.11,.030,f"leg{i}l",dk,cream,0,4)
    # the sail: two broad webs of silk from the back, pale with a blue hem and drawn spars
    for q in(-1,1):
        ld=lambda u:float(np.interp(u,(0,.3,.65,1),(-.14,-.22,-.02,.34))); tr=lambda u:float(np.interp(u,(0,.3,.65,1),(.62,.82,.80,.56)))
        yy=lambda u,v:.90+.95*np.sin(u*1.75)*(1-.20*v)-.05*v
        col=lambda u,v,x,z:cyan if v>.78 else mix(cream,cyan,.35) if (v*4+u*.6)%1<.20 else mix(cream,WHITE,.4)
        g,W=wing(M,q,.08,1.75,ld,tr,yy,col,mix(cream,cyan,.45),rust,rows=(),nu=13,nv=9,scal=.11,teeth=4,thick=.04,flut=.6,glow=.08,root="root",at=(.0,.18,.36,.62))
        for i in(3,6,9,12): edge(M,g[i,:],W[i,:],.018,rust,.4)
    # a cloud of white floss round the neck
    for k in range(17):
        a=(k/16-.5)*4.6; c=V(0,.70,-.20); d=norm(V(np.sin(a),np.cos(a),.0)); p,n=on(s,c,d)
        tuft(M,p-n*.02,norm(n*.6+V(0,.05,1)),n,.30*rng.uniform(.85,1.15),.085,wc,(cream,mix(cream,WHITE,.6),WHITE),flick=.3,arch=.4,flut=.4,line=.5)
    for q in(-1,1):
        p=[H+V(q*.09,.16,-.04),H+V(q*.22,.48,-.14),H+V(q*.46,.56,.04),H+V(q*.56,.44,.22)]
        pipe(M,p,[.024,.016,.012,.008],lambda x:wh,(dk,cyan),5,line=.5,rings=14)
        lump(M,p[-1],V(.048,.048,.048),V(0,1,0),cyan,wh,rng,9,6,.0,.6,.5)
        M.crystal(H+V(q*.07,-.13,-.14),norm(V(-q*.2,-.9,-.3)),.15,.035,"head",cream,dk,0,5)
    pts=face(M,s,skin,H,.108,cyan,"proud",aim=(.52,.20,-.83),lidc=dk)
    for p in pts: brow(M,skin,p,.108,cream,.24,H,1.22)
    for q in(-1,1): circle(M,skin,s,H,(q*.22,.72,-.66),.032,cyan,"head",.008,.3)
    finish(M,s,low=.3,stroke=.3)

HAND=dict(flickit=flickit,palefin=palefin,silgrit=silgrit,raskjaw=raskjaw,glassvane=glassvane,teelo=teelo,vellaquin=vellaquin)
