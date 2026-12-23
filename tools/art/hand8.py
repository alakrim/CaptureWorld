"""Hand-rebuilt beasts, fourth batch: the bricklayer beetles and their walking monument, the stone and ice walkers and
the grazing hill."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, tuft, ear, shape, bake, _one, add, closed
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge
from hand3 import on, mouth
from hand4 import bloom
from hand5 import limb, rings, circle
from hand6 import stalk_eyes

def turn(yaw=0.,pitch=0.,roll=0.):
    cy,sy,cp,sp,cr,sr=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch),np.cos(roll),np.sin(roll)
    Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); X=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]); Z=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
    return Y@X@Z

def block(M,c,h,col,w,rng=None,bevel=.03,yaw=0.,pitch=0.,roll=0.,jit=0.,glow=0.,line=.9,top=None,taper=1.):
    """a cut stone: a box with bevelled edges, flat lit faces, optionally roughened and narrowing upward"""
    R=turn(yaw,pitch,roll); h=np.asarray(h,float); b=min(bevel,h.min()*.6); c=np.asarray(c,float)
    off=None if rng is None else rng.uniform(-jit,jit,(2,2,2,3))
    def pt(sx,sy,sz,axis):
        p=np.array([sx*(h[0]-(0 if axis==0 else b)),sy*(h[1]-(0 if axis==1 else b)),sz*(h[2]-(0 if axis==2 else b))])
        if sy>0: p[0]*=taper; p[2]*=taper
        if off is not None: p=p+off[(sx+1)//2,(sy+1)//2,(sz+1)//2]
        return c+R@p
    top=mix(col,WHITE,.22) if top is None else top
    def face_(pts,out):
        pts=np.array(pts); n=norm(np.cross(pts[1]-pts[0],pts[2]-pts[0])); o=R@norm(np.array(out,float))
        if np.dot(n,o)<0: pts=pts[::-1]; n=-n
        up=o[1]; cc=top if up>.6 else col*.72 if up<-.5 else col
        cc=np.clip(cc*(1+(0 if rng is None else rng.uniform(-.05,.05))),0,1)
        F=[(0,1,2)]+([(0,2,3)] if len(pts)==4 else [])
        add(M,pts,F,np.tile(n,(len(pts),1)),np.tile(cc,(len(pts),1)),w,glow,0.,line)
    S=(-1,1)
    for a in range(3):
        u,v=[k for k in range(3) if k!=a]
        for s in S:
            q=[]
            for su,sv in((-1,-1),(1,-1),(1,1),(-1,1)):
                g=[0,0,0]; g[a]=s; g[u]=su; g[v]=sv; q.append(pt(*g,a))
            o=[0,0,0]; o[a]=s; face_(q,o)
    for a in range(3):   # bevels along the edges running in axis a
        u,v=[k for k in range(3) if k!=a]
        for su in S:
            for sv in S:
                g=[0,0,0]; g[u]=su; g[v]=sv
                q=[]
                for sa,ax in((-1,u),(1,u),(1,v),(-1,v)): g[a]=sa; q.append(pt(*g,ax))
                o=[0,0,0]; o[u]=su; o[v]=sv; face_(q,o)
    for sx in S:
        for sy in S:
            for sz in S: face_([pt(sx,sy,sz,0),pt(sx,sy,sz,1),pt(sx,sy,sz,2)],(sx,sy,sz))

class Flat:
    """paint eyes straight onto a flat carved face at depth z"""
    def __init__(s,z): s.z=z
    def cast(s,q,n,reach): return V(q[0],q[1],s.z)

def eyes_flat(M,s,pts,z,r,iris,mood,lid,H):
    for p in pts: faces.eye(M,Flat(z),V(p[0],p[1],z),V(0,0,-1),r,iris,"eyes",mood,H,lid)
    s.bones["eyes"]=(np.mean([V(p[0],p[1],z) for p in pts],0),"head")

def glyph(M,o,pts,col,w,t=.012,glow=.9,x=V(1,0,0),up=V(0,1,0)):
    """a glowing groove cut into a face: a poly-line in the plane (x, up) through o"""
    P=[o+x*a+up*b for a,b in pts]
    for a,b in zip(P,P[1:]): pipe(M,[a,(a+b)*.5,b],[t,t,t],lambda p:w,(col,col),4,glow=glow,line=0,rings=3)

# ------------------------------------------------------------------ rollek line: bricklayers, each with a carved cap and glyph grooves
def beetle(M,s,J,b,rng,pal,H,body,footx,T):
    shell,sand,red,dk=pal; ry=J["root"][1]
    s.ell(V(0,ry-.03,.07),V(*body),"root","body",.07); s.ell(V(0,ry-.02,-.18),V(body[0]*.78,body[1]*.92,.20),"chest","body",.07)
    s.ell(H,V(.22,.19,.19)*min(T,1.15),"head","body",.05)
    s.ell(V(0,ry+body[1]*.50,.14),V(body[0]*1.55,body[1]*1.35,body[2]*1.22),"root","shell",.02)
    feet=[]
    for i in range(6):
        q=-1 if i%2==0 else 1; feet.append(limb(s,J,i,(q*footx,.08,(-.40,.05,.48)[i//2]*T),.110*T))
    def colour(v,n,m):
        c=cmap(m,shell); c=paint_on(c,smooth(.0,-.45,n[:,1]*.8+n[:,2]*.5)*(1-part(m,"leg")),sand)
        c=paint_on(c,part(m,"leg"),mix(shell,dk,.55)); c=paint_on(c,smooth(.22,.10,v[:,1]),dk); return c
    def colour2(v,n,m):
        c=colour(v,n,m); sh=part(m,"shell"); z=v[:,2]
        c=paint_on(c,sh*smooth(.030,.014,np.abs(v[:,0]))*smooth(.2,.5,n[:,1]),dk)
        c=paint_on(c,sh*smooth(ry+body[1]*.05,ry-body[1]*.2,v[:,1]),sand)
        c=paint_on(c,sh*smooth(.6,.95,np.sin(np.arctan2(v[:,0],v[:,1]-ry)*7))*.35,mix(shell,WHITE,.35))
        return c
    m=bake(M,s,2000,.018*T,colour2); skin=faces.Skin(s,m["v"],m["f"])
    for i,f in enumerate(feet): block(M,f+V(np.sign(f[0])*.02,-.025,-.02),(.085*T,.045*T,.11*T),sand,_one(M,f"leg{i}l"),rng,.02,jit=.008)
    return m,skin

def rollek(b,s,J,M,rng):
    main,belly,acc=cols_of(b); teal=main; sand=belly; red=acc; dk=mix(teal,hexc("#06161a"),.55); baked=mix(sand,hexc("#c2763a"),.45); glow=hexc("#ffb43a")
    H=V(0,.56,-.46)
    m,skin=beetle(M,s,J,b,rng,(teal,sand,red,dk),H,(.34,.22,.34),.66,1.0)
    wr=_one(M,"root"); wh=_one(M,"head")
    # the great ball of damp sand it rolls, riding on its back, scored like a brick before it is cut
    C=V(0,1.04,.18)
    lump(M,C,V(.33,.32,.33),V(0,1,0),mix(sand,baked,.55),wr,rng,18,12,.03,1.0)
    for ax in((1,0,0),(0,1,0),(0,.4,1)):
        a=norm(np.cross(ax,(0,0,1) if ax[2]==0 else (1,0,0))); bb=np.cross(ax,a)
        pipe(M,[C+(a*np.cos(t)+bb*np.sin(t))*.328 for t in np.linspace(0,2*np.pi,19)],[.016]*19,lambda p:wr,(baked,baked),4,line=0,rings=30)
    for x,z,sx in((-.30,.02,-1),(.30,.02,1),(0,.50,0)):   # red bricks that cradle it
        block(M,V(x,.90,z),(.07,.09,.13) if sx else (.16,.09,.07),red,wr,rng,.02,roll=sx*.35,jit=.01)
    # a stepped cap of two little bricks on the brow, and a tally of glowing marks
    block(M,H+V(0,.19,-.02),(.14,.045,.11),red,wh,rng,.018); block(M,H+V(0,.265,.0),(.085,.038,.07),sand,wh,rng,.015)
    for q in(-1,1):
        p=[H+V(q*.09,.16,-.08),H+V(q*.17,.38,-.20),H+V(q*.30,.44,-.18)]
        pipe(M,p,[.024,.017,.014],lambda x:wh,(dk,dk),5,line=.6,rings=9)
        block(M,p[-1]+V(q*.02,0,0),(.050,.050,.050),red,wh,rng,.016,yaw=.7,pitch=.5)
        pipe(M,[s.surf(H,norm(V(q*.35,-.5,-.8))),H+V(q*.09,-.17,-.24),H+V(q*.02,-.19,-.27)],[.042,.028,.006],lambda x:wh,(sand,sand),5,line=.8,rings=7)
    pts=face(M,s,skin,H,.098,glow,"bright",aim=(.52,.20,-.83),lidc=dk)
    for p in pts: brow(M,skin,p,.098,dk,-.10,H,1.25)
    finish(M,s,low=.3,stroke=.45)

def tumbarok(b,s,J,M,rng):
    main,belly,acc=cols_of(b); slate=main; sand=belly; orange=acc; dk=mix(slate,hexc("#04101a"),.55); clay=mix(orange,sand,.3); mortar=mix(sand,WHITE,.25)
    H=V(0,.74,-.60)
    m,skin=beetle(M,s,J,b,rng,(slate,sand,orange,dk),H,(.38,.26,.42),.70,1.15)
    wr=_one(M,"root"); wh=_one(M,"head"); wc=_one(M,"chest")
    # a wall of courses it has laid on its own back, with a crenel on top
    y=1.10
    for row,(n,w,d) in enumerate(((4,.46,.34),(3,.40,.28),(2,.31,.21))):
        for k in range(n):
            x=(k+.5)/n*2*w-w
            block(M,V(x,y,.14),(w/n-.008,.078,d),clay if (k+row)%2 else mix(clay,sand,.5),wr,rng,.022,jit=.010)
        block(M,V(0,y+.082,.14),(w*.97,.012,d*.97),mortar,wr,None,.006,line=0)
        y+=.162
    for x in(-.20,.20): block(M,V(x,y+.03,.02),(.085,.085,.085),sand,wr,rng,.024,jit=.012)
    block(M,V(0,y+.06,.27),(.10,.11,.09),orange,wr,rng,.028,jit=.012)
    # the trowel: a broad flat horn sweeping up from the brow
    o=H+V(0,.15,-.10); up=norm(V(0,.75,-.66)); x=V(1,0,0)
    blade=[(0,.0,.045),(.12,.050,.050),(.22,.185,.045),(.40,.120,.035),(.55,.008,.015)]
    g=np.array([[o+up*t+x*k*w for k in(-1,-.5,0,.5,1)] for t,w,_ in blade])
    cols=np.array([[orange if abs(k)>.6 or i==4 else mix(sand,WHITE,.15) for k in(-1,-.5,0,.5,1)] for i in range(5)])
    sheet(M,g,cols,np.tile(wh,(5,5,1)),np.array([[th]*5 for _,_,th in blade]),line=1.0,under=cols*.8)
    edge(M,g[:,0],[wh]*5,.016,dk,0.); edge(M,g[:,4],[wh]*5,.016,dk,0.)
    for q in(-1,1):
        pipe(M,[H+V(q*.13,-.10,-.14),H+V(q*.25,-.16,-.30),H+V(q*.14,-.14,-.42)],[.064,.044,.010],lambda p:wh,(sand,mix(sand,WHITE,.4)),7,line=1.0,rings=10)
        p=[H+V(q*.15,.13,-.02),H+V(q*.36,.30,-.06),H+V(q*.52,.26,.10)]
        pipe(M,p,[.026,.018,.012],lambda x_:wh,(dk,orange),5,line=.6,rings=10)
        block(M,p[-1],(.045,.045,.045),orange,wh,rng,.014,yaw=.7,pitch=.5)
    pts=face(M,s,skin,H,.090,orange,"proud",aim=(.58,.14,-.80),lidc=dk)
    for p in pts: brow(M,skin,p,.090,sand,.25,H,1.25)
    finish(M,s,low=.3,stroke=.45)

def obeliskar(b,s,J,M,rng):
    main,belly,acc=cols_of(b); sand=mix(main,hexc("#e0a850"),.2); dk=belly; cyan=acc; pale=mix(sand,WHITE,.25); red=hexc("#b8583a")
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    s.ell(V(0,.72,.02),V(.22,.13,.16),"root","body",.05)
    bake(M,s,300,.035,lambda v,n,m:cmap(m,dk))
    # stout pillar legs with broad plinth feet
    for q,i in((-1,0),(1,1)):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l")
        block(M,V(q*.27,.46,.0),(.17,.17,.22),sand,u,rng,.04,jit=.018)
        block(M,V(q*.29,.23,-.01),(.14,.11,.14),dk,l,rng,.035,jit=.014)
        block(M,V(q*.31,.075,-.05),(.22,.085,.28),sand,l,rng,.04,jit=.018,taper=.85)
    # hips, then the three stepped storeys of the tower
    block(M,V(0,.70,.01),(.40,.10,.33),dk,wr,rng,.04,jit=.014)
    block(M,V(0,1.00,.04),(.55,.22,.39),sand,wc,rng,.05,jit=.02,taper=.93)
    block(M,V(0,1.245,.05),(.57,.035,.41),red,wc,rng,.014,jit=.008)
    block(M,V(0,1.60,.13),(.40,.12,.32),sand,wc,rng,.045,jit=.02,taper=.92)
    block(M,V(-.03,1.83,-.02),(.27,.11,.18),pale,wc,rng,.04,jit=.018,taper=.90)
    block(M,V(-.09,2.02,-.03),(.15,.09,.14),sand,wc,rng,.035,jit=.022,taper=.82)
    # a woven red mat on the open rear of the second step, where a rider sits
    block(M,V(0,1.735,.33),(.20,.018,.13),red,wc,None,.008)
    # the broken corner: the top right is gone and a fallen piece leans against the step below
    block(M,V(.36,1.78,.08),(.10,.085,.10),dk,wc,rng,.028,roll=-.62,yaw=.4,jit=.028)
    block(M,V(.16,1.97,-.02),(.045,.045,.05),sand,wc,rng,.015,roll=.8,pitch=.4,jit=.012)
    M.crystal(V(-.09,2.07,-.03),V(0,1,0),.19,.055,"chest",cyan,WHITE,.85,4)
    for x,y,p in((-.36,1.02,((-.07,.09),(.05,.09),(.05,-.02),(-.04,-.02),(-.04,-.10),(.08,-.10))),(.36,1.02,((.07,.09),(-.05,.09),(-.05,-.01),(.05,-.01),(.05,-.10),(-.08,-.10))),(0,.93,((-.12,0),(-.04,.07),(.04,0),(.12,.07)))):
        glyph(M,V(x,y,-.362),p,cyan,wc,.018)
    for x in(-.24,0,.20): glyph(M,V(x,1.61,-.200),((-.045,-.05),(0,.05),(.045,-.05)),cyan,wc,.012)
    # arms: hanging slabs with block fists
    for q,i in((-1,0),(1,1)):
        a,a2=_one(M,f"arm{i}"),_one(M,f"arm{i}b")
        block(M,V(q*.73,1.14,.02),(.19,.17,.27),pale,a,rng,.05,roll=q*.12,jit=.02)
        block(M,V(q*.81,.86,-.02),(.11,.15,.12),dk,a,rng,.03,roll=q*.1,jit=.012)
        block(M,V(q*.87,.55,-.07),(.17,.18,.25),sand,a2,rng,.05,jit=.022,taper=1.1)
        block(M,V(q*.87,.745,-.07),(.15,.028,.16),red,a2,rng,.010)
        glyph(M,V(q*.87,.54,-.325),((-.06,.04),(.06,.04),(.06,-.05),(-.01,-.05),(-.01,-.005)),cyan,a2,.013)
    # the carved mask: a flat face with a heavy stepped brow, a nose ridge and a slot of a mouth
    z=-.46; H=V(0,1.33,-.14)
    block(M,V(0,1.32,z+.13),(.29,.25,.13),pale,wh,rng,.06,jit=.008)
    block(M,V(0,1.315,z-.005),(.235,.085,.006),dk,wh,None,.004,line=0)
    for q in(-1,1):
        block(M,V(q*.145,1.45,z-.015),(.145,.040,.045),sand,wh,rng,.014,roll=q*.20)
        block(M,V(q*.335,1.33,z+.13),(.05,.17,.09),red,wh,rng,.018,jit=.01)
    block(M,V(0,1.55,z+.11),(.20,.045,.11),sand,wh,rng,.016); block(M,V(0,1.63,z+.11),(.10,.05,.09),red,wh,rng,.016)
    block(M,V(0,1.25,z-.02),(.038,.085,.035),sand,wh,rng,.014,taper=.6)
    glyph(M,V(0,1.135,z-.012),((-.13,.02),(-.07,-.02),(.07,-.02),(.13,.02)),cyan,_one(M,"jaw"),.015)
    glyph(M,V(0,1.53,z-.005),((-.05,0),(0,.035),(.05,0),(0,-.035),(-.05,0)),cyan,wh,.011)
    eyes_flat(M,s,[(-.125,1.32),(.125,1.32)],z-.016,.078,cyan,"calm",dk,H)
    finish(M,s,low=.25,stroke=.55)

# ------------------------------------------------------------------ hollopip: a hollow lantern gourd of stone with its face in the opening
def hollopip(b,s,J,M,rng):
    main,belly,acc=cols_of(b); jade=main; cream=mix(belly,hexc("#e8d8b0"),.3); orange=acc; dk=mix(jade,hexc("#0c201e"),.6); moss=hexc("#8ab04a"); wood=hexc("#8a6a4a")
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    C=V(0,.66,.02)
    s.ell(V(0,.54,.03),V(.46,.40,.38),"chest","body",.1); s.ell(V(0,.34,.02),V(.34,.18,.30),"root","body",.1); s.ell(V(0,.92,.03),V(.30,.27,.27),"head","body",.12)
    for q,i in((-1,0),(1,1)):
        s.cone(J[f"leg{i}u"],V(q*.29,.08,-.05),.11,.095,f"leg{i}u","leg",.04); s.ell(V(q*.31,.065,-.11),V(.14,.075,.17),f"leg{i}l","leg",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,jade)
        rib=smooth(.82,.98,np.sin(np.arctan2(x,z)*9)); c=paint_on(c,rib*.75*(1-part(m,"leg")),mix(jade,cream,.45))
        c=paint_on(c,part(m,"leg"),mix(jade,dk,.4)); c=paint_on(c,smooth(.13,.04,y),cream)
        return c
    m=bake(M,s,1800,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the opening: a thick cream lip round a warm dark hollow, and two bright eyes inside it
    O=V(0,.66,-.375); zf=-.40
    lump(M,O+V(0,0,.0),V(.27,.25,.045),V(0,1,0),hexc("#2a1410"),wc,rng,18,8,.0,.3)
    ring=[O+V(np.sin(a)*.29,np.cos(a)*.27,-.01-.025*np.cos(2*a)) for a in np.linspace(0,2*np.pi,19)]
    pipe(M,ring,[.062]*19,lambda p:wc,(cream,cream),7,line=1.0,rings=30)
    lump(M,O+V(0,-.185,-.025),V(.10,.038,.03),V(0,1,0),orange,_one(M,"jaw"),rng,11,5,.0,0.,.55)
    eyes_flat(M,s,[(-.115,.70),(.115,.70)],-.428,.086,orange,"bright",hexc("#160804"),V(0,.70,-.2))
    # whistle holes round its sides, lit from within
    for a,y,r in((1.35,.70,.075),(-1.35,.70,.075),(2.1,.48,.055),(-2.1,.48,.055),(3.14,.66,.085),(1.5,.40,.040),(-1.5,.40,.040),(2.7,.88,.045),(-2.6,.90,.040)):
        p,n=on(s,(0,y,.02),(np.sin(a),0,np.cos(a)))
        lump(M,p+n*.002,V(r*1.35,r*.4,r*1.35),n,cream,wc,rng,10,4,.0,.6); lump(M,p+n*.02,V(r*.85,r*.3,r*.85),n,dk,wc,rng,10,3,.0,0.)
        lump(M,p+n*.035,V(r*.38,r*.2,r*.38),n,orange,wc,rng,7,3,.0,0.,.9)
    # a cap stone with a sprig, and two twig arms holding little pebbles
    lump(M,V(0,1.17,.04),V(.21,.085,.20),V(.12,1,0),cream,wh,rng,11,6,.07,1.0)
    lump(M,V(-.025,1.29,.05),V(.115,.065,.11),V(-.2,1,0),mix(jade,WHITE,.2),wh,rng,9,5,.08,1.0)
    for q_,d in enumerate(((-.5,1,0),(.6,.9,.1),(.05,1,.3))):
        leaf(M,V(-.02,1.34,.05),norm(V(*d)),V(0,0,-1),.22,.065,wh,moss*.8,mix(moss,WHITE,.35),moss*.55,flut=.45,droop=.1)
    for q,i in((-1,0),(1,1)):
        a,a2=_one(M,f"arm{i}"),_one(M,f"arm{i}b")
        pipe(M,[V(q*.40,.66,.0),V(q*.66,.72,-.02),J[f"arm{i}"]+V(q*.05,0,0)],[.052,.040,.032],lambda p,a=a:a,(wood,wood*.85),6,line=1.0,rings=8)
        pipe(M,[J[f"arm{i}"]+V(q*.05,0,0),V(q*.86,.54,-.04),J[f"arm{i}b"]+V(0,.04,0)],[.032,.028,.024],lambda p,a2=a2:a2,(wood*.85,wood),6,line=1.0,rings=8)
        lump(M,J[f"arm{i}b"],V(.10,.085,.10),V(q*.3,1,0),cream,a2,rng,10,6,.10,1.0)
        leaf(M,V(q*.70,.73,-.02),norm(V(q*.4,1,0)),V(0,0,-1),.17,.055,a,moss*.8,mix(moss,WHITE,.3),moss*.55,flut=.4,droop=.1)
    finish(M,s,low=.3,stroke=.45)

# ------------------------------------------------------------------ morrayne: ice plates one side of warm moraine boulders
def morrayne(b,s,J,M,rng):
    main,belly,acc=cols_of(b); ice=mix(main,hexc("#2a7a88"),.45); deep=mix(main,hexc("#061a20"),.45); pale=mix(belly,hexc("#cfeee8"),.3); sun=acc; rock=hexc("#8a5f4e"); rock2=hexc("#a8765a"); rock3=hexc("#624438")
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,1.15,-.33)
    s.ell(V(0,.72,.02),V(.27,.20,.21),"root","body",.09); s.ell(V(0,1.06,.08),V(.50,.34,.40),"chest","body",.12); s.ell(V(0,1.12,.30),V(.34,.26,.26),"chest","body",.14)
    s.ell(H,V(.29,.25,.23),"head","body",.04)
    for q,i in((-1,0),(1,1)):
        s.cone(J[f"leg{i}u"],J[f"leg{i}l"],.17,.13,f"leg{i}u","leg",.06); s.cone(J[f"leg{i}l"],V(q*.31,.10,-.04),.13,.15,f"leg{i}l","leg",.04)
        s.cone(V(q*.46,1.16,.02),J[f"arm{i}"]+V(q*.03,0,0),.19,.14,f"arm{i}","arm",.08); s.cone(J[f"arm{i}"]+V(q*.03,0,0),J[f"arm{i}b"]+V(q*.03,0,0),.13,.12,f"arm{i}","arm",.04)
        s.cone(J[f"arm{i}b"]+V(q*.03,0,0),V(q*.93,.28,-.12),.12,.19,f"arm{i}b","fist",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,ice); c=paint_on(c,smooth(.0,-.6,n[:,1]),deep)
        crack=smooth(.10,.02,np.abs(np.sin(x*11+np.sin(y*13)*1.7)+np.sin(z*9+y*7))*.5); c=paint_on(c,crack*.7,pale)
        c=paint_on(c,part(m,"fist")*smooth(.40,.25,y),deep)
        d=np.sqrt(x*x+(y-.84)**2); c=paint_on(c,smooth(.30,.06,d)*smooth(-.05,-.18,z),sun)
        return c
    m=bake(M,s,2200,.026,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the sunset frozen in its chest: a glowing heart behind three bars of ice
    lump(M,V(0,.84,-.29),V(.19,.16,.07),V(0,1,0),sun,wc,rng,14,8,.0,.4,.95)
    lump(M,V(0,.82,-.345),V(.095,.08,.035),V(0,1,0),hexc("#fff2b0"),wc,rng,10,6,.0,0.,.95)
    for x,r in((-.12,.28),(.02,-.18),(.15,.10)):
        block(M,V(x,.84,-.375),(.022,.18,.022),pale,wc,rng,.009,roll=r,jit=.006)
    # warm moraine boulders heaped over one shoulder and the back, cool ice plates sheared off the other
    for c,R,col,w_ in(((-.52,1.32,.10),.29,rock,wc),((-.30,1.40,.14),.20,rock2,wc),((-.68,1.10,.10),.17,rock3,_one(M,"arm0")),((-.14,1.28,.50),.22,rock3,wc),((.22,1.12,.50),.17,rock,wc),((-.30,1.08,.44),.15,rock2,wc),((-.86,.93,.02),.13,rock2,_one(M,"arm0")),((-.92,.36,-.10),.17,rock,_one(M,"arm0b")),((-.34,.22,-.06),.13,rock3,_one(M,"leg0l"))):
        lump(M,V(*c),V(R,R*.78,R*.95),V(rng.uniform(-.4,.4),1,rng.uniform(-.3,.3)),col,w_,rng,8,5,.19,1.0)
    for c,h,rl,w_ in(((.55,1.36,.03),(.23,.075,.20),-.38,wc),((.72,1.20,.02),(.18,.060,.17),-.70,_one(M,"arm1")),((.36,1.50,.12),(.14,.19,.06),-.30,wc),((.20,1.46,.20),(.09,.24,.05),-.12,wc),((.57,1.55,.08),(.07,.22,.05),-.62,wc),((.92,.42,-.18),(.15,.09,.06),-.2,_one(M,"arm1b"))):
        block(M,V(*c),h,pale,w_,rng,.028,roll=rl,yaw=rng.uniform(-.3,.3),jit=.034,top=mix(pale,WHITE,.4),taper=.72)
    for x,y,z,d,L,bone in((.44,1.47,-.02,(.45,1,-.1),.40,"chest"),(.70,1.33,.06,(.9,.75,0),.28,"arm1"),(.90,.40,-.24,(.2,.2,-1),.22,"arm1b"),(.30,1.45,.22,(.2,1,.5),.30,"chest")):
        M.crystal(V(x,y,z),norm(V(*d)),L,L*.19,bone,ice,mix(pale,WHITE,.4),.45,6)
    # the head, low between the shoulders: a brow of ice, a beard of icicles
    block(M,H+V(0,.18,-.10),(.27,.050,.11),pale,wh,rng,.022,jit=.02)
    for q in(-1,1): block(M,H+V(q*.21,.02,-.02),(.055,.11,.10),rock2 if q<0 else pale,wh,rng,.022,roll=q*.2,jit=.016)
    for x,L in((-.17,.11),(-.085,.17),(.0,.20),(.085,.16),(.17,.10)):
        M.crystal(H+V(x,-.17,-.16),V(x*.4,-1,-.15),L,.034,"jaw",pale,WHITE,.3,5)
    pts=face(M,s,skin,H,.100,sun,"calm",aim=(.50,.06,-.86),lidc=deep)
    for p in pts: brow(M,skin,p,.100,pale,.14,H,1.15)
    finish(M,s,low=.3,stroke=.45)

# ------------------------------------------------------------------ orrowen: a hill that stands up, with a long neck and a meadow on its back
def orrowen(b,s,J,M,rng):
    main,belly,acc=cols_of(b); hide=mix(main,hexc("#d8b878"),.2); grass=belly; pink=acc; dk=mix(hide,hexc("#4a3420"),.5); water=hexc("#5ac8e0"); trunk=hexc("#7a543a"); crown=mix(grass,hexc("#4a9a3a"),.4); cream=mix(hide,WHITE,.35)
    H=V(0,1.93,-1.80)
    s.ell(V(0,.66,.02),V(.56,.46,.72),"root","body",.16); s.ell(V(0,.70,-.46),V(.47,.42,.45),"chest","body",.16)
    tube(s,[(0,.74,-.62),(0,1.12,-1.08),(0,1.55,-1.42),H-V(0,.10,-.10)],[.34,.23,.19,.20],["chest","neck","neck"],k=.12)
    s.ell(H,V(.34,.29,.31),"head","body",.09); s.ell(H+V(0,-.11,-.25),V(.23,.17,.21),"head","snout",.09); s.ell(H+V(0,-.22,-.16),V(.17,.08,.17),"jaw","snout",.05)
    for q in(-1,1): s.cone(H+V(q*.06,.13,-.27),H+V(q*.30,.07,-.12),.085,.060,"head","body",.05)
    s.cone(V(0,.66,.60),J["tail1"],.30,.23,"root","body",.12); s.cone(J["tail1"],J["tail2"],.23,.14,"tail1","body",.07); s.cone(J["tail2"],J["tail3"],.14,.08,"tail2","body",.05); s.cone(J["tail3"],V(0,.30,2.25),.08,.045,"tail3","body",.04)
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; z=-.60 if i<2 else .48
        s.ell(J[u]+V(q*.04,.02,0),V(.22,.28,.24),u,"body",.12); s.cone(J[u],V(q*.48,.27,z),.21,.16,u,"body",.06); s.cone(V(q*.48,.27,z),V(q*.50,.11,z-.03),.16,.19,l,"leg",.04)
        for a in(-.6,0,.6): s.ell(V(q*.50+np.sin(a)*.17,.055,z-.03-np.cos(a)*.17),V(.075,.062,.075),l,"toe",.02)
    def top(v,n): return smooth(.25,.55,n[:,1])*smooth(.82,.98,v[:,1])*smooth(-.75,-.62,v[:,2])*smooth(1.6,1.2,v[:,2])
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,hide)
        c=paint_on(c,smooth(.0,-.5,n[:,1]),cream); c=paint_on(c,top(v,n),grass)
        c=paint_on(c,top(v,n)*smooth(.55,.85,np.sin(x*13)*np.sin(z*11)),mix(grass,hexc("#c8d850"),.5))
        c=paint_on(c,part(m,"toe"),dk); c=paint_on(c,part(m,"snout"),cream)
        c=paint_on(c,smooth(.16,.05,np.minimum(np.linalg.norm(v-(H+V(.19,.06,-.19)),axis=1),np.linalg.norm(v-(H+V(-.19,.06,-.19)),axis=1)))*.45,dk)
        return c
    m=bake(M,s,1450,.034,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head"); wn=_one(M,"neck")
    def ground(x,z): return V(x,float(s.surf(V(x,.70,z),V(0,1,0))[1]),z)
    # small round trees, a stream that runs off the flank, a pond and flowers
    base=ground(.08,.24); fork=base+V(.01,.36,0); blossom=mix(pink,WHITE,.35)
    pipe(M,[base-V(0,.05,0),base+V(-.03,.20,.01),fork],[.105,.072,.055],lambda q:wr,(trunk,trunk),7,line=.9,rings=7)
    for dx,dy,dz,r in((-.34,.30,-.10,.30),(.32,.34,.06,.32),(.02,.46,.30,.28),(0,.52,-.05,.34)):
        c=fork+V(dx,dy,dz)
        pipe(M,[fork,(fork+c)*.5+V(0,.06,0),c],[.048,.034,.020],lambda q:wr,(trunk,trunk),5,line=.8,rings=6)
        lump(M,c,V(r,r*.46,r),V(0,1,0),crown,wr,rng,11,6,.16,1.0)
        for k in range(6):
            an=k*1.05+dx*7; o=V(np.cos(an)*r*.72,r*.30+.02*(k%2),np.sin(an)*r*.72)
            lump(M,c+o,V(r*.20,r*.13,r*.20),norm(V(o[0],r,o[2])),blossom if k%3 else WHITE*.95,wr,rng,7,4,.2,.5,.12)
    for x,z,r,w_ in((-.30,-.18,.17,wr),(.30,-.30,.14,wc),(-.24,.50,.20,wr),(.20,.62,.16,wr),(.34,.10,.13,wr)):
        lump(M,ground(x,z),V(r,r*.55,r),V(0,1,0),mix(crown,grass,.45),w_,rng,9,5,.2,.8)
    lump(M,ground(-.12,.06)+V(0,.005,0),V(.19,.028,.22),V(-.1,1,0),water,wr,rng,13,4,.08,.6,.25)
    zs=(.06,.20,.34,.44,.52); xs=(-.16,-.34,-.45,-.53,-.57)
    stream=[ground(-.14,.08)]+[s.surf(V(0,.66,z),norm(V(x,y,0)))+norm(V(x,y,0))*.012 for x,y,z in((-.35,.9,.16),(-.62,.78,.22),(-.86,.5,.26),(-1,.14,.30),(-1,-.25,.32))]
    pipe(M,stream,[.040,.048,.050,.046,.040,.028],lambda q:wr,(water,mix(water,WHITE,.4)),5,glow=.2,flut=.2,line=.4,rings=20)
    for k in range(13):
        x=rng.uniform(-.42,.42); z=rng.uniform(-.55,.72)
        p=ground(x,z); bloom(M,p,norm(V(x*.8,1,0)),.075,wr if z>-.2 else wc,pink if k%3 else WHITE*.92,hexc("#ffd24a"),rng)
    for i,(p,w_,L) in enumerate((((0,1.02,.72),wr,.22),((0,.80,1.0),_one(M,"tail1"),.18),((0,.66,1.38),_one(M,"tail2"),.15))):
        for q in(-1,1): leaf(M,V(*p)+V(q*.05,-.04,0),norm(V(q*.6,.75,.45)),V(0,0,-1),L,L*.3,w_,grass*.75,mix(grass,WHITE,.25),grass*.5,flut=.35,droop=.1)
    for q in(-1,1):
        for k,z in enumerate((-.42,-.18,.08,.34,.58)):
            d=norm(V(q*1,.55,0)); p,n=on(s,V(0,.70,z),d)
            leaf(M,p-n*.02,norm(V(q*.18,-1,.08)),n,.30+.07*(k%2),.105,wr if z>-.2 else wc,grass*.85,mix(grass,cream,.3),crown*.7,flut=.25,droop=-.04)
    # a mane of moss down the neck, leaf ears and two branching horns in flower
    for k in range(6):
        t=(k+.5)/6; c=mix(V(0,.80,-.72),V(0,1.86,-1.62),t); p,n=on(s,c,(0,.55,.85))
        lump(M,p+n*.02,V(.11,.075,.11),n,crown if k%2 else grass,wn if t>.25 else wc,rng,8,5,.18,.8)
    for q in(-1,1):
        ear(M,wh,H+V(q*.27,.08,.10),norm(V(q*1,.30,.30)),norm(V(q*.1,.15,-1)),.40,.13,hide,mix(pink,cream,.4),dk)
        a=H+V(q*.14,.23,.02); b_=a+V(q*.10,.26,.04)
        pipe(M,[a,(a+b_)*.5,b_],[.055,.042,.030],lambda p:wh,(trunk,trunk),6,line=.9,rings=6)
        for d in((q*.6,.8,0),(-q*.1,1,.2),(q*.9,.2,.3)):
            e=b_+norm(V(*d))*.17; pipe(M,[b_,e],[.028,.016],lambda p:wh,(trunk,trunk),5,line=.8,rings=4)
            lump(M,e,V(.070,.055,.070),V(0,1,0),grass,wh,rng,8,5,.16,.7)
        bloom(M,b_+V(0,.03,-.03),V(0,.3,-1),.085,wh,pink,hexc("#ffd24a"),rng)
        circle(M,skin,s,H+V(0,-.11,-.25),(q*.45,.22,-.85),.028,dk,"head",.008)
    eyes=[]
    for q in(-1,1):
        d=norm(V(q*.64,.10,-.76)); p=s.surf(H,d); nn=norm(s.grad(p[None])[0]*.6+d*.4); eyes.append(p)
        faces.eye(M,skin,p,nn,.080,mix(hexc("#c8862a"),pink,.15),"eyes","sleepy",H,dk*.8,white=mix(cream,hexc("#e8c890"),.4))
        faces.stroke(M,skin,[p+V(q*.01,-.085,0)+V(q*x,y,-.005) for x,y in((-.07,.0),(-.02,-.022),(.04,-.018),(.09,.008))],nn,.008,"head",dk,lift=.008)
        side=norm(np.cross(V(0,1,0),nn))*q
        if side[2]<0: side=-side
        moss=mix(grass,hexc("#4a5a2a"),.45)
        pipe(M,[p-side*.11+V(0,.050,0)+nn*.040,p+V(0,.072,0)+nn*.065,p+side*.09+V(0,.052,0)+nn*.040,p+side*.17+V(0,-.07,0)+nn*.012],[.022,.052,.042,.006],lambda p_:wh,(moss,mix(moss,cream,.3)),6,line=.8,rings=12)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    for x,L,w_ in((0,.40,.075),(-.10,.30,.055),(.10,.30,.055)):
        o,n=on(s,H+V(0,-.20,-.16),(x*3,-1,-.2))
        leaf(M,o,norm(V(x*.5,-1,-.10)),V(0,0,-1),L,w_,_one(M,"jaw"),grass*.9,cream,crown*.7,flut=.35,droop=-.02)
    faces.stroke(M,skin,[s.surf(H+V(0,-.11,-.25),norm(V(x,-.22+.22*x*x,-1))) for x in np.linspace(-.55,.55,9)],V(0,0,-1),.016,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.45)

HAND=dict(rollek=rollek,tumbarok=tumbarok,obeliskar=obeliskar,hollopip=hollopip,morrayne=morrayne,orrowen=orrowen)
