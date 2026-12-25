"""Rooms behind the doors of the big cities: shells without a ceiling, looked into from outside and above. The floor lies at y=0,
the room's middle is the origin, the way in is the middle of the front wall (-Z). Every wall is built in its own frame (it runs
along x, the room lies towards -Z of it) and marked with its number in UV.y, so that shaders/room.gdshader can fold it away."""
from prop_gale import *
from prop_hold import quilt, disc_, arch, top_at

SIZES=dict(s=(6.,5.,2.75),m=(8.5,7.,3.05),l=(14.,10.,4.3)); T=.24; DOOR=.65
CREAM=X("#f6e6c2"); HONEY=(X("#8a5c36"),X("#cf9a5e")); DARKB=X("#4a3122"); CUT=X("#5a4a48"); SEA=(X("#1f5f86"),X("#4aa0b8")); TILEW=X("#eef0e4"); TEALB=(X("#1d5c62"),X("#33898a")); STONEW=(X("#b8a684"),X("#e2d2ac"))
CORAL=X("#e0745a"); DAY=X("#fff2cc"); DAYB=X("#cfe8ee"); PLS=(-.30,.6); WDP=(-.5,.22); TLP=(-.12,1.); MET=(-.3,1.)
UP=V(0,1,0)

# ---------------- pieces of a wall (local frame: x along it, inside is -Z, the wall itself lies from z=0 to z=T)
def sheet(M,rng,x0,x1,y0,y1,col,paint=PLS,holes=(),step=.9,z=0.,tone=.10):
    """a plastered face with holes left free, softly uneven in tone"""
    xs=sorted({x0,x1,*[h[i] for h in holes for i in (0,1)]}); ys=sorted({y0,y1,*[min(max(h[i],y0),y1) for h in holes for i in (2,3)]})
    f=lambda A: [a for a0,a1 in zip(A,A[1:]) for a in np.linspace(a0,a1,max(1,int(round((a1-a0)/step)))+1)[:-1]]+[A[-1]]
    xs,ys=f(xs),f(ys); s=rng.uniform(0,9); n=lambda x,y: .5+.25*np.sin(x*1.7+s)+.25*np.sin(y*2.3+x*.6+s*2)
    c=lambda x,y: col*(1-tone+tone*1.6*n(x,y))*(.93+.07*min(1,(y-y0)/.8))
    for a,b in zip(xs,xs[1:]):
        for d,e in zip(ys,ys[1:]):
            if e-d<1e-4 or b-a<1e-4 or any(h[0]-1e-4<=a and b<=h[1]+1e-4 and h[2]-1e-4<=d and e<=h[3]+1e-4 for h in holes): continue
            face(M,[V(a,d,z),V(b,d,z),V(b,e,z),V(a,e,z)],NF,[c(a,d),c(b,d),c(b,e),c(a,e)],paint)
def ledge_(M,x0,x1,y,h,d,col,paint=WDP,gap=None):
    """a rail or cornice standing d out of the wall; gap=(a,b) left free"""
    for a,b in ([(x0,x1)] if gap is None else [(x0,gap[0]),(gap[1],x1)]):
        face(M,[V(a,y,-d),V(b,y,-d),V(b,y+h,-d),V(a,y+h,-d)],NF,col,paint); face(M,[V(a,y+h,-d),V(b,y+h,-d),V(b,y+h,0),V(a,y+h,0)],UP,col*1.14,paint); face(M,[V(a,y,-d),V(b,y,-d),V(b,y,0),V(a,y,0)],-UP,col*.66,paint)
def dado(M,rng,x0,x1,y0,y1,cols,w=.24,z=-.02,gap=None,paint=WDP):
    """painted boards standing side by side"""
    for a_,b_ in ([(x0,x1)] if gap is None else [(x0,gap[0]),(gap[1],x1)]):
        n=max(1,int(round((b_-a_)/w)))
        for i in range(n):
            a,b=a_+(b_-a_)*i/n,a_+(b_-a_)*(i+1)/n; c=mix(*cols,rng.uniform(.15,.95)); face(M,[V(a+.012,y0,z),V(b-.012,y0,z),V(b-.012,y1,z),V(a+.012,y1,z)],NF,[c*.82,c*.82,c*1.05,c*1.05],paint)
        face(M,[V(a_,y0,z+.015),V(b_,y0,z+.015),V(b_,y1,z+.015),V(a_,y1,z+.015)],NF,cols[0]*.45,paint)
def post_(M,x,y0,y1,w,d,col,paint=WDP):
    face(M,[V(x-w,y0,-d),V(x+w,y0,-d),V(x+w,y1,-d),V(x-w,y1,-d)],NF,[col*.86,col*.86,col*1.06,col*1.06],paint)
    for s in (-1,1): face(M,[V(x+s*w,y0,-d),V(x+s*w,y0,0),V(x+s*w,y1,0),V(x+s*w,y1,-d)],V(s,0,0),col*.8,paint)
def outline(w,y0,y1,kind,n=8):
    """the edge of an opening, counter-clockwise from the lower left"""
    if kind=="round": c=(y0+y1)/2; r=(y1-y0)/2; return [(np.cos(a)*w,c+np.sin(a)*r) for a in np.linspace(-.75*np.pi,1.25*np.pi,n*2+1)[:-1]]
    if kind=="hex": c=(y0+y1)/2; r=(y1-y0)/2; return [(np.cos(a)*w,c+np.sin(a)*r) for a in np.arange(6)*TWO/6]
    if kind=="square": return [(-w,y0),(w,y0),(w,y1),(-w,y1)]
    k=min(w*(1.25 if kind=="point" else 1.),(y1-y0)*.6); ys=y1-k; a=np.linspace(0,np.pi,n+1); p=1. if kind=="arch" else .72
    return [(-w,y0),(w,y0)]+[(np.cos(t)*w,ys+k*(np.sin(t)**p if kind=="arch" else (1-abs(np.cos(t))**1.5)**.8)) for t in a]
def corners(M,O,x,w,y0,y1,wallc,wallp):
    """what the wall's square hole leaves over round an arch"""
    cy=(y0+y1)/2
    for (a,b),(c,d) in zip(O,O[1:]+O[:1]):
        m=((a+c)/2,(b+d)/2)
        if abs(b-d)<1e-4 and abs(b-y0)<1e-4 or abs(a-c)<1e-4 and abs(abs(a)-w)<1e-4: continue
        top=m[1]>cy; edge=y1 if top else y0; q=[V(x+a,b,0),V(x+c,d,0),V(x+c,edge,0),V(x+a,edge,0)]
        if abs(b-edge)+abs(d-edge)>2e-3: face(M,q,NF,wallc*.98,wallp)
def opening(M,rng,x,w,y0,y1,kind,wallc,framec,glass=(DAY,DAYB),deep=T,bars="cross",fr=.09,lit=.34,sill=True,paint=WDP,wallp=PLS):
    """a window in a hole of the sheet: what the hole leaves over, its deep sides, the pane, the frame and the bars"""
    O=outline(w,y0,y1,kind); n=len(O); cy=(y0+y1)/2
    if kind!="square": corners(M,O,x,w,y0,y1,wallc,wallp)
    for (a,b),(c,d) in zip(O,O[1:]+O[:1]):
        nn=norm(V(-(a+c)/2,cy-(b+d)/2,0)); lo=nn[1]>.6
        face(M,[V(x+a,b,0),V(x+c,d,0),V(x+c,d,deep),V(x+a,b,deep)],nn,wallc*(1.12 if lo else .80 if nn[1]>-.3 else .62),wallp)
        s=1+fr/w; e=1+fr/max(.1,(y1-y0)/2); g=lambda p,q: V(x+p*s,cy+(q-cy)*e,-.05)
        face(M,[V(x+a,b,-.05),V(x+c,d,-.05),g(c,d),g(a,b)],NF,framec*rng.uniform(.94,1.05),paint); face(M,[g(a,b),g(c,d),g(c,d)+V(0,0,.05),g(a,b)+V(0,0,.05)],-nn,framec*.7,paint)
    P=[V(x+a,b,deep*.8) for a,b in O]; face(M,P,NF,[mix(glass[0],glass[1],np.clip((b-y0)/(y1-y0),0,1)) for a,b in O],(0,0),glow=lit)
    z=deep*.62
    if bars=="cross":
        strip(M,V(x,y0,z),V(x,y1,z),NF,.05,framec,paint)
        for q in ((.5,) if y1-y0<1.3 else (.36,.68)): strip(M,V(x-w,y0+(y1-y0)*q,z),V(x+w,y0+(y1-y0)*q,z),NF,.045,framec,paint)
    elif bars=="rose":
        for a in np.arange(6)*np.pi/6: strip(M,V(x-np.cos(a)*w,cy-np.sin(a)*(y1-y0)/2,z),V(x+np.cos(a)*w,cy+np.sin(a)*(y1-y0)/2,z),NF,.045,framec,paint)
        for r in (.34,.7): [strip(M,V(x+np.cos(a)*w*r,cy+np.sin(a)*(y1-y0)/2*r,z-.01),V(x+np.cos(b)*w*r,cy+np.sin(b)*(y1-y0)/2*r,z-.01),NF,.05,framec,paint) for a,b in zip(np.arange(12)*TWO/12,np.arange(1,13)*TWO/12)]
    elif bars=="lattice":
        k=max(2,int(w*2/.2)); m=max(3,int((y1-y0)/.24)); top=lambda px: max(b for a,b in O if abs(a-px)<w*.5) if kind!="square" else y1
        for i in range(1,k): u=-w+2*w*i/k; strip(M,V(x+u,y0,z),V(x+u,min(y1,y1-(abs(u)/w)**2.2*w*(1.25 if kind=="point" else 1.)),z),NF,.035,framec,paint)
        for j in range(1,m): v=y0+(y1-y0)*j/m; ww=w*np.sqrt(max(0,1-max(0,(v-(y1-w))/w)**2)); strip(M,V(x-ww,v,z),V(x+ww,v,z),NF,.035,framec,paint)
    if sill: obox(M,(x,y0-.045,-.07),(w+fr+.06,.045,.13),framec*1.05,paint=paint)
def cap(M,L,H,ends,col=CUT):
    """the cut through the wall: its top, and its ends where the neighbour is folded away"""
    a,b=(-L/2-T,L/2+T) if ends else (-L/2,L/2); face(M,[V(a,H,-.0),V(b,H,-.0),V(b,H,T),V(a,H,T)],UP,col,PLS)
    for s,x in ((-1,a),(1,b)): face(M,[V(x,0,0),V(x,0,T),V(x,H,T),V(x,H,0)],V(s,0,0),[col*.7,col*.7,col*.95,col*.95],PLS)
def way_out(M,rng,w,h,kind,framec,doorc,fr=.16,paint=WDP,wallc=CREAM,wallp=PLS,night=X("#ffe9b8"),studs=False):
    """the door seen from inside: a deep frame, the leaf standing half open into the wall, light from the street"""
    O=outline(w,0,h,kind); cy=h/2
    if kind!="square": corners(M,O,0.,w,0,h,wallc,wallp)
    for (a,b),(c,d) in zip(O,O[1:]+O[:1]):
        if abs(b)+abs(d)<1e-4: continue
        nn=norm(V(-(a+c)/2,cy-(b+d)/2,0)); face(M,[V(a,b,0),V(c,d,0),V(c,d,T),V(a,b,T)],nn,framec*.75,paint)
        g=lambda p,q: V(p*(1+fr/w),q*(1+fr/h),-.08); face(M,[V(a,b,-.08),V(c,d,-.08),g(c,d),g(a,b)],NF,framec*rng.uniform(.94,1.06),paint); face(M,[g(a,b),g(c,d),g(c,d)+V(0,0,.08),g(a,b)+V(0,0,.08)],-nn,framec*.7,paint)
    face(M,[V(a,b,T*.9) for a,b in O],NF,[mix(night,DAYB,b/h) for a,b in O],(0,0),glow=.32)
    k=5; ca,sa=np.cos(.95),np.sin(.95)      # the leaf, turned on its left hinge
    for i in range(k):
        u0,u1=2*w*i/k,2*w*(i+1)/k; t=lambda u: h if kind=="square" else np.interp(u-w,[p[0] for p in O[2:]][::-1],[p[1] for p in O[2:]][::-1]); f=lambda u,y: V(-w+u*ca*.98,y,T*.8-u*sa*.0-.02) if False else V(-w+.03+u*ca,y,.10-u*sa)
        c=doorc*rng.uniform(.88,1.1); face(M,[f(u0+.01,.03),f(u1-.01,.03),f(u1-.01,t(min(u1,2*w-.02))-.03),f(u0+.01,t(max(u0,.02))-.03)],norm(V(-sa,0,-ca)),[c*.8,c*.8,c*1.08,c*1.08],paint,both=True)
    for y in (h*.22,h*.68): strip(M,V(-w+.03+.05*ca,y,.10-.05*sa)+norm(V(-sa,0,-ca))*.02,V(-w+.03+w*1.7*ca,y,.10-w*1.7*sa)+norm(V(-sa,0,-ca))*.02,norm(V(-sa,0,-ca)),.09,IRONG[0]*1.5,MET)

# ---------------- floors
def slab(M,hx,hz,col,d=.34):
    """the cut edge of the ground the room stands on, with a step before the door"""
    a,b=hx+T,hz+T
    for (p,q,n) in ((V(-a,0,-b),V(a,0,-b),NF),(V(a,0,b),V(-a,0,b),V(0,0,1)),(V(-a,0,b),V(-a,0,-b),V(-1,0,0)),(V(a,0,-b),V(a,0,b),V(1,0,0))): face(M,[p-V(0,d,0),q-V(0,d,0),q,p],n,[col*.45,col*.45,col*.9,col*.9],STP)
    for (x0,x1,z0,z1) in ((-a,a,-b,-hz),(-a,a,hz,b),(-a,-hx,-hz,hz),(hx,a,-hz,hz)): face(M,[V(x0,0,z0),V(x1,0,z0),V(x1,0,z1),V(x0,0,z1)],UP,col*.8,STP)
def step(M,rng,hz,col,mat,mat2):
    """threshold, step and a woven mat: from above this is what says where the way out is"""
    face(M,[V(-DOOR,.012,-hz-T),V(DOOR,.012,-hz-T),V(DOOR,.012,-hz),V(-DOOR,.012,-hz)],UP,col*1.1,STP); obox(M,(0,-.09,-hz-T-.42),(1.05,.09,.42),col,paint=STP); obox(M,(0,-.25,-hz-T-.6),(1.3,.09,.6),col*.85,paint=STP)
    for i in range(7): x=-.56+1.12*i/7; c=mat if i%2 else mat2; face(M,[V(x,.02,-hz+.12),V(x+.16,.02,-hz+.12),V(x+.16,.02,-hz+.92),V(x,.02,-hz+.92)],UP,c*rng.uniform(.93,1.05),CL)
def planks(M,rng,hx,hz,cols,w=.30,along="x"):
    face(M,[V(-hx,-.012,-hz),V(hx,-.012,-hz),V(hx,-.012,hz),V(-hx,-.012,hz)],UP,cols[0]*.4,WDP)
    A,B=(hx,hz) if along=="x" else (hz,hx); n=int(round(2*B/w)); f=(lambda u,v: V(u,0,v)) if along=="x" else (lambda u,v: V(v,0,u))
    for j in range(n):
        v0,v1=-B+2*B*j/n,-B+2*B*(j+1)/n; u=-A
        while u<A-.01:
            e=u+rng.uniform(1.4,3.4)*(.5 if u==-A and j%2 else 1); e=A if A-e<.6 else e; c=mix(*cols,rng.uniform(.25,.9)); q=[f(u+.008,v0+.01),f(e-.008,v0+.01),f(e-.008,v1-.01),f(u+.008,v1-.01)]; face(M,q,UP,[c*.97,c*1.04,c*1.02,c*.95],WDP)
            if j%2==0: [face(M,[f(t-.02,v)+V(0,.003,0),f(t,v-.02)+V(0,.003,0),f(t+.02,v)+V(0,.003,0),f(t,v+.02)+V(0,.003,0)],UP,cols[0]*.4,WDP) for t in (e-.12,) for v in ((v0+v1)/2,)]
            u=e
def flags(M,rng,hx,hz,cols,size=.85,joint=None,off=.5,skip=None,paint=STP,odd=0.):
    """flagstones in courses; skip(x,z) leaves room for an inlay"""
    face(M,[V(-hx,-.02,-hz),V(hx,-.02,-hz),V(hx,-.02,hz),V(-hx,-.02,hz)],UP,cols[0]*.5 if joint is None else joint,paint); n=int(round(2*hz/size)); m=int(round(2*hx/size))
    for j in range(n):
        for i in range(m+1):
            x0,x1=-hx+2*hx*(i-off*(j%2))/m,-hx+2*hx*(i+1-off*(j%2))/m; x0,x1=max(x0,-hx),min(x1,hx); z0,z1=-hz+2*hz*j/n,-hz+2*hz*(j+1)/n
            if x1-x0<.05 or skip and skip((x0+x1)/2,(z0+z1)/2): continue
            g=.014; c=mix(*cols,rng.uniform(.1,.95)); y=lambda: rng.uniform(-.006,.006); c=c if not odd or (i+j)%2 else c*odd
            face(M,[V(x0+g,y(),z0+g),V(x1-g,y(),z0+g),V(x1-g,y(),z1-g),V(x0+g,y(),z1-g)],UP,[c*.96,c*1.02,c*1.04,c*.98],paint)
def star(M,c,r0,r1,n,cols,y=.006,rot_=0.,paint=TLP):
    """a pointed star laid into the floor, each point split into a light and a dark half"""
    c=V(c[0],y,c[1])
    for i in range(n):
        a=rot_+i*TWO/n; p=c+V(np.cos(a),0,np.sin(a))*r1
        for s in (-1,1): b=a+s*TWO/n/2; q=c+V(np.cos(b),0,np.sin(b))*r0; face(M,[c,q,p],UP,cols[0] if s<0 else cols[1],paint)
def ringf(M,c,r0,r1,n,cols,y=.004,paint=TLP):
    c=V(c[0],y,c[1])
    for i in range(n): a,b=i*TWO/n,(i+1)*TWO/n; f=lambda t,r: c+V(np.cos(t)*r,0,np.sin(t)*r); face(M,[f(a,r0),f(b,r0),f(b,r1),f(a,r1)],UP,cols[i%len(cols)],paint)

# ---------------- the four ways of building
HOLES=dict(s={1:[(-1.95,.42)],2:[(1.5,.42)],3:[(.6,.42)],4:[]},m={1:[(-2.6,.5),(2.6,.5)],2:[(-2.6,.46),(2.6,.46)],3:[(0,.5)],4:[(1.7,.46)]},l={1:[(-4.6,.62),(-2.6,.62),(2.6,.62),(4.6,.62)],2:[(-4.7,.55),(4.7,.55)],3:[(-2.4,.6),(2.4,.6)],4:[(-2.4,.6),(2.4,.6)]})
def frieze(M,rng,L,y,h,n):
    """glazed tiles with a running wave"""
    for i in range(n):
        a,b=-L/2+L*i/n,-L/2+L*(i+1)/n; w=b-a; c=TILEW*rng.uniform(.94,1.02); d=mix(*SEA,rng.uniform(.2,.9)); z=-.03
        face(M,[V(a+.008,y,z),V(b-.008,y,z),V(b-.008,y+h,z),V(a+.008,y+h,z)],NF,c,TLP)
        for q in ([(0,0),(1,0),(1,.34),(.80,.26),(.62,.36),(.44,.66),(.20,.80),(.0,.34)],): face(M,[V(a+.01+(w-.02)*u,y+h*(.04+.92*v),z-.006) for u,v in [(0,0),(1,0),(1,.30),(.72,.30),(.50,.46),(.34,.62),(0,.30)]],NF,d,TLP)
        face(M,[V(a+w*.34,y+h*.60,z-.007),V(a+w*.50,y+h*.44,z-.007),V(a+w*.68,y+h*.62,z-.007),V(a+w*.56,y+h*.84,z-.007),V(a+w*.36,y+h*.80,z-.007)],NF,d*1.12,TLP)
def quay_wall_(M,rng,L,H,k,size):
    big=size=="l"; W=[(x,w,1.18 if not big else 1.3,H-.72) for x,w in HOLES[size][k]]; holes=[(x-w,x+w,a,b) for x,w,a,b in W]; gap=(-DOOR-.16,DOOR+.16) if k==1 else None
    if k==1: holes.append((-DOOR,DOOR,0,2.25))
    sheet(M,rng,-L/2,L/2,1. if k!=1 else 0.,H,CREAM,holes=holes); dado(M,rng,-L/2,L/2,.16,1.,TEALB,gap=gap); ledge_(M,-L/2,L/2,0,.17,.07,STONEW[1]*.92,STP,gap); ledge_(M,-L/2,L/2,.98,.085,.06,X("#efe2c2"),WDP,gap)
    for x,w,a,b in W: opening(M,rng,x,w,a,b,"arch",CREAM,X("#efe2c2"),(X("#ffe9b4"),X("#bfe2ea")))
    if k==1: way_out(M,rng,DOOR,2.25,"arch",X("#d8c49a"),TEALB[1],wallc=CREAM)
    frieze(M,rng,L,H-.52,.30,int(round(L/.36))); ledge_(M,-L/2,L/2,H-.58,.06,.07,X("#efe2c2")); ledge_(M,-L/2,L/2,H-.22,.22,.09,DARKB*1.25)
    n={"s":1,"m":2,"l":4}[size] if k in (1,2) else {"s":1,"m":1,"l":2}[size]
    for i in range(n+1):
        x=-L/2+L*i/n; x=np.clip(x,-L/2+.13,L/2-.13)
        if k==1 and abs(x)<1.1 or any(abs(x-w[0])<w[1]+.25 for w in W): continue
        c=mix(*STONEW,.75); post_(M,x,.0,H-.58,.13,.10,c,STP); [obox(M,(x,y,-.07),(.17,.06,.09),c*1.06,paint=STP) for y in (.06,H-.66)]
def quay_floor(M,rng,hx,hz,size):
    slab(M,hx,hz,STONEW[0]*.9)
    if size=="s": planks(M,rng,hx,hz,HONEY)
    elif size=="m": flags(M,rng,hx,hz,(X("#cbb48c"),X("#ecdcb6")),.8); 
    else:
        flags(M,rng,hx,hz,(X("#c8b48e"),X("#eadab6")),.95,skip=lambda x,z: np.hypot(x,z)<2.1); ringf(M,(0,0),0,2.75,24,[X("#dccaa2")],.001,STP); ringf(M,(0,0),2.45,2.72,32,[SEA[0],TILEW],.006); ringf(M,(0,0),2.36,2.45,32,[X("#c98a3a")],.006); star(M,(0,0),.75,2.3,8,(SEA[1],SEA[0]),.010); star(M,(0,0),.42,1.35,8,(X("#f0c060"),X("#c98a3a")),.014,TWO/16); ringf(M,(0,0),0,.32,10,[CORAL],.018)
    step(M,rng,hz,mix(*STONEW,.6),TEALB[1],X("#e8d8ae"))

def wood_wall(M,rng,L,H,k,size):
    big=size=="l"; W=[(x,w,1.15,H-.62) for x,w in HOLES[size][k]]; pl=X("#f0d49a"); tb=X("#6a452c"); gap=(-DOOR-.14,DOOR+.14) if k==1 else None
    mid=(k==2 and size!="s"); r=.62 if size=="m" else 1.0; cy=H*.60 if size=="m" else H*.60
    holes=[(x-w,x+w,a,b) for x,w,a,b in W]+([(-r,r,cy-r,cy+r)] if mid else [])+([(-DOOR,DOOR,0,2.2)] if k==1 else [])
    sheet(M,rng,-L/2,L/2,.0,H,pl,holes=holes,tone=.13); dado(M,rng,-L/2,L/2,.14,.86,(X("#7a4e30"),X("#b27a48")),.2,gap=gap); ledge_(M,-L/2,L/2,0,.15,.06,tb,WDP,gap); ledge_(M,-L/2,L/2,.84,.10,.07,tb*1.25,WDP,gap)
    for x,w,a,b in W: opening(M,rng,x,w,a,b,"square",pl,tb*1.3,(X("#ffe2a0"),X("#d4ecc8")),bars="cross")
    if mid: opening(M,rng,0,r,cy-r,cy+r,"round",pl,tb*1.35,(X("#ffcf80"),X("#ffe9b0")),bars="rose",sill=False,fr=.13)
    if k==1: way_out(M,rng,DOOR,2.2,"round_" if False else "arch",tb*1.4,X("#a84c30"),wallc=pl)
    n={"s":2,"m":3,"l":5}[size] if k in (1,2) else {"s":2,"m":2,"l":3}[size]; xs=[-L/2+L*i/n for i in range(n+1)]; xs=[np.clip(x,-L/2+.11,L/2-.11) for x in xs]
    ok=lambda x: not (k==1 and abs(x)<DOOR+.3 or mid and abs(x)<r+.2 or any(abs(x-w[0])<w[1]+.16 for w in W)); ks=[x for x in xs if ok(x)]
    for x in ks: post_(M,x,0,H-.2,.105,.12,tb*rng.uniform(.95,1.12))
    ledge_(M,-L/2,L/2,H-.24,.24,.14,tb*1.05)
    for x in ks:       # knees under the top beam
        for s in (-1,1):
            q=x+s*.62
            if abs(q)>L/2 or not ok(q) and k==1: continue
            beam(M,[V(x+s*.06,H-.92,-.09),V(x+s*.24,H-.52,-.09),V(q,H-.22,-.09)],.13,tb*1.2,rng)
    for a,b in zip(ks,ks[1:]):       # one brace in the plain fields
        if b-a<3.1 and not any(a-.1<w[0]<b+.1 for w in W) and not (mid and a<0<b) and not (k==1 and a<0<b) and b-a>1.: strip(M,V(a+.1,.95,-.05),V(b-.1,H-.3,-.05),NF,.13,tb*1.1,WDP)
def wood_floor(M,rng,hx,hz,size):
    slab(M,hx,hz,X("#7a6a58")); planks(M,rng,hx,hz,(X("#7c5232"),X("#c18a52")),.32 if size!="l" else .38,"x" if size!="m" else "z")
    if size=="l": ringf(M,(0,0),2.1,2.3,28,[X("#5a3a26")],.006,WDP); ringf(M,(0,0),0,2.1,28,[X("#9a6a40"),X("#a87848")],.004,WDP); star(M,(0,0),.7,2.0,8,(X("#d8a050"),X("#a86a34")),.010,0.,WDP); ringf(M,(0,0),0,.36,8,[X("#5f8a4a")],.014,WDP)
    step(M,rng,hz,X("#9a8a74"),X("#5f8a4a"),X("#d8c48c"))

def salt_wall_(M,rng,L,H,k,size):
    big=size=="l"; wh=X("#f7eedc"); bl=(X("#2a5f9c"),X("#4a8cc0")); W=[(x,w*.82,1.05,H-.55) for x,w in HOLES[size][k]]; gap=(-DOOR-.14,DOOR+.14) if k==1 else None; hw=[(x-w,x+w,a,b) for x,w,a,b in W]
    n=[x for x in np.linspace(-L/2+.9,L/2-.9,{"s":3,"m":4,"l":7}[size]) if not any(abs(x-w[0])<w[1]+.55 for w in W) and not (k==1 and abs(x)<1.35)]
    N=[(x,.27,1.12,1.86) for x in n][:3 if not big else 5]; holes=hw+[(x-w,x+w,a,b) for x,w,a,b in N]+([(-DOOR,DOOR,0,2.2)] if k==1 else [])
    sheet(M,rng,-L/2,L/2,.0,H,wh,(-.36,1.),holes=holes,tone=.12); a_=[(-L/2,L/2)] if gap is None else [(-L/2,gap[0]),(gap[1],L/2)]
    for a,b in a_:       # the painted foot, its upper edge drawn by hand
        m=max(2,int((b-a)/.5)); ys=[.62+.03*np.sin(i*2.1+k) for i in range(m+1)]
        for i in range(m): x0,x1=a+(b-a)*i/m,a+(b-a)*(i+1)/m; c=mix(*bl,rng.uniform(.3,.7)); face(M,[V(x0,0,-.012),V(x1,0,-.012),V(x1,ys[i+1],-.012),V(x0,ys[i],-.012)],NF,[c*.8,c*.8,c*1.05,c*1.05],(-.36,1.)); face(M,[V(x0,ys[i]+.07,-.012),V(x1,ys[i+1]+.07,-.012),V(x1,ys[i+1]+.11,-.012),V(x0,ys[i]+.11,-.012)],NF,X("#d9903a"),(-.3,1.))
    for x,w,a,b in W: opening(M,rng,x,w,a,b,"point",wh,X("#3a78b4"),(X("#ffdf9a"),X("#c4e2f0")),bars="lattice",fr=.07)
    for i,(x,w,a,b) in enumerate(N):       # niches with a lamp, a jar, a bowl
        opening(M,rng,x,w,a,b,"point",wh,wh*1.0,(wh*.72,wh*.62),deep=.2,bars="",lit=0.,fr=.05,sill=False,wallp=(-.36,1.)); q=(i+k)%3
        if q==0: rod(M,(x,a,.07),(x,a+.12,.07),.09,.06,X("#b4643c"),7,paint=CLAY); rod(M,(x,a+.12,.07),(x,a+.24,.07),.025,.005,X("#ffd060"),5,cap=False,paint=(0,0),glow=1.)
        elif q==1: jar(M,rng,(x,a,.08),.42,X("#c8743c"))
        else: rod(M,(x,a,.07),(x,a+.1,.07),.05,.13,X("#3a78b4"),8,paint=CLAY); [fruit_(M,rng,(x+u,a+.13,.07+v),.05,c) for u,v,c in ((-.05,0,"#e8a030"),(.05,.02,"#c84a34"),(0,-.05,"#e8c040"))]
    if k==1: way_out(M,rng,DOOR,2.2,"point",X("#3a78b4"),X("#2a5f9c"),wallc=wh)
    # a row of small stepped teeth under the edge, and timbers' ends
    ledge_(M,-L/2,L/2,H-.12,.12,.05,wh*.96,(-.36,1.)); m=int(L/.55)
    for i in range(m): x=-L/2+L*(i+.5)/m; rod(M,(x,H-.27,.0),(x,H-.27,-.2),.055,.05,X("#9a6a3c"),6,paint=WDP)
def fruit_(M,rng,p,r,c): lump(M,p,r,lambda q,d: X(c)*(.9+.2*d[1]),rng,0,.05)
def salt_floor(M,rng,hx,hz,size):
    slab(M,hx,hz,X("#d8b888")); sand=(X("#d8b080"),X("#f0d6a8")); R=dict(s=1.15,m=1.6,l=2.7)[size]
    flags(M,rng,hx,hz,sand,.7 if size!="l" else .9,off=0.,skip=lambda x,z: np.hypot(x,z)<R*.62)
    ringf(M,(0,0),0,R,24,[X("#ead2a4")],.004,STP); ringf(M,(0,0),R*.90,R,32,[X("#2a5f9c"),X("#f4ead4")],.009); star(M,(0,0),R*.42,R*.88,8,(X("#3a78b4"),X("#2a5f9c")),.012); star(M,(0,0),R*.24,R*.56,8,(X("#e0a040"),X("#c07a2c")),.016,TWO/16); ringf(M,(0,0),0,R*.15,8,[X("#f4ead4")],.02)
    step(M,rng,hz,X("#e0c494"),X("#c8543a"),X("#f0d8a0"))

def forge_wall(M,rng,L,H,k,size):
    ba=(X("#33323c"),X("#6a6672")); ir=X("#5a5660"); W=[(x,w*.86,1.25,min(H-.55,1.25+w*1.72)) for x,w in HOLES[size][k]]; gap=(-DOOR-.16,DOOR+.16) if k==1 else None
    holes=[(x-w,x+w,a,b) for x,w,a,b in W]+([(-DOOR,DOOR,0,2.3)] if k==1 else [])
    sheet(M,rng,-L/2,L/2,0,H,mix(*ba,.35),STP,holes=holes,tone=.2)
    n=int(L/.46); tops=[]
    for i in range(n):       # the columns of the rock itself, standing up to different heights
        x=-L/2+L*(i+.5)/n; w=L/n/2; h=H*(.80+.17*np.sin(i*2.7+k)*np.cos(i*1.3)); 
        if k==1 and abs(x)<DOOR+.30: continue
        hh=[(a,b) for q,ww,a,b in W if abs(x-q)<ww+w*.9]; c=mix(*ba,rng.uniform(.2,.95)); d=.13+.07*np.sin(i*1.9)
        for y0,y1 in ([(0,h)] if not hh else [(0,hh[0][0]-.10),(hh[0][1]+.10,h)]):
            if y1-y0<.15: continue
            P=[(-w,0.),(-w*.5,-d),(w*.5,-d),(w,0.)]
            for (a,za),(b,zb) in zip(P,P[1:]): nn=norm(V(zb-za,0,-(b-a))); cc=c*(1.08 if a==-w*.5 else .86); face(M,[V(x+a,y0,za),V(x+b,y0,zb),V(x+b,y1,zb),V(x+a,y1,za)],nn,[cc*.72,cc*.72,cc*1.1,cc*1.1],STP)
            face(M,[V(x+a,y1,z) for a,z in P],UP,c*1.35,STP)
        if rng.random()<.22 and not hh: strip(M,V(x+w,.1,-.02),V(x+w,h*rng.uniform(.3,.6),-.02),NF,.045,X("#ff8a3a"),(0,0)); M.uv[-1][:,0]=.9
    ledge_(M,-L/2,L/2,0,.34,.24,ir*.8,MET,gap); m=int(L/.5)
    for i in range(m):
        x=-L/2+L*(i+.5)/m
        if gap and gap[0]-.05<x<gap[1]+.05: continue
        disc_(M,(x,.17,-.245),.035,ir*1.7,6,paint=MET)
    for x,w,a,b in W: opening(M,rng,x,w,a,b,"hex",mix(*ba,.4),ir*1.25,(X("#ff9a48"),X("#ffd890")),bars="cross",fr=.13,paint=MET,wallp=STP,sill=False)
    if k==1: way_out(M,rng,DOOR,2.3,"square",ir*1.2,X("#8a4a34"),paint=MET,night=X("#ffc27a"))
    ledge_(M,-L/2,L/2,H-.26,.26,.16,ir,MET); [disc_(M,(-L/2+L*(i+.5)/m,H-.13,-.17),.035,ir*1.7,6,paint=MET) for i in range(m)]
    for x in {"s":(-L/2+.16,L/2-.16),"m":(-L/2+.16,L/2-.16),"l":(-L/2+.16,-L/6,L/6,L/2-.16) if k in (2,) else (-L/2+.16,L/2-.16)}[size]:
        post_(M,x,0,H-.2,.15,.27,ir*.9,MET); [obox(M,(x,y,-.17),(.2,.07,.16),ir*1.35,paint=MET) for y in (.4,H*.55,H-.32)]
def forge_floor(M,rng,hx,hz,size):
    slab(M,hx,hz,X("#4a4650")); flags(M,rng,hx,hz,(X("#55525e"),X("#8c8690")),.95 if size!="s" else .8,joint=X("#26242a"))
    # a grate over the warm channel that runs through every house of the city
    z=dict(s=.6,m=1.0,l=0.)[size]; w=.24 if size!="l" else .42
    face(M,[V(-hx,.004,z-w),V(hx,.004,z-w),V(hx,.004,z+w),V(-hx,.004,z+w)],UP,[X("#b8381a"),X("#d8541e"),X("#e87028"),X("#c8421a")],(0,0),glow=.35)
    for s in (-1,1): face(M,[V(-hx,.02,z+s*w-.05),V(hx,.02,z+s*w-.05),V(hx,.02,z+s*w+.05),V(-hx,.02,z+s*w+.05)],UP,X("#6c6872"),MET)
    n=int(hx*2/.21)
    for i in range(n): x=-hx+2*hx*(i+.5)/n; face(M,[V(x-.07,.018,z-w),V(x+.07,.018,z-w),V(x+.07,.018,z+w),V(x-.07,.018,z+w)],UP,X("#57535e")*(1.1 if i%6 else 1.4),MET)
    step(M,rng,hz,X("#6c6872"),X("#a8462c"),X("#d8b070"))

STYLE=dict(quay=(quay_wall_,quay_floor,X("#7a6248")),wood=(wood_wall,wood_floor,X("#4a3226")),salt=(salt_wall_,salt_floor,X("#b0946c")),forge=(forge_wall,forge_floor,X("#3c3a44")))
def shell(style,size):
    def f(M,rng):
        X_,Z_,H=SIZES[size]; hx,hz=X_/2,Z_/2; wall_,floor_,cut=STYLE[style]; floor_(M,rng,hx,hz,size)
        for u in M.uv: u[:,1]=0.
        for k,L,yaw,at in ((1,X_,np.pi,(0,0,-hz)),(2,X_,0.,(0,0,hz)),(3,Z_,-np.pi/2,(-hx,0,0)),(4,Z_,np.pi/2,(hx,0,0))):
            j=len(M.v)
            with turned(M,yaw,at): wall_(M,rng,L,H,k,size); cap(M,L,H,k<3,cut)
            for i in range(j,len(M.uv)): M.uv[i]=np.array(M.uv[i],float); M.uv[i][:,1]=k*.25
    return f
NAMES=tuple(f"room_{s}_{z}" for s in STYLE for z in SIZES); STAND=()
globals().update({f"room_{s}_{z}":shell(s,z) for s in STYLE for z in SIZES})
