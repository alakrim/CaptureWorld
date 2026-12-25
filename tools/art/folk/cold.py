"""Clothes for places that bite: a cloth over nose and mouth against ash, a hood with a ruff, a loose shawl, mittens."""
from gear import *
from gear import _hoodw, _head, _neckw
from garb import _hw
from garb import scarf, arm_o
def _facew(v): return face_weights(v)
def dust():
    """ash and sand: a cloth drawn up over the nose, wound round the neck and knotted behind"""
    top=lambda q: 1.571-.034*smooth(-.10,.06,q[...,2])
    fold=lambda q: .0022*np.sin(q[...,1]*150+9*np.abs(q[...,0])+1.5*np.sin(q[...,0]*30))*smooth(1.570,1.545,q[...,1])
    jaw=HEAD.grow(lambda q: .0130+.002*smooth(1.56,1.50,q[...,1])+fold(q)).join(cone((0,1.440,.012),(0,1.520,-.002),.082,.088),.030)
    solid=jaw.cut(Field(lambda q: top(q)-q[...,1],(-1,1.40,-1),(1,2,1)),.004).slab(1.452,1.60); f=solid.cut(HEAD.grow(.0010).join(cone((0,1.40,.012),(0,1.52,.008),.068,.070),.02),.003)
    p=Piece("scarf_dust"); p.clay(f,.0060,1000,lambda v,n: tone(n)*(1+np.clip(fold(v)*38,-.12,.10)),("accent",),_facew)
    A=np.linspace(0,TAU,26,endpoint=False); P=np.array([out(jaw,a,1.571-.034*smooth(-.10,.06,-np.cos(a)*.10)-.002) for a in A]); strip(p,P,jaw.grad(P),.0066,.0050,"accent",1.10,True,_facew)
    k=out(jaw,np.pi,1.520,lift=.004); knob(p,k,(0,-.05,1),.0165,"accent",1.02,.85,8,w=_neckw_)
    for q,l in((-1,.100),(1,.078)): strip(p,[k+V(0,0,.004),k+V(q*.020,-.022,.012),k+V(q*.034,-l*.7,.006),k+V(q*.038,-l,.000)],[(q*.2,.2,1)]*4,np.array((.007,.0135,.0165,.0150)),.0045,"accent",np.array((.92,1.,1.05,1.)),w=_neckw_)
    scarf(p); p.on(7.6,solid.grow(.004)); return p
def _neckw_(v):
    w=np.zeros((len(v),len(NAMES))); t=smooth(1.53,1.42,v[:,1]); w[:,IX["neck"]]=1-t; w[:,IX["chest"]]=t; return w
def ruff():
    """a deep hood for the snow, its opening set with a thick roll of fur"""
    o=ell((0,1.642,.020),(.158,.172,.170)).join(ell((0,1.495,.028),(.142,.115,.130)),.05); hole=ell((0,1.604,-.155),(.104,.140,.150))
    f=o.cut(hole,.012).cut(SKULL.grow(.004).join(cone((0,1.42,.01),(0,1.58,.0),.096,.100),.03),.004).slab(1.398,1.90); p=Piece("hat_ruff"); p.on(8,o.cut(ell((0,1.604,-.155),(.098,.134,.150)),.012).slab(1.44,1.9)); p.reach=.045
    seam=lambda v: np.exp(-(v[:,0]/.010)**2)*(v[:,1]>1.66)
    p.clay(f,.0105,1300,lambda v,n: tone(n)*(1-.10*seam(v)),("hat",),_hoodw)
    A=np.linspace(0,TAU,22,endpoint=False); P=np.array([V(np.sin(a)*.112,1.600+np.cos(a)*.150,0) for a in A]); P=np.array([f.surf(q+V(0,0,.02),V(0,0,-1),.3)+V(0,0,.004) for q in P]); fur(p,P,.027,"accent",_hoodw)
    for q in SIDE: a=V(q*.030,1.462,-.130); strip(p,[a,a+V(q*.004,-.035,-.012),a+V(q*.002,-.078,-.010)],[(0,.1,-1)]*3,.0036,.0040,"leather",w=_hoodw); knob(p,a+V(q*.002,-.084,-.010),(0,0,-1),.0095,"accent",1.05,.9,7,w=_hoodw)
    return p
def loose():
    """a shawl that is only laid over the shoulders: open in front, the long ends hanging, fringed all round"""
    g=tube([(.880,.268,.178,.004),(1.05,.272,.176,.004),(1.25,.276,.170,.006),(1.35,.256,.142,.008),(1.398,.194,.114,.012),(1.424,.127,.098,.014),(1.442,.082,.083,.014)],pleats(9,.05,1.36,1.02))
    low=lambda a: 1.085-.075*np.abs(np.cos(a*.5))**6*1.9+.02*np.cos(a*2)      # long in front, shorter over the arms and behind
    ed=lambda y: np.interp(y,(.90,1.10,1.30,1.42),(.20,.26,.36,.62)); p=Piece("wrap_loose")
    ys=np.array((0,.12,.26,.40,.54,.68,.80,.89,.95,1.)); G=[]
    A=np.linspace(0,1,29)
    for t in ys:
        R=[]
        for u in A:
            a=.24+(TAU-.48)*u; y=mix(float(low(a)),1.438,t); e=float(ed(np.array(y))); a=e+(TAU-2*e)*u; R.append(out(g,a,min(y,1.437)))
        G.append(np.array(R))
    G=np.array(G); board(p,G,-norm(g.grad(G.reshape(-1,3))*V(1,.3,1)).reshape(G.shape)*.008,"over",lambda v,n: tone(n),yoke,inner=.4)
    def at(t,u): a=.24+(TAU-.48)*u; y=mix(float(low(a)),1.438,t); e=float(ed(np.array(y))); return out(g,e+(TAU-2*e)*u,min(y,1.437))
    for t,wd in((.075,.0085),(.135,.0040)): P=np.array([at(t,u) for u in np.linspace(.004,.996,40)]); strip(p,P,g.grad(P),wd,.0048,"over2",w=yoke)
    for i in range(44):
        u=(i+.5)/44; c=at(0,u); n=g.grad(c[None])[0]; strip(p,[c+V(0,.006,0),c+V(0,-.014,0)+n*.001,c+V(0,-.033,0)],[n]*3,np.array((.0045,.0058,.0040)),.0030,"over2",.92+.12*(i%2),w=yoke,line=.4)
    g_=g.cut(wedge(0,lambda y: ed(y)+.03,.7,1.6),.004); p.on(7,g_.cut(Field(lambda q: q[...,1]-1.12,(-1,.8,-1),(1,1.5,1)),.004),.040); return p
def mitts():
    """mittens of thick wool: a round paw, a thumb, a ribbed cuff, a stripe"""
    p=Piece("gloves_mitts")
    for i in(0,1):
        q=SIDE[i]; W=limb(i)["wri"]; o=lambda x,y,z: W+V(q*x*1.10,y*1.08,z*1.12); hw=lambda v,i=i: _hw(v,i)
        f=join([(ell(o(.004,-.070,-.001),(.0255,.066,.0400),0,0,q*.06),.012),(cone(o(0,.03,.002),o(.002,-.030,-.002),.0310,.0300),.02),(cone(o(-.004,-.030,-.030),o(-.011,-.078,-.050),.0165,.0140),.012)],.01).slab(.70,.905,.004)
        p.clay(f,.0072,360,lambda v,n: tone(n)*(1+.04*np.sin(v[:,1]*520)),("accent",),hw); g=cone(W+V(0,.095,.003),W+V(0,.005,0),.0465,.0385).slab(.872,.965,.004); rib=lambda v,n: tone(n)*(1+.09*np.sin(np.arctan2(v[:,0]-W[0],v[:,2]-W[2])*14)); p.clay(g,.0090,150,rib,("white",),hw)
        for y,wd in((.836,.0060),(.822,.0030)): ring(p,f,y,wd,.0028,"white",n=14,o=arm_o(i,y+.03),w=hw)
    p.on(6.5,join([cone(limb(i)["wri"]+V(0,.095,.003),limb(i)["wri"],.0465,.0385).slab(.86,.960,.004) for i in(0,1)],.001)); return p
def pieces(): return [dust(),ruff(),loose(),mitts()]
