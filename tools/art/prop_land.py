"""Landmarks: twenty set pieces, two to a country. Each is f(M, rng, far): the near mesh (<= 5000 triangles) or a
plain far stand-in (<= 500). Moving parts are separate meshes built round their pivot (see PARTS).
Fronts face -Z, the origin is on the ground, foundations reach well below it."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_village import rot, face, obox, rod
from prop_rocks import mass, block, light
from prop_sacred import prism_ring, flat, gem

X=hexc; UP=V(0,1,0)
def shade(c,n,p=None):
    k=.88+.14*n[1]+(0 if p is None else .05*np.sin(p[1]*3.1+p[0]*1.7+p[2]*2.3))
    return np.clip(X(c)*k,0,1)
def mixc(a,b,t): return mix(X(a),X(b),np.clip(t,0,1))
STONE="#a29c90"; DSTONE="#6e6a66"; WOOD="#8a5e3c"; DWOOD="#5a3c28"; PLASTER="#e8dcc0"; MOSS="#6e8c3a"; BONE="#e6dcc4"; IRON="#4a4c56"; GOLD="#e8b848"

def box(M,c,half,col,yaw=0,pitch=0,roll=0,grain=(-.5,.6),glow=0.,rng=None):
    obox(M,c,half,X(col),yaw,pitch,roll,grain,glow,.05 if rng is not None else 0.,rng)
def shaft(M,c,rows,n,col,cap=True,turn=0.,moss=None,grain=(-.6,1.),glow=0.,sq=1.,lean=(0,0),rough=0.,rng=None):
    """faceted solid of revolution through (y, radius) rows"""
    c=V(*c); a=np.arange(n)*2*np.pi/n+turn
    rings=[np.array([c+V(np.cos(q)*r*(1+(rng.uniform(-rough,rough) if rng is not None else 0))+lean[0]*y,y,np.sin(q)*r*sq+lean[1]*y) for q in a]) for y,r in rows]
    y0,y1=rows[0][0],rows[-1][0]
    def cf(p,nn):
        v=shade(col,norm(nn),p)
        return v if moss is None else mix(v,X(moss),smooth(.6,0,(p[1]-c[1]-y0)/(y1-y0+1e-6))*.8)
    M.paint=grain; prism_ring(M,rings,cf,cap,glow); M.paint=(0,0)
def cone(M,c,r,h,n,col,brim=.0,turn=0.):
    c=V(*c)
    for i in range(n):
        a,b=i*2*np.pi/n+turn,(i+1)*2*np.pi/n+turn; p=c+V(np.cos(a)*r,-brim,np.sin(a)*r); q=c+V(np.cos(b)*r,-brim,np.sin(b)*r); t=c+V(0,h,0)
        out=norm((p+q)/2-c+V(0,r*r/(h+.01),0))
        M.paint=(-.5,.4); flat(M,[p,q,t],[shade(col,out)*.85,shade(col,out)*.85,shade(col,out)*1.12],out); M.paint=(0,0)
        flat(M,[p,c,q],X(col)*.45,-UP)
def limbc(M,pts,rads,col,sides=7,cap=True,glow=0.,sway=0.,ridge=.1,rng=None,grain=(-.55,.3),moss=None):
    def cf(p,n):
        v=shade(col,n,p)
        return v if moss is None else mix(v,X(moss),smooth(.25,.9,n[1]))
    M.paint=grain; limb(M,pts,rads,cf,sides,ridge=ridge if rng is not None else 0,rng=rng,cap=cap,glow=glow,sway=sway); M.paint=(0,0)
def rock(M,rng,c,rx,rz,h,far=False,tint=None,moss=None,slope=None,yaw=0.):
    base=light(h+c[1])
    def cf(p,n):
        v=base(p,n)*X(tint or STONE)*1.15
        return v if moss is None else mix(v,X(moss),smooth(.55,.95,n[1]))
    faces=mass(rng,rx,rz,h,slope if slope is not None else (rng.uniform(-.2,.2),rng.uniform(-.2,.2)),5 if far else 7,.18,0 if far else 1,.5)
    block(M,V(*c),(rx,h/2,rz),rng,cf,yaw,0,0,bevel=.12,soft=not far,paint=(-.6,.8),faces=faces)
def flag(M,p,d,w,h,col,segs=4,tail=True,droop=.15):
    """a pennant that flies: sway grows towards the free end"""
    p=V(*p); d=norm(V(*d)); n=norm(np.cross(d,UP))
    for i in range(segs):
        a,b=i/segs,(i+1)/segs
        q=[p+d*w*a-V(0,droop*w*a*a,0),p+d*w*b-V(0,droop*w*b*b,0),p+d*w*b-V(0,h*(1-.5*b*tail)+droop*w*b*b,0),p+d*w*a-V(0,h*(1-.5*a*tail)+droop*w*a*a,0)]
        c=X(col)*(1.08 if i%2 else .92); face(M,q,n,c,sway=np.array([a,b,b,a])*1.4,both=True)
def rope(M,a,b,sag,r=.05,col="#b89a68",n=6,sides=4):
    a,b=V(*a),V(*b); pts=[mix(a,b,t)-V(0,sag*4*t*(1-t),0) for t in np.linspace(0,1,n)]
    limbc(M,pts,[r]*n,col,sides,cap=False,grain=(0,0)); return pts
def lamp(M,p,r,col="#ffd070",far=False,cage=True):
    p=V(*p); gem(M,p,r,r*1.25,r*1.1,4 if far else 6,col,"#fff4d0",1.)
    if cage and not far:
        box(M,p+V(0,r*1.35,0),(r*.75,r*.12,r*.75),IRON); box(M,p-V(0,r*1.25,0),(r*.55,r*.1,r*.55),IRON)
def ring(M,c,R,th,col,axis=(0,0,1),n=24,glow=0.,a0=0.,a1=2*np.pi,sides=4):
    ax=norm(V(*axis)); u=norm(np.cross(ax,V(.31,1,.17) if abs(ax[1])<.9 else V(1,0,0))); v=np.cross(ax,u); c=V(*c)
    pts=[c+(u*np.cos(a)+v*np.sin(a))*R for a in np.linspace(a0,a1,n)]
    limbc(M,pts,[th]*n,col,sides,cap=False,glow=glow,grain=(0,0))
def planks(M,rng,a,b,wide,col=WOOD,step=.55,th=.08,gap=0.):
    a,b=V(*a),V(*b); d=b-a; L=np.linalg.norm(d); d=d/L; yaw=np.arctan2(d[0],d[2]); pitch=-np.arcsin(d[1])
    for i in range(int(L/step)):
        if gap and rng.random()<gap: continue
        c=a+d*(i+.5)*step
        obox(M,c+V(0,rng.uniform(-.02,.02),0),(wide/2*rng.uniform(.9,1.06),th,step*.44),X(col)*rng.uniform(.85,1.12),yaw+rng.uniform(-.04,.04),pitch,0,(-.5,.4),skip=((1,-1),))
def tufts(M,rng,pts,col=MOSS,r=.5):
    for p in pts: lump(M,V(*p),r*rng.uniform(.7,1.3),lambda q,d: mixc("#46622a",col,d[1]*.7+.5),rng,0,.3,squash=.55)

# ================================================================= Verdant Vale
MILL_HUB=(0,9.6,-3.05)
def vale_windmill(M,rng,far):
    n=8 if far else 12
    shaft(M,(0,0,0),((-3,3.9),(.9,3.6),(1.1,3.3)),n,DSTONE,moss=MOSS)
    shaft(M,(0,0,0),((1.0,3.15),(5,2.75),(9.2,2.3)),n,PLASTER,cap=False,grain=(-.3,1.))
    shaft(M,(0,0,0),((9.0,2.55),(9.4,2.55),(9.6,2.4)),n,DWOOD)
    cone(M,(0,9.5,0),2.9,3.6,n,"#a8503c",.15)
    box(M,MILL_HUB,(.4,.4,.55),DWOOD)
    box(M,(0,2.2,-3.0),(.75,1.15,.18),WOOD)
    if far: return
    for y in (3.4,6.4): shaft(M,(0,0,0),((y,np.interp(y,(1,5,9.2),(3.15,2.75,2.3))+.07),(y+.25,np.interp(y,(1,5,9.2),(3.15,2.75,2.3))+.07)),n,WOOD,cap=False)
    for a,y in ((.0,5.0),(1.8,7.6),(3.9,5.2),(5.0,2.6)):
        r=np.interp(y,(1,5,9.2),(3.15,2.75,2.3)); o=V(np.cos(a),0,np.sin(a)); yaw=np.arctan2(o[0],o[2])
        box(M,o*r+V(0,y,0),(.42,.55,.14),DWOOD,yaw); box(M,o*(r+.1)+V(0,y,0),(.28,.4,.06),"#ffd880",yaw,glow=.5,grain=(0,0)); box(M,o*(r+.18)+V(0,y-.62,0),(.55,.07,.18),WOOD,yaw)
    for i in range(14):
        a=i*.45; rock(M,rng,(np.cos(a)*4.1,-.3,np.sin(a)*4.1),.45,.4,.7,moss=MOSS)
    planks(M,rng,(0,.05,-7),(0,.55,-3.4),1.8)
    for x,z in ((4.6,-1.5),(5.2,-.2),(4.4,.9)):
        lump(M,V(x,.45,z),.55,lambda p,d: mixc("#a88a5a","#e8d4a0",d[1]+.3),rng,1,.1,squash=.85); box(M,(x,.95,z),(.14,.1,.14),"#8a6a40")
def mill_sails(M,rng,far):
    for i in range(4):
        a=i*np.pi/2+.4; d=V(np.cos(a),np.sin(a),0); s=V(-d[1],d[0],0)
        rod(M,d*.2,d*7.2,.13,.07,X(DWOOD),4 if far else 6)
        face(M,[d*1.4+s*.12,d*7+s*.12,d*7+s*1.7,d*1.4+s*1.4],V(0,0,-1),X("#f0e4c4"),paint=(-.25,.6),both=True)
        if far: continue
        for t in np.linspace(1.4,7,7): rod(M,d*t+V(0,0,-.05),d*t+s*np.interp(t,(1.4,7),(1.4,1.7))+V(0,0,-.05),.04,.04,X(WOOD),4)
        rod(M,d*1.4+s*1.4+V(0,0,-.05),d*7+s*1.7+V(0,0,-.05),.05,.05,X(WOOD),4)
    shaft(M,(0,0,0),((-.01,.01),(.01,.01)),4,IRON); gem(M,V(0,0,-.2),.42,.42,.42,6,"#c89038","#ffe8a0",.2)

def vale_hand(M,rng,far):
    """a giant stone hand, open to the sky, with a nest in it"""
    col="#9a948a"; s=5 if far else 8
    M.paint=(-.6,1.)
    limbc(M,[V(.3,-3,.6),V(.2,.6,.4),V(0,2.8,0)],[2.2,1.65,1.35],col,s,rng=rng,moss=None,grain=(-.6,.8))
    lump(M,V(0,3.6,0),2.0,lambda p,d: shade(col,d,p),rng,0 if far else 2,.06,squash=.62)
    for a,l,h in ((-2.35,3.0,3.3),(-.95,3.2,3.6),(.0,3.3,3.9),(.95,3.0,3.5),(2.6,2.3,2.2)):
        o=V(np.sin(a),0,np.cos(a)); p0=o*1.3+V(0,3.6,0); p1=o*2.55+V(0,4.5,0); p2=o*2.8+V(0,3.8+h*.62,0); p3=o*2.15+V(0,3.8+h,0)
        limbc(M,[p0,p1,p2,p3],[.72,.62,.5,.3],col,s,grain=(-.6,.8))
        if not far:
            for p,r in ((p1,.68),(p2,.55)): lump(M,p,r,lambda q,d: shade(col,d,q),rng,1,.05,squash=.8)
            flat(M,[p3+o*.32+V(.14,-.1,0),p3+o*.34+V(0,-.7,0),p3+o*.32+V(-.14,-.1,0)],X("#b8c8b0"),o)
    M.paint=(0,0)
    for i in range(1 if far else 3):
        ring(M,(0,4.75+i*.22,0),1.55+.18*i,.2 if far else .14,("#6e4c2c","#8a6a3c","#a8884c")[i],(.05*i,1,.03),10 if far else 22,sides=4)
    for x,z,sc in ((-.45,.1,1.),(.4,-.3,.85),(.2,.55,.75)):
        v,f=ico(0 if far else 1); d=norm(v); M.add(v*.55*sc*V(1,1.3,1)+V(x,5.15+.2*sc,z),f,d,[mixc("#e8e0d0","#a8d8d0",q[1]*.5+.5) for q in d],(.12,0))
    if far: return
    for i in range(40):
        a=rng.uniform(0,6.28); r=rng.uniform(1.3,2.0); p=V(np.cos(a)*r,4.9+rng.uniform(-.2,.4),np.sin(a)*r); d=V(-np.sin(a),rng.uniform(-.4,.4),np.cos(a))
        rod(M,p-d*.6,p+d*.6,.05,.02,X("#7a5a34")*rng.uniform(.8,1.3),3,cap=False)
    tufts(M,rng,[(1.6,.1,1.4),(-1.7,.1,.9),(-.6,.1,-1.6),(.9,2.9,1.2),(-1.1,3.0,-.7)],MOSS,.75)
    for i in range(7):
        a=i*.9; rock(M,rng,(np.cos(a)*4.2,-.2,np.sin(a)*4.2),.6,.5,.9,moss=MOSS)

# ================================================================= Whisperwood
def ww_fallen(M,rng,far):
    """a fallen giant, hollow from end to end: one walks through"""
    n=10 if far else 18; R,r=3.6,2.8; L=(-9.,-5.5,-2,1.5,5,9)
    def at(a,z,rr): k=1+.05*np.sin(a*3+z)+.04*np.sin(z*.9); return V(np.cos(a)*rr*k,1.9+np.sin(a)*rr*k*.95,z)
    angs=np.linspace(-.62,np.pi+.62,n)   # the belly is sunk in the ground
    for k in range(len(L)-1):
        z0,z1=L[k],L[k+1]
        for i in range(n-1):
            a,b=angs[i],angs[i+1]; m=(a+b)/2; out=V(np.cos(m),np.sin(m),0)
            if not far and k in (2,3) and i in (int(n*.62),int(n*.62)+1) : continue    # a hole that lets the light in
            tone=1.1 if i%2 else .88
            for rr,col,sgn,paint in ((R,"#6c5038",1,(-.8,.2)),(r,"#3c2a20",-1,(-.6,.2))):
                q=[at(a,z0,rr),at(b,z0,rr),at(b,z1,rr),at(a,z1,rr)]; cols=[shade(col,out*sgn,p)*tone for p in q]
                if sgn>0 and not far: cols=[mix(c,X("#6e9038"),smooth(.55,1,out[1])*.85) for c in cols]
                M.paint=paint; flat(M,q,cols,out*sgn); M.paint=(0,0)
    for z,s in ((L[0],-1),(L[-1],1)):   # ragged cut ends showing the rings
        for i in range(n-1):
            a,b=angs[i],angs[i+1]; j=rng.uniform(-.25,.5) if not far else 0
            flat(M,[at(a,z,r),at(b,z,r),at(b,z+s*j,R),at(a,z+s*j,R)],[X("#c89c68"),X("#c89c68"),X("#8a6440"),X("#8a6440")],V(0,0,s))
    for x,z,a in ((-3.4,6,2.6),(3.6,4.6,.4),(-3.2,-3,2.8)):
        d=V(np.cos(a),0,np.sin(a)); limbc(M,[V(x*.8,2.6,z),V(x*.8,2.6,z)+d*1.8+V(0,1.4,.3),V(x*.8,2.6,z)+d*2.6+V(0,3.4,0)],[.75,.42,.12],"#6c5038",4 if far else 7,rng=rng)
    for i in range(5 if far else 11):   # torn roots at the foot end
        a=i*(6.28/(5 if far else 11)); c=V(np.cos(a)*3.1,1.9+np.sin(a)*3.,9.)
        if c[1]<.3 or (abs(c[0])<2.2 and c[1]<3.4): continue
        limbc(M,[c,c+V(np.cos(a)*1.2,np.sin(a)*1.1,1.1),c+V(np.cos(a)*2.3,np.sin(a)*1.6,1.5)],[.55,.28,.05],"#5c4230",4 if far else 6,cap=False)
    if far: return
    for i in range(16):
        z=rng.uniform(-8,8); s=1 if i%2 else -1; y=rng.uniform(.6,2.6); p=V(s*3.55*np.cos(np.arcsin(np.clip((y-1.9)/3.4,-1,1))),y,z)
        lump(M,p,rng.uniform(.3,.55),lambda q,d: mixc("#c87838","#ffd890",d[1]),rng,0,.1,squash=.28)
    for z in (-6,-2,2.5,6):
        lamp(M,(0,3.9,z),.2,"#7ae8c0",cage=False); rod(M,V(0,4.2,z),V(0,4.7,z),.02,.02,X(DWOOD),3)
    for z in (-9.1,-5,3):
        for k in range(5): x=rng.uniform(-2.2,2.2); rope(M,(x,4.4,z+rng.uniform(-1,1)),(x+rng.uniform(-.3,.3),rng.uniform(2.6,3.6),z),0,.045,"#6e9444",3,3)
    tufts(M,rng,[(rng.uniform(-2.5,2.5),5.5,rng.uniform(-8,8)) for _ in range(12)],"#8ab048",.8)

def ww_lanterntree(M,rng,far):
    """a great tree hung with plank walks, rope bridges and lanterns"""
    s=6 if far else 12
    limbc(M,[V(0,-2,0),V(0,3,0),V(.4,9,.2),V(.2,15,0),V(.6,20,0)],[3.0,1.7,1.35,1.0,.4],"#5e4634",s,rng=rng,grain=(-.7,.2))
    for i in range(4 if far else 7):
        a=i*6.28/(4 if far else 7)+.3; d=V(np.cos(a),0,np.sin(a))
        limbc(M,[d*.8+V(0,2.6,0),d*2.4+V(0,.7,0),d*4.6+V(0,-.6,0)],[.85,.5,.15],"#5e4634",4 if far else 7,cap=False)
    heads=[(V(.5,21.5,0),4.4),(V(-6,17,1),3.2),(V(6,16,-1.5),3.3),(V(1,17.5,5.5),3.0),(V(-1,16.5,-5.5),3.0),(V(-4,20.5,-2),2.8)]
    for c,r in heads[1:]:
        a=V(.3,c[1]-4.5,0); limbc(M,[a,mix(a,c,.5)+V(0,1.6,0),c],[.55,.32,.1],"#5e4634",3 if far else 6,cap=False)
    for c,r in heads:
        col=lambda p,d,q=0,c=c,r=r: ramp(["#1e4a38","#2e6a48","#4a8a58","#7ab068"],.5+.45*(p[1]-c[1])/r+(q if np.ndim(q)==0 else 0))
        leafy(M,c,r*.7,lambda p,d,c=c,r=r: ramp(["#173c30","#2c6244","#4a8450"],.5+.5*d[1]),rng,"small",-1 if far else 0,squash=.62)
        clump(M,c,r,3 if far else 22,rng,col,(c,r),2.3 if far else 1.45,"small",.4,squash=.62)
    decks=((6.0,2.9,0,"#8a5e3c"),(11.0,2.4,2.2,"#8a5e3c"))
    for y,R,a0,c in decks:
        n=6 if far else 14
        for i in range(n):
            a,b=i*6.28/n+a0,(i+1)*6.28/n+a0; o=lambda q,rr: V(np.cos(q)*rr,y,np.sin(q)*rr)
            flat(M,[o(a,1.4),o(b,1.4),o(b,R+1),o(a,R+1)],X(c)*(1.1 if i%2 else .9),UP)
            if not far: flat(M,[o(a,1.4),o(b,1.4),o(b,R+1),o(a,R+1)],X(DWOOD)*.7,-UP)
            if not far:
                rod(M,o(a,R+.9),o(a,R+.9)+V(0,1.,0),.07,.06,X(DWOOD),4); rope(M,o(a,R+.9)+V(0,1,0),o(b,R+.9)+V(0,1,0),.12,.035,n=4)
                if i%2==0: limbc(M,[o(a,1.3)-V(0,1.6,0),o(a,R+.6)-V(0,.15,0)],[.16,.1],DWOOD,4)
    cone(M,(.2,13.4,0),2.3,1.5,8 if far else 12,"#4a7058",.2)
    # a second post out to the side and the rope bridge to it
    limbc(M,[V(11,-2,-1),V(10.8,5,-1),V(10.8,8,-1)],[1.0,.6,.45],"#5e4634",s,rng=rng)
    cone(M,(10.8,8.4,-1),1.9,1.7,6 if far else 10,"#4a7058",.3)
    shaft(M,(10.8,0,-1),((5.85,1.7),(6.0,1.75)),8,WOOD)
    a,b=V(3.6,6,-.3),V(9.4,6,-1)
    for i in range(4 if far else 12):
        t=(i+.5)/(4 if far else 12); p=mix(a,b,t)-V(0,.7*4*t*(1-t),0); box(M,p,(.24 if not far else .7,.06,.75),WOOD,np.arctan2(.7,-5.8)*0,rng=rng)
    for z in (-.75,.75): rope(M,a+V(0,1,z),b+V(0,1,z),.6,.05,n=5 if far else 9)
    planks(M,rng,(0,.1,-10),(0,5.9,-3.8),1.5,step=.75) if not far else box(M,(0,3,-6.9),(.75,.1,4.4),WOOD,0,-.75)
    pts=[(3.9,4.9,.4),(-3.6,4.9,-1.2),(1.2,9.9,-3.1),(-2.9,9.9,1.4),(6.6,4.6,-.7),(9.9,7.3,-2.6),(-6,13.6,1),(6,12.6,-1.5),(-1,13,-5.5),(1,14,5.5),(.8,4.6,-4.6)]
    for i,p in enumerate(pts[::3] if far else pts):
        lamp(M,p,.42 if far else .3,"#ffc860",far)
        if not far: rod(M,V(*p)+V(0,.42,0),V(*p)+V(0,1.5 if p[1]<11 else 2.6,0),.025,.025,X(DWOOD),3)

# ================================================================= Mirror Lakes (origin at the water's surface)
def ml_belltower(M,rng,far):
    w=2.6
    def walls(y0,y1,w,col):
        for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1)): box(M,(sx*w,(y0+y1)/2,sz*w),(.45,(y1-y0)/2,.45),col,rng=None if far else rng)
    box(M,(0,0,0),(w+.3,4.0,w+.3),DSTONE); box(M,(0,4.2,0),(w+.55,.28,w+.55),STONE)
    box(M,(0,6.4,0),(w,2.0,w),"#b8ae9a",grain=(-.6,1.4)); box(M,(0,8.6,0),(w+.45,.25,w+.45),STONE)
    walls(8.8,13.0,w-.45,"#b8ae9a"); box(M,(0,13.2,0),(w+.35,.3,w+.35),STONE)
    for sx in (-1,1): box(M,(sx*(w-.45),12.6,0),(.3,.35,w-.5),STONE); box(M,(0,12.6,sx*(w-.45)),(w-.5,.35,.3),STONE)
    cone(M,(0,13.4,0),(w+.8)*1.3,6.2,4,"#4a7a8a",.3,np.pi/4)
    rod(M,V(0,19.4,0),V(0,21.2,0),.12,.04,X(GOLD),5); gem(M,V(0,21.4,0),.3,.45,.3,4,"#d8a838","#fff0a8",.4)
    box(M,(0,12.55,0),(2.2,.16,.16),DWOOD)
    if far: return
    for s in (-1,1):
        for a in (0,1):
            p=V(s*(w+.02),6.3,0) if a else V(0,6.3,s*(w+.02))
            box(M,p,(.08,.9,.55) if a else (.55,.9,.08),"#2a2830"); box(M,p+V(0,1.05,0),(.14,.16,.72) if a else (.72,.16,.14),STONE)
    for y in (4.9,5.7,6.6,7.5):
        for i in range(10):
            a=rng.integers(0,4); t=rng.uniform(-2,2); o=(V(t,y,-w-.04),V(t,y,w+.04),V(-w-.04,y,t),V(w+.04,y,t))[a]
            box(M,o,(.42,.18,.08) if a<2 else (.08,.18,.42),"#c8beaa" if i%2 else "#a09684")
    tufts(M,rng,[(w,4.2,-w),(-w,8.6,w),(w,8.6,.5),(-w,4.2,-.5),(1,13.6,-w)],MOSS,.55)
    for a in range(9):
        x=rng.uniform(-w,w); rope(M,(x,4.3,-w-.6),(x+rng.uniform(-.3,.3),rng.uniform(1,2.8),-w-.35),0,.05,"#5e8a3c",4,3)
    for x,z,h in ((4.6,1.5,1.4),(-4.2,-2.6,.9),(3.3,-4.3,.7),(-3.8,3.8,1.6)):
        box(M,(x,h*.2,z),(.5,h,.5),STONE,rng.uniform(0,1),rng.uniform(-.25,.25),rng.uniform(-.2,.2))
    lamp(M,(0,9.6,0),.3,"#8ae8ff",cage=False)
def bell(M,rng,far):
    n=8 if far else 12
    shaft(M,(0,0,0),((-2.2,1.1),(-1.95,1.0),(-1.2,.68),(-.55,.6),(-.3,.34)),n,"#c89440",cap=True,grain=(-.3,.3))
    ring(M,(0,-1.95,0),1.04,.07,"#8a6428",(0,1,0),n+1); rod(M,V(0,-.3,0),V(0,0,0),.12,.12,X(IRON),5)
    gem(M,V(0,-2.25,0),.2,.3,.25,6,"#6a4a20","#c89440",0.)

def ml_jetty(M,rng,far):
    """a jetty with a boathouse and boats (origin at the water's edge, the water lies to -Z)"""
    planks(M,rng,(0,.62,4),(0,.62,-15),2.6,step=.6 if not far else 4.6)
    planks(M,rng,(1.3,.62,-13.5),(7,.62,-13.5),2.2,step=.6 if not far else 2.8)
    for z in np.arange(2,-16,-9 if far else -3):
        for x in (-1.35,1.35):
            rod(M,V(x,-3,z),V(x,1.15,z),.18,.15,X(DWOOD),4 if far else 7)
            if not far: ring(M,(x,.95,z),.19,.035,"#d8c090",(0,1,0),9)
    for x in (4,6.9):
        for z in (-12.5,-14.5): rod(M,V(x,-3,z),V(x,1.0,z),.16,.13,X(DWOOD),4 if far else 6)
    # boathouse
    for x in (-5.6,-1.9):
        for z in (.5,4.5): rod(M,V(x,-2,z),V(x,3.2,z),.16,.14,X(WOOD),4 if far else 6)
    for s in (-1,1):
        q=[V(-3.75,4.9,-.2),V(-3.75,4.9,5.2),V(-3.75+s*2.5,3.05,5.2),V(-3.75+s*2.5,3.05,-.2)]
        M.paint=(-.5,.3); flat(M,q,X("#4a7a8a")*(1. if s<0 else .85),V(s,1.2,0)); M.paint=(0,0); flat(M,q,X(DWOOD),V(-s,-1.2,0))
    box(M,(-3.75,1.6,4.7),(1.95,1.6,.12),WOOD); box(M,(-5.75,1.5,2.5),(.12,1.5,2.0),WOOD)
    def boat(at,yaw,col,sail):
        R=rot(yaw); at=V(*at); n=5 if far else 9; rows=[]
        for i in range(n):
            t=i/(n-1)*2-1; w=1.0*np.sqrt(max(0,1-abs(t)**2.4))+.04; rows.append([at+R@V(x,y,t*2.3) for x,y in ((-w,.55+.2*t*t),(-w*.65,.05),(0,-.12),(w*.65,.05),(w,.55+.2*t*t))])
        for a,b in zip(rows,rows[1:]):
            for i in range(4):
                q=[a[i],a[i+1],b[i+1],b[i]]; out=np.mean(q,0)-at-V(0,.5,0); flat(M,q,shade(col,norm(out)),out)
                if not far: flat(M,q,X("#c8a070")*.8,-out)
            if not far:
                for i in (0,4): rod(M,a[i],b[i],.07,.07,X("#e8dcc0"),4)
        if not far:
            for t in (-.9,.4): box(M,at+R@V(0,.38,t),(.82,.05,.18),WOOD,yaw)
        if sail:
            rod(M,at,at+V(0,4.6,0),.09,.05,X(DWOOD),4 if far else 6)
            face(M,[at+V(0,4.4,0),at+V(0,1.1,0),at+R@V(0,1.2,2.0)],R@V(1,0,0),X("#f0e0c0"),paint=(-.25,.5),both=True,sway=np.array([0,0,.5]))
            flag(M,at+V(0,4.75,0),R@V(0,0,1),1.2,.4,"#d86a4a")
    boat((3.6,.0,-9),.15,"#9a5438",False); boat((5.6,.0,-16.5),1.45,"#3c6878",True); boat((-3.6,.0,-7),-.3,"#6a7a48",False)
    for x,z in ((-1.1,-14.6),(1.1,3.6),(6.9,-13.5)):
        rod(M,V(x,.6,z),V(x,3,z),.09,.07,X(DWOOD),4); lamp(M,(x,3.3,z),.28,"#ffc860",far)
    if far: return
    for x,z,sc in ((-.8,-2,1),(-.9,-2.9,.7),(.9,1.6,.9)):
        shaft(M,(x,.68,z),((0,.3*sc),(.35*sc,.38*sc),(.7*sc,.3*sc)),9,WOOD)
    for i in range(30):
        x=rng.uniform(-9,-6.5) if i%2 else rng.uniform(7.5,10); z=rng.uniform(-6,2)
        rod(M,V(x,-.6,z),V(x+rng.uniform(-.2,.2),rng.uniform(.8,1.9),z),.04,.015,X("#6e9444"),3,cap=False)

# ================================================================= Sunscar
def sd_ribs(M,rng,far):
    """the ribs and skull of something that was bigger than a house"""
    s=3 if far else 7
    def bone(pts,rads): limbc(M,pts if far else spline(pts,2),rads if far else np.interp(np.linspace(0,1,len(pts)*2-1),np.linspace(0,1,len(rads)),rads),BONE,s,grain=(-.45,.5))
    for i,z in enumerate((-6,-2.5,1,4.5,8,11.5)):
        k=1-.12*abs(i-1.6)**1.25*.6
        for sd in (-1,1):
            h=8.5*k; w=5.2*k; broken=(i==4 and sd>0) or (i==5 and sd<0)
            pts=[V(sd*w*.95,-1.2,z+.4),V(sd*w,h*.45,z),V(sd*w*.62,h*.86,z-.35),V(sd*w*.12,h,z-.8)]
            if broken: pts=pts[:2]+[V(sd*w*.86,h*.62,z-.1)]
            bone(pts,[.62*k,.52*k,.34*k,.1][:len(pts)])
    for i in range(12 if not far else 5):
        z=-7+i*(20/(12 if not far else 5)); y=8.9*(1-.012*(z+2)**2*.6); y=max(1.2,y)
        lump(M,V(0,y+.2,z-.6),.75 if not far else 1.1,lambda p,d: shade(BONE,d,p),rng,0 if far else 1,.12,squash=.85)
        if not far: bone([V(0,y+.5,z-.6),V(0,y+1.7,z-.1)],[.3,.08])
    skull=V(0,1.9,-12)
    v,f=ico(0 if far else 2); d=norm(v); P=v*V(2.3,1.7,2.6)+skull
    M.paint=(-.5,.6); M.add(P,f,d,[shade(BONE,q) for q in d],(0,0)); M.paint=(0,0)
    bone([skull+V(0,.2,-1.6),skull+V(0,-.5,-3.6),skull+V(0,-1.3,-5.4)],[1.35,.95,.45])
    for sd in (-1,1):
        lump(M,skull+V(sd*1.5,.5,-1.75),.62,lambda p,d: X("#2a2028"),rng,0 if far else 1,.05,squash=1.)
        bone([skull+V(sd*1.6,1.1,.4),skull+V(sd*3.6,3.4,.9),skull+V(sd*3.4,5.6,-1.2),skull+V(sd*2.2,6.2,-2.8)],[.75,.55,.3,.06])
        for k in range(0 if far else 6):
            p=skull+V(sd*(1.0-.09*k),-.7-.2*k,-2.6-.5*k); bone([p,p+V(sd*.1,-.8,-.1)],[.2,.03])
        bone([skull+V(sd*1.9,-.9,.6),skull+V(sd*1.7,-1.9,-2.2),skull+V(sd*.4,-1.7,-4.9)],[.55,.42,.2])
    if far: return
    for i in range(11):
        rock(M,rng,(rng.uniform(-9,9),-.3,rng.uniform(-13,13)),.5,.45,.7,tint="#c89868")
    for i in (0,2,5):
        flag(M,(5.2,3.4+i*.2,-6+i*3.5),(1,0,.3),2.2,.7,("#c85a3a","#e8a848","#4a8a90")[i%3])
        rod(M,V(5.2,-.4,-6+i*3.5),V(5.2,3.5+i*.2,-6+i*3.5),.09,.07,X(DWOOD),5)

def sd_observatory(M,rng,far):
    """a star house sunk to its eaves in the sand"""
    n=10 if far else 20; R=6.2; stone="#c89c70"
    shaft(M,(0,0,0),((-3,R+.5),(1.8,R+.2),(2.2,R+.5),(2.5,R+.4)),n,stone,cap=False,lean=(.05,0))
    for k in range(n):   # dome, with a slit broken open to the sky
        a,b=k*6.28/n,(k+1)*6.28/n
        for j in range(3 if far else 6):
            e0,e1=j/(3 if far else 6)*1.45,(j+1)/(3 if far else 6)*1.45
            if j>0 and (k in (int(n*.75),int(n*.75)-1) or (not far and k==int(n*.75)+1 and j>3)): continue
            o=lambda q,e: V(np.cos(q)*np.cos(e)*R+.12,2.4+np.sin(e)*R*.95,np.sin(q)*np.cos(e)*R)
            q=[o(a,e0),o(b,e0),o(b,e1),o(a,e1)]; out=norm(np.mean(q,0)-V(0,2.4,0))
            c="#3c7078" if (k+j)%2 else "#4a848a"; c="#8a7a50" if j==0 else c
            M.paint=(-.4,.6); flat(M,q,shade(c,out),out); M.paint=(0,0)
            if not far: flat(M,q,X("#1c2438"),-out)
            if not far and (k*7+j*5)%11==0: gem(M,np.mean(q,0)-out*.12,.09,.09,.09,4,"#c8e0ff","#ffffff",1.)
    ring(M,(.12,2.5,0),R+.15,.22,GOLD,(0,1,0),n+1,sides=3 if far else 4)
    # the great glass leaning out of the slit
    a0,a1=V(0,3.6,-1.0),V(0,9.6,-8.2)
    for t0,t1,r0,r1,c in ((0,.45,.85,.8,"#b88a3c"),(.45,.75,.95,.92,"#c89c48"),(.75,1,1.12,1.18,"#d8ac54")):
        rod(M,mix(a0,a1,t0),mix(a0,a1,t1),r0,r1,X(c),6 if far else 12,paint=(-.3,.3))
    d=norm(a1-a0); ring(M,a1,1.18,.16,"#f0d070",d,10 if far else 18); gem(M,a1,.8,.12,.12,6 if far else 10,"#3a68c8","#c8f0ff",.7)
    for x,z in ((-6.8,-2),(6.9,1.5),(4.6,-5.4),(-4.8,5.2)):
        shaft(M,(x,0,z),((-1,.65),(rng.uniform(2,4.6),.55),),6 if far else 9,stone)
        if not far: box(M,(x,rng.uniform(.3,.6),z+rng.uniform(1,1.6)),(.7,.5,.6),stone,rng.uniform(0,3),.3,.2)
    for x,z,rx,h in ((-5,-4.5,3.2,1.5),(5.8,3.8,3.6,2.1),(1,6.5,4.,1.4),(-6.5,1.5,2.6,1.8)):   # drifts
        v,f=ico(0 if far else 2); d=norm(v); M.add(v*V(rx,h,rx*.75)+V(x,-.25,z),f,d,[shade("#dcb478",q) for q in d],(0,0))
    if not far:
        planks(M,rng,(0,.1,-11),(0,1.5,-6.6),2.0,"#c89c70",.7,.14)
        box(M,(0,1.6,-6.55),(1.05,1.5,.2),"#2a2028"); box(M,(0,3.3,-6.6),(1.4,.25,.35),GOLD)
        for s in (-1,1): box(M,(s*1.25,1.6,-6.6),(.22,1.6,.35),stone); lamp(M,(s*1.9,2.4,-6.8),.25)
def orrery(M,rng,far):
    for i,(R,ax,c) in enumerate(((2.6,(0,1,.25),GOLD),(1.9,(.6,1,0),"#b88a3c"),(1.3,(0,.4,1),"#d8ac54"))):
        ring(M,(0,0,0),R,.09,c,ax,20); gem(M,V(*norm(V(1,0,.2*i)))*R*np.r_[1,0,1],.3-.05*i,.35,.35,6,("#ff9a48","#48c8ff","#c878ff")[i],"#ffffff",.8)
    gem(M,V(0,0,0),.55,.55,.55,8,"#ffb838","#fff8c8",1.)

# ================================================================= Gloomfen
def gf_lighthouse(M,rng,far):
    n=8 if far else 12; L=(.13,0)
    for x,z,rx,h in ((0,0,4.2,2.0),(2.8,1.6,1.8,1.6),(-2.6,-1.8,1.6,1.2)): rock(M,rng,(x,-.8,z),rx,rx*.85,h,far,"#6c7068",MOSS)
    rows=((.6,2.4),(4,2.1),(4.2,2.15),(8,1.8),(8.2,1.85),(12,1.5))
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        shaft(M,(0,0,0),(a,b),n,("#c8c4b4","#4a6460","#c8c4b4","#4a6460","#c8c4b4")[i],cap=False,lean=L,moss=MOSS if i==0 else None)
    top=V(.13*12,12,0)
    shaft(M,(.13*12,0,0),((12,2.2),(12.35,2.3)),n,DWOOD)
    for k in range(6):
        a=k*1.047; o=V(np.cos(a),0,np.sin(a)); rod(M,top+o*1.35+V(0,.3,0),top+o*1.35+V(0,2.5,0),.09,.09,X(IRON),4)
    cone(M,(.13*12+.05,14.8,0),2.0,2.0,n,"#3c5450",.2); rod(M,top+V(.05,4.7,0),top+V(.2,6,0),.08,.02,X(IRON),4)
    gem(M,top+V(0,1.6,0),.8,1.0,.8,6 if far else 8,"#a8f0c8","#f4fff0",1.)
    if far: return
    for k in range(10):
        a=k*.628; o=V(np.cos(a),0,np.sin(a)); p=top+o*2.15+V(0,.35,0); rod(M,p,p+V(0,.85,0),.05,.05,X(IRON),4)
        b=a+.628; rod(M,p+V(0,.85,0),top+V(np.cos(b),0,np.sin(b))*2.15+V(0,1.2,0),.04,.04,X(IRON),4)
    box(M,(.13*2.0,2.0,-2.3),(.6,1.05,.14),DWOOD)
    for y in (5.6,9.4): box(M,(.13*y,y,-np.interp(y,(4,12),(2.1,1.5))-.02),(.3,.42,.08),"#d8ffd0",glow=.7,grain=(0,0))
    for a in range(12):
        t=rng.uniform(0,6.28); y=rng.uniform(5,12); r=np.interp(y,(0,12),(2.45,1.55)); p=(.13*y+np.cos(t)*r,y,np.sin(t)*r)
        rope(M,p,(p[0]+.1,p[1]-rng.uniform(1,2.6),p[2]),0,.05,"#7a9860",3,3)
    planks(M,rng,(0,.4,-10),(0,1.2,-3.2),1.5,gap=.12)

def gf_shrine(M,rng,far):
    """a boardwalk over the mire to a little shrine"""
    for a,b in (((0,.4,-14),(1.6,.42,-8)),((1.6,.42,-8),(-.5,.45,-3)),((-.5,.45,-3),(0,.5,1))):
        planks(M,rng,a,b,2.0,step=.55 if not far else 2.6,gap=0 if far else .08)
        if not far:
            for t in (0,.5,1):
                p=mix(V(*a),V(*b),t)
                for s in (-1.05,1.05): rod(M,p+V(s,-2.5,0),p+V(s,.35,0),.11,.09,X(DWOOD),5)
    shaft(M,(0,0,2.8),((-2,3.0),(.45,2.85),(.62,2.7)),8 if far else 12,WOOD)
    for x in (-1.9,1.9):
        for z in (1.2,4.4): rod(M,V(x,-2,z),V(x,3.7,z),.2,.17,X("#a83c34"),5 if far else 8)
    for y,w,h,c in ((3.6,3.3,1.3,"#3c5450"),(5.0,2.1,1.6,"#46625c")):
        cone(M,(0,y,2.8),w,h,4,c,.45,np.pi/4)
    box(M,(0,3.55,1.15),(2.3,.14,.14),"#a83c34"); box(M,(0,1.15,3.2),(.75,.55,.55),DSTONE); box(M,(0,4.75,2.8),(.9,.35,.9),DWOOD)
    gem(M,V(0,2.35,3.2),.38,.55,.45,6,"#68d8b0","#e8fff4",.9); gem(M,V(0,7.0,2.8),.2,.5,.25,4,"#68d8b0","#e8fff4",.8)
    for s in (-1,1):
        rod(M,V(s*1.25,.4,-13.6),V(s*1.25,3.6,-13.6),.19,.16,X("#a83c34"),5 if far else 8)
    box(M,(0,3.7,-13.6),(2.1,.18,.2),"#a83c34"); box(M,(0,3.15,-13.6),(1.35,.11,.13),"#a83c34")
    for p in ((-1.9,2.7,1.0),(1.9,2.7,1.0),(-.9,2.6,-13.6),(.9,2.6,-13.6),(2.6,1.5,-8),(-1.6,1.55,-3)):
        lamp(M,p,.27,"#c8ffb0",far)
        if p[1]<2 and not far: rod(M,V(p[0],-1,p[2]),V(p[0],1.2,p[2]),.07,.06,X(DWOOD),4)
    if far: return
    for i in range(9):
        x=-1.6+i*.4; face(M,[V(x,3.45,1.15),V(x+.22,3.45,1.15),V(x+.2,2.75-.1*(i%2),1.12),V(x+.02,2.75-.1*(i%2),1.12)],V(0,0,-1),X("#f0ead8"),sway=np.array([0,0,.8,.8]),both=True)
    for i in range(26):
        x=(1 if i%2 else -1)*rng.uniform(3.4,6); z=rng.uniform(-10,6); rod(M,V(x,-.8,z),V(x+rng.uniform(-.2,.2),rng.uniform(.7,1.8),z),.045,.015,X("#8a9c54"),3,cap=False)

# ================================================================= Stormcrest
MASTS=((-8,2,13.),(0,-1,17.),(8.5,2.5,11.5))
def sc_masts(M,rng,far):
    for x,z,h in MASTS:
        rock(M,rng,(x,-.6,z),1.9,1.6,1.9,far,"#8a8e96")
        shaft(M,(x,0,z),((1,.55),(h*.6,.36),(h,.16)),5 if far else 8,IRON)
        for k,y in enumerate((h*.45,h*.66,h*.84)):
            ring(M,(x,y,z),.95-.2*k,.11 if not far else .16,"#c89448",(0,1,0),6 if far else 16,sides=3 if far else 4)
        gem(M,V(x,h+.6,z),.45,.9,.55,3 if far else 6,"#78a8ff","#f0f8ff",1.)
        if not far:
            for s in (-1,1):
                rod(M,V(x,h*.93,z),V(x+s*1.5,h*.99+.3,z),.08,.04,X(IRON),5); gem(M,V(x+s*1.55,h*.99+.55,z),.15,.3,.2,4,"#78a8ff","#f0f8ff",1.)
            for a in range(3):
                q=a*2.09+x; rope(M,(x,h*.72,z),(x+np.cos(q)*5,.1,z+np.sin(q)*5),0,.035,"#6a6c78",3,3)
    for a,b in zip(MASTS,MASTS[1:]):
        pts=rope(M,(a[0],a[2]*.84,a[1]),(b[0],b[2]*.84,b[1]),2.0,.06,"#3c3e48",6 if far else 14,3 if far else 4)
        if not far:
            for p in pts[2:-2:2]: flag(M,p,(0,0,1),1.1,.45,"#d8c050" if len(pts)%2 else "#4a68a8",3)
    if far: return
    for i in range(16):
        a=i*.393; rock(M,rng,(np.cos(a)*11,-.4,np.sin(a)*5.5),.55,.5,.9,tint="#8a8e96")
def bolts(M,rng,far):
    for a,b in zip(MASTS,MASTS[1:]):
        p=V(a[0],a[2]+.6,a[1]); q=V(b[0],b[2]+.6,b[1]); prev=p
        for i in range(1,9):
            t=i/8; c=mix(p,q,t)+(V(0,rng.uniform(-1,1),rng.uniform(-.5,.5)) if i<8 else 0)
            rod(M,prev,c,.09,.09,X("#d8ecff"),3,cap=False,glow=1.); prev=c

def sc_bridge(M,rng,far):
    """two piers of an old sky bridge; the span between them is gone"""
    st="#a8a8a4"
    def pier(x,h,broken=False):
        """courses of hewn stone on a stepped foot, drawn in towards the top; a broken one ends in a ragged crown"""
        if far: box(M,(x,h/2-2,0),(1.62,h/2+2,2.0),st,grain=(-.65,1.2)); box(M,(x,h-.2,0),(2.0,.35,2.4),"#c4c0b4"); return
        for y,w,d,hh in ((-1.6,2.75,3.1,1.5),(.35,2.35,2.75,.55)): box(M,(x,y,0),(w,hh,d),"#8f8f8c",rng.uniform(-.03,.03),rng=rng)
        y=.85; k=0; tints=("#a8a8a4","#b6b2a6","#9a9ca0","#aeaaa0")
        while y<h-.75:
            hh=min(rng.uniform(.62,.98),(h-.55-y)); q=(y-.85)/(h-.85); w=1.92-.42*q; d=2.34-.42*q; col=tints[rng.integers(4)]
            if k%2: box(M,(x+rng.uniform(-.05,.05),y+hh/2,0),(w,hh/2-.035,d),col,rng.uniform(-.02,.02),rng=rng)
            else:     # every other course is two stones, one a hand further out than its neighbour
                c=rng.uniform(-.25,.25)
                for s_ in(-1,1): hw=(w-s_*c)/2; box(M,(x+s_*(w-hw),y+hh/2,rng.uniform(-.05,.05)),(hw-.03,hh/2-.035,d+rng.uniform(-.06,.08)),tints[rng.integers(4)],rng.uniform(-.02,.02),rng=rng)
            y+=hh; k+=1
        box(M,(x,(.5+h)/2,0),(1.42,(h-.5)/2,1.84),"#6c6c70")                                  # the dark core seen in the joints
        if broken:
            for a in range(5): box(M,(x+rng.uniform(-1.0,1.0),h-.35+rng.uniform(-.1,.45),rng.uniform(-1.4,1.4)),(rng.uniform(.3,.6),rng.uniform(.3,.6),rng.uniform(.35,.7)),tints[a%4],rng.uniform(0,3),rng.uniform(-.2,.2),rng.uniform(-.2,.2),rng=rng)
        else: box(M,(x,h-.2,0),(2.05,.35,2.45),"#c4c0b4",rng=rng); box(M,(x,h-.70,0),(1.78,.18,2.16),"#9a9ca0",rng=rng)
        for i in range(7):      # moss creeps up from the foot, ivy hangs from the joints
            a=rng.uniform(0,6.28); rock(M,rng,(x+np.cos(a)*2.3,-.3,np.sin(a)*2.8),rng.uniform(.4,.8),rng.uniform(.4,.8),rng.uniform(.5,1.1),tint="#8f9296",moss=MOSS)
    def arch(cx,y,R,a0,a1,n):
        for i in range(n):
            a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; m=(a+b)/2; L=R*abs(a-b)/2+.05
            box(M,(cx+np.cos(m)*R,y+np.sin(m)*R,0),(L,.62,1.75),st if i%2 else "#bcb8ac",0,0,m+np.pi/2)
    pier(-11,12); pier(11,12); pier(-21,8.5,True)
    arch(-16,7.0,3.9,0.1,np.pi-.1,5 if far else 11)
    arch(0,6.2,9.6,np.pi*.98,np.pi*.62,3 if far else 6); arch(0,6.2,9.6,.02,np.pi*.3,2 if far else 4)
    box(M,(-15.7,12.3,0),(6.6,.4,2.0),st); box(M,(-7.6,12.3,0),(2.2,.4,2.0),st,0,0,-.04); box(M,(8.4,12.3,0),(1.4,.4,2.0),st,0,0,.07)
    for x,y,r in ((-2.6,14.2,1.0),(1.2,11.6,.8),(4.2,13.6,.6),(3.0,9.2,.45)):   # stones that never fell
        rock(M,rng,(x,y,rng.uniform(-.8,.8)),r,r*.85,r*1.1,far,"#a8a8a4")
        if not far: gem(M,V(x,y-.5,0),.16,.2,.5,4,"#88c8ff","#f0ffff",1.)
    for x in (-18,-14,-10,-6.4,8.6):
        for s in (-1,1):
            if far: continue
            box(M,(x,13.2,s*1.8),(.22,.55,.22),"#c4c0b4",rng=rng)
    for x,s in ((-11,-1),(11,-1),(-21,1)):
        rod(M,V(x,12,s*2.3),V(x,17 if x>-20 else 13,s*2.3),.12,.08,X(DWOOD),5)
        flag(M,(x,17 if x>-20 else 13,s*2.3),(1,0,.2),3.2,1.0,"#4a68a8" if x<0 else "#c85048")
    if far: return
    for i in range(12): rock(M,rng,(rng.uniform(-7,8),-.3,rng.uniform(-4,4)),rng.uniform(.5,1.3),.8,rng.uniform(.6,1.4),tint="#a8a8a4",moss=MOSS)

# ================================================================= Frostveil
def fv_icefall(M,rng,far):
    """the pool and pillars at the foot of the frozen fall (the fall itself is hung on the cliff by landmarks.gd)"""
    n=9 if far else 22
    for i in range(n):
        x=rng.uniform(-4.2,4.2); z=rng.uniform(.2,2.4); h=rng.uniform(1.5,6.5)*(1-abs(x)/7)
        shaft(M,(x,0,z),((-1,.55),(h*.45,.34),(h,.04)),4 if far else 6,"#a8dcf4",cap=False,glow=.18,grain=(0,0),turn=rng.uniform(0,3))
    v=[V(np.cos(a)*6.2*rng.uniform(.85,1.1),.1,np.sin(a)*4.4*rng.uniform(.85,1.1)-2) for a in np.arange(14)*6.28/14]
    for i in range(14): flat(M,[V(0,.12,-2),v[i],v[(i+1)%14]],[X("#d8f4ff"),X("#8ac8e8"),X("#8ac8e8")],UP,.15)
    for a in np.arange(9 if far else 16)*6.28/(9 if far else 16):
        p=(np.cos(a)*6.6,-.4,np.sin(a)*4.8-2)
        if p[2]<1.5: rock(M,rng,p,.8,.7,1.1,far,"#98a8b8","#f4faff")
    for x in (-5.4,5.2): gem(M,V(x,1.6,.4),.5,1.8,1.2,6,"#68c8ff","#e8ffff",.6)

def fv_cairns(M,rng,far):
    """a way of cairns strung with prayer flags, up to a warden's stone"""
    pts=[(-2.6,-14),(2.8,-8),(-2.8,-2),(2.6,4),(0,9.5)]
    tops=[]
    for k,(x,z) in enumerate(pts):
        y=-.4; big=k==4
        for i in range((3 if far else 7)+(1 if far and big else 2 if big else 0)):
            r=(1.25 if big else .85)*(1-i*(.1 if not far else .17)); h=r*(.75 if not far else 1.3)
            rock(M,rng,(x+rng.uniform(-.1,.1),y,z+rng.uniform(-.1,.1)),r,r*.9,h,far,"#8e98a8","#eef6ff" if i>2 else None,(rng.uniform(-.08,.08),rng.uniform(-.08,.08)),rng.uniform(0,6))
            y+=h*.82
        tops.append(V(x,y+.3,z))
        rod(M,V(x,y-.4,z),V(x,y+1.7,z),.08,.05,X(DWOOD),4)
    cols=("#3c78c8","#f0f0e8","#d84838","#48a860","#f0c038")
    for k in range(4):
        a,b=tops[k]+V(0,1.3,0),tops[k+1]+V(0,1.3,0); n=3 if far else 11
        p=rope(M,a,b,1.1,.03,"#d8c8a0",n,3); d=norm(b-a)
        for i in range(n-1):
            q0,q1=mix(p[i],p[i+1],.12),mix(p[i],p[i+1],.82); h=.75 if not far else 1.0
            face(M,[q0,q1,q1-V(0,h,0),q0-V(0,h,0)],norm(np.cross(d,UP)),X(cols[(i+k)%5]),sway=np.array([.1,.1,1.,1.]),both=True)
    rock(M,rng,(0,-.3,13),1.6,.9,5.6,far,"#7a849c","#eef6ff")
    for y in (2.2,3.2,4.0): gem(M,V(0,y,12.05),.2,.35,.35,4,"#68d8ff","#ffffff",.9)

# ================================================================= Cinderlands
def cl_forgegate(M,rng,far):
    """the gate of a forge older than the wardens"""
    ob="#3c3440"
    for s in (-1,1):
        for y,w,h in ((-1,2.3,4.5),(3.5,2.0,4.0),(7.5,1.7,3.5)):
            box(M,(s*5.6,y+h/2,0),(w,h/2,w),ob,grain=(-.7,1.4),rng=None if far else rng)
            box(M,(s*5.6,y+h,0),(w+.22,.25,w+.22),"#7a5038")
        cone(M,(s*5.6,11.2,0),2.4,2.6,4,"#2a242e",.3,np.pi/4)
        gem(M,V(s*5.6,14.4,0),.55,1.0,.7,4 if far else 6,"#ff6a20","#ffe890",1.)
        for y in (2.0,5.6,9.0): box(M,(s*5.6,y,-(2.32 if y<3 else 2.02 if y<7 else 1.72)),(.28,.9,.06),"#ff7a20",glow=.9,grain=(0,0))
    n=6 if far else 12
    for i in range(n):
        a,b=np.pi*i/n,np.pi*(i+1)/n; m=(a+b)/2
        box(M,(np.cos(m)*4.4,6.6+np.sin(m)*3.3,0),(1.9/n*3.4,.85,1.3),ob if i%2 else "#4c404c",0,0,m+np.pi/2)
    box(M,(0,10.0,-1.4),(.8,1.0,.3),"#7a5038"); gem(M,V(0,10.0,-1.85),.5,.75,.75,6,"#ff5a18","#fff0a0",1.)
    for s in (-1,1):   # doors standing half open
        yaw=s*.9; c=V(s*3.6,3.0,-1.3)
        box(M,c,(1.7,3.2,.2),"#4a3430",yaw,grain=(-.6,1.6))
        if not far:
            for y in (1.2,3.0,4.8): box(M,V(c[0],y,c[2]),(1.76,.14,.27),IRON,yaw)
    flat(M,[V(-3.3,.12,1.6),V(3.3,.12,1.6),V(1.8,.12,-7),V(-1.8,.12,-7)],[X("#ffb030"),X("#ffb030"),X("#c82c0a"),X("#c82c0a")],UP,.8) if far else None
    if far: return
    for i in range(14):
        z=-7+i*.62; box(M,(rng.uniform(-.3,.3),.04,z),(rng.uniform(.25,.7),.04,.14),"#ff8a20",rng.uniform(-.8,.8),glow=.9,grain=(0,0))
    for s in (-1,1):
        for k,z in enumerate((-4.5,-8.5)):
            shaft(M,(s*3.6,0,z),((-.5,.55),(1.1,.4),(1.35,.62)),8,ob); gem(M,V(s*3.6,1.95,z),.34,.75,.4,5,"#ff5a18","#ffe070",1.)
        rod(M,V(s*5.6,8.0,-1.9),V(s*3.0,9.2,-1.9),.11,.11,X(IRON),5); flag(M,(s*4.2,8.5,-1.95),(s*.2,0,-1),.2,2.4,"#a83420",1,False)
        for i in range(5): box(M,(s*(4.4-i*.2),7.9-i*.34,-1.9),(.07,.18,.07),IRON,i*.8)
    for i in range(10): rock(M,rng,(rng.choice([-1,1])*rng.uniform(8,10),-.4,rng.uniform(-6,4)),.9,.8,1.4,tint="#4c4048")

def cl_arch(M,rng,far):
    """an arch of black glass"""
    n=9 if far else 17; pts=[]
    for i in range(n):
        t=i/(n-1); a=np.pi*(1-t)
        pts.append(V(np.cos(a)*7.5*(1+.05*np.sin(t*9)),np.sin(a)**.8*11.5-1.0*(abs(np.cos(a))**4),np.sin(t*7)*.5))
    rads=[1.9*(1-.62*np.sin(np.pi*i/(n-1)))*(1+rng.uniform(-.14,.14)) for i in range(n)]
    M.paint=(0,0)
    for i in range(n-1):
        a,b=pts[i],pts[i+1]; d=norm(b-a); u=norm(np.cross(d,V(0,0,1))); v=np.cross(d,u)
        ra=lambda p,r,k: p+(u*np.cos(k*1.047+i*.0)+v*np.sin(k*1.047))*r
        for k in range(6):
            q=[ra(a,rads[i],k),ra(a,rads[i],k+1),ra(b,rads[i+1],k+1),ra(b,rads[i+1],k)]; out=np.mean(q,0)-(a+b)/2
            tone=["#181222","#2c2240","#4c3c6c","#201830","#382c54","#14101c"][(k+i)%6]
            flat(M,q,[X(tone),X(tone)*1.1,X(tone)*1.5,X(tone)],out,.08)
    for s in (-1,1):
        for k in range(3 if far else 7):
            o=V(s*7.5+rng.uniform(-2.2,2.2),-.6,rng.uniform(-2.2,2.2)); tip=o+V(rng.uniform(-.8,.8),rng.uniform(1.6,4.5),rng.uniform(-.8,.8))
            gem(M,mix(o,tip,.45),rng.uniform(.4,.8),np.linalg.norm(tip-o)*.55,np.linalg.norm(tip-o)*.45,4 if far else 5,"#1c1430","#8a78c0",.12,rng.uniform(0,3))
    gem(M,V(0,6.6,0),.9,1.6,1.3,6,"#ff5a18","#ffd880",1.)
    for k in range(0 if far else 6):
        a=k*1.05; gem(M,V(np.cos(a)*1.9,6.6+np.sin(a)*1.9,0),.2,.4,.3,4,"#ff7a20","#ffe890",1.)
    for r in (2.4,3.6): ring(M,(0,.14,0),r,.09,"#ff7a20",(0,1,0),10 if far else 28,glow=.9)

# ================================================================= Sunken Coast
def sk_wreck(M,rng,far):
    """a ship on her side in the shallows"""
    n=7 if far else 13; R=rot(.0,0,.32); at=V(0,.6,0)
    def hull(t,u):   # t along -1..1, u from port rail (0) over the keel to starboard rail (1)
        w=3.6*np.sqrt(max(0,1-abs(t)**2.6))+.12; a=np.pi*(1+u); sheer=1.2*t*t
        return at+R@V(np.cos(a)*w,2.9+np.sin(a)*(2.9+0*w)*(1-.25*t*t)+sheer*(1-np.sin(np.pi*u)*.4),t*9.5)
    m=8 if far else 14
    for i in range(n-1):
        t0,t1=i/(n-1)*2-1,(i+1)/(n-1)*2-1
        for j in range(m):
            u0,u1=j/m,(j+1)/m
            if not far and ((i in (6,7,8) and j in (9,10,11)) or (i==3 and j==11)): continue   # stove in
            q=[hull(t0,u0),hull(t0,u1),hull(t1,u1),hull(t1,u0)]; out=np.mean(q,0)-(at+R@V(0,2.9,(t0+t1)/2*9.5))
            col="#4a3428" if .3<(u0+u1)/2<.7 else ("#8a6040" if j%2 else "#7a5438")
            if j in (0,m-1): col="#3c7a78"
            M.paint=(-.6,.25); flat(M,q,shade(col,norm(out)),out); M.paint=(0,0)
            if not far: flat(M,q,X("#3c2a20"),-out)
    for u in (0,1): 
        for i in range(n-1): rod(M,hull(i/(n-1)*2-1,u),hull((i+1)/(n-1)*2-1,u),.18,.18,X("#d8c8a0"),4)
    if not far:
        for t in np.linspace(-.7,.7,7):
            for k in range(8): rod(M,hull(t,k/8),hull(t,(k+1)/8),.14,.14,X(DWOOD),4)
    for i in range(3 if far else 9):
        t=-.8+i*(1.6/(2 if far else 8)); rod(M,hull(t,.02),hull(t,.98),.13,.13,X(DWOOD),4)
    for z,h,lean,full in ((-3.2,11,.38,True),(3.8,6.5,.55,False)):
        foot=at+R@V(0,1.0,z); top=foot+norm(V(-lean,1,0))*h
        rod(M,foot,top,.34,.18,X(WOOD),5 if far else 9)
        if full:
            yard=mix(foot,top,.78); e=V(0,0,1)
            rod(M,yard-e*3.6,yard+e*3.6,.13,.1,X(WOOD),5)
            for i in range(6):   # a torn sail
                z0,z1=-3.3+i*1.1,-3.3+(i+1)*1.1; l0,l1=[rng.uniform(2.4,4.6) for _ in range(2)]
                face(M,[yard+e*z0,yard+e*z1,yard+e*z1-V(.5,l1,0),yard+e*z0-V(.5,l0,0)],V(-1,0,0),X("#e8dcc0")*(1 if i%2 else .9),paint=(-.3,.5),sway=np.array([0,0,.9,.9]),both=True)
            flag(M,top,(0,0,1),2.6,.9,"#c84838")
            for s in (-1,1): rope(M,top,at+R@V(s*3.3,3.3,z+s*2.5),.2,.04,"#8a7858",4,3)
    bow=at+R@V(0,4.1,-9.6); rod(M,bow,bow+V(0,1.4,-3.4),.24,.1,X(WOOD),6); gem(M,bow+V(0,1.5,-3.6),.35,.5,.5,5,"#d8a038","#fff0b0",.3)
    if far: return
    for i in range(9):
        x,z=rng.uniform(-9,9),rng.uniform(-11,11)
        if abs(x)<4.5 and abs(z)<9: continue
        if i%2: shaft(M,(x,-.1,z),((0,.45),(.5,.56),(1.0,.45)),9,WOOD,lean=(.3,.1))
        else: box(M,(x,.25,z),(.55,.45,.55),WOOD,rng.uniform(0,3),.2,.15)
    for i in range(5): planks(M,rng,(-7+i*.5,.12,-5+i*2.4),(-5.4+i*.4,.14,-4+i*2.5),1.0,"#7a5c40")
    tufts(M,rng,[(2.6,1.0,z) for z in (-6,-2,2,6)],"#3c8a70",.6)

def sk_beacon(M,rng,far):
    """a beacon on a sea stack (origin at the water's surface)"""
    for x,z,rx,h,y in ((0,0,5.0,4.5,-4),(0,0,3.6,4.5,0),(.3,-.1,3.0,4.0,4.0),(0,.2,3.5,3.0,7.6),(4.8,2.6,2.0,6,-4),(-4.4,-3,1.4,5,-4)):
        rock(M,rng,(x,y,z),rx,rx*.85,h,far,"#b0a890",MOSS if y>6 else None)
    y=10.4; st="#e0d8c4"
    shaft(M,(0,0,0),((y-.3,2.2),(y+.6,2.0),(y+6,1.45)),6 if far else 10,st)
    for k,h in enumerate((2.2,4.2)): shaft(M,(0,0,0),((y+h,np.interp(h,(.6,6),(2.0,1.45))+.06),(y+h+.8,np.interp(h+.8,(.6,6),(2.0,1.45))+.06)),6 if far else 10,"#c85040",cap=False)
    shaft(M,(0,0,0),((y+6,2.1),(y+6.35,2.15)),8,DWOOD)
    for k in range(4):
        a=k*1.571+.78; rod(M,V(np.cos(a)*1.4,y+6.3,np.sin(a)*1.4),V(np.cos(a)*1.4,y+8.3,np.sin(a)*1.4),.13,.13,X(IRON),4)
    gem(M,V(0,y+7.2,0),.85,.95,.85,6,"#ffc040","#fffbe0",1.)
    cone(M,(0,y+8.4,0),2.1,1.9,6 if far else 10,"#c85040",.2)
    flag(M,(0,y+11.6,0),(1,0,.3),2.6,.8,"#3c78a8"); rod(M,V(0,y+10,0),V(0,y+11.7,0),.09,.05,X(IRON),4)
    if far: return
    box(M,(0,y+1.3,-1.95),(.55,.95,.14),DWOOD)
    for k in range(12):
        a=k*.524; p=V(np.cos(a)*2.05,y+6.35,np.sin(a)*2.05); rod(M,p,p+V(0,.8,0),.05,.05,X(IRON),4)
        rod(M,p+V(0,.8,0),V(np.cos(a+.524)*2.05,y+7.15,np.sin(a+.524)*2.05),.04,.04,X(IRON),4)
    for i in range(16):
        t=i/15; a=-1.6+t*3.4; r=4.4-1.6*t
        box(M,(np.cos(a-1.57)*r,.4+t*9.6,np.sin(a-1.57)*r),(.65,.12,.45),WOOD,-a)
def beam(M,rng,far):
    for s in (-1,1):
        for r,l,c in ((.16,9,"#fff0b0"),(.3,5,"#ffd860")):
            rod(M,V(s*1.0,0,0),V(s*l,0,0),r*.6,r*.1,X(c),4,cap=False,glow=1.)

# ================================================================= Hollow Deep
def hd_organ(M,rng,far):
    """pipes of living crystal that hum in the dark"""
    n=7 if far else 13
    for i in range(n):
        t=i/(n-1)*2-1; x=t*7; z=2.2*t*t-.5; h=3.2+9.5*(1-abs(t))**1.1+rng.uniform(-.5,.5)*(0 if i==n//2 else 1); r=.5 if far else .42
        if far: r=.7
        c0,c1=("#3a2a9a","#7ae8ff") if i%2 else ("#6a2aa8","#f0a8ff")
        rows=[V(0,0,0)]
        a=np.arange(6)*1.047+.3
        ring_=lambda y,k: np.array([V(x+np.cos(q)*r*k,y,z+np.sin(q)*r*k) for q in a])
        cf=lambda p,nn,h=h,c0=c0,c1=c1: mix(X(c0),X(c1),np.clip(p[1]/h,0,1))*(1.1 if nn[0]*.7-nn[2]>0 else .82)
        prism_ring(M,[ring_(-1,1.15),ring_(h*.55,1.0),ring_(h,.92)],cf,cap=False,glow=.75)
        top=ring_(h,.92); tip=V(x,h+r*1.8,z)
        for k in range(6): flat(M,[top[k],top[(k+1)%6],tip],[X(c1),X(c1),X("#ffffff")],(top[k]+top[(k+1)%6])/2-V(x,h,z),1.)
        if not far:
            ring(M,(x,1.5,z),r*1.12,.1,GOLD,(0,1,0),9); ring(M,(x,h*.72,z),r*1.05,.07,GOLD,(0,1,0),9)
            box(M,(x,2.3+.2*(i%2),z-r*.98),(.16,.34,.05),"#e8f8ff",glow=1.,grain=(0,0))
    for k,(w,d,y) in enumerate(((8.6,3.4,.15),(7.4,2.6,.45))):
        v=[V(np.cos(a)*w,y,np.sin(a)*d+.6) for a in np.linspace(0,6.28,11)[:-1]]
        for i in range(10):
            a,b=v[i],v[(i+1)%10]; flat(M,[V(0,y,.6),a,b],X("#5c547c")*(1+.1*k),UP); flat(M,[a,b,b-V(0,1.2,0),a-V(0,1.2,0)],X("#3c3658"),(a+b)/2)
    ring(M,(0,.5,-2.4),1.6,.08,"#7ae8ff",(0,1,0),10 if far else 24,glow=.9)
    for x in (-8.5,8.5,-6,6):
        for k in range(2 if far else 5):
            o=V(x+rng.uniform(-1.4,1.4),-.3,rng.uniform(-1,3)); gem(M,o+V(0,.8,0),rng.uniform(.25,.5),rng.uniform(.8,2.2),.9,4 if far else 5,"#3a3ab0","#90f0ff",.6,k)
def shards(M,rng,far):
    for i in range(9):
        a=i*.698; gem(M,V(np.cos(a)*5.5,np.sin(i*2.1)*.8,np.sin(a)*1.6),.22+.1*(i%3),.6,.45,5,("#6a2aa8","#2a6ab8")[i%2],"#d8ffff",.9,a)

def hd_stair(M,rng,far):
    """a stair winding up a pillar of the old dark"""
    st="#6c6488"
    for y,r,h in ((-1,4.2,7),(5.2,3.4,6.5),(11,3.0,6),(16.4,2.4,4)):
        rock(M,rng,(0,y,0),r,r*.9,h,far,"#7c74a0",None,(rng.uniform(-.1,.1),rng.uniform(-.1,.1)),y)
    n=12 if far else 54
    for i in range(n):
        t=i/n; a=t*4.4*np.pi-1.9; r=4.9-1.9*t; y=.15+t*19.5; o=V(np.cos(a),0,np.sin(a))
        box(M,o*r+V(0,y,0),(1.0,.16,.42 if not far else 1.0),st if i%2 else "#847ca0",-a)
        if not far:
            limbc(M,[o*(r-1.5)+V(0,y-1.2,0),o*(r+.5)+V(0,y-.2,0)],[.22,.16],DSTONE,4)
            if i%3==0: rod(M,o*(r+.95)+V(0,y,0),o*(r+.95)+V(0,y+1.1,0),.08,.07,X(st),4)
            if i%9==4: lamp(M,o*(r+.95)+V(0,y+1.5,0),.24,"#8af0ff")
        elif i%3==0: lamp(M,o*(r+.95)+V(0,y+1.5,0),.4,"#8af0ff",True,False)
    shaft(M,(0,0,0),((20,2.6),(20.6,3.0),(20.9,2.9)),8 if far else 12,st)
    for k in range(6):
        a=k*1.047; shaft(M,(np.cos(a)*2.3,0,np.sin(a)*2.3),((20.8,.3),(23.6,.24)),5,"#a8a0c0")
    cone(M,(0,23.5,0),3.3,2.4,8 if far else 12,"#4a3a78",.2); gem(M,V(0,22.0,0),.8,1.1,.9,6,"#70d8ff","#ffffff",1.)
    if far: return
    for i in range(14):
        a=i*.45; gem(M,V(np.cos(a)*6.4,.5,np.sin(a)*6.4),rng.uniform(.2,.45),rng.uniform(.6,1.8),.7,5,"#4a2a9a","#c890ff",.55,a)
    for k in range(14):
        a=rng.uniform(0,6.28); y=rng.uniform(8,18); r=np.interp(y,(5,19),(3.4,2.3))
        rope(M,(np.cos(a)*r,y,np.sin(a)*r),(np.cos(a)*(r+.1),y-rng.uniform(1.5,3.5),np.sin(a)*(r+.1)),0,.05,"#68c8a0",3,3)

BUILD={f.__name__:f for f in (vale_windmill,vale_hand,ww_fallen,ww_lanterntree,ml_belltower,ml_jetty,sd_ribs,sd_observatory,gf_lighthouse,gf_shrine,
    sc_masts,sc_bridge,fv_icefall,fv_cairns,cl_forgegate,cl_arch,sk_wreck,sk_beacon,hd_organ,hd_stair)}
PARTS={"mill_sails":mill_sails,"bell":bell,"orrery":orrery,"bolts":bolts,"beam":beam,"shards":shards}
