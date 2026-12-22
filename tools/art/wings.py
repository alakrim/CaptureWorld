"""Broad, readable wings: patterned lobed insect wings, layered round-tipped feathers, scalloped membranes.
Every wing rises toward its tip and leans its leading edge up, so it shows from the front as well as from above."""
import numpy as np
from sculpt import V, norm, mix, smooth
import locks

class Frame:
    """wing space: u = outward along the span, c = back along the chord, h = off the surface"""
    def __init__(f,a,q,dihedral,lean):
        f.a=np.asarray(a,float); f.x=norm(V(q,dihedral,0)); back=V(0,-np.sin(lean),np.cos(lean)); f.z=norm(back-f.x*np.dot(back,f.x)); f.n=norm(np.cross(f.z,f.x)*q)
        if f.n[1]<0: f.n=-f.n
    def __call__(f,u,c,h=0.): return f.a+f.x*u+f.z*c+f.n*h

def fan(M,fr,hub,edge,rings,colour,weight,glow,thick=.006,line=.7):
    """a two-sided surface from a hub out to an outline: edge = [(u,c)], colour(t,i/n)"""
    n=len(edge); P=[];C=[];U=[];W=[]
    for t in rings:
        for i,(u,c) in enumerate(edge):
            uu=hub[0]+(u-hub[0])*t; cc=hub[1]+(c-hub[1])*t; P.append((uu,cc,.035*np.sin(np.pi*t)*(1-.5*i/n))); C.append(colour(t,i/(n-1),i)); U.append((glow*t,.12*t*t)); W.append(weight(uu))
    F=[]
    for r in range(len(rings)-1):
        for i in range(n-1):
            a,b=r*n+i,r*n+i+1; F+=[(a,b,a+n),(b,b+n,a+n)]
    F=np.array(F); w=np.zeros((len(P),len(M.names)))
    for k,d in enumerate(W):
        for nm,x in d.items(): w[k,M.names.index(nm)]+=x
    for side,shade in((1,1.0),(-1,.82)):
        Q=np.array([fr(u,c,h+side*thick) for u,c,h in P]); N=np.tile(fr.n*side,(len(Q),1))
        M.add(Q,M._orient(Q,F,N),N,np.clip(np.array(C)*shade,0,1),U,w=w,line=line)

def closed(pts,n):
    sp=locks.catmull([V(u,c,0) for u,c in pts],10); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(sp,axis=0),axis=1))]
    return [(np.interp(x,L,sp[:,0]),np.interp(x,L,sp[:,1])) for x in np.linspace(0,L[-1],n)]

def spot(M,fr,u,c,r,cols,bone,glow):
    for side in(1,-1):
        for j,(q,col) in enumerate(zip((1.0,.68,.36),cols)):
            ang=np.linspace(0,2*np.pi,11)[:-1]; h=side*(.040+.004*j)
            P=np.array([fr(u,c,h)]+[fr(u+np.cos(a)*r*q,c+np.sin(a)*r*q,h) for a in ang]); N=np.tile(fr.n*side,(11,1))
            F=np.array([(0,1+k,1+(k+1)%10) for k in range(10)]); M.add(P,M._orient(P,F,N),N,col,(glow if j==2 else 0,0),bone,line=0.)

def insect(M,a,q,i,main,belly,acc,G,sp,dragon):
    w0=f"wing{i}"; dark=mix(main,V(.06,.03,.1),.6); W=lambda u:{w0:1.0}
    if dragon:
        for k,(lean,back,L) in enumerate(((1.05,-.04,1.08),(.55,.16,.9))):
            fr=Frame(a+V(0,.02*(1-k),back),q,.48-.34*k,lean); L*=sp
            edge=closed([(.04,0),(.3*L,-.11*sp),(.75*L,-.145*sp),(L,-.07*sp),(.98*L,.06*sp),(.7*L,.14*sp),(.3*L,.10*sp),(.04,.02)],22)
            pale=mix(acc,V(1,1,1),.55)
            fan(M,fr,(.35*L,0),edge,(0,.55,.82,1.0),lambda t,s_,j,pale=pale: mix(main,acc,.5) if t<.3 else pale if t<.9 else mix(acc,dark,.4),W,max(.35,G*.6),.004,.4)
            M.tube([fr(.02,-.01,.012),fr(.4*L,-.105*sp,.014),fr(.8*L,-.135*sp,.012),fr(L,-.06*sp,.01)],[.016,.012,.009,.005],w0,dark,dark,4)
            M.tube([fr(.05,0,.012),fr(.55*L,-.01,.04),fr(.93*L,0,.012)],[.008,.006,.003],w0,dark,mix(acc,dark,.3),3)
            spot(M,fr,.84*L,-.045*sp,.055*sp,(dark,acc,mix(acc,V(1,1,1),.6)),w0,.5)
        return
    mid=mix(main,acc,.4); band=mix(acc,belly,.35); rim=mix(main,V(.05,.02,.08),.45)
    def col(t,s_,j):
        c=mix(dark,mid,smooth(.1,.55,t)); c=mix(c,band,smooth(.6,.74,t))
        if t>.9: c=rim if j%3 else mix(band,V(1,1,1),.4)   # a beaded rim
        return c
    for k,(lean,back,pts,hub,eye) in enumerate((
        (.95,-.04,[(.03,-.02),(.22,-.27),(.62,-.45),(.98,-.42),(1.06,-.20),(.90,.0),(.62,.10),(.30,.11),(.04,.03)],(.32,-.08),(.70,-.21,.135)),
        (.55,.08,[(.03,.0),(.36,.03),(.68,.19),(.72,.44),(.52,.66),(.30,.60),(.24,.76),(.12,.40),(.02,.08)],(.24,.20),(.43,.33,.095)))):
        fr=Frame(a+V(0,.015*(1-k),back),q,.34-.3*k,lean); S=sp*.92
        edge=closed([(u*S,c*S) for u,c in pts],26)
        fan(M,fr,(hub[0]*S,hub[1]*S),edge,(0,.36,.62,.76,.9,1.0),col,W,G*.35,.008)
        spot(M,fr,eye[0]*S,eye[1]*S,eye[2]*S,(rim,mix(acc,V(1,.85,.4),.25),mix(acc,V(1,1,1),.65)),w0,max(.45,G))
        for u,c in pts[2:5]: M.tube([fr(.02,0,.02),fr(u*S*.45,c*S*.45,.05),fr(u*S*.72,c*S*.72,.04)],[.013,.009,.003],w0,dark,mid,3)

def arm_points(a,q,sp):
    return a+V(q*.34,.22,-.08)*sp, a+V(q*.70,.36,-.02)*sp

def feathered(M,a,q,i,main,belly,acc,G,sp,small):
    w0,w1=f"wing{i}",f"wing{i}b"; el,wr=arm_points(a,q,sp); up=norm(V(0,.55,-.83))
    M.tube([a,mix(a,el,.5),el],[.085,.066,.052],w0,main,main,6); M.tube([el,mix(el,wr,.5)+V(0,.015,0),wr],[.052,.043,.026],w1,main,mix(main,belly,.3),6)
    def quill(p,d,L,W,bone,c0,c1,c2,lift=0.,g=0.):
        d=norm(d); p=p+up*lift
        locks.lock(M,(p,p+d*L*.34+up*L*.03,p+d*L*.68+up*L*.03,p+d*L),W,up,bone,(c0,c1,c2),g,.1,"feather",rings=4 if small else 5,th=.2,line=(0.,.8))
    tipc=mix(acc,V(1,1,1),.18)
    for j in range(6):   # secondaries along the inner arm
        u=j/5; quill(mix(a,el,.15+.85*u),V(q*(.05+.32*u),-.62,.78),(.42+.08*u)*sp,.085*sp,w0,main*.86,mix(main,acc,.35),mix(acc,main,.15))
    for j in range(7):   # primaries fanning out from the hand
        u=j/6; quill(mix(el,wr,min(1,u*1.15)),V(q*(.3+1.6*u*u),-.5+.6*u*u,.8-.55*u),(.50+.26*u)*sp,.078*sp,w1,main*.84,mix(main,acc,.55),tipc,.006*(j%2),G*.35)
    for j in range(8):   # the covert row, lighter, lying over the roots
        u=j/7; p=mix(a,el,u*2) if u<.5 else mix(el,wr,u*2-1)
        quill(p,V(q*(.12+.6*u),-.55,.8),(.25+.02*np.sin(u*3))*sp,.078*sp,w0 if u<.5 else w1,main*1.02,mix(main,belly,.3),mix(belly,V(1,1,1),.25),.03)
    for j in range(3): quill(wr,V(q*(1+j*.2),.35-.3*j,-.05+.25*j),.2*sp,.04*sp,w1,main,mix(main,acc,.5),tipc,.02)

def membrane(M,a,q,i,main,belly,acc,G,sp):
    w0,w1=f"wing{i}",f"wing{i}b"; el,wr=arm_points(a,q,sp); dark=mix(main,V(.08,.04,.1),.35)
    M.tube([a,mix(a,el,.5),el],[.075,.055,.045],w0,main,main,6); M.tube([el,mix(el,wr,.5),wr],[.045,.036,.028],w1,main,main,6)
    M.tube([wr,wr+V(q*.04,.11,-.09)*sp,wr+V(q*.06,.13,-.15)*sp],[.028,.015,.003],w1,belly,V(1,.95,.88),5)
    tips=[wr+V(q*.52,.06,.08)*sp,wr+V(q*.36,-.24,.40)*sp,wr+V(q*.04,-.40,.50)*sp,el+V(q*-.02,-.46,.40)*sp,a+V(q*.05,-.42,.22)*sp]; hub=[wr,wr,wr,el,a]; bn=[w1,w1,w1,w0,w0]
    for k,(t,h,x) in enumerate(zip(tips,hub,bn)):
        if k<3: M.tube([h,mix(h,t,.5)+V(0,.05,-.02)*sp,t],[.026,.018,.005],x,main,dark,5)
    inner=mix(mix(main,acc,.5),belly,.15); U_=4; V_=5
    for k in range(4):
        P=[];C=[];U=[];W=[]
        for x in range(U_+1):
            u=x/U_
            for y in range(V_+1):
                v=y/V_; edge=mix(tips[k],tips[k+1],v); mh=mix(hub[k],hub[k+1],v); edge=mix(edge,mh,.30*np.sin(np.pi*v))   # deep scallops
                p=mix(mh,edge,u)+V(0,0,-.05*sp*np.sin(np.pi*v)*u*(1-u)*4)
                P.append(p); C.append(dark if x==U_ else mix(inner,main,smooth(.15,.9,u))*(1.0 if y not in(0,V_) else .9)); U.append((G*.3*np.sin(np.pi*v)*u,.0)); z={0:1,1:1,2:1-v,3:0}[k]; W.append((z,1-z))
        F=[]
        for x in range(U_):
            for y in range(V_): c=x*(V_+1)+y; F+=[(c,c+1,c+V_+1),(c+1,c+V_+2,c+V_+1)]
        P=np.array(P); F=np.array(F); w=np.zeros((len(P),len(M.names)))
        for e,(z1,z0) in enumerate(W): w[e,M.names.index(w1)]=z1; w[e,M.names.index(w0)]=z0
        nn=norm(np.cross(tips[k]-hub[k],tips[k+1]-hub[k])); nn=nn if nn[1]+nn[2]*-.5>0 else -nn
        for side,sh in((1,1.0),(-1,.8)):
            Q=P+nn*.005*side; N=np.tile(nn*side,(len(Q),1)); M.add(Q,M._orient(Q,F,N),N,np.clip(np.array(C)*sh,0,1),U,w=w,line=.6)

def build(M,s,A,b,kind,main,belly,acc,G,grow,cb,sf):
    o=A.get("wing_root",np.asarray(A["back"][0])+V(0,.06,.05)); sp=A.get("span",1.25)*grow**.5
    for i,q in enumerate((-1,1)):
        a=sf(o,V(q,.35,0))-V(q*.03,0,0); w0,w1=f"wing{i}",f"wing{i}b"
        if w0 not in s.bones: s.bone(w0,a,cb); s.bone(w1,arm_points(a,q,sp)[0],w0)
        for nm in(w0,w1):
            if nm not in M.names: M.names.append(nm)
        if kind=="long":
            for d,L,g0 in((V(q,.3,-.22),1.0,0),(V(q,.12,.3),.88,1)):
                p=a+V(0,0,.12*g0-.04); d=norm(d); up=norm(V(0,.6,-.8)); L*=sp
                locks.lock(M,(p,p+d*L*.33+up*.04,p+d*L*.68+up*.05,p+d*L),.13*sp,up,w0,(mix(main,V(1,1,1),.35),mix(acc,V(1,1,1),.35),mix(acc,V(1,1,1),.75)),max(.3,G*.6),.12,"feather",rings=7,th=.14,line=(0.,.7))
        elif kind=="insect": insect(M,a,q,i,main,belly,acc,G,sp,b["visual"]["body"]=="dragonfly")
        elif kind=="feather": feathered(M,a,q,i,main,belly,acc,G,sp,b["visual"]["size"]<.7)
        else: membrane(M,a,q,i,main,belly,acc,G,sp)
