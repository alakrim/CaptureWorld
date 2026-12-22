"""Five that were hard to tell apart: a frog caught in its own ice egg, a balloon on parachute feet,
a vent toad with chimneys, a slug-seal under its stink bladder and a walking ring of reef."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one, closed
from hand import INK, WHITE, cmap, paint_on, part, face, brow, pipe, lump, sheet, finish, cols_of
from hand2 import toes
from hand15 import ring
from hand16 import lids

def _frog_legs(s,J,r,feet=True,toe=1.0):
    """folded frog legs: short straight arms in front, high doubled thighs behind, long toes on the ground"""
    out=[]
    for i in range(4):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; q=np.sign(K[0]); hind=i>1
        an=V(q*(abs(K[0])+(.05 if hind else .06)), r*.8, (K[2]+.28) if hind else (K[2]-.10))
        s.cone(J[u],K,r*(1.9 if hind else 1.25),r*(1.1 if hind else .95),u,"body",.06); s.cone(K,an,r*(1.0 if hind else .95),r*.7,l,"leg",.03)
        if feet:
            for a in(-.7,0,.7):
                end=an+V(np.sin(a+q*.35)*r*2.6*toe,-r*.3,-np.cos(a+q*.35)*r*2.6*toe); s.cone(an,end,r*.55,r*.42,l,"foot",.02)
        out.append(an)
    return out

def _faceted(M,C,R,w,cols,rng,n=11,m=8,jit=.07,glow=.1,line=1.0):
    """a cut lump of ice: flat facets, each with its own tone"""
    def pt(j,k):
        th=np.pi*j/m; a=2*np.pi*(k+.5*(j%2))/n
        return V(np.sin(th)*np.sin(a),np.cos(th),np.sin(th)*np.cos(a))
    J_=rng.uniform(1-jit,1+jit,(m+1,n)); J_[0]=1; J_[m]=1
    P=np.array([[C+pt(j,k%n)*R*J_[j,k%n] for k in range(n)] for j in range(m+1)])
    V_=[];N=[];Col=[];F=[]
    for j in range(m):
        for k in range(n):
            a,b_,c,d=P[j,k],P[j,(k+1)%n],P[j+1,(k+1)%n],P[j+1,k]
            for tri in ((a,b_,d),(b_,c,d)) if j%2==0 else ((a,b_,c),(a,c,d)):
                nn=np.cross(tri[1]-tri[0],tri[2]-tri[0])
                if np.linalg.norm(nn)<1e-7: continue
                nn=norm(nn); mid=sum(tri)/3
                if np.dot(nn,mid-C)<0: nn=-nn
                t=smooth(-.5,.9,nn[1]+rng.uniform(-.45,.45)); col=cols[0] if t<.5 else mix(cols[0],cols[1],(t-.5)*2)
                i0=len(V_); V_+=tri; N+=[nn]*3; Col+=[mix(cols[2],col,smooth(-.6,.0,nn[1]))]*3; F.append((i0,i0+1,i0+2))
    V_=np.array(V_); N=np.array(N)
    M.add(V_,M._orient(V_,np.array(F),N),N,np.array(Col),np.tile((glow,0.),(len(V_),1)),w=np.tile(w,(len(V_),1)),line=line)
    return P

# ------------------------------------------------------------------ gelipeep: half frozen into its own egg of ice
def gelipeep(b,s,J,M,rng):
    bark,ice,blue=cols_of(b); dk=lids(bark); tan=mix(bark,hexc("#e8a877"),.45); deep=mix(blue,hexc("#1c4a86"),.55)
    wh=_one(M,"head"); wc=_one(M,"chest")
    H=V(0,.62,-.25)
    s.ell(V(0,.42,.05),V(.28,.23,.30),"chest","body",.10); s.ell(H,V(.29,.21,.24),"head","body",.08)
    s.ell(H+V(0,-.11,-.06),V(.24,.10,.19),"jaw","body",.05)
    for q in(-1,1): s.ell(H+V(q*.15,.17,-.04),V(.12,.11,.11),"head","body",.05)
    _frog_legs(s,J,.072)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,bark)
        c=paint_on(c,smooth(.60,.52,y)*smooth(-.1,-.25,z),tan); c=paint_on(c,smooth(.40,.30,y)*smooth(.3,.2,np.abs(x)),ice)
        c=paint_on(c,part(m,"foot"),tan); return paint_on(c,smooth(.62,.9,np.sin(x*19+z*7)*np.sin(z*17+y*11))*(z>-.2),mix(bark,dk,.5))
    m=bake(M,s,1700,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    C=V(0,.66,.27); R=V(.47,.55,.45)
    P=_faceted(M,C,R,wc,(mix(blue,ice,.45),mix(ice,WHITE,.35),deep),rng,11,8,.08,.16)
    for j in(2,4):   # bright cracks running over the facets
        k=int(rng.integers(0,11)); pts=[C+(P[j,k]-C)*1.015]
        for d in range(4): j_=min(7,max(1,j+(d%2))); k=(k+1)%11; pts.append(C+(P[j_,k]-C)*1.015)
        for p,q in zip(pts,pts[1:]): pipe(M,[p,(p+q)*.5,q],[.010,.012,.008],lambda p_:wc,(WHITE*.95,WHITE*.95),3,glow=.5,line=0,rings=3)
    for x,y,z,L in((0,1.17,.25,.30),(-.17,1.10,.36,.20),(.19,1.08,.20,.17),(-.30,.96,.50,.15),(.26,.92,.55,.19)):
        M.crystal(V(x,y-.06,z),norm(V(x*1.2,1,(z-.25)*.8)),L,.055,"chest",blue,WHITE*.95,.35,5)
    for q in(-1,1):
        for y,z,L in((.34,.06,.16),(.30,.36,.20),(.36,.60,.13)): M.crystal(V(q*.34,y,z),norm(V(q*.5,-1,0)),L,.040,"chest",mix(blue,ice,.5),WHITE*.95,.3,4)
    for k,x in enumerate((-.07,.06,.0)):   # its breath of cold rising off the shell
        o=V(x,1.14,.30); pipe(M,[o,o+V(x*1.5,.14,.04),o+V(-x*.8,.27,.10),o+V(x*2,.37,.18)],[.014,.022,.013,.002],lambda p:wc,(ice,WHITE*.95),4,glow=.6,flut=.55,line=0,rings=9)
    face(M,s,skin,H+V(0,.12,0),.082,blue,"bright",aim=(.56,.34,-.75),lidc=dk)
    faces.stroke(M,skin,[s.surf(H+V(0,-.04,0),norm(V(x,-.20+.5*x*x,-1))) for x in np.linspace(-.55,.55,11)],V(0,0,-1),.011,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ gustle: gulps air into a striped balloon and spreads four parachute feet
def gustle(b,s,J,M,rng):
    orange,cream,teal=cols_of(b); dk=lids(orange); deep=mix(teal,hexc("#0e3346"),.5); web=mix(teal,hexc("#8fe0e8"),.35)
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    C=V(0,.76,.12); H=V(0,.95,-.34)
    s.ell(C,V(.50,.48,.49),"chest","body",.05); s.ell(V(0,.55,-.18),V(.29,.24,.24),"jaw","body",.04)
    s.ell(H,V(.21,.16,.19),"head","body",.06)
    for q in(-1,1): s.ell(H+V(q*.12,.14,-.02),V(.095,.095,.09),"head","body",.04)
    for i in range(4):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; q=np.sign(K[0]); an=V(q*(abs(K[0])+.08),.13,K[2]+(.20 if i>1 else -.06))
        s.cone(J[u],K,.115,.085,u,"leg",.04); s.cone(K,an,.085,.062,l,"leg",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,orange)
        a=np.arctan2(x,z-.10); gore=smooth(-.05,.55,np.cos(a*5))*(1-part(m,"leg"))*smooth(.62,.78,y+np.abs(z+.2)*.3)
        c=paint_on(c,gore*(z>-.3),teal); c=paint_on(c,smooth(1.08,1.15,y)*smooth(-.2,0,z),cream)
        c=paint_on(c,smooth(.66,.54,y+np.maximum(0,z)*.5)*(1-part(m,'leg')),cream); c=paint_on(c,smooth(.04,.01,np.abs(np.sin(y*38)))*smooth(.68,.58,y)*(z<-.25),mix(cream,orange,.45))
        return paint_on(c,part(m,"leg")*smooth(.3,.2,y),teal)
    m=bake(M,s,2300,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    ring(M,V(0,1.235,.12),.13,V(0,1,0),.028,wc,deep,5,18)
    lump(M,V(0,1.27,.12),V(.075,.05,.075),V(0,1,0),cream,wc,rng,9,6,.02,1.0)
    for dx,L in((-.05,.22),(0,.30),(.05,.20)):   # a wind tassel on top
        o=V(dx,1.29,.12); pipe(M,[o,o+V(dx,L*.6,.06),o+V(dx*2,L*.75,.22)],[.022,.026,.003],lambda p:wc,(orange,cream),4,flut=.6,line=.6,rings=8)
    # parachute feet: a wide web stretched over four long toes
    for i in range(4):
        l=f"leg{i}l"; w=_one(M,l); K=J[l]; q=np.sign(K[0]); hind=i>1; an=V(q*(abs(K[0])+.08),.13,K[2]+(.20 if hind else -.06))
        mid=np.arctan2(q*1.0,.75 if hind else -.75); L=.40 if hind else .33; A=mid+np.linspace(-1.05,1.05,4)
        tips=[an+V(np.sin(a)*L,-.085+.05*abs(np.sin((a-mid)*1.5)),np.cos(a)*L) for a in A]
        nu,nv=5,13; grid=[]
        for t in np.linspace(.0,1,nu):
            row=[]
            for k,u in enumerate(np.linspace(0,3,nv)):
                j=min(2,int(u)); f=u-j; e=tips[j]*(1-f)+tips[j+1]*f; e=an+(e-an)*(1-.22*np.sin(np.pi*f))
                row.append(an+(e-an)*t+V(0,.07*np.sin(np.pi*t),0))
            grid.append(row)
        cg=[[orange if r==0 else mix(web,cream,.7) if r==nu-1 else mix(teal,web,r/nu) for k in range(nv)] for r in range(nu)]
        sheet(M,grid,cg,np.tile(w,(nu,nv,1)),.020,0.,.12,.9,cg)
        for p in tips:
            pipe(M,[an,(an+p)*.5+V(0,.085,0),p],[.040,.026,.022],lambda p_:w,(orange,orange),5,line=.9,rings=6)
            lump(M,p,V(.040,.032,.040),V(0,1,0),cream,w,rng,7,5,.0,.8)
    face(M,s,skin,H+V(0,.09,0),.070,mix(teal,WHITE,.15),"bright",aim=(.55,.34,-.76),lidc=dk)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.30+.7*x*x,-1))) for x in np.linspace(-.5,.5,10)],V(0,0,-1),.010,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ ashmaw: a yellow crust with an open mouth and smoking chimneys
def ashmaw(b,s,J,M,rng):
    sulphur,pale,teal=cols_of(b); dk=mix(sulphur,hexc("#2a1404"),.7); crust=hexc("#e8862a"); rock=hexc("#8a6a30"); gullet=mix(teal,hexc("#04181c"),.55)
    wh=_one(M,"head"); wj=_one(M,"jaw"); wc=_one(M,"chest"); wr=_one(M,"root")
    s.ell(V(0,.33,.14),V(.62,.26,.46),"chest","body",.10); s.ell(V(0,.48,-.09),V(.50,.19,.20),"head","body",.09); s.ell(V(0,.27,.34),V(.50,.20,.30),"root","body",.10)
    for q in(-1,1): s.ell(V(q*.33,.70,-.36),V(.13,.12,.12),"head","body",.07)
    _frog_legs(s,J,.085,toe=.8)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sulphur); blot=np.sin(x*11+z*5)*np.sin(z*13-y*7)+np.sin(x*23-z*19)*.4
        c=paint_on(c,smooth(.45,.62,blot)*smooth(.3,.5,y),crust); c=paint_on(c,smooth(-.35,-.6,blot)*smooth(.35,.55,y),pale)
        c=paint_on(c,smooth(.24,.14,y),mix(pale,crust,.25)); return paint_on(c,part(m,"foot"),crust)
    m=bake(M,s,1900,.020,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the open mouth: a wide bowl below, a lip of crust above, the dark of the gullet behind
    nr,na=6,21; A=np.linspace(-np.pi/2,np.pi/2,na); T=np.linspace(0,1,nr)
    low=lambda r,a: V(np.sin(a)*(.30+.36*r),.15+.15*r*r,-.36-np.cos(a)*.52*r)
    up =lambda r,a: V(np.sin(a)*(.30+.32*r),.62+.05*r*r,-.37-np.cos(a)*.44*r)
    for f,w,inner,outer,sgn in((low,wj,[gullet,gullet,gullet,mix(gullet,teal,.5),teal,pale],sulphur,-1),(up,wh,[gullet,gullet,gullet,gullet,mix(gullet,teal,.6),pale],sulphur,1)):
        grid=np.array([[f(r,a) for a in A] for r in T])
        ci=[[inner[i] for a in A] for i in range(nr)]
        co=[[mix(outer,crust,.8*(np.sin(a*9+i*2)>.5)) if i<nr-1 else crust for a in A] for i in range(nr)]
        if sgn<0: sheet(M,grid,ci,np.tile(w,(nr,na,1)),.055,0.,0.,1.0,co)
        else: sheet(M,grid,co,np.tile(w,(nr,na,1)),.055,0.,0.,1.0,ci)
        pipe(M,[f(1.02,a) for a in np.linspace(-np.pi/2,np.pi/2,9)],[.024]*9,lambda p:w,(mix(sulphur,crust,.55),)*2,7,line=1.0,rings=26)
        for a in np.linspace(-1.35,1.35,9):   # teeth
            p=f(.93,a); M.crystal(p,V(0,-sgn,0),.10 if abs(a)<.9 else .07,.026,"jaw" if sgn<0 else "head",pale,WHITE*.95,.05,4)
    wall=np.array([[low(0,a)*(1-t)+up(0,a)*t for a in A] for t in T]); wc_=[[mix(gullet,crust,.0) for a in A] for i in range(nr)]
    sheet(M,wall,wc_,np.tile(wh,(nr,na,1)),.02,0.,0.,.5,wc_)
    for a in(-np.pi/2,np.pi/2):   # the cheeks close the corners of the mouth
        cheek=np.array([[low(r,a)*(1-t)+up(r,a)*t for r in np.linspace(0,.6,4)] for t in T])
        cc=[[mix(sulphur,crust,.3*(k%2)) for k in range(4)] for i in range(nr)]
        gc=[[gullet]*4 for i in range(nr)]; cw=np.tile(wj,(nr,4,1))*np.linspace(1,0,nr)[:,None,None]+np.tile(wh,(nr,4,1))*np.linspace(0,1,nr)[:,None,None]
        sheet(M,cheek,cc if a>0 else gc,cw,.04,0.,0.,.8,gc if a>0 else cc)
    pipe(M,[V(0,.22,-.34),V(0,.27,-.55),V(0,.31,-.70)],[.090,.080,.030],lambda p:wj,(mix(teal,WHITE,.2),mix(teal,WHITE,.45)),8,glow=.3,line=.6,rings=8)
    # chimneys, open at the top and smoking
    for x,z,y0,hgt,r,lean in((-.30,.16,.50,.42,.15,-.18),(.20,.30,.48,.54,.17,.12),(.34,-.02,.50,.28,.11,.30)):
        base=V(x,y0,z); top=base+norm(V(lean,1,.10))*hgt; w=wc
        pipe(M,[base-V(0,.08,0),base+(top-base)*.4,top],[r*1.25,r*.85,r*.70],lambda p:w,(sulphur,rock),10,line=1.0,rings=9)
        ring(M,top,r*.72,norm(top-base),.040,w,crust,6,18)
        ring(M,base+(top-base)*.5,r*.82,norm(top-base),.022,w,pale,4,16)
        lump(M,top-V(0,.015,0),V(r*.62,.02,r*.62),norm(top-base),hexc("#2c1606"),w,rng,10,4,.0,0)
        for k in range(2):
            o=top+V((k-.5)*r*.5,.02,0); sw=(-1)**k*.07
            pipe(M,[o,o+V(sw,.14,.02),o+V(-sw*.8,.28,.07),o+V(sw*1.6,.40,.15)],[.030,.062-.02*k,.040,.004],lambda p:w,(pale,hexc("#cfd8c0")),5,glow=.25,flut=.6,line=0,rings=10)
    for k in range(14):   # crust nodules
        d=norm(V(rng.normal(),abs(rng.normal())+.4,abs(rng.normal())*.8)); p=s.surf(V(0,.33,.14),d)
        lump(M,p,V(.075,.040,.075)*rng.uniform(.6,1.1),d,(crust,pale,rock)[k%3],wc,rng,6,4,.25,.9)
    eyes=[]
    for q in(-1,1):
        c=V(q*.33,.70,-.36); d=norm(V(q*.30,.22,-1)); p=s.surf(c,d); eyes.append(p)
        faces.eye(M,skin,p,d,.082,teal,"eyes","sleepy",V(0,.70,-.36),dk)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.45)

# ------------------------------------------------------------------ blorp: a little muck-snuffler under its swelling stink bladder
def blorp(b,s,J,M,rng):
    olive,cream,pink=cols_of(b); dk=lids(olive); deep=mix(pink,hexc("#4a0c3c"),.5); light=mix(pink,WHITE,.45); murk=mix(olive,hexc("#1c2408"),.5)
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=J["head"]+V(0,-.10,-.08)
    s.ell(V(0,.20,.08),V(.32,.17,.38),"chest","body",.08); s.cone(V(0,.18,.30),J["tail1"],.17,.10,"tail1","body",.08); s.cone(J["tail1"],J["tail2"],.10,.045,"tail2","body",.05)
    s.cone(V(0,.28,-.14),J["neck"],.20,.14,"neck","body",.09); s.cone(J["neck"],H,.14,.13,"neck","body",.07)
    s.ell(H,V(.22,.19,.19),"head","body",.06); s.ell(H+V(0,-.06,-.14),V(.12,.09,.09),"head","muzzle",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,olive)
        c=paint_on(c,smooth(-.12,-.26,z)*smooth(.80,.62,y)*smooth(.20,.10,np.abs(x))+smooth(.10,.04,y),cream)
        return paint_on(c,smooth(.6,.85,np.sin(x*27+z*9)*np.sin(z*23-y*13))*smooth(.2,.3,y),murk)
    m=bake(M,s,1500,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the bladder: a tight veined sack with a puckered spout
    C=V(0,.62,.20); R=V(.43,.41,.41); n_,nr=28,13
    def on(th,a,out=0.):
        sc=1+.06*np.abs(np.cos(a*3))*np.sin(th)
        return C+V(np.sin(th)*np.sin(a)*(R[0]+out)*sc,np.cos(th)*(R[1]+out),np.sin(th)*np.cos(a)*(R[2]+out)*sc)
    TH=np.linspace(.10,2.75,nr)
    P=np.array([on(t,2*np.pi*k/n_) for t in TH for k in range(n_)]); Nn=norm((P-C)/(R*R))
    Cc=np.array([mix(mix(light,pink,smooth(0,.55,j/nr)),deep,smooth(.55,1,j/nr)*.8) for j in range(nr) for k in range(n_)])
    F=[]
    for j in range(nr-1):
        for k in range(n_): q0,q1=j*n_+k,j*n_+(k+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
    M.add(P,M._orient(P,np.array(F),Nn),Nn,Cc,np.tile((.08,0.),(len(P),1)),w=np.tile(wc,(len(P),1)),line=1.0)
    for k in range(6):   # veins down the sack
        a=2*np.pi*(k+.5)/6
        pipe(M,[on(th,a+.12*np.sin(th*5+k),.006) for th in np.linspace(.3,2.3,8)],[.022,.019,.017,.016,.014,.012,.010,.005],lambda p:wc,(deep,deep),4,line=0,rings=12)
    for th,a in((1.0,.6),(1.4,-2.3),(.8,2.2),(1.7,1.7),(1.2,-.9),(.6,-1.8)): lump(M,on(th,a,.0),V(.055,.035,.055),norm(on(th,a)-C),light,wc,rng,7,4,.1,.8)
    top=on(0,0); tip=top+V(0,.17,.07)
    pipe(M,[top-V(0,.06,0),top+V(0,.08,.02),tip],[.17,.075,.095],lambda p:wc,(pink,deep),10,line=1.0,rings=9)
    ring(M,tip,.085,norm(V(0,1,.45)),.038,wc,light,6,18)
    lump(M,tip,V(.062,.02,.062),norm(V(0,1,.45)),hexc("#2a0820"),wc,rng,9,4,.0,0)
    for dx,dy,dz,r in((0,.14,.05,.075),(.10,.25,.11,.095),(-.05,.36,.20,.070),(.06,.44,.30,.048)):   # the last sneeze, still hanging
        lump(M,tip+V(dx,dy,dz),V(r,r*.85,r),V(0,1,0),mix(olive,cream,.55),wc,rng,8,6,.18,.6,.3)
    for i,q in enumerate((-1,1)):   # fat little flippers
        w=_one(M,f"wing{i}"); a=J[f"wing{i}"]; end=a+V(q*.20,-.19,-.05)
        pipe(M,[a-V(q*.04,0,0),a+V(q*.13,-.08,-.01),end],[.085,.070,.052],lambda p:w,(olive,murk),9,line=1.0,rings=7)
        for dz in(-.075,0,.075): lump(M,end+V(q*.025,-.025,dz-.02),V(.042,.030,.042),V(0,1,0),mix(murk,pink,.45),w,rng,7,4,.0,.9)
    pipe(M,[H+V(0,-.04,-.19),H+V(0,-.10,-.29),H+V(.03,-.20,-.31),H+V(.05,-.23,-.26)],[.070,.048,.040,.048],lambda p:wh,(olive,pink),9,line=.9,rings=10)
    for q in(-1,1):
        for k,dy in enumerate((.0,-.035)):
            o=H+V(q*.09,-.07+dy,-.19); pipe(M,[o,o+V(q*.11,-.01,-.02),o+V(q*.19,-.07-k*.02,.0)],[.008,.006,.002],lambda p:wh,(cream,WHITE*.95),3,line=0,rings=5)
        pipe(M,[H+V(q*.09,.15,.0),H+V(q*.17,.29,-.02),H+V(q*.25,.32,-.07)],[.020,.014,.012],lambda p:wh,(olive,murk),5,line=.8,rings=7)
        lump(M,H+V(q*.25,.32,-.07),V(.038,.038,.038),V(0,1,0),pink,wh,rng,7,5,.0,.8,.25)
    face(M,s,skin,H+V(0,.025,0),.072,mix(pink,hexc("#601030"),.3),"bright",aim=(.52,.14,-.84),lidc=dk)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ atollar: the body is a ring of reef with its own lagoon inside
def atollar(b,s,J,M,rng):
    coral,sand,lagoon=cols_of(b); dk=mix(coral,hexc("#2a0618"),.65); rose=mix(coral,WHITE,.45); plum=mix(coral,hexc("#5a1c5c"),.55); deep=mix(lagoon,hexc("#04384c"),.55); foam=mix(lagoon,WHITE,.75)
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    O=V(0,.66,.02); RX,RZ=.80,.84
    at=lambda a,r=1.0,y=0.: O+V(np.sin(a)*RX*r,y,-np.cos(a)*RZ*r)     # a=0 is the front
    bone_of=lambda a: "head" if np.cos(a)>.82 else "chest" if np.cos(a)>-.2 else "root"
    n=18
    for k in range(n):
        a=2*np.pi*k/n; tall=.0 if np.cos(a)<=.82 else .06
        s.ell(at(a,1.0,tall),V(.19,.23+tall*.6+.025*(k%3==0),.19),bone_of(a),"body",.09)
    def colour(v,nn,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,coral); ang=np.arctan2(x,-z)
        c=paint_on(c,smooth(.30,.7,np.sin(ang*13+y*9)*np.sin(y*17-ang*5)),plum)
        c=paint_on(c,smooth(.62,.50,y+.03*np.sin(ang*19)),sand); c=paint_on(c,smooth(.80,.90,y),rose)
        return c
    m=bake(M,s,690,.035,colour); skin=faces.Skin(s,m["v"],m["f"])
    # short coral pillars all round, rigid under the wall so that walking never tears it
    for a in np.radians((36,70,110,144,216,250,290,324)):
        li=(0 if np.sin(a)<0 else 1)+(0 if np.cos(a)>0 else 2); top=at(a,.95,.06); knee=at(a,1.06,-.33); foot=at(a,1.10,-.60)
        wu,wl=_one(M,f"leg{li}u"),_one(M,f"leg{li}l")
        pipe(M,[top,(top+knee)*.5,knee],[.135,.115,.100],lambda p:wu,(coral,sand),6,line=1.0,rings=3)
        lump(M,knee,V(.108,.095,.108),V(0,1,0),mix(coral,sand,.5),wl,rng,6,4,.05,.9)
        pipe(M,[knee,(knee+foot)*.5,foot+V(0,.03,0)],[.095,.090,.105],lambda p:wl,(sand,plum),6,line=1.0,rings=3)
        lump(M,foot+V(0,.02,0),V(.125,.075,.125),V(0,1,0),dk,wl,rng,7,3,.08,1.0)
    # the lagoon
    nr,na=5,25; A=np.linspace(0,2*np.pi,na); T=np.linspace(.04,1,nr)
    grid=np.array([[at(a,.86*r,.13+.012*np.sin(r*14+a*3)) for a in A] for r in T])
    cg=np.array([[mix(deep,lagoon,smooth(.1,.6,r)) if r<.85 else foam for a in A] for r in T])
    W=np.array([[wc for a in A] for r in T])
    sheet(M,grid,cg,W,.03,.35,.0,0.,cg)
    for r,a0 in((.34,.4),(.62,2.6),(.55,5.0)):
        pipe(M,[at(a,.86*r,.175) for a in np.linspace(a0,a0+2.2,6)],[.004,.010,.012,.012,.010,.004],lambda p:wc,(foam,foam),3,glow=.8,line=0,rings=12)
    glows=(hexc("#fff27a"),hexc("#ffffff"),hexc("#ffb0d8"),hexc("#9cff9c"))
    for k,(a,r) in enumerate(((.7,.45),(1.9,.6),(2.8,.3),(3.9,.55),(5.1,.38),(5.8,.62),(4.5,.18))):   # lights swimming in its water
        p=at(a,.86*r,.20); t=norm(V(np.cos(a),0,np.sin(a))); side=norm(np.cross(t,V(0,1,0))); col=glows[k%4]
        pipe(M,[p+t*.085,p+t*.02,p-t*.06,p-t*.13],[.020,.042,.022,.004],lambda p_:wc,(col,col),6,glow=1.,flut=.25,line=0,rings=8)
        for q in(-1,1): pipe(M,[p-t*.11,p-t*.17+side*q*.05],[.014,.002],lambda p_:wc,(col,col),3,glow=1.,flut=.4,line=0,rings=3)
    # corals on the wall: branching antlers, knobbed domes, tube clusters
    def branch(p,d,L,r,bone,col,tip,depth=1):
        w=_one(M,bone); e=p+d*L
        pipe(M,[p,p+d*L*.5+V(0,.015,0),e],[r,r*.8,r*.6],lambda p_:w,(col,tip),5,line=.9,rings=4)
        lump(M,e,V(r,r,r)*.75,d,tip,w,rng,6,4,.05,.8,.15)
        if depth:
            for q in(-1,1):
                side=norm(np.cross(d,V(.3,0,1)))*q; branch(p+d*L*.45,norm(d+side*.9),L*.55,r*.65,bone,col,tip,0)
    for i,a in enumerate((2*np.pi*(k+.3)/9 for k in range(9))):
        if abs(a-np.pi)<.45: continue                                      # the rider sits there
        top=at(a,1.02,.19); bone=bone_of(a); w=_one(M,bone); out=norm(V(np.sin(a),0,-np.cos(a)))
        if i%3==0:
            for dx,L in((-.07,.20),(.08,.26)): branch(top+np.cross(out,V(0,1,0))*dx,norm(out*.35+V(0,1,0)),L,.045,bone,hexc("#ff9a5a"),sand)
        elif i%3==1:
            for k in range(3):
                q=top+V(*rng.uniform(-.09,.09,3)*V(1,.2,1)); h=.12+.05*k
                pipe(M,[q,q+V(0,h*.6,0),q+out*.02+V(0,h,0)],[.040,.036,.050],lambda p_:w,(plum,rose),7,line=.9,rings=4)
                lump(M,q+out*.02+V(0,h,0),V(.030,.012,.030),V(0,1,0),deep,w,rng,7,4,.0,0,.3)
        else: lump(M,top,V(.13,.10,.13),out*.3+V(0,1,0),mix(lagoon,sand,.45),w,rng,11,7,.16,1.0)
    for i in range(12):   # little eyes along the wall
        a=2*np.pi*(i+.5)/12
        if np.cos(a)>.8: continue
        p=s.surf(O+V(0,.04,0),norm(V(np.sin(a)*RX,.05,-np.cos(a)*RZ))) if False else at(a,1.0,.04)+norm(V(np.sin(a),.15,-np.cos(a)))*.19
        d=norm(V(np.sin(a),.1,-np.cos(a))); w=_one(M,bone_of(a))
        lump(M,p-d*.012,V(.050,.050,.050),d,dk,w,rng,8,4,.0,1.0); lump(M,p+d*.012,V(.038,.038,.038),d,mix(lagoon,WHITE,.25),w,rng,8,5,.0,0,.4); lump(M,p+d*.038,V(.019,.019,.019),d,INK,w,rng,6,3,.0,0)
    H=at(0,1.0,.06)
    face(M,s,skin,H,.095,lagoon,"bright",aim=(.50,.22,-.84),lidc=dk)
    pipe(M,[H+V(0,-.02,-.17),V(0,.66,J["trunk2"][2]+.06),V(0,.48,J["trunk3"][2]+.02),V(0,.36,J["trunk3"][2]-.08)],[.110,.085,.070,.095],
        lambda p:_one(M,"trunk1" if p[1]>.62 else "trunk2" if p[1]>.47 else "trunk3"),(coral,plum),10,line=1.0,rings=12)
    ring(M,V(0,.36,J["trunk3"][2]-.08),.090,norm(V(0,-.7,-.7)),.030,_one(M,"trunk3"),sand,5,16)
    finish(M,s,low=.3,stroke=.45)

HAND=dict(gelipeep=gelipeep,gustle=gustle,ashmaw=ashmaw,blorp=blorp,atollar=atollar)
