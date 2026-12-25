"""Soft shapes as distance fields, cut, joined and thickened like clay, then baked to small skinned meshes.
Every vertex says how much it takes of up to three dyes; the game mixes the real colours in (src/people/folk.gd)."""
import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification, paint, thin
from sculpt import V, norm, mix, smooth

# ---------------------------------------------------------------- the skeleton everybody shares
B={}
def _b(n,p,par): B[n]=(np.array(p,float),par)
_b("root",(0,.92,0),None); _b("spine",(0,1.03,.004),"root"); _b("chest",(0,1.18,.006),"spine"); _b("neck",(0,1.42,.01),"chest"); _b("head",(0,1.5,0),"neck")
for i,q in enumerate((-1,1)):
    _b(f"leg{i}u",(q*.1,.88,0),"root"); _b(f"leg{i}l",(q*.11,.48,-.01),f"leg{i}u"); _b(f"foot{i}",(q*.112,.095,.012),f"leg{i}l"); _b(f"toe{i}",(q*.116,.030,-.085),f"foot{i}")
    _b(f"coll{i}",(q*.035,1.365,0),"chest"); _b(f"arm{i}",(q*.190,1.345,0),f"coll{i}"); _b(f"arm{i}b",(q*.222,1.100,.010),f"arm{i}"); _b(f"hand{i}",(q*.236,.865,-.010),f"arm{i}b")
EYE=V(.0475,1.592,-.110)
_b("eyes",(0,EYE[1],EYE[2]),"head")
for i,q in enumerate((-1,1)): _b(f"eye{i}",(q*EYE[0],EYE[1],EYE[2]),"eyes")
# places in the face: a person's features sit here once, and moods move them later
_b("jaw",(0,1.505,-.070),"head"); _b("mouth",(0,1.524,-.116),"head"); _b("nose",(0,1.562,-.128),"head")
for i,q in enumerate((-1,1)): _b(f"smile{i}",(q*.024,1.524,-.108),"head"); _b(f"cheek{i}",(q*.062,1.552,-.070),"head"); _b(f"brow{i}",(q*.046,1.634,-.114),"head"); _b(f"ear{i}",(q*.112,1.585,.014),"head")
_b("belly",(0,1.055,-.055),"spine"); _b("bust",(0,1.262,-.075),"chest")
for i,q in enumerate((-1,1)): _b(f"lid{i}",(q*EYE[0],EYE[1],EYE[2]),"head")
_b("gape",(0,1.5245,-.120),"head"); _b("staff",(.254,.800,-.024),"hand1")      # a staff keeps upright whatever the hand does
NAMES=list(B); IX={n:i for i,n in enumerate(NAMES)}
DYES=["skin","blood","hair","iris","white","lash","top","top2","over","over2","leg","shoe","leather","metal","hat","accent"]

# ---------------------------------------------------------------- fields
class Field:
    def __init__(s,f,lo,hi): s.f=f; s.lo=np.asarray(lo,float); s.hi=np.asarray(hi,float)
    def __call__(s,p): return s.f(p)
    def join(s,o,k=.02):
        def f(p):
            a,b=s.f(p),o.f(p); j=k(p) if callable(k) else k; h=np.clip(.5+.5*(a-b)/j,0,1); return a*(1-h)+b*h-j*h*(1-h)
        return Field(f,np.minimum(s.lo,o.lo),np.maximum(s.hi,o.hi))
    def __or__(s,o): return s.join(o)
    def cut(s,o,k=.004):
        def f(p):
            a,b=s.f(p),-o.f(p); h=np.clip(.5-.5*(a-b)/k,0,1); return a*(1-h)+b*h+k*h*(1-h)
        return Field(f,s.lo,s.hi)
    def within(s,o,k=.004):
        def f(p):
            a,b=s.f(p),o.f(p); h=np.clip(.5-.5*(a-b)/k,0,1); return a*(1-h)+b*h+k*h*(1-h)
        return Field(f,np.maximum(s.lo,o.lo-.02),np.minimum(s.hi,o.hi+.02))
    def grow(s,r):
        """r: a thickness, or a function of the points"""
        g=r if callable(r) else (lambda p:r); m=.05 if callable(r) else abs(r); return Field(lambda p:s.f(p)-g(p),s.lo-m,s.hi+m)
    def slab(s,y0,y1,k=.004,tilt=0.):
        """only what lies between two heights; tilt lets the edge hang lower in front (above 0)"""
        return s.within(Field(lambda p:np.maximum(y0-(p[...,1]+tilt*p[...,2]),(p[...,1]+tilt*p[...,2])-y1),(-9,y0-.1,-9),(9,y1+.1,9)),k)
    def grad(s,p,e=.0035): return norm(np.stack([s.f(p+o)-s.f(p-o) for o in np.eye(3)*e],-1))
    def surf(s,o,d,reach=.5):
        o=np.asarray(o,float); d=norm(d); ts=np.linspace(0,reach,220); v=s.f(o+ts[:,None]*d); ins=np.where(v<0)[0]
        if len(ins)==0: return o
        r=ins[0]
        while r+1<len(v) and v[r+1]<0: r+=1
        return o+d*ts[r]

def _rot(pitch,yaw,roll):
    cx,sx,cy,sy,cz,sz=np.cos(pitch),np.sin(pitch),np.cos(yaw),np.sin(yaw),np.cos(roll),np.sin(roll)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def ell(c,r,pitch=0,yaw=0,roll=0):
    c=np.asarray(c,float); r=np.ones(3)*np.asarray(r,float); R=_rot(pitch,yaw,roll); m=r.max() if pitch or yaw or roll else r
    def f(p):
        q=(p-c)@R; k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/(k1+1e-9)
    return Field(f,c-m,c+m)
def cone(a,b,ra,rb):
    a,b=np.asarray(a,float),np.asarray(b,float); ab=b-a; m=max(ra,rb)
    def f(p): t=np.clip(((p-a)@ab)/(ab@ab+1e-9),0,1); return np.linalg.norm(p-a-t[...,None]*ab,axis=-1)-(ra+(rb-ra)*t)
    return Field(f,np.minimum(a,b)-m,np.maximum(a,b)+m)
def chain(P,R,k=.01):
    out=None
    for i in range(len(P)-1): c=cone(P[i],P[i+1],R[i],R[i+1]); out=c if out is None else out.join(c,k)
    return out
def join(fs,k=.02):
    out=None
    for x in fs:
        f,kk=x if isinstance(x,tuple) else (x,k); out=f if out is None else out.join(f,kk)
    return out
def box(c,h,r=.006,yaw=0,pitch=0,roll=0):
    c=np.asarray(c,float); h=np.asarray(h,float); R=_rot(pitch,yaw,roll); m=np.linalg.norm(h) if yaw or pitch or roll else h
    def f(p): q=np.abs((p-c)@R)-(h-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    return Field(f,c-m,c+m)
def wedge(a,half,y0,y1,z=.0,far=.6):
    """the open front of a coat: everything within `half` radians of direction a round the upright axis; half may depend on the height"""
    g=half if callable(half) else (lambda y:np.full(y.shape,float(half)))
    def f(p):
        x,zz=p[...,0],p[...,2]-z; r=np.hypot(x,zz)+1e-6; an=np.abs((np.arctan2(x,-zz)-a+np.pi)%(2*np.pi)-np.pi); d=(an-g(p[...,1]))*np.minimum(r,.16)
        return np.maximum(np.maximum(d,y0-p[...,1]),p[...,1]-y1)
    return Field(f,(-far,y0,-far),(far,y1,far))

# ---------------------------------------------------------------- the bare figure: clothes are cut on it, and it says which joint moves what
def limb(i):
    q=(-1,1)[i]; return dict(sho=V(q*.190,1.345,0),elb=V(q*.222,1.100,.010),wri=V(q*.236,.880,-.008),hip=V(q*.088,.890,.004),knee=V(q*.108,.490,-.010),calf=V(q*.111,.360,.010),ank=V(q*.112,.105,.012))
class Figure:
    def __init__(s):
        s.p=[]      # (field, bone, blend)
        a=lambda f,b,k=.05: s.p.append((f,b,k))
        a(ell((0,1.262,.004),(.152,.146,.112)),"chest"); a(ell((0,1.100,.004),(.120,.125,.094)),"spine",.06); a(ell((0,.955,.006),(.140,.100,.106)),"root",.05)
        for i,q in enumerate((-1,1)):
            L=limb(i); a(cone((q*.030,1.432,.016),(q*.150,1.352,.008),.046,.054),f"coll{i}",.045); a(ell((q*.068,.920,.050),(.068,.074,.060)),"root",.04)
            a(cone(L["sho"],L["elb"],.0475,.0380),f"arm{i}",.03); a(cone(L["elb"],mix(L["elb"],L["wri"],.35),.0375,.0390),f"arm{i}b",.02); a(cone(mix(L["elb"],L["wri"],.35),L["wri"],.0390,.0260),f"arm{i}b",.02); a(ell(L["wri"]+V(0,-.055,-.004),(.022,.062,.036)),f"hand{i}",.015)
            a(cone(L["hip"],L["knee"],.0920,.0600),f"leg{i}u",.04); a(cone(L["knee"],L["calf"],.0590,.0610),f"leg{i}l",.03); a(cone(L["calf"],L["ank"],.0610,.0390),f"leg{i}l",.02)
            a(ell(L["ank"]+V(q*.001,-.050,-.020),(.046,.044,.080)),f"foot{i}",.02); a(ell((q*.117,.034,-.115),(.050,.030,.050)),f"toe{i}",.02)
        a(cone((0,1.38,.018),(0,1.54,.012),.058,.050),"neck",.02)
    def part(s,*names,k=None):
        """the figure, or only the parts on joints that begin with one of the names"""
        return join([(f,k or b) for f,n,b in s.p if not names or n.startswith(names)])
    hint=None      # (points, triangles) of the cloth being baked
    def arms(s,p,d):
        """which points belong to an arm (d below 0: an arm is nearer). Below the armpit a sleeve hangs apart from the body, so a whole piece of cloth goes one way"""
        a=d<0
        if s.hint is None: return a&False      # straps, hems and buttons: cuffs ask for the arm by name
        if len(s.hint[0])!=len(p) or not np.array_equal(s.hint[0],p): return a
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        f=s.hint[1]; f=f[(p[f][:,:,1]<1.11).all(1)]; e=np.concatenate([f[:,:2],f[:,1:],f[:,[2,0]]]); _,c=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(p),len(p))),False)
        m=np.bincount(c,d+.0)/np.maximum(np.bincount(c),1); wide=np.bincount(c,np.abs(p[:,0])<.10)>0; both=wide&(np.bincount(c,np.abs(p[:,0])>.250)>4); return np.where((np.bincount(c)[c]>6)&~both[c],(m[c]<.012)&~wide[c],a&(p[:,1]>.875))
    def weights(s,p,sharp=.024,only=None):
        D=np.stack([f(p) for f,_,_ in s.p],-1); W=np.exp(-(D-D.min(-1,keepdims=True))/sharp); w=np.zeros((len(p),len(NAMES)))
        # a cuff hangs beside the hip and yet belongs to the arm alone, and a skirt never to a hand
        A=np.array([n.startswith(("arm","hand")) for _,n,_ in s.p]); low=smooth(1.25,1.18,p[:,1]); arm=s.arms(p,D[:,A].min(1)-D[:,~A].min(1)); W0=W.copy(); W[:,A]*=(1-low*~arm)[:,None]; W[:,~A]*=(1-low*arm)[:,None]
        for j,(f,n,_) in enumerate(s.p):
            if only is None or n.startswith(only): w[:,IX[n]]+=W[:,j]
        if only is not None:
            no=w.sum(1)<1e-4
            for j,(f,n,_) in enumerate(s.p):
                if n.startswith(only): w[no,IX[n]]+=W0[no,j]
        w/=w.sum(1,keepdims=True)+1e-12
        # a belly and a bust of their own, so that builds can differ
        g=np.exp(-(((p-B["belly"][0])/V(.105,.105,.085))**2).sum(1))*.85*(p[:,2]<.03); w=w*(1-g)[:,None]; w[:,IX["belly"]]+=g
        g=np.exp(-((np.abs(p[:,0])-.055)/.050)**2-((p[:,1]-1.262)/.055)**2-((p[:,2]+.085)/.060)**2)*.8*(p[:,2]<-.02); w=w*(1-g)[:,None]; w[:,IX["bust"]]+=g
        return w
FIG=Figure()

FACE=dict(jaw=((.075,.042,.062),.85),mouth=((.030,.020,.034),.55),nose=((.021,.026,.030),.95))
def face_weights(p):
    """the head, and the places in the face that a person's features pull at"""
    w=np.zeros((len(p),len(NAMES)))
    def put(n,r,k):
        g=k*np.exp(-(((p-B[n][0])/np.asarray(r))**2).sum(1)); w[:,IX[n]]=np.maximum(w[:,IX[n]],g)
    for n,(r,k) in FACE.items(): put(n,r,k)
    for i in(0,1): put(f"smile{i}",(.014,.012,.026),.75); put(f"cheek{i}",(.036,.034,.046),.85); put(f"brow{i}",(.034,.015,.034),.55); put(f"eye{i}",(.033,.023,.034),.80); put(f"ear{i}",(.024,.040,.034),.95)
    t=w.sum(1); w/=np.maximum(t,1)[:,None]; w[:,IX["head"]]=np.maximum(0,1-t); n=smooth(1.515,1.445,p[:,1]+p[:,2]*.35); w*=(1-n)[:,None]; w[:,IX["neck"]]+=n; c=smooth(1.40,1.36,p[:,1]); w*=(1-c)[:,None]; w[:,IX["chest"]]+=c
    return w

# ---------------------------------------------------------------- baking
def even(f,v,t,cell,keep=2,times=6):
    """let the corners slide along the surface until the triangles are well shaped, and stay exactly on it"""
    for _ in range(keep): v=v-f.grad(v)*np.clip(f(v),-cell,cell)[:,None]*.9
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); m=len(v); deg=np.bincount(e[:,0],minlength=m)[:,None].clip(1)
    for _ in range(times):
        L=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1); mean=np.stack([np.bincount(e[:,0],v[e[:,1],k],m) for k in range(3)],1)/deg; d=mean-v; n=f.grad(v); d-=n*(d*n).sum(1,keepdims=True)
        v=v+d*.45; v=v-f.grad(v)*np.clip(f(v),-cell,cell)[:,None]*.9
    return v
def march(f,cell,tris=None,keep=2):
    lo=f.lo-cell*3; hi=f.hi+cell*3; n=np.ceil((hi-lo)/cell).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*cell for i in range(3)]; vol=np.empty(n)
    for a in range(0,n[0],24):      # in slices: big pieces stay small in memory
        g=np.stack(np.meshgrid(ax[0][a:a+24],ax[1],ax[2],indexing="ij"),-1); vol[a:a+24]=f(g)
    v,t,_,_=marching_cubes(vol,0,spacing=(cell,)*3); v=v+lo; t=t[:,::-1]
    if tris and len(t)>tris: v,t=fast_simplification.simplify(v.astype(np.float32),t.astype(np.int64),1-tris/len(t),agg=3); v=v.astype(float)
    v=even(f,v,t,cell,keep)
    n_=f.grad(v); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
    if (np.einsum("ij,ij->i",fn,n_[t[:,0]])>0).mean()<.5: t=t[:,::-1]
    return v,t,n_

def clip(v,t,n,g,lip=.009):
    """take away what lies where g is below 0, along a true line through the triangles (a cut left to the marching is
    ragged), and fold a narrow edge of the cloth inward along it"""
    v=v.copy(); n=n.copy(); s=g(v).copy(); e=np.unique(np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1),axis=0)
    move={}
    for a,b in e:      # a crossing close to a corner takes the corner with it, so that no splinters are left
        if s[a]*s[b]<0:
            x=s[a]/(s[a]-s[b]); i,o,x=(a,b,x) if x<.5 else (b,a,1-x)
            if x<.22 and (i not in move or x<move[i][0]): move[i]=(x,o)
    for i,(x,o) in move.items(): v[i]=v[i]+(v[o]-v[i])*x; n[i]=norm(n[i]+(n[o]-n[i])*x); s[i]=0.
    V_=list(v); N_=list(n); made={}; F=[]; line=set(move)
    def cross(a,b):
        k=(min(a,b),max(a,b))
        if k not in made:
            x=s[a]/(s[a]-s[b]); made[k]=len(V_); V_.append(v[a]+(v[b]-v[a])*x); N_.append(norm(n[a]+(n[b]-n[a])*x)); line.add(made[k])
        return made[k]
    for tri in t:
        if not (s[tri]>0).any(): continue
        poly=[]
        for j in range(3):
            a,b=tri[j],tri[(j+1)%3]
            if s[a]>=0: poly.append(a)
            if s[a]*s[b]<0: poly.append(cross(a,b))
        F+=[(poly[0],poly[j],poly[j+1]) for j in range(1,len(poly)-1)]
    used={}
    for tri in F:
        for j in range(3):
            a,b=tri[j],tri[(j+1)%3]; k=(min(a,b),max(a,b)); used[k]=None if k in used else (a,b)
    low={}
    def under(a):
        if a not in low: low[a]=len(V_); V_.append(V_[a]-N_[a]*lip); N_.append(N_[a])
        return low[a]
    for d in used.values():
        if d and d[0] in line and d[1] in line: a,b=d; F+=[(b,a,under(a)),(b,under(a),under(b))]
    F=np.array(F,int); keep,F=np.unique(F,return_inverse=True); return np.array(V_)[keep],F.reshape(-1,3),np.array(N_)[keep]

class Cover:
    """what a piece hides from view: its solid shape, sampled, so that it can travel between processes"""
    def __init__(s,f,cell=.011):
        s.cell=cell; s.lo=f.lo-cell*2; n=np.ceil((f.hi+cell*2-s.lo)/cell).astype(int)+1; ax=[s.lo[i]+np.arange(n[i])*cell for i in range(3)]; s.vol=np.empty(n,np.float32)
        for a in range(0,n[0],24): s.vol[a:a+24]=f(np.stack(np.meshgrid(ax[0][a:a+24],ax[1],ax[2],indexing="ij"),-1))
    def __call__(s,p):
        from scipy.ndimage import map_coordinates
        return map_coordinates(s.vol,((p-s.lo)/s.cell).T,order=1,mode="constant",cval=1.)
    def under(s,v,n,reach=.015): return np.logical_or.reduce([s(v)<-.002]+[s(v-n*r)<-.0035 for r in np.arange(.007,reach+.001,.008)])
    def hides(s,v,n,f,reach=.015,margin=.018):
        """which faces lie wholly under this piece, and so far inside its edges that the eye cannot reach them from the side"""
        W=np.array([[.9,.05,.05],[.05,.9,.05],[.05,.05,.9],[1/3,1/3,1/3],[.48,.48,.04],[.04,.48,.48],[.48,.04,.48]])
        p=np.einsum("kj,mjx->mkx",W,v[f]).reshape(-1,3); q=norm(np.einsum("kj,mjx->mkx",W,n[f]).reshape(-1,3)); h=s.under(p,q,reach)
        a=norm(np.cross(q,V(.31,.9,.2))); b=np.cross(q,a)
        for d in(a,-a,b,-b):
            i=np.where(h)[0]; h[i]=s.under(p[i]+d[i]*margin,q[i],reach+.006)
        return h.reshape(len(f),len(W)).all(1)

class Piece:
    """one thing from the wardrobe"""
    layer=0; cover=None; reach=.015
    def on(s,layer,cover=None,reach=.015): s.layer=layer; s.reach=reach; s.cover=Cover(cover) if cover is not None else None; return s
    def __init__(s,name): s.name=name; s.v=[];s.n=[];s.c=[];s.w=[];s.f=[];s.dye=[];s.line=[];s.uv=[];s.brush=[]; s.keep=[]; s.trim=[]; s.count=0
    def add(s,v,f,n,k,dyes,w,line=1.,glow=0.,flut=0.,brush=1.,keep=0.,trim=9.):
        """k: how much of each dye (1 = the dye itself), one, two or three columns"""
        v=np.asarray(v,float); m=len(v); k=np.atleast_1d(np.asarray(k,float))
        k=np.tile(k,(m,1)) if k.ndim==1 and len(k)!=m else k.reshape(m,-1); k=np.pad(k,((0,0),(0,3-k.shape[1])))
        d=[DYES.index(x) for x in dyes]+[0,0]; s.dye.append(np.full(m,d[0]+16*d[1]+256*d[2],float))
        if callable(w): w=w(v)
        if isinstance(w,str): b=w; w=np.zeros((m,len(NAMES))); w[:,IX[b]]=1
        ones=np.ones(m)
        s.v.append(v); s.n.append(norm(n)); s.c.append(np.clip(k,0,2)); s.w.append(np.asarray(w,float)); s.f.append(np.asarray(f,int)+s.count); s.line.append(ones*line); s.uv.append(np.stack([ones*glow,ones*flut],1)); s.brush.append(ones*brush); s.keep.append(ones*keep); s.trim.append(ones*trim); s.count+=m; return s
    def clay(s,f,cell,tris,k,dyes,w=None,cut=None,**kw):
        """bake a field. k: dye amounts, or a function of (points, normals); w: joint weights, or a function of points"""
        v,t,n=march(f,cell,tris)
        if cut is not None: v,t,n=clip(v,t,n,cut)
        FIG.hint=(v,t); ww=FIG.weights(v) if w is None else (w(v) if callable(w) else w); kk=k(v,n) if callable(k) else k
        FIG.hint=None; s.add(v,t,n,kk,dyes,ww,**kw); return v,t,n
    def arrays(s): return [np.concatenate(x) for x in(s.v,s.n,s.c,s.w,s.f,s.dye,s.line,s.uv,s.brush)]

_ctx=None
def shade(piece,context=None,reach=.13):
    """how deep each vertex lies in shadow (above 0) or in the light (below 0), with the body and neighbours around it"""
    v,n,c,w,f,_,_,_,_=piece.arrays(); V_=[v];F_=[f];N_=[n]; k=len(v)
    for a,b,d in(context or []): V_.append(a);F_.append(b+k);N_.append(d);k+=len(a)
    ao=paint.occlusion(np.concatenate(V_),np.concatenate(N_),np.concatenate(F_),reach)
    ao=paint.smooth_verts(ao,np.concatenate(V_),np.concatenate(F_),2)[:len(v)]
    dark=smooth(.12,.80,ao)*.85; ny=n[:,1]; low=(1-smooth(-.75,.35,ny))*.30; hi=smooth(.25,1.,ny)*(1-dark)
    return np.clip(dark+low*(1-dark)-hi*.35,-1,1)

LIGHT=(.89,.40,.163,.053)      # how many of its triangles a piece keeps at each distance
def write(path,pieces,contexts,memory=None):
    """one file with everything: a JSON head, then plain arrays, deflated. memory: a file that keeps what was worked out for
    pieces that have not changed"""
    import json,struct,zlib,hashlib,pickle
    old=pickle.loads(memory.read_bytes()) if memory is not None and memory.exists() else {}; new={}
    mark=lambda *a: hashlib.md5(b"".join(np.ascontiguousarray(x).tobytes() for x in a)).hexdigest()
    def once(key,work):
        new[key]=old[key] if key in old else work(); return new[key]
    cov={g.name: mark(g.cover.vol,g.cover.lo,np.array([g.reach,g.layer])) for g in pieces if g.cover is not None}
    head=dict(bones=[[n,[round(float(x),5) for x in p],NAMES.index(par) if par else -1] for n,(p,par) in B.items()],dyes=DYES,pieces={}); blob=[]; at=0; total=0
    def put(a):
        nonlocal at
        b=a.tobytes(); blob.append(b); r=[at,len(b)]; at+=len(b); return r
    for p in pieces:
        v,n,c,w,f,dye,line,uv,br=p.arrays(); ctx=contexts(p.name); me=mark(v,n,c,w,f,np.concatenate(p.trim),np.concatenate(p.keep)); sh=once(("shade",me,mark(*[x for q in ctx for x in q])),lambda: shade(p,ctx)); o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1); ww=np.where(ww<.02,0,ww); ww/=ww.sum(1,keepdims=True); o=np.where(ww>0,o,0)
        ww=np.round(ww*255)/255; ww[:,0]+=1-ww.sum(1); Q=lambda a,s: (np.round(a*s)/s).astype("<f4")
        lods=[]
        if len(f)>260:
            face=p.name.split("_")[0] in("head","mouth","lines","eyes","brows")
            L=once(("thin",me,face,LIGHT),lambda: thin.levels(v,f,c,[len(f) if face else int(len(f)*LIGHT[0])]+[int(len(f)*x) for x in LIGHT[1:]],(.0035,.010,.022,.055),np.concatenate(p.trim),True)); f,lods=L[0],L[1:]
            used=np.unique(np.concatenate([g.reshape(-1) for g in L])); to=np.zeros(len(v),int); to[used]=np.arange(len(used)); f=to[f]; lods=[to[g] for g in lods]
        else: used=np.arange(len(v))
        v,n,c,dye,line,uv,br,sh,ww,o=[x[used] for x in(v,n,c,dye,line,uv,br,sh,ww,o)]
        lod=[[err,put(g[:,::-1].astype("<i4").reshape(-1))] for err,g in zip((.012,.035,.1),lods)]
        hid={}
        for g in pieces:
            if g.cover is None or g.layer<=p.layer or g.name.split("_")[0]==p.name.split("_")[0]: continue
            free=np.concatenate(p.keep)[used]<g.layer; H=once(("hid",me,cov[g.name]),lambda: [g.cover.hides(v,n,t,g.reach)&free[t].all(1) for t in[f]+lods])
            if H[0].sum()>=6: hid[g.name]=[put(np.packbits(h,bitorder="little")) for h in H]
        head["pieces"][p.name]=dict(hid=hid,n=len(v),v=put(Q(v,8192)),nr=put(Q(n,127)),c=put(np.c_[Q(c/2,255),Q(line,255)].astype("<f4")),uv=put(Q(uv,64)),uv2=put(np.c_[dye,Q(sh,127)].astype("<f4")),rest=put(np.c_[Q(v,128),Q(br,64)].astype("<f4")),b=put(o.astype("<i4")),w=put(ww.astype("<f4")),f=put(f[:,::-1].astype("<i4").reshape(-1)),lod=lod); total+=len(f)
    raw=b"".join(blob); js=json.dumps(head,separators=(",",":")).encode(); body=struct.pack("<I",len(js))+js+raw; z=zlib.compress(body,9)
    with open(path,"wb") as o: o.write(struct.pack("<I",len(body))+z)
    if memory is not None: memory.write_bytes(pickle.dumps(new))
    return total,len(z)
