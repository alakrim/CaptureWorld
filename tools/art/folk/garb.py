"""The wardrobe: tops, things worn over them, trousers and skirts, shoes, hands. Everything is cut on the same figure, so it all fits together."""
from cloth import *
SIDE=(-1,1)
# ---------------------------------------------------------------- the cut
def crease_arm(p):      # folds in the crook of the arm and above the cuff
    o=0.
    for i,q in enumerate(SIDE):
        L=limb(i); m=smooth(.02,.10,p[...,0]*q-.07); a=ang(p,L["elb"][0],L["elb"][2]); y=p[...,1]
        o=o+m*(.0042*np.exp(-((y-1.098)/.040)**2)*np.sin((y-1.10)*150+np.sin(a)*1.6)+.0036*np.exp(-((y-.925)/.034)**2)*np.sin((y-.92)*165+np.cos(a)*1.4)+.0030*np.exp(-((y-1.27)/.05)**2)*np.sin(a*3+y*40))
    return o
def crease_body(p):     # cloth gathers over the belt and pulls from the shoulders
    a=ang(p); y=p[...,1]; m=smooth(.19,.14,np.abs(p[...,0])); return m*(.0046*np.exp(-((y-1.045)/.034)**2)*np.sin(a*9+np.sin(a*3)*1.2)+.0030*np.exp(-((y-1.16)/.07)**2)*np.sin(np.abs(a)*5-y*46))
def crease_leg(p):
    o=0.
    for i,q in enumerate(SIDE):
        L=limb(i); m=smooth(-.01,.03,p[...,0]*q); a=ang(p,L["knee"][0],L["knee"][2]); y=p[...,1]
        o=o+m*(.0050*np.exp(-((y-.485)/.050)**2)*np.sin((y-.48)*120+np.cos(a)*1.8)+.0046*np.exp(-((y-.27)/.055)**2)*np.sin((y-.27)*135+np.sin(a)*1.5)+.0036*np.exp(-((y-.80)/.05)**2)*np.sin(np.abs(a)*3+y*70))
    return o
def folds_arm(p): return crease_arm(p)+crease_body(p)
JOIN=lambda k: (lambda p: mix(.004,k,smooth(1.17,1.27,p[...,1])))      # sleeves grow out of the shoulder, not out of the ribs
HIP=[(.880,.204,.160,.012),(.930,.198,.152,.010),(.985,.170,.134,.007),(1.030,.150,.121,.005)]
def sleeve(i,end,loose=(.012,.013,.016,.012),puff=0.):
    L=limb(i); q=SIDE[i]; r=lambda k: loose[k]; P=[L["sho"],mix(L["sho"],L["elb"],.5),L["elb"],mix(L["elb"],L["wri"],.55),L["wri"]+V(0,.012,0)]; R=[.0480+r(0)+puff*.4,.0430+r(1)+puff,.0380+r(1),.0365+r(2)+puff*.3,.0285+r(3)]; f=chain(P,R,.018)
    return f.cut(Field(lambda p:p[...,1]-end,(-1,0,-1),(1,end+.05,1)),.004)
def apart(b,end,loose=(.012,.013,.016,.012),puff=0.,gap=.017):
    """below the armpit a body keeps clear of the sleeves that hang beside it, or an arm could not lift away"""
    S=join([sleeve(i,end,loose,puff) for i in(0,1)],.001).grow(gap).within(Field(lambda p:p[...,1]-1.165,(-1,0,-1),(1,1.2,1)),.01); return b.cut(S,.004)
def top_field(end=.900,loose=(.012,.013,.016,.012),hem=.900,ease=.010,puff=0.,folds=1.):
    b=join([(ell((0,1.262,.004),(.152+ease,.146,.112+ease)),.05),(ell((0,1.100,.004),(.120+ease,.125,.094+ease)),.06),(ell((0,.955,.006),(.142+ease,.100,.108+ease)),.05)]+[(cone((q*.030,1.430,.016),(q*.150,1.352,.008),.047+ease*.5,.056+ease*.5),.045) for q in SIDE]+[(cone((0,1.36,.018),(0,1.452,.014),.066,.0595),.022)],.05)
    b=b.slab(hem,1.452,.006)
    if end is not None: b=join([apart(b,end,loose,puff)]+[(sleeve(i,end,loose,puff),JOIN(.030)) for i in(0,1)])
    return b.grow(lambda p:(crease_arm(p)+crease_body(p))*folds)
TOP=top_field(); TRUNK=top_field(None)
arm_o=lambda i,y: (np.interp(y,(.880,1.10,1.345),[limb(i)[k][0] for k in("wri","elb","sho")]),np.interp(y,(.880,1.10,1.345),[limb(i)[k][2] for k in("wri","elb","sho")]))
def cuffs(p,f,y,width,thick,dye,k=1.,**kw):
    for i in(0,1): ring(p,f,y,width,thick,dye,k,n=14,o=arm_o(i,y),w=only(f"arm{i}",f"hand{i}"),**kw)
def neck_open(depth=.085,wide=.050,round_=False):
    """where the skin shows at the throat: 1 inside"""
    y0=1.448
    def g(v): t=np.clip((y0-v[:,1])/depth,0,1.2); h=wide*np.sqrt(np.clip(1-t*t,0,1)) if round_ else wide*np.clip(1-t,0,1)**.8; return smooth(.003,-.003,np.abs(v[:,0])-h)*(v[:,2]<.01)*(v[:,1]>y0-depth-.004)
    return g
def neck_edge(p,f,depth,wide,width,thick,dye,round_=False,k=1.,back=True):
    t=np.linspace(0,1,8); x=wide*(np.sqrt(1-t*t) if round_ else (1-t)**.8); y=1.448-depth*t; L=[(xx,yy) for xx,yy in zip(x,y)]; R=[(-xx,yy) for xx,yy in L[:-1]][::-1]; Q=L+R[0:] if False else L[:-1]+[(0,1.448-depth)]+[(-xx,yy) for xx,yy in L[:-1]][::-1]
    P=[f.surf(V(xx,yy,.0),V(0,0,-1),.3) for xx,yy in Q]; strip(p,P,f.grad(np.array(P)),width,thick,dye,k,w=trunk)
    if back: ring(p,f,1.444,width,thick,dye,k,n=14,o=(0,.014),a0=wide/.062+.05,a1=TAU-wide/.062-.05,w=trunk)
def cross(p,f,w):
    """a wrapped front: one side laid over the other, down to the belt"""
    path(p,f,[(2.2,1.442),(1.0,1.436),(.38,1.36),(.03,1.275)],w,.0052,"top2",.94,n=9,o=(0,.010),w=trunk); path(p,f,[(-2.2,1.442),(-1.0,1.436),(-.38,1.36),(.02,1.260),(.42,1.14),(.78,1.03)],w,.0062,"top2",n=16,o=(0,.010),lift=.003,w=trunk)
def collar(p,f,h=.034,flare=.012,dye="top",gap=.5,k=1.04,y=1.436,thick=.0055):
    """a standing collar, open at the throat by `gap`"""
    A=np.linspace(gap,TAU-gap,16); n=len(A); P=[];N=[];K=[]
    for j,(dy,dr) in enumerate(((0,.004),(h,.004+flare),(h+.002,-.003+flare),(0,-.004))):
        for a in A: b=out(f,a,y,(0,.014)); d=V(np.sin(a),0,-np.cos(a)); P.append(b+d*dr+V(0,dy*(1-.25*np.exp(-((a-np.pi)/2.2)**8*0)),0)); N.append(d*(1 if j<2 else -1)+V(0,.5 if j in(1,2) else 0,0)); K.append((.90,1.05,.85,.60)[j]*k)
    F=[]
    for j in range(3):
        for i in range(n-1): a,b=j*n+i,(j+1)*n+i; F+=[(a,b,a+1),(a+1,b,b+1)]
    for e in(0,n-1): F+=[(e,n+e,2*n+e),(e,2*n+e,3*n+e)]
    P=np.array(P);N=np.array(N);F=np.array(F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,N[F].sum(1))<0; F[bad]=F[bad][:,::-1]; p.add(P,F,N,K,(dye,),trunk(P),line=.8); return p
def lapels(p,f,dye,w0=.036,top=1.440,low=1.345,k=1.05,spread=.36):
    """a turned-down collar with points"""
    A=np.linspace(np.pi,.30,9)
    for q in SIDE: P=[];W=[]; [ (P.append(out(f,q*a,top-.016*smooth(1.6,.3,a),(0,.014),.0165)),W.append(w0*(.62+.38*smooth(np.pi,.9,a)))) for a in A]; P=np.array(P)-V(0,.010,0); N=norm(f.grad(P)+V(0,.45,0)); P=P+f.grad(P)*np.maximum(0,.0165-f(P))[:,None]; W=np.array(W); W[-1]*=.35; strip(p,P,N,W*.62,.0062,dye,k,w=trunk,keep=5.)
def lace(p,f,y0,y1,wide,n=3,dye="leather"):
    for i in range(n):
        ya,yb=np.linspace(y0,y1,n+1)[i:i+2]; g=np.linspace(wide,wide*.45,n+1)
        for q in SIDE: a,b=V(q*g[i],ya,0),V(-q*g[i+1],yb,0); P=[f.surf(V(*mix(a,b,t)),V(0,0,-1),.3)+V(0,0,-.004) for t in np.linspace(0,1,4)]; strip(p,P,[(0,0,-1)]*4,.0022,.0024,dye,1.15,w=trunk,line=.3)
def buttons(p,f,ys,x=0.,r=.0085,dye="metal",k=1.):
    for y in ys: c=f.surf(V(x,y,0),V(0,0,-1),.3); knob(p,c,f.grad(c[None])[0],r,dye,k,w=trunk)
def pocket(p,f,a,y,wd,ht,dye,k=1.,flap=True,w=None,thick=.006,knobd="metal"):
    P=[out(f,a,y+h,(0,0),0.) for h in np.linspace(ht,-ht,4)]; strip(p,P,f.grad(np.array(P)),wd,thick,dye,k*.96,w=w or trunk,line=.7)
    if flap: P=[out(f,a,y+h,(0,0),thick*.8) for h in(ht*1.05,ht*.62,ht*.30)]; strip(p,P,f.grad(np.array(P)),np.array((1.06,1.08,.94))*wd,.0045,dye,k*1.10,w=w or trunk,line=.6); c=out(f,a,y+ht*.44,(0,0),thick*.8+.004); knob(p,c,f.grad(c[None])[0],.0058,knobd,w=w or trunk)

def tops():
    S=[]
    def new(n): p=Piece("top_"+n); S.append(p); return p
    def cloth(p,f,tris,open_=None,dye="top",cell=.0092,w=None,stripe=None):
        if w is None: f=f.grow(lambda q: (-.0165 if p.name=="top_jumper" else -.0115)*smooth(1.035,.990,q[...,1])*smooth(.19,.15,np.abs(q[...,0])))
        def k(v,n):
            t=tone(n,folds_arm,v); s=open_(v) if open_ else np.zeros(len(v)); b=stripe(v) if stripe else np.zeros(len(v)); return np.c_[t*(1-s)*(1-b),t*b*(1-s),s]
        p.clay(f,cell,tris,k,(dye,"top2","skin"),w); p.on(1 if w is None else 3,f)
    # a linen shirt, open and laced at the throat
    p=new("shirt"); cloth(p,TOP,2100,neck_open()); neck_edge(p,TOP,.085,.050,.0085,.0045,"top2",back=False); lace(p,TOP,1.425,1.375,.030); lapels(p,TOP,"top",.040); cuffs(p,TOP,.905,.0165,.0060,"top2")
    # sleeves rolled above the elbow
    p=new("rolled"); f=top_field(1.120,(.012,.014,.0,.0)); cloth(p,f,1800,neck_open(.070,.046)); neck_edge(p,f,.070,.046,.0085,.0045,"top2",back=False); lapels(p,f,"top",.036); cuffs(p,f,1.132,.0175,.0085,"top",1.08); cuffs(p,f,1.152,.0100,.0050,"top",.95)
    # short sleeves with a border, round neck
    p=new("short"); f=top_field(1.205,(.012,.018,.0,.0)); cloth(p,f,1500,neck_open(.050,.054,True)); neck_edge(p,f,.050,.054,.0080,.0045,"top2",True); cuffs(p,f,1.214,.0085,.0050,"top2")
    # no sleeves
    p=new("sleeveless"); f=top_field(None); cloth(p,f,1100,neck_open(.060,.052,True)); neck_edge(p,f,.060,.052,.0080,.0045,"top2",True)
    for i in(0,1): c=limb(i)["sho"]; P=[]; q=SIDE[i]; A=np.linspace(0,TAU,16,endpoint=False); P=np.array([V(q*.158,1.338,.004)+V(q*.020*np.cos(a),.066*np.cos(a),.066*np.sin(a)) for a in A]); strip(p,P,[norm(V(q*.9,.5*np.cos(a),.6*np.sin(a))) for a in A],.0090,.0050,"top2",1.,True,w=only("chest",f"coll{i}",f"arm{i}"))
    # a full shirt: wide sleeves gathered into long cuffs
    p=new("puffed"); f=top_field(.935,(.014,.020,.030,.028),puff=.012); cloth(p,f,2300,neck_open(.100,.044)); neck_edge(p,f,.100,.044,.0090,.0045,"top2",back=False); collar(p,f,.030,.010,"top",.62)
    for i in(0,1): L=limb(i); c=cone(L["wri"]+V(0,.075,.003),L["wri"]+V(0,.006,0),.0400,.0345).slab(.888,.945); p.clay(c,.009,150,lambda v,n:tone(n),("top2",),only(f"arm{i}b",f"hand{i}")); 
    # a roll-neck jumper with a knitted border
    p=new("jumper"); f=top_field(.905,(.016,.018,.022,.018),ease=.014,folds=1.1); cloth(p,f,2000,None,stripe=lambda v: .75*(np.abs(v[:,1]-1.262)<.040)*smooth(.0,.6,np.sin(ang(v)*14)*np.sin((v[:,1]-1.262)*78+1.57))*(np.abs(v[:,0])<.175)); 
    for dy,r in((0,.0),(.014,.002)): ring(p,TOP,1.440+dy,.0105,.0110,"top",1.06+dy*4,n=16,o=(0,.014),w=trunk,lift=r-.002) if dy==0 else ring(p,TOP,1.440,.0110,.0115,"top",1.10,n=16,o=(0,.014),w=trunk,lift=.004)
    cuffs(p,f,.914,.0170,.0070,"top",1.06);
    # a tunic to the thigh, bordered, worn with a belt
    p=new("tunic"); f=join([(top_field(.905,(.012,.015,.022,.024)),.01),(apart(tube([(.700,.212,.166,.010),(.80,.206,.160,.011),(.90,.203,.156,.011),(.985,.168,.132,.007),(1.04,.134,.108,.004)],pleats(7,.10,1.0,.72)),.905,(.012,.015,.022,.024)),.012)]); cloth(p,f,2500,neck_open(.105,.042),w=hang); neck_edge(p,f,.105,.042,.0110,.0048,"top2",back=False); ring(p,TOP,1.440,.0120,.0060,"top2",n=16,o=(0,.014),a0=.62,a1=TAU-.62,w=trunk); cuffs(p,f,.916,.0130,.0055,"top2"); ring(p,f,.714,.0135,.0048,"top2",n=36,w=hang,o=(0,.012))
    # a long wrapped robe with wide sleeves
    p=new("robe"); f=join([(top_field(.955,(.018,.024,.042,.056),ease=.013),.01),(apart(tube([(.075,.212,.200,.022),(.30,.196,.180,.016),(.60,.200,.168,.011),(.90,.200,.154,.010),(1.00,.158,.126,.006),(1.05,.133,.108,.004)],pleats(8,.10,.95,.20)),.955,(.018,.024,.042,.056),gap=.028),.014)]); cloth(p,f,2700,neck_open(.120,.040),w=hang); cuffs(p,f,.966,.0140,.0060,"top2")
    cross(p,f,.0150)
    ring(p,f,.090,.0145,.0050,"top2",n=34,w=hang)
    # a dress with a full skirt
    p=new("dress"); f=join([(top_field(1.190,(.014,.024,.0,.0),puff=.008),.01),(tube([(.330,.252,.232,.018),(.50,.226,.204,.014),(.72,.190,.166,.010),(.90,.158,.132,.006),(.99,.128,.103,.005),(1.05,.124,.100,.004)],pleats(11,.085,.98,.36)),.010)]); cloth(p,f,2700,neck_open(.062,.060,True),w=hang); neck_edge(p,f,.062,.060,.0100,.0050,"top2",True); cuffs(p,f,1.200,.0100,.0055,"top2"); ring(p,f,.352,.0160,.0050,"top2",n=44,w=hang); ring(p,f,.392,.0045,.0040,"top2",n=44,w=hang)
    # a wrapped jacket with a broad crossed front, sleeves to the elbow
    p=new("wrap"); f=join([(top_field(1.075,(.014,.020,.024,.0)),.01),(apart(tube([(.830,.212,.166,.012),(.93,.200,.154,.010),(1.02,.146,.118,.005),(1.05,.134,.108,.004)],pleats(6,.05,1.0,.85)),1.075,(.014,.020,.024,.0)),.010)]); cloth(p,f,2100,neck_open(.110,.044),w=hang)
    cross(p,f,.0165)
    cuffs(p,f,1.088,.0140,.0060,"top2")
    # banded cloth round the chest for the heat, broad over one shoulder
    p=new("drape"); f=top_field(None); c=f.cut(Field(lambda q: (q[...,1]-1.19)-(q[...,0]+.02)*.95-.0,(-.3,1.0,-.3),(.3,1.6,.3)),.006); 
    def kd(v,n): return np.c_[tone(n)*(1+.05*np.sin((v[:,1]*.72-v[:,0]*.7)*150)),0*n[:,0]]
    p.clay(f.grow(-.006),.0095,900,lambda v,n: np.c_[.98*tone(n),.05*(1-n[:,1]**2)],("skin","blood")); p.clay(c.grow(.004),.0095,900,kd,("top","top2"),trunk); 
    return S

def apron_w(p): return hang(p,.88,.75)      # an apron lies on the thighs: it goes with them further than a skirt does
def overs():
    S=[]
    def new(n): p=Piece(("wrap_" if n in("shawl","poncho","cape") else "" if n=="scarf" else "over_")+n); S.append(p); return p
    T=TOP.grow(.0045); B_=top_field(None,ease=.024).join(tube([(y,a+.004,b+.004,c) for y,a,b,c in HIP]),.012)
    def cloth(p,f,tris,dye="over",w=None,cell=.0098,k=None,cut=None): p.clay(f,cell,tris,k or (lambda v,n:tone(n,folds_arm,v)),(dye,),w or trunk,cut)
    # a vest: open in front, bordered, with a pocket
    edge=lambda y: .11+.30*smooth(1.20,1.44,y)+.10*smooth(1.02,.88,y); SL=join([sleeve(i,1.02,(.012,.013,.016,.012),0.) for i in(0,1)],.001).grow(.0135); VB=TOP.grow(.0105).join(tube([(y,a+.006,b+.006,c) for y,a,b,c in HIP]),.012)
    seam=lambda q: (.146-np.abs(q[...,0]))-.25*(q[...,1]-1.35); HOLE=lambda q: np.minimum(SL(q),seam(q)); arm_cut=lambda f: f.cut(Field(HOLE,(-1,.9,-1),(1,1.5,1)),.003)      # the armhole runs straight over the shoulder
    p=new("vest"); body=arm_cut(VB).slab(.900,1.446,.006); wg=wedge(0,edge,.7,1.6); f=body.cut(wg,.004); cloth(p,body,1600,cut=wg,w=armhole); ys=np.linspace(1.425,.912,12)
    for q in SIDE: path(p,body,[(q*float(edge(np.array(y))),y) for y in ys],.0085,.0050,"over2",n=14,w=trunk)
    ring(p,body,.910,.0090,.0048,"over2",n=26,a0=.24,a1=TAU-.24,w=trunk); ring(p,body,1.438,.0085,.0050,"over2",n=14,o=(0,.014),a0=.62,a1=TAU-.62,w=armhole); pocket(p,body,.66,1.075,.026,.022,"over"); p.on(5,f)
    p.clay(Field(lambda q: np.maximum(np.hypot(VB(q)-.001,HOLE(q))-.0064,np.maximum(1.16-q[...,1],.075-np.abs(q[...,0]))),(-.32,1.14,-.2),(.32,1.47,.2)),.0062,700,lambda v,n: tone(n),("over2",),armhole)      # a border where the arm comes out
    # a laced bodice
    p=new("bodice"); body=B_.slab(.955,1.265,.006); cloth(p,body,900); ring(p,body,1.258,.0080,.0050,"over2",n=26,tilt=.012,w=trunk); ring(p,body,.962,.0080,.0050,"over2",n=26,w=trunk)
    for q in SIDE: path(p,body,[(q*.13,1.240),(q*.13,.975)],.0060,.0045,"over2",n=6,w=trunk); path(p,TOP.grow(.004),[(q*.62,1.255),(q*.72,1.36),(q*1.3,1.425),(q*2.2,1.40),(q*2.65,1.26)],.0135,.0060,"over",n=12,o=(0,.01),w=yoke)
    for i,y in enumerate(np.linspace(1.225,.995,5)): path(p,body,[(-.12,y),(.12,y-.028)],.0026,.0030,"leather",1.15,n=3,lift=.003,w=trunk,line=.3); path(p,body,[(.12,y),(-.12,y-.028)],.0026,.0030,"leather",1.05,n=3,lift=.003,w=trunk,line=.3)
    p.on(5,body)
    # an apron from chest to knee, and one that falls over a wide skirt
    AP=lambda e: tube([(.470,.228+e*1.5,.222+e*1.5,.004),(.60,.216+e*1.2,.204+e*1.2,.004),(.80,.206+e*.3,.176+e*.3,.004),(.93,.200,.158,.004),(1.02,.150,.126,.003),(1.12,.146,.127,.002),(1.26,.176,.141,.002)],pleats(5,.05,.98,.50)).join(TRUNK.grow(.014).slab(.99,1.30,.004),.004)
    def panel(p,g,wd,y0,y1,dye,k,thick=.008,na=11):
        ys=np.unique(np.r_[y0,[y for y in(.54,.62,.71,.80,.88,.94,.98,1.01,1.05,1.12,1.19) if y0+.03<y<y1-.03],y1]); G=[]
        for y in ys:
            a=float(wd(np.array(y))); P=np.array([out(g,t*a,min(max(y,.480),1.250)) for t in np.linspace(-1,1,na)])
            for _ in range(2): P=P-g.grad(P)*g(P)[:,None]
            P[:,1]=y
            G.append(P)
        G=np.array(G); board(p,G,-norm(g.grad(G.reshape(-1,3))*V(1,.3,1)).reshape(G.shape)*thick,dye,k,apron_w)
    for nm,e in(("apron",0.),("apron_wide",.019)):
        p=new(nm); g=AP(e); wd=lambda y: np.interp(y,(.47,.96,1.00,1.26),(1.18,1.05,.62,.50)); panel(p,g,wd,.47,1.262,"over",lambda v,n:tone(n))
        ring(p,g,1.000,.0125,.0065,"over2",n=26,w=trunk); rim(p,g,wd,.472,1.255,"over"); p.on(5,g.within(wedge(0,wd,.93,1.262),.003))
        for q in SIDE: path(p,TOP.grow(.008),[(q*.42,1.250),(q*.55,1.36),(q*1.25,1.432),(q*2.35,1.40),(q*2.9,1.22),(q*3.05,1.01)],.0100,.0055,"over2",n=15,o=(0,.01),w=yoke)
        pocket(p,g,0.,.80,.060,.040,"over",1.02,False,apron_w); path(p,g,[(-.40,.838),(.40,.838)],.0070,.0070,"over2",n=6,w=apron_w)
    g=AP(0.)
    # a smith's leather apron
    p=new("forge"); wf=lambda y: np.interp(y,(.47,.96,1.02,1.27),(1.30,1.25,.92,.74)); panel(p,g,wf,.51,1.276,"leather",lambda v,n:tone(n)*(1+.05*np.sin(v[:,0]*60+v[:,1]*37)),.009,13); wf=lambda y: np.interp(y,(.47,.96,1.02,1.27),(1.30,1.25,.92,.74)); rim(p,g,wf,.512,1.276,"leather",.80); p.on(5,g.within(wedge(0,wf,.93,1.285),.003)); ring(p,g,1.000,.0170,.0075,"leather",.78,n=26,w=trunk); c=out(g,0,1.0); buckle(p,c+V(0,0,-.010),(0,0,-1),(0,1,0),.0200,.0190,w=trunk)
    for q in SIDE:
        path(p,TOP.grow(.008),[(q*.55,1.270),(q*.66,1.36),(q*1.25,1.432),(q*2.35,1.40),(q*2.9,1.22),(q*3.05,1.01)],.0125,.0060,"leather",.80,n=15,o=(0,.01),w=yoke); c=out(g,q*.52,1.258); knob(p,c,g.grad(c[None])[0],.0100,"metal",w=trunk)
    pocket(p,g,.55,.76,.034,.044,"leather",.88,True,apron_w); pocket(p,g,-.55,.76,.034,.044,"leather",.88,True,apron_w)
    # a short jacket, open, with a turned collar and long sleeves
    solid=lambda g_,ed,y: g_.cut(wedge(0,ed,0,1.6),.004).slab(y,1.5)
    def coat(low,wide,rip,tris,gap,name,sleeve_=.905,close=None):
        p=new(name); sl=top_field(sleeve_,(.022,.023,.027,.024),ease=.021,hem=.94); rows=[(low,*wide)]+[r for r in((.55,.230,.198,.014),(.75,.218,.178,.013),(.88,.212,.168,.012),(.97,.186,.146,.008),(1.03,.160,.130,.005)) if r[0]>low+.03]; sk=apart(tube(rows,rip),sleeve_,(.022,.023,.027,.024),gap=.026); g_=join([(sl,.01),(sk,.012)]); f=g_
        if low<.86: f=f.cut(tube([(low-.05,wide[0]-.018,wide[1]-.018,wide[2])]+[(r[0],r[1]-.018,r[2]-.018,r[3]) for r in rows[1:]],rip).slab(low-.1,.90),.004)
        ed=(lambda y: gap+.34*smooth(1.16,1.43,y)+.30*smooth(.98,low,y)) if close is None else (lambda y: np.where(y>close[1],.01+.55*smooth(close[1],1.44,y),np.where(y<close[0],.01+.42*smooth(close[0],low,y),.004))); wg=wedge(0,ed,low-.1,1.6); cloth(p,f,tris,w=hang,cut=wg)
        for q in SIDE: path(p,g_,[(q*(float(ed(np.array(y)))+.02),y) for y in np.linspace(1.425,low+.012,14)],.0095,.0052,"over2",n=18,w=hang)
        a=float(ed(np.array(low+.01)))+.05; ring(p,sk,low+.013,.0110,.0050,"over2",n=30,a0=a,a1=TAU-a,w=hang); cuffs(p,sl,sleeve_+.014,.0170,.0075,"over2"); p.on(6,solid(g_,ed,.885),.030); return p,g_
    p,g_=coat(.885,(.212,.168,.012),None,2200,.24,"jacket"); lapels(p,g_,"over2",.044)
    for q in SIDE: pocket(p,g_,q*.72,1.02,.028,.026,"over",1.02)
    # a long coat
    p,g_=coat(.420,(.250,.216,.016),pleats(5,.06,.90,.45,1.),2900,.22,"coat"); collar(p,g_,.044,.016,"over2",.72,thick=.007)
    for q in SIDE: pocket(p,g_,q*.80,.80,.036,.032,"over",1.02,True,hang)
    # a buttoned coat for the cold, edged with fur
    p,g_=coat(.560,(.232,.200,.014),pleats(5,.05,.92,.60),2700,.22,"furcoat",close=(.80,1.30)); fur(p,[out(g_,a,1.440,(0,.014),.010) for a in np.linspace(0,TAU,15,endpoint=False)],.026,"accent",trunk)
    fur(p,[out(g_,a,.575,lift=.002) for a in np.linspace(.30,TAU-.30,26)],.021,"accent",hang,False); [fur(p,[out(g_,a,.918,arm_o(i,.918),.002) for a in np.linspace(0,TAU,9,endpoint=False)],.017,"accent",only(f"arm{i}b",f"hand{i}")) for i in(0,1)]; buttons(p,g_,(1.27,1.19,1.11,1.03,.95),0.026,.0105)
    # a shawl over the shoulders, crossed and pinned
    sh=lambda low,wx,wz,rip: join([(tube([(low,wx,wz,.006),(1.27,wx*.99,wz*.98,.006),(1.35,.262,.144,.008),(1.398,.196,.114,.012),(1.424,.128,.098,.014),(1.440,.082,.082,.014)],rip),.01)])
    p=new("shawl"); t=np.pi; g=sh(1.150,.284,.180,pleats(9,.05,1.36,1.18)); sl=lambda q: 1.262-.105*smooth(.2,2.9,np.abs(ang(q))); f=g.cut(Field(lambda q: q[...,1]-sl(q),(-1,1.0,-1),(1,1.4,1)),.004).cut(tube([(1.0,.264,.160,.006),(1.27,.262,.156,.006),(1.33,.245,.126,.010)]),.004); cloth(p,f,1400,w=yoke)
    ring(p,g,1.440,.0120,.0085,"over2",n=16,o=(0,.014),w=trunk); c=out(g,0,1.335); knob(p,c,(0,.1,-1),.0170,"metal",w=trunk); 
    for d,wd in((.010,.0100),(.034,.0045)): A=np.linspace(0,TAU,36,endpoint=False); P=np.array([out(g,a,float(sl(V(np.sin(a),0,-np.cos(a))))+d) for a in A]); strip(p,P,g.grad(P),wd,.0050,"over2",1.,True,yoke)
    p.on(7,g.cut(Field(lambda q: q[...,1]-sl(q)-.02,(-1,1.0,-1),(1,1.4,1)),.004),.040)
    # a poncho, pointed in front and behind
    p=new("poncho"); g=tube([(.840,.330,.205,.006),(1.05,.318,.196,.006),(1.25,.296,.182,.006),(1.35,.266,.146,.008),(1.398,.198,.116,.012),(1.424,.130,.100,.014),(1.440,.084,.084,.014)],pleats(7,.05,1.36,.95)); lowline=lambda q: .905+.150*np.abs(np.sin(ang(q)))**1.4; f=g.cut(Field(lambda q: q[...,1]-lowline(q),(-1,.8,-1),(1,1.1,1)),.004).cut(tube([(.80,.312,.188,.006),(1.05,.300,.179,.006),(1.25,.276,.163,.006),(1.33,.248,.128,.010)],pleats(7,.05,1.36,.95)),.004); 
    p.clay(f,.0100,1800,lambda v,n:tone(n),("over",),yoke); p.on(7,g.cut(Field(lambda q: q[...,1]-lowline(q)-.05,(-1,.8,-1),(1,1.15,1)),.004),.040)
    for d,wd in((.016,.0120),(.052,.0060),(.072,.0060)): A=np.linspace(0,TAU,40,endpoint=False); P=np.array([out(g,a,.905+.150*abs(np.sin(a))**1.4+d) for a in A]); strip(p,P,g.grad(P),wd,.0048,"over2",1.,True,yoke)
    ring(p,g,1.440,.0130,.0095,"over2",n=16,o=(0,.014),w=trunk)
    # a cape down the back, clasped in front
    p=new("cape"); g=tube([(.300,.300,.236,.036),(.60,.268,.206,.026),(.95,.236,.176,.016),(1.20,.256,.170,.010),(1.33,.252,.146,.009),(1.394,.194,.116,.012),(1.424,.128,.102,.014),(1.442,.084,.084,.014)],pleats(9,.075,1.30,.45)); ed=lambda y: np.interp(y,(.30,.90,1.20,1.36,1.44),(2.00,1.86,1.45,.70,.35))
    ys=np.array((.300,.42,.54,.66,.78,.90,1.02,1.11,1.19,1.26,1.31,1.345,1.375,1.400,1.420,1.440)); G=[]
    for y in ys:      # cut clean from one front edge round the back to the other
        P=np.array([out(g,a,min(max(y,.307),1.437)) for a in np.linspace(float(ed(y)),TAU-float(ed(y)),31)])
        for _ in range(2): P=P-g.grad(P)*g(P)[:,None]
        P[:,1]=y; G.append(P)
    G=np.array(G); board(p,G,-norm(g.grad(G.reshape(-1,3))*V(1,.3,1)).reshape(G.shape)*.009,"over",lambda v,n:tone(n),cape_w,inner=.3)
    [u.__setitem__((slice(None),1),smooth(1.15,.35,v[:,1])*.5) for u,v in zip(p.uv,p.v)]; p.on(7,g.cut(wedge(0,ed,.2,1.6),.004).slab(1.26,1.5),.040); ring(p,g,.308,.0130,.0070,"over2",n=30,a0=2.03,a1=TAU-2.03,w=cape_w,flut=.5)
    for q in SIDE: path(p,g,[(q*(float(ed(np.array(y)))+.03),y) for y in np.linspace(1.43,.316,14)],.0105,.0052,"over2",n=16,w=cape_w)
    ring(p,g,1.440,.0145,.0085,"over2",n=16,o=(0,.014),a0=.42,a1=TAU-.42,w=trunk); path(p,TOP.grow(.010),[(-.55,1.405),(0,1.380),(.55,1.405)],.0070,.0060,"over2",n=8,w=trunk); [knob(p,out(g,q*.62,1.402),(q*.5,.2,-1),.0155,"metal",w=trunk) for q in SIDE]
    # two long bands from the neck to the knee, as healers wear them
    p=new("stole"); g=join([(top_field(None,ease=.022),.01),(tube([(.36,.216,.192,.018),(.60,.212,.180,.013),(.90,.212,.166,.012),(1.00,.170,.138,.008),(1.05,.148,.122,.006)]),.014)])
    for q in SIDE:
        path(p,g,[(q*2.6,1.436),(q*1.2,1.428),(q*.62,1.35),(q*.46,1.20),(q*.44,1.02),(q*.40,.80),(q*.40,.44)],np.interp(np.linspace(0,1,22),(0,.3,1),(.024,.032,.036)),.0060,"over",n=22,o=(0,.010),w=hang)
        for y,h in((.475,.010),(.505,.004)): P=[out(g,q*.40+x,y,lift=.004) for x in(-.18,0,.18)]; strip(p,P,g.grad(np.array(P)),h,.0042,"over2",w=hang)
        c=out(g,q*.42,.60,lift=.006); knob(p,c,g.grad(c[None])[0],.0150,"over2",1.,.35,8,w=hang)
    p.on(5)
    # a scarf wound round the neck
    p=new("scarf"); scarf(p)
    return S
def armhole(p):
    """a vest goes with the shirt under it where the two meet at the shoulder, or a broad shoulder pushes through"""
    k=smooth(1.16,1.27,p[:,1])[:,None]; return trunk(p)*(1-k)+FIG.weights(p)*k
def cape_w(v):
    w=FIG.weights(v,.03,("chest","spine","coll","neck")); t=smooth(1.15,.70,v[:,1])[:,None]; h=np.zeros_like(w); s=smooth(-.09,.09,v[:,0]); h[:,IX["root"]]=.80; h[:,IX["leg0u"]]=.20*(1-s); h[:,IX["leg1u"]]=.20*s; return w*(1-t)+h*t
def rim(p,g,wd,y0,y1,dye,k=1.04):
    """a hem round the free edge of an apron"""
    ys=np.linspace(y1,y0,12); a=float(wd(np.array(y0))); pts=[(-float(wd(np.array(y))),y) for y in ys]+[(x,y0) for x in np.linspace(-a,a,9)[1:-1]]+[(float(wd(np.array(y))),y) for y in ys[::-1]]
    P=np.array([out(g,a,y) for a,y in pts]); strip(p,P,g.grad(P),.0070,.0045,dye,k,w=apron_w); path(p,g,[(-float(wd(np.array(y1))),y1),(float(wd(np.array(y1))),y1)],.0085,.0050,dye,k,n=8,w=trunk)
def scarf(p,dye="accent"):
    for turn,(y,r,off) in enumerate(((1.435,.030,.010),(1.468,.025,.004))):
        A=np.linspace(0,TAU,16,endpoint=False); P=np.array([V(np.sin(a)*(.078+off),y-.020*np.cos(a)+.006*np.sin(a*2+turn*2),-np.cos(a)*(.082+off)+.010) for a in A]); N=[norm(V(np.sin(a),.15,-np.cos(a))) for a in A]; strip(p,P,N,r,.020,dye,1.0+.06*turn,True,trunk,sec=((-1.,-.6),(-.8,.45),(-.25,.95),(.35,.9),(.85,.4),(1.,-.6)))
    P=np.array([out(TOP,a,y,lift=l) for a,y,l in((.34,1.430,.030),(.36,1.385,.024),(.34,1.30,.016),(.33,1.21,.014),(.32,1.12,.012))]); strip(p,P,TOP.grad(P),np.array((.022,.026,.031,.034,.036)),.0085,dye,.96,w=trunk); strip(p,P[-1:]+np.array([[0,.012,-.004],[0,.002,-.004]]),TOP.grad(P[-2:]),.037,.0070,dye,.80,w=trunk); p.on(7.2)
def fur(p,P,r,dye,w,closed=True):
    """a soft roll of fur: tufts one behind the other"""
    P=np.asarray(P,float); m=len(P); c=P.mean(0); Q=np.concatenate([P,P[:1]]) if closed else P; f=chain(Q,[r*(.94+.10*(i%2)) for i in range(len(Q))],.012); L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
    tuft=lambda q: np.sin(q[...,0]*120+np.sin(q[...,1]*150)*1.6)*np.sin(q[...,2]*125+q[...,1]*110+np.sin(q[...,0]*90)); p.clay(f.grow(lambda q: .0035*tuft(q)),max(.0085,r*.42),int(160+L*430),lambda v,n: .95+.10*np.clip(n[:,1],-1,1)+.09*tuft(v),(dye,),w)

def waists():
    """belts and sashes, and what hangs from them; each in a size for shirts and one for wide clothes"""
    S=[]
    for size,g,y in(("",TRUNK.grow(.002),1.005),("_wide",join([(TRUNK,.01),(tube([(.94,.190,.146,.008),(1.00,.160,.128,.006),(1.05,.140,.113,.004)]),.01)]).grow(.004),1.008),("_over",tube([(.94,.202,.162,.008),(1.00,.179,.145,.006),(1.05,.164,.137,.004)]).grow(.004),1.000)):
        p=Piece("belt"+size); ring(p,g,y,.0205,.0085,"leather",n=26,tilt=.006,w=trunk); c=out(g,0,y-.006,lift=.009); buckle(p,c,(0,0,-1),(0,1,0),.0250,.0220,w=trunk); path(p,g,[(.10,y-.006),(.42,y-.008)],.0125,.0050,"leather",1.12,n=4,lift=.008,w=trunk); S.append(p)
        p=Piece("sash"+size); [ring(p,g,y+d,.0220,.0105,"accent",k,n=26,wave=.004*s,tilt=.004*s,w=trunk) for d,k,s in((.016,1.04,1),(-.014,.95,-1))]; c=out(g,.70,y,lift=.010); knob(p,c,g.grad(c[None])[0],.0240,"accent",1.02,.8,10,w=trunk)
        for a,L,k in((.62,.200,1.),(.80,.155,.92)): P=np.array([c+V(0,-.010,0)]+[out(g,a,max(y-L*t,.905),lift=.012)*V(1,0,1)+V(0,y-L*t,0) for t in(.35,.7,1.)]); strip(p,P,g.grad(P)*V(1,0,1),np.array((.013,.021,.026,.029)),.0060,"accent",k,w=hang)
        S.append(p)
    g=TRUNK.join(tube(HIP),.012).grow(.002); p=Piece("pouches")
    for a,sz in((1.02,1.),(-1.25,1.18),(-1.78,.9)):
        c=out(g,a,.965,lift=.018); n=norm(V(c[0],0,c[2])); yaw=np.arctan2(-n[0],-n[2]); f=box(c,(.032*sz,.036*sz,.022*sz),.014,yaw); p.clay(f,.0095,110,lambda v,n_: (.92+.10*n_[:,1]),("leather",),trunk); P=[c+n*o+V(0,h*sz,0) for o,h in((-.010,.040),(.012*sz,.041),(.0255*sz,.026),(.0265*sz,.002))]; strip(p,P,[V(0,1,0),norm(n+V(0,1,0)),n,n],.0335*sz,.0040,"leather",1.12,w=trunk); knob(p,P[-1]+V(0,.006,0)+n*.003,n,.0068,"metal",w=trunk)
    S.append(p); [q.on(5.5) for q in S]; return S

def legs():
    S=[]
    def pants(ease,end,flare=0.,folds=1.,knee=0.):
        fs=[(ell((0,.955,.006),(.140+ease*.8,.092,.106+ease*.8)),.03)]
        for i,q in enumerate(SIDE): L=limb(i); fs+=[(ell((q*.068,.920,.050),(.068+ease*.5,.074,.060+ease*.5)),.03),(cone(L["hip"],L["knee"],.0900+ease,.0600+ease+knee),.030 if i==0 else .012),(cone(L["knee"],L["calf"],.0600+ease+knee,.0610+ease+flare*.5),.02),(cone(L["calf"],L["ank"],.0610+ease+flare*.5,.0400+ease+flare),.02)]
        f=join(fs,.012); return f.slab(end,1.002,.005).grow(lambda p: crease_leg(p)*folds)
    lw=lambda v: FIG.weights(v,.022,("root","leg","spine")); lt=lambda v,n: tone(n,crease_leg,v)
    for n,b in(("trousers",.010),("patched",.010),("baggy",.030),("breeches",.013)):
        if n in("trousers","baggy"): f=pants(b,.250,0.,1. if n=="trousers" else 1.8,.010 if n=="baggy" else 0.).cut(Field(lambda q:np.maximum(q[...,1]-.340,-(-.0)),(-1,0,-1),(1,.4,1)),.01) if False else pants(b,.300 if n=="trousers" else .330,0.,1. if n=="trousers" else 1.8,.010 if n=="baggy" else 0.); p=Piece("legs_"+n+"_in"); p.clay(f,.0100,1250,lt,("leg",),lw); p.on(2,f.slab(.93,1.1)); S.append(p)
    p=Piece("hose"); f=join([(cone(limb(i)["hip"],limb(i)["knee"],.086,.0560),.02) for i in(0,1)]+[(cone(limb(i)["knee"],limb(i)["calf"],.0555,.0575),.02) for i in(0,1)]+[(cone(limb(i)["calf"],limb(i)["ank"],.0575,.0370),.02) for i in(0,1)],.01).slab(.10,.80); p.clay(f,.0105,620,lambda v,n_:tone(n_),("white",),lw); p.on(1); S.append(p)
    p=Piece("calves"); p.clay(f.slab(.10,.56),.0105,460,lambda v,n_:tone(n_),("skin",),lw); p.on(1); S.append(p)
    for n,f,t in(("trousers",pants(.010,.095),1500),("breeches",pants(.013,.395,.004,1.2,.004),1200),("baggy",pants(.030,.225,.012,1.9,.010),1700),("wide",pants(.016,.060,.034,1.),1600)):
        p=Piece("legs_"+n); p.clay(f,.0100,t,lt,("leg",),lw); p.on(2.8 if n=="wide" else 2,f.slab(.93,1.1) if n!="wide" else f.slab(.05,1.1))
        for i in(0,1):
            L=limb(i); o=(L["calf"][0],L["calf"][2]); w=only(f"leg{i}")
            if n=="breeches": ring(p,f,.408,.0140,.0060,"leg",1.10,n=16,o=o,w=w); c=out(f,SIDE[i]*1.2,.408,o,.006); knob(p,c,f.grad(c[None])[0],.0070,"metal",w=w)
            if n=="baggy": ring(p,f,.240,.0170,.0060,"leg",.92,n=16,o=o,w=w)
            if n=="wide": ring(p,f,.074,.0120,.0050,"accent",n=18,o=(L["ank"][0],L["ank"][2]),w=w)
        S.append(p)
    # trousers patched at the knee
    f=pants(.010,.095); p=Piece("legs_patched"); p.clay(f,.0100,1500,lt,("leg",),lw); p.on(2,f.slab(.93,1.1))
    for i,q in enumerate(SIDE): L=limb(i); P=[out(f,q*.10,y,(L["knee"][0],L["knee"][2])) for y in(.560,.520,.480,.440)]; strip(p,P,f.grad(np.array(P)),np.array((.030,.040,.040,.031)),.0050,"leather",1.02,w=only(f"leg{i}"))
    S.append(p)
    # cloth wound round the shins
    p=Piece("wraps").on(2.5); g=pants(.004,.10,folds=0.)
    for i,q in enumerate(SIDE):
        L=limb(i)
        for j,y in enumerate(np.linspace(.385,.135,7)): ring(p,g,y,.0215,.0058,"accent",1.+.05*(-1)**j,n=14,o=(np.interp(y,(.105,.36),(L["ank"][0],L["calf"][0])),np.interp(y,(.105,.36),(L["ank"][2],L["calf"][2]))),tilt=.007*(-1)**j,w=only(f"leg{i}"))
    S.append(p)
    for n,rows,rip,t in(("skirt",[(.150,.262,.244,.020),(.40,.232,.212,.014),(.70,.194,.168,.010),(.90,.160,.132,.006),(.985,.136,.108,.005),(1.004,.133,.106,.005)],pleats(12,.080,.98,.22),1900),("kilt",[(.520,.216,.192,.012),(.72,.194,.166,.010),(.90,.162,.134,.006),(.985,.138,.110,.005),(1.004,.135,.108,.005)],lambda a,y:.035*smooth(.97,.60,y)*np.sign(np.sin(a*16))*np.abs(np.sin(a*16))**.5,1700)):
        p=Piece("legs_"+n); f=tube(rows,rip); p.clay(f,.0104,t,lambda v,n_:tone(n_)*(1+np.clip((np.hypot(v[:,0]/np.interp(v[:,1],[r[0] for r in rows],[r[1] for r in rows]),(v[:,2]-.012)/np.interp(v[:,1],[r[0] for r in rows],[r[2] for r in rows]))-1)*1.9,-.17,.09)),("leg",),hang); y0=rows[0][0]; p.on(2.6,f.slab(y0+.05,1.1))      # the legs are left out down to the hem, or a bent knee comes through; ring(p,f,y0+.020,.0160,.0050,"accent",n=46,w=hang)
        if n=="skirt": ring(p,f,y0+.062,.0050,.0042,"accent",n=46,w=hang)
        S.append(p)
    return S

def foot(i,ease=.0):
    """a shoe's shape: heel, arch, a rounded toe a little turned out"""
    q=SIDE[i]; e=ease; return join([(ell((q*.112,.046,.022),(.040+e,.044+e,.046+e)),.02),(ell((q*.114,.044,-.045),(.043+e,.036+e,.070+e)),.03),(ell((q*.118,.038,-.108),(.0465+e,.034+e,.056+e)),.03),(cone((q*.112,.060,.010),(q*.112,.120,.012),.043+e,.041+e),.03)])
def foot_w(i): return lambda v: _fw(v,i)
def _fw(v,i):
    w=np.zeros((len(v),len(NAMES))); a=smooth(.085,.150,v[:,1]); t=smooth(-.070,-.100,v[:,2])*(1-a); w[:,IX[f"leg{i}l"]]=a; w[:,IX[f"toe{i}"]]=t; w[:,IX[f"foot{i}"]]=1-a-t; return w
def shoes():
    S=[]
    def shaft(i,h,e): L=limb(i); return join([(foot(i,e),.01),(cone((L["ank"][0],.115,L["ank"][2]+.002),(L["calf"][0],min(h,.36),L["calf"][2]),.0450+e,(.0450+(.0240)*(min(h,.36)-.115)/.245)+e),.03)]+([(cone((L["calf"][0],.36,L["calf"][2]),(mix(L["calf"],L["knee"],(h-.36)/.13)[0],h+.02,0.),.0690+e,.0705+e),.02)] if h>.36 else [])).slab(.0,h,.004)
    def sole(p,i,e,h=.024,dye="shoe",k=.46): f=foot(i,e+.0055).slab(-.002,h,.004); p.clay(f,.0105,96,k,(dye,),foot_w(i))
    crease=lambda p: .0036*np.exp(-((p[...,1]-.135)/.040)**2)*np.sin(p[...,1]*150+p[...,2]*46)
    def boot(name,h,tris,e=.006,fold=None,straps=(),fur_=False,toe=False):
        p=Piece("shoes_"+name)
        for i,q in enumerate(SIDE):
            L=limb(i); f=shaft(i,h,e).grow(crease); w=foot_w(i); p.clay(f,.0095,tris,lambda v,n: tone(n)*(1.-.10*smooth(.06,.02,v[:,1])),("shoe",),w); sole(p,i,e); o=lambda y:(np.interp(y,(.105,.36),(L["ank"][0],L["calf"][0])),np.interp(y,(.105,.36),(L["ank"][2],L["calf"][2])))
            if fold: ring(p,f,h-.018,.0260,.0110,"shoe",fold,n=16,o=o(h),w=w); ring(p,f,h+.006,.0070,.0130,"shoe",fold*.8,n=16,o=o(h),w=w,lift=-.004)
            if fur_: fur(p,[out(f,a,h-.004,o(h),.004) for a in np.linspace(0,TAU,11,endpoint=False)],.024,"accent",w)
            for y in straps: ring(p,f,y,.0095,.0048,"leather",.86,n=16,o=o(y),w=w,tilt=.006); c=out(f,q*.75,y-.004,o(y),.005); buckle(p,c,f.grad(c[None])[0],(0,1,0),.0115,.0110,w=w)
            if toe: P=[f.surf(V(q*.118,.03,z),V(0,1,0),.12) for z in(-.150,-.125,-.095)]; strip(p,P,f.grad(np.array(P)),np.array((.026,.037,.039)),.0040,"leather",.95,w=w)
        p.on(2.5,shaft(0,h,e).join(shaft(1,h,e),.001)); S.append(p); return p
    boot("tall",.420,430,fold=1.16,straps=(.300,.165)); boot("boots",.270,380,fold=1.14,straps=(.150,)); boot("ankle",.165,320,e=.004,straps=()); boot("fur",.330,400,e=.010,fur_=True,straps=(.200,)); boot("work",.235,380,e=.008,straps=(.200,.140),toe=True)
    p=Piece("shoes_low")
    for i,q in enumerate(SIDE): f=foot(i,.003).slab(0,.088,.004,.12); p.clay(f,.0092,330,lambda v,n:tone(n),("shoe",),foot_w(i)); sole(p,i,.003,.018); ankle(p,i,.30); c=f.surf(V(q*.115,.04,-.062),V(0,1,0),.1); buckle(p,c+V(0,.002,0),(0,1,-.4),(0,0,-1),.0150,.0110,w=foot_w(i))
    p.on(2.5,foot(0,.003).join(foot(1,.003),.001).slab(0,.085)); S.append(p); p=Piece("shoes_sandals").on(2.5)
    for i,q in enumerate(SIDE):
        L=limb(i); bare_foot(p,i,.52); sole(p,i,-.001,.014,"leather",.62); f=foot(i,-.004); w=foot_w(i)
        for z,wd in((-.105,.0115),(-.060,.0100)): P=[f.surf(V(q*.115+x*.3,.030,z+.004*abs(x)*20),norm(V(x,1.1-abs(x)*14,0)) if abs(x)>.02 else V(0,1,0),.12) for x in np.linspace(-.075,.075,7)]; strip(p,P,f.grad(np.array(P)),wd,.0050,"leather",1.02,w=w)
        for y in(.118,.150): ring(p,shaft(i,.3,-.001),y,.0085,.0045,"leather",1.,n=14,o=(L["ank"][0],L["ank"][2]),w=w)
    S.append(p); return S
def bare_foot(p,i,top):
    q=SIDE[i]; L=limb(i); f=join([(ell((q*.112,.042,.022),(.031,.038,.036)),.02),(ell((q*.114,.040,-.045),(.034,.029,.062)),.03),(cone((q*.112,.060,.010),L["ank"]+V(0,.02,0),.034,.0335),.03)]+[(cone((q*(.116+o),.024,-.105),(q*(.118+o*1.12),.020,-.140-z),r,r*.86),.010) for o,z,r in((-.026,.018,.0140),(-.008,.016,.0110),(.008,.010,.0105),(.022,.003,.0100),(.035,-.007,.0095))]+[(cone(L["ank"],L["calf"],.0365,.0580),.02),(cone(L["calf"],L["knee"],.0580,.0555),.02)]).slab(.004,top,.004); p.clay(f,.0074,620,lambda v,n: np.c_[tone(n)*.98,.06*smooth(.05,.02,v[:,1])],("skin","blood"),foot_w(i))
def ankle(p,i,top):
    L=limb(i); f=join([(cone((L["ank"][0],.05,L["ank"][2]),L["ank"]+V(0,.02,0),.034,.0365),.02),(cone(L["ank"],L["calf"],.0375,.0595),.02)]).slab(.05,top,.004); p.clay(f,.0100,130,lambda v,n: tone(n),("white",),foot_w(i))

def hands():
    S=[]
    def hand(i,e=0.):
        q=SIDE[i]; W=limb(i)["wri"]; o=lambda x,y,z: W+V(q*x*1.10,y*1.08,z*1.12); fs=[(ell(o(.004,-.046,-.004),(.0165+e,.040+e,.0325+e),0,0,q*.06),.012),(cone(o(0,.03,.002),o(.001,-.018,-.002),.0265+e,.0235+e),.018)]
        for z,l,b in((-.0265,.068,.0108),(-.0090,.076,.0112),(.0085,.071,.0108),(.0250,.057,.0098)): a=o(.006,-.074,z); m=a+V(q*.002,-l*.50,-.001); t=m+V(q*-.012,-l*.46,-.001); fs+=[(cone(a,m,b+e,b*.94+e),.007),(cone(m,t,b*.94+e,b*.80+e),.004)]
        a=o(-.004,-.026,-.026); m=o(-.008,-.056,-.0465); t=o(-.013,-.083,-.0475); fs+=[(cone(a,m,.0125+e,.0105+e),.012),(cone(m,t,.0105+e,.0086+e),.004)]; return join(fs,.01)
    def hw(i): return lambda v: _hw(v,i)
    skin=lambda v,n: np.c_[tone(n)*.99,.10*smooth(.805,.765,v[:,1])]
    fold=lambda y0: Field(lambda p: y0-p[...,1],(-1,y0,-1),(1,2,1))
    def arm(i,top): L=limb(i); return join([(hand(i),.01),(cone(L["sho"],L["elb"],.0455,.0365),.02),(cone(L["elb"],mix(L["elb"],L["wri"],.35),.0365,.0380),.02),(cone(mix(L["elb"],L["wri"],.35),L["wri"],.0380,.0255),.02)]).slab(.70,top,.004)
    for n,top,t in(("hands",.940,440),("arms",1.300,640)):
        p=Piece(n)
        for i in(0,1): p.clay(arm(i,top),.0066,t,skin,("skin","blood"),hw(i))
        S.append(p)
    p=Piece("gloves")
    for i in(0,1): f=hand(i,.0035).slab(.70,.945,.004); p.clay(f,.0068,440,lambda v,n:tone(n)*1.02,("leather",),hw(i)); g=cone(limb(i)["wri"]+V(0,.085,.003),limb(i)["wri"],.0450,.0340).slab(.892,.958,.004); p.clay(g,.0095,130,lambda v,n:tone(n)*1.12,("leather",),hw(i)); ring(p,g,.900,.0065,.0040,"leather",.80,n=14,o=arm_o(i,.90),w=hw(i))
    p.on(6.5,join([cone(limb(i)["wri"]+V(0,.085,.003),limb(i)["wri"],.0450,.0340).slab(.86,.955,.004) for i in(0,1)],.001)); S.append(p); p=Piece("gloves_half")      # fingers free
    for i in(0,1): p.clay(hand(i).slab(.70,.830,.004),.0064,330,skin,("skin","blood"),hw(i)); f=hand(i,.0040).slab(.782,.935,.004); p.clay(f,.0074,330,lambda v,n:tone(n),("leather",),hw(i)); ring(p,f,.862,.0085,.0045,"leather",1.2,n=12,o=arm_o(i,.88),w=hw(i))
    S.append(p); p=Piece("bracers")
    for i in(0,1):
        L=limb(i); f=cone(mix(L["elb"],L["wri"],.18),L["wri"]+V(0,.02,0),.0575,.0440).slab(.915,1.055,.004); p.clay(f,.0100,220,lambda v,n:tone(n),("leather",),only(f"arm{i}b"))
        for y in(1.043,.927): ring(p,f,y,.0080,.0045,"leather",1.25,n=14,o=arm_o(i,y),w=only(f"arm{i}b"))
        for y in(1.010,.962): ring(p,f,y,.0070,.0040,"leather",.70,n=14,o=arm_o(i,y),w=only(f"arm{i}b")); c=out(f,SIDE[i]*1.2,y,arm_o(i,y),.004); knob(p,c,f.grad(c[None])[0],.0070,"metal",w=only(f"arm{i}b"))
    p.on(4,join([cone(mix(limb(i)["elb"],limb(i)["wri"],.18),limb(i)["wri"]+V(0,.02,0),.0575,.0440).slab(.915,1.050,.004) for i in(0,1)],.001)); S.append(p); return S
def _hw(v,i):
    w=np.zeros((len(v),len(NAMES))); h=smooth(.885,.850,v[:,1]); u=smooth(1.075,1.125,v[:,1]); w[:,IX[f"hand{i}"]]=h; w[:,IX[f"arm{i}"]]=u; w[:,IX[f"arm{i}b"]]=1-h-u; return w

def pieces(): return tops()+overs()+waists()+legs()+shoes()+hands()
