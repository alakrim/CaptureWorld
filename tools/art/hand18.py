"""Plain bodies redrawn, in families: a porch-shelled ferry snail, a listening root and two kelp-bearded sleepers."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces, locks
from hero import bake, _one
from hand import INK, WHITE, cmap, paint_on, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand3 import on, mouth
from hand14 import lathe
from hand15 import ring, shard, shut
from hand16 import lids

# ------------------------------------------------------------------ sonnavar: the grown horn-snail; its shell has a porch for sleepers
def sonnavar(b,s,J,M,rng):
    gold,cream,violet=cols_of(b); lav=mix(violet,WHITE,.45); deep=mix(violet,hexc("#0e0630"),.55); dk=mix(violet,hexc("#160828"),.5); wood=hexc("#c98a48")
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.94,-.76)
    s.ell(V(0,.19,.05),V(.42,.19,.78),"root","body",.10); s.cone(V(0,.20,.62),V(0,.06,1.08),.16,.03,"root","body",.07)
    s.cone(V(0,.22,-.44),V(0,.62,-.70),.25,.19,"neck","body",.11); s.cone(V(0,.60,-.70),H,.19,.20,"neck","body",.08); s.ell(H,V(.31,.25,.25),"head","body",.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,gold); c=paint_on(c,smooth(.13,.07,y),cream)
        c=paint_on(c,smooth(1.0,.80,np.sqrt((x/.20)**2+((y-.62)/.36)**2))*smooth(-.80,-.90,z),cream); return c
    m=bake(M,s,1500,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the house: a great coiled shell, its whorls drawn as raised cords, lying to the back
    C=V(0,.78,.42)
    lump(M,C,V(.55,.58,.54),V(0,1,0),violet,wr,rng,18,12,.02,1.0)
    for q in(-1,1):
        a=np.linspace(0,4.6*np.pi,44); r=.44*(1-a/(5.4*np.pi))
        pts=[C+V(q*np.sqrt(max(.02,1-(ri/.60)**2))*.56,np.sin(t+1.2)*ri,np.cos(t+1.2)*ri) for t,ri in zip(a,r)]
        pipe(M,pts,[.050,.042,.030,.014],lambda p:wr,(lav,cream),5,line=.8,rings=56)
    # the porch: a plank deck with a cushion, two posts and a scalloped awning
    lump(M,V(0,.775,-.20),V(.31,.055,.27),V(0,1,0),wood,wr,rng,12,5,.02,1.0)
    lump(M,V(0,.83,-.22),V(.19,.050,.17),V(0,1,0),mix(violet,WHITE,.25),wr,rng,12,5,.03,.8)
    for x in np.linspace(-.20,.20,5): pipe(M,[V(x,.828,-.46),V(x,.828,-.38)],[.014,.014],lambda p:wr,(mix(wood,dk,.4),mix(wood,dk,.4)),3,line=0,rings=2)
    for q in(-1,1):
        pipe(M,[V(q*.30,.80,-.06),V(q*.38,1.35,.02),V(q*.38,1.82,.08)],[.032,.028,.028],lambda p:wr,(wood,wood),6,line=1.0,rings=8)
    nu=13
    grid=[[V(x,1.88+.10*np.cos(x*2.6)-.02*t+(-.05*abs(np.sin(x*14)) if t==1 else 0),.34-.50*t+.06*np.sin(t*np.pi)) for x in np.linspace(-.46,.46,nu)] for t in (0,.34,.68,1)]
    cols=[[cream if (k//2)%2 else mix(violet,WHITE,.2) for k in range(nu)] for _ in range(4)]
    sheet(M,grid,cols,np.tile(wr,(4,nu,1)),.022,0.,0.,1.0)
    # the night lamp, hung off one post
    l=V(.56,1.50,-.10); pipe(M,[V(.38,1.78,.07),V(.56,1.76,-.08),l+V(0,.08,0)],[.014,.012,.010],lambda p:wr,(dk,dk),4,line=.5,rings=7)
    lump(M,l,V(.075,.095,.075),V(0,1,0),hexc("#ffd76a"),wr,rng,9,7,.0,.8,.9)
    for y,r in((.085,.05),(-.085,.045)): ring(M,l+V(0,y,0),r,V(0,1,0),.016,wr,gold,4,10)
    # sonnel's horn, grown into a chimney that breathes slow rings
    pipe(M,[V(0,1.20,.56),V(0,1.46,.64),V(0,1.62,.72)],[.13,.085,.095],lambda p:wr,(deep,violet),10,line=1.0,rings=10)
    lathe(M,V(0,0,.74),((.085,1.58),(.13,1.68),(.22,1.75)),lambda t,u,p:mix(violet,lav,t),wr,20,0.,.03,lambda t,u,p:deep,line=1.0)
    ring(M,V(0,1.75,.74),.22,V(0,1,0),.024,wr,gold,5,22)
    for y,r in((1.90,.11),(2.02,.17)):
        for a0 in(.3,2.4,4.5): ring(M,V(0,y,.74),r,V(0,1,0),.013,wr,lav,3,7,.8,0.,0.,a0,a0+1.3)
    for q in(-1,1):
        p=[H+V(q*.14,.19,.0),H+V(q*.34,.42,-.02),H+V(q*.56,.34,-.08),H+V(q*.64,.14,-.12)]
        pipe(M,p,[.052,.034,.022,.017],lambda x:wh,(gold,gold),7,line=.9,rings=13); lump(M,p[-1],V(.066,.090,.066),V(0,1,0),violet,wh,rng,8,6,.0,1.0,.25)
    shard(M,s.surf(H,norm(V(0,.66,-1))),V(0,.35,-1),.12,.065,wh,violet,WHITE*.95,.8,6)
    face(M,s,skin,H+V(0,.01,0),.118,violet,"gentle",aim=(.46,.12,-.88),lidc=mix(gold,hexc("#8a5a18"),.45))
    shut(M,skin,s,H,[(x,-.38+.9*x*x) for x in np.linspace(-.28,.28,7)],dk,.016)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ sylquor: the root that listens; an ear of leaf on every ring of it
def _earleaf(M,p,d,face_,L,W,w,out,inner,dk):
    """a cupped ear-shaped leaf: a rim, a pale hollow and a dark midrib"""
    d=norm(d); f=norm(face_-d*np.dot(face_,d)); r=np.cross(d,f); nu,nv=8,7
    grid=[[p+d*L*t+r*W*np.sin(np.pi*min(.96,t*.82+.06))*(1-.35*t)*u+f*W*.55*(u*u-.35)*np.sin(np.pi*t) for u in np.linspace(-1,1,nv)] for t in np.linspace(0,1,nu)]
    cols=[[out if k in(0,nv-1) or i>=nu-2 else (mix(out,dk,.5) if k==nv//2 else inner) for k in range(nv)] for i in range(nu)]
    sheet(M,grid,cols,np.tile(w,(nu,nv,1)),.014,.25,0.,1.0,[[out]*nv]*nu)

def sylquor(b,s,J,M,rng):
    bark,plum,aqua=cols_of(b); dk=lids(plum); wood=mix(bark,hexc("#8a6248"),.55); deep=mix(wood,plum,.6); leafc=mix(aqua,hexc("#2a9a6a"),.45); pale=mix(aqua,WHITE,.55)
    wh=_one(M,"head")
    H=V(0,1.14,-.78)
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"],J["tail5"],V(-.12,.37,2.3)],["root","tail1","tail2","tail3","tail4","tail5"])
    # the rearing fore-part
    s.ell(H,V(.30,.28,.28),"head","body",.06); s.cone(V(0,.78,-.60),H,.19,.18,"neck","body",.07); s.cone(V(.05,.48,-.30),V(0,.80,-.62),.23,.19,"chest","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,bark); c=paint_on(c,smooth(1.30,1.40,y),wood)
        c=paint_on(c,smooth(.90,.74,y)*smooth(-.74,-.86,z),plum); c=paint_on(c,smooth(.6,.85,np.sin(y*30))*smooth(1.0,.85,y),wood); return c
    m=bake(M,s,1100,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the body: a knotted root that snakes away, thick rings of it, each with its ear turned up
    pts=[V(.06,.46,-.26),V(.14,.42,.10),V(.09,.40,.45),V(-.04,.38,.80),V(-.14,.36,1.20),V(-.08,.34,1.62),V(.06,.32,2.02),V(.14,.30,2.34)]
    rad=(.24,.22,.21,.19,.17,.14,.10,.04)
    pipe(M,pts,rad,wf,(bark,wood),9,line=1.0,rings=28)
    sp=locks.Spine(pts); R=lambda u:np.interp(u,np.linspace(0,1,len(rad)),rad)
    for i,u in enumerate((.04,.18,.32,.46,.60,.74,.87)):
        o=sp.at(u); w=wf(o); ring(M,o,R(u)*1.04,sp.tan(u),.030,w,deep,4,12,line=.6)
        o=sp.at(u+.06); k=1-u*.55; q=1 if i%2 else -1
        _earleaf(M,o+V(q*R(u)*.3,R(u)*.75,0),V(q*.55,1,.25),V(0,.15,-1),.50*k,.17*k,wf(o),leafc,pale,dk)
    # root legs: knees high, toes like root ends
    for i in range(14):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); q=-1 if i%2==0 else 1; a=J[f"leg{i}u"]; K=J[f"leg{i}l"]; f=V(K[0]+q*.13,0,K[2]-.04)
        knee=K+V(q*.03,.02,0)
        pipe(M,[a,(a+knee)*.5+V(0,.05,0),knee],[.085,.078,.058],lambda p,u=u:u,(wood,bark),5,line=1.0,rings=4)
        pipe(M,[knee,(knee+f)*.5+V(q*.05,.02,0),f+V(0,.05,0)],[.058,.046,.052],lambda p,l=l:l,(bark,wood),5,line=1.0,rings=4)
        for dx,dz in((q*.09,-.07),(q*.11,.05)): pipe(M,[f+V(0,.06,0),f+V(dx,.012,dz)],[.036,.010],lambda p,l=l:l,(wood,deep),4,line=1.0,rings=2)
    # the two great listening ears, cupped forward, and a beard of fine roots
    for q in(-1,1):
        base=H+V(q*.20,.14,.02); pipe(M,[H+V(q*.14,.08,0),base+V(q*.05,.05,0)],[.085,.070],lambda x:wh,(wood,leafc),7,line=1.0,rings=4)
        _earleaf(M,base,V(q*.72,.70,.05),V(-q*.15,0,-1),.92,.29,wh,leafc,pale,dk)
        lump(M,base+norm(V(q*.72,.70,.05))*.96,V(.040,.040,.040),V(0,1,0),aqua,wh,rng,7,5,.0,.6,.9)
    for k,(x,L) in enumerate(((-.16,.34),(-.08,.52),(.0,.62),(.08,.46),(.16,.30))):
        p=s.surf(H,norm(V(x*3.2,-.85,-.75)))
        pipe(M,[p,p+V(x*.3,-L*.5,-.08),p+V(x*.7+(.05 if k%2 else -.05),-L,-.02)],[.030,.018,.006],lambda x_:wh,(wood,aqua),4,line=.8,rings=8,flut=.35,glow=.2)
    shard(M,s.surf(H,norm(V(0,.55,-1))),V(0,.3,-1),.13,.070,wh,aqua,WHITE*.95,.9,6)
    face(M,s,skin,H+V(0,-.01,0),.108,aqua,"gentle",aim=(.46,.06,-.87),lidc=dk)
    shut(M,skin,s,H,[(x,-.52+.5*x*x) for x in np.linspace(-.20,.20,6)],dk,.012)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ the kelp sleepers: a bearded pup and the island it grows into
def _frond(M,p0,p1,p2,W,w,c0,c1,flut=.45,n=9):
    """one flat kelp blade with a crinkled edge"""
    T=np.linspace(0,1,n); P=[(1-t)**2*p0+2*(1-t)*t*p1+t*t*p2 for t in T]
    grid=[]
    for i,(t,p) in enumerate(zip(T,P)):
        d=norm(P[min(n-1,i+1)]-P[max(0,i-1)]); r=norm(np.cross(d,V(0,0,1) if abs(d[2])<.9 else V(1,0,0))); r=r if r[0]>0 else -r
        k=W*np.sin(np.pi*min(.97,t*.85+.10))
        grid.append([p+r*k*u+V(0,0,-1)*(.022*np.sin(t*17+u*2) if u else 0) for u in(-1,0,1)])
    cols=[[mix(c0,c1,t)*(.8 if u==0 else 1) for u in(-1,0,1)] for t in T]
    sheet(M,grid,cols,np.tile(w,(n,3,1)),.010,.1,flut*T[:,None]*np.ones((n,3)),.9)

def _fish(M,p,d,w,col,dk,k=1.0):
    d=norm(d); up=V(0,1,0)
    lump(M,p,V(.050,.085,.060)*k,d,col,w,np.random.default_rng(3),8,6,.0,.9,.2)
    for q in(-1,1):
        M.crystal(p-d*.075*k,norm(-d+up*q*.8),.085*k,.030*k,M.names[int(np.argmax(w))],col,WHITE*.95,.2,4)
        side=norm(np.cross(d,up))*q; lump(M,p+d*.035*k+side*.052*k+up*.012*k,V(.014,.014,.014)*k,side,dk,w,np.random.default_rng(3),6,4,.0,0.)

def paddon(b,s,J,M,rng):
    tan,cream,kelp=cols_of(b); dk=lids(tan); deep=mix(tan,hexc("#3a1c14"),.5); k2=mix(kelp,hexc("#0e3a2a"),.45); k3=mix(kelp,hexc("#c8d850"),.4); orange=hexc("#ff8a2a")
    wh=_one(M,"head"); wn=_one(M,"neck")
    H=V(0,.86,-.30)
    s.ell(H,V(.29,.25,.26),"head","body",.07); s.cone(V(0,.28,.05),V(0,.66,-.24),.27,.19,"neck","body",.13); s.ell(V(0,.26,.14),V(.30,.25,.32),"root","body",.14)
    s.cone(V(0,.20,.32),J["tail2"],.19,.075,"tail1","body",.09)
    s.ell(V(0,.77,-.54),V(.17,.10,.13),"jaw","body",.05)
    for q,w_ in((-1,"wing0"),(1,"wing1")):
        a=J[w_]; e=V(q*.44,.055,-.40); s.cone(a+V(0,.06,.03),e,.11,.065,w_,"body",.03); s.ell(e+V(q*.05,-.012,-.07),V(.12,.038,.15),w_,"body",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,tan)
        c=paint_on(c,smooth(1.0,.8,np.sqrt((x/.22)**2+((y-.78)/.14)**2))*smooth(-.40,-.48,z),cream)
        c=paint_on(c,smooth(.24,.16,np.abs(x))*smooth(-.0,-.12,z)*smooth(.75,.6,y),cream); c=paint_on(c,smooth(.11,.05,y),deep); return c
    m=bake(M,s,1400,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    # a tail fluke flicked up
    for q in(-1,1): _frond(M,J["tail2"]+V(0,.02,0),J["tail2"]+V(q*.14,.04,.14),J["tail2"]+V(q*.27,.20,.17),.085,_one(M,"tail2"),deep,tan,0.)
    # the beard: long blades from the chin to the sand, two little tenants in it
    for i,(x,L,W) in enumerate(((-.22,.55,.060),(-.14,.72,.072),(-.05,.80,.075),(.05,.76,.072),(.14,.68,.070),(.22,.50,.060))):
        p0=V(x*.62,.73-abs(x)*.1,-.62+abs(x)*.30)
        _frond(M,p0,p0+V(x*.55,-L*.45,-.19),p0+V(x*1.55,-L*.92,-.06-.05*(i%2)),W,wn,k2,kelp if i%2 else k3,.35)
    _fish(M,V(-.20,.34,-.72),V(-1,.15,-.35),wn,orange,INK,1.15); _fish(M,V(.25,.50,-.68),V(.8,.5,-.4),wn,mix(orange,WHITE,.35),INK,.85)
    for q in(-1,1):
        for dy,L in((.02,.30),(-.03,.26)):
            p=s.surf(V(0,.78,-.54),norm(V(q*.8,dy*4,-.7)))
            pipe(M,[p,p+V(q*L*.6,.04+dy,-.07),p+V(q*L,-.03+dy*2,-.02)],[.011,.008,.003],lambda x:wh,(cream,WHITE*.95),3,line=.5,rings=7,flut=.2)
    lump(M,V(0,.815,-.665),V(.070,.045,.040),V(0,0,-1),deep,_one(M,"jaw"),rng,8,5,.0,1.0)
    # one blade worn as a cap
    _frond(M,H+V(.06,.22,.02),H+V(-.12,.42,-.08),H+V(-.36,.22,-.14),.11,wh,kelp,k3,.3)
    lump(M,H+V(.08,.25,.02),V(.050,.070,.050),V(.3,1,0),k3,wh,rng,8,6,.0,1.0,.2)
    pts=face(M,s,skin,H+V(0,.03,0),.108,kelp,"bright",aim=(.47,.13,-.87),lidc=dk)
    for p in pts: brow(M,skin,p,.108,deep,-.16,H,1.20)
    finish(M,s,low=.3,stroke=.35)

def archelisk(b,s,J,M,rng):
    plum,cream,kelp=cols_of(b); dk=lids(plum); deep=mix(plum,hexc("#1c0a14"),.5); k2=mix(kelp,hexc("#0e3a2a"),.45); k3=mix(kelp,hexc("#c8d850"),.4); sand=hexc("#e8c47a"); trunk=hexc("#8a5a34"); orange=hexc("#ff8a2a")
    wh=_one(M,"head"); wn=_one(M,"neck"); wr=_one(M,"root")
    H=V(0,1.02,-.74)
    # afloat on its back: a long raft of a body, the head lifted to look along it
    s.ell(V(0,.30,.06),V(.55,.29,.74),"root","body",.14); s.cone(V(0,.34,-.46),H+V(0,-.12,.06),.31,.21,"neck","body",.15); s.ell(H,V(.31,.27,.28),"head","body",.08)
    s.cone(V(0,.24,.62),J["tail2"],.24,.11,"tail1","body",.12); s.ell(V(0,.92,-1.0),V(.19,.11,.14),"jaw","body",.05)
    for q,w_ in((-1,"wing0"),(1,"wing1")):
        a=J[w_]+V(q*.14,.06,0); e=V(q*.66,.44,-.30); h=V(q*.24,.63,-.26)
        s.cone(a,e,.14,.105,w_,"body",.03); s.cone(e,h,.105,.075,w_,"body",.02); s.ell(h+V(-q*.05,0,0),V(.14,.055,.11),w_,"body",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum)
        c=paint_on(c,smooth(1.05,.82,np.sqrt((x/.46)**2+((z-.05)/.68)**2))*smooth(.34,.44,y),cream)
        c=paint_on(c,smooth(1.0,.8,np.sqrt((x/.22)**2+((y-.94)/.14)**2))*smooth(-.86,-.94,z),cream); return c
    m=bake(M,s,1700,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    for q in(-1,1): _frond(M,J["tail2"],J["tail2"]+V(q*.20,.14,.22),J["tail2"]+V(q*.42,.46,.20),.13,_one(M,"tail2"),deep,plum,0.)
    # the island on its belly: sand, turf, a wind-bent tree and a shell
    lump(M,V(0,.555,.22),V(.38,.11,.42),V(0,1,0),sand,wr,rng,14,6,.08,1.0)
    lump(M,V(-.02,.625,.27),V(.27,.095,.30),V(0,1,0),kelp,wr,rng,12,6,.12,.9)
    T=[V(-.02,.66,.34),V(.02,.94,.38),V(.14,1.20,.36),V(.28,1.36,.30)]
    pipe(M,T,[.078,.060,.048,.036],lambda p:wr,(trunk,mix(trunk,sand,.3)),8,line=1.0,rings=12)
    sp=locks.Spine(T)
    for u in(.2,.4,.6,.8): ring(M,sp.at(u),np.interp(u,(0,1),(.078,.036))*1.08,sp.tan(u),.013,wr,mix(trunk,dk,.4),3,9,line=0)
    top=T[-1]
    for i in range(7):
        a=i*2*np.pi/7+.2; d=V(np.cos(a),0,np.sin(a))
        _frond(M,top,top+d*.24+V(0,.22,0),top+d*.56+V(0,-.04-.05*(i%2),0),.085,wr,k2 if i%2 else kelp,k3,.35,8)
    for dx,dz in((-.05,.0),(.05,.04),(0,-.05)): lump(M,top+V(dx,-.05,dz),V(.050,.058,.050),V(0,1,0),trunk,wr,rng,7,5,.04,.8)
    for x,z,col in((-.22,.08,hexc("#ff6a7a")),(.20,.06,WHITE*.93),(.22,.46,hexc("#ffd050"))):
        lump(M,V(x,.69,z),V(.035,.030,.035),V(0,1,0),col,wr,rng,7,4,.05,.7)
        for k in range(5): a=k*2*np.pi/5; lump(M,V(x+np.cos(a)*.046,.675,z+np.sin(a)*.046),V(.026,.012,.026),V(0,1,0),mix(col,WHITE,.3),wr,rng,6,3,.0,.4)
    _fish(M,V(.60,.20,-.02),V(.4,.7,-.6),wr,orange,INK,1.5)
    # the grown beard, spread over its own chest
    for i,(x,L,W) in enumerate(((-.24,.46,.070),(-.13,.62,.085),(0,.70,.090),(.13,.60,.085),(.24,.44,.070))):
        p0=V(x*.6,.87-abs(x)*.12,-1.04+abs(x)*.30)
        _frond(M,p0,p0+V(x*.6,-L*.45,-.22),p0+V(x*1.6,-L*.86,-.06),W,wn,k2,kelp if i%2 else k3,.3)
    for q in(-1,1):
        p=s.surf(V(0,.92,-1.0),norm(V(q*.55,-.45,-.75))); pipe(M,[p,p+V(q*.04,-.10,-.06),p+V(q*.02,-.22,-.05)],[.040,.030,.004],lambda x:wh,(WHITE*.93,sand),6,line=1.0,rings=8)
        for dy,L in((.04,.34),(-.04,.28)):
            p=s.surf(V(0,.92,-1.0),norm(V(q*.85,dy*3,-.6)))
            pipe(M,[p,p+V(q*L*.6,.04+dy,-.06),p+V(q*L,-.05+dy*2,0)],[.013,.009,.003],lambda x:wh,(cream,WHITE*.95),3,line=.5,rings=7,flut=.2)
    lump(M,V(0,.975,-1.125),V(.085,.055,.045),V(0,0,-1),deep,_one(M,"jaw"),rng,8,5,.0,1.0)
    pts=face(M,s,skin,H+V(0,.04,0),.108,kelp,"sleepy",aim=(.46,.16,-.87),lidc=dk)
    for p in pts: brow(M,skin,p,.108,mix(cream,plum,.35),-.10,H,1.22)
    finish(M,s,low=.3,stroke=.35)

HAND=dict(sonnavar=sonnavar,sylquor=sylquor,paddon=paddon,archelisk=archelisk)
