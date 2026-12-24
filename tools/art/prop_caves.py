"""Things that stand or hang in the caves: the onion basket and the set of one solid prop each.
Front faces -Z, origin on the floor (root_curtain: at the roof it hangs from). Glow is in UV.x."""
from prop_town import *
import prop_rocks as R

def poly(M,P,N,C,glow,paint=(0,0),both=False):
    """face() with its own glow at every corner"""
    P=np.asarray(P,float); n=len(P); N=np.asarray(N,float); N=np.tile(N,(n,1)) if N.ndim==1 else N
    C=np.asarray(C,float); C=np.tile(C,(n,1)) if C.ndim==1 else C
    F=M._orient(P,np.array([(0,i,i+1) for i in range(1,n-1)]),N)
    if both: F=np.vstack([F,F[:,::-1]])
    M.add(P,F,N,C,np.c_[np.broadcast_to(glow,n),np.zeros(n)],uv2=paint)

def bead(M,c,r,col,rng,*a,**k): octa(M,c,r,lambda p,d: col*(1+.14*d[1]),rng,*a,**k)

def shaft(M,base,axis,h,r,sides,cols,glows,cap=.3,paint=(0,0),twist=0.):
    """a flat-sided pointed column; cols and glows: (foot, shoulder, tip)"""
    base=V(*base); d=norm(V(*axis)); u=norm(np.cross(d,V(.13,.2,1))); w=np.cross(d,u)
    ring=lambda t,k: base+d*h*t+(u*np.cos(k*2*np.pi/sides+twist)+w*np.sin(k*2*np.pi/sides+twist))*r*(1-.18*t)
    tip=base+d*h*(1+cap*r*2/max(h,.01))
    for k in range(sides):
        a=(k+.5)*2*np.pi/sides+twist; o=u*np.cos(a)+w*np.sin(a); light=.86+.22*(k%2)+.1*o[1]
        q=[ring(0,k),ring(0,k+1),ring(1,k+1),ring(1,k)]
        poly(M,q,o,np.clip([cols[0]*light,cols[0]*light,cols[1]*light,cols[1]*light],0,1),[glows[0],glows[0],glows[1],glows[1]],paint)
        poly(M,[q[3],q[2],tip],norm(o+d),np.clip([cols[1]*light,cols[1]*light,cols[2]],0,1),[glows[1],glows[1],glows[2]],paint)

def rubble(M,rng,spots,col,paint=(-.75,1.)):
    for x,z,r in spots: stone(M,(x,r*.25,z),(r,r*.55,r*.85),rng,col=col*rng.uniform(.85,1.12),paint=paint)

def slab(M,rng,planes,inside,col,paint=(-.75,1.),bevel=.3):
    f=R.faces_of(planes,inside); R.block(M,V(0,0,0),(1.,.6,.6),rng,col,bevel=bevel,paint=paint,faces=f)

# ---------------- the basket the task looks for
def onion(M,rng,c,r,tilt=(0,1,0),glow=.24):
    c=V(*c); d=norm(V(*tilt)); u=norm(np.cross(d,V(.2,.1,1))); w=np.cross(d,u); n=8
    prof=((-.82,.35),(-.45,.9),(.08,1.04),(.55,.75),(.9,.26),(1.18,.06))
    base=mix(X("#c98526"),X("#e8ae45"),rng.random()); P=[];N=[];C=[]
    for i,(y,rr) in enumerate(prof):
        for k in range(n):
            a=k*2*np.pi/n; o=u*np.cos(a)+w*np.sin(a); P.append(c+o*r*rr+d*r*y); N.append(norm(o*.9+d*(y*.8)))
            skin=base*(1.18 if k%2 else .9)*(.82+.2*(y+.8)/1.9); C.append(np.clip(mix(skin,X("#f3d79a"),smooth(.4,1.1,y)),0,1))
    F=[]
    for i in range(len(prof)-1):
        for k in range(n):
            a,b=i*n+k,i*n+(k+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,C,(glow,0))
    top=c+d*r*1.15
    for j in range(2):   # green stumps
        e=norm(d+u*(j-.5)*.9+w*rng.uniform(-.3,.3))
        shaft(M,top-d*.008,e,r*rng.uniform(.5,.85),r*.11,3,(X("#6f8a30"),X("#9cbc48"),X("#c2da70")),(glow,glow,glow),.5)

def basket(M,rng):
    n=18; ys=np.linspace(0,.235,6); rad=lambda y: .2+.06*(y/.235)**.7
    pt=lambda y,k,out=0.: V(np.cos(k*2*np.pi/n)*(rad(y)+out),y,np.sin(k*2*np.pi/n)*(rad(y)+out)*.9)
    for i,(a,b) in enumerate(zip(ys,ys[1:])):   # the weave: in and out, two tones
        for k in range(n):
            up=(i+k)%2; c=X("#b88a4a") if up else X("#86602e"); o=norm(pt(0,k+.5)*V(1,0,1))
            face(M,[pt(a,k,.008*up),pt(a,k+1,.008*up),pt(b,k+1,.008*up),pt(b,k,.008*up)],o,c*(.92+.16*rng.random()),(-.55,.3))
    face(M,[pt(.004,k) for k in range(n)],V(0,1,0),X("#5a4020"))
    ring=[pt(.243,k,.008) for k in range(n+1)]
    for k,(a,b) in enumerate(zip(ring,ring[1:])): rod(M,a,b,.023,.023,X("#d0a45c") if k%2 else X("#a87c40"),4,paint=(-.55,.3),cap=False)
    arc=[V(np.cos(t)*.262,.235+np.sin(t)*.205,0) for t in np.linspace(0,np.pi,13)]
    for k,(a,b) in enumerate(zip(arc,arc[1:])): rod(M,a,b,.017,.017,X("#c89c56") if k%2 else X("#9a7038"),4,paint=(-.55,.3),cap=False)
    for x,y,z,r in ((-.14,.22,-.07,.082),(.02,.23,-.12,.078),(.15,.22,-.04,.08),(.09,.23,.11,.084),(-.09,.22,.1,.08),(-.03,.29,0,.086),(.09,.295,-.02,.07)):
        onion(M,rng,(x,y,z),r,(x*1.6+rng.uniform(-.2,.2),1,z*1.6+rng.uniform(-.2,.2)))
    onion(M,rng,(.38,.068,-.13),.08,(.9,.45,-.3)); onion(M,rng,(-.2,.064,-.33),.075,(-.6,.35,-.7))

# ---------------- the set
def ice_spire(M,rng):
    cols=(X("#4aa8e8"),X("#8fd2f6"),X("#eaffff"))
    for (x,z),h,r,ax in (((0,0),2.1,.24,(.02,1,0)),((.34,.06),1.45,.18,(.22,1,.05)),((-.33,.1),1.6,.19,(-.2,1,.1)),((.1,-.32),.95,.14,(.1,1,-.3)),((-.18,-.28),.7,.12,(-.3,1,-.35)),
                         ((.02,.36),1.15,.15,(0,1,.28)),((.52,-.2),.55,.1,(.5,1,-.2)),((-.55,-.1),.6,.11,(-.55,1,-.1)),((.3,.4),.6,.1,(.3,1,.45))):
        shaft(M,(x,-.05,z),ax,h,r,6,cols,(.55,.3,.75),1.1,twist=rng.random())
    for a in range(7): shaft(M,(np.cos(a*.9)*.5,0,np.sin(a*.9)*.45),(np.cos(a*.9),1.2,np.sin(a*.9)),.16,.07,4,cols,(.6,.45,.7),1.)

def salt_cluster(M,rng):
    rubble(M,rng,((0,0,.5),(.38,.12,.28),(-.4,-.05,.26),(.1,-.36,.2)),X("#b9a4a4"))
    def cube(c,s,yaw,pitch,roll):
        obox(M,c,(s,s,s),mix(X("#f6f1ee"),X("#f2aebc"),.15+rng.random()*.75),yaw,pitch,roll,paint=(0,0),glow=.16)
    for x,y,z,s in ((0,.34,0,.17),(.2,.27,-.1,.11),(-.22,.25,.02,.13),(.04,.57,.05,.09),(-.08,.2,-.27,.1),(.3,.18,.16,.12),(-.34,.14,-.2,.08),(.14,.46,.13,.07),(-.16,.45,-.05,.07),(.44,.11,-.12,.07),(-.02,.16,.3,.1)):
        cube((x,y,z),s,rng.uniform(0,3),rng.uniform(-.5,.5),rng.uniform(-.5,.5))
    for i in range(18):
        a=i*2.4; d=(np.cos(a)*rng.uniform(.4,1.1),1,np.sin(a)*rng.uniform(.4,1.1))
        shaft(M,(np.cos(a)*.24,.14,np.sin(a)*.2),d,rng.uniform(.25,.55),.022,3,(X("#f0d0d4"),X("#fff4f2"),X("#ffffff")),(.12,.25,.45),2.5)

def glass_shard(M,rng):
    def blade(ang,L,w,z,lean):
        d=norm(V(np.sin(ang),np.cos(ang),lean)); s=norm(np.cross(d,V(0,0,1))); n=norm(np.cross(s,d))
        if n[2]>0: n=-n
        base=V(np.sin(ang)*.16,.05,z)
        out=[base-s*w*.5,base+d*L*.55-s*w,base+d*L*.86-s*w*.45,base+d*L,base+d*L*.45+s*w*.75,base+s*w*.55]
        mid=base+d*L*.4
        dk=(X("#0e0b14"),X("#181222"),X("#2a2038"),X("#6a5a86"),X("#1c1628"),X("#0e0b14"))
        for side in (1,-1):   # two facets a side meet on a ridge, so the glass catches the light
            ridge=mid+n*side*.055
            for i in range(6):
                a,b=out[i],out[(i+1)%6]; fn=norm(np.cross(a-ridge,b-ridge)); fn=fn if np.dot(fn,n*side)>0 else -fn
                poly(M,[ridge,a,b],fn,[X("#1a1426") if i%2 else X("#2c2240"),dk[i],dk[(i+1)%6]],0.)
        for i in (0,1,2,3,4):   # the hot edge
            a,b=out[i],out[i+1]; o=norm(np.cross(b-a,n)); o=o if np.dot(o,(a+b)/2-mid)>0 else -o
            h0,h1=(1.-i/6),(1.-(i+1)/6) if i<3 else (i-2)/4
            for side in (1,-1):
                q=[a+n*side*.008,b+n*side*.008,b+(mid-b)*.1+n*side*.026,a+(mid-a)*.1+n*side*.026]
                poly(M,q,n*side,[mix(X("#c8341a"),X("#ffb040"),h0*.7),mix(X("#c8341a"),X("#ffb040"),h1*.7),X("#5a1a1c"),X("#5a1a1c")],[.85,.85,.3,.3])
    for ang,L,w,z,lean in ((0,1.7,.2,.05,0),(-.42,1.35,.18,-.02,-.08),(.46,1.4,.18,-.03,-.1),(-.86,.95,.15,.06,.05),(.92,1.0,.15,.07,.08),(.2,1.05,.13,-.14,-.3),(-.2,.85,.12,-.16,-.38)):
        blade(ang,L,w,z,lean)
    rubble(M,rng,((-.3,-.1,.2),(.32,-.08,.18),(0,-.22,.15),(.02,.18,.24)),X("#2a2430"))
    for x,z in ((-.14,-.3),(.17,-.27),(.02,-.34),(-.36,-.22)): bead(M,(x,.03,z),.032,X("#ff9030"),rng,.3,.6,glow=.9)

def root_curtain(M,rng):
    bark=lambda c: (lambda p,o: c*(1+.16*o[1])*(.75+.25*smooth(-3.,0,p[1])))
    def root(x,z,L,r,sides,n,glow=0.):
        ph=rng.uniform(0,6.3); pts=[V(x+np.sin(t*4.5+ph)*.12*t+rng.uniform(-.04,.04),-L*t,z+np.cos(t*3.7+ph)*.1*t) for t in np.linspace(0,1,n)]
        limb(M,pts,r*(1-np.linspace(0,1,n))**.7+.012,bark(mix(X("#5a4030"),X("#9a7450"),rng.random())),sides)
        return pts
    for i,x in enumerate((-1.75,-1.22,-.74,-.2,.3,.85,1.32,1.8)):
        pts=root(x+rng.uniform(-.1,.1),rng.uniform(-.14,.14),(2.2,3.0,1.9,2.7,3.0,2.1,2.85,1.7)[i],rng.uniform(.1,.17),4,5)
        a=pts[1 if i%2 else 2]; b=a+V(rng.choice([-1,1])*rng.uniform(.18,.4),-rng.uniform(.5,.95),rng.uniform(-.14,.14))
        limb(M,[a,(a+b)/2+V(0,.1,0),b],[.05,.028,.008],bark(X("#80603e")),3)
    top=[V(x,-.04-.07*(i%2),.05*(i%3-1)) for i,x in enumerate(np.linspace(-2.0,2.0,7))]
    limb(M,top,[.1,.17,.14,.19,.13,.17,.09],bark(X("#5e442e")),4)
    for x in (-1.5,-.48,.55,1.55): limb(M,[V(x,-.05,0),V(x+.2,-.5,-.05),V(x+.48,-.08,0)],[.05,.04,.045],bark(X("#70523a")),3,cap=False)

def arc_vein(M,rng):
    col=R.stone("#2c2e3e","#545668","#7c7e90",1.6,"#6a5a58")
    planes=[(V(0,-1,0),.1),(V(0,0,-1),.26),(V(0,0,1),.34),(norm(V(-1,.2,0)),1.02),(norm(V(1,.3,0)),1.05),(norm(V(-.25,1,0)),1.3),(norm(V(.45,1,0)),1.36),
            (norm(V(-1,1,-.3)),1.45),(norm(V(1,1,-.2)),1.5),(norm(V(0,.6,1)),.95),(norm(V(-1,0,1)),1.0),(norm(V(1,0,1)),1.05)]
    slab(M,rng,planes,(0,.5,0),col,bevel=.22)
    zig=[V(-.82,.22,0),V(-.5,.52,0),V(-.36,.4,0),V(-.08,.86,0),V(.12,.66,0),V(.42,1.02,0),V(.52,.88,0),V(.74,1.14,0)]
    wid=[.02,.055,.045,.075,.06,.065,.045,.012]
    side=[norm(np.cross(norm(zig[min(i+1,7)]-zig[max(i-1,0)]),V(0,0,1))) for i in range(8)]
    for i in range(7):
        for k,z,c,g in ((2.3,-.268,X("#2a4a8a"),.35),(1.,-.282,X("#8fd0ff"),.85),(.35,-.29,X("#f4ffff"),1.)):
            q=[zig[i]-side[i]*wid[i]*k,zig[i+1]-side[i+1]*wid[i+1]*k,zig[i+1]+side[i+1]*wid[i+1]*k,zig[i]+side[i]*wid[i]*k]
            poly(M,[p+V(0,0,z) for p in q],V(0,0,-1),c,g)
    for i,(j,dx,dy) in enumerate(((1,-.08,.1),(3,.12,.05),(3,-.13,-.05),(5,.02,.11),(4,.1,-.09),(6,.11,-.07))):
        p=zig[j]+V(dx,dy,-.25)
        shaft(M,p,(dx*3,dy*3,-1),.09,.038,4,(X("#3a6ab0"),X("#a8dcff"),X("#ffffff")),(.4,.6,.9),1.2)
    rubble(M,rng,((-.85,-.4,.19),(.8,-.36,.16),(.55,-.48,.09),(-.5,-.46,.08)),X("#4a4c5c"))

def kiva_post(M,rng):
    sand=[X("#c07c48"),X("#d99a5c"),X("#a8623a"),X("#e8b878")]
    def ring(y,r,a0=np.pi/8): return [V(np.cos(a0+k*np.pi/4)*r,y,np.sin(a0+k*np.pi/4)*r) for k in range(8)]
    prof=((0,.36,0),(.2,.34,0),(.24,.25,2),(.62,.23,1),(.66,.27,3),(.76,.27,0),(.8,.215,2),(1.28,.205,1),(1.32,.255,3),(1.4,.255,0),(1.44,.2,2),(1.78,.19,1),(1.86,.24,0),(2.36,.24,1),(2.42,.3,3),(2.54,.29,0),(2.6,.14,3))
    for (y0,r0,c),(y1,r1,_) in zip(prof,prof[1:]):
        a,b=ring(y0,r0),ring(y1,r1)
        for k in range(8):
            o=norm((a[k]+a[(k+1)%8])*V(1,0,1)); n=norm(o+V(0,(r0-r1)/max(y1-y0,.03)*.6,0))
            face(M,[a[k],a[(k+1)%8],b[(k+1)%8],b[k]],n,sand[c]*(.93+.14*rng.random()),(-.6,1.))
    face(M,ring(2.6,.14),V(0,1,0),sand[3],(-.6,1.))
    def flat(pts,z,c,glow=0.): face(M,[V(x,y,z) for x,y in pts],NF,c,glow=glow)
    cy=2.09; circ=lambda r,n,a0=0.: [(np.cos(a0+i*2*np.pi/n)*r,cy+np.sin(a0+i*2*np.pi/n)*r) for i in range(n)]
    for i in range(12):   # rays
        a=i*np.pi/6; p=lambda r,d: (np.cos(a+d)*r,cy+np.sin(a+d)*r)
        flat([p(.24,-.17),p(.41 if i%2==0 else .34,0),p(.24,.17)],-.262-(i%2)*.004,X("#e8a838") if i%2==0 else X("#b8502c"))
    disc=circ(.26,16)
    flat(disc,-.285,X("#f2c060"))
    for i in range(16):
        a,b=disc[i],disc[(i+1)%16]
        face(M,[V(a[0],a[1],-.285),V(b[0],b[1],-.285),V(b[0],b[1],-.2),V(a[0],a[1],-.2)],norm(V(a[0],a[1]-cy,0)),X("#a8602c"),(-.6,1.))
    for s in (-1,1):   # closed, smiling eyes and brows
        for dx,dy,w in ((-.05,0,0),(0,.028,0),(.05,0,0))[:2]:
            x=s*.1+dx; flat([(x,cy+.04+dy),(x+.05,cy+.04+(.028-dy)),(x+.05,cy+.014+(.028-dy)),(x,cy+.014+dy)],-.292,X("#4a2418"))
        flat([(s*.03,cy+.115),(s*.17,cy+.1),(s*.17,cy+.125),(s*.03,cy+.14)],-.292,X("#9a4a28"))
        flat([(s*.14-.035,cy-.05),(s*.14,cy-.082),(s*.14+.035,cy-.05),(s*.14,cy-.018)],-.292,X("#e08048"))
    flat([(-.022,cy+.09),(.022,cy+.09),(.035,cy-.035),(-.035,cy-.035)],-.296,X("#d89848"))
    mouth=[(-.12,cy-.075),(-.06,cy-.115),(0,cy-.127),(.06,cy-.115),(.12,cy-.075)]
    for a,b in zip(mouth,mouth[1:]): flat([a,b,(b[0],b[1]-.03),(a[0],a[1]-.03)],-.294,X("#4a2418"))
    for y in (.45,1.03):   # carved zigzags and notches down the front
        z=-.233 if y<.7 else -.212
        for i in range(4):
            x=-.1+i*.05; flat([(x,y+(i%2)*.07),(x+.05,y+((i+1)%2)*.07),(x+.05,y+((i+1)%2)*.07+.035),(x,y+(i%2)*.07+.035)],z,X("#5e2c1c"))
    for x in (-.05,.05): flat([(x-.025,1.6),(x,1.56),(x+.025,1.6),(x,1.68)],-.196,X("#3a7a70"))

def drip_stone(M,rng):
    def hanging(base,h,r,**k):
        n,f=len(M.v),len(M.f); dripstone(M,rng,(base[0],0,base[1]),h,r,**k)
        M.v[n][:,1]=3.5-M.v[n][:,1]; M.n[n][:,1]*=-1; M.f[f]=M.f[f][:,::-1]
    dripstone(M,rng,(0,0,0),1.62,.44,sides=9,rings=9,flute=.12); hanging((0,0),1.72,.4,sides=9,rings=9,flute=.14)
    for x,z,h,r in ((.38,.12,.6,.17),(-.34,-.14,.42,.14)): dripstone(M,rng,(x,0,z),h,r,sides=5,rings=4,flute=.1)
    for x,z,h,r in ((-.3,.14,.75,.15),(.28,-.18,.5,.12)): hanging((x,z),h,r,sides=5,rings=4,flute=.1)
    bead(M,(0,1.72,0),.028,X("#e4f8ff"),rng,.05,1.6,glow=.55)
    glints(M,rng,[(-.05,.9,-.22),(.07,2.55,-.18),(-.12,3.0,-.26),(.2,.35,-.4)])

def candle_ledge(M,rng):
    n=13; rim=[rng.uniform(.88,1.12) for _ in range(n)]
    ring=lambda y,k,rx,rz: V(np.cos(k*2*np.pi/n)*rx*rim[k%n],y,np.sin(k*2*np.pi/n)*rz*rim[k%n])
    lv=((0,.48,.3),(.13,.56,.37),(.24,.62,.42),(.3,.57,.38))
    for (y0,a0,b0),(y1,a1,b1) in zip(lv,lv[1:]):
        for k in range(n):
            c=mix(*STONE,rng.uniform(.25,.8))*(1.1 if y1>.25 else .9)
            face(M,[ring(y0,k,a0,b0),ring(y0,k+1,a0,b0),ring(y1,k+1,a1,b1),ring(y1,k,a1,b1)],norm(ring(0,k+.5 if False else k,1,1)+V(0,.6 if y1>.25 else -.1,0)),c,(-.75,1.))
    face(M,[ring(.3,k,.57,.38) for k in range(n)],V(0,1,0),mix(*STONE,.75),(-.75,1.))
    wax=X("#f0e2bc")
    for i,(x,z,h,r) in enumerate(((-.3,.06,.3,.05),(-.16,-.14,.14,.055),(-.02,.12,.38,.048),(.12,-.08,.22,.06),(.28,.1,.12,.05),(.36,-.1,.26,.042),(-.39,-.11,.09,.045))):
        c=wax*rng.uniform(.9,1.04); rod(M,(x,.3,z),(x,.3+h,z),r*1.12,r,c,6,paint=(0,0))
        face(M,[V(x+np.cos(k)*r*2.1*rng.uniform(.6,1.3),.304+i*.0004,z+np.sin(k)*r*2.1*rng.uniform(.6,1.3)) for k in np.arange(6)*1.047],V(0,1,0),c*.94)
        a=rng.uniform(3.5,5.9); face(M,[V(x+np.cos(a-.5)*r*1.06,.3+h,z+np.sin(a-.5)*r*1.06),V(x+np.cos(a+.5)*r*1.06,.3+h,z+np.sin(a+.5)*r*1.06),V(x+np.cos(a)*r*1.3,.3+h*rng.uniform(.3,.6),z+np.sin(a)*r*1.3)],V(np.cos(a),0,np.sin(a)),c*1.05,both=True)
        shaft(M,(x,.3+h+.025,z),(rng.uniform(-.1,.1),1,0),.045,.022,4,(X("#ff8a20"),X("#ffc040"),X("#fff2b0")),(.95,1.,1.),1.6)

def rope_ladder(M,rng):
    rope=X("#c4a66c"); ys=np.linspace(0,4.0,9)
    for s in (-1,1):
        pts=[V(s*(.27+.012*np.sin(y*3)),y,.035*np.sin(y*1.9+s*.4)) for y in ys]
        for i,(a,b) in enumerate(zip(pts,pts[1:])): rod(M,a,b,.028,.028,rope*(1.08 if i%2 else .88),4,paint=(-.55,.3),cap=False)
        rod(M,(s*.27,4.0,0),(s*.27,4.09,0),.045,.045,rope*.8,4)
    for i in range(12):
        y=.22+i*.33; z=.035*np.sin(y*1.9); roll=rng.uniform(-.05,.05)
        obox(M,(0,y,z),(.34,.028,.05),mix(X("#7a5432"),X("#a87c48"),rng.random()),roll=roll,paint=(-.55,.18))
        for s in (-1,1): bead(M,(s*.27,y+s*.27*roll+.035,z),.048,rope*.82,rng,.15,.8)

def old_lantern(M,rng):
    wood=X("#6a4c32"); iron=X("#3c3a40")
    obox(M,(0,.69,.1),(.055,.69,.055),wood,yaw=.1,paint=(-.55,.18))
    for y,s in ((.05,.09),(1.39,.07)): obox(M,(0,y,.1),(s,.025,s),iron,paint=(0,0))
    hook=[V(0,1.3,.07),V(0,1.385,-.05),V(0,1.385,-.2),V(0,1.31,-.26),V(0,1.25,-.22)]
    for a,b in zip(hook,hook[1:]): rod(M,a,b,.016,.016,iron,4,paint=(0,0),cap=False)
    rod(M,(0,1.02,.07),(0,1.31,-.08),.013,.013,iron,4,paint=(0,0),cap=False)
    stone(M,(.02,.04,.12),(.17,.09,.15),rng,paint=(-.75,1.))
    c=V(0,1.02,-.26)
    for a,b in (((-.035,1.215),(0,1.27)),((0,1.27),(.035,1.215))): rod(M,(a[0],a[1],-.245),(b[0],b[1],-.245),.009,.009,iron,3,paint=(0,0),cap=False)
    rod(M,c+V(0,-.19,0),c+V(0,-.13,0),.115,.1,X("#8a6a30"),8,paint=(0,0))
    rod(M,c+V(0,-.13,0),c+V(0,0,0),.072,.105,X("#ffc860"),8,paint=(0,0),cap=False,glow=.85)
    rod(M,c+V(0,0,0),c+V(0,.11,0),.105,.068,X("#ffe49a"),8,paint=(0,0),cap=False,glow=.9)
    for k in range(4):
        a=k*np.pi/2+.79; d=V(np.cos(a),0,np.sin(a))
        rod(M,c+d*.095+V(0,-.13,0),c+d*.122+V(0,0,0),.009,.009,iron,3,paint=(0,0),cap=False)
        rod(M,c+d*.122+V(0,0,0),c+d*.082+V(0,.11,0),.009,.009,iron,3,paint=(0,0),cap=False)
    rod(M,c+V(0,.11,0),c+V(0,.15,0),.105,.07,X("#8a6a30"),8,paint=(0,0))
    rod(M,c+V(0,.15,0),c+V(0,.2,0),.04,.02,iron,6,paint=(0,0))

NAMES=("basket","ice_spire","salt_cluster","glass_shard","root_curtain","arc_vein","kiva_post","drip_stone","candle_ledge","rope_ladder","old_lantern")
