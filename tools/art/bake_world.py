#!/usr/bin/env python3
"""Bakes the island of Verdance: heights, painted ground, normals, biome ids, prop scatter, map.
World: 3200 m square centred on 0,0; x east, z south; sea level y=0. Grid N=1601 at 2 m."""
import numpy as np, json, io, pathlib, sys, tempfile
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom, maximum_filter,grey_opening, label as cc_label, find_objects, binary_erosion, binary_dilation
OUT=pathlib.Path(__file__).parents[2]/"assets/world"; OUT.mkdir(parents=True,exist_ok=True)
N=1601; S=2.0; H=1600.0; ax=np.arange(N)*S-H; X,Z=np.meshgrid(ax,ax)   # arrays indexed [z,x]
CACHE=pathlib.Path(tempfile.gettempdir())/"cw_noise"; CACHE.mkdir(exist_ok=True)
def perlin(x,z,f,seed):
    r=np.random.default_rng(seed); a=r.uniform(0,2*np.pi,(256,256)); gx,gz=np.cos(a),np.sin(a); x=x*f+1000; z=z*f+1000; i=np.floor(x).astype(int); j=np.floor(z).astype(int); u=x-i; v=z-j
    F=lambda t:t*t*t*(t*(t*6-15)+10); g=lambda di,dj:gx[(j+dj)%256,(i+di)%256]*(u-di)+gz[(j+dj)%256,(i+di)%256]*(v-dj)
    return 1.5*((g(0,0)*(1-F(u))+g(1,0)*F(u))*(1-F(v))+(g(0,1)*(1-F(u))+g(1,1)*F(u))*F(v))
def fbm(f,o,seed,x=None,z=None,ridge=False):
    if x is None and z is None and CACHE:            # noise is the slow part and never changes: keep it between runs
        q=CACHE/f"{f:.6f}_{o}_{seed}_{ridge}.npy"
        if q.exists(): return np.load(q)
        r=fbm_(f,o,seed,None,None,ridge); np.save(q,r); return r
    return fbm_(f,o,seed,x,z,ridge)
def fbm_(f,o,seed,x,z,ridge):
    x=X if x is None else x; z=Z if z is None else z; s=0;a=1;t=0
    for k in range(o): n=perlin(x,z,f*2**k,seed+k*17); s=s+a*((1-2*np.abs(n)) if ridge else n); t+=a; a*=.5
    return s/t
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
B=[("verdant_vale",(0,330),1.15),("whisperwood",(600,420),1.),("mirror_lakes",(-600,420),1.),("sunscar_dunes",(1010,-20),1.),("gloomfen",(-1040,20),1.),("stormcrest",(-120,-330),1.),("frostveil",(-480,-900),1.05),("cinderlands",(560,-870),1.05),("sunken_coast",(40,1090),1.05),("hollow_deep",(480,-270),.78)]
IDS=[b[0] for b in B]
wx=X+70*fbm(1/260,3,5); wz=Z+70*fbm(1/260,3,9)
D=np.stack([np.hypot(wx-c[0],wz-c[1])/s for _,c,s in B]); W=np.exp(-(D-D.min(0))/34); W/=W.sum(0); bid=D.argmin(0)
n1=fbm(1/240,4,21); n2=fbm(1/64,3,33); n3=fbm(1/170,3,47); n4=fbm(1/150,3,58); rd=fbm(1/330,5,71,ridge=True); fine=fbm(1/22,2,90)
LEDGE=[]                                        # scarps are kept apart, so that rounding the hills leaves cliffs sharp
broken=ss(-.10,.10,fbm(1/80,2,77))              # where this is 0 a scarp fades into a slope one can walk up
def scarp(n,t,w,h,k): soft=ss(t-w*1.6,t+w*3.2,n); LEDGE.append((k,h*(soft+(ss(t+w*.35,t+w*.62,n)-soft)*broken))); return 0*n
cliff=scarp(n3,.10,.055,12,0)+scarp(n4,.22,.05,15,0)
hv=13+11*n1+2.6*n2+cliff
hw=16+12*n1+3.5*n2+scarp(n3,.16,.06,9,1)
hl=4.5+13*n1+2.5*n2-7*ss(.05,.35,-n4)+scarp(n3,.24,.05,12,2)
du=np.hypot(X-1010,Z+20); dw=X*.055+Z*.03+2.2*n1; hd=13+8*n1+6.5*(1-np.abs(np.sin(dw)))**1.3+scarp(n4,.27,.04,20,3)
hg=1.1+2.6*n2+4*n1
hs=38+62*np.clip(rd*.7+.35,0,None)**1.5+16*n1+scarp(n3,.06,.05,20,5)+scarp(n4,.12,.05,18,5)
hf=30+16*n1+3*n2+scarp(n3,.08,.05,19,6)+scarp(n4,.18,.05,16,6)
cv=np.hypot(X-600,Z+930); cone=130*np.clip(1-cv/430,0,1)**1.7; crater=ss(70,38,cv)*42; hc=22+9*n1+5*n2+cone-crater+scarp(n3,.15,.05,12,7)
hk=4+7*n1+2*n2+scarp(n4,.2,.05,11,8)
hh=np.hypot(wx-480,wz+270); hp=62-56*ss(205,150,hh)+2.5*n2+scarp(n4,.2,.04,15,9)*ss(170,120,hh)
Hs=np.stack([hv,hw,hl,hd,hg,hs,hf,hc,hk,hp]); h=(Hs*W).sum(0)
for _ in range(14):                             # light thermal erosion rounds the hills
    for axis in(0,1):
        d=np.diff(h,axis=axis); m=np.clip(np.abs(d)-2.6,0,None)*np.sign(d)*.22; pad=[(0,0),(0,0)]; pad[axis]=(0,1); a=np.pad(m,pad); pad[axis]=(1,0); b=np.pad(m,pad); h=h+a-b
h=h+sum(W[k]*q for k,q in LEDGE)
# the view from the first meadow (where the poster stands, and the road out of the village): a calm valley opens
# to the north-east. No scarps in the middle of it, rolling ground, two low swells further on; cliffs frame it.
VIEW=(95.,262.,.644,-.765)
u_=(X-VIEW[0])*VIEW[2]+(Z-VIEW[1])*VIEW[3]; v_=(X-VIEW[0])*-VIEW[3]+(Z-VIEW[1])*VIEW[2]; ang_=np.degrees(np.abs(np.arctan2(v_,u_))); d_=np.hypot(u_,v_)
vm=ss(36,24,ang_)*ss(12,40,u_)*ss(580,490,d_)
soft_=gaussian_filter(h,16.)-3.2*ss(30,110,d_)*ss(330,250,d_)+2.4*n2*ss(40,90,d_)
h=h*(1-vm)+soft_*vm
h=h+ss(40,22,ang_)*ss(12,40,u_)*(8.*np.exp(-((d_-215+14*n3+v_*.12)/30)**2)+19.*np.exp(-((d_-350-18*n4-v_*.2)/48)**2))
r=np.hypot(X,Z*1.02)/1500+.09*n1+.05*n3; h=h*(1-ss(.84,1.0,r))+(-22)*ss(.86,1.02,r)
def place(x,z): return int(round((x+H)/S)),int(round((z+H)/S))
SITES={"hearthwall":(0,360,46),"verdant_vale":(170,170,20),"whisperwood":(700,520,20),"mirror_lakes":(-690,330,20),"sunscar_dunes":(1215,240,20),"gloomfen":(-1090,100,20),"stormcrest":(-186,-504,20),"frostveil":(-520,-980,20),"cinderlands":(395,-1010,20),"sunken_coast":(40,1285,20),"hollow_deep":(470,-260,20)}
# waterfalls (the lips match data/landmarks.json): a bowl worn into the ground at the foot, with a stream running out
FALLS=[dict(id="vale_mesa",x=264.8,z=67.8,dir=(-.55,.83),r=8.,run=52),dict(id="vale_west",x=-190.7,z=395.2,dir=(.26,-.97),r=6.5,run=44),dict(id="storm_step",x=-213.2,z=-554.8,dir=(-.71,.71),r=7.,run=36)]
sites={}
for k,(x,z,R) in SITES.items():
    i,j=place(x,z); d=np.hypot(X-x,Z-z); y=max(3.0,float(np.median(h[d<R]))); h=h+(y-h)*ss(R*1.9,R*.8,d); sites[k]=[x,round(y,2),z,R]
# paths from the village to every altar, bending with noise; the one to the coast ends where Amberquay stands, the one to the dunes at the road gate of Saltwell
P=np.full_like(h,1e9); vx,vz=0,360
order=[("hearthwall","verdant_vale"),("hearthwall","whisperwood"),("hearthwall","mirror_lakes"),("hearthwall","sunken_coast"),("mirror_lakes","moor_e"),("moor_w","gloomfen"),("verdant_vale","gale_mid"),("gale_w","stormcrest"),("stormcrest","frostveil"),("whisperwood","sunscar_dunes"),("verdant_vale","hollow_deep"),("hollow_deep","cinderlands")]
ENDS={"moor_e":(-832,249),"moor_w":(-927,196),"gale_mid":(-160,-420),"gale_w":(-197,-455)}      # where a road meets the gates of a town that it passes through
vd=np.hypot(X,Z-360); wan=ss(44,150,vd); px=X+30*fbm(1/120,2,140)*wan; pz=Z+30*fbm(1/120,2,150)*wan
for a,b in order:
    A,Bb=[np.array(ENDS[q] if q in ENDS else {"sunken_coast":(120,1130),"sunscar_dunes":(1029,160)}.get(q,SITES.get(q,(0,0,0))[:2]),float) for q in (a,b)]; d=Bb-A; t=np.clip(((px-A[0])*d[0]+(pz-A[1])*d[1])/(d@d),0,1); P=np.minimum(P,np.hypot(px-A[0]-t*d[0],pz-A[1]-t*d[1]))
# and a track that leaves the road at the first meadow and runs straight down the open valley to the altar
TRACK=[(84.5,272.),(91.,260.5),(104.,247.),(118.5,229.),(141.,210.),(154.,190.),(170.,170.)]
for (ax_,az_),(bx2,bz2) in zip(TRACK[:-1],TRACK[1:]):
    d=np.array((bx2-ax_,bz2-az_)); px2=X+2.2*fbm(1/23,2,141); pz2=Z+2.2*fbm(1/23,2,151); t=np.clip(((px2-ax_)*d[0]+(pz2-az_)*d[1])/(d@d),0,1); P=np.minimum(P,np.hypot(px2-ax_-t*d[0],pz2-az_-t*d[1]))
# landmark mesas of the Vale: a tall face on one side, a long grassy back to climb on the other
for k,(x,z,fx,fz,Hm,L,Wd) in enumerate([(-92,236,.62,.78,25,105,64),(66,112,-.25,.97,40,135,58),(-66,14,.15,.99,54,130,74),(158,318,-.97,.22,17,95,50),(-168,430,.96,-.28,16,95,48),(262,72,-.55,.83,33,120,60),(-236,176,.70,.71,31,125,62),(-20,560,.1,-.99,15,90,58),(330,250,-.9,.4,24,110,60),(-330,470,.9,-.3,19,100,60)]):
    n=np.hypot(fx,fz); fx/=n; fz/=n; u=(X-x)*fx+(Z-z)*fz; v=-(X-x)*fz+(Z-z)*fx; wob=fbm(1/38,3,400+k); edge=-(v/Wd)**2*16+wob*13+2.2*np.sign(np.sin(v*.33+k)); back=edge-u     # how far behind the face
    side=np.abs(v)*(1+.25*wob); lat=ss(Wd*1.02,Wd*.90,side)*ss(L*.55,L*.25,back)+ss(Wd*1.05,Wd*.45,side)*(1-ss(L*.55,L*.25,back))
    m=ss(-1.6,1.6,back)*np.clip(1-back/L,0,1)**.85*(1-.12*(v/Wd)); foot=ss(-1.6,1.6,back+9+5*fbm(1/30,2,430+k))*ss(.62,.50,np.abs(v/Wd-.25*(-1)**k))*.36
    keep=ss(5,17,P)
    for q,(a,b,R) in SITES.items(): keep=keep*ss(R*1.25,R*1.8,np.hypot(X-a,Z-b))
    h=h+np.maximum(m*lat,foot*(back<4))*Hm*keep
low=gaussian_filter(h,7); pk=ss(9,2.5,P)*(h>.8); h=h*(1-pk)+np.maximum(low,1.3)*pk
o_=grey_opening(h,size=9); cut=np.maximum(h-o_-3.5,0)*ss(8,16,h); h=h-cut*.9; k_=ss(.1,1.5,gaussian_filter(cut,1.5)); h=h*(1-k_)+gaussian_filter(h,1.0)*k_     # no summit ends in a point
fn=fbm(1/26,3,460); fen=ss(.45,.9,W[4])*ss(5,18,P)*ss(7.5,3.5,h)*(h>-.5); bowl=ss(-.22,.12,fn)*fen; pool=ss(.03,.30,fn)*fen          # still pools between the hummocks of the fen
for k,(x,z,R) in SITES.items(): dry=ss(R*1.1,R*1.9,np.hypot(X-x,Z-z)); pool*=dry; bowl*=dry
h=h*(1-bowl)+np.minimum(h,.62+.10*h)*bowl; h=gaussian_filter(h,1.6)*bowl+h*(1-bowl); h=h*(1-pool)-1.10*pool
# the arrival on the Sunken Coast: the road climbs a dune, and from its crest an arm of the sea lies open below
dz_=Z-1098-7*fbm(1/45,2,470)-.0016*(X-112)**2
dune=np.exp(-(dz_/17)**2)*ss(10,45,X)*ss(215,175,X)*(1-.3*np.exp(-((X-112)/11)**2))
h=h+5.6*dune*(1+.22*fbm(1/19,2,471))
ax_in=128+9*np.sin((Z-1170)/38); wd_=10+52*ss(1165,1330,Z)+5*fbm(1/24,2,472)
q_=np.abs(X-ax_in)/wd_; q_=np.hypot(q_,np.clip((1184-Z)/19,0,None))
inlet=np.where((Z<1420)&(q_<3.0),-1.5+2.0*ss(.55,1.0,q_)+1.6*ss(1.0,1.9,q_)*1.0+40*ss(1.9,3.2,q_),999.)
h=np.minimum(h,inlet)
fan_=ss(1.25,.8,np.abs(X-119)/(26+.32*np.clip(Z-1105,0,None)))*ss(1112,1140,Z)*ss(1340,1300,Z)
h=h*(1-fan_)+np.minimum(h,1.15)*fan_
# the Hollow Deep's water: it comes out from under the eastern wall, rests in one wide still pool and goes back under
CAVE=[(612,-322,7.),(590,-288,8.),(567,-259,10.),(547,-234,15.),(537,-204,9.),(553,-183,8.),(580,-168,7.)]; POOL=(548,-233,27.)
cave_=np.hypot(X-POOL[0],Z-POOL[1])-POOL[2]
for (ax_,az_,aw),(bx2,bz2,bw) in zip(CAVE[:-1],CAVE[1:]):
    d=np.array((bx2-ax_,bz2-az_)); t=np.clip(((X-ax_)*d[0]+(Z-az_)*d[1])/(d@d),0,1); cave_=np.minimum(cave_,np.hypot(X-ax_-t*d[0],Z-az_-t*d[1])-(aw+(bw-aw)*t))
cave_=cave_+3.2*fbm(1/17,2,480)
prof=np.where(cave_<0,-2.8*ss(0,-7,cave_),.35*ss(0,2.5,cave_)+.17*np.maximum(cave_,0)); h=np.clip(h,-24,250)
def hat(x,z,a): u=np.clip((x+H)/S,0,N-1.001); v=np.clip((z+H)/S,0,N-1.001); i=int(u); j=int(v); fu=u-i; fv=v-j; return (a[j,i]*(1-fu)+a[j,i+1]*fu)*(1-fv)+(a[j+1,i]*(1-fu)+a[j+1,i+1]*fu)*fv
pools=[]; wetm=np.full_like(h,9.)          # wetm: distance from water in pool radii / stream widths (1 = the water's edge)
def near(x,z,R): i0,j0=int((x+H)/S),int((z+H)/S); n=int(R/S)+2; jj,ii=np.mgrid[j0-n:j0+n+1,i0-n:i0+n+1]; return jj,ii,ii*S-H-x,jj*S-H-z
for k,f in enumerate(FALLS):
    dx,dz=np.array(f["dir"])/np.hypot(*f["dir"]); R=f["r"]; top=hat(f["x"],f["z"],h)
    foot=next((t*.5 for t in range(2,90) if top-hat(f["x"]+dx*t*.5,f["z"]+dz*t*.5,h)>5 and hat(f["x"]+dx*t*.5,f["z"]+dz*t*.5,h)-hat(f["x"]+dx*(t*.5+4),f["z"]+dz*(t*.5+4),h)<1.3),24.)
    cx,cz=f["x"]+dx*(foot+R*.62),f["z"]+dz*(foot+R*.62)
    lv=float(np.percentile([hat(cx+np.cos(a)*R*q,cz+np.sin(a)*R*q,h) for a in np.arange(24)*.2618 for q in(.35,.7,1.)],22))
    jj,ii,ex,ez=near(cx,cz,R*2.4); old=h[jj,ii]; th=np.arctan2(ez,ex); rn=np.hypot(ex,ez)/(R*(1+.13*np.sin(3*th+k*2)+.07*np.sin(5*th+k)))
    new=np.where(rn<1,lv-1.45*np.clip(1-rn**2,0,1)**.8+.04,(lv+.04+.46*ss(1,1.3,rn))*(1-ss(1.3,2.1,rn))+old*ss(1.3,2.1,rn))
    keep=ss(3.,7.,old-lv)*ss(.4,.9,rn+np.clip(-(ex*dx+ez*dz)/R,0,1)*.6)   # the rock face behind stays as it is
    h[jj,ii]=new*(1-keep)+old*keep; wetm[jj,ii]=np.minimum(wetm[jj,ii],np.where(keep<.5,rn,9))
    # the outflow: leaves by the lowest side, then keeps to the falling ground
    base=np.arctan2(dz,dx); ang=min((base+a for a in np.linspace(-1.7,1.7,35)),key=lambda a:hat(cx+np.cos(a)*R*2.6,cz+np.sin(a)*R*2.6,h)+abs(a-base)*.8)
    th0=ang; q=np.array([cx+np.cos(th0)*R*.8,cz+np.sin(th0)*R*.8]); lvl=lv; path=[[q[0],q[1],lvl,2.1]]; d=np.array([np.cos(ang),np.sin(ang)]); run=0.
    while run<f["run"]:
        def rot(a): return np.array([d[0]*np.cos(a)-d[1]*np.sin(a),d[0]*np.sin(a)+d[1]*np.cos(a)])
        a=min(np.linspace(-.6,.6,13),key=lambda a:hat(*(q+rot(a)*7),h)+abs(a)*.9); d=rot(a*.5+.34*np.sin(run*.27+k*3)+.22*np.sin(run*.61+k)); q=q+d*2.5; run+=2.5
        g_=hat(q[0],q[1],h); lvl=min(lvl,g_-.12 if run>R*.8 else lvl)
        if lvl<-.1 or g_-lvl>1.7: break
        path.append([q[0],q[1],lvl,(2.1-1.0*run/f["run"])*(1+.26*np.sin(run*.43+k*2)+.14*np.sin(run*1.1))])
    if len(path)>2:
        P_=np.array(path); jj,ii,ex,ez=near(cx,cz,f["run"]+R*3); px_,pz_=ex+cx,ez+cz; old=h[jj,ii]; best=np.full(old.shape,1e9); wl=np.zeros(old.shape); hw=np.ones(old.shape); tt=np.zeros(old.shape)
        for n_ in range(len(P_)-1):
            A,B_=P_[n_],P_[n_+1]; e=B_[:2]-A[:2]; t=np.clip(((px_-A[0])*e[0]+(pz_-A[1])*e[1])/(e@e),0,1); dd=np.hypot(px_-A[0]-t*e[0],pz_-A[1]-t*e[1]); m=dd<best
            best[m]=dd[m]; wl[m]=(A[2]+(B_[2]-A[2])*t)[m]; hw[m]=(A[3]+(B_[3]-A[3])*t)[m]; tt[m]=((n_+t)/(len(P_)-1))[m]
        fade=1-ss(.6,1.,tt); bed=wl-.55*fade*np.clip(1-(best/hw)**2,0,1)+.02
        side=np.where(best<hw,bed,(wl+.02+.3*ss(hw,hw+1.6,best))*(1-ss(hw+1.6,hw+5,best))+old*ss(hw+1.6,hw+5,best))
        out_=ss(1.02,1.35,np.hypot(px_-cx,pz_-cz)/R)          # the pool keeps its own shape
        m=best<hw+5; blend=np.where(best<hw,np.minimum(side,old),side)
        h[jj[m],ii[m]]=np.where(out_>0,old*(1-out_)+blend*out_,old)[m]; h[jj[m&(best<hw)],ii[m&(best<hw)]]=np.minimum(h[jj,ii],bed)[m&(best<hw)]
        wetm[jj,ii]=np.minimum(wetm[jj,ii],best/(hw*(.7+.5*fade)))
    pools.append(dict(id=f["id"],x=round(float(cx),2),z=round(float(cz),2),r=R,y=round(lv,3),phase=k,stream=[[round(float(v),2) for v in p_] for p_ in path]))
    print("pool",f["id"],"foot",foot,"level",round(lv,2),"stream",len(path),[round(float(p_[2]),1) for p_ in path[::4]])
# ---- cliff faces: big masses of stone stand in front of every scarp, looking downhill. Neighbours along one
# scarp share their bearing and the height of their brow, and overlap, so that together they read as one mass
hs1=gaussian_filter(h,.8); qz,qx=np.gradient(hs1,S); qm=np.hypot(qx,qz); cand=np.argwhere((qm>1.05)&(h>-4)&(P>7)); cand=cand[np.argsort(-qm[cand[:,0],cand[:,1]])]; taken=np.zeros((N,N),bool); found=[]; big=np.zeros((N,N),bool); rc=np.random.default_rng(5)
bz_,bx_=np.gradient(gaussian_filter(h,4.),S)   # the lie of the whole scarp, not of one corner of it
def hl_(x,z): u=np.clip((x+H)/S,0,N-1.001); v=np.clip((z+H)/S,0,N-1.001); i=int(u); j=int(v); a=u-i; b=v-j; return (h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b
disks={r:[(a,b) for a in range(-r,r+1) for b in range(-r,r+1) if a*a+b*b<=r*r+1] for r in (3,4,5)}
for j,i in cand:
    if taken[j,i]: continue
    dx,dz=-qx[j,i]/qm[j,i],-qz[j,i]/qm[j,i]; x,z=i*S-H,j*S-H; lo=hi=h[j,i]; sb=st=0.
    if any((x-a)**2+(z-b)**2<(R*1.05)**2 for a,b,R in SITES.values()) or wetm[j,i]<1. or vm[j,i]>.25: continue
    if (x+172)**2+(z+424)**2<34**2: continue        # Galecrest's own terraces are walls and steps, not crags
    for k in range(1,20):
        q=hl_(x+dx*k*.7,z+dz*k*.7)
        if lo-q<.42: break
        lo=q; sb=k*.7
    for k in range(1,20):
        q=hl_(x-dx*k*.7,z-dz*k*.7)
        if q-hi<.42: break
        hi=q; st=k*.7
    if hi-lo<2.8 or lo<-2.5: continue
    long=sb+st>8.5                              # a mountainside, not a scarp: only a few large outcrops
    if long and (rc.random()>.10 or big[max(0,j-5):j+6,max(0,i-5):i+6].any()): continue
    if long: big[j,i]=True; sb=min(sb,3.); lo=hl_(x+dx*sb,z+dz*sb); hi=min(hi,lo+17)
    r_=3 if hi-lo<6 else 4 if hi-lo<10 else 5
    for a,b in disks[r_]: taken[min(N-1,max(0,j+a)),min(N-1,max(0,i+b))]=True
    m_=np.hypot(bx_[j,i],bz_[j,i])
    if m_>.3: e=np.array([-bx_[j,i]/m_,-bz_[j,i]/m_])*.8+np.array([dx,dz])*.2; dx,dz=e/np.hypot(*e)
    found.append([x,z,dx,dz,lo,hi,sb,st,long,i,j])
F_=np.array(found,float); cl=[]
for n_,(x,z,dx,dz,lo,hi,sb,st,long,i,j) in enumerate(found):
    near_=(np.hypot(F_[:,0]-x,F_[:,1]-z)<20)&(np.abs(F_[:,4]-lo)<9)&(F_[:,2]*dx+F_[:,3]*dz>.5)&(np.abs(F_[:,5]-hi)<12)
    if not long:   # one brow and one bearing with the neighbours
        hi=max(lo+2.8,.35*hi+.65*np.percentile(F_[near_,5],70)); e=F_[near_,2:4].sum(0); dx,dz=e/np.hypot(*e)
    T=hi-lo+.35; wide=1.
    if T>6 and not long:        # no row of like teeth: neighbours differ two- and threefold in height, and in breadth
        T=max(4.,T*(.45,1.0,.65,1.0,.85,.55)[(n_*5+i)%6]); wide=(1.3,1.0,1.15,.95,1.0,1.2)[(n_*5+i)%6]
    t=0 if T<6 else 1 if T<10.8 else 2; base=(4,8,13)[t]
    tiers=max(1,int(np.ceil(T/31)))                     # one tall mass rather than storeys; only the highest are stepped
    for q in range(tiers):
        Tq=T/tiers+(1. if q<tiers-1 else 0); sxz=np.clip(max((1.0,1.35,1.55)[t],Tq*.8/8),1.,2.3)*(1.25 if long else wide)
        off=sb-.5-q*max(6.5,(sb+st)/tiers*.8)-max(0,sxz-1.45)*.6
        dip=5. if q else 0.                      # an upper storey reaches well down behind the lower one: no underside shows
        cl.append((x+dx*off,lo-.15+q*T/tiers-dip,z+dz*off,np.arctan2(dx,dz),sxz,(Tq+dip)/base,t*2+(i*7+j*13+q)%2))
for n_,(x,y,z,a,sxz,sy,t) in enumerate(cl):     # no piece hangs: where the ground falls away before it, it reaches down
    q=min(hl_(x+np.sin(a)*d,z+np.cos(a)*d) for d in(2.*sxz,2.*sxz+3.))
    if y-q>1.: ny=max(q-.5,y-14.); cl[n_]=(x,ny,z,a,sxz,sy+(y-ny)/(4,8,13)[t//2],t)
def clear_(x,y,z,a,sxz,sy,t):                   # nothing stands within seven metres of a road
    for u in(-4.2,-2.1,0,2.1,4.2):
        for d in(0.,1.6):
            qx_,qz_=x+np.cos(a)*u*sxz+np.sin(a)*d*sxz,z-np.sin(a)*u*sxz+np.cos(a)*d*sxz
            if P[int((qz_+H)/S+.5),int((qx_+H)/S+.5)]<7: return False
    return True
cl=[c for c in cl if clear_(*c)]
up=h.copy()                                     # the ground follows the stone: what one sees is what one climbs
for x,y,z,a,sxz,sy,t in cl:
    R=int(6*sxz/S)+2; i0,j0=int((x+H)/S),int((z+H)/S); jj,ii=np.mgrid[max(0,j0-R):min(N,j0+R+1),max(0,i0-R):min(N,i0+R+1)]; dx_,dz_=ii*S-H-x,jj*S-H-z; lz=dx_*np.sin(a)+dz_*np.cos(a); lx=dx_*np.cos(a)-dz_*np.sin(a)
    tall=(4,8,13)[int(t)//2]; face=np.clip((.7*sxz-lz)/(.19*tall*sxz+.7),0,1)*tall*sy*.84   # as steeply as the face leans
    m=(np.abs(lx)<4.3*sxz)&(lz<.55*sxz)&(lz>-2.4*sxz); q=y+face[m]; up[jj[m],ii[m]]=np.maximum(up[jj[m],ii[m]],np.minimum(q,up[jj[m],ii[m]]+9))
for x,y,z,a,sxz,sy,t in cl:                      # and none of it shows through: the old slope is cut back behind each face
    R=int(6*sxz/S)+2; i0,j0=int((x+H)/S),int((z+H)/S); jj,ii=np.mgrid[max(0,j0-R):min(N,j0+R+1),max(0,i0-R):min(N,i0+R+1)]; dx_,dz_=ii*S-H-x,jj*S-H-z; lz=dx_*np.sin(a)+dz_*np.cos(a); lx=dx_*np.cos(a)-dz_*np.sin(a)
    tall=(4,8,13)[int(t)//2]; face=np.clip((.7*sxz-lz)/(.19*tall*sxz+.7),0,1)*tall*sy*.84
    m=(np.abs(lx)<3.9*sxz)&(lz>-.9*sxz)&(lz<1.3*sxz+1.5); up[jj[m],ii[m]]=np.minimum(up[jj[m],ii[m]],np.maximum(y+face[m],up[jj[m],ii[m]]-6))
h=np.round((up+30)*200)/200-30
# the deep water is cut last, when the cliffs stand. The scatter below still reads the ground as it was before: its
# picks follow one another, and a change here would otherwise deal every tree and stone on the island anew
uncut=h.copy(); h=np.round((h-np.maximum(h-prof,0)*ss(170,152,hh)+30)*200)/200-30
np.array(cl,"<f4").tofile(OUT/"cliffs.bin"); print("cliffs",len(cl),np.bincount([int(c[6]) for c in cl]))
# towns and camps (data/towns.json) are laid out on the finished country: the ground is evened, streets are trodden and a
# brook may run through. The scatter still reads the country as it was, then whatever stands in the way is taken out
import bake_towns; wild_w=wetm.copy(); wild_h=h.copy(); TOWN=bake_towns.shape(h,wetm,X,Z,H,S,fine if np.ndim(fine) else fbm(1/7,2,33)); h=TOWN.h; wetm=TOWN.wet
np.round((h+30)*200).astype("<u2").tofile(OUT/"height.bin"); h=np.round((h+30)*200)/200-30
# ---- the borders one sees. The ground was shaped by straight-sided regions (W above) and stays as it is; what grows
# and how it is painted and lit follows borders that wander: warped broadly, reaching along the ridges (the cold and
# stony lands) or up the hollows (the wet ones), and fingering into each other. Nothing that is told where it stands moves.
W_h,bid_h=W,bid
AFF=dict(verdant_vale=0,whisperwood=-.4,mirror_lakes=-1,sunscar_dunes=-.3,gloomfen=-1,stormcrest=.6,frostveil=.8,cinderlands=.3,sunken_coast=-.7,hollow_deep=0)
ux=X+400*fbm(1/300,2,901)+105*fbm(1/110,2,903); uz=Z+400*fbm(1/300,2,902)+105*fbm(1/110,2,904)
print("border warp m: std %.0f max %.0f"%((ux-X).std(),np.abs(ux-X).max()))
ridge=np.clip((h-gaussian_filter(h,26))/7,-1,1)
D0=np.stack([np.hypot(wx-c[0],wz-c[1])/s_ for _,c,s_ in B])
D1=np.stack([np.hypot(ux-c[0],uz-c[1])/s_-AFF[n_]*80*ridge for n_,c,s_ in B])
D1[9]=D0[9]+2.5*np.clip(hh-190,0,None)                                  # the deep's own light does not stray past its wall
keep_=ss(190,270,hh)                                                  # the Hollow Deep ends at its wall
for x_,z_,in_,out_ in [(v[0],v[2],45,135) for v in sites.values()]+[(l["x"],l["z"],18,75) for l in json.loads((pathlib.Path(__file__).resolve().parents[2]/"data/landmarks.json").read_text())["landmarks"]]+[(0,372,160,270),(0,150,200,330),(170,170,110,230),(119,1180,150,250),(VIEW[0],VIEW[1],100,190)]:
    keep_=keep_*ss(in_,out_,np.hypot(X-x_,Z-z_))
D_=D0+(D1+np.stack([17*fbm(1/37,2,910+k) for k in range(len(B))])-D0)*keep_
D_[3]+=110*ss(340,250,hh)*ss(-210,-150,Z)*ss(700,620,X)                  # no tongue of sand hooked round the south of the Deep
# no islands: a patch cut off from the body of its land (or hanging on by less than 30 m) and under 220 m across goes
# back to the land around it
for turn_ in range(9):
    L_=D_[:,::4,::4].argmin(0); found_=0
    for k in range(len(B)):
        m=L_==k; lab,n=cc_label(binary_erosion(m,iterations=4,border_value=1))
        if not n: continue
        main=np.argmax(np.bincount(lab.ravel())[1:])+1
        big=[c+1 for c,sl in enumerate(find_objects(lab)) if c+1==main or np.hypot(sl[0].stop-sl[0].start,sl[1].stop-sl[1].start)*8>220]
        lost=m&~binary_dilation(np.isin(lab,big),iterations=6)
        if lost.sum()<3: continue
        found_+=int(lost.sum()); D_[k]+=np.clip(gaussian_filter(zoom(binary_dilation(lost,iterations=3).astype("f4"),4,order=1)[:N,:N],9)*1.6,0,1)*150*keep_          # never over a place that is told where it stands
    print("borders: cells in islands",found_)
    if not found_: break
W=np.exp(-(D_-D_.min(0))/32); W/=W.sum(0); bid=D_.argmin(0)
# where two lands cannot touch, a strip of bare country lies between them (painted further down)
def between(i,j,wide=130,full=55): d_=(D_[i]-D_.min(0))+(D_[j]-D_.min(0)); return ss(wide,full,d_), np.clip((D_[j]-D_[i])/wide,-1,1)     # how much, and how far toward the first
pn_=fbm(1/27,3,960)+.55*fbm(1/8,2,961)
FC,fc_side=between(6,7); FS,fs_side=between(6,5,170,60); CD,cd_side=between(7,3,190,85); FG,fg_side=between(6,4,210,95)
patch_=lambda side,bias=0: ss(-.06,.06,pn_*.9+side*1.1+bias)        # lying snow, ragged, thinning away from the Frostveil
snowy=np.clip(W[6]*(1-FC-FS-FG)+FC*patch_(fc_side)+FS*patch_(fs_side)+FG*patch_(fg_side),0,1)
noglow=(1-between(6,7,230,130)[0])*(1-between(7,3,230,130)[0])*(1-ss(.12,.4,W[3]))*(1-ss(.3,.6,W[6]))
D_bid=bid
bid_mix=(D_+np.stack([30*fbm(1/23,2,930+k) for k in range(len(B))])*keep_).argmin(0)      # plants of both lands stand in patches across a border
del D0,D1,D_
gz,gx=np.gradient(h,S); nl=np.sqrt(gx**2+gz**2+1); nrm=np.stack([-gx/nl,1/nl,-gz/nl],-1); slope=1/nl
def png(a,name): Image.fromarray(np.clip(np.round(a),0,255).astype("u1")).save(b:=io.BytesIO(),"PNG",compress_level=9); (OUT/name).write_bytes(b.getvalue())
png((nrm[...,[0,2,1]]*.5+.5)*255,"normal.bin")      # flat directions first: the game keeps only those two and works out the upright one
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)
#            ground A    ground B    rock       grass density, spare
PAL=dict(verdant_vale=("#6b8b3a","#93a94c","#d8d3c6",1.),whisperwood=("#4f7a40","#6f9348","#b3b39c",.8),mirror_lakes=("#668f45","#8aa754","#cfcabd",.95),sunscar_dunes=("#cda566","#d9b87c","#c98e5e",.04),gloomfen=("#4c6440","#77804a","#7d7c6a",.62),
 stormcrest=("#85803e","#bda255","#7c84a0",.9),frostveil=("#e9ebec","#cbdaf0","#a8bccd",.05),cinderlands=("#a69da0","#c9beb6","#2c262e",.05),sunken_coast=("#72a04a","#e4cb90","#d9caac",.6),hollow_deep=("#5a5590","#43808a","#4d4870",.72))
col=np.zeros((N,N,3)); rock=np.zeros((N,N,3)); g=np.zeros((N,N)); mixn=np.clip(.5+1.1*n2+.5*fine,0,1)[...,None]
coastal=ss(.42,.66,mixn[...,0]+.35*fine)[...,None]
coastal=np.maximum(coastal,ss(.06,.3,dune+.12*(fine if fine.ndim==2 else fine[...,0]))[...,None])     # the dune is bare sand; marram holds it
for k,b in enumerate(IDS): a,c,q,d=PAL[b]; w=W[k][...,None]; mx=coastal if b=="sunken_coast" else mixn; col+=w*(hx(a)*(1-mx)+hx(c)*mx); rock+=w*hx(q); g+=W[k]*d
g*=1-.92*W[8]*coastal[...,0]; steep=ss(.80,.68,slope); g*=1-ss(.9,.78,slope)
snow=ss(105,125,h+8*n2)*(1-W[7]); col=col*(1-snow[...,None])+hx("#c9d8e6")*snow[...,None]; g*=1-snow
sand=ss(2.6,1.2,h+.8*fine)*(1-W[4]*.8)*(1-W[9]); sc=hx("#e6cf98")*(1-W[6][...,None])+hx("#b4c8d8")*W[6][...,None]; sc=sc*(1-W[7][...,None])+hx("#4a4043")*W[7][...,None]; col=col*(1-sand[...,None])+sc*sand[...,None]; g*=1-sand
cold=np.clip(W[5]+W[6]+W[7]+W[9],0,1)[...,None]; ang=np.arctan2(Z-360,X)
trod=ss(5.0,1.4,P+1.5*fine)                                             # trodden ways, blended in by the terrain shader
house=np.min([np.where(np.cos(ang-a)>0,np.abs(np.sin(ang-a))*vd,99) for a in [i*2*np.pi/6+.45 for i in range(6)]],0)
trod=np.maximum(trod,np.maximum(ss(13,8.5,vd+1.6*fine),np.maximum(ss(2.9,1.0,np.abs(vd-17.5+1.2*n2)+.8*fine)*.95,ss(2.6,1.0,house+.7*fine)*ss(25,23,vd))))
for k,(x,z,R) in SITES.items():
    if k!="hearthwall": trod=np.maximum(trod,ss(9,5,np.hypot(X-x,Z-z)+2*fine)*.9)
wild_t=trod*(wild_h>.8); wild_t=np.maximum(wild_t,ss(1.55,1.15,wild_w+.45*fine)*.82); trod=np.maximum(trod,TOWN.trod)
damp=ss(1.75,1.15,wetm+.5*fine); mud=ss(1.45,1.05,wetm+.35*fine)          # pool and stream banks: mud, pebbles, no grass
col=col*(1-damp[...,None]*.45)+hx("#5f5a3e")*damp[...,None]*.45; col=col*(1-mud[...,None])+(hx("#6d5c40")*(1+.14*fine[...,None]))*mud[...,None]; cold=np.maximum(cold,mud[...,None]*.95)
trod*=h>.8; trod=np.maximum(trod,ss(1.55,1.15,wetm+.45*fine)*.82); g*=1-ss(1.75,1.35,wetm+.2*fine); g*=1-ss(.34,.62,trod); g*=1-.45*ss(40,34,vd); painted=trod[...,None]*.85
lava=ss(.035,.0,np.abs(fbm(1/110,2,200))-.012)*ss(.45,.7,W_h[7])*ss(.86,.93,slope)*(cv>150)*ss(12,20,P); lava=lava*noglow; lava=np.maximum(lava,ss(44,36,cv)*ss(110,100,h)); h_l=lava[...,None]; col=col*(1-h_l)+hx("#ff7a1e")*h_l; g*=1-lava
under=ss(0,-7,h)[...,None]; col=col*(1-under)+hx("#4d8f93")*under; g*=h>.5
ao=np.clip((h-gaussian_filter(h,5))/7,-1,1)[...,None]; col*=1+.16*ao; shade=1+.05*fine[...,None]
cracks=.26*np.clip(gaussian_filter(lava,7)*5+ss(.02,.30,fbm(1/70,2,205))*.9,0,1)*ss(.5,.8,W[7])*ss(.80,.92,slope)*(1-trod*.6)*noglow; g=np.maximum(g,.42*FG*(1-patch_(fg_side))*(h>.5)*(1-trod)*(slope>.85)); g=g*(1-.15*W[5]); g=np.maximum(g,W[5]*.32*ss(.66,.76,slope)*(1-ss(.34,.62,trod))*(h>.5)); png(np.stack([g*255,np.maximum(lava,cracks)*255,trod*255,(1-cold[...,0])*255],-1),"aux.bin"); png(np.dstack([rock,W[5]*255])[::4,::4],"rock.bin"); png(W[1][::8,::8]*255,"wood.bin"); bid[::4,::4].astype("u1").tofile(OUT/"biome.bin")
# ---- scatter:  type table must match src/world/props.gd
true_=(h,slope,trod,wetm); gz_u,gx_u=np.gradient(uncut,S); h,slope,trod,wetm=uncut,1/np.sqrt(gx_u**2+gz_u**2+1),wild_t,wild_w
TY=["oak","birch","pine","giant","mushtree","palm","cactus","deadtree","snowpine","charred","crystal","coral","stormpine","bush","rock_a","rock_b","rock_c","reeds","fern","berrybush","oreknob","flowerpatch","driftwood","marram","footgrass"]
MIXT=dict(verdant_vale=dict(oak=5,birch=2,bush=7,rock_a=2.2,rock_b=1.6,rock_c=.7,berrybush=1.4),whisperwood=dict(giant=4,oak=6,mushtree=3,fern=12,bush=4,rock_a=1.5,rock_b=1,berrybush=1),mirror_lakes=dict(birch=6,oak=1.5,bush=4,reeds=9,rock_a=2,rock_b=1,berrybush=1),
 sunscar_dunes=dict(cactus=3.2,palm=.7,rock_b=2,rock_c=1.3,deadtree=.6,oreknob=.7),gloomfen=dict(deadtree=6,mushtree=3,reeds=9,fern=5,rock_a=1.5,bush=2),stormcrest=dict(stormpine=5,rock_a=3,rock_b=2.6,rock_c=1.6,bush=2,oreknob=.9),
 frostveil=dict(snowpine=6,rock_b=2,rock_c=1.4,crystal=.6,oreknob=.6),cinderlands=dict(charred=4,rock_b=3,rock_c=2,oreknob=1.2,crystal=.25),sunken_coast=dict(palm=5,coral=3,rock_a=2,rock_b=1,bush=2,reeds=2),hollow_deep=dict(crystal=7,mushtree=5,rock_c=2,rock_b=2,oreknob=1.6,fern=4))
passes=[]
for bid_ in (bid_h,bid_mix):
    bid=bid_
    rng=np.random.default_rng(777); recs=[]; clump=fbm(1/95,2,301); drift=fbm(1/34,2,311); grove=ss(.0,.24,fbm(1/62,2,321)); occ=np.zeros((N,N),bool)
    M=230000; gx_=rng.uniform(-H+20,H-20,M); gz_=rng.uniform(-H+20,H-20,M); ii=((gx_+H)/S).astype(int); jj=((gz_+H)/S).astype(int); b_=bid[jj,ii]
    SMALL={"fern","flowerpatch","reeds","bush"}
    for x,z,i,j,b in zip(gx_,gz_,ii,jj,b_):
        mx=MIXT[IDS[b]]; ks=list(mx); tot=sum(mx.values()); 
        if rng.random()>tot/24*(1+2.2*clump[j,i]): continue
        t=ks[np.searchsorted(np.cumsum([mx[k] for k in ks]),rng.random()*tot)]; hh_=h[j,i]; sl=slope[j,i]
        if t in("oak","birch") and IDS[b]!="whisperwood" and rng.random()>.13+.95*grove[j,i]: continue      # groves with open meadow between them
        if t=="reeds":
            if not -.5<hh_<1.6: continue
        elif t=="coral":
            if not -14<hh_<.6: continue
        elif hh_<1.3 and not(t in("deadtree","palm") and hh_>.4): continue
        if wetm[j,i]<(1.9 if t in SMALL else 2.6): continue
        if sl<(.72 if t.startswith("rock") else .86) or P[j,i]<(3 if t in SMALL else 6) or lava[j,i]>.05: continue
        if any((x-s[0])**2+(z-s[1])**2<(s[2]*(1.12 if k=="hearthwall" else .8))**2 for k,s in SITES.items()): continue
        rad=0 if t in SMALL else(2 if t not in("giant","rock_c") else 4)
        if rad and occ[max(0,j-rad):j+rad+1,max(0,i-rad):i+rad+1].any(): continue
        if rad: occ[j,i]=True
        recs.append((TY.index(t),x,z,rng.uniform(.78,1.3)*(1.15 if clump[j,i]>.2 else 1),rng.random()))
    bush_=TY.index("bush"); rb=np.random.default_rng(31)          # bushes at the foot of the faces, in the green lands
    for x,y,z,a,sxz,sy,t in cl:
        if rb.random()>.1: continue
        d=rb.uniform(1.8,3.0)*sxz; u=rb.uniform(-3,3)*sxz; bx,bz=x+np.sin(a)*d+np.cos(a)*u,z+np.cos(a)*d-np.sin(a)*u; i,j=int((bx+H)/S),int((bz+H)/S)
        if IDS[bid[j,i]] in("verdant_vale","whisperwood","mirror_lakes","stormcrest") and h[j,i]>1.3 and slope[j,i]>.8 and P[j,i]>3 and wetm[j,i]>2: recs.append((bush_,bx,bz,rb.uniform(.9,1.6),rb.random()))
    rk=np.random.default_rng(47)          # grass stands right against the faces, and fallen blocks lie half sunk before them
    for x,y,z,a,sxz,sy,t in cl:
        for u in np.arange(-2.4,2.5,1.6):
            for d in np.arange(.2,3.6,.3):                 # walk out until the ground levels: that is the foot
                d_=d*sxz if d<1 else d+sxz-1; bx,bz=x+np.sin(a)*d_+np.cos(a)*u*sxz,z+np.cos(a)*d_-np.sin(a)*u*sxz; i,j=int((bx+H)/S+.5),int((bz+H)/S+.5)
                if slope[j,i]>.86: break
            else: continue
            if IDS[bid[j,i]] not in("verdant_vale","whisperwood","mirror_lakes","stormcrest") or h[j,i]<1.3 or P[j,i]<4 or wetm[j,i]<1.3: continue
            for k in range(int(rk.integers(1,3)) if min(np.hypot(bx,bz-372),np.hypot(bx+10,bz-452))>190 else 0): recs.append((TY.index("footgrass"),bx+rk.normal(0,.45),bz+rk.normal(0,.45),rk.uniform(1.2,1.9),rk.random()))
            if rk.random()<.14 and min(np.hypot(bx,bz-372),np.hypot(bx+10,bz-452))>190: recs.append((TY.index("rock_a"),bx+np.sin(a)*rk.uniform(.3,1.6),bz+np.cos(a)*rk.uniform(.3,1.6),rk.uniform(.35,.75),rk.random()))
    for x,y,z,a,sxz,sy,t in cl:                      # green on the ledges: where the old slope still rises above a brow
        if rb.random()>.3: continue
        top=y+(4,8,13)[t//2]*sy; u=rb.uniform(-2.5,2.5)*sxz
        for d in(1.2,2.0,2.8):
            bx,bz=x-np.sin(a)*d*sxz+np.cos(a)*u,z-np.cos(a)*d*sxz-np.sin(a)*u; i,j=int((bx+H)/S+.5),int((bz+H)/S+.5)
            if h[j,i]>top+.3 and IDS[bid[j,i]] in("verdant_vale","whisperwood","mirror_lakes","stormcrest") and P[j,i]>6 and wetm[j,i]>2:
                tree=rb.random()<.25; recs.append((TY.index("oak") if tree else bush_,bx,bz,rb.uniform(.4,.55) if tree else rb.uniform(1.0,1.8),rb.random())); break
    # the middle distance of the open lands: something small every twenty paces or so, in groups with calm between
    rd=np.random.default_rng(555); G_=23.0; occd=occ.copy()
    # what stands together in each land. bush, fern and rock_b are swapped for the land's own shapes by world.gd (REGIONAL)
    #        stones, low things, lone tree, drift of small ones; the rest of the lot is calm
    DRESS=dict(verdant_vale=((.17,"rock_b"),(.17,"bush"),(.09,("oak","oak","oak","birch")),(.19,"flowerpatch")),
        mirror_lakes=((.17,"rock_b"),(.28,"bush"),(.09,("oak","birch","birch")),(.19,"flowerpatch")),
        sunscar_dunes=((.14,"rock_b"),(.26,"bush"),(.16,("cactus","rock_c","rock_c","deadtree")),(.30,"flowerpatch")),
        cinderlands=((.16,"rock_b"),(.34,"bush"),(.10,("charred",)),(.05,"oreknob")),
        whisperwood=((.08,"rock_b"),(.34,"bush"),(.05,("mushtree",)),(.14,"fern")),
        gloomfen=((.04,"rock_b"),(.40,"bush"),(.09,("deadtree",)),(.16,"reeds")),
        stormcrest=((.06,"rock_b"),(.38,"bush"),(.08,("stormpine","rock_c")),(.14,"bush")),
        frostveil=((.06,"rock_b"),(.34,"bush"),(.07,("snowpine",)),(.05,"crystal")),
        sunken_coast=((.07,"rock_b"),(.40,"bush"),(.05,("palm",)),(.12,"flowerpatch")),
        hollow_deep=((.05,"rock_b"),(.38,"bush"),(.04,("mushtree",)),(.12,"fern")))
    def room(x,z,rad=2):
        i,j=int((x+H)/S),int((z+H)/S)
        if not(3<i<N-4 and 3<j<N-4) or IDS[bid[j,i]] not in DRESS: return None
        if h[j,i]<(.55 if IDS[bid[j,i]]=="sunken_coast" else 1.3) or slope[j,i]<(.76 if IDS[bid[j,i]]=="stormcrest" else .9) or wetm[j,i]<(1. if IDS[bid[j,i]] in("gloomfen","sunken_coast") else 2.8) or P[j,i]<5.5 or trod[j,i]>.15 or vd[j,i]<46 or lava[j,i]>.05: return None
        if any((x-s[0])**2+(z-s[1])**2<s[2]**2 for s in SITES.values()) or occd[j-rad:j+rad+1,i-rad:i+rad+1].any(): return None
        occd[j,i]=True; return i,j
    def put(t,x,z,s): recs.append((TY.index(t),x,z,s,rd.random()))
    lots=[]
    for gx in np.arange(-H+30,H-30,G_):
        for gz in np.arange(-H+30,H-30,G_):
            x,z=gx+rd.uniform(2,G_-2),gz+rd.uniform(2,G_-2); what=rd.random()
            at=room(x,z)
            if at is not None and IDS[bid[at[1],at[0]]] in("sunscar_dunes","cinderlands","whisperwood","gloomfen","mirror_lakes","stormcrest","frostveil","sunken_coast","hollow_deep"):     # bare lands take a second lot in the same square
                x2,z2=gx+rd.uniform(2,G_-2),gz+rd.uniform(2,G_-2); w2=rd.random(); a2=room(x2,z2)
                if a2 is not None: lots.append((x2,z2,w2,a2))
            if at is not None and IDS[bid[at[1],at[0]]] in("stormcrest","frostveil","sunken_coast","hollow_deep"):     # the wide uplands, the shore and the deep a third and a fourth
                for _ in range(4 if IDS[bid[at[1],at[0]]]=="stormcrest" else 2):
                    x3,z3=gx+rd.uniform(2,G_-2),gz+rd.uniform(2,G_-2); w3=rd.random()*.55; a3=room(x3,z3,1)
                    if a3 is not None: lots.append((x3,z3,w3,a3))
            lots.append((x,z,what,at))
    for x,z,what,at in lots:
        if at is None: continue
        ang=rd.uniform(0,6.3); land=IDS[bid[at[1],at[0]]]; (ps,st),(pl,low),(pt,tree),(pd,dr)=DRESS[land]
        def near(d): a=ang+rd.uniform(-1.2,1.2); return x+np.cos(a)*d,z+np.sin(a)*d
        if what<ps:                                    # stones half sunk in the ground
            put(st,x,z,rd.uniform(.45,.8))
            for _ in range(rd.integers(1,3)): put(st,*near(rd.uniform(1.2,2.6)),rd.uniform(.22,.4))
        elif what<ps+pl:                               # the low shapes of this land
            for k in range(rd.integers(2,5)): put(low,*(near(rd.uniform(1.4,3.4)) if k else (x,z)),rd.uniform(.6,1.3))
        elif what<ps+pl+pt:                            # one tall thing on its own
            put(tree[int(rd.integers(len(tree)))],x,z,rd.uniform(.9,1.3))
            if rd.random()<.5: put(low,*near(rd.uniform(2.0,3.2)),rd.uniform(.6,.9))
        elif what<ps+pl+pt+pd:                         # a drift of small ones
            for _ in range(rd.integers(14,26) if dr=="flowerpatch" and land not in("sunscar_dunes","stormcrest") else rd.integers(3,7)): u,v=rd.normal(0,3.6),rd.normal(0,1.5); put(dr,x+u*np.cos(ang)-v*np.sin(ang),z+u*np.sin(ang)+v*np.cos(ang),rd.uniform(.8,1.3))
    FL=dict(verdant_vale=.60,mirror_lakes=.45,whisperwood=.16)   # flowers grow in drifts
    M=420000; fx_=rng.uniform(-H+20,H-20,M); fz_=rng.uniform(-H+20,H-20,M); ii=((fx_+H)/S).astype(int); jj=((fz_+H)/S).astype(int); lot=rng.random(M)
    for x,z,i,j,b,l in zip(fx_,fz_,ii,jj,bid[jj,ii],lot):
        if drift[j,i]>.08 and l<FL.get(IDS[b],0)*(.5+2*drift[j,i]) and h[j,i]>1.3 and slope[j,i]>.9 and wetm[j,i]>1.7 and trod[j,i]<.2 and np.hypot(x,z-360)>16: recs.append((TY.index("flowerpatch"),x,z,rng.uniform(.8,1.35),rng.random()))
    rf=np.random.default_rng(909); FAN={TY.index("rock_a"):.9,TY.index("rock_b"):1.3,TY.index("rock_c"):2.6}
    for t,x,z,sz,_ in list(recs):                    # on the storm heights broken slate fans out below the rocks (flowerpatch is scree there)
        if t not in FAN or IDS[bid[int((z+H)/S),int((x+H)/S)]]!="stormcrest" or rf.random()>.6: continue
        n=nrm[int((z+H)/S),int((x+H)/S)]; a=np.arctan2(n[2],n[0]) if np.hypot(n[0],n[2])>.08 else rf.uniform(0,6.3)
        for k,d in enumerate((.5,1.6,2.5)[:int(rf.integers(1,4))]):
            b=a+rf.uniform(-.35,.35)*k; px,pz=x+np.cos(b)*(FAN[t]*sz+d),z+np.sin(b)*(FAN[t]*sz+d); i,j=int((px+H)/S),int((pz+H)/S)
            if h[j,i]>1.3 and slope[j,i]>.76 and wetm[j,i]>2 and trod[j,i]<.2: recs.append((TY.index("flowerpatch"),px,pz,max(.5,1.0-.18*k),rf.random()))
    mr=np.random.default_rng(311); TF=TY.index("flowerpatch"); cz_=coastal[...,0]
    for gx in np.arange(-H+30,H-30,9.0):             # marram stands in thick clumps along the dune edge, where the sand meets the grass
        for gz in np.arange(-H+30,H-30,9.0):
            x,z=gx+mr.uniform(1,8),gz+mr.uniform(1,8); i,j=int((x+H)/S),int((z+H)/S)
            if IDS[bid[j,i]]!="sunken_coast": continue
            nb=cz_[j-4:j+5:2,i-4:i+5:2]; edge=nb.max()>.6 and nb.min()<.4                # else a lone tuft now and then out on the open sand
            if mr.random()>(.45 if edge else .08): continue
            for k in range(int(mr.integers(3,7)) if edge else int(mr.integers(1,4))):
                px,pz=x+mr.normal(0,1.1),z+mr.normal(0,1.1); i,j=int((px+H)/S),int((pz+H)/S)
                if h[j,i]>.7 and slope[j,i]>.85 and wetm[j,i]>1.2 and trod[j,i]<.15 and P[j,i]>5.5 and not any((px-s[0])**2+(pz-s[1])**2<s[2]**2 for s in SITES.values()): recs.append((TF,px,pz,mr.uniform(1.0,1.6),mr.random()))
    rv=np.random.default_rng(812); PINE_=TY.index("pine")      # rows of small conifers along the sides of the valley view
    for d0 in np.arange(95,340,9.):
        for side in(-1,1):
            if rv.random()<.35: continue
            base=side*np.radians(rv.uniform(20,33))
            for k in range(int(rv.integers(2,7))):
                d=d0+rv.normal(0,3); a=base+rv.normal(0,3.2/d0)
                x=VIEW[0]+(VIEW[2]*np.cos(a)-VIEW[3]*np.sin(a))*d; z=VIEW[1]+(VIEW[3]*np.cos(a)+VIEW[2]*np.sin(a))*d; i,j=int((x+H)/S),int((z+H)/S)
                if h[j,i]>1.3 and slope[j,i]>.82 and P[j,i]>6 and wetm[j,i]>2 and trod[j,i]<.2 and not any((x-s_[0])**2+(z-s_[1])**2<s_[2]**2 for s_ in SITES.values()): recs.append((PINE_,x,z,rv.uniform(.42,.7),rv.random()))
    CLEAR={TY.index(n) for n in ("oak","birch","pine","rock_a","rock_b","rock_c","bush","berrybush","oreknob")}     # nothing stands in the poster's foreground
    def fore_(x,z): u=(x-VIEW[0])*VIEW[2]+(z-VIEW[1])*VIEW[3]; v=(x-VIEW[0])*-VIEW[3]+(z-VIEW[1])*VIEW[2]; return -4<u<24 and abs(v)<5+u*.6
    recs=[r_ for r_ in recs if not(r_[0] in CLEAR and fore_(r_[1],r_[2]))]
    def sea_fan(x,z): return 1096<z<1345 and abs(x-119)<22+.3*max(z-1100,0)      # nothing tall between the dune and the sea
    recs=[r_ for r_ in recs if not(sea_fan(r_[1],r_[2]) and TY[r_[0]] in("palm","bush","rock_a","rock_b","rock_c","oreknob","dead","deadtree"))]
    dr=np.random.default_rng(640)
    def lay(t,x,z,sc):
        i,j=int((x+H)/S),int((z+H)/S)
        if h[j,i]>.25 and slope[j,i]>.8 and trod[j,i]<.3 and P[j,i]>(5.8 if t=="marram" else 3.2): recs.append((TY.index(t),x,z,sc,dr.random()))
    for x in np.arange(22,205,2.6):                        # marram all along the dune's back, driftwood under it
        cz=1098+.0016*(x-112)**2
        for k in range(int(dr.integers(1,4))): lay("marram",x+dr.normal(0,1.2),cz+7*float(hat(x,cz,fbm(1/45,2,470)))+dr.normal(0,4.5),dr.uniform(1.0,1.7))
        if dr.random()<.16: lay("driftwood",x,cz+dr.uniform(9,20),dr.uniform(.8,1.3))
    for z in np.arange(1176,1330,5.5):                     # the tide leaves its line along both banks
        for side in(-1,1):
            w_=10+52*float(ss(1165,1330,z)); x=128+9*np.sin((z-1170)/38)+side*w_*dr.uniform(1.08,1.3)
            if dr.random()<.45: lay("driftwood",x,z,dr.uniform(.7,1.4))
            if dr.random()<.5: lay("marram",x+side*dr.uniform(2,6),z+dr.uniform(-2,2),dr.uniform(.9,1.5))
    for x,z,sz in((97,1114,1.5),(131,1122,1.15),(106,1150,1.0)): recs.append((TY.index("driftwood"),x,z,sz,dr.random()))
    def lowfoot(x,z): return TY[t_] not in("flowerpatch","marram","footgrass") or IDS[bid[int((z+H)/S),int((x+H)/S)]]!="sunken_coast" or P[int((z+H)/S),int((x+H)/S)]>5.8
    kept=[]
    for r_ in recs:
        t_=r_[0]
        if lowfoot(r_[1],r_[2]): kept.append(r_)
    recs=kept
    # palms frame the way to the sea on both hands, leaning in toward it
    for x,z in((96,1064),(90,1076),(94,1090),(127,1068),(134,1083),(130,1097),(88,1118),(83,1127),(141,1112),(145,1126),(92,1146),(148,1148)): recs.append((TY.index("palm"),x,z,dr.uniform(.9,1.25),dr.random()))
    rs=np.random.default_rng(77)
    for (ax_,az_),(bx2,bz2) in zip(TRACK[1:-1],TRACK[2:]):              # a few stones lie at the edges of the track
        d=np.array((bx2-ax_,bz2-az_)); n=np.array((-d[1],d[0]))/np.hypot(*d)
        for k in range(2):
            t=rs.random(); side=rs.choice((-1,1))*rs.uniform(2.6,3.8); x,z=ax_+d[0]*t+n[0]*side,az_+d[1]*t+n[1]*side
            recs.append((TY.index("rock_a"),x,z,rs.uniform(.16,.3),rs.random()))
    passes.append(recs)
moved=bid_mix!=bid_h
def moved_(r_): return moved[int((r_[2]+H)/S),int((r_[1]+H)/S)]
recs=[r_ for r_ in passes[0] if not moved_(r_)]+[r_ for r_ in passes[1] if moved_(r_)]
bid=D_bid
def snow_at(r_): return snowy[int((r_[2]+H)/S),int((r_[1]+H)/S)]
dressed=[]
for r_ in recs:
    i_,j_=int((r_[1]+H)/S),int((r_[2]+H)/S); t_=TY[r_[0]]
    if t_=="snowpine" and snowy[j_,i_]<.4: r_=(TY.index("stormpine"),)+tuple(r_[1:])
    elif t_=="crystal" and W[6][j_,i_]>.02 and snowy[j_,i_]<.4 and W[7][j_,i_]<.5 and W[9][j_,i_]<.3: continue
    dressed.append(r_)
recs=dressed
print("borders: cells re-planted",int(moved.sum()),"props",len(recs))
h,slope,trod,wetm=true_
recs=[r_ for r_ in recs if cave_[int((r_[2]+H)/S),int((r_[1]+H)/S)]>5]     # nothing stands in the water
recs=TOWN.clear(recs,TY)
# the banks of the deep water are its brightest place: tall caps and crystals lean over it
cr=np.random.default_rng(480); lamps=[]
def bank_lamp(x,z):
    i,j=int((x+H)/S),int((z+H)/S)
    if not(.3<h[j,i]<4.5) or cave_[j,i]<1.2 or P[j,i]<6: return
    crystal=cr.random()<.4; recs.append((TY.index("crystal" if crystal else "mushtree"),x,z,cr.uniform(.9,1.5) if crystal else cr.uniform(.55,1.15),cr.random()))
    if cr.random()<.55: recs.append((TY.index("fern"),x+cr.normal(0,1.8),z+cr.normal(0,1.8),cr.uniform(.7,1.2),cr.random()))
    if cave_[j,i]<7: lamps.append([round(float(x),1),round(float(z),1),4.5 if crystal else 6.,0 if crystal else 1+(int(x)+int(z))%2])
for k in range(17):
    a=k*.37+cr.uniform(-.12,.12); r_=POOL[2]+cr.uniform(3,7); bank_lamp(POOL[0]+np.cos(a)*r_,POOL[1]+np.sin(a)*r_)
for (ax_,az_,aw),(bx2,bz2,bw) in zip(CAVE[:-1],CAVE[1:]):
    d=np.array((bx2-ax_,bz2-az_)); n_=np.array((-d[1],d[0]))/np.hypot(*d)
    for t in (.2,.7):
        for side in(-1,1):
            off=side*(aw+(bw-aw)*t+cr.uniform(2.5,6)); bank_lamp(ax_+d[0]*t+n_[0]*off,az_+d[1]*t+n_[1]*off)
# crystals and mushrooms light the ground around them in the Hollow Deep
glow=np.zeros((N,N,3)); r_=8; dd=np.hypot(*np.mgrid[-r_:r_+1,-r_:r_+1]); f_=np.clip(1-dd/r_,0,1)**2
for t,x,z,sz,_ in recs:
    if t in(TY.index("crystal"),TY.index("mushtree")):
        i,j=int((x+H)/S),int((z+H)/S); k=W[9][j,i]
        if k>.3: c=hx("#4fb4ff")*.9 if t==TY.index("crystal") else (hx("#b45cf0") if (int(x)+int(z))%2 else hx("#35c8b8"))*.75; a=glow[j-r_:j+r_+1,i-r_:i+r_+1]; np.maximum(a,f_[...,None]*c*min(sz,1.3)*k,out=a)
# ash lies in pale wind-shaped drifts over black broken slab; the wood floor is mottled moss and needle litter
ash_=ss(-.04,.22,fbm(1/34,3,611)+.25*fbm(1/9,2,612))*W[7]*(1-trod)*(lava<.05); col=col*(1-ash_[...,None]*.7)+hx("#c4bcb8")*ash_[...,None]*.7
slab_=np.maximum(ss(.09,.05,np.abs(fbm(1/16,2,613))),ss(.09,.13,fbm(1/13,3,614)+.3*fbm(1/5,2,615)))*W[7]*(1-trod)*(lava<.05); col=col*(1-slab_[...,None]*.85)+hx("#1c161e")*slab_[...,None]*.85
col=col*(1-W[1][...,None]*(1-trod[...,None])*(1-np.array([.76,.93,.95])))     # the wood lives in a blue-green shade
mot_=fbm(1/27,3,621)*W[1]*(1-trod); col=col*(1-ss(.02,.3,mot_)[...,None]*.55)+hx("#1f4a3c")*ss(.02,.3,mot_)[...,None]*.55; col=col*(1-ss(.04,.3,-mot_)[...,None]*.45)+hx("#8a7a3a")*ss(.04,.3,-mot_)[...,None]*.45
col=col*(1-W[2][...,None]*(1-trod[...,None])*(1-np.array([.88,.98,.98])))     # by the lakes the green turns cool and silvery,
ml_=ss(.04,.26,fbm(1/19,3,631)+.3*fbm(1/6,2,632))*W[2]*(1-trod)*.34; col=col*(1-ml_[...,None])+hx("#7c90d0")*ml_[...,None]      # with blue drifts of small flowers,
silt_=ss(.1,.34,fbm(1/31,3,633))*W[2]*(1-trod)*.3; col=col*(1-silt_[...,None])+hx("#b8dcb8")*silt_[...,None]
bog_=ss(-.02,.24,fbm(1/21,3,641)+.3*fbm(1/7,2,642))*W[4]*(1-trod)*.6; col=col*(1-bog_[...,None])+hx("#3c3450")*bog_[...,None]      # and the fen is blotched with peat and teal moss
peat_=ss(.04,.28,-fbm(1/21,3,641)+.3*fbm(1/9,2,643))*W[4]*(1-trod)*.5; col=col*(1-peat_[...,None])+hx("#2e7460")*peat_[...,None]
# Stormcrest is a golden moor under a slate sky: straw turf with hard-edged drifts of deep heather, rusty bracken,
# dark sedge and pale scree, so that no slope is left airbrushed
sc_=W[5]*(1-trod)
def drift(mask,c,k=1.):
    global col
    m=(mask*sc_*k)[...,None]; col=col*(1-m)+hx(c)*m
drift(ss(.02,.07,fbm(1/19,3,654)+.3*fbm(1/6,2,655)),"#e0c46c",.85)      # sunlit straw
drift(ss(.06,.11,-fbm(1/15,3,656)+.3*fbm(1/5,2,657)),"#a46a34",.8)    # rusty bracken
drift(ss(.05,.09,fbm(1/13,3,658)+.35*fbm(1/5,2,659)),"#46603f",.8)     # dark sedge
drift(ss(.03,.08,fbm(1/23,3,651)+.3*fbm(1/7,2,652)),"#74486a",.55)     # heather
drift(ss(.10,.16,-fbm(1/29,3,651)+.35*fbm(1/6,2,653)),"#949bb0",.75)   # scree
wet_=(ss(11,1.5,cave_)*ss(.4,.8,W[9]))[...,None]; col=col*(1-wet_*.8)+hx("#24263f")*wet_*.8      # dark wet stone about the deep water
def lay_(how,paint):
    global col
    m=(how*(1-trod)*(h>-.3))[...,None]; col=col*(1-m)+paint*m
speck_=ss(.02,.14,fbm(1/5,2,962))[...,None]; wide_=ss(-.1,.2,fbm(1/19,3,963))[...,None]; lit_=(1+.14*ao)
SNOW_=hx("#dfe4ec")
rock_=(hx("#48444e")*(1-wide_)+hx("#6a626a")*wide_)*(1-speck_*.45)+hx("#8b8288")*speck_*.45
lay_(FC,(rock_*(1-patch_(fc_side)[...,None])+SNOW_*patch_(fc_side)[...,None])*lit_)        # snow over bare dark rock and wet gravel
moor_=(hx("#85803e")*(1-wide_)+hx("#6f6a48")*wide_)*(1+.1*speck_)
lay_(FS,(moor_*(1-patch_(fs_side)[...,None])+SNOW_*patch_(fs_side)[...,None])*lit_)        # snow patches on the moor
grit_=(hx("#5b4b46")*(1-wide_)+hx("#7a6255")*wide_)*(1-speck_*.4)+hx("#a48a70")*speck_*.4
lay_(CD,grit_*lit_)                                                                        # dark gravel between ash and sand
sedge_=(hx("#7d6844")*(1-wide_)+hx("#a08a5c")*wide_)*(1-speck_*.4)+hx("#54503c")*speck_*.4
lay_(FG,(sedge_*(1-patch_(fg_side)[...,None])+SNOW_*patch_(fg_side)[...,None])*lit_)       # frozen sedge before the open water
colm=col*(1-painted)+((hx("#b8935f")*(1-cold)+col*.8*cold)*(1-np.clip(W[9]+W[7],0,1)[...,None])+hx("#8d84c0")*W[9][...,None]+hx("#554a50")*W[7][...,None])*painted      # the map is taken from the finished ground, every land's own painting on it
png(col*shade*(1-.25*W[9][...,None])+glow*.85,"ground.bin")
recs=[r for r in recs if not(r[0]==TY.index("rock_b") and np.hypot(r[1]+79.7,r[2]-262)<8)]     # no boulder in the way of the first view
C=64; q=np.array(recs); cx=((q[:,1]+H)//C).astype(int); cz=((q[:,2]+H)//C).astype(int); nc=int(2*H//C); o=np.lexsort((q[:,0],cz*nc+cx)); q=q[o]; key=(cz*nc+cx)[o]
rec=np.zeros(len(q),dtype=[("x","<u2"),("z","<u2"),("t","u1"),("s","u1"),("r","u1"),("p","u1")]); rec["x"]=(q[:,1]+H)*20; rec["z"]=(q[:,2]+H)*20; rec["t"]=q[:,0]; rec["s"]=(q[:,3]*100).clip(0,255); rec["r"]=q[:,4]*255
rec.tofile(OUT/"props.bin"); off=np.searchsorted(key,np.arange(nc*nc+1)).astype("<u4"); off.tofile(OUT/"props_index.bin")
# map image
L=np.clip((nrm@(np.array([-.5,.75,-.45])))/1.0,0,1.2)[...,None]; mp=(gaussian_filter(colm,(2.2,2.2,0))*(1-steep[...,None])+rock*steep[...,None])*(.45+.6*L); wat=(h<0)[...,None]; mp=mp*(1-wat)+(hx("#3f93c8")*(1+np.clip(h[...,None],-14,0)/30))*wat; Image.fromarray(mp.clip(0,255).astype("u1")).resize((800,800),Image.BOX).save(OUT/"map.png")
json.dump(dict(size=3200,n=N,step=S,chunk=C,biomes=IDS,centers={b[0]:b[1] for b in B},sites=sites,towns=TOWN.sites,pools=pools+TOWN.pools,prop_types=TY,cave=dict(x=563,z=-243,r=112,lamps=sorted(lamps,key=lambda l:abs(np.hypot(l[0]-POOL[0],l[1]-POOL[1])-POOL[2]))[:16])),open(OUT/"world.json","w"),indent=1)
print("height",h.min().round(1),h.max().round(1),"props",len(q),{TY[k]:int(v) for k,v in zip(*np.unique(q[:,0].astype(int),return_counts=True))}); print({b:round(float((bid==i)[h>0].mean()*100),1) for i,b in enumerate(IDS)},sites)
import bake_shore; bake_shore.bake()
import bake_kinds; bake_kinds.bake()
