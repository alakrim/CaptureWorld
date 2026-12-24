"""Saltwell in the dunes, and the small camps by coast and lake. y=0 is the ground (or the water). Fronts face -Z."""
from prop_lake import *

FAR=0   # set by the stand-in pass
DRIFT=(X("#8d8172"),X("#c9bca4")); SAIL=X("#e6d7b4"); SAILP=X("#c4683e"); WILLOW=(X("#9a6a2c"),X("#c9a046")); CORD=X("#b89a64")
CL=(-.45,.2)   # cloth

# ---------------- camp pieces
def drift(M,rng,pts,r,col=None,sides=6,taper=.8):
    """a bleached, crooked stick"""
    col=mix(*DRIFT,rng.random()) if col is None else col
    pts=[V(*p) for p in pts]
    if len(pts)==2 and not FAR:
        a,b=pts; j=np.linalg.norm(b-a)*.025
        pts=[a,mix(a,b,.5)+V(rng.uniform(-j,j),rng.uniform(-j,j),rng.uniform(-j,j)),b]
    pole(M,pts,list(np.linspace(r,r*taper,len(pts))),col,sides,False,True)

def lash(M,p,r=.1,a=(0,1,0)):
    """a few turns of cord round a joint"""
    if FAR: return
    p=V(*p); a=norm(V(*a))
    rod(M,p-a*.06,p+a*.06,r,r,CORD,6,paint=BOARD,cap=False)

def cloth(M,rng,a,b,c,d,col,sag=0.,dirn=(0,0,1),n=4,m=3,stripe=None,sway=0.):
    """a sheet of cloth between four corners (a b along the top, d c along the foot), bellied towards dirn"""
    a,b,c,d,dirn=V(*a),V(*b),V(*c),V(*d),norm(V(*dirn))
    if FAR: n,m=max(2,n//2),2 if FAR==1 else 1
    def pt(u,v): return mix(mix(a,b,u),mix(d,c,u),v)+dirn*sag*np.sin(np.pi*u)*np.sin(np.pi*max(.08,min(.92,v)))
    for i in range(n):
        for j in range(m):
            q=[pt(i/n,j/m),pt((i+1)/n,j/m),pt((i+1)/n,(j+1)/m),pt(i/n,(j+1)/m)]
            nn=norm(np.cross(q[1]-q[0],q[3]-q[0])+V(1e-6,0,0))
            if np.dot(nn,dirn)<0: nn=-nn
            cc=(col if stripe is None or i%2==0 else stripe)*(.94+.1*rng.random())
            face(M,q,nn,cc,CL,both=True,sway=np.array([j,j,j+1,j+1])*sway/m if sway else None)

def basket_(M,rng,c,r,h,fill=1.,col=None):
    """a woven basket: rings over upright stakes; fill<1 leaves it half made"""
    c=V(*c); k=8 if not FAR else 5
    P=lambda i,y,rr: c+V(np.cos(i*2*np.pi/k)*rr,y,np.sin(i*2*np.pi/k)*rr)
    rows=max(1,int(4*fill))
    for j in range(rows):
        y0,y1=h*fill*j/rows,h*fill*(j+1)/rows
        r0,r1=r*(.72+.28*np.sin(np.pi*.7*y0/h+.15)),r*(.72+.28*np.sin(np.pi*.7*y1/h+.15))
        for i in range(k):
            cc=mix(*WILLOW,.9 if (i+j)%2 else .25)
            face(M,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],norm(P(i+.5,y0,1)-c-V(0,y0,0)),cc,BOARD,both=fill<1)
    face(M,[P(i,.02 if fill<1 else h*.8,r*(.74 if fill<1 else .98)) for i in range(k)],V(0,1,0),WILLOW[0]*.6,BOARD)
    if fill<1:
        for i in range(k): strip(M,P(i,y1,r1),P(i,h*1.25,r1*1.45),norm(P(i,0,1)-c),.03,WILLOW[1])
    else:
        for i in range(k): rod(M,P(i,h,r1),P(i+1,h,r1),.028,.028,WILLOW[0],4,paint=BOARD,cap=False)

def camp_willow(M,rng):
    """two drying frames hung with withies, and the basket weaver's corner"""
    for fx,fz,yaw in ((-1.25,.75,.18),(1.3,.95,-.25)):
        with turned(M,yaw,(fx,0,fz)):
            for x in (-.95,.95):
                for s in (-1,1): drift(M,rng,[(x,0,s*.42),(x,1.85,-s*.03)],.065)
                lash(M,(x,1.72,0),.11)
            for y,z in ((1.74,0),(1.05,-.2)): drift(M,rng,[(-1.15,y,z),(1.15,y,z)],.045)
            for y,z,n,L in ((1.72,0,9,1.15),(1.03,-.22,8,.75)):
                for i in range(n):
                    x=-.82+1.64*i/(n-1); c=mix(*WILLOW,rng.random())
                    if rng.random()<.25: c=mix(c,X("#7c8a3a"),.6)
                    for t in range(3 if not FAR else 1):
                        dx,dz=rng.uniform(-.07,.07),rng.uniform(-.06,.06)
                        strip(M,(x,y,z-.04),(x+dx,y-L*rng.uniform(.8,1),z-.06+dz),(0,0,-1),.028 if not FAR else .1,c*rng.uniform(.9,1.15))
                    lash(M,(x,y,z),.055,(1,0,0))
    # the weaver's place: a mat, a stool, work in hand
    face(M,[V(-1.0,.025,-1.55),V(.85,.025,-1.55),V(.85,.025,-.35),V(-1.0,.025,-.35)],V(0,1,0),X("#b8945a"),CL)
    for i in range(6): strip(M,(-1.0+i*.37,.032,-1.55),(-1.0+i*.37,.032,-.35),(0,1,0),.07,X("#8a6434"))
    rod(M,(-.55,.3,-.55),(-.55,.38,-.55),.27,.27,X("#8a6a44"),9,paint=BOARD)
    for a in (0,2.1,4.2): drift(M,rng,[(-.55+np.cos(a)*.22,0,-.55+np.sin(a)*.22),(-.55+np.cos(a)*.12,.32,-.55+np.sin(a)*.12)],.04)
    basket_(M,rng,(.15,.03,-.95),.34,.42,.55)
    basket_(M,rng,(1.45,0,-.8),.36,.5)
    basket_(M,rng,(1.95,0,-.25),.26,.34)
    basket_(M,rng,(1.35,.42,-.82),.24,.26)
    rod(M,(-1.75,0,-.75),(-1.75,.45,-.75),.27,.32,mix(*DRIFT,.2),9,paint=BOARD,cap=False)   # soaking tub
    for y in (.1,.36): rod(M,(-1.75,y,-.75),(-1.75,y+.05,-.75),.3+y*.05,.3+y*.05,X("#4c4a44"),9,cap=False)
    for i in range(16):
        a=rng.uniform(0,6.28); r=rng.uniform(0,.2); x,z=-1.75+np.cos(a)*r,-.75+np.sin(a)*r
        strip(M,(x,.3,z),(x+np.cos(a)*.3,rng.uniform(1.2,1.6),z+np.sin(a)*.3),(np.cos(a),0,np.sin(a)-.6),.03,mix(*WILLOW,rng.random()))

def camp_raft(M,rng):
    """the rope ferry: seven logs, a plank deck at y=.35, rails along the sides, open fore and aft"""
    for i in range(7):
        x=-1.32+i*.44; c=mix(X("#6a4a30"),X("#8a6a48"),rng.random()); d=rng.uniform(-.08,.08)
        pole(M,[V(x,.03,-2.0+d),V(x,.02,0),V(x,.04,2.0+d)],.22,c,8,False,True)
        for z in (-2.0+d,2.0+d):
            face(M,[V(x+np.cos(a)*.21,.03+np.sin(a)*.21,z+np.sign(z)*.012) for a in np.linspace(0,6.28,9)[:-1]],V(0,0,np.sign(z)),X("#c49c68"),BOARD)
    for z in (-1.6,0,1.6):
        drift(M,rng,[(-1.55,.24,z),(1.55,.24,z)],.07)
        for x in (-1.32,0,1.32): lash(M,(x,.2,z),.25,(0,0,1))
    planks(M,rng,-1.4,1.4,-1.85,1.85,y=.35,w=.3)
    for x in (-1.42,1.42):
        for z in (-1.55,0,1.55): drift(M,rng,[(x,.3,z),(x,1.25,z)],.06)
        drift(M,rng,[(x,1.22,-1.75),(x,1.26,0),(x,1.22,1.75)],.05,taper=1.)
        rope(M,[(x,.78,-1.55),(x,.68,-.78),(x,.78,0),(x,.68,.78),(x,.78,1.55)],.03)
    for z in (-1.75,1.75):   # the guide posts that ride the ferry rope
        drift(M,rng,[(1.3,.3,z),(1.3,1.5,z)],.09)
        rod(M,(1.3,1.5,z-.07),(1.3,1.5,z+.07),.13,.13,IRONQ_,8)
    rope(M,[(1.3,1.63,-3.0),(1.3,1.62,-1.75),(1.3,1.45,0),(1.3,1.62,1.75),(1.3,1.63,3.0)],.035)
    for i in range(3):
        r=.26-i*.045
        pts=[(-.95+np.cos(a)*r,.39+i*.05,1.25+np.sin(a)*r) for a in np.linspace(0,6.28,11)]
        rope(M,pts,.035)

def camp_ferrypost(M,rng):
    """the landing post: a winch with the ferry rope wound on it, and a lantern on top"""
    drift(M,rng,[(0,-.4,.25),(.03,1.1,.24),(0,2.45,.25)],.19,sides=9,taper=.82)
    for s in (-1,1):
        drift(M,rng,[(s*.75,-.1,.35),(s*.1,1.15,.26)],.09)
        drift(M,rng,[(s*.52,0,-.28),(s*.5,1.05,-.25)],.11)   # winch cheeks
        drift(M,rng,[(s*.5,.55,-.25),(s*.12,.55,.22)],.07)
    rod(M,(-.66,.85,-.25),(.66,.85,-.25),.05,.05,IRONQ_,8)
    rod(M,(-.42,.85,-.25),(.42,.85,-.25),.17,.17,mix(*DRIFT,.2),10,paint=BOARD)
    for i in range(9): rod(M,(-.3+i*.07,.85,-.25),(-.3+i*.07+.06,.85,-.25),.215,.215,CORD*(.86+.2*(i%2)),10,paint=BOARD,cap=False)
    for s in (-1,1):   # crank handles
        a=(s*.66,.85,-.25); b=(s*.68,.85+s*.3,-.25-.1)
        rod(M,a,b,.035,.035,IRONQ_,6); rod(M,b,(s*.92,.85+s*.3,-.35),.04,.04,mix(*DRIFT,.7),6,paint=BOARD)
    rope(M,[(.05,.98,-.42),(.04,1.3,-1.0),(0,1.55,-2.2)],.035)
    rope(M,[(.1,1.0,-.25),(.14,2.0,.08),(0,2.25,.15)],.035); lash(M,(0,2.18,.25),.21)
    drift(M,rng,[(0,2.3,.25),(.55,2.5,.18)],.06)
    rope(M,[(.5,2.47,.18),(.5,2.26,.18)],.015,X("#3a3430"))
    lantern(M,(.5,2.08,.18),1.15,.9)

def shell_fan(M,rng,c,r,yaw,pitch,col,big=True):
    """a ribbed scallop as big as a table top, hinge at c"""
    c=V(*c); f=V(np.sin(yaw)*np.cos(pitch),np.sin(pitch),-np.cos(yaw)*np.cos(pitch))
    s=norm(np.cross(f,V(0,1,0))); up=norm(np.cross(s,f)); up=up if up[1]>0 else -up
    k=(7 if big else 5) if not FAR else 4
    pt=lambda i,t: c+(f*np.cos((i/k-.5)*2.3)+s*np.sin((i/k-.5)*2.3))*r*t+up*(r*.34*np.sin(np.pi*min(1,t*.85))+(r*.07 if int(round(i*2))%2 else 0))
    for i in range(k):
        for t0,t1 in (((0,.55),(.55,1.)) if big else ((0,1.),)):
            cc=col*(1.06 if t0 else .88)*(.94+.12*rng.random())
            a,b,m0,m1=pt(i,max(t0,.04)),pt(i+1,max(t0,.04)),pt(i+.5,max(t0,.04)),pt(i+.5,t1*1.04)
            face(M,[a,m0,m1,pt(i,t1)],norm(up-s*.4),cc*1.05,(-.3,1.),both=big)
            face(M,[m0,b,pt(i+1,t1),m1],norm(up+s*.4),cc*.88,(-.3,1.),both=big)

def shell_cone(M,rng,c,L,r,yaw,tilt,col):
    """a coiled horn shell: rings narrowing to a point, banded"""
    c=V(*c); d=V(np.cos(yaw)*np.cos(tilt),np.sin(tilt),np.sin(yaw)*np.cos(tilt))
    pts=[c+d*L*t for t in (0,.12,.34,.52,.68,.82,1.)]
    rads=[r*.62,r,r*.7,r*.62,r*.42,r*.3,r*.03]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        rod(M,a,b,rads[i],rads[i+1]*(.86 if i else 1),col*(1.1 if i%2 else .88),9 if not FAR else 5,paint=(-.3,1.),cap=False)
        if i: rod(M,a-d*.03,a+d*.04,rads[i]*1.1,rads[i]*1.04,col*1.18,9 if not FAR else 5,paint=(-.3,1.),cap=False)
    face(M,[c+(norm(np.cross(d,V(0,1,0)))*np.cos(a)+norm(np.cross(np.cross(d,V(0,1,0)),d))*np.sin(a))*r*.6 for a in np.linspace(0,6.28,9)[:-1]],-d,X("#d8807a"),(-.3,1.))

def camp_shellheap(M,rng):
    """great shells thrown up in a heap, with a worn step to sit on in front"""
    cols=[X(c) for c in ("#efd9c0","#e6b49a","#d9c4d0","#f2e6d0","#c9a890")]
    for i in range(16):   # the dark core of small stuff
        a=rng.uniform(0,6.28); r=rng.uniform(0,1.0)
        lump(M,(np.cos(a)*r,.12+rng.random()*.75*(1.15-r),.35+np.sin(a)*r*.6),rng.uniform(.26,.44),lambda p,d: X("#d8bc9c")*(1+.2*d[1]),rng,0,.25,0,.65)
    for i,(x,y,z,r,yaw,pit) in enumerate(((-.9,.15,.1,.85,-.6,.5),(.85,.2,.15,.8,.8,.55),(0,.75,.55,.85,3.14,.75),(-.3,.55,.1,.6,.1,.9),(1.1,.05,-.35,.55,1.7,.25),(-1.25,.05,-.35,.5,-1.9,.2),(.35,.9,.25,.55,.5,.8),(-.75,.3,.8,.7,-2.4,.5),(.8,.3,.85,.65,2.3,.45))):
        shell_fan(M,rng,(x,y,z),r,yaw,pit,cols[i%5])
    shell_cone(M,rng,(.25,1.0,.35),1.0,.3,-.4,.75,X("#e8c8a8"))
    shell_cone(M,rng,(-1.35,.22,.5),.95,.26,2.7,.15,X("#d8a890"))
    shell_cone(M,rng,(1.45,.16,.45),.8,.2,.5,.12,X("#c8b4c4"))
    for i in range(14):
        a=rng.uniform(0,6.28); x,z=np.cos(a)*rng.uniform(1.2,1.75),.25+np.sin(a)*rng.uniform(.8,1.3)
        if z<-.45 and abs(x)<1.: continue
        shell_fan(M,rng,(x,.02,z),rng.uniform(.16,.3),rng.uniform(0,6.28),rng.uniform(.05,.3),cols[i%5],False)
    for x in (-.6,.6): obox(M,(x,.16,-.85),(.16,.16,.22),mix(*DRIFT,.2),yaw=rng.uniform(-.1,.1),paint=BOARD)
    pole(M,[V(-.95,.39,-.86),V(0,.385,-.84),V(.95,.39,-.86)],.09,mix(*DRIFT,.75),7,False,True)
    obox(M,(0,.45,-.85),(.9,.03,.24),mix(*DRIFT,.85),paint=BOARD)

def camp_ladder(M,rng):
    """a lookout of driftwood: four leaning legs, an open platform at 4.6 m, a ladder up the front and a rag flying"""
    H_=4.6; at=lambda sx,sz,y: (sx*(1.35-.5*y/H_),y,sz*(1.35-.5*y/H_))
    for sx in (-1,1):
        for sz in (-1,1):
            drift(M,rng,[(sx*1.38,-.15,sz*1.38),(sx*1.1,2.3,sz*1.1),(sx*.85,H_,sz*.85),(sx*.8,H_+1.0,sz*.8)],.14,sides=7,taper=.6)
    for y0,y1 in ((.5,2.35),(2.35,4.2)):
        for a,b in (((-1,1),(1,1)),((-1,-1),(-1,1)),((1,1),(1,-1))):
            drift(M,rng,[at(*a,y0),at(*b,y1)],.065); drift(M,rng,[at(*a,y1),at(*b,y1)],.06)
            if not FAR: lash(M,at(*a,y1),.15)
    drift(M,rng,[at(-1,-1,2.35),at(1,-1,2.35)],.06)
    planks(M,rng,-1.1,1.1,-1.0,1.0,y=H_,w=.28)
    for z in (-.85,.85): drift(M,rng,[(-1.2,H_-.14,z),(1.2,H_-.14,z)],.08)
    for a,b in (((-1,1),(1,1)),((-1,-1),(-1,1)),((1,1),(1,-1))):
        drift(M,rng,[at(*a,H_+.85),at(*b,H_+.82)],.055)
        rope(M,[at(*a,H_+.45),(V(*at(*a,H_+.45))+V(*at(*b,H_+.45)))/2-V(0,.1,0),at(*b,H_+.45)],.028)
    for x in (-.34,.34): drift(M,rng,[(x,0,-1.9),(x,H_+.75,-.92)],.06,taper=.95)
    for i in range(1,15):
        y=i*.33; z=-1.9+.98*y/(H_+.75)
        drift(M,rng,[(-.42,y,z),(.42,y,z)],.038)
    drift(M,rng,[(.8,H_+.8,.8),(.86,6.55,.86)],.06)
    cloth(M,rng,(.88,6.5,.86),(2.0,6.3,.95),(1.75,6.02,1.0),(.9,5.95,.86),SAILP,.12,n=4,m=2,sway=.5)

def camp_driftwall(M,rng):
    """a wind screen: crooked posts, patched sailcloth lashed between them, sticks woven along the foot"""
    xs=(-1.5,-.5,.55,1.5); zs=(-.12,.1,.14,-.1); hs=(1.95,1.75,2.15,1.8)
    for x,z,h in zip(xs,zs,hs):
        drift(M,rng,[(x,-.15,z),(x+rng.uniform(-.08,.08),h*.55,z),(x+rng.uniform(-.1,.1),h,z)],.085,taper=.6)
    for i in range(3):
        x0,x1,z0,z1=xs[i],xs[i+1],zs[i],zs[i+1]; t0,t1=min(hs[i],hs[i+1])-.18,min(hs[i],hs[i+1])-.28
        cloth(M,rng,(x0+.05,t0,z0),(x1-.05,t1,z1),(x1-.08,.62,z1),(x0+.08,.55,z0),SAIL if i!=1 else SAILP,.17,n=4,m=3)
        for x,y,z in ((x0,t0,z0),(x1,t1,z1),(x0,.57,z0),(x1,.63,z1)): lash(M,(x,y,z),.11)
    if not FAR:
        cloth(M,rng,(-1.25,1.2,.035),(-.85,1.18,.09),(-.88,.82,.09),(-1.22,.85,.035),mix(SAIL,SAILP,.45),n=2,m=2,dirn=(0,0,-1))
    for k,y in enumerate((.12,.27,.43)):
        drift(M,rng,[(-1.7,y,-.12+.05*k),(-.5,y+.03,.02+.1*(-1)**k),(.55,y,.22-.1*(-1)**k),(1.7,y+.02,-.12)],.075,taper=.7)

def camp_hut(M,rng):
    """driftwood walls under an upturned boat"""
    hx,hz,h=1.85,1.15,1.55
    for x0,z0,ux,uz,n in ((-hx,-hz,1,0,NF),(hx,hz,-1,0,V(0,0,1)),(-hx,hz,0,-1,V(-1,0,0)),(hx,-hz,0,1,V(1,0,0))):
        L=2*hx if ux else 2*hz; u=V(ux,0,uz); k=int(L/(.24 if not FAR else .75))
        o=V(x0,0,z0)
        for i in range(k):
            a,b=o+u*(L*i/k),o+u*(L*(i+1)/k-(.015 if not FAR else 0)); mid=(a+b)/2
            top=h+rng.uniform(-.04,.2); y0=0.
            if n[2]<0 and abs(mid[0]-.55)<.5: y0=1.42   # the doorway
            face(M,[a+V(0,y0,0),b+V(0,y0,0),b+V(0,top,0),a+V(0,top+rng.uniform(-.07,.07),0)],n,mix(*DRIFT,rng.random())*.95,BOARD,both=True)
        drift(M,rng,[tuple(o-u*.12+n*.06+V(0,h-.1,0)),tuple(o+u*(L+.12)+n*.06+V(0,h-.14,0))],.06)
        drift(M,rng,[tuple(o+n*.05),tuple(o+n*.05+V(0,h+.2,0))],.1)
    # the boat, keel up
    n=10 if not FAR else 6 if FAR==1 else 4
    Lh,B,D=4.9,3.1,1.25; wood=X("#2f7a7c"); 
    def sec(t):
        w=B/2*np.sin(np.pi*(t*.86+.07))**.6; lift=.34*(2*t-1)**4
        return [(w*1.04,h+.02+lift),(w*.93,h+.02+lift+D*.34),(w*.6,h+lift*.6+D*.78),(0.,h+lift*.35+D)]
    xs=[-Lh/2+Lh*i/n for i in range(n+1)]; S=[sec(i/n) for i in range(n+1)]
    for i in range(n):
        for s in (-1,1):
            for k in range(3):
                q=[V(xs[i],S[i][k][1],s*S[i][k][0]),V(xs[i+1],S[i+1][k][1],s*S[i+1][k][0]),V(xs[i+1],S[i+1][k+1][1],s*S[i+1][k+1][0]),V(xs[i],S[i][k+1][1],s*S[i][k+1][0])]
                nn=norm(np.cross(q[1]-q[0],q[3]-q[0])+V(0,1e-6,0)); nn=nn if nn[1]*.5+nn[2]*s>0 else -nn
                face(M,q,nn,(wood if k else X("#e2d8bc")*.9)*(.88+.22*rng.random())*(1-.06*(k==2)),BOARD,both=True)
            drift(M,rng,[(xs[i],S[i][0][1],s*S[i][0][0]),(xs[i+1],S[i+1][0][1],s*S[i+1][0][0])],.06,mix(*DRIFT,.85),4,1.)
        drift(M,rng,[(xs[i],S[i][3][1]+.02,0),(xs[i+1],S[i+1][3][1]+.02,0)],.075,X("#5a3e2a"),5,1.)
    for i,s in ((0,-1),(n,1)):
        w=S[i]; face(M,[V(xs[i],y,z) for z,y in w]+[V(xs[i],y,-z) for z,y in w[-2::-1]],V(s,0,0),wood*.75,BOARD,both=True)
    cloth(M,rng,(.08,1.46,-hz-.04),(1.02,1.46,-hz-.04),(.95,.1,-hz-.12),(.45,.18,-hz-.2),SAIL,.07,(0,0,-1),3,3)
    drift(M,rng,[(.02,0,-hz-.06),(.05,1.52,-hz-.06)],.08); drift(M,rng,[(1.08,0,-hz-.06),(1.06,1.52,-hz-.06)],.08)
    drift(M,rng,[(-.08,1.48,-hz-.08),(1.18,1.5,-hz-.08)],.075)
    face(M,[V(-1.22,.72,-hz-.02),V(-.62,.72,-hz-.02),V(-.62,1.18,-hz-.02),V(-1.22,1.18,-hz-.02)],NF,X("#ffcc70"),(0,0),glow=.45)
    for y in (.7,1.2): drift(M,rng,[(-1.32,y,-hz-.05),(-.52,y,-hz-.05)],.05)
    for x in (-1.24,-.92,-.6): drift(M,rng,[(x,.68,-hz-.05),(x,1.22,-hz-.05)],.028)
    rope(M,[(1.35,1.5,-hz-.06),(1.35,1.34,-hz-.1)],.015,X("#3a3430"))
    lantern(M,(1.35,1.17,-hz-.1),1.,.9)
    if not FAR:
        barrel_(M,rng,(-2.2,0,-.6),.75)
        for x,z in ((2.15,.5),(2.2,-.1)): basket_(M,rng,(x,0,z),.26,.34)

CAMP=("camp_willow","camp_raft","camp_ferrypost","camp_shellheap","camp_ladder","camp_driftwall","camp_hut")
NAMES=CAMP
STAND=("camp_ladder","camp_hut","camp_driftwall")
IRONQ_=X("#3a3a40")
