"""Six rares: ice gauntlets under a roof of ice, a lightning fork that stands with folded arms, a moth that is a
cradle mobile, a bat thin enough to show the sky, a waterfall falcon with two ribbons, a scorpion charging itself."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces, locks
from hero import leaf, bake, _one, closed, tongue, grad, ear
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge, wing
from hand3 import on, mouth
from hand26 import jleg
from hand27 import keep, smile

def ramp(*c): return lambda P,T: np.array([grad(c,t) for t in T])

def near(pts,ws):
    A=np.array(pts); return lambda p: ws[int(np.argmin(np.linalg.norm(A-p,axis=1)))]

def claws(M,at,bone,n,L,W,col,spread=.05,down=.35):
    for k in range(n):
        d=(k-(n-1)*.5); M.crystal(V(*at)+V(d*spread,0,0),norm(V(d*.25,-down,-1)),L,W,bone,col,mix(col,WHITE,.5),0,4)

# ------------------------------------------------------------------ glacimaw: two arms of old ice and a roof on her back
def glacimaw(b,s,J,M,rng):
    main,belly,acc=cols_of(b); navy=mix(main,hexc("#31407a"),.4); ice=belly; deep=mix(ice,hexc("#2a8ac0"),.6); snow=mix(ice,WHITE,.7); coral=acc; dk=mix(navy,hexc("#060818"),.55)
    H=V(0,1.02,-.36)
    s.ell(V(0,.82,-.04),V(.42,.36,.33),"chest","body",.14); s.ell(V(0,.56,.20),V(.27,.25,.26),"root","body",.14)
    for q in(-1,1): s.ell(V(q*.38,.92,-.04),V(.23,.21,.22),"chest","body",.10)
    s.cone(V(0,.95,-.12),H,.20,.17,"neck","body",.09); s.ell(H,V(.25,.21,.21),"head","body",.06); s.ell(H+V(0,-.09,-.14),V(.17,.11,.12),"jaw","muzzle",.05)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]; kn=V(q*.46,.34,.06); ft=V(q*.40,.09,.20); jleg(s,u,l,hip,kn,ft,.17,.11,.09,names=("body","body","body"))
        s.ell(ft+V(0,-.01,-.09),V(.12,.085,.18),l,"foot",.04)
        a,bb=f"arm{i}",f"arm{i}b"; sh=V(q*.56,.90,-.06); el=V(q*.74,.54,-.04); fist=V(q*.66,.20,-.30)
        jleg(s,a,bb,sh,el,fist,.17,.12,.13,names=("body","body","body"),mid=.45)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,navy)
        c=paint_on(c,smooth(.35,.85,n[:,1])*smooth(.75,.95,y),dk)
        c=paint_on(c,smooth(-.2,-.7,n[:,2])*smooth(.32,.20,np.abs(x))*smooth(.98,.80,y)*smooth(.45,.6,y),ice)
        c=paint_on(c,part(m,"muzzle"),mix(ice,navy,.15)); c=paint_on(c,part(m,"foot"),dk)
        return c
    m=bake(M,s,1100,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wj=_one(M,"jaw")
    for i,q in enumerate((-1,1)):    # the gauntlets: great faceted blocks of glacier over forearm and fist
        w=_one(M,f"arm{i}b"); el=V(q*.74,.54,-.04); fist=V(q*.68,.17,-.34)
        keep(M); pipe(M,[el+V(-q*.01,.04,.02),el*.55+fist*.45,fist+V(0,.05,.03)],[.15,.25,.26],lambda p,w=w:w,(mix(deep,navy,.25),deep,ice),7,line=1.0,rings=5,glow=.12)
        keep(M); lump(M,fist+V(0,0,-.03),V(.27,.19,.28),V(0,1,0),mix(ice,deep,.25),w,rng,8,5,.14,1.0,.18)
        for k,(dx,dy,dz,L,W) in enumerate(((.20,.34,.10,.38,.10),(.24,.20,-.06,.30,.085),(.06,.44,.08,.24,.075),(.17,.05,.12,.22,.07))):
            base=el*(1-dy)+fist*dy if False else fist+V(q*dx*.6,.10+dy*.5,dz*.6)
            keep(M); M.crystal(base,norm(V(q*(.9-.15*k),.55+dy,dz*2)),L,W,f"arm{i}b",deep,snow,.35,5)
        for k in(-1,0,1):   # knuckles
            keep(M); M.crystal(fist+V(k*.13,-.04,-.20),norm(V(k*.2,-.15,-1)),.16,.075,f"arm{i}b",ice,snow,.25,5)
    # the roof on her back: two slopes of overlapping ice shingles and a ridge of snow, a shelter for the young
    for q in(-1,1):     # one solid slope each side, laid with rows of ice, the eave hung with icicle points
        nu,nv=9,7
        g=np.array([[V(q*(.03+.60*t),1.40-.40*t**1.25-(.11 if k%2 and j==nv-1 else 0),-.34+.54*k/(nu-1)) for j,t in enumerate((0,.32,.36,.66,.70,1.0,1.12))] for k in range(nu)])
        C=np.array([[(snow,mix(ice,snow,.4),deep,mix(ice,snow,.2),deep,ice,snow)[j] for j in range(nv)] for k in range(nu)])
        keep(M); sheet(M,g,C,np.tile(wc,(nu,nv,1)),.075,glow=.10,line=1.0,under=C*.7)
    keep(M); pipe(M,[V(0,1.38,-.33),V(0,1.46,-.12),V(0,1.44,.08),V(0,1.36,.22)],[.05,.09,.085,.03],lambda p:wc,(snow,WHITE,snow),7,line=1.0,rings=10)
    for x,z in((-.24,-.12),(.24,-.12),(-.24,.12),(.24,.12)):   # posts of ice holding the roof off her shoulders
        keep(M); M.crystal(V(x,.98,z),norm(V(x*.5,1,0)),.24,.050,"chest",deep,ice,.2,5)
    # face: a heavy brow of frost, two coral eyes, a coral nose bridge, small tusks of ice
    keep(M); pipe(M,[H+V(-.21,.06,-.14),H+V(-.09,.10,-.22),H+V(0,.07,-.23),H+V(.09,.10,-.22),H+V(.21,.06,-.14)],[.030,.055,.040,.055,.030],lambda p:wh,(snow,ice,snow),6,line=1.0,rings=12)
    pipe(M,[H+V(0,.04,-.22),H+V(0,-.04,-.265)],[.035,.045],lambda p:wh,(coral,coral),6,line=.6,rings=4)
    lump(M,H+V(0,-.055,-.265),V(.07,.040,.045),V(0,1,0),dk,wh,rng,9,5,.03,.6)
    for q in(-1,1): M.crystal(H+V(q*.09,-.17,-.20),norm(V(q*.15,1,-.2)),.11,.030,"jaw",ice,WHITE,.1,4)
    face(M,s,skin,H,.068,coral,"calm",aim=(.46,.12,-.88),lidc=dk)
    smile(M,s,skin,H+V(0,-.05,-.08),-.55,.34,dk,.3,.009)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ fulmigor: arms folded, a fork of horns raised for the lightning
def fulmigor(b,s,J,M,rng):
    main,belly,acc=cols_of(b); indigo=mix(main,hexc("#4a3a9a"),.4); lav=belly; pink=acc; dk=mix(indigo,hexc("#070414"),.55); hot=mix(pink,WHITE,.6)
    H=V(0,1.28,-.08)
    s.cone(V(0,.66,.02),V(0,.96,-.02),.17,.25,"chest","body",.10); s.ell(V(0,.66,.03),V(.20,.18,.18),"root","body",.10)
    s.cone(V(0,1.02,-.02),H+V(0,-.06,.02),.13,.11,"neck","body",.06); s.ell(H,V(.17,.17,.18),"head","body",.05); s.cone(H+V(0,-.04,-.10),H+V(0,-.11,-.30),.11,.055,"head","muzzle",.05)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=V(q*.17,.62,.02); kn=V(q*.24,.40,-.12); hock=V(q*.23,.24,.10); ft=V(q*.24,.07,-.02); J[l][:]=kn; s.bones[l]=(kn,u)
        s.ell(hip,V(.13,.16,.14),u,"body",.07); jleg(s,u,l,hip,kn,hock,.13,.075,.050,names=("body","body","leg")); s.cone(hock,ft,.050,.045,l,"leg",.02); s.cone(ft+V(0,.02,0),ft+V(0,-.05,-.09),.065,.075,l,"hoof",.015)
        a,bb=f"arm{i}",f"arm{i}b"; sh=V(q*.31,1.02,-.01); el=V(q*.40,.82,-.10); hand=V(-q*.17,.86+.07*q,-.29-.02*q); J[bb][:]=el; s.bones[bb]=(el,a)
        s.ell(sh,V(.13,.12,.12),a,"body",.07); jleg(s,a,bb,sh,el,hand,.095,.075,.052,names=("body","body","arm"),mid=.5)
    tl=[J["tail1"],J["tail2"],J["tail3"],V(0,.52,.98)]
    for i,(a_,c_) in enumerate(zip(tl,tl[1:])): s.cone(a_,c_,(.085,.060,.040)[i],(.060,.040,.028)[i],("tail1","tail2","tail3")[i],"body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,indigo)
        c=paint_on(c,smooth(-.25,-.7,n[:,2])*smooth(.20,.10,np.abs(x))*smooth(1.05,.95,y)*smooth(.5,.6,y),lav)
        c=paint_on(c,part(m,"muzzle"),lav); c=paint_on(c,part(m,"arm")*smooth(.3,.1,np.abs(x-.0)),lav); c=paint_on(c,part(m,"leg"),dk); c=paint_on(c,part(m,"hoof"),lav)
        return c
    m=bake(M,s,1200,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    # the fork: two horns that rise in a zigzag like lightning going the wrong way, their points alight
    for q in(-1,1):
        root=H+V(q*.09,.13,.02)
        zz=[root,H+V(q*.34,.32,.05),H+V(q*.22,.47,.04),H+V(q*.50,.70,.02),H+V(q*.40,.82,.01),H+V(q*.56,1.06,-.02)]
        for k,(a_,c_) in enumerate(zip(zz,zz[1:])):
            pipe(M,[a_,c_],[(.095,.085,.072,.058,.044)[k],(.070,.068,.052,.044,.008)[k]],lambda p:wh,(dk if k==0 else mix(indigo,lav,.25*k),hot if k==4 else mix(indigo,lav,.25*(k+1))),6,line=1.0,rings=3,glow=.0 if k<3 else .5)
        for base,d,L in((zz[1],V(q,.25,0),.20),(zz[3],V(q*.9,.35,0),.18),(zz[2],V(-q*.7,.7,0),.14)):
            keep(M); M.crystal(base,norm(d),L,.035,"head",pink,hot,.9,4)
    keep(M); pipe(M,[H+V(-.56,1.06,-.02),H+V(-.20,.90,0),H+V(-.06,1.00,0),H+V(.16,.88,0),H+V(.56,1.06,-.02)],[.006,.020,.022,.020,.006],lambda p:wh,(pink,hot,pink),4,glow=1.0,flut=.35,line=.0,rings=14)
    # a storm cloak of pointed fur from its shoulders
    for k in range(13):
        a=-1.9+k*.317; o=V(np.sin(a),0,np.cos(a)); root=V(o[0]*.24,1.08-.05*abs(a),.0+o[2]*.13)
        L=.46+.16*(k%2)-.04*abs(a)
        keep(M) if k%2 else None
        tongue(M,root,norm(V(o[0]*.55,-1,o[2]*.55)),o,L,.11,ramp(lav,indigo,dk) if k%2==0 else ramp(mix(lav,pink,.4),mix(indigo,pink,.35),dk),wc,sway=.10,flut=.3)
    for k in(0,1,2):
        M.crystal(tl[3]+V((k-1)*.03,0,-.03),norm(V((k-1)*.6,.3,1)),.18,.035,"tail3",pink,hot,.7,4)
    for q in(-1,1):
        ear(M,wh,H+V(q*.15,.05,.03),norm(V(q,.05,.25)),V(0,0,-1),.22,.065,indigo,mix(pink,lav,.4),dk)
    lump(M,H+V(0,-.095,-.335),V(.040,.030,.030),V(0,1,0),dk,wh,rng,8,5,.03,.5)
    pts=face(M,s,skin,H,.080,pink,"fierce",aim=(.52,.14,-.84),lidc=dk)
    for p in pts: brow(M,skin,p,.070,lav,.30,H,1.16)
    smile(M,s,skin,H+V(0,-.09,-.12),-.60,.45,dk,.4,.008)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ niveth: a white hare-hunter with wings you can almost see through
def niveth(b,s,J,M,rng):
    main,belly,acc=cols_of(b); snow=main; vio=belly; pink=acc; sky=hexc("#9ed6f6"); dk=mix(vio,hexc("#140a28"),.55)
    H=V(0,.96,-.08)
    s.ell(V(0,.70,.0),V(.16,.22,.15),"chest","body",.07); s.ell(V(0,.54,.06),V(.11,.14,.11),"root","body",.07)
    s.ell(H,V(.22,.19,.18),"head","body",.06); s.cone(H+V(0,-.05,-.11),H+V(0,-.09,-.22),.09,.04,"head","muzzle",.04)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]; kn=V(q*.20,.34,-.02); ft=V(q*.17,.18,-.05); jleg(s,u,l,hip,kn,ft,.065,.045,.028,names=("body","body","leg"))
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,snow)
        c=paint_on(c,smooth(-.3,-.75,n[:,2])*smooth(.78,.68,y),vio); c=paint_on(c,part(m,"leg"),vio)
        band=smooth(.075,.040,np.abs(y-(H[1]+.015)-np.abs(x)*.18))*smooth(-.15,-.19,z); c=paint_on(c,band,vio)
        return c
    m=bake(M,s,900,.012,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    for i,q in enumerate((-1,1)):
        claws(M,(q*.17,.17,-.08),f"leg{i}l",3,.11,.018,dk,.035,.6)
    # the wings: a violet arm and three fingers, with sky-pale skin scalloped between them
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        sh=V(q*.12,.82,.0); wr=V(q*.70,1.30,-.10)
        tips=[V(q*1.52,1.22,-.06),V(q*1.34,.78,.18),V(q*.92,.56,.30),V(q*.40,.46,.24),V(q*.10,.56,.12)]
        rowa=[sh,wr,tips[0]]
        outline=[tips[0],tips[0]*.45+tips[1]*.55+V(-q*.18,.10,-.03),tips[1],tips[1]*.5+tips[2]*.5+V(-q*.04,.17,-.04),tips[2],tips[2]*.5+tips[3]*.5+V(0,.17,-.04),tips[3],tips[3]*.5+tips[4]*.5+V(0,.10,-.02),tips[4]]
        root=[wr,wr,wr,wr,wr,wr*.55+sh*.45,wr*.3+sh*.7,sh,sh]
        g=np.array([[root[i]*(1-t)+outline[i]*t for i in range(9)] for t in(0,.35,.7,1.0)])
        def weights(p):
            x=abs(p[0]); a=float(smooth(.10,.34,x)); bb=float(smooth(.55,.85,x)); return wmix(M,(("chest",1-a),(w0,a*(1-bb)),(w0b,a*bb)))
        W=np.array([[weights(p) for p in r] for r in g])
        C=np.array([[ (mix(snow,sky,.35),mix(sky,WHITE,.35),sky,mix(vio,snow,.45))[j] for i in range(9)] for j in range(4)])
        keep(M); sheet(M,g,C,W,.014,glow=.35,flut=np.array([[.25*(j==3)]*9 for j in range(4)]),line=.8)
        arm=[sh,sh*.4+wr*.6+V(0,.02,-.04),wr,wr*.4+tips[0]*.6+V(0,.07,-.03),tips[0]]
        pipe(M,arm,[.065,.048,.045,.026,.008],near(arm,[weights(p) for p in arm]),(snow,vio),6,line=1.0,rings=14)
        for tp in tips[1:4]:
            f=[wr,(wr+tp)*.5+V(0,.05,-.02),tp]; keep(M); pipe(M,f,[.026,.017,.006],near(f,[weights(p) for p in f]),(vio,mix(vio,sky,.3)),4,line=.5,rings=9)
        claws(M,wr+V(0,.02,-.05),w0b,1,.13,.028,dk,down=-.6)
    # long hare ears it has borrowed from its supper, a fur ruff, a forked tail
    for q in(-1,1):
        ear(M,wh,H+V(q*.11,.13,.01),norm(V(q*.42,1,.25)),V(0,0,-1),.46,.085,snow,mix(pink,snow,.45),vio)
    for k in range(9):
        a=-2.2+k*.55; o=V(np.sin(a),-abs(np.cos(a))*.3-.1,-.25)
        tongue(M,V(np.sin(a)*.12,.84-.06*np.cos(a),-.06),norm(V(np.sin(a)*.9,-.7-.3*np.cos(a),.1)),V(0,0,-1),.20+.05*(k%2),.065,ramp(snow,snow,mix(snow,vio,.35)),wc,sway=.12,flut=.25,line=.7)
    for q in(-1,1):
        t=[J["tail1"],J["tail2"],V(q*.14,.24,.42),V(q*.24,.22,.56)]
        pipe(M,t,[.045,.026,.016,.008],lambda p:wmix(M,(("tail1" if p[1]>.38 else "tail2",1),)),(snow,vio),5,line=.7,rings=10)
        leaf(M,t[-1],norm(V(q*.8,.1,1)),V(0,1,0),.17,.055,_one(M,"tail2"),vio,pink,dk,flut=.4,droop=.02)
    lump(M,H+V(0,-.075,-.255),V(.030,.022,.022),V(0,1,0),pink,wh,rng,8,5,.03,.4)
    # one eye wide, the other drowsy: it blinks them one at a time
    pts=[]
    for q,mood in((-1,"fierce"),(1,"sleepy")):
        d=norm(V(q*.50,.10,-.86)); p=s.surf(H,d); nn=norm(s.grad(p[None])[0]*.6+d*.4); pts.append(p)
        faces.eye(M,skin,p,nn,.078,pink,"eyes",mood,H,dk)
    s.bones["eyes"]=(np.mean(pts,0),"head")
    smile(M,s,skin,H+V(0,-.07,-.09),-.45,.34,dk,.9,.007)
    for q in(-1,1):
        p,n=on(s,H+V(0,-.07,-.07),(q*.28,-.62,-1)); M.crystal(p,norm(V(0,-1,-.2)),.055,.014,"head",WHITE*.95,WHITE,.3,3)
    finish(M,s,low=.25,stroke=.25)

# ------------------------------------------------------------------ somnyx: a mobile over a cradle, a taken memory painted on each wing
def somnyx(b,s,J,M,rng):
    main,belly,acc=cols_of(b); night=mix(main,hexc("#2a3f8a"),.35); cream=belly; rose=acc; dk=mix(night,hexc("#050818"),.55); gold=hexc("#ffd060")
    H=V(0,.80,-.30)
    s.ell(V(0,.68,-.08),V(.15,.15,.17),"chest","body",.06); s.ell(H,V(.21,.18,.17),"head","body",.05)
    ab=[V(0,.66,.02),J["tail1"],J["tail2"],J["tail3"]]
    for i,(a,c) in enumerate(zip(ab,ab[1:])): s.cone(a,c,(.13,.14,.09)[i],(.14,.09,.02)[i],("root","tail1","tail2")[i],"tail",.05)
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(-q*.05,.02,0); kn=V(q*.27,.48,(-.28,-.04)[i//2]); ft=V(q*.13,.34,(-.40,-.12)[i//2]); J[l][:]=kn; s.bones[l]=(kn,u)
        jleg(s,u,l,hip,kn,ft,.045,.032,.016)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,cream)
        c=paint_on(c,smooth(.2,.7,n[:,1])*smooth(-.15,.0,z),night); c=paint_on(c,part(m,"tail")*smooth(.3,.7,np.sin(z*32)),night); c=paint_on(c,part(m,"leg"),night)
        c=paint_on(c,smooth(.84,.93,y)*smooth(-.2,-.3,z),night)
        return c
    m=bake(M,s,800,.011,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    def outline(kind,r):     # the memory painted in the middle of a wing, as a ring of points round its centre
        T=np.linspace(0,2*np.pi,25)[:-1]
        if kind=="star": return [(np.sin(a)*r*k,np.cos(a)*r*k) for a,k in((i*np.pi/5,1.15 if i%2==0 else .48) for i in range(10))],(0,0)
        if kind=="heart": return [(r*np.sin(t)**3*1.05,r*(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/15) for t in T],(0,0)
        if kind=="house": return [(0,r),(r,.05*r),(r*.62,.05*r),(r*.62,-r*.8),(r*.2,-r*.8),(r*.2,-r*.3),(-r*.2,-r*.3),(-r*.2,-r*.8),(-r*.62,-r*.8),(-r*.62,.05*r),(-r,.05*r)],(0,.1*r)
        O=[(np.sin(a)*r,np.cos(a)*r) for a in np.linspace(np.pi*.20,np.pi*1.55,12)]
        I=[(x*.60+r*.36,y*.62+r*.18) for x,y in reversed(O)]; return O+I,None
    def disc(q,c,R,tilt,kind,col,rim):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        u=V(q,0,0)*np.cos(tilt)+V(0,1,0)*np.sin(tilt); v=norm(V(-q*np.sin(tilt),np.cos(tilt),-.28)); n=norm(np.cross(u,v)); n=n if n[2]<0 else -n
        def W(p):
            x=abs(p[0]); a=float(smooth(.08,.30,x)); bb=float(smooth(.55,.80,x)); return wmix(M,(("chest",1-a),(w0,a*(1-bb)),(w0b,a*bb)))
        A=np.linspace(0,2*np.pi,21)
        g=np.array([[c+(u*np.cos(a)+v*np.sin(a))*R*t for a in A] for t in(0,.40,.66,.80,1.0)])
        cols=np.array([[(col,col,mix(col,cream,.14),rim,rim)[i] for a in A] for i in range(5)])
        keep(M); sheet(M,g,cols,np.array([[W(p) for p in r] for r in g]),.020,glow=.22,line=.7)
        pts,mid=outline(kind,R*.56); gold_=rose if kind=="heart" else gold
        for sg in(1,-1):
            P=[c+u*x*(q if kind!="moon" else 1)+v*y+n*sg*.019 for x,y in pts]; m_=len(P)
            if mid is None: F=[f for k in range(11) for f in((k,k+1,m_-1-k),(k+1,m_-2-k,m_-1-k))]
            else: P.append(c+u*mid[0]+v*mid[1]+n*sg*.019); F=[(m_,k,(k+1)%m_) for k in range(m_)]
            P=np.array(P); N=np.tile(n*sg,(len(P),1)); keep(M); M.add(P,M._orient(P,np.array(F),N),N,gold_,np.tile((.5,0),(len(P),1)),w=np.array([W(p) for p in P]),line=.0)
        ring=[c+u*np.cos(a)*R+v*np.sin(a)*R for a in np.linspace(0,2*np.pi,21)]
        pipe(M,ring,[.022]*21,near(ring,[W(p) for p in ring]),(rim,rim),4,line=.8,rings=21)
        start=V(q*.10,.78,-.08); mid=(start+c)*.5+V(0,.14,0)
        stalk=[start,mid,c-(c-start)*(R/np.linalg.norm(c-start))]; pipe(M,stalk,[.030,.020,.018],near(stalk,[W(p) for p in stalk]),(night,rim),5,line=.7,rings=8)
        low=c+v*-R; end=low+V(0,-.15,0); pipe(M,[low,end],[.006,.006],lambda p:W(low),(cream,cream),3,line=.0,rings=3)
        keep(M); M.crystal(end+V(0,-.07,0),V(0,1,0),.09,.035,w0 if abs(c[0])<.7 else w0b,gold,cream,.8,4)
    for q in(-1,1):
        disc(q,V(q*.74,1.16,-.04),.36,.30,"moon" if q<0 else "star",mix(night,hexc("#4a6ac0"),.35),rose)
        disc(q,V(q*.58,.58,.16),.26,-.35,"heart" if q<0 else "house",night,cream)
    # a soft collar, two crescent feelers, heavy-lidded eyes
    for k in range(9):
        a=-2.4+k*.6; o=V(np.sin(a),np.cos(a),0)
        tongue(M,H+V(0,-.02,.08)+o*.09,V(o[0]*.55,o[1]*.55,1),o,.20 if k%2 else .15,.075,ramp(cream,cream,rose),wc,sway=.2,flut=.15,line=.7)
    for q in(-1,1):
        p=[H+V(q*.08,.14,-.02),H+V(q*.20,.36,-.08),H+V(q*.36,.46,-.06),H+V(q*.46,.38,-.04),H+V(q*.42,.28,-.04)]
        keep(M); pipe(M,p,[.016,.040,.048,.030,.006],lambda x:wh,(cream,gold),6,line=.8,rings=14,glow=.3)
    pts=face(M,s,skin,H,.088,rose,"sleepy",aim=(.50,.04,-.86),lidc=night)
    for p in pts: brow(M,skin,p,.088,night,-.10,H,1.12)
    smile(M,s,skin,H+V(0,0,0),-.50,.30,dk,1.0,.008)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ skarne: sickle wings, a mask, and two long ribbons for fishing the falls
def skarne(b,s,J,M,rng):
    main,belly,acc=cols_of(b); wine=mix(main,hexc("#b02448"),.3); cream=belly; teal=acc; dk=mix(wine,hexc("#14040c"),.6); gold=hexc("#f4b838")
    H=V(0,1.42,-.34)
    s.ell(V(0,.90,.0),V(.20,.21,.30),"root","body",.10); s.ell(V(0,1.02,-.14),V(.21,.23,.22),"chest","body",.10)
    s.cone(V(0,1.10,-.22),H+V(0,-.05,.04),.15,.12,"neck","body",.08); s.ell(H,V(.17,.15,.18),"head","body",.05)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=V(q*.13,.80,.05); kn=V(q*.17,.60,-.05); ft=V(q*.17,.42,-.02); J[l][:]=kn; s.bones[l]=(kn,u)
        s.cone(hip,kn,.11,.075,u,"thigh",.04); s.cone(kn,kn+V(0,-.07,.01),.065,.030,l,"thigh",.02); s.cone(kn,ft,.040,.030,l,"foot",.012)
        for dx,dz in((-.08,-.11),(0,-.14),(.08,-.11),(0,.09)): s.cone(ft,ft+V(dx,-.07,dz),.028,.012,l,"foot",.008)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,wine)
        c=paint_on(c,smooth(-.05,-.5,n[:,2]*.8+n[:,1]*.3)*smooth(1.32,1.18,y),cream)
        c=paint_on(c,smooth(.3,.8,np.sin((y+np.abs(x)*.6)*62))*smooth(-.3,-.7,n[:,2])*smooth(1.0,.9,y)*smooth(.75,.82,y),mix(cream,wine,.55))
        c=paint_on(c,smooth(.055,.030,np.abs(y-(H[1]+.02)-(z-H[2])*.35))*smooth(1.30,1.36,y),dk)    # the bandit mask
        c=paint_on(c,smooth(1.36,1.31,y)*smooth(1.16,1.24,y)*smooth(-.34,-.42,z),cream)
        c=paint_on(c,part(m,"foot"),gold)
        return c
    m=bake(M,s,1100,.013,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    for i,q in enumerate((-1,1)):
        for dx,dz in((-.08,-.11),(0,-.14),(.08,-.11),(0,.09)): M.crystal(V(q*.17+dx,.355,-.02+dz),norm(V(dx,-.8,dz*2)),.07,.015,f"leg{i}l",dk,cream,0,3)
    # sickle wings: broad at the shoulder, swept into long points
    for q in(-1,1):
        def lead(u): return float(np.interp(u,(0,.3,.6,.82,1),(-.26,-.42,-.30,.04,.52)))
        def trail(u): return float(np.interp(u,(0,.3,.6,.82,1),(.16,.14,.14,.30,.58)))
        def y(u,v): return 1.10+.46*np.sin(u*np.pi*.62)-.05*v
        def col(u,v,x,z):
            if v<.2: return dk
            if v>.66: return teal if u>.25 else cream
            return mix(wine,cream,.75) if .36<v<.52 and u<.7 else wine
        g,W=wing(M,q,.14,1.45,lead,trail,y,col,mix(cream,wine,.25),dk,rows=(),nu=12,nv=7,scal=.11,teeth=7,thick=.05,flut=.3,at=(.02,.25,.45,.7))
        pts=[g[i,0] for i in range(12)]
        pipe(M,pts,[.070,.060,.045,.028,.008],near(pts,[W[i,0] for i in range(12)]),(dk,dk),6,line=1.0,rings=16)
    # a fan of short tail feathers and the two ribbons, each ending in a bright paddle
    for k in(-2,-1,0,1,2):
        leaf(M,V(k*.04,.82,.24),norm(V(k*.22,-.45,1)),V(0,1,.4),.36,.065,_one(M,"tail1"),wine,dk if k%2 else cream,dk,flut=.2,droop=.0)
    for q in(-1,1):
        pts=[V(q*.07,.82,.26),V(q*.20,.55,.55),V(q*.46,.60,.86),V(q*.40,.36,1.18),V(q*.62,.18,1.36),V(q*.66,.30,1.58)]
        sp=locks.Spine(pts); n=17; wf=chain(M,[pts[0],J["tail1"],J["tail2"],pts[-1]],["root","tail1","tail2"])
        g=[];C=[];W=[]
        for i in range(n):
            u=i/(n-1); c=sp.at(u); t=norm(sp.tan(u)); side=norm(np.cross(t,V(.3*q,1,0)))
            wd=.032+.012*np.sin(u*9)+.085*np.exp(-((u-.90)/.075)**2); wd=wd*(1-smooth(.96,1,u)*.9)
            g.append([c-side*wd,c,c+side*wd]); col=teal if u>.78 else mix(cream,wine,smooth(.0,.5,u))
            C.append([mix(col,dk,.25),col if u<.93 else gold,mix(col,dk,.25)]); W.append([wf(c)]*3)
        keep(M); sheet(M,np.array(g),np.array(C),np.array(W),.014,glow=.12,flut=np.array([[.55*(i/(n-1))**2]*3 for i in range(n)]),line=.9)
    # a hooked beak, a swept crest and a hunter's eyes
    keep(M); pipe(M,[H+V(0,-.01,-.15),H+V(0,-.015,-.26),H+V(0,-.06,-.33),H+V(0,-.12,-.33)],[.070,.050,.032,.006],lambda p:wh,(gold,mix(gold,dk,.4)),7,line=1.0,rings=10)
    pipe(M,[H+V(0,-.07,-.14),H+V(0,-.095,-.24),H+V(0,-.10,-.27)],[.035,.020,.005],lambda p:wh,(mix(gold,wine,.35),dk),5,line=.7,rings=6)
    for k,(x,L) in enumerate(((0,.36),(-.05,.27),(.05,.27))):
        keep(M); tongue(M,H+V(x,.11,.0),norm(V(x*3,.45,1)),V(0,1,0),L,.055,ramp(wine,teal,teal),wh,sway=.18,flut=.35)
    pts=face(M,s,skin,H,.068,gold,"fierce",aim=(.74,.16,-.65),lidc=dk)
    for p in pts: brow(M,skin,p,.068,dk,.30,H,1.14)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ ravock: pincers drawn along its own sting until the air crackles
def ravock(b,s,J,M,rng):
    main,belly,acc=cols_of(b); salt=mix(main,hexc("#fff0d0"),.2); brown=belly; acid=acc; dk=mix(brown,hexc("#140804"),.55); hot=mix(acid,WHITE,.65)
    H=V(0,.50,-.36)
    s.ell(V(0,.46,.10),V(.26,.17,.34),"root","body",.09); s.ell(V(0,.47,-.14),V(.25,.18,.22),"chest","body",.09); s.ell(H,V(.20,.15,.17),"head","body",.05)
    for i in range(6):
        q=-1 if i%2==0 else 1; k=i//2; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(-q*.02,0,0)
        kn=V(q*(.62,.68,.64)[k],.70,(-.34,.06,.46)[k]); ft=V(q*(.86,.92,.82)[k],.05,(-.52,.10,.74)[k]); J[l][:]=kn; s.bones[l]=(kn,u)
        jleg(s,u,l,hip,kn,ft,.090,.062,.012,names=("leg","knee","shin"))
    for i,q in enumerate((-1,1)):    # arms reaching up and in toward the sting
        a,bb=f"arm{i}",f"arm{i}b"; sh=V(q*.20,.48,-.30); el=V(q*.56,.66,-.46); wrist=V(q*.40,.90,-.66); J[bb][:]=el; s.bones[bb]=(el,a)
        jleg(s,a,bb,sh,el,wrist,.085,.072,.055,names=("leg","knee","leg"),mid=.5)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,salt)
        c=paint_on(c,smooth(.45,.85,n[:,1])*smooth(.25,.65,np.sin(z*23))*smooth(.30,.22,np.abs(x))*smooth(-.22,-.14,z),brown)
        c=paint_on(c,part(m,"knee"),brown); c=paint_on(c,part(m,"shin")*smooth(.30,.14,y),dk)
        c=paint_on(c,smooth(.56,.63,y)*smooth(-.3,-.4,z)*smooth(.2,.1,np.abs(x))*part(m,"body"),brown)
        return c
    m=bake(M,s,1200,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root")
    # armour plates that lap down its back
    for k,(z,R) in enumerate(((-.12,.23),(.08,.25),(.28,.20))):
        lump(M,V(0,.59-.02*k,z),V(R,.075,.14),V(0,1,.25),mix(salt,brown,.15*k),wr if k else _one(M,"chest"),rng,11,5,.04,1.0)
        M.crystal(V(0,.64-.02*k,z+.02),norm(V(0,1,.6)),.14,.040,"root" if k else "chest",brown,salt,0,4)
    pincers=[]
    for i,q in enumerate((-1,1)):   # long open pincers, their insides lit
        w=_one(M,f"arm{i}b"); c=V(q*.40,.92,-.68)
        lump(M,c,V(.11,.12,.13),norm(V(-q*.2,1,-.3)),salt,w,rng,10,7,.04,1.0)
        outer=[c+V(q*.04,.05,-.04),c+V(q*.14,.24,-.11),c+V(q*.02,.42,-.13),c+V(-q*.14,.46,-.12)]
        inner=[c+V(-q*.05,.04,-.07),c+V(-q*.14,.14,-.14),c+V(-q*.26,.20,-.15)]
        pipe(M,outer,[.078,.066,.042,.006],lambda p,w=w:w,(salt,brown),7,line=1.0,rings=11)
        pipe(M,inner,[.058,.040,.006],lambda p,w=w:w,(salt,brown),6,line=1.0,rings=8)
        pincers.append(c+V(-q*.14,.42,-.14))
    # the tail: beads of armour arching right over, the sting hanging between the pincers
    tp=[V(0,.50,.36),V(0,.80,.66),V(0,1.20,.74),V(0,1.56,.50),V(0,1.66,.10),V(0,1.54,-.28)]
    names=["tail1","tail2","tail3","tail4"]
    for nm,p in zip(names[1:],(tp[1],tp[2],tp[3])): J[nm][:]=p; s.bones[nm]=(p,s.bones[nm][1])
    wf=chain(M,[tp[0],tp[1],tp[2],tp[3],tp[5]],["root"]+names)
    sp=locks.Spine(tp)
    for k in range(8):
        u0,u1=k/8,min(1,(k+1.18)/8); r=float(np.interp(u0,(0,.5,1),(.15,.11,.075)))
        pipe(M,[sp.at(u0+(u1-u0)*t) for t in(0,.33,.66,1)],[r*.78,r*1.1,r,r*.70],wf,(brown if k%2 else salt,mix(salt,brown,.25)),8,line=1.0,rings=5)
    t4=_one(M,"tail4"); bulb=tp[5]+V(0,-.05,-.05)
    keep(M); lump(M,bulb,V(.11,.12,.13),V(0,1,-.5),acid,t4,rng,10,7,.0,.9,.7)
    keep(M); pipe(M,[bulb+V(0,-.06,-.06),bulb+V(0,-.20,-.12),bulb+V(0,-.33,-.10),bulb+V(0,-.40,-.04)],[.065,.042,.022,.004],lambda p:t4,(acid,hot),6,glow=.9,line=.8,rings=10)
    spark=bulb+V(0,-.26,-.11)
    for i,(pc,q) in enumerate(zip(pincers,(-1,1))):    # the arcs: a zigzag from each claw to the sting
        pts=[pc]+[pc*(1-t)+spark*t+V(0,(.10 if k%2 else -.07),0) for k,t in enumerate((.25,.45,.65,.82))]+[spark]
        ws=[t4]*6      # the whole crackle rides with the sting, so a strike carries it along
        for k in range(5):
            keep(M); pipe(M,[pts[k],pts[k+1]],[.020,.014],lambda p,k=k,ws=ws:ws[k],(hot,acid),4,glow=1.0,flut=.25,line=.0,rings=2)
    for d in((1,.3,-.4),(-1,-.2,-.3),(.3,-1,-.5),(-.5,.8,-.3)):
        keep(M); M.crystal(spark,norm(V(*d)),.13,.022,"tail4",acid,hot,1.0,3)
    # small eyes crowded under a hood, and two hooked jaws
    for q in(-1,1):
        pipe(M,[H+V(q*.08,-.06,-.14),H+V(q*.12,-.14,-.21),H+V(q*.03,-.20,-.22)],[.035,.025,.006],lambda p:wh,(salt,dk),5,line=.8,rings=7)
        for dx,dy,r in((.16,-.01,.026),(.13,.055,.020)):
            p,n=on(s,H,(q*dx/.2,dy/.15,-1)); keep(M); lump(M,p,V(r,r,r),n,acid,wh,rng,8,5,.0,.3,.9)
    pts=face(M,s,skin,H,.072,acid,"fierce",aim=(.40,.22,-.88),lidc=dk)
    for p in pts: brow(M,skin,p,.072,brown,.42,H,1.16)
    finish(M,s,low=.3,stroke=.35)

HAND=dict(glacimaw=glacimaw,fulmigor=fulmigor,niveth=niveth,somnyx=somnyx,skarne=skarne,ravock=ravock)
