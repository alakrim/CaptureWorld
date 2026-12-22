"""The flame coat of the fire hounds: a solid sculpted mane, round S-curved locks, a full tail plume,
ringed horns and crisp raised flame markings."""
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification
from sculpt import V, norm, mix, smooth, Sculpt
import locks, faces
from coat import WINE

def palette(main,belly,acc):
    """deep root, orange body, golden tip, cream throat"""
    if main.mean()<.25: return (mix(main,V(.62,.16,.04),.72),V(1,.62,.16),mix(acc,V(1,1,.9),.55),mix(belly,acc,.45))
    return (mix(main,WINE,.62),mix(main,V(1,.40,.0),.55),V(1,.84,.24),mix(belly,V(1,.95,.82),.25))

def ramp(P,t):
    t=np.clip(t,0,1)[...,None]; a,b,c=P[0],P[1],P[2]
    return np.where(t<.5,a+(b-a)*(t*2),b+(c-b)*(t*2-1))

class Collar:
    def __init__(k,s,A,grow,size,open_=1.0):
        k.open=open_
        H=np.asarray(A["head"],float); hr=A["head_r"]; nk=[np.asarray(q,float) for q in A["neck"]]; bk=[np.asarray(q,float) for q in A["back"]]
        c=A["body_r"]; k.s=s; k.H=H; k.hr=hr
        P=[H+V(0,hr*.12,hr*.30),mix(nk[1],nk[0],.35)+V(0,.07,.09),nk[0]+V(0,.05,.10),bk[0]+V(0,.06,.20),mix(bk[0],bk[1],.55)+V(0,.06,0)]
        k.path=locks.Spine(P); k.u=np.array([0,.3,.55,.8,1.]); k.rad=np.array([hr*1.12,hr*1.42,c*1.08,c*.72,c*.2])*grow*size
        q=Sculpt()
        for i in range(len(P)-1): q.cone(P[i],P[i+1],k.rad[i],k.rad[i+1],"root",k=.12)
        q.ell(mix(nk[0],np.asarray(A["chest"],float),.55)+V(0,.02,.02),V(c*.82,c*1.05,c*.66)*grow*size,"root",k=.12)
        for e in(-1,1):
            q.cone(H+V(e*hr*.55,-hr*.30,hr*.20),H+V(e*hr*.92,-hr*.55,hr*.80),hr*.50*size,hr*.40*size,"root",k=.09)
        k.q=q
    def axis(k,p):
        """path parameter, angle from the top and distance from the axis"""
        sp=k.path; d=np.linalg.norm(p[:,None]-sp.q[None],axis=2); i=d.argmin(1); u=sp.L[i]/sp.L[-1]; o=p-sp.q[i]
        return u,np.arctan2(o[:,0],o[:,1]*.75-o[:,2]*-.66),d[np.arange(len(p)),i]
    def sdf(k,p):
        d=k.q.sdf(p); u,a,_=k.axis(p)
        # flutes running back and round the volume, so the shading itself reads as locks
        w=a*5.0+u*7.0+np.sin(u*9.0)*.6
        d=d-(np.abs(np.sin(w))-.6)*.034*smooth(.02,.2,u)
        # the face stays clear: a hollow in front of the cheeks and muzzle
        f=(p-(k.H+V(0,-k.hr*.02,-k.hr*1.05)))/(V(1.02,1.12,1.22)*k.hr*k.open); face=(np.linalg.norm(f,axis=1)-1)*k.hr
        return np.maximum(d,-face)
    def bake(k,tris,cell=.026):
        lo=np.min([q.bounds()[0] for q in k.q.prims],0)-cell*3; hi=np.max([q.bounds()[1] for q in k.q.prims],0)+cell*3
        n=np.ceil((hi-lo)/cell).astype(int)+1
        g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*cell for i in range(3)],indexing="ij"),-1).reshape(-1,3)
        vol=np.concatenate([k.sdf(g[i:i+40000]) for i in range(0,len(g),40000)]).reshape(n)
        v,f,_,_=marching_cubes(vol,0,spacing=(cell,)*3); v=(v+lo).astype(np.float32); f=f[:,::-1].astype(np.int64)
        v,f=fast_simplification.simplify(v,f,1-min(1,tris*1.3/len(f))); v=v.astype(float)
        keep=(k.s.sdf(v)[f]>-.035).any(1); f=f[keep]
        used=np.unique(f); re=np.zeros(len(v),int); re[used]=np.arange(len(used)); v=v[used]; f=re[f]
        e=.006; nrm=norm(np.stack([k.sdf(v+o)-k.sdf(v-o) for o in np.eye(3)*e],-1))
        fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (np.einsum("ij,ij->i",fn,nrm[f[:,0]])>0).mean()<.5: f=f[:,::-1]
        return v,f,nrm

def weights(A,path_u,cb):
    def one(u):
        if u<.16: return "head"
        if u<.3: x=(u-.16)/.14; return {"head":1-x,"neck":x}
        if u<.5: return "neck"
        if u<.68: x=(u-.5)/.18; return {"neck":1-x,cb:x}
        return cb
    return one(path_u)

def tongue(M,p0,flow,out,L,W,bone,c0,c1,c2,g,fl,sides=5,rings=6,flick=.24,side=0.,line=1.0):
    """a round S-curved flame lock: swells from the skin, sweeps back and flicks up at the tip"""
    f=norm(flow); o=norm(out-f*np.dot(out,f)); r=norm(np.cross(f,o)); up=V(0,1,0)
    P=(p0-o*W*.3, p0+f*L*.34+o*L*.14-up*L*.06+r*L*side, p0+f*L*.66-o*L*.02-up*L*.03-r*L*side, p0+f*L*.98+o*L*.08+up*L*flick)
    prof=((0,.7),(.2,1.0),(.45,.78),(.72,.34),(1,0)); xs,ys=zip(*prof); ts=np.linspace(0,1,rings)[:-1]
    verts=[];nrm=[];col=[];uv=[];bw=[];a=[]
    for t in ts:
        c,d=locks.bezier(P,t); d=norm(d); u=norm(o-d*np.dot(o,d)); x=np.cross(d,u); w=W*np.interp(t,xs,ys); base=locks.grad3((c0,c1,c2),t**1.15)
        for k in range(sides):
            q=2*np.pi*k/sides; dr=u*np.cos(q)+x*np.sin(q); verts.append(c+dr*w); nrm.append(dr); col.append(np.clip(base*(1.0 if np.cos(q)>-.3 else .86),0,1))
            uv.append((g*smooth(.25,.95,t),fl*t*t)); bw.append(bone); a.append(line*smooth(.3,.8,t))
    tip,d=locks.bezier(P,1.); verts.append(tip); nrm.append(norm(d)); col.append(np.asarray(c2)); uv.append((g,fl)); bw.append(bone); a.append(line*.7)
    F=[]; n=len(ts)
    for i in range(n-1):
        for k in range(sides):
            q,w_=i*sides+k,i*sides+(k+1)%sides; F+=[(q,w_,q+sides),(w_,w_+sides,q+sides)]
    for k in range(sides): F.append(((n-1)*sides+k,(n-1)*sides+(k+1)%sides,n*sides))
    locks.add(M,verts,F,nrm,col,uv,bw,a)

def mane(s,M,A,main,belly,acc,G,st,grow,rng,crown=True):
    P=palette(main,belly,acc); cb=A["chest_bone"]; size=(1.0,1.04,.94)[min(st,3)-1]; k=Collar(s,A,grow,size,1.14 if st>=3 else 1.0); H=k.H; hr=k.hr
    g=G*.55+.45; fl=.8
    v,f,n=k.bake(950)
    u,ang,dist=k.axis(v)
    out=smooth(.0,.17,s.sdf(v)); back=smooth(.15,.95,u)
    wave=np.abs(np.sin(ang*5.0+u*7.0+np.sin(u*9.0)*.6))
    t=-.05+out*.32+back*.22+(wave-.5)*.55+np.maximum(0,n[:,1])*.1+smooth(.3,.02,u)*.1
    col=ramp(P,t)
    # cream throat and chest: everything low and in front
    low=smooth(.1,-.12,v[:,1]-(H[1]-hr*.62)+(v[:,2]-H[2])*.62+np.abs(v[:,0])*.45+(wave-.6)*.07)*smooth(.15,-.35,n[:,2]+n[:,1]*.4-.05+np.abs(n[:,0])*.3)
    col=mix(col,np.tile(P[3],(len(v),1)),low[:,None])
    names=list(M.names); W=np.zeros((len(v),len(names)))
    for i,x in enumerate(u):
        b=weights(A,x,cb)
        for nm,w in ({b:1} if isinstance(b,str) else b).items(): W[i,names.index(nm)]+=w
    uv=np.stack([g*.55*smooth(.55,1.0,t)*(1-low),fl*.25*out],1)
    M.add(v,f,n,col,uv,w=W,line=.55)
    skin=faces.Skin(k.q,v,f); sp=k.path
    def root(u,a,depth):
        o=sp.at(u); T=sp.tan(u); side=V(1,0,0); top=norm(np.cross(T,side)); top=top if top[1]>0 else -top
        d=top*np.cos(a)+side*np.sin(a); ts=np.linspace(0,1.0,90); val=k.sdf(o+ts[:,None]*d); ins=np.where(val<0)[0]
        if len(ins)==0: return None,d,T
        return o+d*(ts[ins[-1]]-depth),d,T
    #        u    locks  arc   length  lift of the flow
    rows=((.08,6,2.15,.32,.14),(.28,7,2.30,.42,.20),(.50,7,2.35,.44,.28),(.72,6,2.00,.38,.34))
    for j,(u0,cnt,arc,lf,rise) in enumerate(rows):
        for i in range(cnt):
            a=((i+.5)/cnt*2-1)*arc+rng.uniform(-.10,.10)+(.09 if j%2 else -.09)
            L=lf*grow*size*rng.uniform(.85,1.18); W_=L*.15
            p,d,T=root(u0+rng.uniform(-.05,.05),a,W_*.75)
            if p is None: continue
            side=abs(a)/arc
            flow=norm(T*.6+V(0,rise-side*side*.55,.75)+d*.10)
            warm=np.clip(-.02+side*.12+j*.02+rng.uniform(-.08,.22),0,1)
            c0,c1=ramp(P,np.array([warm,warm+.42]))
            c2=P[2] if rng.random()<.66 else ramp(P,np.array([.5]))[0]
            if j<2 and side>.82: c0,c1,c2=mix(P[3],P[1],.55),mix(P[3],P[1],.2),P[3]
            tongue(M,p,flow,d,L,W_,weights(A,u0,cb),c0,c1,c2,g,fl,flick=.16 if j<3 else .24,side=np.sin(a)*.10+rng.uniform(-.07,.07))
    cream=(mix(P[3],P[1],.18),P[3],mix(P[3],V(1,1,1),.35))
    front=mix(np.asarray(A["neck"][0],float),np.asarray(A["chest"],float),.55)
    for ax,dy,L in((-.75,.05,.24),(0,.12,.28),(.75,.05,.24),(-.34,-.5,.27),(.34,-.5,.27),(0,-.9,.24)):
        d=norm(V(np.sin(ax),dy,-np.cos(ax))); ts=np.linspace(0,.9,90); val=k.sdf(front+ts[:,None]*d); ins=np.where(val<0)[0]
        if len(ins)==0: continue
        p=front+d*(ts[ins[-1]]-.05)
        tongue(M,p,V(np.sin(ax)*.3,-1,.14),d,L*grow*size,L*.22*grow,cb,*cream,0,.25,flick=.02,line=.7)
    if crown:
        for q in(-1,1):   # cheek fur flaring back off the jaw, and locks sweeping over the brow
            for d,L,fw,cs in((V(q*.92,-.45,.10),1.7,V(q*.45,-.22,1),cream),(V(q*.95,-.05,.30),2.1,V(q*.42,.12,1),(P[1],P[1],P[2]))):
                p=s.surf(H,norm(d)); tongue(M,p-norm(d)*.03,fw,d,hr*L*grow,hr*L*.17,"head",*cs,g if cs is not cream else 0,fl*.4,flick=.22)
        for x,L in((0,2.5),(-.42,2.0),(.42,2.0)):
            d=norm(V(x,.96,-.30)); p=s.surf(H,d)
            tongue(M,p-d*.025,V(x*.45,.25,1),d,hr*L*grow,hr*L*.14,"head",P[1],mix(P[1],P[2],.45),P[2],g,fl*.6,flick=.3,side=x*.2)

def tail(s,M,A,main,belly,acc,G,grow,rng):
    P=palette(main,belly,acc); T=[np.asarray(q,float) for q in A["tail"]]; tip=T[-1]; td=norm(T[-1]-T[-2])
    bone=locks.chain_weights(T,[f"tail{i+1}" for i in range(len(T)-1)]); g=G*.55+.45; fl=.6
    e1=tip+norm(V(0,.55,1.0)+td*.4)*.26*grow; e2=e1+norm(V(0,1.0,.25))*.30*grow
    pts=T+[e1,e2]; rads=np.array([.06,.10,.17,.235,.24,.19,.11,.0])*grow; rads[0]=A["tail_r"][0]*1.1
    sp=locks.plume(M,pts,rads,bone,(P[0],mix(P[0],P[1],.95),P[2]),g*.8,fl*.6,sides=10,rings=12,twist=1.9,groove=.13,streak=.8)
    ru=np.linspace(0,1,len(rads))
    for u,ang,lf in((.20,np.pi,.75),(.32,1.9,.9),(.38,-1.7,1.0),(.50,.3,1.0),(.58,3.0,1.15),(.66,-.9,1.15),(.72,1.4,1.2),(.82,-2.4,1.0),(.84,0.1,1.1)):
        o=sp.at(u); t=sp.tan(u); a_=norm(np.cross(t,V(1,0,0))); b_=np.cross(t,a_); r=a_*np.cos(ang)+b_*np.sin(ang)
        R=np.interp(u,ru,rads); L=.46*grow*lf
        c0,c1=ramp(P,np.array([u*.75,u*.75+.3]))
        tongue(M,o+r*R*.55,t+r*.22,r,L,L*.17,bone(o),c0,c1,P[2],g,fl,sides=6,rings=7,flick=.22,side=rng.uniform(-.06,.06))

def horns(M,s,A,p_of,hs,dark,acc,grow):
    """long ringed horns sweeping back, ending in live coal"""
    ring=mix(dark,V(.55,.2,.14),.35)
    for q in(-1,1):
        p=p_of(q*.40,.9,-.12)
        ctrl=[V(q*a,y,z) for a,y,z in((-.01,-.05,0),(.04,.10,-.03),(.10,.21,.02),(.15,.29,.13),(.18,.33,.27),(.19,.37,.41),(.17,.45,.50))]
        line=locks.Spine([p+c*hs*.82 for c in ctrl]); pts=[line.at(u) for u in np.linspace(0,1,15)]
        rad=np.interp(np.linspace(0,1,15),(0,.5,.8,1),(.050,.036,.023,.004))*hs*(1+.17*(np.arange(15)%2*2-1)*(np.linspace(0,1,15)<.72))
        M.tube(pts[:11],rad[:11],"head",dark,ring,7)
        hot=V(1,.36,.05)
        M.tube(pts[10:],rad[10:],"head",mix(ring,hot,.55),mix(hot,acc,.55),7,glow=.9)

def markings(s,M,A,m,main,belly,acc,G,grow):
    """flame tongues laid on the skin of shoulder and thigh: thin raised shapes with crisp edges"""
    v,f,w=m["v"],m["f"],m["w"]; skin=faces.Skin(s,v,f); P=palette(main,belly,acc)
    edge=mix(P[1],P[2],.35); core=mix(P[2],V(1,1,.75),.35)
    for leg,sets in(("leg0u",(((.02,-.16),(-.02,.02),(.10,.06),(.20,.19),.062),((.06,-.17),(.12,-.08),(.17,-.06),(.27,-.01),.040),((-.08,-.12),(-.11,-.04),(-.07,.02),(-.08,.11),.030))),
                    ("leg2u",(((-.07,-.17),(-.10,.0),(.03,.05),(.13,.17),.066),((-.02,-.20),(.07,-.12),(.11,-.11),(.21,-.05),.045),((-.12,-.22),(-.17,-.13),(-.14,-.08),(-.18,.0),.028)))):
        for e,side in enumerate((-1,1)):
            bn=leg if e==0 else leg.replace("0","1").replace("2","3")
            if bn not in s.bones: continue
            hp=s.bones[bn][0]; side=1 if hp[0]>0 else -1; n=V(side,0,0)
            for a,b,c,d,wd in sets:
                B=[V(hp[0],hp[1]+y*grow,hp[2]+z*grow) for z,y in(a,b,c,d)]
                verts=[];nrm=[];col=[];wt=[]; steps=9
                for i in range(steps):
                    t=i/(steps-1); p,dv=locks.bezier(B,t); dv=norm(dv); across=norm(np.cross(n,dv))
                    wid=wd*grow*np.interp(t,(0,.12,.35,.7,1),(.05,.72,1.0,.5,0))
                    for x in(-1,0,1):
                        q=skin.cast(p+across*wid*x,n,.45); gn=s.grad(q[None])[0]; verts.append(q+gn*(.012 if x==0 else .006)); nrm.append(gn)
                        col.append(core if x==0 else edge); wt.append(w[np.linalg.norm(v-q,axis=1).argmin()])
                F=[]
                for i in range(steps-1):
                    q=i*3; F+=[(q,q+1,q+3),(q+1,q+4,q+3),(q+1,q+2,q+4),(q+2,q+5,q+4)]
                verts=np.array(verts); nrm=np.array(nrm)
                M.add(verts,M._orient(verts,np.array(F),nrm),nrm,np.array(col),(G*.45,0),w=np.array(wt),line=0.0)
