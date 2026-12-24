"""Sewing tools: tubes of cloth with folds, bands and straps that lie on whatever is worn, and how cloth hangs on the joints."""
from field import *
from scipy.interpolate import PchipInterpolator
TAU=2*np.pi
def ang(p,xc=0.,zc=0.): return np.arctan2(p[...,0]-xc,-(p[...,2]-zc))
def tube(prof,ripple=None,xc=0.,k=.006):
    """cloth hanging round a middle: rows of (height, half width, half depth, middle depth); ripple(angle, y) widens it in part"""
    q=np.array(sorted(prof),float); y=q[:,0]; g=[PchipInterpolator(y,q[:,i]) for i in(1,2,3)]; m=q[:,1:3].max()*1.35
    def f(p):
        t=np.clip(p[...,1],y[0],y[-1]); rx,rz,zc=(h(t) for h in g); d=np.stack([p[...,0]-xc,p[...,2]-zc],-1); r=1. if ripple is None else 1+ripple(np.arctan2(d[...,0],-d[...,1]),t); s=np.hypot(d[...,0]/rx,d[...,1]/rz); 
        a=(s-r)*np.minimum(rx,rz)*.95; b=np.maximum(y[0]-p[...,1],p[...,1]-y[-1]); h=np.clip(.5-.5*(a-b)/k,0,1); return a*(1-h)+b*h+k*h*(1-h)
    return Field(f,(xc-m,y[0]-.004,-m+q[:,3].min()),(xc+m,y[-1]+.004,m+q[:,3].max()))
def pleats(n,amp,y0,y1,phase=0.,sharp=1.):
    """folds that grow from nothing at y0 to amp at y1"""
    return lambda a,y: amp*smooth(y0,y1,y)*(np.sin(a*n+phase+.6*np.sin(a*2+phase))*.72+np.sin(a*(n*.5+1)+phase*2)*.28)
ARMS=[i for n,i in IX.items() if n.startswith(("arm","hand"))]
def hang(p,far=.62,shin=.55):
    """how a skirt follows: the hips at the top, more and more of each thigh below"""
    w=FIG.weights(p); y=p[:,1]; t=smooth(.94,.66,y); s=smooth(-.075,.075,p[:,0]); h=np.zeros_like(w); leg=t*far; low=smooth(.58,.30,y)*shin
    for i,k in((0,1-s),(1,s)): h[:,IX[f"leg{i}u"]]+=leg*k*(1-low); h[:,IX[f"leg{i}l"]]+=leg*k*low
    h[:,IX["root"]]+=1-leg; b=smooth(1.02,.92,y)*(1-smooth(.3,.6,w[:,ARMS].sum(1))); b=b[:,None]; g=w[:,IX["belly"]][:,None]; h*=1-g; h[:,IX["belly"]]+=g[:,0]; return w*(1-b)+h*b
def only(*names,sharp=.024): return lambda p: FIG.weights(p,sharp,names)
def trunk(p): return FIG.weights(p,.03,("chest","spine","root","coll","neck"))
def yoke(p):
    """what lies on the shoulders goes a little way with the arms"""
    a=FIG.weights(p,.03,("chest","spine","root","coll","neck")); b=FIG.weights(p,.03); return a*.72+b*.28

def out(f,a,y,o=(0,0),lift=0.,reach=None):
    """the outermost point of f in direction a at height y, seen from the middle o"""
    d=V(np.sin(a),0,-np.cos(a)); return f.surf(V(o[0],y,o[1]),d,reach or (.078 if abs(o[0])>.15 else .62))+d*lift
SEC=((-1.,-.45),(-.80,.85),(.80,.85),(1.,-.45)); FINE=((-1.,-.4),(0,1.),(1.,-.4))
def strip(p,P,N,width,thick,dye,k=1.,closed=False,w=None,line=.8,edge=.86,brush=1.,sec=None,flut=0.,keep=0.):
    """a band along P with its flat side to N; width and thick may change along it"""
    sec=sec or (FINE if np.max(width)<.0088 else SEC); P=np.asarray(P,float); N=norm(np.asarray(N,float)); m=len(P); W=np.ones(m)*width; H=np.ones(m)*thick; T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0); S=norm(np.cross(norm(T),N)); N=norm(np.cross(S,norm(T))); V_=[];M=[];K=[]; q=len(sec)
    for x,h in sec: V_.append(P+S*(W*x)[:,None]+N*(H*h)[:,None]); M.append(S*x*.9+N*(.35+max(h,0))); K.append(np.full(m,edge if abs(x)>.9 else 1.))
    V_=np.stack(V_,1).reshape(-1,3); M=np.stack(M,1).reshape(-1,3); K=np.stack(K,1).reshape(-1)*(k if np.isscalar(k) else np.repeat(k,q)); F=[]
    for i in range(m if closed else m-1):
        for j in range(q-1): a,b=i*q+j,((i+1)%m)*q+j; F+=[(a,a+1,b),(a+1,b+1,b)]
    if not closed: F+=[(0,j+1,j) for j in range(1,q-1)]+[((m-1)*q,(m-1)*q+j,(m-1)*q+j+1) for j in range(1,q-1)]
    F=np.array(F); fn=np.cross(V_[F[:,1]]-V_[F[:,0]],V_[F[:,2]]-V_[F[:,0]]); 
    if np.einsum("ij,ij->i",fn[:(q-1)*2],M[F[:(q-1)*2,0]]).sum()<0: F=F[:,::-1]
    p.add(V_,F,M,K,(dye,) if isinstance(dye,str) else dye,(w or FIG.weights)(V_) if w is None or callable(w) else w,line=line,brush=brush,flut=flut,keep=keep,trim=float(np.max(width))); return p
def ring(p,f,y,width,thick,dye,k=1.,n=22,o=(0,0),tilt=0.,a0=0.,a1=TAU,wave=0.,lift=0.,w=None,**kw):
    """a band round f at height y; tilt lowers the front, a0..a1 leaves a gap"""
    full=a1-a0>TAU-.01; A=np.linspace(a0,a1,n,endpoint=not full); Y=y-tilt*np.cos(A)+wave*np.sin(A*3); P=np.array([out(f,a,h,o,lift) for a,h in zip(A,Y)]); N=f.grad(P); N=norm(N*V(1,.35,1)); return strip(p,P,N,width,thick,dye,k,full,w,**kw)
def path(p,f,pts,width,thick,dye,k=1.,n=14,o=(0,0),lift=0.,closed=False,w=None,**kw):
    """a strap over f through places given as (angle, height)"""
    q=np.array(pts,float); t=np.linspace(0,1,len(q)); g=PchipInterpolator(t,q); tt=np.linspace(0,1,n); P=np.array([out(f,a,y,o,lift) for a,y in g(tt)]); return strip(p,P,f.grad(P),width,thick,dye,k,closed,w,**kw)
def knob(p,c,n,r,dye,k=1.,h=.5,seg=8,w=None,line=.35):
    """a button or a stud, facing n"""
    n=norm(n); a=norm(np.cross(n,V(.31,.9,.2))); b=np.cross(n,a); c=np.asarray(c,float); P=[c+n*r*h];M=[n];K=[1.12*k]
    for rr,hh,kk in((.72,.82*h,1.05),(1.,.1*h,.82)):
        for g in np.linspace(0,TAU,seg,endpoint=False): d=a*np.cos(g)+b*np.sin(g); P.append(c+d*r*rr+n*r*hh); M.append(n+d*rr); K.append(kk*k)
    F=[(0,1+j,1+(j+1)%seg) for j in range(seg)]+[x for j in range(seg) for x in((1+j,1+seg+j,1+(j+1)%seg),(1+(j+1)%seg,1+seg+j,1+seg+(j+1)%seg))]; P=np.array(P);F=np.array(F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    if (fn@n).sum()<0: F=F[:,::-1]
    p.add(P,F,M,K,(dye,),(w or FIG.weights)(P) if w is None or callable(w) else w,line=line,brush=.3); return p
def buckle(p,c,n,up,wd,ht,dye="metal",w=None):
    n=norm(n); u=norm(np.asarray(up)-n*(np.asarray(up)@n)); s=np.cross(u,n); A=np.linspace(0,TAU,12,endpoint=False); sq=lambda x: np.sign(x)*abs(x)**.55; P=[np.asarray(c)+s*wd*sq(np.cos(a))+u*ht*sq(np.sin(a)) for a in A]; strip(p,P,[n]*12,wd*.22,.0035,dye,1.,True,w,line=.4); return p
def tone(n,fold=None,v=None):
    """the painter's hand: lighter on top, darker in the hollow of a fold, a light line along its back"""
    t=.95+.09*np.clip(n[:,1],-1,1)
    if fold is not None: o=fold(v); t=t*(1+np.clip(o*34,-.20,.10))
    return t
def board(p,G,D,dye,k,w,line=1.,inner=.6,rim=.55):
    """a piece of cloth or leather cut clean: a closed board over the grid G (rows, columns, 3), D going through its thickness
    from the face that is seen. Its two faces and its edge are sewn apart, so the edge stays sharp."""
    R,C=G.shape[:2]; G=np.asarray(G,float); D=np.broadcast_to(D,G.shape); du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); N=norm(np.cross(du,dv))
    N=N*np.where((N*D).sum(-1,keepdims=True)>0,-1.,1.); deep=np.full((R,C,1),3.5); deep[[0,-1]]=1; deep[:,[0,-1]]=1; B_=G+D*deep      # thin at the edge; inside, the faces stand well apart, so that neither shows through the other from far off
    def add(P,M,F,ln,shade):
        fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,M[F].sum(1))<0; F[bad]=F[bad][:,::-1]; p.add(P,F,M,shade,(dye,),(w or FIG.weights)(P) if w is None or callable(w) else w,line=ln)
    Q=np.array([x for i in range(R-1) for j in range(C-1) for x in((i*C+j,i*C+j+1,(i+1)*C+j),(i*C+j+1,(i+1)*C+j+1,(i+1)*C+j))])
    kk=k(G.reshape(-1,3),N.reshape(-1,3)) if callable(k) else np.full(R*C,float(k))
    add(G.reshape(-1,3).copy(),N.reshape(-1,3),Q.copy(),line,kk); add(B_.reshape(-1,3).copy(),-N.reshape(-1,3),Q.copy(),inner,kk*.82)
    loop=[(0,j) for j in range(C)]+[(i,C-1) for i in range(1,R)]+[(R-1,j) for j in range(C-2,-1,-1)]+[(i,0) for i in range(R-2,0,-1)]; m=len(loop); mid=G.reshape(-1,3).mean(0)
    P=np.array([G[i,j] for i,j in loop]+[B_[i,j] for i,j in loop]); M=norm(P[:m]-mid); M=norm(M-N.reshape(-1,3).mean(0)*(M@N.reshape(-1,3).mean(0))[:,None]); M=np.concatenate([M,M])
    F=np.array([x for i in range(m) for x in((i,(i+1)%m,m+i),((i+1)%m,m+(i+1)%m,m+i))]); add(P,M,F,rim,kk[[i*C+j for i,j in loop]*2]*.9)
