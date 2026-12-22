"""What a beast wears over its skin: manes, tails, leaf ridges, ears and the face."""
import numpy as np
from sculpt import V, norm, mix, hexc
import locks
from locks import lock, swept, plume, chain_weights, Spine, hug
import faces, blaze
from coat import deep, light, DARK, WINE

def tones(kind,main,belly,acc):
    """root, middle, tip"""
    if kind=="flame" and main.mean()<.25: return (mix(acc,V(.8,.32,.06),.55),mix(acc,V(1,.92,.7),.2),mix(acc,V(1,1,.94),.75))
    if kind=="flame": return (mix(mix(main,acc,.3),WINE,.5),mix(mix(acc,main,.18),V(1,.45,.06),.16),mix(acc,V(1,.97,.5),.66))
    if kind=="leaf":
        green=acc[1]>acc[0] and acc[1]>=acc[2]
        return (acc*(.5 if green else .62),mix(acc,main,.12),mix(mix(mix(acc,main,.45),V(.86,1,.42),.5),V(.56,.75,.29),.75 if green else 0))
    if kind=="fur": return (mix(acc,main,.45)*.9,mix(acc,main,.12),mix(acc,V(1,1,1),.28))
    return (mix(acc,V(.6,.65,.85),.3),mix(acc,V(1,1,1),.45),V(1,1,1))

def jit(rng,stops,a=.07): k=rng.uniform(1-a,1+a); return tuple(np.clip(q*k,0,1) for q in stops)

def heat(rng,stops,kind,side,back):
    """bright in the throat of the mane, deep red along the spine and the far locks"""
    if kind!="flame": return jit(rng,stops)
    r,m,t=stops; k=(side-.45)*.9-back*.55+rng.uniform(-.25,.25)+.12
    if k>0: return jit(rng,(mix(r,m,k),mix(m,t,min(1,k*1.1)),mix(t,V(1,1,.72),k*.5)))
    return jit(rng,(r*(1+k*.25),mix(m,r,min(1,-k*1.4)),mix(t,m,min(1,-k*1.5))))

def frame(ax):
    up0=V(0,1,0) if abs(ax[1])<.9 else V(0,0,1); side=norm(np.cross(ax,up0)); top=norm(np.cross(side,ax))
    if top[1]+top[2]*.6<0: top,side=-top,-side
    return top,side

def lobe(M,p,d,flow,L,R,bone,cols,g,soft=.45,curl=.3):
    """one soft billow: round where it leaves the body, thinning back into a little curl"""
    d=norm(d); f=norm(flow); up=V(0,1,0)
    a=p+d*R*.15; P=(a,a+f*L*.34+d*R*.85,a+f*L*.78+d*R*.6+up*L*.02,a+f*L+d*R*.2+up*L*curl)
    ts=(0,.12,.3,.5,.72,.9); rad=(.5,.92,1.0,.88,.55,.2); n=7; verts=[];nrm=[];col=[];uv=[];a_=[]
    for t,r in zip(ts,rad):
        c,dv=locks.bezier(P,t); dv=norm(dv); u=norm(d-dv*np.dot(d,dv)); x=np.cross(dv,u)
        for k in range(n):
            q=2*np.pi*k/n; o=x*np.cos(q)+u*np.sin(q); verts.append(c+o*R*r*(1.0 if np.sin(q)>-.2 else .8))
            nn=norm(o*(1-soft)+d*soft); nrm.append(nn)
            w=np.clip(.55+.55*o[1]+t*.35,0,1); col.append(np.clip(mix(cols[0],cols[1],min(1,w*2)) if w<.5 else mix(cols[1],cols[2],w*2-1),0,1)); uv.append((g*t,.45*t*t)); a_.append(.75*(1-t*.5))
    tip,dv=locks.bezier(P,1.); verts.append(tip); nrm.append(norm(norm(dv)*.4+d)); col.append(np.asarray(cols[2])); uv.append((g,.45)); a_.append(.3)
    F=[]; m=len(ts)
    for i in range(m-1):
        for k in range(n): q,w_=i*n+k,i*n+(k+1)%n; F+=[(q,w_,q+n),(w_,w_+n,q+n)]
    for k in range(n): F.append(((m-1)*n+k,(m-1)*n+(k+1)%n,m*n))
    base,_=locks.bezier(P,0.); verts.append(base-f*R*.35); nrm.append(norm(d-f)); col.append(np.asarray(cols[1])); uv.append((0,0)); a_.append(.5)
    for k in range(n): F.append(((k+1)%n,k,m*n+1))
    verts=np.array(verts); F=np.array(F); cen=verts[F].mean(1); axis=np.array([locks.bezier(P,t)[0] for t in np.linspace(0,1,12)])
    geo=cen-axis[np.linalg.norm(cen[:,None]-axis[None],axis=2).argmin(1)]; V_=verts
    flip=np.einsum("ij,ij->i",np.cross(V_[F[:,1]]-V_[F[:,0]],V_[F[:,2]]-V_[F[:,0]]),geo).sum()<0
    locks.add(M,verts,F[:,::-1] if flip else F,nrm,col,uv,[bone]*len(verts),a_,False)

def billow(s,M,A,stops,G,grow,big,rng):
    """a mane of cloud: overlapping soft lobes streaming back from behind the head, the face left clear"""
    H=np.asarray(A["head"],float); hr=A["head_r"]; nk=[np.asarray(q,float) for q in A["neck"]]; bk=[np.asarray(q,float) for q in A["back"]]; cb=A["chest_bone"]
    path=Spine([mix(H,nk[1],.6)+V(0,0,hr*.25),nk[0],mix(bk[0],bk[1],.5)]); size=min(max(big,hr*.9),.23)
    shade=(mix(stops[0],V(.55,.5,.75),.25),stops[1],stops[2])
    for j,(u,cnt,arc,lf,rf) in enumerate(((.02,7,2.2,1.25,.42),(.28,8,2.3,1.7,.50),(.60,6,1.9,1.75,.48),(.90,3,.9,1.6,.42))):
        o=path.at(u); ax=path.tan(u); top,side=frame(-ax)
        for k in range(cnt):
            a=((k+.5)/cnt*2-1)*arc+rng.uniform(-.1,.1) if cnt>1 else 0.
            dr=norm(top*np.cos(a)+side*np.sin(a)); p=s.surf(o,dr); L=size*lf*rng.uniform(.85,1.15)*(1-.2*abs(a)/(arc+1e-9)); R=size*rf*rng.uniform(.88,1.12)
            flow=ax+V(0,.12-.5*(abs(a)/(arc+1e-9))**2,.75)+side*np.sin(a)*.25
            lobe(M,p-dr*R*.3,dr,flow,L,R,"neck" if u<.3 else cb,shade,G*.3,curl=.34+.24*((j+k)%2))

def mane(s,M,A,kind,main,belly,acc,G,st,grow,big,rng,crown):
    H=np.asarray(A["head"]); hr=A["head_r"]; nk=[np.asarray(q) for q in A["neck"]]; cb=A["chest_bone"]; bk=[np.asarray(q) for q in A["back"]]
    stops=tones(kind,main,belly,acc); g={"flame":G*.8+.14,"leaf":G*.2,"fur":G*.2,"cloud":G*.3}[kind]; fl={"flame":.85,"leaf":.22,"fur":.3,"cloud":.4}[kind]
    if kind=="cloud": return billow(s,M,A,stops,G,grow,big,rng)
    if kind=="leaf": return leafridge(s,M,A,stops,g,st,grow,big,rng)
    path=Spine([H+V(0,hr*.1,hr*.35),mix(nk[1],nk[0],.55),nk[0],mix(nk[0],bk[0],.6)])
    def bones(u): return "head" if u<.08 else "neck" if u<.55 else {"neck":max(0,1-(u-.55)*3),cb:min(1,(u-.55)*3)}
    rows=((.04,4,1.7,.95,.46),(.34,6,2.25,1.35,.36),(.64,7,2.5,1.75,.27),(.98,6,2.2,1.85,.18))
    if st>=3: rows=((.02,5,1.9,1.15,.55),(.24,6,2.3,1.5,.45),(.48,7,2.5,1.95,.36),(.72,7,2.55,2.25,.28),(1.0,6,2.2,2.2,.22))
    for j,(u,cnt,arc,lf,lift) in enumerate(rows):
        o=path.at(u); ax=-path.tan(u); top,side=frame(ax)
        for k in range(cnt):
            a=((k+.5)/cnt*2-1)*arc+rng.uniform(-.09,.09)+(.1 if j%2 else -.1)
            dr=top*np.cos(a)+side*np.sin(a); p=s.surf(o,dr); L=big*lf*rng.uniform(.86,1.14)*(1-.22*abs(a)/arc)
            flow=-ax+V(0,-.55*(abs(a)/arc)**1.5,0)+dr*.10+V(0,0,.25)
            swept(s,M,p,dr,flow,L,L*.25,bones(u),heat(rng,stops,kind if main.mean()>=.25 else "plain",abs(a)/arc,j/max(1,len(rows)-1)),lift=lift,flick=.30 if j<2 else .24,side=np.sin(a)*.10+rng.uniform(-.06,.06),glow=g,flut=fl,rings=6)
    # a tapering run of locks on down the spine
    sp=Spine(bk)
    for i,(u,lf) in enumerate(((.10,1.5),(.30,1.15),(.48,.8))[:2 if st<2 else 3]):
        o=sp.at(u); top,side=frame(-sp.tan(u)); p=s.surf(o,top); L=big*lf
        swept(s,M,p,top,sp.tan(u)+V(0,.1,.3),L,L*.19,cb if u<.4 else "root",jit(rng,stops),lift=.3,flick=.32,glow=g,flut=fl)
    # pale chest ruff hanging down the front
    cream=(mix(belly,main,.3),mix(belly,acc,.1),light(belly,.35))
    o=mix(nk[0],np.asarray(A["chest"])+V(0,0,.12),.5)
    for a,dy,lf in((-.7,.0,1.0),(0,.1,1.15),(.7,.0,1.0),(-.32,-.55,1.0),(.32,-.55,1.0)):
        d=norm(V(np.sin(a),dy,-np.cos(a))); p=s.surf(o,d); L=big*lf*.95
        swept(s,M,p,d,V(np.sin(a)*.18,-1,.12),L,L*.31,cb,jit(rng,cream,.04),lift=.3,flick=.2,glow=0,flut=.25)
    if crown:
        for q in(-1,1):   # cheek tufts
            for d,fw,lf,tip in((V(q,-.15,.05),V(q*.45,.05,1),1.35,stops),(V(q*.92,-.48,-.05),V(q*.5,-.4,1),1.15,cream),(V(q*.72,-.72,0),V(q*.3,-.8,.8),.9,cream)):
                p=s.surf(H,d); L=hr*lf*grow
                swept(s,M,p,d,fw,L,L*.22,"head",(mix(main,tip[1],.25),tip[1],tip[2]),lift=.22,flick=.34,glow=g*.6 if tip is stops else 0,flut=fl*.5)
        for x,lf in((0,1.9),(-.36,1.45),(.36,1.45)):   # forelock sweeping back between the horns
            d=norm(V(x,.95,-.38)); p=s.surf(H,d); L=hr*lf*grow
            swept(s,M,p,d,V(x*.5,.18,1),L,L*.19,"head",jit(rng,stops),lift=.34,flick=.34,side=x*.2,glow=g,flut=fl*.7)

def leaf_at(s,M,p,dr,flow,L,bone,stops,g,fl,lift=.3,flick=.1,wide=.30,side=0.,rings=6):
    swept(s,M,p,dr,flow,L,L*wide,bone,stops,lift=lift,flick=flick,side=side,glow=g,flut=fl,kind="leaf",rings=rings,th=.3,line=(0.,.08))

def leafclump(s,M,p,dr,flow,L,bone,stops,g,fl):
    """one broad leaf of a thick coat, shaded as part of the whole mass"""
    f=norm(flow); f=norm(f-dr*np.dot(f,dr)*.75)
    blaze.clump(M,p,dr,f,L,L*.33,bone,stops[0],stops[1],stops[2],g,fl,out=dr,flick=.08,th=.2,line=.55,soft=.6)

def leafridge(s,M,A,stops,g,st,grow,big,rng):
    """overlapping broad leaves from brow to rump"""
    H=np.asarray(A["head"]); hr=A["head_r"]; nk=[np.asarray(q) for q in A["neck"]]; cb=A["chest_bone"]; bk=[np.asarray(q) for q in A["back"]]
    path=Spine([H+V(0,0,hr*.1),mix(nk[1],nk[0],.6),mix(nk[0],bk[0],.55),bk[0],bk[1],bk[-1]+V(0,0,.06)])
    rows=7
    for j in range(rows):
        u=.03+.95*j/(rows-1); o=path.at(u); ax=-path.tan(u); top,side=frame(ax)
        size=np.interp(u,(0,.2,.45,.7,1),(.95,1.45,1.6,1.35,1.05))*big*1.36
        bone="head" if u<.07 else "neck" if u<.3 else cb if u<.62 else "root"
        cnt,arc=(3,1.05) if j%2 else (4,1.5)
        if u>.7: arc=arc*1.15
        for k in range(cnt):
            a=(k/(cnt-1)*2-1)*arc+rng.uniform(-.03,.03); dr=top*np.cos(a)+side*np.sin(a); p=s.surf(o,dr); L=size*(1-.18*abs(a)/arc)*rng.uniform(.95,1.06)
            flow=-ax+V(0,-.35*(abs(a)/arc),.2)+side*np.sin(a)*.15
            sh=1.0+.13*np.cos(a)-.08+rng.uniform(-.035,.035)
            leafclump(s,M,p,dr,flow,L*1.05,bone,tuple(np.clip(q*sh,0,1) for q in stops),g,.2)
    # smaller rows carrying on down over the rump to the root of the tail
    end=bk[-1]; down=Spine([end+V(0,0,.04),end+V(0,-.02,.18),end+V(0,-.10,.30)])
    for j,(u,cnt,arc,lf) in enumerate(((.15,4,1.65,.96),(.55,5,1.75,.8),(.95,4,1.6,.66))):
        o=down.at(u); ax=-down.tan(u); top,side=frame(ax)
        for k in range(cnt):
            a=(k/(cnt-1)*2-1)*arc+rng.uniform(-.08,.08); dr=top*np.cos(a)+side*np.sin(a); p=s.surf(o,dr); L=big*lf*rng.uniform(.9,1.1)
            sh=1.0+.1*np.cos(a)-.06+rng.uniform(-.03,.03)
            leafclump(s,M,p,dr,-ax+V(0,-.45,.1)+side*np.sin(a)*.1,L*1.05,"root",tuple(np.clip(q*sh,0,1) for q in stops),g,.18)
    for q in(-1,1):   # small leaves framing the cheeks
        for d,fw,lf in((V(q,-.1,.3),V(q*.4,-.2,1),1.2),(V(q*.8,-.55,.2),V(q*.3,-.6,1),1.0),(V(q*.7,.6,.35),V(q*.5,.35,1),1.35)):
            p=s.surf(H,d); leaf_at(s,M,p,d,fw,hr*lf*grow,"head",jit(rng,stops),g,.2,lift=.3,flick=.2)

def leafback(s,M,A,main,acc,G,grow,rng):
    bk=[np.asarray(q) for q in A["back"]]; nk=A["neck"]; stops=tones("leaf",main,main,acc); cb=A["chest_bone"]
    path=Spine([np.asarray(nk[0])+V(0,.03,0)]+bk); br=A["body_r"]; upright=A.get("upright")
    for j in range(6):
        u=.02+.93*j/5; o=path.at(u); ax=-path.tan(u); top,side=frame(ax)
        L=np.interp(u,(0,.3,.7,1),(.2,.3,.27,.19))*grow*max(1,br/.25)**.5
        cnt,arc=(2,.5) if j%2 else (3,.95)
        for k in range(cnt):
            a=(k/(cnt-1)*2-1)*arc; dr=top*np.cos(a)+side*np.sin(a); p=s.surf(o,dr)
            leaf_at(s,M,p,dr,-ax+side*np.sin(a)*.35,L*rng.uniform(.94,1.08),cb if u<.55 else "root",jit(rng,stops,.05),G*.2,.2,lift=.26,flick=.16,wide=.38,rings=5)

def tail(s,M,A,kind,main,belly,acc,G,grow,tb,rng):
    T=[np.asarray(q,float) for q in A["tail"]]; tip=T[-1]; td=norm(T[-1]-T[-2])
    names=[A.get("tail_bone") or f"tail{i+1}" for i in range(len(T)-1)]; bone=chain_weights(T,names)
    if kind=="leaf":
        stops=tones("leaf",main,belly,acc); tu=norm(V(0,1,0)-td*td[1]) if abs(td[1])<.95 else V(0,0,-1); ts=np.cross(td,tu)
        for a,u,lf in((0,0,1.25),(-.85,.1,1.0),(.85,.1,1.0),(-.5,-.05,.95),(.5,-.05,.95),(-1.3,.3,.7),(1.3,.3,.7)):
            base=tip-td*(.05+.1*u)+ts*a*.02; flow=norm(td+ts*a*.8+tu*(.25-.2*abs(a)))
            L=.40*grow*lf; nn=norm(tu+ts*a*.45)
            lock(M,(base,base+flow*L*.33+nn*L*.10,base+flow*L*.68+nn*L*.14,base+flow*L+nn*L*.06),L*.29,nn,names[-1],jit(rng,stops,.09),G*.2,.35,"leaf")
        return
    flame=kind=="flame"
    stops=((mix(main,acc,.12),mix(acc,V(.95,.6,.2),.3),mix(acc,V(1,1,.92),.7)) if main.mean()<.25 else (mix(mix(main,acc,.2),WINE,.55),mix(mix(acc,main,.34),V(1,.34,.04),.2),mix(acc,V(1,.97,.5),.66))) if flame else (main*.96,mix(main,belly,.3),light(belly,.35))
    g=(G*.8+.14) if flame else 0; fl=.7 if flame else .28
    back=norm(V(0,0,1)*.75+td*.5); Lx=(.46 if flame else .28)*grow
    e1=tip+norm(back+V(0,.45,0))*Lx*.55; e2=e1+norm(back*.35+V(0,1,0))*Lx*.55
    pts=T+[e1,e2]
    fat=grow*(1.0 if flame else .82)
    rads=np.array([.052,.08,.14,.195,.188,.135,.062,.0])*fat; rads[0]=A["tail_r"][0]*1.05
    sp=plume(M,pts,rads,bone,stops,g,fl,sides=8,rings=13 if flame else 10,twist=2.2 if flame else .8,groove=.16 if flame else .10,streak=.75 if flame else .25)
    tongues=((.30,2.6,.8),(.36,-.5,.85),(.46,.7,1.0),(.52,-2.3,1.0),(.62,-1.0,1.15),(.66,1.9,1.05),(.74,.2,1.0),(.80,3.1,.8)) if flame else ((.35,1.2,.85),(.42,-1.3,.9),(.55,2.9,1.0),(.62,.2,1.05),(.72,-2.2,.95),(.76,2.0,.95))
    for u,ang,lf in tongues:
        o=sp.at(u); t=sp.tan(u); e1_=norm(np.cross(t,V(1,0,0))); e2_=np.cross(t,e1_); r=e1_*np.cos(ang)+e2_*np.sin(ang)
        R=np.interp(u,np.linspace(0,1,len(rads)),rads); base=o+r*R*.55; L=(.36 if flame else .24)*grow*lf
        p1=base+norm(t+r*.9)*L*.36; p2=base+t*L*.68+r*L*.40; p3=base+t*L*1.02+r*L*.24+V(0,L*.16,0)
        c0=mix(stops[0],stops[1],min(1,u*1.3)); c1=mix(stops[1],stops[2],max(0,u-.4)*1.4)
        lock(M,(base,p1,p2,p3),L*.21,r,bone(o),(c0,c1,stops[2]),g,fl,"flame" if flame else "fur",rings=6,th=.42)

def ear(M,p,dn,fr,L,W,main,belly,acc,long):
    back=-fr; base=p-dn*L*.12
    P=(base,base+dn*L*.4+back*L*.03,base+dn*L*.75,base+dn*L*1.08+back*L*(.16 if long else .05))
    lock(M,P,W*1.08,back,"head",(main*.97,main,mix(main,WINE if main[0]>main[2] else DARK,.55)),0,.0,"leaf",rings=6,th=.42)
    inner=(mix(belly,V(.95,.55,.5),.25)*.82,mix(belly,V(.98,.66,.6),.3),mix(belly,main,.35))
    Q=tuple(base+(q-base)*.8+fr*W*.36 for q in P)
    lock(M,Q,W*.66,fr,"head",inner,0,0,"leaf",rings=6,th=.06)

def mood(b):
    t=b["ecology"]["temperament"]; young=b.get("stage",1)==1 and bool(b.get("evolution"))
    if t in("aggressive","apex"): return "calm" if young else "fierce"
    if t=="territorial": return "calm" if young or b.get("stage",1)==1 else "fierce"
    if t in("docile","gentle","shy","timid","skittish"): return "gentle"
    if t in("lazy","sleepy","placid","stoic"): return "calm"
    return "bright"

def face(b,s,M,A,m,main,belly,acc,G):
    skin=faces.Skin(s,m["v"],m["f"]); H=np.asarray(A["head"],float); hr=A["head_r"]; body=b["visual"]["body"]; F=set(b["visual"]["features"])
    young=b.get("stage",1)==1 and bool(b.get("evolution")); md=mood(b)
    shut="eyes shut" in b["visual"].get("hook","").lower()
    if shut: md="calm"
    er=A["eye_r"]; er*=1.56 if er<.055 else 1.40 if er<.075 else 1.10
    if young: er*=1.08
    hound=body=="canine" and "mane_flame" in F
    if hound: er*=.9; md="proud"
    iris=acc if np.ptp(acc)>.18 else hexc("#4a90c0")
    E=A.get("eyes_at") or [(H,d) for d in A["eyedir"]]; eyes=[]
    lidc=mix(DARK,deep(main,.9)*.45,.45)
    for o,d in E:
        d=norm(np.asarray(d,float)*(V(.92,1,1.12) if A.get("nose") else V(1,1,1)))
        p=s.surf(o,d); nn=norm(s.grad(p[None])[0]*.75+d*.65)
        if shut:   # a closed, contented lid: one dark curve with two lashes
            up=norm(V(0,1,0)-nn*nn[1]); x=np.cross(up,nn); out=1. if np.dot(x,p-H)>=0 else -1.; r=er*1.15
            faces.stroke(M,skin,[p+x*out*r*q+up*r*(.42*q*q-.22) for q in np.linspace(-1,1.05,8)],nn,r*.17,"eyes",faces.DARK,lift=.008)
            for q in(.55,.95): faces.stroke(M,skin,[p+x*out*r*(q+.3*t)+up*r*(.42*q*q-.22-.3*t) for t in np.linspace(0,1,3)],nn,r*.09,"eyes",faces.DARK,lift=.007)
            continue
        eyes.append(faces.eye(M,skin,p,nn,er if len(E)<3 else er*(1 if abs(d[0])<.5 and d[1]<.25 else .72),iris,"eyes",md,H,lidc))
    # brow shadow: fierce beasts frown, gentle ones lift
    if A.get("nose") and len(eyes)==2:
        for e in eyes:
            tilt={"fierce":.42,"proud":.34,"calm":.14}.get(md,-.06); hi={"fierce":1.02,"proud":1.05,"calm":1.2}.get(md,1.42)
            pts=[e["c"]+e["x"]*e["out"]*e["r"]*xx+e["up"]*e["r"]*e["tall"]*(hi+xx*tilt-.12*xx*xx) for xx in np.linspace(-.7,.95,6)]
            faces.stroke(M,skin,pts,e["n"],e["r"]*.11,"head",mix(deep(main,.8)*.6,DARK,.2),lift=.007)
    if A.get("nose"):
        tip=np.asarray(A["muzzle_tip"],float); nr=A["nose_r"]
        nose=mix(DARK,deep(main,.9)*.4,.25)
        M.ball(tip+V(0,nr*.06,nr*.06),V(.66,.46,.48)*nr,"head",nose*2.1,0,10,7,nose*.8)
        jaw="jaw" if "jaw" in s.bones else "head"
        for q in(-1,1):
            pts=[tip+V(0,-nr*.35,0),tip+V(0,-nr*.95,nr*.12),tip+V(q*nr*.75,-nr*1.05,nr*.75),tip+V(q*nr*1.35,-nr*.95,nr*1.7),tip+V(q*nr*1.65,-nr*.6,nr*2.5)]
            faces.stroke(M,skin,pts,norm(V(q*.8,-.15,-.75)),nr*.085,"head",nose*1.15,lift=.005)
    elif body in("blob","snail","octopus","wisp","frog","jelly","treant","cluster","moth","worm") and not A.get("maw") and "beak" not in F and "fangs" not in F and len(E)>1:
        o=np.mean([e["c"] for e in eyes],0); base=H
        if body in("snail","frog"): o=H+V(0,hr*.25,0)
        drop=er*1.35 if body not in("snail","frog") else hr*.3
        c=s.surf(base,norm(V(0,(min(o[1],H[1]+hr*.3)-drop-H[1])/hr,-1))); n=norm(s.grad(c[None])[0]+V(0,0,-.5))
        w=hr*(.55 if body=="frog" else .2)
        pts=[c+V(x*w,(x*x-.55)*w*.42,0) for x in np.linspace(-1,1,7)]
        faces.stroke(M,skin,pts,n,max(.006,hr*.035),"head",mix(DARK,deep(main,.9)*.5,.4))
    # claws
    for p,bn,ft,sty in A.get("feet",[]):
        if sty!="hoof":
            for q in(-1,0,1): M.blade(p+V(q*ft*.5,.0,ft*.42),V(q*.12,-.3,-1),V(0,1,0),ft*(.66 if hound else .5),ft*(.17 if hound else .13),bn,DARK*1.15,DARK*2.0,curl=-.32,th=.95,rings=2,shape="spike")

def spiral_shell(M,c,R,col,bone,glow=0.,turns=2.3,tilt=0.,mouth=False,nu=26,nv=13):
    """a rounded shell with a raised spiral on both sides, glassy top-to-bottom colour and two glints.
    R = (half width, half height, half length)"""
    R=np.asarray(R,float); ct,stl=np.cos(tilt),np.sin(tilt); Rm=np.array([[1,0,0],[0,ct,-stl],[0,stl,ct]])
    lite=mix(col,V(1,1,1),.55); dk=deep(col,.75)*.85
    P=[];N=[];C=[]
    for side in(1,-1):
        i0=len(P)
        for i in range(nv):
            rho=(i/(nv-1))
            for k in range(nu):
                th=2*np.pi*k/nu
                y,z=np.sin(th)*rho,np.cos(th)*rho
                # spiral coordinate: rings that tighten toward the eye of the shell
                sp=(np.log(rho+.07)*turns*1.02-th/(2*np.pi))%1.0; ridge=np.sin(sp*np.pi)**.6
                x=side*np.sqrt(max(0,1-rho*rho))*(.80+.26*ridge*min(1,rho*2.2))
                q=Rm@(V(x,y,z)*R); P.append(c+q); nn=Rm@norm(V(x,y,z)/R); N.append(nn)
                base=mix(col,lite,np.clip(y*.9+.15,0,1)*.7)
                groove=max(0,1-ridge*2.2)*min(1,rho*4)*(1 if rho<.93 else 0)
                C.append(np.clip(mix(base*(.9+.18*ridge),dk,groove*.8),0,1))
    P=np.array(P);N=np.array(N); F=[]
    for s_ in range(2):
        o=s_*nu*nv
        for i in range(nv-1):
            for k in range(nu):
                a,b=o+i*nu+k,o+i*nu+(k+1)%nu
                if i>0: F.append((a,b,a+nu))
                F.append((b,b+nu,a+nu))
    F=np.array(F); M.add(P,M._orient(P,F,N),N,np.array(C),(glow,0),bone)
    for y,z,r in((.56,-.36,.12),(.36,-.60,.06)):
        x=np.sqrt(max(0,1-y*y-z*z))
        for side in(1,-1): M.ball(c+Rm@(V(side*x*1.0,y,z)*R),V(1,1,1)*r*R[1],bone,V(1,1,1),.55,8,5)
    if mouth:
        top=c+Rm@(V(0,1.0,0)*R); up=Rm@V(0,1,0); ax=Rm@V(0,0,1); sd=Rm@V(1,0,0)
        M.tube([top+(sd*np.cos(a)+ax*np.sin(a))*R[0]*.62+up*R[1]*.04 for a in np.linspace(0,2*np.pi,17)],[R[1]*.085]*17,bone,lite,lite,6,glow=glow)

def seed_pod(M,tip,td,r,bone,main,acc,rng):
    """a tail-end seed head wrapped in leaves"""
    c=tip+td*r*.6; husk=deep(main,.5); seed=mix(acc,V(1,.95,.55),.35)
    M.ball(c,V(1,1,1)*r,bone,mix(husk,V(.9,.6,.3),.25),0,12,8,husk*.8)
    for i in range(22):
        y=1-(i+.5)/22*1.5; a=i*2.39996; q=np.sqrt(max(0,1-y*y)); d=norm(V(np.cos(a)*q,y,np.sin(a)*q))
        M.ball(c+d*r*.94,V(1,1,1)*r*.19,bone,seed,.12,6,4,deep(seed,.4))
    ref=norm(np.cross(td,V(1,0,0))); ref2=np.cross(td,ref); stops=tones("leaf",main,main,acc)
    for k in range(6):
        a=k*np.pi/3; d=ref*np.cos(a)+ref2*np.sin(a); base=c-td*r*.95+d*r*.2
        lock(M,(base,c-td*r*.6+d*r*1.15,c+td*r*.1+d*r*1.42,c+td*r*(.7 if k%2 else 1.15)+d*r*(1.25 if k%2 else 1.0)),r*.55,d,bone,jit(rng,stops),0,.15,"leaf")
