"""Group three of the told-apart: a grass-raft dugong, a hanging bellows, a four-winged storm bird,
a drain eel with charge lamps and a dune sailer."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import bake, _one, closed, leaf
from hand import INK, WHITE, cmap, paint_on, part, face, pipe, lump, sheet, finish, cols_of
from hand15 import ring
from hand16 import lids
from hand22 import _oval

def _surf(M,P,F,Nn,Cc,W,glow=0.,flut=0.,line=1.0):
    P=np.array(P); Nn=norm(np.array(Nn)); fl=np.broadcast_to(flut,len(P))
    M.add(P,M._orient(P,np.array(F),Nn),Nn,np.array(Cc),np.stack((np.full(len(P),glow),fl),1),w=np.array(W),line=line)

def _loft(M,rows,n,fn,wf,cf,line=1.0,glow=0.,cap=True):
    """a tube of rings: fn(i,a) gives point and normal, wf(i) the weights, cf(i,k,a) the colour"""
    P=[];N=[];C=[];W=[]
    for i in range(rows):
        for k in range(n):
            a=2*np.pi*k/n; p,nn=fn(i,a); P.append(p); N.append(nn); C.append(cf(i,k,a)); W.append(wf(i))
    F=[]
    for i in range(rows-1):
        for k in range(n): q,r=i*n+k,i*n+(k+1)%n; F+=[(q,r,q+n),(r,r+n,q+n)]
    if cap:
        for i in(0,rows-1):
            m=len(P); P.append(np.mean(P[i*n:i*n+n],0)); N.append(np.mean(N[i*n:i*n+n],0)+V(0,0,1e-3)); C.append(cf(i,0,0.)); W.append(wf(i))
            F+=[(m,i*n+k,i*n+(k+1)%n) for k in range(n)]
    _surf(M,P,F,N,C,W,glow,0.,line)

# ------------------------------------------------------------------ paddon: a sea cow lying on its back on a raft of its own seagrass
def paddon(b,s,J,M,rng):
    tan,cream,green=cols_of(b); dk=lids(tan); deep=mix(green,hexc("#08402e"),.55); lime=mix(green,hexc("#c8ec50"),.55); rose=hexc("#ff8a7a")
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=V(0,.66,-.42)
    s.ell(V(0,.36,-.14),V(.34,.23,.34),"chest","body",.09); s.ell(V(0,.31,.20),V(.31,.20,.32),"root","body",.10)
    s.cone(V(0,.42,-.26),H,.19,.18,"neck","body",.09); s.ell(H,V(.24,.20,.21),"head","body",.06)
    s.ell(H+V(0,-.09,-.16),V(.21,.12,.13),"head","muzzle",.04)
    s.cone(V(0,.28,.42),V(0,.24,.66),.16,.085,"tail1","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,tan)
        belly=smooth(.34,.46,y)*smooth(-.34,-.22,z)*smooth(.28,.18,np.abs(x)); c=paint_on(c,belly,cream)
        return paint_on(c,part(m,"muzzle"),mix(cream,tan,.2))
    m=bake(M,s,1500,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the raft: a woven mat of sun-dried grass, rust and amber, long blades trailing off its edge
    rust=hexc("#a8381a"); amber=hexc("#f09a20"); burnt=hexc("#5e1c0c"); straw=hexc("#ffd060")
    n=26
    def mat(i,a):
        r=(.30,.62,.66)[i] if i<3 else .5; y=(.19,.16,.10,.06)[i]; q=1+.07*np.sin(a*7)
        return V(np.sin(a)*(.30,.56,.64,.50)[i]*q,y,.06+np.cos(a)*(.42,.74,.84,.68)[i]*q),V(np.sin(a)*i*.35,1 if i<3 else -1,np.cos(a)*i*.35)
    _loft(M,4,n,mat,lambda i:wr,lambda i,k,a:(burnt,rust,amber,burnt)[i] if (k+i)%3 else mix(rust,burnt,.4))
    for k in range(30):
        a=2*np.pi*(k+.3*rng.uniform(-1,1))/30; o=V(np.sin(a)*.54,.15,.06+np.cos(a)*.72); d=norm(V(np.sin(a),rng.uniform(.05,.5),np.cos(a)))
        L=rng.uniform(.20,.38); col=(rust,amber,burnt)[k%3]
        leaf(M,o,d,V(0,1,0),L,.050,wr,col,straw,burnt,flut=.55,droop=.3)
    for x,z,a in((-.42,-.32,.5),(.46,.22,-.3),(-.38,.52,1.1),(.30,-.50,.2)):   # weed standing up, and sea pinks caught in it
        o=V(x,.16,z)
        for j in range(3):
            d=V((j-1)*.08+x*.1,0,.05*j); pipe(M,[o,o+d*.6+V(0,.14+.04*j,0),o+d*1.6+V(0,.24+.05*j,0)],[.022,.018,.003],lambda p:wr,(burnt,straw),4,flut=.6,line=.3,rings=7)
    for x,z in((.48,-.10),(-.48,.14),(.20,.70)):
        lump(M,V(x,.19,z),V(.060,.040,.060),V(0,1,0),mix(rose,WHITE,.3),wr,rng,9,5,.12,.9)
        lump(M,V(x,.225,z),V(.022,.016,.022),V(0,1,0),hexc("#ffe070"),wr,rng,6,4,.0,0.,.4)
    # a flat paddle of a tail, lifted out behind
    wt=_one(M,"tail2")
    g=np.array([[V(u*(.07+.30*np.sin(np.pi*min(1,t*.62+.06))),.24+.14*t*t-.03*u*u,.62+.46*t*(1-.20*u*u)) for u in np.linspace(-1,1,7)] for t in np.linspace(0,1,5)])
    sheet(M,g,[[mix(mix(tan,deep,.15),rose,smooth(.6,1.,i/4)*.5) for u in range(7)] for i in range(5)],np.array([[_one(M,"tail1") if i<2 else wt for u in range(7)] for i in range(5)]),.045,0.,0.,1.0)
    # paws folded on its belly
    for i,q in enumerate((-1,1)):
        w=_one(M,f"wing{i}")
        a=V(q*.30,.40,-.22); e=V(q*.34,.56,-.06); h=V(q*.07,.62+.02*q,-.08)
        pipe(M,[a,e,h],[.095,.068,.055],lambda p:w,(tan,mix(tan,dk,.2)),9,line=1.0,rings=9)
        lump(M,h,V(.085,.052,.075),norm(V(q*.2,1,0)),mix(tan,dk,.18),w,rng,10,6,.04,1.0)
        for dz in(-.045,0,.045): lump(M,h+V(-q*.072,.004,dz),V(.028,.024,.022),V(0,1,0),cream,w,rng,6,4,.0,.7)
    # broad whiskery muzzle with two short tusks
    Mz=H+V(0,-.09,-.16)
    for q in(-1,1):
        p=s.surf(Mz,norm(V(q*.55,.05,-1))); lump(M,p,V(.085,.066,.050),norm(V(q*.3,0,-1)),mix(cream,tan,.12),wh,rng,10,7,.03,.8)
        for k,dy in enumerate((.03,-.005,-.04)):
            pipe(M,[p+V(q*.02,dy,-.035),p+V(q*.17,dy+.02-.015*k,-.07),p+V(q*.27,dy-.05,-.03)],[.008,.005,.002],lambda x:wh,(WHITE*.95,WHITE*.95),3,line=.3,flut=.2,rings=7)
        M.crystal(Mz+V(q*.07,-.08,-.09),norm(V(q*.1,-1,-.25)),.11,.028,"head",WHITE*.95,WHITE*.95,0.,5)
    lump(M,s.surf(Mz,norm(V(0,.75,-1)))+V(0,.004,0),V(.052,.034,.028),V(0,1,0),mix(dk,rose,.3),wh,rng,8,5,.0,.6)
    for k,(x,y,z,d) in enumerate(((-.10,.84,-.38,V(-.5,1,.3)),(.02,.86,-.35,V(.1,1,.5)),(.13,.82,-.36,V(.7,.8,.4)))):   # weed still on its head
        leaf(M,V(x,y,z),norm(d),V(0,0,-1),.20,.055,wh,green,lime,deep,flut=.5,droop=.25)
    face(M,s,skin,H+V(0,.04,0),.070,deep,"gentle",aim=(.56,.30,-.74),lidc=dk)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ squeel: a night-blue bellows hung from the crook of its one foot
def squeel(b,s,J,M,rng):
    night,gold,plum=cols_of(b); dk=mix(night,hexc("#04040c"),.6); ridge=mix(night,hexc("#8a90e8"),.35); bright=mix(gold,WHITE,.15); horn=hexc("#b8b0d8")
    wr=_one(M,"root"); wc=_one(M,"chest"); wn=_one(M,"neck"); wh=_one(M,"head")
    s.ell(V(0,.77,.0),V(.20,.11,.19),"head","body",.05)
    def colour(v,n,m): return cmap(m,night)
    m=bake(M,s,500,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the pleats: night-blue ridges, the yellow of its inside showing in every fold
    n=20
    levels=((.70,.19,0),(.655,.29,1),(.61,.17,2),(.55,.335,1),(.49,.19,2),(.43,.34,1),(.37,.18,2),(.31,.285,1),(.26,.15,2),(.215,.19,1),(.18,.07,0))
    wts=[wh,wn*.5+wh*.5,wn,wn,wc*.5+wn*.5,wc,wc,wc*.5+wr*.5,wr,wr,wr]
    def fn(i,a):
        y,r,kind=levels[i]; rr=r*(1+(.06 if kind==1 else 0)*np.cos(a*10))
        return V(np.sin(a)*rr,y,np.cos(a)*rr*.92),V(np.sin(a),.6 if kind!=1 else 0,np.cos(a))
    # each band gets its own verts so the fold keeps its crisp edge between blue and yellow
    for i in range(len(levels)-1):
        inner=levels[i][2]==2 or levels[i+1][2]==2; up=levels[i+1][2]==1
        c0,c1=((bright,gold) if inner else (night,night))
        if inner: c0,c1=((ridge,gold) if levels[i][2]==1 else (gold,ridge))
        _loft(M,2,n,lambda j,a,i=i:fn(i+j,a),lambda j,i=i:wts[i+j],lambda j,k,a:(c0,c1)[j],line=.9,cap=False)
    # the crook: one long leg that comes up from a hooked foot behind and holds it from above
    path=[V(0,.07,.40),V(0,.38,.52),V(0,.76,.46),V(0,1.04,.26),V(0,1.08,.02),V(0,.94,-.05),V(0,.82,.0)]
    wpath=lambda p: wr if p[1]<.45 else (wr*.5+wh*.5 if p[1]<.75 and p[2]>.3 else wh)
    pipe(M,path,[.075,.062,.052,.045,.040,.036,.045],wpath,(mix(night,horn,.45),night),9,line=1.0,rings=22)
    for p in(path[1],path[3]): lump(M,p,V(.066,.066,.066),V(0,1,0),gold,wpath(p),rng,9,6,.0,.9)
    for q,z in((-1,-1),(1,-1),(0,1)):   # three hooked toes gripping the ground
        a=V(0,.09,.40); e=a+V(q*.17,.04,z*.15)
        pipe(M,[a,e,e+V(q*.05,-.11,z*.03)],[.060,.040,.010],lambda p:wr,(mix(night,horn,.45),horn),7,line=1.0,rings=8)
    lump(M,V(0,.80,.0),V(.10,.07,.10),V(0,1,0),gold,wh,rng,12,6,.0,1.0)
    for q in(-1,1):   # two fine feelers that find the echo
        p=[V(q*.10,.84,-.08),V(q*.24,.98,-.20),V(q*.40,.96,-.24)]
        pipe(M,p,[.016,.009,.004],lambda x:wh,(horn,gold),4,flut=.45,line=.4,rings=10); lump(M,p[-1],V(.035,.035,.035),V(0,1,0),gold,wh,rng,8,5,.0,0.,.7)
    # the face on the top pleats: tiny eyes that barely see, and a round shrieking mouth
    for q in(-1,1):
        c=V(q*.095,.775,-.165); d=norm(V(q*.26,.18,-1))
        lump(M,c,V(.070,.070,.055),d,mix(night,ridge,.5),wh,rng,11,7,.0,1.0)
        e=c+d*.050; up=norm(V(0,1,0)-d*d[1]); right=np.cross(up,d)
        _oval(M,e,right,up,d,.050,.056,.012,wh,WHITE*.95,WHITE*.8,.8,14)
        _oval(M,e+d*.016-up*.008-right*q*.006,right,up,d,.026,.032,.006,wh,INK,None,0,10)
        _oval(M,e+d*.026+up*.012+right*.010,right,up,d,.009,.009,.003,wh,WHITE,None,0,8,.8)
        pipe(M,[e+right*x*.062+up*(.052-.018*x*x+q*x*.016)+d*.012 for x in(-1,0,1)],[.010,.017,.010],lambda p:wh,(mix(night,ridge,.6),)*2,5,line=.4,rings=8)
    O=V(0,.50,-.325); d=V(0,0,-1); w=wn
    ring(M,O,.092,d,.030,w,ridge,7,20)
    _oval(M,O-d*.010,V(1,0,0),V(0,1,0),d,.090,.090,.006,w,gold,None,0,18,.5)
    _oval(M,O+d*.002,V(1,0,0),V(0,1,0),d,.054,.060,.006,w,hexc("#5a1030"),None,0,14)
    s.bones["eyes"]=(V(0,.765,-.31),"head")
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ vantorix: a storm-grey bird on four swept wings under one red crest
def _wing(M,q,root,mid,tip,chord,w0,w1,cols,n=15,feathers=True):
    slate,pale,edge,dk=cols
    T=np.linspace(0,1,n); lead=[];trail=[]
    for t in T:
        p=(1-t)*(1-t)*root+2*t*(1-t)*mid+t*t*tip; lead.append(p)
        c=chord*np.interp(t,(0,.25,.6,.85,1.0),(.80,1.0,.80,.44,.03)); jag=(.80+.20*((int(round(t*(n-1))))%2==0)) if t>.2 else 1.
        trail.append(p+V(q*.10*c,-.04*c,c*jag))
    g=np.array([[lead[i]*(1-u)+trail[i]*u+V(0,.05*chord*np.sin(np.pi*u),0) for u in(0,.10,.62,.72,1.0)] for i in range(n)])
    colr=[[edge,dk,slate,pale if i%2 else mix(pale,slate,.5),pale if T[i]<.3 else dk] for i in range(n)]
    W=np.array([[w0 if T[i]<.45 else w0*.5+w1*.5 if T[i]<.6 else w1 for u in range(5)] for i in range(n)])
    fl=np.array([[.0,0,0,.05,.22] for i in range(n)])
    th=np.array([[.11*(1-.55*t)]*5 for t in T])
    sheet(M,g,[[edge,mix(pale,slate,.55),slate,pale if i%2 else slate,dk] for i in range(n)],W,th,0.,fl,1.0,colr)
    pipe(M,[lead[0],lead[n//4],lead[n//2],lead[3*n//4],lead[-1]],[.150,.125,.090,.052,.012],lambda p: w0 if abs(p[0])<abs(mid[0]) else w1,(dk,edge),7,line=1.0,rings=18)

def vantorix(b,s,J,M,rng):
    slate,under,red=cols_of(b); dk=mix(slate,hexc("#05060c"),.7); slate=mix(slate,hexc("#10142a"),.45); under=mix(under,slate,.3); pale=mix(under,WHITE,.2); edge=hexc("#e4ecf8"); gold=hexc("#e8b450")
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=V(0,1.40,-.42)
    s.ell(V(0,.78,-.04),V(.27,.26,.38),"chest","body",.10); s.ell(V(0,.64,.20),V(.20,.18,.28),"root","body",.10)
    s.cone(V(0,.86,-.22),J["neck"],.18,.11,"chest","body",.07); s.cone(J["neck"],H+V(0,-.06,.02),.11,.095,"neck","body",.07)
    s.ell(H,V(.17,.15,.20),"head","body",.05)
    s.cone(V(0,.60,.32),J["tail1"],.13,.08,"tail1","body",.06)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; K=V(q*.20,.42,-.02); an=V(q*.22,.10,.08)
        s.cone(J[u],K,.115,.062,u,"leg",.04); s.cone(K,an,.050,.036,l,"shank",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,slate)
        c=paint_on(c,smooth(.05,-.15,n[:,1])+smooth(-.3,-.55,n[:,2])*smooth(1.30,1.15,y),under)
        c=paint_on(c,smooth(.6,.9,np.sin(y*40+np.abs(x)*20))*smooth(-.4,-.6,n[:,2])*smooth(1.2,1.05,y),pale)
        return paint_on(c,part(m,"shank"),gold)
    m=bake(M,s,1500,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    cols=(mix(slate,hexc("#070a1c"),.55),mix(pale,hexc("#3c6cd0"),.7),hexc("#8ec0ff"),dk)
    for i,q in enumerate((-1,1)):
        w0,w1=_one(M,f"wing{i}"),_one(M,f"wing{i}b")
        _wing(M,q,J[f"wing{i}"]+V(-q*.05,.02,-.04),V(q*1.00,1.72,-.56),V(q*1.92,1.62,.34),.86,w0,w1,cols,17)
        _wing(M,q,V(q*.17,.80,.10),V(q*.72,.96,.12),V(q*1.28,.66,1.00),.60,w0*.6+wc*.4,w0,cols,13)
        for dx in(-.07,0,.07):
            a=V(q*.22,.10,.08); e=a+V(dx,-.075,-.13)
            pipe(M,[a,a+V(dx*.7,-.04,-.07),e],[.032,.024,.006],lambda p,i=i:_one(M,f"leg{i}l"),(gold,dk),6,line=1.0,rings=6)
    # one crest: a tall red blade swept back over the whole neck
    n=11; T=np.linspace(0,1,n)
    base=[V(0,1.50-.02*t,-.54+.44*t) for t in T]
    top=[V(0,1.54+.50*np.sin(np.pi*min(1,t*.72+.10)),-.56+1.00*t*t+.10*t) for t in T]
    g=np.array([[base[i]*(1-u)+top[i]*u for u in(0,.55,1.0)] for i in range(n)])
    saw=lambda i: V(0,-.09,.0) if i%2 else V(0,0,0)
    for i in range(n): g[i,2]+=saw(i)
    bright=mix(red,hexc("#ffb060"),.35); deep=mix(red,hexc("#4a0414"),.4)
    sheet(M,g,[[deep,red,bright] for i in range(n)],np.tile(wh,(n,3,1)),.050,0.,np.array([[0,.08,.45]]*n)*T[:,None],1.0)
    # tail: two long streamers and a fan, grey with pale edges
    wt=_one(M,"tail2")
    for k,(x,L) in enumerate(((-.45,.55),(-.2,.72),(0,.80),(.2,.72),(.45,.55))):
        leaf(M,J["tail1"]+V(x*.15,.02,0),norm(V(x*.7,-.22,1)),V(0,1,0),L,.11,_one(M,"tail1"),slate,dk if k%2 else under,edge,flut=.2,droop=.05)
    for q in(-1,1):
        pipe(M,[J["tail1"]+V(q*.05,.05,.1),J["tail2"]+V(q*.20,.06,.15),J["tail2"]+V(q*.34,-.06,.72)],[.034,.020,.006],lambda p:wt if p[2]>.55 else _one(M,"tail1"),(slate,edge),6,flut=.35,line=.8,rings=14)
    # hooked bill
    bill=[H+V(0,.0,-.15),H+V(0,-.015,-.29),H+V(0,-.07,-.38),H+V(0,-.14,-.385)]
    pipe(M,bill,[.092,.062,.034,.008],lambda p:wh,(gold,dk),10,line=1.0,rings=10)
    pipe(M,[H+V(0,-.07,-.13),H+V(0,-.10,-.25),H+V(0,-.11,-.31)],[.055,.032,.006],lambda p:wh,(mix(gold,dk,.3),dk),8,line=.8,rings=7)
    eyes=[]
    for q in(-1,1):
        d=norm(V(q*.82,.16,-.55)); p=s.surf(H+V(0,.015,-.02),d); eyes.append(p)
        faces.eye(M,skin,p,d,.062,hexc("#ffd030"),"eyes","proud",H,dk)
        pipe(M,[H+V(q*.12,.085,-.12),H+V(q*.16,.10,.03),H+V(q*.15,.08,.22)],[.012,.020,.004],lambda x:wh,(edge,under),5,line=.3,rings=8)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ zallus: a thick drain eel on paddle legs with a row of charge lamps
def zallus(b,s,J,M,rng):
    teal,cream,volt=cols_of(b); dk=mix(teal,hexc("#02100e"),.6); deep=mix(teal,hexc("#06242c"),.5); lit=mix(volt,WHITE,.35); rose=hexc("#e06a70")
    wh=_one(M,"head")
    H=V(0,.70,-.92)
    spine=[(V(0,.66,-.80),.21,"neck"),(V(.02,.50,-.56),.245,"chest"),(V(.08,.36,-.28),.265,"chest"),(V(.11,.33,.08),.265,"root"),(V(.07,.32,.42),.245,"tail1"),(V(-.02,.31,.76),.215,"tail2"),(V(-.09,.31,1.10),.175,"tail3"),(V(-.11,.31,1.44),.125,"tail4"),(V(-.08,.32,1.80),.075,"tail5"),(V(-.03,.34,2.06),.030,"tail5")]
    for (a,r0,bn),(c,r1,_) in zip(spine,spine[1:]): s.cone(a,c,r0,r1,bn,"body",.08)
    s.ell(H,V(.27,.17,.26),"head","body",.07); s.ell(H+V(0,.0,-.18),V(.21,.11,.17),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal)
        c=paint_on(c,smooth(.45,.8,n[:,1]),deep); c=paint_on(c,smooth(.0,-.4,n[:,1]),cream)
        return paint_on(c,smooth(.75,.97,np.sin(z*17))*smooth(.5,.2,np.abs(n[:,1])),mix(teal,cream,.4))
    m=bake(M,s,2000,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # three pairs of broad paddles
    for k in(0,4,8):
        for j,q in enumerate((-1,1)):
            u,l=f"leg{k+j}u",f"leg{k+j}l"; a=J[u]; z=a[2]; x0=spine[0][0][0]
            sx=float(np.interp(z,[p[0][2] for p in spine],[p[0][0] for p in spine]))
            o=V(sx+q*.20,.30,z); e=V(sx+q*.36,.24,z+.02)
            pipe(M,[o-V(q*.08,0,0),o,e],[.090,.070,.055],lambda p,u=u:_one(M,u),(teal,deep),8,line=1.0,rings=6)
            g=np.array([[e+V(q*.32*t,-.17*t+.035*abs(u_)*t,.16*t*t+u_*(.06+.19*np.sin(np.pi*min(1,t*.75+.12)))) for u_ in np.linspace(-1,1,5)] for t in np.linspace(0,1,5)])
            sheet(M,g,[[mix(teal,volt,smooth(.45,.9,t)) if abs(u_)<2 else teal for u_ in range(5)] for t in np.linspace(0,1,5)],np.tile(_one(M,l),(5,5,1)),.026,0.,0.,1.0)
            for u_ in(1,2,3): pipe(M,[g[0,u_],g[2,u_],g[4,u_]],[.020,.014,.007],lambda p,l=l:_one(M,l),(deep,dk),4,line=0,rings=5)
    # the charge lamps: a row down its back, each on a short collar
    for i,(z,sz) in enumerate(((-.52,.105),(-.20,.135),(.16,.145),(.52,.130),(.87,.108),(1.21,.085),(1.54,.062))):
        k=int(np.searchsorted([p[0][2] for p in spine],z)); a,r0,_=spine[k-1]; c,r1,bn=spine[k]; t=(z-a[2])/(c[2]-a[2])
        p=a+(c-a)*t; r=r0+(r1-r0)*t; bone=spine[k-1][2] if t<.5 else bn; w=_one(M,bone); top=p+V(0,r*.90,0)
        lump(M,top,V(sz*.92,sz*.38,sz*.92),V(0,1,0),dk,w,rng,12,5,.0,1.0)
        lump(M,top+V(0,sz*.78,0),V(sz*.74,sz*.86,sz*.74),V(0,1,0),mix(volt,hexc("#ffc400"),.6),w,rng,12,9,.0,.8,.45)
        lump(M,top+V(-sz*.22,sz*1.25,-sz*.22),V(sz*.22,sz*.22,sz*.22),V(0,1,0),lit,w,rng,7,4,.0,0.,1.)
    for z0,z1,bn in((-.30,.05,"chest"),(.30,.66,"tail1"),(.98,1.30,"tail3")):   # a spark jumping between lamps
        pts=[V(.05+rng.uniform(-.05,.05),.82-.05*z0+rng.uniform(-.05,.07),z) for z in np.linspace(z0,z1,5)]
        pipe(M,pts,[.008,.012,.012,.012,.006],lambda p,bn=bn:_one(M,bn),(lit,WHITE*.95),3,glow=1.,flut=.3,line=0,rings=5)
    # tail blade
    g=np.array([[V(-.05+u*0,.33+u*(.04+.22*np.sin(np.pi*min(1,t*.8+.08))),1.74+.52*t-.10*u*u*t) for u in np.linspace(-1,1,5)] for t in np.linspace(0,1,5)])
    sheet(M,g,[[volt if abs(u)==2 else teal for u in range(-2,3)] for t in range(5)],np.tile(_one(M,"tail5"),(5,5,1)),.022,0.,.08,1.0)
    # a broad underslung jaw, small teeth, long barbels
    mouth=[H+V(np.sin(a)*.235,-.045+.03*(1-np.cos(a)),-.06-np.cos(a)*.30) for a in np.linspace(-1.45,1.45,13)]
    pipe(M,mouth,[.014,.022,.028,.030,.030,.030,.030,.030,.030,.030,.028,.022,.014],lambda p:wh,(rose,rose),6,line=.8,rings=24)
    for a in(-.62,-.22,.22,.62): M.crystal(H+V(np.sin(a)*.22,-.05,-.06-np.cos(a)*.30),V(0,-1,-.15),.075,.022,"head",WHITE*.95,WHITE*.95,0.,4)
    for q in(-1,1):
        o=H+V(q*.16,-.04,-.28)
        for dy,L in((.0,1.0),(-.07,.7)):
            pipe(M,[o+V(0,dy,0),o+V(q*.22*L,dy+.02,-.14*L),o+V(q*.40*L,dy-.14,-.06)],[.026,.014,.004],lambda p:wh,(cream,volt),5,flut=.3,line=.7,rings=12)
        lump(M,o+V(q*.40,-.14,-.06),V(.030,.030,.030),V(0,1,0),volt,wh,rng,8,5,.0,0.,.9)
    eyes=[]
    for q in(-1,1):
        c=H+V(q*.15,.10,-.13); d=norm(V(q*.50,.50,-.70))
        lump(M,c,V(.085,.080,.085),V(0,1,0),deep,wh,rng,12,8,.0,.9)
        p=c+d*.085; eyes.append(p)
        up=norm(V(0,1,0)-d*d[1]); right=np.cross(up,d)
        _oval(M,p-d*.012,right,up,d,.064,.064,.014,wh,volt,dk,.8,16,.5)
        _oval(M,p+d*.008,right,up,d,.016,.046,.006,wh,INK,None,0,10)
        _oval(M,p+d*.018+up*.022+right*.016,right,up,d,.012,.012,.003,wh,WHITE,None,0,8,.8)
        pipe(M,[c+right*x*.078+up*(.060-.012*x*x)+d*.045 for x in(-1,0,1)],[.014,.026,.014],lambda x_:wh,(deep,deep),6,line=.6,rings=8)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ sandrel: a sand yacht of a beast, one tall ribbed sail and two runners
def sandrel(b,s,J,M,rng):
    teal,sand,orange=cols_of(b); dk=mix(teal,hexc("#041412"),.6); deep=mix(teal,hexc("#0c3438"),.5); pale=mix(sand,WHITE,.25); red=mix(orange,hexc("#8a1c10"),.45); wood=mix(sand,hexc("#8a6438"),.55)
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    H=V(0,.47,-.57)
    s.cone(V(0,.34,-.28),H+V(0,-.05,.05),.22,.19,"neck","body",.09)
    s.ell(V(0,.34,-.04),V(.33,.19,.50),"chest","body",.12); s.ell(V(0,.33,.22),V(.24,.16,.36),"root","body",.12)
    s.ell(H,V(.40,.17,.27),"head","body",.09)
    for q in(-1,1): s.ell(H+V(q*.19,.15,-.02),V(.14,.13,.13),"head","body",.05)
    tail=[V(0,.33,.42),J["tail1"]+V(0,-.10,.10),V(0,.33,.95),V(0,.36,1.43),V(0,.42,1.80)]
    for a_,c_,r0,r1,bn in zip(tail,tail[1:],(.17,.12,.075,.040),(.12,.075,.040,.015),("root","tail1","tail2","tail3")): s.cone(a_,c_,r0,r1,bn,"body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal)
        c=paint_on(c,smooth(.1,-.3,n[:,1]),sand); c=paint_on(c,smooth(.6,.85,np.sin(x*21+z*8)*np.sin(z*19-x*6))*smooth(.3,.7,n[:,1]),sand)
        return paint_on(c,smooth(-.76,-.86,z),sand)
    m=bake(M,s,1600,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the sail: a fan of ribs with cloth stretched between, striped orange and cream
    ribs=((-.24,.52,.46,-.34),(-.14,.52,.98,-.14),(.00,.52,1.30,.14),(.16,.51,1.26,.44),(.30,.49,1.00,.66),(.40,.47,.68,.76))
    g=[]
    for i,(z0,y0,y1,z1) in enumerate(ribs):
        a=V(0,y0-.04,z0); c=V(0,.50+(y1-.50)*.74,z1*.95+.14); pts_=[a+(c-a)*t+V(0,0,.05*np.sin(np.pi*t)) for t in np.linspace(0,1,7)]
        yaw=.95; piv=.50      # set to the wind: swung across the body, bellied forward
        g.append([V((p[2]-piv)*np.sin(yaw)-.14*np.sin(np.pi*t)*np.cos(yaw),p[1],piv+(p[2]-piv)*np.cos(yaw)+.14*np.sin(np.pi*t)*np.sin(yaw)) for p,t in zip(pts_,np.linspace(0,1,7))])
    full=[g[0]]
    for i in range(len(g)-1):
        mid=[(p+q_)*.5+V(.05*np.sin(np.pi*min(1,j/6)),-.07*(j/6)**2,0) for j,(p,q_) in enumerate(zip(g[i],g[i+1]))]; mid=[(p+q_)*.5+V(-.05*np.sin(np.pi*min(1,j/6)),-.07*(j/6)**2,.06*np.sin(np.pi*min(1,j/6))) for j,(p,q_) in enumerate(zip(g[i],g[i+1]))]; full+=[mid,g[i+1]]
    full=np.array(full); nr=len(full)
    colr=[[mix((orange,pale,orange,red,orange,pale,orange)[j],orange,.3 if i%2 else 0) for j in range(7)] for i in range(nr)]
    W=np.array([[wc if i<5 else wr for j in range(7)] for i in range(nr)])
    fl=np.array([[.0 if i%2==0 else .14*(j/6) for j in range(7)] for i in range(nr)])
    sheet(M,full,colr,W,.022,0.,fl,1.0)
    for i,r in enumerate(g):
        w=wc if i<3 else wr
        pipe(M,[r[0],r[2],r[4],r[6]],[.055,.040,.030,.016],lambda p,w=w:w,(wood,deep),6,line=1.0,rings=10)
        lump(M,r[6],V(.030,.030,.030),V(0,1,0),red,w,rng,8,5,.0,.8)
    # outriggers: two spars out to two long runners that rest on the sand
    for q in(-1,1):
        foot=V(q*.98,.07,.14)
        for z,y,bone in((-.20,.34,"chest"),(.24,.33,"root")):
            a=V(q*.24,y,z); w=_one(M,bone)
            pipe(M,[a,V(q*.62,.40,z*1.3),V(q*.98,.11,z*1.5+.08)],[.075,.046,.036],lambda p,w=w:w,(teal,deep),8,line=1.0,rings=10)
        run=[V(q*.98,.42,-.66),V(q*.98,.30,-.76),V(q*.98,.11,-.56),V(q*.98,.055,-.20),V(q*.98,.055,.30),V(q*.98,.075,.66)]
        pipe(M,run,[.020,.075,.095,.090,.030],lambda p:wr,(orange,red),9,line=1.0,rings=20)
        g2=np.array([[V(q*(.98+.02*t),.09+t*(.24*np.sin(np.pi*min(1,u*.9+.08))),-.24+.86*u+.10*t) for u in np.linspace(0,1,6)] for t in np.linspace(0,1,3)])
        sheet(M,g2,[[teal]*6,[teal]*6,[orange]*6],np.tile(wr,(3,6,1)),.018,0.,0.,.9)
        for dx in(-.05,.05):   # the two lines it leaves in the sand
            pipe(M,[V(q*.98+dx,.012,.56),V(q*.98+dx*1.1,.008,1.00),V(q*.98+dx*1.3,.006,1.55)],[.024,.015,.002],lambda p:wr,(pale,sand),4,line=0,rings=8)
        # little fore fins that steer
        w=_one(M,"wing0" if q<0 else "wing1")
        g3=np.array([[V(q*(.36+.34*t),.32-.04*t,-.48+.22*t+u*.13*(1-t*.8)+.05*t) for u in np.linspace(-1,1,4)] for t in np.linspace(0,1,4)])
        sheet(M,g3,[[mix(teal,orange,smooth(.4,.9,t/3))]*4 for t in range(4)],np.tile(w,(4,4,1)),.028,0.,0.,1.0)
    for k,(z,L) in enumerate(((.62,.17),(.82,.13),(1.04,.10),(1.26,.08))):
        M.crystal(V(0,.43-.03*k,z),norm(V(0,1,.7)),L,.035,"tail1" if z<.9 else "tail2",orange,pale,0.,4)
    g4=np.array([[V(u*(.03+.20*t),.42+.02*t,1.74+.30*t-.12*u*u*t) for u in np.linspace(-1,1,5)] for t in np.linspace(0,1,4)])
    sheet(M,g4,[[orange if t==3 else teal]*5 for t in range(4)],np.tile(_one(M,"tail3"),(4,5,1)),.018,0.,.10,1.0)
    mouth=[s.surf(H+V(0,-.025,0),norm(V(np.sin(a),-.02+.10*abs(np.sin(a)),-np.cos(a)*.7))) for a in np.linspace(-1.15,1.15,13)]
    faces.stroke(M,skin,mouth,V(0,0,-1),.013,"head",dk,lift=.009)
    eyes=[]
    for q in(-1,1):
        c=H+V(q*.19,.15,-.02); d=norm(V(q*.30,.32,-.90)); p=s.surf(c,d); eyes.append(p)
        faces.eye(M,skin,p,d,.108,orange,"eyes","proud",H,dk)
    s.bones["eyes"]=(np.mean(eyes,0),"head")
    finish(M,s,low=.3,stroke=.4)

HAND=dict(paddon=paddon,squeel=squeel,vantorix=vantorix,zallus=zallus,sandrel=sandrel)
