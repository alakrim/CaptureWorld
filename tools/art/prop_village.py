"""The village: hand-built cottages (bent timbers, warm plaster, thatch or mossy shingles, stone footing),
fieldstone wall and gate posts, forge, furniture and the small things that make a place look lived in.
Fronts face -Z."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
X=hexc
WOOD=(X("#6d4a32"),X("#a5784c")); DARK=(X("#503626"),X("#7a5438")); STONE=(X("#7e7b74"),X("#b9b3a2")); MOSS=(X("#546e2e"),X("#8aa646"))
IRON=(X("#3c3e46"),X("#6c7078")); STRAW=(X("#8e723e"),X("#cbac68")); GOLD=(X("#b8862c"),X("#ffd86a"))

def rot(yaw,pitch=0.,roll=0.):
    cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch),np.cos(roll),np.sin(roll)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])

def face(M,P,N,C,paint=(0,0),glow=0.,sway=None,both=False,occ=1.):
    """one convex polygon, fan triangulated, wound to match its normals"""
    P=np.asarray(P,float); n=len(P); N=np.asarray(N,float); N=np.tile(N,(n,1)) if N.ndim==1 else N
    C=np.asarray(C,float); C=np.tile(C,(n,1)) if C.ndim==1 else C
    F=M._orient(P,np.array([(0,i,i+1) for i in range(1,n-1)]),N)
    if both: F=np.vstack([F,F[:,::-1]])
    uv=np.c_[np.full(n,glow),np.zeros(n) if sway is None else sway]
    M.add(P,F,N,C,uv,uv2=paint,occ=occ)

def obox(M,c,half,col,yaw=0.,pitch=0.,roll=0.,paint=(-.4,.5),glow=0.,jit=0.,rng=None,shade=True,skip=()):
    """a plank or block with flat faces; the top a shade lighter than the sides"""
    R=rot(yaw,pitch,roll); c=np.asarray(c,float); h=np.asarray(half,float)
    corner={}
    for i in range(8):
        s=np.array([1 if i&1 else -1,1 if i&2 else -1,1 if i&4 else -1],float)
        corner[tuple(s.astype(int))]=c+R@(s*h*(1+(rng.uniform(-jit,jit,3) if jit and rng is not None else 0)))
    for ax in range(3):
        for sg in (-1,1):
            if (ax,sg) in skip: continue
            u,w=(ax+1)%3,(ax+2)%3; P=[]
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                s=[0,0,0]; s[ax]=sg; s[u]=a; s[w]=b; P.append(corner[tuple(s)])
            n=np.zeros(3); n[ax]=sg; n=R@n
            k=1. if not shade else 1+.10*n[1]
            face(M,P,n,np.asarray(col)*k,paint,glow)

def beam(M,pts,w,col,rng,paint=(-.55,.18),up=None):
    """a squared timber following pts, a little crooked and hand-hewn"""
    pts=np.asarray(pts,float); n=len(pts)
    T=norm(np.gradient(pts,axis=0))
    ref=V(0,0,1) if abs(T[0][2])<.8 else V(1,0,0)
    rings=[]
    for i in range(n):
        a=norm(np.cross(T[i],ref)); b=norm(np.cross(T[i],a)); k=w*rng.uniform(.9,1.1)
        rings.append([pts[i]+(a*x+b*y)*k*.5 for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))])
    tone=rng.uniform(.9,1.08)
    for i in range(n-1):
        for k in range(4):
            q=[rings[i][k],rings[i][(k+1)%4],rings[i+1][(k+1)%4],rings[i+1][k]]
            nn=norm(np.mean(q,0)-(pts[i]+pts[i+1])/2); face(M,q,nn,np.asarray(col)*tone*(1+.1*nn[1]),paint)
    face(M,rings[0][::-1],-T[0],np.asarray(col)*tone*1.12,paint); face(M,rings[-1],T[-1],np.asarray(col)*tone*1.12,paint)

def stone(M,c,r,rng,col=None,moss=0.,paint=(-.6,1.),jit=.2,yaw=None,out=None):
    """a rounded fieldstone (20 triangles). out: the only side it is seen from; faces turned away are left out"""
    v,f=ico(0); v=v*(1+rng.uniform(-jit,jit,len(v)))[:,None]; R=rot(rng.uniform(0,6.3) if yaw is None else yaw)
    r=np.asarray(r,float)*np.ones(3); P=np.asarray(c,float)+(v@R.T if yaw is None else v)*r
    N=norm((v@R.T if yaw is None else v)/r)
    base=mix(STONE[0],STONE[1],rng.uniform(.15,.95)) if col is None else np.asarray(col)
    C=np.array([mix(base*(.86+.2*smooth(-1,1,n[1])),mix(*MOSS,rng.random()),smooth(.35,.8,n[1])*moss) for n in N])
    fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); fn*=np.sign(np.einsum("ij,ij->i",fn,P[f].mean(1)-np.asarray(c,float)))[:,None]; fn=norm(fn)
    keep=fn[:,1]>-.75
    if out is not None: keep&=fn@norm(np.asarray(out,float))>-.3
    f=f[keep]; used=np.unique(f); back=np.zeros(len(P),int); back[used]=np.arange(len(used))
    M.add(P[used],M._orient(P[used],back[f],N[used]),N[used],np.clip(C,0,1)[used],(0,0),uv2=paint)

def rod(M,a,b,r0,r1,col,sides=6,paint=(-.4,.3),cap=True,glow=0.):
    col=np.asarray(col,float)
    s=M.paint; M.paint=paint
    limb(M,[V(*a),V(*b)],[r0,r1],lambda p,n: col*(1+.12*n[1]+.06*n[0]),sides,cap=cap,glow=glow); M.paint=s
    if cap:   # close the foot as well
        d=norm(V(*b)-V(*a)); u=norm(np.cross(d,V(.3,.1,.9))); w=np.cross(d,u)
        face(M,[V(*a)+(u*np.cos(q)+w*np.sin(q))*r0 for q in np.arange(sides)*2*np.pi/sides],-d,col*.8,paint)

def leaves(M,c,size,rng,stops,n=1,spread=0.,facing=(0,0,-1),sway=.15,cell="leaf",flat=.5):
    """little leaf cards for ivy, window boxes, pots"""
    facing=norm(facing)
    for i in range(n):
        p=np.asarray(c,float)+rng.normal(0,1,3)*spread
        d=norm(facing+rng.normal(0,flat,3)); up=V(0,1,0)+rng.normal(0,.6,3); up=norm(up-d*np.dot(up,d)); s=np.cross(up,d); h=size*rng.uniform(.75,1.25)*.5
        P=[p+(s*x+up*y)*h for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
        col=ramp(stops,rng.uniform(0,1)); N=[norm(d*.5+V(0,.8,0))]*4
        quad(M,P,N,[col*1.12,col*1.12,col*.88,col*.88],[cell_uv(cell,u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))],sway,occ=.25)

IVY=["#2f5a30","#47762f","#6c9438","#96b04a"]; FLOWERS=("#f26a7a","#ffd24a","#fff4ec","#f09ad0","#8fb4ff")
def bloom(M,p,r,col,facing=(0,.6,-.8)):
    d=norm(facing); a=norm(np.cross(d,V(.2,.1,.9))); b=np.cross(d,a); c=X(col)
    face(M,[p+(a*np.cos(q)+b*np.sin(q))*r for q in np.arange(5)*1.2566],d,c,glow=.06,both=True,occ=.1)
    face(M,[p+d*.012+(a*np.cos(q)+b*np.sin(q))*r*.38 for q in np.arange(4)*1.5708],d,X("#ffc838"),glow=.1,occ=.1)

def lantern(M,p,s=1.,glow=.95):
    p=np.asarray(p,float)
    obox(M,p,(.11*s,.14*s,.11*s),X("#ffd27a"),paint=(0,0),glow=glow,shade=False)
    for x in (-1,1):
        for z in (-1,1): obox(M,p+V(x*.115*s,0,z*.115*s),(.018*s,.16*s,.018*s),IRON[0],paint=(0,0))
    obox(M,p+V(0,-.165*s,0),(.14*s,.03*s,.14*s),IRON[0],paint=(0,0))
    for i in range(4):
        a,b=i*np.pi/2+np.pi/4,(i+1)*np.pi/2+np.pi/4; q=[p+V(np.cos(a)*.23*s,.15*s,np.sin(a)*.23*s),p+V(np.cos(b)*.23*s,.15*s,np.sin(b)*.23*s),p+V(0,.3*s,0)]
        face(M,q,norm(np.mean(q,0)-p),IRON[1],both=True)

# ---------------- cottages
def wall_panel(M,o,u,v,n,nu,nv,col,rng,bulge=.05,top=None,paint=(-.32,1.)):
    """plaster from o along u (width) and v (height), pushed out a little and mottled. top(s)->height factor makes gables"""
    o,u,v,n=map(lambda a: np.asarray(a,float),(o,u,v,n))
    G=[[None]*(nv+1) for _ in range(nu+1)]
    for i in range(nu+1):
        for j in range(nv+1):
            s,t=i/nu,j/nv; k=top(s) if top else 1.
            out=bulge*np.sin(np.pi*s)*np.sin(np.pi*min(1,t*.9+.1))+(rng.uniform(-.018,.018) if 0<i<nu and 0<j<nv else 0)
            p=o+u*s+v*t*k+n*out
            c=np.asarray(col)*(1+rng.uniform(-.06,.05))
            c=mix(c,c*V(.80,.78,.74),smooth(.3,0,t)*.8+smooth(.85,1,t)*.35)   # splashed foot, shade under the eaves
            G[i][j]=(p,np.clip(c,0,1))
    for i in range(nu):
        for j in range(nv):
            q=[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]]
            if np.linalg.norm(q[2][0]-q[3][0])<1e-4 and np.linalg.norm(q[1][0]-q[0][0])<1e-4: continue
            face(M,[a for a,_ in q],n,[c for _,c in q],paint)

def roof(M,rng,kind,cols,hx,hz,eave,ridge,sag=.28,pitch_curve=.20):
    """both slopes of a gable roof with a sagging ridge. kind: thatch | shingle"""
    def pt(x,v,side,lift=0.):
        k=1-(x/hx)**2
        yr=ridge-sag*k; ye=eave-.06*k+.10*(x/hx)**6
        y=yr+(ye-yr)*v-pitch_curve*np.sin(np.pi*v)*(1 if kind=="shingle" else -.6)
        n=norm(V(0,hz,side*(ridge-eave)))
        return V(x,y,side*hz*v)+n*lift
    for side in (-1,1):
        n=norm(V(0,hz,side*(ridge-eave)))
        nx=9
        xs=np.linspace(-hx,hx,nx+1)
        # soffit and body
        for i in range(nx):
            q=[pt(xs[i],0,side,-.12),pt(xs[i+1],0,side,-.12),pt(xs[i+1],1,side,-.12),pt(xs[i],1,side,-.12)]
            face(M,q,-n,np.asarray(cols[0])*.55,(-.5,.3))
        if kind=="thatch":
            rows=5
            for r in range(rows):
                v0,v1=max(0,r/rows-.07),(r+1)/rows
                lift=.10+.028*(rows-r)*0+.05
                low=[pt(x,v1+rng.uniform(-.025,.045),side,lift+.07+rng.uniform(-.03,.03)) for x in xs]
                mid=[pt((xs[i]+xs[i+1])/2,v1+rng.uniform(.0,.08),side,lift+.05) for i in range(nx)]
                high=[pt(x,v0,side,lift-.04) for x in xs]
                tone=1-.05*(r%2)
                for i in range(nx):
                    c0=mix(cols[0],cols[1],rng.uniform(.6,1.))*tone; c1=mix(cols[0],cols[1],rng.uniform(.1,.5))*tone
                    face(M,[high[i],high[i+1],low[i+1],low[i]],n,[c0,c0,c1*.92,c1*.92],(-.85,.14))
                    face(M,[low[i],low[i+1],mid[i]],n,[c1*.9,c1*.9,c1*.72],(-.85,.14))
                    under=[pt(xs[i],v1,side,-.1),pt(xs[i+1],v1,side,-.1)]
                    face(M,[low[i],low[i+1],under[1],under[0]],norm(V(0,-.6,side)),np.asarray(cols[0])*(.62 if r==rows-1 else .75),(-.7,.14))
        else:
            rows=7
            for r in range(rows):
                v0,v1=max(0,r/rows-.03),(r+1.12)/rows; v1=min(v1,1.05)
                w=2*hx/11; x=-hx-(w*.5 if r%2 else 0)
                while x<hx-.02:
                    a,b=max(x,-hx),min(x+w*rng.uniform(.92,1.08),hx); x=b if b>a else x+w
                    if b-a<.12: continue
                    c=mix(cols[0],cols[1],rng.random())
                    if rng.random()<(.3 if r>3 else .1): c=mix(c,mix(*MOSS,rng.random()*.6),rng.uniform(.35,.7))
                    q=[pt(a+.012,v0,side,.035),pt(b-.012,v0,side,.035),pt(b-.012,v1+rng.uniform(-.015,.015),side,.11),pt(a+.012,v1+rng.uniform(-.015,.015),side,.11)]
                    face(M,q,n,[c*.82,c*.82,c*1.08,c*1.08],(-.5,.3))
                    if r==rows-1: face(M,[q[3],q[2],pt(b,v1,side,0),pt(a,v1,side,0)],norm(V(0,-.5,side)),c*.6,(-.4,.3))
        # barge boards down both gable ends
        for x in (-hx,hx):
            beam(M,[pt(x*1.015,t,side,.08) for t in np.linspace(0,1.03,5)],.2,DARK[0] if kind=="thatch" else DARK[1],rng)
    # ridge
    xs=np.linspace(-hx-.05,hx+.05,8)
    if kind=="thatch":
        limb(M,[pt(np.clip(x,-hx,hx),0,1,0)*V(0,1,0)+V(x,.14,0) for x in xs],[.2]+[.29]*6+[.2],lambda p,n: mix(cols[0],cols[1],.35+.4*n[1])*(1+.08*np.sin(p[0]*9)),7,cap=True)
        for x in (-hx*.6,0,hx*.6):
            y=pt(x,0,1,0)[1]+.14
            beam(M,[V(x-.18,y-.3,-.36),V(x,y+.33,0),V(x+.18,y-.3,.36)],.05,DARK[0],rng); beam(M,[V(x+.18,y-.3,-.36),V(x,y+.33,0),V(x-.18,y-.3,.36)],.05,DARK[0],rng)
    else:
        beam(M,[pt(np.clip(x,-hx,hx),0,1,0)*V(0,1,0)+V(x,.1,0) for x in xs],.24,cols[0]*.8,rng)
    return pt

def window(M,rng,c,w,h,shutter,flowers=True,normal=V(0,0,-1),shutters=True):
    """c on the wall surface; the wall faces `normal` (axis aligned)"""
    c=np.asarray(c,float); n=np.asarray(normal,float); t=np.cross(V(0,1,0),n)
    def at(a,b,d): return c+t*a+V(0,b,0)+n*d
    face(M,[at(-w,-h,.035),at(w,-h,.035),at(w,h,.035),at(-w,h,.035)],n,[X("#ffc860"),X("#ffc860"),X("#fff0b8"),X("#fff0b8")],glow=.45)
    for pts,th in ((((-w,h),(w,h)),.11),(((-w,-h),(w,-h)),.11),(((-w,-h),(-w,h)),.10),(((w,-h),(w,h)),.10),(((0,-h),(0,h)),.05),(((-w,0),(w,0)),.05)):
        beam(M,[at(pts[0][0],pts[0][1],.07),at(pts[1][0],pts[1][1],.07)],th,WOOD[0],rng)
    if shutters:
        for s in (-1,1):
            x0,x1=s*(w+.06),s*(w+.06+w*.92); d0,d1=.08,.22
            for k in range(3):
                a,b=mix(x0,x1,k/3+.02),mix(x0,x1,(k+1)/3-.02); da,db=mix(d0,d1,k/3),mix(d0,d1,(k+1)/3)
                face(M,[at(a,-h,da),at(b,-h,db),at(b,h,db),at(a,h,da)],n,shutter*(1+rng.uniform(-.1,.1)),(-.45,.2),both=True)
            for y in (-h*.62,h*.62): beam(M,[at(x0,y,d0+.04),at(x1,y,d1+.04)],.055,shutter*.6,rng)
    if flowers:
        obox(M,at(0,-h-.2,.2),np.abs(t)*(w+.08)+V(0,.12,0)+np.abs(n)*.17,WOOD[1],rng=rng)
        for i in range(5):
            x=mix(-w,w,(i+.5)/5); leaves(M,at(x,-h-.04,.24),.32,rng,IVY,2,.05,n)
        col=FLOWERS[rng.integers(len(FLOWERS))]
        for i in range(7): bloom(M,at(rng.uniform(-w,w),-h+rng.uniform(-.08,.12),.36+rng.uniform(-.04,.04)),.055,col if i%3 else "#fff4ec",n+V(0,.6,0))

def door(M,rng,c,w,h,col):
    """round-headed plank door on a wall facing -Z, stone arch and step"""
    c=np.asarray(c,float)
    def arch(a,rr): return V(np.cos(a)*rr,h-w+np.sin(a)*rr,0)
    n=V(0,0,-1); k=6
    for i in range(k):
        x0,x1=mix(-w,w,i/k),mix(-w,w,(i+1)/k); top=lambda x: h-w+np.sqrt(max(0,w*w-x*x))
        tone=col*(1+rng.uniform(-.13,.1))
        face(M,[c+V(x0+.012,0,-.06),c+V(x1-.012,0,-.06),c+V(x1-.012,top(x1),-.06),c+V(x0+.012,top(x0),-.06)],n,[tone*.8,tone*.8,tone,tone],(-.55,.18))
    face(M,[c+V(x,y,-.04) for x,y in [(-w,0),(w,0)]+[(np.cos(a)*w,h-w+np.sin(a)*w) for a in np.linspace(0,np.pi,9)]],n,col*.5)
    for i in range(9): stone(M,c+arch(np.pi*i/8,w+.15)+V(0,0,-.07),(.15,.14,.12),rng,paint=(-.5,1.),out=n)
    for x in (-1,1):
        for j in range(3): stone(M,c+V(x*(w+.15),(h-w)*(j+.3)/3,-.07),(.14,.2,.12),rng,out=n)
    for y in (h*.28,h*.62): obox(M,c+V(-w*.25,y,-.085),(w*.68,.035,.012),IRON[0],paint=(0,0))
    obox(M,c+V(w*.55,h*.46,-.1),(.045,.05,.03),GOLD[1],paint=(0,0),glow=.15)
    stone(M,c+V(0,-.03,-.45),(w+.3,.12,.42),rng,paint=(-.6,1.),jit=.08,yaw=0.)

def footing(M,rng,hx,hz,h=.55,moss=.55):
    obox(M,(0,h*.42,0),(hx-.08,h*.42,hz-.08),STONE[0]*.75,paint=(-.6,1.),skip=((1,-1),))
    for side in range(4):
        L=hx if side<2 else hz; n=int(L*2/.68)
        for row in range(2):
            for i in range(n):
                s=-L+(i+.5+(.3 if row else 0))*2*L/n
                if s>L: continue
                p=V(s,.16+row*.27,(-hz if side==0 else hz)) if side<2 else V((-hx if side==2 else hx),.16+row*.27,s)
                if side==0 and abs(s)<.75: continue
                stone(M,p,(L/n*1.12,.17,.2) if side<2 else (.2,.17,L/n*1.12),rng,moss=moss if row else moss*.4,yaw=0.,jit=.16,out=((0,0,-1),(0,0,1),(-1,0,0),(1,0,0))[side])

def chimney(M,rng,x,z,y0,y1,w=.34):
    obox(M,(x,(y0+y1)/2,z),(w*.82,(y1-y0)/2,w*.82),STONE[0]*.8,paint=(-.7,1.))
    y=y0+.2; row=0
    while y<y1-.1:
        for i,(dx,dz) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
            stone(M,(x+dx*w*.55,y+(.07 if i%2 else -.03),z+dz*w*.55),(w*.62,.2,w*.62),rng,moss=.15,jit=.14,yaw=0.,out=(dx,0,dz))
        y+=.32; row+=1
    obox(M,(x,y1+.04,z),(w*1.2,.07,w*1.2),STONE[1],rng=rng,jit=.05,paint=(-.6,1.))
    rod(M,(x,y1+.08,z),(x,y1+.4,z),.14,.11,X("#a8603c"),7)

def ivy(M,rng,path,n,size=.42):
    pts=spline(path,8); 
    for i in range(n):
        k=rng.integers(len(pts)); p=pts[k]+rng.normal(0,.16,3)*V(1,1,.25)
        leaves(M,p,size*(1.1-.5*k/len(pts)),rng,IVY,1,0,(0,.2,-1),.08,flat=.28)
    for a,b in zip(pts[::2],pts[2::2]): beam(M,[a+V(0,0,.05),b+V(0,0,.05)],.035,DARK[0],rng)

def frame(M,rng,hx,hz,y0,y1,col):
    """the timber skeleton: posts, sill, plate and braces, all a touch crooked"""
    j=lambda: rng.uniform(-.045,.045)
    for x in (-hx,hx):
        for z in (-hz,hz): beam(M,[V(x+j()*.4,y0-.05,z),V(x+j(),(y0+y1)/2,z+j()),V(x+j()*.5,y1+.1,z)],.28,col,rng)
    for y,th in ((y0+.06,.2),(y1,.24)):
        for z in (-hz,hz): beam(M,[V(-hx-.12,y+j(),z),V(-hx*.3,y+j()-.02,z),V(hx*.35,y+j(),z),V(hx+.12,y+j(),z)],th,col,rng)
        for x in (-hx,hx): beam(M,[V(x,y+j(),-hz-.12),V(x,y+j()-.02,0),V(x,y+j(),hz+.12)],th,col,rng)
    for z in (-hz,hz):
        for s in (-1,1):
            beam(M,[V(s*hx*.98,y0+.9,z),V(s*hx*.80+j(),y0+.42,z),V(s*hx*.62,y0+.1,z)],.14,col,rng)
            beam(M,[V(s*.95+j()*.5,y0,z),V(s*.95+j(),(y0+y1)/2,z),V(s*.95,y1,z)],.17,col,rng)
    for x in (-hx,hx):
        beam(M,[V(x,y0,.0),V(x,(y0+y1)/2+j(),j()),V(x,y1,0)],.17,col,rng)
        beam(M,[V(x,y1-.1,-hz*.95),V(x,(y0+y1)/2+.25,-hz*.45),V(x,y0+.1,-.05)],.14,col,rng)

def gables(M,rng,hx,hz,y1,ridge,col,timber):
    for s in (-1,1):
        x=s*hx
        wall_panel(M,(x,y1,-hz*1.0),(0,0,2*hz),(0,ridge-y1,0),(s,0,0),8,3,col,rng,.03,top=lambda t: max(1-abs(2*t-1),.02))
        beam(M,[V(x+s*.04,y1,0),V(x+s*.05,(y1+ridge)/2,rng.uniform(-.04,.04)),V(x+s*.04,ridge-.3,0)],.16,timber,rng)
        for k in (-1,1): beam(M,[V(x+s*.04,y1+.05,k*hz*.55),V(x+s*.05,y1+(ridge-y1)*.36,k*hz*.2),V(x+s*.04,y1+(ridge-y1)*.55,0)],.13,timber,rng)

def cottage(M,rng,kind,roofc,plaster,shutter,doorc,variant):
    hx,hz,y0,y1,ridge=2.45,1.95,.55,3.05,5.25
    footing(M,rng,hx+.08,hz+.08)
    lower=plaster
    if variant==2:   # stone ground floor, plaster above
        ym=1.75
        for side,(o,u,n) in enumerate((((-hx,y0,-hz),(2*hx,0,0),(0,0,-1)),((hx,y0,hz),(-2*hx,0,0),(0,0,1)),((-hx,y0,hz),(0,0,-2*hz),(-1,0,0)),((hx,y0,-hz),(0,0,2*hz),(1,0,0)))):
            o,u,n=V(*o),V(*u),V(*n)
            wall_panel(M,o,u,(0,ym-y0,0),n,6,2,STONE[0]*.95,rng,.02,paint=(-.7,1.))
            L=np.linalg.norm(u); cols=int(L/.72)
            for r in range(2):
                for i in range(cols):
                    s=(i+.5+(.25 if r%2 else -.1))/cols
                    if side==0 and abs(s-.5)<.19: continue
                    if side!=0 and rng.random()<.5: continue
                    stone(M,o+u*s+V(0,.3+r*.55,0)+n*.015,np.abs(u)/L*.34+V(0,.27,0)+np.abs(n)*.09,rng,yaw=0.,jit=.15,moss=.1,out=n)
            beam(M,[o+V(0,ym-y0,0)+n*.06-u*.02,o+u*.5+V(0,ym-y0-.04,0)+n*.08,o+u*1.02+V(0,ym-y0,0)+n*.06],.24,DARK[1],rng)
            wall_panel(M,o+V(0,ym-y0,0),u,(0,y1-ym,0),n,8,2,plaster,rng,.04)
    else:
        for o,u,n in (((-hx,y0,-hz),(2*hx,0,0),(0,0,-1)),((hx,y0,hz),(-2*hx,0,0),(0,0,1)),((-hx,y0,hz),(0,0,-2*hz),(-1,0,0)),((hx,y0,-hz),(0,0,2*hz),(1,0,0))):
            wall_panel(M,o,u,(0,y1-y0,0),n,8,4,lower,rng,.05)
    frame(M,rng,hx,hz,y0,y1,DARK[1] if variant else DARK[0])
    gables(M,rng,hx,hz,y1,ridge,plaster*1.02,DARK[1])
    pt=roof(M,rng,kind,roofc,3.05,2.8,2.72,5.55 if kind=="thatch" else 5.45,.30 if kind=="thatch" else .2)
    for x in (-1.9,-.65,.65,1.9):   # rafter ends under the eaves
        for s in (-1,1): beam(M,[V(x,3.08,s*hz),V(x,2.74,s*(hz+.55))],.13,DARK[0],rng)
    door(M,rng,(0,y0-.12,-hz-.02),.55,1.92,doorc)
    for x in (-1.68,1.68): window(M,rng,(x,1.92,-hz-.03),.40,.46,shutter,flowers=True,shutters=True)
    for s in (-1,1): window(M,rng,(s*(hx+.03),1.95,.85),.36,.42,shutter,flowers=s<0 or variant==1,normal=V(s,0,0))
    window(M,rng,(.0,1.95,hz+.03),.42,.42,shutter,flowers=False,normal=V(0,0,1))
    window(M,rng,(-hx-.06 if variant!=1 else hx+.06,3.72,0),.27,.3,shutter,flowers=False,normal=V(-1 if variant!=1 else 1,0,0),shutters=False)
    # lantern on an iron arm by the door
    beam(M,[V(.86,2.42,-hz),V(.86,2.46,-hz-.42)],.05,IRON[0],rng); beam(M,[V(.86,2.12,-hz-.02),V(.86,2.44,-hz-.34)],.035,IRON[0],rng)
    lantern(M,(.86,2.1,-hz-.4),.95)

def house(M,rng):   # thatch, cream plaster, teal shutters, ivy up the left corner
    cottage(M,rng,"thatch",STRAW,X("#ecd9b0"),X("#4a8a86"),X("#8a5630"),0)
    chimney(M,rng,1.7,.9,3.2,5.75)
    ivy(M,rng,[V(-2.42,.5,-2.1),V(-2.2,1.6,-2.1),V(-2.5,2.6,-2.1),V(-1.7,3.0,-2.12),V(-.9,3.12,-2.12)],60)
def house_b(M,rng):  # mossy terracotta shingles, ochre plaster, a dormer
    cottage(M,rng,"shingle",(X("#8a4c3c"),X("#b06e4e")),X("#e3bd82"),X("#5c7a3e"),X("#4e6a7a"),1)
    chimney(M,rng,-1.55,.75,3.2,5.6)
    # dormer window in the front slope
    wall_panel(M,(-.55,3.55,-2.0),(1.1,0,0),(0,.72,0),(0,0,-1),3,2,X("#e3bd82"),rng,.02)
    for x in (-.55,.55):
        face(M,[V(x,3.55,-2.0),V(x,4.27,-2.0),V(x,4.45,-.9)],V(np.sign(x),0,0),X("#d0aa72"),(-.3,1.))
        beam(M,[V(x,3.52,-2.02),V(x,4.3,-2.02)],.13,DARK[1],rng)
    window(M,rng,(0,3.88,-2.03),.28,.27,X("#5c7a3e"),flowers=False,shutters=False)
    for s in (-1,1):
        q=[V(0,4.85,-2.2),V(s*.82,4.2,-2.22),V(s*.82,4.4,-.7),V(0,5.02,-.55)]
        face(M,q,norm(V(s*.6,.8,0)),[X("#b06e4e"),X("#8a4c3c"),X("#8a4c3c"),X("#b06e4e")],(-.6,.3),both=True)
        beam(M,[V(0,4.86,-2.24),V(s*.86,4.18,-2.26)],.1,DARK[1],rng)
    ivy(M,rng,[V(2.45,.5,-2.1),V(2.3,1.4,-2.12),V(2.5,2.3,-2.1),V(2.2,2.85,-2.12)],30,.4)
def house_c(M,rng):  # stone below, slate-blue shingles, a lean-to woodstore
    cottage(M,rng,"shingle",(X("#4a6470"),X("#76939a")),X("#e9e0c6"),X("#a8503c"),X("#76502e"),2)
    chimney(M,rng,1.75,.7,3.2,5.65,.38)
    for z in (-1.1,1.1): beam(M,[V(3.55,-.05,z),V(3.52,1.0,z),V(3.56,1.95,z)],.17,DARK[1],rng)
    beam(M,[V(3.6,1.95,-1.35),V(3.6,1.92,0),V(3.6,1.95,1.35)],.16,DARK[1],rng)
    for i in range(6):
        z0,z1=-1.45+i*.48,-1.45+(i+1)*.48-.03
        face(M,[V(2.45,2.55,z0),V(2.45,2.55,z1),V(3.85,1.93,z1),V(3.85,1.93,z0)],norm(V(.45,1,0)),mix(WOOD[0],WOOD[1],rng.random()),(-.6,.2),both=True)
    for r,cnt in enumerate((4,3)):
        for i in range(cnt):
            z=(i-(cnt-1)/2)*.42; y=.2+r*.34
            rod(M,(2.6,y,z),(3.4,y+rng.uniform(-.02,.02),z),.19,.18,mix(*WOOD,rng.random()),7)
    ivy(M,rng,[V(-2.45,.5,-2.1),V(-2.3,1.3,-2.14),V(-2.45,2.2,-2.1)],9,.46)

# ---------------- wall and gates
def wall(M,rng):
    """a low fieldstone wall, 5.25 m long, uneven capstones, moss and a trail of ivy"""
    L=2.62
    for row,(y,r,n) in enumerate(((.24,(.42,.33,.34),7),(.70,(.37,.27,.29),8))):
        for i in range(n):
            x=-L+(i+.5)*2*L/n+rng.uniform(-.05,.05)
            stone(M,(x,y+rng.uniform(-.04,.04),rng.uniform(-.04,.04)),np.array(r)*rng.uniform(.9,1.12,3)*V(2*L/n/(2*r[0])*1.12,1,1),rng,moss=.2 if row else .1,yaw=rng.uniform(-.2,.2),jit=.2)
    for i in range(6):
        x=-L+(i+.5)*2*L/6
        stone(M,(x,1.02+rng.uniform(-.03,.09),0),(.52,.14+rng.uniform(0,.06),.4),rng,col=mix(*STONE,rng.uniform(.6,1)),moss=.8 if i%3==1 else .25,yaw=rng.uniform(-.15,.15),jit=.16)
    for k,x0 in enumerate((-1.5,1.1)):
        for i in range(7): leaves(M,(x0+rng.normal(0,.3),1.05-abs(rng.normal(0,.3)),-.36 if k==0 else .36),.34,rng,IVY,1,0,(0,.4,-1 if k==0 else 1),.05,flat=.3)
def gatepost(M,rng):
    """a squared pillar of laid stones with a lantern on its cap"""
    obox(M,(0,.95,0),(.27,.98,.27),STONE[0]*.8,paint=(-.7,1.))
    for r in range(6):
        y=.17+r*.32
        for i in range(4):
            a=i*np.pi/2+(np.pi/4 if r%2 else 0); d=.25 if r%2 else .27
            stone(M,(np.cos(a)*d,y+rng.uniform(-.02,.02),np.sin(a)*d),(.25,.19,.25),rng,moss=.1 if r<4 else .35,yaw=-a,jit=.13)
    obox(M,(0,2.04,0),(.47,.09,.47),STONE[1],jit=.05,rng=rng,paint=(-.6,1.))
    obox(M,(0,2.17,0),(.3,.05,.3),STONE[1]*.9,paint=(-.6,1.))
    lantern(M,(0,2.4,0),1.2)
    leaves(M,(.3,.9,-.34),.4,rng,IVY,9,.14,(.6,.2,-1),.05)
