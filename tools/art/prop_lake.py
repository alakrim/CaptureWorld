"""Reedholm, the fishing town on the Mirror Lakes: silver boards, thick low reed roofs, blue-green shutters,
stilts. y=0 is the deck people walk on, stilts reach down to y=-2.6. Fronts face -Z."""
from prop_town import *

SILVER=(X("#8b918c"),X("#bfc0b2")); GREY=(X("#585a54"),X("#807d70")); REED=(X("#a87f33"),X("#e6c56c"))
BLUEG=X("#24807e"); BLUEG2=X("#3fa29a"); DECK=(X("#86806e"),X("#b2a88e")); PITCH=X("#33322f")
FAR=0   # set by the stand-in pass
_tube=limb   # posts and stilts keep their shape in the stand-ins
BOARD=(-.55,.18); REEDP=(-.85,.14); LIP=(-.83,.14)

# ---------------- carpentry
def pole(M,pts,r,col,sides=6,wet=True,cap=True):
    """a round, slightly crooked timber; under water and just above it the wood is darker and greener"""
    def c(p,n):
        q=col*(1+.14*n[1]+.07*n[0])
        if wet: q=mix(q,X("#3e4a3a"),smooth(-1.35,-1.75,p[1])*.8)*(1+.25*smooth(.08,0,abs(p[1]+1.55)))
        return q
    s=M.paint; M.paint=BOARD
    if FAR==2 and not np.isscalar(r): r=r[0]
    if FAR==2: pts=[pts[0],pts[-1]]
    _tube(M,pts,[r]*len(pts) if np.isscalar(r) else r,c,sides if not FAR else 4 if FAR==1 else 3,cap=cap and not FAR); M.paint=s

def stilts(M,rng,xs,zs,top=-.12,brace=True):
    for x in xs:
        for z in zs:
            lx,lz=rng.uniform(-.07,.07),rng.uniform(-.07,.07)
            pole(M,[V(x+lx*2,-2.6,z+lz*2),V(x+lx*.3,-1.3,z+lz*.3),V(x,top,z)],.13,mix(*GREY,rng.uniform(.1,.7)),6)
    if brace and FAR<2:
        for z in (min(zs),max(zs)):
            for i,(a,b) in enumerate(zip(xs,xs[1:])):
                y0,y1=(-1.15,-.3) if i%2==0 else (-.3,-1.15)
                beam(M,[V(a,y0,z),V(b,y1,z)],.1,GREY[0]*1.1,rng)

def planks(M,rng,x0,x1,z0,z1,y=0.,w=.27,joints=True):
    """a plank floor, boards along x, with its edge beams"""
    n=max(1,int(round((z1-z0)/(w if not FAR else w*3.5)))); d=(z1-z0)/n
    for i in range(n):
        a,b=z0+i*d,z0+(i+1)*d
        cuts=[x0,x1]
        if joints and not FAR and x1-x0>2.2: cuts=[x0,x0+(x1-x0)*rng.uniform(.3,.7),x1]
        for p,q in zip(cuts,cuts[1:]):
            c=mix(*DECK,rng.random()); j=rng.uniform(-.008,.008)
            face(M,[V(p+.006,y+j,a+.012),V(q-.006,y+j,a+.012),V(q-.006,y+j,b-.012),V(p+.006,y+j,b-.012)],V(0,1,0),[c,c*.96,c*1.03,c*.99],BOARD)
    if not FAR: face(M,[V(x0,y-.05,z0),V(x1,y-.05,z0),V(x1,y-.05,z1),V(x0,y-.05,z1)],V(0,1,0),PITCH)   # what shows between the boards
    for (p,q,n_) in (((x0,z0),(x1,z0),NF),((x1,z1),(x0,z1),V(0,0,1)),((x0,z1),(x0,z0),V(-1,0,0)),((x1,z0),(x1,z1),V(1,0,0))):
        face(M,[V(p[0],y-.2,p[1]),V(q[0],y-.2,q[1]),V(q[0],y,q[1]),V(p[0],y,p[1])],n_,[DECK[0]*.55,DECK[0]*.55,DECK[0]*.95,DECK[0]*.95],BOARD)

def boards(M,rng,o,u,n,h,top=None,w=.3,battens=True):
    """a wall of upright weathered boards on the base line o..o+u, each a shade and a hair apart"""
    o,u,n=V(*o),V(*u),V(*n); L=np.linalg.norm(u); cnt=max(2,int(round(L/(w if not FAR else w*4))))
    for i in range(cnt):
        a,b=i/cnt,(i+1)/cnt; ha=h*(top(a) if top else 1); hb=h*(top(b) if top else 1)
        c=mix(*SILVER,rng.random()); d=n*(rng.uniform(0,.025) if not FAR else 0.012)
        if rng.random()<.08: c=mix(c,X("#a89478"),.5)
        q=[o+u*a+d,o+u*b+d,o+u*b+d+V(0,hb,0),o+u*a+d+V(0,ha,0)]
        face(M,q,n,[c*.72,c*.72,c*1.04,c*1.04],BOARD)
        if battens and not FAR and i: face(M,[q[0]-u*(.012/L)+n*.03,q[0]+u*(.012/L)+n*.03,q[3]+u*(.012/L)+n*.03,q[3]-u*(.012/L)+n*.03],n,GREY[1]*.8,BOARD)

def cabin(M,rng,x0,x1,z0,z1,y1,col=None,braces=True):
    """board walls between four corner posts, a sill and a plate"""
    col=GREY[1]*.8 if col is None else col
    for o,u,n in (((x0,0,z0),(x1-x0,0,0),NF),((x1,0,z1),(x0-x1,0,0),(0,0,1)),((x0,0,z1),(0,0,z0-z1),(-1,0,0)),((x1,0,z0),(0,0,z1-z0),(1,0,0))):
        boards(M,rng,o,u,n,y1)
        o,u,n=V(*o),V(*u),V(*n)
        for y,th in ((.08,.18),(y1-.04,.17)): beam(M,[o+n*.06+V(0,y,0),o+u*.5+n*.075+V(0,y+rng.uniform(-.025,.01),0),o+u+n*.06+V(0,y,0)],th,col,rng)
        if braces and np.linalg.norm(u)>2 and abs(n[0])>.5: beam(M,[o+u*.06+n*.06+V(0,.15,0),o+u*.4+n*.07+V(0,y1-.15,0)],.12,col,rng)
    for x in (x0,x1):
        for z in (z0,z1): beam(M,[V(x,-.05,z),V(x+rng.uniform(-.03,.03),y1*.5,z),V(x,y1+.05,z)],.22,col*.92,rng)

def strip(M,a,b,n,w,col,paint=BOARD):
    """a thin member as one flat strip facing n"""
    a,b,n=V(*a),V(*b),V(*n); d=norm(np.cross(b-a,n))*w*.5
    face(M,[a-d,b-d,b+d,a+d],n,col,paint,both=True)

def shutter_window(M,rng,c,w,h,normal=NF):
    """a lit window with blue-green shutters, a sill and a little reed hood"""
    c=V(*c); n=V(*normal); t=np.cross(V(0,1,0),n)
    at=lambda a,y,d: c+t*a+V(0,y,0)+n*d
    face(M,[at(-w,-h,.045),at(w,-h,.045),at(w,h,.045),at(-w,h,.045)],n,[X("#ffc860"),X("#ffc860"),X("#fff0b8"),X("#fff0b8")],glow=.45)
    for x0,x1,y0,y1 in ((-w-.05,w+.05,h-.02,h+.09),(-w-.05,w+.05,-h-.09,-h+.02),(-w-.08,-w+.02,-h,h),(w-.02,w+.08,-h,h)):
        face(M,[at(x0,y0,.085),at(x1,y0,.085),at(x1,y1,.085),at(x0,y1,.085)],n,WOOD[0],BOARD)
    if FAR<2: strip(M,at(0,-h,.065),at(0,h,.065),n,.05,WOOD[0]); strip(M,at(-w,0,.07),at(w,0,.07),n,.05,WOOD[0])
    for k in (-1,1):
        x0,x1=k*(w+.08),k*(w+.08+w*.92)
        face(M,[at(x0,-h,.1),at(x1,-h,.22),at(x1,h,.22),at(x0,h,.1)],n,BLUEG*(.9+.25*rng.random()),(-.45,.2),both=True)
        if not FAR:
            for y in (-h*.6,h*.6): strip(M,at(x0,y,.13),at(x1,y,.245),n,.06,BLUEG*.62)
    if FAR: return
    strip(M,at(-w-.13,-h-.11,.12),at(w+.13,-h-.11,.12),n,.1,GREY[1])
    face(M,[at(-w-.14,h+.22,.02),at(w+.14,h+.22,.02),at(w+.2,h+.08,.28),at(-w-.2,h+.08,.28)],norm(n+V(0,1.4,0)),[REED[0],REED[0],REED[1],REED[1]],REEDP,both=True)

def teal_lantern(M,p,s=1.,rng=None):
    """the town's lamp: blue-green glass in a dark frame"""
    p=V(*p); w,h=.11*s,.15*s; q=((-1,-1),(1,-1),(1,1),(-1,1))
    ring=lambda y,k: [p+V(a*w*k,y,b*w*k) for a,b in q]
    lo,mid,hi=ring(-h,.75),ring(0,1.15),ring(h,.8)
    for i in range(4):
        j=(i+1)%4; n=norm(V(q[i][0]+q[j][0],0,q[i][1]+q[j][1]))
        face(M,[lo[i],lo[j],mid[j],mid[i]],n,X("#1fb8a8"),glow=.6); face(M,[mid[i],mid[j],hi[j],hi[i]],n,X("#6fe8d4"),glow=.75)
        if not FAR: face(M,[hi[i]+V(0,0,0),hi[j],p+V(0,h*2.1,0)],norm(n+V(0,1,0)),PITCH)
        if not FAR: rod(M,lo[i],mid[i],.012*s,.012*s,PITCH,3,cap=False); rod(M,mid[i],hi[i],.012*s,.012*s,PITCH,3,cap=False)
    face(M,lo,V(0,-1,0),PITCH)

def plank_door(M,rng,c,w,h,n=NF):
    c=V(*c); n=V(*n); t=np.cross(V(0,1,0),n)
    at=lambda a,y,d: c+t*a+V(0,y,0)+n*d
    k=5 if not FAR else 1
    for i in range(k):
        a,b=-w+2*w*i/k,-w+2*w*(i+1)/k; col=BLUEG*(.85+.3*rng.random())
        face(M,[at(a+.008,0,.05),at(b-.008,0,.05),at(b-.008,h,.05),at(a+.008,h,.05)],n,[col*.75,col*.75,col,col],BOARD)
    for p,q,th in (((-w-.08,0),(-w-.08,h+.1),.15),((w+.08,0),(w+.08,h+.1),.15),((-w-.2,h+.12),(w+.2,h+.1),.17)):
        beam(M,[at(p[0],p[1],.08),at(q[0],q[1],.08)],th,GREY[1]*.85,rng)
    if FAR: return
    for y in (.45,h-.4): beam(M,[at(-w,y,.09),at(w*.4,y,.09)],.05,PITCH,rng)
    obox(M,at(w*.7,h*.48,.1),(.035,.05,.03),GOLD[1],paint=(0,0),glow=.15)

# ---------------- reed roofs
def reed_roof(M,rng,hx,zf,zb,ef,eb,ridge,sag=.22,zr=0.,hip=.55,rows=4,tone=1.,ends=(True,True)):
    """a thick thatch with its ridge along x: it sags, the eaves flare and hang ragged, the gable ends are
    rounded over in small hips. zf,zb: eave reach of front and back from the ridge line at z=zr."""
    hipv=.42
    def pt(u,v,side,lift=0.):
        reach,eave=(zf,ef) if side<0 else (zb,eb)
        xa=-(hx-hip*(1 if ends[0] else 0)*(1-smooth(0,hipv,v))); xb=hx-hip*(1 if ends[1] else 0)*(1-smooth(0,hipv,v))
        x=xa+(xb-xa)*u; k=1-min(1,(x/hx)**2)
        yr=ridge-sag*k; ye=eave-.08*k+.16*(x/hx)**6
        y=yr+(ye-yr)*(v+.2*np.sin(np.pi*v)*(v<1)) + .14*max(0,v-.72)   # steep above, kicking out at the eave
        n=norm(V(0,reach,side*(yr-ye)))
        return V(x,y,zr+side*reach*v)+n*lift
    nrows=rows if not FAR else (3 if FAR==1 else 2)
    cell=.44 if not FAR else (1.1 if FAR==1 else 1.8)
    for side in (-1,1):
        n=norm(V(0,(zf if side<0 else zb),side*(ridge-(ef if side<0 else eb))))
        nx=max(2,int(round(2*hx/cell))); streak=[rng.uniform(.86,1.14) if not FAR else 1. for i in range(nx)]
        for r in range(nrows):
            v0=max(0,r/nrows-.06); v1=(r+1)/nrows
            edge=[v1+(rng.uniform(-.02,.035) if not FAR else .01) for i in range(nx+1)]
            for i in range(nx):
                a,b=i/nx,(i+1)/nx
                c=np.clip(mix(*REED,rng.uniform(.5,.9))*tone*streak[i],0,1)
                if rng.random()<.07 and FAR<2: c=mix(c,X("#7c8a48"),.55)
                q=[pt(a,v0,side,.1),pt(b,v0,side,.1),pt(b,edge[i+1],side,.24),pt(a,edge[i],side,.24)]
                face(M,q,n,[c*1.07,c*1.07,c*.9,c*.9],REEDP)
                if not FAR:   # ragged reed ends
                    for k in (.25,.75):
                        m=pt(a+(b-a)*k,max(edge[i],edge[i+1])+rng.uniform(.02,.075),side,.2)
                        face(M,[mix(q[3],q[2],k-.25),mix(q[3],q[2],k+.25),m],n,[c*.9,c*.9,c*.7],REEDP)
                if FAR<2 or r==nrows-1:   # the thickness of the thatch
                    thick=-.14 if r==nrows-1 else -.04
                    face(M,[q[3],q[2],pt(b,edge[i+1]-.04,side,thick),pt(a,edge[i]-.04,side,thick)],norm(V(0,-.5,side)),[c*.74,c*.74,c*.5,c*.5],LIP)
        if FAR<2:   # the underside
            for i in range(4):
                face(M,[pt(i/4,0,side,-.05),pt((i+1)/4,0,side,-.05),pt((i+1)/4,.98,side,-.03),pt(i/4,.98,side,-.03)],-n,REED[0]*.42,REEDP)
    for s,u in ((-1,0.),(1,1.)):
        if not ends[(s+1)//2]: continue
        # the little hip over each gable end
        top=pt(u,0,-1,.14); f=pt(u,hipv,-1,.16); b=pt(u,hipv,1,.16); out=V(s,0,0)
        mid=(f+b)/2+out*.16+V(0,-.06,0)
        for p,q in ((f,mid),(mid,b)):
            nn=norm(np.cross(p-top,q-top)); nn=nn if np.dot(nn,out)>0 else -nn
            c=mix(*REED,rng.uniform(.3,.8))*tone
            face(M,[top,p,q],nn,[c*1.1,c*.8,c*.8],REEDP)
            face(M,[p,q,q+V(-s*.06,-.22,0),p+V(-s*.06,-.22,0)],norm(out+V(0,-.5,0)),REED[0]*.6,REEDP)
    # rolled ridge cap, bound down with crossed sticks
    xs=np.linspace(0,1,9 if not FAR else 4)
    line=[pt(u,0,-1)*V(1,1,0)+V(0,.17,zr) for u in xs]
    s0=M.paint; M.paint=REEDP
    limb(M,line,[.17]+[.27]*(len(xs)-2)+[.17],lambda p,n_: mix(*REED,.25+.45*n_[1])*tone*(1+.1*np.sin(p[0]*11)),7 if not FAR else 4 if FAR==1 else 3,cap=not FAR)
    M.paint=s0
    if not FAR:
        for u in (.14,.5,.86):
            p=pt(u,0,-1)*V(1,1,0)+V(0,.17,zr)
            for s in (-1,1):
                for a,b in ((V(s*.2,-.26,-.34),V(0,.34,0)),(V(0,.34,0),V(-s*.2,-.26,.34))): strip(M,p+a,p+b,norm(np.cross(b-a,(s,0,0))+V(0,.001,0)),.075,GREY[0])
    return pt

def gable_boards(M,rng,x,sgn,z0,z1,y1,apex,zr):
    """the boarded triangle under a reed roof"""
    top=lambda t: max(.02,1-abs(z0+(z1-z0)*t-zr)/max(zr-z0,z1-zr))
    boards(M,rng,(x,y1,z0) if sgn<0 else (x,y1,z1),(0,0,z1-z0) if sgn<0 else (0,0,z0-z1),(sgn,0,0),apex-y1,top=(top if sgn<0 else lambda t: top(1-t)),w=.3,battens=False)

def net(M,rng,a,b,c,d,n=6,floats=True,col=None):
    """a slack net between four corners (a b along the top), with cork floats"""
    a,b,c,d=map(np.asarray,(a,b,c,d)); col=X("#6d7466") if col is None else col
    n=n if not FAR else 2
    def p(u,v): return mix(mix(a,b,u),mix(d,c,u),v)+V(0,-.16*np.sin(np.pi*u),.05*np.sin(u*9+v*7))
    nrm=norm(np.cross(b-a,d-a))
    def strand(s,t,w=.011):
        side=norm(np.cross(t-s,nrm))*w
        face(M,[s-side,t-side,t+side,s+side],nrm,col,both=True)
    for i in range(n+1):
        u=i/n
        for j in range(3): strand(p(u,j/3),p(u,(j+1)/3))
    for j in range(4):
        for i in range(n): strand(p(i/n,j/3),p((i+1)/n,j/3))
    if floats and not FAR:
        for i in range(n+1): lump(M,p(i/n,0),.055,lambda q,dd: mix(X("#c0703c"),X("#e8a860"),.5+.5*dd[1]),rng,0,.05)

def reed_tuft(M,rng,x,z,y,n=9,h=.9):
    for i in range(n):
        o=V(x+rng.uniform(-.22,.22),y,z+rng.uniform(-.22,.22)); t=o+V(rng.uniform(-.2,.2),h*rng.uniform(.6,1.15),rng.uniform(-.2,.2)); s=V(.022,0,0)
        face(M,[o-s,o+s,t],NF,[X("#5a6a34"),X("#5a6a34"),X("#c0b060")],both=True)

def smoke_pipe(M,rng,x,z,y0,y1):
    """a clay chimney pot through the thatch, with a little cap"""
    rod(M,(x,y0,z),(x,y1,z),.2,.15,X("#9a5a3c"),7 if not FAR else 3,cap=False)
    for y in (y1-.04,y1-.4): rod(M,(x,y,z),(x,y+.07,z),.21,.21,X("#6e4634"),7 if not FAR else 3,cap=False)
    rod(M,(x,y1+.14,z),(x,y1+.32,z),.27,.03,X("#4c4a44"),7 if not FAR else 3)

def rope(M,pts,r=.026,col=None):
    col=X("#c2a772") if col is None else col
    pts=np.asarray(pts,float)
    for a,b in zip(pts,pts[1:]):
        face(M,[V(*a)+V(0,r,0),V(*b)+V(0,r,0),V(*b)-V(0,r,0),V(*a)-V(0,r,0)],norm(np.cross(b-a,(0,1,.01))),col*(.9+.2*((a[0]+a[2])%.3>.15)),BOARD,both=True)

def rail(M,rng,a,b,n,h=.95):
    """posts with two sagging ropes between their heads"""
    a,b=V(*a),V(*b); pts=[mix(a,b,i/n) for i in range(n+1)]
    for p in pts: pole(M,[p+V(0,-.15,0),p+V(rng.uniform(-.02,.02),h,rng.uniform(-.02,.02))],.065,GREY[1]*.8,4,False)
    for y,sag in ((h-.08,.13),(h*.55,.1)):
        for p,q in zip(pts,pts[1:]): rope(M,[p+V(0,y,0),mix(p,q,.5)+V(0,y-sag,0),q+V(0,y,0)],.032)

def hull(M,rng,c,L,B,D,col=None,yaw=0.,inside=True,oars=False,n=8):
    """a clinker-built boat, keel at c, bow towards +x before the turn"""
    col=X("#77706a") if col is None else col
    if FAR: n=4
    def sec(t):   # keel, two strakes, gunwale
        w=B/2*np.sin(np.pi*(t*.88+.06))**.7*(1-.2*(t<.1)); sheer=D*(1+.38*(2*t-1)**4+.12*max(0,t-.6))
        keel=D*.5*max(0,2*t-1.5)**2+D*.25*max(0,.3-2*t)
        return [(0,keel),(w*.66,keel+D*.14),(w*.95,D*.55),(w,sheer)]
    with turned(M,yaw,c):
        S=[sec(i/n) for i in range(n+1)]; xs=[-L/2+L*i/n for i in range(n+1)]
        for i in range(n):
            for side in (-1,1):
                for k in range(3):
                    q=[V(xs[i],S[i][k][1],side*S[i][k][0]),V(xs[i+1],S[i+1][k][1],side*S[i+1][k][0]),V(xs[i+1],S[i+1][k+1][1],side*S[i+1][k+1][0]),V(xs[i],S[i][k+1][1],side*S[i][k+1][0])]
                    nn=norm(np.cross(q[2]-q[0],q[3]-q[1])); nn=nn if nn[2]*side>0 or nn[1]<-.5 else -nn
                    cc=BLUEG2 if k==2 else col*(1.05 if k==1 else .7)
                    face(M,q,nn,cc*(.94+.1*rng.random()),BOARD)
                    if inside and FAR<2:
                        off=V(0,.02,-side*.035); face(M,[p+off for p in q],-nn,X("#a08a64")*(.75+.1*k),BOARD)
                a=V(xs[i],S[i][3][1],side*S[i][3][0]); b=V(xs[i+1],S[i+1][3][1],side*S[i+1][3][0])
                if FAR<2: rod(M,a,b,.042,.042,X("#d8c9a2"),4,paint=BOARD,cap=False)
        for i,s in ((0,-1),(n,1)):   # stem and stern
            w=S[i]; face(M,[V(xs[i],w[0][1],0),V(xs[i],w[1][1],w[1][0]),V(xs[i],w[3][1],w[3][0]),V(xs[i],w[3][1],-w[3][0]),V(xs[i],w[1][1],-w[1][0])],V(s,0,0),col*.8,BOARD,both=True)
            if FAR<2: beam(M,[V(xs[i],w[0][1],0),V(xs[i]+s*.08,w[3][1]+.18,0)],.09,col*.6,rng)
        if FAR<2:
            for t in (.3,.52,.74):
                i=int(round(t*n)); w=S[i][2][0]; obox(M,(xs[i],S[i][2][1]+.06,0),(.11,.025,w*.97),mix(*DECK,.7),paint=BOARD)
        if oars and not FAR:
            for side in (-1,1):
                a=V(-L*.34,D*.82,side*B*.2); b=V(L*.2,D*.9,side*B*.3)
                rod(M,a,b,.028,.028,X("#b89a68"),4,paint=BOARD)
                obox(M,a+V(-.2,-.01,0),(.24,.016,.075),X("#c8a870"),paint=BOARD)

def trap(M,rng,c,r,L,yaw=0.,tilt=0.):
    """a wicker pot: hoops and staves, a dark mouth"""
    n=8 if not FAR else 4
    with turned(M,yaw,c):
        ax=V(np.cos(tilt),np.sin(tilt),0); up=V(-np.sin(tilt),np.cos(tilt),0); sd=V(0,0,1)
        ring=lambda t,rr: [ax*(t*L-L/2)+(up*np.cos(k*2*np.pi/n)+sd*np.sin(k*2*np.pi/n))*rr for k in range(n)]
        hoops=[ring(0,r*.8),ring(.45,r),ring(1,r*.55)]
        for h_ in hoops:
            for k in range(n): strip(M,h_[k],h_[(k+1)%n],norm((h_[k]+h_[(k+1)%n])/2*V(0,1,1)+V(0,.001,.001)),.04,X("#7a5830"))
        for a,b in zip(hoops,hoops[1:]):
            for k in range(n):
                j=(k+1)%n
                for t in (.22,):   # staves with gaps between
                    p,q=mix(a[k],a[j],t),mix(b[k],b[j],t); p2,q2=mix(a[k],a[j],t+.45),mix(b[k],b[j],t+.45)
                    face(M,[p,p2,q2,q],norm((p+q2)/2*V(0,1,1)+V(0,.001,0)),X("#b58c50")*(.85+.3*rng.random()),BOARD,both=True)
        face(M,hoops[0][::-1],-ax,X("#3a2c1c"))

# ---------------- houses
def lake_house_a(M,rng):
    """one room under a deep roof, a porch in front"""
    planks(M,rng,-2.6,2.6,-2.85,2.35)
    stilts(M,rng,(-2.3,0,2.3),(-2.55,-.25,2.05))
    cabin(M,rng,-2.0,2.0,-1.15,1.95,2.5)
    for x,s in ((-2.0,-1),(2.0,1)): gable_boards(M,rng,x,s,-1.15,1.95,2.5,4.45,.4)
    for x in (-2.02,2.02): beam(M,[V(x,2.52,-1.18),V(x*1.012,2.47,.4),V(x,2.52,1.98)],.18,GREY[1]*.8,rng)
    # the front slope runs down over the porch, resting on two posts and a bent beam
    reed_roof(M,rng,3.05,3.05,2.4,2.12,2.2,4.8,sag=.32,zr=.4)
    for x in (-2.3,2.3):
        pole(M,[V(x,0,-2.45),V(x*1.02,1.1,-2.47),V(x,2.16,-2.4)],.095,GREY[1]*.85,6,False)
        if not FAR: beam(M,[V(x,1.6,-2.45),V(x*.8,2.06,-2.43)],.09,GREY[1]*.8,rng)
    beam(M,[V(-2.55,2.18,-2.4),V(0,2.08,-2.42),V(2.55,2.18,-2.4)],.16,GREY[1]*.85,rng)
    plank_door(M,rng,(-.55,0,-1.18),.46,1.85)
    shutter_window(M,rng,(.9,1.35,-1.18),.36,.4)
    shutter_window(M,rng,(2.03,1.4,.5),.32,.36,(1,0,0)); shutter_window(M,rng,(-2.03,1.4,.6),.32,.36,(-1,0,0))
    shutter_window(M,rng,(0,1.4,1.98),.34,.38,(0,0,1))
    if not FAR:
        shutter_window(M,rng,(2.03,3.25,.4),.2,.2,(1,0,0))
        beam(M,[V(.12,2.05,-1.2),V(.12,2.08,-1.55)],.045,PITCH,rng)
    teal_lantern(M,(.12,1.82,-1.55),.95)
    # porch things: a rail, a bench, a net over the rail, a barrel
    for a,b in (((-2.5,-2.75),(-1.15,-2.75)),((.95,-2.75),(2.5,-2.75))):
        beam(M,[V(a[0],.82,a[1]),V((a[0]+b[0])/2,.79,a[1]),V(b[0],.82,b[1])],.09,GREY[1]*.9,rng)
        for x in np.linspace(a[0],b[0],3): beam(M,[V(x,0,a[1]),V(x,.86,a[1])],.09,GREY[1]*.75,rng)
    net(M,rng,(1.0,.84,-2.82),(2.45,.84,-2.82),(2.4,.12,-2.86),(1.05,.16,-2.86),6)
    if not FAR:
        obox(M,(1.0,.4,-1.45),(.55,.045,.17),DECK[0],paint=BOARD)
        for x in (.55,1.45): obox(M,(x,.19,-1.45),(.05,.19,.14),GREY[0],paint=BOARD)
        barrel_(M,rng,(-1.65,0,-1.6),.75)
        for i in range(5): beam(M,[V(-2.56,0,-1.9+i*.11),V(-2.2,1.75+.06*i,-1.25+i*.06)],.035,GREY[1],rng)
    smoke_pipe(M,rng,1.15,1.15,3.2,4.95)
    if not FAR:
        for x,z in ((-2.7,-2.3),(2.75,1.6),(-2.3,2.5)): reed_tuft(M,rng,x,z,-1.65,10,1.25)

def lake_house_b(M,rng):
    """the long house with the net loft: a gabled loft door breaks the front slope, its hoist beam sticks out"""
    planks(M,rng,-4.5,4.5,-2.75,2.35)
    stilts(M,rng,(-4.2,-1.4,1.4,4.2),(-2.45,-.2,2.05))
    cabin(M,rng,-3.8,3.8,-1.35,1.9,2.4)
    for x,s in ((-3.8,-1),(3.8,1)): gable_boards(M,rng,x,s,-1.35,1.9,2.4,4.4,.3)
    reed_roof(M,rng,4.5,2.35,2.25,2.2,2.2,4.65,sag=.34,zr=.3)
    # the loft gable and its own little roof
    boards(M,rng,(-1.05,2.35,-1.62),(2.1,0,0),(0,0,-1),1.35)
    boards(M,rng,(-1.05,3.7,-1.62),(2.1,0,0),(0,0,-1),.85,top=lambda t: max(.04,1-abs(2*t-1)),w=.26,battens=False)
    for x,s in ((-1.05,-1),(1.05,1)): boards(M,rng,(x,2.35,-.4) if s<0 else (x,2.35,-1.62),(0,0,-1.22) if s<0 else (0,0,1.22),(s,0,0),1.35,battens=False)
    with turned(M,-np.pi/2,(0,0,-.55)): reed_roof(M,rng,1.5,1.5,1.5,3.45,3.45,4.85,sag=.06,hip=.3,rows=3,ends=(False,True))
    plank_door(M,rng,(0,2.42,-1.64),.42,1.15)
    beam(M,[V(0,4.35,-1.6),V(0,4.42,-2.85)],.16,GREY[1]*.85,rng); beam(M,[V(0,3.95,-1.64),V(0,4.36,-2.3)],.09,GREY[1]*.75,rng)
    rope(M,[V(0,4.34,-2.75),V(0,3.3,-2.76),V(0,2.55,-2.75)],.022)
    if not FAR:
        net(M,rng,(-.34,2.55,-2.75),(.34,2.55,-2.75),(.2,1.75,-2.7),(-.2,1.8,-2.8),3)
    plank_door(M,rng,(-1.7,0,-1.38),.48,1.85)
    teal_lantern(M,(-.92,1.75,-1.6),.95)
    if not FAR: beam(M,[V(-.92,1.98,-1.4),V(-.92,2.02,-1.62)],.045,PITCH,rng)
    for x in (.2,2.4): shutter_window(M,rng,(x,1.35,-1.38),.38,.4)
    for x in (-2.2,0,2.2): shutter_window(M,rng,(x,1.35,1.93),.34,.38,(0,0,1))
    for x,s in ((-3.83,-1),(3.83,1)): shutter_window(M,rng,(x,1.35,.3),.34,.38,(s,0,0))
    smoke_pipe(M,rng,-2.5,1.1,3.0,4.95)
    rail(M,rng,(1.4,0,-2.65),(4.4,0,-2.65),3,.85)
    if not FAR:
        for c,r in (((3.6,.3,-1.9),.3),((2.9,.27,-1.85),.27),((3.3,.75,-1.85),.25)): trap(M,rng,c,r,.62,rng.uniform(1.2,1.9))
        barrel_(M,rng,(-3.4,0,-1.85),.8)
        for x,z in ((-4.7,-1.8),(4.65,1.9)): reed_tuft(M,rng,x,z,-1.65,9,1.2)

def lake_house_c(M,rng):
    """two cabins knocked together: a low wing with its ridge along x, a taller one turned gable-first"""
    planks(M,rng,-3.9,0,-2.3,2.5); planks(M,rng,0,3.6,-2.9,2.1)
    stilts(M,rng,(-3.6,-1.8,0,1.7,3.3),(-2.05,0,1.8))
    cabin(M,rng,-3.4,.1,-.6,2.1,2.2,braces=False)
    cabin(M,rng,.1,3.2,-1.7,1.65,2.85)
    # low wing
    for x,s in ((-3.4,-1),): gable_boards(M,rng,x,s,-.6,2.1,2.2,3.75,.75)
    with turned(M,.035,(-1.75,0,0)): reed_roof(M,rng,2.25,2.15,2.05,1.95,2.0,4.0,sag=.26,zr=.75,ends=(True,False))
    # tall wing, ridge along z: its gable looks out over the water
    for z,s in ((-1.7,-1),(1.65,1)):
        boards(M,rng,(.1,2.85,z) if s<0 else (3.2,2.85,z),(3.1,0,0) if s<0 else (-3.1,0,0),(0,0,s),1.85,top=lambda t: max(.04,1-abs(2*t-1)),w=.28,battens=False)
    with turned(M,-np.pi/2-.05,(1.65,0,-.02)): reed_roof(M,rng,2.35,2.2,2.2,2.55,2.55,5.0,sag=.3,hip=.45)
    plank_door(M,rng,(.95,0,-1.73),.46,1.9)
    shutter_window(M,rng,(2.3,1.45,-1.73),.36,.42)
    shutter_window(M,rng,(1.65,3.55,-1.73),.26,.3)
    shutter_window(M,rng,(-1.7,1.3,-.63),.38,.38)
    shutter_window(M,rng,(3.23,1.45,0),.34,.4,(1,0,0)); shutter_window(M,rng,(-3.43,1.3,.75),.3,.34,(-1,0,0))
    for x,z in ((-1.7,2.13),(1.65,1.68)): shutter_window(M,rng,(x,1.3,z),.34,.36,(0,0,1))
    teal_lantern(M,(.28,1.85,-1.98),.95)
    if not FAR: beam(M,[V(.28,2.1,-1.73),V(.28,2.12,-2.0)],.045,PITCH,rng)
    smoke_pipe(M,rng,-2.5,1.45,2.7,4.45)
    rail(M,rng,(-3.75,0,-2.15),(-.9,0,-2.15),3,.85)
    if not FAR:
        net(M,rng,(-3.6,.84,-2.22),(-2.0,.84,-2.22),(-2.05,.1,-2.26),(-3.55,.14,-2.26),5)
        obox(M,(-1.3,.4,-.9),(.55,.045,.17),DECK[0],paint=BOARD)
        for x in (-1.72,-.88): obox(M,(x,.19,-.9),(.05,.19,.14),GREY[0],paint=BOARD)
        barrel_(M,rng,(2.9,0,-2.1),.75)
        for x,z in ((-4.1,1.4),(3.85,-1.9)): reed_tuft(M,rng,x,z,-1.65,9,1.2)

def lake_shed(M,rng):
    """an open-fronted boat shed, a hull up on trestles inside"""
    planks(M,rng,-3.2,3.2,-2.7,2.4)
    stilts(M,rng,(-2.9,-1,1,2.9),(-2.4,-.1,2.1))
    boards(M,rng,(2.75,0,1.95),(-5.5,0,0),(0,0,1),2.35); boards(M,rng,(-2.75,0,1.93),(5.5,0,0),(0,0,-1),2.35,battens=False)
    for x in (-2.75,2.75):
        s=np.sign(x)
        boards(M,rng,(x,0,1.95) if s<0 else (x,0,.1),(0,0,-1.85) if s<0 else (0,0,1.85),(s,0,0),2.35)
        if not FAR: boards(M,rng,(x-s*.02,0,.1) if s<0 else (x-s*.02,0,1.95),(0,0,1.85) if s<0 else (0,0,-1.85),(-s,0,0),2.35,battens=False)
        gable_boards(M,rng,x,s,-2.0,1.95,2.35,4.05,0.)
        for z in (-2.0,.1,1.95): pole(M,[V(x,0,z),V(x+rng.uniform(-.04,.04),1.2,z),V(x,2.4,z)],.12,GREY[1]*.8,6,False)
        beam(M,[V(x,2.38,-2.1),V(x,2.34,0),V(x,2.38,2.05)],.18,GREY[1]*.85,rng)
        if not FAR: beam(M,[V(x,1.75,-2.0),V(x-s*.6,2.3,-2.0)],.1,GREY[1]*.75,rng)
    beam(M,[V(-2.9,2.38,-2.0),V(0,2.22,-2.02),V(2.9,2.38,-2.0)],.2,GREY[1]*.85,rng)
    reed_roof(M,rng,3.45,2.55,2.55,2.3,2.2,4.45,sag=.3)
    for x in (-1.1,1.1):   # trestles
        beam(M,[V(x,.62,-.85),V(x,.62,.55)],.14,GREY[1],rng)
        for z in (-.7,.4): beam(M,[V(x-.25,0,z),V(x,.6,z),V(x+.25,0,z)],.09,GREY[0],rng)
    hull(M,rng,(0,.66,-.15),3.7,1.35,.55,yaw=.06)
    teal_lantern(M,(-2.45,1.85,-2.22),.95)
    if not FAR:
        beam(M,[V(-2.75,2.12,-2.0),V(-2.45,2.14,-2.22)],.045,PITCH,rng)
        net(M,rng,(.9,2.15,1.85),(2.6,2.15,1.85),(2.45,.9,1.82),(1.0,1.0,1.82),5)
        for i in range(3): rod(M,(-2.55+i*.13,0,1.35+i*.18),(-2.62+i*.13,2.1,1.7+i*.05),.028,.028,X("#b89a68"),4,paint=BOARD)
        for x,z in ((-2.0,1.5),(2.2,-1.4)): barrel_(M,rng,(x,0,z),.7)

# ---------------- decks and steps
def lake_deck(M,rng):
    planks(M,rng,-2.,2.,-2.,2.,w=.25)
    stilts(M,rng,(-1.55,1.55),(-1.55,1.55),top=-.18)

def lake_deck_edge(M,rng):
    planks(M,rng,-2.,2.,-.8,.8,w=.267,joints=False)
    stilts(M,rng,(-1.55,1.55),(-.55,.55),top=-.18,brace=False)
    beam(M,[V(-1.55,-1.0,.55),V(1.55,-.3,.55)],.09,GREY[0],rng)
    rail(M,rng,(-1.75,0,-.7),(1.75,0,-.7),2)

def lake_steps(M,rng):
    """a plank ramp: the deck at z=+1.5, the ground 1 m lower at z=-1.5"""
    y=lambda z: -1.0*(1.5-z)/3.0
    for i in range(11):
        a,b=-1.5+i*3/11,-1.5+(i+1)*3/11; c=mix(*DECK,rng.random())
        face(M,[V(-.8,y(a)+.02,a+.012),V(.8,y(a)+.02,a+.012),V(.8,y(b)+.02,b-.012),V(-.8,y(b)+.02,b-.012)],norm(V(0,3,-1)),[c,c*.95,c*1.04,c],BOARD,both=True)
        obox(M,(0,y(a)+.045,a+.05),(.72,.022,.03),GREY[1]*.8,pitch=-.32,paint=BOARD)
    for x in (-.86,.86):
        beam(M,[V(x,-1.08,-1.55),V(x,-.08,1.5)],.19,GREY[1]*.85,rng)
        pts=[V(x*1.04,y(z),z) for z in (-1.45,0,1.45)]
        for p in pts: pole(M,[p+V(0,-1.0,0),p+V(0,.85,0)],.065,GREY[1]*.75,5,False)
        for p,q in zip(pts,pts[1:]): rope(M,[p+V(0,.8,0),(p+q)/2+V(0,.69,0),q+V(0,.8,0)])

# ---------------- the small things
def lake_skiff(M,rng):
    """floats with y=0 on the water; a mooring line to a post at the bow"""
    hull(M,rng,(0,-.2,0),3.6,1.3,.55,oars=True,n=9)
    pole(M,[V(2.15,-1.0,.25),V(2.12,.75,.22)],.09,GREY[1]*.8,6,False)
    rope(M,[V(1.82,.5,0),V(2.0,.28,.14),V(2.12,.6,.22)],.022)
    rod(M,(2.12,.56,.22),(2.12,.66,.22),.12,.12,X("#c2a772"),6,paint=BOARD,cap=False)

def lake_nets(M,rng):
    for x in (-1.5,0,1.5):
        for s in (-1,1): pole(M,[V(x+rng.uniform(-.04,.04),0,s*.4),V(x,1.9,s*.02)],.055,GREY[1]*.85,4,False)
    pole(M,[V(-1.7,1.88,0),V(0,1.83,0),V(1.7,1.88,0)],.055,GREY[1],4,False)
    net(M,rng,(-1.5,1.86,-.1),(-.05,1.84,-.1),(-.15,.45,-.42),(-1.4,.55,-.42),4)
    net(M,rng,(.05,1.84,.1),(1.5,1.86,.1),(1.35,.3,.44),(.2,.35,.44),4,False,X("#8a7448"))
    for i in range(5): lump(M,(-.9+i*.14+rng.uniform(-.03,.03),.07,-.55+rng.uniform(-.1,.1)),.08,lambda p,d: mix(X("#b8683a"),X("#e8a860"),.5+.5*d[1]),rng,0,.08)

def lake_fishrack(M,rng):
    for x in (-1.3,1.3):
        for s in (-1,1): pole(M,[V(x,0,s*.45),V(x,1.95,0)],.065,GREY[1]*.8,5,False)
    for y,z in ((1.93,0),(1.3,-.17),(1.3,.17)):
        pole(M,[V(-1.5,y,z),V(1.5,y+rng.uniform(-.03,.03),z)],.04,GREY[1],5,False)
        for i in range(8 if y>1.5 else 7):
            x=-1.12+i*.32+(0 if y>1.5 else .15); L=rng.uniform(.34,.44)
            c=mix(X("#5c7484"),X("#c07c3c"),rng.random()*.85)
            o=V(x,y-.05,z)
            out=[(0,0),(.045,-.06),(.018,-.1),(.075,-.2),(.05,-L+.06),(0,-L),(-.05,-L+.06),(-.075,-.2),(-.018,-.1),(-.045,-.06)]
            for half,cc in (((0,1,2,3,4,5),c*1.08),((5,6,7,8,9,0),c*.86)):
                face(M,[o+V(out[k][0]*1.5,out[k][1]*1.15,0) for k in half],NF,cc,both=True)

def lake_lamp(M,rng):
    pole(M,[V(0,-.2,0),V(.03,1.2,0),V(0,2.42,0)],.085,GREY[1]*.8,7,False)
    for y in (.06,.14): rod(M,(0,y,0),(0,y+.05,0),.115,.115,X("#c2a772"),7,paint=BOARD,cap=False)
    arm=[V(0,2.3,0),V(0,2.52,-.18),V(0,2.55,-.4),V(0,2.42,-.48)]
    for a,b in zip(arm,arm[1:]): rod(M,a,b,.035,.035,PITCH,5,paint=BOARD,cap=False)
    beam(M,[V(0,1.92,0),V(0,2.48,-.28)],.05,GREY[0],rng)
    rod(M,(0,2.42,-.48),(0,2.36,-.48),.012,.012,PITCH,3)
    teal_lantern(M,(0,2.06,-.48),1.4)
    face(M,[V(-.22,2.52,.12),V(.22,2.52,.12),V(0,2.68,0)],V(0,0,1),REED[1],REEDP,both=True)
    face(M,[V(-.22,2.52,-.12),V(0,2.68,0),V(.22,2.52,-.12)],NF,REED[1],REEDP,both=True)
    for s in (-1,1): face(M,[V(s*.22,2.52,-.12),V(s*.22,2.52,.12),V(0,2.68,0)],norm(V(s,1,0)),REED[0],REEDP,both=True)

def lake_traps(M,rng):
    for c,r,yaw in (((-.5,.3,-.1),.3,.2),((.2,.3,.05),.3,-.3),((.85,.27,-.15),.27,1.3),((-.15,.78,-.05),.27,.5)):
        trap(M,rng,c,r,.66,yaw)
    for i in range(10):
        a=i*.7; r=.24-.008*i
        rope(M,[V(-.95+np.cos(a)*r,.03+i*.008,.35+np.sin(a)*r),V(-.95+np.cos(a+.7)*r,.035+i*.008,.35+np.sin(a+.7)*r)],.03)
    for x,z in ((.55,.45),(.75,.32)): lump(M,(x,.11,z),.12,lambda p,d: mix(X("#b8683a"),X("#e8a860"),.5+.5*d[1]),rng,0,.06)

def lake_bell(M,rng):
    """the fishing bell, under a little reed roof"""
    for x in (-.7,.7):
        pole(M,[V(x,-.2,0),V(x*.95,1.2,0),V(x,2.3,0)],.095,GREY[1]*.8,6,False)
        beam(M,[V(x,1.8,0),V(x*.45,2.2,0)],.08,GREY[0],rng)
    beam(M,[V(-.95,2.28,0),V(0,2.22,0),V(.95,2.28,0)],.16,GREY[1],rng)
    reed_roof(M,rng,.98,.72,.72,2.22,2.22,3.05,sag=.1,hip=.22,rows=3)
    bronze=X("#b08a40"); n=10
    prof=((1.42,.34),(1.5,.3),(1.72,.22),(1.9,.17),(1.99,.09))
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for k in range(n):
            a,b=k*2*np.pi/n,(k+1)*2*np.pi/n
            q=[V(np.cos(a)*r0,y0,np.sin(a)*r0),V(np.cos(b)*r0,y0,np.sin(b)*r0),V(np.cos(b)*r1,y1,np.sin(b)*r1),V(np.cos(a)*r1,y1,np.sin(a)*r1)]
            face(M,q,norm(V(np.cos((a+b)/2),.35,np.sin((a+b)/2))),bronze*(1.25 if k in (6,7) else .85+.12*(k%2)),(-.3,1.))
    for y,r in ((1.45,.335),(1.76,.215)):
        for k in range(n):
            a,b=k*2*np.pi/n,(k+1)*2*np.pi/n; rod(M,(np.cos(a)*r,y,np.sin(a)*r),(np.cos(b)*r,y,np.sin(b)*r),.016,.016,bronze*1.3,3,cap=False)
    face(M,[V(np.cos(k*2*np.pi/n)*.3,1.43,np.sin(k*2*np.pi/n)*.3) for k in range(n)],V(0,-1,0),X("#3a2c18"))
    rod(M,(0,1.99,0),(0,2.2,0),.03,.03,PITCH,4)
    lump(M,(0,1.36,0),.07,lambda p,d: PITCH*(1+.4*d[1]),rng,0,0)
    rope(M,[V(0,1.36,0),V(.05,1.0,-.05),V(.6,.75,-.08),V(.68,.9,-.09)],.022)

NAMES=("lake_house_a","lake_house_b","lake_house_c","lake_shed","lake_deck","lake_deck_edge","lake_steps","lake_skiff","lake_nets","lake_fishrack","lake_lamp","lake_traps","lake_bell")
STAND=("lake_house_a","lake_house_b","lake_house_c","lake_shed")
