"""Hand-rebuilt beasts, third batch: the ash runner, the vent frog, the lampsnuffer cat, the glass shards and their lens,
the bristleworm and the fog-bellows seals."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, tuft, ear, shape, bake, _one, add
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge, bird_leg, claws, beak, toes, hoof_leg
from hand3 import on, mouth, fan
from hand5 import limb, rings, circle

# ------------------------------------------------------------------ cindrel: a lean runner trailing its own smoke
def cindrel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); ash=main; char=mix(belly,hexc("#140c18"),.2); violet=acc; pale=mix(ash,WHITE,.5); ember=hexc("#ff7a3a")
    H=V(0,1.90,-.38)
    s.ell(V(0,1.17,.05),V(.19,.20,.34),"root","body",.09,pitch=.3); s.ell(V(0,1.24,-.12),V(.18,.20,.21),"chest","body",.09)
    tube(s,[(0,1.28,-.20),(0,1.58,-.45),H-V(0,.08,-.04)],[.11,.058,.078],"neck",k=.07)
    s.ell(H,V(.165,.160,.185),"head","body",.05)
    feet=[V(q*.19,.07,-.02) for q in(-1,1)]
    for i in range(2): bird_leg(s,J,i,feet[i],1.10,.26)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,ash)
        c=paint_on(c,smooth(.1,.55,n[:,1]*.6+n[:,2])*smooth(1.0,1.15,y),char)
        c=paint_on(c,smooth(.045,.022,np.abs(y-(H[1]+.02+.4*np.maximum(z-H[2],0))))*smooth(.05,.1,np.abs(x))*smooth(H[2]+.22,H[2]+.14,z)*smooth(1.75,1.82,y),char)
        c=paint_on(c,part(m,"shin"),char); return c
    m=bake(M,s,1700,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wn=_one(M,"neck"); wr=_one(M,"root"); t2=_one(M,"tail2")
    for i,f in enumerate(feet): claws(M,f,f"leg{i}l",.29,violet)
    beak(M,H+V(0,-.01,-.165),.36,.070,char,wh,.5,.02)
    # a blade of a crest and a mane of smoke blown straight back
    for k,(y,L,c1) in enumerate(((.16,.62,violet),(.12,.54,ember),(.07,.46,violet))):
        leaf(M,H+V(0,y,-.06+.08*k),norm(V(0,.42-.22*k,1)),V(1,0,0),L,.075,wh,char,c1,char,flut=.5,droop=-.05)
    for k in range(9):
        t=k/8; c=mix(H+V(0,-.06,.08),V(0,1.42,.02),t); w_=wh if t<.15 else wn if t<.75 else _one(M,"chest")
        for q in(-1,0,1):
            tuft(M,c+V(q*.06,-.02*abs(q),.02),V(q*.35,.18-.1*abs(q),1),V(q*.5,1,0),(.34+.16*np.sin(np.pi*t))*rng.uniform(.85,1.15),.070,w_,(pale,mix(ash,violet,.25),violet) if q==0 else (ash,pale,mix(violet,pale,.4)),flick=.35,arch=.3,flut=.55,glow=.18,line=.45)
    # folded stub wings edged violet, and a long streaming tail
    for q in(-1,1):
        for k,(L,dy) in enumerate(((.62,.0),(.52,-.07),(.40,-.13))):
            leaf(M,V(q*(.19-.01*k),1.30+dy,-.14),norm(V(q*.20,-.16-.08*k,1)),V(q,.25,0),L,.090,wr,char,violet if k==1 else ash,char*.8,flut=.3,droop=.03)
    a=J["tail1"]
    for k,(x,up,L,c1) in enumerate(((0,.42,1.10,violet),(.35,.26,.92,pale),(-.35,.26,.92,pale),(.18,.06,1.0,ember),(-.18,.06,1.0,ember),(.55,.02,.62,violet),(-.55,.02,.62,violet))):
        d=norm(V(x*.75,up,1)); o=a+V(x*.12,.02,-.02)
        pts=[o,o+d*L*.45+V(0,.06,0),o+d*L*.8+V(0,.03,0),o+d*L+V(0,-.07,0)]
        wf=lambda p,a=a:wmix(M,(("tail1",1-smooth(a[2]+.1,a[2]+.55,p[2])),("tail2",smooth(a[2]+.1,a[2]+.55,p[2]))))
        pipe(M,pts,[.038,.026,.017,.010],wf,(char,ash,c1),5,flut=.4,line=.6,rings=13)
        leaf(M,pts[-1],norm(pts[-1]-pts[-2]),V(0,1,0),.30,.090,t2,c1,mix(c1,WHITE,.45),char,flut=.7,droop=.08)
    for k in range(14):   # sparks falling behind
        p=V(rng.uniform(-.34,.34),rng.uniform(.75,1.85),rng.uniform(.25,1.25))
        M.crystal(p,V(rng.uniform(-.3,.3),1,.5),.050,.014,"root",ember if k%2 else violet,WHITE,.95,4)
    pts=face(M,s,skin,H,.080,violet,"fierce",aim=(.82,.10,-.56),lidc=char)
    for p in pts: brow(M,skin,p,.080,char,.38,H,1.25)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ ashmaw: a sulphur bowl with eyes, sitting with its mouth open
def ashmaw(b,s,J,M,rng):
    main,belly,acc=cols_of(b); sul=mix(main,hexc("#f0c81e"),.25); deep=mix(sul,hexc("#7a5a10"),.45); cream=belly; teal=acc; dk=hexc("#3a1c10"); red=hexc("#e8583a")
    s.ell(V(0,.36,.10),V(.50,.30,.42),"root","body",.12); s.ell(V(0,.45,-.06),V(.52,.30,.38),"chest","body",.12)
    H=V(0,.74,-.12); s.ell(H,V(.45,.25,.34),"head","body",.08)
    s.ell(V(0,.38,-.30),V(.52,.19,.34),"jaw","lip",.04)
    for q in(-1,1): s.ell(V(q*.25,.96,-.24),V(.16,.17,.155),"head","body",.05)
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"
        if i<2:
            el=V(q*.62,.24,-.22); ft=V(q*.56,.055,-.44); s.cone(J[u]+V(0,.04,0),el,.14,.085,u,"body",.06); s.cone(el,ft,.085,.065,l,"leg",.03)
        else:
            kn=V(q*.78,.40,.02); ft=V(q*.66,.055,.02)
            s.ell(J[u]+V(q*.10,.02,-.05),V(.18,.20,.24),u,"body",.07,pitch=-.5); s.cone(J[u]+V(q*.08,0,-.05),kn,.16,.095,u,"body",.04); s.cone(kn,ft+V(q*.02,.02,.14),.090,.060,l,"leg",.03); s.cone(ft+V(q*.02,.02,.14),ft,.060,.062,l,"leg",.02)
        for a in(-.75,0,.75):
            e=ft+V(np.sin(a)*.17+q*.02,-.02,-np.cos(a)*.17); s.cone(ft,e,.048,.030,l,"leg",.02); s.ell(e,V(.050,.035,.050),l,"toe",.012)
    mo=V(0,.55,-.46)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sul)
        c=paint_on(c,smooth(-.1,-.5,n[:,2]*.8+n[:,1]*.3)*smooth(.50,.34,y)+smooth(.0,-.5,n[:,1]),cream)
        c=paint_on(c,part(m,"toe"),teal); c=paint_on(c,smooth(.17,.06,y)*part(m,"leg"),mix(sul,teal,.55))
        for p,r in(((-.30,.70,.20),.11),((.24,.66,.32),.13),((.02,.90,.08),.085),((.44,.48,.12),.08),((-.46,.44,.10),.085),((-.10,.55,.46),.09),((.20,.94,-.02),.05),((-.66,.34,.05),.06),((.68,.36,.0),.055)):
            d=np.linalg.norm(v-V(*p),axis=1); c=paint_on(c,smooth(r,r*.75,d),teal); c=paint_on(c,smooth(r*.52,r*.30,d),deep)
        return c
    m=bake(M,s,2300,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wj=_one(M,"jaw"); wc=_one(M,"chest"); wr=_one(M,"root")
    # the open bowl of a mouth: a thick crusted lip, a dark throat, a tongue and two fangs
    mc=V(0,.64,-.50); ax=norm(V(0,.55,-.83)); a=V(1,0,0); bb=norm(np.cross(a,ax))
    if bb[1]<0: bb=-bb
    lump(M,mc,V(.38,.05,.22),ax,dk,wj,rng,18,4,.0,.3)
    lump(M,mc+ax*.035-bb*.07,V(.21,.03,.10),ax,red,wj,rng,12,4,.0,0.)
    for sgn,w_,col in((1,wh,sul),(-1,wj,cream)):
        arc=[mc+ax*.04+a*.40*np.cos(t)+bb*sgn*.23*np.sin(t) for t in np.linspace(0,np.pi,11)]
        pipe(M,arc,[.050]+[.072]*9+[.050],lambda p,w_=w_:w_,(col,col),8,line=1.0,rings=22)
    for q in(-1,1):
        M.crystal(mc+ax*.07+a*q*.21+bb*.19,norm(-bb+ax*.3),.15,.042,"head",cream,WHITE,0,5)
        M.crystal(mc+ax*.07+a*q*.12-bb*.21,norm(bb+ax*.3),.11,.032,"jaw",cream,WHITE,0,5)
    # two straight horns and crusts of crystal sulphur on the back
    for q in(-1,1):
        p,n=on(s,H,(q*.85,.75,.35)); M.crystal(p-n*.03,norm(V(q*.7,1,.35)),.42,.085,"head",cream,deep,0,6)
    for x,y,z,L in((0,.68,.40,.24),(-.17,.70,.30,.17),(.19,.66,.34,.19),(.05,.78,.22,.13)):
        for k in range(3):
            M.crystal(V(x+(k-1)*.035,y-.06,z),norm(V((k-1)*.6+x,1,.5)),L*(1-.2*abs(k-1)),.040,"root",mix(sul,WHITE,.3),WHITE,.25,5)
    pts=face(M,s,skin,V(0,.94,-.20),.118,teal,"sleepy",aim=(.58,.30,-.76),lidc=deep)
    for p in pts: brow(M,skin,p,.118,dk,.12,V(0,.94,-.20),1.16)
    for q in(-1,1): circle(M,skin,s,(0,.70,-.10),(q*.95,.02,-.55),.070,mix(sul,red,.5),"head",.008,sq=.6)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ umbrant: a long, low cat that pinches out lamps with its tail
def umbrant(b,s,J,M,rng):
    main,belly,acc=cols_of(b); crim=mix(main,hexc("#a8222e"),.3); shade=belly; glow=acc; dk=mix(shade,hexc("#0c0408"),.4); coral=hexc("#e8685a")
    H=V(0,1.33,-.93)
    s.ell(V(0,.90,-.36),V(.20,.23,.27),"chest","body",.1); s.ell(V(0,.90,.30),V(.19,.21,.26),"root","body",.1); s.cone(V(0,.88,-.22),V(0,.89,.20),.15,.14,"chest","body",.09)
    tube(s,[(0,.98,-.50),(0,1.20,-.72),H-V(0,.05,-.03)],[.135,.085,.095],"neck",k=.08)
    s.ell(H,V(.175,.150,.165),"head","body",.05); tip=H+V(0,-.06,-.23); s.cone(H+V(0,-.02,-.08),tip,.095,.052,"head","muzzle",.05); s.cone(H+V(0,-.11,-.04),tip+V(0,-.055,.03),.055,.030,"jaw","muzzle",.02)
    feet=[]
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(q*.03,0,0)
        if i<2:
            el=V(q*.175,J[l][1]-.02,-.36); ft=V(q*.20,.055,-.52); s.ell(hip+V(0,-.05,0),V(.09,.17,.12),u,"body",.06); s.cone(hip+V(0,-.07,0),el,.095,.055,u,"body",.04); s.cone(el,ft+V(0,.02,.02),.055,.042,l,"leg",.025)
        else:
            stifle=V(q*.17,.62,.20); hock=V(q*.19,.34,.52); ft=V(q*.20,.055,.34); mid=(stifle+hock)*.5
            s.ell(hip+V(0,-.06,-.04),V(.11,.18,.16),u,"body",.07,pitch=.5); s.cone(hip+V(0,-.08,-.05),stifle,.11,.078,u,"body",.04)
            s.cone(stifle,mid,.072,.050,u,"leg",.025); s.cone(mid,hock,.050,.040,l,"leg",.02); s.cone(hock,ft+V(0,.02,.02),.038,.040,l,"leg",.015)
        s.ell(ft,V(.082,.052,.100),l,"paw",.02)
        for a in(-.5,0,.5): s.ell(ft+V(np.sin(a)*.065,-.012,-.085),V(.030,.028,.040),l,"paw",.008)
        feet.append(ft)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; ax=np.abs(x); c=cmap(m,crim)
        c=paint_on(c,smooth(.0,-.45,n[:,1])*smooth(.58,.72,y)+smooth(-.25,-.7,n[:,2])*smooth(.13,.07,ax)*smooth(.7,.85,y)*smooth(1.25,1.15,y),shade)
        band=smooth(.60,.88,np.sin(z*23+np.sin(y*14)*1.1))*smooth(.2,.6,n[:,1]*.5+np.abs(n[:,0])*.8)*smooth(.74,.86,y)*smooth(-.55,-.42,z)
        c=paint_on(c,band,dk)
        c=paint_on(c,part(m,"muzzle"),mix(shade,crim,.3)); c=paint_on(c,part(m,"leg")*smooth(.36,.24,y),shade); c=paint_on(c,part(m,"paw"),shade)
        return c
    m=bake(M,s,2400,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    for i,f in enumerate(feet): claws(M,f+V(0,0,-.075),f"leg{i}l",.075,glow,(-.45,0,.45))
    # the very long tail, swung up over the back, ending in a broad wet pad that snuffs wicks
    jt=[J["tail1"],J["tail2"],J["tail3"],V(0,1.30,1.86)]; wf=chain(M,jt,["tail1","tail2","tail3"])
    path=[J["tail1"]+V(0,0,-.08),J["tail2"],J["tail3"],V(0,1.18,1.82),V(0,1.55,2.02),V(0,1.86,1.90),V(0,1.93,1.68)]
    pipe(M,path,[.075,.052,.040,.032,.027,.024,.022],wf,(crim,crim,shade),7,line=1.0,rings=40)
    end=path[-1]; fwd=norm(path[-1]-path[-2])
    lump(M,end+fwd*.11,V(.115,.055,.160),norm(V(0,1,.25)),shade,wf(end),rng,13,7,.0,1.0)
    lump(M,end+fwd*.12+V(0,-.040,0),V(.078,.028,.110),V(0,1,.25),coral,wf(end),rng,11,5,.0,.3,.35)
    for k in range(3): M.ball(end+fwd*(.07+.05*k)+V((k-1)*.04,-.12-.05*(k%2),0),V(.018,.028,.018),"tail3",glow,.9,6,4)
    for q in(-1,1):   # tall narrow ears laid back, tipped in pale light
        ear(M,wh,H+V(q*.11,.09,.04),norm(V(q*.46,.88,.42)),norm(V(q*.1,.05,-1)),.52,.070,crim,shade,glow)
        for k,(dy,dz,L) in enumerate(((-.04,.04,.19),(-.09,.02,.15))):
            tuft(M,H+V(q*.13,dy,dz),V(q*1,-.35,.5),V(0,1,0),L,.05,wh,(crim,crim,glow),flick=.2,arch=.2,flut=.2,line=.6)
        for dy in(-.01,-.04,-.07): pipe(M,[tip+V(q*.04,dy+.02,.03),tip+V(q*.20,dy+.03,.06),tip+V(q*.37,dy-.03,.12)],[.0050,.0036,.001],lambda p:wh,(glow,WHITE),3,glow=.6,line=0,rings=6)
        M.crystal(tip+V(q*.028,-.02,.02),V(0,-1,-.12),.085,.015,"head",glow,WHITE,.3,4)
    M.ball(tip+V(0,.022,-.028),V(.036,.026,.024),"head",dk,0,8,5,hexc("#08040a"))
    pts=face(M,s,skin,H,.078,glow,"proud",aim=(.62,.14,-.77),lidc=dk)
    for p in pts: brow(M,skin,p,.078,dk,.34,H,1.22)
    faces.stroke(M,skin,[tip+V(x,-.030+6*x*x,-.035) for x in np.linspace(-.045,.045,6)],V(0,0,-1),.006,"head",dk)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ mirrit and miravel: shards of sand-glass, then one great lens
def shard(M,o,d,L,W,w,c0,c1,glow=.35,edgec=None):
    """a flat cut pane of glass: a six-cornered blade with a bright ridge and a drawn rim"""
    d=norm(d); side=norm(np.cross(d,V(0,0,1) if abs(d[2])<.9 else V(1,0,0))); f=np.cross(side,d)
    if f[2]>0: f=-f
    ring=[o,o+d*L*.28+side*W,o+d*L*.72+side*W*.66,o+d*L,o+d*L*.68-side*W*.74,o+d*L*.24-side*W*.90]
    for sg in(1,-1):
        mid=o+d*L*.46+f*sg*W*.42
        for k in range(6):
            a,b_=ring[k],ring[(k+1)%6]; n=norm(np.cross(a-mid,b_-mid))
            if np.dot(n,f*sg)<0: n=-n
            sh=.80+.34*((k*5+(sg<0))%6)/5
            add(M,[mid,a,b_],[(0,1,2)],[n]*3,[mix(c1,WHITE,.35),np.clip(c0*sh,0,1),np.clip(mix(c0,c1,.6)*sh,0,1)],w,glow,0.,np.array([0.,1.,1.]))
    pipe(M,ring+[ring[0]],[W*.09]*7,lambda p:w,(edgec if edgec is not None else mix(c1,WHITE,.6),)*2,4,glow=.5,line=.3,rings=19)

def mirrit(b,s,J,M,rng):
    main,belly,acc=cols_of(b); aqua=mix(main,hexc("#30d8c8"),.3); cream=belly; pink=acc; dk=hexc("#1c3a52")
    C=V(0,.64,0)
    s.ell(C,V(.245,.245,.21),"head","body",.08); s.ell(C+V(0,-.15,.01),V(.13,.14,.11),"root","body",.08)
    def colour(v,n,m):
        c=cmap(m,cream); y=v[:,1]; c=paint_on(c,smooth(.70,.82,y),aqua); c=paint_on(c,smooth(.54,.40,y),mix(aqua,cream,.3))
        for q in(-1,1): c=paint_on(c,smooth(.07,.035,np.linalg.norm(v-V(q*.17,.57,-.14),axis=1))*.75,pink)
        return c
    m=bake(M,s,1200,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root")
    # a crown of three blades, little arm-shards and a tail of falling glass
    shard(M,C+V(0,.17,.02),V(0,1,.05),.40,.095,wh,aqua,cream)
    for q in(-1,1):
        shard(M,C+V(q*.11,.14,.05),V(q*.62,1,.12),.29,.072,wh,pink,cream)
        shard(M,C+V(q*.26,-.03,.02),V(q*1,-.22,-.10),.27,.070,wr,aqua,pink)
    for k,(y,x,L) in enumerate(((-.23,.0,.24),(-.17,.10,.16),(-.17,-.10,.16))):
        shard(M,C+V(x,y,.03),V(x*1.6,-1,.12),L,L*.24,wr,pink if k==0 else aqua,cream)
    # two rings of splinters that wheel round it
    for bone,R,tilt,n_,col in(("orbit",.52,.34,6,aqua),("orbit2",.40,-.55,5,pink)):
        for k in range(n_):
            a=2*np.pi*k/n_+(.4 if bone=="orbit2" else 0); p=C+V(np.cos(a)*R,np.sin(a)*R*tilt,np.sin(a)*R*.62)
            shard(M,p-V(0,.07,0),V(np.cos(a)*.3,1,0),.155,.040,_one(M,bone),col,cream,.6)
    lump(M,s.surf(C,V(0,.62,-.8))+V(0,0,-.008),V(.040,.055,.025),V(0,0,1),pink,wh,rng,8,7,.0,.8,.8)
    pts=face(M,s,skin,C,.092,pink,"bright",aim=(.48,.06,-.88),lidc=dk)
    for p in pts: brow(M,skin,p,.092,dk,-.12,C,1.22)
    mouth(M,skin,on(s,C,(0,-.36,-1)),.032,.022,"head",dk,hexc("#5a1c34"),pink)
    finish(M,s,low=.3,stroke=.25)

def miravel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rose=mix(main,hexc("#f0486c"),.25); cream=belly; teal=acc; dk=hexc("#4a1430"); gold=hexc("#ffcf5a")
    C=V(0,.72,.02)
    s.ell(C,V(.36,.36,.25),"head","body",.09); s.ell(C+V(0,-.02,.10),V(.26,.26,.22),"root","body",.1)
    tube(s,[C+V(0,-.18,.06),J["tail2"],J["tail3"]],[.17,.075,.030],["tail1","tail2"],k=.08)
    def colour(v,n,m):
        c=cmap(m,rose); y=v[:,1]; c=paint_on(c,smooth(.55,.42,y),cream)
        tail=smooth(.40,.30,y); c=paint_on(c,tail*rings(y,42,.4,.75),teal); return c
    m=bake(M,s,1500,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root")
    # one great lens in a golden bezel, with false water lying across it
    f=V(0,0,-1); lc=C+V(0,.015,-.245)
    lump(M,lc,V(.285,.075,.285),f,mix(teal,WHITE,.2),wh,rng,24,7,.0,.9,.3)
    pipe(M,[lc+V(np.sin(a)*.295,np.cos(a)*.295,.01) for a in np.linspace(0,2*np.pi,25)],[.040]*25,lambda p:wh,(gold,gold),6,line=1.0,rings=38)
    def water(x,y): return lc+V(x,y,-.075*np.sqrt(max(0,1-(x*x+y*y)/.09))-.006)
    for y0,w_,col in((-.11,.20,mix(teal,dk,.35)),(-.175,.14,mix(teal,dk,.55)),(.20,.10,WHITE)):
        pipe(M,[water(x,y0+.016*np.sin(x*40)) for x in np.linspace(-w_,w_,9)],[.004,.011,.013,.014,.015,.014,.013,.011,.004],lambda p:wh,(col,col),4,glow=.5,line=0,rings=18)
    s.ell(lc,V(.285,.285,.075),"head","lens",.001)
    class Flat:   # the eye is painted on the lens itself
        def cast(self,q,n,reach):
            x,y=q[0]-lc[0],q[1]-lc[1]; return V(q[0],q[1],lc[2]-.075*np.sqrt(max(0,1-(x*x+y*y)/.081))-.004)
    faces.eye(M,Flat(),lc+V(0,.035,-.075),V(0,0,-1),.135,teal*.7,"eyes","calm",lc+V(-.001,0,.2),dk)
    s.bones["eyes"]=(lc+V(0,.035,-.09),"head")
    s.prims.pop()
    # the great fan of fused shards behind, long at the crown, and a cloud of sand-silk
    for k in range(11):
        a=(k/10-.5)*4.9; d=V(np.sin(a),np.cos(a),.10); L=(.56-.17*abs(a)/2.45)*(1.0 if k%2==0 else .74)
        shard(M,C+V(0,0,.09)+d*.28,d,L,L*.19,wh,teal if k%2==0 else mix(rose,cream,.3),cream,.45,gold)
    for q in(-1,1):
        shard(M,C+V(q*.33,-.19,.03),V(q*1,-.55,-.12),.36,.085,wr,teal,cream,.4,gold)
        for k in range(3):
            tuft(M,C+V(q*.22,-.22+.02*k,.07),V(q*(.9-.2*k),-.35-.3*k,.6),V(0,1,0),.36-.04*k,.08,wr,(cream,mix(cream,WHITE,.5),mix(teal,cream,.4)),flick=.4,arch=.4,flut=.5,glow=.2,line=.45)
    for k in range(13):
        a=2*np.pi*k/13; M.crystal(C+V(np.sin(a)*.80,np.cos(a)*.66,.22),V(np.sin(a),np.cos(a),0),.075,.022,"head",gold,WHITE,.95,4)
    shard(M,J["tail3"]+V(0,.02,-.02),V(0,.15,1),.34,.085,_one(M,"tail3"),teal,cream,.4,gold)
    finish(M,s,low=.3,stroke=.25)

# ------------------------------------------------------------------ zallus: fifty paddles that light in a wave
def zallus(b,s,J,M,rng):
    main,belly,acc=cols_of(b); sea=mix(main,hexc("#0f8a6e"),.3); deep=mix(sea,hexc("#04141c"),.55); cream=belly; volt=acc; coral=hexc("#ff7a5a")
    H=V(0,.70,-.91)
    pts=[J["tail5"]+V(-.02,0,.66),J["tail5"]+V(0,0,.36),J["tail5"],J["tail4"],J["tail3"],J["tail2"],J["root"],J["chest"],J["neck"],H]
    rad=(.045,.085,.13,.155,.175,.19,.195,.19,.155,.16); names=["tail5","tail5","tail4","tail3","tail2","tail1","root","chest","neck"]
    for i in range(9): s.cone(pts[i],pts[i+1],rad[i],rad[i+1],names[i],"body",.02)
    s.ell(H+V(0,.01,-.03),V(.235,.20,.21),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sea); c=paint_on(c,smooth(.45,.9,n[:,1]),deep)
        c=paint_on(c,smooth(-.05,-.45,n[:,1]*.9+n[:,2]*.3),cream)
        c=paint_on(c,smooth(.80,.95,np.sin(z*20.1+1.2))*smooth(-.1,.25,n[:,1])*smooth(-.62,-.50,z),volt)
        return c
    m=bake(M,s,1900,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    for i in range(14):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; k=J[l]; a=J[u]
        wu=_one(M,u); wl=_one(M,l); root=a+V(q*.06,0,0); knee=k+V(q*.05,.0,0); toe=V(k[0]+q*.11,.05,k[2]+.05)
        pipe(M,[root,knee],[.066,.040],lambda p,wu=wu:wu,(sea,mix(sea,volt,.25)),6,line=.8,rings=4)
        pipe(M,[knee,mix(knee,toe,.6)+V(q*.03,0,0),toe],[.042,.028,.016],lambda p,wl=wl:wl,(mix(sea,volt,.25),sea),5,line=.8,rings=6)
        fan(M,toe+V(0,.075,-.02),[(q*.7,-.25,-.35),(q*.55,-.55,.25),(q*.35,-.35,.9)],[.15,.17,.19],V(0,1,0),wl,(mix(volt,sea,.3),volt),deep,.014,glow=.35,flut=.3,scal=.72,struts=False)
    for i,(z,w_) in enumerate(((-.50,"neck"),(-.18,"chest"),(.14,"root"),(.46,"tail2"),(.78,"tail3"),(1.10,"tail4"),(1.42,"tail5"))):
        p=s.surf(V(float(np.interp(z,(-.5,.06,.68,1.31,1.6),(0,.11,-.01,-.12,-.13))),.34 if z>-.2 else .55,z),V(0,1,0))
        leaf(M,p-V(0,.02,0),norm(V(0,.8,.6)),V(1,0,0),.25-.018*i,.070,_one(M,w_),sea,volt,deep,flut=.35,droop=-.06,line=1.0)
    t=pts[0]
    for a_,L in((-.8,.40),(-.3,.52),(.3,.52),(.8,.40)):
        leaf(M,t,norm(V(np.sin(a_),.12,np.cos(a_))),V(0,1,0),L,.095,_one(M,"tail5"),sea,volt,deep,flut=.6,droop=.02,line=1.0)
    for q in(-1,1):
        p=[H+V(q*.08,.17,-.08),H+V(q*.17,.40,-.20),H+V(q*.36,.44,-.14),H+V(q*.46,.32,.05)]
        pipe(M,p,[.028,.019,.013,.010],lambda x:wh,(sea,volt),5,glow=.2,line=.6,rings=12)
        lump(M,p[-1],V(.042,.042,.042),V(0,1,0),volt,wh,rng,8,6,.0,.6,.95)
        pipe(M,[H+V(q*.09,-.10,-.17),H+V(q*.17,-.19,-.27),H+V(q*.05,-.22,-.34)],[.048,.030,.005],lambda x:wh,(coral,cream),6,line=.9,rings=10)
        for dy in(.05,-.04): leaf(M,H+V(q*.19,dy,.02),norm(V(q*.8,dy*2,.6)),V(0,1,0),.24,.065,wh,sea,volt,deep,flut=.4,droop=.03)
    pts_=face(M,s,skin,H+V(0,.01,-.03),.092,volt,"fierce",aim=(.55,.24,-.80),lidc=deep)
    for p in pts_: brow(M,skin,p,.092,cream,.30,H,1.22)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.46+1.2*x*x,-1))) for x in np.linspace(-.34,.34,9)],V(0,0,-1),.011,"head",deep,lift=.006)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ the fog-bellows line: a ringed nose that grows into a great bellows
def seal(M,s,J,b,rng,pal,H,T,k_body):
    moss,cream,rose,dk=pal; ry=J["root"][1]; cy=J["chest"][1]
    s.ell(V(0,ry+.03,.18),V(.29,.26,.38)*T,"root","body",.14); s.ell(V(0,cy+.03,-.10),V(.32,.31,.31)*T,"chest","body",.14)
    tube(s,[(0,cy+.06,J["chest"][2]-.05),(0,(cy+H[1])*.5,J["neck"][2]-.03),H-V(0,.08,-.04)],[.27*T,.21*T,.20*T],"neck",k=.11)
    s.ell(H,V(.27,.25,.25)*k_body,"head","body",.07)
    s.cone(V(0,ry-.01,.35),J["tail1"]+V(0,.02,.04),.17*T,.10*T,"root","body",.08); s.cone(J["tail1"]+V(0,.02,.0),J["tail2"]+V(0,.02,.04),.11*T,.06*T,"tail1","body",.05)
    for q,i in((-1,0),(1,1)):
        a=J[f"wing{i}"]; el=V(a[0]+q*.24*T,.11,a[2]-.03); ft=V(a[0]+q*.42*T,.045,a[2]-.20*T)
        s.cone(a,el,.13*T,.085*T,f"wing{i}","flipper",.05); s.ell((el+ft)*.5,V(.12,.042,.19)*T,f"wing{i}","flipper",.04,yaw=q*.7)
        for dx in(-.07,.0,.07): s.ell(ft+V(q*dx,0,abs(dx)*.5)*T,V(.038,.034,.060)*T,f"wing{i}","flipper",.015)

def nose(M,s,J,rng,path,R,col,col2,ringc,tipc,w_of):
    """the bellows: a sagging, ringed trunk that flares at the end"""
    pipe(M,path,R,w_of,(col,col,col2),11,line=1.0,rings=30)
    sp=np.array(path); 
    import locks
    S=locks.Spine(path)
    for i,u in enumerate((.24,.40,.56,.72)):
        c=S.at(u); t=S.tan(u); a=norm(np.cross(t,V(1,0,0))); bb=np.cross(t,a); r=np.interp(u,np.linspace(0,1,len(R)),R)
        pipe(M,[c+(a*np.cos(q)+bb*np.sin(q))*r*1.02 for q in np.linspace(0,2*np.pi,13)],[r*.14]*13,w_of,(ringc,ringc),5,line=.7,rings=18)
    end=path[-1]; d=norm(path[-1]-path[-2]); a=norm(np.cross(d,V(1,0,0))); bb=np.cross(d,a); r=R[-1]
    pipe(M,[end+(a*np.cos(q)+bb*np.sin(q))*r for q in np.linspace(0,2*np.pi,13)],[r*.34]*13,w_of,(tipc,tipc),6,line=.9,rings=20)
    lump(M,end+d*.005,V(r*.86,r*.20,r*.86),d,hexc("#3a1420"),w_of(end),rng,12,4,.0,0.)

def puffs(M,o,n,R,w,col,rng,spread=(.25,.2,.25)):
    """soft round clouds of fog"""
    for k in range(n):
        p=o+V(*(rng.uniform(-1,1,3)*spread)); r=R*rng.uniform(.6,1.15)
        lump(M,p,V(r,r*.85,r),V(0,1,0),col,w,rng,8,5,.08,.35,.12)

def whisk(M,o,q,L,w,col):
    for k,dy in enumerate((.0,-.045,-.09)):
        pipe(M,[o+V(0,dy,0),o+V(q*L*.6,dy+.01,-.02),o+V(q*L,dy-.08,.04)],[.008,.006,.002],lambda p:w,(col,WHITE),3,line=.2,rings=7)

def flipper_spots(c,v,m,spots,col,inner):
    for p,r in spots:
        d=np.linalg.norm(v-V(*p),axis=1); c=paint_on(c,smooth(r,r*.7,d),col); c=paint_on(c,smooth(r*.45,r*.25,d),inner)
    return c

def blorp(b,s,J,M,rng):
    main,belly,acc=cols_of(b); moss=mix(main,hexc("#9ab82c"),.3); cream=belly; rose=acc; dk=mix(moss,hexc("#1c2408"),.6)
    H=V(0,.93,-.22)
    seal(M,s,J,b,rng,(moss,cream,rose,dk),H,.92,1.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,moss); c=paint_on(c,smooth(-.1,-.5,n[:,2]*.85-n[:,1]*.5)*smooth(1.0,.86,y),cream)
        c=paint_on(c,part(m,"flipper")*smooth(.14,.07,y),dk)
        for q in(-1,1): c=paint_on(c,smooth(.10,.05,np.linalg.norm(v-V(q*.22,.84,-.36),axis=1))*.8,mix(rose,cream,.3))
        return flipper_spots(c,v,m,(((-.17,.58,.30),.085),((.20,.50,.28),.065),((.05,.40,.52),.055),((-.14,1.12,-.04),.062),((.11,1.14,-.06),.045),((-.28,.42,.10),.05)),dk,moss)
    m=bake(M,s,1900,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    o=H+V(0,-.07,-.22)
    nose(M,s,J,rng,[o+V(0,.02,.06),o+V(0,-.02,-.12),o+V(0,-.14,-.21),o+V(0,-.26,-.21),o+V(0,-.32,-.29)],[.105,.085,.070,.062,.072],moss,mix(moss,rose,.45),dk,rose,lambda p:wh)
    for q in(-1,1):
        whisk(M,o+V(q*.085,.0,-.04),q,.25,wh,cream)
        p=[H+V(q*.10,.21,-.02),H+V(q*.18,.44,-.06),H+V(q*.30,.55,.02)]
        pipe(M,p,[.026,.017,.014],lambda x:wh,(moss,dk),5,line=.5,rings=9)
        lump(M,p[-1],V(.066,.066,.066),V(0,1,0),rose,wh,rng,9,7,.0,.8)
        leaf(M,H+V(q*.23,.02,.04),norm(V(q*1,-.3,.3)),V(0,1,0),.20,.085,wh,moss,rose,dk,flut=.3,droop=.1)
    puffs(M,o+V(0,-.34,-.42),3,.055,wh,cream,rng,(.09,.05,.06))
    pts=face(M,s,skin,H,.096,rose,"bright",aim=(.52,.22,-.82),lidc=dk)
    for p in pts: brow(M,skin,p,.096,dk,-.12,H,1.24)
    finish(M,s,low=.35,stroke=.35)

def bellurk(b,s,J,M,rng):
    main,belly,acc=cols_of(b); fen=mix(main,hexc("#4f8a44"),.3); cream=belly; rose=acc; dk=mix(fen,hexc("#0c1c0c"),.6); ivory=mix(cream,WHITE,.6); moss=hexc("#a8c238")
    H=V(0,.86,-.42)
    seal(M,s,J,b,rng,(fen,cream,rose,dk),H,1.14,1.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,fen); c=paint_on(c,smooth(-.1,-.5,n[:,2]*.8-n[:,1]*.5)*smooth(.95,.80,y),cream)
        c=paint_on(c,part(m,"flipper")*smooth(.14,.07,y),dk); c=paint_on(c,smooth(.3,.8,n[:,1])*smooth(.05,.2,z),dk)
        return flipper_spots(c,v,m,(((-.22,.55,.28),.11),((.24,.50,.34),.085),((.02,.55,.10),.075),((-.30,.45,-.08),.07),((.32,.52,-.02),.065),((.06,.36,.62),.055)),rose,cream)
    m=bake(M,s,2000,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    o=H+V(0,-.06,-.21)
    nose(M,s,J,rng,[o+V(0,.04,.06),o+V(0,.0,-.16),o+V(0,-.18,-.30),o+V(0,-.40,-.30),o+V(0,-.50,-.42)],[.13,.14,.125,.095,.115],fen,mix(fen,rose,.5),dk,rose,lambda p:wh)
    for q in(-1,1):
        whisk(M,o+V(q*.12,-.02,-.08),q,.36,wh,cream)
        pipe(M,[H+V(q*.14,-.11,-.17),H+V(q*.19,-.30,-.20),H+V(q*.17,-.44,-.12)],[.050,.036,.008],lambda p:wh,(cream,ivory),7,line=1.0,rings=10)
        leaf(M,H+V(q*.24,.05,.04),norm(V(q*1,-.2,.35)),V(0,1,0),.22,.09,wh,fen,rose,dk,flut=.3,droop=.1)
    for x,y,z,r,w_ in((-.14,.66,.14,.17,wc),(.17,.62,.22,.15,wc),(.0,.55,.42,.13,wr),(-.06,.70,-.05,.12,wc),(.09,.42,.62,.08,wr)):
        lump(M,V(x,y,z),V(r,r*.55,r),V(x,1,.1),moss,w_,rng,11,6,.20,.8)
        for k in range(3):
            d=norm(V(np.cos(k*2.2+x*9)*.5,1,np.sin(k*2.2+x*9)*.5)); leaf(M,V(x,y+r*.35,z),d,V(0,0,-1),r*1.25,r*.22,w_,dk,mix(moss,WHITE,.3),dk,flut=.4,droop=.1)
    pts=face(M,s,skin,H,.090,rose,"gentle",aim=(.54,.30,-.79),lidc=dk)
    for p in pts: brow(M,skin,p,.090,cream,.10,H,1.26)
    finish(M,s,low=.35,stroke=.35)

def miasmaw(b,s,J,M,rng):
    main,belly,acc=cols_of(b); pine=mix(main,hexc("#1f5a4c"),.25); khaki=belly; pink=acc; dk=mix(pine,hexc("#040c0a"),.55); ivory=mix(khaki,WHITE,.6); fog=hexc("#cfe4dc")
    H=V(0,1.02,-.55)
    seal(M,s,J,b,rng,(pine,khaki,pink,dk),H,1.28,1.14)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,pine); c=paint_on(c,smooth(-.1,-.5,n[:,2]*.8-n[:,1]*.5)*smooth(1.10,.95,y),khaki)
        c=paint_on(c,part(m,"flipper")*smooth(.16,.08,y),khaki); c=paint_on(c,smooth(.3,.8,n[:,1])*smooth(.0,.2,z),dk)
        chev=smooth(.75,.95,np.sin((y*1.0-np.abs(x)*.8)*32))*smooth(-.2,-.55,n[:,2])*smooth(.3,.45,y)*smooth(.85,.72,y)
        return paint_on(c,chev*.9,pine)
    m=bake(M,s,1350,.026,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root"); wn=_one(M,"neck")
    o=H+V(0,-.04,-.24)
    nose(M,s,J,rng,[o+V(0,.07,.08),o+V(0,.07,-.16),o+V(0,-.10,-.36),o+V(0,-.42,-.38),o+V(0,-.66,-.44),o+V(0,-.74,-.58)],[.16,.175,.165,.13,.11,.17],pine,mix(pine,pink,.55),khaki,pink,lambda p:wh)
    for q in(-1,1):
        whisk(M,o+V(q*.16,-.01,-.10),q,.52,wh,ivory)
        pipe(M,[H+V(q*.18,-.13,-.20),H+V(q*.33,-.42,-.30),H+V(q*.34,-.62,-.22),H+V(q*.30,-.66,-.06)],[.070,.056,.034,.008],lambda p:wh,(khaki,ivory),8,line=1.0,rings=14)
        M.crystal(o+V(q*.11,-.12,-.02),V(q*.2,-1,-.3),.13,.030,"head",ivory,WHITE,0,5)
    # a mane of fog round the neck
    for k in range(13):
        a=(k/12-.5)*5.0; c=V(0,.82,J["neck"][2]+.10); d=norm(V(np.sin(a),np.cos(a),.12)); p,n=on(s,c,d)
        lump(M,p+n*.035,V(.115,.095,.115)*rng.uniform(.85,1.15),n,fog if k%2==0 else mix(fog,khaki,.25),wn,rng,8,5,.08,.6,.12)
    # a grove of bell-caps on its back that breathes out more fog
    for x,y,z,r,h,w_ in((-.31,.74,.02,.24,.34,wc),(-.17,.70,.40,.16,.20,wr),(.27,.70,.32,.14,.18,wr),(.02,.64,.55,.11,.13,wr)):
        base=V(x,y-.14,z); top=V(x*1.25,y+h,z+.05)
        pipe(M,[base,top],[r*.34,r*.24],lambda p,w_=w_:w_,(khaki,ivory),7,line=.9,rings=4)
        lump(M,top,V(r,r*.62,r),norm(top-base),pink,w_,rng,13,7,.04,1.0)
        lump(M,top+V(0,-r*.20,0),V(r*.90,r*.24,r*.90),norm(top-base),khaki,w_,rng,13,3,.0,0.)
        for k in range(5):
            t=k*1.26+x*7; d=norm(V(np.cos(t)*.75,.55,np.sin(t)*.75)); lump(M,top+d*r*V(1,.62,1),V(r*.17,r*.08,r*.17),d,ivory,w_,rng,7,3,.0,0.,.25)
    puffs(M,o+V(0,-.74,-.76),3,.085,wh,fog,rng,(.14,.06,.09))
    pts=face(M,s,skin,H,.092,pink,"fierce",aim=(.56,.30,-.77),lidc=dk)
    for p in pts: brow(M,skin,p,.092,khaki,.36,H,1.24)
    finish(M,s,low=.35,stroke=.35)

HAND=dict(cindrel=cindrel,ashmaw=ashmaw,umbrant=umbrant,mirrit=mirrit,miravel=miravel,zallus=zallus,blorp=blorp,bellurk=bellurk,miasmaw=miasmaw)
