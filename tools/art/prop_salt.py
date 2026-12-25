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

# ---------------- Saltwell: salt brick and clay, blue doors, flat roofs and domes
OCHRE=(X("#c4803e"),X("#e8b066")); SALT=X("#f4e8d0"); BLUE=X("#2457a8"); BLUE2=X("#4a86d0"); CLAYD=X("#8a5430"); TERRA=X("#b4582e")
SAFFRON=X("#e8a032"); RED=X("#a83c34")
CLAY=(-.75,1.); LIME=(-.32,1.)

def ring(cx,cz,hx,hz,rc,n=4):
    """a rounded rectangle, or a circle when rc = hx = hz: [(point, outward normal)] going round"""
    if FAR: n=2 if FAR==1 else 1
    out=[]
    for sx,sz,a0 in ((1,-1,-np.pi/2),(1,1,0),(-1,1,np.pi/2),(-1,-1,np.pi)):
        for i in range(n+1):
            a=a0+i*np.pi/2/n; d=V(np.cos(a),0,np.sin(a))
            p=V(cx+sx*(hx-rc),0,cz+sz*(hz-rc))+d*rc
            if not out or np.linalg.norm(p-out[-1][0])>1e-3: out.append((p,d))
    if np.linalg.norm(out[0][0]-out[-1][0])<1e-3: out.pop()
    return out

def walls(M,rng,cx,cz,hx,hz,rc,y0,y1,batter=.04,n=4,foot=True,col=None):
    """thick rendered walls leaning a little inwards, salt bloom creeping up the foot"""
    H_=y1-y0; ys=[0,.14,.4,.7,1.] if not FAR else [0,.4,1.] if FAR==1 else [0,1.]
    if not foot: ys=[0,.5,1.] if not FAR else [0,1.]
    base=mix(*OCHRE,rng.uniform(.35,.8)) if col is None else col
    R=[]
    for t in ys:
        k=1-batter*t; R.append([(V(cx,y0+H_*t,cz)+(p-V(cx,0,cz))*V(k,0,k),d) for p,d in ring(cx,cz,hx,hz,rc,n)])
    m=len(R[0])
    tint=[[mix(base,OCHRE[int(rng.random()<.5)],rng.uniform(0,.45)) for _ in range(m)] for _ in ys]
    for j,t in enumerate(ys):
        if foot and t<.15: tint[j]=[mix(c,SALT,(.55 if t==0 else .25)*rng.uniform(.4,1.2)) for c in tint[j]]
    for j in range(len(ys)-1):
        for i in range(m):
            k=(i+1)%m; a,b,c,d=R[j][i],R[j][k],R[j+1][k],R[j+1][i]
            face(M,[a[0],b[0],c[0],d[0]],[a[1],b[1],c[1],d[1]],[tint[j][i],tint[j][k],tint[j+1][k],tint[j+1][i]],CLAY)
    if foot and not FAR:   # bare salt bricks where the render has fallen
        P=ring(cx,cz,hx,hz,rc,n)
        for i in range(m):
            a,b=R[0][i][0],R[0][(i+1)%m][0]; L=np.linalg.norm(b-a)
            if L<1.2: continue
            t=(b-a)/L; nn=R[0][i][1]
            for _ in range(max(1,int(L/2.2))):
                s0=rng.uniform(.1,L-.9); y=y0+rng.uniform(.12,.55*H_)
                for r in range(2):
                    for q in range(2):
                        if rng.random()<.2: continue
                        o=a+t*(s0+q*.34+r*.16); o=V(o[0],y+r*.17,o[2])
                        lean=V(cx-o[0],0,cz-o[2])*batter*(y-y0)/H_
                        o=o+lean+nn*.025
                        face(M,[o,o+t*.31,o+t*.31+V(0,.14,0),o+V(0,.14,0)],nn,mix(SALT,OCHRE[1],rng.uniform(.25,.7)),LIME)
    return base

def flat(M,rng,cx,cz,hx,hz,rc,y,col=None,n=4):
    face(M,[V(p[0],y,p[2]) for p,_ in ring(cx,cz,hx,hz,rc,n)][::-1],V(0,1,0),mix(*OCHRE,.55)*1.04 if col is None else col,CLAY)

def parapet(M,rng,cx,cz,hx,hz,rc,y,h=.55,t=.26,n=4,gap=None):
    """a low round-shouldered wall round a roof, capped white; gap(point) leaves an opening"""
    O=ring(cx,cz,hx+.03,hz+.03,rc,n); I=ring(cx,cz,hx-t,hz-t,max(.05,rc-t),n)
    if len(O)!=len(I): I=ring(cx,cz,hx-t,hz-t,rc*.6,n)
    pairs=list(zip(O,I)); m=len(pairs)
    for i in range(m):
        (a,ai),(b,bi)=pairs[i],pairs[(i+1)%m]
        L=np.linalg.norm(b[0]-a[0]); k=max(1,int(L/(.8 if not FAR else 9)))
        for j in range(k):
            u,v=j/k,(j+1)/k
            p,q,pi,qi=mix(a[0],b[0],u),mix(a[0],b[0],v),mix(ai[0],bi[0],u),mix(ai[0],bi[0],v)
            if gap is not None and gap((p+q)/2): continue
            up=V(0,y+h,0); lo=V(0,y-.06,0); c=mix(*OCHRE,rng.uniform(.4,.9))
            face(M,[p+lo,q+lo,q+up,p+up],[a[1],b[1],b[1],a[1]],c,CLAY)
            face(M,[pi+lo,qi+lo,qi+up,pi+up],-a[1],c*.82,CLAY)
            mid,midq=(p+pi)/2+V(0,h+.12,0),(q+qi)/2+V(0,h+.12,0)
            face(M,[p+up+a[1]*.04,q+up+b[1]*.04,midq+V(0,y,0),mid+V(0,y,0)],norm(a[1]+V(0,1.2,0)),SALT,LIME)
            face(M,[pi+up-a[1]*.02,qi+up-b[1]*.02,midq+V(0,y,0),mid+V(0,y,0)],norm(-a[1]+V(0,1.2,0)),SALT*.9,LIME)
            if gap is not None:   # close the cut ends
                for s,e,ei,em,dd in ((u,p,pi,mid,p-q),(v,q,qi,midq,q-p)):
                    if gap(e+norm(dd)*.4): face(M,[e+lo,ei+lo,ei+up,em+V(0,y,0),e+up],norm(dd),c*.9,CLAY)

def dome(M,rng,cx,cz,r,y,h=None,col=None,ribs=0,n=16,finial=True,neck=True,point=.12):
    """a lime-washed dome, drawn up to a soft point; ribs stand proud of it"""
    h=r if h is None else h; col=SALT if col is None else col
    if FAR: n=10 if FAR==1 else 7
    lat=(7 if r>1.5 else 5) if not FAR else 4 if FAR==1 else 3
    def pt(u,v,out=0.):
        a=u*2*np.pi; t=v*np.pi/2
        rr=np.cos(t)*(r+out); yy=y+np.sin(t)*(h+out)+point*h*v**6
        return V(cx+np.cos(a)*rr,yy,cz+np.sin(a)*rr)
    def nn(u,v):
        a=u*2*np.pi; t=v*np.pi/2
        return norm(V(np.cos(a)*np.cos(t)/r,np.sin(t)/h,np.sin(a)*np.cos(t)/r))
    tone=[rng.uniform(.93,1.05) for _ in range(n)]
    for i in range(n):
        for j in range(lat):
            u0,u1,v0,v1=i/n,(i+1)/n,j/lat,(j+1)/lat
            cc=[col*tone[i]*(.9+.12*v) for v in (v0,v0,v1,v1)]
            face(M,[pt(u0,v0),pt(u1,v0),pt(u1,v1),pt(u0,v1)],[nn(u0,v0),nn(u1,v0),nn(u1,v1),nn(u0,v1)],cc,LIME)
    if ribs:
        w=.028 if r>3 else .045
        for i in range(ribs):
            u=(i+.5)/ribs
            for j in range(lat):
                v0,v1=j/lat,(j+1)/lat; wa,wb=w*(1-.55*v0),w*(1-.55*v1); o=r*.035
                c=mix(TERRA,OCHRE[0],.3)
                T0,T1=pt(u,v0,o),pt(u,v1,o)
                face(M,[pt(u-wa/2,v0),T0,T1,pt(u-wb/2,v1)],norm(nn(u-w,v0)+nn(u,v0)),c*1.08,CLAY,both=True)
                face(M,[T0,pt(u+wa/2,v0),pt(u+wb/2,v1),T1],norm(nn(u+w,v0)+nn(u,v0)),c*.92,CLAY,both=True)
    if neck:   # a drum band where the dome sits
        m=16 if not FAR else 8
        for i in range(m):
            a,b=i*2*np.pi/m,(i+1)*2*np.pi/m
            P=lambda an,yy,rr: V(cx+np.cos(an)*rr,yy,cz+np.sin(an)*rr)
            face(M,[P(a,y-.16,r*1.06),P(b,y-.16,r*1.06),P(b,y+.08,r*1.04),P(a,y+.08,r*1.04)],norm(P((a+b)/2,0,1)-V(cx,0,cz)),TERRA*(1.08 if i%2 else .96),CLAY)
            face(M,[P(a,y+.08,r*1.04),P(b,y+.08,r*1.04),P(b,y+.12,r*.95),P(a,y+.12,r*.95)],V(0,1,0),SALT*.9,LIME)
    if finial:
        top=y+h*(1+point)
        rod(M,(cx,top-.06,cz),(cx,top+.55,cz),.05,.02,IRONQ_,6)
        for yy,rr in ((top+.12,.15),(top+.34,.09)): lump(M,(cx,yy,cz),rr,lambda q,d: BLUE2*(1+.3*d[1]),rng,0,.02)

def arch_shape(c,t,n,w,h,d,k=8,pt=.18):
    """outline of a pointed-round arch: foot at c, half width w, total height h, pushed d along n"""
    if FAR: k=4 if FAR==1 else 2
    sh=h-w*(1+pt)
    out=[c+t*-w+n*d,c+t*w+n*d]
    for i in range(k+1):
        a=np.pi*i/k; out.append(c+t*(np.cos(a)*w)+V(0,sh+np.sin(a)*w+pt*w*(1-abs(2*i/k-1))**2,0)+n*d)
    return out

def blue_door(M,rng,c,w=.6,h=2.3,n=NF,porch=True):
    """a blue plank door in a thick white-edged arch"""
    c=V(*c); n=V(*n); t=np.cross(V(0,1,0),n)
    O=arch_shape(c,t,n,w+.28,h+.3,.2); I=arch_shape(c,t,n,w,h,.2)
    for i in range(1,len(O)):
        j=(i+1)%len(O)
        face(M,[O[i],O[j],I[j],I[i]],n,SALT*(.94+.1*rng.random()),LIME)
        face(M,[O[i],O[j],O[j]-n*.4,O[i]-n*.4],norm((O[i]+O[j])/2-c-V(0,h*.5,0)),mix(*OCHRE,.6),CLAY,both=True)
        face(M,[I[i],I[j],I[j]-n*.12,I[i]-n*.12],norm(c+V(0,h*.5,0)-(I[i]+I[j])/2),SALT*.82,LIME,both=True)
    D=arch_shape(c,t,n,w,h,.09)
    face(M,D,n,[BLUE*(.85 if p[1]-c[1]<h*.4 else 1.08) for p in D],BOARD)
    if FAR: return
    for i in range(-2,3): strip(M,c+t*(i*w*.4)+n*.1,c+t*(i*w*.4)+V(0,h-w*.35,0)+n*.1,n,.02,BLUE*.55)
    for y in (.35,h-w-.15):
        strip(M,c+t*-w*.95+V(0,y,0)+n*.11,c+t*w*.95+V(0,y,0)+n*.11,n,.09,BLUE2)
        for i in range(-2,3): lump(M,c+t*(i*w*.38)+V(0,y,0)+n*.13,.028,lambda p,d: SALT,rng,0,0)
    lump(M,c+t*(w*.45)+V(0,h*.45,0)+n*.14,.06,lambda p,d: GOLD[1]*(1+.2*d[1]),rng,0,.02)
    obox(M,c+n*.32+V(0,.06,0),np.abs(t)*(w+.4)+V(0,.06,0)+np.abs(n)*.2,mix(*OCHRE,.8),paint=CLAY,skip=((1,-1),))

def arch_window(M,rng,c,w=.3,h=.8,n=NF,shutters=False,lattice=True,lit=True):
    """a small deep window, c = middle of the sill"""
    c=V(*c); n=V(*n); t=np.cross(V(0,1,0),n)
    O=arch_shape(c-V(0,.09,0),t,n,w+.13,h+.22,.07 if FAR else .09,6); I=arch_shape(c,t,n,w,h,.09,6)
    if FAR: face(M,O,n,SALT,LIME)   # one white patch behind the glass
    else:
      for i in range(1,len(O)):
        j=(i+1)%len(O); face(M,[O[i],O[j],I[j],I[i]],n,SALT*(.95+.08*rng.random()),LIME)
    G=arch_shape(c,t,n,w,h,.09 if FAR else .06,6)
    face(M,G,n,[mix(X("#e87c1c"),X("#ffc860"),(p[1]-c[1])/h) if lit else X("#3a2a22") for p in G],(0,0),.3 if lit else 0.)
    if not FAR and lattice:
        for x in (-w*.4,0,w*.4): strip(M,c+t*x+n*.08,c+t*x+V(0,h-w*.5,0)+n*.08,n,.035,BLUE)
        for y in (h*.3,h*.6): strip(M,c+t*-w+V(0,y,0)+n*.085,c+t*w+V(0,y,0)+n*.085,n,.035,BLUE)
    if not FAR: obox(M,c+V(0,-.1,0)+n*.13,np.abs(t)*(w+.16)+V(0,.05,0)+np.abs(n)*.08,SALT*.92,paint=LIME)
    if shutters:
        for s in (-1,1):
            a,b=c+t*(s*(w+.15))+n*.12,c+t*(s*(w*2+.15))+n*.24
            face(M,[a,b,b+V(0,h*.8,0),a+V(0,h*.8,0)],n,BLUE*(1+.14*rng.random()),BOARD,both=True)
            if not FAR: strip(M,a+V(0,h*.25,0)+n*.01,b+V(0,h*.25,0)+n*.01,n,.05,BLUE2)

def vents(M,rng,c,n=NF,k=3):
    """little triangle air holes under a parapet"""
    if FAR==2: return
    c=V(*c); n=V(*n); t=np.cross(V(0,1,0),n)
    for i in range(k):
        o=c+t*((i-(k-1)/2)*.3)+n*.03
        face(M,[o+t*-.1,o+t*.1,o+V(0,.17,0)],n,CLAYD*.6,CLAY)

def spout(M,rng,c,n):
    if FAR: return
    c=V(*c); n=V(*n); rod(M,c,c+n*.42-V(0,.06,0),.08,.065,TERRA,6,paint=CLAY)

def stairs(M,rng,x0,z0,x1,z1,y1,w=.9,wall_side=None):
    """a solid clay flight from the ground at (x0,z0) up to y1 at (x1,z1), with a white kerb"""
    a,b=V(x0,0,z0),V(x1,0,z1); L=np.linalg.norm(b-a); d=(b-a)/L; s=np.cross(V(0,1,0),d)
    k=max(4,int(round(y1/.24))) if not FAR else (6 if FAR==1 else 3)
    for i in range(k):
        p,q=a+d*(L*i/k),a+d*(L*(i+1)/k); y=y1*(i+1)/k; y0=y1*i/k
        c=mix(*OCHRE,rng.uniform(.3,.75))
        l,r_=-s*w/2,s*w/2; up=V(0,y,0)
        face(M,[p+l+up,q+l+up,q+r_+up,p+r_+up],V(0,1,0),mix(c,SALT,.5),LIME)
        face(M,[p+l+V(0,y0,0),p+r_+V(0,y0,0),p+r_+up,p+l+up],-d,c*.85,CLAY)
        for sd,off in ((-s,l),(s,r_)): face(M,[p+off,q+off,q+off+up,p+off+up],sd,c,CLAY)
    face(M,[b-s*w/2,b+s*w/2,b+s*w/2+V(0,y1,0),b-s*w/2+V(0,y1,0)],d,mix(*OCHRE,.4),CLAY)

def shade(M,rng,x0,x1,z0,z1,y,h,col=SAFFRON,col2=SALT,poles=True,drop=.25):
    """a striped cloth stretched over four poles, standing on a roof or the ground at y"""
    ys=(h,h-drop*.3,h-drop,h-drop*.6)
    P=[(x0,y+ys[0],z1),(x1,y+ys[1],z1),(x1,y+ys[2],z0),(x0,y+ys[3],z0)]
    cloth(M,rng,*P,col,.18,(0,-1,0),6,4,col2,.12)
    if poles:
        for p in P: r=(.05,.075,.165)[FAR]; rod(M,(p[0],y,p[2]),(p[0],p[1]+.1,p[2]),r,r*.8 if not FAR else r,X("#8a6440"),6)

def jar(M,rng,c,s=1.,col=None,lid=False):
    """a big round-bellied water jar"""
    c=V(*c); col=mix(TERRA,OCHRE[1],rng.uniform(0,.8)) if col is None else col
    prof=((0,.16),(.12,.3),(.38,.4),(.62,.34),(.78,.17),(.86,.17),(.92,.22))
    m=9 if not FAR else 5
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(m):
            a,b=i*2*np.pi/m,(i+1)*2*np.pi/m
            P=lambda an,yy,rr: c+V(np.cos(an)*rr*s,yy*s,np.sin(an)*rr*s)
            cc=SALT if y0==.62 else col*(1.06 if i%2 else .95)
            face(M,[P(a,y0,r0),P(b,y0,r0),P(b,y1,r1),P(a,y1,r1)],norm(P((a+b)/2,0,1)-c+V(0,(r0-r1)*2,0)),cc,CLAY)
    face(M,[c+V(np.cos(i*2*np.pi/m)*.2*s,.9*s,np.sin(i*2*np.pi/m)*.2*s) for i in range(m)][::-1],V(0,1,0),CLAYD*.55 if not lid else BLUE,CLAY)

def clay_lamp(M,rng,p,s=1.):
    """a pierced clay lamp: a dark round pot full of bright holes"""
    p=V(*p); m=8 if not FAR else 5
    prof=((-.2,.09),(-.1,.19),(.05,.2),(.17,.11),(.22,.04))
    for j,((y0,r0),(y1,r1)) in enumerate(zip(prof,prof[1:])):
        for i in range(m):
            a,b=i*2*np.pi/m,(i+1)*2*np.pi/m
            P=lambda an,yy,rr: p+V(np.cos(an)*rr*s,yy*s,np.sin(an)*rr*s)
            q=[P(a,y0,r0),P(b,y0,r0),P(b,y1,r1),P(a,y1,r1)]; nn=norm(P((a+b)/2,0,1)-p)
            face(M,q,nn,TERRA*.8,CLAY)
            if j in (1,2) or (j==0 and i%2):
                mid=sum(q)/4; hole=[mid+(v-mid)*(.62 if FAR else .5)+nn*.012*s for v in q]
                face(M,hole,nn,X("#ffc458") if (i+j)%2 else X("#ffe29a"),(0,0),.95)
    rod(M,p+V(0,.2*s,0),p+V(0,.3*s,0),.06*s,.02*s,IRONQ_,6)

# ---------------- houses
def salt_house_a(M,rng):
    """one floor: a rounded block with a flat roof, and a little dome over the back room"""
    hx,hz,h=2.7,2.3,3.15
    walls(M,rng,0,0,hx,hz,.85,0,h)
    flat(M,rng,0,0,hx*.95,hz*.95,.8,h-.02)
    parapet(M,rng,0,0,hx*.96,hz*.96,.8,h,.45)
    dome(M,rng,.85,.55,1.35,h+.3,1.15,ribs=0)
    walls(M,rng,.85,.55,1.4,1.4,1.4,h-.02,h+.3,0,foot=False)
    blue_door(M,rng,(-.85,0,-hz))
    arch_window(M,rng,(1.05,1.15,-hz+.03),.36,.85,shutters=True)
    for s in (-1,1): arch_window(M,rng,(s*(hx-.04),1.3,.1),.24,.7,(s,0,0))
    arch_window(M,rng,(0,1.3,hz-.04),.28,.7,(0,0,1))
    vents(M,rng,(1.05,2.55,-hz+.08)); vents(M,rng,(-hx+.1,2.55,0),(-1,0,0))
    spout(M,rng,(.1,h-.1,-hz+.1),NF); spout(M,rng,(hx-.1,h-.1,.8),(1,0,0))
    clay_lamp(M,rng,(.15,2.05,-hz-.22),.85); beam(M,[V(.15,2.34,-hz+.1),V(.15,2.36,-hz-.24)],.06,IRONQ_,rng)
    jar(M,rng,(2.0,0,-hz-.35),.85); jar(M,rng,(2.55,0,-hz+.0),.6,lid=True)

def salt_house_b(M,rng):
    """two floors: a domed upper room set back on the terrace, an outer stair up the side"""
    hx,hz,h=3.0,2.5,3.1
    walls(M,rng,0,0,hx,hz,.7,0,h)
    flat(M,rng,0,0,hx*.95,hz*.95,.65,h-.02)
    parapet(M,rng,0,0,hx*.96,hz*.96,.65,h,.5,gap=lambda p: p[0]>hx-.55 and .5<p[2]<1.75)
    walls(M,rng,-.85,.4,1.85,1.8,1.0,h,h+2.6,.05,foot=False)
    flat(M,rng,-.85,.4,1.75,1.7,.95,h+2.58)
    dome(M,rng,-.85,.4,1.55,h+2.65,1.4)
    blue_door(M,rng,(.9,0,-hz))
    for x in (-1.75,-.55): arch_window(M,rng,(x,1.05,-hz+.02),.3,.9)
    blue_door(M,rng,(.15,h,-1.32+.0),.42,1.75)
    arch_window(M,rng,(-1.65,h+.85,-1.33),.34,.85,shutters=True)
    arch_window(M,rng,(-2.64,h+.85,.4),.26,.75,(-1,0,0)); arch_window(M,rng,(-.85,h+.85,2.14),.26,.75,(0,0,1))
    arch_window(M,rng,(-hx+.05,1.15,-.3),.28,.8,(-1,0,0))
    for x in (-1.4,1.4): arch_window(M,rng,(x,1.15,hz-.04),.28,.75,(0,0,1))
    stairs(M,rng,hx+.45,-2.3,hx+.45,1.15,h,.95)
    obox(M,(hx+.2,h-.08,1.2),(.7,.08,.55),mix(*OCHRE,.6),paint=CLAY)
    walls(M,rng,hx+.45,1.45,.47,.3,.12,0,h-.16,0,foot=False)
    shade(M,rng,1.15,2.65,-1.85,.2,h,2.1,BLUE2,SALT)
    jar(M,rng,(2.3,h,1.6),.7); jar(M,rng,(1.75,h,1.85),.55,lid=True)
    vents(M,rng,(-1.15,2.55,-hz+.08),k=4); spout(M,rng,(2.3,h-.1,-hz+.1),NF)
    clay_lamp(M,rng,(2.05,2.1,-hz-.22),.85); beam(M,[V(2.05,2.39,-hz+.1),V(2.05,2.41,-hz-.24)],.06,IRONQ_,rng)

def salt_house_c(M,rng):
    """a round house under one broad dome, with a domed porch"""
    r,h=2.7,3.2
    walls(M,rng,0,0,r,r,r,0,h,.07,n=6)
    flat(M,rng,0,0,r*.93,r*.93,r*.93,h-.02,n=6)
    parapet(M,rng,0,0,r*.93,r*.93,r*.93,h,.3,.22,n=6)
    dome(M,rng,0,0,2.2,h+.3,2.0)
    walls(M,rng,0,0,2.25,2.25,2.25,h-.05,h+.3,0,n=6,foot=False)
    walls(M,rng,0,-2.55,1.2,.75,.3,0,2.85,.03,foot=False)
    flat(M,rng,0,-2.55,1.15,.72,.28,2.83)
    parapet(M,rng,0,-2.55,1.17,.73,.28,2.85,.22,.18)
    blue_door(M,rng,(0,0,-3.3),.58,2.25)
    for a in (-1.05,1.05,-2.0,2.0,3.14159):
        d=V(np.sin(a),0,-np.cos(a)); k=r*(1-.07*1.5/h)
        arch_window(M,rng,tuple(d*(k+.01)+V(0,1.15,0)),.26,.8,tuple(d),shutters=abs(a)<1.5)
    for a in (-.75,.75):
        d=V(np.sin(a),0,-np.cos(a)); vents(M,rng,tuple(d*(r*.945)+V(0,2.55,0)),tuple(d))
    clay_lamp(M,rng,(.95,2.0,-3.52),.8); beam(M,[V(.95,2.29,-3.2),V(.95,2.31,-3.54)],.06,IRONQ_,rng)
    jar(M,rng,(-1.55,0,-2.75),.9); jar(M,rng,(-2.15,0,-2.3),.65,lid=True)

def salt_house_d(M,rng):
    """two tall floors and a shaded roof terrace, a stair climbing the front to the upper door"""
    hx,hz,h=2.35,2.2,5.6
    walls(M,rng,0,.35,hx,hz-.35,.6,0,h,.05)
    flat(M,rng,0,.35,hx*.93,(hz-.35)*.93,.55,h-.02)
    parapet(M,rng,0,.35,hx*.94,(hz-.35)*.94,.55,h,.6)
    front=-1.5
    blue_door(M,rng,(1.15,0,front-.0),.55,2.15)
    stairs(M,rng,-2.3,front-.55,.15,front-.55,2.75,.95)
    obox(M,(.65,2.67,front-.55),(.55,.09,.5),mix(*OCHRE,.6),paint=CLAY)
    blue_door(M,rng,(.6,2.75,front+.1),.45,1.85,porch=False)
    arch_window(M,rng,(-1.1,3.65,front+.11),.34,.95,shutters=True)
    arch_window(M,rng,(1.75,3.65,front+.11),.2,.7)
    for s in (-1,1):
        for y in (1.2,3.7): arch_window(M,rng,(s*(hx-.03-.02*y),y,.4),.26,.8,(s,0,0),shutters=y>2)
    for x in (-1,1): arch_window(M,rng,(x,3.6,2.11),.28,.8,(0,0,1))
    shade(M,rng,-1.85,1.85,-.85,1.6,h,2.3,TERRA,SALT)
    vents(M,rng,(-1.1,5.0,front+.13),k=4); vents(M,rng,(1.2,5.0,front+.13),k=4)
    spout(M,rng,(0,h-.1,front+.1),NF)
    clay_lamp(M,rng,(1.95,1.95,front-.22),.8); beam(M,[V(1.95,2.24,front+.1),V(1.95,2.26,front-.24)],.06,IRONQ_,rng)
    jar(M,rng,(2.3,0,front-.4),.75)

def salt_wind(M,rng):
    """the tower house: a tall shaft that lifts its wind catcher over the whole town"""
    walls(M,rng,1.6,.3,1.5,1.7,.55,0,3.0,.04)
    flat(M,rng,1.6,.3,1.42,1.6,.5,2.98); parapet(M,rng,1.6,.3,1.44,1.62,.5,3.0,.42,.22)
    dome(M,rng,1.95,.6,.8,3.15,.75)
    walls(M,rng,-.6,0,1.75,1.75,.5,0,8.6,.13,foot=True)
    flat(M,rng,-.6,0,1.62,1.62,.45,8.58)
    blue_door(M,rng,(-.6,0,-1.76),.55,2.3)
    for y,z in ((3.4,-1.67),(5.6,-1.6)): arch_window(M,rng,(-.6,y,z),.3,.95,shutters=y<4)
    for y in (3.4,5.6):
        k=1.75*(1-.13*y/8.6)
        arch_window(M,rng,(-.6-k,y,0),.24,.8,(-1,0,0)); arch_window(M,rng,(-.6,y,k),.24,.8,(0,0,1))
    for y in (7.0,7.45):
        for n in (NF,V(0,0,1),V(-1,0,0),V(1,0,0)):
            k=1.75*(1-.13*y/8.6); vents(M,rng,tuple(V(-.6,y,0)+n*(k-.03)),tuple(n),4 if y<7.2 else 3)
    # the wind catcher: four faces of tall dark slots under a swept cap
    y0,y1=8.6,11.6; s=1.22
    walls(M,rng,-.6,0,s+.2,s+.2,.25,y0,y0+.35,0,foot=False,col=SALT*.95)
    flat(M,rng,-.6,0,s+.18,s+.18,.22,y0+.34,SALT*.9)
    for n in (NF,V(0,0,1),V(-1,0,0),V(1,0,0)):
        t=np.cross(V(0,1,0),n); o=V(-.6,0,0)+n*s
        face(M,[o-n*.34+t*-s+V(0,y0,0),o-n*.34+t*s+V(0,y0,0),o-n*.34+t*s+V(0,y1,0),o-n*.34+t*-s+V(0,y1,0)],n,CLAYD*.45,CLAY)
        for u in (-s+.16,-.4,.4,s-.16) if FAR<2 else (-s+.22,0,s-.22):
            w=(.16 if abs(u)>s-.3 else .09) if FAR<2 else .22
            obox(M,o-n*(.16 if FAR<2 else .21)+t*u+V(0,(y0+y1)/2,0),np.abs(t)*w+V(0,(y1-y0)/2,0)+np.abs(n)*(.17 if FAR<2 else .22),mix(*OCHRE,.75),paint=CLAY,skip=((1,-1),(1,1)))
        face(M,[o+t*-s+V(0,y1-.55,0),o+t*s+V(0,y1-.55,0),o+t*s+V(0,y1,0),o+t*-s+V(0,y1,0)],n,mix(*OCHRE,.6),CLAY)
        for u in (-.8,0,.8): face(M,[o+t*(u-.32)+V(0,y1-.55,0)+n*.012,o+t*u+V(0,y1-.92,0)+n*.012,o+t*(u+.32)+V(0,y1-.55,0)+n*.012],n,SALT*.96,LIME)
    walls(M,rng,-.6,0,s+.14,s+.14,.2,y1,y1+.3,0,foot=False,col=SALT)
    dome(M,rng,-.6,0,s+.02,y1+.34,.95,n=16,finial=False,neck=False,point=.2)   # a low lime vault
    rod(M,(-.6,y1+1.3,0),(-.6,y1+2.3,0),.06,.02,IRONQ_,6); lump(M,(-.6,y1+1.55,0),.2,lambda q,d: BLUE2*(1+.3*d[1]),rng,0,.02)
    cloth(M,rng,(-.58,y1+2.25,0),(.55,y1+2.1,.05),(.35,y1+1.82,.08),(-.58,y1+1.85,0),SAFFRON,.1,n=4,m=2,sway=.5)
    clay_lamp(M,rng,(.35,2.1,-1.95),.85); beam(M,[V(.35,2.39,-1.6),V(.35,2.41,-1.97)],.06,IRONQ_,rng)
    blue_door(M,rng,(2.1,0,-1.4),.4,1.9,porch=False); arch_window(M,rng,(1.6,1.1,2.0),.26,.75,(0,0,1))
    arch_window(M,rng,(3.07,1.1,.3),.26,.75,(1,0,0))

# ---------------- landmarks
def salt_hall(M,rng):
    """the meeting house: a wide round drum under the great ribbed dome"""
    r,h=5.6,4.6
    walls(M,rng,0,.4,r,r,r,0,h,.06,n=6)
    flat(M,rng,0,.4,r*.93,r*.93,r*.93,h-.02,n=6)
    parapet(M,rng,0,.4,r*.945,r*.945,r*.945,h,.5,.3,n=6)
    walls(M,rng,0,.4,4.55,4.55,4.55,h-.05,h+1.25,.0,n=6,foot=False)
    dome(M,rng,0,.4,4.5,h+1.3,4.0,ribs=12,n=20,finial=False,point=.16)
    # the lantern on the crown
    top=h+1.3+4.0*1.16
    walls(M,rng,0,.4,.8,.8,.8,top-.35,top+.7,0,foot=False,col=SALT)
    for a in range(6):
        d=V(np.sin(a*np.pi/3),0,-np.cos(a*np.pi/3))
        arch_window(M,rng,tuple(V(0,top-.05,.4)+d*.76),.16,.6,tuple(d),lattice=False)
    dome(M,rng,0,.4,.92,top+.75,.85,col=BLUE2,n=12)
    for i in range(10):   # windows round the drum and between the buttresses
        a=i*np.pi/5+np.pi/10; d=V(np.sin(a),0,-np.cos(a))
        arch_window(M,rng,tuple(V(0,h+.25,.4)+d*4.56),.24,.72,tuple(d),lattice=False)
    for a in (.75,-.75,1.5,-1.5,2.35,-2.35,3.14159):
        d=V(np.sin(a),0,-np.cos(a)); arch_window(M,rng,tuple(V(0,1.35,.4)+d*(r*.985)),.34,1.3,tuple(d))
    for a in (1.12,-1.12,1.92,-1.92,2.75,-2.75):
        d=V(np.sin(a),0,-np.cos(a)); c=V(0,0,.4)+d*(r-.1)
        with turned(M,np.arctan2(-d[0],-d[2]),tuple(c)):
            walls(M,rng,0,-.15,.34,.55,.18,0,h-.6,.28,n=2,foot=False)
            dome(M,rng,0,-.05,.3,h-.62,.38,n=8,finial=False,neck=False)
    # the portal
    z=-r+.4
    walls(M,rng,0,z-.1,2.3,.9,.3,0,5.2,.03,foot=True)
    flat(M,rng,0,z-.1,2.2,.85,.28,5.18); parapet(M,rng,0,z-.1,2.23,.87,.28,5.2,.45,.22)
    f=z-1.0
    O=arch_shape(V(0,0,f),V(-1,0,0),NF,1.62,4.6,.2,12,.3); I=arch_shape(V(0,0,f),V(-1,0,0),NF,1.3,4.2,.2,12,.3)
    for i in range(1,len(O)):
        j=(i+1)%len(O); face(M,[O[i],O[j],I[j],I[i]],NF,BLUE if i%2 else SALT,LIME)
    B=arch_shape(V(0,0,f),V(-1,0,0),NF,1.3,4.2,.07,12,.3); face(M,B,NF,[mix(*OCHRE,.3)*.8 for _ in B],CLAY)
    blue_door(M,rng,(0,0,f-.05),.85,3.0)
    arch_window(M,rng,(0,3.15,f-.1),.3,.62,lattice=True)
    for s in (-1,1):
        x=s*2.35
        walls(M,rng,x,z-.45,.55,.55,.55,0,6.0,.1,n=2,foot=False)
        dome(M,rng,x,z-.45,.55,6.05,.7,col=BLUE2,n=10)
        for y in (1.6,3.8): arch_window(M,rng,(x,y,z-.45-.53+.01*y),.14,.6,lattice=False)
        clay_lamp(M,rng,(s*1.85,2.7,f-.35),1.25); beam(M,[V(s*1.85,3.1,f+.05),V(s*1.85,3.13,f-.37)],.07,IRONQ_,rng)
        jar(M,rng,(s*3.4,0,z-.8),1.2,lid=s>0)
    for i,(w,d,y) in enumerate(((2.6,.95,.09),(2.2,.6,.19))):
        obox(M,(0,y/2+.0,f-d/2),(w,y/2+.0,d/2),mix(*OCHRE,.7+.2*i),paint=CLAY,skip=((1,-1),))

def disc(M,rng,cx,cz,r0,r1,y0,y1,col,paint=CLAY,n=20,top=True,inner=None,tone=.1):
    """a low round step or curb: outer side r0->r1, a flat top reaching in to inner"""
    if FAR: n=10 if FAR==1 else 8
    P=lambda i,r,y: V(cx+np.cos(i*2*np.pi/n)*r,y,cz+np.sin(i*2*np.pi/n)*r)
    for i in range(n):
        c=col*(1-tone+2*tone*rng.random())
        face(M,[P(i,r0,y0),P(i+1,r0,y0),P(i+1,r1,y1),P(i,r1,y1)],norm(P(i+.5,1,0)-V(cx,0,cz)),c,paint)
        if top:
            face(M,[P(i,r1,y1),P(i+1,r1,y1),P(i+1,inner or 0,y1),P(i,inner or 0,y1)] if inner else [P(i,r1,y1),P(i+1,r1,y1),V(cx,y1,cz)],V(0,1,0),mix(c,SALT,.4),paint)

def bucket(M,rng,c,s=1.):
    c=V(*c); wd=X("#9a6a3e")
    rod(M,c,c+V(0,.34*s,0),.14*s,.18*s,wd,8,paint=BOARD,cap=False)
    for y,r in ((.05,.152),(.28,.178)): rod(M,c+V(0,y*s,0),c+V(0,(y+.04)*s,0),r*s,r*s,IRONQ_,8,cap=False)
    if not FAR:
        face(M,[c+V(np.cos(i*.785)*.165*s,.29*s,np.sin(i*.785)*.165*s) for i in range(8)][::-1],V(0,1,0),X("#3f8ea0"),(0,0))
        pts=[c+V(np.cos(a)*.17*s,(.34+np.sin(a)*.2)*s,0) for a in np.linspace(0,np.pi,7)]
        for a,b in zip(pts,pts[1:]): rod(M,a,b,.012,.012,IRONQ_,3,cap=False)

def salt_well(M,rng):
    """the great well: two broad steps, a thick curb, and the lifting wheel over it"""
    disc(M,rng,0,0,3.3,3.22,0,.22,mix(*OCHRE,.75),inner=2.5)
    disc(M,rng,0,0,2.55,2.48,.22,.44,mix(*OCHRE,.55),inner=1.6)
    disc(M,rng,0,0,1.72,1.62,.44,1.22,OCHRE[1],inner=1.3,n=20)
    disc(M,rng,0,0,1.74,1.74,1.22,1.38,SALT,LIME,inner=1.28,tone=.06)
    disc(M,rng,0,0,1.76,1.76,.72,.86,BLUE,LIME,top=False,tone=.15)
    disc(M,rng,0,0,1.28,1.28,.5,1.38,CLAYD*.5,top=False)
    face(M,[V(np.cos(i*.314)*1.28,.8,np.sin(i*.314)*1.28) for i in range(20)][::-1],V(0,1,0),X("#1f5a6a"),(0,0),.08)
    for s in (-1,1):   # two clay pillars and the axle beam
        x=s*2.05
        walls(M,rng,x,0,.34,.42,.18,.2,3.5,.2,n=2,foot=False)
        dome(M,rng,x,0,.3,3.5,.36,n=8,neck=False)
    wd=X("#8a5c34")
    ar=(.11,.15,.22)[FAR]; rod(M,(-2.5,3.05,0),(2.5,3.05,0),ar,ar,wd,8,paint=BOARD)
    k=16 if not FAR else 8
    for x in (-.22,.22) if FAR<2 else ():
        pts=[V(x,3.05+np.sin(a)*1.12,np.cos(a)*1.12) for a in np.linspace(0,2*np.pi,k+1)]
        for a,b in zip(pts,pts[1:]): beam(M,[a,b],(.14,.19,.44)[FAR],wd*1.15,rng)
        for i in range(0,k,2): beam(M,[V(x,3.05,0),pts[i]],(.085,.13,.42)[FAR],wd,rng)
    if FAR==2:   # far away: a flat eight-sided ring, seen from both sides
        P=lambda i,r: V(0,3.05+np.sin(i*np.pi/4)*r,np.cos(i*np.pi/4)*r)
        for i in range(8): face(M,[P(i,1.24),P(i+1,1.24),P(i+1,.8),P(i,.8)],V(1,0,0),wd,BOARD,both=True)
    for i in range(k if not FAR else 0):
        a=i*2*np.pi/k; y,z=3.05+np.sin(a)*1.12,np.cos(a)*1.12
        beam(M,[V(-.22,y,z),V(.22,y,z)],.06,wd*.9,rng)
    for z,y in ((-1.14,1.55),(1.14,2.05)):
        rod(M,(0,3.05,z),(0,y+.55,z),.025,.025,CORD,4,cap=False); bucket(M,rng,(0,y,z),1.15)
    for x,z,y in ((2.35,-1.5,.44),(1.75,-2.3,.22),(-2.4,1.2,.22)): bucket(M,rng,(x*.82,y,z*.82),1.)
    jar(M,rng,(-1.55,.44,-1.45),.95); jar(M,rng,(-2.2,.22,-1.55),.75,lid=True)

def salt_wall(M,rng):
    """4 m of town wall, 3 m high and a metre thick, round-shouldered merlons; joins end to end"""
    k=8 if not FAR else 4 if FAR==1 else 2
    g=np.random.default_rng(41); tone=g.random((5,8))
    ys=(0,.35,1.3,2.25,2.7); zs=(.66,.6,.54,.49,.47)
    for s in (-1,1):
        for j in range(4):
            for i in range(k):
                a,b=-2+4*i/k,-2+4*(i+1)/k
                c=lambda jj,ii: mix(mix(*OCHRE,.35+.55*tone[jj][(ii*8//k)%8]),SALT,.4 if jj==0 else .0)
                face(M,[V(a,ys[j],s*zs[j]),V(b,ys[j],s*zs[j]),V(b,ys[j+1],s*zs[j+1]),V(a,ys[j+1],s*zs[j+1])],norm(V(0,.05,s)),[c(j,i),c(j,i+1),c(j+1,i+1),c(j+1,i)],CLAY)
        face(M,[V(-2,2.7,s*.47),V(2,2.7,s*.47),V(2,2.82,s*.54),V(-2,2.82,s*.54)],V(0,0,s),SALT,LIME)
    face(M,[V(-2,2.82,-.54),V(2,2.82,-.54),V(2,2.82,.54),V(-2,2.82,.54)],V(0,1,0),SALT*.94,LIME)
    for i in range(4):
        x=-1.5+i
        prof=((-.3,2.82),(-.3,3.05),(-.2,3.2),(0,3.27),(.2,3.2),(.3,3.05),(.3,2.82))
        c=mix(*OCHRE,.45+.4*tone[4][i])
        for s in (-1,1): face(M,[V(x+a,y,s*.44) for a,y in prof],V(0,0,s),c,CLAY)
        for (a,y),(b,z) in zip(prof,prof[1:]):
            face(M,[V(x+a,y,-.44),V(x+b,z,-.44),V(x+b,z,.44),V(x+a,y,.44)],norm(V(y-z,b-a,0)),SALT if (y+z)/2>3.1 else c*.9,LIME if (y+z)/2>3.1 else CLAY)
    for s in (-1,1):
        for x in (-1.,1.): vents(M,rng,(x,2.3,s*.49),(0,0,s),3)
    spout(M,rng,(0,2.6,-.48),NF)

def salt_gate(M,rng):
    """the town gate: two round domed towers, a high arch between them and blue leaves thrown open"""
    hw,spring,apex=1.9,2.5,4.1
    for s in (-1,1):
        x=s*3.1
        walls(M,rng,x,0,1.3,1.3,1.3,0,4.9,.1,n=5)
        flat(M,rng,x,0,1.18,1.18,1.18,4.88,n=5); parapet(M,rng,x,0,1.19,1.19,1.19,4.9,.4,.22,n=5)
        dome(M,rng,x,0,.95,5.05,1.05,col=BLUE2,n=12)
        walls(M,rng,x,0,.98,.98,.98,4.86,5.06,0,n=4,foot=False)
        for n in (NF,V(0,0,1)):
            arch_window(M,rng,tuple(V(x,2.9,0)+n*1.21),.22,.75,tuple(n))
            vents(M,rng,tuple(V(x,4.3,0)+n*1.18),tuple(n))
        with turned(M,0,(s*(hw-.05),0,.55)):   # an open leaf
            a,b=V(0,0,0),V(-s*.25,0,1.6)
            out=V(-s,0,0)
            for i in range(4):
                p,q=mix(a,b,i/4),mix(a,b,(i+1)/4)
                face(M,[p,q,q+V(0,2.55+.25*(i<2),0),p+V(0,2.55+.25*(i<3),0)],out,BLUE*(1.08 if i%2 else .94),BOARD,both=True)
            for y in (.5,2.0): strip(M,a+V(0,y,0)+out*.02,b+V(0,y,0)+out*.02,out,.12,BLUE2)
    k=12 if not FAR else 6 if FAR==1 else 4
    R=(hw*hw+(apex-spring)**2)/(2*(apex-spring)); ay=lambda x: apex-R+np.sqrt(max(0,R*R-x*x))
    top=5.0
    for s,n in ((-1,NF),(1,V(0,0,1))):
        for i in range(k):
            a,b=-hw+2*hw*i/k,-hw+2*hw*(i+1)/k
            face(M,[V(a,ay(a),s*.62),V(b,ay(b),s*.62),V(b,top,s*.6),V(a,top,s*.6)],n,mix(*OCHRE,rng.uniform(.5,.8)),CLAY)
            face(M,[V(a,ay(a),s*.66),V(b,ay(b),s*.66),V(b,ay(b)+.34,s*.66),V(a,ay(a)+.34,s*.66)],n,BLUE if i%2 else SALT,LIME)
        for x in (-1.2,0,1.2): vents(M,rng,(x,4.45,s*.62),tuple(n),3)
    for i in range(k):
        a,b=-hw+2*hw*i/k,-hw+2*hw*(i+1)/k
        face(M,[V(a,ay(a),-.66),V(b,ay(b),-.66),V(b,ay(b),.66),V(a,ay(a),.66)],V(0,-1,0),SALT*.8,LIME,both=True)
    for x in (-hw,hw): face(M,[V(x,0,-.66),V(x,spring,-.66),V(x,spring,.66),V(x,0,.66)],V(-np.sign(x),0,0),mix(*OCHRE,.5),CLAY,both=True)
    face(M,[V(-2.2,top,-.6),V(2.2,top,-.6),V(2.2,top,.6),V(-2.2,top,.6)],V(0,1,0),SALT*.9,LIME)
    parapet(M,rng,0,0,2.1,.62,.15,top,.35,.2)
    for s,n in ((-1,NF),(1,V(0,0,1))):
        clay_lamp(M,rng,(0,4.45,s*.95),1.3); beam(M,[V(0,4.85,s*.6),V(0,4.87,s*.97)],.07,IRONQ_,rng)
    cloth(M,rng,(-1.5,4.95,-.68),(-.75,4.95,-.68),(-.8,3.95,-.7),(-1.45,3.95,-.7),SAFFRON,.06,(0,0,-1),2,3,sway=.25)
    cloth(M,rng,(.75,4.95,-.68),(1.5,4.95,-.68),(1.45,3.95,-.7),(.8,3.95,-.7),SAFFRON,.06,(0,0,-1),2,3,sway=.25)

# ---------------- the lanes and the yards
def salt_sail(M,rng):
    """a sail of striped cloth over a lane, 6 by 4 m, never lower than 2.8"""
    P=[(-3,3.75,2),(3,3.3,2),(3,3.65,-2),(-3,3.25,-2)]
    cloth(M,rng,*P,SALT,.3,(0,-1,0),8,5,TERRA,.1)
    for x,y,z in P:
        sx,sz=np.sign(x),np.sign(z)
        walls(M,rng,x+sx*.12,z+sz*.1,.16,.16,.16,0,.35,.2,n=2,foot=False)
        rod(M,(x+sx*.12,0,z+sz*.1),(x+sx*.2,y+.3,z+sz*.17),.075,.055,X("#8a6440"),7,paint=BOARD)
        rope(M,[(x,y,z),(x+sx*.19,y+.2,z+sz*.16)],.022)
    for a,b in zip(P,P[1:]+P[:1]):
        mid=(V(*a)+V(*b))/2-V(0,.08,0)
        rope(M,[a,mid,b],.024)

def salt_stall(M,rng):
    """a clay counter under a striped cloth: salt, spices and dates"""
    walls(M,rng,0,-.45,1.4,.42,.2,0,.82,.02,n=2,foot=False)
    flat(M,rng,0,-.45,1.42,.44,.2,.83,SALT*.95,n=2)
    for x,c in ((-.95,TERRA),(-.5,SAFFRON),(-.05,RED),(.4,X("#5c7a3a"))):
        rod(M,(x,.83,-.45),(x,.93,-.45),.19,.21,CLAYD,9 if not FAR else 5,paint=CLAY,cap=False)
        rod(M,(x,.9,-.45),(x,1.17,-.45),.19,.01,c,9 if not FAR else 5,paint=CLAY,cap=False)
    for i in range(14): bloom_q_(M,rng,(.95+rng.uniform(-.25,.25),.9+.04*(i%3),-.45+rng.uniform(-.2,.2)),.075,X("#7a3c20"))
    for x,z,s in ((-1.75,.1,1.),(-1.55,.6,.85),(1.75,.3,.9)):   # salt sacks
        rod(M,(x,0,z),(x,.55*s,z),.27*s,.22*s,X("#d8c49a"),8,paint=CL,cap=False)
        lump(M,(x,.56*s,z),.2*s,lambda p,d: SALT*(1+.08*d[1]),rng,0,.14,0,.7)
    P=[(-1.6,2.55,.75),(1.6,2.55,.75),(1.6,2.1,-1.2),(-1.6,2.1,-1.2)]
    cloth(M,rng,*P,BLUE2,.14,(0,-1,0),7,3,SALT,.1)
    for x,y,z in P: rod(M,(x,0,z),(x,y+.1,z),.055,.045,X("#8a6440"),6,paint=BOARD)
    jar(M,rng,(.9,0,.55),.8); clay_lamp(M,rng,(-1.55,1.7,-1.22),.7)

def bloom_q_(M,rng,p,r,col):
    octa(M,p,r,lambda q,d: col*(1+.25*d[1]),rng,.2,.8)

def salt_lamp(M,rng):
    """the pierced clay lamp on a crooked post in a clay foot"""
    walls(M,rng,0,0,.24,.24,.24,0,.4,.3,n=2,foot=False); flat(M,rng,0,0,.17,.17,.17,.4,n=2)
    pole(M,[V(0,.35,0),V(.03,1.5,0),V(0,2.55,0)],.06,X("#7c5a38"),7,False,True)
    arm=[V(0,2.4,0),V(0,2.62,-.2),V(0,2.58,-.42)]
    for a,b in zip(arm,arm[1:]): rod(M,a,b,.03,.03,IRONQ_,5,cap=False)
    rod(M,(0,2.58,-.42),(0,2.44,-.42),.008,.008,IRONQ_,3)
    clay_lamp(M,rng,(0,2.16,-.42),1.3)
    for y,c in ((1.9,BLUE),(2.0,SAFFRON)): rod(M,(.01,y,0),(.01,y+.06,0),.072,.072,c,7,cap=False,paint=CL)

def salt_jars(M,rng):
    """water jars standing in their clay ledge"""
    walls(M,rng,-.35,.45,1.1,.3,.14,0,.45,.02,n=2,foot=False); flat(M,rng,-.35,.45,1.1,.3,.14,.45,n=2)
    jar(M,rng,(-1.05,.45,.45),.65); jar(M,rng,(-.4,.45,.45),.55,lid=True)
    jar(M,rng,(.2,.45,.48),.45)
    jar(M,rng,(-.85,0,-.25),1.15); jar(M,rng,(.05,0,-.15),.9,lid=True); jar(M,rng,(1.05,0,.2),1.3); jar(M,rng,(.75,0,-.45),.6)

def salt_pans(M,rng):
    """four shallow evaporation pans, their rakes and the heaps drawn from them"""
    def rim(x0,z0,x1,z1):
        a,b=V(x0,0,z0),V(x1,0,z1); t=norm(b-a); s=np.cross(V(0,1,0),t)*.13; up=V(0,.24,0)
        a,b=a-t*.13,b+t*.13
        c=mix(*OCHRE,rng.uniform(.4,.8))
        face(M,[a-s*.7+up,b-s*.7+up,b+s*.7+up,a+s*.7+up],V(0,1,0),mix(c,SALT,.55),LIME)
        for k in (-1,1): face(M,[a+s*k,b+s*k,b+s*k*.7+up,a+s*k*.7+up],norm(s*k),c,CLAY)
        for p,d in ((a,-t),(b,t)): face(M,[p-s,p+s,p+s*.7+up,p-s*.7+up],d,c,CLAY)
    for x in (-2.4,0,2.4): rim(x,-2.4,x,2.4)
    for z in (-2.4,0,2.4): rim(-2.4,z,2.4,z)
    for i,(cx,cz) in enumerate(((-1.2,-1.2),(1.2,-1.2),(-1.2,1.2),(1.2,1.2))):
        water=(X("#7fc4c0"),X("#b8d8d0"),X("#e8b8a8"),X("#f4ece0"))[i]
        face(M,[V(cx-1.1,.1,cz-1.1),V(cx+1.1,.1,cz-1.1),V(cx+1.1,.1,cz+1.1),V(cx-1.1,.1,cz+1.1)],V(0,1,0),water,(0,0))
        for _ in range((2,4,6,9)[i]):   # crust
            x,z,r=cx+rng.uniform(-.75,.75),cz+rng.uniform(-.75,.75),rng.uniform(.15,.35)
            face(M,[V(x+np.cos(a)*r*rng.uniform(.6,1.1),.104+.001*(_%4),z+np.sin(a)*r*rng.uniform(.6,1.1)) for a in np.linspace(0,6.28,7)[:-1]][::-1],V(0,1,0),SALT*rng.uniform(.96,1.05),LIME)
    def heap(x,z,r,h):
        m=10 if not FAR else 5
        P=lambda i,rr,y: V(x+np.cos(i*2*np.pi/m)*rr,y,z+np.sin(i*2*np.pi/m)*rr)
        for i in range(m):
            face(M,[P(i,r,0),P(i+1,r,0),P(i+1,r*.55,h*.6),P(i,r*.55,h*.6)],norm(P(i+.5,1,.6)-V(x,0,z)),SALT*rng.uniform(.94,1.03),LIME)
            face(M,[P(i,r*.55,h*.6),P(i+1,r*.55,h*.6),V(x,h,z)],norm(P(i+.5,.6,1)-V(x,0,z)),SALT*rng.uniform(1.,1.06),LIME)
    heap(1.55,1.45,.55,.6); heap(.75,1.75,.38,.4); heap(2.75,-.9,.5,.55); heap(2.8,-1.75,.34,.36); heap(1.3,1.0,.3,.32)
    wd=X("#8a6440")
    for a,b in (((2.95,0,.5),(2.45,1.2,-.25)),((-2.75,.04,-.9),(-1.3,.2,-.45))):
        rod(M,a,b,.03,.03,wd,6,paint=BOARD)
        obox(M,(a[0],a[1]+.09,a[2]),(.34,.05,.05),wd*.85,yaw=.5,paint=BOARD)
        for i in range(-3,4): obox(M,(a[0]+i*.09*np.cos(.5),a[1]+.02,a[2]-i*.09*np.sin(.5)),(.015,.05,.015),wd,paint=BOARD)
    bucket(M,rng,(-2.75,0,1.4))

def salt_bench(M,rng):
    """a clay bench built round a corner, with cushions and a water jar"""
    for cx,cz,hx,hz in ((0,.3,1.5,.36),(-1.14,-.45,.36,.75)):
        walls(M,rng,cx,cz,hx,hz,.16,0,.42,.03,n=2,foot=False); flat(M,rng,cx,cz,hx,hz,.16,.42,mix(*OCHRE,.85),n=2)
    walls(M,rng,0,.72,1.55,.16,.12,0,1.05,.03,n=2,foot=False); flat(M,rng,0,.72,1.53,.14,.1,1.05,SALT,n=2)
    walls(M,rng,-1.55,-.2,.16,1.0,.12,0,.95,.03,n=2,foot=False); flat(M,rng,-1.55,-.2,.14,.98,.1,.95,SALT,n=2)
    for (x,z,c) in ((-.55,.26,BLUE),(.25,.26,SAFFRON),(1.05,.26,RED),(-1.12,-.6,SALT)):
        lump(M,(x,.5,z),.36,lambda p,d,c=c: c*(1+.2*d[1]),rng,1,.04,0,.28)
    for x,c in ((-.3,TERRA),(.6,BLUE2)): lump(M,(x,.72,.52),.25,lambda p,d,c=c: c*(1+.2*d[1]),rng,1,.04,0,.62)
    jar(M,rng,(1.75,0,.45),.7)

CAMP=("camp_willow","camp_raft","camp_ferrypost","camp_shellheap","camp_ladder","camp_driftwall","camp_hut")
SALTN=("salt_house_a","salt_house_b","salt_house_c","salt_house_d","salt_wind","salt_hall","salt_well","salt_wall","salt_gate",
    "salt_sail","salt_stall","salt_lamp","salt_jars","salt_pans","salt_bench")
NAMES=CAMP+SALTN
STAND=("camp_ladder","camp_hut","camp_driftwall","salt_house_a","salt_house_b","salt_house_c","salt_house_d","salt_wind","salt_hall","salt_well","salt_wall","salt_gate")
IRONQ_=X("#3a3a40")
