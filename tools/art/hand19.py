"""Four of the Deeps, each with a silhouette of its own: a living burrow gate, a digger that is all ears,
a drummer with cracked geodes for fists and a giant under a slab of the cavern roof."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one, closed
from hand import INK, WHITE, cmap, paint_on, face, brow, pipe, lump, sheet, finish, cols_of
from hand2 import toes
from hand15 import ring
from hand16 import lids

def shade_(c,v,n,m,back,warm,dust,top,low):
    """one hide, three tones: the back goes darker, the chest warmer, the lower arms dusty"""
    x,y,z=v[:,0],v[:,1],v[:,2]; arm=smooth(.3,.7,m["pw"].get("arm",np.zeros(len(v))))
    jag=np.sin(x*23+z*31)*.05+np.sin(y*37+z*19)*.04
    c=paint_on(c,smooth(-.15,.75,n[:,1]*.6+n[:,2]*.6+jag*2)*(1-arm)*.85,back)
    c=paint_on(c,smooth(.1,-.75,n[:,2]+jag*3)*smooth(low,top*.75,y)*(1-arm)*.6,warm)
    c=paint_on(c,arm*smooth(top*.62,top*.25,y+jag)*.8,dust)
    return paint_on(c,arm*smooth(top*.7,top,y+jag)*.5,back)

def arms(s,J,el_r,wr_r,hand,hr_,up_r):
    """shoulder mass, upper arm to the elbow joint, forearm to a hand near the ground"""
    for i,q in enumerate((-1,1)):
        a,ab=f"arm{i}",f"arm{i}b"; h=V(q*abs(hand[0]),hand[1],hand[2])
        s.cone(V(q*abs(J[a][0])*.62,J[a][1],J[a][2]),J[a],up_r*1.15,up_r,"chest","body",.10)
        s.cone(J[a],J[ab],up_r,el_r,a,"arm",.06); s.cone(J[ab],h,el_r,wr_r,ab,"arm",.04)

def legs(s,J,r,n=4):
    for i in range(n):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; q=np.sign(K[0]); an=V(K[0]+q*.02,r*.9,K[2]+.02)
        s.cone(J[u],K,r*1.7,r*1.05,u,"body",.07); s.cone(K,an,r*1.05,r*.85,l,"leg",.03); toes(s,an,l,r*1.7,r*.65,part="foot",drop=.55)

# ------------------------------------------------------------------ warrenok: the gate of the warren; a round door of flint that walks
def warrenok(b,s,J,M,rng):
    slate,cream,ochre=cols_of(b); dk=mix(slate,hexc("#0c1020"),.55); pale=mix(cream,WHITE,.3); hot=mix(ochre,hexc("#ffd060"),.45)
    wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,.50,-.60)
    s.ell(V(0,.36,.18),V(.30,.22,.32),"root","body",.10); s.cone(V(0,.40,.0),V(0,.48,-.40),.26,.20,"chest","body",.10)
    s.ell(H,V(.27,.23,.23),"head","body",.08); s.cone(H+V(0,-.05,-.12),V(0,.40,-.90),.12,.055,"head","muzzle",.06)
    s.cone(V(0,.38,.46),J["tail1"]+V(0,-.06,.04),.11,.04,"tail1","body",.05)
    legs(s,J,.085)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,slate)
        c=paint_on(c,smooth(-.1,-.55,n[:,1])*smooth(.2,.3,y),cream); c=paint_on(c,smooth(.52,.46,y)*smooth(-.62,-.70,z),cream)
        c=paint_on(c,smooth(.05,.025,np.abs(x))*smooth(-.62,-.72,z)*smooth(.45,.52,y),pale)
        c=paint_on(c,smooth(.13,.09,y),dk); return c
    m=bake(M,s,1500,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the gate: a thick round door standing on its shoulders, banded like a cut flint
    C=V(0,.84,-.16); R=.66; ax=norm(V(0,.22,1)); X=V(1,0,0); Y=norm(np.cross(ax,X)); Y=Y if Y[1]>0 else -Y; N_=32
    bands=((0.0,dk),(.16,slate),(.30,slate),(.31,cream),(.40,cream),(.41,slate),(.60,slate),(.61,ochre),(.74,ochre),(.75,dk),(.90,slate),(1.0,dk))
    for side in(-1,1):
        P=[];N=[];Col=[]
        for r,col in bands:
            for k in range(N_):
                a=2*np.pi*k/N_; d=X*np.sin(a)+Y*np.cos(a); bulge=.13*np.sqrt(max(0,1-r*r*.8))
                P.append(C+d*R*r+ax*side*bulge); N.append(norm(ax*side+d*r*.8)); Col.append(col)
        F=[]
        for i in range(len(bands)-1):
            for k in range(N_):
                q,q2=i*N_+k,i*N_+(k+1)%N_; F+=[(q,q+N_,q2),(q2,q+N_,q2+N_)] if side>0 else [(q,q2,q+N_),(q2,q2+N_,q+N_)]
        P=np.array(P); Fa=np.array(F); n=len(P); uv=np.zeros((n,2))
        M.add(P,M._orient(P,Fa,np.tile(ax*side,(n,1))),norm(np.array(N)),np.array(Col),uv,w=np.tile(wc,(n,1)),line=.9)
    ring(M,C,R,ax,.07,wc,dk,6,34)
    # flint quills all round the rim, two ranks, ochre points that tremble
    for rank,(n_,r0,L,W,lean,off) in enumerate(((19,.98,.34,.062,.30,0),(19,.90,.24,.050,-.55,.5))):
        for k in range(n_):
            a=2*np.pi*(k+off)/n_; d=X*np.sin(a)+Y*np.cos(a)
            if np.cos(a)<-.78: continue
            dd=norm(d+ax*lean); ll=L*(1.12 if k%2==0 else .88)
            M.crystal(C+d*R*r0*.96-ax*.02*rank,dd,ll*1.05,W*.95,"chest",mix(slate,cream,.6) if rank else cream,hot,.2,4)
    for a in np.linspace(0,2*np.pi,7)[:-1]:   # studs on the door's back face
        d=X*np.sin(a)+Y*np.cos(a); M.crystal(C+d*R*.50+ax*.10,norm(ax+d*.3),.11,.05,"chest",ochre,pale,.1,5)
    face(M,s,skin,H+V(0,.02,0),.078,hexc("#ffb03c"),"fierce",aim=(.50,.16,-.86),lidc=dk)
    for p in(s.surf(H,norm(V(q*.50,.16,-.86))) for q in(-1,1)): brow(M,skin,p,.078,dk,.50,H,1.3)
    lump(M,V(0,.425,-.945),V(.050,.036,.036),V(0,1,0),hexc("#3c2a2a"),wh,rng,8,5,.0,.8)
    for q in(-1,1):
        pipe(M,[V(q*.09,.37,-.84),V(q*.14,.38,-.93),V(q*.155,.47,-.96)],[.032,.026,.006],lambda p:wh,(pale,WHITE),6,line=.8,rings=8)
        pipe(M,[H+V(q*.17,.13,.02),H+V(q*.25,.24,.05)],[.055,.008],lambda p:wh,(slate,ochre),6,line=.9,rings=5)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ delvin: a small digger that is mostly ears, with stone knuckles to knock with
def _scoop(M,base,out,face_,L,W,w,rim,inner,back,dk):
    """a long pointed ear held out to the side like a scoop: cupped, ribbed, with a notch near the tip"""
    d=norm(out); f=norm(face_-d*np.dot(face_,d)); r=norm(np.cross(d,f)); r=r if r[1]>0 else -r; nu,nv=10,7
    T=np.linspace(0,1,nu); wid=np.interp(T,(0,.12,.34,.52,.62,.70,.86,1),(.34,.80,1.0,.90,.62,.74,.42,.02))
    grid=[[base+d*L*t+V(0,L*.16*t*t,0)+r*W*wd*u*(1.0 if u>0 else .75)+f*W*.55*(u*u-.4)*np.sin(np.pi*min(1,t*1.1)) for u in np.linspace(-1,1,nv)] for t,wd in zip(T,wid)]
    front=[[rim if k in(0,nv-1) or i>=nu-2 else mix(inner,dk,.6) if k==nv//2 else mix(inner,dk,.3*(1-i/nu)) for k in range(nv)] for i in range(nu)]
    rear=[[back if i<nu-3 else mix(back,dk,.6) for k in range(nv)] for i in range(nu)]
    sheet(M,grid,rear,np.tile(w,(nu,nv,1)),.035,.10,.05,1.0,front)

def delvin(b,s,J,M,rng):
    brick,cream,teal=cols_of(b); dk=lids(brick); stone=hexc("#8d8791"); stone2=hexc("#5d5668")
    wh=_one(M,"head")
    H=V(0,.80,-.24)
    s.ell(V(0,.40,.12),V(.24,.22,.23),"root","body",.10); s.ell(V(0,.54,-.02),V(.27,.23,.23),"chest","body",.10)
    s.ell(H,V(.29,.25,.25),"head","body",.08); s.ell(H+V(0,-.08,-.20),V(.15,.10,.11),"head","muzzle",.06)
    arms(s,J,.075,.062,(.50,.16,-.14),.1,.095); legs(s,J,.072,2)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,brick)
        c=shade_(c,v,n,m,mix(brick,hexc("#4a1c2c"),.6),hexc("#e8904a"),hexc("#c4a48c"),.68,.25)
        c=paint_on(c,smooth(.21,.15,np.abs(x))*smooth(-.10,-.24,z)*smooth(.80,.70,y),cream)
        c=paint_on(c,smooth(.04,.02,np.abs(x))*smooth(-.34,-.42,z)*smooth(.82,.90,y),cream)
        c=paint_on(c,smooth(.30,.20,y),mix(brick,dk,.45)); return c
    m=bake(M,s,1600,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    for q in(-1,1):
        _scoop(M,H+V(q*.17,.08,.04),V(q*1.0,.52,.12),V(q*.10,.04,-1),.78,.23,wh,brick,teal,mix(brick,dk,.22),mix(teal,hexc("#0c3038"),.7))
    # knuckles of bare stone
    for i,q in enumerate((-1,1)):
        w=_one(M,f"arm{i}b"); h=V(q*.50,.14,-.15)
        lump(M,h,V(.135,.115,.135),V(0,1,0),stone,w,rng,10,7,.16,1.0)
        for dx in(-.075,0,.075): lump(M,h+V(dx,-.055,-.10),V(.048,.052,.052),V(0,1,0),stone2,w,rng,7,5,.15,1.0)
        M.crystal(h+V(0,.09,0),norm(V(q*.35,1,.1)),.11,.035,f"arm{i}b",teal*.8,WHITE*.95,.4,5)
    for k,(x,y) in enumerate(((0,1.0),(-.06,.95),(.06,.95))): M.crystal(V(x,y,-.18+abs(x)),norm(V(x*3,1,.2)),.12 if k==0 else .08,.035,"head",teal*.75,mix(teal,WHITE,.5),.35,5)
    face(M,s,skin,H+V(0,.015,0),.095,mix(teal,hexc("#1a7a70"),.3),"bright",aim=(.42,.10,-.90),lidc=dk)
    lump(M,H+V(0,-.055,-.315),V(.048,.033,.032),V(0,1,0),dk,wh,rng,8,5,.0,1.0)
    shut_=[(x,-.52+.5*x*x) for x in np.linspace(-.20,.20,6)]
    faces.stroke(M,skin,[s.surf(H,norm(V(x,y,-1))) for x,y in shut_],V(0,0,-1),.010,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ delvarok: the drummer; a cracked geode round each fist
def delvarok(b,s,J,M,rng):
    wine,cream,teal=cols_of(b); dk=lids(wine); rind=hexc("#8a7466"); agate=hexc("#e9dccb"); deep=mix(teal,hexc("#05343c"),.5); lit=mix(teal,WHITE,.55)
    wh=_one(M,"head")
    H=V(0,.98,-.42)
    s.ell(V(0,.54,.14),V(.26,.23,.25),"root","body",.10); s.ell(V(0,.82,-.05),V(.42,.31,.28),"chest","body",.12)
    s.ell(H,V(.20,.19,.19),"head","body",.06); s.ell(H+V(0,-.07,-.14),V(.13,.09,.09),"head","muzzle",.05)
    arms(s,J,.115,.10,(.78,.34,-.14),.1,.17); legs(s,J,.095,2)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,wine)
        c=shade_(c,v,n,m,mix(wine,hexc("#24101c"),.65),hexc("#c25436"),hexc("#b8968a"),.85,.4)
        c=paint_on(c,smooth(.27,.19,np.abs(x))*smooth(-.16,-.28,z)*smooth(.98,.88,y)*smooth(.5,.6,y),cream)
        c=paint_on(c,smooth(1.0,.90,y)*smooth(-.50,-.58,z),cream); c=paint_on(c,smooth(.30,.20,y)*smooth(.55,.45,np.abs(x)),dk); return c
    m=bake(M,s,1700,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    for i,q in enumerate((-1,1)):
        wn=f"arm{i}b"; w=_one(M,wn); C=V(q*.82,.33,-.20); R=.33; ax=norm(V(q*.45,.30,-.85))
        a=norm(np.cross(ax,V(0,1,0))); bb=np.cross(a,ax)
        # the rind: a stone ball open towards the front, banded agate round the mouth, crystals inside
        P=[];N=[];Cc=[];n_=18
        prof=((np.pi,rind),(np.pi*.78,rind*.82),(np.pi*.55,rind),(np.pi*.33,rind*1.08),(np.pi*.29,agate),(np.pi*.24,mix(agate,teal,.5)),(np.pi*.20,deep),(np.pi*.0,deep))
        for j,(th,col) in enumerate(prof):
            inset=(1.0,1.0,1.0,1.0,.99,.93,.80,.55)[j]
            for k in range(n_):
                ph=2*np.pi*k/n_; o=ax*np.cos(th)+(a*np.cos(ph)+bb*np.sin(ph))*np.sin(th); jt=1+rng.uniform(-.07,.07) if 0<j<4 else 1.
                P.append(C+o*R*inset*jt); N.append(o); Cc.append(col)
        F=[]
        for j in range(len(prof)-1):
            for k in range(n_): q0,q1=j*n_+k,j*n_+(k+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
        closed(M,P,F,N,Cc,w,0.,0.,1.0)
        for k in range(8):
            ph=2*np.pi*k/7; r_=0 if k==7 else .17; o=C+ax*R*(.62 if k==7 else .55)+(a*np.cos(ph)+bb*np.sin(ph))*r_*(.85)
            M.crystal(o,norm(ax+(a*np.cos(ph)+bb*np.sin(ph))*r_*2.4),.29 if k==7 else .19+.04*(k%2),.075 if k==7 else .052,wn,teal,lit,.75,5)
        for dx,dy,L in((q*.6,1,.17),(q*1,.25,.14)): M.crystal(C+norm(V(dx,dy,.2))*R*.9,norm(V(dx,dy,.25)),L,.045,wn,teal*.8,lit,.55,5)
    for q in(-1,1):   # shoulder crystals and short tusks
        for k,(dx,dy,dz,L) in enumerate(((.34,1.08,.05,.26),(.24,1.10,.10,.20),(.43,.98,.08,.17))):
            M.crystal(V(q*dx,dy-.05,dz),norm(V(q*(dx-.1),1,.35)),L,.062-.008*k,"chest",teal*.7,lit,.35,5)
        pipe(M,[H+V(q*.08,-.12,-.17),H+V(q*.11,-.12,-.24),H+V(q*.12,-.03,-.265)],[.030,.024,.005],lambda p:wh,(agate,WHITE),6,line=.8,rings=8)
        pipe(M,[H+V(q*.15,.10,.0),H+V(q*.27,.20,.04),H+V(q*.31,.34,.02)],[.065,.042,.006],lambda p:wh,(rind,agate),7,line=.9,rings=8)
    face(M,s,skin,H+V(0,.015,0),.066,mix(teal,WHITE,.2),"proud",aim=(.48,.14,-.86),lidc=dk)
    for p in(s.surf(H,norm(V(q*.48,.14,-.86))) for q in(-1,1)): brow(M,skin,p,.066,dk,.40,H,1.35)
    lump(M,H+V(0,-.05,-.235),V(.046,.032,.030),V(0,1,0),dk,wh,rng,8,5,.0,1.0)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ gravemaul: it props the roof of the cavern on its back
def gravemaul(b,s,J,M,rng):
    wine,cream,cyan=cols_of(b); dk=mix(wine,hexc("#0c0208"),.5); rock=hexc("#7d7482"); rock2=hexc("#4d4458"); top=hexc("#a9a0a4"); lit=mix(cyan,WHITE,.5); skin_=mix(wine,hexc("#7a3440"),.35)
    wh=_one(M,"head"); wc=_one(M,"chest")
    H=V(0,.90,-.66)
    s.ell(V(0,.68,.16),V(.34,.30,.32),"root","body",.12); s.ell(V(0,.98,-.04),V(.55,.40,.34),"chest","body",.14)
    s.ell(H,V(.21,.20,.20),"head","body",.07); s.ell(H+V(0,-.08,-.14),V(.17,.11,.10),"head","muzzle",.05)
    arms(s,J,.17,.17,(.86,.36,-.16),.1,.23); legs(s,J,.13,2)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,skin_)
        c=shade_(c,v,n,m,mix(wine,hexc("#140610"),.7),hexc("#a84632"),hexc("#a88c8a"),1.0,.5)
        c=paint_on(c,smooth(.34,.22,np.abs(x))*smooth(-.20,-.32,z)*smooth(1.08,.95,y)*smooth(.55,.7,y),cream)
        c=paint_on(c,smooth(.92,.82,y)*smooth(-.70,-.80,z),cream); c=paint_on(c,smooth(.55,.30,y),dk); return c
    m=bake(M,s,1700,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the slab: a broad flat piece of the roof, broken at the edges, carried across the shoulders
    nu,nv=7,11; U=np.linspace(-1,1,nv); T=np.linspace(0,1,nu); wob=rng.uniform(-.06,.06,(nu,nv))
    edge=lambda t,u:(1.14-.20*abs(t-.5)*2-(.10 if t in(0,1) else 0))
    grid=np.array([[V(u*edge(t,u)+wob[i,j]*(abs(u)>.9), 1.70+.10*(1-u*u)-.12*(t-.5)+wob[(i+2)%nu,j]*.5, -.62+1.30*t+wob[i,(j+3)%nv]*(t in(0,1))) for j,u in enumerate(U)] for i,t in enumerate(T)])
    cols=[[mix(top,rock,.6*abs(wob[i,j])/.09) if 0<i<nu-1 and 0<j<nv-1 else rock for j in range(nv)] for i in range(nu)]
    under=grid-V(0,.22,0)*np.ones((nu,nv,1)); under[1:-1,1:-1]-=V(0,.06,0)
    def quad(a,b_,c,d,ca,cb,cc,cd,way):
        P=np.array([a,b_,c,d]); n=norm(np.cross(b_-a,d-a)); closed_=np.array([(0,1,2),(0,2,3)])
        way=V(0,way,0) if np.isscalar(way) else way
        if np.dot(n,way)<0: n=-n
        M.add(P,M._orient(P,closed_,np.tile(n,(4,1))),np.tile(n,(4,1)),np.array([ca,cb,cc,cd]),np.zeros((4,2)),w=np.tile(wc,(4,1)),line=1.0)
    for i in range(nu-1):
        for j in range(nv-1):
            quad(grid[i,j],grid[i,j+1],grid[i+1,j+1],grid[i+1,j],cols[i][j],cols[i][j+1],cols[i+1][j+1],cols[i+1][j],1.)
            quad(under[i,j],under[i,j+1],under[i+1,j+1],under[i+1,j],rock2,rock2,rock2,rock2,-1.)
    rim=[(0,j) for j in range(nv)]+[(i,nv-1) for i in range(1,nu)]+[(nu-1,j) for j in range(nv-2,-1,-1)]+[(i,0) for i in range(nu-2,0,-1)]
    for k,(i,j) in enumerate(rim):
        i2,j2=rim[(k+1)%len(rim)]; mid=lambda a,b_:a*.5+b_*.5
        out=(grid[i,j]+grid[i2,j2])*.5-grid[nu//2,nv//2]; out=V(out[0],0,out[2])
        quad(grid[i,j],grid[i2,j2],mid(grid[i2,j2],under[i2,j2]),mid(grid[i,j],under[i,j]),rock,rock,rock,rock,out)
        quad(mid(grid[i,j],under[i,j]),mid(grid[i2,j2],under[i2,j2]),under[i2,j2],under[i,j],rock2,rock2,rock2,rock2,out)
        if k%3==0:   # stalactites off the broken edge
            p=under[i,j]*.93+under[nu//2,nv//2]*.07; L=.26+.16*rng.random()
            M.crystal(p,V(rng.uniform(-.08,.08),-1,rng.uniform(-.08,.08)),L,.070,"chest",rock2,mix(cyan,rock,.35),.25,5)
    for x,z,L in((-.55,.05,.46),(-.40,.22,.30),(-.68,.24,.24),(.50,.36,.36),(.66,.20,.22),(.10,-.30,.20)):
        M.crystal(V(x,1.76,z),norm(V(x*.4,1,z*.3)),L,.085,"chest",cyan*.75,lit,.65,5)
    for x,z,r in((.30,-.05,.17),(-.10,.36,.20),(-.75,-.20,.11)): lump(M,V(x,1.80,z),V(r,r*.35,r),V(0,1,0),hexc("#5f8a58"),wc,rng,9,5,.25,.8)
    for q in(-1,1):   # the struts of its shoulders that take the weight
        pipe(M,[V(q*.34,1.22,.0),V(q*.46,1.44,.0),V(q*.55,1.58,.02)],[.17,.13,.15],lambda p:wc,(skin_,rock2),10,line=1.0,rings=8)
    # fists too heavy to lift without thought
    for i,q in enumerate((-1,1)):
        wn=f"arm{i}b"; w=_one(M,wn); h=V(q*.90,.30,-.20)
        lump(M,h,V(.31,.29,.31),V(0,1,0),rock,w,rng,11,8,.12,1.0)
        for dx in(-.17,0,.17): lump(M,h+V(dx,-.16,-.22),V(.11,.12,.12),V(0,1,0),rock2,w,rng,8,5,.14,1.0)
        for dx,L in((-.10,.20),(.09,.16)): M.crystal(h+V(dx,.12,-.24),norm(V(dx*2+q*.2,.8,-.7)),L,.055,wn,cyan*.75,lit,.6,5)
    for q in(-1,1):
        pipe(M,[H+V(q*.11,-.13,-.18),H+V(q*.17,-.12,-.27),H+V(q*.19,.02,-.29)],[.050,.040,.008],lambda p:wh,(cream,WHITE),7,line=.9,rings=9)
    M.crystal(H+V(0,.11,-.17),norm(V(0,.6,-1)),.12,.075,"head",cyan,lit,.9,6)
    face(M,s,skin,H+V(0,.01,0),.066,lit,"fierce",aim=(.48,.06,-.87),lidc=dk)
    for p in(s.surf(H,norm(V(q*.48,.06,-.87))) for q in(-1,1)): brow(M,skin,p,.066,dk,.55,H,1.3)
    lump(M,H+V(0,-.06,-.245),V(.058,.040,.035),V(0,1,0),dk,wh,rng,8,5,.0,1.0)
    finish(M,s,low=.35,stroke=.45)

HAND=dict(warrenok=warrenok,delvin=delvin,delvarok=delvarok,gravemaul=gravemaul)
