"""Painted anime faces laid exactly on the sculpted skin: eyes with lids, nose, mouth, brows."""
import numpy as np
from sculpt import V, norm, mix
import eyes

class Skin:
    """ray casts against the finished body mesh so decals sit on it, never float"""
    def __init__(s,s_,v,f):
        s.sc=s_; s.v=v; a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; s.a=a; s.e1=b-a; s.e2=c-a; s.cen=(a+b+c)/3
    def cast(s,q,n,reach):
        """the point of the skin met walking from q+n*reach along -n; falls back to the nearest skin"""
        near=np.linalg.norm(s.cen-q,axis=1)<reach*2+.12; a,e1,e2=s.a[near],s.e1[near],s.e2[near]
        o=q+n*reach; d=-n; h=np.cross(d,e2); det=np.einsum("ij,ij->i",e1,h); ok=np.abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0)
        t0=o-a; u=np.einsum("ij,ij->i",t0,h)*inv; qv=np.cross(t0,e1); vv=(qv@d)*inv; t=np.einsum("ij,ij->i",e2,qv)*inv
        hit=ok&(u>=-1e-4)&(vv>=-1e-4)&(u+vv<=1.0001)&(t>=0)&(t<reach*2.6)
        if hit.any(): return o+d*t[hit].min()
        p=np.asarray(q,float)
        for _ in range(4): p=p-s.sc.grad(p[None])[0]*float(s.sc.sdf(p[None])[0])
        return p

DARK=V(.13,.07,.09)

class EyeSpec:
    def __init__(s,mood="bright",tall=1.18):
        s.mood=mood; s.tall={"fierce":.96,"proud":.74,"bright":1.2,"gentle":1.1,"sleepy":1.0,"calm":1.06}[mood] if tall is None else tall
    def lid(s,x,out):
        """highest visible point of the eye at x (-1..1); out = which side is the outer corner"""
        top=np.sqrt(max(0.,1-min(1,x*x)))
        if s.mood=="fierce": return min(top,.40+.36*x*out)
        if s.mood=="proud": return min(top,.50+.22*x*out)
        if s.mood=="calm": return min(top,.70+.10*x*out)
        if s.mood=="sleepy": return min(top,.16-.10*x*x)
        if s.mood=="gentle": return min(top,.80-.10*x*out)
        return min(top,.88+.08*x*out) if s.mood=="bright" else top

def eye(M,skin,c,n,r,iris,bone,mood,head_centre,lidc=None,white=None,slit=False,person=False):
    if eyes.now() and not person: return eyes.draw(M,skin,c,n,r,iris,bone,mood,head_centre)
    n=norm(n); up=V(0,1,0); up=norm(up-n*np.dot(up,n)) if abs(n[1])<.97 else norm(V(0,0,1)-n*n[2]); x=np.cross(up,n)
    dx=c[0]-head_centre[0]; away=V(np.sign(dx),0,.6) if abs(dx)>.02 else c-head_centre; out=1. if np.dot(x,away)>=0 else -1.   # the outer corner lies away from the nose and further back
    if mood=="proud": x,up=x*np.cos(.16)+up*np.sin(.16)*out,up*np.cos(.16)-x*np.sin(.16)*out      # a slanted almond
    sp=EyeSpec(mood,None); tall=sp.tall
    white=V(.97,.96,.95) if white is None else white; lidc=DARK if lidc is None else lidc
    iris=np.asarray(iris,float); iris=iris/max(iris.max(),1e-6)*max(iris.max(),.72)
    def put(lx,ly,lift):
        q=c+x*lx*r+up*ly*r*tall; p=skin.cast(q,n,r*1.6); bulge=r*.16*max(0,1-(lx*lx+ly*ly))
        return p+n*(lift+bulge)
    def clip(lx,ly):
        cx=float(np.clip(lx,-1,1)); return cx, max(min(ly,sp.lid(cx,out)*(.80 if person else 1.)),-.80 if person else -9.)
    def disc(cx,cy,rx,ry,rings,cols,seg,lift,glow=0.):
        P=[put(*clip(cx,cy),lift)]; C=[cols[0](0,0)]; idx=[]
        for q,col in zip(rings,cols[1:]):
            row=[]
            for k in range(seg):
                a=2*np.pi*k/seg; lx,ly=clip(cx+np.cos(a)*rx*q,cy+np.sin(a)*ry*q); row.append(len(P)); P.append(put(lx,ly,lift)); C.append(col(np.cos(a)*q,np.sin(a)*q))
            idx.append(row)
        F=[(0,idx[0][k],idx[0][(k+1)%seg]) for k in range(seg)]
        for a_,b_ in zip(idx,idx[1:]):
            for k in range(seg): F+=[(a_[k],b_[k],a_[(k+1)%seg]),(a_[(k+1)%seg],b_[k],b_[(k+1)%seg])]
        P=np.array(P); N=np.tile(n,(len(P),1)); M.add(P,M._orient(P,np.array(F),N),N,np.array(C),(glow,0),bone)
    k=lambda col: (lambda u,v:col)
    # the white, shaded under the lid; no ring round the eye: the lids alone draw it
    sw=lambda u,v: mix(white,white*V(.74,.72,.86),np.clip(v*1.3+.1,0,1))
    disc(0,0,.96,.98,(.55,.86,1.0),(sw,sw,sw,lambda u,v: sw(u,v)*V(.86,.8,.84)),18,.004,.08)
    ix,iy=-out*.07,-.06; ir,iry=.69,.75
    if person: iy=-.02; ir,iry=.70,.90      # a resting eye: both lids touch the iris, so nobody stares
    ig=lambda u,v: np.clip(mix(iris*.42,mix(iris,V(1,1,.9),.38),np.clip(.5-v*.8,0,1)),0,1)
    disc(ix,iy,ir,iry,(.56,.82,.83,1.0),(k(iris*.8),ig,ig,k(iris*.26),k(iris*.26)),14,.007,.18)
    disc(ix,iy+.05,.14 if slit else .31,.55 if slit else .40,(1.0,),(k(DARK*.55),k(DARK*.55)),10,.009)
    for ox,oy,q,g in ((ix-.27,iy+.30,.235,.75),(ix+.28,iy-.34,.11,.5)):
        disc(ox,oy,q,q*.92,(1.0,),(k(V(1,1,1)),k(V(1,1,1))),8,.012,g)
    # the upper lid: a bold tapered stroke with a flick at the outer corner
    P=[];F=[];steps=11
    for i in range(steps):
        t=i/(steps-1); lx=-1.0+2.0*t; lx*=1.02; top=sp.lid(float(np.clip(lx,-1,1)),out)*(.80 if person else 1.); th=.07+.19*np.sin(np.pi*np.clip(t,.06,.94))**.8
        if mood=="sleepy": th*=1.2
        P.append(put(lx,top-.05,.014)); P.append(put(lx*1.05,top+th,.010))
    a_=len(P); P.append(put(out*1.34,sp.lid(out*.98,out)+.20,.008)); e=(steps-1) if out>0 else 0
    for i in range(steps-1): F+=[(2*i,2*i+1,2*i+2),(2*i+1,2*i+3,2*i+2)]
    F.append((2*e,a_,2*e+1))
    P=np.array(P); N=np.tile(n,(len(P),1)); M.add(P,M._orient(P,np.array(F),N),N,lidc,(0,0),bone)
    # a thin lower lash on the outer half
    P=[];F=[]
    for i in range(5):
        a=-np.pi/2+out*(.15+i*.3); f_=.82 if person else 1.; P.append(put(np.cos(a)*.98,np.sin(a)*.98*f_,.009)); P.append(put(np.cos(a)*1.10,np.sin(a)*1.10*f_,.007))
    for i in range(4): F+=[(2*i,2*i+1,2*i+2),(2*i+1,2*i+3,2*i+2)]
    P=np.array(P); N=np.tile(n,(len(P),1)); M.add(P,M._orient(P,np.array(F),N),N,lidc*1.3,(0,0),bone)
    return dict(c=c,n=n,x=x,up=up,out=out,r=r,tall=tall,put=put)

def stroke(M,skin,pts,n,width,bone,col,lift=.006):
    """a flat ink line lying on the skin, tapered at both ends"""
    n=norm(n); P=[];N=[];F=[]; m=len(pts)
    for i,p in enumerate(pts):
        t=np.asarray(pts[min(i+1,m-1)])-pts[max(i-1,0)]; side=norm(np.cross(t,n)); w=width*(.25+.75*np.sin(np.pi*(i+.5)/m))
        for sg in (1,-1): q=skin.cast(np.asarray(p)+side*sg*w,n,.08); P.append(q+n*lift); N.append(n)
    for i in range(m-1): F+=[(2*i,2*i+1,2*i+2),(2*i+1,2*i+3,2*i+2)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,col,(0,0),bone)
