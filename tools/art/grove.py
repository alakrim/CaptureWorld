"""Living rock and living trees. Golems are rounded weathered boulders with carved bands, turf caps and thin lit cracks;
treants have long ridges in their bark, soft leaf masses and a face modelled into the trunk."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import locks, drift

INK=V(.09,.05,.07)

# ---- soft solids
def _cube_sphere(n):
    g=np.tan(np.linspace(-1,1,n+1)*np.pi/4); idx={}; v=[]; f=[]
    def at(p):
        k=tuple(np.round(p,6))
        if k not in idx: idx[k]=len(v); v.append(norm(p))
        return idx[k]
    for ax in range(3):
        for s in(-1,1):
            q=[[None]*(n+1) for _ in range(n+1)]
            for i in range(n+1):
                for j in range(n+1):
                    p=np.zeros(3); p[ax]=s; p[(ax+1)%3]=g[i]*s; p[(ax+2)%3]=g[j]; q[i][j]=at(p)
            for i in range(n):
                for j in range(n): f+=[(q[i][j],q[i+1][j],q[i][j+1]),(q[i+1][j],q[i+1][j+1],q[i][j+1])]
    return np.array(v),np.array(f)

def vnormals(v,f,c):
    n=np.zeros_like(v); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); fn[np.einsum("ij,ij->i",fn,v[f].mean(1)-c)<0]*=-1
    for k in range(3): np.add.at(n,f[:,k],fn)
    return norm(n)

class Boulder:
    """a star shaped stone given by its radius along each direction, so details can be laid exactly on it"""
    def __init__(s,c,R,rng,p=2.7,cuts=7,dents=(),flat_front=None):
        s.c=np.asarray(c,float); s.R=np.asarray(R,float); s.p=p; s.dents=dents; s.flat=flat_front
        s.cuts=[(norm(rng.normal(size=3)),rng.uniform(.84,.98)) for _ in range(cuts)]; s.ph=rng.uniform(0,6.28,3)
    def rad(s,d):
        d=norm(d); r=np.sum(np.abs(d)**s.p,axis=-1)**(-1/s.p)
        for n,h in s.cuts:   # hewn faces with rounded edges
            dn=d@n; lim=h/np.maximum(dn,1e-3); k=.05; t=np.clip(.5+.5*(lim-r)/k,0,1); r=np.where(dn>.2,lim*(1-t)+r*t-k*t*(1-t),r)
        r=r*(1+.022*np.sin(d[...,0]*4.1+s.ph[0])*np.sin(d[...,1]*3.7+s.ph[1])+.016*np.sin(d[...,2]*6.3+s.ph[2]))
        if s.flat is not None: r=np.where(-d[...,2]>0,np.minimum(r,s.flat/np.maximum(-d[...,2],1e-3)),r)
        for dd,size,depth in s.dents:
            a=np.arccos(np.clip(d@norm(dd),-1,1)); r=r-depth*smooth(1.0,.35,a/size)
        return r
    def on(s,d,out=0.):
        d=norm(d); return s.c+d*(s.rad(d)[...,None])*s.R+d*out
    def add(s,M,col,bone,n=5,moss=None,line=.8,glow=0.,shade=()):
        u,f=_cube_sphere(n); v=s.on(u); nn=vnormals(v,f,s.c)
        t=1.0+.20*np.clip(nn[:,1],0,1)-.20*np.clip(-nn[:,1],0,1)+.06*np.sin(u[:,0]*5+s.ph[1])*np.sin(u[:,2]*4+u[:,1]*3+s.ph[2])
        C=np.asarray(col)[None]*t[:,None]
        for dd,size,k,cc in shade:
            a=np.arccos(np.clip(u@norm(dd),-1,1)); C=mix(C,cc,(k*smooth(1.15,.45,a/size))[:,None])
        F=M._orient(v,f,nn); M.add(v,F,nn,np.clip(C,0,1),(glow,0),bone,line=line)
        if moss is not None: s.cap(M,moss,bone)
    def cap(s,M,col,bone,seg=11):
        """a soft turf cap draped over the top, with a wavy hanging edge"""
        P=[s.on(V(0,1,0),.03)]; C=[mix(col,V(1,1,.75),.22)]
        rings=((.45,.032),(.75,.028),(1.0,.012))
        for k,(q,out) in enumerate(rings):
            for i in range(seg):
                a=2*np.pi*i/seg; th=q*(.82+.2*np.sin(a*3+s.ph[0])+.09*np.sin(a*5+s.ph[1])); d=V(np.cos(a)*np.sin(th),np.cos(th),np.sin(a)*np.sin(th))
                P.append(s.on(d,out)); C.append(mix(col,V(1,1,.75),(.14,.04,0)[k])*(1,1,.82)[k])
        P=np.array(P); F=[(0,1+i,1+(i+1)%seg) for i in range(seg)]
        for k in range(2):
            for i in range(seg):
                a,b=1+k*seg+i,1+k*seg+(i+1)%seg; F+=[(a,a+seg,b),(b,a+seg,b+seg)]
        F=np.array(F); nn=vnormals(P,F,s.c); M.add(P,M._orient(P,F,nn),nn,np.clip(np.array(C),0,1),(0,0),bone,line=.45)
    def strip(s,M,dirs,width,cols,bone,out,glow=0.,taper=True,side=None):
        """a ribbon lying on the stone along a chain of directions; cols: one per lane across it"""
        dirs=[norm(d) for d in dirs]; n=len(dirs); lanes=len(cols); P=[];C=[]
        for i,d in enumerate(dirs):
            t=norm(dirs[min(i+1,n-1)]-dirs[max(i-1,0)]); x=norm(np.cross(d,t)); w=width*(np.sin(np.pi*(i+.6)/(n+.2)) if taper else 1)
            for j in range(lanes):
                q=(j/(lanes-1)-.5)*2; P.append(s.on(d+x*q*w,out)); C.append(cols[j])
        P=np.array(P); F=[]
        for i in range(n-1):
            for j in range(lanes-1): a=i*lanes+j; F+=[(a,a+1,a+lanes),(a+1,a+lanes+1,a+lanes)]
        F=np.array(F); N=norm(P-s.c); M.add(P,M._orient(P,F,N),N,np.array(C),(glow,0),bone,line=0.)
    def band(s,M,col,bone,elev,width=.075,seg=18,tilt=0.):
        """a carved ring: a dark groove with a lit lip above it"""
        ds=[V(np.cos(a)*np.cos(elev+tilt*np.sin(a)),np.sin(elev+tilt*np.sin(a)),np.sin(a)*np.cos(elev+tilt*np.sin(a))) for a in np.linspace(0,2*np.pi,seg+1)]
        s.strip(M,ds,width,(col*.62,col*.5,col*1.0,np.clip(col*1.35,0,1)),bone,.006,taper=False)
    def crack(s,M,col,bone,pts,rng,width=.022,glow=1.0):
        """a thin lit fissure through the stone"""
        ds=[]
        for a,b in zip(pts,pts[1:]):
            a,b=norm(a),norm(b)
            for t in(0,.5): ds.append(a*(1-t)+b*t+rng.normal(size=3)*.035*(t>0))
        ds.append(norm(pts[-1])); s.strip(M,ds,width,(col*.55,np.clip(mix(col,V(1,1,1),.35),0,1),col*.55),bone,.007,glow)

# ---- eyes set in a face
def almond(M,surf,c,n,w,h,col,mood,side,bone="eyes",lift=.007):
    """a glowing eye lying in its socket: the upper lid carries the mood, no ring round it. surf(point)->point"""
    n=norm(n); up=norm(V(0,1,0)-n*n[1]); x=norm(np.cross(up,n)); x=x if x[0]*side>0 else -x
    slant,arch={"fierce":(.55,.55),"calm":(.05,.45),"gentle":(-.28,.95),"shy":(-.35,1.0)}[mood]
    cols=9; P=[];C=[]
    for i in range(cols):
        q=i/(cols-1)*2-1; top=(1-q*q)**.55*arch+q*slant*.45; bot=-(1-q*q)**.7*.62+q*slant*.16
        top=max(top,bot+.02)
        for j,t in enumerate((0,.5,1)):
            y=bot+(top-bot)*t; P.append(surf(c+x*q*w+up*y*h)+n*lift); C.append(np.clip(mix(col,V(1,1,1),(0,.75 if abs(q)<.4 else .2,0)[j]),0,1))
    F=[]
    for i in range(cols-1):
        for j in range(2): a=i*3+j; F+=[(a,a+1,a+3),(a+1,a+4,a+3)]
    P=np.array(P); F=np.array(F); N=np.tile(n,(len(P),1)); M.add(P,M._orient(P,F,N),N,np.array(C),(1.0,0),bone,line=0.)

def mood_of(b):
    return {"apex":"fierce","aggressive":"fierce","territorial":"fierce","docile":"gentle","skittish":"shy","shy":"shy"}.get(b["ecology"]["temperament"],"calm")

# ---- golems
def golem(M,s,A,b,main,belly,acc,G,rng):
    F=set(b["visual"]["features"]); bid=b["id"]; k=b["visual"]["bulk"]**.35
    small=b["visual"]["size"]<.7
    moss=hexc("#79a845") if "back_moss" in F else None
    dark=mix(main,V(.10,.08,.12),.3); pale=mix(main,belly,.4); carve=mix(main,belly,.18)
    glowc=acc if acc.max()>.6 else mix(acc,V(1,1,1),.4)
    def stone(c,r,bone,col=main,n=4,**kw):
        st={q:kw.pop(q) for q in("p","cuts","dents","flat_front") if q in kw}
        B=Boulder(c,V(*r),rng,**st); B.add(M,col,bone,n-1 if small else n,**kw); return B
    torso=stone(V(0,.83,.01),(.47*k,.31,.32),"chest",n=7,moss=moss,cuts=9)
    stone(V(0,.54,.01),(.27*k,.17,.22),"root",dark,n=4)
    head=stone(V(0,1.20,-.21),(.34,.28,.26),"head",pale,n=7,cuts=4,flat_front=.78,
               dents=[(V(q*.40,.02,-.74),.36,.17) for q in(-1,1)],shade=[(V(q*.40,.02,-.74),.36,.85,INK) for q in(-1,1)]+[(V(0,-.40,-.8),.14,.8,INK)])
    brow=stone(V(0,1.42,-.34),(.37,.085,.15),"head",carve,n=5,cuts=3,moss=moss)
    stone(V(0,.99,-.30),(.22,.09,.15),"jaw",dark,n=4,cuts=3)
    for i,q in enumerate((-1,1)):
        sh=stone(V(q*.49*k,.95,-.01),(.23*k,.20,.22),f"arm{i}",n=5,moss=moss)
        stone(V(q*.55*k,.72,-.035),(.14,.18,.14),f"arm{i}",dark,n=3,cuts=3)
        fore=stone(V(q*.61*k,.47,-.075),(.17*k,.21,.18),f"arm{i}b",pale,n=3)
        fist=stone(V(q*.62*k,.21,-.12),(.22*k,.18,.23),f"arm{i}b",n=5)
        stone(V(q*.19,.36,-.01),(.14,.15,.14),f"leg{i}u",dark,n=3,cuts=3)
        stone(V(q*.22,.13,-.05),(.18,.14,.21),f"leg{i}l",pale,n=3,p=3.2)
        fist.band(M,carve,f"arm{i}b",.12,.085,tilt=.12*q)
        if i==0: sh.crack(M,glowc,"arm0",[V(-.3,.5,-.8),V(-.55,.1,-.8),V(-.4,-.2,-.9)],rng,.03)
        else: fist.crack(M,glowc,"arm1b",[V(.2,.7,-.7),V(.35,.35,-.85),V(.15,.1,-1)],rng,.03)
    torso.band(M,carve,"chest",-.38,.055,tilt=.05)
    torso.crack(M,glowc,"chest",[V(-.12,-.02,-1),V(-.36,.12,-.9),V(-.48,.36,-.8),V(-.68,.40,-.62)],rng)
    torso.crack(M,glowc,"chest",[V(.14,-.05,-1),V(.30,-.22,-.92),V(.52,-.20,-.83)],rng)
    head.crack(M,glowc,"head",[V(.15,.5,-.8),V(.05,.3,-.95),V(.14,.12,-1)],rng,.026)
    # the face: eyes sunk under the brow, a carved mouth
    md=mood_of(b)
    for q in(-1,1):
        d=norm(V(q*.40,.02,-.74)); p=head.on(d)
        surf=lambda pt: head.on(norm((pt-head.c)/head.R))
        almond(M,surf,p,norm(V(q*.12,0,-1)),.098,.078,glowc,md,q)
    if "tusks" in F:
        for q in(-1,1): M.tube([V(q*.14,.98,-.40),V(q*.20,1.0,-.47),V(q*.21,1.09,-.50),V(q*.19,1.16,-.49)],[.045,.034,.018,.004],"jaw",belly*.9,V(1,1,.95),7)
    if "gem_forehead" in F: M.crystal(V(0,1.42,-.49),V(0,.3,-1),.10,.06,"head",acc*.8,mix(acc,V(1,1,1),.55),.8,6)
    if bid=="morrayne":   # the frozen sunset held in a carved ring on the chest
        ring=[torso.on(V(np.cos(a)*.3,np.sin(a)*.34-.08,-1),.02) for a in np.linspace(0,2*np.pi,15)]; M.tube(ring,[.034]*15,"chest",carve,carve*1.2,6)
        for i,(x,y,L) in enumerate(((0,.80,.15),(-.08,.75,.10),(.08,.85,.09),(.07,.73,.07))):
            M.crystal(V(x,y,-.28),V(x*.8,(y-.80)*.8,-1),L,.078 if i==0 else .045,"chest",hexc("#ff5a3c"),hexc("#ffd36b"),1.0,6)
    elif bid=="hollopip":   # smooth round holes that whistle
        for x,y,r in((-.55,.22,.055),(.42,-.02,.04),(.62,.36,.03)):
            d=norm(V(x,y,-1)); c=torso.on(d,.006); x_=norm(np.cross(V(0,1,0),d)); u_=np.cross(d,x_)
            M.tube([c+x_*np.cos(a)*r+u_*np.sin(a)*r for a in np.linspace(0,2*np.pi,13)],[r*.3]*13,"chest",carve,carve*1.2,5)
            M.ball(c-d*r*.2,V(r,r,r*.45),"chest",INK,0,9,5)
    else: M.crystal(torso.on(V(0,.05,-1),-.03),V(0,.1,-1),.12,.072,"chest",acc*.8,mix(acc,V(1,1,1),.4),.8,6)
    if "horn_single" in F and bid!="obeliskar": M.tube([V(0,1.49,-.31),V(0,1.63,-.37),V(0,1.77,-.32)],[.07,.045,.006],"head",mix(acc,dark,.3),mix(acc,V(1,1,1),.2),8,glow=.35)
    if bid=="obeliskar":   # it is the tower: rounded drums stacked, with lit windows
        y=1.06
        for i,(h,w) in enumerate(((.15,.19),(.135,.16),(.12,.13))):
            B=stone(V(0,y+h,.14),(w,h,w),"chest",mix(main,belly,.12*i),n=4,p=4.,cuts=2); B.band(M,carve,"chest",.45,.07,seg=14)
            for a in(-.8,.8): B.crack(M,glowc,"chest",[V(np.sin(a),.12,-np.cos(a)),V(np.sin(a),-.25,-np.cos(a))],rng,.07)
            y+=2*h-.03
        stone(V(0,y+.09,.14),(.075,.12,.075),"chest",mix(belly,V(1,1,.9),.5),n=4,p=2.,cuts=0)
    elif "back_crystals" in F:
        for x,y,L,w in((0,1.04,.42,.09),(-.2,1.0,.30,.07),(.21,1.01,.34,.075),(-.34,.96,.2,.05),(.36,.97,.22,.05),(.08,1.02,.26,.06)):
            M.crystal(V(x*k,y,.14),V(x*1.3,1,.55),L,w,"chest",mix(acc,main,.35),mix(acc,V(1,1,1),.4),.35+G*.3,6)
    if "back_spikes" in F:
        for x,y,L in((-.3,1.02,.16),(0,1.08,.2),(.3,1.02,.16)): M.crystal(V(x*k,y,-.02),V(x,1,.1),L,.06,"chest",dark,pale,0,5)
    if "antennae" in F:
        for q in(-1,1):
            a=V(q*.17,1.49,-.31); M.tube([a,a+V(q*.07,.13,-.03),a+V(q*.19,.2,-.07)],[.016,.012,.009],"head",dark,dark,5); M.ball(a+V(q*.19,.2,-.07),.032,"head",acc,.9,7,5)

# ---- trees
def ridge_phase(v):
    return 6*np.arctan2(v[:,0],-v[:,2])+1.5*np.sin(v[:,1]*2.6)+np.pi*.5

def ridges(s,m):
    """six long soft ridges modelled into the trunk itself"""
    v,f=m["v"],m["f"]; r=np.hypot(v[:,0],v[:,2]); front=smooth(.45,.15,np.abs(v[:,0]))*smooth(-.02,-.2,v[:,2])*smooth(.66,.78,v[:,1])
    amp=.042*smooth(.44,.30,r)*smooth(1.22,1.05,v[:,1])*smooth(.06,.3,v[:,1])*(1-front)
    d=np.stack([v[:,0],np.zeros(len(v)),v[:,2]],1)/(r[:,None]+1e-6)
    m["v"]=v+d*(amp*np.cos(ridge_phase(v)))[:,None]
    n=np.zeros_like(v); fn=np.cross(m["v"][f[:,1]]-m["v"][f[:,0]],m["v"][f[:,2]]-m["v"][f[:,0]])
    for k in range(3): np.add.at(n,f[:,k],fn)
    n=norm(n); n[np.einsum("ij,ij->i",n,m["n"])<0]*=-1; m["n"]=n

def puff(M,c,R,bone,cols,rng,n=4,flut=.35,glow=0.):
    """a soft mass of leaves: lumpy, with normals bent outward and light gathering on top"""
    u,f=_cube_sphere(n); c=np.asarray(c,float); ph=rng.uniform(0,6.28,4)
    bump=1+.10*np.sin(u[:,0]*6+ph[0])*np.sin(u[:,1]*6+ph[1])+.09*np.sin(u[:,2]*7+ph[2])*np.sin(u[:,0]*5+ph[3])
    v=c+u*np.asarray(R)*bump[:,None]; nn=norm(vnormals(v,f,c)*.35+u*.65)
    t=np.clip(u[:,1]*.55+.5+(bump-1)*1.3,0,1)[:,None]
    C=np.where(t<.5,mix(cols[0],cols[1],t*2),mix(cols[1],cols[2],t*2-1))
    M.add(v,M._orient(v,f,nn),nn,np.clip(C,0,1),np.stack([np.full(len(v),glow),flut*np.clip(u[:,1]+.4,0,1)],1),bone,line=.6)
    for i in range(4):   # single leaves lying on the mass, so it reads as foliage and not as a stone
        d=norm(V(np.cos(i*2.4+ph[1]),.25+.11*i,np.sin(i*2.4+ph[1]))); p=c+d*np.asarray(R)*1.07; fl_=norm(V(d[0],-.55,d[2])); fl_=norm(fl_-d*np.dot(fl_,d)); L=max(R)*.5; k_=mix(cols[1],cols[2],.15+.1*i)
        locks.lock(M,(p-fl_*L*.3,p+fl_*L*.1+d*L*.2,p+fl_*L*.45+d*L*.24,p+fl_*L*.75+d*L*.12),L*.36,d,bone,(cols[1],k_,np.clip(k_*1.12,0,1)),glow,flut,"leaf",rings=4,th=.2,line=(0.,0.))
    for i in range(4):   # leaf tips breaking the lower edge
        a=i*1.571+ph[0]; d=norm(V(np.cos(a),-.18+.2*(i%2),np.sin(a))); p=c+d*np.asarray(R)*.86; L=max(R)*.62
        locks.lock(M,(p,p+d*L*.45+V(0,.02,0),p+d*L*.8-V(0,L*.1,0),p+d*L-V(0,L*.35,0)),L*.3,V(0,1,0)+d*.4,bone,(cols[1],mix(cols[1],cols[2],.4),cols[2]),glow,flut,"leaf",rings=4,th=.22,line=(0.,.2))

def _face(M,s,b,main,belly,acc,md):
    """brow, sockets, nose and mouth modelled as one surface over the front of the trunk; returns the point map"""
    nx,ny=20,20; xs=np.linspace(-.27,.27,nx); ys=np.linspace(.74,1.20,ny); n=V(0,0,-1)
    Z=np.array([[s.surf(V(x,y,0),n,.6)[2] for x in xs] for y in ys]); X,Y=np.meshgrid(xs,ys); ax=np.abs(X)
    gauss=lambda dx,dy: np.exp(-(dx*dx+dy*dy))
    socket=gauss((ax-.103)/.066,(Y-.985)/.048)
    tilt={"fierce":.55,"calm":.05,"gentle":-.22,"shy":-.3}[md]
    brow=np.exp(-((Y-(1.062+(ax-.11)*tilt))/.028)**2)*smooth(.235,.17,ax)*smooth(.0,.04,ax+.02)
    nose=gauss(X/.034,(Y-.925)/.05)
    my=.828+({"gentle":.55,"shy":.3,"calm":.0,"fierce":-.7}[md])*X*X*2.2+(.012*np.sin(X*60) if md=="fierce" else 0)
    mouth=np.exp(-((Y-my)/.021)**2)*smooth(.15,.10,ax)
    e=np.sqrt((X/.27)**2+((Y-.97)/.23)**2); inside=smooth(1.0,.68,e)
    off=(.050*inside-.052*socket+.052*brow+.062*nose-.030*mouth)-(1-inside)*.03
    P=np.stack([X,Y,Z-off],-1)
    du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=norm(np.cross(dv,du)); N=np.where(N[...,2:]>0,-N,N)
    bark=mix(main,hexc("#2a1a18"),.3); heart=belly if belly.min()>.35 else mix(main,belly,.45)
    C=mix(np.tile(bark,(ny,nx,1)),heart,(smooth(1.0,.6,e)*.9)[...,None])
    C=mix(C,bark,np.clip(brow*1.3,0,1)[...,None]); C=mix(C,INK,np.clip(socket*1.25-brow,0,.9)[...,None]); C=mix(C,INK,np.clip(mouth*1.2,0,.92)[...,None])
    C=C*(1+.09*nose)[...,None]
    F=[]
    for j in range(ny-1):
        for i in range(nx-1):
            if e[j:j+2,i:i+2].min()>1.02: continue
            a=j*nx+i; F+=[(a,a+1,a+nx),(a+1,a+nx+1,a+nx)]
    F=np.array(F); used=np.unique(F); re=np.zeros(nx*ny,int); re[used]=np.arange(len(used)); Pf=P.reshape(-1,3)[used]; Nf=N.reshape(-1,3)[used]
    M.add(Pf,M._orient(Pf,re[F],Nf),Nf,np.clip(C.reshape(-1,3)[used],0,1),(0,0),"chest",line=0.)
    def on(p):
        i=np.clip((p[0]-xs[0])/(xs[1]-xs[0]),0,nx-1.001); j=np.clip((p[1]-ys[0])/(ys[1]-ys[0]),0,ny-1.001); i0,j0=int(i),int(j); fi,fj=i-i0,j-j0
        z=(P[j0,i0,2]*(1-fi)+P[j0,i0+1,2]*fi)*(1-fj)+(P[j0+1,i0,2]*(1-fi)+P[j0+1,i0+1,2]*fi)*fj
        return V(p[0],p[1],z)
    return on

def treant(M,s,A,b,m,main,belly,acc,G,rng):
    F=set(b["visual"]["features"]); bid=b["id"]; n=V(0,0,-1)
    bark=mix(main,hexc("#2a1a18"),.3); ridge=mix(main,belly,.18); md=mood_of(b)
    eye=acc if acc.max()>.6 else mix(acc,V(1,1,1),.4)
    on=_face(M,s,b,main,belly,acc,md)
    for q in(-1,1): almond(M,on,on(V(q*.103,.985,0)),n,.075,.060,eye,md,q,lift=.009)
    front=lambda x,y: s.surf(V(x,y,0),n,.6)
    top=V(0,1.14,.02)
    def branch(pts,r0): M.tube([V(*p) for p in pts],np.linspace(r0,r0*.34,len(pts)),"head",bark,ridge,6)
    ends=[]
    for q in(-1,1):
        branch(((q*.06,1.12,.02),(q*.22,1.30,.04),(q*.40,1.38,.02),(q*.52,1.55,.0)),.08)
        branch(((q*.22,1.30,.04),(q*.24,1.50,.10),(q*.20,1.64,.12)),.048)
        ends+=[V(q*.52,1.55,.0),V(q*.20,1.64,.12)]
    branch(((0,1.14,.08),(.03,1.38,.14),(-.02,1.56,.18)),.075)
    if bid=="pyrrhion":
        # charred wood breaking into live flame, and one white coal in the hollow chest
        for p in ends+[V(-.02,1.58,.18),V(-.40,1.38,.02),V(.40,1.38,.02)]:
            for k in range(2):
                d=norm(V(p[0]*.8+rng.uniform(-.25,.25),1.0,rng.uniform(-.2,.3))); L=(.40,.27)[k]; side=norm(np.cross(d,V(0,0,1)))*(1 if k else -1)
                P=drift.path([p,p+d*L*.35+side*.07,p+d*L*.68-side*.04,p+d*L+side*.02],7)
                drift.strand(M,P,(.055,.085,.066,.036,.004),.62,V(0,0,-1),"head",hexc("#b8300c"),hexc("#ffd85a"),.95,.85,8,line=.35)
        c=front(0,.64); ring=[V(c[0]+np.cos(a)*.115,c[1]+np.sin(a)*.14,0) for a in np.linspace(0,2*np.pi,19)]
        M.tube([front(p[0],p[1])+n*.012 for p in ring],[.04]*19,"chest",bark,ridge,5)
        M.ball(c+V(0,0,.015),V(.105,.13,.028),"chest",hexc("#4a1206"),.3,14,7)
        M.ball(c+V(0,-.005,-.012),V(.068,.078,.045),"chest",hexc("#ff7a14"),.9,12,7); M.ball(c+V(0,-.01,-.043),V(.04,.048,.028),"chest",hexc("#fffbe8"),1.0,10,6)
    elif bid=="morwarden":
        # a pale stalk under a broad spore cap, with hanging curtains
        cap=V(0,1.56,.08); dome=mix(belly,main,.12)
        M.ball(cap,V(.62,.25,.55),"head",dome,0,22,11,mix(dome,V(1,.9,.95),.0))
        M.ball(cap+V(0,-.05,0),V(.55,.15,.49),"head",mix(main,acc,.35),.35,22,5)
        for i in range(11):
            a=i*2.399; r=.14+.36*np.sqrt(i/11); y=.25*np.sqrt(max(0,1-(r/.62)**2))
            M.ball(cap+V(np.cos(a)*r,y-.006,np.sin(a)*r*.88),V(.07,.028,.07)*(1.1-r*.5),"head",mix(main,V(1,1,1),.4),.15,8,4)
        for i in range(22):
            a=2*np.pi*i/22; o=V(np.sin(a),0,np.cos(a))
            if o[2]<-.55: continue
            st=cap+V(o[0]*.55,-.07,o[2]*.48); L=(.55,.8,.68)[i%3]
            P=drift.path([st,st+o*.05+V(0,-L*.35,0),st+o*.02+V(0,-L*.7,0),st+o*.08+V(0,-L,0)],9)
            drift.strand(M,P,(.02,.03,.022,.008),.3,lambda p: V(p[0],0,p[2]),"head",mix(main,belly,.25),mix(acc,main,.2),.6,.8,6,line=.3)
    else:
        # a red crown of soft leaf masses, and the boulder it carries like a heart
        cols=(mix(acc,V(.25,.05,.1),.55),acc,mix(acc,V(1,.85,.45),.55))
        for p,r in((ends[0],.22),(ends[2],.22),(ends[1],.21),(ends[3],.21),(V(0,1.66,.14),.29),(V(0,1.50,-.02),.17)):
            puff(M,p+V(0,.04,0),(r*1.12,r*.82,r*1.05),"head",cols,rng)
        moss=hexc("#6f9a3a")
        c=front(0,.62)+V(0,0,-.015); Boulder(c,V(.135,.15,.10),rng,cuts=6).add(M,mix(belly,main,.2),"chest",6,moss=moss)
        for q in(-1,1):
            for y0,y1 in((.76,.68),(.44,.55)):
                M.tube([front(q*.19,y0),c+V(q*.155,(y0-.62)*.5,-.055),c+V(q*.03,y1-.62,-.11)],[.04,.03,.008],"chest",bark,ridge,7)
