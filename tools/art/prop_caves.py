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

# ---------------- the mouths, one dress for each land
# Every one is prop_town.cave_mouth with the same opening, foot and lamp; only rock, props and dressing differ.
def _col(M,x,z,y0,y1,r,c,sides=6,a0=0.,paint=(-.55,1.),taper=.94,glow=0.):
    """a flat-sided standing column"""
    a=[a0+k*2*np.pi/sides for k in range(sides)]
    lo=[V(x+np.cos(t)*r,y0,z+np.sin(t)*r) for t in a]; hi=[V(x+np.cos(t)*r*taper,y1,z+np.sin(t)*r*taper) for t in a]
    for k in range(sides):
        j=(k+1)%sides; n=norm(V(np.cos(a[k]+np.pi/sides),0,np.sin(a[k]+np.pi/sides)))
        face(M,[lo[k],lo[j],hi[j],hi[k]],n,c*(.86+.28*max(0.,-n[2])),paint,glow=glow)
    face(M,hi,V(0,1,0),np.clip(c*1.3,0,1),paint,glow=glow)

def _jambs(M,g,far,c0,c1,h=2.74,x=1.66,z=-3.04,half=(.24,.3),n=6):
    """stacked dressed stones where the timber posts stand in the first mouth"""
    n=3 if far else n
    for s in (-1,1):
        for i in range(n):
            obox(M,(s*x+g.uniform(-.03,.03),h*(i+.5)/n,z),(half[0]*g.uniform(.92,1.1),h/n/2-.012,half[1]),mix(c0,c1,g.random()),yaw=g.uniform(-.05,.05),paint=(-.7,1.),jit=.08,rng=g)

def _line(M,pts,w,c,glow,z=None):
    """a flat zigzag that faces the front: a crack, a vein"""
    pts=[V(*p) for p in pts]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        d=norm(b-a); o=V(-d[1],d[0],0)*w*(1-.55*i/len(pts))
        poly(M,[a-o,b-o*.8,b+o*.8,a+o],V(0,0,-1),c,glow)

def _sand(M,g,far):
    a,b=X("#b4703c"),X("#dc9c58"); pale=X("#eccb8c"); red=X("#a3402c"); blue=X("#2f7f86"); dark=X("#4a2a1e")
    _jambs(M,g,far,a,b)
    for s in (-1,1):   # a carved step cap on each jamb, and a foot stone
        obox(M,(s*1.66,2.83,-3.12),(.34,.1,.4),pale,paint=(-.7,1.)); obox(M,(s*1.72,.12,-3.2),(.36,.13,.42),a,paint=(-.7,1.))
    obox(M,(0,3.27,-3.24),(2.16,.36,.3),b,paint=(-.7,1.),jit=.04,rng=g)
    obox(M,(0,3.7,-3.24),(1.7,.09,.34),pale,paint=(-.7,1.)); obox(M,(0,3.86,-3.18),(1.15,.09,.3),a,paint=(-.7,1.))
    z=-3.548
    poly(M,[V(-2.1,3.06,z),V(2.1,3.06,z),V(2.1,3.48,z),V(-2.1,3.48,z)],V(0,0,-1),red,0.,both=False)
    n=7 if far else 13
    for i in range(n):   # the painted band: teeth of pale and blue
        x0=-2.04+i*4.08/n; x1=x0+4.08/n; up=i%2==0
        poly(M,[V(x0,3.1 if up else 3.44,z-.006),V(x1,3.1 if up else 3.44,z-.006),V((x0+x1)/2,3.42 if up else 3.12,z-.006)],V(0,0,-1),pale if up else blue,0.)
    for y in (3.02,3.53): obox(M,(0,y,-3.5),(2.16,.035,.08),dark,paint=(0,0))
    if far: return
    for s in (-1,1):   # a carved spiral of steps on each jamb
        for k,(w,h) in enumerate(((.15,.3),(.1,.2),(.05,.1))):
            obox(M,(s*1.66,1.55,-3.35-.02*k),(w,h,.025),dark if k%2==0 else b,paint=(0,0))

def _ice(M,g,far):
    snow=X("#f4f9ff"); shade=X("#c2d8f0"); cols=(X("#3f9fe0"),X("#8fd2f6"),X("#eaffff"))
    for c,r in (((0,5.35,-1.9),(1.9,.42,1.1)),((-2.4,4.55,-2.4),(1.0,.34,.8)),((2.45,4.2,-2.3),(1.05,.34,.85)),((.5,5.75,-.4),(1.6,.4,1.3)),((-1.5,5.3,.6),(1.3,.36,1.1))):
        lump(M,c,V(*r),lambda p,d: mix(shade,snow,np.clip(d[1]+.4,0,1)),g,0 if far else 1,.1)
    for i in range(7 if far else 19):   # icicles off the brow
        x=-2.2+i*(4.4/(6 if far else 18))+g.uniform(-.08,.08); L=g.uniform(.25,.85)*(1.25 if abs(x)>1.2 else .7); y=3.62-.1*(x/2.2)**2
        shaft(M,(x,y,-3.42),(g.uniform(-.04,.04),-1,0),L,.075,4,cols,(.2,.3,.6),1.4)
    for s in (-1,1):
        for dx,h,r in ((0,1.25,.19),(.36,.8,.14),(-.2,.55,.1)):
            shaft(M,(s*(2.0+dx),-.05,-3.55+abs(dx)*.4),(s*(.12+dx*.4),1,-.08),h,r,5,cols,(.25,.3,.55),1.2,twist=g.random())
    for s in (-1,1): lump(M,(s*2.6,.05,-3.3),V(.9,.3,.65),lambda p,d: mix(shade,snow,np.clip(d[1]+.4,0,1)),g,0 if far else 1,.12)

def _ember(M,g,far):
    c0,c1=X("#221c24"),X("#453a46"); hot=X("#ff6a1c"); core=X("#ffc24a")
    for s in (-1,1):
        for x,z,h,r in ((1.68,-3.3,2.85,.3),(2.14,-3.62,2.15,.29),(2.62,-3.5,3.55,.33),(3.12,-3.75,1.35,.31),(2.6,-4.0,.7,.28),(3.62,-3.35,2.6,.35),(3.55,-3.95,.5,.26)):
            _col(M,s*x+g.uniform(-.04,.04),z,0,h*g.uniform(.93,1.07),r,mix(c0,c1,g.random()),a0=g.uniform(0,1))
    for i,x in enumerate((-1.62,-1.08,-.54,0,.54,1.08,1.62)):   # short columns hang as the lintel
        _col(M,x,-3.18,3.0+.06*(i%2)+.12*(abs(x)<.3),3.85+.2*((i*5)%3)/2,.3,mix(c0,c1,g.random()),a0=.5,taper=1.)
        if not far: poly(M,[V(x-.16,3.0+.06*(i%2)+.12*(abs(x)<.3),-3.4),V(x+.16,3.0+.06*(i%2)+.12*(abs(x)<.3),-3.4),V(x,2.96+.06*(i%2),-3.18)],V(0,-1,-.4),hot,.75,both=True)
    for pts,w in ((((-1.72,.05,-3.63),(-1.6,.6,-3.63),(-1.76,1.1,-3.63),(-1.63,1.55,-3.63)),.05),(((2.7,.3,-3.86),(2.55,.95,-3.86),(2.74,1.5,-3.86),(2.56,2.3,-3.86),(2.66,2.8,-3.86)),.06),
                  (((-2.45,1.1,-3.86),(-2.68,1.7,-3.86),(-2.55,2.2,-3.86),(-2.68,2.9,-3.86)),.055),(((.55,3.1,-3.5),(.42,3.4,-3.5),(.6,3.62,-3.5),(.5,3.9,-3.5)),.04),(((2.2,.2,-3.94),(2.05,.7,-3.94),(2.18,1.2,-3.94)),.04)):
        _line(M,pts,w*1.7,hot,.6); _line(M,[(p[0],p[1],p[2]-.008) for p in pts],w*.7,core,1.)
    if far: return
    for x,z in ((-1.95,-3.85),(2.0,-3.95),(2.3,-3.8),(-2.85,-3.9),(-1.55,-3.7)): bead(M,(x,.06,z),.09,hot,g,.3,.6,glow=.85)

def _salt(M,g,far):
    cols=(X("#e9dccb"),X("#d9b6a8"),X("#f6efe2"),X("#c6a596"))
    for s in (-1,1):   # beds of pale rock, each a little off the one below
        y=0.; k=0
        while y<2.72:
            h=min((.34,.2,.46,.24)[k%4],2.76-y)
            obox(M,(s*(1.7+.06*(k%2))+g.uniform(-.04,.04),y+h/2,-3.02),(.3+.1*(k%3==0),h/2-.006,.36+.05*(k%2)),cols[(k+(s>0))%4],yaw=g.uniform(-.09,.09),paint=(-.5,.3),jit=.09,rng=g); y+=h; k+=1
        for k,(y,w) in enumerate(((.16,1.0),(.46,.78),(.72,.5))):
            obox(M,(s*(2.75+.06*k),y,-3.3+.05*k),(w,.14,.5-.08*k),cols[(k*2+1)%4],yaw=s*.1*(k-1),paint=(-.5,.3),jit=.12,rng=g)
    obox(M,(0,3.14,-3.14),(2.0,.2,.34),cols[1],roll=.015,paint=(-.5,.3),jit=.07,rng=g); obox(M,(.05,3.46,-3.16),(1.72,.13,.36),cols[2],roll=-.012,paint=(-.5,.3),jit=.09,rng=g)
    crust=X("#fdfaf6"); pink=X("#f3b8c0")
    for i in range(5 if far else 26):   # the salt crust: little cubes where water ran and dried
        x=g.uniform(-2.2,2.2); y=3.62+g.uniform(-.05,.08) if i%2 else 3.0+g.uniform(-.02,.04); r=g.uniform(.05,.12)*(2 if far else 1)
        obox(M,(x,y,-3.42),(r,r*.8,r),mix(crust,pink,g.random()*.7),yaw=g.uniform(0,3),pitch=g.uniform(-.5,.5),paint=(0,0),glow=.1)
    for s in (-1,1):
        for dx,z,r in ((2.0,-3.62,.2),(2.3,-3.85,.13),(1.85,-3.9,.09),(2.9,-3.95,.17)):
            obox(M,(s*dx,r*.8,z),(r,r,r),mix(crust,pink,g.random()*.6),yaw=g.uniform(0,3),pitch=g.uniform(-.4,.4),roll=g.uniform(-.4,.4),paint=(0,0),glow=.14)
        if far: continue
        for k in range(8):   # icicles of salt
            x=s*(.3+k*.24); shaft(M,(x,2.96,-3.4),(0,-1,0),g.uniform(.1,.34),.035,4,(X("#e8d4d0"),crust,crust),(.08,.1,.2),2.)
    for x,y,z,r,a in ((-1.72,1.9,-3.44,.19,.25),(1.75,1.2,-3.46,.17,-.3),(-.9,3.46,-3.56,.15,-.1),(.55,3.14,-3.53,.13,.4),(2.6,.75,-3.86,.2,-.2),(-2.75,.5,-3.88,.17,.5),(1.7,2.35,-3.46,.12,.1)):
        if far: break
        fan=[V(x+np.cos(t+a)*r,y+np.sin(t+a)*r,z) for t in np.linspace(0,np.pi,7)]; hub=V(x,y-r*.12,z-.05)
        for i in range(6): face(M,[hub,fan[i],fan[i+1]],V(0,0,-1),X("#f0a890") if i%2 else X("#fbe0cc"),both=True)

def _fen(M,g,far):
    soil=(X("#3c2c1e"),X("#64492c")); turf=(X("#3f5f28"),X("#86a83e"))
    def mound(c,r,cols): lump(M,c,V(*r),lambda p,d: mix(cols[0],cols[1],np.clip(d[1]*.8+.35+.2*np.sin(p[0]*5+p[2]*3),0,1)),g,0 if far else 1,.16)
    for s in (-1,1):   # the ground has come up round it: banks of earth with turf on them
        for x,y,z,r in ((3.15,.3,-2.9,(1.25,.95,1.1)),(3.75,.5,-.9,(1.2,1.25,1.5)),(3.55,.35,1.3,(1.3,1.05,1.5)),(2.45,.05,-3.6,(.8,.5,.6))):
            mound((s*x,y-.15,z),r,soil); mound((s*x,y+r[1]*.55,z),(r[0]*.86,r[1]*.45,r[2]*.86),turf)
    for c,r in (((0,5.45,-1.6),(2.2,.42,1.5)),((-2.3,4.6,-1.9),(1.15,.36,1.1)),((2.35,4.25,-1.7),(1.15,.36,1.1)),((.4,5.7,.4),(2.0,.42,1.6))): mound(c,r,turf)
    bark=lambda p,o: mix(X("#4a3524"),X("#96724a"),np.clip(o[1]*.5+.4,0,1))
    for pts,r in ((((-.6,5.4,-2.4),(-1.3,4.5,-3.35),(-1.9,3.4,-3.55),(-1.78,1.9,-3.45),(-2.05,.7,-3.6),(-2.4,-.05,-3.9)),.17),
                  (((.9,5.45,-2.3),(1.75,4.2,-3.45),(1.72,2.9,-3.55),(2.1,1.6,-3.5),(1.86,.5,-3.66),(2.0,-.05,-3.95)),.15),
                  (((-1.3,4.5,-3.35),(-.45,3.7,-3.55),(.55,3.55,-3.58),(1.5,3.9,-3.5)),.1),
                  (((-2.3,4.7,-2.6),(-2.9,3.2,-3.4),(-2.75,1.5,-3.6),(-3.1,.0,-3.7)),.12),(((2.4,4.4,-2.4),(3.0,3.0,-3.3),(3.3,1.2,-3.4)),.11)):
        path=pts if far else spline(pts,3*len(pts))
        limb(M,path,list(np.linspace(r,r*.35,len(path))),bark,4 if far else 6)
    if far: return
    for x,L in ((-1.35,.9),(-.8,.45),(-.15,.7),(.4,.35),(.95,.8),(1.4,.5)):
        limb(M,[V(x,3.55,-3.5),V(x+g.uniform(-.1,.1),3.55-L*.55,-3.52),V(x+g.uniform(-.18,.18),3.55-L,-3.46)],[.045,.028,.008],bark,4)
    for x,y,z in ((-3.2,1.05,-3.3),(3.1,1.1,-3.2),(-2.4,.45,-3.9),(2.6,.5,-3.9),(0,5.8,-2.0),(-1.2,5.75,-1.6),(1.4,5.7,-1.3),(-3.6,1.7,-1.2),(3.6,1.6,-1.0),(-2.2,4.95,-2.1),(2.3,4.6,-1.9)): blades_(M,g,(x,y,z),9)

def _storm(M,g,far):
    a,b=X("#2e3242"),X("#596074")
    def plate(c,half,roll,yaw=0.): obox(M,c,half,mix(a,b,g.random()),yaw=yaw+g.uniform(-.08,.08),roll=roll,paint=(-.7,1.),jit=.14,rng=g)
    for s in (-1,1):   # thin slabs on end, leaning in
        plate((s*1.72,1.42,-3.02),(.2,1.5,.34),s*.04)
        plate((s*2.22,1.15,-3.22),(.16,1.3,.3),s*.2,s*.2)
        plate((s*2.75,1.6,-3.1),(.24,1.85,.34),s*.13,-s*.15)
        plate((s*3.4,.95,-3.3),(.17,1.15,.36),s*.34,s*.3)
    plate((-.1,3.2,-3.22),(2.35,.19,.38),.035); plate((.25,3.6,-3.1),(1.9,.14,.42),-.06); plate((-.5,3.94,-2.9),(1.35,.12,.45),.1)
    pts=((-2.62,.35),(-2.86,1.15),(-2.55,1.5),(-2.9,2.35),(-2.3,3.14),(-1.5,3.3),(-1.15,3.1),(-.3,3.28),(.15,3.12),(.9,3.34),(1.3,3.55),(2.05,3.7))
    zs=(-3.56,-3.56,-3.56,-3.56,-3.62,-3.62,-3.62,-3.62,-3.62,-3.62,-3.55,-3.55)
    for w,dz,c,gl in ((.13,0,X("#2a4a8a"),.35),(.06,-.008,X("#8fd0ff"),.85),(.022,-.016,X("#f4ffff"),1.)):
        _line(M,[(x,y,z+dz) for (x,y),z in zip(pts,zs)],w,c,gl)
    if far: return
    for x,y,z,hx,yaw in ((-2.9,.14,-3.95,.55,.4),(2.7,.12,-3.9,.6,-.5),(2.1,.3,-3.75,.4,.3)): obox(M,(x,y,z),(hx,.09,.32),mix(a,b,g.random()),yaw=yaw,roll=g.uniform(-.2,.2),paint=(-.7,1.),jit=.16,rng=g)

def _deep(M,g,far):
    a,b=X("#4a4466"),X("#7a70a0"); cols=(X("#7a4ad0"),X("#b88cff"),X("#f0e4ff")); blue=(X("#2f6fc0"),X("#74c4f0"),X("#e4fbff"))
    _jambs(M,g,far,a,b,half=(.27,.32),n=4)
    for k,x in enumerate((-1.45,-.72,0,.72,1.45)):   # a pointed vault of dressed violet stone
        obox(M,(x,3.02+.34*(1-abs(x)/1.45),-3.14),(.37,.24,.34),mix(a,b,g.random()),roll=-np.sign(x)*.22,paint=(-.7,1.),jit=.08,rng=g)
    def cluster(x,y,z,s,c,ax=(0,1,0)):
        for dx,dz,h,r,lean in ((0,0,1.0,.17,0),(.22,.04,.66,.12,.4),(-.21,.03,.74,.13,-.36),(.05,-.14,.44,.09,.15),(-.08,-.11,.3,.07,-.6))[:2 if far else 5]:
            shaft(M,(x+dx*s,y,z+dz*s),(ax[0]+lean,ax[1],ax[2]-.18),h*s,r*s,6,c,(.22,.45,.85),1.0,twist=g.random())
    cluster(-2.45,-.05,-3.55,1.9,cols,(-.25,1,0)); cluster(2.35,-.05,-3.6,1.35,cols,(.2,1,0)); cluster(3.2,.6,-3.2,1.0,blue,(.6,1,-.1)); cluster(-3.3,1.9,-3.0,.9,blue,(-.7,1,-.1))
    cluster(2.55,3.7,-3.0,1.05,cols,(.5,1,-.3)); cluster(-.2,3.64,-3.35,.75,blue,(-.1,1,-.3)); cluster(-2.1,4.25,-2.8,.8,cols,(-.4,1,-.3))
    if far: return
    for x,y in ((-1.66,.7),(-1.66,1.75),(1.66,1.2),(1.66,2.15)):   # a small light set in each jamb
        poly(M,[V(x,y+.15,-3.375),V(x-.08,y,-3.375),V(x,y-.15,-3.375),V(x+.08,y,-3.375)],V(0,0,-1),X("#cfa8ff"),.9)

def _lake(M,g,far):
    st=(X("#9c968c"),X("#cfc4ae")); moss=(X("#4a6a3c"),X("#86a458"))
    def stn(c,half,yaw=0.,roll=0.,green=0.):
        col=mix(*st,g.uniform(.1,.95))
        if g.random()<green: col=mix(col,mix(*moss,g.random()),.6)
        obox(M,c,half,col,yaw=yaw+g.uniform(-.04,.04),roll=roll,paint=(-.7,1.),jit=.07,rng=g)
    n=4 if far else 8
    for s in (-1,1):   # jambs of squared stones, long and short
        for i in range(n):
            w=.34 if i%2 else .25
            stn((s*(1.45+w),2.4*(i+.5)/n,-3.06),(w,2.4/n/2-.014,.36),green=.5 if i==0 else .05)
        stn((s*1.68,2.48,-3.12),(.38,.09,.44))   # the impost
    m=5 if far else 11
    for i in range(m):   # a round arch with its keystone
        t=np.pi*(i+.5)/m; key=i==m//2
        c=(-np.cos(t)*1.82,2.52+np.sin(t)*1.12,-3.14-(.06 if key else 0))
        stn(c,(1.95*np.pi/m/2*.8,.26+(.09 if key else 0),.34),roll=np.pi/2-t)
    for y,x0,x1 in ((2.75,2.15,3.6),(3.08,2.3,3.3),(3.41,2.25,2.85),(.15,2.2,3.9),(.47,2.3,3.4)):   # what is left of the wall
        for s in (-1,1):
            if s<0 and y>3.2: continue
            x=x0
            while x<x1:
                w=min(g.uniform(.45,.75),x1-x+.1); stn((s*(x+w/2),y,-3.16),(w/2-.012,.152,.26),green=.3 if y<.5 else .1); x+=w
    stn((-.4,4.04,-3.12),(.9,.09,.42),roll=.04)
    for s in (-1,1):
        for x,z in ((2.25,-3.9),(2.9,-3.8),(3.55,-3.95),(4.15,-3.3),(1.95,-4.25),(3.2,-4.35))[:2 if far else 6]:
            for k in range(3 if far else 9):
                a=g.uniform(0,6.3); b=V(s*x+np.cos(a)*.18,0,z+np.sin(a)*.14); h=g.uniform(1.2,2.3); o=V(np.cos(a),0,np.sin(a)); side=V(-o[2],0,o[0])*(.06 if far else .028)
                tip=b+o*h*.18+V(0,h,0)
                face(M,[b-side,b+side,tip],norm(V(o[0]*.3,.3,-1)),[X("#4f6a30"),X("#4f6a30"),X("#b4c25c")],both=True,sway=[0,0,.5])
                if not far and k%4==0:
                    top=b+V(o[0]*.05,h*1.08,o[2]*.05); rod(M,b,top,.012,.01,X("#7a8a3c"),4); rod(M,top,top+V(0,.2,0),.04,.035,X("#7a4a28"),5)

def _mouth(th):
    return lambda M,rng: cave_mouth(M,rng,th)
_GREY=lambda a,b: (X(a),X(b))
MOUTHS=dict(
    cave_mouth_sand=dict(rock=_GREY("#8a5232","#d09058"),stone=("#8c4c2c","#c07c46","#e8b878",5.5,"#d89a5c"),moss=_GREY("#c09858","#e0c488"),bandmoss=.1,turf=None,timber=None,green=False,dress=_sand),
    cave_mouth_ice=dict(rock=_GREY("#5c708c","#a8bcd4"),stone=("#5a6c8c","#93aac6","#d8eaf8",5.5,"#a4bcd8"),moss=_GREY("#dcebf8","#ffffff"),bandmoss=.55,turf=(X("#cfe2f6"),X("#fbfdff"),(0.,0.)),
        rim=(X("#4fb4ff"),.9,.22),timber=(X("#5c4030"),X("#4a3226"),X("#66483a")),green=False,dress=_ice),
    cave_mouth_ember=dict(rock=_GREY("#1c181e","#4a3e48"),stone=("#141016","#322a34","#5c5058",5.5,"#40303a"),moss=_GREY("#3a2a30","#54383a"),bandmoss=.15,turf=None,rim=(X("#ff5a1a"),.45,.2),timber=None,green=False,dress=_ember),
    cave_mouth_salt=dict(rock=_GREY("#b09a92","#eadfd0"),stone=("#a88e88","#d8c4b4","#f4ece0",2.2,"#e0b8a8"),moss=_GREY("#f0e4de","#ffffff"),bandmoss=.45,turf=(X("#ead8d2"),X("#fdfaf5"),(0.,0.)),
        timber=(X("#9a8670"),X("#7c6a58"),X("#a8947c")),green=False,dress=_salt),
    cave_mouth_fen=dict(rock=_GREY("#3e3a2e","#6e6650"),stone=("#38362c","#5c5744","#8a8260",5.5,"#685a3c"),moss=_GREY("#3f5a28","#789040"),bandmoss=.6,timber=(X("#54402a"),X("#3e2e20"),X("#5c4830")),dress=_fen),
    cave_mouth_storm=dict(rock=_GREY("#2a2e3c","#5e6476"),stone=("#22263a","#474d62","#7c8498",5.5,"#545868"),moss=_GREY("#3c4a48","#56685c"),bandmoss=.15,turf=None,timber=None,green=False,dress=_storm),
    cave_mouth_deep=dict(rock=_GREY("#3a3456","#776a98"),stone=("#322c50","#5a5080","#9488b8",5.5,"#6a5a8c"),moss=_GREY("#3c6a80","#62a0a8"),bandmoss=.2,turf=None,rim=(X("#9a6aff"),.4,.14),timber=None,green=False,dress=_deep),
    cave_mouth_lake=dict(rock=_GREY("#5c6460","#9aa294"),stone=("#4c585a","#7c8880","#b4baa4",5.5,"#8a9078"),timber=None,green=True,dress=_lake))
for _n,_th in MOUTHS.items(): globals()[_n]=_mouth(_th)

NAMES=("basket","ice_spire","salt_cluster","glass_shard","root_curtain","arc_vein","kiva_post","drip_stone","candle_ledge","rope_ladder","old_lantern")+tuple(MOUTHS)
