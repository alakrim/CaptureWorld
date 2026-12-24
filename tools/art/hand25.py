"""The weakest, group five: a knocker with shovel ears, a moraine with a river in it, a moth of night sky,
a dawn carried on a back and a shadow that stands up."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one, closed, leaf
from hand import INK, WHITE, cmap, paint_on, part, face, chain, pipe, lump, sheet, finish, cols_of
from hand2 import toes
from hand15 import ring
from hand16 import lids
from hand22 import _oval

def _star(M,p,n,r,w,col,glow=.95):
    """a four-pointed star lying on a surface"""
    n=norm(n); a=norm(np.cross(n,V(.31,.2,.93))); b=np.cross(n,a)
    P=[p+n*.012]+[p+n*.008+(a*np.cos(t)+b*np.sin(t))*(r if k%2==0 else r*.30) for k,t in enumerate(np.linspace(0,2*np.pi,9)[:-1])]
    F=[(0,1+k,1+(k+1)%8) for k in range(8)]; P=np.array(P); N=np.tile(n,(9,1))
    M.add(P,M._orient(P,np.array(F),N),N,np.tile(col,(9,1)),np.tile((glow,0.),(9,1)),w=np.tile(w,(9,1)),line=0.)

# ------------------------------------------------------------------ delvin: a little knocker whose ears are two spades
def delvin(b,s,J,M,rng):
    rust,cream,teal=cols_of(b); dk=lids(rust); deep=mix(rust,hexc("#2c0c08"),.55); stone=hexc("#8c8490"); edge=mix(teal,WHITE,.35)
    wh=_one(M,"head")
    H=V(0,.82,-.20)
    s.ell(V(0,.56,.05),V(.25,.23,.23),"chest","body",.09); s.ell(V(0,.40,.18),V(.19,.17,.18),"root","body",.09); s.ell(H,V(.23,.20,.20),"head","body",.07)
    s.ell(H+V(0,-.07,-.17),V(.12,.085,.09),"head","muzzle",.05)
    for i,q in enumerate((-1,1)):
        a,ab=J[f"arm{i}"],J[f"arm{i}b"]; fist=V(q*.50,.13,-.14)
        s.cone(V(q*.17,.66,.02),a,.11,.085,f"arm{i}","body",.06); s.cone(a,ab,.085,.062,f"arm{i}","body",.03); s.cone(ab,fist,.066,.085,f"arm{i}b","body",.03)
        k=J[f"leg{i}l"]; an=V(q*.27,.07,.12)
        s.cone(J[f"leg{i}u"],k,.105,.072,f"leg{i}u","body",.05); s.cone(k,an,.070,.052,f"leg{i}l","leg",.03); toes(s,an,f"leg{i}l",.12,.040,drop=.6)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,rust); c=paint_on(c,smooth(-.1,-.4,n[:,2])*smooth(.80,.66,y)*smooth(.22,.12,np.abs(x)),cream)
        c=paint_on(c,part(m,"muzzle"),cream); return paint_on(c,smooth(.22,.12,y),deep)
    m=bake(M,s,1500,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the ears: two tall spade blades of stone and crystal, each on a short haft
    for q in(-1,1):
        o=H+V(q*.15,.13,.02); haft=o+V(q*.14,.17,.0)
        pipe(M,[o-V(q*.04,.04,0),(o+haft)*.5,haft],[.075,.048,.050],lambda p:wh,(rust,deep),8,line=1.0,rings=6)
        up=norm(V(q*.50,1,.06)); across=norm(np.cross(up,V(0,0,1)))
        T=np.linspace(0,1,8); U=(-1,-.6,0,.6,1)
        T=np.array((0,.16,.19,.34,.52,.68,.84,1.0))
        half=np.array((.042,.040,.230,.240,.225,.175,.095,.008))
        g=np.array([[haft+up*t*.62+across*u*half[i]+V(0,0,.075*u*u-.03) for u in U] for i,t in enumerate(T)])
        front=[[edge if abs(u)==1 or t>.8 else teal if u==0 else stone if t>.17 else rust for u in U] for t in T]
        back=[[edge if abs(u)==1 or t>.9 else teal if u==0 else mix(teal,hexc("#0e5c60"),.4) for u in U] for t in T]
        sheet(M,g,back,np.tile(wh,(8,5,1)),.040,.18,0.,1.0,front)
        pipe(M,[haft,haft+up*.30+V(0,0,.012),haft+up*.56+V(0,0,.012)],[.034,.022,.006],lambda p:wh,(edge,teal),5,glow=.4,line=0,rings=8)
    # knuckles of bare stone
    for i,q in enumerate((-1,1)):
        w=_one(M,f"arm{i}b"); c=V(q*.50,.11,-.16)
        lump(M,c,V(.115,.092,.115),V(0,1,0),stone,w,rng,9,6,.18,1.0)
        for dx in(-.065,.0,.065): lump(M,c+V(dx,-.035,-.095),V(.042,.040,.042),V(0,1,0),mix(stone,WHITE,.25),w,rng,7,4,.15,.9)
    for x,y,z,L in((0,.74,.18,.20),(-.12,.66,.24,.14),(.13,.64,.25,.12)): M.crystal(V(x,y,z),norm(V(x*2,.8,1)),L,.055,"chest",teal,edge,.45,5)
    wr=_one(M,"root"); pipe(M,[V(0,.38,.32),V(0,.34,.50),V(.06,.48,.60)],[.050,.032,.012],lambda p:wr,(rust,cream),7,line=.9,rings=10)
    face(M,s,skin,H+V(0,.01,0),.078,mix(teal,hexc("#0c4a48"),.5),"bright",aim=(.54,.20,-.82),lidc=dk)
    lump(M,s.surf(H+V(0,-.07,-.17),norm(V(0,.35,-1))),V(.042,.030,.028),V(0,1,0),mix(dk,hexc("#ff8a90"),.35),wh,rng,8,5,.0,.6)
    for q in(-1,1):
        for dy in(.0,-.035):
            p=H+V(q*.10,-.07+dy,-.24); pipe(M,[p,p+V(q*.14,dy*.5,-.02),p+V(q*.24,dy-.05,.02)],[.007,.004,.002],lambda x:wh,(cream,WHITE),3,line=.2,flut=.2,rings=6)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ morrayne: the rubble a glacier leaves, walking, with its river still running through it
def _rock(M,c,R,w,col,rng,snow=None,seg=8,rn=5):
    """a faceted boulder: flat shaded, paler on top"""
    P=[]
    jit=1+rng.uniform(-.20,.20,(rn+1,seg))
    for i in range(rn+1):
        th=np.pi*i/rn
        for k in range(seg):
            ph=2*np.pi*(k+.5*(i%2))/seg; o=V(np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)); P.append(c+o*R*(jit[i,k] if 0<i<rn else 1))
    P=np.array(P); VP=[];VN=[];VC=[];F=[]
    for i in range(rn):
        for k in range(seg):
            q,r=i*seg+k,i*seg+(k+1)%seg
            for tri in((q,r,q+seg),(r,r+seg,q+seg)):
                a,b_,d=P[list(tri)]; n=np.cross(b_-a,d-a)
                if np.linalg.norm(n)<1e-7: continue
                n=norm(n); 
                if np.dot(n,(a+b_+d)/3-c)<0: n=-n
                cc=col*(1.0+.20*n[1])
                if snow is not None and n[1]>.55: cc=snow
                base=len(VP); VP+=[a,b_,d]; VN+=[n]*3; VC+=[np.clip(cc,0,1)]*3; F.append((base,base+1,base+2))
    VP=np.array(VP); VN=np.array(VN); M.add(VP,M._orient(VP,np.array(F),VN),VN,np.array(VC),np.zeros((len(VP),2)),w=np.tile(w,(len(VP),1)),line=1.0)

def morrayne(b,s,J,M,rng):
    ice,pale,sun=cols_of(b); dk=mix(ice,hexc("#04141a"),.6); rock=mix(ice,hexc("#5c6470"),.45); rock2=mix(rock,hexc("#2c3844"),.45); tanr=mix(rock,hexc("#8a7a68"),.45)
    snow=mix(pale,WHITE,.55); water=hexc("#28d0f0"); foam=hexc("#e8fdff"); deepw=hexc("#0878c8")
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=V(0,1.30,-.30)
    s.ell(H,V(.20,.18,.19),"head","body",.05)
    m=bake(M,s,500,.02,lambda v,n,m:cmap(m,ice)); skin=faces.Skin(s,m["v"],m["f"])
    # the rubble: two banks of boulders with a cleft down the middle for the river
    for q in(-1,1):
        _rock(M,V(q*.47,1.18,.02),V(.34,.33,.32),wc,rock,rng,snow); _rock(M,V(q*.40,.83,.02),V(.27,.27,.27),wc,rock2,rng)
        _rock(M,V(q*.29,.60,.06),V(.22,.21,.22),wr,tanr,rng); _rock(M,V(q*.36,1.38,.22),V(.20,.18,.19),wc,tanr,rng,snow)
        _rock(M,V(q*.22,1.02,.30),V(.19,.21,.17),wc,rock2,rng)
        M.crystal(V(q*.56,1.40,.04),norm(V(q*.45,1,.15)),.44,.090,"chest",mix(pale,water,.4),WHITE*.95,.35,5)
        M.crystal(V(q*.36,1.52,.24),norm(V(q*.25,1,.35)),.28,.062,"chest",pale,WHITE*.95,.35,5)
        i=0 if q<0 else 1
        a,ab=J[f"arm{i}"],J[f"arm{i}b"]; wa,wb=_one(M,f"arm{i}"),_one(M,f"arm{i}b")
        _rock(M,a+V(q*.02,-.10,0),V(.17,.22,.18),wa,rock2,rng); _rock(M,ab+V(q*.02,-.06,-.02),V(.20,.20,.20),wb,rock,rng,snow); _rock(M,ab+V(q*.03,-.32,-.06),V(.23,.19,.24),wb,tanr,rng)
        k=J[f"leg{i}l"]; _rock(M,(J[f"leg{i}u"]+k)*.5,V(.17,.21,.19),_one(M,f"leg{i}u"),rock2,rng); _rock(M,V(q*.29,.15,-.02),V(.22,.17,.25),_one(M,f"leg{i}l"),rock,rng)
    _rock(M,V(0,.66,-.06),V(.30,.24,.20),wr,dk,rng); _rock(M,V(0,1.00,-.08),V(.34,.30,.18),wc,dk,rng)
    # the river: it wells from the pool on its shoulders and pours down its back to the ground
    course=[V(0,1.52,-.10),V(.05,1.50,.14),V(-.06,1.35,.33),V(.07,1.10,.45),V(-.04,.84,.46),V(.04,.58,.47),V(.0,.30,.55),V(0,.05,.66)]
    widths=(.14,.18,.15,.17,.14,.16,.20,.34)
    n=22; T=np.linspace(0,1,n); at=lambda pts,t: np.array([np.interp(t,np.linspace(0,1,len(pts)),[p[k] for p in pts]) for k in range(len(pts[0]))])
    g=[];cols=[];W=[]
    for i,t in enumerate(T):
        p=at(course,t); wd=float(np.interp(t,np.linspace(0,1,len(widths)),widths))
        g.append([p+V(u*wd,.02*(1-u*u),.04*(1-u*u)) for u in(-1,-.55,0,.55,1)])
        cols.append([foam,water,deepw if (i//2)%2 else water,foam if i%4==1 else water,foam])
        W.append([wc if t<.5 else wc*.5+wr*.5 if t<.65 else wr]*5)
    sheet(M,np.array(g),cols,np.array(W),.050,.45,np.array([[0,.02,.03,.02,0]]*n),1.0,cols)
    for p,r in(((-.22,.06,.72),.10),((.20,.06,.76),.085),((.0,.10,.82),.11),((-.08,.04,.86),.07),((.34,.04,.68),.06)):
        lump(M,V(*p),V(r,r*.55,r),V(0,1,0),foam,wr,rng,9,5,.2,.6,.4)
    _oval(M,V(0,1.53,-.08),V(1,0,0),V(0,0,-1),V(0,1,0),.20,.20,.05,wc,water,foam,.8,18,.5)
    # the old sunset it is carrying west, standing up out of the source
    c=V(0,1.70,-.04)
    lump(M,c,V(.15,.15,.15),V(0,1,0),sun,wc,rng,12,9,.0,.8,.85)
    ring(M,c,.20,V(0,0,1),.018,wc,mix(sun,hexc("#ffd060"),.6),5,24,.85,0.,.7)
    for a in np.linspace(-1.9,1.9,7):
        d=V(np.sin(a),np.cos(a),0); M.crystal(c+d*.215,d,.13,.030,"chest",mix(sun,hexc("#ff7040"),.45),hexc("#ffe890"),.85,4)
    # the face, a cold block of ice hung in front of the rubble
    _rock(M,H+V(0,.15,.02),V(.27,.10,.20),wh,rock,rng,snow)
    for q in(-1,1):
        M.crystal(H+V(q*.10,-.14,-.14),norm(V(q*.15,-1,-.15)),.24,.040,"head",snow,WHITE*.95,.2,4)
    face(M,s,skin,H,.070,sun,"gentle",aim=(.50,.12,-.86),lidc=dk)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ noctael: a great moth cut out of the night sky, with its own moon going round
def noctael(b,s,J,M,rng):
    void,mauve,rose=cols_of(b); navy=hexc("#070a30"); indigo=hexc("#161a5e"); neb=mix(mauve,rose,.55)*.85; star=hexc("#fff8d0"); silver=hexc("#b8c4ff"); gold=hexc("#ffe488")
    wh=_one(M,"head"); wc=_one(M,"chest")
    s.ell(V(0,.86,-.02),V(.17,.17,.26),"chest","body",.07); s.ell(V(0,.93,-.25),V(.19,.17,.17),"head","body",.06)
    s.cone(V(0,.80,.16),V(0,.62,.56),.14,.04,"root","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,navy); return paint_on(c,smooth(.6,.95,np.sin(z*30))*(z>0),indigo)
    m=bake(M,s,1100,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    def wing(q,outline,root,w0,w1,split,nr=6):
        """a fan from the root out to a drawn edge: rings of the night, a milky way across them"""
        O=V(q*.12,.93,root); n=len(outline)
        g=[]
        for t in np.linspace(.04,1,nr):
            row=[O+(V(q*x,y,z)-O)*t+V(0,.05*np.sin(np.pi*t),0) for x,y,z in outline]; g.append(row)
        g=np.array(g)
        cols=[[silver if i==nr-1 else indigo if i==nr-2 else mix(navy,neb,max(0,1-abs((i*1.0+k*.55)-4.2)/1.5)*.85) if i>0 else navy for k in range(n)] for i in range(nr)]
        W=np.array([[w0 if abs(g[i,k][0])<split else w1 for k in range(n)] for i in range(nr)])
        fl=np.array([[.10 if i==nr-1 else .03 if i==nr-2 else 0 for k in range(n)] for i in range(nr)])
        sheet(M,g,cols,W,.030,.10,fl,1.0,cols)
        for k in range(n-1):
            a,c=g[nr-1,k],g[nr-1,k+1]; w=W[nr-1,k]
            pipe(M,[a,(a+c)*.5,c],[.022,.022,.022],lambda p,w=w:w,(silver,silver),4,glow=.6,flut=.1,line=.6,rings=3)
        for j in range(17):
            i=int(rng.integers(1,nr-1)); k=int(rng.integers(0,n-1)); f,h=rng.uniform(),rng.uniform()
            p=(g[i,k]*(1-f)+g[i,k+1]*f)*(1-h)+(g[i+1,k]*(1-f)+g[i+1,k+1]*f)*h
            r=.075 if j<3 else rng.uniform(.022,.045)
            for sg in(1,-1): _star(M,p+V(0,sg*.019,0),V(0,sg,0),r,W[i,k],star if j%4 else gold)
        # the fan's lines of stars joined, a constellation
        pts=[g[nr-3,1],g[nr-2,3],g[2,4],g[nr-2,min(n-1,5)]]
        for a,c in zip(pts,pts[1:]):
            pipe(M,[a+V(0,.024,0),(a+c)*.5+V(0,.03,0),c+V(0,.024,0)],[.006,.006,.006],lambda p:w1 if abs(p[0])>split else w0,(silver,silver),3,glow=.8,line=0,rings=4)
    for i,q in enumerate((-1,1)):
        w0,w1=_one(M,f"wing{i}"),_one(M,f"wing{i}b")
        wing(q,((.10,.98,-.46),(.52,1.20,-.78),(1.10,1.50,-.86),(1.62,1.74,-.56),(1.54,1.54,-.12),(1.16,1.16,.02),(.62,1.00,.04),(.16,.93,.04)),-.10,w0,w1,.62)
        wing(q,((.16,.92,.02),(.72,.98,.10),(1.12,.98,.36),(1.02,.90,.66),(.72,.82,.70),(.62,.66,1.20),(.42,.78,.62),(.12,.84,.34)),.08,w0,w0*.5+w1*.5,.62)
    # the moon that goes round it
    wo=_one(M,"orbit"); C=V(0,1.62,.62); R=.26
    A=np.linspace(-2.35,2.35,19); outer=[C+V(np.sin(a)*R,np.cos(a)*R,0) for a in A]
    g=np.array([[outer[k],(outer[k]+C+V(np.sin(a)*R*(.55+.45*(abs(a)/2.35)**2),np.cos(a)*R*(.55+.45*(abs(a)/2.35)**2),0))*.5,C+V(np.sin(a)*R*(.55+.45*(abs(a)/2.35)**2),np.cos(a)*R*(.55+.45*(abs(a)/2.35)**2),0)] for k,a in enumerate(A)])
    sheet(M,g,[[gold,star,gold]]*19,np.tile(wo,(19,3,1)),np.array([[.02,.11,.02]]*19),.95,0.,1.0,[[gold,star,gold]]*19)
    for dx,dy,r in((.30,.16,.055),(-.32,-.02,.040),(.10,-.20,.030)): _star(M,C+V(dx,dy,0),V(0,0,1),r*1.4,wo,star); _star(M,C+V(dx,dy,-.004),V(0,0,-1),r*1.4,wo,star)
    # feathered feelers and two quiet lights for eyes
    for q in(-1,1):
        p=[V(q*.07,1.06,-.32),V(q*.20,1.34,-.44),V(q*.40,1.46,-.44),V(q*.58,1.40,-.36)]
        pipe(M,p,[.022,.016,.012,.006],lambda x:wh,(silver,star),5,flut=.2,line=.8,rings=12)
        for t in(.35,.55,.75,.92):
            o=np.array([np.interp(t,np.linspace(0,1,4),[v[k] for v in p]) for k in range(3)]); pipe(M,[o,o+V(q*.03,-.02,-.10)],[.012,.004],lambda x:wh,(silver,silver),3,flut=.2,line=.4,rings=3)
    for k in range(9):
        a=2*np.pi*k/9; lump(M,V(np.sin(a)*.17,.94+np.cos(a)*.14,-.12),V(.07,.06,.07),V(np.sin(a),np.cos(a),0),silver if k%2 else mauve,wc,rng,7,4,.2,.6)
    eyes=[]
    for q in(-1,1):
        c=V(q*.10,.95,-.39); d=norm(V(q*.42,.14,-.9)); up=norm(V(0,1,0)-d*d[1]); right=np.cross(up,d)
        _oval(M,c,right,up,d,.078,.088,.038,_one(M,"eyes"),rose,void,.9,16,.6)
        _oval(M,c+d*.040,right,up,d,.030,.050,.012,_one(M,"eyes"),void,None,0,10)
        _oval(M,c+d*.054+up*.028+right*.022,right,up,d,.016,.016,.004,_one(M,"eyes"),WHITE,None,0,8,.9); eyes.append(c)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.25)

# ------------------------------------------------------------------ aubade: it walks the deep with the sunrise on its back
def aubade(b,s,J,M,rng):
    night,cream,gold=cols_of(b); dk=mix(night,hexc("#060c14"),.6); slate=mix(night,hexc("#5a86a0"),.35); rose=hexc("#ff5a72"); orange=hexc("#ff8c28"); pale=hexc("#fff2a8")
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=V(0,1.80,-1.28)
    s.ell(V(0,.74,.02),V(.34,.30,.55),"chest","body",.12); s.ell(V(0,.72,.34),V(.30,.27,.34),"root","body",.12)
    s.cone(V(0,.82,-.38),J["neck"],.22,.17,"chest","body",.09)
    s.cone(J["neck"],V(0,1.34,-1.02),.17,.115,"neck","body",.07); s.cone(V(0,1.34,-1.02),H,.115,.095,"neck","body",.06)
    s.ell(H,V(.15,.13,.17),"head","body",.05); s.ell(H+V(0,-.04,-.15),V(.10,.075,.11),"head","muzzle",.05)
    tail=[V(0,.74,.56),J["tail1"],J["tail2"],J["tail3"],V(0,.52,1.90)]
    for a,c,r0,r1,bn in zip(tail,tail[1:],(.22,.15,.09,.05),(.15,.09,.05,.015),("root","tail1","tail2","tail3")): s.cone(a,c,r0,r1,bn,"body",.07)
    for i in range(4):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; q=np.sign(K[0]); foot=V(q*.29,.09,K[2]+(.0))
        s.cone(J[u]+V(-q*.02,.04,0),K,.155,.105,u,"body",.07); s.cone(K,foot,.100,.090,l,"leg",.03); s.ell(foot+V(0,-.02,-.02),V(.125,.075,.135),l,"hoof",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,night)
        c=paint_on(c,smooth(-.05,-.5,n[:,1]*.8+n[:,2]*.5)*smooth(.2,.3,y),cream); c=paint_on(c,part(m,"hoof"),slate)
        c=paint_on(c,smooth(.7,.95,np.sin(x*24+z*11)*np.sin(z*19-y*15))*smooth(.3,.7,n[:,1]),slate)
        return c
    m=bake(M,s,2300,.024,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the sunrise: half a sun standing across its back, and rays fanned out from it
    C=V(0,.98,.22); A=np.linspace(-1.62,1.62,25)
    w2=wc*.5+wr*.5
    def arc(r,z=0.): return [C+V(np.sin(a)*r,np.cos(a)*r,z-.55*r*np.sin(a)**2) for a in A]
    for r0,r1,c0,c1,z0,z1,th in((.02,.30,pale,pale,0,0,.11),(.30,.44,gold,gold,0,.01,.085),(.44,.55,orange,orange,.01,.02,.065)):
        g=np.array([arc(r0,z0),arc((r0+r1)*.5,(z0+z1)*.5),arc(r1,z1)])
        cols=[[c0]*25,[mix(c0,c1,.5)]*25,[c1]*25]
        sheet(M,g,cols,np.tile(w2,(3,25,1)),th,.75,0.,.8,cols)
    for k,a in enumerate(np.linspace(-1.50,1.50,11)):
        L=.62 if k%2==0 else .40; wd=.115 if k%2==0 else .085
        d=V(np.sin(a),np.cos(a),0); e=V(np.cos(a),-np.sin(a),0)
        g=np.array([[C+d*(.53+L*t)+e*u*wd*(1-t*.96)+V(0,0,.03+.05*t*t-(.55*(.53+L*t)-.16*t)*np.sin(a)**2+.07*(u==0)) for u in(-1,0,1)] for t in np.linspace(0,1,4)])
        c0,c1=(orange,rose) if k%2==0 else (gold,orange)
        cols=[[mix(c0,c1,t)]*3 for t in np.linspace(0,1,4)]
        sheet(M,g,cols,np.tile(w2,(4,3,1)),.050,.55,np.array([[0,0,0],[.02]*3,[.06]*3,[.12]*3]),1.0,cols)
    # low cloud banks the sun rises out of, lying along its back
    for x,y,z,r in((-.34,.96,.20,.135),(.34,.96,.24,.13),(-.18,1.00,.36,.10),(.20,.99,.10,.095),(0,1.00,.40,.09)):
        lump(M,V(x,y,z),V(r,r*.62,r),V(0,1,0),mix(rose,cream,.55),w2,rng,10,6,.12,.9,.3)
    for z,r in((.56,.050),(.74,.040)): lump(M,V(0,.98-(z-.5)*.3,z),V(r,r,r),V(0,1,0),gold,wr,rng,8,6,.0,0.,.9)
    # a small morning star still at the end of its neck
    c=H+V(0,.34,.02)
    for q in(-1,1): pipe(M,[H+V(q*.09,.09,.02),H+V(q*.17,.27,.03),H+V(q*.07,.47,.02)],[.032,.022,.008],lambda p:wh,(cream,gold),7,line=.9,rings=12)
    lump(M,c,V(.085,.085,.085),V(0,1,0),pale,wh,rng,10,8,.0,.7,.95)
    for q in(-1,1): leaf(M,H+V(q*.12,.02,.06),norm(V(q*1,.15,.6)),V(0,1,0),.22,.07,wh,night,slate,dk,flut=.25,droop=.05)
    face(M,s,skin,H+V(0,.015,0),.062,gold,"sleepy",aim=(.62,.22,-.76),lidc=mix(night,dk,.3))
    faces.stroke(M,skin,[s.surf(H+V(0,-.05,-.14),norm(V(x,-.15+.45*x*x,-1))) for x in np.linspace(-.5,.5,9)],V(0,0,-1),.008,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ umbrant: a shadow that has stood up off the floor; only its edges catch light
def umbrant(b,s,J,M,rng):
    wine,dark,flame=cols_of(b); black=mix(dark,hexc("#04020a"),.55); plum=mix(wine,black,.55); edge=flame; hot=hexc("#ffb23a")
    wh=_one(M,"head"); wn=_one(M,"neck"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=V(0,1.56,-.70)
    s.ell(H,V(.20,.19,.20),"head","body",.06)
    m=bake(M,s,600,.02,lambda v,n,m:cmap(m,black)); skin=faces.Skin(s,m["v"],m["f"])
    def W(y): return wr if y<.6 else wr*(.9-y)/.3+wc*(y-.6)/.3 if y<.9 else wc if y<1.05 else wc*(1.3-y)/.25+wn*(y-1.05)/.25 if y<1.3 else wn*(1.56-y)/.26+wh*(y-1.3)/.26 if y<1.56 else wh
    # the standing shape: broad hunched shoulders, a narrow waist, a skirt that pools and tears at the floor
    lv=((.16,.50,.44,-.06),(.34,.34,.33,-.10),(.62,.25,.27,-.20),(.90,.33,.27,-.34),(1.14,.46,.27,-.46),(1.32,.40,.23,-.56),(1.48,.21,.20,-.66),(1.66,.20,.19,-.69),(1.84,.09,.10,-.62),(2.00,.012,.015,-.50))
    ys=[l[0] for l in lv]; Y=np.linspace(ys[0],ys[-1],24)
    wx=np.interp(Y,ys,[l[1] for l in lv]); dz=np.interp(Y,ys,[l[2] for l in lv]); cz=np.interp(Y,ys,[l[3] for l in lv])
    n=24; P=[];N=[];C=[];Wt=[]
    for i,y in enumerate(Y):
        for k in range(n):
            a=2*np.pi*k/n; yy=y
            if i==0: yy=y-.12*(k%2)
            face_hole=1.46<y<1.70 and np.cos(a)<-.55      # the hood opens in front
            r=1.0 if not face_hole else .62
            P.append(V(np.sin(a)*wx[i]*r*(1+.14*(i==0 and k%2)),yy,cz[i]+np.cos(a)*dz[i]*r)); N.append(norm(V(np.sin(a)/max(wx[i],.05),.1,np.cos(a)/max(dz[i],.05))))
            C.append(black if face_hole else mix(black,plum,smooth(1.1,.2,y)*(.35+.65*(k%3==0)))); Wt.append(W(y))
    F=[]
    for i in range(len(Y)-1):
        for k in range(n): q,r_=i*n+k,i*n+(k+1)%n; F+=[(q,r_,q+n),(r_,r_+n,q+n)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,np.array(C),np.zeros((len(P),2)),w=np.array(Wt),line=1.0)
    # the lit edge: down both sides of the shape and over its hood
    for q in(-1,1):
        pts=[V(q*wx[i]*1.02,Y[i],cz[i]) for i in range(len(Y))]
        for a_,c_,i in zip(pts,pts[1:],range(len(pts))):
            w=W((Y[i]+Y[i+1])/2); r=.030 if .5<Y[i]<1.5 else .022
            pipe(M,[a_,(a_+c_)*.5,c_],[r,r,r],lambda p,w=w:w,(edge,edge),5,glow=1.,line=0,rings=3)
    hood=[V(np.sin(a)*.17,1.58+np.cos(a)*.17,-.87-.03*np.cos(a)) for a in np.linspace(-2.1,2.1,15)]
    pipe(M,hood,[.006,.012,.018,.022,.025,.026,.026,.026,.026,.026,.025,.022,.018,.012,.006],lambda p:wh,(edge,edge),5,glow=1.,line=0,rings=30)
    # two slow curls of itself lifting off the shoulders, and a lit hem where it leaves the floor
    for q in(-1,1):
        o=V(q*.40,1.12,-.42); p=[o,o+V(q*.30,.04,.14),o+V(q*.46,.24,.30),o+V(q*.38,.42,.40),o+V(q*.26,.38,.42)]
        pipe(M,p,[.095,.066,.044,.026,.006],lambda x:wc,(black,plum),7,flut=.3,line=1.0,rings=16)
        pipe(M,[v+V(0,.07*(1-j/4)+.008,0) for j,v in enumerate(p)],[.010,.013,.012,.009,.003],lambda x:wc,(edge,hot),4,glow=1.,flut=.3,line=0,rings=16)
    hem=[V(np.sin(2*np.pi*k/n)*wx[0]*(1+.14),Y[0]-.12*(k%2),cz[0]+np.cos(2*np.pi*k/n)*dz[0]) for k in range(n+1)]
    for a_,c_ in zip(hem,hem[1:]): pipe(M,[a_,(a_+c_)*.5,c_],[.014,.014,.014],lambda p:wr,(edge,edge),4,glow=1.,line=0,rings=3)
    # it has no paws: dark tongues of itself that it goes on
    for i in range(4):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; q=np.sign(K[0]); foot=V(q*(.30 if i<2 else .26),.02,K[2]+(-.16 if i<2 else .16))
        pipe(M,[V(q*.14,.62,K[2]*.6-.12),V(q*.24,.30,K[2]),foot],[.11,.075,.050],lambda p,u=u,l=l:_one(M,u) if p[1]>.3 else _one(M,l),(black,black),8,line=1.0,rings=8)
        for dx in(-.08,.08):
            pipe(M,[foot+V(0,.03,0),foot+V(dx,-.005,-.10 if i<2 else .02),foot+V(dx*1.9,-.015,-.17 if i<2 else .14)],[.040,.022,.003],lambda p,l=l:_one(M,l),(black,plum),5,line=.8,rings=6)
    # the very long tail that goes up over its head, a wet pad at the end pinching out a flame
    tp=[V(0,.55,.02),V(0,.66,.52),V(0,.98,.92),V(.10,1.56,1.02),V(.24,2.00,.70),V(.28,2.14,.28)]
    def tw(p): return wr if p[2]<.3 and p[1]<1. else _one(M,"tail1") if p[1]<1.0 else _one(M,"tail2") if p[1]<1.7 else _one(M,"tail3")
    pipe(M,tp,[.105,.072,.052,.040,.032,.028],tw,(black,plum),9,line=1.0,rings=24)
    pipe(M,[p+V(0,.012,.045) for p in tp[1:]],[.010,.014,.014,.012,.008],tw,(edge,edge),4,glow=1.,line=0,rings=20)
    wt=_one(M,"tail3"); end=tp[-1]
    lump(M,end,V(.095,.075,.10),V(0,1,0),wine,wt,rng,11,7,.04,1.0)
    for q in(-1,1): pipe(M,[end+V(q*.06,-.02,-.02),end+V(q*.11,-.10,-.10),end+V(q*.04,-.17,-.13)],[.045,.030,.012],lambda p:wt,(wine,plum),7,line=1.0,rings=8)
    f=end+V(0,-.20,-.13)
    lump(M,f,V(.070,.085,.070),V(0,1,0),hot,wt,rng,9,7,.05,.6,.95)
    pipe(M,[f+V(0,-.04,0),f+V(.02,-.12,.01),f+V(-.01,-.20,.0)],[.045,.026,.003],lambda p:wt,(edge,hot),6,glow=1.,flut=.4,line=0,rings=8)
    # two long ears of shadow and the eyes in the hood
    for q in(-1,1):
        p=[V(q*.15,1.70,-.68),V(q*.34,1.94,-.60),V(q*.46,2.16,-.44)]
        pipe(M,p,[.085,.048,.004],lambda x:wh,(black,plum),7,flut=.15,line=1.0,rings=9)
        pipe(M,[v+V(0,.0,-.05*(1-j/2)) for j,v in enumerate(p)],[.010,.011,.003],lambda x:wh,(edge,edge),4,glow=1.,flut=.15,line=0,rings=8)
    eyes=[]
    for q in(-1,1):
        c=V(q*.082,1.60,-.875); d=norm(V(q*.22,.04,-1)); up=norm(V(0,1,0)-d*d[1]); right=np.cross(up,d); 
        _oval(M,c,right,up,d,.056,.040,.020,_one(M,"eyes"),edge,hot,.8,14,1.0)
        _oval(M,c+d*.022,right,up,d,.011,.034,.006,_one(M,"eyes"),INK,None,0,10); eyes.append(c)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.3)

HAND=dict(delvin=delvin,morrayne=morrayne,noctael=noctael,aubade=aubade,umbrant=umbrant)
