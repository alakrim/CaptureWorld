"""Stiltmoor, the brewers' town in Gloomfen: round huts of woven willow and clay on crooked stilts, tall bent hats of dark
thatch grown with moss, round windows, green bottle lamps. y=0 is the boardwalk, stilts reach down to y=-2.6. Fronts face -Z."""
from prop_lake import *
import prop_lake as _L

FAR=0   # set by the stand-in pass
PEAT=(X("#3d2f2a"),X("#6b5240")); BOG=(X("#5d5140"),X("#8f7c5c")); THATCH=(X("#5a4c34"),X("#a08a56")); MOSSY=(X("#4a6430"),X("#7f9a48"))
CLAYW=(X("#a98a60"),X("#d3b684")); WITHY=(X("#4c3a2e"),X("#8a6c48")); GREENL=(X("#7fd83a"),X("#d8ff8a")); MUST=X("#cf9a2e"); VIOL=X("#74608e"); COPPER=(X("#8a4526"),X("#e08a4c"))
CLAYP=(-.4,.6); CL=(-.45,.2); TWO=2*np.pi
seg=lambda n: n if not FAR else max(6,n//2) if FAR==1 else 6

def rail(M,rng,a,b,n,h=.85):
    """crooked posts with two slack ropes"""
    a,b=V(*a),V(*b); pts=[mix(a,b,i/n) for i in range(n+1)]
    for p in pts: crook(M,rng,[p+V(0,-.2,0),p+V(rng.uniform(-.04,.04),h*.5,rng.uniform(-.04,.04)),p+V(0,h,0)],.065,sides=4)
    for y,sag in ((h-.08,.13),(h*.55,.1)):
        for p,q in zip(pts,pts[1:]): rope(M,[p+V(0,y,0),mix(p,q,.5)+V(0,y-sag,0),q+V(0,y,0)],.03)

def planks(M,rng,*a,**k):
    """the lake's plank floor in bog oak"""
    old=_L.DECK; _L.DECK=BOG
    try: _L.planks(M,rng,*a,**k)
    finally: _L.DECK=old

def stump(M,rng,p,r,h):
    """a sawn log to sit on"""
    p=V(*p); k=seg(8); P=lambda i,y,q: p+V(np.cos(i*TWO/k)*r*q,y,np.sin(i*TWO/k)*r*q); c=mix(*PEAT,.75)
    for i in range(k): face(M,[P(i,0,1.12),P(i+1,0,1.12),P(i+1,h,1),P(i,h,1)],norm(P(i+.5,0,1)-p),[c*.7,c*.7,c,c],BOARD)
    face(M,[P(i,h,1) for i in range(k)],V(0,1,0),BOG[1]*1.15,BOARD)

def crook(M,rng,pts,r,col=None,sides=5,taper=.75,wet=False):
    """a bent pole of bog oak"""
    col=mix(*PEAT,rng.uniform(.2,.9)) if col is None else col
    pole(M,[V(*p) for p in pts],list(np.linspace(r,r*taper,len(pts))),col,sides,wet,True)

def legs(M,rng,ring_,top=-.1,lean=.35,r=.14):
    """stilts that splay out and bend as they go down into the water; (x,z) where each one carries the floor"""
    cx,cz=np.mean([p[0] for p in ring_]),np.mean([p[1] for p in ring_])
    for x,z in ring_:
        o=norm(V(x-cx,0,z-cz)+V(1e-4,0,0))*lean*rng.uniform(.6,1.3); s=V(-o[2],0,o[0])*rng.uniform(-.5,.5)
        crook(M,rng,[V(x,0,z)+o*1.25+s*.4+V(0,-2.6,0),V(x,0,z)+o*.95+s+V(0,-1.35,0),V(x,top,z)],r,sides=6,taper=.85,wet=True)

def floor(M,rng,cx,cz,r,y=0.,n=None):
    """a round floor of boards, cut to the circle"""
    k=max(3,int(round(2*r/(.36 if not FAR else 1.2)))); d=2*r/k
    for i in range(k):
        z0,z1=-r+i*d,-r+(i+1)*d; w0,w1=(np.sqrt(max(0,r*r-z*z)) for z in (z0*.985,z1*.985)); c=mix(*BOG,rng.random()); j=rng.uniform(-.01,.01)
        w0,w1=max(w0,.12*r)*.985,max(w1,.12*r)*.985
        face(M,[V(cx-w0,y+j,cz+z0+.014),V(cx+w0,y+j,cz+z0+.014),V(cx+w1,y+j,cz+z1-.014),V(cx-w1,y+j,cz+z1-.014)],V(0,1,0),[c,c*.95,c*1.05,c],BOARD)
    m=seg(14); P=lambda i,yy,q=1.: V(cx+np.cos(i*TWO/m)*r*q,yy,cz+np.sin(i*TWO/m)*r*q)
    for i in range(m): face(M,[P(i,y-.2),P(i+1,y-.2),P(i+1,y),P(i,y)],norm(P(i+.5,0)-V(cx,0,cz)),[PEAT[0],PEAT[0],PEAT[1],PEAT[1]],BOARD)
    if not FAR: face(M,[P(i,y-.06,1.) for i in range(m)],V(0,1,0),PITCH)

def drum(M,rng,cx,cz,r,h,y=0.,n=14,weave=.42,lean=.07,skip=()):
    """a round wall: willow woven round crooked stakes below, clay smeared over it above, each stake showing"""
    n=seg(n); bulge=lambda t: 1+.05*np.sin(np.pi*min(1,t*1.1))-lean*t
    P=lambda i,t,q=1.: V(cx+np.cos(i*TWO/n)*r*bulge(t)*q,y+h*t,cz+np.sin(i*TWO/n)*r*bulge(t)*q)
    tone=[rng.uniform(.25,.9) for _ in range(n)]
    rows=6 if not FAR else 1; E=[weave+.05*np.sin(i*2.3)+.04*np.sin(i*TWO/n*2) for i in range(n)]; E.append(E[0])
    for i in range(n):
        if i in skip: continue
        nn=norm(P(i+.5,.5)*V(1,0,1)-V(cx,0,cz)); face(M,[P(i,0,.975),P(i+1,0,.975),P(i+1,1,.975),P(i,1,.975)],nn,WITHY[0]*.7,BOARD) if not FAR else None; ea,eb=E[i],E[i+1]
        for j in range(rows):
            t0,t1,u0,u1=ea*j/rows,ea*(j+1)/rows,eb*j/rows,eb*(j+1)/rows; q=1.012 if (i+j)%2 and not FAR else .992
            c=mix(*WITHY,.25+.6*((i+j)%2 if not FAR else .5))*rng.uniform(.88,1.12)
            face(M,[P(i,t0,q),P(i+1,u0,2-q),P(i+1,u1,2-q),P(i,t1,q)],norm(nn+V(0,-.15,0)),[c*.8,c*.8,c*1.08,c*1.08],BOARD)
        a,b=(mix(*CLAYW,k) for k in (tone[i],tone[(i+1)%n]))
        ma,mb=(ea+1)*.5,(eb+1)*.5
        face(M,[P(i,ea,1.02),P(i+1,eb,1.02),P(i+1,mb,1.015),P(i,ma,1.015)],nn,[a*.72,b*.72,b,a],CLAYP)
        face(M,[P(i,ma,1.015),P(i+1,mb,1.015),P(i+1,1.,1.),P(i,1.,1.)],norm(nn+V(0,.1,0)),[a,b,b*.7,a*.7],CLAYP)
        if FAR<2 and i%2==0: strip(M,P(i,0,1.05),P(i,1.,1.03),norm(P(i,.5)*V(1,0,1)-V(cx,0,cz)),.13,mix(*PEAT,tone[i]))
    return P

def hat(M,rng,cx,cz,R,eave,H,bend=(0,0),n=18,rows=5,curve=1.5,flare=.16,tone=1.,tip=True,moss=.3):
    """the bent hat: thatch in ragged courses, wide and flaring at the brim, drawn up to a crooked tip"""
    n=seg(n); rows=rows if not FAR else 3 if FAR==1 else 2; bx,bz=bend
    def pt(i,v,lift=0.):
        a=i*TWO/n; q=max(0,1-v); rr=R*(.05+.95*v**1.22)*(1+.035*np.sin(a*3+cx)*v); y=eave+H*q**curve-flare*max(0,v-.78)*1.2+.09*np.sin(a*2+1)*v
        k=q**2.1; o=V(np.cos(a),0,np.sin(a)); s=norm(o*H*.8+V(0,R,0))
        return V(cx+bx*k,y-(abs(bx)+abs(bz))*.18*k,cz+bz*k)+o*rr+s*lift
    streak=[rng.uniform(.90,1.10) for _ in range(n)]; ph=rng.uniform(0,6,3)
    def hue_(i,v,k):      # reeds bleach towards the tip, moss grows in drifts, more on the side away from the sun
        a=i*TWO/n; c=mix(*THATCH,np.clip(.80-.45*v+.18*np.sin(a*5+ph[0]),0,1))
        g=np.sin(a*2+ph[1]+v*3)*.5+np.sin(a*3-v*5+ph[2])*.35+.45*np.sin(a)*.8+(v-.55)*1.1+moss*2-.75
        return np.clip(mix(c,mix(*MOSSY,.5+.4*np.sin(a*7+v*9)),smooth(.0,.5,g)*.72)*k*tone,0,1)
    for r in range(rows):
        v0,v1=max(0,(r-.25)/rows),(r+1)/rows; e=[v1+(rng.uniform(-.025,.03) if not FAR else 0) for _ in range(n)]
        for i in range(n):
            j=(i+1)%n; a=(i+.5)*TWO/n; nn=norm(V(np.cos(a)*H,R*.75*(1+v1*.5),np.sin(a)*H))
            k_=streak[i]*rng.uniform(.95,1.05); c0,c1,c2,c3=hue_(i,v0,k_*.78),hue_(i+1,v0,k_*.78),hue_(i+1,v1,k_*1.1),hue_(i,v1,k_*1.1); c=(c2+c3)*.5
            q=[pt(i,v0,.02),pt(i+1,v0,.02),pt(i+1,e[j],.13),pt(i,e[i],.13)]
            face(M,q,nn,[c0,c1,c2,c3],REEDP)
            if not FAR:
                m=pt(i+rng.uniform(.35,.65),max(e[i],e[j])+rng.uniform(.03,.07),.1); face(M,[q[3],q[2],m],nn,[c3,c2,c*.8],REEDP)
            if r==rows-1 and FAR<2: face(M,[q[3],q[2],pt(i+1,e[j]-.035,-.12),pt(i,e[i]-.035,-.12)],norm(V(np.cos(a),-.5,np.sin(a))),[c*.72,c*.72,c*.42,c*.42],LIP)
    if FAR<2:
        for i in range(n): face(M,[pt(i,.99,-.1),pt(i+1,.99,-.1),V(cx,eave+H*.12,cz)],V(0,-1,0),THATCH[0]*.4,REEDP)     # the dark under the brim
    if tip:      # the last wisp of the hat curls over, tied with cord
        t=pt(0,0)*.5+pt(n//2,0)*.5; d=norm(V(bx,abs(bx)+abs(bz)+.55,bz)); e_=t+d*.42+V(bx,0,bz)*.16
        rr=R*.055+.03; s0=M.paint; M.paint=REEDP
        limb(M,[t-d*.12,t+d*.22,e_,e_+norm(V(bx,-.12,bz)+V(1e-3,0,0))*.24],[rr*1.25,rr,rr*.6,.02],lambda p,q: mix(*THATCH,.5+.4*q[1])*tone,5 if not FAR else 3,cap=not FAR); M.paint=s0
        if not FAR: rod(M,t+d*.02,t+d*.1,rr*1.3,rr*1.25,X("#b89a64"),7,paint=BOARD,cap=False)
    return pt

def frame_at(c,out):
    """axes for something set in a round wall at c, looking along out"""
    n=norm(V(out[0],0,out[1])); t=np.cross(V(0,1,0),n); c=V(*c); return lambda a,y,d: c+t*a+V(0,y,0)+n*d, n

def round_window(M,rng,c,out,r=.32,lid=True):
    """a round window: a bent willow hoop, four panes, a lid of reeds held open by a stick"""
    at,n=frame_at(c,out); k=seg(12); C=lambda i,q,d: at(np.cos(i*TWO/k)*q,np.sin(i*TWO/k)*q,d)
    face(M,[C(i,r,.04) for i in range(k)],n,[mix(X("#ffb648"),X("#fff0b0"),.5+.5*np.sin(i*TWO/k)) for i in range(k)],glow=.5)
    for i in range(k):
        cc=mix(*PEAT,.5+.4*np.sin(i*TWO/k)); face(M,[C(i,r*1.27,.05),C(i+1,r*1.27,.05),C(i+1,r*.96,.1),C(i,r*.96,.1)],n,cc,BOARD)
    if FAR: return
    strip(M,at(0,-r,.06),at(0,r,.06),n,.045,PEAT[0]); strip(M,at(-r,0,.065),at(r,0,.065),n,.045,PEAT[0])

def round_door(M,rng,c,out,w=.5,h=1.85,col=None):
    """a door with a rounded head, painted with elder-berry violet, in a frame of bent roots"""
    at,n=frame_at(V(*c)+norm(V(out[0],0,out[1]))*.075,out); col=VIOL if col is None else col; k=6 if not FAR else 3
    top=lambda a: h-.42*(1-np.sqrt(max(0,1-(a/w)**2)))-0.02
    for i in range(k):
        a,b=-w+2*w*i/k,-w+2*w*(i+1)/k; cc=col*rng.uniform(.8,1.15)
        face(M,[at(a+.008,0,.05),at(b-.008,0,.05),at(b-.008,top(b),.05),at(a+.008,top(a),.05)],n,[cc*.65,cc*.65,cc*1.05,cc*1.05],BOARD)
    arch=[at(s*(w+.09),y,.1) for s,y in ((-1,0),(-1.04,h*.45),(-.98,h*.78))]+[at((w+.09)*x,h+.12-.3*x*x,.12) for x in (-.6,0,.6)]+[at(s*(w+.09),y,.1) for s,y in ((.98,h*.78),(1.04,h*.45),(1,0))]
    limb(M,arch,[.12,.09,.085,.08,.085,.08,.085,.09,.12],lambda p,q: mix(*PEAT,.45+.4*q[1]),5 if not FAR else 3,cap=False)
    if FAR: return
    for y in (.4,h*.66): strip(M,at(-w,y,.065),at(w*.35,y,.065),n,.06,PITCH)
    lump(M,at(w*.66,h*.47,.1),.05,lambda p,d: COPPER[1],rng,0,0)

def bottle(M,p,r,h,col,glow=0.,sides=6,neck=.38):
    """a squat bottle, base at p"""
    p=V(*p); s=sides if not FAR else 4; prof=((0,.7),(.18,1.),(.55,.92),(.72,neck),(1.,neck*.9))
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(s):
            q=[p+V(np.cos(a)*r*k,y*h,np.sin(a)*r*k) for a,k,y in ((i*TWO/s,r0,y0),((i+1)*TWO/s,r0,y0),((i+1)*TWO/s,r1,y1),(i*TWO/s,r1,y1))]
            a=(i+.5)*TWO/s; face(M,q,norm(V(np.cos(a),(r0-r1)*r/h*1.5,np.sin(a))),col*(1.25 if i==4 else .8+.12*(i%3)),glow=glow)
    if not FAR: rod(M,p+V(0,h,0),p+V(0,h*1.12,0),r*neck*.8,r*neck*.7,X("#b89468"),5)

def green_lamp(M,p,s=1.):
    """the town's lamp: a round green bottle hung upside down in a net of cord"""
    p=V(*p); k=8 if not FAR else 5; prof=((-.24,.25,0),(-.12,.8,.4),(.03,1.,1.),(.17,.72,.7),(.27,.3,.3))
    for (y0,r0,g0),(y1,r1,g1) in zip(prof,prof[1:]):
        for i in range(k):
            a0,a1=i*TWO/k,(i+1)*TWO/k; R=.19*s
            q=[p+V(np.cos(a)*R*r,y*s,np.sin(a)*R*r) for a,r,y in ((a0,r0,y0),(a1,r0,y0),(a1,r1,y1),(a0,r1,y1))]
            face(M,q,norm(V(np.cos((a0+a1)/2),(r0-r1)*1.2,np.sin((a0+a1)/2))),[mix(*GREENL,.15+.85*g0)]*2+[mix(*GREENL,.15+.85*g1)]*2,glow=.72)
    if FAR: return
    for i in range(0,k,2):
        a=i*TWO/k; rope(M,[p+V(np.cos(a)*.2*s*r,y*s,np.sin(a)*.2*s*r) for y,r in ((-.24,.2),(-.1,.92),(.05,1.02),(.2,.68),(.34,.1))],.011*s,PEAT[0])
    rod(M,p+V(0,.26*s,0),p+V(0,.36*s,0),.07*s,.04*s,PITCH,5)

def hung_lamp(M,rng,a,b,s=1.):
    """a bent bracket from a to b with a lamp on its end"""
    a,b=V(*a),V(*b); crook(M,rng,[a,mix(a,b,.55)+V(0,.12,0),b],.05,sides=4); rope(M,[b,b-V(0,.2,0)],.014,PEAT[0]); green_lamp(M,b-V(0,.52*s,0),s)

def bundle(M,rng,p,L,col,r=.09,n=7):
    """herbs tied by the stalks and hung head down"""
    if FAR==2: return
    p=V(*p); st=X("#7c8448")
    for i in range(n if not FAR else 3):
        a=i*2.4; o=V(np.cos(a),0,np.sin(a)); e=p+o*r*rng.uniform(.8,1.5)-V(0,L*rng.uniform(.8,1.05),0); m=mix(p,e,.45); s=V(-o[2],0,o[0])
        face(M,[p-s*.012,p+s*.012,m+s*.03,m-s*.03],norm(o+V(0,.2,0)),st,both=True)
        cc=col*rng.uniform(.8,1.2); face(M,[m-s*.03,m+s*.03,e+s*.075+V(0,.04,0),e-V(0,.05,0),e-s*.075+V(0,.04,0)],norm(o+V(0,.2,0)),[cc*.85,cc*.85,cc,cc*1.2,cc],both=True)
    if not FAR: rod(M,p-V(0,.02,0),p-V(0,.09,0),.03,.034,X("#c2a772"),5,cap=False)

def moss_beard(M,rng,pts,L=.45):
    """grey-green moss hanging from an edge"""
    if FAR: return
    for p in pts:
        p=V(*p); l=L*rng.uniform(.6,1.3); w=rng.uniform(.05,.1); a=rng.uniform(0,3.1); s=V(np.cos(a),0,np.sin(a))*w; c=mix(X("#7f9466"),X("#aab88a"),rng.random())
        face(M,[p-s,p+s,p+s*.6-V(0,l*.6,0),p-V(0,l,0),p-s*.7-V(0,l*.5,0)],norm(V(-s[2],.6,s[0])),[c*.75,c*.75,c,c*1.1,c],both=True,sway=np.array([0,0,.12,.2,.1]))

def brim(pt,n,k,v=.97): return [pt(i*n/k+.3,v,-.05) for i in range(k)]

# ---------------- huts
def moor_house_a(M,rng):
    """one round room under a tall bent hat, a small landing in front with a bench"""
    floor(M,rng,0,.35,2.55); planks(M,rng,-1.5,1.5,-2.75,-1.55,w=.3)
    legs(M,rng,[(np.cos(a)*2.0,.35+np.sin(a)*2.0) for a in (.5,1.57,2.64,3.7,5.7)]+[(-1.2,-2.5),(1.2,-2.5)])
    drum(M,rng,0,.35,1.95,2.15)
    pt=hat(M,rng,0,.35,2.95,2.0,3.5,(.75,.35))
    round_door(M,rng,(-.35,0,-1.62),(-.12,-1)); round_window(M,rng,(.95,1.3,-1.4),(.5,-1),.31)
    round_window(M,rng,(2.0,1.3,.6),(1,.1),.27,False); round_window(M,rng,(-2.0,1.3,.75),(-1,.2),.27,False); round_window(M,rng,(.2,1.3,2.36),(0,1),.29)
    for x in (-1.35,1.35): crook(M,rng,[(x,0,-2.6),(x*1.06,.95,-2.55),(x*.96,1.95,-2.2)],.085,sides=5)
    hung_lamp(M,rng,(1.32,1.75,-2.3),(1.75,1.98,-2.75),.95)
    rail(M,rng,(.75,0,-2.68),(1.45,0,-2.68),1,.8)
    if not FAR:
        obox(M,(.95,.4,-1.95),(.45,.04,.15),mix(*BOG,.8),paint=BOARD)
        for x in (.65,1.25): obox(M,(x,.19,-1.95),(.045,.19,.12),PEAT[0],paint=BOARD)
        for i,x in enumerate((-1.0,-1.28)): bundle(M,rng,(x,1.9,-2.1+.1*i),.55,(MUST,VIOL*1.25)[i])
    moss_beard(M,rng,brim(pt,18,9))

def moor_house_b(M,rng):
    """a tall hut and a low one grown together, with a covered step between"""
    floor(M,rng,-1.55,.2,2.35); floor(M,rng,1.95,.55,1.95); planks(M,rng,-2.4,2.6,-2.75,-1.2,w=.31)
    legs(M,rng,[(np.cos(a)*1.9-1.55,.2+np.sin(a)*1.9) for a in (.9,2.0,3.1,4.0)]+[(np.cos(a)*1.55+1.95,.55+np.sin(a)*1.55) for a in (-.6,.5,1.7)]+[(-2.1,-2.5),(.2,-2.5),(2.3,-2.5)])
    drum(M,rng,-1.55,.2,1.8,2.75); drum(M,rng,1.95,.55,1.5,1.95,n=12)
    pt=hat(M,rng,-1.55,.2,2.75,2.6,3.7,(-.85,.3)); p2=hat(M,rng,1.95,.55,2.3,1.85,2.3,(.55,-.1),n=15,rows=4)
    round_door(M,rng,(-1.2,0,-1.56),(.15,-1)); round_window(M,rng,(-2.7,1.55,-1.18),(-.62,-.8),.33); round_window(M,rng,(2.05,1.15,-.98),(.05,-1),.29)
    round_window(M,rng,(3.45,1.15,.75),(1,.12),.25,False); round_window(M,rng,(-3.32,1.6,.6),(-1,.2),.29,False); round_window(M,rng,(-1.4,1.6,2.02),(.05,1),.31)
    hung_lamp(M,rng,(-.15,1.9,-1.35),(.35,2.1,-1.95),1.)
    smoke_pipe(M,rng,2.45,1.3,2.3,3.95)
    rail(M,rng,(.4,0,-2.68),(2.5,0,-2.68),2,.85)
    if not FAR:
        for i in range(4): bundle(M,rng,(.6+i*.42,1.72,-1.3),.5,(MUST,X("#a8b06a"),VIOL*1.25,X("#c0583e"))[i])
        crook(M,rng,[(.35,1.78,-1.3),(1.2,1.72,-1.33),(2.1,1.8,-1.3)],.035,sides=4)
        barrel_(M,rng,(2.2,0,-2.0),.8)
    moss_beard(M,rng,brim(pt,18,8)+brim(p2,15,6))

def moor_house_c(M,rng):
    """a hut set in the crown of a dead swamp tree: the trunk goes in below and comes out through the hat"""
    floor(M,rng,0,.2,2.5)
    tree=[V(.3,-2.6,.5),V(.1,-1.2,.35),V(-.1,.0,.2),V(-.2,2.,.3),V(.25,4.0,.6),V(.1,5.3,.9),V(.75,6.4,1.1)]
    lk=lambda p,q: mix(X("#4a3c36"),X("#8a7a68"),.45+.3*q[1]+.25*q[0])
    s0=M.paint; M.paint=BOARD
    limb(M,tree,[.75,.52,.46,.42,.3,.2,.06],lk,8 if not FAR else 4,ridge=.12,rng=rng,cap=False)
    for k,(a,L) in enumerate(((.4,1.9),(1.6,2.2),(2.8,1.8),(3.9,2.1),(5.2,2.0))):     # roots that spread in the water and arms that hold the floor
        o=V(np.cos(a),0,np.sin(a))
        limb(M,[V(.1,-1.3,.35),V(.1,-1.55,.35)+o*L*.5,V(.1,-2.7,.35)+o*L],[.34,.22,.08],lk,5 if not FAR else 3,cap=False)
        limb(M,[V(0,-1.0,.3),V(0,-.6,.25)+o*1.0,V(0,-.12,.2)+o*1.95],[.24,.15,.11],lk,5 if not FAR else 3,cap=False)
    for a,b in ((V(.2,4.4,.65),V(-1.1,5.6,.2)),(V(.12,5.1,.85),V(1.3,5.8,.5))): limb(M,[a,mix(a,b,.5)+V(0,-.12,0),b],[.13,.08,.02],lk,4 if not FAR else 3,cap=False)
    M.paint=s0
    drum(M,rng,0,.2,1.85,2.0); pt=hat(M,rng,0,.2,2.85,1.9,2.1,(.1,.35),curve=1.25,tip=False)
    round_door(M,rng,(.35,0,-1.64),(.15,-1),col=X("#3f7f6a")); round_window(M,rng,(-.95,1.25,-1.45),(-.55,-1),.31); round_window(M,rng,(1.9,1.25,.3),(1,.1),.27,False); round_window(M,rng,(-1.85,1.25,.7),(-1,.3),.27); round_window(M,rng,(.4,1.25,2.02),(.15,1),.28)
    for a,b in ((5.05,5.75),(3.6,4.35)):
        rail(M,rng,(np.cos(a)*2.4,0,.2+np.sin(a)*2.4),(np.cos(b)*2.4,0,.2+np.sin(b)*2.4),2,.85)
    hung_lamp(M,rng,(1.05,1.75,-1.45),(1.35,1.95,-2.05),.95)
    if not FAR:
        rope(M,[(-1.1,5.5,.2),(-1.5,4.2,-.4),(-1.7,3.1,-.9)],.016,PEAT[0]); green_lamp(M,(-1.1,5.05,.2),.8)
        for i in range(4): moss_beard(M,rng,[(-.3-.2*i,5.0+.13*i,.45-.06*i)],.7)
    moss_beard(M,rng,brim(pt,18,9))

def cauldron(M,rng,c,r,liquid=True,lidded=False):
    """a round copper kettle with a rolled rim; base hangs at c"""
    c=V(*c); k=seg(14); prof=((-.95,.12),(-.86,.5),(-.55,.86),(-.1,1.),(.28,.93),(.42,.88))
    P=lambda i,y,q: c+V(np.cos(i*TWO/k)*r*q,y*r,np.sin(i*TWO/k)*r*q)
    for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
        for i in range(k):
            a=(i+.5)*TWO/k; hl=max(0,np.cos(a-4.1))**4; n=norm(V(np.cos(a),(r0-r1)/(y1-y0)*.8,np.sin(a)))
            cc=mix(*COPPER,.3+.12*(i%2)+.55*hl); face(M,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],n,[cc*(.6 if y0<-.5 else .95)]*2+[cc]*2,(-.3,1.))
    for i in range(k): rod(M,P(i,.42,.92),P(i+1,.42,.92),.06*r+.015,.06*r+.015,COPPER[1]*1.05,5 if not FAR else 3,cap=False)
    if lidded:
        for (y0,r0),(y1,r1) in zip(((.44,.92),(.68,.72),(.92,.3)),((.68,.72),(.92,.3),(1.05,.14))):
            for i in range(k):
                a=(i+.5)*TWO/k; hl=max(0,np.cos(a-4.1))**3; face(M,[P(i,y0,r0),P(i+1,y0,r0),P(i+1,y1,r1),P(i,y1,r1)],norm(V(np.cos(a),(r0-r1)/(y1-y0),np.sin(a))),mix(*COPPER,.4+.1*(i%2)+.5*hl),(-.3,1.))
    elif liquid:
        face(M,[P(i,.26,.9) for i in range(k)],V(0,1,0),[mix(X("#5aa03a"),X("#c8f07a"),.5+.5*np.sin(i*1.9)) for i in range(k)],glow=.35)
        if not FAR:
            for i in range(6): a=i*2.4; lump(M,c+V(np.cos(a)*r*.12*i,.28*r,np.sin(a)*r*.12*i),.05+.02*(i%3),lambda p,d: X("#d8ff9a"),rng,0,.05,glow=.4)

def moor_brew(M,rng):
    """the brew house: a great round hall under a double hat, the big still in front with its coiled pipe, herbs drying under the brim"""
    floor(M,rng,0,1.0,4.3); planks(M,rng,-3.6,3.6,-4.6,-1.9,w=.34)
    legs(M,rng,[(np.cos(a)*3.7,1.0+np.sin(a)*3.7) for a in (.1,.8,1.57,2.3,3.04)]+[(x,z) for x in (-3.3,0,3.3) for z in (-4.3,-2.2)],r=.17)
    drum(M,rng,0,1.0,3.5,2.7,n=20)
    pt=hat(M,rng,0,1.0,4.75,2.5,2.35,(.05,.1),n=26,rows=4,curve=1.1,tip=False)
    drum(M,rng,.05,1.1,1.75,1.2,y=4.15,n=12,weave=.2); p2=hat(M,rng,.05,1.1,2.6,5.2,3.5,(-1.0,.45),n=18,rows=4)
    for a in (-1.2,-1.95,0.,3.14): round_window(M,rng,(.05+np.cos(a)*1.76,4.8,1.1+np.sin(a)*1.76),(np.cos(a),np.sin(a)),.25,False)
    round_door(M,rng,(0,0,-2.55),(0,-1),.75,2.15)
    for x,z in ((-1.75,-2.08),(1.75,-2.08)): round_window(M,rng,(x,1.5,z),(x*.55,-1.6),.4)
    for a in (.0,.8,2.3,3.14): round_window(M,rng,(np.cos(a)*3.56,1.5,1+np.sin(a)*3.56),(np.cos(a),np.sin(a)),.36)
    # posts that carry the brim over the porch, with a line of herbs between them
    xs=(-3.3,-1.25,1.25,3.3); zz=(-2.6,-3.6,-3.6,-2.6)
    for x,z in zip(xs,zz): crook(M,rng,[(x,0,z-.15),(x*1.03,1.3,z-.1),(x*.98,2.55,z+.15)],.12,sides=6)
    if FAR<2:
        for i in range(3):
            a,b=V(xs[i],2.3,zz[i]),V(xs[i+1],2.3,zz[i+1])
            if i!=1:
                crook(M,rng,[a,mix(a,b,.5)-V(0,.07,0),b],.045,sides=4)
                for j in range(5): bundle(M,rng,mix(a,b,.14+.18*j)-V(0,.08,0),.6,(MUST,X("#a8b06a"),VIOL*1.3,X("#c0583e"),X("#dcd2b0"))[(j+i)%5],.1)
    # the still
    cauldron(M,rng,(-2.35,1.12,-3.75),.82,lidded=True)
    for a in (.6,2.7,4.7): rod(M,V(-2.35+np.cos(a)*.75,0,-3.75+np.sin(a)*.75),V(-2.35+np.cos(a)*.6,.85,-3.75+np.sin(a)*.6),.05,.05,PITCH,4)
    for i in range(5): lump(M,(-2.35+np.cos(i*1.3)*.3,.1,-3.75+np.sin(i*1.3)*.3),.14,lambda p,d: mix(X("#e2571c"),X("#ffc24a"),.5+.5*d[1]),rng,0,.2,glow=.6)
    if FAR<2:
        cop=lambda p,q: mix(*COPPER,.5+.45*q[1])
        limb(M,[V(-2.35,1.95,-3.75),V(-2.35,2.35,-3.78),V(-1.9,2.5,-3.95),V(-1.15,2.05,-4.1),V(-1.0,1.55,-4.1)],[.1,.085,.07,.06,.05],cop,6 if not FAR else 3,cap=False)
        if not FAR:
            coil=[V(-1.0+np.cos(t)*.2,1.55-.055*t,-4.1+np.sin(t)*.2) for t in np.linspace(0,14,29)]; limb(M,coil,[.03]*len(coil),cop,4,cap=False)
        rod(M,(-1.0,.18,-4.1),(-1.0,.8,-4.1),.26,.3,mix(*BOG,.4),8,paint=BOARD,cap=False); bottle(M,(-1.0,0,-4.1),.12,.2,GREENL[0],.3)
    # a counter with the day's bottles
    obox(M,(2.35,.86,-3.85),(1.0,.05,.32),mix(*BOG,.8),paint=BOARD); obox(M,(2.35,.42,-3.8),(.92,.42,.24),mix(*PEAT,.7),paint=BOARD)
    for i in range(7 if FAR<2 else 0):
        c=(GREENL[0],X("#d8a23a"),X("#8a5ab0"),X("#c84a3a"),X("#5ab0b8"))[i%5]; bottle(M,(1.55+i*.27,.91,-3.88+.1*(i%2)),.085+.03*(i%3==0),.24+.07*(i%2),c,.25)
    hung_lamp(M,rng,(1.25,2.2,-3.55),(1.2,2.42,-4.3),1.25); hung_lamp(M,rng,(-3.3,2.1,-2.65),(-3.75,2.3,-3.15),1.1); hung_lamp(M,rng,(3.3,2.1,-2.65),(3.75,2.3,-3.15),1.1)
    smoke_pipe(M,rng,2.3,2.4,3.4,5.7)
    moss_beard(M,rng,brim(pt,26,12)+brim(p2,18,7))

# ---------------- walks
def moor_walk(M,rng):
    """4 m of boardwalk along x, 2.2 m wide, a rope on one side"""
    planks(M,rng,-2.,2.,-1.1,1.1,w=.275,joints=False)
    for x in (-1.35,1.35):
        for z in (-.95,.95): crook(M,rng,[(x+.12*np.sign(x),-2.6,z*1.3),(x,-1.2,z*1.08),(x,-.12,z)],.12,sides=5,wet=True)
        if not FAR: crook(M,rng,[(x,-.24,-1.15),(x,-.26,1.15)],.08,sides=4)

def moor_round(M,rng):
    """a round place where walks meet, 3 m from the middle to the edge, with posts for ropes and one green lamp"""
    floor(M,rng,0,0,3.); legs(M,rng,[(np.cos(a)*2.5,np.sin(a)*2.5) for a in np.arange(7)*TWO/7])

def moor_ramp(M,rng):
    """a crooked ramp: the boards at z=+1.5, the ground 1 m lower at z=-1.5"""
    y=lambda z: -1.0*(1.5-z)/3.0
    for i in range(9):
        a,b=-1.5+i*3/9,-1.5+(i+1)*3/9; c=mix(*BOG,rng.random()); j=rng.uniform(-.05,.05)
        face(M,[V(-.95+j,y(a)+.02,a+.014),V(.95+j,y(a)+.02,a+.014),V(.95+j,y(b)+.02,b-.014),V(-.95+j,y(b)+.02,b-.014)],norm(V(0,3,-1)),[c,c*.95,c*1.04,c],BOARD,both=True)
        if not FAR: obox(M,(j,y(a)+.045,a+.05),(.85,.022,.03),PEAT[1],pitch=-.32,paint=BOARD)
    for x in (-.98,.98):
        beam(M,[V(x,-1.08,-1.55),V(x,-.08,1.5)],.17,PEAT[1]*.9,rng)
        crook(M,rng,[(x*1.04,-2.0,-1.4),(x*1.08,-1.,-1.42),(x*1.1,-.1,-1.4)],.08); crook(M,rng,[(x*1.04,-1.4,1.4),(x*1.1,.2,1.42),(x*1.06,.9,1.4)],.08)
        rope(M,[(x*1.1,-.15,-1.4),(x*1.12,.15,0),(x*1.06,.85,1.4)],.03)

def moor_rail(M,rng):
    """2 m of rope between crooked posts, for the edge of a walk"""
    for x in (-.95,.95): crook(M,rng,[(x,-.3,0),(x+.03,.45,.02),(x-.02,.98,0)],.07)
    for y,s in ((.88,.14),(.5,.1)): rope(M,[(-.95,y,0),(-.4,y-s*.85,0),(0,y-s,0),(.4,y-s*.85,0),(.95,y,0)],.03)
    if not FAR: bundle(M,rng,(.2,.76,-.05),.3,X("#a8b06a"),.05,5)

# ---------------- small things
def moor_lamp(M,rng):
    """a crooked pole that bows over the walk with a green bottle on its cord"""
    crook(M,rng,[(0,-.5,.1),(.05,.9,.14),(-.03,1.9,.08),(0,2.6,-.16),(0,2.72,-.5)],.1,sides=6,taper=.4)
    rope(M,[(0,2.7,-.48),(0,2.44,-.48)],.016,PEAT[0]); green_lamp(M,(0,2.08,-.48),1.35)
    if not FAR:
        for y in (.95,1.02): rod(M,(.05,y,.14),(.05,y+.045,.14),.115,.115,X("#c2a772"),7,paint=BOARD,cap=False)
        strip(M,(.05,1.0,.02),(.0,.5,-.03),NF,.12,VIOL,CL); strip(M,(.09,1.0,.02),(.15,.62,-.02),NF,.1,VIOL*.8,CL); moss_beard(M,rng,[(0,2.55,-.2),(0,2.68,-.38)],.4)

def moor_rack(M,rng):
    """the drying frame: three poles of herbs"""
    for x in (-1.25,1.25):
        for s in (-1,1): crook(M,rng,[(x,0,s*.55),(x+.03,1.,s*.3),(x,2.15,-s*.03)],.065)
    hs=(MUST,X("#a8b06a"),VIOL*1.3,X("#c0583e"),X("#dcd2b0"),X("#7fa04a"))
    for y,z,k in ((2.05,0,8),(1.35,-.3,7),(1.35,.3,7)):
        crook(M,rng,[(-1.45,y,z),(0,y-.05,z),(1.45,y,z)],.04,sides=4)
        for i in range(k): bundle(M,rng,(-1.1+2.2*i/(k-1),y-.04,z),rng.uniform(.5,.7),hs[int(rng.integers(6))],.1,6)
        if FAR==2: face(M,[V(-1.2,y,z),V(1.2,y,z),V(1.2,y-.55,z),V(-1.2,y-.55,z)],NF,X("#9a8a4a"),both=True)

def moor_kettle(M,rng):
    """the common kettle: it never goes out, anybody may stir it"""
    for a in (.5,2.6,4.7): crook(M,rng,[(np.cos(a)*1.15,0,np.sin(a)*1.15),(np.cos(a)*.65,1.2,np.sin(a)*.65),(np.cos(a+.3)*.08,2.35,np.sin(a+.3)*.08)],.075)
    rope(M,[(0,2.2,0),(0,1.5,0)],.025,PITCH)
    for a in (0,2.09,4.19): rope(M,[(0,1.52,0),(np.cos(a)*.5,1.16,np.sin(a)*.5)],.018,PITCH)
    cauldron(M,rng,(0,.93,0),.6)
    for i in range(7): a=i*.9; lump(M,(np.cos(a)*.24,.1,np.sin(a)*.24),.13,lambda p,d: mix(X("#e2571c"),X("#ffc24a"),.5+.5*d[1]),rng,0,.2,glow=.6)
    for i in range(9): a=i*.7; lump(M,(np.cos(a)*.66,.07,np.sin(a)*.66),.15,lambda p,d: mix(X("#4e4c48"),X("#8a867a"),.5+.5*d[1]),rng,0,.15,.7)
    crook(M,rng,[(.15,1.1,-.1),(.5,1.65,-.4),(.85,2.05,-.65)],.03,sides=4)
    for x,z in ((1.35,-.7),(-1.3,-.75)): stump(M,rng,(x,0,z),.27,.42);
    if not FAR:
        for i in range(3): bottle(M,(-1.3+.14*(i-1),.42,-.75+.1*(i%2)),.07,.2,(GREENL[0],X("#d8a23a"),X("#8a5ab0"))[i],.25)

def moor_eels(M,rng):
    """the eel man's corner: long traps, a barrel with its lid tied down"""
    for i,(x,y,z,w) in enumerate(((-.5,.24,.15,.1),(.15,.24,-.05,-.15),(-.2,.62,.05,.0))): trap(M,rng,(x,y,z),.23,1.5,w+1.45)
    barrel_(M,rng,(.95,0,.15),1.05)
    if not FAR:
        lump(M,(.95,.98,.15),.14,lambda p,d: mix(X("#6e6c66"),X("#a8a498"),.5+.5*d[1]),rng,0,.15,.6); rope(M,[(.62,.7,-.1),(.95,.96,-.05),(1.28,.7,-.1)],.02)
    crook(M,rng,[(1.35,0,.45),(1.45,.9,.5),(1.4,1.7,.45)],.05,sides=4)
    for i in range(3): strip(M,(1.38,1.6-.12*i,.42),(1.3-.12*i,1.0-.1*i,.36),NF,.06,mix(X("#3e4a4a"),X("#6e7a68"),i/2.),BOARD)

def moor_punt(M,rng):
    """a flat fen boat with a pole; y=0 is the water"""
    L,W=2.1,.52; sec=[(-L,.62,.34),(-L*.6,.95,.06),(L*.6,.95,.06),(L,.55,.38)]
    for (x0,w0,y0),(x1,w1,y1) in zip(sec,sec[1:]):
        for s in (-1,1):
            c=mix(*PEAT,rng.uniform(.4,.9)); q=[V(x0,y0-.12,s*W*w0*.82),V(x1,y1-.12,s*W*w1*.82),V(x1,.42+.12*(abs(x1)>L*.9),s*W*w1),V(x0,.42+.12*(abs(x0)>L*.9),s*W*w0)]
            face(M,q,V(0,.1,s),c,BOARD); face(M,[p-V(0,0,s*.04) for p in q],V(0,.1,-s),mix(*BOG,.5)*.8,BOARD); rod(M,q[3],q[2],.045,.045,VIOL*.9,4,paint=BOARD,cap=False)
        c=mix(*BOG,.6); face(M,[V(x0,y0,-W*w0*.82),V(x1,y1,-W*w1*.82),V(x1,y1,W*w1*.82),V(x0,y0,W*w0*.82)],norm(V(-(y1-y0),x1-x0,0)),c*.85,BOARD)
    for s in (-1,1): x,w,y=sec[0 if s<0 else 3]; face(M,[V(x,y-.12,-W*w*.82),V(x,y-.12,W*w*.82),V(x,.54,W*w),V(x,.54,-W*w)],V(s,0,0),PEAT[1],BOARD,both=True)
    for x in (-.8,.7): obox(M,(x,.33,0),(.13,.025,.5),mix(*BOG,.8),paint=BOARD)
    crook(M,rng,[(-1.9,.5,.2),(0,.52,.28),(2.3,.6,.3)],.03,sides=4,taper=1.)
    crook(M,rng,[(2.35,-1.4,-.3),(2.42,.2,-.3),(2.36,.95,-.32)],.08,wet=True); rope(M,[(2.0,.5,0),(2.2,.36,-.15),(2.38,.7,-.3)],.02)
    if not FAR: crook(M,rng,[(-1.75,.5,-.1),(-1.8,1.0,-.1),(-1.65,1.35,-.1)],.035,sides=4); green_lamp(M,(-1.62,1.08,-.1),.65)

def moor_stall(M,rng):
    """tonics and roots for sale under a leaning roof of reeds"""
    for x,z,h in ((-1.4,-.7,2.05),(1.4,-.7,2.1),(-1.35,.8,2.5),(1.35,.8,2.55)): crook(M,rng,[(x,0,z),(x*1.03,1.1,z),(x,h,z*.97)],.08)
    n=8 if not FAR else 3
    for r in range(3 if not FAR else 1):
        k=3 if not FAR else 1
        for i in range(n):
            a,b=-1.75+3.5*i/n,-1.75+3.5*(i+1)/n; f=lambda x,t: V(x,2.68-.62*t+.06*np.sin(x*2.1),1.05-2.2*t); t0,t1=max(0,r/k-.06),(r+1)/k+rng.uniform(-.02,.03)
            c=mix(*THATCH,rng.uniform(.62,.8)); c=mix(c,mix(*MOSSY,.5),smooth(-.2,.9,np.sin(a*1.3+.5)+r*.35-.3)*.7)
            face(M,[f(a,t0),f(b,t0),f(b,t1)+V(0,.07,0),f(a,t1)+V(0,.07,0)],norm(V(0,1,-.3)),[c*1.05,c*1.05,c*.85,c*.85],REEDP); face(M,[f(a,t0)-V(0,.05,0),f(b,t0)-V(0,.05,0),f(b,t1)-V(0,.03,0),f(a,t1)-V(0,.03,0)],V(0,-1,.2),THATCH[0]*.5,REEDP)
            face(M,[f(a,t1)-V(0,.03,0),f(b,t1)-V(0,.03,0),f(b,t1)+V(0,.07,0),f(a,t1)+V(0,.07,0)],NF,THATCH[0]*.8,REEDP)
    obox(M,(0,.86,-.6),(1.35,.05,.34),mix(*BOG,.8),paint=BOARD)
    for i in range(5): c=VIOL if i%2 else MUST; a,b=-1.3+2.6*i/5,-1.3+2.6*(i+1)/5; face(M,[V(a,.82,-.96),V(b,.82,-.96),V(b,.22+.05*(i%2),-.98),V(a,.22+.05*(i%2),-.98)],NF,[c,c,c*.75,c*.75],CL,both=True,sway=np.array([0,0,.05,.05]))
    cols=(GREENL[0],X("#d8a23a"),X("#8a5ab0"),X("#c84a3a"),X("#5ab0b8"))
    for i in range(9 if FAR<2 else 0): bottle(M,(-1.15+i*.2,.91,-.62+.12*(i%2)),.075+.03*(i%4==0),.22+.08*(i%3==1),cols[i%5],.25)
    if not FAR:
        for i in range(6): lump(M,(.85+.13*(i%3),.97,-.75+.16*(i//3)),.085,lambda p,d: mix(X("#7a5a3a"),X("#c89a66"),.5+.5*d[1]),rng,0,.2,1.2)
        for i in range(5): bundle(M,rng,(-1.1+.55*i,2.02,-.72),.42,(MUST,VIOL*1.3,X("#a8b06a"),X("#c0583e"),X("#dcd2b0"))[i],.08,6)
        crook(M,rng,[(-1.4,2.02,-.7),(0,2.03,-.74),(1.4,2.04,-.7)],.03,sides=4)
    for x in (-.9,.0,.9): barrel_(M,rng,(x,0,.5),.72) if FAR<2 else None
    green_lamp(M,(-1.62,1.62,-1.0),.95); rope(M,[(-1.62,1.95,-1.0),(-1.62,2.15,-1.0)],.014,PEAT[0])

def moor_gate(M,rng):
    """two bowed trees tied together over the way, hung with bottles, bones and ribbons: here the town begins"""
    lk=lambda p,q: mix(X("#4a3c36"),X("#8a7a68"),.45+.3*q[1]+.25*q[0]); s0=M.paint; M.paint=BOARD
    for s in (-1,1):
        limb(M,[V(s*1.9,-2.6,.1),V(s*1.75,-.6,.05),V(s*1.85,1.2,0),V(s*1.6,2.7,0),V(s*.75,3.7,0),V(-s*.25,3.95,s*.08)],[.34,.25,.2,.16,.11,.04],lk,7 if not FAR else 4,ridge=.1,rng=rng,cap=False)
        limb(M,[V(s*1.68,2.4,0),V(s*2.3,3.2,.1),V(s*2.5,3.9,-.1)],[.1,.06,.015],lk,4 if not FAR else 3,cap=False)
        limb(M,[V(s*1.85,1.4,0),V(s*2.35,1.8,-.15)],[.08,.04],lk,4 if not FAR else 3)
        green_lamp(M,(s*2.35,1.3,-.15),1.2); rope(M,[(s*2.35,1.68,-.15),(s*2.35,1.8,-.15)],.016,PEAT[0])
    M.paint=s0
    for i,(x,L,c) in enumerate(((-.95,.55,VIOL),(-.5,.9,MUST),(-.1,.7,X("#dcd2b0")),(.3,1.0,VIOL*1.2),(.65,.6,MUST),(1.0,.75,X("#a8b06a")))):
        y=3.72-.25*x*x; rope(M,[(x,y,0),(x,y-L*.5,0)],.012,PEAT[0])
        if i%3==2: bottle(M,(x,y-L*.5-.26,0),.08,.24,GREENL[1],.5)
        elif FAR<2: face(M,[V(x-.05,y-L*.5,0),V(x+.05,y-L*.5,0),V(x+.07,y-L-.1,0),V(x-.03,y-L-.22,0)],NF,c,CL,both=True,sway=np.array([0,0,.12,.14]))
    for y in (3.55,3.68): rod(M,(-.35,y+.1,0),(.35,y+.12,0),.13,.13,X("#c2a772"),6,paint=BOARD,cap=False)
    moss_beard(M,rng,[(s*x,y,0) for s in (-1,1) for x,y in ((1.5,2.8),(1.15,3.25),(1.8,2.0))],.7)

NAMES=("moor_house_a","moor_house_b","moor_house_c","moor_brew","moor_walk","moor_round","moor_ramp","moor_rail","moor_lamp","moor_rack","moor_kettle","moor_eels","moor_punt","moor_stall","moor_gate")
STAND=("moor_house_a","moor_house_b","moor_house_c","moor_brew","moor_stall","moor_gate")
