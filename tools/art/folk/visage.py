"""Faces: one head, whose features are moved by the joints in it, and the eyes, brows and mouths that lie on it."""
import types
from field import *
import sculpt, eyes as old_eyes

def blush(p,c,r,k): return smooth(1.,.15,np.linalg.norm((p-np.asarray(c))/np.asarray(r),axis=-1))*k

def head_field():
    f=ell((0,1.632,.004),(.1130,.1230,.1230)).join(ell((0,1.582,-.026),(.0930,.0920,.0880)),.045)
    for q in(-1,1): f=f.join(cone((q*.060,1.549,.000),(q*.0155,1.4960,-.082),.0295,.0172),.038)
    f=f.join(ell((0,1.4955,-.0885),(.021,.015,.0165)),.022)                                                       # the chin
    for q in(-1,1): f=f.join(ell((q*.051,1.554,-.074),(.0325,.028,.031)),.028)                                      # cheeks
    for q in(-1,1): f=f.join(ell((q*.049,1.529,-.056),(.032,.034,.036)),.030)                                      # and no hollow below them
    f=f.join(ell((0,1.527,-.100),(.033,.023,.0205)),.022)                                                          # what the lips lie on
    f=f.join(ell((0,1.642,-.096),(.066,.018,.0215)),.030)                                                          # brow
    for q in(-1,1): f=f.cut(ell((q*.0475,1.594,-.1385),(.037,.0265,.0225)),.020)                                   # sockets
    f=f.join(cone((0,1.603,-.1075),(0,1.5665,-.1290),.0050,.0082),.016).join(ell((0,1.5625,-.1290),(.0102,.0088,.0100)),.008)
    for q in(-1,1): f=f.join(ell((q*.0098,1.5595,-.1210),(.0066,.0058,.0080)),.007)
    f=f.join(ell((0,1.5290,-.1165),(.0195,.0050,.0072)),.007).join(ell((0,1.5185,-.1145),(.0155,.0058,.0076)),.007)
    f=f.cut(ell((0,1.5240,-.1260),(.021,.0022,.0085)),.005)                                                        # the line between them
    for q in(-1,1): f=f.join(ell((q*.1165,1.588,.016),(.0125,.0325,.0215),0,q*.35,q*-.12),.010).cut(ell((q*.1290,1.592,.010),(.0095,.0205,.0125),0,q*.35,0),.006)
    return f.join(cone((0,1.355,.020),(0,1.545,.012),.0590,.0500),.024)

HEAD=head_field()
def head():
    p=Piece("head")
    def k(v,n):
        a=np.abs(v[:,0]); A=np.c_[a,v[:,1:]]
        b=np.maximum.reduce([blush(A,(.064,1.553,-.078),(.034,.024,.05),.34),blush(A,(0,1.560,-.137),(.016,.013,.014),.34),blush(A,(.120,1.588,.012),(.016,.034,.024),.42),blush(A,(0,1.5235,-.1225),(.0205,.0105,.012),.62)])
        dim=1-.10*blush(A,(.0475,1.612,-.110),(.036,.016,.03),1.)-.06*blush(A,(0,1.545,-.118),(.010,.010,.014),1.)
        return np.c_[(1-b)*dim,b*dim]
    p.clay(HEAD,.0046,2500,k,("skin","blood"),face_weights,brush=.25)
    v=p.v[-1]; near=lambda c,r: smooth(1.5,.7,np.linalg.norm((v-V(*c))/V(*r),axis=1)); p.line[-1]=1-.85*np.maximum(near((0,1.565,-.128),(.022,.03,.03)),near((0,1.524,-.118),(.03,.014,.02)))
    return p

class _Rec(sculpt.Mesh):
    """takes down what the eye painter draws"""
    def __init__(s): super().__init__(B); s.sort=[]
    def add(s,v,f,n,c,uv,bone=None,w=None,line=1.): super().add(v,f,n,c,uv,bone,w,line); s.sort.append(bone if isinstance(bone,str) else None)

def draw_eyes(name,r,mood,her,size=(1.,1.),slant=None,w=None,h=None):
    """the painter is asked four times, each time with another dye turned on, so its colours come apart into dyes"""
    p=Piece(name); v,t,n=march(HEAD,.0045,5200); skin=__import__("faces").Skin(types.SimpleNamespace(grad=HEAD.grad,sdf=HEAD),v,t); O,I=np.zeros(3),np.ones(3)
    runs=[]
    for iris,lash,coat in((O,O,O),(I,O,O),(O,I,O),(O,O,I)):
        M=_Rec(); M.add(v,t,n,np.tile(coat,(len(v),1)),(0,0),"head")
        for i,q in enumerate((-1,1)):
            c=HEAD.surf((q*EYE[0]*.55,EYE[1],0),norm(V(q*.225,0,-1))); c=V(q*EYE[0],EYE[1],0); c=HEAD.surf(V(q*EYE[0],EYE[1],-.02),V(0,0,-1)); nn=norm(HEAD.grad(c[None])[0]*.45+V(q*.18,0,-1))
            spec=dict(kind="person",arch=1,top=2.15,coat=coat,lash=lash,her=her); spec.update({k:x for k,x in dict(slant=slant,w=w,h=h).items() if x is not None})
            keep=old_eyes.INK; old_eyes.INK=lash*.6+(1-lash)*0; old_eyes.draw(M,skin,c,nn,r,iris,f"eye{i}",mood,V(0,c[1],0),spec,bones=f"lid{i}"); old_eyes.INK=keep
        runs.append(M)
    base=runs[0]
    for j in range(1,len(base.v)):
        c0=base.c[j]; k=[(m.c[j]-c0).mean(1) for m in runs[1:]]; white=c0.mean(1); f=base.f[j]-sum(len(x) for x in base.v[:j]); w=np.zeros((len(base.v[j]),len(NAMES)))
        for a in range(4): np.add.at(w,(np.arange(len(w)),base.j[j][:,a]),base.w[j][:,a])
        lid=k[2].max()>.05
        p.add(base.v[j],f,base.n[j],np.c_[k[0],white,k[1]] if not lid else np.c_[k[2],k[1]*2.2,0*white],("iris","white","lash") if not lid else ("skin","lash"),w,line=0.,glow=base.uv[j][:,0],brush=0.)
    return p

def on_skin(f,p,out=.0012):
    """the point of the face straight behind p"""
    q=f.surf(V(p[0],p[1],-.03),V(0,0,-1),.2); return q+V(0,0,-out)
def ribbon(p,f,pts,width,dye,k,w,lift=.0014,line=0.,round_=False):
    """a line painted on the face, tapering to both ends"""
    m=len(pts); P=[];N=[];F=[]; 
    for i,(x,y) in enumerate(pts):
        a=np.asarray(pts[max(i-1,0)],float); b=np.asarray(pts[min(i+1,m-1)],float); t=norm(b-a); s=np.array([-t[1],t[0]]); g=width[i] if hasattr(width,"__len__") else width*(.25+.75*np.sin(np.pi*(i+.5)/m))
        for e in(1,0,-1): q=on_skin(f,(x+s[0]*g*e,y+s[1]*g*e),lift+(.0016 if e==0 and round_ else 0)); P.append(q); N.append(norm(f.grad(q[None])[0]+V(0,e*.5 if round_ else 0,0)))
    for i in range(m-1):
        for j in(0,1): a=i*3+j; F+=[(a,a+1,a+3),(a+1,a+4,a+3)]
    P=np.array(P); N=np.array(N); F=np.array(F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,N[F].mean(1))<0; F[bad]=F[bad][:,::-1]
    p.add(P,F,N,np.tile(np.atleast_1d(k),(len(P),1)),(dye,) if isinstance(dye,str) else dye,w(P) if callable(w) else w,line=line,brush=0.); return p

BROWS=dict(soft=((.024,1.6305,.0026),(.040,1.6400,.0040),(.057,1.6405,.0034),(.074,1.6310,.0012)),
           strong=((.020,1.6290,.0046),(.038,1.6370,.0060),(.057,1.6400,.0050),(.077,1.6300,.0016)),
           fine=((.026,1.6330,.0016),(.041,1.6420,.0025),(.057,1.6425,.0021),(.072,1.6340,.0008)),
           bushy=((.017,1.6300,.0064),(.036,1.6370,.0082),(.056,1.6370,.0074),(.078,1.6260,.0034)),
           flat=((.022,1.6340,.0036),(.040,1.6370,.0046),(.058,1.6365,.0040),(.076,1.6320,.0014)))
def brows(name):
    p=Piece("brows_"+name); c=np.array(BROWS[name]); t=np.linspace(0,3,8); from_=lambda j: np.interp(t,np.arange(4),c[:,j])
    x,y,g=from_(0),from_(1),from_(2); y=y+.0010*np.sin(np.pi*t/3)
    for i,q in enumerate((-1,1)): ribbon(p,HEAD,[(q*a,b) for a,b in zip(x,y)],g,"hair",.72,f"brow{i}",.0016,round_=True)
    return p
def mouth_w(P):
    w=np.zeros((len(P),len(NAMES))); s=smooth(.006,.020,np.abs(P[:,0])); w[:,IX["mouth"]]=1-s
    for i in(0,1): w[:,IX[f"smile{i}"]]=np.where((P[:,0]>0)==(i==1),s,0)
    return w
def mouth(name="mouth",wide=.0215,curve=.10):
    p=Piece(name); ribbon(p,HEAD,[(x,1.5238+abs(x)**2*curve/.02) for x in np.linspace(-wide,wide,11)],.0021,("blood","lash"),(.40,.52),face_weights,.0010)
    # the open mouth: a dark bowl with teeth above and a tongue below, folded away until somebody speaks
    P=[];K=[]; rx,ry=.0165,.0150; top=1.5245; z=HEAD.surf(V(0,1.522,-.03),V(0,0,-1),.2)[2]-.0022; N=[]; rows=((.0,),(.55,),(1.,)); seg=16; P.append((0,top-ry*.45,z-.0004)); K.append((.30,.0,.14))
    for r in(.6,.92,1.):
        for a in np.linspace(0,2*np.pi,seg,endpoint=False):
            x,y=np.cos(a)*r,np.sin(a)*r; yy=top-ry*.45+(y*ry*.45 if y>0 else y*ry*.62); q=(x*rx,yy,z+abs(x)**2*.0042); P.append(q); K.append((.30,.0,.14) if r<.95 else (.50,0,.30))
    F=[(0,1+k,1+(k+1)%seg) for k in range(seg)]
    for i in range(2):
        for k in range(seg): a,b=1+i*seg+k,1+i*seg+(k+1)%seg; F+=[(a,b,a+seg),(b,b+seg,a+seg)]
    def lay(P,F,K,d):
        P=np.array(P,float); F=np.array(F); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F[fn[:,2]>0]=F[fn[:,2]>0][:,::-1]; p.add(P,F,np.tile(V(0,0,-1),(len(P),1)),np.array(K,float),d,"gape",line=0.,brush=0.)
    lay(P,F,K,("blood","white","lash"))
    xs=np.linspace(-.78,.78,7); P=[];F=[]
    for x in xs: yy=top-ry*.45+ry*.45*np.sqrt(1-x*x); P+=[(x*rx,yy-.0004,z-.0009+x*x*.0042),(x*rx,yy-.0036*np.sqrt(1-x*x*.8),z-.0009+x*x*.0042)]
    for i in range(6): a=2*i; F+=[(a,a+1,a+2),(a+1,a+3,a+2)]
    lay(P,F,[(0,.95,0)]*len(P),("blood","white","lash"))
    P=[(0,top-ry*.80,z-.0009)]+[(np.cos(a)*.0088,top-ry*.86+np.sin(a)*.0030,z-.0008) for a in np.linspace(0,2*np.pi,10,endpoint=False)]; lay(P,[(0,1+k,1+(k+1)%10) for k in range(10)],[(.95,.10,0)]*11,("blood","white","lash"))
    return p

def lines():
    """the years: beside the eyes, under them, from the nose down past the mouth"""
    p=Piece("lines")
    for q in(-1,1):
        for pts,w in((((.019,1.5600),(.031,1.5480),(.036,1.5330),(.035,1.5220)),.0011),(((.030,1.5610),(.044,1.5570),(.058,1.5610)),.0009),(((.0865,1.5930),(.0945,1.5975)),.0008),(((.0865,1.5870),(.0950,1.5850)),.0008)): ribbon(p,HEAD,[(q*x,y) for x,y in pts],w,("skin","blood"),(.62,.10),face_weights,.0012)
    ribbon(p,HEAD,[(x,1.6640-.0025*np.cos(x*60)) for x in np.linspace(-.036,.036,7)],.0008,("skin","blood"),(.72,.06),face_weights,.0012); return p
def pieces():
    out=[head(),mouth(),lines()]
    out+=[draw_eyes("eyes_calm",.0312,"calm",False),draw_eyes("eyes_bright",.0338,"calm",True),draw_eyes("eyes_gentle",.0312,"gentle",True),draw_eyes("eyes_keen",.0300,"gentle",False,slant=.10),draw_eyes("eyes_old",.0285,"sleepy",False)]
    return out+[brows(k) for k in BROWS]
