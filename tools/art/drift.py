"""Soft floating things: frilled jelly bells with ribbon arms and curling threads, and flower-bud eyelings."""
import zlib
import numpy as np
from sculpt import V, norm, mix, hexc
import locks

def path(pts,n):
    sp=locks.Spine(pts); return np.array([sp.at(u) for u in np.linspace(0,1,n)])

def strand(M,P,rads,flat,out,bone,c0,c1,glow=0.,flut=.5,sides=4,line=.7,ruffle=0.):
    """a tapering thread or ribbon along points P. flat: thickness / width; out: the side a ribbon shows"""
    n=len(P); T=norm(np.gradient(P,axis=0)); verts=[];nrm=[];col=[];uv=[];bw=[]
    for i in range(n):
        t=i/(n-1); o=out(P[i]) if callable(out) else out; o=norm(o-T[i]*np.dot(o,T[i])); x=np.cross(T[i],o)
        w=np.interp(t,np.linspace(0,1,len(rads)),rads)*(1+ruffle*(1 if i%2 else -1))
        for k in range(sides):
            q=2*np.pi*k/sides; d=x*np.cos(q)*w+o*np.sin(q)*w*flat; verts.append(P[i]+d); nrm.append(norm(x*np.cos(q)+o*np.sin(q)/max(flat,.3)))
            col.append(np.clip(mix(c0,c1,t)*(1.0 if np.sin(q)>-.3 else .88),0,1)); uv.append((glow*t,flut*t*t)); bw.append(bone(P[i]) if callable(bone) else bone)
    verts.append(P[-1]+T[-1]*rads[-1]); nrm.append(T[-1]); col.append(np.asarray(c1)); uv.append((glow,flut)); bw.append(bone(P[-1]) if callable(bone) else bone)
    F=[]
    for i in range(n-1):
        for k in range(sides):
            a,b=i*sides+k,i*sides+(k+1)%sides; F+=[(a,b,a+sides),(b,b+sides,a+sides)]
    for k in range(sides): F.append(((n-1)*sides+k,(n-1)*sides+(k+1)%sides,n*sides))
    locks.add(M,verts,F,nrm,col,uv,bw,line)

def curl_thread(start,out,length,curl,turns=.85,n=14):
    """hangs down from start and ends in a little curl swinging outward"""
    o=norm(V(out[0],0,out[2])); straight=length-curl*2*np.pi*turns*.6
    pts=[start,start+o*length*.10+V(0,-straight*.55,0),start+o*length*.08+V(0,-straight,0)]
    c=pts[-1]+o*curl
    for i in range(1,11):
        a=i/10*turns*2*np.pi; r=curl*(1-.4*i/10); pts.append(c-o*np.cos(a)*r+V(0,-np.sin(a)*r,0))
    return path(pts,n)

def jelly(M,s,A,b,main,belly,acc,G,grow,rng):
    F=set(b["visual"]["features"]); ident=zlib.crc32(b["id"].encode())
    w=.8+.2*b["visual"]["bulk"]; R=.45*w
    bone=locks.chain_weights([V(0,.66,0),V(0,.42,0),V(0,.2,0),V(0,-.05,0)],["tail1","tail2","tail3"])
    radial=lambda p: V(p[0],0,p[2]) if abs(p[0])+abs(p[2])>1e-3 else V(0,0,1)
    pale=mix(main,V(1,1,1),.5)
    blossom="flowers" in F
    # the frilled rim: petals on blossom jellies, soft scallops on the others
    cnt=10 if blossom else 14
    for k in range(cnt):
        a=2*np.pi*(k+.5)/cnt; o=V(np.sin(a),0,np.cos(a)); base=o*R*.86+V(0,.73,0); L=(.27 if blossom else .17)*(1 if k%2 else .84)
        lift=V(0,(.05 if blossom else -.09),0); front=max(0,-o[2])
        if front>.6: lift=V(0,-.11,0)
        locks.lock(M,(base,base+o*L*.45+lift*.1,base+o*L*.8+lift*.6,base+o*L+lift*(1.5 if blossom else 1.1)),L*(.42 if blossom else .55),V(0,1,0)+o*.3,"chest",
                   (mix(main,acc,.25) if not blossom else main,mix(main,belly,.45),mix(belly,V(1,1,1),.4) if not blossom else mix(acc,main,.3)),0,.3,"scallop",rings=5,th=.22,line=(.2,.8))
    # frilled ribbon arms from the middle of the bell
    arms=5 if b["id"] in("pyrelle","ysmirel") else 4; reach=.95 if b["id"]=="pyrelle" else .8 if "tentacles" in F else .6
    for k in range(arms):
        a=2*np.pi*k/arms+.4; pts=[]
        for i in range(7):
            t=i/6; th=a+t*.55*(1 if k%2 else -1); rr=.09+.19*np.sin(t*np.pi*.68)+.045*np.sin(t*9+k*1.7)*t
            pts.append(V(np.sin(th)*rr,.70-t*reach*(1+.06*(k%2)),np.cos(th)*rr))
        strand(M,path(pts,14),(.062*grow,.085,.055,.012),.2,radial,bone,mix(main,belly,.35),mix(acc,belly,.1),G*.5,.55,4,line=.8,ruffle=.2)
    # curling threads round the rim, each ending in a bead of light
    n=8 if arms==4 else 9
    for k in range(n):
        a=2*np.pi*(k+.5)/n+.2; o=V(np.sin(a),0,np.cos(a)); L=(.34,.55,.44,.62)[k%4]*(1.15 if b["id"] in("cindle","medupe") else 1.0)
        if o[2]<-.55: L*=.75
        P=curl_thread(o*R*.82+V(0,.70,0),o,L,.045+.012*(k%3))
        strand(M,P,(.016,.011,.008),1.0,radial,bone,mix(pale,main,.4),acc,G*.6,.7,3,line=.6)
        if k%2==0: M.ball(P[-1],V(1,1,1)*(.032 if b["id"]=="medupe" else .025),"tail3" if L>.45 else "tail2",mix(acc,V(1,1,.9),.25),.5+G*.4,6,4)
    if "mane_cloud" in F:   # a second, lacy collar where the cloud used to sit
        for k in range(18):
            a=2*np.pi*k/18; o=V(np.sin(a),0,np.cos(a)); base=o*R*.82+V(0,.78,0); L=.13*(1 if k%2 else .75)
            if o[2]<-.75: continue
            locks.lock(M,(base,base+o*L*.5+V(0,.04,0),base+o*L*.9+V(0,.03,0),base+o*L+V(0,-.03,0)),L*.5,V(0,1,0),"chest",(mix(belly,main,.2),belly,mix(belly,V(1,1,1),.6)),.1,.35,"scallop",rings=4,th=.3,line=(.2,.7))

def eyeling(M,s,A,b,main,belly,acc,G,grow,rng):
    """an eye set in a flower bud: two rows of cupped petals behind it, curling feelers below"""
    bid=b["id"]; F=set(b["visual"]["features"]); c=s.bones["neck"][0]; r=.33*b["visual"]["bulk"]**.4
    stony=bid=="vaultorn"; kind="leaf" if bid in("glubbit","miravel") else "scallop"
    deep=mix(main,hexc("#3a1840"),.35); pale=mix(mix(main,belly,.45),acc,.15); tip=mix(acc,V(1,1,1),.18)
    if bid=="oculmere": deep,pale,tip=mix(main,acc,.1),mix(acc,belly,.55),V(1,.97,1)
    rows=((8,.95,.60,.17,0.,.62),(7,1.50,.44,.15,.5,.42))
    for j,(cnt,psi,L,W,off,openness) in enumerate(rows):
        for k in range(cnt):
            a=2*np.pi*(k+off)/cnt; rad=V(np.cos(a),np.sin(a),0); d=norm(rad*np.sin(psi)+V(0,0,np.cos(psi)))
            base=c+d*r*.86; Lk=L*grow*(1.0 if (k+j)%2 else .9)*(.82 if rad[1]<-.6 else 1.0); fw=V(0,0,-1)
            p1=base+rad*Lk*openness*.55+fw*Lk*.10; p2=base+rad*Lk*openness*.82+fw*Lk*.48; p3=base+rad*Lk*openness*(1.06 if not stony else .62)+fw*Lk*.82
            cols=(deep,pale if j else mix(main,pale,.45),tip)
            locks.lock(M,(base,p1,p2,p3),W*grow*(1.1 if stony else 1.0),rad*.9+V(0,0,.25),"neck",cols,G*.45,.12,kind,rings=6,th=.34 if stony else .22,line=(.15,.9))
    T=A["tail"]; bone=locks.chain_weights(T,[f"tail{i+1}" for i in range(len(T)-1)])
    for k,(x,z,L) in enumerate(((-.16,.02,.42),(-.07,.14,.56),(.02,.04,.34),(.09,.16,.62),(.17,.03,.46))):
        st=c+V(x,-r*.80,z); o=V(x*2.2,0,z+.05)
        P=curl_thread(st,o,L*grow,.06+.01*(k%2))
        strand(M,P,(.035,.022,.012),1.0,V(0,0,1),bone,mix(main,deep,.3),acc,G*.6,.6,4,line=.8)
        M.ball(P[-1],V(1,1,1)*.028,"tail3",tip,.35+G*.4,6,4)

def whiskers(M,o,hr,bone,main,acc,G,rng):
    """curling threads under a chin or face (beasts that have a few feelers, not a whole skirt)"""
    for i,(x,L) in enumerate(((-1.1,.42),(-.55,.30),(.55,.34),(1.1,.46))):
        p=o+V(x*hr*.42,.02,abs(x)*hr*.18)
        P=curl_thread(p,V(x,0,-.2),L*max(.7,hr/.2),.05*max(.7,hr/.2))
        strand(M,P,(.03,.018,.009),1.0,V(0,0,-1),bone,main*.9,acc,G*.7,.6,4,line=.8)
        M.ball(P[-1],V(1,1,1)*.022,bone,acc,.3+G*.4,6,4)
