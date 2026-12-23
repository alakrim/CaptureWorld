"""Sunscar: ribbed cacti in flower, wind-cut sandstone, bleached twisted snags."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *

def column(M,pts,rads,ribs,rng,far=False,lo="#2f6a48",hi="#8cbc62",dots=True):
    """a ribbed, round-topped cactus arm: lit ridges, dark grooves, pale areoles"""
    pts=np.asarray(pts,float); n=len(pts); T=norm(np.gradient(pts,axis=0)); ref=V(0,0,1) if abs(T[0][2])<.8 else V(1,0,0)
    seg=(5 if far else ribs*2); a=norm(np.cross(T[0],ref)); lo,hi=hexc(lo),hexc(hi)
    # the dome: extra rings shrinking past the last point
    ext=[(.45,.86),(.80,.55),(.98,.06)] if not far else [(.8,.5)]
    P0=list(pts); R0=list(rads); T0=list(T)
    for s,k in ext: P0.append(pts[-1]+T[-1]*rads[-1]*s*1.15); R0.append(rads[-1]*k); T0.append(T[-1])
    P=[];N=[];C=[]; H=max(p[1] for p in P0)
    for i,(p,r) in enumerate(zip(P0,R0)):
        t=T0[i]; a=norm(a-t*np.dot(a,t)); b=np.cross(t,a)
        for k in range(seg):
            q=2*np.pi*k/seg; o=a*np.cos(q)+b*np.sin(q); ridge=(k%2==0) and not far
            P.append(p+o*r*(1.0 if far or ridge else .84))
            dome=max(0,(i-n+1)/len(ext)); N.append(norm(o*(1-dome*.8)+t*dome))
            col=mix(lo,hi,(.78 if ridge else .12) if not far else .45)
            col=mix(col,hi*1.08,dome*.6)*(1+.07*np.sin(p[1]*2.3+k)) ; col=mix(col,hexc("#8a7a4a"),smooth(.6,-.1,p[1])*.7)
            C.append(np.clip(col,0,1))
    F=[]
    for i in range(len(P0)-1):
        for k in range(seg):
            x,y=i*seg+k,i*seg+(k+1)%seg; F+=[(x,y,x+seg),(y,y+seg,x+seg)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,C,(0,0))
    if dots and not far:
        for i in range(1,len(P0)-2):
            for k in range(0,seg,4 if ribs>9 else 2):
                v=i*seg+((k+(i%2)*2)%seg); p=P[v]; nn=N[v]; u=norm(np.cross(nn,V(0,1,0))); w=np.cross(u,nn)
                q=np.array([p+nn*.012+u*.015,p+nn*.012+w*.024,p+nn*.012-u*.015]); M.add(q,M._orient(q,np.array([(0,1,2)]),np.tile(nn,(3,1))),np.tile(nn,(3,1)),[hexc("#f2e8c0")]*3,(0,0))

def blossom(M,rng,p,r,col,up=V(0,1,0)):
    up=norm(up); a=norm(np.cross(up,V(.3,.1,.9))); b=np.cross(up,a); c=hexc(col)
    for layer,(rr,lift,cnt) in enumerate(((1.,.25,7),(.62,.6,6))):
        for k in range(cnt):
            q=2*np.pi*k/cnt+layer*.4; d=a*np.cos(q)+b*np.sin(q); s=np.cross(up,d)
            P=np.array([p,p+d*r*rr*.6+s*r*.3+up*r*lift*.6,p+d*r*rr+up*r*lift,p+d*r*rr*.6-s*r*.3+up*r*lift*.6]); N=np.tile(norm(up+d*.3),(4,1))
            M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),N),N,[c*.8,c,mix(c,V(1,1,1),.35),c],(.08,0))
    lump(M,p+up*r*.3,r*.22,lambda q,d: hexc("#ffd84a"),rng,0,.1,glow=.15)

def cactus(far):
    def f(M,rng):
        col=lambda P,R,ribs=11,**k: column(M,P,R,ribs,rng,far,**k)
        col([V(0,-.3,0),V(0,.3,0),V(.02,1.2,0),V(0,2.2,0),V(0,3.15,0)],[.34,.39,.43,.41,.35])
        for q,y,h,r,zz in ((1,1.25,1.45,.24,.05),(-1,1.85,1.05,.21,-.05)):
            col(spline([V(q*.25,y,0),V(q*.66,y+.06,zz),V(q*.85,y+.42,zz),V(q*.87,y+h,zz)],2 if far else 3)[::2 if far else 1],
                np.full(len(spline([V(0,0,0)]*4,2 if far else 3)[::2 if far else 1]),r),8)
        if far: return
        blossom(M,rng,V(0,3.56,0),.2,"#f0508a")
        blossom(M,rng,V(.22,3.45,.12),.12,"#ff7aa8",V(.5,1,.3))
        blossom(M,rng,V(.87,2.97,.05),.14,"#f0508a")
        # a barrel cactus and paddles at the foot
        column(M,[V(.72,-.15,.55),V(.72,.1,.55),V(.72,.3,.55)],[.24,.33,.3],9,rng,False,"#3a7442","#a0c464",False)
        blossom(M,rng,V(.72,.66,.55),.13,"#ffb030")
        for p,s,yaw in ((V(-.62,.28,.45),.34,.3),(V(-.82,.72,.42),.24,-.4),(V(-.42,.68,.52),.2,.9)):
            v,fc=ico(1); R=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]]); P=p+(v*V(.8,1.,.26)*s)@R.T; N=norm((v/V(.8,1.,.26))@R.T)
            M.add(P,M._orient(P,fc,N),N,[mix(hexc("#356e44"),hexc("#86b45e"),np.clip(q[1]*.5+.6,0,1)) for q in v],(0,0))
            octa(M,p+V(0,s,0),.06,lambda q,d: hexc("#e8486a"),rng,.1,1.3)
    return f

STRATA=["#b66c42","#c9854f","#dca266","#bd7446","#e6bc80","#c57f4c"]
def stack(M,rng,c,radii,h0,h1,layers,seg,lean=V(0,0,0),phase=0):
    """one wind-cut pillar: strata of uneven girth, hard ledges between them, a flat cap"""
    rings=[]; y=h0; ang=np.arange(seg)*2*np.pi/seg+rng.uniform(0,6.3)
    base_w=1+.13*np.sin(ang*3+rng.uniform(0,6.3))+rng.uniform(-.07,.07,seg)
    dh=(h1-h0)/layers
    for i in range(layers):
        g=rng.uniform(.96,1.04); k=lambda yy: radii(np.clip((yy-h0)/(h1-h0),0,1))*g;    # the girth runs on from layer to layer
        col=hexc(STRATA[(i+phase)%len(STRATA)])
        w=base_w*(1+rng.uniform(-.025,.025,seg)); tilt=rng.uniform(-.03,.03,seg)
        col=mix(col,hexc("#cc8c56"),.45)      # strata are washes of one stone, not stacked planks
        for j,(yy,s) in enumerate(((y,.985),(y+dh*.45,1.012),(y+dh*.96,.995))):
            rings.append(([V(c[0]+np.cos(a)*k(yy)*s*w[q],yy+tilt[q]*dh*1.5,c[2]+np.sin(a)*k(yy)*s*w[q])+lean*((yy-h0)/(h1-h0)) for q,a in enumerate(ang)],col*(.93 if j==0 else 1.0 if j==1 else 1.03)))
        y+=dh
    mid=lambda r: np.mean(r,0)
    for (r0,c0),(r1,c1) in zip(rings,rings[1:]):
        for q in range(seg):
            j=(q+1)%seg; P=np.array([r0[q],r0[j],r1[j],r1[q]]); n=norm(np.cross(P[2]-P[0],P[3]-P[1]))
            out=norm((P.mean(0)-mid(r0+r1))*V(1,0,1)+V(0,1e-3,0))
            if np.dot(n,out)+.001<0 and abs(n[1])<.9: n=-n
            if abs(n[1])>=.9: n=V(0,1 if np.linalg.norm((mid(r1)-r1[q]))<np.linalg.norm(mid(r0)-r0[q]) else -1,0)
            shade=1+.18*max(0,n[1])-.2*max(0,-n[1])
            M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),np.tile(n,(4,1))),np.tile(n,(4,1)),np.clip([c0*shade,c0*shade,c1*shade,c1*shade],0,1),(0,0),uv2=(-.55,2.2))
    top,col=rings[-1]; P=np.array(top+[mid(top)+V(0,dh*.8,0)]); n=np.tile(V(0,1,0),(len(P),1))
    M.add(P,M._orient(P,np.array([(q,(q+1)%seg,seg) for q in range(seg)]),n),n,np.clip([col*1.12]*seg+[col*1.2],0,1),(0,0),uv2=(-.5,1.))
def rubble(M,rng,n,R,size):
    for i in range(n):
        a=i*2.4+rng.uniform(-.4,.4); q=R*rng.uniform(.8,1.15); s=size*rng.uniform(.6,1.2)
        v,f=ico(0); v=v*(1+rng.uniform(-.3,.3,len(v)))[:,None]; P=V(np.cos(a)*q,s*.2,np.sin(a)*q)+v*s*V(1.2,.7,1)
        col=hexc(STRATA[i%len(STRATA)]); M.add(P,f,norm(v),[col*(.85+.25*max(0,x[1])) for x in norm(v)],(0,0),uv2=(-.6,1.))
# wind eats the foot of a rock faster than its crown: every pillar stands on a neck under a broad rounded cap
def hoodoo(base,neck,cap):
    return lambda t: float(np.interp(t,[0,.2,.5,.66,.74,.86,1],[base,base*.68,neck,neck*1.12,cap,cap*1.04,cap*.62]))
def sand_b(M,rng):
    stack(M,rng,V(-.25,0,0),hoodoo(1.15,.46,1.25),-.5,2.35,9,11,V(.22,0,0),0)
    stack(M,rng,V(1.05,0,.45),hoodoo(.6,.26,.66),-.5,1.35,7,9,V(0,0,.08),2)
    stack(M,rng,V(-1.3,0,-.5),hoodoo(.5,.24,.52),-.5,.85,5,8,V(-.06,0,0),4)
    rubble(M,rng,7,1.55,.3)
def sand_c(M,rng):
    stack(M,rng,V(-.35,0,0),hoodoo(1.95,.72,2.05),-1.1,5.8,15,13,V(.45,0,.12),1)
    stack(M,rng,V(1.85,0,.55),hoodoo(1.05,.45,1.15),-1.0,3.4,10,10,V(.14,0,0),3)
    stack(M,rng,V(-2.2,0,-.6),hoodoo(.85,.4,.9),-1.0,1.9,7,9,V(-.08,0,0),5)
    rubble(M,rng,10,2.8,.45)

def snag(c0,c1,ember=False):
    """a dead tree: a twisted trunk forking into ever thinner crooked limbs"""
    def mk(far):
        def f(M,rng):
            g=np.random.default_rng(9)
            def col(p,n):
                q=mix(hexc(c0),hexc(c1),np.clip(p[1]/4.5+.25*n[0],0,1))
                return q*(1+.16*np.sin(np.arctan2(n[2],n[0])*3+p[1]*4.5))
            first=[]
            def branch(p,d,l,r,depth):
                m=p+d*l*.55+g.normal(0,l*.13,3); e=m+norm(d+g.normal(0,.5,3)+V(0,.45,0))*l*.5
                pts=[p,m,e]
                if not first: first.extend(spline(pts,5))
                limb(M,pts if far else spline(pts,2),[r,r*.68,r*.4] if far else np.linspace(r,r*.4,5),col,3 if far else 7 if depth==0 else 5,ridge=0 if far else .14,rng=rng,cap=not far and depth>1)
                if depth>=(1 if far else 2): return
                for k in range(2 if depth else 3):
                    a=k*2.1+g.uniform(-.5,.5)+depth; nd=norm(V(np.cos(a)*.9,g.uniform(.25,.95),np.sin(a)*.9)+d*.35)
                    branch(mix(m,e,g.uniform(0,1)) if k else e,nd,l*g.uniform(.6,.75),r*.4*g.uniform(.9,1.15),depth+1)
            M.paint=(-.6,.25)
            branch(V(0,-.45,0),norm(V(.08,1,.03)),3.6,.36,0)
            for i in range(2 if far else 5):
                a=i*2*np.pi/5+.3; d=V(np.cos(a),0,np.sin(a)); limb(M,[d*.15+V(0,.45,0),d*.45+V(0,.08,0),d*.95-V(0,.12,0)],[.17,.1,.03],col,4,cap=False)
            M.paint=(0,0)
            if ember:   # jagged seams of fire splitting the bark
                L=np.array(first); n=len(L)
                for k in range(5):
                    a=k*1.257+g.uniform(-.3,.3); i0=1+int(g.integers(0,3)); i1=min(n-1,i0+int(g.integers(4,8))); P=[];N=[];C=[]
                    for i in range(i0,i1+1):
                        q=a+(.28 if i%2 else -.28); o=V(np.cos(q),0,np.sin(q)); side=V(-o[2],0,o[0]); rr=np.interp(i/(n-1),[0,1],[.36,.144])*1.09
                        wd=(.11 if far else .075)*np.sin(np.pi*(i-i0+.5)/(i1-i0+1))+.004; c=L[i]+o*rr
                        P+=[c-side*wd,c+side*wd]; N+=[o,o]; C+=[hexc("#e83a08"),hexc("#ff9a24")]
                    P=np.array(P); F=[]
                    for i in range(i1-i0): v=i*2; F+=[(v,v+1,v+3),(v,v+3,v+2)]
                    M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(1.,0))
        return f
    return mk
