"""Five that were hard to tell apart: a frog caught in its own ice egg, a balloon on parachute feet,
a vent toad with chimneys, a slug-seal under its stink bladder and a walking ring of reef."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one, closed
from hand import INK, WHITE, cmap, paint_on, part, face, brow, pipe, lump, sheet, finish, cols_of, smoke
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
    P=_faceted(M,C,R,wc,(mix(blue,ice,.45),mix(ice,blue,.22),deep),rng,11,8,.08,.16)
    for j in(2,4):   # bright cracks running over the facets
        k=int(rng.integers(0,11)); pts=[C+(P[j,k]-C)*1.015]
        for d in range(4): j_=min(7,max(1,j+(d%2))); k=(k+1)%11; pts.append(C+(P[j_,k]-C)*1.015)
        for p,q in zip(pts,pts[1:]): pipe(M,[p,(p+q)*.5,q],[.010,.012,.008],lambda p_:wc,(WHITE*.95,WHITE*.95),3,glow=.5,line=0,rings=3)
    for x,y,z,L in((0,1.17,.25,.30),(-.17,1.10,.36,.20),(.19,1.08,.20,.17),(-.30,.96,.50,.15),(.26,.92,.55,.19)):
        M.crystal(V(x,y-.06,z),norm(V(x*1.2,1,(z-.25)*.8)),L*1.25,.066,"chest",mix(blue,hexc("#1666e0"),.65),mix(ice,WHITE,.5),.45,5)
    for q in(-1,1):
        for y,z,L in((.34,.06,.16),(.30,.36,.20),(.36,.60,.13)): M.crystal(V(q*.34,y,z),norm(V(q*.5,-1,0)),L,.040,"chest",mix(blue,ice,.5),WHITE*.95,.3,4)
    eyes=face(M,s,skin,H+V(0,.12,0),.082,blue,"gentle",aim=(.52,.22,-.80),lidc=mix(bark,dk,.55))
    for p in eyes: brow(M,skin,p,.082,mix(bark,dk,.5),-.34,H+V(0,.12,0),1.34)
    faces.stroke(M,skin,[s.surf(H+V(0,-.04,0),norm(V(x,-.20+.5*x*x,-1))) for x in np.linspace(-.55,.55,11)],V(0,0,-1),.011,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.35)
    smoke(M,(0,1.17,.28),.8,.070,wc,hexc("#e4f6ff"),drift=(.05,0,.14),sizes=(1.0,.62,.34))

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
    face(M,s,skin,H+V(0,.09,0),.070,mix(teal,WHITE,.15),"gentle",aim=(.52,.20,-.82),lidc=mix(orange,dk,.6))
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.30+.7*x*x,-1))) for x in np.linspace(-.5,.5,10)],V(0,0,-1),.010,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ ashmaw: a yellow crust with an open mouth and smoking chimneys
def ashmaw(b,s,J,M,rng):
    sulphur,pale,teal=cols_of(b); dk=mix(sulphur,hexc("#2a1404"),.7); crust=hexc("#e8862a"); rock=hexc("#8a6a30"); gullet=mix(teal,hexc("#04181c"),.55)
    wh=_one(M,"head"); wj=_one(M,"jaw"); wc=_one(M,"chest"); wr=_one(M,"root")
    s.ell(V(0,.33,.14),V(.62,.26,.46),"chest","body",.10); s.ell(V(0,.49,-.10),V(.52,.20,.25),"head","body",.09); s.ell(V(0,.27,.34),V(.50,.20,.30),"root","body",.10)
    for q in(-1,1): s.ell(V(q*.33,.70,-.36),V(.13,.12,.12),"head","body",.07)
    _frog_legs(s,J,.085,toe=.8)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sulphur); blot=np.sin(x*11+z*5)*np.sin(z*13-y*7)+np.sin(x*23-z*19)*.4
        c=paint_on(c,smooth(.45,.62,blot)*smooth(.3,.5,y),crust); c=paint_on(c,smooth(-.35,-.6,blot)*smooth(.35,.55,y),pale)
        c=paint_on(c,smooth(.24,.14,y),mix(pale,crust,.25)); return paint_on(c,part(m,"foot"),crust)
    m=bake(M,s,880,.025,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the gape: one curved throat from lip to lip, corners closed, darkening to a deep red-brown
    na,nr=19,9; A=np.linspace(-np.pi/2,np.pi/2,na); S=np.linspace(0,1,nr)
    op=lambda a: max(0.,np.cos(a))
    U=lambda a: V(np.sin(a)*.66,.40+.24*op(a)**.7,-.36-.50*op(a))
    L=lambda a: V(np.sin(a)*.66,.40-.24*op(a)**.7,-.36-.50*op(a))
    wmix=lambda t: wh*(1-t)+wj*t
    throat=np.array([[U(a)*(1-t)+L(a)*t+V(0,0,.56*op(a)*np.sin(np.pi*t)**.7) for a in A] for t in S])
    flesh,deep=hexc("#b4503a"),hexc("#380a08")
    tc=[[mix(flesh,deep,smooth(0.,.75,np.sin(np.pi*t)*(.35+.65*op(a)))) for a in A] for t in S]
    tw=np.array([[wmix(.5+(t-.5)*op(a)) for a in A] for t in S])
    # the skin of both jaws, back from the lips into the head and the belly
    R_=lambda a: V(np.sin(a)*.47,.52+.07*op(a),-.20*op(a)+.02)
    B_=lambda a: V(np.sin(a)*.46,.18,-.22*op(a)-.02)
    hide=lambda p: mix(mix(sulphur,crust,smooth(.3,.7,np.sin(p[0]*11+p[2]*5)*np.sin(p[2]*13-p[1]*7))),pale,.6*smooth(.26,.16,p[1]))
    sheet(M,throat,[[hide(p) for p in row] for row in throat],tw,.012,0.,0.,0.,tc)
    for lipf,back,w_,up_ in((U,R_,wh,1),(L,B_,wj,-1)):
        grid=np.array([[lipf(a)*(1-t)+back(a)*t+V(0,up_*.075*np.sin(np.pi*t)*op(a)**.5,0) for a in A] for t in np.linspace(0,1,6)])
        gc=[[hide(p) for p in row] for row in grid]
        sheet(M,grid,gc,np.tile(w_,(6,na,1)),.030,0.,0.,.7,gc)
    for q in(-1,1):   # the cheek behind each corner
        a=q*np.pi/2; C_=U(a); grid=np.array([[C_*(1-t)+(R_(a)*(1-u)+B_(a)*u)*t for u in np.linspace(0,1,4)] for t in np.linspace(0,1,4)])
        gc=[[hide(p) for p in row] for row in grid]
        sheet(M,grid,gc,np.array([[wmix(u) for u in np.linspace(0,1,4)] for t in range(4)]),.030,0.,0.,.6,gc)
    for lipf,w_,dy in((U,wh,.014),(L,wj,-.014)):   # lips that swell in the middle and thin to nothing at the corners
        pts=[lipf(a)+V(0,dy*op(a),-.008*op(a)) for a in np.linspace(-np.pi/2,np.pi/2,11)]
        pipe(M,pts,[.012,.030,.050,.064,.073,.077,.073,.064,.050,.030,.012],lambda p:w_,(mix(sulphur,crust,.45),)*3,8,line=.9,rings=22)
    for a in np.linspace(-1.0,1.0,6):
        for lipf,w_,sg,bone in((U,wh,-1,"head"),(L,wj,1,"jaw")):
            p=lipf(a)+V(0,sg*.035,.05); M.crystal(p,V(0,sg,.1),.085,.026,bone,pale,WHITE*.95,.05,4)
    for q in(-1,1): lump(M,U(q*np.pi/2),V(.048,.040,.048),V(0,1,0),mix(sulphur,crust,.45),wmix(.5),rng,9,6,.0,.7)
    pipe(M,[V(0,.24,-.36),V(0,.22,-.54),V(0,.21,-.70),V(0,.19,-.78)],[.085,.100,.072,.020],lambda p:wj,(hexc("#7a2620"),hexc("#d8705a")),9,line=.5,rings=10)
    # chimneys, open at the top and smoking
    chim=((-.30,.16,.50,.42,.15,-.18),(.20,.30,.48,.54,.17,.12),(.34,-.02,.50,.28,.11,.30))
    for x,z,y0,hgt,r,lean in chim:
        base=V(x,y0,z); top=base+norm(V(lean,1,.10))*hgt; w=wc
        pipe(M,[base-V(0,.08,0),base+(top-base)*.4,top],[r*1.25,r*.85,r*.70],lambda p:w,(sulphur,rock),10,line=1.0,rings=9)
        ring(M,top,r*.72,norm(top-base),.040,w,crust,6,18)
        ring(M,base+(top-base)*.5,r*.82,norm(top-base),.022,w,pale,4,16)
        lump(M,top-V(0,.015,0),V(r*.62,.02,r*.62),norm(top-base),hexc("#2c1606"),w,rng,10,4,.0,0)
    for k in range(14):   # crust nodules
        d=norm(V(rng.normal(),abs(rng.normal())+.4,abs(rng.normal())*.8)); p=s.surf(V(0,.33,.14),d)
        lump(M,p,V(.075,.040,.075)*rng.uniform(.6,1.1),d,(crust,pale,rock)[k%3],wc,rng,6,4,.25,.9)
    eyes=[]
    for q in(-1,1):
        c=V(q*.33,.70,-.36); d=norm(V(q*.30,.22,-1)); p=s.surf(c,d); eyes.append(p)
        faces.eye(M,skin,p,d,.082,teal,"eyes","sleepy",V(0,.70,-.36),dk)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.45)
    for i,(x,z,y0,hgt,r,lean) in enumerate(chim):
        base=V(x,y0,z); top=base+norm(V(lean,1,.10))*hgt
        smoke(M,top+V(0,.02,0),.8,r*.62,wc,hexc("#fbf3cc"),drift=(.10*(-1)**i,0,.08),sizes=(1.0,.68,.38),phase=i*2.0)

# ------------------------------------------------------------------ blorp: a little muck-snuffler under its swelling stink bladder
def blorp(b,s,J,M,rng):
    olive,cream,pink=cols_of(b); dk=lids(olive); murk=mix(olive,hexc("#1c2408"),.5)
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
    # the bladder: a tea-brown leather bag slung askew over the back, like the bag of a bagpipe
    tea=hexc("#8c5c34"); tan=mix(tea,hexc("#d8a86c"),.55); plum=pink; umber=mix(tea,hexc("#20100a"),.55)
    C=V(.07,.54,.17); R=V(.44,.30,.45); roll=-.38; turn=.30
    def rot(o):
        x,y,z=o; x,y=x*np.cos(roll)-y*np.sin(roll),x*np.sin(roll)+y*np.cos(roll)
        return V(x*np.cos(turn)+z*np.sin(turn),y,-x*np.sin(turn)+z*np.cos(turn))
    n_,nr=26,12
    def on(th,a,out=0.):
        sag=1+.10*np.sin(a*2+1.0)*np.sin(th)**2+.05*np.sin(a*5+th*4)
        return C+rot(V(np.sin(th)*np.sin(a)*(R[0]*sag+out),np.cos(th)*(R[1]+out),np.sin(th)*np.cos(a)*(R[2]*sag+out)))
    TH=np.linspace(.02,np.pi-.02,nr)
    P=np.array([on(t,2*np.pi*k/n_) for t in TH for k in range(n_)])
    Cc=np.array([mix(mix(tan,tea,smooth(.05,.55,j/nr)),umber,smooth(.5,.9,j/nr)) for j in range(nr) for k in range(n_)])
    F=[]
    for j in range(nr-1):
        for k in range(n_): q0,q1=j*n_+k,j*n_+(k+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
    Fa=np.array(F); Nn=np.zeros_like(P)
    for tri in Fa:
        nn=np.cross(P[tri[1]]-P[tri[0]],P[tri[2]]-P[tri[0]])
        if np.dot(nn,P[tri].mean(0)-C)<0: nn=-nn
        Nn[tri]+=nn
    Nn=norm(Nn+(P-C)*1e-6)
    M.add(P,M._orient(P,Fa,Nn),Nn,Cc,np.zeros((len(P),2)),w=np.tile(wc,(len(P),1)),line=1.0)
    for off,w0 in((.0,.024),(2.1,.019),(4.0,.021)):   # plum veins wandering over the leather
        pipe(M,[on(th,off+.45*np.sin(th*3.1+off),.008) for th in np.linspace(.15,2.3,9)],[w0*k for k in(.6,1,1,.9,.8,.7,.6,.45,.2)],lambda p:wc,(plum,plum),4,line=0,rings=16)
        pipe(M,[on(1.1+.5*t,off+.45*np.sin(3.4+off)+t*.8,.008) for t in np.linspace(0,1,4)],[w0*.7,w0*.55,w0*.4,.003],lambda p:wc,(plum,plum),4,line=0,rings=7)
    for th,a,sz,col in((.55,.60,.25,plum),(1.15,-2.0,.20,tan),(.72,3.4,.22,plum)):   # patches, stitched on
        corner=[on(th+dt*sz*1.8,a+da*sz*1.6,.012) for dt,da in((-1,-1),(-1,1),(1,1),(1,-1))]
        g=np.array([[ (corner[0]*(1-u)+corner[1]*u)*(1-t)+(corner[3]*(1-u)+corner[2]*u)*t for u in np.linspace(0,1,4)] for t in np.linspace(0,1,4)])
        g=np.array([[on(th+(t*2-1)*sz*1.8,a+(u*2-1)*sz*1.6,.014) for u in np.linspace(0,1,4)] for t in np.linspace(0,1,4)])
        sheet(M,g,[[col]*4 for i in range(4)],np.tile(wc,(4,4,1)),.012,0.,0.,.7)
        for t in np.linspace(.1,.9,4):
            for tt,aa in((-1,t*2-1),(1,t*2-1),(t*2-1,-1),(t*2-1,1)):
                p=on(th+tt*sz*1.8,a+aa*sz*1.6,.028); lump(M,p,V(.014,.014,.014),p-C,hexc("#f2e2bc"),wc,rng,5,3,.0,0.)
    # one long spout, bent sideways and down, with a soft rolled rim
    top=on(.35,1.5,-.02); end=V(.80,.34,-.02)
    path=[top,V(.52,.93,.10),V(.72,.86,.04),V(.83,.62,.0),end]
    pipe(M,path,[.130,.080,.062,.055,.062],lambda p:wc,(tea,umber),10,line=1.0,rings=16)
    for p in(path[1],path[3]): ring(M,p,.084 if p[1]>.8 else .064,norm(path[2]-path[0]) if p[1]>.8 else norm(end-path[2]),.016,wc,plum,4,14)
    d=norm(end-path[3]); ring(M,end,.068,d,.036,wc,hexc("#e2bc8c"),7,18)
    lump(M,end,V(.055,.016,.055),d,hexc("#1c0c06"),wc,rng,9,4,.0,0)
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
    face(M,s,skin,H+V(0,.025,0),.072,mix(pink,hexc("#601030"),.3),"gentle",aim=(.52,.14,-.84),lidc=dk)
    finish(M,s,low=.3,stroke=.35)
    smoke(M,end+V(.07,-.02,0),.7,.064,wc,hexc("#d6dca0"),drift=(.26,0,.04),sizes=(1.0,.68,.38))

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
