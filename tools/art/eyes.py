"""Eyes by kind of animal, set into the head: a domed eye behind lids of the beast's own coat, not a painted disc.

EYES gives each beast its kind; faces.eye(), hand.brow() and hand6.stalk_eyes() ask here first.
  bead    small wet dark eyes: mice, moles, seals, shrews
  almond  a coloured iris that fills a slanted eye, slit or round pupil: hounds, cats, dragons
  bird    a round iris in a ring of bare skin; ridge=1 lays the brow of a bird of prey over it
  soft    large dark eyes under heavy lids and lashes: deer, oxen, elephants
  facet   tall coloured domes without lids: beetles, moths, spiders
  gold    metal iris with a bar or slit between thick folds of skin: frogs, lizards, crocodiles
  glow    light in a dark socket: stone, wood, lamps, spirits
  person  a resting human eye: both lids touch the iris, the upper lash is drawn
  doll    a big bright eye that is nearly all iris: the young and the small
"""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc

INK=V(.10,.06,.09); W1=V(1.,1.,1.)
KIND=dict(
    bead  =dict(w=.80,h=.80,k=.80,dome=.50,lid=.12,low=.09,slant=0.,top=2.,bot=2.),
    almond=dict(w=1.22,h=.70,k=.86,dome=.22,lid=.17,low=.07,slant=.20,top=1.7,bot=2.1),
    bird  =dict(w=.84,h=.84,k=.84,dome=.34,lid=.13,low=.13,slant=0.,top=2.,bot=2.),
    soft  =dict(w=1.06,h=.82,k=.86,dome=.34,lid=.20,low=.09,slant=-.05,top=2.1,bot=2.),
    facet =dict(w=.80,h=1.08,k=1.0,dome=.55,lid=0.,low=0.,slant=.22,top=2.,bot=2.),
    gold  =dict(w=1.0,h=.86,k=.94,dome=.46,lid=.24,low=.17,slant=.04,top=2.2,bot=2.),
    glow  =dict(w=.80,h=.86,k=.86,dome=.10,lid=0.,low=0.,slant=0.,top=2.,bot=2.),
    person=dict(w=1.04,h=.90,k=1.,dome=.10,lid=0.,low=0.,slant=.05,top=2.3,bot=2.0,under=.86),
    doll  =dict(w=.86,h=1.04,k=.90,dome=.30,lid=.09,low=0.,slant=.0,top=2.2,bot=2.1),
)
# how the upper lid and the slant follow the temper
MOOD=dict(fierce=(.62,.20),proud=(.66,.14),calm=(.82,.02),gentle=(.92,-.08),sleepy=(.46,-.04),bright=(1.,.0),shy=(.95,-.12))

def e(kind,iris=None,**kw): return dict(kind=kind,iris=hexc(iris) if iris else None,**kw)

EYES={}
_now=None
def begin(bid):
    """called before a beast is built"""
    global _now; _now=EYES.get(bid)
def now(): return _now

def coat_at(M,p,r):
    """the colour of the coat round a point"""
    v=np.concatenate(M.v); c=np.concatenate(M.c); d=np.linalg.norm(v-p,axis=1); i=np.argsort(d)[:14]; i=i[d[i]<max(d[i[0]]*2.5,r*2.2)]; return np.median(c[i],0)

def stain(M,p,r0,r1,col,much):
    """rub a colour into the coat round the eye: a dark socket, a pale ring"""
    for k,v in enumerate(M.v):
        d=np.linalg.norm(v-p,axis=1); t=smooth(r1,r0,d)*much
        if t.max()>0: M.c[k]=mix(M.c[k],np.tile(col,(len(v),1)),t[:,None])

def deep(c,k=.62):
    """a shade of the same hue, richer, never grey"""
    m=max(c.max(),1e-4); return np.clip((c/m)**1.35*m*k,0,1)

def draw(M,skin,c,n,r,iris,bone,mood,H,spec=None,bones="head"):
    s={**KIND[(spec or _now)["kind"]],**{k:v for k,v in (spec or _now).items() if v is not None}}; kind=s["kind"]
    mood=s.get("mood",mood); cut,sl=MOOD[mood]
    if kind=="person": cut,sl={"calm":(.72,.0),"gentle":(.80,-.03),"sleepy":(.55,-.03)}.get(mood,(.76,.0))
    if kind in("bird","facet","glow","bead"): cut,sl=(cut if s.get("ridge") or kind=="glow" else .5+.5*cut),sl*(.6 if kind!="bead" else .3)
    if kind=="doll": cut=.35+.65*cut
    r=r*s["k"]*s.get("size",1.); iris=np.asarray(s["iris"] if s.get("iris") is not None else iris,float); iris=iris/max(iris.max(),1e-6)*max(iris.max(),.62)
    n=norm(n); up=V(0,1,0); up=norm(up-n*np.dot(up,n)) if abs(n[1])<.97 else norm(V(0,0,1)-n*n[2]); xw=np.cross(up,n); upw=up
    dx=c[0]-H[0]; away=V(np.sign(dx),0,.6) if abs(dx)>.02 else c-H; out=1. if np.dot(xw,away)>=0 else -1.; x=xw*out      # x runs from the inner to the outer corner
    if abs(dx)<.02: sl=0.; s["slant"]=0.
    a=s["slant"]+sl; x,up=x*np.cos(a)+up*np.sin(a),up*np.cos(a)-x*np.sin(a)
    w,h=s["w"],s["h"]; coat=s["coat"] if "coat" in s else coat_at(M,c,r); lidc=s.get("lidc",deep(coat,.80)); ink=mix(INK,deep(coat,.30),.45)
    skew=s.get("skew",.18 if kind=="almond" else 0.)
    def T(t):
        u=np.clip(t+skew*(1-t*t),-1,1); y=h*(1-abs(u)**s["top"])**.5; lim=h*(cut+(.22*t if s.get("ridge") else 0.)+(-.10*t*t if mood!="bright" else 0.)); return min(y,lim) if cut<1 else y
    def B(t): return -h*s.get("under",.92 if kind not in("almond",) else .80)*(1-abs(t)**s["bot"])**.5
    # the skin is faceted, an eye is not: lay a smooth bowl through the skin and draw on that
    g=np.linspace(-1.15,1.15,6); S=np.array([(u*w,v*h) for u in g for v in g]); D=np.array([np.dot(skin.cast(c+x*u*r+up*v*r,n,r*1.6)-c,n)/r for u,v in S])
    Q=lambda P: np.stack([np.ones(len(P)),P[:,0],P[:,1],P[:,0]**2,P[:,0]*P[:,1],P[:,1]**2],1); wt=np.ones(len(S))*(1.3-.6*(np.abs(S[:,0]/w)**2+np.abs(S[:,1]/h)**2)/2.6).clip(.2,2)
    for _ in range(4):
        co=np.linalg.lstsq(Q(S)*wt[:,None],D*wt,rcond=None)[0]; res=D-Q(S)@co; wt=np.where(np.abs(res)>max(.25,3*np.median(np.abs(res))),wt*.1,wt)
    inner=(S[:,0]/w)**2+(S[:,1]/h)**2<1.1; over=float(np.clip(np.max(np.where(inner,res,-9)),0,.16)); co=co+np.array([over,0,0,0,0,0])
    def at(tx,ty,lift,dome=1.):
        q=1-(tx/w)**2-(ty/h)**2; z=float((Q(np.array([[tx,ty]]))@co)[0]); return c+x*tx*r+up*ty*r+n*r*(z+lift+s["dome"]*dome*np.sqrt(max(0,q)))
    def clip(tx,ty): t=float(np.clip(tx/w,-1,1)); return t*w,float(np.clip(ty,B(t),T(t)))
    nrm=lambda tx,ty: norm(n+x*tx*.35+up*(ty*.35+.10))
    def put(P,Nn,C,F,glow=0.,b=bone,line=0.):
        P=np.array(P); Nn=np.array(Nn); M.add(P,M._orient(P,np.array(F),Nn),Nn,np.array(C),(glow,0),b,line=line)
    def fan(rows,seg):
        F=[(0,1+k,1+(k+1)%seg) for k in range(seg)]
        for i in range(rows-1):
            for k in range(seg): p,q=1+i*seg+k,1+i*seg+(k+1)%seg; F+=[(p,q,p+seg),(q,q+seg,p+seg)]
        return F
    def fill(col,lift,rings=(.42,.74,.93,1.),seg=22,grow=1.,glow=0.,b=bone):
        """the whole opening between the lids; col(tx,ty,q)"""
        ts=[-np.cos(np.pi*i/(seg//2)) for i in range(seg//2+1)]; o=[(t*w,T(t)) for t in ts]+[(t*w,B(t)) for t in ts[-2:0:-1]]; m=np.mean(o,0); P=[at(*m,lift)];N=[nrm(*m)];C=[col(*m,0.)]
        for q in rings:
            for tx,ty in o: tx,ty=(m+(np.array([tx,ty])-m)*q*grow); P.append(at(tx,ty,lift)); N.append(nrm(tx,ty)); C.append(col(tx,ty,q))
        put(P,N,C,fan(len(rings),len(o)),glow,b)
    def disc(cx,cy,rx,ry,col,lift,seg=16,rings=(1.,),glow=0.,free=False):
        """a round spot, cut off by the lids; col is a colour or a function of (u, v) in the spot"""
        f=col if callable(col) else (lambda u,v:col); P=[at(*clip(cx,cy),lift)];N=[nrm(cx,cy)];C=[f(0,0)]
        for q in rings:
            for k in range(seg):
                g=2*np.pi*k/seg; u,v=np.cos(g)*q,np.sin(g)*q; tx,ty=(cx+u*rx,cy+v*ry) if free else clip(cx+u*rx,cy+v*ry); P.append(at(tx,ty,lift)); N.append(nrm(tx,ty)); C.append(f(u,v))
        put(P,N,C,fan(len(rings),seg),glow)
    def spot(pts,col,lift,hot=None,glow=0.):
        """a patch of any round-ish outline, laid on the bowl"""
        m=np.mean(pts,0); half=[(m+np.array(q))/2 for q in pts]; k=len(pts); hc=col if hot is None else hot
        put([at(*m,lift)]+[at(*q,lift) for q in half]+[at(*q,lift) for q in pts],[n]*(2*k+1),[hc]+[mix(hc,col,.35)]*k+[col]*k,fan(2,k),glow)
    def band(curve,th,col,lift0,lift1,steps=13,t0=-1.,t1=1.,b=bone,up_=1.):
        """a flat band along a lid, th(t) wide"""
        P=[];N=[];C=[];F=[]
        for i in range(steps):
            t=t0+(t1-t0)*i/(steps-1); y=curve(t); g=th(t)
            P+=[at(t*w,y-.02*up_,lift0),at(t*w*(1+g*.5*abs(t)**3),y+g*up_,lift1)]; N+=[nrm(t,y)]*2; C+=[col,col]
        for i in range(steps-1): F+=[(2*i,2*i+1,2*i+2),(2*i+1,2*i+3,2*i+2)]
        put(P,N,C,F,0.,b)
    def fold(curve,rad,col,sg,t0=-1.06,t1=1.06,out_=1.0,steps=11):
        """a soft fold of skin along a lid: it stands proud of the eye"""
        pts=[];rs=[]
        for i in range(steps):
            t=t0+(t1-t0)*i/(steps-1); tt=np.clip(t,-1,1); y=curve(tt)+sg*rad*out_; pts.append(at(t*w,y,.02+s["dome"]*.55*max(0,1-tt*tt)**.5,0.)); rs.append(r*rad*(.40+.60*np.sqrt(max(0,1-tt*tt*.92))))
        M.tube(pts,rs,bones,col,col,7); M.a[-1]=M.a[-1]*.0
    # light falls from the same side on both eyes
    def shine(px,py,q,lift=.10,g=.55,sq=1.): sx=px*out; disc(sx,py,q,q*sq,W1,lift,14,glow=g)
    # ---- the coat round the eye
    if kind not in("glow","person"): stain(M,c,r*max(w,h)*.9,r*max(w,h)*1.9,deep(coat,.66),s.get("socket",.45))
    if s.get("ring"): stain(M,c,r*1.15,r*2.0,hexc(s["ring"]) if isinstance(s["ring"],str) else s["ring"],.85)
    if kind!="glow":      # the closed lid waits behind the eye: the motion code takes the eye away to blink or sleep
        lc=mix(coat,lidc,.45); keep=s["dome"]; s["dome"]=keep*.55; fill(lambda tx,ty,q: mix(lc,deep(coat,.62),float(smooth(.0,-.9,ty/h))*.6),-.030,b=bones)
        yc=lambda t: -h*(.36-.20*t*t); steps=11; P=[];F=[]
        for i,t in enumerate(np.linspace(-.92,.92,steps)): g=.035+.075*(1-t*t)**.5; P+=[at(t*w*.96,yc(t)-g*.5,-.012),at(t*w*.96,yc(t)+g*.5,-.012)]
        for i in range(steps-1): F+=[(2*i,2*i+1,2*i+2),(2*i+1,2*i+3,2*i+2)]
        put(P,[n]*len(P),[ink]*len(P),F,0.,bones); s["dome"]=keep
    pale=np.clip(mix(iris,W1,.45),0,1); dk=mix(deep(iris,.34),INK,.35)
    if kind=="bead":
        night=mix(INK*.8,deep(iris,.22),.45)
        fill(lambda tx,ty,q: mix(night,iris,float(smooth(-.12,-.78,ty/h)*.80*smooth(0,.6,q))) if q<.99 else night*.7,.03)
        shine(-.24,.30,.23); shine(.26,-.30,.09,g=.3); shine(-.42,.02,.07,g=.3)
        fold(T,s["lid"],lidc,1); fold(B,s["low"],lidc,-1)
    elif kind=="almond":
        white=mix(iris,V(1,.97,.90),.72) if s.get("white") is None else s["white"]
        fill(lambda tx,ty,q: mix(white,deep(white,.62),float(smooth(-.1,h*.8,ty))) if q<.99 else deep(white,.5),.02)
        ir=s.get("ir",.74); disc(-.03,-.02,ir,ir,lambda u,v: mix(mix(iris,pale,.55*float(smooth(.1,-.7,v))),dk,float(smooth(.70,1.,np.hypot(u,v)))*.85+.35*float(smooth(.0,.6,v))),.045,20,(.45,.78,.86,1.))
        if s.get("pupil","slit")=="slit": disc(-.03,-.02,.135,.60,INK*.6,.065,10)
        else: disc(-.03,.0,.32,.34,INK*.6,.065,14)
        shine(-.24,.22,.12)
        band(T,lambda t:.10+.13*(1-t*t)**.5+.05*max(0,t),ink,.10,.12); band(B,lambda t:.05+.03*(1-t*t),ink,.05,.05,up_=-1.)
        P=[at(w*.94,T(.94)+.06,.10),at(w*1.42,h*.34,.05),at(w*1.0,-.06,.06)]; put(P,[n]*3,[ink]*3,[(0,1,2)])                       # the outer corner runs out in a point
        P=[at(-w*.92,.08,.08),at(-w*1.26,-h*.40,.05),at(-w*.88,-h*.30,.06)]; put(P,[n]*3,[ink]*3,[(0,1,2)])                     # and the inner one towards the nose
        fold(lambda t:T(t)+.17,s["lid"],lidc,1,-.95,1.1)
    elif kind=="bird":
        fill(lambda tx,ty,q: mix(iris,dk,float(smooth(.86,1.,q))) if q>.5 else pale,.03,(.5,.80,.94,1.)); pr=s.get("pr",.44); disc(0,0,pr,pr,INK*.6,.07,16)
        shine(-.22,.26,.15); shine(.20,-.24,.06,g=.3); skin_=s.get("skin",mix(coat,W1,.35)); skin_=hexc(skin_) if isinstance(skin_,str) else skin_
        fold(T,s["lid"],skin_,1); fold(B,s["low"],skin_,-1); band(T,lambda t:.05,ink,.08,.09)
        if s.get("ridge"):   # the shelf of the brow: a wedge that comes down towards the beak
            P=[];rs=[]
            for t in np.linspace(-1.25,1.45,8): P.append(at(t*w,T(np.clip(t,-1,1))+.20+.02*t,.10+s["dome"]*.5*max(0,1-(t*.7)**2),0.)); rs.append(r*.21*(.35+.65*np.sqrt(max(0,1-(t/1.5)**2))))
            rc=s.get("ridgec",deep(coat,.78)); rc=hexc(rc) if isinstance(rc,str) else rc; M.tube(P,rs,bones,rc,rc,6); M.a[-1]=M.a[-1]*.35
    elif kind=="soft":
        dark=mix(deep(iris,.42),INK,.30)
        fill(lambda tx,ty,q: mix(dark,mix(iris,pale,.25),float(smooth(.05,-.75,ty/h)*.9*smooth(0,.55,q))) if q<.99 else dark*.7,.03)
        disc(0,.04,.40,.27,INK*.55,.06,16); shine(-.28,.24,.17); shine(.28,-.24,.08,g=.3)
        band(T,lambda t:.09+.12*(1-t*t)**.5+.06*max(0,t),ink,.10,.12)
        for k,t in enumerate((.50,.74,.95)):   # lashes at the outer corner
            y=T(t); P=[at(t*w-.05,y+.05,.10),at(t*w+.05,y+.0,.10),at(t*w+.20+.05*k,y+.30-.07*k,.12)]; put(P,[n]*3,[ink]*3,[(0,1,2)])
        fold(lambda t:T(t)+.14,s["lid"],lidc,1); fold(B,s["low"],mix(lidc,coat,.4),-1)
    elif kind=="facet":
        hi=s.get("hi"); hi=hexc(hi) if isinstance(hi,str) else pale
        fill(lambda tx,ty,q: mix(deep(iris,.40),mix(iris,hi,float(smooth(-.1,-.9,ty/h))),float(smooth(.95,-.55,ty/h))) if q<.93 else (dk if q<.99 else ink),.03,(.40,.70,.92,1.0),24)
        for row in range(-3,4):      # a honeycomb of small lenses, lighter below, darker above
            for col in range(-3,4):
                tx,ty=(col+.5*(row%2))*.235,row*.235
                if (tx/w)**2+(ty/h)**2<.60: disc(tx,ty,.072,.072,mix(deep(iris,.62),mix(iris,W1,.55),float(smooth(.7,-.6,ty/h))),.055,6)
        shine(-.20,.46,.17,sq=1.35); shine(-.02,.68,.07)
        if s.get("lidded"): fold(T,.12,lidc,1)
    elif kind=="gold":
        fill(lambda tx,ty,q: mix(iris,pale,.5*float(smooth(.2,-.7,ty/h))) if q<.8 else mix(iris,dk,.55 if q<.99 else 1.),.03,(.45,.78,.92,1.),24)
        for k in range(10):   # flecks round the pupil
            g=2*np.pi*(k+.3)/10; disc(np.cos(g)*.52,np.sin(g)*.46,.05+.07*abs(np.cos(g)),.05+.07*abs(np.sin(g)),deep(iris,.55),.045,6)
        if s.get("pupil","bar")=="bar": spot([(np.cos(g)*.54,np.sin(g)*(.20+.05*np.cos(2*g))) for g in np.linspace(0,2*np.pi,18,endpoint=False)],INK*.6,.066)
        else: disc(0,0,.15,.62,INK*.6,.065,12)
        shine(-.24,.28,.14); band(T,lambda t:.07,ink,.09,.10); fold(T,s["lid"],lidc,1); fold(B,s["low"],lidc,-1)
    elif kind=="glow":
        shape=s.get("shape","round"); dark=s.get("dark",mix(INK,deep(coat,.25),.4)); hot=np.clip(mix(iris,W1,.62),0,1); bg=1.25
        fill(lambda tx,ty,q: dark*(.7 if q<.8 else 1.),.012,grow=1.30,b=bones)
        light=lambda u,v: mix(hot,iris,float(smooth(.25,.95,np.hypot(u,v))))
        if shape=="round": disc(0,0,.56,.58,light,.05,18,(.5,.8,1.),glow=1.)
        elif shape=="bar": disc(0,0,.78,.24,light,.05,18,(.5,.8,1.),glow=1.)
        elif shape=="tall": disc(0,0,.27,.74,light,.05,18,(.5,.8,1.),glow=1.)
        elif shape in("moon","smile"):
            sg=1 if shape=="smile" else -1; P=[];N=[];C=[];F=[]
            for i,t in enumerate(np.linspace(-1,1,13)): y=sg*(.34-.62*t*t); g=.24*(1-t*t)**.5+.015; P+=[at(t*.74,y-g,.05),at(t*.74,y,.06),at(t*.74,y+g,.05)]; N+=[n]*3; C+=[iris,hot,iris]
            for i in range(12):
                for j in(0,1): q=i*3+j; F+=[(q,q+1,q+3),(q+1,q+4,q+3)]
            put(P,N,C,F,1.)
        elif shape=="wedge":
            spot([(-.72,-.34),(-.68,-.06),(-.30,.14),(.10,.32),(.46,.46),(.80,.56),(.74,.20),(.56,-.10),(.10,-.34),(-.30,-.42)],iris,.06,hot,1.)
    elif kind=="doll":
        white=mix(iris,V(.99,.97,.95),.80) if s.get("white") is None else s["white"]
        fill(lambda tx,ty,q: mix(white,deep(iris,.55),float(smooth(-.2,h*.8,ty))) if q<.99 else deep(iris,.42),.02)
        rx,ry=.83,1.02
        disc(-.02,-.02,rx,ry,lambda u,v: mix(mix(iris,pale,.80*float(smooth(-.05,-.75,v))),deep(iris,.36),float(np.clip(smooth(-.05,.80,v)*.85+smooth(.82,.98,np.hypot(u,v))*.8,0,1))),.045,24,(.35,.62,.84,1.))
        disc(-.02,.06,.36,.50,mix(INK*.6,deep(iris,.2),.3),.065,18)
        shine(-.25,.40,.225,sq=1.15); shine(.26,-.38,.12,g=.35); shine(-.05,-.66,.06,g=.3)
        band(T,lambda t:.09+.13*(1-t*t)**.5+.05*max(0,t),ink,.10,.12)
        P=[at(w*.88,T(.88)+.12,.10),at(w*1.34,T(.88)+.30,.06),at(w*1.03,T(1.)-.04,.07)]; put(P,[n]*3,[ink]*3,[(0,1,2)])
        band(B,lambda t:.05*(1-t*t)**.5,deep(coat,.5),.04,.04,t0=-.8,t1=.95,up_=-1.)
    elif kind=="person":
        ink=s["lash"]; white=V(.95,.92,.91); her=s.get("her")
        fill(lambda tx,ty,q: mix(white,white*V(.70,.68,.80),float(smooth(-.1,h*.55,ty))) if q<.99 else white*V(.80,.72,.76),.02)
        disc(-.05,.02,.62,.82,lambda u,v: mix(mix(iris,pale,.70*float(smooth(.05,-.75,v))),deep(iris,.34),float(np.clip(smooth(-.10,.62,v)*.9+smooth(.80,.98,np.hypot(u,v))*.8,0,1))),.05,20,(.4,.68,.86,1.))
        disc(-.03,.03,.24,.36,mix(INK*.6,deep(iris,.2),.25),.07,14)
        shine(-.22,.27,.15,sq=1.15); shine(.18,-.40,.08,g=.3)
        band(T,lambda t:(.13 if her else .10)+(.15 if her else .11)*(1-t*t)**.5+(.10 if her else .05)*max(0,t),ink,.10,.12)
        P=[at(w*.88,T(.88)+.10,.10),at(w*(1.42 if her else 1.24),T(.88)+(.34 if her else .16),.06),at(w*1.03,T(1.)-.06,.07)]; put(P,[n]*3,[ink]*3,[(0,1,2)])
        band(B,lambda t:.06*(1-t*t)**.5,mix(ink,deep(coat,.6),.35),.04,.04,t0=-.35,t1=.92,up_=-1.)
        band(lambda t:T(t)+.40+.02*t,lambda t:.05*(1-t*t)**.5,deep(coat,.70),.03,.03,t0=-.75,t1=.95,b=bones)      # the crease over the lid
    if s.get("brow"):   # a tuft or ridge over the eye: only where the beast has one
        bt=s["brow"]; bc=s.get("browc",deep(coat,.6)); bc=hexc(bc) if isinstance(bc,str) else bc
        P=[at(t*w*1.05,h*1.12+.14+bt*t-.10*t*t,.10,0.) for t in np.linspace(-.9,1.1,7)]; M.tube(P,[r*q for q in(.05,.12,.15,.15,.13,.09,.03)],bones,bc,bc,6); M.a[-1]=M.a[-1]*.3
    return dict(c=c,n=n,x=x*out,up=up,out=out,r=r,tall=h/w,put=lambda lx,ly,lift: at(lx,ly,lift/r))

EYES.update(
    ewerlin=e("doll","#1f8f98"),
    nubbin=e("bead","#c98a3a",ring="#f4ecf8",size=.92),
    vaultail=e("almond","#ffb12e"),
    skarne=e("bird","#ffc23a",ridge=1,skin="#f2b23c"),
    jerrakan=e("soft","#b8742c"),
    thawbok=e("gold","#f0b43a"),
    gribble=e("facet","#e08a2a",hi="#ffe27a"),
    morrayne=e("glow","#ffa45a",shape="wedge"),
    clangour=e("gold","#e8b23c",size=1.25),
)
