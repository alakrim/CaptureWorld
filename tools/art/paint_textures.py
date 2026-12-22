#!/usr/bin/env python3
"""Paints the two shared prop textures: foliage.png (cut-out leaf clusters, 2x2 atlas) and paint.png
(tileable brush grain for bark and rock). RGB stores a colour multiplier: 204 = 1.0."""
import pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT=pathlib.Path(__file__).parents[2]/"assets/props"; S=1024   # painted at twice the cell size

def col(v,warm=0.):
    """brightness multiplier v, warm>0 yellower, <0 bluer"""
    return tuple(int(np.clip(x*204,0,255)) for x in (v*(1+warm*.14),v*(1+warm*.04),v*(1-warm*.18)))+(255,)
def leaf(d,base,ang,L,W,v,warm,rng,serr=.0):
    u=np.array([np.cos(ang),np.sin(ang)]); s=np.array([-u[1],u[0]]); bend=rng.uniform(-.12,.12)*L
    ts=np.linspace(0,1,14); w=W*np.sin(np.pi*ts**.8)**.85*(1-.25*ts)
    mid=[base+u*L*t+s*bend*4*t*(1-t) for t in ts]
    a=[m+s*q*(1+serr*((i%2)*2-1)) for i,(m,q) in enumerate(zip(mid,w))]; b=[m-s*q*(1+serr*((i%2)*2-1)) for i,(m,q) in enumerate(zip(mid,w))]
    P=lambda pts:[tuple(p) for p in pts]
    d.polygon(P(a+b[::-1]),fill=col(v*.66,warm-.4))                                    # dark rim
    k=.82; a2=[m+(p-m)*k for p,m in zip(a,mid)]; b2=[m+(p-m)*k for p,m in zip(b,mid)]
    d.polygon(P(a2[1:-1]+mid[::-1][1:-1]),fill=col(v*1.08,warm+.25)); d.polygon(P(b2[1:-1]+mid[::-1][1:-1]),fill=col(v*.9,warm-.1))
    d.line(P(mid[1:10]),fill=col(v*1.2,warm+.4),width=max(3,int(W*.09)))
def cluster(seed,n,L,W,inner,serr=0.):
    rng=np.random.default_rng(seed); im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); c=np.array([S/2,S/2])
    items=[]
    for i in range(n):
        q=i/n; a=i*2.39996+rng.uniform(-.3,.3); r=max(0.,1-q*1.12)**.6*inner*S*rng.uniform(.6,1.1)
        items.append((c+np.array([np.cos(a),np.sin(a)])*r,a+rng.uniform(-.7,.7),q))
    for k in range(5): a=k*1.26+rng.uniform(-.4,.4); items.append((c-np.array([np.cos(a),np.sin(a)])*L*S*.42+rng.uniform(-30,30,2),a,.9+rng.uniform(-.2,.1)))
    for p,a,q in items:                                                                 # outer and back first
        l=L*S*rng.uniform(.75,1.15); tip=p+np.array([np.cos(a),np.sin(a)])*l
        o=np.linalg.norm(tip-c)
        if o>S*.485: l*=max(.35,1-(o-S*.485)/l)
        v=.70+.34*q+rng.uniform(-.09,.09)+(.10 if p[1]<S*.45 else -.06)*1.; leaf(d,p,a,l,W*S*rng.uniform(.8,1.15),v,(q-.55)*1.1+rng.uniform(-.2,.2),rng,serr)
    return im
def needle(seed):
    """a flat bough: stem along +x, needles swept toward the tip"""
    rng=np.random.default_rng(seed); im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); y=S/2
    def sprig(p0,p1,ln,count,v):
        u=(p1-p0)/np.linalg.norm(p1-p0); s=np.array([-u[1],u[0]])
        for i in range(count):
            t=i/count; p=p0+(p1-p0)*t; l=ln*(1-.55*t)*rng.uniform(.75,1.2)
            for side in (-1,1):
                e=p+(u*.62+s*side*.78)*l*rng.uniform(.85,1.1); vv=v+rng.uniform(-.13,.13)+.18*t
                m=(p+e)/2; n_=np.array([-(e-p)[1],(e-p)[0]])/(np.linalg.norm(e-p)+1e-9)*S*.017
                d.polygon([tuple(p),tuple(m+n_),tuple(e),tuple(m-n_)],fill=col(vv*(1.08 if side<0 else .9),(t-.5)*.6))
        d.line([tuple(p0),tuple(p1+u*ln*.4)],fill=col(v*.75,-.2),width=int(S*.02))
    for i in range(9):
        t=i/9; x=S*(.04+.74*t); ln=S*.42*(1-t*.75)
        for side in (-1,1): sprig(np.array([x,y]),np.array([x+ln*.62,y+side*ln*.82*rng.uniform(.8,1.05)]),S*.085*(1-.3*t),9,.78+.28*t)
    sprig(np.array([S*.02,y]),np.array([S*.9,y]),S*.11,22,.95)
    return im
def frond(seed):
    """a feather frond: midrib along +x with long leaflets"""
    rng=np.random.default_rng(seed); im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); y=S/2
    for i in range(17):
        t=i/17; x=S*(.02+.86*t); l=S*.47*np.sin(np.pi*(.18+.72*t))**.8
        for side in (-1,1):
            leaf(d,np.array([x+rng.uniform(-8,8),y+side*6]),side*(1.02-.35*t)+rng.uniform(-.06,.06),l*rng.uniform(.9,1.05),S*.036,.82+.28*t+(.08 if side<0 else -.05),(t-.5)*.7,rng)
    leaf(d,np.array([S*.8,y]),0,S*.19,S*.034,1.1,.3,rng)
    d.line([(0,y),(S*.9,y)],fill=col(1.15,.6),width=int(S*.016))
    return im

def foliage():
    atlas=Image.new("RGBA",(1024,1024),(204,204,204,0))
    for (i,j),im in (((0,0),cluster(3,34,.27,.074,.27)),((1,0),cluster(11,58,.19,.056,.34,.1)),((0,1),needle(5)),((1,1),frond(8))):
        small=im.resize((512,512),Image.LANCZOS); atlas.paste(small,(i*512,j*512))
    a=np.array(atlas); clear=a[...,3]<8
    # spread colour under the transparent parts so mipmaps never darken the cut edges
    rgb=a[...,:3].astype(float); w=(~clear).astype(float)
    for r in (2,6,18,48):
        num=np.stack([np.array(Image.fromarray((rgb[...,k]*w).astype(np.uint8)).filter(ImageFilter.BoxBlur(r)),float) for k in range(3)],-1)
        den=np.array(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.BoxBlur(r)),float)/255
        fill=(w==0)&(den>.01); rgb[fill]=np.clip(num[fill]/den[fill][:,None],0,255); w[fill]=1
    rgb[w==0]=190; a[...,:3]=rgb.astype(np.uint8)
    Image.fromarray(a).save(OUT/"foliage.png",optimize=True)

def paint(n=256,seed=4):
    rng=np.random.default_rng(seed); base=Image.new("RGB",(n*3,n*3),(128,128,128)); d=ImageDraw.Draw(base)
    for layer,(count,size,amp) in enumerate(((90,46,26),(260,22,22),(700,9,18))):
        for _ in range(count):
            x,y=rng.uniform(0,n,2); a=rng.normal(.35,.35); l=size*rng.uniform(.8,1.7); w=size*rng.uniform(.3,.55)
            v=rng.uniform(-amp,amp); warm=rng.uniform(-6,6)
            c=tuple(int(np.clip(128+v+k,0,255)) for k in (warm,0,-warm))
            u=np.array([np.cos(a),np.sin(a)]); s=np.array([-u[1],u[0]])
            pts=[u*l*.5,s*w*.5+u*l*.15,-u*l*.5+s*w*.2,-s*w*.5-u*l*.1]
            for ox in (0,n,2*n):
                for oy in (0,n,2*n): d.polygon([tuple(p+[x+ox,y+oy]) for p in pts],fill=c)
    base=base.filter(ImageFilter.GaussianBlur(.8)).crop((n,n,2*n,2*n))
    a=np.array(base,float); a=np.clip(128+(a-a.mean((0,1)))*1.15,0,255)
    Image.fromarray(a.astype(np.uint8)).save(OUT/"paint.png",optimize=True)

if __name__=="__main__": foliage(); paint(); print("painted foliage.png paint.png")
