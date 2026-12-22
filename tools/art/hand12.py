"""Hand-rebuilt beasts: the night fliers, each with its own shape (a round snatcher with a fish, a masked bandit on
broad wings, a cloaked collector, a living umbrella) and the static bead."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, ear, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import wmix, edge, wing, toes
from hand3 import mouth, on
from hand5 import circle

def fingers(M,g,W,col,wrist,ends,r=.030):
    """the bones of a wing: from the wrist on the leading edge out to points of the trailing edge, and a thumb claw"""
    nu,nv=g.shape[:2]; iw=int(round(wrist*(nu-1)))
    for u in ends:
        i=int(round(u*(nu-1))); a=g[iw,0]; b=g[i,nv-1]; m=(a+b)*.5+V(0,.035,-.03)
        pipe(M,[a,m,b],[r*.8,r*.5,r*.2],lambda p,i=i:W[i,nv//2] if np.linalg.norm(p-a)>np.linalg.norm(p-b) else W[iw,0],(col,col),5,line=.5,rings=9)
    pipe(M,[g[0,0],(g[0,0]+g[iw,0])*.5+V(0,.04,-.02),g[iw,0],g[-1,0]],[r*2.2,r*1.5,r*1.3,r*.3],lambda p:W[int(np.argmin(np.linalg.norm(g[:,0]-p,axis=1))),0],(col,col),7,line=.9,rings=20)

def feet(M,s,J,foot,col,rng,T=1.):
    for q,i in((-1,0),(1,1)):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); a=J[f"leg{i}u"]; k=J[f"leg{i}l"]+V(q*.02,0,-.05); f=V(q*foot[0],foot[1],foot[2])
        pipe(M,[a,(a+k)*.5+V(q*.03,0,.02),k],[.085*T,.062*T,.042*T],lambda p:u,(col,col),7,line=.9,rings=8)
        pipe(M,[k,f],[.040*T,.032*T],lambda p:l,(col,col),6,line=.9,rings=4)
        for dx,dz in((-.05,-.09),(0,-.11),(.05,-.09),(0,.06)):
            e=f+V(dx*T,-.04*T,dz*T); pipe(M,[f,(f+e)*.5+V(0,.025*T,0),e],[.028*T,.022*T,.014*T],lambda p:l,(col,col),5,line=.8,rings=5)
            M.crystal(e,norm(V(dx*.5,-.8,np.sign(dz)*.5)),.055*T,.014*T,f"leg{i}l",INK,INK,0,4)

def squibb(b,s,J,M,rng):
    main,belly,acc=cols_of(b); gold=main; cream=mix(belly,hexc("#f4d8b8"),.3); blue=acc; dk=mix(gold,hexc("#3a1c06"),.6); amber=mix(gold,hexc("#c8642a"),.45)
    H=V(0,.98,-.04)
    s.ell(H,V(.32,.30,.28),"head","body",.06); s.ell(V(0,.72,.04),V(.24,.25,.21),"chest","body",.14); s.ell(V(0,.56,.08),V(.15,.14,.14),"root","body",.08)
    s.ell(H+V(0,-.09,-.25),V(.10,.072,.085),"head","muzzle",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,gold); c=paint_on(c,smooth(-.05,-.12,z)*smooth(.24,.14,np.abs(x))*smooth(.94,.86,y),cream)
        c=paint_on(c,part(m,"muzzle"),cream); c=paint_on(c,smooth(.07,.025,np.abs(x))*smooth(1.08,1.20,y)*smooth(.0,-.15,z),cream)
        for q in(-1,1): c=paint_on(c,smooth(.13,.08,np.linalg.norm((v-V(q*.15,1.01,-.25))*np.array([1,1.1,.6]),axis=1)),amber)
        return c
    m=bake(M,s,1150,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    for q in(-1,1):
        ear(M,wh,H+V(q*.21,.20,.04),norm(V(q*.62,.78,.08)),norm(V(q*.12,.1,-1)),.46,.21,gold,mix(blue,cream,.45),dk)
        lead=lambda u:-.05-.10*np.sin(np.pi*u*.8)+.06*u; trail=lambda u:.34+.10*np.sin(np.pi*u)-.26*u**2
        y=lambda u,v:.98+.62*u-.28*u**3-.56*v*(1-u*.45)
        g,W=wing(M,q,.17,1.25,lead,trail,y,lambda u,v,x,z:amber if v<.45 else blue if v<.8 else mix(blue,WHITE,.35),gold,dk,(),13,7,.11,3,.06,.3,0.,"chest",(.0,.25,.45,.7))
        fingers(M,g,W,gold,.55,(.33,.67,1.0),.028)
    # the snatched fish, held crosswise in both feet
    feet(M,s,J,(.14,.30,-.14),mix(amber,dk,.2),rng,1.0)
    F=V(0,.23,-.16); silver=hexc("#8fd4e8")
    lump(M,F,V(.21,.082,.070),V(0,1,0),silver,wr,rng,13,8,.02,1.0)
    for d in((1,.75,0),(1,-.75,0)): leaf(M,F+V(.18,0,0),norm(V(*d)),V(0,0,-1),.17,.055,wr,blue,mix(blue,WHITE,.4),dk,flut=.35,droop=0)
    for z in(-.068,.068): lump(M,F+V(-.13,.018,z*.8),V(.026,.026,.016),V(0,0,z),WHITE*.93,wr,rng,8,4,.0,.6); lump(M,F+V(-.13,.018,z*.98),V(.012,.012,.008),V(0,0,z),INK,wr,rng,6,3,.0,0.)
    for k,d in enumerate(((0,1,.3),(-.5,.9,.2),(.5,.9,.2))): leaf(M,H+V(0,.26,0),norm(V(*d)),V(0,0,-1),.20 if k==0 else .15,.050,wh,gold,amber,dk,flut=.4,droop=-.1)
    p=[J["tail1"]+V(0,.02,.02),J["tail2"]+V(0,0,.06),J["tail2"]+V(0,-.04,.20)]
    for d in((-.6,-.3,.8),(0,-.35,1),(.6,-.3,.8)): leaf(M,p[0],norm(V(*d)),V(0,1,0),.30,.085,chain(M,p,["tail1","tail2"])(p[1]) if False else _one(M,"tail1"),gold,blue,dk,flut=.2,droop=.05)
    pts=face(M,s,skin,H,.108,blue,"bright",aim=(.50,.12,-.85),lidc=dk)
    for p_ in pts: brow(M,skin,p_,.108,dk,-.12,H,1.22)
    lump(M,H+V(0,-.052,-.335),V(.036,.026,.022),V(0,1,0),dk,wh,rng,8,5,.0,.4)
    mouth(M,skin,on(s,H+V(0,-.11,-.25),(0,-.25,-1)),.052,.034,"head",dk,hexc("#4a1018"),hexc("#f07a6a"))
    M.crystal(H+V(.035,-.105,-.325),V(0,-1,-.1),.05,.014,"head",WHITE*.93,WHITE*.93,0,4)
    finish(M,s,low=.35,stroke=.45)

def marauk(b,s,J,M,rng):
    main,belly,acc=cols_of(b); teal=main; cream=belly; red=acc; dk=mix(teal,hexc("#03100e"),.6); deep=mix(teal,hexc("#0a2026"),.4); lit=mix(teal,hexc("#4ab09a"),.45)
    H=V(0,1.22,-.14)
    s.ell(V(0,.98,.02),V(.36,.31,.28),"chest","body",.12); s.ell(V(0,.72,.10),V(.19,.20,.18),"root","body",.14); s.ell(H,V(.21,.195,.20),"head","body",.09)
    s.cone(H+V(0,-.03,-.10),H+V(0,-.09,-.35),.11,.060,"head","muzzle",.05)
    for q in(-1,1): s.ell(V(q*.24,1.10,.0),V(.20,.18,.18),"chest","body",.11)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal); c=paint_on(c,smooth(-.1,-.2,z)*smooth(.24,.14,np.abs(x))*smooth(1.07,.98,y),cream)
        c=paint_on(c,part(m,"muzzle")*smooth(1.19,1.12,y),cream)
        c=paint_on(c,smooth(.055,.035,np.abs(y-1.265+np.abs(x)*-.25))*smooth(-.22,-.28,z),dk)   # the bandit's mask
        return c
    m=bake(M,s,1500,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    for q in(-1,1):
        # long crests swept back, edged red
        for k,(a,d,L,W) in enumerate(((V(q*.12,.14,.02),(q*.45,.85,.45),.55,.085),(V(q*.17,.06,.06),(q*.9,.45,.65),.40,.065))):
            leaf(M,H+a,norm(V(*d)),V(0,0,-1),L,W,wh,teal,red,dk,flut=.15,droop=.05 if k else -.08)
        lead=lambda u:-.10-.22*np.sin(np.pi*u*.75)+.12*u; trail=lambda u:.46+.16*np.sin(np.pi*u*.9)-.30*u**2
        y=lambda u,v:1.20+.95*u-.55*u**3-.78*v*(1-u*.45)
        g,W=wing(M,q,.30,2.05,lead,trail,y,lambda u,v,x,z:teal if v<.40 else deep if v<.78 else lit,lit,dk,(),13,9,.14,4,.09,.3,0.,"chest",(.0,.22,.42,.66))
        fingers(M,g,W,teal,.50,(.25,.50,.75,1.0),.040)
        # the glaring eye patches that make a fisher drop the catch
        c=g[8,4]+V(0,0,0); w=W[8,4]
        for R,col,lift,glow in((.21,red,.030,.25),(.14,cream,.046,.1),(.080,dk,.060,0.),(.030,WHITE*.93,.072,.4)):
            for side in(1,-1):
                lump(M,c+V(0,side*lift,0),V(R,.012,R*.92),V(-q*.16,1,.55),col,w,rng,12,3,.0,0.,glow)
    feet(M,s,J,(.20,.34,-.02),mix(red,dk,.35),rng,1.2)
    p=J["tail1"]
    for d,L in(((0,-.55,1),.55),((-.4,-.55,.8),.40),((.4,-.55,.8),.40)): leaf(M,p,norm(V(*d)),V(0,1,0),L,.10,_one(M,"tail1"),deep,red,dk,flut=.2,droop=.06)
    for k in range(9):
        a=(k/8-.5)*3.6; d=norm(V(np.sin(a),-np.cos(a)*.6,-.6)); q_=V(0,1.08,-.14)+d*.14
        leaf(M,q_,norm(d+V(0,-.5,0)),V(0,0,-1),.20,.065,wc,cream,mix(cream,red,.3),mix(cream,dk,.3),flut=.2,droop=.0)
    pts=face(M,s,skin,H,.082,red,"fierce",aim=(.50,.16,-.85),lidc=dk)
    for p_ in pts: brow(M,skin,p_,.082,red,.34,H,1.3)
    lump(M,H+V(0,-.075,-.375),V(.038,.028,.022),V(0,1,0),dk,wh,rng,8,5,.0,.4)
    faces.stroke(M,skin,[s.surf(H+V(0,-.09,-.22),norm(V(x,-.42+.55*x*x-(.0 if x<0 else x*-.25),-1))) for x in np.linspace(-.5,.65,9)],V(0,0,-1),.013,"head",dk,lift=.008)
    M.crystal(H+V(-.040,-.135,-.30),V(0,-1,-.1),.07,.018,"head",WHITE*.93,WHITE*.93,0,4)
    finish(M,s,low=.3,stroke=.45)

def carrog(b,s,J,M,rng):
    main,belly,acc=cols_of(b); wine=main; cream=mix(belly,hexc("#e0c4a0"),.25); plum=acc; dk=mix(plum,hexc("#08040c"),.5); rose=mix(wine,hexc("#d88aa8"),.35)
    H=V(0,1.20,-.22)
    s.ell(V(0,.82,.08),V(.30,.38,.26),"chest","body",.12); s.ell(V(0,.54,.08),V(.21,.21,.20),"root","body",.14); s.ell(V(0,1.00,.14),V(.27,.22,.22),"chest","body",.12)
    s.cone(V(0,1.00,-.02),H,.13,.10,"neck","body",.08); s.ell(H,V(.175,.17,.18),"head","body",.06)
    s.cone(H+V(0,-.02,-.10),H+V(0,-.12,-.40),.095,.045,"head","muzzle",.05); s.cone(H+V(0,-.12,-.40),H+V(0,-.22,-.45),.045,.018,"head","muzzle",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,wine); c=paint_on(c,part(m,"muzzle"),mix(plum,wine,.35))
        c=paint_on(c,smooth(-.05,-.16,z)*smooth(.19,.10,np.abs(x))*smooth(.95,.85,y),cream)
        c=paint_on(c,smooth(.65,.9,np.sin(y*40+np.abs(x)*26))*smooth(-.05,-.16,z)*smooth(.19,.10,np.abs(x))*smooth(.9,.8,y),mix(cream,wine,.4))
        return c
    m=bake(M,s,1500,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # the cloak: its folded wings hang from high shoulders to the ground
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        U=np.linspace(0,1,11)   # round the back: 0 at the front edge, 1 at the spine
        V_=(0,.14,.34,.56,.78,1.0); g=[]; C=[]; W=[]
        for i,u in enumerate(U):
            a=mix(1.05,3.04,u); row=[]; cr=[]; wr_=[]
            for t in V_:
                R=.22+.40*t**.8+(.055 if i%2 else -.02)*t; y=1.20-.10*(1-u)-t*(1.10-.10*(1-u))+(0 if i%2 else .10)*smooth(.85,1,t)
                row.append(V(q*np.sin(a)*R*1.05,y,.06-np.cos(a)*R*.95))
                cr.append(plum if t<.2 else wine if t<.7 else rose if t<.9 else plum)
                k=smooth(.25,.75,t); wr_.append(wmix(M,(("chest",1-smooth(.05,.3,t)*.85),(w0,smooth(.05,.3,t)*.85*(1-k)),(w0b,smooth(.05,.3,t)*.85*k))))
            g.append(row); C.append(cr); W.append(wr_)
        g=np.array(g); C=np.array(C); W=np.array(W)
        sheet(M,g,C,W,.028,flut=np.array([[.2*t*t for t in V_]]*len(U)),line=.9,under=C*.75)
        edge(M,g[:,-1],W[:,-1],.018,dk,.2); edge(M,g[0,:],W[0,:],.026,dk,0.)
        for i in(2,5,8): pipe(M,[g[i,0],g[i,2]*1.02,g[i,4]*1.02,g[i,5]],[.030,.022,.015,.006],lambda p,i=i:W[i,int(np.clip((1.2-p[1])/1.1*5,0,5))],(plum,plum),5,line=.4,rings=10)
        # a thumb claw on each shoulder
        M.crystal(V(q*.30,1.20,-.02),norm(V(q*.5,1,-.5)),.17,.038,w0,cream,WHITE,0,5)
    # the high fur collar, three ranks of tufts
    for ring,n,R,L,y,col in((0,13,.20,.30,1.08,cream),(1,12,.17,.22,1.11,mix(cream,WHITE,.35))):
        for k in range(n):
            a=2*np.pi*(k+.5*ring)/n
            if np.cos(a)>.93 and ring: continue
            d=V(np.sin(a),0,-np.cos(a)); back=max(0,-np.cos(a))
            leaf(M,V(0,y,-.02)+d*R*.6,norm(d+V(0,-.35+back*1.2,0)),V(0,1,0),L*(1+back*.4),.085,wc,col,mix(col,rose,.2),mix(col,plum,.25),flut=.15,droop=.04)
    # tall narrow ears, one notched, and two pale head tufts
    for q in(-1,1):
        ear(M,wh,H+V(q*.11,.12,.04),norm(V(q*.30,1,.15)),norm(V(q*.1,.1,-1)),.46 if q<0 else .36,.095,wine,mix(rose,cream,.35),dk)
        leaf(M,H+V(q*.12,.02,.06),norm(V(q*1,.1,.6)),V(0,1,0),.24,.045,wh,cream,WHITE*.92,plum,flut=.4,droop=.2)
    for q,i in((-1,0),(1,1)):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); f=V(q*.17,.06,-.10)
        pipe(M,[V(q*.12,.50,.04),V(q*.17,.30,-.04),V(q*.17,.20,.02)],[.085,.055,.040],lambda p:u,(wine,wine),7,line=.9,rings=8)
        pipe(M,[V(q*.17,.20,.02),f],[.040,.034],lambda p:l,(plum,plum),6,line=.9,rings=4)
        for dx in(-.07,0,.07): pipe(M,[f,f+V(dx,-.03,-.12)],[.030,.014],lambda p:l,(plum,plum),5,line=.8,rings=4); M.crystal(f+V(dx,-.03,-.12),norm(V(dx,-.4,-1)),.06,.015,f"leg{i}l",cream,WHITE,0,4)
    pts=face(M,s,skin,H,.074,hexc("#e8b040"),"sleepy",aim=(.56,.22,-.80),lidc=mix(plum,wine,.3))
    for p_ in pts: brow(M,skin,p_,.074,cream,.18,H,1.3)
    lump(M,H+V(0,-.225,-.455),V(.028,.026,.022),V(0,1,0),dk,wh,rng,8,5,.0,.4)
    finish(M,s,low=.3,stroke=.45)

def umbrel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); plum=mix(main,hexc("#6a3a80"),.3); cream=belly; mint=acc; dk=mix(plum,hexc("#06020c"),.55); deep=mix(plum,hexc("#1a1028"),.45)
    H=V(0,.82,-.06)
    s.ell(H,V(.24,.23,.21),"head","body",.06); s.ell(V(0,.58,.02),V(.15,.18,.14),"chest","body",.10); s.ell(V(0,.46,.05),V(.10,.10,.10),"root","body",.07)
    s.cone(V(0,1.00,.02),V(0,1.24,.02),.10,.055,"head","body",.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum); c=paint_on(c,smooth(-.04,-.10,z)*smooth(.19,.11,np.abs(x))*smooth(.78,.70,y),cream)
        d=np.sqrt((x/.20)**2+((y-.81)/.17)**2); c=paint_on(c,smooth(1.0,.85,d)*smooth(-.1,-.16,z),cream)
        c=paint_on(c,smooth(.04,.015,np.abs(x))*smooth(.82,.92,y)*smooth(-.1,-.16,z),plum)
        return c
    m=bake(M,s,1000,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # the canopy: its two wings, ribbed and scalloped, meeting over its head
    top=V(0,1.40,.02); R_=.86
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        nu=17; T=(0,.22,.46,.70,.87,1.0); g=[]; C=[]; W=[]
        for i,u in enumerate(np.linspace(0,1,nu)):
            a=.02+u*(np.pi-.04); rib=abs(np.sin(u*4*np.pi)); front=max(0,np.cos(a))**2
            row=[]; cr=[]; wr_=[]
            for t in T:
                r=R_*np.sin(t*1.45)/np.sin(1.45)*(1-.05*rib*t)
                y=top[1]-.46*t*t*(1-.55*front)+.14*rib*smooth(.6,1,t)+front*.06*t
                row.append(V(q*np.sin(a)*r,y,top[2]-np.cos(a)*r*.92))
                gore=int(min(u*4,3.999))%2
                cr.append(deep if t<.2 else (plum if gore==0 else mix(plum,deep,.55)) if t<.82 else mint)
                k=smooth(.45,.80,t); wr_.append(wmix(M,(("head",1-smooth(.0,.3,t)),(w0,smooth(.0,.3,t)*(1-k)),(w0b,smooth(.0,.3,t)*k))))
            g.append(row); C.append(cr); W.append(wr_)
        g=np.array(g); C=np.array(C); W=np.array(W)
        U_=np.tile(mix(plum,cream,.45),(nu,len(T),1)); U_[:,-2:]=C[:,-2:]
        sheet(M,g,C,W,.022,flut=np.array([[.25*t**3 for t in T]]*nu),line=.9,under=U_)
        edge(M,g[:,-1],W[:,-1],.018,dk,.25)
        for i in(0,4,8,12,16):
            pipe(M,[g[i,0]+V(0,.012,0)]+[g[i,k]+V(0,.014,0) for k in(2,4,5)]+[g[i,5]+(g[i,5]-g[i,4])*.55+V(0,-.02,0)],[.024,.020,.016,.012,.006],lambda p,i=i:W[i,int(np.argmin(np.linalg.norm(g[i]-p,axis=1)))],(dk,dk),5,line=.4,rings=14)
    M.crystal(top+V(0,-.01,0),V(0,1,0),.22,.050,"head",mint,WHITE,.6,5)
    # round little ears under the brim, tiny feet, and a tail crooked like a handle
    for q in(-1,1):
        ear(M,wh,H+V(q*.19,.13,.0),norm(V(q*.9,.45,-.1)),norm(V(q*.1,.1,-1)),.21,.12,plum,mix(mint,cream,.45),dk)
        u=_one(M,f"leg{0 if q<0 else 1}u"); f=V(q*.11,.32,-.08)
        pipe(M,[V(q*.08,.46,.02),f],[.050,.030],lambda p:u,(plum,dk),6,line=.9,rings=4)
        for dx in(-.04,.04): pipe(M,[f,f+V(dx,-.05,-.04)],[.022,.012],lambda p:u,(dk,dk),4,line=.8,rings=3)
    hook=[V(0,.42,.10),V(0,.24,.12),V(0,.08,.10),V(0,.02,-.04),V(0,.09,-.16),V(0,.18,-.13)]
    pipe(M,hook,[.050,.040,.040,.040,.038,.030],chain(M,[J["root"],J["tail1"],J["tail2"]],["root","tail1","tail2"]),(plum,cream),8,line=1.0,rings=24)
    lump(M,hook[-1],V(.050,.050,.050),V(0,1,0),mint,_one(M,"tail2"),rng,9,6,.0,1.0,.3)
    pts=face(M,s,skin,H,.098,mint,"sleepy",aim=(.48,.05,-.88),lidc=mix(plum,cream,.2))
    lump(M,H+V(0,-.075,-.215),V(.030,.022,.020),V(0,1,0),dk,wh,rng,8,5,.0,.4)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.62+1.2*x*x,-1))) for x in np.linspace(-.22,.22,7)],V(0,0,-1),.011,"head",dk,lift=.008)
    finish(M,s,low=.35,stroke=.4)

def zimmer(b,s,J,M,rng):
    main,belly,acc=cols_of(b); violet=main; pale=mix(belly,hexc("#c8b0ff"),.25); lime=acc; dk=mix(violet,hexc("#10022a"),.6)
    H=V(0,.78,0)
    s.ell(H,V(.31,.30,.29),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,violet)
        c=paint_on(c,smooth(.25,.16,np.sqrt(x*x+((y-.75)*1.1)**2))*smooth(-.1,-.18,z),pale)
        zig=np.abs(y-.66-.055*np.abs(((np.arctan2(x,z)*3.5)%2)-1)*2+.05); c=paint_on(c,smooth(.035,.020,zig)*(1-smooth(-.1,-.18,z)*smooth(.25,.18,np.abs(x))),lime)
        return c
    m=bake(M,s,900,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wh=_one(M,"head")
    # a lightning-bolt tail: three flat zigzags, each on its own joint
    pts=[V(0,.52,.08),V(.14,.40,.11),V(-.02,.34,.15),V(.12,.17,.21),V(-.04,.14,.25),V(.04,-.02,.31)]
    w=[_one(M,n) for n in("tail1","tail1","tail2","tail2","tail3","tail3")]
    for i in range(5): pipe(M,[pts[i],pts[i+1]],[.075*(1-i/6),.075*(1-(i+1)/6)],lambda p,a=w[i]:a,(lime,mix(lime,WHITE,.4)),4,glow=.8,flut=.2,line=.9,rings=4)
    # antennae with a spark jumping between them
    ends=[]
    for q in(-1,1):
        p=[H+V(q*.10,.26,-.02),H+V(q*.22,.46,-.05),H+V(q*.21,.62,-.06)]; ends.append(p[-1])
        pipe(M,p,[.028,.018,.014],lambda x:wh,(dk,violet),5,line=.8,rings=8); lump(M,p[-1],V(.070,.070,.070),V(0,1,0),lime,wh,rng,10,7,.0,.6,.85)
    a,b_=ends; arc=[a+(b_-a)*t+V(0,(.07 if i%2 else -.02) if 0<i<6 else 0,0) for i,t in enumerate(np.linspace(0,1,7))]
    for i in range(6): pipe(M,[arc[i],arc[i+1]],[.012,.012],lambda x:wh,(WHITE,lime),4,glow=.95,flut=.3,line=0,rings=3)
    # stubby bead wings and two mitten hands
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        lead=lambda u:.06-.10*np.sin(np.pi*u*.8); trail=lambda u:.16+.20*np.sin(np.pi*u*.85)
        y=lambda u,v:.86+.30*u-.10*u*u-.08*v
        g,W=wing(M,q,.22,.80,lead,trail,y,lambda u,v,x,z:pale if v<.45 else violet if v<.78 else lime,pale,dk,(),9,6,.07,3,.04,.6,.15,"head",(.0,.2,.4,.7))
        c=g[6,2]; lump(M,c+V(0,.02,0),V(.055,.012,.055),V(0,1,0),lime,W[6,2],rng,10,3,.0,0.,.8)
        arm=_one(M,f"arm{0 if q<0 else 1}")
        pipe(M,[V(q*.24,.70,-.06),V(q*.34,.63,-.10)],[.055,.038],lambda p:arm,(violet,violet),6,line=1.0,rings=4)
        lump(M,V(q*.37,.61,-.11),V(.065,.060,.060),V(0,1,0),pale,arm,rng,9,6,.0,.8)
    for x,y_,z in((-.42,.44,.0),(.44,.36,.05),(-.34,1.16,.1),(.46,1.10,0)): M.crystal(V(x,y_,z),norm(V(x,y_-.75,0)),.09,.022,"root",lime,WHITE,.9,4)
    pts_=face(M,s,skin,H,.100,lime,"bright",aim=(.44,.06,-.90),lidc=dk)
    mouth(M,skin,on(s,H+V(0,-.09,0),(0,-.1,-1)),.050,.034,"head",dk,hexc("#3a0a50"),hexc("#f06ac8"))
    finish(M,s,low=.4,stroke=.4)

HAND=dict(squibb=squibb,marauk=marauk,carrog=carrog,umbrel=umbrel,zimmer=zimmer)
