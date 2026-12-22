"""Two silk weavers and two ore turtles, each told apart from far off: a frozen lid on eight legs,
an aurora loom, a copper kettle, and a dome that carries lightning rods."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, pipe, lump, sheet, finish, cols_of
from hand2 import toes
from hand15 import ring
from hand16 import lids, legs_jointed

def _zig(M,a,b_,w,col,rng,r=.012,jag=.07,n=6):
    """a bright forked spark between two points"""
    pts=[a+(b_-a)*t+(V(*rng.uniform(-jag,jag,3)) if 0<k<n-1 else 0) for k,t in enumerate(np.linspace(0,1,n))]
    for p,q in zip(pts,pts[1:]): pipe(M,[p,(p+q)*.5,q],[r,r,r*.7],lambda p_:w,(col,WHITE*.95),3,glow=1.,flut=.25,line=0,rings=3)

# ------------------------------------------------------------------ rimelid: a plum furball that carries its own lid of frozen silk
def rimelid(b,s,J,M,rng):
    frost,plum,coral=cols_of(b); dk=lids(plum); deep=mix(plum,hexc("#140a22"),.55); fur=mix(plum,hexc("#c9a8e0"),.45)
    ice=mix(frost,hexc("#bfeaf5"),.35); strand=hexc("#4f8fc0"); shade=mix(frost,hexc("#8f86c8"),.55)
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    H=V(0,.53,-.30)
    s.ell(V(0,.50,.14),V(.24,.21,.25),"root","body",.07); s.ell(V(0,.49,-.12),V(.17,.14,.16),"chest","body",.07); s.ell(H,V(.21,.18,.17),"head","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum)
        c=paint_on(c,smooth(.48,.36,y),deep); c=paint_on(c,smooth(-.3,-.42,z)*smooth(.57,.47,y),fur); return c
    m=bake(M,s,1100,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    for k in range(44):   # the ruff and the fluffy rump
        d=norm(V(*rng.normal(0,1,3))); c_,w,bone=(V(0,.50,.14),wr,"root") if k<30 else (V(0,.52,-.16),wc,"chest")
        if d[2]<-.55 or d[1]<-.6: d=norm(V(d[0],abs(d[1]),abs(d[2])))
        p=s.surf(c_,d); M.blade(p-d*.02,norm(d*.5+V(0,0,.8)),d,.11+.04*rng.random(),.045,bone,plum,fur,curl=.25,th=.35,rings=3)
    feet=[V(q*x,.0,z) for i,(x,z) in enumerate(((.66,-.66),(.80,-.26),(.80,.20),(.66,.62))) for q in(-1,1)]
    legs_jointed(M,J,rng,feet,.058,plum,deep,arch=.7,band=frost,tuft=fur,puff=True)
    # the lid: a shallow cap of frozen silk, lifted at the front so the face looks out from under it
    C=V(0,.93,.10); ax=norm(V(0,1,.30)); X=V(1,0,0); Z=norm(np.cross(X,ax)); Z=Z if Z[2]>0 else -Z; R=.60
    def at(r,a,lift=0.):
        scal=1+.05*np.cos(a*10)*r*r
        return C+(X*np.sin(a)+Z*np.cos(a))*R*r*scal+ax*(.24*(1-r*r)+lift)
    nr,na=7,31; A=np.linspace(0,2*np.pi,na); Rr=np.linspace(.02,1,nr)
    grid=np.array([[at(r,a) for a in A] for r in Rr])
    top=np.array([[mix(WHITE*.93,ice,smooth(0,.8,r))*(1 if j%4<2 else .93) for j,a in enumerate(A)] for r in Rr])
    top[-1]=strand
    und=np.array([[mix(shade,ice,smooth(.5,1,r)) for a in A] for r in Rr])
    sheet(M,grid,und,np.tile(wc,(nr,na,1)),.045,.28,0.,1.0,top)
    lift=.040
    for j in range(10):   # the web: spokes and two swags of strands
        a=2*np.pi*j/10; a2=2*np.pi*(j+1)/10
        pipe(M,[at(r,a,lift) for r in(.06,.4,.7,1.0)],[.010,.010,.010,.009],lambda p:wc,(strand,strand),3,line=0,rings=6)
        for r in(.45,.76):
            pipe(M,[at(r,a,lift),at(r*.90,(a+a2)/2,lift),at(r,a2,lift)],[.008,.008,.008],lambda p:wc,(strand,strand),3,line=0,rings=5)
    for j in range(20):   # icicles round the rim, longer at the back
        a=2*np.pi*j/20; p=at(.97,a); back=np.cos(a); L=(.09+.08*max(0,back))*(1.45 if j%2==0 else .8)
        M.crystal(p,norm(V(np.sin(a)*.25,-1,np.cos(a)*.25)),L,.030,"chest",ice,WHITE*.95,.3,4)
    pipe(M,[V(0,.66,.14),V(0,.90,.16),at(.05,0)],[.050,.032,.045],lambda p:wc if p[1]>.8 else wr,(deep,ice),7,line=.8,rings=8)
    lump(M,at(0,0,.07),V(.075,.070,.075),ax,coral,wc,rng,10,7,.02,1.0,.25)
    face(M,s,skin,H+V(0,.005,0),.078,coral,"bright",aim=(.46,.02,-.88),lidc=dk)
    for q in(-1,1):
        for dx,dy in((.085,.135),(.165,.085)):
            p=s.surf(H,norm(V(q*dx,dy,-.16))); lump(M,p,V(.021,.021,.018),V(0,1,0),coral,wh,rng,8,5,.0,.5,.35)
        pipe(M,[H+V(q*.055,-.10,-.14),H+V(q*.065,-.145,-.17),H+V(q*.035,-.185,-.16)],[.030,.020,.004],lambda p:wh,(hexc("#f3e2c8"),WHITE*.95),6,line=.8,rings=7)
    finish(M,s,low=.25,stroke=.35)

# ------------------------------------------------------------------ auroweft: it raises a loom of aurora over its own back
def auroweft(b,s,J,M,rng):
    indigo,pale,mint=cols_of(b); dk=lids(indigo); deep=mix(indigo,hexc("#0e0622"),.55); lil=mix(indigo,hexc("#9a78d8"),.5)
    cyan=hexc("#46c8ff"); violet=hexc("#9a6bff"); rose=hexc("#ff86c8")
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    H=V(0,.78,-.43)
    s.ell(V(0,.82,.28),V(.27,.23,.34),"root","body",.08); s.ell(V(0,.71,-.16),V(.19,.16,.23),"chest","body",.09); s.ell(H,V(.19,.17,.17),"head","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,indigo)
        c=paint_on(c,smooth(.76,.62,y),deep); c=paint_on(c,smooth(.05,.022,np.abs(np.abs(x)-.10-.05*np.sin(z*14)))*smooth(.06,.14,z)*smooth(.86,.94,y),mint)
        c=paint_on(c,smooth(-.46,-.55,z)*smooth(.80,.70,y),pale); return c
    m=bake(M,s,1200,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    feet=[V(q*x,.0,z) for i,(x,z) in enumerate(((.74,-.86),(.96,-.36),(.96,.26),(.76,.82))) for q in(-1,1)]
    legs_jointed(M,J,rng,feet,.046,indigo,lil,arch=1.0,band=mint,tuft=pale,puff=False)
    for k in range(18):   # a collar of frost
        a=np.pi*(k/17*1.7-.85); d=norm(V(np.sin(a),np.cos(a)*.9,.28)); p=V(0,.745,-.29)+d*V(.17,.15,.10)
        M.blade(p,norm(d+V(0,0,.75)),d,.17 if k%2 else .12,.052,"head" if k%3 else "chest",pale,mix(pale,mint,.6),.3,.12,curl=.2,th=.3,rings=3)
    # the loom: a fan of silk standing up from the abdomen, coloured like the night sky
    C=V(0,1.02,.40); nr,na=7,29; A=np.linspace(-1.95,1.95,na)
    def at(t,a,dz=0.):
        rr=.12+t*(.74+.07*np.cos(a*7)*smooth(.5,1,t))
        return C+V(np.sin(a)*rr*1.10,np.cos(a)*rr*.98,.14*t+dz+.055*np.sin(a*9)*t)
    pal=[rose,violet,cyan,mint,mint,cyan,violet,rose]
    def sky(a):
        u=(a+1.95)/3.9*(len(pal)-1); i=int(min(u,len(pal)-2)); return mix(pal[i],pal[i+1],u-i)
    grid=np.array([[at(t,a) for a in A] for t in np.linspace(0,1,nr)])
    colsg=np.array([[mix(mix(indigo,sky(a),smooth(0,.55,t)),pale,(.55 if j%3==0 else .0)*smooth(.25,.9,t)+.6*smooth(.93,1,t)) for j,a in enumerate(A)] for t in np.linspace(0,1,nr)])
    W=np.zeros((nr,na,len(M.names))); W[:]=wr
    sheet(M,grid,colsg,W,.022,.55,.10,.9,colsg)
    for k in range(0,na,4):   # the warp threads and the drops of light that weigh them
        a=A[k]
        pipe(M,[at(t,a,.03) for t in(0,.45,.8,1.06)],[.020,.015,.012,.010],lambda p:wr,(deep,pale),4,glow=.3,line=0,rings=7)
        lump(M,at(1.08,a),V(.045,.050,.045),V(0,1,0),mix(sky(a),WHITE,.35),wr,rng,8,6,.0,.6,.9)
    for t in(.42,.74):
        for dz in(.028,-.028):
            pipe(M,[at(t,a,dz) for a in np.linspace(-1.95,1.95,9)],[.009]*9,lambda p:wr,(pale,pale),3,glow=.6,line=0,rings=24)
    for q in(-1,1):   # the two dark rods of the loom
        pipe(M,[V(q*.10,.90,.34),at(.35,q*1.98),at(.75,q*2.03),at(1.05,q*1.95)],[.070,.048,.032,.010],lambda p:wr,(deep,lil),7,line=1.0,rings=10)
    face(M,s,skin,H+V(0,.01,0),.076,mint,"proud",aim=(.46,.06,-.88),lidc=dk)
    for q in(-1,1):
        for dx,dy in((.075,.135),(.16,.09)):
            p=s.surf(H,norm(V(q*dx,dy,-.16))); lump(M,p,V(.020,.020,.017),V(0,1,0),mint,wh,rng,8,5,.0,.5,.8)
        pipe(M,[H+V(q*.055,-.09,-.14),H+V(q*.08,-.17,-.18),H+V(q*.035,-.23,-.15)],[.034,.022,.004],lambda p:wh,(lil,pale),6,line=.8,rings=7)
    finish(M,s,low=.3,stroke=.35)

def _stumps(s,J,r,n=4,claw="foot"):
    for i in range(n):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; q=np.sign(K[0]); an=V(K[0]+q*.04,r*.9,K[2]-.02)
        s.cone(J[u],K,r*1.35,r*1.15,u,"body",.06); s.cone(K,an,r*1.15,r*.95,l,"leg",.04); toes(s,an,l,r*1.25,r*.55,part="foot",drop=.55)

# ------------------------------------------------------------------ kettlit: a little copper kettle that walks, spout behind
def kettlit(b,s,J,M,rng):
    copper,cream,violet=cols_of(b); dk=lids(copper); deep=mix(copper,hexc("#4a1c14"),.55); shine=mix(copper,hexc("#ffd8a0"),.6); wood=hexc("#4a2c3a"); green=hexc("#5fb59a")
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    H=J["head"]+V(0,.02,.04); C=V(0,.52,.04)
    s.ell(V(0,.30,.02),V(.34,.14,.40),"chest","body",.06)
    s.cone(V(0,.36,-.28),J["neck"],.14,.12,"neck","body",.06); s.cone(J["neck"],H,.12,.13,"neck","body",.06)
    s.ell(H,V(.21,.19,.19),"head","body",.05); s.ell(H+V(0,-.06,-.14),V(.12,.08,.09),"head","muzzle",.05)
    _stumps(s,J,.095)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,cream)
        c=paint_on(c,smooth(.11,.07,y),deep); c=paint_on(c,smooth(.70,.78,y)*smooth(-.9,-.72,z),mix(copper,cream,.35)); return c
    m=bake(M,s,1100,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the pot: turned copper, round belly, a rolled foot, a lid with a knob
    n_=26
    prof=((.20,.22,deep),(.36,.25,deep),(.45,.33,copper),(.485,.44,copper),(.48,.54,shine),(.46,.62,copper),(.39,.74,copper),(.29,.815,copper),(.27,.83,deep),(.30,.855,shine),(.25,.90,copper),(.14,.945,shine),(.03,.96,copper))
    P=np.array([C+V(np.sin(2*np.pi*k/n_)*r,y-C[1],np.cos(2*np.pi*k/n_)*r) for r,y,_ in prof for k in range(n_)])
    Cc=np.array([mix(col,shine,.45*smooth(.75,1,np.cos(2*np.pi*k/n_+2.4))) for _,_,col in prof for k in range(n_)])
    Nn=[]
    for j,(r,y,_) in enumerate(prof):
        r0,y0,_=prof[max(j-1,0)]; r1,y1,_=prof[min(j+1,len(prof)-1)]; t=norm(V(r1-r0,y1-y0,0)); nx,ny=t[1],-t[0]
        for k in range(n_): a=2*np.pi*k/n_; Nn.append(norm(V(np.sin(a)*nx,ny,np.cos(a)*nx)))
    F=[]
    for j in range(len(prof)-1):
        for k in range(n_): q0,q1=j*n_+k,j*n_+(k+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
    M.add(P,M._orient(P,np.array(F),np.array(Nn)),np.array(Nn),Cc,np.zeros((len(P),2)),w=np.tile(wc,(len(P),1)),line=1.0)
    lump(M,V(0,1.005,.04),V(.085,.065,.085),V(0,1,0),violet,wc,rng,10,7,.02,1.0,.35)
    for k in range(14):   # rivets
        a=2*np.pi*k/14; lump(M,C+V(np.sin(a)*.488,-.035,np.cos(a)*.488),V(.022,.022,.022),V(0,1,0),shine,wc,rng,6,4,.0,.5)
    # the handle that loops over the lid
    arc=[V(np.sin(a)*.47,.66+np.cos(a)*.62,.04) for a in np.linspace(-1.45,1.45,9)]
    pipe(M,arc,[.040]*9,lambda p:wc,(deep,deep),8,line=1.0,rings=22)
    pipe(M,arc[2:7],[.062]*5,lambda p:wc,(wood,wood),8,line=1.0,rings=10)
    for q in(-1,1): lump(M,V(q*.465,.73,.04),V(.070,.070,.070),V(q,0,0),shine,wc,rng,8,6,.0,1.0)
    # the spout is its tail, and it puffs sparks
    wt=[_one(M,f"tail{i}") for i in(1,2,3)]
    tip=V(0,.90,.86)
    pipe(M,[V(0,.40,.42),V(0,.44,.62),V(0,.62,.76),tip],[.125,.085,.062,.055],lambda p:wc if p[2]<.55 else wt[0] if p[2]<.66 else wt[1] if p[2]<.74 else wt[2],(copper,shine),10,line=1.0,rings=14)
    ring(M,tip,.062,norm(V(0,1,.6)),.022,wt[2],deep,5,16)
    for d,L in((V(-.14,.18,.08),.0),(V(.06,.26,.10),0),(V(.18,.12,.02),0)):
        _zig(M,tip+V(0,.02,.01),tip+d,wt[2],violet,rng,.012,.04,4)
    # ore that has stuck to the dome
    for a,y in((1.9,.52),(-2.2,.66),(-1.0,.42)):
        base=C+V(np.sin(a)*.44,y-C[1],np.cos(a)*.44); out=norm(V(np.sin(a),(y-.45),np.cos(a)))
        lump(M,base,V(.085,.060,.085),out,hexc("#6d6478"),wc,rng,8,5,.2,1.0)
        for k in range(3): M.crystal(base+out*.02,norm(out+V(*rng.uniform(-.55,.55,3))),.11+.03*(k==0),.030,"chest",violet*.8,WHITE*.95,.45,5)
    face(M,s,skin,H+V(0,.02,0),.078,violet,"bright",aim=(.48,.12,-.86),lidc=dk)
    faces.stroke(M,skin,[s.surf(H+V(0,-.02,0),norm(V(x,-.50+.9*x*x,-1))) for x in np.linspace(-.22,.22,7)],V(0,0,-1),.010,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ dynashell: a storm dynamo, three rods on a banded dome
def dynashell(b,s,J,M,rng):
    teal,sand,violet=cols_of(b); dk=lids(teal); deep=mix(teal,hexc("#06181c"),.55); lit=mix(teal,hexc("#8fe0c0"),.45); copper=hexc("#d0793c"); shine=hexc("#ffd090"); vl=mix(violet,WHITE,.45)
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=J["head"]+V(0,.02,.05); C=V(0,.56,.02); R=V(.66,.45,.68)
    s.ell(V(0,.42,.02),V(.50,.19,.60),"chest","body",.07)
    s.cone(V(0,.50,-.42),J["neck"],.21,.17,"neck","body",.07); s.cone(J["neck"],H,.17,.16,"neck","body",.07)
    s.ell(H,V(.24,.21,.23),"head","body",.06); s.ell(H+V(0,-.07,-.17),V(.16,.11,.12),"head","muzzle",.05)
    _stumps(s,J,.14)
    s.cone(V(0,.50,.56),J["tail2"],.14,.09,"tail1","body",.06); s.cone(J["tail2"],J["tail3"]+V(0,-.02,.10),.09,.08,"tail3","body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal)
        c=paint_on(c,smooth(.45,.38,y)*smooth(.34,.24,np.abs(x))*smooth(.6,.4,z),sand); c=paint_on(c,smooth(.74,.66,y)*smooth(-.75,-.88,z),sand)
        c=paint_on(c,smooth(.16,.10,y),deep); c=paint_on(c,smooth(.86,.94,y)*smooth(-.8,-.95,z),deep); return c
    m=bake(M,s,1380,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the dome, wound with copper like a coil
    n_,nr=40,13; TH=np.linspace(0.02,1.62,nr)
    def on(th,a,out=0.): return C+V(np.sin(th)*np.sin(a)*(R[0]+out),np.cos(th)*(R[1]+out),np.sin(th)*np.cos(a)*(R[2]+out))
    kinds=(lit,lit,lit,lit,teal,teal,teal,teal,teal,teal,deep,deep,sand)
    P=np.array([on(t,2*np.pi*k/n_) for t in TH for k in range(n_)])
    Cc=np.array([mix(kinds[j],deep,.6*(np.cos(2*np.pi*k/n_*8+np.pi)>.3)*(j>2)) for j in range(nr) for k in range(n_)])
    Nn=norm((P-C)/(R*R))
    F=[]
    for j in range(nr-1):
        for k in range(n_): q0,q1=j*n_+k,j*n_+(k+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
    M.add(P,M._orient(P,np.array(F),Nn),Nn,Cc,np.zeros((len(P),2)),w=np.tile(wc,(len(P),1)),line=1.0)
    for k in range(8):   # copper seams between the plates
        a=2*np.pi*(k+.5)/8; pipe(M,[on(th,a,.006) for th in np.linspace(.42,1.55,6)],[.020,.028,.032,.034,.034,.030],lambda p:wc,(shine,copper),5,line=.7,rings=10)
    for th,col,tb in((.42,copper,.036),(1.14,copper,.038),(1.60,sand,.060)):
        pipe(M,[on(th,a,.008) for a in np.linspace(0,2*np.pi,33)],[tb]*33,lambda p:wc,(col,col),6,line=.9,rings=44)
    # three rods, a fan behind the rider
    tips=[]
    for k,(x,z,hx,hy,hz,L) in enumerate(((0,.46,0,1.0,.35,.80),(-.42,.26,-.55,1.0,.22,.62),(.42,.26,.55,1.0,.22,.62))):
        base=V(x,C[1]+R[1]*np.sqrt(max(.05,1-(x/R[0])**2-(z/R[2])**2))-.04,z); d=norm(V(hx,hy,hz)); tip=base+d*L; tips.append(tip)
        pipe(M,[base,base+d*L*.12,base+d*L*.2,tip],[.135,.10,.048,.036],lambda p:wc,(copper,shine),8,line=1.0,rings=10)
        for t,r in((.38,.105),(.56,.090),(.74,.074)): ring(M,base+d*L*t,r,d,.026,wc,copper,5,16,.1)
        lump(M,tip+d*.05,V(.105,.105,.105),d,violet,wc,rng,10,7,.03,1.0,.7)
        for j in range(4):
            a=2*np.pi*j/4+k; side=norm(np.cross(d,V(np.cos(a),0,np.sin(a))))
            M.crystal(tip+d*.05,norm(side+d*.3),.19,.034,"chest",violet,vl,.8,4)
    for a,b_ in((0,1),(0,2)): _zig(M,tips[a],tips[b_],wc,vl,rng,.018,.10,7)
    # the club: a knot of ore on the end of the tail
    T=J["tail3"]+V(0,0,.20); wt=_one(M,"tail3")
    lump(M,T,V(.19,.17,.19),V(0,0,1),hexc("#6d6478"),wt,rng,10,8,.14,1.0)
    for d in((1,.3,.2),(-1,.3,.2),(0,1,.3),(0,.1,1),(.6,.6,.7),(-.6,.6,.7)): M.crystal(T+norm(V(*d))*.10,norm(V(*d)),.17,.050,"tail3",violet*.8,vl,.5,5)
    # straight horns and a heavy brow
    for q in(-1,1):
        pipe(M,[H+V(q*.15,.12,.02),H+V(q*.30,.24,-.08),H+V(q*.42,.34,-.18)],[.062,.040,.006],lambda p:wh,(sand,WHITE*.95),7,line=.9,rings=8)
    face(M,s,skin,H+V(0,.015,0),.070,violet,"fierce",aim=(.50,.14,-.85),lidc=dk)
    for p in(s.surf(H,norm(V(q*.50,.14,-.85))) for q in(-1,1)): brow(M,skin,p,.070,dk,.45,H,1.3)
    faces.stroke(M,skin,[s.surf(H+V(0,-.05,-.04),norm(V(x,-.42+.6*x*x,-1))) for x in np.linspace(-.30,.30,8)],V(0,0,-1),.012,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.4)

HAND=dict(rimelid=rimelid,auroweft=auroweft,kettlit=kettlit,dynashell=dynashell)
