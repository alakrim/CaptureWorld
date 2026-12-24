#!/usr/bin/env python3
"""Carves the caves of data/caves.json into assets/world/caves/<id>.bin: one hollow shape out of rooms and ways, painted
and lit once for good (lamps with their shadows, light thrown back by the walls), plus what stands in it, the height of
the floor, how far the walls are and how bright it is, for everything that walks there.
    /opt/slot python3 tools/art/bake_caves.py [id ...]"""
import json, struct, zlib, sys, pathlib, numpy as np
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter, label, maximum_filter, minimum_filter
from skimage.measure import marching_cubes
import fast_simplification
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=ROOT/"assets/world/caves"; H=.5
hexc=lambda h: np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.
S=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)

class Noise:
    def __init__(s,seed,n=48):
        r=np.random.default_rng(seed); s.n=n; a=gaussian_filter(r.normal(size=(n,n,n)),1.,mode="wrap"); s.a=(a/a.std()*.42).astype(np.float32)
    def __call__(s,p): return map_coordinates(s.a,np.moveaxis(np.asarray(p,np.float32),-1,0)%s.n,order=1,mode="grid-wrap")

def seg(px,pz,path):
    """nearest point of a way seen from above: how far, and the floor there"""
    best=np.full(px.shape,1e9); y=np.zeros(px.shape)
    for a,b in zip(path[:-1],path[1:]):
        d=np.array([b[0]-a[0],b[1]-a[1]],float); L=max(d@d,1e-6); t=np.clip(((px-a[0])*d[0]+(pz-a[1])*d[1])/L,0,1)
        q=np.hypot(px-a[0]-d[0]*t,pz-a[1]-d[1]*t); m=q<best; best=np.where(m,q,best); y=np.where(m,a[2]+(b[2]-a[2])*t,y)
    return best,y

def strip(px,pz,path):
    """how far from a line of [x,z] points, seen from above (one point: a round pond)"""
    pts=path if len(path)>1 else path*2; return seg(px,pz,[[a[0],a[1],0] for a in pts])[0]

class Cave:
    def __init__(s,c):
        s.c=c; s.look=c["look"]; s.rng=np.random.default_rng(sum(map(ord,c["id"]))); s.n1=Noise(1); s.n2=Noise(2)
        xs,zs,ys=[],[],[]
        s.liquid=c.get("liquid",[]); s.sky=c.get("sky",[])      # sky: [x,z,radius,from y,to y], a hole in the roof
        for q in s.sky: ys+=[q[4]]
        for r in list(c["rooms"].values())+c.get("voids",[]): xs+=[r[0]-r[3],r[0]+r[3]]; zs+=[r[1]-r[4],r[1]+r[4]]; ys+=[r[2],r[2]+r[5]]
        for w in c["ways"]:
            for p in w[3]: xs+=[p[0]-w[1],p[0]+w[1]]; zs+=[p[1]-w[1],p[1]+w[1]]; ys+=[p[2],p[2]+w[2]]
        s.lo=np.floor(np.array([min(xs)-4,min(ys)-3,min(zs)-4])); s.hi=np.ceil(np.array([max(xs)+4,max(ys)+3,max(zs)+4]))
        s.dim=((s.hi-s.lo)/H).astype(int)+1; s.ax=[s.lo[i]+np.arange(s.dim[i])*H for i in range(3)]
        s.floor2(); s.carve()
    # ---- the floor, seen from above
    def floor_of(s,X,Z):
        num=np.zeros(X.shape); den=np.zeros(X.shape)+1e-12
        def add(d,f):
            nonlocal num,den
            w=np.exp(-np.clip(d,-1.5,14)*1.5); num=num+w*f; den=den+w
        for r in s.c["rooms"].values(): add((np.hypot((X-r[0])/r[3],(Z-r[1])/r[4])-1)*min(r[3],r[4]),r[2])
        for w in s.c["ways"]: d,y=seg(X,Z,w[3]); add(d-w[1],y)
        F=num/den; P2=np.stack([X*.13,Z*.13,0*X+3.3],-1); F=F+s.n1(P2)*.16+s.n2(P2*3.1)*.045
        for q in s.c["pools"]: k=np.hypot((X-q[0])/q[2],(Z-q[1])/q[3]); F=F-q[4]*S(1.12,.62,k)
        # a pit is a drop with its edge exactly where it is drawn; the ways named under "over" cross it on their own floor
        for q in s.c.get("pits",[]):
            P=np.array(q["edge"],float); inside=np.zeros(X.shape,bool)
            for a,b in zip(P,np.roll(P,-1,axis=0)):
                if a[1]!=b[1]: inside^=((a[1]>Z)!=(b[1]>Z))&(X<a[0]+(Z-a[1])/(b[1]-a[1])*(b[0]-a[0]))
            m=np.where(inside,S(0,.8,strip(X,Z,q["edge"]+q["edge"][:1])),0.)
            for path,w in q.get("over",[]): m=m*S(w,w+1.,strip(X,Z,path))
            F=F+(q["y"]+s.n1(P2)*.3-F)*m
        return F
    def bed(s,X,Z):
        """how deep the beds of the flowing liquids are cut"""
        cut=np.zeros(X.shape)
        for q in s.liquid: cut=np.maximum(cut,q.get("depth",.7)*S(1.3,.8,strip(X,Z,q["path"])/q["width"]))
        return cut
    def floor2(s):
        X,Z=np.meshgrid(s.ax[0],s.ax[2],indexing="ij"); s.F0=s.floor_of(X,Z); s.F=s.F0-s.bed(X,Z); gx,gz=np.gradient(s.F0,H); s.G=np.hypot(gx,gz)
    # ---- the hollow
    def hollow(s,p,full=True):
        x,y,z=p[...,0],p[...,1],p[...,2]; L=s.look; d=np.full(x.shape,9.); made=np.zeros(x.shape)
        for name,r in list(s.c["rooms"].items())+[("",r) for r in s.c.get("voids",[])]:      # voids carve air but lay no floor
            m=(np.abs(x-r[0])<r[3]+4)&(np.abs(z-r[1])<r[4]+4)
            if not m.any(): continue
            q=p[m]; hh=r[5]*.9; c=np.array([r[0],r[2]+r[5]*.1,r[1]]); R=np.array([r[3],hh,r[4]]); v=(q-c)/R
            if len(r)>6: k=((np.abs(v[:,0])**7+np.abs(v[:,2])**7)**(2/7)+np.where(v[:,1]>.25,(v[:,1]-.25)/.75,0)**2)**.5; e=(k-1)*min(R)*.8
            else: k0=np.linalg.norm(v,axis=1)+1e-6; k1=np.linalg.norm(v/R,axis=1)+1e-6; e=k0*(k0-1)/k1
            d[m]=smin(d[m],e,.8 if len(r)>6 else 1.5)
            if name in L["built"]: made[m]=np.maximum(made[m],S(1.4,.2,np.maximum(e,0)))
        for w in s.c["ways"]:
            dd,yf=seg(x,z,w[3]); m=dd<w[1]+4; hh=w[2]*.86; v=np.stack([dd[m]/w[1],(y[m]-yf[m]-w[2]*.14)/hh]); R=np.array([w[1],hh]); k0=np.hypot(*v)+1e-6; k1=np.hypot(v[0]/R[0],v[1]/R[1])+1e-6
            d[m]=smin(d[m],k0*(k0-1)/k1,1.3)
        # stone is never smooth: slow swells, chipped edges, and shelves that run level round every room
        n=s.n1(p*np.array([.17,.2,.17])+5.)*1.0+s.n2(p*np.array([.09,.13,.09])+3.)*.9+s.n2(p*.42)*.40+np.abs(s.n1(p*.27+9.))*-.55; near=d<3
        lay=(y+s.n2(p*np.array([.05,.02,.05]))*1.6)/1.55; lay=np.abs(lay-np.floor(lay)-.5)*2; lay=S(.2,.8,lay)-.5
        d=d+np.where(near,(n*L["rough"]+lay*L["ledge"])*(1-.93*made),0)
        for q in s.c["pillars"]:
            r=np.hypot(x-q[0],z-q[1]); m=r<q[2]*2.6+1.5
            if not m.any(): continue
            Fy=float(s.at_floor(q[0],q[1])); up=np.clip((y[m]-Fy)/7.,-.2,1.3); box=made[m]>.5
            R=np.where(box,q[2]*(1+.35*S(.3,.75,up)),q[2]*(.78+1.3*np.abs(up-.42)**1.6*2.2)+s.n2(p[m]*.5)*.25)
            e=np.where(box,np.maximum(np.abs(x[m]-q[0]),np.abs(z[m]-q[1])),r[m])-R; d[m]=-smin(-d[m],e,.45)
        for q in s.spikes:
            r=np.hypot(x-q[0],z-q[1]); m=r<q[3]+1.2
            if not m.any(): continue
            t=np.clip((y[m]-q[2])/q[4],-1,1) if q[4]>0 else np.clip((q[2]-y[m])/-q[4],-1,1); R=q[3]*np.clip(1-t,0,1.6)**1.35-.03; e=np.where(t<1,(r[m]-R)*.8,2.); d[m]=-smin(-d[m],e,.25)
        if full:
            under=y-s.at_floor(x,z); G=s.on_grid(s.G,x,z); steep=S(.8,1.8,G)      # a ledge's face is rock, not a smeared floor
            under=under*(1-steep+steep/np.sqrt(1+G*G))+steep*(s.n2(p*.45)*.5+np.abs(s.n1(p*.3+4.))*-.35)
            d=-smin(-d,under,.3-.2*made)
        for q in s.sky:
            e=np.maximum(np.hypot(x-q[0],z-q[1])-q[2]+s.n2(p*.3)*.9,np.maximum(q[3]-y,y-q[4])); d=smin(d,e,1.2)
        return d,made
    def on_grid(s,A,x,z): return map_coordinates(A,[(x-s.lo[0])/H,(np.asarray(z,float)-s.lo[2])/H],order=1,mode="nearest")
    def at_floor(s,x,z):
        x=np.asarray(x,float); r=map_coordinates(s.F,[np.atleast_1d((x-s.lo[0])/H),np.atleast_1d((np.asarray(z,float)-s.lo[2])/H)],order=1,mode="nearest"); return r if x.ndim else r[0]
    def carve(s):
        G=np.stack(np.meshgrid(*s.ax,indexing="ij"),-1).astype(np.float32); s.spikes=[]
        d,_=s.hollow(G)
        # cones hang where the roof is high and stand near the walls, away from where one walks
        roof=np.full(s.F.shape,-9.); air=d<0
        for i in range(s.dim[1]): roof=np.where(air[:,i],s.ax[1][i],roof)
        want=int(s.c["spikes"]*.028*(roof>-9).sum()*H*H); spots=[]
        way=np.full(s.F.shape,9.); X,Z=np.meshgrid(s.ax[0],s.ax[2],indexing="ij")
        for w in s.c["ways"]: way=np.minimum(way,seg(X,Z,w[3])[0])
        for _ in range(want*30):
            if len(spots)>=want: break
            i,j=s.rng.integers(0,s.dim[0]),s.rng.integers(0,s.dim[2]); h=roof[i,j]-s.F[i,j]; x,z=s.ax[0][i],s.ax[2][j]
            if h<4.2 or any(np.hypot(x-a[0],z-a[1])<2.0 for a in spots): continue
            L=min(h*.42,1.+s.rng.random()*3.2); r=.22+L*.16; spots.append((x,z)); s.spikes.append((x,z,roof[i,j]+.4,r,-L-.4))
            low=map_coordinates(d,[[i],[(s.F[i,j]+1.2-s.lo[1])/H],[j]],order=1)[0]
            if s.rng.random()<.55 and -2.6<low<-.5 and way[i,j]>2.2 and "cellar"!=s.room_of(x,z): s.spikes.append((x,z,s.F[i,j]-.2,r*1.25,L*.55+.3))
        s.D,s.made=s.hollow(G); s.D=np.clip(s.D,-6,3)
    def room_of(s,x,z):
        for n,r in s.c["rooms"].items():
            if np.hypot((x-r[0])/r[3],(z-r[1])/r[4])<1.15: return n
        return ""
    def d_at(s,p): return map_coordinates(s.D,[(p[:,i]-s.lo[i])/H for i in range(3)],order=1,mode="nearest")
    # ---- skin, paint and light
    def skin(s):
        v,f,_,_=marching_cubes(s.D,0,spacing=(H,)*3); v=v+s.lo; c=v[f].mean(1); area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1).sum()/2
        want=min(int(area/.21),60000); v,f=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int64),1-want/len(f),agg=4); v=v.astype(float)
        e=.35; g=np.stack([s.d_at(v+np.eye(3)[i]*e)-s.d_at(v-np.eye(3)[i]*e) for i in range(3)],1); n=-g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (np.einsum("ij,ij->i",fn,n[f[:,0]])>0).mean()<.5: f=f[:,::-1]; fn=-fn
        vn=np.zeros_like(v); [np.add.at(vn,f[:,i],fn) for i in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9; n=n*.45+vn*.55; n/=np.linalg.norm(n,axis=1,keepdims=True)
        # what no one can see from inside: pockets that hang together with nothing
        return v,f,n
    def paint(s,v,n):
        L=s.look; F=s.at_floor(v[:,0],v[:,2]); above=v[:,1]-F; up=n[:,1]; st=np.array([hexc(h) for h in L["stone"]]); so=np.array([hexc(h) for h in L["soil"]])
        t=np.clip(.5+s.n1(v*.11+2)*.55+s.n2(v*np.array([.05,.55,.05]))*.30+.18*S(2,8,above),0,1); c=np.where((t<.5)[:,None],st[0]+(st[1]-st[0])*(t*2)[:,None],st[1]+(st[2]-st[1])*(t*2-1)[:,None])
        c*=(1+.16*S(-.2,.9,up)-.10*S(.2,.9,-up))[:,None]
        g=np.clip(.5+s.n2(v*.23)*.7,0,1); ground=S(.35,.75,up)*S(1.1,.2,above+s.n1(v*.4)*.3); mk=map_coordinates(s.made,[(v[:,i]-s.lo[i])/H for i in range(3)],order=1); c=c+((so[0]+(so[1]-so[0])*g[:,None])-c)*(ground*(1-.5*mk))[:,None]
        wet=np.zeros(len(v))
        for q in s.c["pools"]: wet=np.maximum(wet,S(1.7,1.05,np.hypot((v[:,0]-q[0])/q[2],(v[:,2]-q[1])/q[3])))
        moss=np.clip((s.n1(v*.19+7)-.35)*2.2+wet*.55,0,1)*S(-.15,.45,up)*L["damp"]*1.5; moss=np.clip(moss,0,.85)*(1-mk*.6); c=c+(hexc(L["moss"])*(.8+.4*g)[:,None]-c)*moss[:,None]
        c*=(1-.35*wet*S(.6,0,above))[:,None]; return np.clip(c,0,1),mk
    def light(s,p,n,rough=False):
        """what every lamp gives here: near, far, turned towards it or away, and whether stone stands between"""
        out=np.zeros((len(p),3)); day=np.zeros(len(p)); q=p+n*.3 if n is not None else p
        for k,x,z,h,col,pw,reach in s.c["lamps"]+s.shine():
            L=np.array([x,float(s.at_floor(x,z))+h,z]); d=L-q; r=np.linalg.norm(d,axis=1); m=np.where(r<reach)[0]
            if not len(m): continue
            dr=d[m]/np.maximum(r[m],.05)[:,None]; a=1/(1+(r[m]/(reach*.30))**2)*S(1,.35,r[m]/reach)
            if n is not None: a=a*(.30+.70*np.clip((dr*n[m]).sum(1)*.85+.15,0,1))
            seen=np.ones(len(m)); N=6 if rough else 16
            for i in range(1,N):
                t=i/N; gap=-s.d_at(q[m]+d[m]*t); stop=np.clip(r[m]*(1-t),0,9)      # the lamp may hang close to a wall itself
                seen=np.minimum(seen,np.where(stop<.9,1,np.clip(gap/(.16*np.minimum(r[m]*t,r[m]*(1-t))+.05)+.35,0,1)))
            a=a*seen*pw
            if k in("day","shaft"): day[m]+=a
            else: out[m]+=a[:,None]*hexc(col)
        return out,day
    def shine(s):
        """a lamp every few metres along a glowing liquid, so that it lights the stone about it"""
        out=[]
        for q in s.liquid:
            if not q.get("light"): continue
            col,pw,reach=q["light"]; P=np.array(q["path"],float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
            for t in np.arange(min(2.,L[-1]/2),L[-1]+.01,6.): out.append(["glow",float(np.interp(t,L,P[:,0])),float(np.interp(t,L,P[:,1])),.9,col,pw,reach])
        return out
    def shade(s,p,n):
        ao=np.zeros(len(p)); w=0
        for t,k in((.5,1.),(1.,.9),(2.,.7),(3.6,.5)): ao+=k*np.clip(-s.d_at(p+n*t)/(t*.72),0,1); w+=k
        return ao/w
    def bounce(s,v,L,day,col):
        """light that the walls throw back, kept in lumps of a metre and a half"""
        C=1.5; dim=((s.hi-s.lo)/C).astype(int)+2; i=((v-s.lo)/C).round().astype(int).clip(0,dim-1); k=np.ravel_multi_index(i.T,dim); E=np.c_[L*col,day*col.mean(1)]
        num=np.stack([np.bincount(k,E[:,j],np.prod(dim)).reshape(dim) for j in range(4)],-1); den=np.bincount(k,minlength=np.prod(dim)).reshape(dim).astype(float)
        num=np.stack([gaussian_filter(num[...,j],1.7) for j in range(4)],-1); den=gaussian_filter(den,1.7); s.B=num/(den[...,None]+.02); s.BC=C
    def thrown(s,p): return np.stack([map_coordinates(s.B[...,j],[(p[:,i]-s.lo[i])/s.BC for i in range(3)],order=1,mode="nearest") for j in range(4)],1)
    # ---- what stands in it
    def dress(s):
        V,N,C,K,F,at=[],[],[],[],[],0; T=[list(t)+[1.]*(5-len(t))+[0.]*(6-max(5,len(t))) for t in s.c["things"]]
        for n,x,z,yaw,sc,lift in T:
            g=prop(n)
            if g is None: print("  no prop",n); continue
            v,nn,c,f,glow=g; a=np.radians(yaw); R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); y=min(float(s.at_floor(x+dx,z+dz)) for dx,dz in((0,0),(.5*sc,0),(-.5*sc,0),(0,.5*sc),(0,-.5*sc)))
            if lift=="roof":      # its top just inside the stone above
                ys=np.arange(float(s.at_floor(x,z))+1.,s.hi[1],.25); over=np.nonzero(s.d_at(np.stack([np.full(len(ys),x),ys,np.full(len(ys),z)],1))>0)[0]
                if not len(over): print(f"  {s.c['id']}: no roof over {n} at {x},{z}"); continue
                y=float(ys[over[0]])+.35-float(v[:,1].max())*sc; low=y+float(v[:,1].min())*sc-float(s.at_floor(x,z))
                if v[:,1].min()<-1 and low<2.4: print(f"  {s.c['id']}: {n} at {x},{z} would hang {low:.1f} m over the floor"); continue
            else: y+=float(lift)
            V.append(v@R.T*sc+np.array([x,y-.03,z])); N.append(nn@R.T); C.append(c); K.append(glow); F.append(f+at); at+=len(v)
        if not V: return None
        return np.concatenate(V),np.concatenate(N),np.concatenate(C),np.concatenate(K),np.concatenate(F)
    def scatter(s):
        """small stones and pale fungus along the foot of the walls, thick near the light that feeds them"""
        r=s.rng; out=[]; lit=[(l[1],l[2]) for l in s.c["lamps"] if l[0]=="fungus"]; n=int((s.walk>.6).sum()*H*H/17*s.look.get("strew",1.))
        ij=np.argwhere((s.walk>.35)&(s.walk<1.5)); r.shuffle(ij)
        for i,j in ij:
            if len(out)>=n: break
            x,z=s.ax[0][i],s.ax[2][j]
            if z>4 or any(strip(x,z,q["path"])<q["width"]+.6 for q in s.liquid) or any(np.hypot(x-o[1],z-o[2])<2.2 for o in out) or any(np.hypot(x-t[1],z-t[2])<1.6 for t in s.c["things"]+s.c["ore"]): continue
            f=any(np.hypot(x-a,z-b)<8 for a,b in lit)
            out.append(["toadstool" if f and r.random()<.7 else ("scree" if r.random()<.45 else "rock_a"),float(x),float(z),float(r.random()*360),float(.35+.35*r.random() if f else .3+.3*r.random())])
        return out

def unreachable(s,c):
    """the game's one metre grid (Caves._grid) walked from the mouth: what of the things to be found stays out of reach"""
    w=np.clip(np.round(s.walk*16)+128,0,255); g=w[:s.dim[0]//2*2:2,:s.dim[2]//2*2:2]>=137; lb,_=label(g)
    cell=lambda x,z: (int(x-s.lo[0]+.5),int(z-s.lo[2]+.5)); start=lb[cell(0,0)]; xs,zs=np.ogrid[:g.shape[0],:g.shape[1]]
    goals={k:c[k][:2] for k in("heart","chest","cache")}; goals["the named one"]=[c["elite"]["x"],c["elite"]["z"]]
    for i,l in enumerate(c["lairs"]): goals[f"lair {i} ({l[0]})"]=l[1:3]
    for i,o in enumerate(c["ore"]): goals[f"find {i} ({o[0]})"]=o[1:3]
    lost=[]
    for k,(x,z) in goals.items():
        i,j=cell(x,z)
        if not ((lb==start)&((xs-i)**2+(zs-j)**2<=4)).any(): lost.append(f"{k} at {x},{z}")
    return lost

_props={}
def prop(n):
    if n in _props: return _props[n]
    p=ROOT/f"assets/props/{n}.glb"
    if not p.exists(): _props[n]=None; return None
    b=p.read_bytes(); jl=struct.unpack("<I",b[12:16])[0]; g=json.loads(b[20:20+jl]); d=b[28+jl:]; T={5126:"<f4",5121:"u1",5125:"<u4"}; K={"VEC3":3,"VEC2":2,"VEC4":4,"SCALAR":1}
    def get(i): a=g["accessors"][i]; q=g["bufferViews"][a["bufferView"]]; return np.frombuffer(d,T[a["componentType"]],a["count"]*K[a["type"]],q["byteOffset"]).reshape(a["count"],-1).astype(float)
    q=g["meshes"][0]["primitives"][0]; A={k:get(i) for k,i in q["attributes"].items()}; f=get(q["indices"]).astype(int).reshape(-1,3); al=A["COLOR_0"][:,3]/255; u=A["TEXCOORD_1"]
    keep=(al[f[:,0]]>.75)&(u[f[:,0],0]<=0); f=f[keep]; use=np.unique(f); m=np.zeros(len(al),int); m[use]=np.arange(len(use)); c=A["COLOR_0"][use,:3]/255
    if n in("rock_a","rock_b","scree"): c=c*np.array([.62,.60,.62])
    _props[n]=(A["POSITION"][use],A["NORMAL"][use],c,m[f],A["TEXCOORD_0"][use,0]); return _props[n]

def flow(s,q,total):
    """the face of a flowing liquid: it follows the fall of the floor, in half metre squares, the banks hiding its edge"""
    P=np.array(q["path"],float); w=q["width"]; lo=P.min(0)-w*1.4; hi=P.max(0)+w*1.4; xs=np.arange(lo[0],hi[0]+.5,.5); zs=np.arange(lo[1],hi[1]+.5,.5); X,Z=np.meshgrid(xs,zs,indexing="ij")
    D=strip(X,Z,q["path"])/w; near=D<1.3; keep=near[:-1,:-1]&near[1:,:-1]&near[:-1,1:]&near[1:,1:]
    ix=np.arange(X.size).reshape(X.shape); f=[]
    for i,j in zip(*np.nonzero(keep)): a,b,c_,d=ix[i,j],ix[i+1,j],ix[i+1,j+1],ix[i,j+1]; f+=[[a,c_,b],[a,d,c_]]
    f=np.array(f); use=np.unique(f); m=np.zeros(X.size,int); m[use]=np.arange(len(use)); f=m[f]; x,z,D=X.ravel()[use],Z.ravel()[use],D.ravel()[use]
    y=s.on_grid(s.F0,x,z)-.25; pv=np.stack([x,y,z],1); n=np.tile([0.,1,0],(len(pv),1))
    hot,crust=hexc(q["colour"]),hexc(q["crust"]); col=hot+(crust-hot)*S(.55,1.05,D)[:,None]
    L,day=s.light(pv+[0,.1,0],n); RGB,DAY=total(L,day,s.thrown(pv),np.ones(len(pv))); return pv,n,col,np.full(len(pv),192.+50*q.get("glow",0.)),RGB,DAY,f
def fall(s,q):
    """what comes in through the hole, laid over the picture by shaders/shaft.gdshader: rain (kind 0), the beam (1) and
    the sky seen at the top (2), which no fog dims and which follows the time of day"""
    x,z,r,_,top=q[:5]; rng=np.random.default_rng(int(abs(x*7+z))+1); V,N,C,K,F=[],[],[],[],[]
    def quad(pts,n,col,kind):
        a=len(V); V.extend(pts); N.extend([n]*4); C.extend(col); K.extend([kind]*4); F.extend([[a,a+1,a+2],[a,a+2,a+3]])
    for i in range(q[5] if len(q)>5 else 150):      # streaks of rain
        a=rng.uniform(0,6.3); d=np.sqrt(rng.random())*r*.92; px,pz=x+np.cos(a)*d,z+np.sin(a)*d; y0=float(s.at_floor(px,pz))+.05
        t=rng.uniform(0,6.3); o=np.array([np.cos(t),0,np.sin(t)])*.014; n=[-np.sin(t),0,np.cos(t)]; c=[rng.random(),.5,.5]
        quad([[px-o[0],y0,pz-o[2]],[px+o[0],y0,pz+o[2]],[px+o[0],top-1,pz+o[2]],[px-o[0],top-1,pz-o[2]]],n,[c]*4,0.)
    foot=float(s.at_floor(x,z))
    for k,(wide,bright) in enumerate(((1.,.5),(.62,.75),(.3,1.))):      # three nested skins of pale light
        M=20
        for i in range(M):
            a0,a1=i*2*np.pi/M,(i+1)*2*np.pi/M; p=lambda a,rr,y: [x+np.cos(a)*rr,y,z+np.sin(a)*rr]
            quad([p(a0,r*wide*1.15,foot),p(a1,r*wide*1.15,foot),p(a1,r*wide*.8,top-1),p(a0,r*wide*.8,top-1)],[np.cos(a0),0,np.sin(a0)],[[bright,0,1],[bright,0,1],[bright,1,1],[bright,1,1]],1.)
    sky=lambda a,rr: [x+np.cos(a)*rr,top-.8,z+np.sin(a)*rr]
    for i in range(20): a0,a1=i*np.pi/10,(i+1)*np.pi/10; quad([[x,top-.8,z],sky(a0,r*1.4),sky(a1,r*1.4),[x,top-.8,z]],[0,-1,0],[[1,0,0],[.7,0,0],[.7,0,0],[1,0,0]],2.)
    V=np.array(V,float); z3=np.zeros((len(V),3)); return [(V,np.array(N,float),np.array(C,float),np.array(K),z3,z3[:,0],np.array(F),True)]

def bake(c):
    s=Cave(c); name=c["id"]; X,Z=np.meshgrid(s.ax[0],s.ax[2],indexing="ij")
    # how far one stands from the walls, measured fine and kept at half a metre
    fx=np.arange(s.lo[0],s.hi[0]+.01,.25); fz=np.arange(s.lo[2],s.hi[2]+.01,.25); GX,GZ=np.meshgrid(fx,fz,indexing="ij"); FF=s.at_floor(GX,GZ); free=np.ones(GX.shape,bool)
    for h in(.45,.9,1.4,1.9,2.4): free&=s.d_at(np.stack([GX.ravel(),(FF+h).ravel(),GZ.ravel()],1)).reshape(GX.shape)<-.02
    def field(free):
        lb,_=label(free); start=lb[int((0-s.lo[0])/.25),int((-1-s.lo[2])/.25)]; assert start>0,"the mouth is walled up"; free=lb==start
        dist=(distance_transform_edt(free)-distance_transform_edt(~free))*.25; return gaussian_filter(dist,1.1)[::2,::2][:s.dim[0],:s.dim[2]]
    # air: where only rock is in the way (for the lens). walk: nor a ledge's drop (more than look.drop metres within a metre and a half) nor a liquid
    air=field(free); ground=free&~(maximum_filter(FF,7)-minimum_filter(FF,7)>c["look"].get("drop",2.2))
    for q in s.liquid: ground&=strip(GX,GZ,q["path"])>q["width"]*.95
    s.walk=field(ground); lost=unreachable(s,c)
    if lost: raise SystemExit(f"{name}: cannot walk from the mouth to {', '.join(lost)}")
    for what,q in [(k,c[k]) for k in("heart","chest","cache")]+[(l[0],l[1:3]) for l in c["lairs"]]+[(c["elite"]["name"],[c["elite"]["x"],c["elite"]["z"]])]+[(o[0],o[1:3]) for o in c["ore"]]:
        w=float(map_coordinates(s.walk,[[(q[0]-s.lo[0])/H],[(q[1]-s.lo[2])/H]],order=1)[0])
        if w<(.9 if what in[l[0] for l in c["lairs"]] else .05): print(f"  {name}: {what} at {q[:2]} stands {w:.1f} m from the wall")
    s.c["things"]=c["things"]+s.scatter()
    v,f,n=s.skin(); col,made=s.paint(v,n); L,day=s.light(v,n); s.bounce(v,L,day,col); th=s.thrown(v); ao=s.shade(v,n); amb=hexc(c["look"]["amb"])
    def total(L,day,th,ao): return (L*1.2+th[:,:3]*1.9+amb*.85)*(.35+.65*ao)[:,None],(day+th[:,3]*1.5)*(.35+.65*ao)
    RGB,DAY=total(L,day,th,ao); parts=[(v,n,col,np.full(len(v),96.) if c["look"].get("walls")=="salt" else np.where(made>.5,64,0).astype(float),RGB,DAY,f)]
    d=s.dress()
    if d is not None: dv,dn,dc,dk,df=d; L,day=s.light(dv,dn); RGB,DAY=total(L,day,s.thrown(dv),np.clip(s.shade(dv,dn),0,1)*.6+.4); parts.append((dv,dn,dc,128+np.clip(dk,0,1)*60,RGB,DAY,df))
    # still water, darker towards its middle
    for q in c["pools"]:
        y=float(np.median([s.at_floor(q[0]+np.cos(a)*q[2]*1.15,q[1]+np.sin(a)*q[3]*1.15) for a in np.arange(0,6.28,.4)]))-.22
        pv=[[q[0],y,q[1]]]; pf=[]; pk=[1.]; M=36; rings=(.4,.62,.75,.85,.93,1.,1.08,1.2)
        for ring in rings:
            k=0.
            for i in range(M): a=i*2*np.pi/M; pv.append([q[0]+np.cos(a)*q[2]*ring,y,q[1]+np.sin(a)*q[3]*ring]); pk.append(k)
        for i in range(M): pf.append([0,1+(i+1)%M,1+i])
        for r in range(len(rings)-1):
            for i in range(M): a,b=1+r*M+i,1+r*M+(i+1)%M; pf+=[[a,b,a+M],[b,b+M,a+M]]
        pv=np.array(pv,float); dep=np.clip((y-s.at_floor(pv[:,0],pv[:,2]))/.75,0,1); bed=(hexc(c["look"]["soil"][0])+hexc(c["look"]["moss"]))*.42; sea=hexc(c["look"].get("water","#1f4a58")); deep=np.where((dep<.45)[:,None],bed+(hexc("#3d7f86")-bed)*(dep/.45)[:,None],hexc("#3d7f86")+(sea-hexc("#3d7f86"))*((dep-.45)/.55)[:,None])
        pn=np.tile([0.,1,0],(len(pv),1)); L,day=s.light(pv+[0,.1,0],pn); RGB,DAY=total(L,day,s.thrown(pv),np.ones(len(pv))); parts.append((pv,pn,deep,np.full(len(pv),255.),RGB,DAY,np.array(pf))); q.append(round(y,2))
    for q in s.liquid: parts.append(flow(s,q,total))
    for q in s.sky: parts+=fall(s,q)
    # cut into tiles, so that only what is before the lens is drawn
    blob=[]; at=0; secs=[]; Q=lambda a,k: (np.round(a*k)/k).astype("<f4")
    def put(a):
        nonlocal at
        b=a.tobytes(); blob.append(b); r=[at,len(b)]; at+=len(b); return r
    tris=0
    for pi,(v,n,col,kind,RGB,DAY,f,*fx) in enumerate(parts):
        ce=v[f].mean(1); T=18.; key=np.floor((ce[:,0]-s.lo[0])/T).astype(int)*100+np.floor((ce[:,2]-s.lo[2])/T).astype(int)
        # three bytes fit into one float without loss: colour, lamplight, and (kind, daylight)
        by=lambda a: np.clip(np.round(a*255),0,255).astype(np.int64); q0=by(col); q1=by(np.sqrt(np.clip(RGB/2,0,1))); q2=by(np.sqrt(np.clip(DAY/2,0,1))); own=np.c_[q0[:,0]*65536+q0[:,1]*256+q0[:,2],q1[:,0]*65536+q1[:,1]*256+q1[:,2],np.round(kind).astype(np.int64)*256+q2].astype("<f4")
        for k in np.unique(key):
            g=f[key==k]; u,inv=np.unique(g,return_inverse=True); tris+=len(g)
            secs.append(dict(n=len(u),part=pi,v=put(Q(v[u],64)),nr=put(Q(n[u],63)),own=put(own[u]),f=put(inv.reshape(-1,3)[:,::-1].astype("<i4").reshape(-1)),**({"fx":1} if fx else {})))
    fl=((s.F+100)*200).round().astype("<u2"); wk=np.clip(np.round(s.walk*16)+128,0,255).astype("u1")
    roof=np.zeros(s.F.shape)
    for i in range(s.dim[1]): roof=np.where((s.D[:,i]<0)&(s.ax[1][i]>s.F),np.maximum(roof,s.ax[1][i]-s.F),roof)
    P=np.stack([X.ravel(),(s.F+1.1).ravel(),Z.ravel()],1); L,day=s.light(P,None,True); th=s.thrown(P); br=np.sqrt(np.clip(np.c_[L*.95+th[:,:3]*1.9+amb*.85,day*.8+th[:,3]*1.5]/2,0,1)); br=(br*255).round().astype("u1").reshape(s.F.shape+(4,))
    ak=np.clip(np.round(air*16)+128,0,255).astype("u1")
    head=dict(id=name,lo=[float(a) for a in s.lo],nx=int(s.dim[0]),nz=int(s.dim[2]),cell=H,pools=c["pools"],secs=secs,floor=put(fl.T.copy()),walk=put(wk.T.copy()),air=put(ak.T.copy()),roof=put(np.clip(roof*8,0,255).astype("u1").T.copy()),bright=put(br.transpose(1,0,2).copy()))
    raw=b"".join(blob); js=json.dumps(head,separators=(",",":")).encode(); body=struct.pack("<I",len(js))+js+raw; z=zlib.compress(body,9); OUT.mkdir(parents=True,exist_ok=True); (OUT/f"{name}.bin").write_bytes(struct.pack("<I",len(body))+z)
    print(f"{name}: {tris} triangles in {len(secs)} tiles, {int((s.walk>.3).sum()*H*H)} square metres to walk, {len(z)//1024} KB"); return s
if __name__=="__main__":
    for c in json.load(open(ROOT/"data/caves.json"))["caves"]:
        if len(sys.argv)<2 or c["id"] in sys.argv[1:]: bake(c)
