"""Hair and beards: separate tapering tresses over a thin cap. Every style also comes flattened for under a hat."""
from field import *
from visage import HEAD
HC=V(0,1.632,.004); SK=V(.1185,.1290,.1285)
def way(a,e): a,e=np.radians(a),np.radians(e); return V(np.sin(a)*np.cos(e),np.sin(e),-np.cos(a)*np.cos(e))      # a: 0 the brow, 90 the right ear, 180 the nape
def out_to(d): return 1/np.linalg.norm(np.asarray(d)/SK,axis=-1)
def at(a,e,off=0.): d=way(a,e); return HC+d*(out_to(d)+off)
def slerp(a,b,t):
    w=np.arccos(np.clip(a@b,-1,1)); return norm(mix(a,b,t)) if w<1e-3 else (np.sin((1-t)*w)*a+np.sin(t*w)*b)/np.sin(w)

class Hair:
    def __init__(s,name,seed=5): s.name=name; s.T=[]; s.rng=np.random.default_rng(seed); s.caps=[]
    # ---- ways a tress can take
    def sweep(s,a0,e0,a1,e1,lift=.010,end=.010,root=-.004,bend=0.,n=8):
        """over the skull from one place to another; end: how far the point stands off, bend: sideways swing"""
        A,B_=way(a0,e0),way(a1,e1); side=norm(np.cross(A,B_)+1e-9); P=[]
        for t in np.linspace(0,1,n): d=norm(slerp(A,B_,t)+side*bend*np.sin(np.pi*t)); P.append(HC+d*(out_to(d)+root*(1-t)**2+lift*np.sin(np.pi*min(1,t*1.15)**.8)+end*t*t))
        return np.array(P)
    def fall(s,a,e,to,lift=.012,wave=0.,turns=1.5,n=10,phase=0.,leave=-12.):
        """down the skull, then freely to the point `to`"""
        A=way(a,e); b=at(a,leave,lift*.9); P=[at(a,e,-.004),at(a,mix(e,leave,.36),lift),at(a,mix(e,leave,.72),lift*1.05),b]; to=np.asarray(to,float); L=np.linalg.norm(to-b)
        c1=b+norm(V(0,-1,0)+way(a,0)*.12)*L*.35; c2=to+V(0,L*.30,0)+way(a,0)*.004; tt=np.linspace(0,1,n-3)[1:]; P+=[b*(1-t)**3+c1*3*t*(1-t)**2+c2*3*t*t*(1-t)+to*t**3 for t in tt]; P=np.array(P); sd=norm(np.cross(way(a,0),V(0,1,0)))
        for i in range(4,len(P)): t=(i-3)/(len(P)-4); P[i]+=(sd*np.sin(2*np.pi*turns*t+phase)+way(a,0)*np.cos(2*np.pi*turns*t+phase)*.6)*wave*min(1,t*2.2)
        return P
    # ---- laying one
    def lay(s,P,W,T=None,tone=1.,taper=(.55,1.,.92,.10),low=False,twist=0.,up=None,bone="head",dye="hair",flat=.55):
        """P: the way, W: half its width, T: how thick; taper: width at the root, a third, two thirds, the point"""
        s.T.append(dict(P=np.asarray(P,float),W=W,T=W*.62 if T is None else T,tone=tone*s.rng.uniform(.95,1.05),taper=taper,low=low,twist=twist,up=up,bone=bone,dye=dye,flat=flat)); return s
    def cap(s,f=None,tone=.80): s.caps.append((f,tone)); return s
    # ---- making it
    def bake(s,hat=False):
        p=Piece("hair_"+s.name+("_hat" if hat else ""))
        for f,tone in s.caps:
            f=f or scalp(); v,t,n=march(f,.0068,900); w=np.zeros((len(v),len(NAMES))); w[:,IX["head"]]=1; back=smooth(1.53,1.46,v[:,1]); w[:,IX["head"]]-=back*.6; w[:,IX["neck"]]+=back*.6
            p.add(v,t,n,shine(v,n)*tone,("hair",),w,line=.9)
        for q in s.T: tress(p,q)
        if hat:      # pressed flat wherever the hat sits
            for i,v in enumerate(p.v):
                d=v-HC; r=np.linalg.norm(d,axis=1)+1e-9; u=d/r[:,None]; k=smooth(1.640,1.672,v[:,1]+v[:,2]*.10); lim=out_to(u)+.0035; p.v[i]=HC+u*np.where(r>lim,mix(r,lim,k),r)[:,None]
        return p
def shine(v,n):
    d=norm(v-HC); band=np.exp(-((d[:,1]-.60)/.12)**2)*(.55+.45*np.sin(np.arctan2(d[:,0],-d[:,2])*11)); return (1+.34*band)*(.90+.16*np.clip(n[:,1],-1,1))
def scalp(low=1.535,grow=.0,brow=.112):
    f=ell(HC+V(0,.001,.004),SK+V(.001,.001,.002)+grow).cut(ell((0,1.578,-.112),(.100,brow,.088)),.012).cut(Field(lambda p:p[...,1]-(low+.075*smooth(.06,-.05,p[...,2])),(-1,0,-1),(1,low+.1,1)),.010)
    for q in(-1,1): f=f.cut(ell((q*.124,1.578,.006),(.030,.042,.034)),.010)
    return f
def veil(low,wide):
    """what lies under long hair"""
    return ell((0,1.600,.050),(wide,.100,.078)).join(ell((0,mix(low,1.6,.45),.078),(wide,(1.6-low)*.62,.034)),.05).cut(cone((0,1.36,.016),(0,1.66,.004),.074,.092),.02).cut(Field(lambda p:p[...,1]-low,(-1,0,-1),(1,low+.1,1)),.02).cut(Field(lambda p:p[...,2]+.012,(-1,0,-1),(1,3,0)),.015)
RX=np.array([-1.,-.62,0.,.62,1.]); 
def tress(p,q):
    P=q["P"]; m=len(P); T_=norm(np.gradient(P,axis=0)); V_=[];N_=[];K=[]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s/=s[-1]
    for i in range(m):
        t=s[i]; u=q["up"] if q["up"] is not None else norm(P[i]-HC-V(0,min(0,P[i][1]-1.57),0)); u=u(P[i]) if callable(u) else u; u=norm(u-T_[i]*(u@T_[i])); r=np.cross(T_[i],u)
        if q["twist"]: a=q["twist"]*t; u,r=u*np.cos(a)+r*np.sin(a),r*np.cos(a)-u*np.sin(a)
        g=np.interp(t,(0,.33,.70,1.),q["taper"]); W=q["W"]*g; H=q["T"]*max(g,.12)**.8
        for x in RX: h=np.sqrt(max(0,1-x*x*.92)); V_.append(P[i]+r*W*x+u*H*(h-.25)); N_.append(norm(r*x*(1-q["flat"]*.35)+u*(h+.35))); K.append((.80+.26*t)*(1-.17*abs(x)**3)*q["tone"])
        V_.append(P[i]-u*H*.45); N_.append(-u); K.append(.62*q["tone"])
    F=[]; k=6
    for i in range(m-1):
        for j in(range(k) if q['low'] or q['bone']!='head' else range(4)): a,b=i*k+j,i*k+(j+1)%k; F+=[(a,b,a+k),(b,b+k,a+k)]
    V_=np.array(V_);N_=np.array(N_); F+=[((m-1)*k+j,(m-1)*k+j+1,(m-1)*k+5) for j in range(4)]
    F=np.array(F); fn=np.cross(V_[F[:,1]]-V_[F[:,0]],V_[F[:,2]]-V_[F[:,0]]); cen=np.repeat(P,k,0); outw=norm(V_-cen-0*cen); bad=np.einsum("ij,ij->i",fn,(N_[F].sum(1)))<0; F[bad]=F[bad][:,::-1]
    smoothn=norm(N_*.65+norm(V_-HC)*.35) if q["bone"]=="head" else N_; w=np.zeros((len(V_),len(NAMES)))
    if q["bone"]=="head":      # long hair lies on the back and only half follows the head
        d=smooth(1.50,1.36,V_[:,1]); w[:,IX["head"]]=1-d; w[:,IX["chest"]]=d*.72; w[:,IX["neck"]]=d*.28
    else: w[:,IX[q["bone"]]]=1
    p.add(V_,F,smoothn,np.array(K)*shine(V_,smoothn),(q["dye"],),w,line=np.repeat(np.interp(s,(0,.25,1),(.12,.55,.75)),k),brush=.6)

def fringe(h,ends,w=.021,top=62,part=0,lift=.012,end=.010,squeeze=.34,tone=1.03,bend=0.):
    for a,e in ends: h.lay(h.sweep(part+(a-part)*squeeze,top,a,e,lift,end,bend=bend*(1 if a>part else -1)),w,tone=tone)
def nape(h,e=-34,w=.026,n=5,end=.010,wide=72,tone=.86):
    for a in np.linspace(180-wide,180+wide,n): h.lay(h.sweep(180+(a-180)*.75,24,a,e+7*abs(a-180)/wide,.008,end),w,tone=tone,low=True)
def crown(h,ends,w=.030,frm=(176,70),lift=.018,end=.014,tone=1.,sq=.4):
    for a,e in ends: h.lay(h.sweep(frm[0]+(((a-frm[0]+180)%360)-180)*sq,frm[1]+4,a,e,lift,end,root=.007),w,tone=tone)

def styles():
    S=[]
    def new(n,seed=5): h=Hair(n,seed); S.append(h); return h
    # wind-blown, points in all directions
    h=new("tousled",4).cap(scalp(1.515)); nape(h,-40,.028,5,.024); crown(h,((150,-10),(210,-16),(122,-2),(238,-6),(180,-4)),.034,(178,52),.020,.030,.95)
    for q in(-1,1): h.lay(h.sweep(q*92,44,q*76,-18,.012,.006),.017,tone=.93).lay(h.sweep(q*120,50,q*100,-10,.014,.018),.024,tone=.96)
    crown(h,((70,22),(-72,26),(98,12),(-104,16),(140,20),(-146,24)),.031,(180,74),.026,.036,1.03); fringe(h,((-66,2),(-44,16),(-22,12),(-2,20),(18,10),(40,17),(62,3)),.0205,64,10,.020,.020,bend=.10)
    for a0,e0,a1,e1 in((182,64,-24,60),(170,60,30,56),(180,48,150,66),(186,40,210,62)): h.lay(h.sweep(a0,e0,a1,e1,.024,.034),.026,tone=1.07)
    # cropped close
    h=new("crop",2).cap(scalp(1.545,.003,.108),.92)
    for a in(-52,-31,-10,11,32,53): h.lay(h.sweep(a*.7,74,a,38-abs(a)*.12,.008,.004),.022,tone=1.02)
    for a in range(-150,181,30): h.lay(h.sweep(a,62,a+4,14,.007,.003),.026,tone=.96)
    for q in(-1,1): h.lay(h.sweep(q*86,30,q*76,-14,.004,.001),.012,tone=.9)
    nape(h,-26,.022,6,.002,68,.9)
    # brushed over to one side
    h=new("swept",7).cap(scalp(1.535,.001)); nape(h,-32,.024,6,.005,74)
    for a in(100,130,160,190,220,250): h.lay(h.sweep(a*.96+6,56,a,-4,.010,.005),.027,tone=.94)
    for q in(-1,1): h.lay(h.sweep(q*84,34,q*76,-16,.006,.002),.014,tone=.9)
    for a0,e0,a1,e1,w in((-46,36,60,30,.022),(-40,48,74,20,.025),(-50,58,86,30,.027),(-70,66,100,34,.028),(-44,30,34,24,.018),(-110,70,116,36,.030)): h.lay(h.sweep(a0,e0,a1,e1,.026,.012,bend=.10),w,tone=1.05)
    for a1,e1 in((-66,8),(-84,2)): h.lay(h.sweep(-48,46,a1,e1,.010,.006),.018,tone=.98)
    # spikes that stand up and back
    h=new("spiky",9).cap(scalp(1.53,.002)); nape(h,-36,.024,5,.016)
    for a,e,L in((-60,34,.030),(-36,44,.044),(-12,50,.050),(12,50,.050),(36,44,.044),(60,34,.030),(-80,52,.040),(80,52,.040),(-28,72,.054),(28,72,.054),(120,48,.040),(-120,48,.040),(160,52,.044),(-160,52,.044),(0,78,.052),(90,76,.044),(-90,76,.044),(180,72,.046),(180,34,.036),(140,22,.030),(-140,22,.030)): h.lay(h.sweep(a*.92,e-26,a*1.02,e+14,.014,L),.026,tone=1.03,taper=(.8,1.,.70,.05))
    for q in(-1,1): h.lay(h.sweep(q*88,30,q*78,-16,.006,.004),.014,tone=.9)
    fringe(h,((-52,16),(-28,26),(26,28),(50,16)),.017,54,0,.012,.012)
    # a round cut with a straight fringe
    h=new("bowl",3).cap(scalp(1.545,.003,.104))
    for a in np.linspace(-64,64,8): h.lay(h.sweep(a*.45,70,a,13-abs(a)*.08,.013,.004),.019,tone=1.02,taper=(.5,1.,1.,.62))
    for a in np.linspace(76,284,10): h.lay(h.sweep(180+(a-180)*.62,68,a,-22+8*abs(a-180)/104,.013,.002),.027,tone=.96,taper=(.5,1.,1.,.58))
    # to the chin, the ends turning in
    h=new("bob",6).cap(scalp(1.53,.002)).cap(veil(1.505,.104),.70)
    for k,a in enumerate(np.linspace(72,288,11)): d=way(a,0); y=1.485 if abs(a-180)>70 else 1.468; h.lay(h.fall(a,58,V(d[0]*.112,y+.006*(k%2),d[2]*.112+.010),.016),.029,tone=.97,taper=(.5,1.,1.,.42))
    fringe(h,((-62,-4),(-42,13),(-23,20),(-4,17),(15,21),(35,14),(58,0)),.0205,66,-8,.014,.006)
    crown(h,((-86,14),(-128,10),(86,14),(128,10),(180,8)),.032,(-6,76),.007,.003,1.04,.3)
    # long and straight
    h=new("long",8).cap(scalp(1.50,.002)).cap(veil(1.30,.112),.70)
    for k,x in enumerate(np.linspace(-1,1,8)): a=180+x*84; h.lay(h.fall(180+x*76,40,V(x*.128,1.235+.030*abs(x)+.020*(k%2),.098-.052*abs(x)),.016),.034,tone=.90,low=True,taper=(.6,1.,.95,.12))
    for q in(-1,1): h.lay(h.fall(q*76,48,V(q*.100,1.345,-.070),.007),.0215,tone=1.02,low=True).lay(h.fall(q*102,46,V(q*.126,1.300,-.014),.012),.028,tone=.97,low=True)
    fringe(h,((-60,-2),(-40,13),(-20,19),(0,14),(20,20),(41,12),(62,-4)),.0205,66,12,.014,.008); crown(h,((-92,8),(92,8),(-136,4),(136,4),(180,0)),.036,(10,78),.007,.004,1.03,.3)
    # long waves from a side parting
    h=new("wavy",11).cap(scalp(1.50,.003)).cap(veil(1.29,.120),.70)
    for k,x in enumerate(np.linspace(-1,1,8)): h.lay(h.fall(180+x*78,44,V(x*.140,1.225+.024*(k%2),.092-.058*abs(x)),.022,.011,1.7,12,k*1.9),.036,tone=.92,low=True,taper=(.6,1.,.95,.16))
    for q in(-1,1): h.lay(h.fall(q*72,52,V(q*.108,1.300,-.080),.010,.009,1.6,12,q),.026,tone=1.04,low=True).lay(h.fall(q*98,50,V(q*.134,1.262,-.020),.014,.010,1.7,12,2+q),.031,tone=.99,low=True)
    for a1,e1,w in((-52,18,.024),(-66,4,.024),(34,26,.028),(56,16,.028),(72,4,.025)): h.lay(h.sweep(-24 if a1<0 else -18,58,a1,e1,.022,.012,bend=.14 if a1>0 else -.10),w,tone=1.05)
    crown(h,((-94,14),(94,16),(-138,8),(138,10),(180,4)),.038,(-22,74),.010,.006,1.03,.28)
    # tied high at the back of the head
    h=new("tail",12).cap(scalp(1.535,.001)); knot=at(180,34,.012)
    for a in(-60,-85,-112,-140,60,85,112,140,164,-164): h.lay(np.r_[h.sweep(a*.86,(46 if abs(a)<100 else 4) if abs(a)<130 else -24,180+(a-180*np.sign(a))*.10,30,.007,.012)],.029,tone=.96,taper=(.7,1.,.9,.5))
    for x,L,w in((-.030,.30,.030),(.030,.29,.030),(0,.35,.038),(-.012,.25,.026)): c=[knot+V(0,-.004,-.016),knot+V(x*.8,.034,.040),knot+V(x*1.5,.004,.080),knot+V(x*1.8,-L*.35,.084),knot+V(x*1.6,-L*.68,.066),knot+V(x*1.1,-L,.040)]; h.lay(np.array([_cat(c,t) for t in np.linspace(0,1,11)]),w*1.1,w*.8,tone=1.02,taper=(.62,1.,.9,.06),up=norm(V(0,.35,1)),low=True)
    ring_tie(h,knot+V(0,.010,.010),norm(V(0,.55,1)),.0225); fringe(h,((-60,-2),(-42,12),(-24,18),(-6,22),(14,16),(34,20),(56,6)),.0195,58,-14,.014,.010)
    for q in(-1,1): h.lay(h.fall(q*74,34,V(q*.106,1.475,-.070),.008),.0135,tone=1.02)
    # tied low in the neck
    h=new("lowtail",13).cap(scalp(1.52,.002)); knot=V(0,1.527,.108)
    for a in(-66,-92,-118,-146,66,92,118,146,180): h.lay(h.sweep(a*.5,66,180+(a-180*np.sign(a or 1))*.34 if a!=180 else 180,-36,.012,.004),.031,tone=.96,taper=(.6,1.,.9,.45))
    for x,L in((-.014,.20),(.014,.21),(0,.25)): c=[knot+V(0,.010,-.010),knot+V(x,-.020,.020),knot+V(x*1.6,-L*.4,.030),knot+V(x*1.4,-L*.75,.016),knot+V(x,-L,.006)]; h.lay(np.array([_cat(c,t) for t in np.linspace(0,1,9)]),.024,.018,tone=1.,taper=(.7,1.,.9,.08),up=V(0,0,1),low=True)
    ring_tie(h,knot+V(0,-.006,.004),norm(V(0,-1,.45)),.021)
    for a0,a1,e1,w in((-10,-58,6,.024),(-8,-36,24,.022),(8,40,22,.022),(10,60,4,.024)): h.lay(h.sweep(a0,60,a1,e1,.018,.010,bend=.08*np.sign(a1)),w,tone=1.04)
    # a bun, with strands that got away
    h=new("bun",14).cap(scalp(1.535,.001)); c=at(180,50,.020)
    for a in(-58,-82,-108,-136,58,82,108,136,164,-164): h.lay(h.sweep(a*.92,(34 if abs(a)<90 else 0) if abs(a)<130 else -26,180+(a-180*np.sign(a))*.16,46,.009,.010),.029,tone=.96,taper=(.7,1.,.9,.4))
    ball(h,c+norm(V(0,.64,.77))*.006,.030)
    for k in range(6): g=2*np.pi*k/6; h.lay(np.array([c+norm(V(0,.64,.77))*(.012+.018*np.sin(np.pi*t))+(_ax(0)*np.cos(g+t*3.4)+_ax(1)*np.sin(g+t*3.4))*(.044-.022*t) for t in np.linspace(0,1,8)]),.021,.018,tone=1.04,taper=(.6,1.,1.,.4),up=lambda P,c=c: norm(P-c+V(0,.012,.016)))
    fringe(h,((-58,2),(-38,20),(40,20),(60,2)),.020,56,0,.016,.008,.5)
    for q in(-1,1): h.lay(h.fall(q*76,30,V(q*.108,1.480,-.064),.006),.0115,tone=1.02)
    # one thick plait over the shoulder
    h=new("braid",15).cap(scalp(1.515,.002))
    for a in(-66,-92,-118,-146,66,92,118,146,180): h.lay(h.sweep(a*.45,68,180+(a-180*np.sign(a or 1))*.5 if a!=180 else 180,-32,.013,.004),.032,tone=.96,taper=(.6,1.,.9,.5))
    plait(h,[V(.020,1.530,.110),V(.075,1.475,.100),V(.128,1.410,.040),V(.120,1.350,-.075),V(.098,1.250,-.128),V(.090,1.150,-.132)],.027,11); fringe(h,((-60,0),(-40,14),(-20,20),(2,15),(24,21),(48,10)),.021,64,14,.015,.009)
    h.lay(h.fall(-76,40,V(-.108,1.455,-.066),.009),.015,tone=1.02)
    # two plaits
    h=new("plaits",16).cap(scalp(1.52,.002))
    for q in(-1,1):
        for a in(62,86,112,140,166): h.lay(h.sweep(q*a*.30,70,q*(108+(a-108)*.35),-26,.012,.004),.030,tone=.97,taper=(.6,1.,.9,.5))
        plait(h,[V(q*.108,1.545,.036),V(q*.132,1.480,.026),V(q*.136,1.405,-.030),V(q*.118,1.310,-.104),V(q*.104,1.220,-.124)],.022,9)
    fringe(h,((-60,2),(-40,14),(-20,18),(0,20),(20,18),(40,14),(60,2)),.0200,64,0,.013,.006)
    # tight curls all round
    h=new("curls",17).cap(scalp(1.53,.014,.118),.86); n=74
    for i in range(n):
        y=1-1.62*(i+.5)/n; g=i*2.39996; d=V(np.sqrt(1-y*y)*np.sin(g),y,np.sqrt(1-y*y)*np.cos(g)); a=np.degrees(np.arctan2(d[0],-d[2])); e=np.degrees(np.arcsin(d[1]))
        if abs(a)<64 and e<30-abs(a)*.28 or 64<=abs(a)<104 and e<4: continue
        c=HC+d*(out_to(d)+.009+.005*np.sin(i*1.7)); x=norm(np.cross(d,V(.2,1,.1))); y_=np.cross(d,x); r=.0165+.004*np.sin(i*2.3); h.lay(np.array([c+(x*np.cos(u)+y_*np.sin(u))*r*(1-.35*u/5.2)+d*(.003+.0014*u) for u in np.linspace(0,5.2,7)]),.0140,.0140,tone=1.+.05*np.sin(i),taper=(.7,1.,1.,.35),up=d,flat=.2)
    # shaved at the sides, a knot on top
    h=new("topknot",18).cap(scalp(1.545,-.003,.108),.72); c=at(180,66,.022)
    for a in range(-160,181,40): h.lay(h.sweep(a,34 if abs(a)<100 else 24,180+(a-180)*.05,66,.012,.014),.030,tone=1.,taper=(.7,1.,.9,.4))
    ball(h,c+norm(V(0,.9,.42))*.012,.022)
    for k in range(5): g=2*np.pi*k/5; h.lay(np.array([c+norm(V(0,.9,.42))*(.010+.028*t)+(V(1,0,0)*np.cos(g+t*3)+norm(V(0,-.42,.9))*np.sin(g+t*3))*(.030-.012*t) for t in np.linspace(0,1,7)]),.017,.015,tone=1.05,taper=(.6,1.,1.,.4),up=lambda P,c=c: norm(P-c))
    ring_tie(h,c+V(0,-.004,-.002),norm(V(0,.9,.42)),.020)
    # soft hair round a bare crown
    top=ell(HC+V(0,.075,-.022),(.120,.100,.140)); h=new("ring",19).cap(scalp(1.535,.001).cut(top,.012),.86)
    for k,a in enumerate(np.linspace(74,286,13)): h.lay(h.sweep(a,(8 if abs(a-180)>70 else 20)+4*(k%2),a+4,-22-5*(k%2)-(8 if 130<a<230 else 0),.007,.004),.024,tone=.97)
    for q in(-1,1): h.lay(h.sweep(q*80,16,q*72,-12,.004,.002),.010,tone=.94)
    return S
def _ax(i): f=norm(V(0,.64,.77)); return V(1,0,0) if i==0 else np.cross(f,V(1,0,0))
def _cat(c,t):
    c=np.asarray(c,float); n=len(c)-1; x=min(t*n,n-1e-6); i=int(x); u=x-i; a,b,d,e=c[max(i-1,0)],c[i],c[i+1],c[min(i+2,n)]; return .5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u*u+(3*b-a-3*d+e)*u**3)
def plait(h,c,r,n,bone="head",tone=1.):
    """crossing strands along a line, closed with a band"""
    st=1./n
    for k in range(n):
        for q in(-1,1):
            t=min(1.,(k+.5+q*.25)*st); m=_cat(c,t); T=norm(_cat(c,min(1,t+.03))-_cat(c,max(0,t-.03))); L=np.linalg.norm(_cat(c,min(1,t+st))-_cat(c,max(0,t-st)))*.5; f=norm(m-V(0,m[1],.004)); f=norm(f-T*(f@T)); s=np.cross(T,f); w=r*(1.05-.38*t)
            h.lay(np.array([m+s*q*w*.42-T*L*.75,m+s*q*w*.74-T*L*.10+f*w*.10,m+s*q*w*.60+T*L*.55+f*w*.22,m+s*q*w*.16+T*L*1.15+f*w*.20]),w*.70,w*.72,tone=tone*(1+.04*q),taper=(.55,1.,.95,.30),up=f,low=True,bone=bone)
    e=np.asarray(c[-1],float); d=norm(e-np.asarray(c[-2],float)); h.lay(np.array([e-d*.008,e+d*.016,e+d*.036,e+d*.052]),r*.55,r*.5,tone=tone,taper=(.8,1.,.8,.08),up=norm(V(e[0],0,e[2])),low=True,bone=bone); ring_tie(h,e,d,r*.62,bone)
def ball(h,c,r): h.cap(ell(c,(r,r,r)),.9)
def ring_tie(h,c,axis,r,bone="head"):
    a=norm(np.cross(axis,V(.3,.2,.9))); b=np.cross(axis,a); h.lay(np.array([c+(a*np.cos(g)+b*np.sin(g))*r for g in np.linspace(0,2*np.pi,11)]),r*.34,r*.30,taper=(1,1,1,1),up=lambda P,c=c: norm(P-c),low=True,bone=bone,dye="accent",flat=0.)

def chin(x,y): g=x/.075; return HEAD.surf(V(0,y,-.022),V(np.sin(g),0,-np.cos(g)),.25)      # x: how far round from the middle, along the skin
def beards():
    S=[]
    def new(n,seed=3): h=Hair(n,seed); S.append(h); return h
    front=lambda P: norm(V(P[0],.02,P[2]+.030))
    def tufts(h,spec,w,tone=1.):
        for x,y,dx,L,o in spec: p=chin(x,y); g=x/.075; d=V(np.sin(g),0,-np.cos(g)); h.lay(np.array([p-d*.004,p+V(dx*.3,-L*.30,0)+d*o,p+V(dx*.7,-L*.65,0)+d*o*1.15,p+V(dx,-L,0)+d*o*.55]),w,w*.55,tone=tone,taper=(.7,1.,.85,.08),up=front,bone="jaw")
    def tash(h,w=.0085,L=.046,droop=.018,curl=0.):
        for q in(-1,1): P=[]; [P.append(HEAD.surf(V(q*(.002+L*t)*.5,1.5375-droop*t**1.5+curl*max(0,t-.6)**2*.1,-.03),norm(V(q*(.002+L*t)*.62,0,-.11)),.25)+V(q*.001,0,-.0045)) for t in np.linspace(0,1,7)]; h.lay(np.array(P),w,w*.75,tone=1.04,taper=(.7,1.,.85,.08),up=front,bone="mouth")
    sides=[(q*x,y,q*-.004,L,.006) for q in(-1,1) for x,y,L in((.119,1.592,.040),(.117,1.566,.042),(.108,1.547,.040),(.093,1.531,.038),(.076,1.518,.036),(.056,1.507,.034),(.034,1.501,.032),(.012,1.499,.032))]
    h=new("short"); tufts(h,sides,.0175); tash(h,.0078,.042,.016); tufts(h,[(0,1.512,0,.020,.004)],.008,.95)
    h=new("full",4); tufts(h,[(x,y,dx,L*(1.75 if abs(x)<.08 else 1.25 if abs(x)<.10 else 1.),.012 if abs(x)<.08 else .005) for x,y,dx,L,o in sides],.0225); tufts(h,[(x,1.512-.004*(k%2),0,.070+.018*(k%2),.018) for k,x in enumerate((-.050,-.026,0,.026,.050))],.0215,1.03); tash(h,.0100,.050,.020)
    h=new("long",5); tufts(h,[(x,y,dx,L*(1.75 if abs(x)<.08 else 1.25 if abs(x)<.10 else 1.),.012 if abs(x)<.08 else .005) for x,y,dx,L,o in sides],.0225); tash(h,.0105,.056,.030)
    for k,(x,L) in enumerate(((-.040,.135),(-.018,.170),(.018,.172),(.040,.135),(0,.190))): p=chin(x,1.508); h.lay(np.array([p,p+V(x*.1,-L*.25,-.026),p+V(-x*.1,-L*.6,-.034),p+V(-x*.45,-L,-.022)]),.024,.016,tone=1.02,taper=(.7,1.,.8,.07),up=V(0,.05,-1),bone="jaw")
    h=new("plaited",6); tufts(h,[(x,y,dx,L*(1.6 if abs(x)<.08 else 1.25 if abs(x)<.10 else 1.),.011 if abs(x)<.08 else .005) for x,y,dx,L,o in sides],.0225); tash(h,.0110,.054,.024)
    for q in(-1,1): p=chin(q*.026,1.500); plait(h,[p,p+V(q*.004,-.035,-.026),p+V(q*.003,-.080,-.026),p+V(0,-.120,-.016)],.0165,6,"jaw")
    h=new("goatee",7); tufts(h,[(x,1.504,-x*.3,.040-abs(x)*.5,.008) for x in(-.022,-.008,.008,.022)],.0125); tash(h,.0065,.034,.014)
    h=new("moustache",8); tash(h,.0125,.060,.010,1.6)
    h=new("walrus",9); tash(h,.0140,.050,.034); 
    return S

def on_the_chest(p):
    """a long beard lies on the clothes, not in them, and its lower part goes with the chest"""
    for i,v in enumerate(p.v):
        low=smooth(1.455,1.40,v[:,1]); front=.004-.128*np.sqrt(np.maximum(0,1-(v[:,0]/.165)**2-((v[:,1]-1.262)/.150)**2))-.006
        v=v.copy(); v[:,2]=np.where(v[:,1]<1.44,np.minimum(v[:,2],front),v[:,2]); p.v[i]=v
        w=p.w[i]*(1-.6*low)[:,None]; w[:,IX["chest"]]+=.6*low; p.w[i]=w
    return p

def pieces():
    out=[]
    for h in styles(): out+=[h.bake(),h.bake(True)]
    for h in beards(): p=h.bake(); p.name="beard_"+h.name; out.append(on_the_chest(p))
    return out
