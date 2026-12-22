#!/usr/bin/env python3
"""Bakes assets/beasts/<id>.glb from the `visual` block of data/beasts/*.json. Only rebuilds what changed.
Usage: build_beasts.py [--force] [--check] [id ...]"""
import sys, json, pathlib, hashlib, zlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from sculpt import *; from bodies import BODY; import bodies2
ROOT=pathlib.Path(__file__).parents[2]; OUT=ROOT/"assets/beasts"
HORN0,HORN1=hexc("#3b2620"),hexc("#8a6a4c"); BONEC=hexc("#efe4cc"); DARK=hexc("#2a2024")

def build(b):
    vis=b["visual"]; F=set(vis["features"]); el=b["elements"][0]; G=vis["glow"]
    main,belly,acc=(hexc(vis["colors"][k]) for k in("main","belly","accent")); rng=np.random.default_rng(zlib.crc32(b["id"].encode())); st=b.get("stage",1)
    s=BODY[vis["body"]](vis["bulk"]); A=s.anchor; H=A["head"]; hr=A["head_r"]; hb=s.bones["head"][0]
    eyes_c=H+V(0,hr*.25,-hr*.6) if "eyes_at" not in A else np.mean([e[0] for e in A["eyes_at"]],0); s.bone("eyes",eyes_c,"head")
    m=s.bake(3400,.026); v,n,PW=m["v"],m["n"],m["pw"]; z=np.zeros(len(v)); pw=lambda k:PW.get(k,z)
    # ---- paint
    lo,hi=v[:,1].min(),v[:,1].max(); c=np.tile(main,(len(v),1)); up=n[:,1]
    c=c*(1+.16*np.clip(up,-1,1)[:,None]); under=smooth(.05,.75,-up)*(1-pw("sock"))*(1-pw("paw"))
    front=smooth(.35,.9,-n[:,2])*smooth(.35,.0,np.linalg.norm(v-A["chest"],axis=1)-.12); t=np.clip(np.maximum(under,front)+pw("belly"),0,1); c=mix(c,belly,t[:,None])
    mz=pw("muzzle")*smooth(.55,-.15,up); c=mix(c,belly,(mz*.95)[:,None]); c=mix(c,mix(main,DARK,.32),(pw("sock")*.6)[:,None]); c=mix(c,mix(main,DARK,.55),(pw("paw"))[:,None]*.85)
    c=mix(c,mix(main,DARK,.25)*(1+.2*up[:,None]),pw("shell")[:,None]); c=mix(c,mix(belly,V(1,1,1),.2),pw("ruff")[:,None]*.8)
    uv=np.zeros((len(v),2)); bodymask=np.clip(1-pw("paw")-pw("muzzle")-t,0,1)
    if "stripes" in F:
        q=np.sin(v[:,2]*17+np.sin(v[:,1]*7+v[:,0]*3)*1.3+abs(v[:,0])*5); a=smooth(.45,.62,q)*bodymask*smooth(.0,.5,np.abs(n[:,0])+up*.6); c=mix(c,acc,a[:,None]*.9); uv[:,0]+=a*G
    if "spots" in F:
        pts=v[rng.choice(len(v),46,replace=False)]; d=np.min(np.linalg.norm(v[:,None]-pts[None],axis=2)-rng.uniform(.018,.05,46),1); a=smooth(.012,-.008,d)*bodymask; c=mix(c,acc,a[:,None]*.9); uv[:,0]+=a*G
    if {"mane_flame","tail_flame"}&F and "stripes" not in F:   # licking flame markings on flanks
        q=np.sin(v[:,2]*9+v[:,1]*13+np.sin(v[:,1]*21+v[:,2]*5)*.9); a=smooth(.72,.9,q)*bodymask*smooth(.3,.8,np.abs(n[:,0])); c=mix(c,acc,a[:,None]*.85); uv[:,0]+=a*G*.8
    M=Mesh(s.bones); M.add(v,m["f"],n,c,uv,w=m["w"])
    sf=s.surf
    # ---- eyes, nose, claws
    er=A["eye_r"]*(1.38 if A["eye_r"]<.075 else 1.12); iris=acc if np.ptp(acc)>.12 else hexc("#4a90c0"); fierce=b["ecology"]["temperament"] in("aggressive","apex","territorial")
    E=A.get("eyes_at") or [(H,d) for d in A["eyedir"]]
    for o,d in E:
        p=sf(o,d); nn=s.grad(p[None])[0]; nn=norm(nn+norm(d)*.6); M.eye(p-nn*er*.02,nn,V(0,1,0),er,iris,"eyes","fierce" if fierce else "round")
        pass
    if A.get("nose"): M.ball(A["muzzle_tip"],V(.62,.48,.45)*A["nose_r"],"head",V(.09,.07,.09),seg=8,ring=5)
    for p,bn,ft,sty in A.get("feet",[]):
        if sty!="hoof":
            for q in(-1,0,1): M.blade(p+V(q*ft*.5,.0,ft*.35),V(q*.15,-.25,-1),V(0,1,0),ft*.6,ft*.16,bn,DARK*1.2,DARK*1.5,curl=-.3,th=.9,rings=2,shape="spike")
    # ---- helpers for placing tufts
    def ruff(line,rad,bones,cnt,layers,L,W,shape,c0,c1,glow,flut,back=.9,arc=2.6,curl=.3,jit=.16,skipfront=True):
        p0,p1=map(np.asarray,line); ax=norm(p1-p0); side=norm(np.cross(ax,V(0,1,0) if abs(ax[1])<.95 else V(0,0,1))); top=norm(np.cross(side,ax)); top=top if top[1]+top[2]*.6>0 else -top
        for j in range(layers):
            u=j/max(1,layers-1); o=mix(p0,p1,u); 
            for k in range(cnt):
                a=(k+.5*(j%2))/cnt*2*arc-arc; dr=top*np.cos(a)+side*np.sin(a); p=sf(o,dr); fall=1-.35*abs(a)/arc
                d=norm(dr*(.55+rng.uniform(-jit,jit))-ax*back+side*rng.uniform(-jit,jit)); bw={bones[1]:u,bones[0]:1-u} if bones[0]!=bones[1] else bones[0]; sc=fall*rng.uniform(.82,1.18)
                sh=rng.uniform(.9,1.1); M.blade(p-dr*.02,d,dr,L*sc,W*rng.uniform(.85,1.15),bw,np.clip(c0*sh,0,1),np.clip(c1*sh,0,1),glow,flut,curl=curl,shape=shape,rings=3 if cnt*layers>40 else 4)
    def along(pts,cnt,fn,upv=V(0,1,0)):
        pts=np.array(pts); seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        for i in range(cnt):
            u=(i+.5)/cnt; q=np.array([np.interp(u*seg[-1],seg,pts[:,k]) for k in range(3)]); e=np.array([np.interp(min(u+.02,1)*seg[-1],seg,pts[:,k])-np.interp(max(u-.02,0)*seg[-1],seg,pts[:,k]) for k in range(3)])
            ax=norm(e); uu=norm(upv-ax*np.dot(upv,ax)) if abs(np.dot(upv,ax))<.97 else V(0,0,1); fn(i,u,q,ax,uu)
    names=list(s.bones); bpos=np.array([s.bones[x][0] for x in names])
    def nearbone(p):
        i=np.argmin([q.d(np.asarray(p)[None])[0] for q in s.prims]); return s.prims[i].bone
    upv=V(0,0,1) if A.get("upright") else V(0,1,0); grow=.9+.14*st; nk=A["neck"]; cb=A["chest_bone"]; hot=mix(acc,V(1,.95,.6),.55)
    midm=mix(main,acc,.35); MN=dict(flame=(midm,hot,G*1.0+.15,1.),leaf=(acc*.72,mix(acc,V(.85,1,.5),.3),G*.25,.25),fur=(mix(acc,main,.25)*.9,mix(acc,V(1,1,1),.15),G*.3,.35),cloud=(mix(acc,V(1,1,1),.35),V(1,1,1),G*.4,.5))
    nr=max(A["neck_r"]); nlen=np.linalg.norm(np.subtract(nk[1],nk[0])); big=max(nr*1.55,.2)*grow
    line=[nk[0]-V(0,.02,-.03),nk[1]+V(0,.02,0)]
    for k,(c0,c1,g,fl) in MN.items():
        if "mane_"+k not in F: continue
        if k=="cloud":
            for i in range(26): a=rng.uniform(-2.7,2.7); u=rng.random(); o=mix(line[0],line[1],u); ax=norm(line[1]-line[0]); sd=norm(np.cross(ax,V(0,1,.01))); tp=np.cross(sd,ax); tp=tp if tp[1]+tp[2]>0 else -tp; d=tp*np.cos(a)+sd*np.sin(a); M.ball(sf(o,d),V(1,.85,1)*rng.uniform(.09,.15)*grow,"neck" if u>.5 else cb,mix(c1,c0,.1),G*.2,7,4,mix(c0,V(.6,.65,.85),.35))
        else:
            ruff(line,nr,(cb,"neck"),13 if k!="leaf" else 12,5,big*(1.25 if k!="leaf" else 1.05),big*(.24 if k!="leaf" else .33),{"flame":"flame","leaf":"leaf","fur":"flame"}[k],c0,c1,g,fl,back=1.05,arc=2.75,curl=.32 if k!="leaf" else .12)
            if hr>0 and "crest_feather" not in F:   # tufts on the crown
                for q in np.linspace(-.8,.8,5): d=V(q*.7,.8,.55); M.blade(sf(H,V(q*.8,1,.35))-norm(d)*.02,d,V(0,.6,-1),big*.8,big*.2,"head",c0,c1,g,fl,curl=.2,shape="leaf" if k=="leaf" else "flame")
    if "mane_crystal" in F:
        for i in range(15): a=np.linspace(-2.4,2.4,15)[i]; ax=norm(line[1]-line[0]); sd=norm(np.cross(ax,V(0,1,.01))); tp=np.cross(sd,ax); tp=tp if tp[1]+tp[2]>0 else -tp; d=tp*np.cos(a)+sd*np.sin(a); o=mix(line[0],line[1],.35+.3*(i%2)); M.crystal(sf(o,d),norm(d-ax*.55),big*(1.15-.25*abs(a)/2.4)*rng.uniform(.8,1.1),big*.16,"neck",acc*.8,mix(acc,V(1,1,1),.5),.25+G*.5)
    # back
    bk=A["back"]; br=A["body_r"]
    if "back_spikes" in F: along(bk,8,lambda i,u,q,ax,uu:M.blade(sf(q,uu)-uu*.03,norm(uu+ax*.45),-ax,(.17+.1*np.sin(u*3.1))*grow,.05,nearbone(sf(q,uu)),acc*.75,acc,G*.6,curl=-.12,th=1.,shape="spike"),upv)
    if "back_crystals" in F:
        def f(i,u,q,ax,uu):
            sd=np.cross(ax,uu)
            for w in((-.6,0,.6) if i%2 else(-.3,.35)): d=norm(uu+sd*w); p=sf(q,d); M.crystal(p,norm(d+ax*rng.uniform(-.1,.5)),(.2+.2*np.sin(u*3.1))*grow*rng.uniform(.7,1.15)*(1-.3*abs(w)),.05*grow,nearbone(p),acc*.75,mix(acc,V(1,1,1),.45),.2+G*.6)
        along(bk,6,f,upv)
    def cover(cnt,rows,L,W,shape,c0,c1,arc,g=0,fl=.2,curl=.1):
        def f(i,u,q,ax,uu):
            sd=np.cross(ax,uu)
            for k in range(rows): a=(k+.5*(i%2)-(rows-1)/2)/rows*arc*2; d=norm(uu*np.cos(a)+sd*np.sin(a)); p=sf(q,d); M.blade(p-d*.015,norm(ax+d*.42+sd*rng.uniform(-.12,.12)),d,L*rng.uniform(.85,1.15)*grow,W,nearbone(p),np.clip(c0*rng.uniform(.88,1.1),0,1),np.clip(c1*rng.uniform(.9,1.1),0,1),g,fl,curl=curl,shape=shape,rings=3)
        along(bk,cnt,f,upv)
    if "back_leaves" in F: cover(8,7,.24,.075,"leaf",acc*.7,mix(acc,V(.85,1,.5),.25),1.15,G*.2)
    if "back_moss" in F: cover(9,8,.11,.045,"flame",mix(acc,V(.3,.5,.15),.4)*.8,mix(acc,V(.6,.8,.3),.4),1.25,0,.1,.3)
    if "back_mushrooms" in F:
        def f(i,u,q,ax,uu):
            sd=np.cross(ax,uu); d=norm(uu+sd*(-.55,.5,.05,-.35,.6,.1)[i%6]); p=sf(q,d); r=.075*rng.uniform(.7,1.4)*grow; bn=nearbone(p); M.tube([p-d*.03,p+d*r*1.5],[r*.35,r*.28],bn,BONEC,BONEC,6); M.ball(p+d*r*1.6,V(r,r*.62,r),bn,acc,G*.5,9,5,BONEC)
        along(bk,7,f,upv)
    if "back_shell" in F or A.get("auto_shell"):
        q=np.mean(bk,0); tt=vis["body"]=="turtle"; L=np.linalg.norm(np.subtract(bk[-1],bk[0]))*.5+br*(1.05 if tt else .75); sc=acc if "back_shell" in F else mix(main,DARK,.4); bn="root" if not A.get("upright") else cb; R=(V(br*1.62,br*1.25,L) if tt else V(br*1.42,br*.95,L)) if not A.get("upright") else V(br*1.35,.42,br*.7)
        o=q+(V(0,br*(.35 if tt else .42),0) if not A.get("upright") else V(0,.02,br*.45)); M.ball(o,R,bn,sc,0,16,9,sc*.55)
        for i in range(17): a=i*2.399; r0=.12+.8*np.sqrt(i/17); yy=np.sqrt(max(0,1-r0*r0)); d=V(np.cos(a)*r0,yy,np.sin(a)*r0) if not A.get("upright") else V(np.cos(a)*r0,np.sin(a)*r0,yy); M.crystal(o+d*R*.9,norm(d/R),.085*grow,.1*(1-.3*r0),bn,sc*.8,mix(sc,V(1,1,.9),.3),G*.35,6)
    if A.get("shell_line"): 
        pts=[sf(V(0,.55,zz),V(0,1,0))+V(0,.004,0) for zz in np.linspace(-.05,.62,6)]; M.tube(pts,[.012]*6,"root",DARK,DARK,4)
    if vis["body"]=="golem":
        for i in range(26): a=i*2.399; y=.42+.62*((i*.618)%1); o=V(np.sign(np.cos(a))*(.42 if i%3 else 0),y,0); d=V(np.cos(a),rng.uniform(-.1,.7),np.sin(a)); p=sf(o,d); k=rng.uniform(.8,1.15); r=rng.uniform(.07,.12); M.crystal(p-norm(d)*r*.7,norm(d),r*1.25,r,nearbone(p),main*k*.85,main*k*1.12,0,5)
    if A.get("auto_quills"):
        for i in range(120): a=i*2.399; y=1-(i/120)*1.15; rr=np.sqrt(max(0,1-y*y)); d=V(np.cos(a)*rr,max(y,-.1),np.sin(a)*rr*1.1+.25); o=mix(bk[0],bk[-1],np.clip(d[2]*.6+.45,0,1)); p=sf(o,d); M.blade(p-norm(d)*.03,norm(norm(d)+V(0,.1,.75)),d,(.2+.05*rng.random())*grow,.034,nearbone(p),mix(main,DARK,.35),acc,G*.4,.05,curl=.05,th=.9,rings=2,shape="spike")
    if A.get("spiral"):
        c0=V(0,.62,.2); R0=.4*(1+.06*st); pts=[];rad=[]
        for u in np.linspace(0,1,34): a=u*2*np.pi*2.35-1.9; r=R0*(1-u)**1.15*.62+.02; pts.append(c0+V(.17*u-.0,np.sin(a)*r,-np.cos(a)*r)); rad.append(R0*.62*(1-u)**1.1+.03)
        for sg in(1,-1): M.tube([V(p[0]*sg,p[1],p[2]) for p in pts],rad,"root",acc*.75,mix(acc,V(1,1,1),.35),10,glow=G*.4,ridges=.07)
    if A.get("maw"):
        o=sf(H,V(0,-.05,-1)); r=hr*.62; M.ball(o+V(0,0,.05),V(r,r,.08),"head",DARK*.8,0,12,6)
        for k in range(12): a=k*np.pi/6; d=V(np.cos(a),np.sin(a),0); M.blade(o+d*r*.95+V(0,0,.0),norm(V(0,0,-1)-d*.6),d,.13,.035,"head",BONEC*.9,BONEC,0,0,curl=-.2,th=.9,rings=2,shape="spike")
    if A.get("petals"):
        for j,(cnt,L,tilt) in enumerate(((9,.34,.25),(9,.46,.8))):
            for k in range(cnt): a=2*np.pi*(k+.5*j)/cnt; d=V(np.cos(a),np.sin(a),0); p=sf(H,norm(d+V(0,0,-.1+.35*j))); M.blade(p-d*.04,norm(d+V(0,0,tilt-.55*(1-j))),V(0,0,-1),L*grow,.1*grow,"neck",main*.85 if j else mix(main,acc,.5),acc,G*.4,.15,curl=.12,th=.16,shape="leaf")
    if "orbit" in A:
        for j,(cnt,R0,bn) in enumerate(((6,.42,"orbit"),(5,.56,"orbit2"))):
            for k in range(cnt): a=2*np.pi*k/cnt+j; d=V(np.cos(a),(.35 if j else -.2)*np.sin(a*(1 if j else 2)),np.sin(a)); r=rng.uniform(.07,.13)*grow; M.crystal(A["orbit"]+d*R0*grow-V(0,r*.7,0),norm(V(rng.normal()*.3,1,rng.normal()*.3)),r*2.1,r*.62,bn,mix(main,DARK,.15),mix(acc,V(1,1,1),.25),.1+G*.6,5)
    if A.get("bark"):
        for i in range(30): a=i*2.4; y=.3+.8*((i*.618)%1); o=V(0,y,0); d=V(np.cos(a),0,np.sin(a)); p=sf(o,d); (d[2]<-.5 and .8<y<1.12) or M.blade(p-d*.015,V(0,-1,0)+d*.12,d,.2,.045,nearbone(p),main*.8,mix(main,DARK,.3),0,0,curl=.05,th=.5,rings=2,shape="feather")
    if A.get("back_fin"): along(bk,6,lambda i,u,q,ax,uu:M.blade(sf(q,uu)-uu*.02,norm(uu+V(0,.35-.6*u,0)),V(1,0,0),(.2-.05*abs(u-.4))*grow,.05,nearbone(q),main*.85,acc,G*.5,.8,curl=.0,th=.14,rings=3,shape="feather"),upv)
    # tail
    T=A["tail"]; TB=A.get("tail_bone"); tb=TB or f"tail{len(T)-1}"; tip=np.asarray(T[-1]); td=norm(np.subtract(T[-1],T[-2])); tu=norm(V(0,1,0)-td*td[1]) if abs(td[1])<.95 else V(0,0,-1); ts=np.cross(td,tu)
    def tb_at(u): return TB or f"tail{min(len(T)-1,1+int(u*(len(T)-1)))}"
    def bush(L,W,c0,c1,g,fl,shape,cnt=6,ring=5,curl=.25):
        def f(i,u,q,ax,uu):
            sd=np.cross(ax,uu); r=np.interp(u,np.linspace(0,1,len(T)),A["tail_r"])
            for k in range(ring): a=2*np.pi*(k+.5*(i%2))/ring; d=uu*np.cos(a)+sd*np.sin(a); M.blade(q+d*r*.6,norm(ax+d*(.62-.2*u)),d,L*(.65+.5*np.sin(u*2.6))*rng.uniform(.85,1.15),W,tb_at(u),c0,c1,g,fl,curl=curl,shape=shape,rings=3)
        along(T[max(0,len(T)-4):] if len(T)<6 else T[-4:],cnt,f); M.blade(tip-td*.03,td,tu,L*1.35,W*1.3,tb,c0,c1,g,fl,curl=.3,shape=shape)
    if "tail_flame" in F: bush(.3*grow,.065,midm,hot,G+.15,1.,"flame",7,6)
    if "tail_fluffy" in F: bush(.21*grow,.07,main*.95,mix(main,belly,.75),0,.3,"flame",7,6)
    if "tail_leaf" in F:
        for a in np.linspace(-1,1,7): M.blade(tip-td*.05*abs(a),norm(td+ts*a*.9+tu*(.25-.3*abs(a))),tu,.3*grow*(1-.25*abs(a)),.075,tb,acc*.7,mix(acc,V(.85,1,.5),.3),G*.2,.4,curl=.12,shape="leaf")
    if "tail_feather" in F or (A.get("tail_flat") and not {"tail_flame","tail_leaf","tail_fin","tail_whip"}&F):
        n_=7 if "tail_feather" in F else 5; LL=(.55 if "tail_feather" in F else .32)*grow
        for i,a in enumerate(np.linspace(-.55,.55,n_)): M.blade(tip-td*.12,norm(td+ts*a),tu+ts*a*.2,LL*(1-.25*abs(a)),.06,tb,main*.85,acc if i%2 or "tail_feather" in F else main,G*.4,.35,curl=.1,th=.12,shape="feather")
    if "tail_club" in F: M.ball(tip+td*.05,V(1,1,1)*.13*grow,tb,mix(main,DARK,.35),0,9,6); [M.crystal(tip+td*.05+d*.09*grow,d,.13*grow,.045,tb,acc*.8,acc,G*.5) for d in (tu,-tu,ts,-ts,norm(td+tu*.3))]
    if "tail_whip" in F: M.tube([tip-td*.05,tip+td*.18+tu*.03,tip+td*.36+tu*.1,tip+td*.5+tu*.2],[A["tail_r"][-1],.022,.016,.01],tb,main,acc,6,glow=G,flut=.3); M.blade(tip+td*.5+tu*.2,norm(td+tu),-td,.16,.055,tb,acc*.8,acc,G,.3,th=.6,shape="leaf")
    def fin(base,d,sp,L,W,bn,k=5,c0=None,c1=None,fl=.5,nrm=V(1,0,0)):
        for a in np.linspace(-1,1,k): M.blade(base,norm(d+sp*a),nrm,L*(1-.12*(1-abs(a))),W,bn,main*.85 if c0 is None else c0,acc if c1 is None else c1,G*.6,fl,curl=.06*a,th=.13,rings=3,shape="feather")
    if A.get("auto_fins") or "tail_fin" in F: fin(tip-td*.04,td,tu*.95,.34*grow,.075,tb,7)
    if A.get("auto_fins"): along(bk,6,lambda i,u,q,ax,uu:M.blade(sf(q,uu)-uu*.03,norm(uu*.8+ax*(.5+.3*u)),V(1,0,0),(.26-.1*u)*grow,.075,nearbone(q),main*.85,acc,G*.5,.4,curl=.0,th=.12,rings=3,shape="feather"))
    if A.get("auto_fins") or "fins_side" in F:
        for q in(-1,1): o=A["side"]*V(q,1,1); d=V(q*.75,-.25,.7); fin(sf(V(0,o[1],o[2]),V(q,-.1,0))-V(q*.02,0,0),norm(d),V(0,.42,-.1),.3*grow,.06,cb,4,nrm=V(0,1,.3))
    # head gear
    def hs(x,y,zc): return sf(H,V(x,y,zc))
    for q in(-1,1):
        X=V(q,1,1); dcol=(HORN0,HORN1) if el not in("lumen","frost","mind") else (mix(acc,HORN0,.4),mix(acc,V(1,1,1),.6)); hs_=hr/.18*grow
        if "horns_curved" in F: p=hs(q*.5,.9,-.05); M.tube([p+V(q*a,y,zz)*hs_ for a,y,zz in((-.01,-.03,0),(.035,.07,.0),(.06,.15,.05),(.06,.21,.13),(.035,.25,.21))],np.array([.043,.04,.033,.022,.01])*hs_,"head",*dcol,8,ridges=.25)
        if "horns_straight" in F: p=hs(q*.5,.9,-.1); M.tube([p+V(q*a,y,zz)*hs_ for a,y,zz in((-.01,-.03,0),(.03,.1,.03),(.06,.21,.06),(.085,.32,.08))],np.array([.036,.03,.02,.007])*hs_,"head",*dcol,7,ridges=.2)
        if "horns_ram" in F: p=hs(q*.75,.7,.05); M.tube([p+V(q*(.02+.05*t),.1*np.sin(t*1.5+.3)-.02,.02-.0+.13*(1-np.cos(t*1.5)))*hs_*1.15 for t in np.linspace(0,3.3,9)],np.linspace(.06,.014,9)*hs_,"head",*dcol,8,ridges=.3)
        if "antlers" in F:
            p=hs(q*.5,.9,.0); w0=hexc("#6e5138"); w1=hexc("#c9ab80"); R=lambda *P,r:M.tube([p+V(q*a,y,zz)*hs_*1.12 for a,y,zz in P],np.array(r)*hs_,"head",w0,w1,6)
            R((-.01,-.03,0),(.07,.1,.03),(.13,.22,.03),(.14,.34,-.02),(.11,.45,-.06),r=(.032,.028,.023,.017,.008)); R((.07,.1,.03),(.1,.15,-.07),(.1,.2,-.12),r=(.02,.014,.006)); R((.13,.22,.03),(.21,.29,.05),(.25,.38,.04),r=(.018,.013,.006)); R((.14,.34,-.02),(.2,.42,-.03),(.21,.48,-.04),r=(.014,.01,.005))
            if "flowers" in F: 
                for a,y,zz in((.11,.45,-.06),(.25,.38,.04),(.1,.2,-.12),(.13,.24,0)): flower(M,p+V(q*a,y,zz)*hs_*1.12,V(q*.3,.6,-.7),.05*hs_,"head",rng)
        ek=[k for k in("ears_pointed","ears_long","ears_round") if k in F] or (["ears_default"] if b["visual"]["body"] in("canine","feline","bovine","cervine","ursine","rodent") else [])
        if ek:
            L,W,d={"ears_pointed":(.19,.062,V(q*.45,1,.12)),"ears_long":(.38,.062,V(q*.5,.9,.55)),"ears_round":(.12,.085,V(q*.75,.8,.1)),"ears_default":(.15,.05,V(q*1.,.25,.25))}[ek[0]]
            p=hs(q*.85,.72,.12) if ek[0]!="ears_default" else hs(q,.42,.2); L*=hs_;W*=hs_; fr=V(q*.3,0,-1); dn=norm(d)
            if ek[0]=="ears_round": M.ball(p+dn*L*.35,V(W,W,W*.42),"head",main,0,10,6); M.ball(p+dn*L*.35+V(0,0,-W*.25),V(W*.65,W*.65,W*.3),"head",belly*.9,0,8,5)
            else: M.blade(p-dn*.03,dn,-fr,L,W,"head",main*.95,main*.7,0,0,curl=.12,th=.55,rings=4,shape="leaf"); M.blade(p-dn*.01+norm(fr)*W*.32,dn,fr,L*.78,W*.6,"head",mix(belly,main,.2)*.9,mix(belly,main,.35),0,0,curl=-.14,th=.22,rings=4,shape="leaf")
        if "tusks" in F: p=sf(A["mouth"]+V(0,-.0,.06),V(q,-.25,0)); M.tube([p,p+V(q*.05,-.02,-.05),p+V(q*.06,.04,-.12),p+V(q*.04,.11,-.15)],np.array([.026,.024,.017,.006])*1.1,"head",BONEC*.85,BONEC,6)
        if "fangs" in F: p=A["mouth"]+V(q*A["nose_r"]*.6 or q*.04,-.03,.01) if A.get("nose") else sf(H,V(q*.25,-.55,-.8)); M.blade(p,V(0,-1,-.1),V(0,0,-1),.085*hs_,.018*hs_,"head",BONEC,V(1,1,1),th=1.,curl=-.1,shape="spike",rings=3)
        if "whiskers" in F:
            for a in(-.25,.1): p=sf(A["mouth"]+V(0,.01,.03),V(q,0,0)); M.tube([p,p+V(q*.12,a*.1+.02,.02),p+V(q*.25,a*.35,.09)],[.009,.007,.003],"head",belly,acc,4,glow=G*.6,flut=.6)
        if "antennae" in F: p=hs(q*.4,.9,-.4); e=p+V(q*.17,.27,-.1)*hs_; M.tube([p,p+V(q*.04,.15,-.02)*hs_,p+V(q*.11,.24,-.05)*hs_,e],[.014,.011,.01,.01],"head",main*.6,acc,5,glow=G*.6,flut=.35); M.ball(e,.03*hs_,"head",acc,G*.8,7,5) if vis["body"]!="moth" else [M.blade(mix(p,e,u),V(q*.6,.1,.6*sg),V(0,1,0),.09,.014,"head",acc*.8,acc,G*.3,.3,rings=2) for u in(.45,.6,.75,.9) for sg in(-1,1)]
    if "horn_single" in F: p=hs(0,.75,-.72); d=norm(V(0,.8,-.6)); M.tube([p-d*.03,p+d*.12*hs_,p+d*.25*hs_,p+d*.38*hs_],np.array([.04,.03,.018,.005])*hs_,"head",mix(acc,V(.5,.4,.35),.4),mix(acc,V(1,1,1),.4),8,glow=G,ridges=.25)
    if "crest_feather" in F:
        for i,a in enumerate(np.linspace(0,1,5)): d=V(0,1-.5*a,.15+.9*a); M.blade(hs(0,1-.35*a,-.25+.9*a)-norm(d)*.02,d,V(0,.4,-1),(.24-.05*abs(a-.4))*hs_,.042*hs_,"head",acc*.8,acc,G*.6,.3,curl=-.25,th=.25,shape="feather")
    if "crest_spikes" in F:
        for i,a in enumerate(np.linspace(0,1,4)): d=V(0,1-.4*a,.3+.8*a); M.blade(hs(0,1-.3*a,-.3+.9*a)-norm(d)*.02,d,V(0,.4,-1),.17*hs_,.036*hs_,"head",acc*.7,acc,G*.6,0,curl=-.15,th=.9,shape="spike")
    if "gem_forehead" in F: p=hs(0,.55,-.85); d=norm(V(0,.5,-.9)); M.crystal(p-d*.02,d,.07*hs_,.045*hs_,"head",acc,mix(acc,V(1,1,1),.6),.8,6)
    if "beak" in F or A.get("beak"):
        o=sf(H,V(0,-.12,-1)); w=hr*.42; BK=hexc("#e8a33a") if np.linalg.norm(main-hexc("#e8a33a"))>.35 else hexc("#4a4038"); hook=.35 if vis["body"]=="raptor" else .15
        M.tube([o+V(0,.02,.05),o+V(0,.02,-.05),o+V(0,-.01,-.13),o+V(0,-.03-hook*.1,-.2)],[w,w*.75,w*.42,w*.08],"head",BK,BK*.75,7); M.tube([o+V(0,-.04,.04),o+V(0,-.05,-.05),o+V(0,-.05,-.12)],[w*.7,w*.45,w*.1],"jaw" if "jaw" in s.bones else "head",BK*.8,BK*.65,6)
    if "tentacles" in F:
        o=sf(H,V(0,-.6,-.7)) if vis["body"] not in("wisp",) else A["back"][2]
        for i in range(7): a=(i/6-.5)*2.4; p=o+V(np.sin(a)*hr*.55,0,-np.cos(a)*hr*.2+.04); M.tube([p+V(0,.02,0),p+V(np.sin(a)*.04,-.12,-.02),p+V(np.sin(a)*.09,-.24,.01),p+V(np.sin(a)*.1,-.35,-.05)],[.032,.028,.018,.008],"head" if vis["body"]!="wisp" else "tail1",main*.9,acc,6,glow=G,flut=.8)
    if "halo" in F: c0=H+V(0,hr*1.75,hr*.1); M.tube([c0+V(np.cos(a),0,np.sin(a))*hr*.85 for a in np.linspace(0,2*np.pi,19)],[.02]*19,"head",mix(acc,V(1,1,.85),.5),mix(acc,V(1,1,.85),.5),6,glow=1)
    if "flowers" in F:
        for i in range(8): q=mix(bk[0],bk[-1],rng.random()); d=V(rng.uniform(-1,1),1,rng.uniform(-.2,.2)); p=sf(q,d); flower(M,p+norm(d)*.03,d,.055,nearbone(p),rng)
    if "sparks" in F:
        for i in range(9): a=i*2.4; q=mix(bk[0],bk[-1],i/8)+V(np.cos(a),abs(np.sin(a))+.2,np.sin(a)*.4)*(br*1.45); M.crystal(q,norm(V(rng.normal(),1,rng.normal())),.05,.016,"root" if i>4 else cb,acc,mix(acc,V(1,1,1),.6),1.,4)
    # wings
    wk="feather" if "wings_feather" in F else "membrane" if "wings_membrane" in F else "insect" if "wings_insect" in F else A.get("auto_wings")
    if wk: wings(M,s,A,wk,main,belly,acc,G,grow,cb,sf)
    stage_morph(b,M,s); shape_morph(b,M,s); write_glb_checked(b["id"],M,s.bones); return len(np.concatenate(M.f))

def flower(M,p,d,r,bone,rng):
    d=norm(d); a=norm(np.cross(d,V(.2,.3,.9))); bb=np.cross(d,a); col=[V(1,.97,.93),V(1,.75,.82),V(1,.88,.5)][rng.integers(3)]
    for k in range(5): q=2*np.pi*k/5; M.blade(p,norm(a*np.cos(q)+bb*np.sin(q)+d*.35),d,r,r*.42,bone,col*.92,col,0,.1,curl=.1,th=.2,rings=2,shape="leaf")
    M.ball(p+d*r*.15,r*.28,bone,V(1,.78,.2),0,6,4)

def wings(M,s,A,kind,main,belly,acc,G,grow,cb,sf):
    o=A.get("wing_root",np.asarray(A["back"][0])+V(0,.06,.05)); sp=A.get("span",1.25)*grow**.5
    for i,q in enumerate((-1,1)):
        a=sf(o,V(q,.35,0))-V(q*.03,0,0); w0,w1=f"wing{i}",f"wing{i}b"; el=a+V(q*.36,.14,-.06)*sp; wr=a+V(q*.72,.1,-.0)*sp
        # bones were not in the skeleton: extend it
        if w0 not in s.bones: s.bone(w0,a,cb); s.bone(w1,el,w0); 
        for nme in(w0,w1):
            if nme not in M.names: M.names.append(nme); M.w=[w for w in M.w]
        if kind=="long":
            for d,L,g0 in((V(q,.12,-.22),1.0,0),(V(q,.02,.3),.88,1)): M.blade(a+V(0,0,.12*g0-.04),norm(d),V(0,1,.1),L*sp,.115*sp,w0,mix(main,V(1,1,1),.45),mix(acc,V(1,1,1),.45),max(.3,G*.6),.12,curl=.03,th=.05,rings=4,shape="feather")
            continue
        if kind=="insect":
            for (d,L,W,g0) in((V(q*1,.45,-.25),.95,.3,0),(V(q*.85,-.1,.6),.7,.26,1)):
                M.blade(a,norm(d),V(0,.35,1) if not g0 else V(0,1,.2),L*sp*.95,W*sp,w0,mix(main,acc,.35),mix(acc,V(1,1,1),.1),max(.35,G*.6),.12,curl=.05,th=.05,rings=4,shape="feather"); dn=norm(d); M.ball(a+dn*L*sp*.62+V(0,.0,.0),V(.09,.09,.09)*sp*V(1,1,.5),w0,belly,G*.5,9,5); M.ball(a+dn*L*sp*.62,V(.05,.05,.1)*sp,w0,DARK,0,8,5)
            continue
        M.tube([a,mix(a,el,.5),el],[.075,.06,.05],w0,main,main,7); M.tube([el,mix(el,wr,.5)+V(0,.01,0),wr],[.05,.04,.025],w1,main,main*.95,7)
        if kind=="feather":
            for j in range(6): u=j/5; p=mix(a,el,u); M.blade(p,norm(V(q*(.12+.3*u),-.12,1)),V(0,1,0),.46*sp*(.8+.2*u),.085*sp,w0,main*.92,mix(main,acc,.65),G*.25,.12,curl=-.04,th=.1,rings=3,shape="feather")
            for j in range(8): u=j/7; p=mix(el,wr,u); M.blade(p,norm(V(q*(.4+1.3*u*u),-.05,1-.55*u)),V(0,1,0),(.5+.24*u)*sp,.075*sp,w1,main*.88,acc,G*.35,.15,curl=.05*u,th=.1,rings=3,shape="feather")
            for j in range(10): u=j/9; p=mix(a,el,u*2) if u<.5 else mix(el,wr,u*2-1); M.blade(p+V(0,.035,-.01),norm(V(q*(.25+.4*u),.0,1)),V(0,1,0),.21*sp,.07*sp,w0 if u<.5 else w1,main*1.05,mix(main,belly,.35),0,.05,curl=-.03,th=.14,rings=3,shape="feather")
        else:
            tips=[wr+V(q*.42,.02,.12)*sp,wr+V(q*.3,-.05,.42)*sp,wr+V(q*.02,-.06,.55)*sp,el+V(q*-.02,-.08,.55)*sp,a+V(q*.08,-.06,.42)*sp]; hub=[wr,wr,wr,el,a]; bn=[w1,w1,w1,w0,w0]
            for t,h,x in zip(tips,hub,bn): M.tube([h,mix(h,t,.5)+V(0,.02,0),t],[.025,.018,.006],x,main*.9,main*.7,5)
            P=[];N=[];C=[];U=[];FF=[];W=[]
            for k in range(4):
                r=5; i0=len(P)
                for x in range(r+1):
                    for y in range(r+1):
                        u,v=x/r,y/r; p=mix(mix(hub[k],hub[k+1],v),mix(tips[k],tips[k+1],v),u*(1-.2*np.sin(np.pi*v)))-V(0,.05*np.sin(np.pi*v)*u,0); P.append(p);N.append(V(0,1,0));C.append(mix(mix(main,acc,.55),acc,u));U.append((G*.3*u,.0)); W.append((k,v))
                for x in range(r):
                    for y in range(r): c=i0+x*(r+1)+y; FF+=[(c,c+1,c+r+1),(c+1,c+r+2,c+r+1)]
            P=np.array(P);N=np.array(N);FF=np.array(FF); wt=np.zeros((len(P),len(M.names)))
            for e,(k,v) in enumerate(W): z1={0:1,1:1,2:1-v,3:0}[k]; wt[e,M.names.index(w1)]=z1; wt[e,M.names.index(w0)]=1-z1
            M.add(P+V(0,.004,0),M._orient(P,FF,N),N,C,U,w=wt); M.add(P-V(0,.004,0),M._orient(P,FF,-N),-N,np.array(C)*.85,U,w=wt)

def stage_morph(b,M,s):
    """young stages get big heads and short legs, final stages the reverse"""
    if b["stage"]==1 and not b.get("evolution"): return
    k,leg={1:(1.3,.86),2:(1.04,1.),3:(.9,1.1)}[b["stage"]]
    if b["visual"]["body"] in("frog","fish","ray","crab","golem","wisp","beetle"): k=1+(k-1)*.45
    hb=s.bones["head"][0]; HB=[M.names.index(x) for x in("head","jaw","eyes") if x in M.names]; Y=.42; sq=lambda y:np.where(y<Y,y*leg,y+Y*(leg-1))
    for i in range(len(M.v)):
        w=(M.w[i]*np.isin(M.j[i],HB)).sum(1,keepdims=True); v=M.v[i]; v=v+(hb+(v-hb)*k-v)*w; v[:,1]=sq(v[:,1]); M.v[i]=v
    for n,(p,par) in list(s.bones.items()):
        q=hb+(p-hb)*k if n in("jaw","eyes") else p.copy(); q[1]=sq(q[1]); s.bones[n]=(q,par)
def shape_morph(b,M,s):
    sh=b["visual"].get("shape",{}); g=lambda k:sh.get(k,1.)
    if all(abs(v-1)<.02 for v in sh.values()) or not sh: return
    B0={k:p.copy() for k,(p,_) in s.bones.items()}; rt=B0["root"]; hb=B0["head"]; nb=B0["neck"]; legy=min(rt[1],.62)*.8; names=M.names; kids=lambda pre:[n for n in names if n.startswith(pre)]
    HEAD={"head","jaw","eyes"}|set(kids("trunk")); neckd=hb-nb; tb=B0.get("tail1")
    def f(p,wh,wn,wt):
        q=p.copy(); up=(neckd*(g("neck")-1)); L=np.array([g("width"),1.,g("length")])
        q=np.where(True,p,p); body=1-wh; q=rt*[0,1,1]+(p-rt*[0,1,1])*(1+(L-1)*(1-wh)); 
        if tb is not None: t2=rt*[0,1,1]+(tb-rt*[0,1,1])*L; tq=t2+(p-tb)*np.array([g("width")**.5,g("tail")**.6,g("tail")]); q=q*(1-wt)+tq*wt
        hb2=rt*[0,1,1]+(hb-rt*[0,1,1])*L+up; hq=hb2+(p-hb)*g("head"); along=np.clip(((p-nb)@neckd)/(neckd@neckd+1e-9),0,1)[:,None]; q=q+up*along*wn; q=q*(1-wh)+hq*wh
        y=q[:,1]; q[:,1]=np.where(y<legy,y*g("legs"),y+legy*(g("legs")-1)); return q
    ix=lambda S:[names.index(n) for n in S if n in names]; TH,TN,TT=ix(HEAD),ix({"neck"}),ix(kids("tail"))
    for i in range(len(M.v)): w=lambda S:(M.w[i]*np.isin(M.j[i],S)).sum(1,keepdims=True); M.v[i]=f(M.v[i],w(TH),w(TN),w(TT))
    for n,(p,par) in list(s.bones.items()): o=lambda c:np.full((1,1),float(c)); s.bones[n]=(f(p[None].copy(),o(n in HEAD),o(n=="neck"),o(n.startswith("tail")))[0],par)
def write_glb_checked(i,M,bones): write_glb(OUT/f"{i}.glb",M,bones,i)
SRC=hashlib.md5(b"".join((pathlib.Path(__file__).parent/f).read_bytes() for f in("sculpt.py","bodies.py","bodies2.py","build_beasts.py"))).hexdigest()
def job(b):
    try: return b["id"],build(b),None
    except Exception as e:
        import traceback; return b["id"],0,traceback.format_exc()
if __name__=="__main__":
    args=sys.argv[1:]; force="--force" in args; ids=[a for a in args if not a.startswith("--")]; OUT.mkdir(parents=True,exist_ok=True)
    mf=OUT/"manifest.json"; man=json.loads(mf.read_text()) if mf.exists() else {}
    if ids and ids[0].endswith(".json"): B=json.loads(pathlib.Path(ids[0]).read_text()); ids=[]
    else: B=[b for f in sorted((ROOT/"data/beasts").glob("*.json")) for b in json.loads(f.read_text())]
    key=lambda b:hashlib.md5((SRC+json.dumps([b["visual"],b["elements"],b["stage"],bool(b.get("evolution")),b["ecology"]["temperament"]],sort_keys=True)).encode()).hexdigest()
    todo=[b for b in B if (not ids or b["id"] in ids) and (force or ids or man.get(b["id"])!=key(b) or not (OUT/f"{b['id']}.glb").exists())]
    if "--check" in args: print("stale:",[b["id"] for b in todo]); sys.exit(bool(todo))
    if len(B)==150:
        keep={b["id"] for b in B}
        for g in OUT.glob("*.glb"):
            if g.stem not in keep: g.unlink(); (OUT/(g.name+".import")).unlink(missing_ok=True); man.pop(g.stem,None)
    bad=0
    with ProcessPoolExecutor(4) as ex:
        for b,(i,t,e) in zip(todo,ex.map(job,todo)):
            if e: bad+=1; print(i,"FAILED\n",e)
            else: man[i]=key(b); print(f"{i}:{t}",end=" ")
    mf.write_text(json.dumps(man,indent=0,sort_keys=True)); print(f"\nbuilt {len(todo)-bad}, failed {bad}"); sys.exit(bool(bad))
