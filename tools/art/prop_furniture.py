"""Workshop and camp furniture, and the clutter of a lived-in village."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_village import *
X=hexc

def flame(M,c,h,r,rng,c0,c1,sides=5,sway=2.2):
    c=np.asarray(c,float); base=[c+V(np.cos(a)*r,0,np.sin(a)*r) for a in np.arange(sides)*2*np.pi/sides]
    mid=[c+V(np.cos(a)*r*.82+rng.uniform(-.05,.05),h*.42,np.sin(a)*r*.82+rng.uniform(-.05,.05)) for a in np.arange(sides)*2*np.pi/sides+.4]
    tip=c+V(rng.uniform(-.1,.1),h,rng.uniform(-.1,.1))
    for i in range(sides):
        j=(i+1)%sides
        for q,col in (((base[i],base[j],mid[i]),(c0,c0,mix(c0,c1,.5))),((base[j],mid[j],mid[i]),(c0,mix(c0,c1,.5),mix(c0,c1,.5))),((mid[i],mid[j],tip),(mix(c0,c1,.5),mix(c0,c1,.5),c1))):
            face(M,q,norm(np.mean(q,0)-c-V(0,h*.3,0)),col,glow=1.,sway=[0 if p[1]<c[1]+.01 else (p[1]-c[1])/h*sway for p in q],occ=0)

def seat(M,rng,a,b,r=.16):
    """a split log to sit on: bark under, pale cut ends, two chocks"""
    a,b=V(*a),V(*b); d=norm(b-a); side=V(-d[2],0,d[0])
    rod(M,a,b,r,r*.94,DARK[1],8)
    for p,s in ((a,-1),(b,1)):
        face(M,[p+side*np.cos(t)*r*.86+V(0,np.sin(t)*r*.86,0)+d*s*.004 for t in np.arange(8)*.785],d*s,X("#d8b078"),(-.3,.2))
    for t in (.2,.8):
        p=mix(a,b,t); obox(M,(p[0],p[1]-r*1.05,p[2]),(.09,.09,.18),DARK[0],yaw=np.arctan2(d[0],d[2]))

def bedroll(M,rng,at,yaw,col):
    R=rot(yaw); at=V(*at)
    rod(M,at+R@V(-.34,0,0),at+R@V(.34,0,0),.13,.13,col,9)
    for x in (-.2,.2): rod(M,at+R@V(x-.025,0,0),at+R@V(x+.025,0,0),.138,.138,X("#6a4430"),9,cap=False)

def campfire(M,rng):
    seat(M,rng,(1.25,.24,-.65),(1.45,.24,.6)); seat(M,rng,(-.6,.24,1.3),(.65,.24,1.42))
    for i,(x,y) in enumerate(((-1.45,.09),(-1.29,.09),(-1.13,.09),(-1.37,.23),(-1.21,.23))): rod(M,(x,y,-.55),(x+.03,y,.0),.075,.07,mix(*WOOD,.3+.12*i),6)
    for i in range(10):
        a=i*.628; stone(M,(np.cos(a)*.6,.1,np.sin(a)*.6),(.2,.15,.17),rng,jit=.22)
    for i in range(5):
        a=i*1.2566+.3; rod(M,(np.cos(a)*.52,.08,np.sin(a)*.52),(-np.cos(a)*.08,.42,-np.sin(a)*.08),.085,.065,DARK[0],6)
    for i in range(6): a=i*1.05; stone(M,(np.cos(a)*.22,.06,np.sin(a)*.22),(.11,.06,.11),rng,col=X("#ff7a22"),paint=(0,0))
    for q in range(len(M.uv)-6,len(M.uv)): M.uv[q][:,0]=.85
    flame(M,(0,.12,0),.95,.25,rng,X("#ff5a18"),X("#ffc040"),6)
    flame(M,(.14,.12,.08),.62,.13,rng,X("#ff6a18"),X("#ffd050"))
    flame(M,(-.13,.12,-.06),.55,.14,rng,X("#ff7a20"),X("#ffd860"))
    flame(M,(0,.14,0),.5,.14,rng,X("#ffd050"),X("#fff6c0"))
    # a kettle over the flames on a forked stand
    for x in (-.82,.82):
        rod(M,(x,-.05,0),(x,1.38,0),.045,.035,DARK[1],5); rod(M,(x,1.3,0),(x*.92,1.52,.08),.03,.02,DARK[1],4)
    rod(M,(-.9,1.38,0),(.9,1.38,0),.032,.032,DARK[0],5)
    rod(M,(0,1.38,0),(0,1.12,0),.012,.012,IRON[0],4,cap=False)
    for y,r0,r1 in ((.84,.14,.21),(.94,.21,.19),(1.06,.19,.12)): rod(M,(0,y,0),(0,y+(.1 if y<1 else .05),0),r0,r1,IRON[0],9,cap=y in (.84,1.06))

def workbench(M,rng):
    for i in range(4): obox(M,(0,.9,-.36+i*.24),(.98,.05,.112),mix(*WOOD,rng.uniform(.55,1)),jit=.02,rng=rng,paint=(-.6,.2))
    for x in (-.82,.82):
        for z in (-.34,.34): beam(M,[V(x*1.04,-.02,z*1.1),V(x,.45,z),V(x,.86,z)],.14,DARK[1],rng)
        beam(M,[V(x,.3,-.36),V(x,.3,.36)],.09,DARK[0],rng)
    beam(M,[V(-.82,.32,0),V(.82,.32,0)],.1,DARK[0],rng)
    for i in range(3): obox(M,(-.4+i*.4,.4+.02*i,0),(.16,.045,.3),mix(*WOOD,rng.random()),yaw=.1*i-.1)
    # a board of tools behind, and a lamp to work by
    for x in (-.94,.94): beam(M,[V(x,.9,.46),V(x,1.9,.48)],.08,DARK[1],rng)
    for i,y in enumerate((1.28,1.5,1.72)): obox(M,(0,y,.49),(.94,.1,.028),mix(*WOOD,.3+.22*i),jit=.012,rng=rng,paint=(-.6,.2))
    for k,x in enumerate((-.66,-.38,-.1,.2,.5)):
        rod(M,(x,1.72,.43),(x+.02,1.3+.05*(k%2),.43),.022,.018,WOOD[1],5)
        if k%2: obox(M,(x+.02,1.3+.05,.43),(.085,.05,.022),IRON[1],roll=.2)
        else: face(M,[V(x-.04,1.34,.43),V(x+.09,1.36,.43),V(x+.03,1.22,.43)],V(0,0,-1),X("#c8ccd4"),both=True)
    lantern(M,(.82,1.62,.3),.75)
    obox(M,(.78,1.02,-.34),(.1,.07,.09),IRON[1]); rod(M,(.78,1.02,-.45),(.78,1.02,-.62),.018,.018,IRON[0],5)
    rod(M,(-.55,.98,.1),(-.12,.975,-.14),.028,.028,WOOD[1],6); obox(M,(-.57,.99,.11),(.05,.045,.11),IRON[0],yaw=1.06)
    face(M,[V(.02,.956,.1),V(.5,.956,.22),V(.5,.956,.34),V(.02,.956,.17)],V(0,1,0),X("#c8ccd4"),both=True); obox(M,(.56,.975,.29),(.09,.03,.08),DARK[0],yaw=-.25)
    for i in range(3): rod(M,(-.2+i*.09,.965,.3),(-.2+i*.09,.965,.08),.014,.008,IRON[1],4)
    rod(M,(-.78,.95,-.22),(-.78,1.16,-.22),.09,.075,X("#7a9aa0"),8)
    stone(M,(.3,1.02,-.16),(.12,.09,.09),rng,col=WOOD[1],paint=(-.4,.2))
    for i in range(10): a=rng.uniform(0,6.3); p=V(rng.uniform(-.8,.8),.02,rng.uniform(-.5,.5)); face(M,[p,p+V(np.cos(a)*.14,.02,np.sin(a)*.14),p+V(np.cos(a+1)*.09,0,np.sin(a+1)*.09)],V(0,1,0),X("#dcb87c"),both=True)

def chest(M,rng):
    for i,x in enumerate(np.linspace(-.44,.44,4)): obox(M,(x,.3,0),(.108,.28,.36),mix(*WOOD,.5+.4*(i%2)),jit=.015,rng=rng,paint=(-.55,.2))
    k=7
    for i in range(k):
        a,b=np.pi*i/k,np.pi*(i+1)/k; P=lambda q,x: V(x,.58+np.sin(q)*.24,-np.cos(q)*.37)
        face(M,[P(a,-.56),P(a,.56),P(b,.56),P(b,-.56)],norm(V(0,np.sin((a+b)/2),-np.cos((a+b)/2))),mix(*WOOD,.3+.5*(i%2)),(-.55,.2))
        for x in (-.57,.57): face(M,[V(x,.58,0),P(a,x),P(b,x)],V(np.sign(x),0,0),WOOD[0]*.9,(-.4,.2))
        for x in (-.4,.4): face(M,[P(a,x-.05)*V(1,1,1.03)+V(0,.012,0),P(a,x+.05)*V(1,1,1.03)+V(0,.012,0),P(b,x+.05)*V(1,1,1.03)+V(0,.012,0),P(b,x-.05)*V(1,1,1.03)+V(0,.012,0)],norm(V(0,np.sin((a+b)/2),-np.cos((a+b)/2))),IRON[1])
    for x in (-.4,.4): obox(M,(x,.31,0),(.055,.3,.375),IRON[0],paint=(0,0))
    for y in (.04,.57): obox(M,(0,y,0),(.575,.035,.385),IRON[1],paint=(0,0))
    bedroll(M,rng,(-.08,.93,.02),.08,X("#b4563e")); sack(M,rng,(.82,0,.12),.66)
    obox(M,(0,.52,-.39),(.09,.11,.025),GOLD[1],glow=.12,paint=(0,0)); obox(M,(0,.5,-.418),(.02,.035,.006),IRON[0],paint=(0,0))

def tent(M,rng):
    a,b=X("#d8b078"),X("#efdcae"); stripe=X("#b4563e")
    n=7; zs=np.linspace(-1.42,1.42,n)
    def pt(side,t,z):
        sag=(1-(z/1.42)**2)
        return V(side*1.55*t,2.02*(1-t)-.12*sag*(1-t)-.14*sag*np.sin(np.pi*t),z)
    ts=(0,.28,.5,.74,.86,1.0)
    for side in (-1,1):
        for i in range(n-1):
            for j in range(len(ts)-1):
                q=[pt(side,ts[j],zs[i]),pt(side,ts[j],zs[i+1]),pt(side,ts[j+1],zs[i+1]),pt(side,ts[j+1],zs[i])]
                col=stripe if j==3 else mix(a,b,.75-.6*ts[j]+.12*(i%2))
                face(M,q,norm(V(side*2.02,1.55,0)),col,(-.3,1.),both=True)
        rod(M,pt(side,1,-1.3)+V(side*.02,.02,0),V(side*1.95,.03,-1.62),.012,.012,X("#c8b890"),3,cap=False)
        rod(M,V(side*1.95,-.08,-1.62),V(side*1.99,.18,-1.66),.035,.03,WOOD[0],5)
    for s in (-1,1):   # back wall and the two tied-open front flaps
        z=s*1.4
        if s>0: face(M,[V(-1.5,0,z),V(1.5,0,z),V(0,1.96,z)],V(0,0,1),a*.82,(-.3,1.),both=True)
        else:
            for x in (-1,1):
                face(M,[V(x*1.5,0,z),V(0,1.96,z),V(x*.62,.9,z-.14),V(x*.8,.02,z-.08)],V(0,0,-1),[a*.95,b,a*.9,a*.8],(-.3,1.),both=True)
                rod(M,(x*.64,.86,z-.17),(x*.86,.9,z-.12),.03,.03,stripe,5)
    for z in (-1.46,1.46): beam(M,[V(0,-.05,z),V(0,1.0,z),V(0,2.2,z)],.09,DARK[1],rng)
    beam(M,[V(0,2.03,-1.52),V(0,1.9,0),V(0,2.03,1.52)],.075,DARK[1],rng)
    # a lamp on the front pole, a pennant above it, a pack and a rolled blanket by the door
    lantern(M,(.27,1.5,-1.52),.8); rod(M,(0,1.72,-1.47),(.27,1.72,-1.52),.022,.018,DARK[0],4)
    rod(M,(0,2.2,-1.46),(0,2.66,-1.46),.022,.012,DARK[1],4)
    for i in range(3):
        u0,u1=i/3,(i+1)/3; P=lambda u,s: V(u*.62,2.62-u*.1+s*.13*(1-u*.8),-1.46)
        face(M,[P(u0,-1),P(u1,-1),P(u1,1),P(u0,1)],V(0,0,-1),stripe*(1.1 if i%2 else .92),sway=np.array([u0,u1,u1,u0])*1.3,both=True)
    bedroll(M,rng,(-1.12,.14,-1.62),.5,X("#4a7a8a"))
    sack(M,rng,(1.12,0,-1.55),.72)
    obox(M,(.1,.06,.15),(.55,.06,.95),X("#8a4a3a"),paint=(-.4,1.)); obox(M,(.1,.135,-.05),(.53,.02,.6),X("#d8c090"),paint=(-.3,1.))
    rod(M,(-.32,.2,.95),(.52,.2,.95),.14,.14,X("#5a7a6a"),9)

def totem(M,rng):
    rod(M,(0,-.3,0),(0,.3,0),.46,.36,STONE[1],9,(-.6,1.))
    for i in range(6): a=i*1.05; stone(M,(np.cos(a)*.48,.08,np.sin(a)*.48),(.17,.12,.17),rng,moss=.5)
    cols=(X("#5a9a44"),X("#3f7fc0"),X("#d9603a"))
    for i,(y,col) in enumerate(zip((.62,1.32,2.02),cols)):
        rod(M,(0,y-.33,0),(0,y+.33,0),.31-.02*i,.29-.02*i,mix(WOOD[1],col,.22),9)
        rod(M,(0,y+.3,0),(0,y+.37,0),.36-.02*i,.36-.02*i,GOLD[0],9)
        z=-.30+.02*i
        obox(M,(0,y+.02,z),(.2,.2,.03),col,paint=(-.4,.3))
        for x in (-1,1):
            obox(M,(x*.1,y+.08,z-.045),(.06,.055,.02),X("#fff6e0"),paint=(0,0),glow=.3); obox(M,(x*.095,y+.075,z-.07),(.025,.03,.012),IRON[0],paint=(0,0))
            beam(M,[V(x*.19,y+.17,z-.03),V(x*.06,y+.14,z-.07)],.04,col*.55,rng)
        if i==0: obox(M,(0,y-.1,z-.05),(.13,.035,.04),X("#f2e2c0"),paint=(0,0))
        else:
            tip=V(0,y-.14,z-.19)
            for a,b in (((-.08,0),(0,.07)),((0,.07),(.08,0)),((.08,0),(-.08,0))): face(M,[V(a[0],y-.04+a[1],z-.03),V(b[0],y-.04+b[1],z-.03),tip],norm(V(0,.2,-1)),GOLD[1],both=True)
        if i==0:
            for x in (-1,1): flame(M,(x*.3,y+.12,0),.3,.07,rng,col*.8,col*1.15,4,0)
    for x in (-1,1):   # spread wings and a crest
        for k in range(4):
            y=2.3-k*.11; face(M,[V(x*.26,y,0),V(x*(.95-.12*k),y+.3-.05*k,.02),V(x*(.9-.13*k),y+.12-.05*k,.02),V(x*.26,y-.12,0)],V(0,0,-1),mix(X("#c8482e"),X("#ffcc50"),k/3),(-.4,.3),both=True)
        face(M,[V(x*.06,2.34,0),V(x*.2,2.74,0),V(x*.24,2.34,0)],V(0,0,-1),X("#e8a03c"),both=True)
    lump(M,(0,2.54,0),.11,lambda p,d: X("#7af0e0")*(1+.2*d[1]),rng,0,.05,glow=.7)

def pen(M,rng):
    n=16
    for i in range(n):
        a=i*2*np.pi/n; b=(i+1)*2*np.pi/n; p=V(np.cos(a)*3.2,0,np.sin(a)*3.2); q=V(np.cos(b)*3.2,0,np.sin(b)*3.2)
        beam(M,[p+V(0,-.3,0),p+V(rng.uniform(-.04,.04),.6,0),p+V(rng.uniform(-.06,.06),1.2+rng.uniform(-.06,.1),rng.uniform(-.05,.05))],.17,DARK[1],rng)
        if i!=3:
            for y in (.45,.92): beam(M,[p+V(0,y+rng.uniform(-.05,.05),0),(p+q)/2+V(0,y-.04,0),q+V(0,y+rng.uniform(-.05,.05),0)],.09,mix(*WOOD,rng.random()),rng)
    # two beast beds, a water bowl, a shelter at the back and lamps by the gate
    for bx,bz,col in ((-1.55,.75,X("#a84a3c")),(1.5,.95,X("#4a6e8a"))):
        for i in range(11):
            a,b=i*.571,(i+1)*.571+.12; y=.13+.02*(i%2)
            rod(M,(bx+np.cos(a)*.68,y,bz+np.sin(a)*.68),(bx+np.cos(b)*.68,y,bz+np.sin(b)*.68),.14,.13,mix(*STRAW,rng.uniform(.2,1)),6,(-.7,.2))
        pad=[V(bx+np.cos(a)*.6,.1,bz+np.sin(a)*.6) for a in np.arange(10)*.628]
        for i in range(10): face(M,[V(bx,.19,bz),pad[i],pad[(i+1)%10]],V(0,1,0),[col*1.2,col,col],(-.4,.5))
    rod(M,(-.2,-.02,1.9),(-.2,.16,1.9),.26,.34,STONE[1],10,cap=False)
    face(M,[V(-.2+np.cos(a)*.31,.13,1.9+np.sin(a)*.31) for a in np.arange(10)*.628],V(0,1,0),X("#6aa6bc"))
    for x in (-1.5,1.5): beam(M,[V(x,-.2,-2.75),V(x,1.9,-2.75)],.13,DARK[1],rng)
    for x in (-1.4,1.4): beam(M,[V(x,-.2,-1.0),V(x,1.55,-1.0)],.11,DARK[1],rng)
    for i in range(8):
        x0,x1=-1.75+i*.4375,-1.75+(i+1)*.4375; y=rng.uniform(-.03,.03)
        face(M,[V(x0,2.02+y,-2.95),V(x1,2.02+y,-2.95),V(x1,1.52+y,-.75),V(x0,1.52+y,-.75)],norm(V(0,2.2,.5)),mix(*STRAW,.35+.5*(i%2)),(-.6,.2),both=True)
        face(M,[V(x0,1.52+y,-.75),V(x1,1.52+y,-.75),V((x0+x1)/2,1.33+y,-.71)],V(0,0,1),mix(*STRAW,.3+.5*(i%2)),both=True)
    for i in (3,4):
        a=i*2*np.pi/16; p=V(np.cos(a)*3.2,0,np.sin(a)*3.2); rod(M,p+V(0,1.1,0),p+V(0,1.72,0),.05,.04,DARK[1],5); lantern(M,p+V(0,1.95,0),.8)
    for x in (-.8,.8): obox(M,(x,.22,-1.6),(.06,.22,.34),DARK[1])
    for z in (-1.88,-1.32): obox(M,(0,.26,z),(.86,.16,.05),mix(*WOOD,.5),jit=.03,rng=rng)
    obox(M,(0,.14,-1.6),(.8,.04,.28),WOOD[0]); 
    for i in range(14):
        p=V(rng.uniform(-.68,.68),.3+rng.uniform(0,.08),-1.6+rng.uniform(-.2,.2)); a=rng.uniform(0,6.3); d=V(np.cos(a)*.26,rng.uniform(-.04,.08),np.sin(a)*.26)
        face(M,[p-d,p+d,p+V(0,.1,0)],V(0,1,0),mix(*STRAW,rng.uniform(.4,1)),both=True)
    for i in range(16):
        a=rng.uniform(0,6.3); r=rng.uniform(.5,2.7); p=V(np.cos(a)*r,.02,np.sin(a)*r); d=V(np.cos(a*3)*.2,0,np.sin(a*3)*.2)
        face(M,[p-d,p+d,p+V(0,.09,0)],V(0,1,0),mix(*STRAW,rng.random()),both=True)

def planter(M,rng):
    for z in (-.78,.78):
        for i,y in enumerate((.12,.34)): obox(M,(0,y,z),(1.4,.1,.05),mix(*WOOD,.35+.4*i),jit=.02,rng=rng,paint=(-.6,.2))
    for x in (-1.38,1.38):
        for i,y in enumerate((.12,.34)): obox(M,(x,y,0),(.05,.1,.74),mix(*WOOD,.35+.4*i),jit=.02,rng=rng,paint=(-.6,.2))
        for z in (-.78,.78): obox(M,(x,.27,z),(.08,.28,.08),DARK[1])
    obox(M,(0,.33,0),(1.34,.05,.73),X("#5a3e2c"),paint=(-.7,1.))
    for i in range(12):
        p=V(-1.1+.44*(i%6),.46,-.36+.72*(i//6))
        if i%3==1:   # leafy greens
            for k in range(5): leaves(M,p+V(np.cos(k*1.26)*.09,.04,np.sin(k*1.26)*.09),.3,rng,["#3f8a34","#6aae3c","#a4cc54"],1,0,(np.cos(k*1.26),.9,np.sin(k*1.26)),.2,flat=.2)
        else:
            rod(M,p+V(0,-.1,0),p+V(rng.uniform(-.05,.05),.36,0),.016,.012,X("#8a6a40"),4,cap=False)
            leaves(M,p+V(0,.14,0),.34,rng,IVY,5,.08,(0,.5,-1),.25,flat=.9)
            for k in range(3): lump(M,p+V(rng.uniform(-.13,.13),.1+rng.uniform(0,.18),rng.uniform(-.14,.14)),.05,lambda q,d: mix(X("#a01c2c"),X("#ff6a44"),d[1]*.5+.5),rng,0,.04,glow=.05)

def forge(M,rng):
    # stone hearth with a bed of coals, a hood and a tall chimney behind
    for r,y in enumerate((.14,.40,.64)):
        for i in range(5):
            x=-.72+i*.36+(.09 if r%2 else -.04)
            for z in (-.3,.58): stone(M,(x,y,z),(.23,.17,.2),rng,yaw=0.,jit=.15,moss=.1 if r==0 else 0)
        for x in (-.8,.82):
            for z in (.0,.3): stone(M,(x,y,z),(.2,.17,.2),rng,yaw=0.,jit=.15)
    obox(M,(0,.62,.14),(.72,.13,.45),X("#3a2c28"),paint=(-.8,1.))
    for x,z,w,d in ((0,-.32,.86,.1),(0,.62,.86,.1),(-.8,.14,.1,.4),(.8,.14,.1,.4)): obox(M,(x,.8,z),(w,.06,d),STONE[1],jit=.04,rng=rng,paint=(-.6,1.))
    for i in range(16):
        p=(rng.uniform(-.55,.55),.77+rng.uniform(0,.05),rng.uniform(-.14,.4)); hot=rng.random()<.62
        stone(M,p,(.11,.07,.11),rng,col=mix(X("#ff5a14"),X("#ffc040"),rng.random()) if hot else X("#2c2226"),paint=(0,0))
        if hot: M.uv[-1][:,0]=.9
    for x in (-.24,.08,.33): flame(M,(x,.8,.16+x*.2),.34,.08,rng,X("#ff6a18"),X("#ffe070"),4,1.4)
    for x in (-.82,.82): beam(M,[V(x,.82,.55),V(x*.98,1.7,.55)],.14,IRON[0],rng)
    lo=[V(-.95,1.62,-.3),V(.95,1.62,-.3),V(.95,1.62,.75),V(-.95,1.62,.75)]; hi=[V(-.34,2.35,.14),V(.34,2.35,.14),V(.34,2.35,.66),V(-.34,2.35,.66)]
    for i in range(4):
        j=(i+1)%4; q=[lo[i],lo[j],hi[j],hi[i]]; nn=norm(np.mean(q,0)-V(0,1.7,.25)); face(M,q,nn,[X("#6a5a58"),X("#6a5a58"),X("#8a7a72"),X("#8a7a72")],(-.6,1.),both=True)
        beam(M,[lo[i],lo[j]],.09,IRON[1],rng)
    chimney(M,rng,0,.42,2.3,3.35,.26)
    # anvil on a stump, in front and to one side
    ax,az=.3,-1.25
    rod(M,(ax,-.05,az),(ax,.46,az),.27,.23,DARK[1],9,(-.6,.2))
    obox(M,(ax,.51,az),(.16,.05,.13),IRON[0],paint=(-.3,1.)); obox(M,(ax,.59,az),(.09,.05,.08),IRON[0],paint=(-.3,1.)); obox(M,(ax,.69,az),(.27,.065,.13),IRON[1],paint=(-.3,1.))
    rod(M,(ax+.26,.7,az),(ax+.55,.72,az),.085,.01,IRON[1],7)
    rod(M,(ax-.18,.77,az-.05),(ax+.08,.775,az+.08),.02,.02,WOOD[1],5); obox(M,(ax-.2,.8,az-.06),(.04,.045,.08),IRON[0],yaw=1.1)
    # water trough and a rack of tongs
    tx,tz=-1.18,-.62
    for x in (-.24,.24): obox(M,(tx+x,.24,tz),(.04,.24,.52),WOOD[0],jit=.03,rng=rng)
    for z in (-.52,.52): obox(M,(tx,.24,tz+z),(.27,.22,.04),mix(*WOOD,.6),jit=.03,rng=rng)
    for y in (.1,.4): obox(M,(tx,y,tz),(.295,.025,.57),IRON[0],paint=(0,0))
    face(M,[V(tx-.21,.38,tz-.48),V(tx+.21,.38,tz-.48),V(tx+.21,.38,tz+.48),V(tx-.21,.38,tz+.48)],V(0,1,0),[X("#4a86a0"),X("#7ab4c8"),X("#9ad0dc"),X("#5a96ae")])
    for x in (.98,1.42): beam(M,[V(x,-.05,.35),V(x,1.25,.35)],.09,DARK[1],rng)
    beam(M,[V(.92,1.18,.35),V(1.48,1.18,.35)],.07,DARK[0],rng)
    for i,x in enumerate((1.05,1.2,1.34)):
        rod(M,(x,1.18,.29),(x+.02,.62+.1*i,.29),.014,.014,IRON[0],4); obox(M,(x+.02,.58+.1*i,.29),(.05,.05,.02),IRON[1],roll=.4*i)

# ---------------- clutter
def barrel(M,rng,at=(0,0,0),s=1.,water=False):
    at=np.asarray(at,float); n=10; prof=((0,.27),(.22,.33),(.45,.355),(.68,.33),(.9,.27))
    for i in range(n):
        a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; tone=mix(*WOOD,rng.uniform(.25,.95))
        for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
            q=[at+V(np.cos(a)*r0,y0,np.sin(a)*r0)*s,at+V(np.cos(b)*r0,y0,np.sin(b)*r0)*s,at+V(np.cos(b)*r1,y1,np.sin(b)*r1)*s,at+V(np.cos(a)*r1,y1,np.sin(a)*r1)*s]
            nn=[norm(V(np.cos(x),0,np.sin(x))) for x in (a,b,b,a)]; face(M,q,nn,[tone*(.8+.25*y0),tone*(.8+.25*y0),tone*(.8+.25*y1),tone*(.8+.25*y1)],(-.5,.2))
        for y,r in ((.14,.318),(.76,.318)):
            face(M,[at+V(np.cos(a)*r,y,np.sin(a)*r)*s,at+V(np.cos(b)*r,y,np.sin(b)*r)*s,at+V(np.cos(b)*r,y+.07,np.sin(b)*r)*s,at+V(np.cos(a)*r,y+.07,np.sin(a)*r)*s],norm(V(np.cos((a+b)/2),0,np.sin((a+b)/2))),IRON[1])
    top=[at+V(np.cos(a)*.245,.86 if not water else .84,np.sin(a)*.245)*s for a in np.arange(n)*2*np.pi/n]
    face(M,top,V(0,1,0),X("#6aa6bc") if water else WOOD[1]*1.05,(0,0) if water else (-.6,.2))
def crate(M,rng,at=(0,0,0),s=1.,yaw=0.):
    at=np.asarray(at,float); R=rot(yaw); h=.32*s
    obox(M,at+V(0,h,0),(h*.92,h*.92,h*.92),mix(*WOOD,.75),yaw=yaw,paint=(-.6,.2))
    for a in (-1,1):
        for b in (-1,1):
            obox(M,at+V(0,h,0)+R@V(a*h*.95,0,b*h*.95),(h*.11,h*1.01,h*.11),WOOD[0],yaw=yaw)
            obox(M,at+V(0,h+a*h*.93,0)+R@V(b*h*.95,0,0),(h*.11,h*.11,h),WOOD[0],yaw=yaw); obox(M,at+V(0,h+a*h*.93,0)+R@V(0,0,b*h*.95),(h,h*.11,h*.11),WOOD[0],yaw=yaw)
    for b in (-1,1): beam(M,[at+R@V(-h*.85,h*.18,b*h*.97),at+R@V(h*.85,h*1.82,b*h*.97)],h*.18,WOOD[0]*1.1,rng)
def barrels(M,rng):
    barrel(M,rng,(-.3,0,.05)); barrel(M,rng,(.36,0,.2),.85,water=True); barrel(M,rng,(.12,0,-.42),.62)
def crates(M,rng):
    crate(M,rng,(-.24,0,.05),1.,.15); crate(M,rng,(.46,0,-.1),.82,-.35); crate(M,rng,(-.18,.64,.04),.7,.5)
    for i in range(7): lump(M,(.46+rng.uniform(-.18,.18),.56,-.1+rng.uniform(-.18,.18)),.085,lambda p,d: mix(X("#b4341c"),X("#ffb040"),d[1]*.5+.5),rng,0,.06)
def sack(M,rng,at,s=1.):
    at=np.asarray(at,float)
    for y,r0,r1 in ((0,.18,.27),(.14,.27,.23),(.38,.23,.09),(.52,.09,.14)):
        rod(M,at+V(0,y,0)*s,at+V(.01,y+(.14 if y<.14 else .24 if y<.38 else .14 if y<.5 else .1),0)*s,r0*s,r1*s,X("#cdb082"),8,(-.5,1.),cap=y in (0,.52))
def fence(M,rng):
    """a 2.4 m run of weathered rail fence"""
    for x in (-1.2,0,1.2):
        beam(M,[V(x,-.2,0),V(x+rng.uniform(-.03,.03),.45,0),V(x+rng.uniform(-.06,.06),1.02+rng.uniform(-.08,.06),rng.uniform(-.03,.03))],.13,mix(*WOOD,.3),rng)
    for y in (.38,.76):
        for x0 in (-1.2,0): beam(M,[V(x0-.08,y+rng.uniform(-.06,.06),-.07),V(x0+.6,y+rng.uniform(-.05,.02),-.07),V(x0+1.28,y+rng.uniform(-.06,.06),-.07)],.085,mix(*WOOD,rng.uniform(.4,1)),rng)
    for x in (-.8,.55): blades_(M,rng,(x,0,.05))
def blades_(M,rng,p,n=5):
    for i in range(n):
        a=rng.uniform(0,6.3); o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); b=np.asarray(p,float)+o*rng.uniform(0,.14); l=rng.uniform(.18,.36)
        face(M,[b-s*.028,b+s*.028,b+o*l*.4+V(0,l,0)],norm(V(o[0]*.3,1,o[2]*.3)),[X("#4b6831"),X("#4b6831"),X("#8fb04c")],both=True,sway=[0,0,.4])
def signpost(M,rng):
    beam(M,[V(0,-.2,0),V(.03,.9,0),V(0,2.05,0)],.16,DARK[1],rng)
    for i,(y,s,yaw) in enumerate(((1.82,1,.12),(1.48,-1,-.25),(1.14,1,.55))):
        R=rot(yaw); P=lambda x,dy,z: V(0,y,0)+R@V(x*s,dy,z)
        pts=[(-.14,-.13),(.64,-.13),(.84,0),(.64,.13),(-.14,.13)]; col=mix(*WOOD,.6+.15*i)
        for z,n in ((-.11,V(0,0,-1)),(-.07,V(0,0,1))): face(M,[P(a,b,z) for a,b in pts],R@n,col,(-.6,.25))
        for k in range(len(pts)):
            a,b=pts[k],pts[(k+1)%len(pts)]; face(M,[P(*a,-.11),P(*b,-.11),P(*b,-.07),P(*a,-.07)],R@norm(V((b[1]-a[1])*s,-(b[0]-a[0]),0)),col*.7)
        for x in (.14,.28,.42):
            face(M,[P(x,-.02,-.113),P(x+.09,.03,-.113),P(x+.09,-.04,-.113)],R@V(0,0,-1),DARK[0])
    for i in range(4): stone(M,(np.cos(i*1.7)*.2,.06,np.sin(i*1.7)*.2),(.15,.1,.15),rng,moss=.4)
    blades_(M,rng,(.15,0,.1),7)
def lantern_post(M,rng):
    for i in range(4): stone(M,(np.cos(i*1.6)*.15,.08,np.sin(i*1.6)*.15),(.17,.13,.17),rng,moss=.35)
    beam(M,[V(0,-.2,0),V(.02,1.2,0),V(-.02,2.35,0)],.14,DARK[1],rng)
    beam(M,[V(-.02,2.28,0),V(0,2.34,-.25),V(0,2.26,-.52)],.075,DARK[1],rng)
    beam(M,[V(-.02,1.95,0),V(0,2.28,-.3)],.05,DARK[0],rng)
    rod(M,(0,2.24,-.5),(0,2.1,-.5),.008,.008,IRON[0],3,cap=False)
    lantern(M,(0,1.82,-.5),1.05)
def pot(M,rng,at,s,col):
    at=np.asarray(at,float)
    rod(M,at,at+V(0,.3,0)*s,.14*s,.22*s,X("#b4643c"),9,(-.4,1.)); rod(M,at+V(0,.3,0)*s,at+V(0,.37,0)*s,.25*s,.25*s,X("#c87a4a"),9,(-.3,1.))
    leaves(M,at+V(0,.46,0)*s,.36*s,rng,IVY,7,.08*s,(0,.6,-1),.2,flat=1.)
    for i in range(7): a=i*2.4; bloom(M,at+V(np.cos(a)*.17*(i/7),.55+.14*(1-i/7),np.sin(a)*.17*(i/7))*s,.058*s,col,(np.cos(a)*.5,1,np.sin(a)*.5-.3))
def flowerpot(M,rng):
    pot(M,rng,(-.22,0,0),1.,"#f26a7a"); pot(M,rng,(.27,0,.08),.75,"#ffd24a"); pot(M,rng,(.05,0,-.27),.55,"#fff4ec")
def well(M,rng):
    n=11
    for r,y in enumerate((.13,.38,.62)):
        for i in range(n):
            a=2*np.pi*(i+.5*(r%2))/n; stone(M,(np.cos(a)*.86,y,np.sin(a)*.86),(.27,.16,.22),rng,moss=.3 if r==0 else .08,yaw=-a+np.pi/2,jit=.14)
    for i in range(n):
        a,b=2*np.pi*i/n,2*np.pi*(i+1)/n
        face(M,[V(np.cos(a)*r_,.74,np.sin(a)*r_) for r_,a in ((1.04,a),(1.04,b),(.68,b),(.68,a))],V(0,1,0),mix(*STONE,.6+.3*(i%2)),(-.6,1.))
    face(M,[V(np.cos(a)*.74,.5,np.sin(a)*.74) for a in np.arange(n)*2*np.pi/n],V(0,1,0),[X("#2c5a70") if i%2 else X("#4a8aa0") for i in range(n)])
    for x in (-.92,.92): beam(M,[V(x,.1,0),V(x*.99,1.3,0),V(x*.96,2.4,0)],.17,DARK[1],rng)
    rod(M,(-1.0,1.72,0),(1.0,1.72,0),.075,.075,WOOD[1],8); rod(M,(1.0,1.72,0),(1.14,1.5,0),.02,.02,IRON[0],4)
    rod(M,(.1,1.72,0),(.1,1.2,0),.012,.012,X("#c8b890"),3,cap=False)
    rod(M,(.1,.92,0),(.1,1.18,0),.13,.17,WOOD[0],9); rod(M,(.1,1.09,0),(.1,1.13,0),.172,.176,IRON[1],9,cap=False)
    for s in (-1,1):
        for r in range(3):
            v0,v1=r/3,(r+1.1)/3
            for i in range(6):
                x0,x1=-1.3+i*.433,-1.3+(i+1)*.433-.02
                P=lambda x,v: V(x,2.95-.62*v+.04*(v==v1),s*.95*v)
                c=mix(X("#8a4c3c"),X("#b06e4e"),rng.random())
                if rng.random()<.22: c=mix(c,mix(*MOSS,rng.random()*.6),.55)
                face(M,[P(x0,v0),P(x1,v0),P(x1,v1),P(x0,v1)],norm(V(0,.95,s*.62)),[c*.82,c*.82,c*1.08,c*1.08],(-.5,.3),both=True)
        for x in (-1.32,1.32): beam(M,[V(x,2.98,0),V(x,2.3,s*.98)],.1,DARK[1],rng)
    beam(M,[V(-1.4,2.99,0),V(1.4,2.99,0)],.13,DARK[0],rng)
    beam(M,[V(-.96,2.34,0),V(.96,2.34,0)],.12,DARK[1],rng)
def laundry(M,rng):
    for x in (-1.6,1.6):
        beam(M,[V(x,-.2,0),V(x*1.01,1.0,0),V(x*1.03,2.0,0)],.12,DARK[1],rng); beam(M,[V(x*1.03,1.86,-.22),V(x*1.03,1.86,.22)],.07,DARK[1],rng)
    line=lambda x: V(x,1.84-.16*(1-(x/1.62)**2),0)
    xs=np.linspace(-1.64,1.64,9)
    for a,b in zip(xs,xs[1:]): rod(M,line(a),line(b),.012,.012,X("#c8b890"),3,cap=False)
    for x0,w,h,col in ((-1.4,.62,.82,"#efe6d4"),(-.66,.46,.56,"#c4563e"),(-.04,.7,.95,"#6a94b4"),(.82,.5,.62,"#e8c060")):
        col=X(col)
        for i in range(3):
            a,b=x0+w*i/3,x0+w*(i+1)/3; z=lambda i: .06*np.sin(i*2.1+x0*3)
            q=[line(a),line(b),line(b)+V(0,-h,z(i+1)),line(a)+V(0,-h,z(i))]
            face(M,q,norm(V(0,.25,-1)),[col*.9,col*.9,col*1.05,col*1.05],(-.2,1.),sway=[0,0,.55,.55],both=True)
        for x in (x0+.04,x0+w-.04): obox(M,line(x)+V(0,.01,0),(.022,.05,.03),WOOD[1],paint=(0,0))
def haybale(M,rng):
    def bale(c,yaw,s):
        R=rot(yaw); c=np.asarray(c,float)
        for i in range(9):
            a,b=2*np.pi*i/9,2*np.pi*(i+1)/9; P=lambda q,x,k=1.: c+R@V(x,np.sin(q)*.42*k,np.cos(q)*.42*k)*s
            tone=mix(*STRAW,rng.uniform(.45,1))
            face(M,[P(a,-.55),P(b,-.55),P(b,.55),P(a,.55)],R@V(0,np.sin((a+b)/2),np.cos((a+b)/2)),tone,(-.9,.2))
            for x in (-.55,.55): face(M,[c+R@V(x*1.04,0,0)*s,P(a,x),P(b,x)],R@V(np.sign(x),0,0),[tone*.75,tone*1.1,tone*1.1],(-.8,1.))
            for x in (-.26,.26): face(M,[P(a,x-.04,1.02),P(b,x-.04,1.02),P(b,x+.04,1.02),P(a,x+.04,1.02)],R@V(0,np.sin((a+b)/2),np.cos((a+b)/2)),X("#8a5a34"))
        for i in range(14):
            a=rng.uniform(0,6.3); p=c+R@V(rng.uniform(-.55,.55),np.sin(a)*.4,np.cos(a)*.4)*s; d=R@V(rng.uniform(-.1,.1),np.sin(a),np.cos(a))*.16
            face(M,[p+V(.02,0,0),p-V(.02,0,0),p+d],norm(d+V(0,1,0)),STRAW[1],both=True)
    bale((-.3,.4,0),.15,1.); bale((.62,.34,.35),1.35,.82); bale((-.18,1.1,.04),-.2,.8)
def cart(M,rng):
    for i in range(5): obox(M,(0,.66,-.44+i*.22),(.82,.035,.105),mix(*WOOD,rng.uniform(.4,.95)),jit=.02,rng=rng,paint=(-.6,.2))
    for z in (-.55,.55):
        for y in (.82,1.0): obox(M,(0,y,z),(.84,.07,.035),mix(*WOOD,rng.uniform(.5,1)),jit=.02,rng=rng,paint=(-.6,.2))
        for x in (-.78,0,.78): obox(M,(x,.86,z*1.06),(.04,.24,.03),DARK[1])
    for x in (-.84,.84): obox(M,(x,.9,0),(.035,.18,.55),mix(*WOOD,.6),paint=(-.6,.2))
    for z in (-.66,.66):
        c=V(-.1,.46,z); n=12; P=lambda a,r: c+V(np.cos(a)*r,np.sin(a)*r,0)
        for i in range(n):
            a,b=2*np.pi*i/n,2*np.pi*(i+1)/n
            for dz in (-.045,.045): face(M,[P(a,.46)+V(0,0,dz),P(b,.46)+V(0,0,dz),P(b,.36)+V(0,0,dz),P(a,.36)+V(0,0,dz)],V(0,0,np.sign(dz)),mix(*DARK,.6+.4*(i%2)),(-.5,.3))
            face(M,[P(a,.46)+V(0,0,-.045),P(b,.46)+V(0,0,-.045),P(b,.46)+V(0,0,.045),P(a,.46)+V(0,0,.045)],norm(V(np.cos((a+b)/2),np.sin((a+b)/2),0)),IRON[1])
        for i in range(4): a=i*np.pi/4; beam(M,[P(a,.4),P(a+np.pi,.4)],.055,DARK[1],rng)
        rod(M,c+V(0,0,-.1*np.sign(z)),c+V(0,0,.09*np.sign(z)),.09,.08,IRON[0],8)
    for z in (-.42,.42): beam(M,[V(.75,.66,z),V(1.45,.5,z*.8),V(1.95,.12,z*.7)],.085,WOOD[0],rng)
    for i in range(3): sack(M,rng,(-.5+i*.34,.69,rng.uniform(-.2,.2)),.82)
    for i in range(8): lump(M,(.52+rng.uniform(-.2,.2),.78+rng.uniform(0,.08),rng.uniform(-.34,.34)),.12,lambda p,d: mix(X("#c85a1c"),X("#ffac3c"),d[1]*.5+.5),rng,0,.08,squash=.82)
def woodpile(M,rng):
    for r,cnt in enumerate((5,4,3,2)):
        for i in range(cnt):
            x=(i-(cnt-1)/2)*.3; y=.14+r*.25; z=rng.uniform(-.05,.05)
            rod(M,(x,y,-.42+z),(x+rng.uniform(-.02,.02),y,.42+z),.15,.14,mix(*DARK,rng.random()),7,cap=False)
            for s in (-1,1): face(M,[V(x+np.cos(a)*.14,y+np.sin(a)*.14,s*.42+z) for a in np.arange(7)*2*np.pi/7],V(0,0,s),mix(X("#c89460"),X("#e6bc84"),rng.random()),(-.4,1.))
    for x in (-.82,.82): beam(M,[V(x,-.1,0),V(x*.96,.75,0)],.1,DARK[1],rng)
def bench(M,rng):
    for z in (-.13,.13): obox(M,(0,.48,z),(.85,.045,.12),mix(*WOOD,rng.uniform(.5,1)),jit=.02,rng=rng,paint=(-.6,.2))
    for x in (-.66,.66):
        for z in (-.17,.17): beam(M,[V(x*1.05,-.03,z*1.15),V(x,.45,z)],.11,DARK[1],rng)
        beam(M,[V(x,.4,.19),V(x,1.02,.3)],.09,DARK[1],rng)
    for y in (.74,.95): beam(M,[V(-.86,y,.26+.06*(y-.74)),V(0,y+.03,.27),V(.86,y,.26+.06*(y-.74))],.12,mix(*WOOD,.7),rng)
