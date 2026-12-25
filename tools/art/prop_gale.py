"""Galecrest, the climbers' town in Stormcrest: low huts of dry stone under slate roofs shaped like upturned boats, chained down
against the wind with hanging stones, and bright flags everywhere to read the gusts by. y=0 is the ground. Fronts face -Z."""
from prop_salt import *

FAR=0   # set by the stand-in pass
STONEG=(X("#666a78"),X("#b0b0b4")); SLATE=(X("#3f4a62"),X("#7c86a2")); LICH=(X("#c2a04a"),X("#a8bfa4")); IRONG=(X("#2f3036"),X("#6c6e78")); TIMB=(X("#5c4030"),X("#a07448"))
RUST=X("#7a6058"); SUNF=X("#f0b02e"); REDF=X("#cf3f2c"); SKYF=X("#e8ecea"); BLUF=X("#3b78b4"); HEMP=X("#c8ac74"); STP=(-.6,1.); SLP=(-.5,.5); TWO=2*np.pi
seg=lambda n: n if not FAR else max(6,n//2) if FAR==1 else 6
SUPER=2.6      # how square the ovals are

def oval(hx,hz,n,cx=0.,cz=0.,p=SUPER):
    """n points round a rounded oblong, evenly spaced; returns f(i) for any (also broken) i"""
    a=np.linspace(0,TWO,721); c,s=np.cos(a),np.sin(a); P=np.c_[np.sign(c)*np.abs(c)**(2/p)*hx,np.sign(s)*np.abs(s)**(2/p)*hz]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    def f(i):
        t=(i/n%1.)*L[-1]; return V(cx+np.interp(t,L,P[:,0]),0,cz+np.interp(t,L,P[:,1]))
    f.len=L[-1]; return f

def stones(M,rng,at,L,h,course=.4,wide=.7,y0=-.35,lean=.10,gaps=(),top=None,open_=False):
    """a dry wall along the line at(t), t in metres 0..L, returning (point, outward normal). gaps: (t0,t1,y0,y1) left free"""
    if not open_: wide=min(wide,L/TWO*.5)
    rows=max(1,int(round((h-y0)/course))) if FAR<2 else 1; d=(h-y0)/rows
    m=max(2,int(round(L/(1.1 if not FAR else 1.8))))
    inset=.05 if FAR==2 else .035+(wide*1.1*(1.8 if FAR else 1))**2/(8*L/TWO)*(0 if open_ else 1)
    for i in range(m):      # the dark heart of the wall
        a,b=L*i/m,L*(i+1)/m; (p,n),(q,k)=at(a),at(b); c=STONEG[0]*(.42 if FAR<2 else 1.15)
        ha,hb=(top(a),top(b)) if top else (h,h); f=lambda P,N,y: P+V(0,y,0)-N*(lean*max(0,y)/max(h,.1)+(inset if FAR<2 else 0))
        face(M,[f(p,n,y0),f(q,k,y0),f(q,k,hb),f(p,n,ha)],norm(n+k),c,STP)
    if FAR==2: return
    for r in range(rows):
        ya,yb=y0+d*r,y0+d*(r+1); t=-rng.uniform(0,wide*.6) if not open_ else 0.
        while t<L-.05:
            w=wide*rng.uniform(.65,1.45)*(1.25-.35*r/rows)*(1. if not FAR else 1.8); a,b=max(t,0),min(t+w,L); t+=w
            if L-b<.2: b=L; t=L
            mid=(a+b)/2; my=(ya+yb)/2
            if any(g[0]<mid<g[1] and g[2]<my<g[3] for g in gaps): continue
            tp=top(mid) if top else h
            if ya>tp-.08: continue
            yb_=min(yb,tp); (p,n),(q,k)=at(a+.02),at(b-.02); o=rng.uniform(0,.07); nn=norm(n+k); j=lambda: rng.uniform(-.03,.03)
            f=lambda P,N,y,e: P+V(0,y,0)-N*(lean*max(0,y)/max(h,.1))+N*(o+e)
            c=mix(*STONEG,rng.uniform(.1,.95))*rng.uniform(.92,1.06); z=rng.random()
            if z<.13: c=mix(c,LICH[0],rng.uniform(.15,.4))
            elif z<.24: c=mix(c,LICH[1],rng.uniform(.2,.45))
            qd=[f(p,n,ya+.02,0),f(q,k,ya+.02+j(),0),f(q,k,yb_-.015+j(),0),f(p,n,yb_-.015,0)]
            face(M,qd,norm(nn+V(rng.uniform(-.12,.12),rng.uniform(-.05,.2),0)),[c*.80,c*.86,c*1.08,c*1.02],STP)
            if not FAR and o>.03: face(M,[qd[3],qd[2],qd[2]-nn*.1,qd[3]-nn*.1],V(0,1,0),c*1.12,STP)

def around(f,n):
    """turns an oval into the line stones() wants"""
    L=f.len
    def at(t):
        i=t/L*n; p=f(i); d=f(i+.02)-f(i-.02); return p,norm(V(d[2],0,-d[0]))
    return at,L

def chain(M,pts,r=.085,col=None,taut=False):
    """a chain as flat links, one turned against the next"""
    if FAR==2: return
    pts=np.asarray([V(*p) for p in pts]); col=RUST if col is None else col
    if FAR==1:
        for a,b in zip(pts,pts[1:]): rope(M,[a,b],r*.55,RUST*.7)
        return
    seg_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; k=max(2,int(round(seg_[-1]/(r*3.2)))); at=lambda t: V(*[np.interp(t*seg_[-1],seg_,pts[:,i]) for i in range(3)])
    for i in range(k):
        a,b=at(max(0,i-.12)/k),at(min(k,i+1.12)/k); d=norm(b-a); u=norm(np.cross(d,V(.31,.2,.93))); w=np.cross(d,u); s=u*r*(1. if i%2 else .38); c=col*(1.12 if i%2 else .72)
        face(M,[a-s*.8,b-s*.8,b+s*.8,a+s*.8],w,[c*.85,c*.85,c*1.15,c*1.15],(-.3,1.),both=True)

def weight(M,rng,p,r=.2):
    """a round stone in an iron strap; p is where its chain takes hold"""
    p=V(*p); c=mix(*STONEG,.7)
    lump(M,p-V(0,r*.95,0),r,lambda q,d: c*(.95+.3*d[1])*(1.1 if d[0]>0 else .92),rng,1 if not FAR else 0,.10,squash=.95)
    if not FAR:
        for a in (.4,):
            for i in range(8): t0,t1=(np.pi*(i/8)-np.pi*.0 for i in (i,i+1)); s=V(np.cos(a),0,np.sin(a)); rr=r*1.12; face(M,[p-V(0,r*.95,0)+(s*np.cos(t)*1.+V(0,np.sin(t),0))*rr+V(-s[2],0,s[0])*e for t,e in ((t0,-.03),(t1,-.03),(t1,.03),(t0,.03))],norm(s*np.cos((t0+t1)/2)+V(0,np.sin((t0+t1)/2),0)),IRONG[0]*1.3,(-.3,1.))

def keel(M,rng,L,W,eave,rise,rows=5,cx=0.,cz=0.,cell=.62,chains=(-.5,0.,.5),tone=1.,grass=True,prow=.0,hang=.55):
    """the upturned boat: slates in courses over a round hull whose ends draw in and dip; chains over it with stones at the eaves"""
    def half(x): return W*max(.0,1-abs(x/L)**3.4)**.55
    def pt(x,v,side,lift=0.):
        w=half(x); top=eave+rise*(1-.42*abs(x/L)**2.6)+prow*max(0,abs(x/L)-.72)**2*8; a=v*np.pi/2*.97
        z=side*(w*np.sin(a)**.94); y=eave+(top-eave)*np.cos(a)**.82-.10*max(0,v-.8)*2
        return V(cx+x,y,cz+z)+norm(V(.25*x/L,np.cos(a)+.1,side*np.sin(a)))*lift
    rows=rows if not FAR else 3 if FAR==1 else 2; nx=max(4,int(round(2*L/(cell if not FAR else cell*1.8 if FAR==1 else cell*3.2)))); fx=lambda i: L*np.sin((np.clip(i,0,nx)/nx-.5)*np.pi*.965); xs=np.array([fx(i) for i in range(nx+1)])
    tint=[rng.uniform(.9,1.1) for _ in range(nx)]
    for side in (-1,1):
        for r in range(rows):
            v0,v1=max(0,(r-.12)/rows),(r+1)/rows
            for i in range(nx+(r%2 if FAR<2 else 0)):
                o=.5*(r%2) if FAR<2 else 0.; j0,j1=(rng.uniform(-.09,.09) if not FAR else 0. for _ in (0,1)); x0,x1=fx(i-o+(j0 if i else 0)),fx(i+1-o+(j1*0))
                e=rng.uniform(-.015,.03) if not FAR else 0.; am=(v0+v1)/2*np.pi/2; nn=norm(V(.55*(x0+x1)/2/L,np.cos(am)*1.1,side*np.sin(am)))
                c=mix(*SLATE,rng.uniform(.1,.95))*tint[min(i,nx-1)]*tone; z=rng.random()
                if z<.08: c=mix(c,LICH[0],.22)
                elif z<.2: c=mix(c,X("#8a6f8e"),.4)
                q=[pt(x0-.02,v0,side,.02),pt(x1+.02,v0,side,.02),pt(x1-.012,min(1.04,v1+e),side,.085),pt(x0+.012,min(1.04,v1+e),side,.085)]
                face(M,q,nn,[c*.82,c*.82,c*1.10,c*1.10],SLP)
                if not FAR: face(M,[q[3],q[2],q[2]-nn*.07,q[3]-nn*.07],norm(V(0,-.6,side)),c*.5,SLP)
        if FAR<2:       # the thick edge under the last course and the dark beneath it
            for i in range(nx):
                a,b=pt(xs[i],1.02,side,.05),pt(xs[i+1],1.02,side,.05); face(M,[a,b,b+V(0,-.16,-side*.05),a+V(0,-.16,-side*.05)],V(0,-.2,side),[TIMB[0]*1.1,TIMB[0]*1.1,TIMB[0]*.7,TIMB[0]*.7],BOARD)
                face(M,[a+V(0,-.16,-side*.05),b+V(0,-.16,-side*.05),V(b[0],eave+.05,cz),V(a[0],eave+.05,cz)],V(0,-1,0),TIMB[0]*.4,BOARD)
    if not FAR:       # boards under the slates: no daylight through the cracks
        vs=(0,.3,.6,1.); js=range(0,nx,2)
        for side in (-1,1):
            for i in js:
                for v0,v1 in zip(vs,vs[1:]): x0,x1=xs[i],xs[min(nx,i+2)]; am=(v0+v1)/2*np.pi/2; face(M,[pt(x0,v0,side,-.05),pt(x1,v0,side,-.05),pt(x1,v1,side,-.05),pt(x0,v1,side,-.05)],norm(V(0,np.cos(am)*1.1,side*np.sin(am))),SLATE[0]*.45,SLP)
    for s in (-1,1):       # the stem and the stern, boarded
        x=xs[0 if s<0 else -1]; vs=(0,.35,.7,1.02); face(M,[pt(x,v,-1,.05) for v in vs[::-1]]+[pt(x,v,1,.05) for v in vs[1:]],V(s,.1,0),TIMB[0]*.9,BOARD)
    # the keel: one long bent timber, its ends carved up like a prow
    ks=[pt(x,0,1,.06)*V(1,1,0)+V(0,0,cz) for x in xs[::max(1,nx//8)]]; ks[-1]=pt(xs[-1],0,1,.06)*V(1,1,0)+V(0,0,cz)
    ends=[ks[0]+V(-.42,.10+prow*.3,0),ks[0]+V(-.72,.46+prow*.5,0)],[ks[-1]+V(.42,.10+prow*.3,0),ks[-1]+V(.72,.46+prow*.5,0)]
    line=[ends[0][1],ends[0][0],*ks,*ends[1]]; s0=M.paint; M.paint=BOARD
    limb(M,line,[.05,.11]+[.13]*len(ks)+[.11,.05],lambda p,q: mix(*TIMB,.45+.45*q[1]),6 if not FAR else 4 if FAR==1 else 3,cap=not FAR); M.paint=s0
    for t in chains:
        x=t*L; vs=np.linspace(0,1.0,8 if not FAR else 4); P=[pt(x,v,-1,.10) for v in vs[::-1]]+[pt(x,v,1,.10) for v in vs[1:]]
        P=[P[0]+V(0,-hang,-.04)]+P+[P[-1]+V(0,-hang,.04)]
        chain(M,P);
        if FAR<2: weight(M,rng,P[0]); weight(M,rng,P[-1])
    if grass and not FAR:       # storm grass has taken root along the keel and the eaves
        for i in range(int(L*6)):
            x=rng.uniform(-.85,.85)*L; v=.02 if rng.random()<.55 else rng.uniform(.8,1.); p=pt(x,v,rng.choice((-1,1)),.05); h=rng.uniform(.16,.34); s=V(rng.uniform(-1,1),0,rng.uniform(-1,1))*.05; c=mix(X("#8a8a42"),X("#d0bc6a"),rng.random())
            face(M,[p-s,p+s,p+V(.14*h/.3,h,0)],norm(V(-s[2],.8,s[0])),[c*.6,c*.6,c],both=True,sway=np.array([0,0,.05]))
    return pt

def chimney(M,rng,x,z,y0,y1,w=.3):
    """a square stack of stones with a slab laid over it on four pebbles"""
    n=4 if not FAR else 2
    for i in range(n):
        a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n; k=w*(1.12-.18*i/n); obox(M,(x+rng.uniform(-.02,.02),(a+b)/2,z),(k,(b-a)/2-.012,k),mix(*STONEG,rng.uniform(.2,.9)),yaw=rng.uniform(-.06,.06),paint=STP)
    if not FAR:
        for s in (-1,1): obox(M,(x+s*w*.6,y1+.07,z),(.07,.08,w*.7),STONEG[0],paint=STP)
    obox(M,(x,y1+.2,z),(w*1.25,.055,w*1.2),mix(*SLATE,.7),yaw=.1,paint=SLP)

def fr(c,out):
    n=norm(V(out[0],0,out[1])); t=np.cross(V(0,1,0),n); c=V(*c); return lambda a,y,d: c+t*a+V(0,y,0)+n*d, n

def slab_door(M,rng,c,out,w=.5,h=1.75,col=None,hood=True):
    """a low door between two standing stones under a heavy lintel, painted so that it is found in a storm"""
    at,n=fr(c,out); col=SUNF if col is None else col; k=int(round(w*8)) if not FAR else 1
    yaw=np.arctan2(-n[0],-n[2])
    face(M,[at(-w-.06,0,.02),at(w+.06,0,.02),at(w+.06,h+.05,.02),at(-w-.06,h+.05,.02)],n,X("#2a2228"))
    for i in range(k):
        a,b=-w+2*w*i/k,-w+2*w*(i+1)/k; cc=col*rng.uniform(.88,1.1); face(M,[at(a+.01,.03,.08),at(b-.01,.03,.08),at(b-.01,h,.08),at(a+.01,h,.08)],n,[cc*.62,cc*.62,cc,cc],BOARD)
    for s in (-1,1): obox(M,at(s*(w+.2),h*.5-.05,.12),(.17,h*.5+.08,.26),mix(*STONEG,.35+.3*(s>0)),yaw=yaw+s*.05,paint=STP)
    obox(M,at(.03,h+.17,.16),(w+.5,.15,.36),mix(*STONEG,.75),yaw=yaw,roll=.02,paint=STP)
    if hood and FAR<2: obox(M,at(0,h+.37,.26),(w+.62,.05,.52),mix(*SLATE,.75),yaw=yaw,pitch=0.,paint=SLP)
    if FAR: return
    for y in (.35,h-.35): strip(M,at(-w,y,.095),at(w,y,.095),n,.08,IRONG[0]*1.3,(-.3,1.))
    s_=[at(np.cos(i*TWO/6)*.07+w*.62,h*.5+np.sin(i*TWO/6)*.07,.12) for i in range(6)]; face(M,s_,n,IRONG[1],(-.3,1.))

def slit(M,rng,c,out,w=.2,h=.24):
    """a small deep window: one stone sill, one lintel, light behind thick glass, a storm board on a hinge beside it"""
    at,n=fr(c,out); yaw=np.arctan2(-n[0],-n[2])
    face(M,[at(-w,-h,.09),at(w,-h,.09),at(w,h,.09),at(-w,h,.09)],n,[X("#ffb84a"),X("#ffb84a"),X("#ffeaa8"),X("#ffeaa8")],glow=.5)
    for y,k in ((h+.09,1.5),(-h-.07,1.35)): obox(M,at(0,y,.10),(w*k,.075,.12),mix(*STONEG,.8),yaw=yaw,paint=STP)
    if FAR: return
    for s in (-1,1): strip(M,at(s*(w+.03),-h,.12),at(s*(w+.03),h,.12),n,.07,TIMB[0]*1.2)
    strip(M,at(0,-h,.11),at(0,h,.11),n,.035,IRONG[0]); strip(M,at(-w,0,.11),at(w,0,.11),n,.035,IRONG[0])
    face(M,[at(w+.09,-h,.13),at(w+.09+w*1.6,-h,.24),at(w+.09+w*1.6,h,.24),at(w+.09,h,.13)],n,REDF*.95,BOARD,both=True)

def pennon(M,rng,p,L,H,col,col2=None,d=(1,0,.15),droop=.18,tails=True,n=5):
    """a flag flying from its pole at p, two colours, the tail cut like a swallow's"""
    if FAR==2: n=1
    p=V(*p); d=norm(V(*d)); s=norm(np.cross(d,V(0,1,0))); n=n if FAR<1 else min(n,2); col2=col*.8 if col2 is None else col2
    f=lambda t,y: p+d*L*t+V(0,y*H*(1-.35*t)-droop*L*t*t,0)+s*np.sin(t*5.5)*.13*L*min(1,t*2)
    for i in range(n):
        a,b=i/n,(i+1)/n; wv=np.array([a,b,b,a])**1.3*.34*min(L,2.)/1.6; last=tails and i==n-1 and not FAR
        for y0,y1,c in ((-.5,0,col2),(0,.5,col)):
            q=[f(a,y0),f(b+(.0 if not last else .12 if y0<0 else -.12),y0),f(b+(.0 if not last else -.12 if y0<0 else .12),y1),f(a,y1)]
            shade=1+.13*np.cos(a*5.5); face(M,q,norm(s+V(0,.15,0)),[c*shade,c*(1+.13*np.cos(b*5.5)),c*(1+.13*np.cos(b*5.5)),c*shade],CL,both=True,sway=wv)

def mast(M,rng,p,h,r=.09,lean=(0,0)):
    p=V(*p); s0=M.paint; M.paint=BOARD
    limb(M,[p+V(0,-.4,0),p+V(lean[0]*.4,h*.5,lean[1]*.4),p+V(lean[0],h,lean[1])],[r*1.25,r,r*.55],lambda q,n: mix(*TIMB,.5+.35*n[0]),6 if not FAR else 3,cap=not FAR); M.paint=s0
    if not FAR:
        for y in (.9,1.0,h*.55): rod(M,p+V(lean[0]*y/h*.8,y,0),p+V(lean[0]*y/h*.8,y+.07,0),r*1.35,r*1.35,HEMP,6,paint=BOARD,cap=False)
        lump(M,p+V(lean[0],h+.06,lean[1]),.09,lambda q,d: SUNF*(1+.2*d[1]),rng,0,0)
    return p+V(lean[0],h,lean[1])

def storm_lamp(M,p,s=1.):
    """a fat amber lantern in an iron cage"""
    p=V(*p); k=6 if not FAR else 4; prof=((-.2,.62),(-.08,1.),(.1,1.),(.2,.7))
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(k):
            a,b=i*TWO/k,(i+1)*TWO/k; R=.15*s; face(M,[p+V(np.cos(t)*R*r,y*s,np.sin(t)*R*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos((a+b)/2),(r0-r1)*.7,np.sin((a+b)/2))),X("#ffbe52") if y0<.05 else X("#ffe49a"),glow=.7)
    rod(M,p+V(0,.2*s,0),p+V(0,.33*s,0),.15*s,.04*s,IRONG[0]*1.2,k); rod(M,p-V(0,.26*s,0),p-V(0,.2*s,0),.11*s,.11*s,IRONG[0]*1.2,k)
    if FAR: return
    for i in range(0,k): a=i*TWO/k; rope(M,[p+V(np.cos(a)*.17*s*q,y*s,np.sin(a)*.17*s*q) for y,q in ((-.22,.7),(-.08,1.02),(.1,1.02),(.22,.75))],.012*s,IRONG[0])

def coil(M,rng,c,r,col=None,n=3,flat=True,k=9):
    """a coil of rope lying down or hung on a peg (then it faces -Z)"""
    c=V(*c); col=HEMP if col is None else col; k=k if not FAR else 5
    for j in range(n if FAR<1 else 1):
        R=r*(1-.13*j if flat else 1-.10*j); y=.05+.055*j
        pts=[c+(V(np.cos(t)*R,y,np.sin(t)*R) if flat else V(np.sin(t)*R*.72,-R+np.cos(t)*R*1.15,-.05-.05*j)) for t in np.linspace(0,TWO,k+1)]
        for a,b in zip(pts,pts[1:]): rod(M,a,b,.04,.04,col*(.88+.2*((j+int(a[0]*20))%2)),4,paint=BOARD,cap=False)

# ---------------- huts
def hut(M,rng,L,W,eave,rise,gaps=(),cx=0.,cz=0.,**k):
    """walls and roof of one oval house, L and W the half sizes of the roof"""
    f=oval(L*.86,W*.84,36,cx,cz); at,P=around(f,36); stones(M,rng,at,P,eave+.12,gaps=gaps); return keel(M,rng,L,W,eave,rise,cx=cx,cz=cz,**k),f

def gale_house_a(M,rng):
    """one room, half sunk into the hill's back, with a windbreak beside the door"""
    pt,f=hut(M,rng,3.0,2.25,1.75,1.75)
    slab_door(M,rng,(-.4,0,-1.92),(0,-1)); slit(M,rng,(1.15,1.05,-1.83),(.12,-1)); slit(M,rng,(-1.55,1.05,1.75),(-.15,1)); slit(M,rng,(.9,1.05,1.82),(.05,1)); slit(M,rng,(2.5,1.05,.3),(1,.05)); slit(M,rng,(-2.5,1.05,.2),(-1,.05))
    chimney(M,rng,1.55,.75,2.4,3.75)
    line=lambda t: (V(-1.35-.05*t,0,-2.0-t),V(1,0,0)); stones(M,rng,line,1.35,1.25,y0=-.3,lean=.05,top=lambda t: 1.35-.35*t,open_=True); line2=lambda t: (V(-1.75-.05*(1.35-t),0,-2.0-1.35+t),V(-1,0,0)); stones(M,rng,line2,1.35,1.25,y0=-.3,lean=.05,top=lambda t: 1.35-.35*(1.35-t),open_=True)
    for i in range(3): obox(M,(-1.6,1.32-.155*i,-2.25-.45*i),(.3,.07,.27),mix(*STONEG,.8-.2*(i%2)),yaw=rng.uniform(-.1,.1),paint=STP)
    obox(M,(-1.6,.4,-3.36),(.25,.62,.06),mix(*STONEG,.5),paint=STP)
    top=mast(M,rng,(2.55,0,-1.7),4.3,.075,(.12,0)); pennon(M,rng,top+V(0,-.35,0),1.5,.55,REDF,SKYF)
    storm_lamp(M,(.42,1.5,-2.38),1.); chain(M,[(.42,1.85,-2.38),(.42,2.0,-2.38)],.05)
    if not FAR: coil(M,rng,(1.75,1.5,-1.98),.26,flat=False,n=2); obox(M,(1.75,1.5,-1.9),(.03,.03,.12),TIMB[0],paint=BOARD); barrel_(M,rng,(.95,0,-2.35),.75)

def gale_house_b(M,rng):
    """the long house: a low wing let into its front for the door, ropes and harness on the wall"""
    pt,f=hut(M,rng,4.4,2.45,1.9,1.95,chains=(-.62,-.22,.22,.62),prow=.5)
    # a short turned hull over the entrance
    with turned(M,np.pi/2,(-1.3,0,-2.05)):
        stones(M,rng,*around(oval(1.25,1.0,20),20),1.75,gaps=()); keel(M,rng,1.75,1.35,1.72,1.05,rows=4,chains=(.42,),grass=False,cell=.5,hang=.35)
    slab_door(M,rng,(-1.3,0,-3.32),(0,-1),.52,1.7,REDF); storm_lamp(M,(-.28,1.35,-3.5),1.); chain(M,[(-.28,1.7,-3.5),(-.28,1.95,-3.35)],.05)
    for x in (.9,2.4): slit(M,rng,(x,1.12,-2.08+.1*(x>2)),(.03*x,-1),.24,.25)
    for x in (-2.5,0,2.5): slit(M,rng,(x,1.12,2.03),(0,1))
    for x,s in ((-3.78,-1),(3.78,1)): slit(M,rng,(x,1.12,.2),(s,0))
    chimney(M,rng,2.6,.6,2.7,4.15)
    top=mast(M,rng,(3.9,0,-2.1),5.4,.085,(.15,.1)); pennon(M,rng,top+V(0,-.4,0),1.9,.65,SUNF,BLUF); pennon(M,rng,top+V(-.03,-1.3,-.02),1.2,.42,REDF,SUNF)
    if not FAR:
        beam(M,[V(.4,1.72,-2.25),V(3.0,1.70,-2.2)],.09,TIMB[0],rng)
        for i,x in enumerate((.62,1.55,1.9,2.95)): coil(M,rng,(x,1.7,-2.25),.24+.03*(i%2),HEMP if i%2 else X("#b07a4a"),2,False)
        obox(M,(1.7,.36,-2.6),(.85,.05,.2),mix(*TIMB,.8),paint=BOARD)
        for x in (1.05,2.35): obox(M,(x,.16,-2.6),(.1,.17,.16),STONEG[1],paint=STP)

def gale_house_c(M,rng):
    """a hut leaning on a round watch tower whose cap is chained like the rest"""
    pt,f=hut(M,rng,2.9,2.1,1.75,1.6,cx=1.05,cz=.35,chains=(-.1,.5))
    f=oval(1.55,1.55,24,-1.75,.1,2.); stones(M,rng,*around(f,24),3.9,lean=.22)
    n=seg(12); tip=V(-1.75,5.5,.1)
    for r in range(3 if not FAR else 1):
        for i in range(n):
            a,b=i*TWO/n,(i+1)*TWO/n; k=3 if not FAR else 1; v0,v1=max(0,(r-.1)/k),(r+1)/k; R=2.0; P=lambda t,v,l: V(-1.75+np.cos(t)*R*v,5.5-1.75*v**.8+l,.1+np.sin(t)*R*v); c=mix(*SLATE,rng.uniform(.1,.95))
            c=mix(c,LICH[0],.22) if rng.random()<.08 else c; m=(a+b)/2; q=[P(a,v0,0),P(b,v0,0),P(b,v1,.07),P(a,v1,.07)]; nn=norm(V(np.cos(m),1.1,np.sin(m)))
            face(M,q,nn,[c*.82,c*.82,c*1.1,c*1.1],SLP); face(M,[q[3],q[2],q[2]-V(0,.12,0),q[3]-V(0,.12,0)],V(np.cos(m),-.3,np.sin(m)),c*.5,SLP)
    for i in range(3):
        a=.55+i*TWO/3; P=[V(-1.75+np.cos(a)*r,y,.1+np.sin(a)*r) for r,y in ((.15,5.5),(.8,4.75),(1.4,4.25),(2.0,3.85),(2.04,3.3))]; chain(M,P); weight(M,rng,P[-1],.19) if FAR<2 else None
    top=mast(M,rng,(-1.75,5.2,.1),2.3,.07); pennon(M,rng,top+V(0,-.3,0),1.7,.6,BLUF,SUNF)
    slab_door(M,rng,(1.0,0,-1.45),(0,-1),.5,1.7,BLUF); slit(M,rng,(2.35,1.05,-1.33),(.15,-1)); slit(M,rng,(1.6,1.05,2.12),(0,1)); slit(M,rng,(3.5,1.05,.4),(1,0))
    for y,a in ((1.3,-1.7),(2.95,-1.35),(2.95,-3.0),(2.95,1.6),(1.6,2.4)): slit(M,rng,(-1.75+np.cos(a)*(1.52-.05*y),y,.1+np.sin(a)*(1.52-.05*y)),(np.cos(a),np.sin(a)),.17,.26)
    storm_lamp(M,(.1,1.5,-1.95),1.); chain(M,[(.1,1.85,-1.95),(.15,2.05,-1.75)],.05)
    if not FAR:       # rungs up the tower
        for i in range(9): y=.5+i*.36; a=-2.25; p=V(-1.75+np.cos(a)*(1.62-.05*y),y,.1+np.sin(a)*(1.62-.05*y)); t=V(-np.sin(a),0,np.cos(a))*.2; rod(M,p-t,p+t,.028,.028,IRONG[1],4)

def prow_head(M,rng,p,s,scale=1.):
    """a carved beast's head at the end of the hall's keel, looking along s*x"""
    p=V(*p); c=lambda q,n: mix(*TIMB,.55+.4*n[1]); s0=M.paint; M.paint=BOARD; k=scale
    limb(M,[p,p+V(s*.55,.55,0)*k,p+V(s*.75,1.25,0)*k,p+V(s*1.2,1.62,0)*k,p+V(s*1.75,1.5,0)*k],[.2*k,.22*k,.2*k,.23*k,.07*k],c,7 if not FAR else 4,cap=True)
    for q in (-1,1): limb(M,[p+V(s*1.05,1.75,q*.12)*k,p+V(s*.7,2.05,q*.26)*k,p+V(s*.25,2.05,q*.34)*k],[.075*k,.06*k,.015*k],lambda a,n: SUNF*.95,4 if not FAR else 3,cap=False)
    M.paint=s0
    if not FAR:
        for q in (-1,1): lump(M,p+V(s*1.3,1.68,q*.19)*k,.055*k,lambda a,d: X("#ffd46a"),rng,0,0,glow=.5)
        for i in range(4): pennon(M,rng,p+V(s*(.52-.0*i),.75+.28*i,0)*k,.5*k,.16*k,(REDF,SUNF)[i%2],d=(-s,0,.3),n=2,tails=False)

def gale_hall(M,rng):
    """the climbers' hall: the greatest upturned hull of them all, carved heads on its keel, two masts, ropes for anyone who goes up"""
    pt,f=hut(M,rng,6.6,3.9,2.55,2.9,rows=6,cell=.75,chains=(-.66,-.33,0,.33,.66),prow=.6,hang=.8)
    for s in (-1,1): prow_head(M,rng,(s*6.55,4.35,0),s,1.15)
    # the porch: four posts of driftwood and a hull of its own
    with turned(M,np.pi/2,(0,0,-3.5)):
        keel(M,rng,2.2,1.9,2.45,1.35,rows=4,chains=(.3,),grass=False,cell=.55,hang=.4)
    for x in (-1.55,1.55):
        for z in (-5.05,-3.7): obox(M,(x,.3,z),(.26,.42,.26),mix(*STONEG,.6),yaw=.1,paint=STP); beam(M,[V(x,.6,z),V(x*1.02,1.6,z),V(x,2.5,z)],.24,mix(*TIMB,.5),rng)
        beam(M,[V(x,2.45,-5.4),V(x,2.5,-3.2)],.2,mix(*TIMB,.35),rng); storm_lamp(M,(x,1.85,-5.35),1.25); chain(M,[(x,2.25,-5.35),(x,2.42,-5.3)],.05)
    slab_door(M,rng,(0,0,-3.32),(0,-1),.95,2.05,REDF,False)
    for x in (-4.2,-2.7,2.7,4.2): slit(M,rng,(x,1.45,-3.2+.06*(abs(x)-2.7)),(.05*x,-1),.3,.34)
    for x in (-3.9,-1.3,1.3,3.9): slit(M,rng,(x,1.45,3.2),(0,1),.28,.32)
    for s in (-1,1): slit(M,rng,(s*5.63,1.45,.0),(s,0),.3,.34)
    chimney(M,rng,-2.9,1.2,4.0,6.3,.42)
    for x,cols in ((-4.9,(SUNF,REDF)),(4.9,(REDF,SKYF))):
        top=mast(M,rng,(x,0,-4.2),8.2,.12,(.2,.1)); pennon(M,rng,top+V(0,-.5,0),2.8,.95,*cols); pennon(M,rng,top+V(-.03,-1.8,0),1.7,.6,BLUF,SKYF)
        for dx,dz in ((-1.6,-1.0),(1.4,-1.1),(0,1.2)):
            if FAR<2: rope(M,[top+V(-.05,-2.4,0),(x+dx,0,-4.2+dz)],.022)
    if not FAR:
        for x in (-3.45,3.45):
            beam(M,[V(x-.55,2.05,-3.48),V(x+.55,2.05,-3.48)],.09,TIMB[0],rng)
            for i in range(3): coil(M,rng,(x-.38+.38*i,2.03,-3.55),.3,(HEMP,X("#b07a4a"),X("#d8c49a"))[i],2,False)
        for x in (-2.6,2.6): obox(M,(x,.4,-4.1),(.75,.06,.22),mix(*TIMB,.8),paint=BOARD); [obox(M,(x+s*.55,.18,-4.1),(.11,.18,.18),STONEG[1],paint=STP) for s in (-1,1)]

# ---------------- walls and ways
def gale_wall(M,rng):
    """4 m of windbreak, 1.5 m high, with standing slabs along the top; joins end to end"""
    for s in (-1,1): stones(M,rng,lambda t: (V((-2+t)*-s,0,s*.42),V(0,0,s)),4.,1.3,course=.42,wide=.75,lean=.10,open_=True)
    for s in (-1,1): face(M,[V(s*2,-.35,-.42),V(s*2,-.35,.42),V(s*2,1.32,.33),V(s*2,1.32,-.33)],V(s,0,0),mix(*STONEG,.4),STP)
    if FAR<2:
        x=-2.
        while x<1.95:
            w=min(rng.uniform(.2,.42),2-x)
            if 2-(x+w)<.12: w=2-x
            h=rng.uniform(.16,.27); c=mix(*STONEG,rng.uniform(.3,1.)); c=mix(c,LICH[0],.4) if rng.random()<.2 else c; obox(M,(x+w/2,1.26+h,0),(w/2-.012,h,.36),c,roll=rng.uniform(-.07,.07),paint=STP); x+=w
    else: face(M,[V(-2,1.6,-.36),V(2,1.6,-.36),V(2,1.6,.36),V(-2,1.6,.36)],V(0,1,0),STONEG[1],STP); [face(M,[V(-2,1.2,s*.36),V(2,1.2,s*.36),V(2,1.6,s*.36),V(-2,1.6,s*.36)],V(0,0,s),STONEG[1]*.9,STP) for s in (-1,1)]

def gale_gate(M,rng):
    """two squat towers of stone, a barred leaf standing open, its chain on the hook, and a beam of flags above; clear width 3.4 m"""
    for s in (-1,1):
        f=oval(.95,.95,16,s*2.65,0,3.2); stones(M,rng,*around(f,16),2.9,lean=.14,course=.44)
        obox(M,(s*2.65,3.0,0),(1.02,.1,1.0),mix(*SLATE,.75),yaw=.05*s,paint=SLP); obox(M,(s*2.65,3.2,0),(.72,.1,.7),mix(*SLATE,.5),yaw=-.08*s,paint=SLP)
        beam(M,[V(s*2.5,3.2,0),V(s*2.35,4.1,0),V(s*2.3,4.6,0)],.2,mix(*TIMB,.5),rng); storm_lamp(M,(s*1.55,2.35,-.75),1.1); chain(M,[(s*1.55,2.7,-.75),(s*1.75,2.95,-.7)],.05)
    beam(M,[V(-2.9,4.3,0),V(0,4.5,0),V(2.9,4.3,0)],.22,mix(*TIMB,.6),rng); chain(M,[(-2.6,3.4,-.6),(-1.9,4.2,-.2),(-1.7,4.55,0),(-1.8,4.2,.25),(-2.6,3.4,.6)]); chain(M,[(2.6,3.4,-.6),(1.9,4.2,-.2),(1.7,4.55,0),(1.8,4.2,.25),(2.6,3.4,.6)])
    for i,x in enumerate((-1.5,-.9,-.3,.3,.9,1.5)): pennon(M,rng,(x,4.26,-.05),.95,.36,(REDF,SUNF,SKYF,BLUF)[i%4],d=(.12,-1,-.1),droop=0,n=3)
    # the leaf, swung back against the left tower
    with turned(M,1.25,(-1.72,0,.75)):
        for y in (.35,1.15,1.95): beam(M,[V(0,y,0),V(1.9,y,0)],.12,mix(*TIMB,.6),rng)
        for i in range(6): x=.12+i*.335; beam(M,[V(x,.15,.06),V(x,2.15+.08*(i%2),.06)],.15,mix(*TIMB,rng.uniform(.3,.9)),rng)
        beam(M,[V(.1,.35,-.05),V(1.85,1.95,-.05)],.1,TIMB[0],rng)
    chain(M,[(1.72,1.3,-.55),(1.68,.75,-.65),(1.75,.35,-.75),(1.9,.12,-.95)],.08)

def gale_mast(M,rng):
    """a tall mast on a cairn, three long streamers to read the wind by"""
    for i in range(9 if not FAR else 5): a=i*2.4; r=.75-.07*i; lump(M,(np.cos(a)*r*.62,.12+.07*i,np.sin(a)*r*.62),.36-.018*i,lambda p,d: mix(*STONEG,.45+.35*d[1]+.1*np.sin(i*3.1)),rng,0,.18,squash=.75)
    top=mast(M,rng,(0,0,0),7.4,.12,(.22,0))
    for i,(c,c2,L,H) in enumerate(((REDF,SUNF,2.6,.8),(SKYF,BLUF,2.0,.6),(SUNF,SUNF*.85,1.5,.45))): pennon(M,rng,top+V(-.03*i,-.45-1.0*i,0),L,H,c,c2,d=(1,0,.12+.1*i),n=6)
    for a in (.6,2.7,4.8):
        if FAR<2: rope(M,[top+V(-.05,-2.9,0),(np.cos(a)*2.0,.1,np.sin(a)*2.0)],.022)
        lump(M,(np.cos(a)*2.0,.08,np.sin(a)*2.0),.2,lambda p,d: mix(*STONEG,.5+.3*d[1]),rng,0,.15,squash=.8)

def gale_line(M,rng):
    """8 m of rope between two leaning poles, small flags all along it"""
    for s in (-1,1):
        s0=M.paint; M.paint=BOARD; limb(M,[V(s*4.0,-.4,0),V(s*4.1,1.6,0),V(s*4.0,3.4,0)],[.09,.075,.05],lambda q,n: mix(*TIMB,.5+.35*n[0]),5 if not FAR else 3); M.paint=s0
        for i in range(3): lump(M,(s*4.0+np.cos(i*2.1)*.2,.06,np.sin(i*2.1)*.2),.19,lambda p,d: mix(*STONEG,.5+.3*d[1]),rng,0,.15,squash=.8)
    y=lambda x: 3.3-.75*(1-(x/4)**2); xs=np.linspace(-4,4,11); rope(M,[(x,y(x),0) for x in xs],.022)
    for i in range(12 if FAR<2 else 6):
        x=-3.6+7.2*i/(11 if FAR<2 else 5); c=(REDF,SUNF,SKYF,BLUF,SUNF)[i%5]; q=[V(x-.19,y(x-.19),0),V(x+.19,y(x+.19),0),V(x+.17,y(x)-.42,.1),V(x,y(x)-.56,.14),V(x-.17,y(x)-.42,.1)]
        face(M,q,NF,[c*.9,c*.9,c,c*1.1,c],CL,both=True,sway=np.array([0,0,.12,.17,.12]))

def gale_lamp(M,rng):
    """a waymark: stones piled waist high about a post, a storm lantern on its arm"""
    for i in range(6): obox(M,(rng.uniform(-.03,.03),.1+i*.19,rng.uniform(-.03,.03)),(.34-.032*i,.09,.32-.03*i),mix(*STONEG,rng.uniform(.2,.95)),yaw=rng.uniform(-.4,.4),paint=STP)
    s0=M.paint; M.paint=BOARD; limb(M,[V(0,.9,0),V(.02,1.8,.02),V(0,2.5,0)],[.09,.08,.06],lambda q,n: mix(*TIMB,.5+.35*n[0]),6 if not FAR else 3); M.paint=s0
    beam(M,[V(0,2.32,.1),V(0,2.38,-.55)],.08,TIMB[0],rng); chain(M,[(0,2.34,-.5),(0,2.1,-.5)],.05); storm_lamp(M,(0,1.8,-.5),1.35); pennon(M,rng,(.03,2.42,0),.62,.24,REDF,SUNF,n=3)

# ---------------- trades
def wheel_(M,rng,c,r,spokes=8,ax=0):
    """a spoked wheel standing across the z axis"""
    c=V(*c); k=spokes if not FAR else 6; pts=[c+V(0,np.sin(a)*r,np.cos(a)*r) for a in np.linspace(0,TWO,k*2+1 if not FAR else k+1)]
    for a,b in zip(pts,pts[1:]): beam(M,[a,b],.09,mix(*TIMB,.7),rng)
    for i in range(k): beam(M,[c,c+V(0,np.sin(i*TWO/k)*r,np.cos(i*TWO/k)*r)],.055,mix(*TIMB,.5),rng)
    rod(M,c-V(.12,0,0),c+V(.12,0,0),.09,.09,IRONG[1],8)

def gale_ropes(M,rng):
    """the rope walk: a wheel at one end, three strands twisting towards a sledge at the other, finished coils beside it"""
    for z in (-.35,.35): beam(M,[V(-2.7,0,z*1.7),V(-2.6,1.05,z*.5)],.11,mix(*TIMB,.5),rng)
    wheel_(M,rng,(-2.6,1.0,0),.62); obox(M,(-2.42,1.0,0),(.05,.34,.34),TIMB[1],paint=BOARD)
    for i in range(3):
        a=i*TWO/3+.5; p=V(-2.36,1.0+np.sin(a)*.24,np.cos(a)*.24); rope(M,[p,mix(p,V(.9,.86,0),.5)+V(0,-.08,0),V(.9,.86,0)],.026)
    rod(M,(.9,.86,0),(2.2,.85,0),.06,.06,HEMP,5,paint=BOARD,cap=False); lump(M,(.9,.86,0),.12,lambda p,d: TIMB[1]*(1+.2*d[1]),rng,0,0)
    for z in (-.4,.4): beam(M,[V(1.8,.08,z),V(2.95,.08,z)],.12,TIMB[0],rng)
    beam(M,[V(2.25,.1,0),V(2.2,1.15,0)],.16,mix(*TIMB,.6),rng); obox(M,(2.4,.18,0),(.45,.05,.42),mix(*TIMB,.7),paint=BOARD); lump(M,(2.6,.38,0),.24,lambda p,d: mix(*STONEG,.5+.3*d[1]),rng,0,.12)
    for x in (-1.0,.35): beam(M,[V(x,0,0),V(x,.72,0)],.09,TIMB[0],rng); beam(M,[V(x,.72,-.24),V(x,.72,.24)],.07,TIMB[1],rng)
    for c,r,k in (((-1.4,0,1.0),.42,3),((-.45,0,1.1),.36,3),((-.95,.17,1.05),.33,2),((.6,0,1.0),.4,2)): coil(M,rng,c,r,(HEMP,X("#b07a4a"))[k%2],k)

def saddle(M,rng,c,col,yaw=0.):
    """a riding saddle over a bar: seat, flaps, a high back against the wind"""
    with turned(M,yaw,c):
        n=5 if not FAR else 3
        for i in range(n):
            a,b=-1.25+2.5*i/n,-1.25+2.5*(i+1)/n; f=lambda t,x: V(x,np.cos(t)*.24-.08*max(0,abs(t)-.8),np.sin(t)*.3+np.sign(t)*.0); face(M,[f(a,-.3),f(b,-.3),f(b,.3),f(a,.3)],V(0,np.cos((a+b)/2),np.sin((a+b)/2)),[col*.85,col*.85,col*1.1,col*1.1],CL)
        for s in (-1,1): face(M,[V(-.22,-.0,s*.295),V(.2,-.0,s*.295),V(.16,-.42,s*.33),V(-.16,-.42,s*.33)],V(0,.1,s),col*.8,CL,both=True)
        for x,h in ((-.3,.2),(.3,.32)): face(M,[V(x,.16,-.2),V(x+np.sign(x)*.05,.24+h,-.13),V(x+np.sign(x)*.05,.24+h,.13),V(x,.16,.2)],V(np.sign(x),.3,0),col*1.15,CL,both=True)
        if not FAR: [rod(M,(0,-.42,s*.33),(0,-.62,s*.33),.055,.055,IRONG[1],5,cap=False) for s in (-1,1)]

def gale_saddles(M,rng):
    """the saddler's rack under a lean slate"""
    for x in (-1.3,1.3):
        for z,h in ((-.5,1.95),(.5,2.35)): beam(M,[V(x,0,z),V(x,h,z)],.13,mix(*TIMB,.5),rng)
    n=5 if not FAR else 2
    for i in range(n):
        a,b=-1.6+3.2*i/n,-1.6+3.2*(i+1)/n
        for v0,v1,l in ((0,.55,0),(.48,1.,.05)): c=mix(*SLATE,rng.uniform(.15,.95)); face(M,[V(a+.01,2.5-.55*v0+l,.8-1.75*v0),V(b-.01,2.5-.55*v0+l,.8-1.75*v0),V(b-.01,2.5-.55*v1+l,.8-1.75*v1),V(a+.01,2.5-.55*v1+l,.8-1.75*v1)],V(0,1,-.3),[c*.85,c*.85,c*1.1,c*1.1],SLP,both=True)
    face(M,[V(-1.6,1.99,-.96),V(1.6,1.99,-.96),V(1.6,1.88,-.95),V(-1.6,1.88,-.95)],NF,TIMB[0],BOARD)
    beam(M,[V(-1.4,1.0,-.35),V(1.4,1.0,-.35)],.13,mix(*TIMB,.7),rng); beam(M,[V(-1.4,1.55,.45),V(1.4,1.55,.45)],.1,mix(*TIMB,.6),rng)
    for x,c in ((-.85,X("#9a4a2c")),(0,X("#5a3a2c")),(.85,X("#b87a3a"))): saddle(M,rng,(x,1.0,-.35),c,np.pi/2*0+rng.uniform(-.08,.08))
    if not FAR:
        for i,x in enumerate((-1.0,-.45,.15,.7,1.1)): coil(M,rng,(x,1.52,.36),.22,(X("#7a4a30"),HEMP,X("#9a4a2c"))[i%3],1,False,7)
        stump_=[V(np.cos(i*TWO/7)*.24+1.75,0,np.sin(i*TWO/7)*.24-.5) for i in range(7)]; [face(M,[stump_[i],stump_[(i+1)%7],stump_[(i+1)%7]+V(0,.45,0),stump_[i]+V(0,.45,0)],norm(stump_[i]+stump_[(i+1)%7]-2*V(1.75,0,-.5)),TIMB[0]*1.1,BOARD) for i in range(7)]; face(M,[p+V(0,.45,0) for p in stump_],V(0,1,0),TIMB[1]*1.15,BOARD)

def gale_hoist(M,rng):
    """the cliff hoist: a braced arm that looks out over the edge (towards -Z), a wheel to wind it, a basket big enough for two"""
    for x in (-.55,.55): beam(M,[V(x,-.3,.9),V(x*.6,2.6,.15)],.17,mix(*TIMB,.5),rng); beam(M,[V(x,-.3,-.75),V(x*.6,2.6,.0)],.17,mix(*TIMB,.4),rng); beam(M,[V(x*1.05,.75,.7),V(x*1.05,.75,-.65)],.11,TIMB[0],rng)
    beam(M,[V(0,2.35,1.5),V(0,2.75,0),V(0,3.45,-2.6)],.2,mix(*TIMB,.65),rng); beam(M,[V(0,1.3,-.3),V(0,2.95,-1.3)],.13,TIMB[0],rng)
    rod(M,(-.12,3.42,-2.5),(.12,3.42,-2.5),.2,.2,IRONG[1],8); wheel_(M,rng,(.62,1.05,.35),.52,6); rod(M,(-.6,1.05,.35),(.62,1.05,.35),.13,.13,HEMP,7,paint=BOARD)
    rope(M,[(0,1.18,.35),(0,2.75,.6),(0,3.6,-2.45)],.026); chain(M,[(0,3.25,-2.62),(0,1.75,-2.62)],.08)
    for a in range(4): rope(M,[(0,1.78,-2.62),(np.cos(a*np.pi/2+.78)*.52,.95,-2.62+np.sin(a*np.pi/2+.78)*.52)],.02)
    basket_(M,rng,(0,.2,-2.62),.62,.75); weight(M,rng,(0,2.3,1.42),.3); pennon(M,rng,(0,3.6,-2.5),.8,.3,SUNF,REDF,n=3)

def gale_hearth(M,rng):
    """the cook's fire: a horseshoe of stones against the wind, a black pot on a chain, a flat stone for the bread"""
    f=oval(1.25,1.15,18,0,.1,2.); at,L=around(f,18); stones(M,rng,at,L*.66,.95,course=.34,wide=.5,y0=-.2,lean=.06); g=oval(.92,.82,18,0,.1,2.); a2,L2=around(g,18)
    stones(M,rng,lambda t: (lambda q: (q[0],-q[1]))(a2(L2*.66-t)),L2*.66,.95,course=.34,wide=.5,y0=-.2,lean=-.04)
    if FAR<2:
        for i in range(10): t=L*.66*(i+.5)/10; p,n=at(t); obox(M,p-n*.17+V(0,.99,0),(.24,.06,.21),mix(*STONEG,rng.uniform(.4,1.)),yaw=np.arctan2(n[0],n[2]),paint=STP)
    for i in range(6): lump(M,(np.cos(i*1.1)*.26,.1,.1+np.sin(i*1.1)*.26),.14,lambda p,d: mix(X("#e2571c"),X("#ffc24a"),.5+.5*d[1]),rng,0,.2,glow=.6)
    for x in (-1.02,1.02): beam(M,[V(x,.8,.1),V(x*.9,1.95,.1)],.09,IRONG[0]*1.2,rng)
    beam(M,[V(-1.1,1.92,.1),V(1.1,1.92,.1)],.08,IRONG[0]*1.2,rng); chain(M,[(0,1.9,.1),(0,1.12,.1)],.05)
    k=9 if not FAR else 5; prof=((.42,.12),(.5,.3),(.72,.38),(.95,.33),(1.02,.36))
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(k): a,b=i*TWO/k,(i+1)*TWO/k; face(M,[V(np.cos(t)*r,y,.1+np.sin(t)*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos((a+b)/2),r0-r1,np.sin((a+b)/2))),IRONG[0]*(1.3+.5*(i==6)),(-.3,1.))
    face(M,[V(np.cos(i*TWO/k)*.32,.97,.1+np.sin(i*TWO/k)*.32) for i in range(k)],V(0,1,0),X("#d8b060"))
    obox(M,(1.55,.42,-.75),(.5,.07,.36),mix(*STONEG,.8),yaw=.2,paint=STP); obox(M,(1.55,.18,-.75),(.24,.2,.2),STONEG[0],yaw=.3,paint=STP)
    for x,z in ((1.35,-.8),(1.7,-.65)): lump(M,(x,.56,z),.14,lambda p,d: mix(X("#a8642c"),X("#eebc70"),.5+.5*d[1]),rng,1 if not FAR else 0,.05,squash=.65)

def gale_nest(M,rng):
    """a bed for a beast out of the wind: a low ring of stones, straw, a striped blanket, a bowl"""
    f=oval(1.35,1.2,18,0,0,2.); at,L=around(f,18); stones(M,rng,at,L,.42,course=.3,wide=.55,y0=-.15,lean=.05); g=oval(1.1,.95,18,0,0,2.)
    face(M,[g(i)+V(0,.30+.04*np.sin(i*2),0) for i in range(18)],V(0,1,0),[mix(X("#b8923e"),X("#e6c870"),.5+.5*np.sin(i*2.7)) for i in range(18)],REEDP)
    if FAR<2:
        for i in range(12): t=L*(i+.5)/12; p,n=at(t); obox(M,p-n*.13+V(0,.44,0),(.29,.06,.17),mix(*STONEG,rng.uniform(.4,1.)),yaw=np.arctan2(n[0],n[2]),paint=STP)
    if not FAR:
        for i in range(26): a=i*2.4; r=.95*np.sqrt((i+.5)/26); p=V(np.cos(a)*r,.3,np.sin(a)*r*.86); d=V(np.cos(a*3.1),.35,np.sin(a*3.1))*.28; s=V(-d[2],0,d[0])*.09; c=mix(X("#b8923e"),X("#f0d88a"),rng.random()); face(M,[p-s,p+s,p+d],V(0,1,0),c,both=True)
        for i in range(5): x0,x1=-.62+.25*i,-.62+.25*(i+1); c=(REDF,SKYF,BLUF)[i%3]; face(M,[V(x0,.40+.03*np.sin(i*2.),-.45),V(x1,.40+.03*np.sin(i*2.+2),-.45),V(x1,.43,.35),V(x0,.43,.35)],V(0,1,0),c,CL); face(M,[V(x0,.40+.03*np.sin(i*2.),-.45),V(x1,.40+.03*np.sin(i*2.+2),-.45),V(x1,.31,-.62),V(x0,.31,-.62)],V(0,.6,-1),c*.85,CL)
    rod(M,(1.55,0,-.85),(1.55,.16,-.85),.17,.24,X("#a8583a"),8,cap=False); face(M,[V(1.55+np.cos(i*.785)*.21,.13,-.85+np.sin(i*.785)*.21) for i in range(8)],V(0,1,0),X("#6a3a28"))

def spyglass(M,rng,p,yaw,pitch=.35):
    """a brass spyglass on three legs"""
    p=V(*p); br=X("#d8a23c"); d=V(-np.sin(yaw)*np.cos(pitch),np.sin(pitch),-np.cos(yaw)*np.cos(pitch)); h=p+V(0,1.3,0)
    for a in (.4,2.5,4.6): beam(M,[p+V(np.cos(a)*.42,0,np.sin(a)*.42),h],.055,TIMB[0],rng)
    for a,b,r in ((-.55,-.1,.055),(-.1,.35,.075),(.35,.8,.095)): rod(M,h+d*a,h+d*b,r,r,br,7,paint=(-.3,1.))
    for t,r in ((-.55,.07),(-.1,.09),(.35,.11),(.8,.115)): rod(M,h+d*(t-.025),h+d*(t+.025),r,r,br*.7,7,paint=(-.3,1.))

def gale_watch(M,rng):
    """the storm watchers' post: a lean-to under sheets of green copper, three rods that catch the lightning, a spyglass for the clouds"""
    COP=(X("#3f9484"),X("#86d0b4")); RAW=(X("#9a5230"),X("#e09a5c"))
    for x in (-1.75,1.75):
        for z,h in ((-1.05,1.95),(1.1,2.75)): beam(M,[V(x,-.2,z),V(x*1.01,h*.5,z),V(x,h,z)],.17,mix(*TIMB,rng.uniform(.3,.7)),rng)
        beam(M,[V(x,1.8,-1.4),V(x,2.85,1.35)],.15,mix(*TIMB,.5),rng)
    n=6 if not FAR else 2
    for i in range(n):      # copper in long sheets, folded up at the seams, streaked where the rain runs
        a,b=-2.1+4.2*i/n,-2.1+4.2*(i+1)/n; f=lambda x,t,l=0.: V(x,3.02-1.22*t+l+.04*np.sin(x*3+t*2),1.55-3.15*t); c=mix(*COP,rng.uniform(.2,.95)); k=mix(c,mix(*RAW,.5),rng.uniform(.1,.45))
        for t0,t1,c0,c1 in ((0,.5,c,c*.96),(.5,1.,c*.96,k)): face(M,[f(a,t0),f(b,t0),f(b,t1),f(a,t1)],norm(V(0,3.15,-1.22)),[c0,c0,c1,c1],(-.3,1.))
        face(M,[f(a,0,-.05),f(b,0,-.05),f(b,1,-.05),f(a,1,-.05)],norm(V(0,-3.15,1.22)),mix(*RAW,.2)*.7,(-.3,1.)); face(M,[f(a,1,-.05),f(b,1,-.05),f(b,1),f(a,1)],NF,mix(*RAW,.5),(-.3,1.))
        if not FAR: face(M,[f(a-.025,0,.06),f(a+.025,0,.06),f(a+.025,1,.06),f(a-.025,1,.06)],norm(V(0,3.15,-1.22)),COP[1]*1.1,(-.3,1.)); face(M,[f(a-.025,0,0),f(a-.025,0,.06),f(a-.025,1,.06),f(a-.025,1,0)],V(-1,0,0),COP[0]*.8,(-.3,1.),both=True)
    stones(M,rng,lambda t: (V(2.0-t,0,1.32),V(0,0,1)),4.,2.35,course=.4,wide=.7,lean=.03,open_=True); stones(M,rng,lambda t: (V(-2.0+t,0,1.18),V(0,0,-1)),4.,2.35,course=.4,wide=.7,lean=-.02,open_=True)
    stones(M,rng,lambda t: (V(-2.0,0,-.3+1.6*t/1.6),V(-1,0,0)),1.6,1.2,wide=.6,lean=.03,open_=True); stones(M,rng,lambda t: (V(-1.86,0,1.3-t),V(1,0,0)),1.6,1.2,wide=.6,lean=-.02,open_=True)
    for i in range(3): obox(M,(-1.93,1.25,-.02+.52*i),(.17,.07,.25),mix(*STONEG,.6+.15*i),paint=STP)
    # rods of raw copper with blue glass between them and the wood
    for x,z,h in ((-2.5,.9,5.6),(0,1.75,6.6),(2.5,.7,5.1)):
        for i in range(4): lump(M,(x+np.cos(i*1.6)*.24,.08,z+np.sin(i*1.6)*.24),.22,lambda p,d: mix(*STONEG,.5+.3*d[1]),rng,0,.15,squash=.8)
        rod(M,(x,0,z),(x,1.5,z),.075,.06,mix(*TIMB,.5),6,paint=BOARD)
        for y in (1.5,1.66): rod(M,(x,y,z),(x,y+.11,z),.13,.09,X("#4aa8d8"),7,glow=.25)
        r=(.035,.075,.165)[FAR]; rod(M,(x,1.75,z),(x,h,z),r,r*.5 if not FAR else r,mix(*RAW,.8),5,paint=(-.3,1.)); lump(M,(x,h+.06,z),.13,lambda p,d: RAW[1]*(1+.2*d[1]),rng,0,0,glow=.12)
        if not FAR:
            for y in (.45,.72): t=[V(x+np.cos(a)*.24,h*y+.1*np.sin(a*2),z+np.sin(a)*.24) for a in np.linspace(0,TWO,8)]; [rod(M,a,b,.02,.02,RAW[1],3,cap=False) for a,b in zip(t,t[1:])]
    if FAR<2: rope(M,[(-2.5,3.9,.9),(-1.2,3.6,1.4),(0,4.3,1.75),(1.3,3.5,1.3),(2.5,3.6,.7)],.022,RAW[0])
    # what a watcher needs: a table with the storm glass, a drum, a bed roll, a lantern
    obox(M,(.9,.78,.75),(.7,.045,.34),mix(*TIMB,.8),paint=BOARD); [beam(M,[V(x,0,z),V(x,.76,z)],.08,TIMB[0],rng) for x in (.35,1.45) for z in (.5,1.0)]
    k=8 if not FAR else 4
    for (y0,r0),(y1,r1),c,g in (((.83,.1),(1.0,.17),X("#3f7fd0"),.35),((1.0,.17),(1.18,.12),X("#a8d8ff"),.5),((1.18,.12),(1.3,.05),X("#dff2ff"),.4)):
        for i in range(k): a,b=i*TWO/k,(i+1)*TWO/k; face(M,[V(.75+np.cos(t)*r,y,.75+np.sin(t)*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos((a+b)/2),(r0-r1)*2,np.sin((a+b)/2))),c,glow=g)
    if not FAR:
        face(M,[V(1.0,.835,.5),V(1.5,.835,.55),V(1.46,.835,.95),V(.98,.835,.9)],V(0,1,0),X("#efe2c0"),CL); strip(M,(1.05,.84,.65),(1.4,.84,.8),(0,1,0),.02,X("#6a4a3a"))
        for (y0,r0),(y1,r1) in zip(((0,.24),(.28,.32),(.56,.26)),((.28,.32),(.56,.26),(.57,.0))):
            for i in range(9): a,b=i*TWO/9,(i+1)*TWO/9; face(M,[V(-.55+np.cos(t)*r,y,.75+np.sin(t)*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos((a+b)/2),4 if y0>.5 else 0,np.sin((a+b)/2))),X("#e8d8b4") if y0>.5 else REDF*(.85+.2*(i%2)),CL)
        rod(M,(-1.45,.14,.35),(-1.45,.14,.95),.13,.13,BLUF,7,paint=CL)
    storm_lamp(M,(1.45,1.62,-1.15),1.1); chain(M,[(1.45,1.98,-1.15),(1.45,2.12,-1.12)],.05); spyglass(M,rng,(-.9,0,-1.75),.35)
    pennon(M,rng,(0,5.2,1.75),1.3,.4,SUNF,BLUF)

NAMES=("gale_house_a","gale_house_b","gale_house_c","gale_hall","gale_wall","gale_gate","gale_mast","gale_line","gale_lamp","gale_ropes","gale_saddles","gale_hoist","gale_hearth","gale_nest","gale_watch")
STAND=("gale_house_a","gale_house_b","gale_house_c","gale_hall","gale_wall","gale_gate","gale_mast","gale_line","gale_watch")
