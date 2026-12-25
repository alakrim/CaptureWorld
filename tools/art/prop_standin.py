"""Distant stand-ins for the buildings. A builder is run again with its helpers swapped for coarse ones, so the
stand-in keeps the same shapes, roof curves and colours. Level 1 = mid (about 35 m), 2 = low (about 90 m).
World._prop_lod reads them by vertex alpha 0.5 and 0.25; the near mesh is not touched."""
from contextlib import contextmanager
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
import prop_village as H, prop_town as T
import prop_lake as PK, prop_quay as PQ, prop_salt as PSA, prop_moor as PM, prop_gale as PG, prop_cindertown as PCI, prop_hold as PHO
X=hexc; L=1; NAME=''
_face,_beam,_rod,_obox,_limb,_lump=H.face,H.beam,H.rod,H.obox,T.limb,T.lump
ROOF=(-.5,.3); BEAM=(-.55,.18); STONEP=(-.6,1.)

def face(M,P,N,C,paint=(0,0),glow=0.,sway=None,both=False,occ=1.):
    P=np.asarray(P,float)
    area=sum(np.linalg.norm(np.cross(P[i]-P[0],P[i+1]-P[0])) for i in range(1,len(P)-1))*.5
    if area<(.015 if L==1 else .16 if glow<.2 else .03): return
    _face(M,P,N,C,paint,glow,sway,both,occ)

def beam(M,pts,w,col,rng,paint=BEAM,up=None):
    """a timber as flat strips: the side that looks out, and the top of level ones"""
    pts=np.asarray(pts,float)
    level=abs(pts[-1][1]-pts[0][1])<.12 and np.linalg.norm(pts[-1]-pts[0])>3
    if w<((.12 if NAME=='hall' else .063) if L==1 else .11 if level else .17): return
    if len(pts)>2:
        a,b=pts[0],pts[-1]; d=norm(b-a); off=[np.linalg.norm((p-a)-d*np.dot(p-a,d)) for p in pts[1:-1]]
        k=int(np.argmax(off))+1
        pts=pts[sorted(set(np.linspace(0,len(pts)-1,5 if L==1 else 3).round().astype(int)))] if off[k-1]>(.07 if L==1 else .16) else np.array([a,b])
    col=np.asarray(col,float)
    if NAME=='house_e' and w==.065 and int(abs(pts[0][0]*3.2))%2: return
    for a,b in zip(pts,pts[1:]):
        t=norm(b-a); m=(a+b)/2
        if abs(t[1])>.9:
            ns=[V(0,0,np.sign(m[2]) or -1),V(np.sign(m[0]) or 1,0,0)]
            if L==2 or w<.18: ns=[ns[0] if abs(m[2])*1.25>abs(m[0]) else ns[1]]
        else:
            n=norm(V(t[2],0,-t[0]))
            if np.dot(n,m*V(1,0,1))<0 or (abs(np.dot(n,m*V(1,0,1)))<.05 and n[2]>0): n=-n
            ns=[n]
            if L==1 and NAME!='hall' and ((abs(t[1])<.35 and w>=.1) or (abs(t[1])<.85 and w>=.18)): ns.append(V(0,1,0))
        for n in ns:
            s=norm(np.cross(t,n))*w*.5; o=n*w*.3
            if np.linalg.norm(s)<1e-4: continue
            _face(M,[a-s+o,b-s+o,b+s+o,a+s+o],n,col*(1+.1*n[1]),paint,both=(n[1]>.5 and abs(m[2])<.4))

def wall_panel(M,o,u,v,n,nu,nv,col,rng,bulge=.05,top=None,paint=(-.32,1.)):
    o,u,v,n=map(lambda a: np.asarray(a,float),(o,u,v,n))
    nu=(4 if top else 1); ts=(0,.3,.85,1.) if L==1 and NAME not in ('hall','house_e') else (0,.3,1.)
    def at(s,t):
        k=top(s) if top else 1.
        c=np.asarray(col,float); c=mix(c,c*V(.80,.78,.74),smooth(.3,0,t)*.8+smooth(.85,1,t)*.35)
        return o+u*s+v*t*k+n*bulge*.5*np.sin(np.pi*s),np.clip(c,0,1)
    for i in range(nu):
        for a,b in zip(ts,ts[1:]):
            q=[at(i/nu,a),at((i+1)/nu,a),at((i+1)/nu,b),at(i/nu,b)]
            _face(M,[p for p,_ in q],n,[c for _,c in q],paint)

def obox(M,c,half,col,yaw=0.,pitch=0.,roll=0.,paint=(-.4,.5),glow=0.,jit=0.,rng=None,shade=True,skip=()):
    h=np.abs(np.asarray(half,float)); d=np.sort(h)
    if d[1]<(.045 if L==1 else .2): return
    skip=tuple(skip)+((1,-1),)
    if L==2 or d[0]<.07:   # only the broad faces
        for ax in range(3):
            if h[(ax+1)%3]*h[(ax+2)%3]*4<(.05 if L==1 else .15): skip+=((ax,1),(ax,-1))
    _obox(M,c,half,col,yaw,pitch,roll,paint,glow,0.,None,shade,skip)

def stone(M,c,r,rng,col=None,moss=0.,paint=STONEP,jit=.2,yaw=None,out=None):
    """only walls of laid stone keep theirs, as one quad each"""
    if L==2 or out is None or (NAME=='hall' and rng.random()<.55): return
    c=np.asarray(c,float); r=np.asarray(r,float)*np.ones(3); n=norm(np.asarray(out,float)); t=norm(np.cross(V(0,1,0),n))
    base=mix(H.STONE[0],H.STONE[1],rng.uniform(.15,.95)) if col is None else np.asarray(col)
    if rng.random()<moss*.6: base=mix(base,mix(*H.MOSS,rng.random()),.5)
    w=float(np.abs(t)@r)*(1.45 if NAME=='hall' else .92); o=c+n*float(np.abs(n)@r)*.8
    _face(M,[o-t*w+V(0,-r[1]*.85,0),o+t*w+V(0,-r[1]*.85,0),o+t*w+V(0,r[1]*.85,0),o-t*w+V(0,r[1]*.85,0)],n,[base*.9,base*.9,base*1.05,base*1.05],paint)

def rod(M,a,b,r0,r1,col,sides=6,paint=(-.4,.3),cap=True,glow=0.):
    if max(r0,r1)<(.07 if L==1 else .16): return
    a,b=V(*a),V(*b); d=norm(b-a); u=norm(np.cross(d,V(.3,.1,.9))); w=np.cross(d,u); n=4 if L==1 else 3
    P=lambda p,r,k: p+(u*np.cos(k*2*np.pi/n)+w*np.sin(k*2*np.pi/n))*r*1.1
    for k in range(n):
        o=u*np.cos((k+.5)*2*np.pi/n)+w*np.sin((k+.5)*2*np.pi/n)
        _face(M,[P(a,r0,k),P(a,r0,k+1),P(b,r1,k+1),P(b,r1,k)],o,np.asarray(col)*(1+.12*o[1]),paint,glow)

def limb(M,pts,rads,color,sides=7,ridge=0.,rng=None,sway=0.,glow=0.,cap=True):
    if max(rads)<((.09 if NAME=='hall' else .06) if L==1 else .13): return
    pts=np.asarray(pts,float); rads=np.asarray(rads,float); k=max(1,(len(pts)-1)//(3 if L==1 else 2))
    ix=sorted(set(range(0,len(pts),k))|{len(pts)-1})
    _limb(M,pts[ix],rads[ix],color,3,sway=sway,glow=glow,cap=False)

def lump(M,c,r,color,rng,sub=0,jit=.18,sway=0.,squash=1.,normal_up=0.,glow=0.):
    if np.max(r)<(.12 if L==1 else .3): return
    octa(M,c,r,color,rng,jit,squash,sway,glow)

def lantern(M,p,s=1.,glow=.95):
    p=np.asarray(p,float); w,h=.12*s,.15*s; q=((-1,-1),(1,-1),(1,1),(-1,1))
    for i in range(4 if L==1 else 1):
        a,b=q[i],q[(i+1)%4]; n=norm(V(a[0]+b[0],0,a[1]+b[1]))
        _face(M,[p+V(a[0]*w,-h,a[1]*w),p+V(b[0]*w,-h,b[1]*w),p+V(b[0]*w,h,b[1]*w),p+V(a[0]*w,h,a[1]*w)],n,X("#e8c878"),glow=glow*.85,both=L==2)
    if L==1:
        for i in range(4):
            a,b=q[i],q[(i+1)%4]; n=norm(V(a[0]+b[0],1,a[1]+b[1]))
            _face(M,[p+V(a[0]*w*1.5,h,a[1]*w*1.5),p+V(b[0]*w*1.5,h,b[1]*w*1.5),p+V(0,h*2,0)],n,H.IRON[1])

def window(M,rng,c,w,h,shutter,flowers=True,normal=V(0,0,-1),shutters=True):
    c=np.asarray(c,float); n=np.asarray(normal,float); t=np.cross(V(0,1,0),n)
    at=lambda a,b,d: c+t*a+V(0,b,0)+n*d
    quad_=lambda x0,x1,y0,y1,d,col,p=BEAM,g=0.: _face(M,[at(x0,y0,d),at(x1,y0,d),at(x1,y1,d),at(x0,y1,d)],n,col,p,g)
    lit=[X("#ffc860"),X("#ffc860"),X("#fff0b8"),X("#fff0b8")]
    if L==1:
        quad_(-w-.06,w+.06,-h-.06,h+.06,.06,H.WOOD[0]); quad_(-w+.05,w-.05,-h+.055,h-.055,.09,lit,(0,0),.45)
        if NAME!='hall': quad_(-.025,.025,-h,h,.11,H.WOOD[0]); quad_(-w,w,-.025,.025,.11,H.WOOD[0])
    else: quad_(-w+.09,w-.09,-h+.08,h-.08,.09,lit,(0,0),.4)
    if shutters:
        for s in (-1,1):
            x0,x1=s*(w+.06),s*(w+.06+w*.92)
            _face(M,[at(x0,-h,.08),at(x1,-h,.22),at(x1,h,.22),at(x0,h,.08)],n,np.asarray(shutter)*.96,(-.45,.2),both=True)
    if flowers:
        quad_(-w-.08,w+.08,-h-.32,-h-.08,.37,H.WOOD[1],(-.4,.5))
        if L==1: quad_(-w,w,-h-.1,-h+.12,.3,X("#66883a"),(0,0))

def door(M,rng,c,w,h,col):
    c=np.asarray(c,float); n=V(0,0,-1); col=np.asarray(col)
    arc=lambda r,a: c+V(np.cos(a)*r,h-w+np.sin(a)*r,0)
    ang=np.linspace(0,np.pi,7 if L==1 else 4)
    _face(M,[c+V(-w,0,-.07),c+V(w,0,-.07)]+[arc(w,a)+V(0,0,-.07) for a in ang],n,col*.9,BEAM)
    for a,b in zip(ang,ang[1:]):
        s=mix(*H.STONE,.35+.4*rng.random())
        _face(M,[arc(w,a)+V(0,0,-.13),arc(w+.3,a)+V(0,0,-.13),arc(w+.3,b)+V(0,0,-.13),arc(w,b)+V(0,0,-.13)],n,s,STONEP)
    for x in (-1,1):
        _face(M,[c+V(x*w,0,-.13),c+V(x*(w+.29),0,-.13),c+V(x*(w+.29),h-w,-.13),c+V(x*w,h-w,-.13)],n,mix(*H.STONE,.5),STONEP)
    if L==1:
        q=w+.28; _face(M,[c+V(-q,.09,-.86),c+V(q,.09,-.86),c+V(q,.09,-.06),c+V(-q,.09,-.06)],V(0,1,0),mix(*H.STONE,.75),STONEP)
        for y in (h*.28,h*.62): _obox(M,c+V(-w*.25,y,-.085),(w*.68,.04,.012),H.IRON[0],paint=(0,0),skip=((1,-1),(0,1),(0,-1),(2,1)))

def footing(M,rng,hx,hz,h=.55,moss=.55):
    """the stone foot as one band of broad patches, standing where the stones reach"""
    top=h+.04
    for o,u,n,Ln in ((V(-hx,0,-hz),V(2*hx,0,0),V(0,0,-1),hx),(V(hx,0,hz),V(-2*hx,0,0),V(0,0,1),hx),(V(-hx,0,hz),V(0,0,-2*hz),V(-1,0,0),hz),(V(hx,0,-hz),V(0,0,2*hz),V(1,0,0),hz)):
        k=max(1,int(Ln*((1.3 if NAME=='house_e' else 1.9) if L==1 else .5))); out=n*.13
        for i in range(k):
            a,b=o+u*(i/k)-norm(u)*(.13 if i==0 else 0),o+u*((i+1)/k)+norm(u)*(.13 if i==k-1 else 0)
            for y0,y1 in (((0,top*.5),(top*.5,top)) if L==1 else ((0,top),)):
                c=mix(*H.STONE,rng.uniform(.25,.85))
                if rng.random()<moss*.35: c=mix(c,mix(*H.MOSS,rng.random()),.45)
                _face(M,[a+out+V(0,y0,0),b+out+V(0,y0,0),b+out+V(0,y1,0),a+out+V(0,y1,0)],n,[c*.9,c*.9,c*1.05,c*1.05],STONEP)
            if L==1: _face(M,[a+out+V(0,top,0),b+out+V(0,top,0),b+V(0,top,0),a+V(0,top,0)],V(0,1,0),mix(*H.STONE,.7),STONEP)

def chimney(M,rng,x,z,y0,y1,w=.34):
    e=w*1.12
    q=((-1,-1),(1,-1),(1,1),(-1,1)); ys=np.linspace(y0,y1,4 if L==1 else 2)
    for i in range(4):
        a,b=q[i],q[(i+1)%4]; n=norm(V(a[0]+b[0],0,a[1]+b[1]))
        for u,v in zip(ys,ys[1:]):
            c=mix(*H.STONE,rng.uniform(.2,.9))
            _face(M,[V(x+a[0]*e,u,z+a[1]*e),V(x+b[0]*e,u,z+b[1]*e),V(x+b[0]*e,v,z+b[1]*e),V(x+a[0]*e,v,z+a[1]*e)],n,c,STONEP)
    _obox(M,(x,y1+.04,z),(w*1.2,.07,w*1.2),H.STONE[1],paint=STONEP,skip=((1,-1),))
    rod(M,(x,y1+.08,z),(x,y1+.4,z),.14,.11,X("#a8603c")) if L==2 else _rod(M,(x,y1+.08,z),(x,y1+.4,z),.14,.11,X("#a8603c"),4,cap=False)

def ivy(M,rng,path,n,size=.42):
    """two or three big clumps along the trail"""
    path=[np.asarray(p,float) for p in path]; k=min(len(path),3 if L==1 else 1)
    if n<8: k=1
    for i in range(k):
        p=(path[i]+path[min(i+1,len(path)-1)])/2; s=np.sqrt(n)*size*(.14 if L==1 else .16)
        N=norm(V(0,.6,-1)) if abs(p[2])>abs(p[0])*.6 else norm(V(np.sign(p[0]),.6,0))
        side=norm(np.cross(V(0,1,0),N)); o=p+norm(N*V(1,0,1))*.06
        P=[o+(side*a+V(0,b,0))*s for a,b in ((-.8,1),(.8,.9),(.9,-1),(-.7,-.9))]
        col=ramp(H.IVY,rng.uniform(.3,.8))
        quad(M,P,[norm(N*.5+V(0,.8,0))]*4,[col]*4,[cell_uv("leaf",a,b) for a,b in ((0,0),(1,0),(1,1),(0,1))],.08,occ=.25)

def roof(M,rng,kind,cols,hx,hz,eave,ridge,sag=.28,pitch_curve=.20):
    def pt(x,v,side,lift=0.):
        k=1-(x/hx)**2; yr=ridge-sag*k; ye=eave-.06*k+.10*(x/hx)**6
        y=yr+(ye-yr)*v-pitch_curve*np.sin(np.pi*v)*(1 if kind=="shingle" else -.6)
        return V(x,y,side*hz*v)+norm(V(0,hz,side*(ridge-eave)))*lift
    thatch=kind=="thatch"
    for side in (-1,1):
        n=norm(V(0,hz,side*(ridge-eave)))
        rows=(5 if thatch else 4) if L==1 else 3; nx=(8 if L==1 else 4)
        xs=np.linspace(-hx,hx,nx+1)
        for r in range(rows):
            v0,v1=max(0,r/rows-.05),(r+1)/rows
            if r==rows-1: v1=1.04
            for i in range(nx):
                a,b=xs[i],xs[i+1]
                if thatch:
                    c0=mix(cols[0],cols[1],rng.uniform(.55,.95)); c1=mix(cols[0],cols[1],rng.uniform(.15,.55))
                    Q=[pt(a,v0,side,.11),pt(b,v0,side,.11),pt(b,v1,side,.22),pt(a,v1,side,.22)]; C=[c0,c0,c1*.92,c1*.92]; p=(-.85,.14)
                else:
                    c=mix(cols[0],cols[1],rng.random())
                    if rng.random()<(.3 if r>=rows//2 else .1): c=mix(c,mix(*H.MOSS,rng.random()*.6),rng.uniform(.35,.7))
                    Q=[pt(a,v0,side,.035),pt(b,v0,side,.035),pt(b,v1,side,.11),pt(a,v1,side,.11)]; C=[c*.84,c*.84,c*1.08,c*1.08]; p=ROOF
                _face(M,Q,n,C,p)
                if r==rows-1: _face(M,[Q[3],Q[2],pt(b,v1,side,-.1),pt(a,v1,side,-.1)],norm(V(0,-.5,side)),np.asarray(cols[0])*.62,p)
        if L==1:
            for a,b in ((-hx,0),(0,hx)):
                for v0,v1 in ((0,.5),(.5,1)):
                    _face(M,[pt(a,v0,side,-.12),pt(b,v0,side,-.12),pt(b,v1,side,-.12),pt(a,v1,side,-.12)],-n,np.asarray(cols[0])*.55,(-.5,.3))
        for x in (-hx,hx): beam(M,[pt(x*1.015,t,side,.08) for t in (0,.5,1.03)],.2,H.DARK[0] if thatch else H.DARK[1],rng)
    y=lambda x: pt(np.clip(x,-hx,hx),0,1,0)[1]
    xs=np.linspace(-hx-.05,hx+.05,5 if L==1 else 3)
    if thatch:
        top=mix(cols[0],cols[1],.6)
        for side in (-1,1):
            for a,b in zip(xs,xs[1:]):
                _face(M,[V(a,y(a)+.4,0),V(b,y(b)+.4,0),V(b,y(b)+.08,side*.34),V(a,y(a)+.08,side*.34)],norm(V(0,1,side*.7)),top,(-.85,.14))
    else:
        for a,b in zip(xs,xs[1:]): beam(M,[V(a,y(a)+.1,0),V(b,y(b)+.1,0)],.24,np.asarray(cols[0])*.8,rng)
    return pt

def slope(M,rng,pt,cols,rows,sw,moss=.22,under=True,lip=True):
    def nrm(u,v):
        a,b=min(max(u,.02),.98),min(max(v,.02),.98)
        n=norm(np.cross(pt(a+.02,b)-pt(a-.02,b),pt(a,b+.02)-pt(a,b-.02)))
        return n if n[1]>0 else -n
    Ln=sum(np.linalg.norm(pt((i+1)/8,1)-pt(i/8,1)) for i in range(8))
    R=max(1,min(rows,4 if L==1 else 2)); cnt=max(2,int(round(Ln/(sw*(2.8 if L==1 else 5.)))))
    if L==1 and rows>=8: R=4 if NAME=='hall' else 5
    for r in range(R):
        v0,v1=max(0,r/R-.05),(r+1)/R
        if r==R-1: v1=1.03
        for i in range(cnt):
            a,b=i/cnt,(i+1)/cnt; c=mix(cols[0],cols[1],.5+(rng.random()-.5)*.9)
            if rng.random()<(moss*1.4 if r>=R//2 else moss*.4): c=mix(c,mix(*H.MOSS,rng.random()*.6),rng.uniform(.35,.6))
            q=[pt(a,v0)+nrm(a,v0)*.025,pt(b,v0)+nrm(b,v0)*.025,pt(b,v1)+nrm(b,v1)*.09,pt(a,v1)+nrm(a,v1)*.09]
            _face(M,q,nrm((a+b)/2,(v0+v1)/2),[c*.83,c*.83,c*1.08,c*1.08],ROOF)
            if L==1 and lip and r==R-1: _face(M,[q[3],q[2],pt(b,v1)-nrm(b,v1)*.04,pt(a,v1)-nrm(a,v1)*.04],norm(pt(a,1)-pt(a,.9)),c*.58,(-.4,.3))
    if under and L==1:
        for i in range(2):
            for j in range(2):
                q=[pt(i/2,j/2),pt((i+1)/2,j/2),pt((i+1)/2,(j+1)/2),pt(i/2,(j+1)/2)]
                n=nrm((i+.5)/2,(j+.5)/2); _face(M,[p-n*.07 for p in q],-n,np.asarray(cols[0])*.52,ROOF)

def rose(M,rng,c,r,n=V(0,0,-1),cols=("#f08a5a","#ffd46a","#7ac0b0","#c87ab0"),k=8,glow=.45):
    c=V(*c); n=V(*n); t=np.cross(V(0,1,0),n); k=8 if L==1 else 6
    at=lambda a,rr,d: c+(t*np.cos(a)+V(0,1,0)*np.sin(a))*rr+n*d
    for i in range(k):
        a,b=2*np.pi*i/k,2*np.pi*(i+1)/k
        _face(M,[c+n*.08,at(a,r,.08),at(b,r,.08)],n,X(cols[i%len(cols)]),glow=glow)
        if L==1: _face(M,[at(a-.05,0,.11),at(a-.05,r,.11),at(a+.05,r,.11),at(a+.05,0,.11)],n,H.DARK[1],BEAM)
        if L==1: _face(M,[at(a,r,.1),at(a,r+.15,.1),at(b,r+.15,.1),at(b,r,.1)],n,H.DARK[1],BEAM)

def log(M,rng,a,b,r,col=None):
    """a log of the towers: its outer side and its two pale ends"""
    a,b=V(*a),V(*b); d=norm(b-a); col=mix(*T.HONEY,rng.uniform(.05,.6)) if col is None else col
    long=np.linalg.norm(b-a)>5
    if not long and (L==2 or int(round((a[1]-.3)/.17))%4>1): return
    h=1. if long else 2.
    side=V(d[2],0,-d[0]); m=(a+b)/2
    ref=V(m[0]-np.sign(m[0])*3.95,0,m[2]) if not long else V(0,0,-1)
    ns=[side if np.dot(side,ref)>0 else -side]
    if long: ns=[V(0,0,-1),V(0,0,1)]
    for n in ns:
        _face(M,[a+n*r-V(0,r,0),b+n*r-V(0,r,0),b+n*r*.6+V(0,r*(h*2-1.1),0),a+n*r*.6+V(0,r*(h*2-1.1),0)],n,[col*.82,col*.82,col*1.08,col*1.08],(-.6,.2))
    if not long:
        for p,s in ((a,-1),(b,1)):
            u=norm(np.cross(d,V(0,1,0)))
            _face(M,[p-u*r*.85-V(0,r*.8,0),p+u*r*.85-V(0,r*.8,0),p+u*r*.85+V(0,r*2.5,0),p-u*r*.85+V(0,r*2.5,0)],d*s,X("#c49a62"),(-.3,.2))

def barrel_(M,rng,at,s=1.):
    if L==1: _rod(M,at,V(*at)+V(0,.9,0)*s,.33*s,.3*s,mix(*H.WOOD,.6),5)
def pot_(M,rng,at,s,flower):
    if L==1: _rod(M,at,V(*at)+V(0,.35,0)*s,.15*s,.22*s,X("#b4643c"),4)
def bench_(M,rng,at,Ln):
    if L==1: _obox(M,V(*at)+V(0,.45,0),(Ln/2,.05,.19),mix(*T.HONEY,.6),paint=(-.6,.2))
def nothing(*a,**k): pass

SWAP=dict(face=face,beam=beam,wall_panel=wall_panel,obox=obox,stone=stone,rod=rod,limb=limb,lump=lump,lantern=lantern,window=window,door=door,
    footing=footing,chimney=chimney,ivy=ivy,roof=roof,slope=slope,rose=rose,log=log,barrel_=barrel_,pot_=pot_,bench_=bench_,
    leaves=nothing,bloom=nothing,blades_=nothing,tufts=nothing)

@contextmanager
def far(level):
    global L
    L=level; T.FAR=PK.FAR=PQ.FAR=PSA.FAR=PM.FAR=PG.FAR=PCI.FAR=PHO.FAR=level; old=[(m,{k:m.__dict__[k] for k in SWAP if k in m.__dict__}) for m in (H,T,PK,PQ,PSA,PM,PG,PCI,PHO)]
    try:
        for m,keep in old:
            for k in keep: setattr(m,k,SWAP[k])
        yield
    finally:
        T.FAR=PK.FAR=PQ.FAR=PSA.FAR=PM.FAR=PG.FAR=PCI.FAR=PHO.FAR=0
        for m,keep in old:
            for k,v in keep.items(): setattr(m,k,v)

# ---------------- extra pieces for the lowest level, where the small stones are gone
def hall_low(M,rng):
    footing(M,rng,5.05,3.55,.66,.3)
    for x in (-.64,.64):   # the double door
        _face(M,[V(x-.62,.75,-3.58),V(x+.62,.75,-3.58),V(x+.62,3.05,-3.58),V(x-.62,3.05,-3.58)],V(0,0,-1),T.HONEY[1]*V(.95,.85,.8),(-.55,.18))
def gate_low(M,rng):
    for s in (-1,1):
        x=s*3.95
        for i in range(3):
            y0,y1=(.0 if i==0 else .25+i*1.6),.25+(i+1)*1.6
            for n,t in ((V(0,0,-1),V(1,0,0)),(V(0,0,1),V(1,0,0)),(V(-1,0,0),V(0,0,1)),(V(1,0,0),V(0,0,1))):
                c=mix(*T.HONEY,.12+.3*(i%2)+.1*rng.random()); o=V(x,0,0)+n*.86
                _face(M,[o-t*.82+V(0,y0,0),o+t*.82+V(0,y0,0),o+t*.82+V(0,y1,0),o-t*.82+V(0,y1,0)],n,c,(-.6,.2))
                if n[2]<0:
                    for e in (-1,1):
                        p=o+t*e*.8+n*.06
                        _face(M,[p-t*.13+V(0,y0,0),p+t*.13+V(0,y0,0),p+t*.13+V(0,y1,0),p-t*.13+V(0,y1,0)],n,X("#a87c48")*(.9+.2*(i%2)),(-.3,.2))
        for n in (V(-1,0,0),V(1,0,0)):   # the open door leaf
            o=V(s*3.3,0,2.35)+n*.08
            _face(M,[o+V(-s*.2,.12,-1.4),o+V(s*.2,.12,1.4),o+V(s*.2,4.1,1.4),o+V(-s*.2,4.1,-1.4)],n,mix(*T.HONEY,.35),(-.55,.18))
EXTRA={"hall":{2:hall_low},"gate_timber":{2:gate_low}}

# ---------------- colour matching
def _samples(M):
    """per triangle: (paint, facing) class, area, mean colour; glowing and leaf faces left out"""
    v,n,c,uv,_,_,f=M.arrays(); u2=np.concatenate(M.uv2)
    a,b,d=v[f[:,0]],v[f[:,1]],v[f[:,2]]; area=np.linalg.norm(np.cross(b-a,d-a),axis=1)*.5
    keys=[]
    for p,q in zip(u2[f[:,0]],n[f].mean(1)):
        k=int(np.argmax(np.abs(q))); keys.append(((round(float(p[0]),2),round(float(p[1]),2)),(k,int(q[k]>0))))
    keep=(uv[f[:,0],0]<.05)&(u2[f[:,0],0]<=0)
    return keys,area,c[f].mean(1),keep

def _means(M):
    keys,area,col,keep=_samples(M); both={}; paint={}
    for k,a,c,q in zip(keys,area,col,keep):
        if not q: continue
        for d,key in ((both,k),(paint,k[0])):
            s=d.setdefault(key,[0.,np.zeros(3)]); s[0]+=a; s[1]+=c*a
    return ({k:s[1]/s[0] for k,s in both.items()},{k:s[1]/s[0] for k,s in paint.items()})

def match(near,F):
    """pull each material and facing of the stand-in to the mean colour it has up close"""
    nb,np_=near; fb,fp=_means(F)
    u2=np.concatenate(F.uv2); v,n,c,uv,_,_,f=F.arrays(); out=c.copy()
    for i in range(len(v)):
        if uv[i,0]>=.05 or u2[i,0]>0: continue
        p=(round(float(u2[i,0]),2),round(float(u2[i,1]),2)); k=int(np.argmax(np.abs(n[i]))); key=(p,(k,int(n[i,k]>0)))
        if key in nb and key in fb: r=nb[key]/(fb[key]+1e-6)
        elif p in np_ and p in fp: r=np_[p]/(fp[p]+1e-6)
        else: continue
        out[i]=np.clip(c[i]*np.clip(r,.65,1.35),0,1)
    s=0
    for i,x in enumerate(F.c): F.c[i]=out[s:s+len(x)]; s+=len(x)

STAND=("house","house_b","house_c","house_d","house_e","hall","gate_timber","cave_mouth")
ONLY_MID=("cave_mouth",)
import prop_caves as PC
STAND+=tuple(PC.MOUTHS); ONLY_MID+=tuple(PC.MOUTHS)
STAND+=PK.STAND+PQ.STAND+PSA.STAND+PM.STAND+PG.STAND+PCI.STAND+PHO.STAND

# what the eye still sees between the two after the materials match (lost timber and crevices): a last trim
TUNE={'lake_house_b': ((0.985, 0.975, 0.965), (1.11, 1.09, 1.05)), 'house_e': ((0.976, 0.946, 0.918), (0.883, 0.831, 0.785)), 'hall': ((0.966, 0.937, 0.906), (0.966, 0.931, 0.863)), 'house_b': ((0.973, 0.987, 0.962), (0.92, 0.91, 0.9)), 'gate_timber': ((0.956, 0.976, 0.979), (0.915, 0.954, 0.995)), 'house_c': ((1.017, 0.988, 0.959), (0.986, 0.954, 0.896)), 'house_d': ((0.945, 0.908, 0.871), (0.876, 0.822, 0.763)), 'house': ((0.942, 0.931, 0.916), (0.872, 0.849, 0.811)), 'quay_inn': ((1.028, 1.038, 1.05), (0.998, 1.012, 1.035)), 'quay_arch': ((1.003, 1.001, 0.982), (1.007, 0.997, 0.97)), 'quay_ship': ((0.957, 0.974, 1.004), (0.964, 1.0, 1.044)), 'quay_house_a': ((1.025, 1.045, 1.071), (1.003, 1.017, 1.055)), 'quay_hall': ((1.041, 1.049, 1.063), (1.043, 1.052, 1.061)), 'quay_corner': ((1.041, 1.057, 1.085), (1.027, 1.043, 1.082)), 'quay_house_b': ((1.025, 1.037, 1.061), (0.997, 1.016, 1.06)), 'quay_house_c': ((1.022, 1.031, 1.041), (0.998, 1.011, 1.033)), 'quay_tower': ((0.993, 0.992, 0.985), (0.974, 0.979, 0.979)), 'quay_house_d': ((1.026, 1.026, 1.029), (0.991, 0.997, 1.02)), 'salt_hall': ((1.006, 1.015, 1.035), (1.04, 1.053, 1.097)), 'salt_house_d': ((0.999, 0.999, 1.01), (1.012, 1.023, 1.051)), 'salt_gate': ((1.006, 1.007, 1.018), (1.043, 1.045, 1.053)), 'salt_house_a': ((0.998, 1.002, 1.008), (1.001, 1.014, 1.039)), 'salt_house_c': ((1.021, 1.01, 1.002), (1.064, 1.072, 1.067)), 'salt_house_b': ((0.994, 0.997, 1.009), (1.0, 1.014, 1.046)), 'salt_wall': ((0.998, 0.997, 0.999), (1.007, 1.005, 1.027)), 'salt_wind': ((1.015, 1.023, 1.04), (1.006, 1.013, 1.023)), 'salt_well': ((0.98, 0.986, 0.997), (0.981, 1.002, 1.021))}

def stand_ins(M,name,fn,ao):
    """append the mid and low levels to the finished near mesh; returns their triangle counts"""
    global NAME
    NAME=name; near=_means(M); counts=[]; seed=sum(map(ord,name))*7
    for level,alpha in ((1,.5),(2,.25))[:1 if name in ONLY_MID else 2]:
        F=PMesh()
        with far(level):
            fn(F,np.random.default_rng(seed))
            if level in EXTRA.get(name,{}): EXTRA[name][level](F,np.random.default_rng(seed+1))
        if ao: bake_ao(F,*ao)
        match(near,F); k=TUNE.get(name,(1,1))[level-1]
        for i,c in enumerate(F.c): F.c[i]=np.where(F.uv[i][:,:1]<.05,np.clip(c*k,0,1),c)
        counts.append(F.tris()); M.add_lod(F,alpha)
    return counts
