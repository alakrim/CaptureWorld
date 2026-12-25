"""What people wear on their heads and carry about."""
from cloth import *
from garb import TOP, TRUNK, top_field, yoke, limb, SIDE, only, fur, collar, _hw
from visage import HEAD
from hair import scalp, HC, SK
HEADW=lambda v: _head(v)
def _head(v): w=np.zeros((len(v),len(NAMES))); w[:,IX["head"]]=1; return w
SKULL=ell(HC+V(0,.002,.004),SK+.009)          # what a hat sits on: the skull with hair pressed flat
def tilted(f,pitch=0.,roll=0.,c=None):
    """the same shape, tipped about a point on the head"""
    c=HC if c is None else c; R=__import__("field")._rot(pitch,0,roll); m=.32
    return Field(lambda p:f((p-c)@R+c),f.lo-.06,f.hi+.06)
def dome(y0,h,r=.012,flat=None,c=(0,0)):
    """a crown over the head from y0 up, h higher than the skull"""
    f=ell(HC+V(0,h*.45,.004),SK+V(r,r+h*.75,r)); f=f.slab(y0,1.80+h if flat is None else flat,.012); return f
def brim(y,r0,r1,droop=.02,t=.0065,curl=0.,wide=1.,long=1.08):
    """a brim: a dished disc with a hole for the head"""
    def f(p):
        x,z=p[...,0]/wide,(p[...,2]-.004)/long; r=np.hypot(x,z); a=np.arctan2(x,-z); u=np.clip((r-r0)/(r1-r0),0,1); h=y-droop*u*u+curl*u**2*np.abs(np.sin(a))**2; return np.maximum(np.abs(p[...,1]-h)-t*(1.1-.45*u),np.maximum(r-r1,r0-.02-r))*.85
    m=r1*max(wide,long)+.01; return Field(f,(-m,y-droop-.03,-m),(m,y+abs(curl)+.03,m))
def sheet(p,y,r0,r1,droop,k=1.,curl=0.,wide=1.,long=1.08,pitch=0.,roll=0.,t=.006,rows=4,n=36,wave=0.):
    """a brim: a dished ring, seen from above and from below"""
    R=__import__("field")._rot(pitch,0,roll); P=[];N=[];K=[];F=[]
    for side in(1,-1):
        o=len(P)
        for i in range(rows+1):
            u=i/rows; r=mix(r0,r1,u)
            for a in np.linspace(0,TAU,n,endpoint=False): h=y-droop*u*u+curl*u*u*np.sin(a)**2+wave*u*np.sin(a*5); P.append(V(np.sin(a)*r*mix(1.,wide,u),h+side*t*(1-.5*u),-np.cos(a)*r*mix(1.12,long,u)+.004)); N.append(norm(V(np.sin(a)*droop*u*3*side,side,-np.cos(a)*droop*u*3*side))); K.append((1.+.05*(i%2)-.10*(1-u) if side>0 else .72+.10*u)*k)
        for i in range(rows):
            for j in range(n): a,b=o+i*n+j,o+i*n+(j+1)%n; F+=[(a,b,a+n),(b,b+n,a+n)]
    for i,q in((0,-1.),(rows,1.)):      # the inner and the outer edge
        o=len(P); m=(rows+1)*n
        for a0 in(0,m): P+=[P[a0+i*n+j] for j in range(n)]; N+=[norm(N[a0+i*n+j]*V(1,0,1)+V(np.sin(TAU*j/n),0,-np.cos(TAU*j/n))*q) for j in range(n)]; K+=[.8*k]*n
        for j in range(n): a,b=o+j,o+(j+1)%n; F+=[(a,b,a+n),(b,b+n,a+n)]
    P=np.array(P);N=np.array(N);F=np.array(F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,N[F].sum(1))<0; F[bad]=F[bad][:,::-1]; p.add((P-HC)@R.T+HC,F,N@R.T,K,("hat",),_head,line=.5)
def edge(p,y,r1,droop,wd,dye,k=1.,curl=0.,wide=1.,long=1.08,n=40,pitch=0.,roll=0.):
    A=np.linspace(0,TAU,n,endpoint=False); R=__import__("field")._rot(pitch,0,roll); P=np.array([V(np.sin(a)*r1*wide,y-droop+curl*np.sin(a)**2,-np.cos(a)*r1*long+.004) for a in A]); N=np.array([V(np.sin(a),.2,-np.cos(a)) for a in A]); strip(p,(P-HC)@R.T+HC,N@R.T,wd,.0048,dye,k,True,_head)
def _tilt(z): return smooth(-.10,.10,z)
def kerchief(name):
    """a square of cloth folded over the hair and knotted at the nape: folds run from the brow to the knot, a rolled edge
    lies over the brow, the point of the cloth hangs out below"""
    K0=V(0,1.606,.118); rim=lambda z: 1.700-.100*_tilt(z)
    def full(q): return .013*smooth(-.06,.07,q[...,2])*smooth(1.60,1.70,q[...,1])
    def fold(q):
        # full over the hair at the back, close to the head along its edge; the folds gather towards the knot
        d=q-K0; r=np.linalg.norm(d,axis=-1); a=np.arctan2(d[...,0],d[...,1]+.35*np.maximum(0,-d[...,2])); deep=smooth(.020,.075,r)*mix(.55,1.,smooth(.300,.140,r)); up=q[...,1]-rim(q[...,2])
        return deep*(.0062*(np.sin(a*8+.8*np.sin(a*3+.7))+.45*np.sin(a*15+1.1)))*smooth(.0,.035,up)+.0024*np.sin(up*185+q[...,0]*30)*smooth(.075,.02,up)*smooth(.04,-.06,q[...,2])
    def lift(q): return .0035+(.0075+full(q))*smooth(-.002,.034,q[...,1]-rim(q[...,2]))+fold(q)
    c=SKULL.grow(lift).cut(Field(lambda q: q[...,1]-rim(q[...,2]),(-1,1,-1),(1,1.72,1)),.006); p=Piece("hat_"+name); p.on(8,c)
    p.clay(c,.0080,1000,lambda v,n: tone(n)*(1+np.clip(fold(v)*30,-.18,.12)),("hat",),_head)
    A=np.linspace(0,TAU,30,endpoint=False); P=np.array([out(c,a,float(rim(-np.cos(a)*.128))+.007,lift=-.0015) for a in A])      # the edge, turned over itself
    strip(p,P,c.grad(P),np.array([.0092+.0020*np.sin(a*4+.6) for a in A]),.0058,"accent",np.array([1.+.07*np.sin(a*9) for a in A]),True,_head)
    k=out(c,np.pi,1.604,lift=.002); w=_nape
    G=[]      # the point of the cloth, hanging over the nape
    for i,t in enumerate(np.linspace(0,1,6)):
        h=mix(.066,.006,t**1.15); G.append([k+V(x*h,-.004-.112*t+.012*abs(x)*(1-t),.003-.030*t-.024*x*x*(1-t)+.0045*np.sin(x*7+1.)*(1-t*.5)) for x in np.linspace(-1,1,7)])
    board(p,np.array(G),V(0,0,-.0012),"hat",lambda v,n: tone(n)*(.93+.07*np.sin(v[:,0]*160)),w,line=.8)
    knob(p,k+V(0,.004,.014),(0,-.05,1),.0185,"hat",1.02,.85,9,w=_head)
    for q,l,o in((-1,.092,.012),(1,.074,.004)): strip(p,[k+V(0,.004,.018),k+V(q*.026,-.014,.020),k+V(q*.041,-.045-.2*o,.008),k+V(q*.047,-l,-.012)],[(q*.2,.35,1),(q*.2,.3,1),(q*.2,.1,1),(q*.2,0,1)],np.array((.0085,.0150,.0185,.0070)),.0048,"hat",np.array((.92,1.,1.06,1.)),w=w)
    return p
def _nape(v):
    w=np.zeros((len(v),len(NAMES))); t=smooth(1.56,1.47,v[:,1])*.7; w[:,IX["head"]]=1-t; w[:,IX["neck"]]=t; return w
def headwrap(name):
    """for sun and sand: a loose cloth over the head, held by a twisted cord, falling behind the ears onto the shoulders,
    one end thrown round the neck"""
    def folds(q):
        a=np.arctan2(q[...,0],q[...,2]-.01); low=smooth(1.70,1.56,q[...,1]); return .0065*low*(np.sin(a*9+1.2*np.sin(a*2))+.4*np.sin(a*17+.5))
    crown=SKULL.grow(lambda q: .013+.007*np.sin(np.arctan2(q[...,0],-q[...,2])*5+q[...,1]*46)*smooth(1.71,1.75,q[...,1])*.45)
    fall=join([(cone((0,1.665,.022),(0,1.470,.050),.136,.150),.03),(ell((0,1.455,.046),(.172,.075,.128)),.04)]).grow(folds)
    open_=ell((0,1.580,-.150),(.110,.131,.168)).join(cone((0,1.41,-.185),(0,1.56,-.17),.108,.108),.03)
    solid=crown.join(fall,.022); o=solid.cut(open_,.008).slab(1.405,1.90,tilt=.10); f=o.cut(SKULL.grow(.0035).join(cone((0,1.36,.012),(0,1.60,.012),.110,.112),.03),.004)
    p=Piece("hat_"+name); p.on(8,solid.cut(open_,.008).slab(1.44,1.90),.030); p.clay(f,.0092,1900,lambda v,n: tone(n)*(1+np.clip(folds(v)*26,-.17,.12)),("hat",),_wrapw)
    A=np.linspace(0,TAU,30,endpoint=False)
    for j,(y,l) in enumerate(((1.716,.000),(1.727,-.001))): P=np.array([out(solid,a,y-.012*np.cos(a)*.6) for a in A]); N=solid.grad(P); strip(p,P+N*l,N,np.array([.0085+.0016*np.sin(a*10+j*np.pi) for a in A]),.0080,"accent",np.array([1.+.14*np.sin(a*10+j*np.pi) for a in A]),True,_head)
    N0=ell((0,1.452,.006),(.108,.052,.106)).grow(lambda q: .004*np.sin(np.arctan2(q[...,0],-q[...,2])*6+q[...,1]*70))      # thrown round the neck
    n=N0.cut(cone((0,1.30,.010),(0,1.60,.010),.066,.066),.006); p.clay(n,.0095,620,lambda v,n: tone(n)*(1+.10*np.sin(np.arctan2(v[:,0],-v[:,2])*3+v[:,1]*95)),("hat",),lambda v: _neckw(v))
    e=out(TOP.grow(.016),.55,1.402); strip(p,[V(.052,1.440,-.098),e+V(.004,.004,-.012),out(TOP.grow(.014),.62,1.330),out(TOP.grow(.012),.60,1.262)],[(.3,.5,-1),(.3,.3,-1),(.3,.1,-1),(.3,0,-1)],np.array((.022,.034,.038,.040)),.0060,"hat",np.array((.94,1.,1.05,1.)),w=trunk)
    strip(p,[out(TOP.grow(.013),.60,1.272),out(TOP.grow(.0125),.60,1.256)],[(.3,0,-1)]*2,.0405,.0066,"accent",w=trunk)
    return p
def _wrapw(v):
    w=np.zeros((len(v),len(NAMES))); t=smooth(1.56,1.43,v[:,1]); w[:,IX["head"]]=1-t; w[:,IX["neck"]]=t*.45; w[:,IX["chest"]]=t*.55; return w
def _neckw(v):
    w=np.zeros((len(v),len(NAMES))); t=smooth(1.46,1.41,v[:,1]); w[:,IX["neck"]]=1-t; w[:,IX["chest"]]=t; return w
def hats():
    S=[]
    def new(n,cover=None): p=Piece("hat_"+n); p.on(8,cover); S.append(p); return p
    weave=lambda v,n: tone(n)*(1+.055*np.sin(v[:,1]*420+np.arctan2(v[:,0],v[:,2])*0)+.03*np.sin(np.arctan2(v[:,0],v[:,2])*40))
    # straw with a wide brim and a ribbon
    c=dome(1.690,.030,.010,1.800); p=new("straw",c.join(ell((0,1.72,.004),(.10,.05,.11)),.01)); t=-.10; c=tilted(c,t); p.clay(c,.0105,560,weave,("hat",),_head); sheet(p,1.696,.108,.245,.034,pitch=t,rows=5,wave=.0025); edge(p,1.696,.243,.034,.0085,"hat",.92,pitch=t); ring(p,c,1.716,.0165,.0050,"accent",n=26,tilt=-.012,w=_head)
    # a felt hat with a creased crown, the brim turned up at the side
    c=dome(1.690,.050,.008).cut(ell((0,1.850,.004),(.026,.040,.090)),.03); p=new("felt",dome(1.690,.050,.008)); c=tilted(c,-.12,.05); p.clay(c,.0100,620,lambda v,n:tone(n),("hat",),_head); sheet(p,1.694,.108,.205,.018,.95,.034,pitch=-.12,roll=.05); edge(p,1.694,.203,.018,.0080,"hat",.86,.034,pitch=-.12,roll=.05); ring(p,c,1.716,.0130,.0050,"accent",n=26,tilt=-.012,w=_head)
    q=out(c,1.25,1.72,lift=.004); P=[q+V(.002,.000,.006),q+V(.012,.045,.020),q+V(.018,.090,.050),q+V(.012,.120,.092)]; strip(p,P,[(1,.2,-.2)]*4,np.array((.004,.016,.018,.003)),.0040,"accent",1.12,w=_head)
    # a soft cap with a peak
    c=join([(ell((0,1.715,.014),(.140,.062,.146)),.02),(SKULL.slab(1.668,1.76),.02)]).slab(1.668,1.80); p=new("cap",c); p.clay(c,.0100,640,lambda v,n: tone(n)*(1+.06*np.cos(np.arctan2(v[:,0],-(v[:,2]-.014))*8)),("hat",),_head); X=np.linspace(-.086,.086,11); front=-.105-np.sqrt(np.maximum(0,.092**2-(X*1.05)**2)); Z=np.array([-.080+(front+.080)*u for u in(0,.42,.75,1.)]); XX=np.broadcast_to(X,Z.shape); board(p,np.stack([XX,1.6765-np.maximum(0,-.10-Z)*.42-.9*XX**2,Z],-1),V(0,-.009,0),"hat",lambda v,n:tone(n)*.86,_head); ring(p,c,1.676,.0100,.0050,"hat",.82,n=26,w=_head); knob(p,out(c,0,1.76)*V(0,0,0)+V(0,1.777,.014),(0,1,0),.0125,"hat",.95,w=_head)
    # a knitted cap with a turned-up edge
    c=dome(1.665,.026,.012); p=new("knit",c); c=tilted(c,.10); rib=lambda v,n: tone(n)*(1+.10*np.sin(np.arctan2(v[:,0],-(v[:,2]))*22)); p.clay(c,.0095,680,rib,("hat",),_head); ring(p,c,1.682,.0230,.0115,"hat",1.10,n=30,tilt=.010,w=_head); knob(p,V(0,1.803,.022),(0,1,.2),.030,"accent",1.,.9,10,w=_head)
    # a fur hat with flaps
    c=dome(1.690,.018,.014); p=new("fur",c); p.clay(c,.0100,460,lambda v,n:tone(n),("hat",),_head); fur(p,[out(tilted(SKULL,-.05),a,1.690,lift=.010) for a in np.linspace(0,TAU,17,endpoint=False)],.031,"accent",_head)
    for q in SIDE: f=ell((q*.128,1.600,.014),(.017,.074,.046)); p.clay(f,.0100,140,lambda v,n:tone(n)*.95+.05*np.sin(v[:,1]*160),("accent",),_head)
    # a hood, up
    o=ell((0,1.640,.018),(.152,.168,.166)).join(ell((0,1.500,.030),(.128,.110,.120)),.05).join(cone((0,1.76,.10),(0,1.735,.185),.040,.012),.06); f=o.cut(ell((0,1.600,-.150),(.106,.142,.150)),.012).cut(SKULL.grow(.004).join(cone((0,1.42,.01),(0,1.58,.0),.092,.098),.03),.004).slab(1.400,1.90); p=new("hood",o.cut(ell((0,1.600,-.150),(.100,.136,.150)),.012).slab(1.44,1.9)); p.reach=.045
    p.clay(f,.0105,1500,lambda v,n:tone(n),("hat",),lambda v: _hoodw(v)); A=np.linspace(-2.45,2.45,24); P=np.array([V(np.sin(a)*.1085,1.600+np.cos(a)*.146,0) for a in A]); P=np.array([f.surf(q+V(0,0,.02),V(0,0,-1),.3) for q in P]); strip(p,P,[norm(V(0,0,-1)+norm(q-V(0,1.6,q[2]))*.5) for q in P],.0085,.0060,"accent",w=_hoodw)
    # a scarf tied round the hair
    p=kerchief("headscarf"); S.append(p); p=headwrap("headwrap"); S.append(p)
    # cloth wound round the head
    c=dome(1.672,.020,.012); p=new("turban",dome(1.672,.045,.020)); p.clay(c.slab(1.70,1.85),.0110,260,lambda v,n:tone(n)*.92,("hat",),_head)
    for i,(y,t,l,k) in enumerate(((1.692,.030,.012,.96),(1.700,-.034,.021,1.04),(1.726,.022,.017,1.),(1.738,-.022,.020,1.05),(1.760,.012,.012,.98))): ring(p,c,y,.0240,.0170,"hat",k,n=28,tilt=t,lift=l-.010,w=_head,sec=((-1.,-.5),(-.6,.75),(.1,1.),(.7,.65),(1.,-.5)))
    q=out(c,0,1.730,lift=.022); knob(p,q,(0,.15,-1),.0165,"metal",w=_head)
    # a flat round hat, soft, worn aslant
    c=tilted(join([(ell((.010,1.752,.016),(.150,.040,.152)),.02),(SKULL.slab(1.688,1.75),.02)]).slab(1.688,1.82),-.06,-.16); p=new("beret",c); p.clay(c,.0105,560,lambda v,n:tone(n),("hat",),_head); ring(p,c,1.700,.0095,.0070,"hat",.80,n=26,tilt=-.004,w=_head); q=c.surf(HC+V(.012,.03,.012),V(.10,1,0),.3); knob(p,q,(.1,1,0),.009,"hat",.9,1.2,6,w=_head)
    # flowers and leaves
    p=new("wreath"); H=SKULL.grow(.012); rng=np.random.default_rng(4)
    for i in range(26):
        a=i*TAU/26; q=out(H,a,1.700+.006*np.sin(i*2.1)-.010*np.cos(a)); d=norm(V(np.sin(a+1.3+.5*np.sin(i*1.7)),.42*np.sin(i*2.6),-np.cos(a+1.3+.5*np.sin(i*1.7)))); u=norm(V(np.sin(a),.35,-np.cos(a))); strip(p,[q,q+d*.020+u*.006,q+d*.040+u*.005,q+d*.054],[u]*4,np.array((.004,.0125,.0110,.001)),.0030,"over2",.92+.16*(i%2),w=_head,line=.4)
    for i in range(8):
        a=-1.4+i*.40+(.06 if i%2 else 0); q=out(H,a,1.704-.010*np.cos(a),lift=.010); u=norm(V(np.sin(a),.35,-np.cos(a))); x=norm(np.cross(u,V(0,1,0))); y=np.cross(x,u)
        for j in range(5): g=j*TAU/5; d=x*np.cos(g)+y*np.sin(g); strip(p,[q,q+d*.012+u*.004,q+d*.021+u*.002],[u]*3,np.array((.003,.0088,.0050)),.0026,"accent",1.-.10*(i%3==1),w=_head,line=.25)
        knob(p,q+u*.002,u,.0058,"metal",seg=6,w=_head)
    # a band
    p=new("band"); H=SKULL.grow(.010); ring(p,H,1.694,.0125,.0055,"accent",n=28,tilt=-.014,w=_head); k=out(H,np.pi,1.682,lift=.006); knob(p,k,(0,0,1),.013,"accent",.95,.8,8,w=_head); [strip(p,[k,k+V(q*.016,-.045,.012),k+V(q*.026,-.105,-.002)],[(0,.2,1)]*3,np.array((.007,.0115,.012)),.0036,"accent",.92,w=_head) for q in SIDE]
    # goggles pushed up on the brow
    p=new("goggles"); H=SKULL.grow(.012); ring(p,H,1.712,.0115,.0050,"leather",n=28,tilt=-.018,w=_head)
    for q in SIDE:
        c=out(H,q*.36,1.722,lift=.004); n=norm(V(q*.30,.28,-1)); x=norm(np.cross(n,V(0,1,0))); y=np.cross(x,n)
        for r,o,h,d,k in((.030,.000,.0150,"leather",.85),(.0265,.013,.0060,"metal",1.)): strip(p,[c+n*o+(x*np.cos(g)+y*np.sin(g))*r for g in np.linspace(0,TAU,14,endpoint=False)],[x*np.cos(g)+y*np.sin(g)+n*.6 for g in np.linspace(0,TAU,14,endpoint=False)],h*.62,.0055,d,k,True,_head)
        knob(p,c+n*.012,n,.0245,"iris",1.15,.22,12,w=_head)
    # a guard's round cap of steel
    c=dome(1.680,.030,.012); p=new("helm",c); p.clay(c,.0100,560,lambda v,n: tone(n)*(.88+.30*np.clip(n[:,1]*n[:,1]*(n[:,2]<.2),0,1)),("white",),_head); ring(p,c,1.690,.0150,.0070,"metal",n=28,w=_head); P=[c.surf(V(0,1.66,.004),norm(V(0,np.sin(g),-np.cos(g))),.3) for g in np.linspace(.30,2.84,14)]; strip(p,P,c.grad(np.array(P)),.0110,.0060,"metal",w=_head); q=out(c,0,1.690); strip(p,[q+V(0,.004,-.006),q+V(0,-.030,-.012),q+V(0,-.062,-.014)],[(0,0,-1)]*3,np.array((.013,.011,.008)),.0060,"metal",w=_head)
    return S
def _hoodw(v):
    w=np.zeros((len(v),len(NAMES))); t=smooth(1.52,1.44,v[:,1]); w[:,IX["head"]]=1-t; w[:,IX["chest"]]=t; return w

def bag(p,c,h,yaw,dye,tris=150,k=1.,r=.02,w=trunk): p.clay(box(c,h,r,yaw),.0110,tris,lambda v,n: tone(n)*k,(dye,),w)
def rod(p,a,b,r,dye,k=1.,w=None,seg=6,r2=None):
    P=np.linspace(np.asarray(a,float),np.asarray(b,float),3); T=norm(P[-1]-P[0]); x=norm(np.cross(T,V(.31,.2,.9))); y=np.cross(T,x); r2=r if r2 is None else r2; V_=[];N=[];F=[]
    for i,q in enumerate(P):
        for g in np.linspace(0,TAU,seg,endpoint=False): d=x*np.cos(g)+y*np.sin(g); V_.append(q+d*mix(r,r2,i/2)); N.append(d)
    for i in range(2):
        for j in range(seg): A,B_=i*seg+j,i*seg+(j+1)%seg; F+=[(A,B_,A+seg),(B_,B_+seg,A+seg)]
    for e,s in((0,-1),(2,1)): m=len(V_); V_.append(P[e]+T*s*r*.5); N.append(T*s); F+=[(m,e*seg+j,e*seg+(j+1)%seg) for j in range(seg)]
    V_=np.array(V_);N=np.array(N);F=np.array(F); fn=np.cross(V_[F[:,1]]-V_[F[:,0]],V_[F[:,2]]-V_[F[:,0]]); bad=np.einsum("ij,ij->i",fn,N[F].sum(1))<0; F[bad]=F[bad][:,::-1]; p.add(V_,F,N,k,(dye,),w(V_) if callable(w) else w,line=.6)
def things():
    S=[]
    def new(n,layer=7.5): p=Piece("gear_"+n); p.on(layer); S.append(p); return p
    BACK=TOP.grow(.012); TB=TRUNK.grow(.012)
    def straps(p,dye="leather",k=.9):
        for q in SIDE: path(p,TOP.grow(.014),[(q*2.72,1.02),(q*1.75,1.10),(q*.95,1.20),(q*.56,1.32),(q*.95,1.420),(q*2.2,1.425),(q*2.72,1.36)],.0150,.0065,dye,k,n=18,o=(0,.008),w=yoke); c=out(TOP.grow(.014),q*.62,1.285,lift=.006); buckle(p,c,TOP.grad(c[None])[0],(0,1,0),.0160,.0125,w=trunk)
    # a traveller's pack with a bedroll
    p=new("pack"); bag(p,(0,1.185,.190),(.112,.140,.062),0,"leather",300); bag(p,(0,1.110,.262),(.078,.060,.026),0,"leather",120,1.10,.018); [bag(p,(q*.128,1.105,.186),(.026,.055,.040),0,"leather",90,.92,.016) for q in SIDE]; f=box((0,1.300,.194),(.118,.030,.070),.022); p.clay(f,.0110,170,lambda v,n: tone(n)*1.10,("leather",),trunk)
    p.clay(cone((-.150,1.372,.170),(.150,1.372,.170),.050,.050),.0110,320,lambda v,n: tone(n)*(1+.10*np.sin(np.arctan2(v[:,1]-1.372,v[:,2]-.170)*2+np.hypot(v[:,1]-1.372,v[:,2]-.170)*420)),("accent",),trunk)
    for q in SIDE: strip(p,[V(q*.075,1.372+np.sin(g)*.054,.170+np.cos(g)*.054) for g in np.linspace(0,TAU,12,endpoint=False)],[V(0,np.sin(g),np.cos(g)) for g in np.linspace(0,TAU,12,endpoint=False)],.0095,.0045,"leather",.80,True,trunk); strip(p,[V(q*.055,1.322,.262),V(q*.055,1.255,.258),V(q*.055,1.180,.262)],[(0,0,1)]*3,.0095,.0045,"leather",.78,w=trunk); knob(p,V(q*.055,1.178,.268),(0,0,1),.0085,"metal",w=trunk)
    straps(p)
    # a satchel at the hip, its strap across the chest
    p=new("satchel"); c=V(.232,.900,.050); bag(p,c,(.040,.070,.086),0,"leather",170,1.,.018,lambda v: hang(v)); P=[c+V(.0,.074,0)+V(x,0,0) for x in(-.034,.0,.036)]+[c+V(.044,.040,0),c+V(.046,-.018,0)]; strip(p,P,[(0,1,0),(0,1,0),(.6,1,0),(1,.2,0),(1,0,0)],.0860,.0050,"leather",1.13,w=hang); knob(p,c+V(.052,-.012,0),(1,0,0),.0105,"metal",w=hang); path(p,TOP.grow(.013),[(1.50,1.000),(1.02,1.10),(.45,1.24),(-.35,1.36),(-1.0,1.428),(-2.1,1.420),(-2.85,1.28),(2.45,1.10),(1.75,1.000)][0:7],.0125,.0060,"leather",.85,n=20,o=(0,.008),w=trunk); path(p,TOP.grow(.013),[(-2.85,1.28),(-3.35,1.17),(-3.95,1.07),(-4.55,1.000)],.0125,.0060,"leather",.85,n=9,o=(0,.008),w=trunk)
    # a carrying basket with things in it
    p=new("basket"); g=tube([(.985,.105,.080,.196),(1.10,.122,.092,.200),(1.33,.140,.106,.206)]); f=g.cut(tube([(1.02,.092,.067,.196),(1.10,.108,.078,.200),(1.40,.128,.094,.206)]).slab(1.24,1.5),.004); p.clay(f,.0110,620,lambda v,n: tone(n)*(1+.13*np.sign(np.sin(np.arctan2(v[:,0],v[:,2]-.2)*14))*np.sin(v[:,1]*190)),("leather",),trunk)
    for y in(1.325,1.150,1.000): ring(p,g,y,.0110,.0065,"leather",.84,n=24,o=(0,.200),w=trunk)
    for i,(x,z,r,d) in enumerate(((-.06,.20,.046,"accent"),(.045,.17,.042,"over2"),(.04,.245,.044,"accent"),(-.02,.255,.038,"over2"),(0,.205,.045,"over2"))): p.clay(ell((x,1.318+.012*(i%2),z),(r,r*.9,r)),.0115,90,lambda v,n: tone(n),(d,),trunk)
    straps(p,k=.8)
    # bow and quiver
    p=new("quiver"); a,b=V(-.075,1.030,.150),V(.105,1.360,.165); p.clay(cone(a,b,.034,.040),.0100,200,lambda v,n:tone(n),("leather",),trunk); T=norm(b-a); [strip(p,[a+T*t+(norm(np.cross(T,V(0,0,1)))*np.cos(g)+V(0,0,1)*np.sin(g))*(.036+.006*t/.37) for g in np.linspace(0,TAU,10,endpoint=False)],[norm(np.cross(T,V(0,0,1)))*np.cos(g)+V(0,0,1)*np.sin(g) for g in np.linspace(0,TAU,10,endpoint=False)],.0090,.0055,"accent",1.,True,trunk) for t in(.02,.18,.375)]
    for i in range(5): o=V((i%3-1)*.014,0,(i%2)*.022-.010); q=b+T*.02+o; rod(p,q,q+T*(.105+.012*(i%3)),.0030,"leather",1.3,trunk,4); e=q+T*(.090+.012*(i%3)); [strip(p,[e,e+T*.030],[d]*2,.0085,.0020,"accent",1.05,w=trunk,line=.2) for d in(V(0,0,1),norm(np.cross(T,V(0,0,1))))]
    path(p,TOP.grow(.013),[(2.7,1.36),(1.9,1.428),(.95,1.425),(.30,1.30),(-.35,1.15),(-1.0,1.045),(-1.9,1.010),(-2.8,1.050)],.0125,.0058,"leather",.85,n=22,o=(0,.008),w=trunk)
    p=new("bow"); P=[V(-.02+.020*np.cos(t*np.pi),1.13+t*.52,.215+.090*(1-abs(t)**1.8)-.0) for t in np.linspace(-1,1,17)]; R_=np.array([V(x,0,0) for x in[0]]); tw=.62; P=[V((q[1]-1.13)*np.sin(tw)+q[0],1.13+(q[1]-1.13)*np.cos(tw),q[2]) for q in P]; strip(p,P,[(0,0,1)]*17,np.interp(np.linspace(-1,1,17),(-1,-.9,-.1,.1,.9,1),(.004,.008,.0125,.0125,.008,.004)),.0100,"leather",1.12,w=trunk); strip(p,P[7:10],[(0,0,1)]*3,.0150,.0130,"accent",w=trunk); rod(p,P[0],P[-1],.0016,"white",.9,trunk,4)
    # a walking staff in the right hand
    hp=lambda i: V(SIDE[i]*.246,.800,-.012)
    def held(n,fn): p=new(n); fn(p); return p
    def staff(p):
        h=hp(1)*0; w="staff"; rod(p,h+V(.004,-.78,-.012),h+V(-.002,.40,-.010),.0135,"leather",1.05,w,7,.0150); P=[h+V(-.002,.40,-.010)+V(0,.075+np.sin(g)*.075,np.cos(g)*.060) for g in np.linspace(-1.57,3.5,14)]; strip(p,P,[(1,0,0)]*14,np.linspace(.015,.007,14),.0135,"leather",1.10,w=w,sec=((-1.,-.9),(-.8,.9),(.8,.9),(1.,-.9))); strip(p,P,[(-1,0,0)]*14,np.linspace(.015,.007,14),.0135,"leather",1.0,w=w); f=ell(h+V(-.002,.475,-.010),(.024,.030,.024)); p.clay(f,.0085,110,lambda v,n: 1.05+.25*np.clip(n[:,1],-1,1),("accent",),lambda v: _one(v,w)); p.uv[-1][:,0]=.55; [strip(p,[h+V(.0,y,-.010)+V(np.cos(g),0,np.sin(g))*.0165 for g in np.linspace(0,TAU,9,endpoint=False)],[V(np.cos(g),0,np.sin(g)) for g in np.linspace(0,TAU,9,endpoint=False)],.010,.004,"accent",.95,True,w) for y in(.09,.36)]
        for i in range(len(p.v)): p.v[i]=p.v[i]+hp(1)+V(.006,0,-.012)
    held("staff",staff)
    def hammer(p): h=hp(1); w="hand1"; rod(p,h+V(0,.0,.10),h+V(0,.0,-.24),.0125,"leather",1.,w,7); p.clay(box(h+V(0,0,-.255),(.034,.074,.034),.010),.0100,190,lambda v,n: tone(n)*.62,("white",),lambda v: _one(v,w)); [strip(p,[h+V(np.cos(g)*.0145,np.sin(g)*.0145,z) for g in np.linspace(0,TAU,9,endpoint=False)],[V(np.cos(g),np.sin(g),0) for g in np.linspace(0,TAU,9,endpoint=False)],.012,.004,"accent",1.,True,w) for z in(.08,.0)]
    held("hammer",hammer)
    def lantern(p):
        h=hp(0); w="hand0"; c=h+V(0,-.150,-.004); strip(p,[c+V(0,.062+np.sin(g)*.060,np.cos(g)*.036) for g in np.linspace(0,np.pi,9)],[(1,0,0)]*9,.0045,.0045,"metal",.8,w=w); [p.clay(box(c+V(0,y,0),(r,.007,r),.004),.0085,70,k,("metal",),lambda v: _one(v,w)) for y,r,k in((.056,.040,.85),(-.056,.042,.80))]; f=ell(c,(.026,.046,.026)); p.clay(f,.0090,130,1.15,("accent",),lambda v: _one(v,w)); p.uv[-1][:,0]=.9
        for g in(.785,2.356,3.927,5.498): rod(p,c+V(np.cos(g)*.044,-.055,np.sin(g)*.044),c+V(np.cos(g)*.044,.055,np.sin(g)*.044),.0035,"metal",.8,w,4)
    held("lantern",lantern)
    def book(p): h=hp(0); w="hand0"; c=h+V(-.020,.020,-.030); p.clay(box(c,(.020,.082,.060),.005),.0095,110,lambda v,n: tone(n),("accent",),lambda v: _one(v,w)); p.clay(box(c+V(0,.003,-.004),(.0135,.083,.060),.003),.0095,110,.98,("white",),lambda v: _one(v,w))
    held("book",book)
    # round glasses on the nose
    p=new("glasses"); 
    for i,q in enumerate(SIDE):
        c=V(q*.0480,1.590,-.1405); A=np.linspace(0,TAU,16,endpoint=False); strip(p,[c+V(np.cos(g)*.0345,np.sin(g)*.0320,.0045*np.cos(g)*q*1.6) for g in A],[V(np.cos(g)*.4,np.sin(g)*.4,-1) for g in A],.0034,.0034,"metal",.9,True,_head); P=[c+V(q*.034,.006,.006),V(q*.112,1.602,-.080),V(q*.128,1.604,-.010),V(q*.127,1.594,.016)]; strip(p,P,[(q,0,-.5),(q,0,-.3),(q,0,0),(q,0,0)],.0030,.0030,"metal",.85,w=_head)
    strip(p,[V(-.0145,1.594,-.1400),V(0,1.5985,-.1450),V(.0145,1.594,-.1400)],[(0,.2,-1)]*3,.0030,.0030,"metal",.9,w=_head)
    # a feather behind the ear
    p=new("feather"); q=V(.116,1.655,.045); P=[q,q+V(.020,.045,.030),q+V(.030,.100,.062),q+V(.024,.150,.104)]; strip(p,P,[(1,.2,-.35)]*4,np.array((.004,.017,.019,.003)),.0036,"accent",np.array((.9,1.,1.12,1.25)),w=_head); strip(p,[x+V(.004,0,-.001) for x in P],[(1,.2,-.35)]*4,.0022,.0040,"white",.9,w=_head,line=.2)
    # beads and rings
    p=new("necklace"); A=np.linspace(-1.9,1.9,15); P=[out(TOP.grow(.004),a*.55,1.435-.105*(1-(abs(a)/1.9)**1.6),(0,.010),.003) for a in A]; strip(p,P,TOP.grad(np.array(P)),.0034,.0034,"leather",.8,w=trunk); [knob(p,q,TOP.grad(q[None])[0],r,d,1.,.9,8,w=trunk) for q,r,d in((P[7],.0155,"accent"),(P[5],.0095,"metal"),(P[9],.0095,"metal"),(P[6],.0085,"accent"),(P[8],.0085,"accent"))]
    p=new("earrings"); [knob(p,V(q*.127,1.552,.012),(q,0,-.4),.0085,"metal",1.05,.9,8,w=lambda v,i=i: _one(v,f"ear{i}")) for i,q in enumerate(SIDE)]
    # a tool belt's worth: tongs, a small hammer, a rag
    p=new("tools"); g=TRUNK.join(tube([(.880,.204,.160,.012),(.930,.198,.152,.010),(.985,.170,.134,.007),(1.030,.150,.121,.005)]),.012).grow(.010); c=out(g,-1.05,.985,lift=.004); u=norm(V(c[0],0,c[2])); rod(p,c+V(0,.040,0)+u*.006,c+V(0,-.150,0)+u*.012,.0085,"leather",1.2,hang); p.clay(box(c+V(0,.050,0)+u*.006,(.040,.018,.018),.005,np.arctan2(-u[0],-u[2])),.0090,80,.60,("white",),trunk); c=out(g,1.35,.985,lift=.002); P=[c+V(0,.030,0),c+V(.004,-.03,0),c+V(.010,-.100,.004),c+V(.008,-.165,.0)]; strip(p,P,[norm(V(c[0],0,c[2]))]*4,np.array((.020,.026,.034,.030)),.0050,"accent",.96,w=hang)
    # a small wrap of plates at the shoulder
    p=new("pauldron",6.6); L=limb(0)
    for j,(y,r,k) in enumerate(((1.375,.078,1.08),(1.335,.082,1.),(1.292,.080,.92))): f=ell((-.196,y,.0),(r,.052,r*1.02)).cut(ell((-.190,y-.020,0),(r-.009,.052,r*1.02-.009)),.004); p.clay(f,.0100,230,lambda v,n,k=k: tone(n)*k,("leather",),only("arm0","coll0","chest")); 
    path(p,TOP.grow(.013),[(-1.35,1.360),(-.70,1.33),(.0,1.24),(.75,1.13),(1.5,1.06)],.0105,.0055,"leather",.85,n=11,o=(0,.006),w=trunk); path(p,TOP.grow(.013),[(-1.85,1.350),(-2.6,1.29),(-3.14,1.20),(-3.9,1.10),(-4.78,1.06)],.0105,.0055,"leather",.85,n=11,o=(0,.006),w=trunk)
    return S
def _one(v,b): w=np.zeros((len(v),len(NAMES))); w[:,IX[b]]=1; return w
