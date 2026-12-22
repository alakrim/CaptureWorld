"""Shared helpers for the prop bakers: meshes with a second UV set, foliage cards, limbs, occlusion.
UV2 tells shaders/prop.gdshader how to surface a vertex: (0,0) plain colour, x>0 a cut-out card from
assets/props/foliage.png, x<0 painted grain from assets/props/paint.png (-x strength, y vertical stretch)."""
import json, struct, numpy as np
from sculpt import V, norm, mix, smooth, Mesh, hexc

class PMesh(Mesh):
    """sculpt.Mesh plus UV2. `paint` is applied to everything added while it is set."""
    def __init__(s,bones=("root",)): super().__init__(list(bones)); s.uv2=[]; s.paint=(0.,0.); s.two=[]
    def add(s,v,f,n,c,uv,bone="root",w=None,uv2=None,occ=1.):
        m=len(v); u=np.asarray(s.paint if uv2 is None else uv2,float); s.uv2.append(np.tile(u,(m,1)) if u.ndim==1 else u)
        s.two.append(np.full(len(f),occ)); super().add(v,f,n,c,uv,bone,w)
    def tris(s): return sum(len(f) for f in s.f)
    def add_lod(s,o,alpha=.5):
        """append a coarse stand-in; its vertices carry colour alpha 0.5 and world.gd turns them into a mesh LOD"""
        s.low=getattr(s,"low",{}); s.low.update({len(s.v)+i:alpha for i in range(len(o.v))})
        for k in ("v","n","c","uv","j","w","uv2","two"): getattr(s,k).extend(getattr(o,k))
        s.f+=[f+s.count for f in o.f]; s.count+=o.count

def write_prop(path,mesh,name="mesh"):
    v,n,c,uv,_,_,f=mesh.arrays(); uv2=np.concatenate(mesh.uv2); buf=b""; views=[]; acc=[]
    alpha=np.ones(len(c)); start=np.cumsum([0]+[len(x) for x in mesh.v])
    for i,a in getattr(mesh,"low",{}).items(): alpha[start[i]:start[i+1]]=a
    def put(a,ct,ty,target,mm=False,normd=False):
        nonlocal buf
        buf+=b"\0"*(-len(buf)%4); views.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=target)); buf+=a.tobytes()
        d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
        if normd: d["normalized"]=True
        if mm: d["min"]=a.min(0).tolist(); d["max"]=a.max(0).tolist()
        acc.append(d); return len(acc)-1
    at=dict(POSITION=put(v.astype("<f4"),5126,"VEC3",34962,True),NORMAL=put(n.astype("<f4"),5126,"VEC3",34962),
            COLOR_0=put((np.c_[c,alpha]*255).round().astype("u1"),5121,"VEC4",34962,normd=True),
            TEXCOORD_0=put(uv.astype("<f4"),5126,"VEC2",34962),TEXCOORD_1=put(uv2.astype("<f4"),5126,"VEC2",34962))
    idx=put(f.astype("<u4").reshape(-1),5125,"SCALAR",34963)
    g=dict(asset=dict(version="2.0",generator="captureworld props"),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],
           meshes=[dict(name=name,primitives=[dict(attributes=at,indices=idx,material=0)])],materials=[dict(name="toon",doubleSided=False)],accessors=acc,bufferViews=views)
    buf+=b"\0"*(-len(buf)%4); g["buffers"]=[dict(byteLength=len(buf))]
    js=json.dumps(g,separators=(",",":")).encode(); js+=b" "*(-len(js)%4)
    with open(path,"wb") as o: o.write(struct.pack("<III",0x46546C67,2,28+len(js)+len(buf))+struct.pack("<II",len(js),0x4E4F534A)+js+struct.pack("<II",len(buf),0x004E4942)+buf)
    return len(v),len(f)

# ---- colour
def ramp(stops,t):
    """stops: hex colours spread evenly over t in 0..1; t scalar or array"""
    cs=np.array([hexc(h) for h in stops]); x=np.clip(np.asarray(t,float),0,1)*(len(cs)-1); i=np.minimum(x.astype(int),len(cs)-2); q=(x-i)[...,None]
    return cs[i]*(1-q)+cs[i+1]*q

# ---- foliage
CELL={"leaf":(0,0),"small":(1,0),"needle":(0,1),"frond":(1,1)}
def cell_uv(cell,u,v):
    """u,v in 0..1 inside one atlas cell (v grows downwards), kept off the cell border"""
    i,j=CELL[cell]; return V((i+.012+.976*u)*.5,(j+.012+.976*v)*.5)
def quad(M,P,N,C,uv2,sway=0.,glow=0.,both=True,occ=.35):
    """four corners in order; both sides share normals, so a card shades like the mass it belongs to"""
    P=np.asarray(P,float); f=[(0,1,2),(0,2,3)]
    fn=np.cross(P[1]-P[0],P[2]-P[0])
    if np.dot(fn,np.mean(N,0))<0: f=[(0,2,1),(0,3,2)]
    if both: f=f+[t[::-1] for t in f]
    M.add(P,np.array(f),N,C,np.tile((glow,sway),(4,1)),uv2=np.asarray(uv2),occ=occ)
def fib(n,rng):
    i=np.arange(n)+.5; y=1-2*i/n; r=np.sqrt(1-y*y); a=i*2.39996+rng.uniform(0,6.3)
    return np.c_[r*np.cos(a),y,r*np.sin(a)]
def clump(M,c,r,n,rng,color,crown=None,size=1.,cell="leaf",sway=.3,squash=.78,tilt=.75,out=.82,both=True,tint=(1.,1.,1.)):
    """a rounded tuft of leaf cards. color(pos,dir)->rgb. crown=(centre,radius) softens normals over the whole tree."""
    c=np.asarray(c,float); C,R=crown if crown else (c,r)
    for d in fib(n,rng):
        d=norm(d+rng.normal(0,.22,3)); p=c+d*r*V(1,squash,1)*rng.uniform(out-.14,out+.1)
        if d[1]<-.55 and rng.random()<.45: continue
        face=norm(d+rng.normal(0,tilt,3)*.8)
        up=V(0,1,0)+rng.normal(0,.55,3); up=norm(up-face*np.dot(up,face)); side=np.cross(up,face)
        h=r*size*rng.uniform(.82,1.2)*.5
        P=[p+(side*x+up*y)*h+face*(.12*h if y<0 else 0) for x,y in ((-1,1),(1,1),(1,-1),(-1,-1))]
        N=[norm(norm((q-c)/V(1,squash,1))*.85+norm(q-C)*.35+V(0,.45,0)) for q in P]
        shade=rng.uniform(-.07,.07); col=[np.clip(color(q,norm(q-c),shade)*tint,0,1) for q in P]
        flip=rng.random()<.5; uv=[cell_uv(cell,(1-u) if flip else u,v) for u,v in ((0,0),(1,0),(1,1),(0,1))]
        quad(M,P,N,col,uv,sway,both=both)

# ---- lumps and limbs
_T=(1+5**.5)/2
ICO_V=norm(np.array([(-1,_T,0),(1,_T,0),(-1,-_T,0),(1,-_T,0),(0,-1,_T),(0,1,_T),(0,-1,-_T),(0,1,-_T),(_T,0,-1),(_T,0,1),(-_T,0,-1),(-_T,0,1)],float))
ICO_F=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
def ico(sub=0):
    v=list(ICO_V); f=ICO_F
    for _ in range(sub):
        mid={}; out=[]
        def m(a,b):
            k=(min(a,b),max(a,b))
            if k not in mid: mid[k]=len(v); v.append(norm(v[a]+v[b]))
            return mid[k]
        for a,b,c in f: ab,bc,ca=m(a,b),m(b,c),m(c,a); out+=[(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]
        f=np.array(out)
    return np.array(v),f
def lump(M,c,r,color,rng,sub=0,jit=.18,sway=0.,squash=1.,normal_up=0.,glow=0.):
    v,f=ico(sub); v=v*(1+rng.uniform(-jit,jit,len(v)))[:,None]; P=np.asarray(c,float)+v*r*V(1,squash,1)
    col=np.array([np.clip(color(p,d),0,1) for p,d in zip(P,norm(v))])
    M.add(P,f,norm(v+V(0,normal_up,0)),col,(glow,sway))
def octa(M,c,r,color,rng,jit=.15,squash=1.,sway=0.,glow=0.):
    v=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float)*(1+rng.uniform(-jit,jit,6))[:,None]
    f=np.array([(0,2,4),(4,2,1),(1,2,5),(5,2,0),(4,3,0),(1,3,4),(5,3,1),(0,3,5)]); P=np.asarray(c,float)+v*r*V(1,squash,1)
    col=np.array([np.clip(color(p,d),0,1) for p,d in zip(P,norm(v))]); M.add(P,M._orient(P,f,norm(v)),norm(v),col,(glow,sway))
def leafy(M,c,r,color,rng,cell="leaf",sub=0,squash=.8,sway=.15,tint=(1.,1.,1.)):
    """the heart of a tuft: a small solid whose facets carry the dense middle of the leaf picture"""
    if sub<0:
        v=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); f=np.array([(0,2,4),(4,2,1),(1,2,5),(5,2,0),(4,3,0),(1,3,4),(5,3,1),(0,3,5)])
    else: v,f=ico(sub)
    v=v*(1+rng.uniform(-.2,.2,len(v)))[:,None]; P=np.asarray(c,float)+v*r*V(1,squash,1); P=P[f].reshape(-1,3)
    d=norm(v)[f].reshape(-1,3); N=norm(d+V(0,.45,0)); F=np.arange(len(P)).reshape(-1,3)
    fn=np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3]); bad=np.einsum("ij,ij->i",fn,d[0::3]+d[1::3]+d[2::3])<0; F[bad]=F[bad][:,::-1]
    col=np.array([np.clip(color(p,q)*tint,0,1) for p,q in zip(P,d)])
    uv=np.array([cell_uv(cell,*((.5,.16),(.2,.72),(.8,.72))[i%3]) for i in range(len(P))])
    M.add(P,F,N,col,(0,sway),uv2=uv,occ=.3)
def spline(pts,k):
    """Catmull-Rom through pts, k steps per span"""
    p=np.asarray(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1],p[i],p[i+1],p[i+2]
        for t in np.arange(k)/k: out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(p[-2]); return np.array(out)
def limb(M,pts,rads,color,sides=7,ridge=0.,rng=None,sway=0.,glow=0.,cap=True):
    """tapered bent tube. color(pos,normal)->rgb; ridge makes lengthwise bark flutes"""
    pts=np.asarray(pts,float); n=len(pts); T=norm(np.gradient(pts,axis=0)); ref=V(1,0,0) if abs(T[0][0])<.8 else V(0,0,1)
    flute=1+ridge*(np.where(np.arange(sides)%2,1.,-1.)*(rng.uniform(.5,1.2,sides) if rng is not None else 1.))
    P=[];N=[];C=[]; a=norm(np.cross(T[0],ref))
    for i in range(n):
        a=norm(a-T[i]*np.dot(a,T[i])); b=np.cross(T[i],a)
        for k in range(sides):
            q=2*np.pi*k/sides; o=a*np.cos(q)+b*np.sin(q); p=pts[i]+o*rads[i]*flute[k]*(1+(rng.uniform(-.06,.06) if rng is not None else 0))
            P.append(p); N.append(o); C.append(np.clip(color(p,o)*(1+ridge*.5*(flute[k]>1)-ridge*.6*(flute[k]<1)),0,1))
    F=[]
    for i in range(n-1):
        for k in range(sides):
            a_,b_=i*sides+k,i*sides+(k+1)%sides; F+=[(a_,b_,a_+sides),(b_,b_+sides,a_+sides)]
    if cap:
        tip=len(P); P.append(pts[-1]+T[-1]*rads[-1]); N.append(T[-1]); C.append(np.clip(color(pts[-1],T[-1]),0,1))
        for k in range(sides): F.append(((n-1)*sides+k,(n-1)*sides+(k+1)%sides,tip))
    P=np.array(P); F=M._orient(P,np.array(F),np.array(N)); M.add(P,F,N,C,(glow,sway))

def ribbon(M,pts,sides_v,widths,colors,normals,sway=None,cell=None,glow=0.,both=True):
    """a bent strip (frond, blade, bough). pts along its length, sides_v the unit half-width axis per point.
    With a cell the atlas picture runs along it (u = length)."""
    n=len(pts); P=[];N=[];C=[];U=[];U2=[]
    for i in range(n):
        for s_ in (-1,1):
            P.append(pts[i]+sides_v[i]*widths[i]*s_); N.append(normals[i]); C.append(colors[i]); U.append((glow,0 if sway is None else sway[i]))
            U2.append(cell_uv(cell,i/(n-1),.5+.5*s_) if cell else V(*M.paint))
    F=[]
    for i in range(n-1): a=i*2; F+=[(a,a+1,a+3),(a,a+3,a+2)]
    P=np.array(P); F=M._orient(P,np.array(F),np.array(N))
    if both: F=np.vstack([F,F[:,::-1]])
    M.add(P,F,N,C,np.array(U),uv2=np.array(U2),occ=.4)

# ---- occlusion
def bake_ao(M,strength=1.,radius=1.5,ground=.5,tint=(.50,.60,.82),up=.0):
    """point-based ambient occlusion into vertex colours: shade goes darker, cooler, never grey"""
    v,n,c,uv,_,_,f=M.arrays(); wt=np.concatenate(M.two)
    a,b,d=v[f[:,0]],v[f[:,1]],v[f[:,2]]; fn=np.cross(b-a,d-a); area=np.linalg.norm(fn,axis=1)*.5*wt; fn=norm(fn); cen=(a+b+d)/3
    occ=np.zeros(len(v))
    for i in range(0,len(v),256):
        dv=cen[None]-v[i:i+256,None]; d2=(dv*dv).sum(-1); dist=np.sqrt(d2)+1e-6; dn=dv/dist[...,None]
        rec=np.clip((dn*n[i:i+256,None]).sum(-1)-.08,0,1); emit=np.abs((dn*fn[None]).sum(-1))
        k=area[None]*rec*emit/(np.pi*d2+area[None]+1e-9)*np.exp(-d2/(radius*radius))
        k[dist<.02]=0; occ[i:i+256]=k.sum(1)
    occ=(1-np.exp(-occ*1.4*strength))
    low=smooth(ground,0,v[:,1])*.55 if ground>0 else 0.
    occ=np.clip(np.maximum(occ,low),0,.85)*(1-np.clip(uv[:,0]*3,0,1))
    c=c*mix(np.ones(3),np.array(tint),occ[:,None])
    if up: c=np.clip(c*(1+up*np.clip(n[:,1],0,1))[:,None],0,1)
    s=0
    for i,x in enumerate(M.c): M.c[i]=c[s:s+len(x)]; s+=len(x)
