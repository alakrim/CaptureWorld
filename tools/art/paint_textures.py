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
def dab(d,base,ang,L,W,v,warm):
    """one small soft leaf: no outline, two close tones along the midrib"""
    u=np.array([np.cos(ang),np.sin(ang)]); s=np.array([-u[1],u[0]])
    P=lambda *q:[tuple(base+u*L*a+s*W*b) for a,b in q]
    d.polygon(P((0,0),(.28,.85),(.6,.9),(1,0),(.6,-.9),(.28,-.85)),fill=col(v,warm))
    d.polygon(P((0,0),(.28,.85),(.6,.9),(1,0)),fill=col(v*1.07,warm+.12))
def cluster(seed,n,L,W,reach=.43,sprigs=13):
    """a ragged tuft of many small leaves: a full heart, loose sprigs breaking the outline"""
    rng=np.random.default_rng(seed); im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); c=np.array([S/2,S/2])
    wob=rng.uniform(0,6.3,3)
    edge=lambda a: reach*S*(.80+.13*np.sin(3*a+wob[0])+.09*np.sin(5*a+wob[1])+.06*np.sin(9*a+wob[2]))
    def one(p,a,back):
        up=(S/2-p[1])/S; v=.95+.22*up-.07*back+rng.uniform(-.09,.09)
        dab(d,p,a,L*S*rng.uniform(.75,1.25),W*S*rng.uniform(.8,1.2),v,rng.uniform(-.35,.35)+up*.5)
    for i in range(sprigs):   # little twigs that leave the mass
        a=i*6.283/sprigs+rng.uniform(-.25,.25); u=np.array([np.cos(a),np.sin(a)]); r=edge(a)
        for k in range(5):
            t=.62+.1*k; p=c+u*r*t
            for side in (-1,1): one(p,a+side*rng.uniform(.5,1.1),0)
        one(c+u*r*1.04,a,0)
    for i in range(n):
        a=rng.uniform(0,6.283); r=np.sqrt(rng.uniform(0,1))*max(0,edge(a)-L*S*.8)
        p=c+np.array([np.cos(a),np.sin(a)])*r; one(p-np.array([np.cos(a),np.sin(a)])*L*S*.3,a+rng.uniform(-1.3,1.3),1-i/n)
    return im
def needle(seed):
    """a flat bough: stem along +x, needles swept toward the tip"""
    rng=np.random.default_rng(seed); im=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); y=S/2
    def sprig(p0,p1,ln,count,v):
        u=(p1-p0)/np.linalg.norm(p1-p0); s=np.array([-u[1],u[0]])
        for i in range(count):
            t=i/count; p=p0+(p1-p0)*t; l=ln*(1-.5*t)*rng.uniform(.7,1.25)
            for side in (-1,1):
                e=p+(u*rng.uniform(.5,.8)+s*side*rng.uniform(.6,.85))*l; vv=v+rng.uniform(-.1,.1)+.12*t
                m=(p+e)/2; n_=np.array([-(e-p)[1],(e-p)[0]])/(np.linalg.norm(e-p)+1e-9)*S*.012
                d.polygon([tuple(p),tuple(m+n_),tuple(e),tuple(m-n_)],fill=col(vv,(t-.5)*.4))
    for i in range(12):
        t=i/12; x=S*(.02+.8*t); ln=S*.42*(1-t*.72)
        for side in (-1,1): sprig(np.array([x,y]),np.array([x+ln*.62,y+side*ln*.8*rng.uniform(.75,1.1)]),S*.085*(1-.3*t),13,.86+.18*t)
    d.polygon([(S*.02,y-S*.07),(S*.95,y),(S*.02,y+S*.07),(S*.02,y)],fill=col(.9,-.1))
    sprig(np.array([S*.02,y]),np.array([S*.92,y]),S*.14,34,.98)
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
    for (i,j),im in (((0,0),cluster(3,470,.072,.025,.44,19)),((1,0),cluster(11,520,.064,.020,.44,17)),((0,1),needle(5)),((1,1),frond(8))):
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
