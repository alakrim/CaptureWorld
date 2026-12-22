"""Core sculpting toolkit: SDF primitives -> smooth, skinned, vertex-coloured meshes -> .glb
Model space: Y up, facing -Z. Vertex colour is sRGB; UV.x = glow, UV.y = flutter."""
import json, struct, numpy as np
from skimage.measure import marching_cubes
import fast_simplification

def V(*a): return np.array(a, float)
def norm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def hexc(h): return np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])
def mix(a,b,t): return np.asarray(a)*(1-t)+np.asarray(b)*t
def smooth(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)

class Prim:
    """kind 'cone': a,b,ra,rb   kind 'ell': centre a, radii b, optional pitch (rotation about X)"""
    def __init__(s,kind,a,b,ra=0,rb=0,bone="root",part="body",k=.08,pitch=0,yaw=0,roll=0):
        s.kind,s.a,s.b,s.ra,s.rb,s.bone,s.part,s.k=kind,np.asarray(a,float),np.asarray(b,float),ra,rb,bone,part,k
        cx,sx,cy,sy,cz,sz=np.cos(pitch),np.sin(pitch),np.cos(yaw),np.sin(yaw),np.cos(roll),np.sin(roll)
        s.R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    def d(s,p):
        if s.kind=="cone":
            ab=s.b-s.a; t=np.clip(((p-s.a)@ab)/(ab@ab+1e-9),0,1)
            return np.linalg.norm(p-s.a-t[...,None]*ab,axis=-1)-(s.ra+(s.rb-s.ra)*t)
        q=(p-s.a)@s.R; k0=np.linalg.norm(q/s.b,axis=-1); k1=np.linalg.norm(q/(s.b*s.b),axis=-1)
        return k0*(k0-1)/(k1+1e-9)
    def bounds(s):
        if s.kind=="cone":
            r=max(s.ra,s.rb); return np.minimum(s.a,s.b)-r,np.maximum(s.a,s.b)+r
        r=max(s.b) if not np.allclose(s.R,np.eye(3)) else s.b
        return s.a-r,s.a+r

class Sculpt:
    def __init__(s): s.prims=[]; s.bones={}; s.extra=[]; s.anchor={}
    def bone(s,name,pos,parent=None): s.bones[name]=(np.asarray(pos,float),parent)
    def cone(s,a,b,ra,rb,bone,part="body",k=.08): s.prims.append(Prim("cone",a,b,ra,rb,bone,part,k))
    def ell(s,c,r,bone,part="body",k=.08,**kw): s.prims.append(Prim("ell",c,r,bone=bone,part=part,k=k,**kw))
    def tube(s,pts,rads,bones,part="body",k=.08):
        for i in range(len(pts)-1): s.cone(pts[i],pts[i+1],rads[i],rads[i+1],bones[i],part,k)
    def sdf(s,p):
        d=None
        for q in s.prims:
            e=q.d(p)
            if d is None: d=e; continue
            h=np.clip(.5+.5*(d-e)/q.k,0,1); d=d*(1-h)+e*h-q.k*h*(1-h)
        return d
    def grad(s,p,e=.004):
        return norm(np.stack([s.sdf(p+V(*o))-s.sdf(p-V(*o)) for o in np.eye(3)*e],-1))
    def surf(s,origin,dirn,maxd=3.):
        """last surface point walking outward from an interior point"""
        o=np.asarray(origin,float); dirn=norm(dirn); ts=np.linspace(0,maxd,160); v=s.sdf(o+ts[:,None]*dirn)
        ins=np.where(v<0)[0]
        if len(ins)==0: return o
        # stay in the first contiguous interior run
        run=ins[0]
        while run+1<len(v) and v[run+1]<0: run+=1
        return o+dirn*ts[run]
    def bake(s,tris,cell):
        lo=np.min([q.bounds()[0] for q in s.prims],0)-cell*3; hi=np.max([q.bounds()[1] for q in s.prims],0)+cell*3
        n=np.ceil((hi-lo)/cell).astype(int)+1
        g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*cell for i in range(3)],indexing="ij"),-1)
        vol=s.sdf(g.reshape(-1,3)).reshape(n)
        v,f,_,_=marching_cubes(vol,0,spacing=(cell,)*3); v=v+lo
        f=f[:,::-1]
        if len(f)>tris: v,f=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int64),1-tris/len(f)); v=v.astype(float)
        for _ in range(2): v=v-s.grad(v)*s.sdf(v)[:,None]*.9
        # skin weights: soft-min over primitives, summed per bone
        names=list(s.bones); D=np.stack([q.d(v) for q in s.prims],1); W=np.exp(-(D-D.min(1,keepdims=True))/.028)
        B=np.zeros((len(v),len(names)))
        for j,q in enumerate(s.prims): B[:,names.index(q.bone)]+=W[:,j]
        part=[s.prims[j].part for j in D.argmin(1)]; PW={}
        for j,q in enumerate(s.prims): PW[q.part]=PW.get(q.part,0)+W[:,j]
        tot=W.sum(1); PW={k:x/tot for k,x in PW.items()}
        n=s.grad(v)
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (np.einsum("ij,ij->i",fn,n[f[:,0]])>0).mean()<.5: f=f[:,::-1]
        return dict(v=v,f=f,n=n,w=B,part=part,pw=PW)

class Mesh:
    """accumulates triangles with colour/uv/skin"""
    def __init__(s,bones): s.names=list(bones); s.v=[];s.n=[];s.c=[];s.uv=[];s.j=[];s.w=[];s.f=[];s.count=0; s.a=[]
    def add(s,v,f,n,c,uv,bone=None,w=None,line=1.0):
        """line: outline weight 0..1 per vertex, stored in the colour alpha"""
        v=np.asarray(v,float); m=len(v); s.a.append(np.clip(np.ones(m)*line,0,1))
        if w is None:
            w=np.zeros((m,len(s.names)))
            if isinstance(bone,str): w[:,s.names.index(bone)]=1
            else:
                for b,x in bone.items(): w[:,s.names.index(b)]=x
        o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1)
        if ww.shape[1]<4: pad=4-ww.shape[1]; ww=np.pad(ww,((0,0),(0,pad))); o=np.pad(o,((0,0),(0,pad)))
        ww=ww/ww.sum(1,keepdims=True); o=np.where(ww>0,o,0)
        c=np.asarray(c,float); c=np.tile(c,(m,1)) if c.ndim==1 else c
        uv=np.asarray(uv,float); uv=np.tile(uv,(m,1)) if uv.ndim==1 else uv
        s.v.append(v);s.n.append(norm(n));s.c.append(np.clip(c,0,1));s.uv.append(uv);s.j.append(o);s.w.append(ww);s.f.append(np.asarray(f)+s.count);s.count+=m
    # ---- detail pieces
    def blade(s,base,d,side_n,L,W,bone,c0,c1,glow=0,flut=0,curl=.35,th=.3,rings=4,shape="flame"):
        """curved pointed tuft: flame, leaf, feather, fur. d=direction, side_n=surface normal it lies along"""
        d=norm(d); up=norm(side_n-d*np.dot(side_n,d)); r=np.cross(d,up); P=[];N=[];C=[];U=[]
        prof={"flame":[.55,1.,.72,.34],"leaf":[.3,.95,.85,.45],"feather":[.6,1.,.95,.7],"spike":[1.,.8,.55,.28]}[shape]
        for i in range(rings):
            t=i/rings; w=W*np.interp(t*3.999,range(4),prof) if rings!=4 else W*prof[i]
            c=base+d*L*t+up*L*curl*t*t
            for (x,y) in ((-1,0),(0,th),(1,0),(0,-th*.5)):
                P.append(c+r*w*x+up*w*y); N.append(r*x*.8+up*(y/th+.6)); C.append(mix(c0,c1,t**1.1)); U.append((glow*(.35+.65*t),flut*t))
        P.append(base+d*L+up*L*curl); N.append(up*.6+d*.6); C.append(c1); U.append((glow,flut)); F=[]
        for i in range(rings-1):
            for k in range(4):
                a,b=i*4+k,i*4+(k+1)%4; F+=[(a,b,a+4),(b,b+4,a+4)]
        tip=rings*4
        for k in range(4): F.append(((rings-1)*4+k,(rings-1)*4+(k+1)%4,tip))
        P=np.array(P);F=s._orient(P,np.array(F),np.array(N)); s.add(P,F,N,C,U,bone)
    def _orient(s,P,F,N):
        N=np.asarray(N); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,N[F].mean(1))<0
        F=F.copy(); F[bad]=F[bad][:,::-1]; return F
    def tube(s,pts,rads,bone,c0,c1,sides=7,glow=0,ridges=0,flut=0):
        pts=np.asarray(pts,float); n=len(pts); T=norm(np.gradient(pts,axis=0)); ref=V(1,0,0) if abs(T[0][0])<.8 else V(0,1,0); P=[];N=[];C=[];U=[]
        for i in range(n):
            a=norm(np.cross(T[i],ref)); b=np.cross(T[i],a); t=i/(n-1); rr=rads[i]*(1+ridges*(.5 if i%2 else -.5))
            for k in range(sides):
                q=2*np.pi*k/sides; o=a*np.cos(q)+b*np.sin(q); P.append(pts[i]+o*rr); N.append(o); C.append(mix(c0,c1,t)*(1-.18*ridges*(i%2)*4 if ridges else 1)); U.append((glow*t,flut*t))
        F=[]
        for i in range(n-1):
            for k in range(sides):
                a,b=i*sides+k,i*sides+(k+1)%sides; F+=[(a,b,a+sides),(b,b+sides,a+sides)]
        P.append(pts[-1]+T[-1]*rads[-1]);N.append(T[-1]);C.append(c1);U.append((glow,flut)); e=len(P)-1
        for k in range(sides): F.append(((n-1)*sides+k,(n-1)*sides+(k+1)%sides,e))
        P=np.array(P); s.add(P,s._orient(P,np.array(F),np.array(N)),N,C,U,bone)
    def ball(s,c,r,bone,col,glow=0,seg=8,ring=5,col2=None,flat=None):
        r=np.ones(3)*r; P=[];N=[];C=[]
        for i in range(ring+1):
            a=np.pi*i/ring
            for k in range(seg):
                b=2*np.pi*k/seg; o=V(np.sin(a)*np.cos(b),np.cos(a),np.sin(a)*np.sin(b)); P.append(c+o*r); N.append(o/r); C.append(mix(col,col2 if col2 is not None else col,i/ring))
        F=[]
        for i in range(ring):
            for k in range(seg):
                a,b=i*seg+k,i*seg+(k+1)%seg; F+=[(a,b,a+seg),(b,b+seg,a+seg)]
        P=np.array(P); s.add(P,s._orient(P,np.array(F),np.array(N)),N,C,(glow,0),bone)
    def crystal(s,base,d,L,W,bone,c0,c1,glow=.3,sides=5):
        d=norm(d); a=norm(np.cross(d,V(.31,.2,.93))); b=np.cross(d,a); P=[];N=[];C=[];U=[]
        ring=lambda t,w:[base+d*L*t+(a*np.cos(2*np.pi*k/sides)+b*np.sin(2*np.pi*k/sides))*w for k in range(sides)]
        R=[ring(-.1,W*.8),ring(.68,W)]; tip=base+d*L
        for k in range(sides):
            k2=(k+1)%sides
            for q,cs in (((R[0][k],R[0][k2],R[1][k2],R[1][k]),(c0,c0,mix(c0,c1,.6),mix(c0,c1,.6))),((R[1][k],R[1][k2],tip),(mix(c0,c1,.6),mix(c0,c1,.6),c1))):
                m=np.cross(q[1]-q[0],q[2]-q[0]); m=m if np.dot(m,q[0]-base-d*np.dot(q[0]-base,d))>0 else -m; m=norm(m); i0=len(P); sh=.88+.24*((k*7)%5)/4
                for x,cc in zip(q,cs): P.append(x);N.append(m);C.append(np.asarray(cc)*sh);U.append((glow,0))
                s._tmp=getattr(s,"_tmp",[]); s._tmp+=[(i0,i0+1,i0+2)]+([(i0,i0+2,i0+3)] if len(q)==4 else [])
        P=np.array(P);F=np.array(s._tmp);s._tmp=[]; s.add(P,s._orient(P,F,np.array(N)),N,C,U,bone)
    def eye(s,c,n,up,r,iris,bone,style="round"):
        """painted anime eye on a shallow dome"""
        n=norm(n); up=norm(up-n*np.dot(up,n)); x=np.cross(up,n); h=1.25 if style=="round" else .85; seg=16
        rad=[0,.42,.44,.78,.8,1.0]; col=[V(.05,.04,.07),V(.05,.04,.07),iris,mix(iris,V(1,1,1),.35),V(.07,.05,.08),V(.07,.05,.08)]
        P=[];N=[];C=[];F=[]
        for i,(q,cc) in enumerate(zip(rad,col)):
            for k in range(seg):
                a=2*np.pi*k/seg; lx,ly=np.cos(a)*q,np.sin(a)*q
                if style!="round" and ly>0: ly*=max(.25,1-.55*abs(lx+.25))
                P.append(c+x*lx*r+up*ly*r*h+n*r*.42*(1-q*q)); N.append(n+x*lx*.5+up*ly*.5); C.append(mix(cc,cc*.55,max(0,ly)*.8) if 1<i<4 else cc)
        for i in range(len(rad)-1):
            for k in range(seg):
                a,b=i*seg+k,i*seg+(k+1)%seg; F+=[(a,b,a+seg),(b,b+seg,a+seg)]
        P=np.array(P); s.add(P,s._orient(P,np.array(F),np.array(N)),N,C,(.12,0),bone)
        for ox,oy,q in ((-.3,.42,.26),(.3,-.3,.13)):
            m=c+x*ox*r+up*oy*r*h+n*r*.46; P=[m]+[m+(x*np.cos(a)+up*np.sin(a))*r*q for a in np.linspace(0,2*np.pi,9)[:-1]]
            P=np.array(P); N=np.tile(n,(9,1)); F=np.array([(0,1+k,1+(k+1)%8) for k in range(8)]); s.add(P,s._orient(P,F,N),N,V(1,1,1),(.6,0),bone)
    def arrays(s): return [np.concatenate(q) for q in (s.v,s.n,s.c,s.uv,s.j,s.w,s.f)]

def write_glb(path,mesh,bones=None,name="mesh",meta=None):
    v,n,c,uv,j,w,f=mesh.arrays(); buf=b"";views=[];acc=[]
    def put(a,ct,ty,target=None,mm=False,normd=False):
        nonlocal buf
        buf+=b"\0"*(-len(buf)%4); views.append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,**({"target":target} if target else {}))); buf+=a.tobytes()
        d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
        if normd: d["normalized"]=True
        if mm: d["min"]=a.min(0).tolist(); d["max"]=a.max(0).tolist()
        acc.append(d); return len(acc)-1
    at=dict(POSITION=put(v.astype("<f4"),5126,"VEC3",34962,True),NORMAL=put(n.astype("<f4"),5126,"VEC3",34962),
            COLOR_0=put((np.c_[c,alpha if len(alpha:=np.concatenate(mesh.a or [c[:0,0]]))==len(c) else np.ones(len(c))]*255).round().astype("u1"),5121,"VEC4",34962,normd=True),TEXCOORD_0=put(uv.astype("<f4"),5126,"VEC2",34962))
    nodes=[];g=dict(asset=dict(version="2.0",generator="captureworld sculpt"),scene=0)
    if bones:
        # where each vertex rests, so that painted strokes stick to the skin; the last number is how much paint it takes (none on eyes)
        names=list(bones); dull=np.where(j[:,0]==(names.index("eyes") if "eyes" in names else -1),0,1-np.clip(uv[:,0],0,1))
        hewn=getattr(mesh,"hewn",0)                             # 1: all of it is stone (above 1 in the file), 2: all but the bright leaves
        if hewn: dull=np.where((dull>.05)&((c.max(1)-c.min(1)<.52*c.max(1))|(hewn==1)),dull+1,dull)
        if getattr(mesh,"calm",None) in names: dull=np.where(j[:,0]==names.index(mesh.calm),dull*.25,dull)
        dull=dull*getattr(mesh,"stroke_k",1.)                   # how strongly the brush shows on this model
        q=np.c_[np.round(v*128)/128,dull].astype("<f4"); at["TEXCOORD_1"]=put(np.zeros((len(v),2),"<f4"),5126,"VEC2",34962); at["TEXCOORD_2"]=put(q[:,:2].copy(),5126,"VEC2",34962); at["TEXCOORD_3"]=put(q[:,2:].copy(),5126,"VEC2",34962)
        at["JOINTS_0"]=put(j.astype("<u2"),5123,"VEC4",34962); at["WEIGHTS_0"]=put(w.astype("<f4"),5126,"VEC4",34962)
    idx=put(f.astype("<u4").reshape(-1),5125,"SCALAR",34963)
    g["meshes"]=[dict(name=name,primitives=[dict(attributes=at,indices=idx,material=0)])]; g["materials"]=[dict(name="toon",doubleSided=False)]
    if bones:
        names=list(bones)
        for b in names:
            p,par=bones[b]; t=p-(bones[par][0] if par else 0); nodes.append(dict(name=b,translation=[float(x) for x in t]))
        for i,b in enumerate(names):
            if bones[b][1]: nodes[names.index(bones[b][1])].setdefault("children",[]).append(i)
        ibm=np.tile(np.eye(4,dtype="<f4"),(len(names),1,1))
        for i,b in enumerate(names): ibm[i,3,:3]=-bones[b][0]
        nodes.append(dict(name="Body",mesh=0,skin=0)); g["skins"]=[dict(joints=list(range(len(names))),inverseBindMatrices=put(ibm.reshape(-1,16),5126,"MAT4"),skeleton=0)]
        g["scenes"]=[dict(nodes=[0,len(names)])]
    else: nodes.append(dict(name=name,mesh=0)); g["scenes"]=[dict(nodes=[0])]
    g.update(nodes=nodes,accessors=acc,bufferViews=views); buf+=b"\0"*(-len(buf)%4); g["buffers"]=[dict(byteLength=len(buf))]
    js=json.dumps(g,separators=(",",":")).encode(); js+=b" "*(-len(js)%4)
    with open(path,"wb") as o: o.write(struct.pack("<III",0x46546C67,2,28+len(js)+len(buf))+struct.pack("<II",len(js),0x4E4F534A)+js+struct.pack("<II",len(buf),0x004E4942)+buf)
    return len(v),len(f)
