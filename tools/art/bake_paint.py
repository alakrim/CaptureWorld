#!/usr/bin/env python3
"""Paints the shared landscape textures, all tileable, all generated, stored as PNG data:
 assets/paint/rockp.bin    R brush value, G crevice shade, B/A surface normal (triplanar on cliffs and boulders)
 assets/paint/groundp.bin  R grass strokes, G trodden earth, B pebbles and tufts, A soft patches
 assets/paint/clouds.bin  R cover, G sunlit side, B soft inner shade: a full turn of cumulus around the horizon
Usage: bake_paint.py [rock ground clouds]"""
import sys, pathlib, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
OUT=pathlib.Path(__file__).parents[2]/"assets/paint"; OUT.mkdir(parents=True,exist_ok=True)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); N=512
G=lambda a,s:gaussian_filter(a,s,mode="wrap")
def noise(f,seed,n=N,o=4,ax=(1,1)):
    """tileable value noise, f cells per tile, normalised to about -1..1"""
    r=np.random.default_rng(seed); s=np.zeros((n,n)); a=1.
    for k in range(o):
        fy,fx=int(f*ax[0]*2**k),int(f*ax[1]*2**k); g=r.normal(size=(max(fy,1),max(fx,1))); y=np.arange(n)*max(fy,1)/n; x=np.arange(n)*max(fx,1)/n
        s+=a*map_coordinates(g,np.meshgrid(y,x,indexing="ij"),order=3,mode="grid-wrap"); a*=.5
    return s/s.std()*.42
def cells(cnt,seed,sx=1.,sy=1.,warp=None,jit=None):
    """tileable cells: distance to nearest and second nearest seed, cell id, offset inside the cell"""
    r=np.random.default_rng(seed); p=r.uniform(size=(cnt,2)); 
    for _ in range(40):                                  # push seeds apart for even blocks
        d=p[:,None]-p[None]; d-=np.round(d); d*=(sy,sx); q=(d**2).sum(-1)+1e-4; np.fill_diagonal(q,9); p=(p+(d/q[...,None]**1.5).clip(-50,50).sum(1)*2e-5*(24/cnt)**1.5/np.array([sy,sx]))%1
    Y,X=np.meshgrid(np.arange(N)/N,np.arange(N)/N,indexing="ij")
    if warp is not None: Y=Y+warp[0]; X=X+warp[1]
    best=np.full((N,N),9.); sec=np.full((N,N),9.); idx=np.zeros((N,N),int); oy=np.zeros((N,N)); ox=np.zeros((N,N))
    for i,(y,x) in enumerate(p):
        dy=Y-y; dx=X-x; dy-=np.round(dy); dx-=np.round(dx); dy*=sy; dx*=sx; d=np.maximum(np.abs(dy)*.86+np.abs(dx)*.5,np.maximum(np.abs(dx),np.abs(dy)*.9))*.6+np.hypot(dy,dx)*.4   # half square, half round: hewn blocks
        n=d<best; sec=np.where(n,best,np.minimum(sec,d)); idx=np.where(n,i,idx); oy=np.where(n,dy,oy); ox=np.where(n,dx,ox); best=np.where(n,d,best)
    return best,sec,idx,oy,ox,r
def strokes(cnt,seed,L,W,ang,spread,n=N):
    """soft painted dabs laid over each other; returns value field -1..1"""
    r=np.random.default_rng(seed); out=np.zeros((n,n))
    for _ in range(cnt):
        y,x=r.uniform(0,n,2); l=L*r.uniform(.6,1.4); w=W*r.uniform(.6,1.3); a=ang+r.normal()*spread; R=int(l*1.2)+2; yy,xx=np.mgrid[-R:R+1,-R:R+1]; u=xx*np.cos(a)+yy*np.sin(a); v=-xx*np.sin(a)+yy*np.cos(a)
        v=v+(u/l)**2*l*.18*r.choice([-1,1]); m=ss(1,.72,np.abs(u)/l)*ss(1,.55,np.abs(v)/(w*(1-.55*(u/l).clip(-1,1)**2))); t=r.uniform(-1,1); iy=(int(y)+yy)%n; ix=(int(x)+xx)%n; out[iy,ix]=out[iy,ix]*(1-m*.72)+t*m*.72
    return out
def save(ch,name,mode): Image.fromarray(np.stack([np.clip(c*255,0,255) for c in ch],-1).astype("u1"),mode).save(OUT/name,"PNG",optimize=True); print(name,(OUT/name).stat().st_size//1024,"KB")
def rock():
    w=(noise(3,5)*.012+noise(9,8)*.004,noise(3,6)*.022+noise(9,9)*.006)
    h=np.zeros((N,N)); crev=np.ones((N,N)); tone=np.zeros((N,N))
    for cnt,sd,sx,sy,amp,cw,ct in((15,3,1.75,.55,1.,.020,.85),(44,11,1.6,.62,.42,.010,.42)):
        b,s,i,oy,ox,r=cells(cnt,sd,sx,sy,w); e=s-b; k=len(np.unique(i)); tx=r.uniform(-1,1,cnt)*1.5; ty=r.uniform(-.7,1.1,cnt); up=r.uniform(-.16,.16,cnt)
        h+=amp*(ss(0,.075 if cnt<20 else .04,e)*.16+(ox*tx[i]+oy*ty[i])*.55+up[i]); crev*=1-ct*ss(cw,0,e)*ss(-.25,.45,noise(4,sd+50)); tone+=amp*(r.uniform(-1,1,cnt)[i]*.5+(-oy*1.4))
    fine=strokes(1500,21,30,7,np.pi/2+.25,.35); fine2=strokes(2600,22,12,3.2,np.pi/2-.3,.7)
    h+=fine*.012+noise(20,30)*.006; hs=G(h,1.1); gy=(np.roll(hs,-1,0)-np.roll(hs,1,0))*N/2; gx=(np.roll(hs,-1,1)-np.roll(hs,1,1))*N/2
    nx,ny=np.tanh(-gx*.62),np.tanh(-gy*.62); hi=G(h,1.5)-G(h,7); edge=np.clip(hi*9,-1,1)
    val=.56+tone*.13+fine*.060+fine2*.050+edge*.11-ny*.10-nx*.07+noise(2,41)*.05; ao=np.clip(crev,0,1)*(1-ss(0,-.09,G(h,3)-G(h,18))*.42); save((val,G(ao,.8),nx*.5+.5,ny*.5+.5),"rockp.bin","RGBA")
def ground():
    g=strokes(5200,31,15,2.6,np.pi/2,.55)*.5+strokes(1500,32,34,9,np.pi/2,.8)*.35+noise(5,33)*.22
    e=strokes(900,41,40,11,0.,.45)*.42+strokes(1800,42,14,4,0.,.8)*.25+noise(4,43)*.3
    b,s,i,oy,ox,r=cells(150,47,1.,1.25); keep=r.uniform(size=150)<.20; sz=r.uniform(.006,.022,150); pb=keep[i]*ss(1,.78,b/sz[i]); lit=.5+np.clip((-oy*.8-ox*.5)/sz[i],-1,1)*.38
    save((.5+g*.42,.5+e*.42,pb*lit,.5+noise(3,51,o=3)*.5),"groundp.bin","RGBA")
def _vol(shape,cell,seed):
    """smooth noise volume, wrapping along x, built by three quick matrix products"""
    r=np.random.default_rng(seed); g=r.normal(size=[max(3,int(round(n/cell)))+(0 if k==1 else 3) for k,n in enumerate(shape)]).astype("f4")
    def M(n,c,wrap):
        t=np.arange(n)*((c if wrap else c-3)/n)+(0 if wrap else 1); i=np.floor(t).astype(int); f=t-i; m=np.zeros((n,c),"f4")
        for o,w in((-1,(1-f)**3/6),(0,(3*f**3-6*f**2+4)/6),(1,(-3*f**3+3*f**2+3*f+1)/6),(2,f**3/6)): np.add.at(m,(np.arange(n),(i+o)%c if wrap else np.clip(i+o,0,c-1)),w)
        return m
    a=np.tensordot(M(shape[2],g.shape[2],False),g,(1,2)); a=np.tensordot(M(shape[1],g.shape[1],True),a,(1,2)); a=np.tensordot(M(shape[0],g.shape[0],False),a,(1,2)); return a/a.std()
def clouds():
    """a real volume of cumulus: heaped lobes, billowing noise, sunlight absorbed on its way down, then seen side on"""
    H,W,D=512,1536,104; r=np.random.default_rng(12); F=np.full((H,W,D),-1.,"f4")
    def lobe(x,y,z,rx,ry,rz):
        x0,x1=int(x-rx*1.5),int(x+rx*1.5)+1; y0,y1=max(0,int(y-ry*1.5)),min(H,int(y+ry*1.5)+1); 
        if y1<=y0: return
        X=np.arange(x0,x1); q=((np.arange(y0,y1)[:,None,None]-y)/ry)**2+((X[None,:,None]-x)/rx)**2+((np.arange(D)[None,None]-z)/rz)**2; v=(1-np.sqrt(q)).astype("f4"); ix=X%W; b=F[y0:y1][:,ix]; k=.22; h=np.clip(.5+.5*(v-b)/k,0,1); F[np.arange(y0,y1)[:,None],ix[None]]=b*(1-h)+v*h+k*h*(1-h)
    def heap(cx,by,w,h,z,seed,dz=24):
        q=np.random.default_rng(seed); n=q.integers(3,5); peaks=[(q.uniform(-.12,.12),1.)]+[(q.uniform(-.42,.42),q.uniform(.35,.72)) for _ in range(n)]
        lobe(cx,by-h*.10,z,w*.52,h*.20,dz)
        for px,ph in peaks:
            m=int(4+ph*6)
            for k in range(m): t=(k+.5)/m; R=w*(.235-.125*t)*q.uniform(.8,1.2)*(.55+.45*ph); lobe(cx+px*w+q.normal()*w*.055*(1-.3*t),by-h*ph*t*.92-R*.2,z+q.normal()*7,R,R*q.uniform(.8,1.05),min(R,dz+6))
    n=0
    for cx,w,h,z in [(110,400,250,64),(470,280,130,74),(760,460,300,62),(1075,250,115,76),(1310,380,215,66)]: heap(cx,H-34,w,h,z,100+n); n+=1
    for k in range(8): heap(r.uniform(0,W),H-22+r.uniform(-8,10),r.uniform(200,340),r.uniform(50,95),36+r.uniform(-6,6),200+k,11)
    for k in range(6): c=(k+.5+r.uniform(-.3,.3))*W/6; y=r.uniform(70,220); w=r.uniform(40,90); [lobe(c+q*w*.62,y-abs(r.normal())*7*(1-abs(q)),50+r.normal()*6,w*r.uniform(.10,.26),r.uniform(5,14)*(1.1-.6*abs(q)),r.uniform(8,15)) for q in np.linspace(-1,1,11)]
    big=np.abs(_vol(F.shape,58,1)); mid=np.abs(_vol(F.shape,25,2)); sm=np.abs(_vol(F.shape,11,3)); f=F+.21*big+.135*mid+.068*sm-.31; del big,mid
    fin=_vol(F.shape,5,4); f+=.020*fin; del fin; base=np.arange(H)[:,None,None]; d=np.clip(f*5.,0,1).astype("f4")*ss(H-1,H-30,base).astype("f4"); del F
    # sunlight walks down the volume from the upper left front
    T=np.zeros((W,D),"f4"); L=np.empty_like(d); sx,sz=.55,.42
    for y in range(H):
        L[y]=T; T=T+d[y]; T=T*(1-sx)+np.roll(T,1,0)*sx; T[:,1:]=T[:,1:]*(1-sz)+T[:,:-1]*sz; T[:,0]*=1-sz; T*=.985
    amb=np.exp(-.10*np.cumsum(d,axis=2)); light=.72*np.exp(-.13*L)+.28*np.exp(-.022*L); del L
    a=1-np.exp(-d*.42); vis=np.cumprod(np.concatenate([np.ones((H,W,1),"f4"),1-a[...,:-1]],2),2)*a; cov=vis.sum(2); lit=(vis*light).sum(2)/np.maximum(cov,1e-3); up=(vis*np.clip((sm-1.)*.10+.5,0,1)).sum(2)/np.maximum(cov,1e-3)
    dep=(vis*np.arange(D,dtype="f4")).sum(2)/np.maximum(cov,1e-3); wx=lambda q,s:gaussian_filter(q,s,mode=("nearest","wrap")); fill=np.where(cov>.05,dep,wx(dep*(cov>.05),20)/np.maximum(wx((cov>.05)*1.,20),1e-3)); gx=(np.roll(wx(fill,1.6),-1,1)-np.roll(wx(fill,1.6),1,1)); gy=np.gradient(wx(fill,1.6),axis=0)*2; form=np.tanh(gx*.20-(-gy)*-.0+(-gy)*-.26*-1)
    lit=np.clip(lit*.86+.10*form+.06,0,1); lo,hi=np.percentile(lit[cov>.5],[2,97]); lit=np.clip((lit-lo)/(hi-lo),0,1); print("cover",cov.mean().round(3))
    up2=lambda q:np.asarray(Image.fromarray(q.astype("f4")).resize((2048,683),3)); save((np.clip(up2(ss(.10,.80,cov)),0,1),up2(lit),up2(np.clip(up*(1-.0),0,1))),"clouds.bin","RGB")
if __name__=="__main__":
    for f in sys.argv[1:] or ["rock","ground","clouds"]: globals()[f]()
