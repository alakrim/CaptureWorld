"""Five more told apart by what they carry: a painted false face, a tuning fork, a row of whistling cacti,
a mossy log full of frogs and a flower of a mouth lying flat in the mud."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one, closed, leaf
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import toes
from hand15 import ring
from hand16 import lids, legs_jointed

def _zig(M,a,b_,w,col,rng,r=.012,jag=.07,n=6):
    pts=[a+(b_-a)*t+(V(*rng.uniform(-jag,jag,3)) if 0<k<n-1 else 0) for k,t in enumerate(np.linspace(0,1,n))]
    for p,q in zip(pts,pts[1:]): pipe(M,[p,(p+q)*.5,q],[r,r,r*.7],lambda p_:w,(col,WHITE*.95),3,glow=1.,flut=.25,line=0,rings=3)

def _stumps(s,J,r,drop=.55):
    for i in range(4):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; q=np.sign(K[0]); an=V(K[0]+q*.04,r*.9,K[2]-.04)
        s.cone(J[u],K,r*1.5,r*1.1,u,"body",.06); s.cone(K,an,r*1.1,r*.9,l,"leg",.03); toes(s,an,l,r*1.6,r*.55,part="foot",drop=drop)

def _oval(M,C,right,up,out,rx,ry,depth,w,col,rim=None,line=1.0,n=20,glow=0.):
    """a domed oval plate: a mask, an eye socket, a patch"""
    P=[C+out*depth];N=[out];Cc=[col]
    for r in(.45,.75,.93,1.0):
        for k in range(n):
            a=2*np.pi*k/n; d=right*np.cos(a)*rx+up*np.sin(a)*ry
            P.append(C+d*r+out*depth*np.sqrt(max(0,1-r*r*.92))); N.append(norm(out+norm(d)*r*.8)); Cc.append(col if r<.9 or rim is None else rim)
    F=[(0,1+k,1+(k+1)%n) for k in range(n)]
    for j in range(3):
        for k in range(n): a,b_=1+j*n+k,1+j*n+(k+1)%n; F+=[(a,a+n,b_),(b_,a+n,b_+n)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,np.array(Cc),np.tile((glow,0.),(len(P),1)),w=np.tile(w,(len(P),1)),line=line)

# ------------------------------------------------------------------ skulkrab: a plain little crab under a shell that wears someone else's face
def skulkrab(b,s,J,M,rng):
    bone,plum,acid=cols_of(b); dk=mix(plum,hexc("#0c0410"),.6); deep=mix(plum,hexc("#1c0c28"),.45); ivory=mix(bone,WHITE,.3); shade=mix(bone,plum,.35)
    wc=_one(M,"chest"); wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.56,-.36)
    s.ell(V(0,.54,.02),V(.42,.18,.34),"root","body",.08); s.ell(H,V(.22,.15,.16),"head","body",.07)
    for i,q in enumerate((-1,1)):   # pincers
        a,ab=f"arm{i}",f"arm{i}b"; h=V(q*.74,.34,-.76)
        s.cone(J[a],J[ab],.10,.075,a,"arm",.04); s.cone(J[ab],h,.085,.14,ab,"arm",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,bone); c=paint_on(c,smooth(.6,.85,np.sin(x*17+z*9)*np.sin(z*19-y*13)),shade)
        return paint_on(c,smooth(.50,.40,y)*(1-part(m,"arm")),plum)
    m=bake(M,s,1500,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    for i,q in enumerate((-1,1)):
        w=_one(M,f"arm{i}b"); h=V(q*.74,.34,-.76)
        for dy,L in((.07,.30),(-.07,.22)):
            pipe(M,[h+V(0,dy,0),h+V(-q*.05,dy*1.7,-L*.7),h+V(-q*.14,dy*.5,-L)],[.085,.055,.006],lambda p:w,(bone,dk),7,line=1.0,rings=8)
    feet=[V(q*x,.0,z) for x,z in((1.12,-.46),(1.22,.10),(1.02,.66)) for q in(-1,1)]
    legs_jointed(M,J,rng,feet,.052,bone,plum,arch=.6,band=plum,tuft=plum,puff=False)
    # the shell: a high dark carapace tipped up at the back, where the face is
    C=V(0,.86,.20); R=V(.62,.50,.50); n_,nr=30,11; tilt=-.30
    def rot(o): x,y,z=o; return V(x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt))
    def on(th,a,out=0.): return C+rot(V(np.sin(th)*np.sin(a)*(R[0]+out),np.cos(th)*(R[1]+out),np.sin(th)*np.cos(a)*(R[2]+out)))
    TH=np.linspace(.03,2.15,nr)
    P=np.array([on(t,2*np.pi*k/n_) for t in TH for k in range(n_)]); Nn=norm(P-C)
    Cc=np.array([mix(mix(plum,deep,j/nr),shade,.5 if j==nr-1 else (.35 if (k*7+j*3)%11==0 else 0)) for j in range(nr) for k in range(n_)])
    F=[]
    for j in range(nr-1):
        for k in range(n_): q0,q1=j*n_+k,j*n_+(k+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
    M.add(P,M._orient(P,np.array(F),Nn),Nn,Cc,np.zeros((len(P),2)),w=np.tile(wc,(len(P),1)),line=1.0)
    pipe(M,[on(2.15,a,.01) for a in np.linspace(0,2*np.pi,25)],[.045]*25,lambda p:wc,(shade,shade),6,line=1.0,rings=34)
    # the false face it grew, looking back at whoever follows: not a skull, a startled person's face
    out=norm(rot(V(0,.22,1))); up=norm(V(0,1,0)-out*out[1]); right=np.cross(up,out)
    F0=C+rot(V(0,.06,.46)); skin_=mix(bone,hexc("#e8a878"),.55); blush=mix(skin_,hexc("#d8485c"),.55); hair=mix(plum,hexc("#140818"),.4)
    _oval(M,F0,right,up,out,.34,.36,.12,wc,mix(skin_,WHITE,.18),skin_)
    _oval(M,F0-out*.02,right,up,-out,.34,.36,.06,wc,deep,plum)
    for q in(-1,1):
        e=F0+right*q*.135+up*.060+out*.122
        _oval(M,e,right,up,out,.092,.092,.016,wc,WHITE*.96,WHITE*.8,.9,16)
        _oval(M,e-up*.008+out*.018,right,up,out,.048,.056,.010,wc,mix(acid,hexc("#1c5820"),.45),None,.3,12,.5)
        _oval(M,e-up*.008+out*.030,right,up,out,.024,.030,.006,wc,INK,None,0,10)
        _oval(M,e+right*.020+up*.018+out*.040,right,up,out,.011,.011,.004,wc,WHITE,None,0,8,.8)
        pipe(M,[F0+right*q*x+up*y+out*(.13-.25*x*x) for x,y in((.055,.205),(.13,.245),(.22,.200))],[.014,.022,.008],lambda p:wc,(hair,hair),4,line=0,rings=8)
        _oval(M,F0+right*q*.195-up*.085+out*.095,right,up,out,.060,.040,.008,wc,blush,None,0,12)
    pipe(M,[F0+up*.02+out*.14,F0-up*.065+out*.165,F0+right*.028-up*.085+out*.145],[.012,.022,.012],lambda p:wc,(skin_,blush),5,line=0,rings=6)
    _oval(M,F0-up*.190+out*.108,right,up,out,.058,.072,.010,wc,mix(blush,hair,.75),blush,.4,14)
    for th,a,L in((.55,1.7,.20),(.55,-1.7,.20),(.9,1.9,.15),(.9,-1.9,.15),(.35,3.14,.18)):
        M.crystal(on(th,a,-.02),norm(on(th,a)-C),L,.050,"chest",shade,ivory,0.,4)
    # its own shy eyes, up on two short stalks, and long feelers
    eyes=[]
    for q in(-1,1):
        o=H+V(q*.10,.08,-.08); tip=o+V(q*.07,.25,-.09)
        pipe(M,[o,(o+tip)*.5+V(q*.02,0,0),tip],[.050,.036,.040],lambda p:wh,(bone,shade),7,line=1.0,rings=6)
        lump(M,tip+V(0,.045,0),V(.085,.085,.085),V(0,1,0),ivory,wh,rng,10,8,.0,1.0)
        c=tip+V(0,.045,0); d=norm(V(q*.25,.05,-1)); p=c+d*.085
        lump(M,p-d*.008,V(.046,.052,.046),V(0,1,0),mix(acid,dk,.25),wh,rng,8,6,.0,0.,.5); lump(M,p+d*.024,V(.026,.030,.026),V(0,1,0),INK,wh,rng,7,5,.0,0.)
        lump(M,p+d*.040+V(q*.012,.016,0),V(.009,.009,.009),V(0,1,0),WHITE,wh,rng,5,3,.0,0.,.8)
        ant=[H+V(q*.05,.05,-.15),H+V(q*.20,.18,-.34),H+V(q*.42,.14,-.46),H+V(q*.55,.0,-.50)]
        pipe(M,ant,[.016,.012,.008,.003],lambda p:wh,(plum,acid),4,flut=.35,line=.5,rings=12)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ zappeg: a beetle that carries its own tuning fork
def zappeg(b,s,J,M,rng):
    rose,cream,cyan=cols_of(b); dk=lids(rose); deep=mix(rose,hexc("#3a0c4c"),.55); pink=mix(rose,WHITE,.35); ore=mix(cyan,hexc("#0c5868"),.45); lit=mix(cyan,WHITE,.5)
    wc=_one(M,"chest"); wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.64,-.44)
    s.ell(H,V(.19,.17,.16),"head","body",.05); s.ell(V(0,.56,-.16),V(.22,.18,.20),"chest","body",.07); s.ell(V(0,.54,.14),V(.25,.17,.30),"root","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,deep); c=paint_on(c,smooth(.60,.50,y),cream); return paint_on(c,smooth(-.34,-.44,z)*smooth(.70,.62,y),cream)
    m=bake(M,s,1100,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    # a jointed shell: three overlapping plates down its back, each with a pale lip and a spot either side
    for k,(z,rx,ry,rz,y,wt) in enumerate(((-.17,.29,.21,.17,.62,wc),(.08,.34,.25,.19,.61,wr),(.34,.29,.21,.18,.57,wr))):
        C=V(0,y,z); n_,nr=18,6
        P=np.array([C+V(np.sin(t)*rx*np.sin(a),np.sin(t)*ry*np.cos(a)*1.0 if False else ry*np.cos(a)*np.sin(t),-np.cos(t)*rz) for t in np.linspace(.25,np.pi-.25,nr) for a in np.linspace(-1.95,1.95,n_)])
        Nn=norm((P-C)/V(rx*rx,ry*ry,rz*rz))
        Cc=np.array([pink if j==nr-1 else mix(rose,deep,.6 if i in(0,n_-1) else .0 if j>1 else .25) for j in range(nr) for i in range(n_)])
        F=[]
        for j in range(nr-1):
            for i in range(n_-1): q=j*n_+i; F+=[(q,q+1,q+n_),(q+1,q+n_+1,q+n_)]
        M.add(P,M._orient(P,np.array(F),Nn),Nn,Cc,np.zeros((len(P),2)),w=np.tile(wt,(len(P),1)),line=1.0)
        pipe(M,[C+V(rx*np.sin(a)*.99,ry*np.cos(a)*.99,rz*.95) for a in np.linspace(-1.9,1.9,13)],[.022]*13,lambda p:wt,(pink,cream),5,line=.8,rings=18)
        for q in(-1,1):
            d=norm(V(q*.8,.55,0)); p=C+V(q*rx*.79,ry*.60,0); lump(M,p,V(.055,.030,.055),d,cyan,wt,rng,8,4,.0,0.,.6)
    feet=[V(q*x,.0,z) for x,z in((.62,-.48),(.72,.04),(.62,.56)) for q in(-1,1)]
    legs_jointed(M,J,rng,feet,.036,deep,rose,arch=.7,band=cyan,tuft=pink,puff=False)
    # the tuning fork of ore that grows out of its back, humming
    base=V(0,.80,.12); yoke=V(0,1.02,.20)
    pipe(M,[base,(base+yoke)*.5,yoke],[.095,.062,.060],lambda p:wr,(deep,ore),9,line=1.0,rings=6)
    tips=[]
    for q in(-1,1):
        pts=[yoke,V(q*.16,1.10,.22),V(q*.22,1.30,.25),V(q*.23,1.72,.31)]; tips.append(pts[-1])
        pipe(M,pts,[.062,.055,.052,.046],lambda p:wr,(ore,cyan),8,glow=.25,line=1.0,rings=14)
        M.crystal(pts[-1]-V(0,.03,0),norm(V(q*.03,1,.12)),.20,.070,"root",cyan,lit,.8,5)
        for y in(1.24,1.40): ring(M,V(q*.22,y,.25+(y-1.30)*.14),.058,V(0,1,0),.017,wr,pink,4,12)
    for dy in(.0,-.22): _zig(M,tips[0]+V(0,dy+.04,0),tips[1]+V(0,dy+.04,0),wr,lit,rng,.013,.065,6)
    for q in(-1,1):   # sound going out from the prongs
        for k,r in enumerate((.11,.17)): ring(M,V(q*(.25+.07*k),1.62,.30),r,V(q,0,0),.008,wr,lit,3,10,.9,0.,0.,-.8,.8)
    # the long snout it taps with, ending in a little hammer of ore
    snout=[H+V(0,-.05,-.13),H+V(0,-.02,-.32),H+V(0,-.11,-.47),H+V(0,-.27,-.53),H+V(0,-.38,-.53)]
    pipe(M,snout,[.078,.048,.038,.034,.034],lambda p:wh,(rose,cream),9,line=1.0,rings=14)
    pipe(M,[snout[-1]+V(-.11,-.02,0),snout[-1]+V(0,-.02,0),snout[-1]+V(.11,-.02,0)],[.062,.045,.062],lambda p:wh,(cyan,cyan),8,glow=.4,line=1.0,rings=8)
    for q in(-1,1):
        p=[H+V(q*.09,.13,-.04),H+V(q*.18,.31,-.10),H+V(q*.30,.34,-.20)]
        pipe(M,p,[.022,.014,.012],lambda x:wh,(deep,rose),5,flut=.2,line=.8,rings=8); lump(M,p[-1],V(.048,.048,.048),V(0,1,0),cyan,wh,rng,8,6,.0,.8,.6)
    face(M,s,skin,H+V(0,.015,0),.082,mix(cyan,hexc("#106878"),.3),"bright",aim=(.56,.16,-.82),lidc=dk)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ prickwin: a low lizard with an organ of cactus pipes down its back
def prickwin(b,s,J,M,rng):
    clay,sand,green=cols_of(b); dk=lids(clay); deep=mix(clay,hexc("#3c1008"),.5); leafg=mix(green,hexc("#1f6a3a"),.45); pale=mix(green,WHITE,.45); pink=hexc("#ff6fa8"); gold=hexc("#ffd23a")
    wh=_one(M,"head")
    H=V(0,.62,-.84)
    s.ell(V(0,.36,-.02),V(.38,.21,.56),"chest","body",.10); s.cone(V(0,.40,-.44),H,.17,.17,"neck","body",.09)
    s.ell(H,V(.24,.18,.24),"head","body",.06); s.ell(H+V(0,-.04,-.18),V(.15,.09,.12),"head","muzzle",.05)
    tail=[V(0,.38,.46),V(0,.34,.66),V(0,.25,1.02),V(0,.20,1.40),V(0,.34,1.62)]
    for a_,b_,r0,r1,bn in zip(tail,tail[1:],(.20,.15,.11,.075),(.15,.11,.075,.045),("root","tail1","tail2","tail3")): s.cone(a_,b_,r0,r1,bn,"body",.06)
    _stumps(s,J,.085)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,clay); c=paint_on(c,smooth(.30,.20,y)*smooth(.9,.6,z)+smooth(.55,.48,y)*smooth(-.8,-.9,z),sand)
        c=paint_on(c,smooth(.5,.8,np.sin(z*19+np.abs(x)*9))*smooth(.34,.46,y)*(z>-.6),mix(clay,deep,.55)); return paint_on(c,part(m,"foot"),sand)
    m=bake(M,s,1700,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the pipes: ribbed, open at the top, short at both ends and tall in the middle
    for k,(z,h,r,bn) in enumerate(((-.40,.30,.062,"chest"),(-.22,.50,.072,"chest"),(-.03,.72,.082,"chest"),(.17,.90,.086,"root"),(.37,.66,.078,"root"),(.55,.44,.066,"root"),(.74,.28,.052,"tail1"))):
        w=_one(M,bn); base=V(0,.50 if z<.6 else .40,z); d=norm(V(0,1,.06+.10*z)); top=base+d*h; n_=12
        P=[];N=[];C=[]
        rings_=((0.,1.06),(.35,1.0),(.70,.98),(.93,.96),(1.0,.82),(1.03,.55))
        for t,rr in rings_:
            for i in range(n_):
                a=2*np.pi*i/n_; o=V(np.sin(a),0,np.cos(a)); rib=1.0+.16*(i%2==0)
                P.append(base+d*h*t+o*r*rr*rib); N.append(norm(o+V(0,.6 if t>=1 else 0,0))); C.append(mix(leafg,green,t) if i%2 else mix(green,pale,t))
        F=[]
        for j in range(len(rings_)-1):
            for i in range(n_): q0,q1=j*n_+i,j*n_+(i+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
        closed(M,P,F,N,C,w,0.,0.,1.0)
        ring(M,top+d*.012,r*.58,d,r*.20,w,pale,5,14)
        lump(M,top,V(r*.55,.012,r*.55),d,hexc("#14381c"),w,rng,9,4,.0,0.)
        for t in(.3,.55,.8):
            for i in range(0,n_,4):
                a=2*np.pi*(i+2*(t>.5 and t<.7))/n_; o=V(np.sin(a),0,np.cos(a)); M.crystal(base+d*h*t+o*r*1.1,norm(o+V(0,.35,0)),.055,.009,bn,sand,WHITE*.95,.1,3)
        lump(M,base+V(0,.015,0),V(r*1.45,r*.6,r*1.45),V(0,1,0),leafg,w,rng,10,5,.08,.9)
    wt=_one(M,"tail3"); F0=tail[-1]+V(0,.04,.02)
    for n_,L,W_,lift,col in((7,.22,.085,.35,pink),(5,.14,.060,1.0,mix(pink,WHITE,.4))):
        for i in range(n_):
            a=2*np.pi*(i+.5*(n_==5))/n_; d=norm(V(np.sin(a),lift,np.cos(a)))
            leaf(M,F0,d,V(0,1,0),L,W_,wt,col,mix(col,WHITE,.3),mix(col,deep,.3),flut=.3,droop=.04)
    lump(M,F0+V(0,.045,0),V(.050,.040,.050),V(0,1,0),gold,wt,rng,9,6,.12,.7,.35)
    for k,(x,y,z) in enumerate(((.0,1.66,.20),(-.10,1.46,-.02),(.11,1.34,.36))):   # the notes it whistles
        o=V(x,y,z); pipe(M,[o,o+V(.05,.07,.02),o+V(-.02,.14,.05),o+V(.04,.20,.08)],[.010,.016,.012,.002],lambda p:_one(M,"root"),(pale,WHITE*.95),3,glow=.7,flut=.6,line=0,rings=8)
    face(M,s,skin,H+V(0,.035,0),.082,mix(green,hexc("#205828"),.35),"gentle",aim=(.60,.30,-.74),lidc=dk)
    faces.stroke(M,skin,[s.surf(H+V(0,-.04,-.12),norm(V(x,-.22+.6*x*x,-1))) for x in np.linspace(-.45,.45,9)],V(0,0,-1),.010,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ grimharn: a fallen log with frogs on it, until the jaws open
def _froglet(M,p,face_,size,w,col,rng):
    f=norm(face_*V(1,0,1)); r=np.cross(V(0,1,0),f); S=size; belly=mix(col,WHITE,.6)
    lump(M,p+V(0,S*.55,0),V(S*.75,S*.55,S*.85),V(0,1,0),col,w,rng,10,7,.04,1.0)
    lump(M,p+f*S*.55+V(0,S*.85,0),V(S*.60,S*.42,S*.50),V(0,1,0),col,w,rng,10,6,.03,.9)
    lump(M,p+f*S*.55+V(0,S*.55,0),V(S*.48,S*.30,S*.45),V(0,1,0),belly,w,rng,8,5,.0,0.)
    for q in(-1,1):
        e=p+f*S*.70+r*q*S*.35+V(0,S*1.20,0); lump(M,e,V(S*.24,S*.24,S*.24),V(0,1,0),belly,w,rng,7,5,.0,.8)
        lump(M,e+f*S*.18,V(S*.13,S*.15,S*.13),V(0,1,0),INK,w,rng,6,4,.0,0.)
        lump(M,p+r*q*S*.72-f*S*.25+V(0,S*.30,0),V(S*.36,S*.34,S*.55),V(0,1,0),mix(col,hexc("#104020"),.2),w,rng,7,5,.0,.8)
        lump(M,p+r*q*S*.45+f*S*.75+V(0,S*.10,0),V(S*.22,S*.12,S*.26),V(0,1,0),col,w,rng,6,4,.0,.7)

def grimharn(b,s,J,M,rng):
    olive,cream,plum=cols_of(b); dk=mix(plum,hexc("#140610"),.6); bark=mix(olive,hexc("#4a3218"),.55); ridge=mix(bark,hexc("#140c06"),.45); wood=mix(cream,hexc("#c89050"),.35); moss=hexc("#6fa83a"); moss2=hexc("#9cc83e")
    wh=_one(M,"head"); wj=_one(M,"jaw"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=V(0,.66,-.86)
    s.cone(V(0,.40,-.50),H,.21,.20,"neck","body",.09); s.ell(H,V(.33,.14,.30),"head","body",.07)
    for q in(-1,1): s.ell(H+V(q*.19,.21,-.01),V(.12,.11,.12),"head","body",.05)
    s.ell(V(0,.40,-.46),V(.32,.25,.26),"chest","body",.10)
    tail=[V(0,.46,.64),V(0,.42,.84),V(0,.32,1.28),V(0,.20,1.70),V(0,.14,2.02)]
    for a_,b_,r0,r1,bn in zip(tail,tail[1:],(.24,.19,.13,.085),(.19,.13,.085,.04),("root","tail1","tail2","tail3")): s.cone(a_,b_,r0,r1,bn,"body",.06)
    _stumps(s,J,.10,.5)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,olive); c=paint_on(c,smooth(.45,.8,np.sin(x*26+np.sin(z*5)*2)),bark)
        c=paint_on(c,smooth(.6,.85,np.sin(z*13+x*7)*np.sin(x*11-y*9))*smooth(.4,.5,y),moss); return paint_on(c,smooth(.30,.20,y)*smooth(.8,.6,z),cream)
    m=bake(M,s,1500,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the log it wears: deep ridged bark, sawn ends with their rings
    z0,z1=-.44,.70; n_,nr=28,9; CY=.60; RX,RY=.46,.34
    def at(t,a,k=1.0):
        z=z0+(z1-z0)*t; kn=1+.05*np.sin(t*9+a*3); return V(np.sin(a)*RX*k*kn,CY+np.cos(a)*RY*k*kn,z)
    wlog=lambda t: wc*(1-t)+wr*t
    P=[];N=[];C=[];W=[]
    for j,t in enumerate(np.linspace(0,1,nr)):
        for i in range(n_):
            a=2*np.pi*i/n_; k=1.07 if i%3==0 else .97; P.append(at(t,a,k)); N.append(norm(V(np.sin(a)/RX,np.cos(a)/RY,0)))
            C.append(ridge if i%3==1 else mix(bark,moss,.8) if np.cos(a)>.55 and np.sin(t*11+a*4)>.1 else mix(bark,olive,.35 if i%3==0 else 0)); W.append(wlog(t))
    F=[]
    for j in range(nr-1):
        for i in range(n_): q0,q1=j*n_+i,j*n_+(i+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
    closed(M,P,F,N,C,np.array(W),0.,0.,1.0)
    for t,sg,w_ in((0.,-1,wc),(1.,1,wr)):
        O=V(0,CY,z0+(z1-z0)*t+sg*.015)
        rr=(0.,.20,.30,.42,.52,.64,.74,.86,.98)
        cols=(wood*.8,wood*.8,wood,wood*.82,wood,wood*.80,wood,bark,ridge)
        P=[O+V(np.sin(2*np.pi*i/n_)*RX*k,np.cos(2*np.pi*i/n_)*RY*k,sg*.03*(1-k*k)) for k in rr for i in range(n_)]
        N=[V(0,0,sg)]*len(P); C=[c for c in cols for i in range(n_)]
        F=[]
        for j in range(len(rr)-1):
            for i in range(n_): q0,q1=j*n_+i,j*n_+(i+1)%n_; F+=[(q0,q1,q0+n_),(q1,q1+n_,q0+n_)]
        P=np.array(P); Nn=np.array(N); M.add(P,M._orient(P,np.array(F),Nn),Nn,np.array(C),np.zeros((len(P),2)),w=np.tile(w_,(len(P),1)),line=.9)
    for t,a,L,d in((.30,1.25,.22,V(1,.5,.2)),(.72,-1.15,.26,V(-1,.7,.3))):   # broken branch stubs
        p=at(t,a); w_=wlog(t)
        pipe(M,[p,p+norm(d)*L*.6,p+norm(d)*L+V(0,.03,0)],[.085,.065,.055],lambda x:w_,(bark,ridge),8,line=1.0,rings=6)
        lump(M,p+norm(d)*L+V(0,.03,0),V(.052,.018,.052),norm(d),wood,w_,rng,9,4,.0,.8)
    for t,a,r in((.15,-.3,.16),(.55,.25,.19),(.82,-.45,.14),(.40,-1.0,.11),(.68,.9,.12)):
        lump(M,at(t,a,.98),V(r,r*.38,r),norm(V(np.sin(a),np.cos(a),0)),moss2 if r>.15 else moss,wlog(t),rng,11,6,.22,.8)
    for t,a,sz,col,fc in((.28,.95,.135,hexc("#58c83c"),V(.6,0,1)),(.62,-.90,.115,hexc("#f08a2a"),V(-.7,0,.7)),(.90,1.05,.090,hexc("#3cb8c8"),V(.2,0,1))):
        _froglet(M,at(t,a,1.04),fc,sz,wlog(t),col,rng)
    for t,a,h,r in((.45,.75,.17,.085),(.50,1.00,.11,.055),(.08,-.75,.12,.065)):
        p=at(t,a); w_=wlog(t); pipe(M,[p,p+V(.01,h,0)],[.022,.018],lambda x:w_,(cream,cream),6,line=.8,rings=3); lump(M,p+V(.01,h,0),V(r,r*.55,r),V(0,1,0),plum,w_,rng,10,6,.05,1.0)
    for t,a in((.05,.6),(.95,-.7),(.35,-.75)):
        p=at(t,a); w_=wlog(t)
        for k in range(3):
            d=norm(V(np.sin(a)*.5+(k-1)*.3,1,(k-1)*.2)); pipe(M,[p,p+d*.16,p+d*.27+V((k-1)*.05,-.03,0)],[.014,.010,.002],lambda x:w_,(moss,moss2),3,flut=.55,line=0,rings=6)
    # the jaws: a flat ford stone below, a long raised snout above, rows of teeth between
    stone=hexc("#a89c8c"); A=np.linspace(-np.pi/2,np.pi/2,15); T=np.linspace(0,1,5)
    lowj=lambda t,a: V(np.sin(a)*.30*(.5+.5*t),.50-.10*t-.03*t*np.cos(a),-.86-np.cos(a)*.66*t)
    upj =lambda t,a: V(np.sin(a)*.30*(.5+.5*t),.63+.17*t,-.90-np.cos(a)*.60*t)
    for f,w_,o_,i_,sg,bn in((lowj,wj,stone,plum,1,"jaw"),(upj,wh,olive,plum,-1,"head")):
        grid=np.array([[f(t,a) for a in A] for t in T])
        ci=[[mix(dk,i_,smooth(.2,.9,t)) for a in A] for t in T]; co=[[mix(o_,bark if sg<0 else hexc("#7c7064"),.5*(np.sin(a*11+t*17)>.6)) for a in A] for t in T]
        if sg>0: sheet(M,grid,ci,np.tile(w_,(5,15,1)),.085,0.,0.,1.0,co)
        else: sheet(M,grid,co,np.tile(w_,(5,15,1)),.085,0.,0.,1.0,ci)
        for a in np.linspace(-1.3,1.3,8):
            p=f(.93,a)+V(0,sg*.03,0); M.crystal(p,V(0,sg,0),.11 if abs(a)<.9 else .085,.032,bn,cream,WHITE*.95,.05,4)
    for q in(-1,1): lump(M,upj(1.0,0)+V(q*.07,.06,.05),V(.050,.040,.050),V(0,1,0),olive,wh,rng,8,5,.0,.9)
    eyes=[]
    for q in(-1,1):
        c=H+V(q*.19,.21,-.01); d=norm(V(q*.55,.38,-.74)); p=s.surf(c,d); eyes.append(p)
        faces.eye(M,skin,p,d,.075,mix(plum,hexc("#ff9ad0"),.25),"eyes","fierce",H,dk,white=hexc("#ffe27a"),slit=True)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.45)

# ------------------------------------------------------------------ vexulon: a mouth as wide as a pool, lying level with the mud
def vexulon(b,s,J,M,rng):
    swamp,tan,acid=cols_of(b); dk=mix(swamp,hexc("#020604"),.55); hide=mix(swamp,hexc("#4a6a44"),.35); maw=hexc("#7a1c34"); deep=hexc("#22040c"); ivory=mix(tan,WHITE,.6); moss=hexc("#4f8a3a")
    wh=_one(M,"head"); wc=_one(M,"chest"); wn=_one(M,"neck"); wr=_one(M,"root")
    O=V(0,.0,-.55)
    s.ell(V(0,.20,.14),V(.36,.26,.34),"chest","body",.10); s.ell(V(0,.20,.46),V(.29,.21,.27),"root","body",.10)
    s.cone(V(0,.17,.64),J["tail2"],.16,.085,"tail1","body",.07); s.cone(J["tail2"],J["tail2"]+V(.10,-.04,.30),.085,.025,"tail2","body",.04)
    s.ell(V(0,.20,-.10),V(.34,.20,.18),"neck","body",.08)
    for q in(-1,1): s.ell(V(q*.16,.38,-.10),V(.10,.09,.10),"head","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,swamp); c=paint_on(c,smooth(.55,.8,np.sin(x*19+z*5)*np.sin(z*23-y*7))*smooth(.1,.3,y),hide)
        return paint_on(c,smooth(.12,.06,y),tan)
    m=bake(M,s,1700,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # six great lobes of the mouth, spread on the mud like a flower
    nu,nv=7,9; T=np.linspace(0,1,nu)
    for k in range(6):
        a=np.pi+2*np.pi*k/6; d=V(np.sin(a),0,np.cos(a)); side=V(np.cos(a),0,-np.sin(a)); bone="chest" if np.cos(a)>.3 else "head"; w=_one(M,bone)
        def at(t,u):
            wid=.36*np.interp(t,(0,.3,.6,.82,1.0),(.62,.92,1.0,.66,.03))
            y=.10+.12*np.sin(np.pi*min(1,t*1.25))-.06*t+.09*u*u*np.sin(np.pi*t)+.10*max(0,t-.78)/.22
            return O+d*(.22+.78*t)+side*wid*u+V(0,y+.004*(k%2),0)
        grid=np.array([[at(t,u) for u in np.linspace(-1,1,nv)] for t in T])
        inner=[[ivory if i==nu-1 else tan if abs(u)>.8 else mix(mix(maw,tan,smooth(.35,.95,t)),deep,.25*(abs(u)<.1)) for u in np.linspace(-1,1,nv)] for i,t in enumerate(T)]
        outer=[[mix(swamp,hide,.6*(np.sin(t*13+u*7+k)>.4)) for u in np.linspace(-1,1,nv)] for t in T]
        sheet(M,grid,inner,np.tile(w,(nu,nv,1)),.045,0.,0.,1.0,outer)
        for u in(-1,1): pipe(M,[at(t,u*.98)+V(0,.022,0) for t in np.linspace(.05,1,8)],[.020,.028,.030,.030,.028,.024,.018,.008],lambda p,w=w:w,(swamp,hide),5,line=.7,rings=10)
        for j,t in enumerate((.42,.68)):
            lump(M,at(t,.0)+V(0,.035,0),V(.045-.01*j,.022,.045-.01*j),V(0,1,0),acid,w,rng,8,4,.0,0.,.9)
        for u in(-.55,.55): M.crystal(at(.62,u)+V(0,.02,0),norm(V(0,1,0)-d*.35),.11,.027,bone,ivory,WHITE*.95,.1,4)
    # the throat in the middle and its ring of teeth
    def disc(rs,cols,n=28):
        P=[O+V(np.sin(2*np.pi*i/n)*r,y,np.cos(2*np.pi*i/n)*r) for r,y in rs for i in range(n)]; C=[c for c in cols for i in range(n)]
        F=[]
        for j in range(len(rs)-1):
            for i in range(n): q0,q1=j*n+i,j*n+(i+1)%n; F+=[(q0,q1,q0+n),(q1,q1+n,q0+n)]
        P=np.array(P); N=norm(np.tile(V(0,1,0),(len(P),1))); M.add(P,M._orient(P,np.array(F),N),N,np.array(C),np.zeros((len(P),2)),w=np.tile(wh,(len(P),1)),line=0.)
    disc(((.001,.105),(.10,.11),(.20,.14),(.29,.19),(.34,.235),(.40,.21),(.44,.12)),(deep*.5,deep,deep,maw,tan,hide,swamp))
    ring(M,O+V(0,.235,0),.345,V(0,1,0),.040,wh,mix(maw,tan,.5),7,30)
    for i in range(18):
        a=2*np.pi*i/18; d=V(np.sin(a),0,np.cos(a)); L=.19 if i%2==0 else .12
        M.crystal(O+d*.335+V(0,.245,0),norm(V(0,1,0)-d*.55),L,.038,"head",ivory,WHITE*.95,.12,4)
    # the lure: a pale bud on a long stalk that bends over the open mouth
    stalk=[V(0,.38,.20),V(.03,.82,.22),V(.02,1.10,-.04),V(0,1.04,-.34),V(0,.86,-.48)]
    wf=lambda p: wc if p[2]>.05 else wn if p[2]>-.3 else wh
    pipe(M,stalk,[.070,.048,.036,.026,.022],wf,(swamp,hide),8,line=1.0,rings=18)
    lump(M,stalk[-1]+V(0,-.08,-.02),V(.105,.125,.105),V(0,1,0),acid,wh,rng,12,9,.03,.8,.95)
    for k in range(5):
        a=2*np.pi*k/5; d=norm(V(np.sin(a)*.7,.5,np.cos(a)*.7)); leaf(M,stalk[-1]+V(0,.02,-.01),d,V(0,1,0),.15,.05,wh,swamp,acid,dk,flut=.45,droop=.14)
    for x,z,r in((-.20,.20,.15),(.17,.44,.13),(.0,.62,.09),(.22,.10,.09)):
        lump(M,V(x,.42 if z<.3 else .36,z),V(r,r*.42,r),V(x,1,.1),moss,wc if z<.3 else wr,rng,11,6,.22,.9)
    for k,(x,y,z,r,w_) in enumerate(((-.30,.33,.04,.050,wc),(.31,.31,.20,.045,wc),(-.24,.33,.42,.040,wr),(.20,.36,.55,.035,wr),(.02,.47,.33,.040,wr),(-.05,.30,.75,.030,wr))):
        lump(M,V(x,y,z),V(r,r*.6,r),V(x*1.5,1,0),acid,w_,rng,8,4,.0,0.,.9)
    eyes=[]
    for q in(-1,1):
        c=V(q*.16,.38,-.10); d=norm(V(q*.30,.35,-.90)); p=s.surf(c,d); eyes.append(p)
        faces.eye(M,skin,p,d,.066,acid,"eyes","proud",V(0,.38,-.10),dk,white=hexc("#f2ffb0"),slit=True)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.45)

HAND=dict(skulkrab=skulkrab,zappeg=zappeg,prickwin=prickwin,grimharn=grimharn,vexulon=vexulon)
