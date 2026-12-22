#!/usr/bin/env python3
"""Paints assets/fx/atlas.png: 32 effect shapes, 8 x 4 cells of 128 px.
Red = shape, green = bright core, blue = how late a spot burns away (effects dissolve from the edges)."""
import numpy as np, pathlib
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, zoom
N=512; C=N//2; OUT=pathlib.Path(__file__).parents[2]/"assets/fx"; rng=np.random.default_rng(7)
Y,X=np.mgrid[0:N,0:N]; x=(X-C)/C; y=(C-Y)/C; R=np.hypot(x,y); A=np.arctan2(y,x)
def noise(s,seed=0):
    r=np.random.default_rng(seed+11); o=np.zeros((N,N)); a=1
    for k in range(4): g=r.random((s*2**k+3,)*2); z=zoom(g,N/(s*2**k),order=1)[:N,:N]; o+=z*a; a*=.5
    return (o-o.min())/np.ptp(o)
NO=noise(5)
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def poly(ps,blur=0):
    im=Image.new("L",(N,N)); d=ImageDraw.Draw(im); [d.polygon([(C+a*C,C-b*C) for a,b in p],fill=255) for p in ps]
    m=np.asarray(im)/255.; return gf(m,blur) if blur else m
def pack(shape,core=None,soft=False,rough=.38):
    d=edt(shape>.5)/N*2; d=d/max(d.max(),1e-6)
    core=ss(.35,.8,d) if core is None else core
    return np.stack([shape,np.clip(core,0,1)*np.minimum(shape*1.2,1),np.clip(d**.7*(1-rough)+NO*rough,0,1)],-1)
def curve(pts,w,n=60):
    """tapered stroke through points (Catmull-Rom); w is a function of 0..1"""
    P=np.array(pts,float); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); q=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,n//(len(P)-3),endpoint=False): a,b,c,d=P[i-1:i+3]; q.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    q=np.array(q+[P[-2]]); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nn=np.stack([-t[:,1],t[:,0]],1); ww=np.array([w(u) for u in np.linspace(0,1,len(q))])[:,None]
    return list(map(tuple,np.vstack([q+nn*ww,(q-nn*ww)[::-1]])))
star=lambda n,a,b,o=0,j=0:[((a if k%2==0 else b)*(1+(rng.random()-.5)*j)*np.cos(o+k*np.pi/n),(a if k%2==0 else b)*(1+(rng.random()-.5)*j)*np.sin(o+k*np.pi/n)) for k in range(2*n)]
S=[]
S.append(np.stack([ss(1,.0,R)**1.6,ss(.45,.0,R),1-R*.8],-1))                                            # 0 glow
fl=lambda s,dx=0,dy=0:[(dx+a*s,dy+b*s) for a,b in curve([(.0,-.86),(.40,-.62),(.50,-.18),(.24,.22),(.34,.55),(.02,.95)],lambda u:0.004)[:61]]+[(dx+a*s,dy+b*s) for a,b in [(.02,.95),(-.05,.55),(-.12,.40),(-.24,.62),(-.30,.25),(-.50,-.10),(-.44,-.55),(-.2,-.82)]]
f=gf(poly([fl(1)]),5)>.5; f2=gf(poly([fl(.56,.0,-.32)]),6); S.append(pack(gf(f*1.,2),ss(.25,.7,f2)))        # 1 flame
S.append(pack(gf(poly([star(4,.97,.13)]),2),ss(.55,.0,R)))                                               # 2 star
hz=np.full((N,N),-1.); lit=np.zeros((N,N)); bl=np.zeros((N,N))                                             # each lobe is a lit ball; the nearest one wins
for a,b,r in[(-.46,-.16,.40),(.44,-.20,.42),(.06,.32,.50),(-.40,.26,.34),(-.06,-.30,.48)]:
    d2=((x-a)**2+(y-b)**2)/r**2; h=np.sqrt(np.clip(1-d2,0,1))*r+(.10 if r<.4 else 0); w=(d2<1)&(h>hz); hz[w]=h[w]; bl=np.maximum(bl,ss(1.,.90,d2))
    q=np.clip(-.40*(x-a)/r+.72*(y-b)/r+.50*np.sqrt(np.clip(1-d2,0,1)),-1,1); lit[w]=(ss(-.25,.15,q)*.45+ss(.35,.72,q)*.55)[w]
S.append(np.stack([gf(bl,3),gf(lit,9)*np.minimum(bl*1.2,1),np.clip((1-R)*.55+NO*.55,0,1)],-1))            # 3 puff
dr=np.hypot(x*1.0,(y+.28))-.46; tip=(np.abs(x)<(.86-y)*.40)&(y>-.05)&(y<.9); d=gf(((dr<0)|tip)*1.,5); S.append(pack(ss(.35,.65,d),np.clip(ss(.17,.05,np.hypot(x+.16,(y+.22)*.7))+.25*ss(-.2,-.6,y),0,1)))   # 4 drop
S.append(pack(gf(poly([curve([(-.85,-.55),(-.62,.1),(-.05,.42),(.55,.2),(.86,-.35)],lambda u:.17*np.sin(np.pi*u)**.7+.005),curve([(.15,.55),(.38,.75),(.6,.66)],lambda u:.06*np.sin(np.pi*u)),curve([(-.55,.45),(-.4,.7),(-.2,.76)],lambda u:.05*np.sin(np.pi*u))]),3)))  # 5 splash
lf=poly([curve([(-.85,-.35),(-.2,-.02),(.35,.1),(.92,.32)],lambda u:.36*np.sin(np.pi*u**.8)**.9+.004)]); vein=gf(poly([curve([(-.95,-.42),(-.2,-.02),(.35,.1),(.8,.27)],lambda u:.022)]),2); S.append(pack(gf(lf,2),np.clip(vein*.9+ss(.0,.4,y-x*.35)*.45,0,1),rough=.25))  # 6 leaf
pt=poly([curve([(0,-.85),(.05,-.2),(-.02,.72)],lambda u:.46*np.sin(np.pi*u**1.35)**.8+.004)]); S.append(pack(gf(pt,3),ss(-.2,.9,y),rough=.2))                                     # 7 petal
def fork(p,a,L,w,k,o):
    q=[p]; n=6
    for i in range(n): a2=a+(rng.random()-.5)*1.25; q.append((q[-1][0]+np.cos(a2)*L/n,q[-1][1]+np.sin(a2)*L/n))
    for u,v in zip(range(n),range(1,n+1)): o.append(curve([q[u],((q[u][0]+q[v][0])/2,(q[u][1]+q[v][1])/2),q[v]],lambda t,u=u:w*(1-(u+t)/n*.85)+.004,20))
    if k: [fork(q[i],a+s*(.6+.4*rng.random()),L*.45,w*.55,k-1,o) for i,s in((2,1),(3,-1),(4,1))]
o=[]; fork((0,.98),-np.pi/2,1.9,.052,1,o); b=poly(o); S.append(pack(np.clip(gf(b,2)+gf(b,16)*.55,0,1),gf(b,2),rough=.15))                                                       # 8 bolt
sh=[(0,.96),(.26,.35),(.2,-.55),(0,-.92),(-.24,-.5),(-.22,.4)]; m=poly([sh]); S.append(pack(gf(m,1.5),poly([[(0,.96),(.26,.35),(.2,-.55),(.02,-.9),(.05,.3)]])*.9+poly([[(-.12,.3),(-.05,.6),(-.03,-.5),(-.1,-.4)]])*.4,rough=.1))  # 9 shard
rk=[(-.75,-.35),(-.55,.4),(-.05,.72),(.55,.55),(.82,-.05),(.45,-.62),(-.25,-.7)]; S.append(pack(gf(poly([rk]),1.5),poly([[(-.55,.4),(-.05,.72),(.55,.55),(.2,.12)]])*.9+poly([[(.55,.55),(.82,-.05),(.2,.12)]])*.45,rough=.1))    # 10 chunk
S.append(pack(np.clip(ss(.9,.86,R)*(.28+.72*ss(.62,.86,R)),0,1),np.clip(ss(.2,.12,np.hypot(x+.38,y-.4))+ss(.1,.05,np.hypot(x-.42,y+.44))*.6,0,1),rough=.1))                      # 11 bubble
w=.07+.05*np.sin(A*5+1)*np.sin(A*3); S.append(pack(ss(w,w*.4,np.abs(R-.84)),ss(.05,.0,np.abs(R-.86)),rough=.55))                                                                   # 12 shock ring
cr=np.clip(ss(.90,.86,R)*ss(.62,.68,np.hypot(x+.26,y+.10)),0,1); S.append(pack(gf(cr,2),ss(.68,.86,R)*ss(.70,.80,np.hypot(x+.2,y+.08)),rough=.25))                                  # 13 slash
tth=lambda s:[[(a-.13,s*.72),(a+.13,s*.72),(a+.02,s*(.05+.28*abs(a)))] for a in(-.62,-.31,0,.31,.62)]; gum=[curve([(-.86,s*.5),(-.45,s*.78),(0,s*.86),(.45,s*.78),(.86,s*.5)],lambda u:.075*np.sin(np.pi*u)**.5+.004) for s in(1,-1)]; m=poly(tth(1)+tth(-1)+gum); S.append(pack(gf(m,2),poly(tth(1)+tth(-1)),rough=.2))  # 14 jaws
sw=[curve([(np.cos(a0+u*4.2)*(.9-u*.75),np.sin(a0+u*4.2)*(.9-u*.75)) for u in np.linspace(0,1,8)],lambda t:.13*np.sin(np.pi*t)**.8+.004,120) for a0 in(0,2.09,4.19)]; S.append(pack(gf(poly(sw),4),rough=.45))      # 15 swirl
ru=ss(.03,.012,np.abs(R-.92))+ss(.018,.006,np.abs(R-.80))+ss(.02,.008,np.abs(R-.42)); im=Image.new("L",(N,N)); d=ImageDraw.Draw(im)
for k in range(8):   # eight overlapping petals
    a=k*np.pi/4; q=[(C+(np.cos(a)*.42+np.cos(t)*.37)*C,C-(np.sin(a)*.42+np.sin(t)*.37)*C) for t in np.linspace(a-2.1,a+2.1,40)]; d.line(q,fill=255,width=6)
for k in range(12): a=k*np.pi/6+.13; p=(C+np.cos(a)*C*.86,C-np.sin(a)*C*.86); d.ellipse([p[0]-9,p[1]-9,p[0]+9,p[1]+9],fill=255) if k%2 else d.polygon([(p[0],p[1]-13),(p[0]+11,p[1]),(p[0],p[1]+13),(p[0]-11,p[1])],fill=255)
S.append(np.stack([np.clip(ru+gf(np.asarray(im)/255.,1.5),0,1),np.clip(ru,0,1)*.6,.4+.6*NO],-1))          # 16 rune circle
sp=[curve([(np.cos(u*11)*(.06+u*.84),np.sin(u*11)*(.06+u*.84)) for u in np.linspace(0,1,22)],lambda t:.05+.035*t,300)]; S.append(pack(gf(poly(sp),2),rough=.2))                      # 17 spiral
S.append(np.stack([ss(1,.0,np.abs(x))**2*ss(1.,.55,np.abs(y)),ss(.35,.0,np.abs(x))*ss(1.,.6,np.abs(y)),.4+.6*NO],-1))                                                               # 18 beam
wd=[curve([(-.95,.30),(-.3,.48),(.35,.36),(.62,.05),(.36,-.14),(.2,.06)],lambda t:.075*np.sin(np.pi*t**.8)**.8+.004,120),curve([(-.8,-.1),(-.1,.06),(.5,-.28),(.9,-.42)],lambda t:.06*np.sin(np.pi*t)+.004),curve([(-.6,-.42),(0,-.32),(.42,-.62)],lambda t:.045*np.sin(np.pi*t)+.004)]; S.append(pack(gf(poly(wd),3),rough=.3))  # 19 wind
S.append(pack(gf(poly([star(9,.95,.42,.2,.35)]),2),gf(poly([star(9,.60,.30,.2,.3)]),5),rough=.3))          # 20 impact burst
S.append(pack(gf(poly([curve([(a-.10,.88-abs(a)*.25),(a+.10,.1),(a-.12,-.88+abs(a)*.3)],lambda t:.085*np.sin(np.pi*t)**.8+.003) for a in(-.5,0,.5)]),2),rough=.2))                   # 21 claws
o=[]
for k in range(7):
    a=k*2*np.pi/7+rng.random()*.5; p=(0,0); pts=[p]
    for i in range(5): p=(p[0]+np.cos(a+(rng.random()-.5)*1.1)*.19,p[1]+np.sin(a+(rng.random()-.5)*1.1)*.19); pts.append(p)
    o.append(curve(pts,lambda t:.06*(1-t)+.006,50)); o.append(curve([pts[2],(pts[2][0]+np.cos(a+.9)*.14,pts[2][1]+np.sin(a+.9)*.14),(pts[2][0]+np.cos(a+.8)*.28,pts[2][1]+np.sin(a+.8)*.28)],lambda t:.03*(1-t)+.004,20))
S.append(pack(gf(poly(o),2),gf(poly(o),1)*.0,rough=.1))                                                     # 22 cracks
hx,hy=x*1.25,(y+.08)*1.2; h=(hx**2+hy**2-.52)**3-hx**2*hy**3*1.6; S.append(pack(gf((h<0)*1.,4),ss(.26,.1,np.hypot(x+.3,y-.3))*.9,rough=.1))                                        # 23 heart
S.append(pack(gf(((np.abs(x)<.24)&(np.abs(y)<.78)|(np.abs(y)<.24)&(np.abs(x)<.78))*1.,7).__gt__(.5)*1.,rough=.1))                                                                # 24 plus
im=Image.new("L",(N,N)); d=ImageDraw.Draw(im)
for k in range(6):
    a=k*np.pi/3+np.pi/6; e=lambda r,t=0,b=(0,0):(C+(b[0]+np.cos(a+t)*r)*C,C-(b[1]+np.sin(a+t)*r)*C); d.line([(C,C),e(.92)],fill=255,width=26)
    for r0 in(.45,.68): b=(np.cos(a)*r0,np.sin(a)*r0); [d.line([(C+b[0]*C,C-b[1]*C),e(.24,s,b)],fill=255,width=20) for s in(.9,-.9)]
S.append(pack(gf(np.asarray(im)/255.,3),ss(.6,.0,R),rough=.1))                                             # 25 snowflake
S.append(pack(ss(.62,.58,R),ss(.42,.2,R),rough=.05))                                                       # 26 dot
o=[[(np.cos(a)*.99,np.sin(a)*.99),(np.cos(a-.035*w_)*r0,np.sin(a-.035*w_)*r0),(np.cos(a+.035*w_)*r0,np.sin(a+.035*w_)*r0)] for a,r0,w_ in[(k*2*np.pi/20+rng.random()*.15,.38+.3*rng.random(),1+1.6*rng.random()) for k in range(20)]]; S.append(pack(gf(poly(o),1.5),rough=.1))  # 27 speed lines
ch=lambda oy:[(-.62,oy-.30),(0,oy+.18),(.62,oy-.30),(.62,oy-.02),(0,oy+.48),(-.62,oy-.02)]; S.append(pack(gf(poly([ch(.25),ch(-.35)]),3),rough=.1))                            # 28 chevrons
z=lambda s,a,b:[(a-.4*s,b+.45*s),(a+.4*s,b+.45*s),(a+.4*s,b+.25*s),(a-.10*s,b-.25*s),(a+.4*s,b-.25*s),(a+.4*s,b-.45*s),(a-.4*s,b-.45*s),(a-.4*s,b-.25*s),(a+.10*s,b+.25*s),(a-.4*s,b+.25*s)]; S.append(pack(gf(poly([z(1.5,0,0)]),2),rough=.1))  # 29 Z
fe=[(np.cos(A_)*0+0,0) for A_ in()]; bf=poly([curve([(0,0),(.35,.42),(.72,.62)],lambda t:.26*np.sin(np.pi*t**.7)+.01),curve([(0,0),(-.35,.42),(-.72,.62)],lambda t:.26*np.sin(np.pi*t**.7)+.01),curve([(0,0),(.32,-.28),(.5,-.6)],lambda t:.18*np.sin(np.pi*t**.7)+.01),curve([(0,0),(-.32,-.28),(-.5,-.6)],lambda t:.18*np.sin(np.pi*t**.7)+.01)]); S.append(pack(gf(np.clip(bf+poly([curve([(0,.42),(0,0),(0,-.4)],lambda t:.045)]),0,1),2),ss(.25,.7,R)*.8,rough=.1))  # 30 butterfly
S.append(pack(ss(1,.97,R),ss(.86,.97,R),rough=0.0)); S[-1][...,0]=np.clip(ss(1.,.985,R)*(.22+.78*ss(.92,.965,R)),0,1); S[-1][...,2]=np.clip(1-R,0,1)                                # 31 danger disc: blue holds the radius
W=np.zeros((4*128,8*128,4)); W[...,3]=1
for i,s in enumerate(S): im=np.stack([np.asarray(Image.fromarray((np.clip(s[...,k],0,1)*255).astype("u1")).resize((124,124),Image.LANCZOS)) for k in range(3)],-1)/255.; r,c=divmod(i,8); W[r*128+2:r*128+126,c*128+2:c*128+126,:3]=im
OUT.mkdir(parents=True,exist_ok=True); Image.fromarray((W[...,:3]*255).astype("u1")).save(OUT/"atlas.png",optimize=True); print(len(S),"shapes",(OUT/"atlas.png").stat().st_size//1024,"KB")
