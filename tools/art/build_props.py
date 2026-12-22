#!/usr/bin/env python3
"""Bakes assets/props/*.glb: vegetation, rocks, structures, bondstones, and the human models."""
import sys, pathlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from sculpt import *; from bodies import BODY
OUT=pathlib.Path(__file__).parents[2]/"assets/props"; OUT.mkdir(parents=True,exist_ok=True); X=hexc
def static(name,fn):
    M=Mesh(["root"]); fn(M,np.random.default_rng(abs(hash(name.split("_far")[0]))%9999 if False else sum(map(ord,name.split("_far")[0]))*7)); write_glb(OUT/f"{name}.glb",M); return name,len(np.concatenate(M.f))
def blob(M,parts,c_lo,c_hi,tris,cell=.16,k=.3,flut=0,glow=0,noise=0.):
    s=Sculpt(); s.bone("root",V(0,0,0)); [s.ell(c,V(1,1,1)*r if np.isscalar(r) else V(*r),"root",k=k) for c,r in parts]; m=s.bake(tris,cell); v=m["v"]; y=v[:,1]; t=np.clip((y-y.min())/(np.ptp(y)+1e-6)*.65+m["n"][:,1]*.4,0,1)
    M.add(v,m["f"],m["n"],mix(np.tile(c_lo,(len(v),1)),c_hi,t[:,None]),np.c_[np.full(len(v),glow),np.full(len(v),flut)],"root"); return s
def leaves(M,s,parts,cnt,rng,c_lo,c_hi,L,W,shape="leaf",flut=.35,ymin=-.5):
    """cheap folded leaf cards, normals follow the canopy so the mass shades as one"""
    P=[];N=[];C=[];U=[];F=[]
    for i in range(cnt):
        c,r=parts[rng.integers(len(parts))]; d=norm(rng.normal(size=3))
        if d[1]<ymin: d[1]*=-1
        p=s.surf(np.asarray(c,float),d,8.); t=np.clip(d[1]*.5+.5+rng.uniform(-.18,.18),0,1); col=np.clip(mix(c_lo,c_hi,t),0,1); q=norm(rng.normal(size=3)); dd=norm(d*.5+norm(q-d*np.dot(q,d))*.85); w=norm(np.cross(dd,d)); l=L*rng.uniform(.75,1.3); i0=len(P); m=p-d*L*.12
        for x,cc in((m,.86),(m+dd*l*.5+w*W+d*W*.5,1.),(m+dd*l,1.12),(m+dd*l*.5-w*W+d*W*.5,1.)): P.append(x);N.append(d);C.append(col*cc);U.append((0,flut))
        F+=[(i0,i0+1,i0+2),(i0,i0+2,i0+3),(i0,i0+2,i0+1),(i0,i0+3,i0+2)]
    M.add(np.array(P),np.array(F),N,C,U,"root")
def trunk(M,pts,r,c0,c1,sides=7): M.tube(pts,r,"root",c0,c1,sides)
def broad(h,cr,n,lo,hi,bark=("#7a5844","#a07a5a"),lv=420,L=.62,W=.19,spread=1.,squash=.85):
    def mk(far):
        def f(M,rng):
            parts=[(V(0,h,0),cr)]
            for i in range(n): a=i*2.4+rng.uniform(-.3,.3); q=rng.uniform(.55,.95)*cr*spread; parts.append((V(np.cos(a)*q,h+rng.uniform(-.55,.6)*cr*squash,np.sin(a)*q),cr*rng.uniform(.48,.72)))
            b0,b1=X(bark[0]),X(bark[1]); trunk(M,[V(0,-.4,0),V(.03,.25,0),V(.1,h*.4,.05),V(0,h*.85,0)],[cr*.26,cr*.16,cr*.12,cr*.09],b0,b1,5 if far else 8)
            if not far:
                for c,r in parts[1:4]: trunk(M,[V(.08,h*.42,.04),mix(V(.08,h*.42,.04),c,.55)+V(0,-.1,0),np.asarray(c)],[cr*.08,cr*.06,cr*.03],b0,b1,5)
            s=blob(M,parts,X(lo),X(hi),170 if far else 620,cr*.16 if far else cr*.1,cr*.055,.12)
            leaves(M,s,parts,46 if far else lv,rng,X(lo)*1.05,X(hi)*1.06,L*(2.1 if far else 1),W*(2.6 if far else 1))
        return f
    return mk
def conifer(h,r,tiers,lo,hi,tip=None,bark="#4a3528",tilt=0):
    def mk(far):
        def f(M,rng):
            trunk(M,[V(0,-.4,0),V(0,h*.5,0),V(tilt,h*.95,0)],[r*.14,r*.1,.03],X(bark),X(bark)*1.2,5)
            for i in range(tiers):
                t=i/tiers; y=h*(.2+.76*t); rr=r*(1-t)**.85+.16; n=(7 if far else 13); off=V(tilt*t,0,0)
                for k in range(n):
                    a=2*np.pi*(k+.5*(i%2))/n+rng.uniform(-.08,.08); d=V(np.cos(a),0,np.sin(a)); c=mix(X(lo),X(hi),t*.6+.25+rng.uniform(-.08,.08)); e=c*1.1 if tip is None else mix(c,X(tip),.85)
                    M.blade(V(0,y+rr*.32,0)+off+d*.05,norm(d+V(0,-.42,0)),V(0,1,0)+d*.4,rr*1.12*rng.uniform(.9,1.1),rr*(.42 if far else .27),"root",c*.8,e,0,.18,curl=-.1,th=.3,rings=2 if far else 3,shape="leaf")
            M.blade(V(tilt,h*.93,0),V(0,1,0),V(0,0,1),h*.12,.12,"root",X(lo),X(hi) if tip is None else X(tip),0,.1,rings=2)
        return f
    return mk
def rock(parts,c0,c1,tris,seed=0,moss=None):
    def f(M,rng):
        s=Sculpt(); s.bone("root",V(0,0,0)); [s.ell(c,V(*r),"root",k=.08,yaw=y,pitch=p) for c,r,y,p in parts]; m=s.bake(tris,max(max(r) for _,r,_,_ in parts)*.12); v,F=m["v"],m["f"]
        v=v+m["n"]*(np.sin(v[:,0]*5.1+seed)*np.sin(v[:,1]*6.3)*np.sin(v[:,2]*5.7+1)*.09)[:,None]*max(parts[0][1])
        P=v[F].reshape(-1,3); fn=norm(np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3])); fn=np.where((np.einsum("ij,ij->i",fn,m["n"][F[:,0]])<0)[:,None],-fn,fn); N=np.repeat(fn,3,0); N=norm(N*.8+m["n"][F].reshape(-1,3)*.2); t=np.clip(fn[:,1]*.5+.5+rng.uniform(-.08,.08,len(fn)),0,1); c=mix(np.tile(X(c0),(len(fn),1)),X(c1),t[:,None])
        if moss: q=smooth(.62,.85,fn[:,1]); c=mix(c,X(moss),q[:,None])
        M.add(P,np.arange(len(P)).reshape(-1,3),N,np.repeat(c,3,0),(0,0),"root")
    return f
def tuft(n,L,W,c0,c1,sp=.5,shape="leaf",flut=.7,curl=.25,up=1.2,rad=.12,heads=None):
    def f(M,rng):
        for i in range(n):
            a=i*2.4; d=norm(V(np.cos(a)*sp,up*rng.uniform(.8,1.2),np.sin(a)*sp)); l=L*rng.uniform(.7,1.15); b=V(np.cos(a),0,np.sin(a))*rad*rng.uniform(.2,1); M.blade(b,d,V(-np.cos(a),.2,-np.sin(a)),l,W,"root",X(c0),X(c1),0,flut,curl=-curl,th=.15,rings=3,shape=shape)
            if heads and i%2==0: M.ball(b+d*l*.98+V(-np.cos(a),.2,-np.sin(a))*-l*curl*.9,V(.05,.16,.05)*L,"root",X(heads),0,6,4)
    return f
def grassf(M,rng):
    """one clump: nine cheap blades, white, tinted by the ground in the shader"""
    P=[];N=[];F=[]
    for i in range(9):
        a=i*2.4+rng.uniform(-.3,.3); o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); b=o*rng.uniform(.02,.26); h=.72*rng.uniform(.62,1.12); w=.030*rng.uniform(.8,1.2); L=o*h*rng.uniform(.25,.6); i0=len(P)
        P+=[b-s*w,b+s*w,b+L*.3+V(0,h*.55,0)-s*w*.85,b+L*.3+V(0,h*.55,0)+s*w*.85,b+L+V(0,h,0)]; N+=[V(0,1,0)]*5; F+=[(i0,i0+2,i0+1),(i0+1,i0+2,i0+3),(i0+2,i0+4,i0+3)]
    M.add(np.array(P),np.array(F),np.array(N),np.ones((len(P),3)),np.zeros((len(P),2)),"root")
def mushtree(far):
    def f(M,rng):
        for (x,z,h,r) in((0,0,4.2,1.9),(1.1,.6,2.4,1.0),(-.9,.7,1.7,.75)):
            trunk(M,[V(x,-.3,z),V(x+.1,h*.5,z),V(x,h,z)],[r*.2,r*.13,r*.16],X("#d9cfc0"),X("#efe6da"),6 if far else 9); M.ball(V(x,h,z),V(r,r*.5,r),"root",X("#8f5bd0"),.35,9 if far else 16,5 if far else 8,X("#e6b8ff"))
            if not far:
                for k in range(8): a=k*2.4;q=.35+.5*((k*.37)%1); M.ball(V(x+np.cos(a)*r*q,h+r*.5*np.sqrt(1-q*q),z+np.sin(a)*r*q),V(.17,.07,.17)*r,"root",X("#f6e8ff"),.8,6,4)
    return f
def palm(far):
    def f(M,rng):
        pts=[V(1.1*t*t,7.4*t,0) for t in np.linspace(-.05,1,7)]; M.tube(pts,np.linspace(.24,.14,7),"root",X("#97754f"),X("#c09a6c"),5 if far else 8,ridges=.12)
        for i in range(9): a=i*2*np.pi/9; d=V(np.cos(a),.42,np.sin(a)); M.blade(pts[-1]+V(0,.05,0),norm(d),V(0,1,0),3.2*rng.uniform(.85,1.1),.62,"root",X("#4f8f42"),X("#a8c660"),0,.4,curl=-.62,th=.22,rings=4,shape="feather")
        if not far: [M.ball(pts[-1]+V(np.cos(a)*.2,-.15,np.sin(a)*.2),.16,"root",X("#6b4a2c"),0,7,5) for a in(0,2,4)]
    return f
def cactus(far):
    def f(M,rng):
        g0,g1=X("#4f8a4c"),X("#7fb562"); M.tube([V(0,-.3,0),V(0,1.4,0),V(0,3.0,0),V(0,3.3,0)],[.42,.44,.38,.2],"root",g0,g1,9,ridges=.05)
        for q,y,h in((1,1.3,1.3),(-1,1.8,.9)): M.tube([V(0,y,0),V(q*.7,y+.05,0),V(q*.85,y+.35,0),V(q*.85,y+h,0)],[.24,.26,.26,.16],"root",g0,g1,8)
        if not far: [M.blade(V(np.cos(a)*.1,3.4,np.sin(a)*.1),norm(V(np.cos(a),1,np.sin(a))),V(0,1,0),.3,.1,"root",X("#e85a8a"),X("#ffc0d8"),0,.1) for a in np.arange(5)*1.26]
    return f
def dead(c0,c1,ember=False):
    def mk(far):
        def f(M,rng):
            M.tube([V(0,-.4,0),V(.1,1.2,.05),V(-.15,2.6,0),V(.15,4.2,.1),V(0,5.2,0)],[.36,.26,.2,.12,.03],"root",X(c0),X(c1),5 if far else 8,ridges=.1)
            for i in range(6): a=i*2.2; y=1.8+i*.5; b=V(0,y,0); d=V(np.cos(a),.55,np.sin(a)); l=1.7-.17*i; M.tube([b,b+d*l*.5,b+d*l+V(0,.35,0),b+d*l*1.15+V(np.sin(a)*.3,.7,0)],[.12,.08,.05,.015],"root",X(c0),X(c1),5)
            if ember and not far: [M.crystal(V(np.cos(i*2.4)*.27,.3+i*.32,np.sin(i*2.4)*.27),norm(V(np.cos(i*2.4),.3,np.sin(i*2.4))),.14,.07,"root",X("#ff5a1e"),X("#ffc04a"),1.,4) for i in range(8)]
        return f
    return mk
def crystals(cols,n,h,g):
    def f(M,rng):
        for i in range(n): a=i*2.4; q=0 if i==0 else rng.uniform(.4,1.); M.crystal(V(np.cos(a)*q,-.2,np.sin(a)*q),norm(V(np.cos(a)*q*.55,1,np.sin(a)*q*.55)),h*(1 if i==0 else rng.uniform(.35,.7)),h*.13*(1 if i==0 else .75),"root",X(cols[0]),X(cols[1]),g,6)
    return f
def coral(M,rng):
    for i,(c,d) in enumerate((("#ff7a8a","#ffc2b8"),("#ffa04a","#ffe0a0"),("#b06ae0","#e8c0ff"))):
        for k in range(5): a=k*1.26+i; b=V(np.cos(i*2.1)*.5,-.1,np.sin(i*2.1)*.5); M.tube([b,b+V(np.cos(a)*.2,.4,np.sin(a)*.2),b+V(np.cos(a)*.42,.9,np.sin(a)*.42),b+V(np.cos(a)*.45,1.25,np.sin(a)*.45)],[.12,.1,.09,.07],"root",X(c),X(d),6,glow=.25)
def flowerpatch(M,rng):
    C=["#fff6ee","#ffd84a","#ffffff","#e59af0","#ffb0c0"]
    for i in range(11):
        a=i*2.4;q=.16+.75*np.sqrt(i/11); b=V(np.cos(a)*q,0,np.sin(a)*q); h=rng.uniform(.28,.5); t=b+V(rng.uniform(-.06,.06),h,0); M.tube([b,t],[.012,.01],"root",X("#5a9a3a"),X("#7fb84a"),3,flut=.5); c=X(C[rng.integers(5)])
        for k in range(5): e=2*np.pi*k/5; M.blade(t,norm(V(np.cos(e),.35,np.sin(e))),V(0,1,0),.085,.04,"root",c*.93,c,.05,.5,curl=.1,th=.15,rings=2)
        M.ball(t+V(0,.012,0),.026,"root",X("#ffb52a"),0,5,3)
def berrybush(M,rng):
    parts=[(V(0,.45,0),.55),(V(.4,.35,.1),.4),(V(-.35,.38,-.15),.42)]; s=blob(M,parts,X("#54923e"),X("#92c852"),260,.09,.1,.1); leaves(M,s,parts,130,rng,X("#58983f"),X("#9acc58"),.24,.085)
    for i in range(16): d=norm(rng.normal(size=3)); d[1]=abs(d[1]); c,r=parts[i%3]; M.ball(s.surf(c,d,3.)+d*.02,.065,"root",X("#e8344e"),.12,6,4,X("#a01838"))
def oreknob(M,rng):
    rock([(V(0,.35,0),(.8,.6,.7),0,0),(V(.5,.2,.3),(.45,.4,.45),1,0)],"#5f5a62","#97929a",150)(M,rng)
    for i in range(8): a=i*2.4; d=norm(V(np.cos(a),.9,np.sin(a))); M.crystal(V(0,.35,0)+d*V(.62,.5,.55),d,.34,.1,"root",X("#d88a3a"),X("#ffe08a"),.35,5)
# --- structures and items
W0,W1,ST=X("#6b4a30"),X("#a87c50"),X("#9a948c")
def box(M,c,h,col,glow=0,yaw=0,top=None):
    c=np.asarray(c,float); R=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]]); P=[];N=[];F=[];C=[]
    for ax_ in range(3):
        for sg in(-1,1):
            n=np.zeros(3);n[ax_]=sg;u=np.roll(n,1);w=np.cross(n,u);i=len(P)
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): P.append(c+R@((n+u*a+w*b)*h));N.append(R@n);C.append(np.asarray(col)*(1.12 if ax_==1 and sg>0 else .92 if ax_==0 else 1.) if top is None or not(ax_==1 and sg>0) else top)
            F+=[(i,i+1,i+2),(i,i+2,i+3)]
    P=np.array(P); M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(glow,0),"root")
def campfire(M,rng):
    for i in range(9): a=i*.698; M.ball(V(np.cos(a)*.55,.08,np.sin(a)*.55),V(.17,.13,.15),"root",ST*.9,0,6,4,ST*.6)
    for i in range(4): a=i*.785; M.tube([V(np.cos(a)*.45,.08,np.sin(a)*.45),V(-np.cos(a)*.45,.2,-np.sin(a)*.45)],[.08,.07],"root",W0,W0*.7,6)
    for i in range(14): a=i*2.4; M.blade(V(np.cos(a),0,np.sin(a))*.2+V(0,.15,0),norm(V(np.cos(a)*.25,1,np.sin(a)*.25)),V(np.cos(a),0,np.sin(a)),rng.uniform(.5,1.),.12,"root",X("#ff6a1e"),X("#ffe070"),1.,2.2,curl=-.1)
def workbench(M,rng):
    box(M,(0,.86,0),V(.95,.06,.48),W1); [box(M,(x*.8,.42,z*.36),V(.07,.42,.07),W0) for x in(-1,1) for z in(-1,1)]; box(M,(0,.3,0),V(.8,.03,.36),W0*1.2); box(M,(.4,1.0,0),V(.2,.07,.14),ST); M.tube([V(-.5,.93,.1),V(-.1,.95,-.1)],[.03,.03],"root",W0,W1,5); box(M,(-.52,.98,.12),V(.1,.06,.06),ST*.7)
def pen(M,rng):
    for i in range(16): a=i*2*np.pi/16; b=(i+1)*2*np.pi/16; p=V(np.cos(a)*3.2,0,np.sin(a)*3.2); q=V(np.cos(b)*3.2,0,np.sin(b)*3.2); M.tube([p+V(0,-.3,0),p+V(0,1.15,0)],[.1,.08],"root",W0,W1,6); i!=3 and [M.tube([p+V(0,y,0),q+V(0,y,0)],[.055,.055],"root",W1,W1*.9,5) for y in(.45,.9)]
    box(M,(0,.18,-1.6),V(.8,.18,.3),W0,top=X("#d8b860"))
def chest(M,rng): box(M,(0,.32,0),V(.55,.32,.36),W1); box(M,(0,.7,0),V(.58,.08,.39),W0); box(M,(0,.5,-.38),V(.08,.1,.03),X("#e0b040"),.1); [box(M,(x*.45,.36,0),V(.05,.37,.375),X("#8a8480")) for x in(-1,1)]
def planter(M,rng):
    box(M,(0,.2,0),V(1.4,.2,.8),W1,top=X("#5a4030"))
    for i in range(12): p=V(-1.1+.44*(i%6),.4,-.35+.7*(i//6)); [M.blade(p,norm(V(np.cos(a),1.2,np.sin(a))),V(-np.cos(a),.2,-np.sin(a)),.4,.07,"root",X("#4a9a3a"),X("#a8d85a"),0,.5,curl=-.3,rings=3) for a in(0,2.1,4.2)]; M.ball(p+V(0,.18,0),.07,"root",X("#e8344e"),0,6,4)
def forge(M,rng):
    rock([(V(0,.55,0),(.85,.7,.75),0,0),(V(0,1.3,.1),(.5,.6,.5),0,0)],"#5c5552","#99908a",170)(M,rng); M.tube([V(0,1.6,.1),V(0,2.5,.1)],[.32,.26],"root",ST*.6,ST*.8,8); M.ball(V(0,.55,-.68),V(.34,.3,.14),"root",X("#ff8a2a"),1.,8,5,X("#ffd060"))
def totem(M,rng):
    M.tube([V(0,-.3,0),V(0,2.6,0)],[.3,.24],"root",W0,W1,8); [M.ball(V(0,y,-.12),V(.34,.28,.3),"root",c,0,9,6) for y,c in((.6,X("#5fae3a")),(1.3,X("#3a8fd9")),(2.0,X("#f2622e")))]; [M.ball(V(x*.12,y+.05,-.4),.06,"root",V(1,1,1),.5,6,4) for y in(.6,1.3,2.0) for x in(-1,1)]; [M.blade(V(x*.2,2.3,0),norm(V(x,.7,0)),V(0,0,-1),.7,.14,"root",X("#b04a2a"),X("#ffc04a"),0,.2,shape="feather") for x in(-1,1)]
def tent(M,rng):
    a,b=X("#c89a5a"),X("#ecd4a0"); P=[V(-1.5,0,-1.4),V(1.5,0,-1.4),V(0,2.,-1.4),V(-1.5,0,1.4),V(1.5,0,1.4),V(0,2.,1.4)]
    for q,n in(((0,3,5,2),V(-1,.7,0)),((1,4,5,2),V(1,.7,0))):
        for sg in(1,-1): p=np.array([P[i] for i in q])+norm(n)*.02*sg; N=[n*sg]*4; F=np.array([(0,1,2),(0,2,3)]); M.add(p,M._orient(p,F,np.array(N)),N,[a,a,b,b],(0,0),"root")
    p=np.array([P[3],P[4],P[5]]); [M.add(p,M._orient(p,np.array([(0,1,2)]),np.array([V(0,0,s)]*3)),[V(0,0,s)]*3,a*.8,(0,0),"root") for s in(1,-1)]; [M.tube([V(x*1.55,-.1,z*1.42),V(-x*.12,2.2,z*1.42)],[.05,.04],"root",W0,W1,5) for x in(-1,1) for z in(-1,1)]; box(M,(0,.08,.1),V(.5,.08,1.),X("#7a4a3a"),top=X("#d8c8a8"))
def altar(M,rng):
    for i in range(3): M.tube([V(0,-.4+i*.3,0),V(0,-.1+i*.3,0)],[4.2-i*.8]*2,"root",ST*.75,ST*(.9+.05*i),14)
    for i in range(7): a=i*2*np.pi/7; b=V(np.cos(a)*3.3,.2,np.sin(a)*3.3); M.crystal(b,norm(V(-np.cos(a)*.12,1,-np.sin(a)*.12)),2.6+.8*(i%2),.42,"root",ST*.7,ST*1.08,0,5); M.crystal(b+V(-np.cos(a)*.4,1.2,-np.sin(a)*.4),norm(V(-np.cos(a),0,-np.sin(a))),.1,.12,"root",X("#6ff0e0"),X("#d0fff8"),1.,4)
    M.ball(V(0,1.2,0),V(.5,.7,.5),"root",X("#7af0e0"),.9,8,6,X("#e0fffa")); M.tube([V(0,.4,0),V(0,.75,0)],[.8,.5],"root",ST*.8,ST,8)
def house(M,rng):
    pl,bm,rf=X("#efe0c0"),W0,X("#b8583a"); box(M,(0,.25,0),V(2.7,.35,2.3),ST*.8); box(M,(0,1.8,0),V(2.5,1.3,2.1),pl)
    for x in(-1,1): [box(M,(x*2.5,1.8,z*2.1),V(.14,1.35,.14),bm) for z in(-1,1)]
    for z in(-1,1): box(M,(0,3.05,z*2.1),V(2.6,.12,.14),bm); box(M,(0,1.7,z*2.12),V(2.5,.07,.06),bm)
    for sg in(-1,1):
        n=norm(V(0,1,sg*.95)); e=norm(V(0,-.95*1,sg)); 
        for r in range(6):
            for k in range(9): M.blade(V(-2.9+k*.72+.36*(r%2),4.95,0)+V(0,-.36*r*.98,sg*.4*r),norm(V(0,-.92,sg)),n,.78,.4,"root",rf*(.82+.05*((k*3+r)%4)),rf*(.95+.05*((k+r)%4)),0,0,curl=.05,th=.14,rings=2,shape="spike" if False else "feather")
        P=np.array([V(-2.75,4.9,0),V(2.75,4.9,0),V(2.75,2.9,sg*2.45),V(-2.75,2.9,sg*2.45)]); [M.add(P+n*o,M._orient(P,np.array([(0,1,2),(0,2,3)]),np.array([n*s]*4)),[n*s]*4,rf*.7,(0,0),"root") for s,o in((1,0),(-1,-.05))]
    for x in(-1,1): P=np.array([V(x*2.48,3.05,-2.1),V(x*2.48,3.05,2.1),V(x*2.48,4.8,0)]); [M.add(P,M._orient(P,np.array([(0,1,2)]),np.array([V(x*s,0,0)]*3)),[V(x*s,0,0)]*3,pl*.95,(0,0),"root") for s in(1,-1)]
    box(M,(0,1.35,-2.14),V(.5,.95,.05),W0*1.2); box(M,(.34,1.3,-2.22),V(.05,.05,.04),X("#e0b040")); [box(M,(x*1.55,1.95,-2.13),V(.42,.42,.05),X("#ffe9a0"),.55) for x in(-1,1)]; [box(M,(x*1.55,1.95,-2.17),V(.03,.42,.03),W0) for x in(-1,1)]; box(M,(1.6,4.6,.8),V(.3,.9,.3),ST*.85)
def wall(M,rng):
    for i in range(5): box(M,(-2+i*1.,1.1+.15*(i%2),0),V(.5,1.25+.15*(i%2),.42),ST*(.85+.06*((i*3)%4)))
    box(M,(0,.4,0),V(2.55,.5,.55),ST*.75)
def bondstone(c0,c1,ring,g):
    def f(M,rng):
        M.ball(V(0,0,0),.16,"root",X(c0),0,10,8,X(c0)*.75); 
        for ax_ in range(3): 
            for sg in(-1,1): d=np.zeros(3); d[ax_]=sg; M.crystal(d*.1,d,.1,.055,"root",X(c1),mix(X(c1),V(1,1,1),.5),g,5)
        M.tube([V(np.cos(a)*.165,np.sin(a)*.165*.25,np.sin(a)*.165) for a in np.linspace(0,2*np.pi,17)],[.022]*17,"root",X(ring),X(ring),5,glow=g*.5)
    return f
def orb(M,rng): M.crystal(V(0,-.13,0),V(0,1,0),.3,.1,"root",V(.8,.8,.8),V(1,1,1),1.,6)
def boat(M,rng):
    M.ball(V(0,.15,0),V(.8,.4,1.7),"root",W1,0,12,6,W0)
def pickup(M,rng):
    s=Sculpt(); s.bone("root",V(0,0,0)); s.ell(V(0,.16,0),V(.17,.16,.17),"root"); s.ell(V(0,.33,0),V(.08,.06,.08),"root",k=.05); m=s.bake(160,.04); M.add(m["v"],m["f"],m["n"],X("#c89a5a"),(0,0),"root"); M.tube([V(np.cos(a)*.085,.285,np.sin(a)*.085) for a in np.linspace(0,6.283,9)],[.018]*9,"root",X("#7a3a2a"),X("#7a3a2a"),4)
def tool(kind):
    """held tools: grip at the origin, handle up +Y, working edge towards -Z"""
    def f(M,rng):
        wd,wl=X("#7a5236"),X("#a87a4e"); st,sl=X("#8a94a0"),X("#dfe8ee"); L=.62 if kind!="hammer" else .42
        M.tube([V(0,-.1,0),V(0,.12,.008),V(0,L*.6,-.004),V(0,L,0)],[.021,.019,.018,.022],"root",wd,wl,7); M.tube([V(0,-.06,0),V(0,.08,.004)],[.026,.024],"root",X("#4a3024"),X("#6a4432"),7)
        if kind=="axe": M.blade(V(0,L-.05,-.01),V(0,.05,-1),V(1,0,0),.2,.1,"root",st,sl,0,0,th=.35,rings=3,shape="leaf"); M.blade(V(0,L-.05,-.05),V(0,.75,-.7),V(1,0,0),.14,.07,"root",st,sl,0,0,th=.3,rings=2); M.blade(V(0,L-.05,-.05),V(0,-.75,-.7),V(1,0,0),.14,.07,"root",st,sl,0,0,th=.3,rings=2); M.ball(V(0,L-.05,.015),V(.03,.045,.04),"root",st,0,8,5)
        elif kind=="pick": [M.blade(V(0,L-.04,0),V(0,.12,-q),V(0,1,0),.27,.055,"root",st,sl,0,0,curl=-.35,th=.8,rings=4,shape="spike") for q in(1,-1)]; M.ball(V(0,L-.04,0),V(.032,.04,.045),"root",st,0,8,5)
        else: _box(M,(0,L,0),(.045,.045,.085),st,"root")
    return f
def glider(M,rng):
    """a stitched leaf wing with wooden ribs and a hand bar, hung below the origin"""
    a,b=X("#c8623a"),X("#f2c078"); wd=X("#7a5236"); N=9
    for q in(-1,1):
        P=[[V(q*u*1.75,.42-.34*u*u+.10*np.sin(v*np.pi)*(1-u*.5),(-.62+.30*u*u)+v*(1.18-.62*u**1.6)) for v in np.linspace(0,1,5)] for u in np.linspace(0,1,N)]
        for i in range(N-1):
            for j in range(4):
                p,r,s_,t_=P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]; col=mix(a,b,.25+.6*(i%2)) if j<3 else b*1.05
                n=norm(np.cross(s_-p,r-t_)); n=n if n[1]>0 else -n; vs=np.array([p,r,s_,t_]); cc=np.tile(col*(1-.12*j/3),(4,1)); f=np.array([[0,1,2],[0,2,3]]); f=f if np.dot(np.cross(vs[1]-vs[0],vs[2]-vs[0]),n)>0 else f[:,::-1]
                M.add(vs,f,np.tile(n,(4,1)),cc,(0,0),"root"); M.add(vs-n*.012,f[:,::-1],np.tile(-n,(4,1)),cc*.72,(0,0),"root")
        for i in(0,3,6,8): M.tube([x+V(0,-.012,0) for x in P[i]],[.014]*5,"root",wd,wd*1.2,5)
        M.tube([x[0] for x in P],[.02]*N,"root",wd,wd*1.2,5)
        M.tube([V(q*.55,.34,-.3),V(q*.3,.03,.02)],[.012,.012],"root",wd,wd,5); M.tube([V(q*.5,.36,.35),V(q*.3,.03,.02)],[.012,.012],"root",wd,wd,5)
    M.tube([V(-.36,.03,.02),V(.36,.03,.02)],[.02,.02],"root",X("#4a3024"),X("#6a4432"),7); M.tube([V(0,.42,-.66),V(0,.5,0),V(0,.44,.6)],[.022]*3,"root",wd,wd*1.2,6)
def human(name,hair,vest,shirt,pants,skin,hairstyle="short",pack=True,robe=None):
    """1 unit = 1 m, height about 1.72, facing -Z"""
    sk,hr_,vs,sh,pt=map(X,(skin,hair,vest,shirt,pants)); lt=X("#7a5236"); dk=X("#4a3024"); s=Sculpt()
    B=dict(root=((0,.92,0),None),chest=((0,1.12,0),"root"),neck=((0,1.42,.01),"chest"),head=((0,1.5,0),"neck"),leg0u=((-.1,.88,0),"root"),leg0l=((-.11,.48,-.01),"leg0u"),leg1u=((.1,.88,0),"root"),leg1l=((.11,.48,-.01),"leg1u"),arm0=((-.2,1.36,0),"chest"),arm0b=((-.27,1.1,.0),"arm0"),arm1=((.2,1.36,0),"chest"),arm1b=((.27,1.1,.0),"arm1"),eyes=((0,1.6,-.1),"head"),hand1=((.31,.86,-.04),"arm1b"))
    for k,(p,q) in B.items(): s.bone(k,V(*p),q)
    s.ell(V(0,.94,0),V(.155,.13,.115),"root","pants",.04); s.ell(V(0,1.1,0),V(.14,.16,.1),"chest","vest",.06); s.ell(V(0,1.27,0),V(.185,.16,.12),"chest","vest",.06); s.cone(V(0,1.36,.01),V(0,1.5,0),.062,.055,"neck","skin",.03)
    s.ell(V(0,1.61,0),V(.125,.145,.135),"head","skin",.03); s.ell(V(0,1.53,-.035),V(.085,.07,.09),"head","skin",.05); s.ell(V(0,1.575,-.135),V(.014,.018,.02),"head","skin",.02)
    for i,q in enumerate((-1,1)):
        s.cone(V(q*.095,.88,0),V(q*.105,.5,-.01),.095,.07,f"leg{i}u","pants",.03); s.cone(V(q*.105,.5,-.01),V(q*.11,.3,.0),.07,.068,f"leg{i}l","pants",.02); s.cone(V(q*.11,.33,.0),V(q*.11,.1,.015),.078,.062,f"leg{i}l","boot",.015); s.ell(V(q*.112,.06,-.045),V(.062,.06,.125),f"leg{i}l","boot",.03)
        s.cone(V(q*.195,1.36,0),V(q*.265,1.13,.0),.07,.055,f"arm{i}","sleeve",.03); s.cone(V(q*.265,1.13,.0),V(q*.3,.92,-.03),.05,.046,f"arm{i}b","glove" if i else "skin",.015); s.ell(V(q*.31,.85,-.04),V(.036,.058,.045),f"arm{i}b","skin",.02)
    if robe: s.cone(V(0,1.0,0),V(0,.4,0),.16,.3,"root","robe",.05)
    m=s.bake(3600,.017); v,n,PW=m["v"],m["n"],m["pw"]; P=np.array(m["part"]); cm=dict(pants=pt,vest=vs,skin=sk,sleeve=sh,glove=dk*1.2,boot=lt,robe=X(robe) if robe else pt); c=np.zeros((len(v),3)); [c.__iadd__(PW[k][:,None]**3*cm[k]) for k in PW]; c/=sum(PW[k]**3 for k in PW)[:,None]
    c[(P=="vest")&(np.abs(v[:,0])<.045)&(n[:,2]<-.3)]=sh; c[(P=="boot")&(v[:,1]>.27)]=lt*1.25; blush=smooth(.05,.0,np.minimum(np.linalg.norm(v-V(.065,1.555,-.105),axis=1),np.linalg.norm(v-V(-.065,1.555,-.105),axis=1)))*(P=="skin"); c=mix(c,X("#f0907a"),(blush*.35)[:,None]); c*=1+.1*np.clip(n[:,1:2],-1,1)
    M=Mesh(s.bones); M.add(v,m["f"],n,c,(0,0),w=m["w"])
    for q in(-1,1): p=s.surf(V(0,1.6,0),V(q*.42,-.02,-1)); nn=norm(s.grad(p[None])[0]+V(0,0,-.8)); M.eye(p-nn*.001,nn,V(0,1,0),.0265,X("#4a78a0"),"eyes"); M.tube([p+V(-.03,.044+.004*q,-.004),p+V(0,.05,-.006),p+V(.03,.044-.004*q,-.004)],[.003,.006,.003],"head",hr_*.8,hr_*.8,4)
    H=V(0,1.63,.012); rng=np.random.default_rng(5); M.ball(H+V(0,.012,.012),V(.138,.14,.142),"head",hr_*1.1,0,12,8,hr_*.7)
    for i in range(46):
        a=i*2.4; y=1-(i/46)*1.05; rr=np.sqrt(max(0,1-y*y)); d=V(np.cos(a)*rr,y,np.sin(a)*rr)
        if d[2]<-.45 and d[1]<.35: continue
        L=(.13 if hairstyle=="short" else .22 if d[2]>-.1 else .13)*rng.uniform(.85,1.2); fr=d[2]<-.2; M.blade(H+d*.128,norm(V(d[0]*.6,-.55 if not fr else -.35,d[2]*.5-.2*fr)+d*.45),d,L*(.75 if fr else 1),.042,"head",hr_*.95,hr_*1.28,0,.06,curl=-.12,th=.35,rings=3)
    if hairstyle=="long": [M.blade(V(x*.045,1.55,.12),V(x*.1,-1,.12),V(0,0,1),.42,.06,"head",hr_*.9,hr_*1.2,0,.25,curl=-.05,th=.3) for x in(-2,-1,0,1,2)]
    if robe is None:
        M.tube([V(np.cos(a)*.16,.97,np.sin(a)*.122) for a in np.linspace(0,2*np.pi,15)],[.024]*15,"root",dk,dk,5); box2=lambda c_,h_,col,b:_box(M,c_,h_,col,b); box2((0,.97,-.128),(.03,.03,.012),X("#d8b050"),"root"); [box2((q*.15,.9,-.03),(.03,.055,.055),lt,"root") for q in(-1,1)]; box2((.185,.7,0),(.022,.07,.05),lt,"leg1u")
    [M.blade(V(np.cos(a)*.075,1.42,np.sin(a)*.07),norm(V(np.cos(a),.12,np.sin(a))),V(0,1,0),.075,.055,"chest",X("#e8dcc4"),X("#f8f0e0"),0,0,curl=.15,th=.4,rings=2) for a in np.linspace(0,2*np.pi,10)[:-1]]
    if pack:
        q=Sculpt(); q.bone("root",V(0,0,0)); q.ell(V(0,1.17,.2),V(.155,.2,.1),"root",k=.03); q.ell(V(0,1.05,.215),V(.16,.12,.11),"root",k=.04); q.ell(V(0,1.07,.31),V(.1,.075,.05),"root",k=.015); mm=q.bake(500,.025); M.add(mm["v"],mm["f"],mm["n"],mix(np.tile(lt*.8,(len(mm["v"]),1)),lt*1.2,np.clip(mm["n"][:,1:2]*.5+.5,0,1)),(0,0),"chest")
        M.tube([V(-.21,1.42,.2),V(-.2,1.42,.2),V(.2,1.42,.2),V(.21,1.42,.2)],[.05,.072,.072,.05],"chest",X("#d8c4a0"),X("#ecdcbc"),10); [M.tube([V(x,1.42+np.cos(a)*.077,.2+np.sin(a)*.077) for a in np.linspace(0,6.283,11)],[.01]*11,"chest",dk,dk,4) for x in(-.1,.1)]
        [M.tube([V(x*.1,1.36,.12),V(x*.12,1.44,.02),V(x*.125,1.36,-.105),V(x*.13,1.2,-.115),V(x*.15,1.1,-.02)],[.018]*5,"chest",dk,dk,5) for x in(-1,1)]
    write_glb(OUT/f"{name}.glb",M,s.bones); return name,len(np.concatenate(M.f))
def _box(M,c,h,col,bone):
    k=Mesh(["root"]); box(k,c,V(*h),col); v,n,cc,uv,_,_,f=k.arrays(); M.add(v,f,n,cc,uv,bone)
OAK=broad(7.4,2.9,11,"#4c7a3c","#93b454",lv=640,L=.86,W=.27); BIR=broad(6.8,1.9,8,"#648c42","#b2c662",("#d0c8b8","#ece6da"),420,.62,.2,.8,1.25); GIA=broad(14.5,5.2,12,"#3c6c40","#7ba04e",("#6a4e3e","#8f6d54"),760,1.3,.4,1.05)
JOBS={}
for n,mk in dict(oak=OAK,birch=BIR,giant=GIA,pine=conifer(10.5,2.6,8,"#3e6e46","#6c9a58"),snowpine=conifer(9.5,2.5,8,"#5a8c84","#88b8a8","#f8fcff"),stormpine=conifer(6.5,2.,6,"#4d7f70","#82b08c",None,"#4a3a38",1.1),mushtree=mushtree,palm=palm,cactus=cactus,deadtree=dead("#4a4038","#7a6c5c"),charred=dead("#241e1e","#4a3a36",True)).items(): JOBS[n]=mk(False); JOBS[n+"_far"]=mk(True)
def bushf(M,rng): parts=[(V(0,.5,0),.7),(V(.55,.4,.1),.5),(V(-.5,.42,-.2),.52),(V(.1,.4,.5),.45)]; s=blob(M,parts,X("#4c7a3a"),X("#88ab50"),240,.11,.12,.1); leaves(M,s,parts,260,rng,X("#4f7f3c"),X("#94b858"),.36,.12)
JOBS.update(bush=bushf,rock_a=rock([(V(0,.25,0),(1.1,.65,.8),0,0),(V(.6,.1,.4),(.5,.4,.5),.5,0)],"#7d7a76","#c4c0b6",130,0,"#8fb84e"),rock_b=rock([(V(0,.8,0),(1.2,1.5,1.0),.3,.2),(V(-.9,.3,.5),(.8,.8,.7),.9,0)],"#74706e","#bdb8b0",170,2),rock_c=rock([(V(0,2.2,0),(2.2,3.6,1.9),.2,.12),(V(1.8,1.,.7),(1.4,2.,1.3),.7,-.1),(V(-1.6,.7,-.9),(1.3,1.4,1.2),.2,0)],"#706c6c","#b6b1aa",240,4),
 reeds=tuft(12,1.5,.045,"#5a8a3a","#b4c860",.22,"leaf",.8,.12,1.4,.4,"#7a5030"),fern=tuft(11,.85,.13,"#2f7a3a","#8fcf5a",1.,"feather",.5,.35,.8,.05),grass=grassf,berrybush=berrybush,oreknob=oreknob,flowerpatch=flowerpatch,coral=coral,crystal=crystals(("#5a4ab8","#a8f0ff"),7,3.4,.55),
 campfire=campfire,workbench=workbench,pen=pen,chest=chest,planter=planter,forge=forge,totem=totem,tent=tent,altar=altar,house=house,wall=wall,stone_rough=bondstone("#8a8478","#7fd0c0","#5a5048",.5),stone_carved=bondstone("#4a6a8a","#7af0ff","#d0c8b8",.7),stone_runed=bondstone("#4a3a78","#e08aff","#e8c050",.9),stone_firstborn=bondstone("#f0ead8","#ffd84a","#ff8a4a",1.),orb=orb,pickup=pickup,tool_axe=tool("axe"),tool_pick=tool("pick"),tool_hammer=tool("hammer"),glider=glider)
HUM=[("warden","#4a2e20","#3f5a7a","#e8dfcc","#4a4038","#f0c8a4"),("warden_b","#2a2430","#6a3f4a","#e0e4d8","#3f4450","#c88f68","long"),("npc_elder","#d8d4cc","#5a6a4a","#e0d4b8","#5a4a3a","#e8bc98","long",False,"#6a7a52"),("npc_smith","#8a3a20","#5a4030","#c8b89a","#3a3a40","#d89a70","short",False),("npc_scout","#e0b860","#4a7a5a","#f0e8d8","#5a5048","#f4d0b0","short",True),("npc_healer","#3a2a40","#e0d0e0","#f4ecf0","#8a7a9a","#a87250","long",False,"#c8a8c8")]
def run(j): return human(*j) if isinstance(j,tuple) else static(j,JOBS[j])
if __name__=="__main__":
    a=sys.argv[1:]; js=[j for j in list(JOBS)+HUM if not a or (j if isinstance(j,str) else j[0]) in a]
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(run,js)])
