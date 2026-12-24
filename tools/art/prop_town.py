"""The new places: Lanternford's timber houses, hall, stalls and lamps, the camp and gate pieces, and the
first cave and ruins. Built with the village helpers. Fronts face -Z."""
from contextlib import contextmanager
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
import prop_rocks as _RK
from prop_village import *
X=hexc

HONEY=(X("#744627"),X("#b07a40")); DHONEY=X("#63391f"); CREAM=X("#efe0bc")
MGREEN=(X("#45603a"),X("#769452")); TEAL=(X("#1f5258"),X("#3c7c7c")); PLUM=X("#80476c"); OCHRE=X("#d29a3a"); CORAL=X("#e8765a"); TEALC=X("#3f8a86")
BRASS=(X("#9a7430"),X("#dcb45a")); CHAR=(X("#1f191c"),X("#4a3f40")); EARTH=(X("#5a3f2c"),X("#8a6844")); CANVAS=(X("#d8b078"),X("#efdcae"))
ROCK=(X("#66645f"),X("#a39d8f")); PAPER=X("#efe4c4"); INK=X("#3a2c2a"); ROPE=X("#c8b082")
NF=V(0,0,-1)

@contextmanager
def turned(M,yaw,at=(0,0,0)):
    """whatever is built inside is turned about Y and then moved"""
    k=len(M.v); yield
    R=rot(yaw); t=V(*at)
    for i in range(k,len(M.v)): M.v[i]=M.v[i]@R.T+t; M.n[i]=M.n[i]@R.T

# ---------------- shared pieces
def slope(M,rng,pt,cols,rows,sw,moss=.22,under=True,lip=True):
    """one shingled roof face. pt(u,v): u along the eave, v from ridge (0) to eave (1)"""
    def nrm(u,v):
        a,b=min(max(u,.02),.98),min(max(v,.02),.98)
        n=norm(np.cross(pt(a+.02,b)-pt(a-.02,b),pt(a,b+.02)-pt(a,b-.02)))
        return n if n[1]>0 else -n
    L=sum(np.linalg.norm(pt((i+1)/8,1)-pt(i/8,1)) for i in range(8)); cnt=max(2,int(round(L/sw))); w=1/cnt
    for r in range(rows):
        v0,v1=max(0,r/rows-.04),min(1.04,(r+1.12)/rows); u=-w*.5 if r%2 else 0.
        while u<1-.01:
            a,b=max(u,0),min(u+w*rng.uniform(.9,1.1),1); u=b if b>a else u+w
            if 1-u<w*.35: b=u=1.
            if b-a<w*.2: continue
            c=mix(cols[0],cols[1],rng.random())
            if rng.random()<(moss*1.4 if r>rows*.55 else moss*.4): c=mix(c,mix(*MOSS,rng.random()*.6),rng.uniform(.35,.7))
            j=rng.uniform(-.012,.02); n=nrm((a+b)/2,(v0+v1)/2); g=-.003/L
            q=[pt(a+g,v0)+n*.025,pt(b-g,v0)+n*.025,pt(b-g,v1+j)+n*.10,pt(a+g,v1+j)+n*.10]
            face(M,q,n,[c*.8,c*.8,c*1.1,c*1.1],(-.5,.3))
            if lip==True or (lip and r==rows-1): face(M,[q[3],q[2],pt(b-g,v1+j)-n*.01,pt(a+g,v1+j)-n*.01],norm(pt(a,min(v1,1))-pt(a,min(v1,1)-.1)),c*.58,(-.4,.3))
    if under:
        nu,nv=6,3
        for i in range(nu):
            for j in range(nv):
                q=[pt(i/nu,j/nv),pt((i+1)/nu,j/nv),pt((i+1)/nu,(j+1)/nv),pt(i/nu,(j+1)/nv)]
                n=nrm((i+.5)/nu,(j+.5)/nv); face(M,[p-n*.06 for p in q],-n,np.asarray(cols[0])*.52,(-.5,.3))

def gable_roof(M,rng,cols,hx,hz,eave,ridge,sag=.16,dip=.16,sw=.42,rows=9,wood=None,kick=.08,back=None,bh=None,lip=True):
    """ridge along X, sagging; `back`/`bh` give the +Z face its own reach and eave. Returns pt(x,v,side)"""
    wood=DHONEY if wood is None else wood; back=hz if back is None else back; bh=eave if bh is None else bh
    def pt(x,v,side):
        k=1-(x/hx)**2; reach=hz if side<0 else back; e=eave if side<0 else bh
        yr=ridge-sag*k; ye=e-.04*k+kick*(x/hx)**6
        return V(x,yr+(ye-yr)*v-dip*np.sin(np.pi*v),side*reach*v)
    for side in (-1,1):
        slope(M,rng,lambda u,v: pt(-hx+2*hx*u,v,side),cols,rows,sw,lip=lip)
        for x in (-hx,hx): beam(M,[pt(x*1.01,t,side)+V(0,.07,0) for t in np.linspace(0,1.04,5)],.2,wood,rng)
        beam(M,[pt(x,1.02,side)+V(0,-.03,0) for x in np.linspace(-hx,hx,5)],.11,wood,rng)
    beam(M,[pt(x,0,1)+V(0,.1,0) for x in np.linspace(-hx-.06,hx+.06,8)],.23,np.asarray(cols[0])*.75,rng)
    return pt

def storey(M,rng,x0,x1,z0,z1,y0,y1,col,timber,studs=((),(),(),()),braces=(True,True,True,True),sides=(0,1,2,3),res=4):
    """plaster box with its timber skeleton. studs: fractions per wall (front, back, -x, +x)"""
    W=((V(x0,y0,z0),V(x1-x0,0,0),NF),(V(x1,y0,z1),V(x0-x1,0,0),V(0,0,1)),(V(x0,y0,z1),V(0,0,z0-z1),V(-1,0,0)),(V(x1,y0,z0),V(0,0,z1-z0),V(1,0,0)))
    h=y1-y0
    for k in sides:
        o,u,n=W[k]; L=np.linalg.norm(u); j=lambda: rng.uniform(-.025,.025)
        wall_panel(M,o,u,(0,h,0),n,max(3,int(L*1.3)),res,col,rng,.035)
        for y,th in ((.07,.17),(h-.02,.2)):
            beam(M,[o+V(0,y+j(),0)+n*.05-u*.015,o+u*.5+V(0,y+j()-.015,0)+n*.06,o+u*1.015+V(0,y+j(),0)+n*.05],th,timber,rng)
        for s in studs[k]:
            beam(M,[o+u*s+n*.045,o+u*(s+j()/L)+V(0,h*.5,0)+n*.06,o+u*s+V(0,h,0)+n*.045],.14,timber,rng)
        if braces[k]:
            for s,d in ((0,1),(1,-1)):
                a=.62/L
                beam(M,[o+u*s+V(0,h*.55,0)+n*.05,o+u*(s+d*a*.35)+V(0,h*.24,0)+n*.06,o+u*(s+d*a)+V(0,.1,0)+n*.05],.12,timber,rng)
    for x in (x0,x1):
        for z in (z0,z1): beam(M,[V(x,y0-.05,z),V(x+rng.uniform(-.03,.03),(y0+y1)/2,z),V(x,y1+.06,z)],.25,timber,rng)

def gable_fill(M,rng,x,sgn,z0,z1,y1,roofy,col,timber):
    """plaster that follows the curve of a roof, for a ridge along X"""
    H_=roofy(0)-y1; zm=(z0+z1)/2
    wall_panel(M,(x,y1,z0),(0,0,z1-z0),(0,H_,0),(sgn,0,0),10,3,col,rng,.0,top=lambda t: max((roofy(z0+(z1-z0)*t)-y1)/H_,.02))
    beam(M,[V(x+sgn*.05,y1,zm),V(x+sgn*.06,y1+H_/2,zm+.02),V(x+sgn*.05,y1+H_-.1,zm)],.13,timber,rng)
    for k in (.25,.75):
        z=z0+(z1-z0)*k; beam(M,[V(x+sgn*.05,y1,z),V(x+sgn*.05,roofy(z)-.06,z)],.12,timber,rng)
    beam(M,[V(x+sgn*.04,y1+.02,z0),V(x+sgn*.05,y1,zm),V(x+sgn*.04,y1+.02,z1)],.14,timber,rng)

def gable_end(M,rng,x,sgn,z0,z1,y1,apex,col,timber,posts=True):
    """the triangle of plaster under a roof whose ridge runs along X"""
    zm=(z0+z1)/2; hz=(z1-z0)/2
    wall_panel(M,(x,y1,z0),(0,0,z1-z0),(0,apex-y1,0),(sgn,0,0),10,4,col,rng,.02,top=lambda t: max(1-abs(2*t-1),.02))
    for k in (-1,1): beam(M,[V(x+sgn*.05,y1,zm+k*hz),V(x+sgn*.06,(y1+apex)/2-.05,zm+k*hz*.5),V(x+sgn*.05,apex-.06,zm)],.17,timber,rng)
    if posts:
        beam(M,[V(x+sgn*.05,y1,zm),V(x+sgn*.06,(y1+apex)/2,zm+.02),V(x+sgn*.05,apex-.2,zm)],.13,timber,rng)
        for k in (-1,1): beam(M,[V(x+sgn*.05,y1,zm+k*hz*.55),V(x+sgn*.05,y1+(apex-y1)*.42,zm+k*hz*.52)],.12,timber,rng)

def rose(M,rng,c,r,n=NF,cols=("#f08a5a","#ffd46a","#7ac0b0","#c87ab0"),k=8,glow=.45):
    """a round window of coloured panes in a timber ring"""
    c=V(*c); n=V(*n); t=np.cross(V(0,1,0),n)
    at=lambda a,rr,d: c+(t*np.cos(a)+V(0,1,0)*np.sin(a))*rr+n*d
    for i in range(k):
        a,b=2*np.pi*i/k,2*np.pi*(i+1)/k; col=X(cols[i%len(cols)])
        face(M,[at(a,r*.42,.05),at(a,r,.05),at((a+b)/2,r*1.02,.05),at(b,r,.05),at(b,r*.42,.05)],n,col,glow=glow)
        face(M,[c+n*.06,at(a,r*.42,.06),at(b,r*.42,.06)],n,X("#ffe6a0"),glow=glow+.1)
        beam(M,[at(a,0,.08),at(a,r,.08)],.045,DHONEY,rng)
    for i in range(12):
        a,b=2*np.pi*i/12,2*np.pi*(i+1)/12+.02
        beam(M,[at(a,r+.07,.09),at(b,r+.07,.09)],.15,HONEY[0],rng)
        if i%2==0: beam(M,[at(a,r*.42,.085),at(a+np.pi/3,r*.42,.085)],.035,DHONEY,rng)
    obox(M,c+n*.1,(.06,.06,.06),BRASS[1],roll=.785,glow=.2,paint=(0,0))

def arm_lantern(M,rng,wall,reach,s=.95,n=NF):
    """a lantern on an iron arm from a wall point"""
    w=V(*wall); n=V(*n); e=w+n*reach
    beam(M,[w,e+V(0,.04,0)],.05,IRON[0],rng); beam(M,[w+V(0,-.32,0),w+n*reach*.45+V(0,-.18,0),w+n*reach*.8],.035,IRON[0],rng)
    lantern(M,e+V(0,-.32*s,0),s)

def sign(M,rng,wall,emblem,n=NF):
    """a hanging shop sign on a bracket"""
    w=V(*wall); n=V(*n); t=np.cross(V(0,1,0),n)
    beam(M,[w,w+n*.5+V(0,.04,0),w+n*.98],.075,DHONEY,rng); beam(M,[w+V(0,-.45,0),w+n*.3+V(0,-.28,0),w+n*.65],.05,IRON[0],rng)
    c=w+n*.62+V(0,-.5,0)
    for d in (-.24,.24): rod(M,c+n*d+V(0,.47,0),c+n*d+V(0,.2,0),.012,.012,IRON[0],3,cap=False)
    yaw=np.arctan2(n[0],n[2])
    obox(M,c,(.035,.24,.33),HONEY[1],yaw=yaw,paint=(-.6,.3))
    for y in (-.25,.25): obox(M,c+V(0,y,0),(.05,.03,.36),DHONEY,yaw=yaw)
    for side in (-1,1):
        o=c+t*side*.042
        face(M,[o+n*np.cos(a)*.15+V(0,np.sin(a)*.15,0) for a in np.arange(10)*.628],t*side,X(emblem),glow=.08)
        face(M,[o+t*side*.004+n*a+V(0,b,0) for a,b in ((-.09,-.03),(0,.1),(.09,-.03),(0,-.09))],t*side,PAPER)

def carved_bracket(M,rng,x,y,z,out,h=.55):
    """a curved brace with a little carved knob, holding what juts out towards -Z"""
    beam(M,[V(x,y-h,z),V(x,y-h*.55,z-out*.15),V(x,y-h*.18,z-out*.55),V(x,y-.02,z-out)],.15,HONEY[0],rng)
    lump(M,(x,y-h-.04,z-.05),.1,lambda p,d: HONEY[1]*(.9+.2*d[1]),rng,0,.08)
    lump(M,(x,y-.12,z-out-.02),.085,lambda p,d: HONEY[1]*(.9+.2*d[1]),rng,0,.08)

def plinth(M,rng,x0,x1,z0,z1,h,door=None):
    """the stone foot of a house"""
    with turned(M,0,((x0+x1)/2,0,(z0+z1)/2)):
        footing(M,rng,(x1-x0)/2+.08,(z1-z0)/2+.08,h,.55)

def tufts(M,rng,pts,n=5):
    for p in pts: blades_(M,rng,p,n)
def blades_(M,rng,p,n=5):
    for i in range(n):
        a=rng.uniform(0,6.3); o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); b=np.asarray(p,float)+o*rng.uniform(0,.14); l=rng.uniform(.18,.34)
        face(M,[b-s*.028,b+s*.028,b+o*l*.4+V(0,l,0)],norm(V(o[0]*.3,1,o[2]*.3)),[X("#4b6831"),X("#4b6831"),X("#8fb04c")],both=True,sway=[0,0,.4])

def pot_(M,rng,at,s,flower):
    at=V(*at)
    rod(M,at,at+V(0,.3,0)*s,.13*s,.2*s,X("#b4643c"),8,(-.4,1.)); rod(M,at+V(0,.28,0)*s,at+V(0,.35,0)*s,.23*s,.23*s,X("#c87a4a"),8,(-.3,1.))
    leaves(M,at+V(0,.44,0)*s,.34*s,rng,IVY,5,.07*s,(0,.6,-1),.2,flat=1.)
    for i in range(6): a=i*2.4; bloom(M,at+V(np.cos(a)*.15*(i/6),.52+.12*(1-i/6),np.sin(a)*.15*(i/6))*s,.055*s,flower,(np.cos(a)*.5,1,np.sin(a)*.5-.3))

def fruit(M,rng,p,r,c0,c1): lump(M,p,r,lambda q,d: mix(X(c0),X(c1),d[1]*.5+.5),rng,0,.07)

# ---------------- Lanternford houses
def house_d(M,rng):   # tall and narrow, jettied, front gable
    hx,hz,y0,ym,y1,J=2.2,2.1,.5,2.78,5.08,.45
    plinth(M,rng,-hx,hx,-hz,hz,y0)
    storey(M,rng,-hx,hx,-hz,hz,y0,ym,CREAM*V(.97,.95,.9),DHONEY,studs=((.3,.7),(.5,),(.5,),(.5,)),braces=(False,True,True,True),res=3)
    storey(M,rng,-hx,hx,-hz-J,hz,ym,y1,CREAM,HONEY[0],studs=((.29,.71),(.33,.67),(.36,.7),(.36,.7)),res=3)
    for x in np.linspace(-hx,hx,6): beam(M,[V(x,ym-.08,-hz+.1),V(x,ym-.09,-hz-J-.12)],.15,DHONEY,rng)
    obox(M,(0,ym-.04,-hz-J/2),(hx,.05,J/2),DHONEY*.8,paint=(-.6,.2))
    beam(M,[V(-hx-.1,ym+.02,-hz-J-.03),V(0,ym-.01,-hz-J-.05),V(hx+.1,ym+.02,-hz-J-.03)],.24,HONEY[1],rng)
    for x in (-hx+.05,-.82,.82,hx-.05): carved_bracket(M,rng,x,ym-.1,-hz,J)
    for i in range(9):   # a carved dentil row on the jetty beam
        obox(M,(-hx+.2+i*(2*hx-.4)/8,ym+.02,-hz-J-.17),(.06,.05,.03),PLUM if i%2 else OCHRE,paint=(0,0))
    # roof with its gable to the front
    zc=-J/2; half=hz+J/2
    with turned(M,np.pi/2,(0,0,zc)):
        gable_roof(M,rng,MGREEN,half+.34,hx+.45,4.8,7.42,sag=.1,dip=.2,sw=.49,rows=9)
    zf=-hz-J
    for s,z in ((-1,zf),(1,hz)):
        with turned(M,np.pi/2 if s<0 else -np.pi/2):   # +x of the builder turns to -z or +z
            gable_end(M,rng,-zf if s<0 else hz,1,-hx,hx,y1,7.15,CREAM*1.02,HONEY[0],posts=s>0)
    rose(M,rng,(0,5.75,zf-.02),.46)
    beam(M,[V(-1.2,5.2,zf-.06),V(0,5.18,zf-.08),V(1.2,5.2,zf-.06)],.11,HONEY[0],rng)
    for x in (-1,1): beam(M,[V(x*.62,y1,zf-.06),V(x*.64,5.62,zf-.06),V(x*.3,6.5,zf-.06)],.11,HONEY[0],rng)
    beam(M,[V(0,7.0,zf-.36),V(0,7.45,zf-.42),V(0,7.8,zf-.3)],.14,DHONEY,rng); lump(M,(0,7.86,zf-.3),.12,lambda p,d: BRASS[1]*(.9+.2*d[1]),rng,0,.05)
    door(M,rng,(-.0,y0-.1,-hz-.02),.54,1.95,X("#7c4a6a"))
    for x in (-1.45,1.45): window(M,rng,(x,1.66,-hz-.04),.34,.44,TEALC,flowers=False,shutters=False)
    for x in (-1.1,1.1): window(M,rng,(x,3.85,zf-.04),.34,.48,PLUM,flowers=True,shutters=True)
    for s in (-1,1):
        window(M,rng,(s*(hx+.04),3.85,-.55),.32,.42,PLUM,flowers=s<0,normal=V(s,0,0))
        window(M,rng,(s*(hx+.04),1.7,.55),.32,.4,TEALC,flowers=False,normal=V(s,0,0),shutters=s>0)
    window(M,rng,(.0,3.85,hz+.04),.4,.44,PLUM,flowers=False,normal=V(0,0,1))
    window(M,rng,(.9,1.66,hz+.04),.34,.4,TEALC,flowers=False,normal=V(0,0,1))
    chimney(M,rng,1.35,.9,5.0,7.45,.3)
    arm_lantern(M,rng,(.84,2.34,-hz-.02),.42)
    sign(M,rng,(-hx+.12,2.55,-hz-J),"#d29a3a")
    ivy(M,rng,[V(hx-.05,.45,-hz-.13),V(hx-.25,1.3,-hz-.14),V(hx,2.0,-hz-.13),V(hx-.3,2.4,-hz-.2)],34,.4)
    pot_(M,rng,(-1.5,0,-hz-.45),1.0,"#f26a7a"); pot_(M,rng,(-1.02,0,-hz-.5),.7,"#ffd24a")
    barrel_(M,rng,(1.55,0,-hz-.42),.8)
    tufts(M,rng,[(-2.3,0,-2.2),(2.35,0,-1.2),(-2.35,0,1.4),(2.3,0,1.9)])

def barrel_(M,rng,at,s=1.):
    at=V(*at); n=10; prof=((0,.27),(.45,.355),(.9,.27))
    for i in range(n):
        a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; tone=mix(*WOOD,rng.uniform(.25,.95))
        for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
            q=[at+V(np.cos(q_)*r_,y_,np.sin(q_)*r_)*s for q_,r_,y_ in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))]
            face(M,q,norm(V(np.cos((a+b)/2),0,np.sin((a+b)/2))),tone,(-.5,.2))
        for y in (.16,.7):
            r=.325; face(M,[at+V(np.cos(q_)*r,y_,np.sin(q_)*r)*s for q_,y_ in ((a,y),(b,y),(b,y+.07),(a,y+.07))],norm(V(np.cos((a+b)/2),0,np.sin((a+b)/2))),IRON[1])
    face(M,[at+V(np.cos(a)*.245,.86,np.sin(a)*.245)*s for a in np.arange(n)*2*np.pi/n],V(0,1,0),WOOD[1],(-.6,.2))

def house_e(M,rng):   # broad, with a roofed gallery and an outside stair
    hx,hz,y0,ym,y1=3.1,2.2,.45,2.75,4.75; gz=-3.3
    plinth(M,rng,-hx,hx,-hz,hz,y0)
    storey(M,rng,-hx,hx,-hz,hz,y0,ym,CREAM*V(.97,.93,.86),DHONEY,studs=((.18,.37,.63,.82),(.33,.67),(.5,),(.5,)),braces=(False,True,True,True),res=3)
    storey(M,rng,-hx,hx,-hz,hz,ym,y1,CREAM,HONEY[0],studs=((.17,.38,.62,.83),(.33,.67),(.5,),(.5,)),braces=(False,True,True,True),res=3)
    ridge=6.75
    pt=gable_roof(M,rng,TEAL,hx+.55,3.55,4.45,ridge,sag=.2,dip=.14,sw=.53,rows=9,back=2.75,bh=4.55,lip='last')
    def under(z):   # the underside of the roof at a gable end
        reach=3.55 if z<0 else 2.75; v=abs(z)/reach; e=4.45 if z<0 else 4.55
        return ridge+(e+.08-ridge)*v-.14*np.sin(np.pi*v)-.05
    for s in (-1,1): gable_fill(M,rng,s*hx,s,-hz,hz,y1,under,CREAM*1.02,HONEY[0])
    wall_panel(M,(-hx,y1,-hz),(2*hx,0,0),(0,under(-hz)-y1,0),NF,8,1,CREAM*.8,rng,0.)
    for s in (-1,1): window(M,rng,(s*(hx+.05),5.5,0),.24,.26,PLUM,flowers=False,normal=V(s,0,0),shutters=False)
    # gallery floor, posts, railing
    for i in range(14):
        x=-hx-.1+i*(2*hx+.2)/14; w=(2*hx+.2)/14
        obox(M,(x+w/2,ym+.02,(gz-hz)/2),(w/2-.01,.05,(hz*-1-gz)/2),mix(*HONEY,rng.uniform(.3,.9)),jit=.01,rng=rng,paint=(-.6,.2))
    beam(M,[V(-hx-.15,ym-.1,gz+.04),V(0,ym-.13,gz+.02),V(hx+.15,ym-.1,gz+.04)],.22,DHONEY,rng)
    posts=(-hx,-1.05,1.05,hx)
    for x in posts:
        stone(M,(x,.08,gz+.08),(.22,.14,.22),rng,moss=.3,yaw=0.)
        beam(M,[V(x,0,gz+.08),V(x+rng.uniform(-.03,.03),1.4,gz+.08),V(x,ym,gz+.08)],.2,HONEY[0],rng)
        beam(M,[V(x,ym,gz+.1),V(x,3.6,gz+.09),V(x,4.45,gz+.12)],.15,HONEY[0],rng)
        for d in (-1,1):
            if abs(x+d*.5)<hx+.1:
                beam(M,[V(x,ym-.62,gz+.08),V(x+d*.16,ym-.3,gz+.08),V(x+d*.52,ym-.14,gz+.08)],.1,HONEY[1],rng)
                beam(M,[V(x,3.95,gz+.1),V(x+d*.14,4.2,gz+.1),V(x+d*.45,4.34,gz+.1)],.085,HONEY[1],rng)
        beam(M,[V(x,ym-.1,gz+.1),V(x,ym-.1,-hz)],.15,DHONEY,rng)
    beam(M,[V(-hx-.2,4.42,gz+.12),V(0,4.36,gz+.12),V(hx+.2,4.42,gz+.12)],.18,DHONEY,rng)
    for y,th in ((ym+.95,.11),(ym+.22,.08)):
        beam(M,[V(-hx,y,gz+.08),V(0,y-.02,gz+.08),V(hx,y,gz+.08)],th,HONEY[1],rng)
        beam(M,[V(hx,y,gz+.08),V(hx,y,-hz)],th,HONEY[1],rng)
    for i in range(19):
        x=-hx+.22+i*(2*hx-.44)/18
        beam(M,[V(x,ym+.2,gz+.08),V(x+rng.uniform(-.02,.02),ym+.93,gz+.08)],.065,HONEY[0] if i%3 else PLUM,rng)
    for z in (-3.0,-2.6): beam(M,[V(hx,ym+.2,z),V(hx,ym+.93,z)],.065,HONEY[0],rng)
    for x,col in ((-1.75,"#d29a3a"),(.55,"#3f8a86")):   # cloth hung over the rail
        c=X(col); w=.62
        face(M,[V(x,ym+1.02,gz+.0),V(x+w,ym+1.0,gz+.0),V(x+w,ym+.4,gz-.04),V(x,ym+.45,gz-.04)],NF,[c*1.08,c*1.08,c*.85,c*.85],(-.2,1.),both=True)
        face(M,[V(x,ym+.56,gz-.045),V(x+w,ym+.52,gz-.045),V(x+w,ym+.47,gz-.045),V(x,ym+.51,gz-.045)],NF,PAPER)
    # outside stair on the right-hand end (-x), from the back up to the gallery
    xs=-hx-.55; n=12; z_lo,z_hi=2.0,-2.0
    for i in range(n):
        t=(i+1)/n; y=(ym+.02)*t; z=z_lo+(z_hi-z_lo)*(i+.5)/n
        obox(M,(xs,y-.035,z),(.46,.045,.2),mix(*HONEY,rng.uniform(.4,1)),jit=.02,rng=rng,paint=(-.6,.2))
    for x in (xs-.45,xs+.45): beam(M,[V(x,-.05,z_lo+.15),V(x,ym/2-.1,0),V(x,ym-.16,z_hi)],.16,DHONEY,rng)
    obox(M,(-hx-.55,ym+.02,(z_hi+gz)/2),(.5,.06,(z_hi-gz)/2),HONEY[0],paint=(-.6,.2))
    for t in (.05,.36,.68,1.0):
        z=z_lo+(z_hi-z_lo)*t; y=(ym+.02)*t
        beam(M,[V(xs-.48,y-.1,z),V(xs-.48,y+1.0,z)],.11,HONEY[0],rng)
    beam(M,[V(xs-.48,1.1,z_lo),V(xs-.48,ym/2+.95,0),V(xs-.48,ym+1.0,z_hi),V(xs-.48,ym+.98,gz+.08)],.1,HONEY[1],rng)
    beam(M,[V(xs-.48,0,gz+.08),V(xs-.48,1.4,gz+.08),V(xs-.48,ym+1.02,gz+.08)],.17,HONEY[0],rng)
    beam(M,[V(xs-.48,ym+.97,gz+.08),V(-hx,ym+.95,gz+.08)],.1,HONEY[1],rng)
    for z in (-2.9,-2.5): beam(M,[V(xs-.48,ym+.05,z),V(xs-.48,ym+.98,z)],.065,HONEY[0],rng)
    door(M,rng,(-.0,y0-.1,-hz-.02),.56,1.95,X("#7c4a6a"))
    for x in (-2.0,2.0): window(M,rng,(x,1.6,-hz-.04),.42,.46,PLUM,flowers=True)
    door_up(M,rng,(-2.35,ym+.05,-hz-.04),.46,1.62,X("#3f7672"))
    for x in (-.45,1.7): window(M,rng,(x,3.75,-hz-.04),.34,.46,PLUM,flowers=False)
    for s in (-1,1):
        if s>0:
            window(M,rng,(hx+.04,1.65,.6),.36,.42,PLUM,flowers=True,normal=V(1,0,0))
        window(M,rng,(s*(hx+.04),3.75,.7),.36,.42,PLUM,flowers=False,normal=V(s,0,0),shutters=s>0)
    for x in (-1.6,1.6): window(M,rng,(x,3.75,hz+.04),.36,.42,PLUM,flowers=False,normal=V(0,0,1),shutters=False)
    window(M,rng,(.2,1.65,hz+.04),.42,.42,PLUM,flowers=False,normal=V(0,0,1))
    for x in (-2.05,.0,2.05):   # lanterns under the gallery
        rod(M,(x,ym-.1,gz+.45),(x,ym-.36,gz+.45),.01,.01,IRON[0],3,cap=False); lantern(M,(x,ym-.62,gz+.45),.85)
    chimney(M,rng,1.9,.9,5.0,7.1,.33)
    bench_(M,rng,(1.95,0,-hz-.42),1.5)
    pot_(M,rng,(-1.2,0,-hz-.4),.9,"#ffd24a"); barrel_(M,rng,(2.75,0,1.0+1.7),.8)
    ivy(M,rng,[V(hx,.45,-hz-.13),V(hx-.3,1.3,-hz-.14),V(hx-.05,2.2,-hz-.13),V(hx-.4,2.5,-hz-.14)],24,.44)
    tufts(M,rng,[(3.3,0,-2.3),(3.3,0,1.6),(-.9,0,2.4),(-4.2,0,2.2),(1.3,0,-3.5)])

def door_up(M,rng,c,w,h,col):
    """a plain plank door in a timber frame (upper floor)"""
    c=V(*c)
    for i in range(5):
        a=-w+i*2*w/5; obox(M,c+V(a+w/5,h/2,-.03),(w/5-.008,h/2,.03),col*(1+rng.uniform(-.1,.1)),paint=(-.55,.18))
    for x in (-w-.07,w+.07): beam(M,[c+V(x,0,-.06),c+V(x,h+.08,-.06)],.13,HONEY[1],rng)
    beam(M,[c+V(-w-.16,h+.09,-.07),c+V(w+.16,h+.09,-.07)],.15,HONEY[1],rng)
    for y in (.35,h-.4): obox(M,c+V(-.1,y,-.07),(w*.6,.03,.01),IRON[0],paint=(0,0))
    obox(M,c+V(w*.6,h*.5,-.08),(.035,.04,.025),BRASS[1],glow=.15,paint=(0,0))

def bench_(M,rng,at,L):
    at=V(*at)
    for z in (-.1,.1): obox(M,at+V(0,.45,z),(L/2,.04,.09),mix(*HONEY,rng.uniform(.5,1)),jit=.02,rng=rng,paint=(-.6,.2))
    for x in (-L*.38,L*.38): obox(M,at+V(x,.21,0),(.06,.21,.16),DHONEY)

# ---------------- the Naming Hall
def beast_head(M,rng,base,d,s=1.):
    """our carved beast: long arched neck, a long muzzle, two swept horns and a mane of fins. d: +-1 along X"""
    base=V(*base); P=lambda x,y,z=0.: base+V(d*x,y,z)*s
    red=X("#8a4a2c"); wood=lambda p,n: red*(1+.2*n[1])
    neck=spline([P(-.55,-.1),P(.1,.05),P(.55,.42),P(.55,.9),P(.85,1.17)],3)
    s0=M.paint; M.paint=(-.5,.3)
    limb(M,neck,np.linspace(.23,.14,len(neck))*s,wood,7,ridge=.05)
    limb(M,[P(.68,1.14),P(.95,1.24),P(1.2,1.14),P(1.52,1.06)],[.2*s,.19*s,.12*s,.08*s],wood,7)
    limb(M,[P(.8,1.02),P(1.08,.9),P(1.4,.86)],[.1*s,.075*s,.045*s],lambda p,n: wood(p,n)*.85,5)
    gold=lambda p,n: BRASS[1]*(.85+.25*n[1])
    for z in (-1,1):
        limb(M,[P(.86,1.32,z*.1),P(.68,1.66,z*.22),P(.33,1.82,z*.3),P(.06,1.72,z*.32)],[.075*s,.055*s,.035*s,.012*s],gold,5)
        limb(M,[P(.82,1.22,z*.16),P(.6,1.3,z*.34)],[.055*s,.01*s],wood,4)
        obox(M,P(1.02,1.28,z*.175),(.05*s,.04*s,.022*s),X("#ffe08a"),glow=.5,paint=(0,0))
        beam(M,[P(.9,1.37,z*.17),P(1.18,1.31,z*.15)],.05*s,red*.6,rng)
        for k in range(3): face(M,[P(1.14+k*.12,1.0,z*.085),P(1.2+k*.12,1.0,z*.08),P(1.17+k*.12,.93,z*.08)],V(0,0,z),PAPER,both=True)
    M.paint=s0
    for i in range(1,len(neck)-2,2):
        a,b=neck[i],neck[i+1]; t=norm(b-a); up=V(-t[1]*d,abs(t[0]),0)*d*d; up=norm(V(-d*abs(t[1]),abs(t[0]),0))
        face(M,[a+up*.15*s,b+up*.15*s,(a+b)/2+up*.46*s-t*.16*s],V(0,0,-1),OCHRE*(1 if i%4==1 else .85),(-.4,.3),both=True)

def hall(M,rng):
    hx,hz,y0,y1=5.0,3.5,.75,3.85
    # stone platform and steps
    obox(M,(0,.32,0),(hx+.05,.34,hz+.05),STONE[0]*.8,paint=(-.7,1.),skip=((1,-1),))
    for side,(L,fix) in enumerate(((hx,-hz),(hx,hz),(hz,-hx),(hz,hx))):
        n=int(L*2/.95)
        for r in range(2):
            for i in range(n):
                s=-L+(i+.5+(.3 if r else 0))*2*L/n
                if s>L or (side==0 and abs(s)<2.0): continue
                p=V(s,.2+r*.34,fix*1.02) if side<2 else V(fix*1.015,.2+r*.34,s)
                stone(M,p,(L/n*1.12,.21,.2) if side<2 else (.2,.21,L/n*1.12),rng,moss=.5 if r else .25,yaw=0.,jit=.15,out=((0,0,-1),(0,0,1),(-1,0,0),(1,0,0))[side])
    obox(M,(0,.36,-hz-1.0),(2.3,.38,1.0),STONE[1]*.92,jit=.01,rng=rng,paint=(-.6,1.))
    for i in range(3):
        obox(M,(0,.54-i*.2,-hz-2.1-i*.34),(1.9+i*.16,.1,.18),STONE[1]*(1-.05*i),jit=.02,rng=rng,paint=(-.6,1.))
        obox(M,(0,(.44-i*.2)/2,-hz-2.1-i*.34),(1.9+i*.16,max(.01,(.44-i*.2)/2),.18),STONE[0],paint=(-.6,1.),skip=((1,-1),))
    storey(M,rng,-hx,hx,-hz,hz,y0,y1+.2,CREAM,DHONEY,studs=((.13,.27,.73,.87),(.2,.4,.6,.8),(.33,.67),(.33,.67)),braces=(True,True,True,True))
    # a painted band below the eaves
    for n,L,o,u in ((NF,hx,V(-hx,3.35,-hz-.09),V(2*hx,0,0)),(V(0,0,1),hx,V(hx,3.35,hz+.09),V(-2*hx,0,0)),(V(-1,0,0),hz,V(-hx-.09,3.35,hz),V(0,0,-2*hz)),(V(1,0,0),hz,V(hx+.09,3.35,-hz),V(0,0,2*hz))):
        k=int(L*2/.7)
        for i in range(k):
            a,b=o+u*((i+.08)/k),o+u*((i+.92)/k); col=(PLUM,OCHRE,TEALC)[i%3]
            face(M,[a,(a+b)/2+V(0,-.16,0),b,(a+b)/2+V(0,.16,0)],n,col)
    # first step of the roof: a skirt all round
    ix,iz=4.15,2.65; ox,oz=5.85,4.4; hi,lo=5.25,3.85
    def skirt(a,b,c,d):   # a,b upper corners, c,d the lower ones under them
        def pt(u,v):
            top=a+(b-a)*u; bot=d+(c-d)*u; p=top+(bot-top)*v
            return p+V(0,-.24*np.sin(np.pi*v)+.34*abs(2*u-1)**4*v*v,0)
        slope(M,rng,pt,MGREEN,5,.62,lip='last')
        beam(M,[pt(u,1.02)+V(0,-.02,0) for u in np.linspace(0,1,7)],.16,DHONEY,rng)
        beam(M,[pt(1,v)+V(0,.09,0) for v in np.linspace(0,1.02,4)],.22,HONEY[0],rng)
    U=[V(-ix,hi,-iz),V(ix,hi,-iz),V(ix,hi,iz),V(-ix,hi,iz)]; L=[V(-ox,lo,-oz),V(ox,lo,-oz),V(ox,lo,oz),V(-ox,lo,oz)]
    for i in range(4): j=(i+1)%4; skirt(U[i],U[j],L[j],L[i])
    for p in L:
        d=norm(V(p[0],0,p[2])); q=p+V(0,.36,0)
        beam(M,[q-d*.3,q+d*.1+V(0,.05,0),q+d*.34+V(0,.25,0),q+d*.36+V(0,.46,0)],.13,OCHRE*.9,rng)
    # clerestory with a row of small windows
    storey(M,rng,-ix,ix,-iz,iz,5.1,6.02,CREAM*V(1,.96,.88),HONEY[0],studs=((.17,.33,.5,.67,.83),(.17,.33,.5,.67,.83),(.33,.67),(.33,.67)),braces=(False,False,False,False),res=2)
    for s in (-1,1):
        for x in (-3.45,-2.05,2.05,3.45): window(M,rng,(x,5.62,s*(iz+.05)),.26,.22,PLUM,flowers=False,normal=V(0,0,s),shutters=False)
    # second step: the great sweeping roof
    rx,rz,eave,ridge=4.95,3.55,5.95,8.85
    def big(x,v,side):
        k=(abs(x)/rx)**3
        yr=ridge+.55*k; ye=eave+.3*k
        return V(x*(1+.04*(1-v)*k),yr+(ye-yr)*v-.55*np.sin(np.pi*v*.92),side*rz*v)
    for side in (-1,1):
        slope(M,rng,lambda u,v: big(-rx+2*rx*u,v,side),MGREEN,9,.6,lip='last')
        for x in (-rx,rx): beam(M,[big(x*1.01,t,side)+V(0,.08,0) for t in np.linspace(0,1.04,7)],.25,HONEY[0],rng)
        beam(M,[big(x,1.02,side)+V(0,-.03,0) for x in np.linspace(-rx,rx,7)],.15,DHONEY,rng)
        for x in np.linspace(-3.9,3.9,5): beam(M,[V(x,6.12,side*2.6),V(x,5.88,side*3.3)],.15,DHONEY,rng)
    rid=[big(x,0,1)+V(0,.12,0) for x in np.linspace(-rx,rx,11)]
    beam(M,rid,.3,DHONEY,rng); beam(M,[p+V(0,.2,0) for p in rid],.13,OCHRE*.9,rng)
    for s in (-1,1):
        gable_fill(M,rng,s*ix,s,-iz,iz,6.0,lambda z: float(big(ix,abs(z)/rz,1)[1])-.08,CREAM*1.02,HONEY[0])
        window(M,rng,(s*(ix+.06),7.0,0),.26,.3,PLUM,flowers=False,normal=V(s,0,0),shutters=False)
        beast_head(M,rng,(s*(rx-.05),ridge+.55,0),s,.95)
    # the porch: carved posts, its own front gable with the coloured window
    pz=-hz-1.75; px=2.15; pe,pr=3.55,6.0
    for x in (-px,px,-1.1,1.1):
        front=abs(x)>1.5; z=pz if front else pz+.05
        if not front: continue
        stone(M,(x,.82,z),(.3,.2,.3),rng,moss=.2,yaw=0.)
        beam(M,[V(x,.7,z),V(x,2.0,z),V(x,3.5,z)],.3,HONEY[0],rng)
        for y,col in ((1.15,OCHRE),(1.5,PLUM),(2.95,TEALC),(3.25,OCHRE)): obox(M,(x,y,z),(.19,.07,.19),col,paint=(-.3,1.))
        for k in range(5):
            y=1.75+k*.22
            obox(M,(x,y,z-.165),(.075,.075,.02),HONEY[1],roll=.785)
        d=-np.sign(x)
        beam(M,[V(x,2.75,z),V(x+d*.2,3.15,z),V(x+d*.62,3.38,z)],.14,HONEY[1],rng)
        beam(M,[V(x,3.45,z),V(x,3.5,-hz)],.22,DHONEY,rng)
        beam(M,[V(x,.75,-hz-.12),V(x,3.5,-hz-.12)],.24,HONEY[0],rng)
        arm_lantern(M,rng,(x,2.55,pz-.14),.34,1.0)
    beam(M,[V(-px-.35,pe+.02,pz),V(0,pe-.02,pz-.02),V(px+.35,pe+.02,pz)],.3,DHONEY,rng)
    for i in range(9): obox(M,(-1.8+i*.45,pe+.02,pz-.17),(.09,.08,.03),(OCHRE,PLUM,TEALC)[i%3],roll=.785,paint=(0,0))
    for side in (-1,1):
        def pt(u,v,side=side):
            z=pz-.45+u*(-iz-(pz-.45)+.1); y=pr+(pe-.05-pr)*v-.18*np.sin(np.pi*v)+.18*v**4*(1-u)
            return V(side*(px+.6)*v,y,z)
        slope(M,rng,pt,MGREEN,6,.5,lip='last')
        beam(M,[pt(0,t)+V(0,.08,0) for t in np.linspace(0,1.04,5)],.24,HONEY[0],rng)
        beam(M,[pt(u,1.02) for u in np.linspace(0,1,3)],.14,DHONEY,rng)
    beam(M,[V(0,pr+.1,pz-.5),V(0,pr+.08,-iz)],.22,DHONEY,rng)
    wall_panel(M,(-px,pe,pz),(2*px,0,0),(0,pr-pe-.1,0),NF,10,4,CREAM*1.02,rng,.02,top=lambda t: max(1-abs(2*t-1),.02))
    wall_panel(M,(px,pe,pz+.02),(-2*px,0,0),(0,pr-pe-.1,0),(0,0,1),6,2,CREAM*.8,rng,.0,top=lambda t: max(1-abs(2*t-1),.02))
    for k in (-1,1):
        beam(M,[V(k*px,pe,pz-.05),V(k*px*.5,(pe+pr)/2-.12,pz-.06),V(0,pr-.16,pz-.05)],.18,HONEY[0],rng)
        beam(M,[V(k*1.25,pe,pz-.05),V(k*1.2,4.4,pz-.05)],.13,HONEY[0],rng)
    rose(M,rng,(0,4.62,pz-.02),.62,cols=("#e8605a","#ffd46a","#5ab0a0","#9a70c0"),k=10)
    with turned(M,np.pi/2,(0,pr+.02,pz-.35)): beast_head(M,rng,(0,0,0),1,.55)
    # double door and its lanterns
    for x in (-.64,.64):
        for i in range(4):
            w=1.24/4; obox(M,(x-.62+w*(i+.5),y0+1.15,-hz-.05),(w/2-.008,1.15,.04),HONEY[1]*V(.95,.85,.8)*(1+rng.uniform(-.1,.08)),paint=(-.55,.18))
        for y in (.45,1.75): obox(M,(x,y0+y,-hz-.11),(.52,.045,.012),IRON[0],paint=(0,0))
        for i in range(4): obox(M,(x-.36+i*.24,y0+1.12,-hz-.11),(.05,.05,.015),BRASS[1],roll=.785,paint=(0,0),glow=.1)
        obox(M,(x*.2,y0+1.3,-hz-.13),(.04,.11,.02),BRASS[1],paint=(0,0),glow=.15)
    for x in (-1.36,0,1.36): beam(M,[V(x,y0,-hz-.08),V(x,y0+2.36,-hz-.08)],.2 if x else .09,DHONEY,rng)
    beam(M,[V(-1.55,y0+2.42,-hz-.1),V(0,y0+2.5,-hz-.11),V(1.55,y0+2.42,-hz-.1)],.26,HONEY[0],rng)
    face(M,[V(-.3,y0+2.66,-hz-.12),V(0,y0+2.86,-hz-.12),V(.3,y0+2.66,-hz-.12),V(0,y0+2.55,-hz-.12)],NF,BRASS[1],glow=.2)
    for x in (-1.75,1.75): arm_lantern(M,rng,(x,2.65,-hz-.04),.36,.9)
    for x in (-3.55,3.55): window(M,rng,(x,2.1,-hz-.05),.45,.62,PLUM,flowers=True)
    for x in (-3.2,0,3.2): window(M,rng,(x,2.1,hz+.05),.42,.6,PLUM,flowers=False,normal=V(0,0,1),shutters=False)
    for s in (-1,1):
        for z in (-1.75,1.75): window(M,rng,(s*(hx+.05),2.1,z),.36,.55,PLUM,flowers=False,normal=V(s,0,0),shutters=z<0)
    for s in (-1,1):
        ivy(M,rng,[V(s*4.9,.6,-hz-.16),V(s*4.6,1.6,-hz-.16),V(s*4.95,2.5,-hz-.15),V(s*4.55,3.1,-hz-.16)],24,.45)
        pot_(M,rng,(s*2.65,0,-hz-.55),1.1,"#f26a7a" if s<0 else "#ffd24a")
    tufts(M,rng,[(-5.2,0,-3.7),(5.2,0,-3.7),(-5.3,0,3.6),(5.3,0,3.6),(-2.4,0,-6.1),(2.4,0,-6.1),(0,0,3.75)])

# ---------------- market and lamps
def awning(M,rng,c0,c1,hx=1.45):
    """striped sagging cloth with a scalloped edge, highest at the back"""
    n=10
    def pt(u,v):
        x=-hx+2*hx*u; s=np.sin(np.pi*u); sc=np.sin(np.pi*(u*n%1))
        return V(x,2.52-.42*v-.16*np.sin(np.pi*v)*s-.07*s*v,.75-1.75*v)
    for i in range(n):
        u0,u1=i/n,(i+1)/n; col=c0 if i%2 else c1
        for j in range(5):
            v0,v1=j/5,(j+1)/5; q=[pt(u0,v0),pt(u1,v0),pt(u1,v1),pt(u0,v1)]
            face(M,q,norm(V(0,1.75,-.4)),col*(1+.04*(j%2)),(-.25,1.),both=True)
        a,b=pt(u0,1),pt(u1,1); d=V(0,-.17,-.01)
        face(M,[a,b,b+d*.7,(a+b)/2+d*1.35,a+d*.7],NF,col*.9,(-.2,1.),both=True,sway=[0,0,.25,.3,.25])

def stall_frame(M,rng,cloth,skirt):
    for x in (-1.3,1.3):
        beam(M,[V(x,-.05,-.68),V(x*1.01,1.1,-.69),V(x*.99,2.14,-.72)],.11,HONEY[0],rng)
        beam(M,[V(x,-.05,.68),V(x*1.01,1.3,.7),V(x,2.55,.72)],.11,HONEY[0],rng)
        beam(M,[V(x,2.45,.74),V(x,2.23,0),V(x,2.03,-.98)],.08,DHONEY,rng)
        beam(M,[V(x,1.65,-.7),V(x*.8,2.02,-.72)],.055,HONEY[1],rng)
    beam(M,[V(-1.45,2.52,.75),V(1.45,2.52,.75)],.09,DHONEY,rng)
    awning(M,rng,*cloth)
    for i in range(4): obox(M,(0,.9,-.6+i*.25),(1.34,.04,.12),mix(*HONEY,rng.uniform(.4,.95)),jit=.012,rng=rng,paint=(-.6,.2))
    for i in range(9):   # plank front
        x=-1.2+i*.3; obox(M,(x,.45,-.62),(.143,.4,.025),mix(*HONEY,rng.uniform(.15,.7)),jit=.015,rng=rng,paint=(-.6,.2))
    for x in (-1.25,1.25): obox(M,(x,.45,-.14),(.025,.4,.46),HONEY[0],paint=(-.6,.2))
    for y in (.12,.78): beam(M,[V(-1.36,y,-.66),V(1.36,y,-.66)],.07,DHONEY,rng)
    for i in range(8):   # a little bunting of cloth over the counter front
        x=-1.2+i*.3
        face(M,[V(x,.82,-.705),V(x+.3,.82,-.705),V(x+.15,.6,-.71)],NF,skirt if i%2 else PAPER,(-.2,1.))

def crock(M,at,r,h,col):
    at=V(*at)
    rod(M,at,at+V(0,h*.6,0),r*.75,r,col,7,(-.3,1.),cap=False); rod(M,at+V(0,h*.6,0),at+V(0,h,0),r,r*.6,col*1.05,7,(-.3,1.))

def stall(M,rng):     # bondstones and little boxes
    stall_frame(M,rng,(TEALC,CREAM),TEALC)
    cols=("#7ae0d0","#f0a0c8","#ffd46a","#9ab4ff","#a8e87a")
    for i,(x,z) in enumerate(((-1.0,-.42),(-.68,-.42),(-.36,-.42),(-.84,-.1),(-.52,-.1))):
        rod(M,(x,.93,z),(x,1.03,z),.05,.11,HONEY[1],7,cap=False)
        c=X(cols[i]); lump(M,(x,1.1,z),.095,lambda p,d,c=c: c*(.85+.3*max(d[1],0)),rng,1 if i<2 else 0,.03,glow=.35)
    for x,y,z,s,col,yaw in ((.35,1.04,-.38,.11,PLUM,.2),(.66,1.02,-.34,.09,OCHRE,-.3),(.5,1.22,-.36,.075,TEALC,.5),(1.0,1.05,-.2,.12,HONEY[0],.1),(.82,1.02,.05,.09,CORAL,-.15),(.25,1.01,.02,.08,HONEY[1],.6)):
        obox(M,(x,y,z),(s*1.3,s,s),col,yaw=yaw,paint=(-.5,.3)); obox(M,(x,y,z),(s*1.34,s*1.04,.018),BRASS[1],yaw=yaw,paint=(0,0))
    obox(M,(-.02,.955,-.3),(.19,.012,.28),PLUM,yaw=.15,paint=(-.3,1.))
    for x in (-.08,.06): lump(M,(x,1.0,-.34),.04,lambda p,d: BRASS[1]*(.9+.2*d[1]),rng,0,.05,glow=.1)
    for x in (-.4,.45): rod(M,(x,2.1,.0),(x,1.8,.0),.008,.008,ROPE,3,cap=False)
    lantern(M,(-.4,1.55,0),.72); lump(M,(.45,1.72,0),.09,lambda p,d: X("#7ae0d0")*(.9+.2*d[1]),rng,0,.04,glow=.4)
    crate_(M,rng,(.9,0,.3),.62,.2); crate_(M,rng,(-.9,0,.32),.55,-.3)

def crate_(M,rng,at,s=1.,yaw=0.,open_top=False):
    at=V(*at); R=rot(yaw); h=.3*s
    obox(M,at+V(0,h,0),(h*.9,h*.9,h*.9),mix(*HONEY,.55),yaw=yaw,paint=(-.6,.2))
    for a in (-1,1):
        for b in (-1,1):
            obox(M,at+V(0,h,0)+R@V(a*h*.93,0,b*h*.93),(h*.11,h*1.02,h*.11),HONEY[0],yaw=yaw)
        obox(M,at+V(0,h+a*h*.93,0)+R@V(0,0,-h*.93),(h,h*.11,h*.11),HONEY[0],yaw=yaw)
        obox(M,at+V(0,h+a*h*.93,0)+R@V(0,0,h*.93),(h,h*.11,h*.11),HONEY[0],yaw=yaw)

def stall_b(M,rng):   # fruit, jars and herbs
    stall_frame(M,rng,(OCHRE,PLUM),OCHRE)
    for x,c0,c1 in ((-.92,"#a81c2c","#ff6a44"),(-.32,"#c87a10","#ffd040")):
        for z,w,hh in ((-.56,(.27,.07,.025),0),(-.14,(.27,.09,.025),0)): obox(M,(x,1.0,z),w,HONEY[0],paint=(-.6,.2))
        for d in (-.27,.27): obox(M,(x+d,1.01,-.35),(.025,.08,.22),HONEY[1],paint=(-.6,.2))
        for i in range(11):
            p=(x-.18+.12*(i%4)+rng.uniform(-.02,.02),1.02+(.08 if i>7 else 0),-.46+.11*(i//4)+rng.uniform(-.02,.02))
            fruit(M,rng,p,.068,c0,c1)
    for i,(x,z,h,col) in enumerate(((.18,-.35,.26,"#7ab0b8"),(.4,-.2,.2,"#c87a4a"),(.6,-.38,.3,"#8a9a50"),(.3,.05,.34,"#80476c"))):
        crock(M,(x,.94,z),.095,h,X(col)); obox(M,(x,.94+h+.02,z),(.06,.022,.06),ROPE,yaw=.4)
    for x in (.92,1.12):
        for z in (-.42,-.18):
            fruit(M,rng,(x,1.01,z),.085,"#3a6a20","#9ac050")
    fruit(M,rng,(1.02,1.13,-.3),.09,"#3a6a20","#b0d060")
    for k,x in enumerate((-.85,-.45,0,.45,.85)):
        rod(M,(x,2.05,-.55),(x,1.82,-.55),.008,.008,ROPE,3,cap=False)
        stops=(["#4a6a30","#8a9a4a","#b0b060"],["#6a4a70","#9a6a9a","#b88ab0"],["#8a5a20","#c8902a","#e0b84a"])[k%3]
        for j in range(5): leaves(M,(x+rng.uniform(-.05,.05),1.76-.07*j,-.55),.2-.012*j,rng,stops,1,0,(0,.1,-1),.15,flat=.5)
    beam(M,[V(-1.3,2.05,-.55),V(1.3,2.05,-.55)],.05,DHONEY,rng)
    crate_(M,rng,(1.05,0,-.98),.7,.25); crate_(M,rng,(.55,0,.3),.62,-.2)
    for i in range(7): fruit(M,rng,(1.05+rng.uniform(-.13,.13),.44,-.98+rng.uniform(-.13,.13)),.07,"#a81c2c","#ff8a44")
    sack_(M,rng,(-1.05,0,-.9),.8)

def sack_(M,rng,at,s=1.):
    at=V(*at)
    for y0,y1,r0,r1 in ((0,.16,.19,.27),(.16,.4,.27,.22),(.4,.52,.22,.09),(.52,.62,.09,.14)):
        rod(M,at+V(0,y0,0)*s,at+V(0,y1,0)*s,r0*s,r1*s,X("#cdb082"),7,(-.5,1.),cap=y0 in (0,.52))

def paper_lantern(M,rng,c,r,col,sides=8,sway=.18):
    """a round paper lamp: glowing body, dark caps and a little tassel"""
    c=V(*c); prof=((-1.05,.45),(-.65,.92),(0,1.08),(.65,.92),(1.05,.45))
    for i in range(sides):
        a,b=2*np.pi*i/sides,2*np.pi*(i+1)/sides; tone=1.0 if i%2 else .9
        for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
            P=[c+V(np.cos(q)*r*rr,y*r*.95,np.sin(q)*r*rr) for q,y,rr in ((a,y0,r0),(b,y0,r0),(b,y1,r1),(a,y1,r1))]
            face(M,P,norm(V(np.cos((a+b)/2),(y0+y1)*.3,np.sin((a+b)/2))),np.clip(col*tone*(1.12 if abs(y0+y1)<1 else .95),0,1),glow=.8,sway=[sway]*4)
    for y,s in ((r*1.02,1),(-r*1.02,-1)):
        face(M,[c+V(np.cos(q)*r*.48,y,np.sin(q)*r*.48) for q in np.arange(sides)*2*np.pi/sides],V(0,s,0),DHONEY,sway=[sway]*sides)
        face(M,[c+V(np.cos(q)*r*.5,y-s*.01,np.sin(q)*r*.5) for q in np.arange(sides)*2*np.pi/sides],V(0,-s,0),DHONEY*.7,sway=[sway]*sides)
    face(M,[c+V(-.03,-r,0),c+V(.03,-r,0),c+V(.015,-r*2.0,0),c+V(-.015,-r*2.0,0)],NF,PLUM,both=True,sway=[sway,sway,sway*1.6,sway*1.6])

def lamp_line(M,rng):
    for s in (-1,1):
        x=s*3.0
        for i in range(3): a=i*2.1+s; stone(M,(x+np.cos(a)*.17,.07,np.sin(a)*.17),(.17,.12,.17),rng,moss=.4)
        beam(M,[V(x,-.2,0),V(x+s*.07,1.1,.02),V(x-s*.02,2.1,-.02),V(x+s*.05,3.0,0)],.13,HONEY[0],rng)
        lump(M,(x+s*.05,3.06,0),.1,lambda p,d: HONEY[1]*(.9+.2*d[1]),rng,0,.06)
        beam(M,[V(x+s*.05,2.75,0),V(x+s*.5,.02,0)],.03,ROPE,rng)
    line=lambda x: V(x,2.9-.42*(1-(x/3.03)**2),0)
    xs=np.linspace(-3.02,3.02,13)
    for a,b in zip(xs,xs[1:]): rod(M,line(a),line(b),.016,.016,ROPE,3,cap=False)
    for i,x in enumerate((-2.0,-1.0,0,1.0,2.0)):
        r=(.17,.14,.19,.14,.17)[i]; col=(OCHRE*1.15,X("#f6ead0"),CORAL*1.08,X("#f6ead0"),OCHRE*1.15)[i]
        p=line(x); rod(M,p,p+V(0,-.1,0),.007,.007,ROPE,3,cap=False)
        paper_lantern(M,rng,p+V(0,-.1-r,0),r,np.clip(col,0,1),7)

def lamp_tall(M,rng):
    for i in range(5): a=i*1.256; stone(M,(np.cos(a)*.2,.08,np.sin(a)*.2),(.18,.13,.18),rng,moss=.35)
    beam(M,[V(0,-.2,0),V(.02,1.3,0),V(-.01,2.3,0),V(0,3.05,0)],.17,HONEY[0],rng)
    for y,col in ((.45,DHONEY),(1.15,OCHRE),(1.32,PLUM),(2.55,TEALC),(2.95,OCHRE)): obox(M,(0,y,0),(.115,.055,.115),col,paint=(-.3,1.))
    for k in range(3): obox(M,(.01,1.65+k*.2,-.095),(.05,.05,.015),HONEY[1],roll=.785)
    rod(M,(0,3.0,0),(0,3.16,0),.14,.12,DHONEY,7); lump(M,(0,3.24,0),.095,lambda p,d: BRASS[1]*(.9+.2*d[1]),rng,0,.04)
    for s in (-1,1):
        h=0 if s<0 else -.28
        beam(M,[V(0,2.6+h,0),V(s*.2,2.88+h,0),V(s*.44,2.93+h,0),V(s*.6,2.78+h,0),V(s*.58,2.64+h,0)],.065,HONEY[0],rng)
        beam(M,[V(0,2.34+h,0),V(s*.2,2.55+h,0),V(s*.34,2.86+h,0)],.04,IRON[0],rng)
        lantern(M,(s*.58,2.32+h,0),.95)
    ivy(M,rng,[V(-.1,.15,-.1),V(.06,.6,-.11),V(-.08,1.0,-.1)],6,.24)

def board(M,rng):
    for x in (-.85,.85):
        for i in range(3): a=i*2.1+x; stone(M,(x+np.cos(a)*.13,.05,np.sin(a)*.13),(.13,.1,.13),rng,moss=.4)
        beam(M,[V(x,-.2,0),V(x*1.02,1.1,0),V(x*.99,2.3,0)],.13,HONEY[0],rng)
    for i in range(5): obox(M,(0,.92+i*.22,0),(.82,.105,.035),mix(*HONEY,rng.uniform(.25,.75)),jit=.012,rng=rng,paint=(-.6,.2))
    for y in (.8,1.98): beam(M,[V(-.95,y,-.02),V(.95,y,-.02)],.085,DHONEY,rng)
    for side in (-1,1):
        def pt(u,v,side=side): return V(-1.08+2.16*u,2.55-.3*v,side*.38*v)
        slope(M,rng,pt,MGREEN,3,.27,under=False,lip=False)
        face(M,[pt(0,0)+V(0,-.02,0),pt(1,0)+V(0,-.02,0),pt(1,1)+V(0,-.02,0),pt(0,1)+V(0,-.02,0)],V(0,-1,0),DHONEY*.8,(-.5,.3))
        for u in (0,1): beam(M,[pt(u,0)+V(0,.05,0),pt(u,1.05)+V(0,.05,0)],.07,HONEY[0],rng)
    beam(M,[V(-1.14,2.6,0),V(1.14,2.6,0)],.09,DHONEY,rng); beam(M,[V(-.95,2.24,0),V(.95,2.24,0)],.1,DHONEY,rng)
    papers=((-.62,1.7,.14,.18,.06,True),(-.28,1.74,.15,.14,-.05,False),(.14,1.67,.19,.23,.03,True),(.58,1.73,.14,.16,-.09,False),(-.56,1.24,.17,.2,-.04,False),(-.14,1.2,.11,.15,.1,True),(.24,1.17,.13,.13,-.02,False),(.62,1.27,.14,.22,.05,True))
    for i,(x,y,w,h,a,head) in enumerate(papers):
        R=rot(0,0,a); c=V(x,y,-.052-.002*(i%3)); P=lambda u,v,d=0.: c+R@V(u*w,v*h,-d)
        face(M,[P(-1,-1),P(1,-1),P(1,1),P(-1,1)],NF,PAPER*(.9+.1*((i*5)%3)/2))
        obox(M,P(0,.85,.012),(.022,.022,.012),(CORAL,TEALC,PLUM)[i%3],paint=(0,0))
        if head:
            face(M,[P(u,v,.006) for u,v in ((-.38,.2),(.38,.2),(.5,-.1),(.15,-.55),(-.15,-.55),(-.5,-.1))],NF,INK)
            for s in (-1,1):
                face(M,[P(s*.34,.18,.006),P(s*.75,.6,.006),P(s*.12,.24,.006)],NF,INK)
                face(M,[P(s*.2,.0,.01),P(s*.3,-.06,.01),P(s*.18,-.1,.01)],NF,PAPER)
            for k in range(2): face(M,[P(-.6,-.68-k*.14,.006),P(.55,-.68-k*.14,.006),P(.55,-.73-k*.14,.006),P(-.6,-.73-k*.14,.006)],NF,INK*1.6)
        else:
            for k in range(5):
                v=.45-k*.28; e=rng.uniform(.3,.7)
                face(M,[P(-.72,v,.006),P(e,v,.006),P(e,v-.07,.006),P(-.72,v-.07,.006)],NF,INK*1.6)
    for s in (-1,1): beam(M,[V(s*.78,.85,.06),V(-s*.78,1.9,.06)],.07,DHONEY,rng)
    lantern(M,(1.08,1.72,-.1),.55); beam(M,[V(.86,1.95,-.05),V(1.08,1.95,-.1)],.035,IRON[0],rng)
    tufts(M,rng,[(-.9,0,-.1),(.9,0,.1),(0,0,.1)],4)

# ---------------- camp
def bedroll_(M,rng,at,yaw,col,L=.7):
    R=rot(yaw); at=V(*at)
    rod(M,at+R@V(-L/2,0,0),at+R@V(L/2,0,0),.13,.13,col,9)
    for x in (-L*.3,L*.3): rod(M,at+R@V(x-.025,0,0),at+R@V(x+.025,0,0),.139,.139,X("#6a4430"),9,cap=False)

def lean_to(M,rng):
    def pt(u,v):
        x=-1.5+3.0*u; s=np.sin(np.pi*u)
        return V(x,1.82+(-1.72)*v-.13*np.sin(np.pi*v)*s-.1*s*(1-v),-.75+1.85*v)
    for i in range(6):
        for j in range(5):
            q=[pt(i/6,j/5),pt((i+1)/6,j/5),pt((i+1)/6,(j+1)/5),pt(i/6,(j+1)/5)]
            col=OCHRE*1.02 if j==1 else mix(*CANVAS,.25+.5*(i%2)-.05*j)
            face(M,q,norm(V(0,1.85,1.72)),col,(-.3,1.),both=True)
    for i in range(6):
        a,b=pt(i/6,0),pt((i+1)/6,0)
        face(M,[a,b,(a+b)/2+V(0,-.18,-.02)],NF,OCHRE*(1 if i%2 else .85),(-.2,1.),both=True,sway=[0,0,.35])
    for x in (-1.5,1.5):
        beam(M,[V(x,-.1,-.75),V(x*.98,.9,-.76),V(x,1.95,-.75)],.11,HONEY[0],rng)
        beam(M,[V(x,1.84,-.75),V(x,.95,.18),V(x,.02,1.13)],.075,DHONEY,rng)
        rod(M,(x,1.84,-.75),(x*1.12,.05,-1.3),.012,.012,ROPE,3,cap=False); rod(M,(x*1.12,-.05,-1.3),(x*1.14,.18,-1.34),.032,.028,HONEY[0],5)
        stone(M,(x,.07,1.18),(.18,.12,.16),rng,moss=.3)
    beam(M,[V(-1.6,1.83,-.75),V(0,1.72,-.76),V(1.6,1.83,-.75)],.085,DHONEY,rng)
    obox(M,(-.3,.04,.1),(.9,.035,.42),X("#8a7040"),jit=.04,rng=rng,paint=(-.7,1.))
    obox(M,(-.2,.1,.08),(.7,.045,.34),X("#7a4a5a"),jit=.02,rng=rng,paint=(-.4,1.))
    obox(M,(.02,.152,.08),(.45,.02,.355),X("#9a6a70"),jit=.02,rng=rng,paint=(-.4,1.))
    lump(M,(-.82,.2,.08),.2,lambda p,d: PAPER*(.85+.15*d[1]),rng,1,.05,squash=.55)
    bedroll_(M,rng,(.55,.29,.08),np.pi/2,X("#4a7a8a"),.66)
    crate_(M,rng,(1.0,0,-.3),.8,.3); crock(M,(.95,.48,-.3),.085,.19,X("#c87a4a")); fruit(M,rng,(1.12,.53,-.25),.055,"#a81c2c","#ff6a44")
    sack_(M,rng,(-1.18,0,-.45),.65)
    rod(M,(0,1.72,-.76),(0,1.55,-.76),.008,.008,IRON[0],3,cap=False); lantern(M,(0,1.35,-.76),.7)
    tufts(M,rng,[(-1.55,0,.4),(1.55,0,.6),(.5,0,1.0)])

def hammock(M,rng):
    for s in (-1,1):
        x=s*1.6
        for i in range(3): a=i*2.1+s; stone(M,(x+np.cos(a)*.17,.07,np.sin(a)*.17),(.17,.12,.17),rng,moss=.4)
        beam(M,[V(x-s*.06,-.2,0),V(x+s*.02,.8,0),V(x+s*.08,1.55,0)],.15,HONEY[0],rng)
        obox(M,(x+s*.04,1.25,0),(.095,.05,.095),ROPE,paint=(-.6,1.))
    def pt(u,v):
        x=-1.22+2.44*u; k=1-(2*u-1)**2; w=.06+.36*k**.6; t=v*2-1
        return V(x,1.12-.58*k+.2*k*t*t,t*w)
    nu=10
    for i in range(nu):
        for j in range(4):
            q=[pt(i/nu,j/4),pt((i+1)/nu,j/4),pt((i+1)/nu,(j+1)/4),pt(i/nu,(j+1)/4)]
            col=(TEALC,CREAM,CREAM,TEALC)[j]*(1.05 if i%2 else .95)
            face(M,q,V(0,1,0),col,(-.3,1.),both=True)
    for s in (-1,1):
        u=0 if s<0 else 1
        for v in (0,.25,.5,.75,1): rod(M,pt(u,v),(s*1.62,1.27,0),.009,.009,ROPE,3,cap=False)
        obox(M,pt(u,.5)+V(s*.02,0,0),(.03,.025,.08),HONEY[1])
    for j in (0,1):
        for i in range(8): beam(M,[pt(i/8,j),pt((i+1)/8,j)],.035,ROPE,rng)
    for i in range(1,12):
        p=pt(i/12,0); face(M,[p+V(-.03,0,0),p+V(.03,0,0),p+V(0,-.12,0)],NF,OCHRE,both=True,sway=[0,0,.3])
    lump(M,(-.72,.8,0),.22,lambda p,d: mix(PLUM,X("#b87aa0"),d[1]*.5+.5),rng,1,.04,squash=.55)

def berry_rack(M,rng):
    for x in (-.85,.85):
        for z in (-.36,.36): beam(M,[V(x*1.06,-.05,z*1.15),V(x,.9,z),V(x*.97,1.86,z*.85)],.085,HONEY[0],rng)
        for y in (.38,1.82): beam(M,[V(x,y,-.38),V(x,y,.38)],.06,DHONEY,rng)
    for z in (-.3,.3): beam(M,[V(-1.0,1.84,z),V(1.0,1.84,z)],.07,DHONEY,rng)
    kinds=(("#8a1c30","#ff5a4a"),("#3a2a70","#8a6ac8"),("#b86a10","#ffd050"))
    for k,y in enumerate((.48,.96,1.44)):
        obox(M,(0,y,0),(.82,.015,.36),STRAW[1],paint=(-.8,.3))
        for z in (-.36,.36): beam(M,[V(-.88,y+.03,z),V(.88,y+.03,z)],.065,HONEY[1],rng)
        for x in (-.82,.82): beam(M,[V(x,y+.03,-.36),V(x,y+.03,.36)],.065,HONEY[1],rng)
        for i in range(21):
            c0,c1=kinds[(k+(i//7 if k==1 else 0))%3]
            p=V(-.72+1.44*((i%7+rng.uniform(.2,.8))/7),y+.06,-.24+.22*(i//7)+rng.uniform(-.06,.06))
            octa(M,p,.06,lambda q,d: mix(X(c0),X(c1),d[1]*.5+.5),rng,.12)
    for i,x in enumerate((-.62,-.22,.2,.62)):
        rod(M,(x,1.82,-.32),(x,1.66,-.36),.006,.006,ROPE,3,cap=False)
        c0,c1=kinds[i%3]
        if i%2:
            for j in range(3): leaves(M,(x,1.66-.06*j,-.37),.16,rng,["#5a6a30","#8a9a4a","#b0a860"],1,0,(0,.1,-1),.2)
        else:
            for j in range(9): octa(M,(x+rng.uniform(-.06,.06)*(1-j/11),1.66-.026*j,-.37+rng.uniform(-.04,.04)),.038,lambda q,d: mix(X(c0),X(c1),d[1]*.5+.5),rng)
    rod(M,(1.08,0,.05),(1.08,.24,.05),.14,.2,STRAW[0],9,(-.7,.2),cap=False)
    for i in range(7): fruit(M,rng,(1.08+rng.uniform(-.1,.1),.23,.05+rng.uniform(-.1,.1)),.055,"#8a1c30","#ff5a4a")

# ---------------- gate and lookout
def log(M,rng,a,b,r,col=None):
    a,b=V(*a),V(*b); d=norm(b-a); col=mix(*HONEY,rng.uniform(.05,.6)) if col is None else col
    u=norm(np.cross(d,V(0,1,0) if abs(d[1])<.8 else V(1,0,0))); w=np.cross(d,u); n=6
    ring=lambda p,k: p+(u*np.cos(k*2*np.pi/n)+w*np.sin(k*2*np.pi/n))*r
    for k in range(n):
        o=u*np.cos((k+.5)*2*np.pi/n)+w*np.sin((k+.5)*2*np.pi/n)
        face(M,[ring(a,k),ring(a,k+1),ring(b,k+1),ring(b,k)],o,col*(1+.1*o[1]),(-.6,.2))
    for p,s in ((a,-1),(b,1)): face(M,[ring(p,k) for k in range(n)],d*s,X("#d0a46a")*rng.uniform(.85,1.05),(-.3,.2))

def pyramid_roof(M,rng,c,half,h,cols,rows=5,sw=.34):
    c=V(*c); corners=[V(-half,0,-half),V(half,0,-half),V(half,0,half),V(-half,0,half)]
    top=c+V(0,h,0)
    for i in range(4):
        a,b=c+corners[i],c+corners[(i+1)%4]
        def pt(u,v,a=a,b=b):
            t=a+(top+(a-top)*.06); p0=top+(a-top)*.04; p1=top+(b-top)*.04
            p=(p0+(p1-p0)*u)*(1-v)+(a+(b-a)*u)*v
            return p+V(0,-.14*np.sin(np.pi*v)*h/1.3,0)
        slope(M,rng,pt,cols,rows,sw,under=False)
        face(M,[a,b,top+V(0,-.1,0)],V(0,-1,0),np.asarray(cols[0])*.5,(-.5,.3))
        beam(M,[pt(0,v)+V(0,.07,0) for v in np.linspace(0,1.03,5)],.13,DHONEY,rng)
    rod(M,top+V(0,-.1,0),top+V(0,.3,0),.09,.04,DHONEY,6); lump(M,top+V(0,.36,0),.11,lambda p,d: BRASS[1]*(.9+.2*d[1]),rng,0,.05)

def gate_timber(M,rng):
    cx,hw=3.95,.78
    for s in (-1,1):
        x=s*cx
        for i in range(9):   # fieldstone foot
            a=i*.698; stone(M,(x+np.cos(a)*.95,.14,np.sin(a)*.95),(.36,.24,.36),rng,moss=.35)
        obox(M,(x,2.55,0),(hw-.14,2.55,hw-.14),DHONEY*.55,paint=(-.6,.2))
        k=0; y=.3
        while y<5.0:
            for q in (-1,1):
                if k%2==0: log(M,rng,(x-hw-.14,y,q*(hw-.08)),(x+hw+.14,y,q*(hw-.08)),.165)
                else: log(M,rng,(x+q*(hw-.08),y,-hw-.14),(x+q*(hw-.08),y,hw+.14),.165)
            y+=.17; k+=1
        for dx in (-1,1):
            for dz in (-1,1): beam(M,[V(x+dx*.74,5.0,dz*.74),V(x+dx*.74,6.1,dz*.74)],.16,HONEY[0],rng)
        obox(M,(x,5.18,0),(.98,.08,.98),HONEY[0],jit=.01,rng=rng,paint=(-.6,.2))
        for dz in (-1,1):
            beam(M,[V(x-.82,5.72,dz*.84),V(x+.82,5.72,dz*.84)],.09,HONEY[1],rng)
            beam(M,[V(x+dz*.84,5.72,-.82),V(x+dz*.84,5.72,.82)],.09,HONEY[1],rng)
        pyramid_roof(M,rng,(x,6.05,0),1.18,1.25,TEAL,5,.4)
        window(M,rng,(x,3.25,-hw-.14),.2,.3,TEALC,flowers=False,shutters=False)
        arm_lantern(M,rng,(s*3.28,2.75,-hw-.08),.42,1.0)
        # an open door leaf, swung towards +Z
        h=V(s*3.08,0,hw+.14); d=norm(V(s*.14,0,1)); t=V(-d[2],0,d[0])*s
        yaw=np.arctan2(d[0],d[2])
        for i in range(9):
            w=2.85/9; p=h+d*(w*(i+.5)); top=4.0+.18*np.sin(np.pi*(i+.5)/9)
            obox(M,p+V(0,.12+(top-.12)/2,0),(.075,(top-.12)/2,w/2-.008),mix(*HONEY,rng.uniform(.2,.65)),yaw=yaw,paint=(-.55,.18))
        for side in (-1,1):
            o=t*side*.1
            for y in (.55,2.1,3.55):
                beam(M,[h+d*.02+o+V(0,y,0),h+d*2.86+o+V(0,y,0)],.14,DHONEY,rng)
                for i in range(6): obox(M,h+d*(.25+i*.47)+o*1.75+V(0,y,0),(.03,.03,.03),IRON[1],yaw=yaw,paint=(0,0))
            beam(M,[h+d*.15+o+V(0,.65,0),h+d*2.75+o+V(0,2.0,0)],.1,DHONEY,rng)
            beam(M,[h+d*.15+o+V(0,2.2,0),h+d*2.75+o+V(0,3.45,0)],.1,DHONEY,rng)
        for y in (.55,2.1,3.55): obox(M,h+V(0,y,0),(.11,.09,.11),IRON[0],paint=(0,0))
    # crossbeam, little roof, pennants and bell
    log(M,rng,(-3.6,5.02,0),(3.6,5.02,0),.2,HONEY[0]); log(M,rng,(-3.4,5.62,0),(3.4,5.62,0),.14,DHONEY)
    for x in (-2.4,-1.2,0,1.2,2.4): beam(M,[V(x,5.1,0),V(x,5.6,0)],.13,HONEY[0],rng)
    for side in (-1,1):
        def pt(u,v,side=side): return V(-3.25+6.5*u,6.12-.45*v+.04*(2*u-1)**2,side*.55*v)
        slope(M,rng,pt,TEAL,3,.45,under=True)
    beam(M,[V(-3.3,6.2,0),V(0,6.14,0),V(3.3,6.2,0)],.13,DHONEY,rng)
    for x in (-2.0,0,2.0):
        red=X("#b83430"); y=4.82
        beam(M,[V(x-.42,y,-.2),V(x+.42,y,-.2)],.06,DHONEY,rng)
        if x==0: y=4.82
        face(M,[V(x-.36,y,-.22),V(x+.36,y,-.22),V(x+.3,y-.3,-.23),V(x-.3,y-.3,-.23)],NF,red,(-.2,1.),both=True,sway=[0,0,.2,.2])
        face(M,[V(x-.3,y-.3,-.23),V(x+.3,y-.3,-.23),V(x,y-.58,-.24)],NF,red*.88,(-.2,1.),both=True,sway=[.2,.2,.5])
        for dz in (-.245,-.225):
            face(M,[V(x,y-.07,dz),V(x+.11,y-.2,dz),V(x,y-.34,dz),V(x-.11,y-.2,dz)],V(0,0,-1 if dz<-.23 else 1),OCHRE*1.15)
    bx,bz=-1.0,-.05
    rod(M,(bx,4.86,bz),(bx,4.74,bz),.02,.02,IRON[0],4,cap=False)
    brass=lambda y0,y1,r0,r1: rod(M,(bx,y0,bz),(bx,y1,bz),r0,r1,BRASS[1],10,(-.2,1.),cap=False)
    brass(4.34,4.4,.25,.2); brass(4.4,4.62,.2,.15); brass(4.62,4.72,.15,.07); lump(M,(bx,4.72,bz),.07,lambda p,d: BRASS[0],rng,0,.02); lump(M,(bx,4.33,bz),.06,lambda p,d: IRON[0],rng,0,.02)
    face(M,[V(bx+np.cos(a)*.24,4.36,bz+np.sin(a)*.24) for a in np.arange(10)*.628],V(0,-1,0),BRASS[0]*.5)
    for s in (-1,1):
        beam(M,[V(s*3.17,4.25,0),V(s*2.75,4.75,0),V(s*2.35,4.9,0)],.16,HONEY[0],rng)
        ivy(M,rng,[V(s*4.6,.3,-.98),V(s*4.3,1.4,-.99),V(s*4.65,2.4,-.98)],13,.5)
    tufts(M,rng,[(-5.0,0,-.8),(5.0,0,.8),(-3.0,0,-1.0),(3.0,0,-1.0),(-4.4,0,1.1),(4.4,0,-1.1)])

def lookout(M,rng):
    fl=4.35
    leg=lambda sx,sz,t: V(sx*(1.3-.3*t),t*fl,sz*(1.3-.3*t))
    for sx in (-1,1):
        for sz in (-1,1):
            stone(M,(sx*1.32,.1,sz*1.32),(.3,.2,.3),rng,moss=.35)
            beam(M,[leg(sx,sz,-.01),leg(sx,sz,.5),leg(sx,sz,1.0)],.2,HONEY[0],rng)
    for a,b in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
        for t0,t1 in ((.08,.5),(.54,.95)):
            beam(M,[leg(*a,t0),leg(*b,t1)],.09,DHONEY,rng); beam(M,[leg(*b,t0),leg(*a,t1)],.09,DHONEY,rng)
        beam(M,[leg(*a,.52),leg(*b,.52)],.11,HONEY[1],rng); beam(M,[leg(*a,.98),leg(*b,.98)],.17,DHONEY,rng)
    for i in range(10):
        x=-1.35+i*.27+.135; obox(M,(x,fl+.04,0),(.128,.05,1.35),mix(*HONEY,rng.uniform(.3,.85)),jit=.008,rng=rng,paint=(-.6,.2))
    for x in (-1.25,1.25):
        for z in (-1.25,1.25): beam(M,[V(x,fl,z),V(x*.99,fl+1.1,z*.99),V(x*.97,6.1,z*.97)],.13,HONEY[0],rng)
    # railing, open where the ladder arrives (+x side, towards the front)
    R=((V(-1.25,0,-1.25),V(1.25,0,-1.25)),(V(-1.25,0,-1.25),V(-1.25,0,1.25)),(V(-1.25,0,1.25),V(1.25,0,1.25)),(V(1.25,0,.2),V(1.25,0,1.25)))
    for a,b in R:
        for y,th in ((fl+.95,.1),(fl+.5,.07)): beam(M,[a+V(0,y,0),b+V(0,y,0)],th,HONEY[1],rng)
        n=max(1,int(np.linalg.norm(b-a)/.28))
        for i in range(1,n): p=a+(b-a)*i/n; beam(M,[p+V(0,fl+.08,0),p+V(0,fl+.93,0)],.055,HONEY[0],rng)
    # the ladder leans against the +x side
    lad=lambda z,t: V(2.05-.73*t,(fl+.9)*t,z)
    for z in (-.82,-.3): beam(M,[lad(z,-.01),lad(z,.5),lad(z,1.0)],.09,HONEY[1],rng)
    for i in range(15): t=(i+.7)/16; beam(M,[lad(-.84,t),lad(-.28,t)],.055,DHONEY,rng)
    pyramid_roof(M,rng,(0,5.9,0),1.7,1.05,MGREEN,6,.4)
    for x in (-1.22,1.22):
        for z in (-1.22,1.22):
            beam(M,[V(x,5.55,z),V(x*.72,5.98,z)],.08,HONEY[1],rng); beam(M,[V(x,5.55,z),V(x,5.98,z*.72)],.08,HONEY[1],rng)
    for a,b in R[:3]: beam(M,[a*.97+V(0,5.98,0),b*.97+V(0,5.98,0)],.13,DHONEY,rng)
    beam(M,[V(0,5.98,-1.2),V(0,5.98,1.2)],.1,DHONEY,rng)
    beam(M,[V(-1.2,5.6,-1.2),V(-1.45,5.68,-1.5)],.06,IRON[0],rng); lantern(M,(-1.45,5.38,-1.5),.95)
    face(M,[V(1.22,5.8,-1.27),V(.7,5.8,-1.27),V(.7,5.25,-1.3),V(.96,5.4,-1.3),V(1.22,5.25,-1.3)],NF,X("#b83430"),(-.2,1.),both=True,sway=[0,0,.3,.2,.3])
    crate_(M,rng,(-.7,fl+.08,.7),.7,.2)
    tufts(M,rng,[(-1.5,0,-1.1),(1.5,0,1.3),(-1.2,0,1.6)])

# ---------------- stone and the wild places
def boulder(M,c,r,rng,moss=.6,sub=1,cols=ROCK,jit=.2,yaw=None):
    """a faceted rock with moss on what looks up"""
    v,f=ico(sub); v=v*(1+rng.uniform(-jit,jit,len(v)))[:,None]; R=rot(rng.uniform(0,6.3) if yaw is None else yaw)
    r=np.asarray(r,float)*np.ones(3); P=(v*r)@R.T+np.asarray(c,float)
    tone=rng.uniform(.2,.85)
    for t in f:
        q=P[t]
        if q[:,1].max()<-.05: continue
        n=norm(np.cross(q[1]-q[0],q[2]-q[0]))
        if np.dot(n,q.mean(0)-c)<0: n=-n
        col=mix(*cols,np.clip(tone+rng.uniform(-.18,.18),0,1))*(.9+.14*n[1])
        col=mix(col,mix(*MOSS,rng.random()),smooth(.45,.85,n[1])*moss)
        face(M,q,n,col,(-.7,1.))

def waystone(M,rng):
    col=X("#a19c8e"); dk=col*.74
    half=lambda y: np.interp(y,[-.1,.2,.9,1.22,1.38,1.47,1.5],[.43,.41,.37,.33,.26,.16,.05])
    ys=[-.1,.2,.55,.9,1.15,1.22,1.38,1.47,1.5]; zf,zb=-.15,.14
    def quad_(a,b,c,d,n,cc): face(M,[a,b,c,d],n,cc,(-.6,1.))
    for y0,y1 in zip(ys,ys[1:]):
        w0,w1=half(y0),half(y1); tone=col*(.93+.1*rng.random())
        if .55<=y0 and y1<=1.15:
            for s in (-1,1): quad_(V(s*.25,y0,zf),V(s*w0,y0,zf),V(s*w1,y1,zf),V(s*.25,y1,zf),NF,tone)
        else: quad_(V(-w0,y0,zf),V(w0,y0,zf),V(w1,y1,zf),V(-w1,y1,zf),NF,tone)
        quad_(V(w0,y0,zb),V(-w0,y0,zb),V(-w1,y1,zb),V(w1,y1,zb),V(0,0,1),tone*.95)
        for s in (-1,1):
            a=V(s*w0,y0,zf); b=V(s*w1,y1,zf)
            quad_(a,V(s*w0,y0,zb),V(s*w1,y1,zb),b,norm(V(s,(w0-w1)/(y1-y0),0)),tone*.85)
    w=half(1.5); quad_(V(-w,1.5,zf),V(w,1.5,zf),V(w,1.5,zb),V(-w,1.5,zb),V(0,1,0),col*1.1)
    # the smooth sunk panel and its frame
    zr=zf+.045; smooth_c=X("#c9c3b0")
    face(M,[V(-.25,.55,zr),V(.25,.55,zr),V(.25,1.15,zr),V(-.25,1.15,zr)],NF,smooth_c)
    for a,b,n,cc in (((-.25,.55),(.25,.55),V(0,1,0),col*1.1),((.25,1.15),(-.25,1.15),V(0,-1,0),dk*.8),((-.25,1.15),(-.25,.55),V(1,0,0),dk),((.25,.55),(.25,1.15),V(-1,0,0),dk)):
        face(M,[V(a[0],a[1],zf),V(b[0],b[1],zf),V(b[0],b[1],zr),V(a[0],a[1],zr)],n,cc,(-.6,1.))
    # spiral above, a few notches below
    pts=[V(np.cos(a)*(.012+.0085*a),1.29+np.sin(a)*(.012+.0085*a),zf-.008) for a in np.linspace(0,4*np.pi,26)]
    for a,b in zip(pts,pts[1:]):
        d=norm(b-a); p=V(-d[1],d[0],0)*.011
        face(M,[a-p,b-p,b+p,a+p],NF,X("#585550"))
    for i in range(3): face(M,[V(-.1+i*.1,.42,zf-.004),V(-.06+i*.1,.47,zf-.004),V(-.02+i*.1,.42,zf-.004),V(-.06+i*.1,.37,zf-.004)],NF,dk)
    for x,z,r in ((-.34,-.1,.17),(.33,-.14,.14),(.3,.14,.17),(-.26,.18,.14),(.0,-.2,.09)):
        boulder(M,(x,.03,z),(r,r*.62,r*.85),rng,.9,0)
    leaves(M,(-.3,.3,-.17),.22,rng,["#4a6a2a","#6e8c38","#8aa646"],4,.06,(0,.5,-1),.02)
    tufts(M,rng,[(-.45,0,-.05),(.42,0,.02),(.1,0,.25)],5)

def noise3(p,seed=0.):
    x,y,z=p
    return (np.sin(x*1.9+seed)*np.sin(y*2.3+z*.9+seed*2)+np.sin(z*2.7+x*1.3+seed*3)*np.sin(y*1.7-x*.8)+.6*np.sin(x*4.1+y*3.3)*np.sin(z*3.7-y*2.9+seed))/2.6

def cave_mouth(M,rng,th={}):
    """th dresses the same opening, foot and lamp for another land (prop_caves.py): rock (lit, pale), moss (dark, light),
    bandmoss, rim=(colour, how much, glow), stone, turf=(dark, light, uv2) or None, timber=(post, brace) or None, green, dress(M,rng,far)"""
    far=FAR; K=13 if far else 23; t=np.linspace(0,1,K); ROCK_=th.get("rock",ROCK); MOSS_=th.get("moss",MOSS); rimc=th.get("rim")
    wood=th.get("timber",(HONEY[0]*.85,DHONEY,HONEY[0]*.9)); green=th.get("green",True)
    def arch(w,hw,top,z,y_low=0.):
        """profile from the left foot over the top to the right foot"""
        out=[]
        for u in t:
            a=np.pi*(1-u); c,s=np.cos(a),np.sin(a)
            x=w*np.sign(c)*abs(c)**.72; y=y_low+(top-y_low)*s**.66
            out.append(V(x,y,z))
        return out
    def rough(prof,amp,seed):
        out=[]
        for i,p in enumerate(prof):
            d=norm(p-V(0,1.2,p[2])); q=p+d*(noise3(p*1.3,seed)*amp+rng.uniform(-amp,amp)*.35)+V(0,0,rng.uniform(-amp,amp)*.6)
            if i==0 or i==K-1: q[1]=-.12
            out.append(q)
        return out
    # inner passage from the end wall to the mouth
    inner=[rough(arch(w,0,h,z,-.1),a,s) for w,h,z,a,s in ((1.62,3.2,2.3,.1,1),(1.82,3.55,1.1,.24,2),(1.7,3.35,-.2,.22,3),(1.92,3.68,-1.5,.2,4),(1.78,3.5,-2.5,.14,5),(1.74,3.46,-3.0,.06,6))]
    if far: inner=[inner[i] for i in (0,2,3,5)]
    rim=rough(arch(2.5,0,4.3,-3.08,-.1),.16,7)
    def band(A,B,tone,centre,inside,moss,lip=0.):
        for i in range(K-1):
            for tri in ((A[i],A[i+1],B[i+1]),(A[i],B[i+1],B[i])):
                q=np.array(tri); m=q.mean(0); n=norm(np.cross(q[1]-q[0],q[2]-q[0]))
                ref=V(0,1.6,m[2])-m if inside else m-V(0,1.3,np.clip(m[2],-2.2,1.6))
                if centre is not None: ref=centre
                if np.dot(n,ref)<0: n=-n
                strata=.5+.3*np.sin(m[1]*3.4+noise3(m,3)*3)
                col=mix(*ROCK_,np.clip(strata+rng.uniform(-.14,.14),0,1))*tone
                if moss: col=mix(col,mix(*MOSS_,rng.random()),min(1,smooth(.42,.8,n[1])*smooth(1.2,2.8,m[1])*moss))
                if lip: col=mix(col,rimc[0],rimc[1]*lip)
                face(M,q,n,np.clip(col,0,1),(-.75,1.),glow=rimc[2]*lip if lip else 0.)
    for k,(A,B) in enumerate(zip(inner,inner[1:])): band(A,B,((.13,.4,.8) if far else (.13,.25,.4,.58,.8))[k],None,True,0,(.75 if k==len(inner)-2 else 0.) if rimc else 0.)
    band(inner[-1],rim,1.04,NF,False,th.get("bandmoss",.3),1. if rimc else 0.)
    # the dark at the end: flat and unlit
    black=X("#07070b"); end=inner[0]
    for i in range(K-1):
        face(M,[V(0,-.12,2.2),V(end[i][0]*1.02,end[i][1]*1.02,2.2),V(end[i+1][0]*1.02,end[i+1][1]*1.02,2.2)],NF,black,occ=0)
    face(M,[V(-1.75,.012,-3.0),V(1.75,.012,-3.0),V(1.7,.012,0),V(-1.7,.012,0)],V(0,1,0),[EARTH[1]*.85,EARTH[1]*.85,EARTH[0]*.45,EARTH[0]*.45],(-.8,1.))
    face(M,[V(-1.7,.012,0),V(1.7,.012,0),V(1.6,.012,2.2),V(-1.6,.012,2.2)],V(0,1,0),[EARTH[0]*.45,EARTH[0]*.45,black,black],(-.3,1.))
    cave_rocks(M,rng,th)
    # old timber props
    for s in ((-1,1) if wood else ()):
        stone(M,(s*1.55,.08,-2.95),(.26,.16,.26),rng,moss=.3,yaw=0.)
        beam(M,[V(s*1.56,0,-2.98),V(s*1.5,1.3,-2.96),V(s*1.47,2.72,-2.95)],.27,wood[0],rng)
        beam(M,[V(s*1.5,2.1,-3.0),V(s*1.15,2.55,-3.02),V(s*.75,2.82,-3.02)],.15,wood[1],rng)
        beam(M,[V(s*1.55,0,-1.2),V(s*1.42,2.65,-1.2)],.2,wood[1]*.7,rng)
        obox(M,(s*1.47,2.6,-3.1),(.16,.06,.04),IRON[0],paint=(0,0))
    if wood:
        beam(M,[V(-1.92,2.86,-3.0),V(0,2.96,-3.05),V(1.92,2.88,-3.0)],.3,wood[2],rng)
        beam(M,[V(-1.55,2.72,-1.2),V(0,2.78,-1.2),V(1.55,2.72,-1.2)],.2,wood[1]*.7,rng)
        beam(M,[V(-.4,2.98,-3.14),V(.35,3.02,-3.14)],.06,IRON[1],rng)
    beam(M,[V(-1.47,2.38,-3.05),V(-1.18,2.42,-3.3)],.05,IRON[0],rng); lantern(M,(-1.18,2.12,-3.3),.95)
    # roots hanging from the lip of the capstone, and a little ivy on the shoulders
    g=np.random.default_rng(5)
    for x,L in ((-1.95,1.15),(-1.55,.6),(-.7,.75),(-.25,.4),(.55,.95),(.95,.5),(1.75,1.3),(2.1,.7)):
        if not green: break
        top=V(x,3.62+g.uniform(-.08,.08),-3.56); pts=[top+V(g.uniform(-.1,.1)*k,-L*k/4,-.1*np.sin(k*.8)) for k in range(5)]
        rc=X("#7a5838")*g.uniform(.75,1.1); limb(M,pts,np.linspace(.059,.012,5),lambda p,o,c=rc: c,3)
        limb(M,[pts[2],pts[2]+V(g.uniform(-.3,.3),-L*.3,0)],[.03,.008],lambda p,o,c=rc: c*1.1,3)
    for x0,x1,y,z in (((-3.3,-2.3,3.6,-3.45),(2.1,3.1,3.2,-3.35)) if green else ()):
        ivy(M,rng,[V(x0,y+.25,z+.2),V((x0+x1)/2,y,z),V(x1,y-.55,z)],22,.44)
    for x,z in ((-2.6,-3.75),(2.7,-3.7),(-4.0,.0),(3.95,-.4),(-1.85,-3.6),(1.9,-3.55),(3.3,3.4),(-3.4,3.6),(.3,4.75)):
        if green: blades_(M,rng,(x,0,z),7)
    if "dress" in th: th["dress"](M,np.random.default_rng(311),far)

FAR=0   # set by the stand-in pass
def cushion(M,g,v,f,seg=11,rings=(.5,.83,1.),th=.34,turf=None):
    """a thick pad of moss lying on the top of a rock, following it, its edge hanging over"""
    T_=v[f]; fn=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); area=np.linalg.norm(fn,axis=1); ny=np.abs(fn[:,1])/(area+1e-9)
    a,b,c=T_[:,0],T_[:,1],T_[:,2]
    den=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]); ok=np.abs(den)>1e-6
    def top(x,z):
        u=((b[ok,2]-c[ok,2])*(x-c[ok,0])+(c[ok,0]-b[ok,0])*(z-c[ok,2]))/den[ok]
        w=((c[ok,2]-a[ok,2])*(x-c[ok,0])+(a[ok,0]-c[ok,0])*(z-c[ok,2]))/den[ok]
        hit=(u>=-1e-3)&(w>=-1e-3)&(u+w<=1.001)
        if not hit.any(): return None,0.
        y=u*a[ok,1]+w*b[ok,1]+(1-u-w)*c[ok,1]; i=np.where(hit)[0][np.argmax(y[hit])]; return y[i],ny[ok][i]
    up=(ny>.75)&(T_[:,:,1].mean(1)>v[:,1].max()-.8)
    if not up.any(): return
    o=(T_[up].mean(1)*area[up][:,None]).sum(0)/area[up].sum()
    P=[];C=[]; y0,_=top(o[0],o[2])
    if y0 is None: return
    g0,g1,cover=turf or (X("#42602a"),X("#7a9a3a"),_RK.COVER)
    P.append(V(o[0],y0+th*1.15,o[2])); C.append(mix(g0,g1,.9))
    reach=[]
    for k in range(seg):
        an=k*2*np.pi/seg; d=V(np.cos(an),0,np.sin(an)); t=.1; y=y0
        while t<3.6:
            yy,n_=top(o[0]+d[0]*(t+.14),o[2]+d[2]*(t+.14))
            if yy is None or n_<.55 or abs(yy-y)>.4: break
            y=yy; t+=.14
        reach.append(t*g.uniform(.86,1.))
    reach=[.5*reach[k]+.25*(reach[k-1]+reach[(k+1)%seg]) for k in range(seg)]   # no points in the outline
    for j,q in enumerate(rings):
        for k in range(seg):
            an=k*2*np.pi/seg; x,z=o[0]+np.cos(an)*reach[k]*q,o[2]+np.sin(an)*reach[k]*q; y,_=top(x,z); y=y0 if y is None else y
            P.append(V(x,y+th*(1.05-.55*q**3)*g.uniform(.88,1.12),z)); C.append(mix(g0,g1,np.clip(1-q*.75+g.uniform(0,.45),0,1)))
    base=1+(len(rings)-1)*seg
    for k in range(seg):   # the drooping edge
        an=k*2*np.pi/seg; e=P[base+k]; out=V(np.cos(an),0,np.sin(an))
        P.append(e+out*g.uniform(.1,.15)-V(0,th*.8+g.uniform(.06,.12),0)); C.append(g0*.82)
    n=len(rings)+1; F=[(0,1+(k+1)%seg,1+k) for k in range(seg)]
    for j in range(n-1):
        for k in range(seg):
            i,i2=1+j*seg+k,1+j*seg+(k+1)%seg; F+=[(i,i2,i2+seg),(i,i2+seg,i+seg)]
    P=np.array(P); F=np.array(F); N=np.zeros_like(P)
    fnn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); fnn*=np.where(np.einsum("ij,ij->i",fnn,P[F].mean(1)-(o-V(0,.6,0)))<0,-1,1)[:,None]
    for i in range(3): np.add.at(N,F[:,i],fnn)
    N=norm(N); M.add(P,M._orient(P,F,N),N,C,(0,0),uv2=cover)

def cave_rocks(M,rng,th={}):
    """big rounded boulders and shelves round the passage, as rock_a..c are built, moss and grass on top"""
    stonec=_RK.stone(*th.get("stone",("#55586a","#8d897f","#bdb6a0",5.5,"#a89a80")))
    turf=th.get("turf",(X("#42602a"),X("#7a9a3a"),_RK.COVER)); MOSS_=th.get("moss",MOSS)
    def col(p,n):
        q=stonec(p,n)
        q=mix(q,mix(*MOSS_,.5+.5*np.sin(p[0]*2.1+p[2]*1.7)),smooth(.55,.9,n[1])*smooth(.8,2.,p[1])*.55)
        if abs(p[0])<2.5 and p[1]<4.0 and -2.95<p[2]<2.4: q=q*np.interp(p[2],[-2.95,-1.5,.5,2.4],[.8,.45,.2,.13])
        return q
    g=np.random.default_rng(41); pg=np.random.default_rng(7)
    def worn(half,big):
        """a boulder's planes: a box with its corners and upright edges well rounded off"""
        half=np.asarray(half,float); P=[]
        for ax in range(3):
            for s in (-1,1):
                n=np.zeros(3); n[ax]=s; n=norm(n+g.normal(0,.09,3)); P.append((n,abs(n[ax])*half[ax]*g.uniform(.95,1.06)))
        for sx in (-1,1):
            for sz in (-1,1):
                n=norm(V(sx/half[0],1/half[1],sz/half[2])); P.append((n,np.dot(np.abs(n),half)*g.uniform(.72,.82)))
            n=norm(V(sx/half[0],1/half[1],0)); P.append((n,np.dot(np.abs(n),half)*g.uniform(.82,.9)))
        for ax,sg in (((0,-1),(0,1),(2,-1),(2,1)) if big else ()):   # each broad side bellies out in three planes
            n=np.zeros(3); n[ax]=sg
            for tip in (V(0,.55,0),V(0,0,.55)*(1 if g.random()<.5 else -1) if ax==0 else V(.55,0,0)*(1 if g.random()<.5 else -1)):
                m=norm(n+tip); P.append((m,np.dot(np.abs(m),half)*g.uniform(.82,.9)))
        if FAR: P=[(n,d) for n,d in P if max(abs(n))>.9 or n[1]>.45 and abs(n[2])>.3 or abs(n[1])<.1 and min(abs(n[0]),abs(n[2]))>.3]
        return _RK.faces_of(P,(0,0,0))
    def put(c,half,yaw=0.,roll=0.,moss=0.,cuts=4,pitch=0.,faces=None,big=False,pad=False):
        f=worn(half,big) if faces is None else faces
        if not FAR:
            i=len(M.v); n0=M.count; _RK.block(M,V(*c),half,g,col,yaw,pitch,roll,bevel=.46,cuts=cuts,paint=(-.75,1.),faces=f)
            if pad and turf: cushion(M,pg,M.v[i],M.f[i]-n0,turf=turf)
            return
        R=_RK._rot(yaw,pitch,roll)
        for n,on in f:   # flat faces when far; the tops take the green of the turf they lose
            w=on@R.T+np.asarray(c,float); nn=R@n; q=np.clip([col(p,nn) for p in w],0,1)
            if nn[1]>.62 and c[1]>1 and not pad and turf: q=np.array([mix(x,mix(turf[0],turf[1],.4) if "turf" in th else X("#557628"),.6*min(1.,moss*2)) for x in q])
            face(M,w,nn,q,(-.75,1.))
        if pad and pad!=2 and turf:
            v=np.concatenate([on@R.T+np.asarray(c,float) for n,on in f]); F=[]; k=0
            for n,on in f: F+=[(k,k+i,k+i+1) for i in range(1,len(on)-1)]; k+=len(on)
            cushion(M,pg,v,np.array(F),7,(.6,1.),.4,turf=turf)
    # two great boulders a side, leaning on each other, and the capstone across them
    put((-3.0,1.75,-2.0),(1.24,2.4,1.5),.1,-.08,.4,big=True)
    put((-3.0,1.3,.7),(1.22,1.95,1.9),-.14,-.05,.4,big=True)
    put((2.95,1.4,-2.05),(1.14,1.95,1.45),-.12,.07,.4,big=True)
    put((3.02,1.8,.45),(1.2,2.4,1.95),.12,.1,.4,big=True)
    put((-.15,4.5,-.55),(3.15,1.0,2.95),.015,-.06,1.,big=True,pad=True)
    for c,half in (((2.75,3.55,-.7),(.8,.6,1.5)),((-2.75,3.6,-.6),(.75,.6,1.45))): put(c,half,.1,0,0.,2)   # wedged under the capstone
    # the back: one long slope down to the ground, to lie against a hillside
    planes=[(V(0,-1,0),.4),(V(0,0,-1),-2.25),(norm(V(0,1,1.55)),(4.7+2.25*1.55)/np.hypot(1,1.55)),(V(0,1,0),4.75),
            (norm(V(-1,.42,0)),(3.75)/np.hypot(1,.42)),(norm(V(1,.45,0)),(3.7)/np.hypot(1,.45)),(V(0,0,1),4.55),
            (norm(V(-.8,.8,.7)),4.75),(norm(V(.85,.75,.6)),4.65),(norm(V(-.75,.2,1)),4.35),(norm(V(.8,.25,1)),4.3)]
    put((0,0,0),(3.6,2.4,1.2),faces=_RK.faces_of(planes,(0,1.,3.)),moss=1.,pad=True)
    # shelves and shoulders
    for c,half,yaw,roll,moss in (((-3.1,.55,-2.75),(1.0,.8,.8),.35,.05,1.),((3.05,.4,-2.85),(.9,.65,.72),-.4,-.06,1.),((-2.25,3.95,-2.55),(.95,.55,.85),.2,-.28,1.),
            ((2.2,3.55,-2.3),(1.0,.62,.95),-.25,.3,1.),((.7,5.3,-.3),(1.45,.42,1.25),.3,.06,1.),((-1.65,4.85,1.2),(1.35,.55,1.2),-.35,-.18,1.),
            ((3.05,1.05,2.35),(.85,1.25,1.0),.4,.12,.3),((-3.1,.9,2.4),(.85,1.1,1.0),-.4,-.1,.3),((.9,.75,3.95),(1.2,.6,.65),.2,.05,.5),((-2.4,2.3,2.0),(1.1,1.4,.95),.3,-.1,.6),((2.3,2.2,2.0),(1.1,1.35,.9),-.3,.1,.6)):
        if not (FAR and (c[2]==2.0 or c[1]>3.5 and abs(c[0])>2)): put(c,half,yaw,roll,moss*.45,3,pad=2 if moss==1. and c[1]>2 else False)
    if FAR: return
    for c,r in (((-2.35,.17,-3.55),.34),((2.3,.14,-3.6),.28),((-1.6,.2,4.35),.42),((-1.15,5.45,-2.3),.42)):
        put(c,(r,r*.7,r*.85),g.uniform(0,3),g.uniform(-.2,.2),.4 if c[1]>1 else 0.,2)

def block(M,rng,c,half,yaw=0.,moss=0.):
    """a rough squared wall stone"""
    col=mix(*STONE,rng.uniform(.1,.95))
    if rng.random()<moss: col=mix(col,mix(*MOSS,rng.random()),.55)
    obox(M,c,half,col,yaw=yaw+rng.uniform(-.05,.05),roll=rng.uniform(-.025,.025),jit=.13,rng=rng,paint=(-.7,1.),skip=((1,-1),))

def ruin_wall(M,rng,a,b,hts,holes=(),th=.23,bh=.3):
    """courses of stones from a to b (ground points); hts: heights along it; holes: (s0,s1,y0,y1) in metres"""
    a,b=V(*a),V(*b); L=np.linalg.norm(b-a); d=(b-a)/L; yaw=np.arctan2(-d[2],d[0])
    ht=lambda s: np.interp(s/L,np.linspace(0,1,len(hts)),hts)
    for r in range(int(max(hts)/bh)+1):
        s=0.; y=r*bh
        while s<L-.05:
            w=rng.uniform(.46,.8) if s>0 or r%2==0 else .34
            e=min(s+w,L)
            if L-e<.2: e=L
            m=(s+e)/2
            top=ht(m)+rng.uniform(-.12,.12)
            if y+bh*.6<=top:
                cut=[(s,e)]
                for h0,h1,y0,y1 in holes:
                    if y+bh>y0+.05 and y<y1-.05:
                        cut=[q for p0,p1 in cut for q in ((p0,min(p1,h0)),(max(p0,h1),p1)) if q[1]-q[0]>.08]
                for p0,p1 in cut:
                    c=a+d*(p0+p1)/2+V(0,y+bh/2,0)
                    block(M,rng,c,((p1-p0)/2-.008,bh/2-.004,th*rng.uniform(.92,1.08)),yaw,.3 if r==0 or y+bh*1.6>top else .04)
            s=e
    for h0,h1,y0,y1 in holes:
        P=lambda s,y: a+d*s+V(0,y,0)
        for y,need in ((y0,y0),(y1,y1)):
            if need>0 and need<ht((h0+h1)/2)+.2:
                beam(M,[P(h0-.16,y),P((h0+h1)/2,y+rng.uniform(-.02,.02)),P(h1+.16,y)],.17 if y==y1 else .13,DHONEY*.9,rng)

def balance(M,rng,at,s=1.):
    """the toll keeper's big balance"""
    at=V(*at); br=lambda p,n: BRASS[1]*(.8+.3*n[1])
    obox(M,at+V(0,.05,0)*s,(.28*s,.05*s,.17*s),DHONEY)
    limb(M,[at+V(0,.1,0)*s,at+V(0,.45,0)*s,at+V(0,.82,0)*s],[.075*s,.04*s,.035*s],br,6)
    lump(M,at+V(0,.93,0)*s,.06*s,lambda p,d: BRASS[1]*(.9+.2*d[1]),rng,0,.03)
    ends=[at+V(-.55,.92,0)*s,at+V(.55,.76,0)*s]
    limb(M,[ends[0],at+V(0,.86,0)*s,ends[1]],[.022*s,.032*s,.022*s],br,5)
    for e in ends:
        lo=e+V(0,-.46,0)*s; ring=[lo+V(np.cos(a)*.21,0,np.sin(a)*.21)*s for a in np.arange(9)*2*np.pi/9]
        for i in (0,3,6): rod(M,e,ring[i],.006*s,.006*s,IRON[1],3,cap=False)
        for i in range(9):
            p,q=ring[i],ring[(i+1)%9]; m=lo+V(0,-.07,0)*s
            face(M,[p,q,m],norm((p+q)/2-m+V(0,.3,0)),BRASS[1]*(.85+.2*(i%2)),both=True)
    for k in range(3): rod(M,at+V(.55,.3+.05*k,0)*s,at+V(.55,.35+.05*k,0)*s,(.09-.02*k)*s,(.09-.02*k)*s,IRON[0],7)

def toll_ruin(M,rng):
    hx,hz=3.77,3.02
    # front, with the door gap (1.8 m) in the middle
    ruin_wall(M,rng,(-hx-.23,0,-hz),(-.92,0,-hz),(2.2,2.5,1.9,2.5,2.3),holes=((.9,1.8,.9,1.9),))
    ruin_wall(M,rng,(.92,0,-hz),(hx+.23,0,-hz),(2.4,2.1,2.2,1.2,.9),holes=((.85,1.75,.9,1.9),))
    ruin_wall(M,rng,(-hx,0,-hz+.24),(-hx,0,hz-.24),(2.2,1.6,1.1,1.9,2.6))
    ruin_wall(M,rng,(hx,0,-hz+.24),(hx,0,hz-.24),(.9,.7,1.5,2.0,1.5),holes=((3.4,4.3,.9,1.8),))
    ruin_wall(M,rng,(-hx-.23,0,hz),(hx+.23,0,hz),(2.9,3.0,2.5,1.4,.65,1.1,1.8,1.5),holes=((1.2,2.1,1.0,2.0),))
    # door posts, one still with half a lintel
    for x,h in ((-.98,2.45),(.98,2.15)):
        beam(M,[V(x,0,-hz),V(x*1.02,h/2,-hz),V(x,h,-hz)],.24,DHONEY,rng)
    beam(M,[V(-1.2,2.32,-hz-.02),V(-.3,2.28,-hz-.02),V(.15,2.02,-hz-.04)],.2,DHONEY,rng)
    # the standing chimney at the back corner
    x,z=-2.55,hz+.05; y=0.; r=0
    obox(M,(x,2.6,z),(.34,2.6,.3),STONE[0]*.65,paint=(-.7,1.))
    while y<5.3:
        w=.55 if y<2.6 else .42
        for k,(dx,dz) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
            off=.04 if (k+r)%2 else -.04
            block(M,rng,(x+dx*w*.5+(off if r%2 else 0),y+.165,z+dz*w*.45),(w*.52,.168,w*.47),0,.12 if y<1 else .03)
        y+=.33; r+=1
    obox(M,(x,y+.06,z),(.55,.08,.5),STONE[1],jit=.07,rng=rng,paint=(-.6,1.))
    for dx in (-.2,.22): obox(M,(x+dx,y+.22,z),(.13,.1+dx*.15,.13),STONE[0],jit=.15,rng=rng,paint=(-.6,1.))
    # hearth
    face(M,[V(x-.4,.1,z-.56),V(x+.4,.1,z-.56),V(x+.4,.85,z-.56),V(x-.4,.85,z-.56)],NF,X("#171216"))
    beam(M,[V(x-.6,.92,z-.6),V(x+.6,.94,z-.6)],.18,DHONEY*.8,rng)
    for s in (-1,1):
        for j in range(3): block(M,rng,(x+s*.5,.14+j*.28,z-.55),(.13,.14,.1))
    # flagged floor, rubble and fallen beams
    for i in range(26):
        px,pz=rng.uniform(-3.2,3.2),rng.uniform(-2.5,2.5); r_=rng.uniform(.25,.5); c=mix(*STONE,rng.uniform(.2,.75))
        face(M,[V(px+np.cos(a)*r_*rng.uniform(.7,1.1),.012+i*.0004,pz+np.sin(a)*r_*rng.uniform(.6,1)) for a in np.arange(6)*1.047],V(0,1,0),c,(-.7,1.))
    for c,n in (((2.8,0,-1.0),5),((-3.0,0,-.9),3),((1.0,0,2.45),5),((4.35,0,-2.2),3),((-4.35,0,1.0),3),((-1.6,0,-3.55),3),((2.2,0,-3.6),3)):
        for i in range(n):
            boulder(M,V(*c)+V(rng.normal(0,.28),.07,rng.normal(0,.22)),(rng.uniform(.14,.27),rng.uniform(.1,.17),rng.uniform(.14,.24)),rng,.4,0,STONE)
    for a,b,w in (((3.55,1.5,1.6),(1.2,.12,.3),.24),((-3.55,1.3,1.8),(-.9,.14,1.0),.22),((1.4,.12,-.9),(3.2,.2,1.9),.2),((-3.6,2.45,2.75),(-.6,.3,2.0),.19)):
        beam(M,[V(*a),(V(*a)+V(*b))/2+V(0,-.05,0),V(*b)],w,mix(DHONEY,CHAR[1],.3),rng)
        obox(M,V(*b),(w*.3,w*.5,w*.25),HONEY[0],yaw=1.,roll=.5)
    # counter and scale, facing whoever walks in
    for i in range(5):
        block(M,rng,(.5+i*.44,.2,.75),(.21,.2,.34)); block(M,rng,(.6+i*.42,.58,.75),(.2,.18,.33))
    obox(M,(1.4,.82,.75),(1.2,.07,.46),STONE[1]*1.05,jit=.03,rng=rng,paint=(-.6,1.))
    balance(M,rng,(1.15,.89,.75),1.0)
    for k in range(9): rod(M,(1.95+rng.uniform(-.2,.25),.895+.012*(k%3),.62+rng.uniform(-.15,.25)),(1.95+rng.uniform(-.2,.25),.92+.012*(k%3),.62+rng.uniform(-.15,.25)) if False else (2.0+.05*(k%4),.915+.018*(k%3),.55+.07*(k//2)),.05,.05,BRASS[1],6)
    sign(M,rng,(-1.05,2.2,-hz-.2),"#80476c")
    for p,n in (([V(-3.9,.1,-3.3),V(-3.4,1.2,-3.32),V(-3.8,2.3,-3.3),V(-3.0,2.45,-3.3)],40),([V(4.04,.1,1.5),V(4.05,1.0,.8),V(4.03,1.6,1.5)],18),([V(1.0,.1,-3.3),V(1.2,1.0,-3.32),V(.95,2.0,-3.3)],14),
               ([V(-2.3,.3,2.6),V(-2.8,1.8,2.62),V(-2.4,3.0,2.65),V(-2.6,3.9,2.68)],26),([V(2.6,.1,3.3),V(2.9,1.0,3.3),V(2.5,1.7,3.3)],16)):
        ivy(M,rng,p,n,.45)
    for _ in range(11):
        a=rng.uniform(0,6.3); blades_(M,rng,(np.cos(a)*4.3,0,np.sin(a)*3.6 if np.sin(a)>-.7 else 3.3),6)
    for p in ((-1.4,0,1.6),(3.0,0,.4),(-3.1,0,-2.3),(.4,0,2.6)): blades_(M,rng,p,8)

def kiln_ruin(M,rng):
    R,H_=2.15,2.35; na,nb=22,7
    jit=rng.uniform(-1,1,(na+1,nb+1,3)); jit[na]=jit[0]
    def pt(i,j,k=1.):
        a=2*np.pi*i/na; b=(j/nb)*1.36
        p=V(np.cos(a)*R*np.cos(b)**.75,H_*np.sin(b)/np.sin(1.36),np.sin(a)*R*np.cos(b)**.75)*V(k,1 if k==1 else .9,k)
        return p+jit[i%na,j]*V(.08,.06 if j else 0,.08)+(V(0,-.08,0) if j==0 else 0)
    # the fallen part: towards the front right
    def gone(i,j):
        if not 0<=j<nb: return j>=nb
        a=(2*np.pi*(i+.5)/na)%(2*np.pi); d=abs((a-np.radians(290)+np.pi)%(2*np.pi)-np.pi)
        depth={0:.22,1:.34,2:.5,3:.72,4:.98,5:1.35,6:1.8}[j]
        return d<depth+.14*np.sin(i*2.7+j*1.9)
    clay=(X("#8a5238"),X("#bc8058")); inside=X("#140f12")
    for i in range(na):
        for j in range(nb):
            if gone(i,j): continue
            q=[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)]; m=np.mean(q,0); n=norm(m-V(0,.3,0))
            c=mix(*clay,rng.random()) if rng.random()>.3 else mix(*STONE,rng.random())
            if j>=4 and rng.random()<.6: c=mix(c,CHAR[1],rng.uniform(.3,.7))
            if j<2 and rng.random()<.25: c=mix(c,mix(*MOSS,rng.random()),.6)
            face(M,q,n,[c*.88,c*.88,c*1.05,c*1.05],(-.85,1.))
            qi=[pt(i,j,.84),pt(i+1,j,.84),pt(i+1,j+1,.84),pt(i,j+1,.84)]
            face(M,qi,-n,mix(inside,X("#3a241c"),rng.random()*(1-j/nb)),(-.6,1.))
            for (e0,e1),ni,nj in (((0,1),i,j-1),((1,2),i+1,j),((2,3),i,j+1),((3,0),i-1,j)):
                if nj<0 or (nj<nb and not gone(ni%na,nj)): continue
                e=[q[e0],q[e1],qi[e1],qi[e0]]; en=norm((q[e0]+q[e1])/2-m)
                face(M,e,en,mix(*clay,rng.random())*.8,(-.85,1.),both=True)
    # smoke hole collar, cracks and vent holes
    for i in range(na):
        if gone(i,nb-1): continue
        p=pt(i+.0,nb) if False else (pt(i,nb)+pt(i+1,nb))/2
        boulder(M,p,(.2,.13,.2),rng,0,0,(CHAR[1],STONE[0]))
    for i0,j0 in ((2,0),(7,1),(12,0),(9,3)):
        if gone(i0,j0): continue
        pts=[]; i,j=float(i0),j0
        while j<min(j0+4,nb) and not gone(int(i)%na,j):
            pts.append((pt(int(i),j)*(1-(i%1))+pt(int(i)+1,j)*(i%1))*V(1.018,1.005,1.018)); i+=rng.uniform(-.7,.7); i%=na; j+=1
        for a,b in zip(pts,pts[1:]):
            m=a*.5+b*.5+V(rng.uniform(-.1,.1),0,rng.uniform(-.1,.1))
            beam(M,[a,m*1.01,b],.035,X("#2c1c18"),rng)
    for a in (.5,1.5,2.6,3.5,4.2):
        p=V(np.cos(a)*(R+.04),.28,np.sin(a)*(R+.04)); n=norm(p*V(1,0,1)); t=V(-n[2],0,n[0])
        face(M,[p-t*.13+V(0,-.12,0),p+t*.13+V(0,-.12,0),p+t*.1+V(0,.14,0),p-t*.1+V(0,.14,0)],n,inside)
    for i in range(20):
        a=2*np.pi*i/20+.1
        if gone(int(a/(2*np.pi)*na)%na,0): continue
        stone(M,(np.cos(a)*(R+.08),.09,np.sin(a)*(R+.08)),(.28,.18,.28),rng,moss=.3)
    face(M,[V(np.cos(a)*2.05,.012,np.sin(a)*2.05) for a in np.arange(14)*2*np.pi/14],V(0,1,0),X("#1c1618"),(-.6,1.))
    for i in range(12):
        a=np.radians(290)+rng.uniform(-.55,.55); r_=rng.uniform(1.5,2.8); s=rng.uniform(.14,.34)
        boulder(M,(np.cos(a)*r_,s*.4,np.sin(a)*r_),(s,s*.6,s*.8),rng,.2,0,clay if i%3 else STONE)
    for i in range(9):
        p=V(rng.uniform(-.7,1.1),.12+rng.uniform(0,.2),rng.uniform(-1.5,.2)); d=norm(V(rng.uniform(-1,1),rng.uniform(-.1,.4),rng.uniform(-1,1)))*.5
        log(M,rng,p-d,p+d,.09,CHAR[0]*rng.uniform(1,1.6))
    # charred logs stacked beside it
    for r,cnt in enumerate((5,4,3)):
        for i in range(cnt):
            z=(i-(cnt-1)/2)*.27+.3; y=.13+r*.23
            a=V(-3.45+rng.uniform(-.08,.08),y,z); b=V(-2.45+rng.uniform(-.08,.08),y,z+.55*0)
            rod(M,a,b,.135,.125,mix(*CHAR,rng.uniform(0,.55)),7,(-.9,.2),cap=False)
            for p,s in ((a,-1),(b,1)):
                face(M,[p+V(0,np.sin(q)*.125,np.cos(q)*.125) for q in np.arange(7)*2*np.pi/7],V(s,0,0),mix(*CHAR,rng.uniform(.3,1)))
                face(M,[p+V(s*.004,np.sin(q)*.05,np.cos(q)*.05) for q in np.arange(5)*2*np.pi/5],V(s,0,0),X("#8a6a50"))
    for z in (-.42,1.02): beam(M,[V(-2.95,-.1,z),V(-2.95,.65,z+(.03 if z>0 else -.03))],.1,DHONEY,rng)
    for x,z in ((-2.6,-1.2),(-3.4,1.3),(2.3,1.0),(.5,2.5),(-1.6,2.1),(2.2,-.4)): blades_(M,rng,(x,0,z),7)

def charred(M,rng,pts,w):
    beam(M,pts,w,mix(*CHAR,rng.uniform(0,.45)),rng,paint=(-.9,.12))
    a,b=V(*pts[0]),V(*pts[-1])
    for i in range(int(np.linalg.norm(b-a)*.45)):   # cracked scales
        p=a+(b-a)*rng.uniform(.08,.92); p=V(*pts[len(pts)//2])*0+p
        obox(M,p+V(0,0,-w*.5),(w*.22,w*.3,.012),mix(CHAR[0],CHAR[1],rng.random()),roll=rng.uniform(-.4,.4),paint=(-.6,.3))
def stub(M,rng,p,w):
    for i in range(3):
        o=V(rng.uniform(-.3,.3)*w,0,rng.uniform(-.3,.3)*w)
        face(M,[V(*p)+o+V(-w*.2,-.05,0),V(*p)+o+V(w*.2,-.05,0),V(*p)+o+V(rng.uniform(-.05,.05),rng.uniform(.12,.3),0)],NF,CHAR[0],both=True)

def burnt_cabin(M,rng):
    hx,hz,ev,rg=2.5,2.0,2.35,3.75
    for i in range(30):   # footing stones along the walls
        if i%3==2: continue
        if i<10: p=(-hx+i*.55,.1,-hz)
        elif i<20: p=(-hx+(i-10)*.55,.1,hz)
        else: p=((-hx if i<25 else hx),.1,-hz+.65+((i-20)%5)*.65)
        if i in (4,5): continue
        stone(M,p,(.36,.17,.24),rng,moss=.25,col=mix(STONE[0],CHAR[1],rng.random()*.5),yaw=0.)
    for x,z,h in ((-hx,-hz,2.35),(-hx,hz,2.35),(hx,-hz,2.35),(hx,hz,2.35),(0,hz,2.3),(.2,-hz,.9),(-1.25,hz,2.3)):
        charred(M,rng,[V(x,0,z),V(x+rng.uniform(-.03,.03),h/2,z),V(x,h,z)],.24)
        if h<2: stub(M,rng,(x,h,z),.24)
    charred(M,rng,[V(-hx-.15,ev,hz),V(0,ev-.07,hz),V(hx+.15,ev,hz)],.2)
    charred(M,rng,[V(-hx-.15,ev,-hz),V(-1.2,ev-.05,-hz),V(-.35,ev-.2,-hz)],.19); stub(M,rng,(-.35,ev-.2,-hz),.18)
    for x in (-hx,hx):   # the two trusses
        charred(M,rng,[V(x,ev,-hz-.2),V(x,ev-.08,0),V(x,ev,hz+.2)],.22)
        for s in (-1,1): charred(M,rng,[V(x,ev-.12,s*(hz+.42)),V(x,(ev+rg)/2-.08,s*hz*.52),V(x,rg-.02,0)],.19)
        charred(M,rng,[V(x,ev,0),V(x,rg-.1,0)],.16)
        for s in (-1,1): charred(M,rng,[V(x,ev,0),V(x,ev+.6,s*1.05)],.11)
        charred(M,rng,[V(x,.9,-hz),V(x,ev-.1,-hz*.3)],.13)
    charred(M,rng,[V(-hx-.35,rg,0),V(-.4,rg-.12,0),V(hx+.35,rg,0)],.22)
    for x,z,v in ((-1.5,1,1.),(-.55,1,.8),(.6,1,.45),(1.55,1,1.),(-1.55,-1,.55),(1.5,-1,.3)):   # what is left of the rafters
        a=V(x,rg-.05,0); b=V(x+rng.uniform(-.08,.08),ev-.1,z*(hz+.35)); e=a+(b-a)*v
        charred(M,rng,[a,(a+e)/2,e],.12)
        if v<1: stub(M,rng,e+V(0,-.1,0),.12)
    # half a wall at the back, and a piece of the left one
    for i in range(7):
        y=.34+i*.29; e=hx-[0,.1,.5,.3,1.3,2.0,2.9][i]*1.05
        charred(M,rng,[V(-hx,y,hz-.02),V(e,y+rng.uniform(-.05,.05),hz-.02)],.255)
    for i in range(5):
        y=.34+i*.27; e=[-1.3,-.6,.1,.7,1.5][i]
        charred(M,rng,[V(-hx+.01,y,hz),V(-hx+.01,y,e)],.235)
    # ash floor, fallen timbers, a blackened stove stone
    face(M,[V(np.cos(a)*2.6*rng.uniform(.85,1.1),.014,np.sin(a)*1.95*rng.uniform(.85,1.05)) for a in np.arange(14)*2*np.pi/14],V(0,1,0),X("#3a3436"),(-.9,1.))
    for i in range(12):
        px,pz=rng.uniform(-2,2),rng.uniform(-1.6,1.6); a=rng.uniform(0,6.3); l=rng.uniform(.1,.35)
        obox(M,(px,.06,pz),(l,.035,.06),mix(*CHAR,rng.random()) if i%4 else X("#8a8488"),yaw=a,roll=rng.uniform(-.2,.2),paint=(-.8,.3))
    for a,b in (((-1.8,.12,-.6),(.6,.14,.9)),((1.9,.9,1.6),(.8,.12,-.7)),((-.3,.12,-1.1),(1.7,.2,-1.5)),((.7,.12,-2.45),(-.8,.1,-2.6))):
        charred(M,rng,[V(*a),V(*b)],.19)
    for dx,y,dz in ((0,.18,0),(.35,.14,.05),(.12,.44,.02),(-.3,.12,-.05)): boulder(M,(1.6+dx,y,1.3+dz),(.24,.18,.24),rng,0,0,(CHAR[1],STONE[0]))
    crock(M,(-1.7,0,1.3),.2,.36,X("#5a4038"))
    for x,z in ((-2.8,-2.2),(2.8,-1.9),(2.9,1.6),(-2.9,1.0),(1.0,2.4),(-.2,-2.35)): blades_(M,rng,(x,0,z),8)

# ---------------- small finds
def strongbox_body(M,rng,opened):
    wd=(X("#4e2c1c"),X("#80502e")); W,D,H_=.45,.29,.44
    def planks(c,half,n,axis):
        for i in range(n):
            o=V(0,0,0); h=V(*half); o[axis]=-half[axis]+(2*i+1)*half[axis]/n; h[axis]=half[axis]/n-.004
            obox(M,V(*c)+o,h,mix(*wd,rng.uniform(.25,.9)),paint=(-.55,.2))
    if opened:
        for z in (-D+.03,D-.03): planks((0,.06+(H_-.06)/2,z),(W,(H_-.06)/2,.03),3,1)
        for x in (-W+.03,W-.03): planks((x,.06+(H_-.06)/2,0),(.03,(H_-.06)/2,D-.06),3,1)
        obox(M,(0,.08,0),(W-.05,.03,D-.05),wd[0],paint=(-.55,.2))
        red=X("#8a2430")
        def lin(q,n,k): face(M,q,n,[red*k*rng.uniform(.8,1.1) for _ in q],(-.8,1.))
        a,b,y0,y1=W-.062,D-.062,.125,H_-.015
        lin([V(-a,y0,-b),V(a,y0,-b),V(a,y0,b),V(-a,y0,b)],V(0,1,0),.9)
        lin([V(-a,y0,-b),V(a,y0,-b),V(a,y1,-b),V(-a,y1,-b)],V(0,0,1),.8); lin([V(-a,y0,b),V(a,y0,b),V(a,y1,b),V(-a,y1,b)],V(0,0,-1),1.15)
        for s in (-1,1): lin([V(s*a,y0,-b),V(s*a,y0,b),V(s*a,y1,b),V(s*a,y1,-b)],V(-s,0,0),1.)
        for x,z,r in ((-.18,.05,.09),(.2,-.07,.06),(.05,.12,.05)):   # worn patches
            face(M,[V(x+np.cos(q)*r*1.4,.127,z+np.sin(q)*r) for q in np.arange(6)*1.047],V(0,1,0),red*1.35+V(.05,.08,.06),(-.8,1.))
        for z in (-D+.03,D-.03): obox(M,(0,H_,z),(W+.006,.018,.036),IRON[1],paint=(-.3,1.))
        for x in (-W+.03,W-.03): obox(M,(x,H_,0),(.036,.018,D-.06),IRON[1],paint=(-.3,1.))
    else:
        planks((0,.06+(H_-.06)/2,0),(W,(H_-.06)/2,D),3,1)
    # iron foot, bands, brass corners and studs
    obox(M,(0,.075,-D+.01),(W+.012,.028,.03),IRON[0],paint=(-.3,1.)); obox(M,(0,.075,D-.01),(W+.012,.028,.03),IRON[0],paint=(-.3,1.))
    for x in (-W+.01,W-.01):
        obox(M,(x,.075,0),(.03,.028,D),IRON[0],paint=(-.3,1.))
        for z in (-D+.03,D-.03): obox(M,(x*.97,.03,z),(.055,.032,.055),IRON[0],paint=(0,0))
    for x in (-.27,.27):
        for z in (-D-.008,D+.008):
            obox(M,(x,(H_+.06)/2,z),(.038,(H_-.06)/2,.012),IRON[1],paint=(-.3,1.))
            for y in (.14,.36): obox(M,(x,y,z*1.045),(.015,.015,.008),BRASS[1],roll=.785,paint=(0,0),glow=.08)
    for x in (-W,W):
        for z in (-D,D):
            for y in (.1,H_-.045): obox(M,(x*.975,y,z*.975),(.045,.05,.045),BRASS[0],paint=(-.2,1.))
        for k in range(8):   # ring handles
            a,b=k*.785,(k+1)*.785; P=lambda q: V(x*1.06,.25+np.sin(q)*.07,np.cos(q)*.085)
            beam(M,[P(a),P(b)],.022,IRON[0],rng)
        obox(M,(x*1.04,.33,0),(.018,.03,.045),IRON[1],paint=(0,0))
    # the lid
    k=6
    def lid(M):
        P=lambda q,x,r=1.: V(x,H_+.01+np.sin(q)*.21*r,-np.cos(q)*D*r)
        for i in range(k):
            a,b=np.pi*i/k,np.pi*(i+1)/k; n=norm(V(0,np.sin((a+b)/2)*D,-np.cos((a+b)/2)*.21))
            face(M,[P(a,-W),P(a,W),P(b,W),P(b,-W)],n,mix(*wd,.35+.5*(i%2)),(-.55,.2))
            for x,w in ((-.27,.038),(.27,.038),(-W+.02,.028),(W-.02,.028)):
                face(M,[P(a,x-w,1.05),P(a,x+w,1.05),P(b,x+w,1.05),P(b,x-w,1.05)],n,IRON[1],(-.3,1.))
            for x in (-.27,.27):
                m=(a+b)/2
                if i%2==0: obox(M,P(m,x,1.07),(.015,.015,.015),BRASS[1],pitch=m,paint=(0,0),glow=.08)
            for x in (-W,W): face(M,[V(x,H_+.01,0),P(a,x),P(b,x)],V(np.sign(x),0,0),wd[0]*.9,(-.4,.2))
            if opened:
                face(M,[P(a,-W+.06,.86),P(a,W-.06,.86),P(b,W-.06,.86),P(b,-W+.06,.86)],-n,X("#8a2430")*(.9+.2*(i%2)),(-.8,1.))
                for x in (-W+.06,W-.06): face(M,[V(x,H_+.012,0),P(a,x,.86),P(b,x,.86)],V(-np.sign(x),0,0),X("#701c28"),(-.8,1.))
        if opened:
            for z,s in ((-D,1),(D,-1)): face(M,[V(-W,H_+.012,z),V(W,H_+.012,z),V(W,H_+.012,z+s*.06),V(-W,H_+.012,z+s*.06)],V(0,-1,0),wd[1],(-.55,.2))
            for x in (-W,W-.06): face(M,[V(x,H_+.012,-D),V(x+.06,H_+.012,-D),V(x+.06,H_+.012,D),V(x,H_+.012,D)],V(0,-1,0),wd[1],(-.55,.2))
        obox(M,(0,H_+.04,-D-.012),(.05,.05,.012),BRASS[1],paint=(0,0),glow=.1)
    if opened:
        start=len(M.v); lid(M)
        a=1.85; Rm=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); piv=V(0,H_+.01,D)
        for i in range(start,len(M.v)): M.v[i]=(M.v[i]-piv)@Rm.T+piv; M.n[i]=M.n[i]@Rm.T
    else: lid(M)
    obox(M,(0,H_-.09,-D-.018),(.085,.085,.012),BRASS[1],paint=(0,0),glow=.1)
    obox(M,(0,H_-.1,-D-.033),(.016,.035,.004),IRON[0],paint=(0,0))
def strongbox(M,rng): strongbox_body(M,rng,False)
def strongbox_open(M,rng): strongbox_body(M,rng,True)

def cache_stones(M,rng):
    for i,a in enumerate((-np.pi/2,np.pi/6,5*np.pi/6)):
        boulder(M,(np.cos(a)*.44,.09,np.sin(a)*.44),((.21,.24,.17),(.2,.17,.18),(.19,.2,.18))[i],rng,.5,1,STONE,.14)
    e=lambda p,d: mix(*EARTH,np.clip(d[1]*.6+.3+rng.uniform(-.25,.25),0,1))*.9
    lump(M,(0,-.02,0),.3,e,rng,1,.2,squash=.34)
    for i in range(16):
        a=rng.uniform(0,6.3); r=rng.uniform(.08,.34)
        octa(M,(np.cos(a)*r,.04+.06*(1-r/.34),np.sin(a)*r),rng.uniform(.025,.055),e,rng,.3)
    for a in (.4,2.6,4.4): blades_(M,rng,(np.cos(a)*.55,0,np.sin(a)*.55),4)

def nest(M,rng):
    tw=(X("#5e442c"),X("#b4905a"))
    for i in range(47):
        a=rng.uniform(0,6.3); lv=i%5; r=(.3,.43,.46,.41,.34)[lv]+rng.uniform(-.03,.03); y=(.05,.07,.16,.24,.27)[lv]+rng.uniform(-.025,.025)
        span=rng.uniform(.8,1.35)
        P=lambda q,rr,yy: V(np.cos(q)*rr,yy,np.sin(q)*rr)
        pts=[P(a,r+rng.uniform(-.06,.06),y+rng.uniform(-.05,.05)),P(a+span/2,r,y),P(a+span,r+rng.uniform(-.06,.1),y+rng.uniform(-.04,.08))]
        col=mix(*tw,rng.random())
        for p,q in zip(pts,pts[1:]):
            d=norm(q-p); u=norm(np.cross(d,V(0,1,0))); w=np.cross(u,d); t=.029
            ring=[u*t,w*t,-u*t*.6-w*t*.5]
            for k in range(3):
                o=ring[k]+ring[(k+1)%3]
                if o[1]<-.02: continue
                face(M,[p+ring[k],p+ring[(k+1)%3],q+ring[(k+1)%3],q+ring[k]],norm(o),col*(1+.15*norm(o)[1]),(-.6,.3),both=False)
    face(M,[V(np.cos(a)*.36,.09,np.sin(a)*.36) for a in np.arange(10)*.628],V(0,1,0),X("#6a4c30"),(-.9,.3))
    for i in range(14):
        a=rng.uniform(0,6.3); p=V(np.cos(a)*rng.uniform(0,.3),.11,np.sin(a)*rng.uniform(0,.3)); d=V(np.cos(a*3)*.12,.01,np.sin(a*3)*.12)
        face(M,[p-d,p+d,p+V(.02,.015,.02)],V(0,1,0),mix(*STRAW,rng.random()),both=True)
    for k,(x,z,tx,tz) in enumerate(((-.12,.02,-.3,.15),(.13,-.08,.2,-.28),(.08,.15,.12,.32))):
        R=rot(0,tz,-tx); c=V(x,.245,z); n=9
        n=8; prof=((-.155,0),(-.125,.082),(-.05,.115),(.04,.108),(.11,.074),(.155,0))
        P=lambda i,j: c+R@V(np.cos(2*np.pi*i/n)*prof[j][1],prof[j][0],np.sin(2*np.pi*i/n)*prof[j][1])
        base=(X("#bfe0cc"),X("#cfe8e0"),X("#ece0bc"))[k]
        for i in range(n):
            for j in range(5):
                q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]
                if j==0: q=[q[0],q[2],q[3]]
                if j==4: q=q[:3]
                nn=norm(np.mean(q,0)-c); face(M,q,nn,[np.clip(base*(.94+.1*norm(p-c)[1]),0,1) for p in q],glow=.04)
        for s in range(8):
            d=norm(V(rng.normal(),abs(rng.normal())*.8,rng.normal())); p=c+R@(d*V(.114,.15,.114)); nn=norm(R@(d/V(.114,.15,.114)))
            u=norm(np.cross(nn,V(.3,.2,.9))); w=np.cross(nn,u); r=rng.uniform(.012,.022)
            face(M,[p+nn*.008+(u*np.cos(q)+w*np.sin(q))*r for q in np.arange(4)*1.5708],nn,X("#7a5a3a"),both=True,occ=0)
    for a in (.7,3.9): leaves(M,(np.cos(a)*.48,.22,np.sin(a)*.48),.16,rng,["#6a8a30","#9ab048","#c8b050"],2,.03,(np.cos(a),1,np.sin(a)),.1)

def crystal_lamp(M,rng):
    br=lambda p,n: BRASS[1]*(.78+.3*n[1]+.12*n[0])
    for i in range(3):
        a=i*2.094-1.571; d=V(np.cos(a),0,np.sin(a))
        limb(M,[d*.27+V(0,.02,0),d*.21+V(0,.11,0),d*.08+V(0,.14,0),V(0,.3,0)],[.04,.026,.022,.028],br,5)
    def turned_(y0,y1,r0,r1,col=BRASS[1],n=8,cap=True): rod(M,(0,y0,0),(0,y1,0),r0,r1,col,n,(-.15,1.),cap=cap)
    turned_(.26,.32,.06,.035,BRASS[0]); turned_(.32,.72,.028,.022,n=6,cap=False); turned_(.5,.55,.045,.045,BRASS[0],6)
    turned_(.7,.76,.03,.12,cap=False); turned_(.76,.79,.135,.135,BRASS[0])
    prof=((.79,.075),(.85,.155),(.93,.178),(1.01,.15),(1.07,.085))
    for i in range(10):
        a,b=i*.628,(i+1)*.628
        for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
            q=[V(np.cos(q_)*r,y,np.sin(q_)*r) for q_,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))]
            c=X("#a8c4cc")*(1.18 if i in (6,7) and y0>.84 else .92+.08*(i%2))
            face(M,q,norm(V(np.cos((a+b)/2),(y0-.92)*3,np.sin((a+b)/2))),np.clip(c,0,1))
    for i in range(3):
        a=i*2.094+.3; d=V(np.cos(a),0,np.sin(a))
        limb(M,[d*.125+V(0,.78,0),d*.19+V(0,.92,0),d*.13+V(0,1.05,0),d*.04+V(0,1.11,0)],[.012]*4,br,4,cap=False)
    turned_(1.065,1.11,.1,.07,BRASS[0]); turned_(1.11,1.15,.04,.03); lump(M,(0,1.175,0),.035,lambda p,d: BRASS[1]*(.9+.2*d[1]),rng,0,.02)

def bridge_side(M,rng):
    """the outer face of a little stone bridge over a brook; y=0 is the street"""
    aw,ab,base=1.5,1.45,-1.7
    def stone_(x0,x1,y0,y1):
        col=mix(*STONE,rng.uniform(.15,.95))
        if rng.random()<(.3 if y0<-1.1 else .06): col=mix(col,mix(*MOSS,rng.random()),.6)
        obox(M,((x0+x1)/2,(y0+y1)/2,rng.uniform(-.025,.015)),((x1-x0)/2-.006,(y1-y0)/2-.005,.2),col,roll=rng.uniform(-.02,.02),jit=.09,rng=rng,paint=(-.7,1.),skip=((1,-1),))
    h=(.74-base)/7
    for r in range(7):
        y0,y1=base+r*h,base+(r+1)*h; q=(y0+y1)/2-base
        cut=(aw+.07)*np.sqrt(max(0,1-(q/(ab+.1))**2)) if q<ab+.1 else 0
        for a,b in (((-3.2,-cut),(cut,3.2)) if cut else ((-3.2,3.2),)):
            x=a
            while x<b-.02:
                w=rng.uniform(.55,.85) if x>a or r%2 else .34
                e=min(x+w,b)
                if b-e<.25: e=b
                stone_(x,e,y0,y1); x=e
    k=11
    for i in range(k):   # the arch stones
        a=np.pi*(i+.5)/k; c=V(np.cos(a)*(aw+.13),base+np.sin(a)*(ab+.13),-.06)
        obox(M,c,(.215,.2,.19),mix(*STONE,.75+.25*(i%2)),roll=a-np.pi/2,jit=.07,rng=rng,paint=(-.6,1.))
    dark=X("#0b0d10"); P=[V(np.cos(a)*(aw+.04),base+np.sin(a)*(ab+.04),.3) for a in np.linspace(0,np.pi,k+1)]
    face(M,P,NF,dark,occ=0)
    for p,q in zip(P,P[1:]):
        face(M,[p+V(0,0,-.45),q+V(0,0,-.45),q,p],norm(V(0,base,0)-(p+q)/2),[dark*2.6,dark*2.6,dark,dark],occ=0)
    x=-3.25
    for i in range(9):   # cap stones
        w=6.5/9; obox(M,(x+w/2,.795,0),(w/2-.008,.058,.26),STONE[1]*rng.uniform(.9,1.06),jit=.06,rng=rng,paint=(-.6,1.)); x+=w
    for s in (-1,1):
        obox(M,(s*3.0,1.0,0),(.07,.17,.07),DHONEY,paint=(-.5,.2))
        lantern(M,(s*3.0,1.28,0),.66)
    for x0,x1 in ((-2.9,-1.9),(2.0,2.7)):
        for i in range(6): leaves(M,(mix(x0,x1,i/6),.7-rng.uniform(0,.45),-.25),.3,rng,IVY,1,0,(0,.3,-1),.05,flat=.3)

def float_lamp(M,rng):
    n=8; a=np.arange(n)*2*np.pi/n
    top=[V(np.cos(q)*.15,.035,np.sin(q)*.15) for q in a]; face(M,top,V(0,1,0),HONEY[1],(-.6,.3))
    for i in range(n):
        p,q=top[i],top[(i+1)%n]; face(M,[p-V(0,.075,0),q-V(0,.075,0),q,p],norm((p+q)*V(1,0,1)),HONEY[0],(-.6,.2))
    for yaw in (.4,3.3):
        R=rot(yaw); P=[R@V(*v)+V(0,.04,0) for v in ((.06,0,0),(.15,.012,-.1),(.26,.035,0),(.15,.012,.1))]
        face(M,P,V(0,1,0),[X("#3f7a34"),X("#5c9a3e"),X("#8ab850"),X("#5c9a3e")],both=True)
    s=6; prof=((.04,.065),(.09,.11),(.17,.105),(.23,.06))
    for i in range(s):
        a0,a1=2*np.pi*i/s,2*np.pi*(i+1)/s
        for (y0,r0),(y1,r1) in zip(prof,prof[1:]):
            face(M,[V(np.cos(q)*r,y,np.sin(q)*r) for q,r,y in ((a0,r0,y0),(a1,r0,y0),(a1,r1,y1),(a0,r1,y1))],norm(V(np.cos((a0+a1)/2),(y0+y1-.27)*3,np.sin((a0+a1)/2))),X("#ffc064")*(1.08 if i%2 else .95)*V(1,1,.9) if y0>.05 else CORAL,glow=.85)
    face(M,[V(np.cos(q)*.06,.23,np.sin(q)*.06) for q in np.arange(s)*2*np.pi/s],V(0,1,0),X("#fff0b0"),glow=.9)

def work_table(M,rng):
    for i in range(4): obox(M,(0,.8,-.34+i*.227),(1.2,.035,.108),mix(*HONEY,rng.uniform(.4,.95)),jit=.012,rng=rng,paint=(-.6,.2))
    for x in (-1.0,1.0):
        for z in (-.3,.3): beam(M,[V(x*1.04,-.03,z*1.15),V(x,.4,z),V(x,.77,z)],.1,DHONEY,rng)
        beam(M,[V(x,.72,-.38),V(x,.72,.38)],.08,DHONEY,rng)
    beam(M,[V(-1.0,.28,0),V(1.0,.28,0)],.08,DHONEY,rng)
    obox(M,(0,.45,-.75),(1.08,.035,.15),mix(*HONEY,.6),jit=.012,rng=rng,paint=(-.6,.2))
    for x in (-.85,.85): beam(M,[V(x*1.05,-.03,-.75),V(x,.43,-.75)],.14,DHONEY,rng)
    y=.835
    iron=IRON[0]   # the pot and its ladle
    for y0,y1,r0,r1 in ((0,.08,.13,.2),(.08,.2,.2,.19),(.2,.25,.19,.16)): rod(M,(-.72,y+y0,.05),(-.72,y+y1,.05),r0,r1,iron,9,cap=False)
    face(M,[V(-.72+np.cos(q)*.155,y+.225,.05+np.sin(q)*.155) for q in np.arange(9)*.698],V(0,1,0),X("#c8782c"),glow=.05)
    rod(M,(-.66,y+.21,.02),(-.45,y+.42,-.12),.015,.015,HONEY[1],5)
    for x,z,r in ((-.25,-.22,.11),(.12,-.25,.1),(.42,.2,.12)):
        rod(M,(x,y,z),(x,y+.07,z),r*.55,r,X("#b4643c"),8,(-.4,1.),cap=False)
        face(M,[V(x+np.cos(q)*r*.86,y+.055,z+np.sin(q)*r*.86) for q in np.arange(8)*.785],V(0,1,0),X("#d89a48") if x<0 else X("#e8d2a0"))
    obox(M,(.62,y+.012,-.14),(.25,.014,.15),HONEY[1]*1.1,yaw=.12,paint=(-.6,.3))
    lump(M,(.6,y+.09,-.14),.15,lambda p,d: mix(X("#8a5226"),X("#e0a85c"),max(0,d[1])),rng,1,.06,squash=.55)
    for x,z in ((.92,.14),(1.02,.02),(.87,-.0),(.96,.09)):
        yy=y+.055+(.075 if x==.96 else 0)
        lump(M,(x,yy,z),.062,lambda p,d: mix(X("#b8742c"),X("#f0c878"),d[1]*.5+.5),rng,0,.06)
        face(M,[V(x-.014,yy+.05,z),V(x+.014,yy+.05,z),V(x+.005,yy+.11,z)],NF,X("#7a9a48"),both=True)
    crock(M,(-.05,y,.2),.085,.22,TEALC)

# ---------------- inside the caves
def dripstone(M,rng,base,h,r0,waist=None,sides=9,rings=7,tip=True,flute=.14):
    """a fluted column of wet stone: waist=(height, radius, top radius) makes a pillar, else it tapers to a point"""
    base=V(*base); ph=rng.uniform(0,6.3,3); t=np.linspace(0,1,rings)
    if waist: rad=np.interp(t,[0,.1,.3,waist[0],.72,.9,1],[r0,r0*.68,waist[1]*1.25,waist[1],waist[1]*1.2,waist[2]*.7,waist[2]])
    else: rad=r0*(1-t)**.85+.018; rad[0]*=1.18
    P=[];N=[];C=[]; wet=rng.uniform(.5,1.3)
    lean=V(rng.uniform(-.05,.05),0,rng.uniform(-.05,.05))*(0 if waist else 1)
    for i,(u,rr) in enumerate(zip(t,rad)):
        y=u*h-(.08 if i==0 else 0); ridge=1+.09*np.sin(u*h*9+ph[2])
        for k in range(sides):
            a=2*np.pi*k/sides; f=1+flute*np.sin(a*3+ph[0]+u*2)+flute*.6*np.sin(a*5+ph[1])
            o=V(np.cos(a),0,np.sin(a)); P.append(base+o*rr*f*(ridge if 0<i<rings-1 else 1)+V(0,y,0)+lean*u*h); N.append(norm(o+V(0,.25,0)))
            c=mix(X("#575261"),X("#9d9286"),np.clip(u*.9+.22*np.sin(u*h*7+ph[2]+a)+rng.uniform(-.1,.1),0,1))
            c=mix(c,X("#c9b495"),smooth(.6,1.,u)*.5 if not waist else 0)
            c=mix(c,X("#d4e6ee"),smooth(.72,1.,np.cos(a-wet-np.pi*1.1))*(.35+.4*(np.sin(u*h*5+a*2)>0)))   # the wet side shines
            C.append(c*(.92 if f<1 else 1.04))
    F=[]
    for i in range(rings-1):
        for k in range(sides):
            a,b=i*sides+k,i*sides+(k+1)%sides; F+=[(a,b,b+sides),(a,b+sides,a+sides)]
    if tip:
        c=len(P); P.append(base+V(0,h+.06,0)+lean*h); N.append(V(0,1,0)); C.append(X("#e4eef0"))
        F+=[((rings-1)*sides+k,(rings-1)*sides+(k+1)%sides,c) for k in range(sides)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,np.clip(C,0,1),(0,0),uv2=(-.75,1.))

def glints(M,rng,spots):
    """small bright drops that catch the light"""
    for x,y,z in spots:
        p=V(x,y,z); n=norm(V(x,0,z-.001)); t=V(-n[2],0,n[0])
        face(M,[p-t*.018,p+V(0,-.05,0),p+t*.018,p+V(0,.035,0)],n,X("#dff4ff"),glow=.3,both=True)

def stalagmite(M,rng):
    for (x,z),h,r in (((-.12,.08),1.55,.36),((.38,-.12),.98,.27),((-.38,-.3),.55,.21)):
        dripstone(M,rng,(x,0,z),h,r,sides=7,rings=7,flute=.13)
    for x,z,r in ((.18,.34,.15),(.55,.2,.1)): stone(M,(x,.04,z),(r,r*.55,r*.85),rng,col=X("#6f6872"),paint=(-.75,1.))
    glints(M,rng,[(-.14,1.02,-.09),(.36,.62,-.25),(-.4,.34,-.42)])

def cave_pillar(M,rng):
    dripstone(M,rng,(0,0,0),5.05,.98,waist=(.52,.36,.95),sides=11,rings=11,tip=False,flute=.16)
    for a,d,h,r in ((.4,.72,1.15,.25),(2.5,.8,.75,.22),(4.3,.74,1.45,.24),(5.4,.9,.45,.17)):
        dripstone(M,rng,(np.cos(a)*d,0,np.sin(a)*d),h,r,sides=5,rings=4,flute=.1)
    for a,d,h,r in ((1.3,.66,.95,.17),(3.4,.7,.6,.14),(5.0,.62,1.25,.16)):   # hanging from the ceiling
        n=len(M.v); fs=len(M.f); dripstone(M,rng,(np.cos(a)*d,0,np.sin(a)*d),h,r,sides=5,rings=4,flute=.1)
        M.v[n][:,1]=5.04-M.v[n][:,1]; M.n[n][:,1]*=-1; M.f[fs]=M.f[fs][:,::-1]
    glints(M,rng,[(-.05,3.1,-.46),(.38,1.5,-.42),(-.6,3.9,-.3),(.5,.7,-.66)])

def mill_wheel(M,rng):
    """a broken water wheel on its axle above a stone trough"""
    cy,R=1.95,1.78; wood=lambda: mix(X("#6e5238"),X("#9c7a50"),rng.random())
    at=lambda a,r,z: V(np.cos(a)*r,cy+np.sin(a)*r,z)
    n=16; da=2*np.pi/n; gone=((1,-1),(2,-1),(2,1))
    for z in (-.36,.36):
        for i in range(n):
            if (i,int(np.sign(z))) in gone: continue
            a=(i+.5)*da
            obox(M,at(a,R*np.cos(da/2),z),(R*np.sin(da/2)+.015,.11,.07),wood(),roll=a+np.pi/2,paint=(-.55,.18))
            obox(M,at(a,R-.42,z*.98),((R-.42)*np.tan(da/2)+.01,.06,.05),wood()*.82,roll=a+np.pi/2,paint=(-.55,.18))
    for i in range(8):   # spokes, one snapped short
        a=i*np.pi/4+da*.5
        for z in (-.36,.36):
            L1=.95 if (i==1 and z<0) else R-.06
            obox(M,at(a,(L1+.2)/2,z),((L1-.2)/2,.075,.055),wood()*.95,roll=a,paint=(-.55,.18))
            if L1<1: face(M,[at(a-.07,L1,z-.05),at(a,L1+.3,z),at(a+.07,L1,z-.05)],NF,X("#c8a470"),(-.3,.2),both=True)
    for i in range(n):   # paddles across the two rims, some lost, some hanging loose
        if i in (2,3,9): continue
        a=i*da; loose=.45 if i in (1,13) else 0.
        obox(M,at(a,R+.1,.0),(.23,.038,.5),wood()*1.05,roll=a+loose,paint=(-.55,.18))
    rod(M,(0,cy,-.92),(0,cy,.92),.17,.17,X("#5a4230"),8,paint=(-.55,.18))
    for z in (-.36,.36): rod(M,(0,cy,z-.1),(0,cy,z+.1),.3,.3,mix(*HONEY,.4),8,paint=(-.55,.18))
    for z in (-.95,-.78,.78,.95): rod(M,(0,cy,z-.03),(0,cy,z+.03),.2,.2,IRON[1],8,paint=(0,0))
    for z in (-.86,.86):   # a braced post at each end of the axle
        obox(M,(0,.98,z),(.14,1.02,.11),mix(*HONEY,.2)*.85,paint=(-.55,.18))
        for s in (-1,1): beam(M,[V(s*.85,0,z),V(s*.1,1.45,z)],.14,DHONEY*.85,rng)
        stone(M,(0,.08,z),(.3,.18,.24),rng,moss=.4,yaw=0.,paint=(-.75,1.))
    # the trough: two courses of blocks, one knocked out, dark water inside
    hx,hz=2.3,.64
    for course,(y,off) in enumerate(((.14,0),(.42,.5))):
        for z in (-hz,hz):
            xs=np.r_[-hx,np.arange(-hx+.76+off*.4,hx-.3,.77),hx]
            for k,(a,b) in enumerate(zip(xs,xs[1:])):
                if course==1 and z<0 and k==3: continue
                obox(M,((a+b)/2,y,z),((b-a)/2-.012,.137,.12),mix(*STONE,rng.uniform(.2,.9)),paint=(-.75,1.),jit=.05,rng=rng)
        for x in (-hx+.1,hx-.1): obox(M,(x,y,0),(.11,.137,hz-.12),mix(*STONE,rng.uniform(.2,.9)),paint=(-.75,1.),jit=.05,rng=rng)
    face(M,[V(-hx+.2,.34,-hz+.1),V(hx-.2,.34,-hz+.1),V(hx-.2,.34,hz-.1),V(-hx+.2,.34,hz-.1)],V(0,1,0),[X("#1c3a42"),X("#2e5a60"),X("#1c3a42"),X("#16303a")])
    face(M,[V(.5,.345,-.3),V(1.3,.345,-.36),V(1.25,.345,-.24)],V(0,1,0),X("#8fc0c4"),glow=.2)
    obox(M,(.45,.09,-1.05),(.3,.1,.16),STONE[0],yaw=.4,paint=(-.75,1.))
    obox(M,(-1.35,.06,-1.1),(.5,.035,.2),wood(),yaw=-.3,paint=(-.55,.18))   # fallen paddle and rim piece
    obox(M,(1.55,.13,-1.02),(.46,.1,.07),wood(),yaw=.25,roll=.18,paint=(-.55,.18))
    for x,y,z,r in ((-1.6,.56,-.64,.3),(1.8,.56,.64,.3),(-.4,.56,.64,.22),(2.3,.3,-.5,.2)):
        leaves(M,(x,y,z),r,rng,["#3f5c28","#5e7e30","#86a444"],2,0,(0,1,0),.02,flat=.4)

NAMES=("bridge_side","float_lamp","work_table","house_d","house_e","hall","stall","stall_b","lamp_line","lamp_tall","board","lean_to","hammock","berry_rack","gate_timber","lookout","waystone",
       "cave_mouth","toll_ruin","kiln_ruin","burnt_cabin","strongbox","strongbox_open","cache_stones","nest","crystal_lamp","stalagmite","cave_pillar","mill_wheel")
BIG=("house_d","house_e","hall","gate_timber","lookout","cave_mouth","toll_ruin","kiln_ruin","burnt_cabin")
