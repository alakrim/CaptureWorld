"""Beasts rebuilt one by one with the methods of hero.py: one clear idea each, locks, plates and leaves that follow
the body, a face with an expression, three colours and an accent. Joint names and places come from hand_rigs.json
(the joints of the plan each beast used before), so the animation code drives them unchanged."""
import json, pathlib, zlib, numpy as np
from sculpt import V, norm, mix, smooth, hexc, Sculpt, Mesh
import eyes, faces, locks, paint
from hero import add, closed, leaf, tuft, ear, shape, bake, weigh, grad, _one

RIGS=json.loads((pathlib.Path(__file__).parent/"hand_rigs.json").read_text())
INK=V(.16,.08,.10); WHITE=V(1,1,1)

def rig(i):
    s=Sculpt()
    for n,p,par in RIGS[i]: s.bone(n,V(*p),par)
    return s,{n:V(*p) for n,p,_ in RIGS[i]}

def tube(s,pts,rads,bones,part="body",k=.05):
    for i in range(len(pts)-1): s.cone(V(*pts[i]),V(*pts[i+1]),rads[i],rads[i+1],bones[i] if isinstance(bones,list) else bones,part,k)

def cmap(m,base):
    return np.tile(base,(len(m["v"]),1))
def paint_on(c,t,col): return mix(c,np.tile(col,(len(c),1)),np.clip(t,0,1)[:,None])
def part(m,name): return smooth(.3,.7,m["pw"].get(name,np.zeros(len(m["v"]))))

def face(M,s,skin,H,r,iris,mood,aim=(.6,.15,-.8),lidc=None):
    """two painted eyes; the blink bone moves to sit between them"""
    pts=[]
    for q in(-1,1):
        d=norm(V(q*aim[0],aim[1],aim[2])); p=s.surf(H,d); nn=norm(s.grad(p[None])[0]*.6+d*.4); pts.append(p)
        faces.eye(M,skin,p,nn,r,iris,"eyes",mood,H,lidc)
    s.bones["eyes"]=(np.mean(pts,0),"head"); return pts

def brow(M,skin,p,r,col,tilt,H,lift=1.35):
    """a short eyebrow stroke over an eye: tilt>0 frowns, <0 looks worried"""
    if eyes.now(): return      # eyes.py gives a beast its lids; a brow only where the beast has one
    d=norm(p-H); up=norm(V(0,1,0)-d*d[1]); x=np.cross(up,d); x=x if x[0]*p[0]>0 else -x
    faces.stroke(M,skin,[p+x*r*t+up*r*(lift+t*tilt-.14*t*t) for t in np.linspace(-.75,.85,6)],d,r*.14,"head",col,lift=.01)

def chain(M,joints,names):
    f=locks.chain_weights(joints,names)
    def w(p):
        d=f(p); out=np.zeros(len(M.names))
        for k,x in ({d:1} if isinstance(d,str) else d).items(): out[M.names.index(k)]+=x
        return out
    return w

def pipe(M,pts,rads,wf,cols,sides=6,glow=0.,flut=0.,line=.8,rings=None):
    """a smooth tube along a spline with its own skin weights per ring"""
    sp=locks.Spine([V(*p) for p in pts]); n=rings or len(pts)*3; U=np.linspace(0,1,n); R=np.interp(U,np.linspace(0,1,len(rads)),rads)
    P=[];N=[];C=[];W=[];ref=V(1,0,0)
    # a tube that turns through the reference axis would twist into a pinched star there: then carry the frame along instead
    flips=len({bool(abs(sp.tan(u)[0])<.9) for u in U})>1; last=None
    for i,u in enumerate(U):
        t=sp.tan(u); a=norm(np.cross(t,ref if abs(t[0])<.9 else V(0,0,1)))
        if flips and last is not None: a=norm(last-t*np.dot(last,t))
        last=a; b=np.cross(t,a); o=sp.at(u)
        for k in range(sides):
            q=2*np.pi*k/sides; dr=a*np.cos(q)+b*np.sin(q); P.append(o+dr*R[i]); N.append(dr); C.append(grad(cols,u)); W.append(wf(o))
    F=[]
    for i in range(n-1):
        for k in range(sides): q,r=i*sides+k,i*sides+(k+1)%sides; F+=[(q,r,q+sides),(r,r+sides,q+sides)]
    end=sp.at(1.)+sp.tan(1.)*R[-1]; P.append(end); N.append(sp.tan(1.)); C.append(cols[-1]); W.append(wf(end))
    for k in range(sides): F.append(((n-1)*sides+k,(n-1)*sides+(k+1)%sides,n*sides))
    P.append(sp.at(0.)); N.append(-sp.tan(0.)); C.append(cols[0]); W.append(wf(sp.at(0.)))
    for k in range(sides): F.append((n*sides+1,(k+1)%sides,k))
    closed(M,P,F,N,C,np.array(W),glow,flut,line)

def lump(M,c,R,axis,col,w,rng,seg=9,ring=6,rough=.10,line=.8,glow=0.):
    """a rounded, slightly uneven stone or berry with a lighter crown"""
    up=norm(axis); a=norm(np.cross(up,V(.3,.2,.9))); b=np.cross(up,a); P=[];N=[];C=[];jit=1+rng.uniform(-rough,rough,(ring+1,seg))
    for i in range(ring+1):
        th=np.pi*i/ring
        for k in range(seg):
            ph=2*np.pi*k/seg; o=a*np.sin(th)*np.cos(ph)*R[0]+up*np.cos(th)*R[1]+b*np.sin(th)*np.sin(ph)*R[2]
            j=jit[i,k] if 0<i<ring else 1.; P.append(c+o*j); N.append(norm(a*np.sin(th)*np.cos(ph)/R[0]+up*np.cos(th)/R[1]+b*np.sin(th)*np.sin(ph)/R[2]))
            t=i/ring; C.append(mix(mix(col,WHITE,.28*max(0,1-t*2.2)),col*.70,max(0,t-.45)*1.4))
    F=[]
    for i in range(ring):
        for k in range(seg): q,r=i*seg+k,i*seg+(k+1)%seg; F+=[(q,r,q+seg),(r,r+seg,q+seg)]
    closed(M,P,F,N,C,w,glow,0.,line)

def puff(M,c,r,w,col,flut=.12,glow=.5,seg=8,rn=6):
    """one soft round cloud: no outline, pale and nearly unlit, a shade cooler underneath"""
    P=[];N=[];C=[]
    for i in range(rn+1):
        th=np.pi*i/rn
        for k in range(seg):
            ph=2*np.pi*k/seg; o=V(np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)); P.append(c+o*r*V(1,.86,1)); N.append(o); C.append(mix(col,col*V(.86,.88,.95),smooth(0.,1.,-o[1])))
    F=[]
    for i in range(rn):
        for k in range(seg): q,q2=i*seg+k,i*seg+(k+1)%seg; F+=[(q,q2,q+seg),(q2,q2+seg,q+seg)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,np.array(C),np.tile((glow,flut),(len(P),1)),w=np.tile(w,(len(P),1)),line=0.)

def clump(M,c,R,w,col,phase=0.,flut=.12,glow=.5,sats=3):
    """one bank of cloud: a big puff with smaller ones sunk half into it, so it never reads as beads on a string"""
    puff(M,c,R,w,col,flut,glow)
    for i,(k,dy) in enumerate(((.74,-.10),(.54,.45),(.40,-.30))[:sats]):
        a=phase+i*2.25; d=norm(V(np.cos(a),dy,np.sin(a)*.8)); puff(M,c+d*R*(.55+.45*k),R*k,w,col,flut,glow,6,4)

def smoke(M,o,h,R,w,col,drift=(.10,0,.06),sizes=(1.0,.66,.34),phase=0.):
    """two or three clouds rising off one spot, each smaller and further gone than the last. Call it after finish()"""
    o=V(*o); d=V(*drift); n=len(sizes)
    for i,k in enumerate(sizes):
        t=i/max(1,n-1); c=o+V(0,R*.6+t*h*R*7.0,0)+d*(t*t*2.0)+V(np.sin(i*2.6+phase),0,np.cos(i*2.6+phase))*R*.7*t
        clump(M,c,R*k,w,mix(col,hexc("#cfe0f0"),t*.5),phase+i*1.9,.06+.2*t,sats=max(1,2-i))

def sheet(M,grid,cols,w,thick,glow=0.,flut=0.,line=.8,under=None):
    """a membrane from a grid of points (rows x cols x 3): a top and an underside, with its own weights per point"""
    g=np.asarray(grid,float); nr,nc=g.shape[:2]; du=np.gradient(g,axis=0); dv=np.gradient(g,axis=1); n=norm(np.cross(du,dv))
    if n[...,1].sum()+n[...,2].sum()<0: n=-n
    F=[]
    for i in range(nr-1):
        for k in range(nc-1): q=i*nc+k; F+=[(q,q+1,q+nc),(q+1,q+nc+1,q+nc)]
    th=np.broadcast_to(np.asarray(thick,float),(nr,nc))
    fl=np.broadcast_to(np.asarray(flut,float),(nr,nc)).ravel()
    for side,colr in((1,cols),(-1,cols if under is None else under)):
        P=(g+n*th[...,None]*side*.5).reshape(-1,3); N=(n*side).reshape(-1,3)
        add(M,P,F,N,np.asarray(colr,float).reshape(-1,3),w.reshape(nr*nc,-1),glow,fl,line,geo=N)

def finish(M,s,low=.4,strength=.45,stroke=.35):
    for i,v in enumerate(M.v): M.a[i]=M.a[i]*np.clip(np.sort(np.ptp(v,axis=0))[1]/.14,.35,1.)
    paint.light(M,strength=strength,reach=.2,low_shade=low); M.stroke_k=stroke

def cols_of(b): return [hexc(b["visual"]["colors"][k]) for k in("main","belly","accent")]

# ------------------------------------------------------------------ veyla: a veiled ray that shows calm water
def veyla(b,s,J,M,rng):
    main,belly,acc=cols_of(b); silt=mix(main,hexc("#d9a45c"),.5); deep=mix(silt,hexc("#5a3560"),.55); vio=mix(acc,hexc("#9b4dff"),.3)
    GEM=V(0,.66,-.30)
    def rings(x,z):
        d=np.sqrt(x*x+((z-GEM[2])*.92)**2)
        return smooth(.55,.9,np.sin(d*13.5-1.2))*smooth(.17,.26,d)*smooth(1.25,.9,d), d
    def dorsal(x,z):
        x=np.asarray(x,float); z=np.asarray(z,float); r,d=rings(x,z)
        c=mix(np.tile(silt,x.shape+(1,)),np.tile(deep,x.shape+(1,)),smooth(.55,1.35,d)[...,None])
        return mix(c,np.tile(vio,x.shape+(1,)),r[...,None])
    s.ell(V(0,.45,-.04),V(.40,.14,.50),"root","body",.12); s.ell(V(0,.45,-.26),V(.36,.14,.28),"chest","body",.12)
    s.ell(V(0,.50,-.44),V(.27,.14,.20),"head","body",.09); s.ell(V(0,.58,-.30),V(.15,.10,.17),"head","body",.09)
    for q in(-1,1): s.ell(V(q*.165,.565,-.47),V(.095,.085,.095),"head","body",.04)
    tube(s,[J["tail1"],(0,.46,.66)],[.11,.055],"tail1",k=.1)
    def colour(v,n,m):
        c=dorsal(v[:,0],v[:,2]); up=n[:,1]
        return paint_on(c,smooth(.05,-.35,up),mix(belly,WHITE,.2))
    m=bake(M,s,2000,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    # the wings: one sweeping disc with lifted tips and a scalloped hem
    U=np.linspace(0,1,13); V_=np.linspace(0,1,9)
    for q in(-1,1):
        g=np.zeros((13,9,3)); C=np.zeros((13,9,3)); Cu=np.zeros((13,9,3)); W=np.zeros((13,9,len(M.names))); th=np.zeros((13,9)); fl=np.zeros((13,9))
        for i,u in enumerate(U):
            x=.14+1.52*u; lead=np.interp(u,(0,.3,.62,.86,1),(-.56,-.48,-.22,.08,.34)); trail=np.interp(u,(0,.25,.5,.75,.92,1),(.78,.70,.52,.42,.41,.36))
            for k,v_ in enumerate(V_):
                sc=.075*abs(np.sin(u*np.pi*4.5))*smooth(.6,1.,v_)*(1-u*.6)
                z=lead+(trail-lead)*v_+sc; y=.45+.38*u**2.2+.05*np.sin(np.pi*v_)*(1-u)-.03*v_*v_
                g[i,k]=(q*x,y,z); hem=smooth(.78,1.,v_)
                C[i,k]=mix(dorsal(q*x,z),mix(belly,vio,.25),hem*.85); Cu[i,k]=mix(belly,WHITE,.15) if v_<.8 else mix(belly,vio,.45)
                if i==12: C[i,k]=vio
                th[i,k]=.22*(1-u)**1.6*np.sin(np.pi*np.clip(v_*.9+.05,0,1))+.006; fl[i,k]=.55*hem*smooth(.2,1,u)
                a=smooth(.04,.34,u); bb=smooth(.42,.66,u)
                for nm,wt in(("chest",1-a),(f"wing{0 if q<0 else 1}",a*(1-bb)),(f"wing{0 if q<0 else 1}b",a*bb)): W[i,k,M.names.index(nm)]+=wt
        C[:,-1]=C[:,-2]=mix(belly,WHITE,.35); C[:,-3]=vio
        sheet(M,g,C,W,th,flut=fl,line=.9,under=Cu)
        for row,col,r in((8,mix(deep,INK,.5),.015),(0,mix(belly,WHITE,.2),.020)):
            pts=[g[i,row] for i in range(13)]; ww=[W[i,row] for i in range(13)]
            pipe(M,pts,[r*(1-.6*i/12) for i in range(13)],lambda p,pts=pts,ww=ww:ww[int(np.argmin([np.linalg.norm(p-a_) for a_ in pts]))],(col,col),4,flut=.25,line=.4,rings=20)
    # curled head fins reaching forward
    for q in(-1,1):
        pipe(M,[(q*.13,.47,-.57),(q*.23,.45,-.74),(q*.24,.47,-.88),(q*.15,.54,-.92),(q*.11,.55,-.84)],[.065,.050,.036,.022,.008],lambda p:_one(M,"head"),(silt,deep,vio),6)
    # the brow gem on its mound, ringed
    M.crystal(GEM+V(0,-.02,0),V(0,1,-.35),.17,.075,"head",vio,mix(vio,WHITE,.7),.85,6)
    for a in np.linspace(0,2*np.pi,6,endpoint=False):
        M.crystal(GEM+V(np.cos(a)*.10,-.045,np.sin(a)*.09),V(np.cos(a)*.7,1,np.sin(a)*.7),.055,.022,"head",vio,mix(vio,WHITE,.6),.6,4)
    # two long veils trailing from the hind edge, and a whip with a violet sting
    jt=[J["tail1"],J["tail2"],J["tail3"],V(0,.52,2.0)]; wf=chain(M,jt,["tail1","tail2","tail3"])
    pipe(M,[J["tail1"]+V(0,0,.1),J["tail2"],J["tail3"],(0,.56,1.95),(0,.70,2.35)],[.068,.046,.032,.022,.014],wf,(silt,deep,vio),6,rings=16)
    tip=V(0,.70,2.35); M.crystal(tip,V(0,.55,1),.24,.06,"tail3",vio,mix(vio,WHITE,.6),.8,4)
    for q in(-1,1):
        leaf(M,tip+V(0,0,-.02),V(q*.8,.15,.7),V(0,1,0),.24,.07,_one(M,"tail3"),vio,mix(vio,belly,.5),deep,flut=.5,droop=.02)
        leaf(M,V(q*.10,.47,.46),V(q*.30,-.02,1),V(0,1,0),.62,.065,wf(V(0,.46,.7)),deep,vio,deep*.8,flut=.6,droop=.06)
    face(M,s,skin,V(0,.52,-.42),.066,hexc("#7b4fe0"),"calm",aim=(.62,.66,-.62),lidc=deep*.55)
    for q in(-1,1):
        d=norm(V(q*.16,-.05,-1)); faces.stroke(M,skin,[s.surf(V(0,.47,-.42),norm(V(q*x,-.14+.05*x*x*9,-1))) for x in(.0,.09,.18,.27)],V(0,0,-1),.009,"head",deep*.5)
    finish(M,s,low=.3,stroke=.45)

# ------------------------------------------------------------------ shinglop: a soft thing wearing a cairn
def shinglop(b,s,J,M,rng):
    main,belly,acc=cols_of(b); skinc=mix(belly,hexc("#f4d9b0"),.4); stone=hexc("#6d7688"); st2=hexc("#8d93a0"); st3=hexc("#535a6e"); moss=hexc("#86a83a")
    s.ell(V(0,.13,0),V(.60,.15,.56),"root","body",.16); s.ell(V(0,.36,.02),V(.45,.36,.43),"chest","body",.15)
    s.ell(V(0,.50,-.14),V(.34,.29,.30),"head","body",.10)
    for q in(-1,1): s.ell(V(q*.22,.36,-.36),V(.13,.11,.11),"head","body",.09)
    def colour(v,n,m):
        c=cmap(m,skinc); c=paint_on(c,smooth(.25,.04,v[:,1]),mix(skinc,hexc("#b5764a"),.6))
        for q in(-1,1): c=paint_on(c,smooth(.12,.05,np.linalg.norm(v-V(q*.30,.40,-.38),axis=1))*.75,mix(acc,WHITE,.15))
        return c
    m=bake(M,s,1700,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wc=_one(M,"chest"); wh=_one(M,"head"); wr=_one(M,"root")
    def on(d,c=V(0,.38,.02)): d=norm(d); p=s.surf(c,d); return p,norm(s.grad(p[None])[0])
    # rows of cobbles up the back, overlapping like shingle
    for d,R,col,w in (((-.95,.02,.25),.17,st3,wr),((.95,.02,.25),.17,stone,wr),((-.62,-.02,.78),.19,stone,wr),((.02,.0,1),.21,st3,wr),((.64,-.02,.76),.18,st2,wr),
                      ((-.92,.45,.02),.17,st2,wc),((.93,.42,.05),.18,st3,wc),((-.55,.45,.70),.21,st2,wc),((.12,.42,.9),.20,stone,wc),((.66,.55,.52),.19,acc,wc),
                      ((-.60,.85,.0),.19,stone,wc),((.58,.90,.02),.18,st2,wc),((-.08,.80,.60),.23,st3,wc),((0,1,-.02),.22,st2,wc)):
        p,n=on(d); lump(M,p+n*R*.16,V(R,R*.52,R*.95),n,col,w,rng)
    # a hood of three stones over the brow, and a little cairn on top
    for d,R,col in(((-.58,.88,-.55),.14,st3),((.58,.88,-.55),.13,stone),((.0,1,-.56),.16,st2)):
        p,n=on(d,V(0,.50,-.12)); lump(M,p+n*R*.14,V(R,R*.55,R*.9),n,col,wh,rng)
    y=s.surf(V(0,.4,.03),V(0,1,0))[1]+.09
    for R,h,col,x in((.165,.095,stone,.0),(.13,.08,st3,.025),(.092,.07,acc,-.01),(.055,.05,st2,.01)):
        lump(M,V(x,y+h*.6,.05),V(R,h,R*.92),norm(V(x*3,1,.05)),col,wc,rng); y+=h*1.35
    # moss in the cracks
    for d in((-.75,.66,-.25),(.3,.66,.72),(-.35,.3,.95),(.85,.35,-.3)):
        p,n=on(d)
        for k in range(3):
            a=k*2.1+d[0]; t=norm(np.cross(n,V(np.cos(a),.3,np.sin(a))))
            leaf(M,p+n*.075,t+n*.25,n,.13,.05,wc,moss*.8,mix(moss,WHITE,.3),moss*.55,droop=.1)
    face(M,s,skin,V(0,.50,-.14),.088,hexc("#d2741f"),"gentle",aim=(.46,.16,-.87),lidc=hexc("#4a2c22"))
    faces.stroke(M,skin,[s.surf(V(0,.50,-.14),norm(V(x,-.34+1.3*x*x,-1))) for x in np.linspace(-.3,.3,9)],V(0,0,-1),.011,"head",INK,lift=.006)
    # two stalks with a pebble balanced on each
    for q in(-1,1):
        base=s.surf(V(0,.52,-.14),norm(V(q*.55,.8,-.45)))
        pts=[base-V(0,.02,0),base+V(q*.08,.13,-.05),base+V(q*.17,.20,-.04)]
        pipe(M,pts,[.026,.018,.015],lambda p:wh,(skinc,mix(skinc,stone,.4)),5,line=.5)
        lump(M,pts[-1]+V(q*.015,.02,0),V(.055,.038,.05),V(q*.3,1,0),acc,wh,rng,7,5)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ mimbry: a hooded cloak on stilts
def mimbry(b,s,J,M,rng):
    main,belly,acc=cols_of(b); cream=mix(main,hexc("#f6eed2"),.4); plum=mix(belly,hexc("#4d2f70"),.55); dk=mix(plum,hexc("#1d1030"),.55); lime=mix(acc,hexc("#b8e62c"),.3); beakc=hexc("#f0a82c")
    H=V(0,1.71,-.30)
    s.ell(V(0,.98,.04),V(.22,.23,.30),"root","body",.1,pitch=.2); s.ell(V(0,1.02,-.11),V(.19,.21,.21),"chest","body",.1)
    tube(s,[(0,1.05,-.17),(0,1.33,-.31),H-V(0,.08,-.03)],[.11,.062,.075],"neck",k=.07)
    s.ell(H,V(.185,.185,.185),"head","body",.05); s.ell(H+V(0,-.03,-.08),V(.13,.11,.13),"head","body",.05)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]; kn=J[l]+V(0,-.02,.05); an=V(q*.14,.07,.03)
        s.ell(hip+V(0,-.05,0),V(.085,.16,.11),u,"leg",.05); s.cone(hip,kn,.075,.034,u,"leg",.04); s.cone(kn,an,.034,.028,l,"shin",.02); s.ell(kn,V(.042,.042,.042),l,"shin",.02)
        for a in(-.55,0,.55): s.cone(an,an+V(np.sin(a)*.15,-.045,-np.cos(a)*.17),.032,.016,l,"shin",.015)
        s.cone(an,an+V(0,-.04,.11),.028,.014,l,"shin",.015)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]
        c=cmap(m,cream); c=paint_on(c,part(m,"leg"),plum); c=paint_on(c,part(m,"shin"),beakc*V(.82,.66,.6))
        head=smooth(1.53,1.58,y)
        # a plum mask round the eyes, running back into the hood
        mask=head*smooth(.03,-.01,np.abs(y-H[1]-.015+.25*(z-H[2]))-.075)*smooth(-.02,.05,np.abs(x))
        c=paint_on(c,mask,plum)
        c=paint_on(c,head*smooth(.02,.09,y-H[1]+.55*(z-H[2])),dk)
        return c
    m=bake(M,s,1900,.0165,colour); skin=faces.Skin(s,m["v"],m["f"])
    wc=_one(M,"chest"); wr=_one(M,"root"); wn=_one(M,"neck"); wh=_one(M,"head")
    # the cloak: rows of long feathers from the shoulders to below the belly, lime along the hem
    def on(y,a,z):
        d=V(np.sin(a),0,np.cos(a)); p=s.surf(V(0,y,z),d); return p,norm(s.grad(p[None])[0])
    for row,(y,z,n_,arc,L,W,c0,c1) in enumerate(((1.13,-.11,7,2.35,.29,.105,dk,plum),(1.06,-.03,8,2.5,.38,.12,dk,plum),(.99,.06,8,2.3,.47,.12,dk,plum))):
        for i in range(n_):
            a=(i/(n_-1)*2-1)*arc; p,nn=on(y,a,z); flow=norm(V(np.sin(a)*.22,-1,.52+np.cos(a)*.35*(row==2)))
            w=wc if row==0 else wr
            leaf(M,p+nn*(.012+.012*row),flow+nn*.10,nn,L*rng.uniform(.92,1.08)*(1+.25*max(0,np.cos(a))*(row==2)),W,w,c0,mix(c1,WHITE,.06),mix(dk,lime,.0),flut=.3,droop=.05)
            if row==2: leaf(M,p+nn*.050+flow*L*.55,flow+nn*.12,nn,L*.52,W*.55,w,plum,lime,mix(plum,lime,.5),flut=.45,droop=.04)
    # a soft cream collar
    for i in range(11):
        a=i/11*2*np.pi; d=V(np.sin(a),0,-np.cos(a)); p=s.surf(V(0,1.22,-.25),d)
        tuft(M,p-d*.01,norm(d*.75+V(0,-.75,0)),norm(d+V(0,.6,0)),.17,.055,wn,(mix(cream,plum,.2),cream,mix(cream,WHITE,.5)),flick=.05,arch=.2,glow=0,flut=.2,line=.6)
    # the beak, a little open, as if it is about to answer
    def beak(pts,rads,c0,c1): pipe(M,pts,rads,lambda p:wh,(c0,c1),6,line=.9,rings=8)
    beak([H+V(0,0,-.17),H+V(0,-.015,-.31),H+V(0,-.055,-.40),H+V(0,-.11,-.43)],[.075,.047,.028,.006],beakc,mix(beakc,hexc("#7a3a10"),.45))
    beak([H+V(0,-.07,-.17),H+V(0,-.115,-.27),H+V(0,-.135,-.33)],[.050,.027,.005],beakc*.8,hexc("#7a3a10"))
    # a lime crest curled like a question
    top=s.surf(H,V(0,1,-.1))
    pipe(M,[top+V(*q) for q in((0,-.02,0),(0,.14,-.02),(0,.24,.06),(0,.23,.17),(0,.15,.19),(0,.12,.12))],[.045,.038,.030,.024,.017,.009],lambda p:wh,(plum,lime,mix(lime,WHITE,.35)),6,glow=.35,rings=15)
    for q,dy in((-1,0),(1,0)):
        leaf(M,top+V(q*.03,0,.05),V(q*.5,.5,.9),V(0,1,0),.19,.04,wh,plum,lime,dk,droop=.08)
    # the tail: a lime fan
    for i,a in enumerate((-.95,-.55,-.18,.18,.55,.95)):
        leaf(M,J["tail1"]+V(np.sin(a)*.05,.02,.02),V(np.sin(a)*.75,.34-.08*abs(a),np.cos(a)),V(0,1,-.3),.50-.06*abs(a)+.02*(i%2),.07,_one(M,"tail2" if abs(a)<.6 else "tail1"),plum,lime,dk,flut=.4,droop=.06)
    pts=face(M,s,skin,H,.072,hexc("#9ad018"),"gentle",aim=(.72,.14,-.66),lidc=dk*.6)
    for p in pts: brow(M,skin,p,.072,dk*.7,-.32,H)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ jerrik: a padded knocking dome on four springy legs
def jerrik(b,s,J,M,rng):
    main,belly,acc=cols_of(b); coat=mix(main,hexc("#2f9a8e"),.35); deep=mix(coat,hexc("#173a52"),.55); cream=mix(belly,WHITE,.1); coral=mix(acc,hexc("#ff6a48"),.3); hoof=hexc("#45242c")
    H=V(0,1.33,-.50)
    s.ell(V(0,.91,-.20),V(.215,.245,.23),"chest","body",.11); s.ell(V(0,.91,.24),V(.195,.215,.215),"root","body",.11)
    s.cone(V(0,.91,-.08),V(0,.93,.14),.18,.165,"chest","body",.10)
    tube(s,[(0,.98,-.27),(0,1.16,-.37),(0,1.27,-.45)],[.155,.118,.11],"neck",k=.09)
    s.ell(H,V(.175,.16,.175),"head","body",.06)
    tip=V(0,1.22,-.80); s.cone(H+V(0,-.04,-.08),tip,.11,.062,"head","muzzle",.06); s.cone(V(0,1.20,-.56),tip+V(0,-.06,.04),.055,.032,"jaw","muzzle",.025)
    for q in(-1,1): s.ell(H+V(q*.09,-.07,-.04),V(.08,.075,.09),"head","body",.05)
    # the brow grows into a bony ridge: one swelling over the eyes and two small ones behind it
    crest=H+V(0,.135,-.115)
    s.cone(H+V(0,.02,-.19),crest,.026,.058,"head","body",.045); s.cone(crest,H+V(0,.150,.02),.058,.028,"head","body",.045)
    for q in(-1,1): s.ell(H+V(q*.045,.168,.045),V(.026,.030,.040),"head","body",.018)
    for i,q in enumerate((-1,1,-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(q*.035,0,0); kn=J[l]+V(q*.03,0,0); foot=V(q*.16,.075,-.24 if i<2 else .27)
        if i<2:
            s.ell(hip+V(0,-.09,0),V(.095,.19,.125),u,"body",.07); s.cone(hip+V(0,-.1,0),kn,.095,.056,u,"body",.04)
            s.cone(kn,foot+V(0,.03,0),.056,.052,l,"leg",.025)
        else:   # thigh forward to the knee, shank back to a clear hock, cannon down to the hoof
            x=foot[0]; stifle=V(x*.85,.64,.10); hock=V(x,.33,.43)
            s.ell(hip+V(0,-.08,-.03),V(.115,.185,.150),u,"body",.07,pitch=.45); s.cone(hip+V(0,-.10,-.04),stifle,.110,.082,u,"body",.04)
            s.cone(stifle,(stifle+hock)*.5,.078,.056,u,"leg",.03); s.cone((stifle+hock)*.5,hock,.056,.046,l,"leg",.02); s.ell(hock,V(.050,.052,.056),l,"leg",.015)
            s.cone(hock,foot+V(0,.03,0),.043,.048,l,"leg",.015)
        s.cone(foot+V(0,.035,-.005),foot+V(0,-.035,-.025),.068,.088,l,"hoof",.012)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; ax=np.abs(x)
        c=cmap(m,coat); c=paint_on(c,smooth(.35,.95,n[:,1])*smooth(.9,1.05,y)*.85,deep)
        c=paint_on(c,smooth(-.15,-.6,n[:,1])*smooth(.62,.75,y),cream)
        c=paint_on(c,smooth(-.2,-.65,n[:,2])*smooth(.14,.07,ax)*smooth(.7,.85,y)*smooth(1.22,1.14,y),cream)
        c=paint_on(c,part(m,"muzzle"),cream)
        rump=smooth(.22,.34,z)*smooth(.1,.55,n[:,2])*smooth(.72,.84,y)*smooth(1.1,.98,y); c=paint_on(c,rump,cream)
        c=paint_on(c,part(m,"leg")*smooth(.36,.30,y+np.sin(x*70+z*55)*.014),cream)
        c=paint_on(c,part(m,"hoof"),hoof)
        for q in(-1,1):   # a dark flash from the eye back along the neck
            c=paint_on(c,smooth(.045,.02,np.abs(y-1.355+.4*(z+.6)))*smooth(.05,.1,ax)*smooth(-.68,-.6,z)*smooth(-.30,-.42,z),deep)
        for z0,y0,r in((.10,1.03,.04),(.22,1.0,.032),(.30,1.07,.026),(-.02,1.06,.028)):
            c=paint_on(c,smooth(r,r*.6,np.sqrt((z-z0)**2+(y-y0)**2))*smooth(.05,.09,ax),cream)
        d=np.linalg.norm((v-(H+V(0,.15,-.12)))*V(1.7,1.15,.9),axis=1)
        c=paint_on(c,smooth(.17,.06,d),coral); c=paint_on(c,smooth(.07,.0,d),mix(coral,cream,.45))
        for q in(-1,1): c=paint_on(c,smooth(.048,.022,np.linalg.norm(v-(H+V(q*.046,.19,.045)),axis=1)),mix(coral,cream,.3))
        return c
    m=bake(M,s,2400,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wn=_one(M,"neck"); wc=_one(M,"chest")
    # wide leaf-shaped ears
    for q in(-1,1):
        ear(M,wh,H+V(q*.14,.04,.05),norm(V(q*1,.38,.25)),norm(V(q*.15,.1,-1)),.27,.085,coat,mix(coral,cream,.4),deep)
    # a short bristle mane
    for i in range(7):
        t=i/6; p=s.surf(mix(V(0,1.28,-.40),V(0,.92,-.12),t),norm(V(0,.75,.65)))
        tuft(M,p+V(0,-.012,-.008),V(0,.25,1),V(0,1,.35),.19-.06*t,.045,wn if t<.6 else wc,(deep,coral,mix(coral,cream,.45)),flick=.35,arch=.55,flut=.25)
    # a fluffy scut
    base=J["tail1"]+V(0,.02,.0)
    for d,L in(((0,.8,.6),.24),((.45,.5,.7),.20),((-.45,.5,.7),.20),((0,.25,1),.22),((.6,.1,.7),.15),((-.6,.1,.7),.15),((0,-.3,.9),.16),((.25,.9,.25),.17),((-.25,.9,.25),.17)):
        d=norm(V(*d)); tuft(M,base,d,V(0,1,0) if abs(d[1])<.7 else V(0,0,-1),L*1.3,.095,_one(M,"tail2"),(coat,cream,mix(cream,WHITE,.6)),flick=.1,arch=.15,flut=.3,line=.6)
    # nose and face
    M.ball(tip+V(0,.028,-.035),V(.043,.030,.030),"head",hexc("#4a2030"),0,9,6,hexc("#22101a"))
    pts=face(M,s,skin,H,.068,hexc("#e8652c"),"bright",aim=(.78,.04,-.62),lidc=deep*.5)
    for p in pts: brow(M,skin,p,.068,deep*.6,.30,H)
    for q in(-1,1): faces.stroke(M,skin,[tip+V(0,-.028,-.005),tip+V(q*.035,-.040,.03),tip+V(q*.060,-.030,.085),tip+V(q*.072,-.012,.12)],norm(V(q*.8,-.2,-.5)),.0055,"jaw" if False else "head",INK,lift=.005)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ sootick: a chimney brush of a beetle
def sootick(b,s,J,M,rng):
    main,belly,acc=cols_of(b); bone=mix(main,hexc("#f7f0e0"),.4); dk=mix(belly,hexc("#2a1c30"),.2); pink=mix(acc,hexc("#ff4f8a"),.3); soot=hexc("#57435a")
    s.ell(V(0,.36,.08),V(.33,.17,.40),"root","body",.09); s.ell(V(0,.38,-.22),V(.27,.17,.22),"chest","body",.09)
    H=V(0,.47,-.48); s.ell(H,V(.27,.215,.20),"head","body",.06)
    feet=[]
    for i in range(6):
        u,l=f"leg{i}u",f"leg{i}l"; q=-1 if i%2==0 else 1; a=J[u]; k=J[l]; z=(-.33,.02,.40)[i//2]; t=V(q*.80,.05,z)
        s.cone(a,k,.082,.060,u,"leg",.02); s.ell(k,V(.070,.070,.070),l,"knee",.012); s.cone(k,t,.055,.038,l,"leg",.02); s.ell(t+V(q*.015,-.005,-.015),V(.062,.045,.072),l,"knee",.012)
    def colour(v,n,m):
        c=cmap(m,dk); c=paint_on(c,part(m,"knee"),pink); return c
    m=bake(M,s,2100,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # three overlapping bone-white plates, each rimmed in glowing pink
    def plate(cz,cy,rx,ry,rz,w,tilt,half):
        nu,nv=13,6; g=np.zeros((nv,nu,3)); C=np.zeros((nv,nu,3)); W=np.tile(w,(nv,nu,1)); th=np.full((nv,nu),.028); gl=[]
        for i,v_ in enumerate(np.linspace(0,1,nv)):
            z=cz-rz+2*rz*v_; sc=.72+.28*np.sin(np.pi*(v_*.72+.2))
            for k,u in enumerate(np.linspace(-1,1,nu)):
                a=u*1.75; y=cy+ry*np.cos(a)*sc+tilt*(v_-.5)
                g[i,k]=(rx*np.sin(a)*sc,y,z); seam=abs(u)<.06
                C[i,k]=mix(bone,soot,.45) if seam else (mix(bone,soot,.18*max(0,abs(u)-.55)*2) if v_<.84 else pink)
        sheet(M,g,C,W,th,line=.9,under=np.tile(soot,(nv,nu,1)))
        rim=[g[-1,k]+V(0,.004,.004) for k in range(nu)]; pipe(M,rim,[.020]*nu,lambda p:w,(pink,pink),5,glow=.55,line=.4,rings=nu)
    plate(-.20,.40,.36,.24,.14,wc,.03,0); plate(.04,.42,.45,.34,.18,wr,.05,1); plate(.34,.38,.38,.27,.20,wr,-.06,2)
    lump(M,V(0,.34,.50),V(.17,.13,.11),V(0,.2,1),bone,wr,rng,10,6,.0)
    # the broom: a thick moustache of bristles with sooty tips
    for row,(n_,L,y,z,W) in enumerate(((7,.27,.40,-.64,.052),(6,.22,.34,-.60,.048))):
        for i in range(n_):
            x=(i/(n_-1)*2-1); d=norm(V(x*.95,-.72,-.62+.25*abs(x)))
            tuft(M,V(x*.15,y+.025*abs(x),z+.05*x*x),d,norm(V(x*.3,.5,-1)),L*(1+.18*abs(x))*rng.uniform(.92,1.08),W,wh,(bone,bone,soot),flick=.45,arch=.3,flut=.2,line=.7)
    # two bottle-brush antennae
    for q in(-1,1):
        base=s.surf(H,norm(V(q*.45,.85,-.2))); pts=[base-V(0,.02,0),base+V(q*.08,.18,-.02),base+V(q*.20,.34,.04)]
        pipe(M,pts,[.028,.022,.018],lambda p:wh,(dk,dk),5,line=.5)
        axis=norm(pts[2]-pts[1])
        lump(M,pts[2]+axis*.08,V(.070,.135,.070),axis,pink,wh,rng,10,7,.22,.8,.25)
        lump(M,pts[2]+axis*.20,V(.040,.045,.040),axis,bone,wh,rng,8,5,.1,.6)
    pts=face(M,s,skin,H,.100,hexc("#ff4f8a"),"bright",aim=(.54,.20,-.82),lidc=hexc("#1c1020"))
    for p in pts: brow(M,skin,p,.100,bone,-.10,H,1.3)
    for i in range(9):
        a=i*2.4; M.crystal(V(np.cos(a)*(.38+.05*(i%3)),.62+.30*abs(np.sin(a*1.7)),-.3+i*.09),norm(V(rng.normal()*.4,1,rng.normal()*.4)),.050,.017,"root",pink,mix(pink,WHITE,.6),1.,4)
    finish(M,s,low=.25,stroke=.25)

# ------------------------------------------------------------------ nettix: a stinging vine with a false berry
def nettix(b,s,J,M,rng):
    main,belly,acc=cols_of(b); red=mix(main,hexc("#c4324e"),.35); wine=mix(red,hexc("#4a1438"),.55); cream=mix(belly,hexc("#ffe9b0"),.3); green=mix(acc,hexc("#57a02c"),.35); dg=mix(green,hexc("#123c28"),.55); berry=hexc("#ef2440")
    H=V(0,1.10,-.40)
    spine=[V(0,1.04,-.34),V(0,.72,-.34),V(0,.38,-.40),V(0,.15,-.20),V(0,.15,.13),J["tail2"],J["tail3"],J["tail4"],J["tail5"],J["tail6"],V(-.02,.16,2.02),V(0,.46,2.10)]
    rad=[.090,.092,.105,.130,.135,.122,.108,.092,.072,.052,.032,.020]
    bones=["neck","chest","chest","root","tail1","tail2","tail3","tail4","tail5","tail6","tail6"]
    tube(s,spine,rad,bones,k=.05)
    s.ell(H,V(.165,.135,.185),"head","body",.06); s.cone(H+V(0,-.01,-.10),H+V(0,-.035,-.29),.105,.055,"head","body",.05)
    for q in(-1,1): s.ell(H+V(q*.09,-.035,-.03),V(.09,.08,.12),"head","body",.05)
    s.cone(H+V(0,-.11,-.06),H+V(0,-.11,-.26),.060,.030,"jaw","jaw",.02)
    sp=locks.Spine(spine)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]
        d=np.linalg.norm(v[:,None]-sp.q[None],axis=2); i=d.argmin(1); u=sp.L[i]
        c=cmap(m,red); c=paint_on(c,smooth(.55,.9,np.sin(u*19))*.85,wine)
        front=smooth(-.1,-.55,n[:,2])*smooth(.28,.42,y)*smooth(1.0,.9,y); low=smooth(-.2,-.6,n[:,1])
        bel=np.maximum(front,low)*(1-part(m,"jaw")*0)
        c=paint_on(c,bel,cream); c=paint_on(c,bel*smooth(.55,.9,np.sin(u*42)),mix(cream,red,.45))
        c=paint_on(c,smooth(1.0,1.06,y)*smooth(H[1]-.045,H[1]-.085,y+.12*(z-H[2])),cream)
        return c
    m=bake(M,s,2200,.0155,colour); skin=faces.Skin(s,m["v"],m["f"])
    jt=[V(0,.15,.13),J["tail2"],J["tail3"],J["tail4"],J["tail5"],J["tail6"],V(0,.3,2.1)]; wf=chain(M,jt,[f"tail{i}" for i in range(1,7)])
    def wat(p): return weigh(s,p)[0]
    def nettle(p,d,up,L,W,w,flut=.3):
        """a heart-shaped leaf with a saw edge and a midrib"""
        d=norm(d); u=norm(up-d*np.dot(up,d)); r=np.cross(d,u)
        prof=((0,.20),(.10,.80),(.19,.62),(.27,1.0),(.37,.74),(.45,.92),(.55,.62),(.64,.74),(.74,.42),(.82,.50),(1.0,0))
        P=[];C=[];N=[];fl=[]
        for t,wd in prof:
            c=p+d*L*t+u*L*(.14*np.sin(np.pi*t)-.10*t*t)
            for k in(-1,0,1):
                P.append(c+r*k*W*wd+u*W*.20*abs(k)); C.append(dg if k==0 else mix(green,mix(green,hexc("#c8e858"),.55),t)); N.append(norm(u+r*k*.35)); fl.append(flut*t*t)
        F=[]
        for i in range(len(prof)-1):
            for k in range(2): q=i*3+k; F+=[(q,q+1,q+3),(q+1,q+4,q+3)]
        P=np.array(P); add(M,P,F,N,C,w,0,np.array(fl),.8,geo=np.tile(u,(len(P),1)))
        add(M,P-u*.008,F,[norm(-n_+V(0,.9,0)) for n_ in N],[c*.72 for c in C],w,0,np.array(fl),.6,geo=np.tile(-u,(len(P),1)))
    # pairs of leaves along the vine
    for i,u in enumerate((.20,.34,.44,.53,.62,.71,.80)):
        p=sp.at(u); t=sp.tan(u); side=norm(np.cross(t,V(0,1,0))) if abs(t[1])<.8 else V(1,0,0)
        outv=norm(np.cross(side,t)); outv=outv if (outv[1]>0 if abs(t[1])<.8 else outv[2]>0) else -outv
        R=np.interp(sp.L[-1]*u,np.r_[0,np.cumsum([np.linalg.norm(spine[k+1]-spine[k]) for k in range(len(spine)-1)])],rad)
        for q in(-1,1):
            L=.40*(1-.45*max(0,u-.45))*(1 if (i+(q>0))%2 else .74)
            nettle(p+outv*R*.7+side*q*R*.35,side*q*.72+outv*.85+t*.30,norm(outv-side*q*.6),L,L*.38,wat(p))
    # the hood of leaves behind the head
    wh=_one(M,"head")
    for a,L in((-2.2,.26),(-1.55,.32),(-.85,.37),(0,.42),(.85,.37),(1.55,.32),(2.2,.26)):
        d=norm(V(np.sin(a),np.cos(a),.0))
        nettle(H+V(0,-.02,.08)+d*.10,d+V(0,0,.55),V(0,0,-1),L,L*.36,wh,.2)
    # the false berry at the tail's tip
    tip=V(0,.47,2.10); w6=_one(M,"tail6")
    for dx,dy,dz,r in((0,.10,0,.100),(.085,.035,.01,.068),(-.08,.04,-.02,.072),(.01,.03,.085,.064),(0,.045,-.085,.062),(.04,.185,.01,.055)):
        lump(M,tip+V(dx,dy,dz),V(r,r,r),V(.3,1,-.2),berry,w6,rng,9,6,.0,.8,.22)
    for a in range(5):
        an=a*1.257; nettle(tip+V(0,.0,0),V(np.cos(an),.15,np.sin(an)),V(0,1,0),.17,.055,w6,.3)
    pts=face(M,s,skin,H,.066,hexc("#d8e62a"),"proud",aim=(.66,.36,-.66),lidc=wine*.55)
    for p in pts: brow(M,skin,p,.066,wine*.6,.30,H,1.2)
    tipn=H+V(0,-.035,-.29)
    for q in(-1,1):
        faces.stroke(M,skin,[tipn+V(q*.004,-.038,-.03),tipn+V(q*.040,-.040,.02),H+V(q*.11,-.062,-.14),H+V(q*.14,-.040,-.08)],norm(V(q,-.1,-.5)),.0065,"head",INK,lift=.005)
        M.blade(tipn+V(q*.030,-.040,.0),V(q*.08,-1,-.12),V(0,0,-1),.075,.017,"head",hexc("#fff6e0"),WHITE,th=1.,curl=-.18,shape="spike",rings=3)
        M.ball(tipn+V(q*.022,.035,-.028),V(.010,.008,.008),"head",INK,0,6,4)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ flurra: a living kite
def flurra(b,s,J,M,rng):
    main,belly,acc=cols_of(b); peach=mix(main,hexc("#ff8f74"),.45); white=mix(belly,WHITE,.3); teal=mix(acc,hexc("#17b3b8"),.3); deep=mix(teal,hexc("#123c66"),.5); coral=mix(peach,hexc("#d8405a"),.5)
    H=V(0,1.26,-.09)
    s.ell(V(0,.78,-.05),V(.155,.215,.17),"chest","body",.09); s.ell(V(0,.58,.02),V(.12,.15,.12),"root","body",.09)
    tube(s,[(0,.88,-.02),(0,1.05,.03),(0,1.19,-.03)],[.10,.078,.09],["chest","neck","neck"],k=.07)
    s.ell(H,V(.135,.14,.145),"head","body",.05)
    s.cone(H+V(0,-.035,-.08),H+V(0,-.085,-.27),.064,.040,"head","body",.045); s.cone(H+V(0,-.085,-.27),H+V(0,-.092,-.34),.040,.058,"head","lip",.015)
    spine=[J["tail1"]+V(0,.04,-.02),J["tail2"],J["tail3"],J["tail4"],J["tail5"],V(0,.24,-.19)]
    tube(s,spine,[.11,.082,.062,.046,.032,.018],[f"tail{i}" for i in range(1,6)],k=.04)
    sp=locks.Spine([V(0,.95,0),V(0,.70,-.02)]+spine)
    def colour(v,n,m):
        d=np.linalg.norm(v[:,None]-sp.q[None],axis=2); u=sp.L[d.argmin(1)]
        c=cmap(m,peach)
        bel=smooth(-.15,-.6,n[:,2]+np.minimum(n[:,1],0)*.5)*smooth(1.14,1.02,v[:,1])*smooth(.30,.42,v[:,1])
        c=paint_on(c,bel,white); c=paint_on(c,bel*smooth(.6,.95,np.sin(v[:,1]*75)),mix(white,peach,.55))
        c=paint_on(c,smooth(.5,.85,np.sin(u*26))*smooth(.55,.75,u),white)
        c=paint_on(c,part(m,"lip"),coral)
        c=paint_on(c,smooth(.35,.9,n[:,1])*smooth(1.2,1.3,v[:,1]),teal)
        return c
    m=bake(M,s,2000,.013,colour); skin=faces.Skin(s,m["v"],m["f"])
    wc=_one(M,"chest"); wh=_one(M,"head")
    # two kite sails: a tall upper point and a smaller lower one, teal with white struts
    for q in(-1,1):
        def sail(root_a,root_b,tip,bulge,scallop,nu=7,nv=9):
            g=np.zeros((nv,nu,3)); C=np.zeros((nv,nu,3)); fl=np.zeros((nv,nu))
            for i,v_ in enumerate(np.linspace(0,1,nv)):
                edge=mix(root_a,root_b,v_); out=mix(mix(root_a,tip,.5 if v_<.5 else 1),root_b,0)
                for k,u in enumerate(np.linspace(0,1,nu)):
                    far=tip[0]+(tip[1]-tip[0])*v_ if False else None
                    a=mix(root_a,tip[0],u); z=mix(root_b,tip[1],u); p=mix(a,z,v_)
                    p=p+bulge*np.sin(np.pi*v_)*u-(p-mix(tip[0],tip[1],.5))*0+V(0,0,.03)*np.sin(np.pi*u)
                    p=p-(mix(tip[0],tip[1],.5)-mix(root_a,root_b,.5))*scallop*np.sin(np.pi*v_)*u**3
                    g[i,k]=p; strut=max(0,np.cos(v_*np.pi*6))**8
                    col=mix(deep,teal,smooth(.0,.5,u)); col=mix(col,white,strut*.85*smooth(.05,.2,u)); col=mix(col,mix(peach,white,.2),smooth(.80,.92,u))
                    C[i,k]=col; fl[i,k]=.45*u*u
            W=np.tile(wc,(nv,nu,1)); sheet(M,g,C,W,.012,flut=fl,line=.9)
            for v_ in(0,nv-1):
                pipe(M,[g[v_,k] for k in range(nu)],[.022,.018,.012,.009,.007,.006,.005],lambda p:wc,(peach,coral),5,line=.5,rings=7)
        sail(V(q*.05,.93,.07),V(q*.09,.76,.11),(V(q*.52,1.52,.16),V(q*.68,.98,.22)),V(q*0,0,.05),.30)
        sail(V(q*.08,.74,.11),V(q*.04,.62,.09),(V(q*.55,.80,.22),V(q*.34,.38,.20)),V(0,0,.04),.22)
    # streamers off the crest
    for x,y,L,col in((0,1,1.0,teal),(.55,.65,.72,deep),(-.55,.65,.72,deep)):
        p=s.surf(H,norm(V(x*.5,y,.35)))
        pipe(M,[p+V(*q)*V(1,L,L) for q in((0,-.02,0),(x*.05,.12,.08),(x*.12,.14,.22),(x*.18,.08,.34),(x*.22,.13,.45))],[.040,.032,.022,.014,.004],lambda p:wh,(peach,col,white),5,flut=.0,line=.6,rings=12)
    # a ribbon from the curl of the tail
    w5=_one(M,"tail5")
    for q in(-1,1): leaf(M,V(0,.235,-.18),V(q*.55,.15,-.75),V(0,1,0),.21,.055,w5,teal,mix(peach,white,.4),deep,flut=.6,droop=.3)
    pts=face(M,s,skin,H,.062,hexc("#1d8fb0"),"bright",aim=(.80,.12,-.56),lidc=deep*.6)
    for p in pts: brow(M,skin,p,.062,coral*.6,-.05,H,1.45)
    for q in(-1,1): lump(M,s.surf(H,norm(V(q*.9,-.3,-.45))),V(.030,.022,.010),norm(V(q*.9,-.3,-.45)),coral,wh,rng,8,3,.0,0)
    finish(M,s,low=.25,stroke=.3)

# ------------------------------------------------------------------ vaultail: all spring and fan
def vaultail(b,s,J,M,rng):
    main,belly,acc=cols_of(b); lilac=mix(main,hexc("#b79ee0"),.35); deep=mix(lilac,hexc("#4a3380"),.55); cream=mix(belly,WHITE,.1); rust=mix(acc,hexc("#d8562a"),.3)
    H=V(0,1.42,-.70)
    s.ell(V(0,.98,-.28),V(.195,.255,.25),"chest","body",.11); s.ell(V(0,1.03,.30),V(.165,.17,.19),"root","body",.11)
    s.cone(V(0,.99,-.14),V(0,1.05,.14),.16,.105,"chest","body",.10); s.cone(V(0,1.05,.10),V(0,1.04,.30),.11,.14,"root","body",.08)
    tube(s,[(0,1.07,-.38),(0,1.22,-.52),(0,1.36,-.63)],[.14,.095,.095],"neck",k=.09)
    s.ell(H,V(.185,.165,.165),"head","body",.05)
    tip=V(0,1.35,-.92); s.cone(H+V(0,-.035,-.08),tip,.085,.050,"head","muzzle",.05); s.cone(V(0,1.29,-.76),tip+V(0,-.055,.035),.048,.028,"jaw","muzzle",.022)
    for q in(-1,1): s.ell(H+V(q*.085,-.075,-.055),V(.085,.072,.085),"head","muzzle",.05)
    for i,q in enumerate((-1,1,-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(q*.025,0,0); kn=J[l]+V(q*.02,0,0)
        if i<2:
            foot=V(q*.15,.07,-.35); s.ell(hip+V(0,-.07,0),V(.092,.20,.125),u,"body",.07); s.cone(hip+V(0,-.1,0),kn,.092,.060,u,"body",.04); s.cone(kn,foot,.060,.054,l,"leg",.025)
        else:
            an=V(q*.16,.27,.47); foot=V(q*.16,.07,.36); s.ell(hip+V(q*.01,-.12,-.02),V(.125,.27,.20),u,"body",.07,pitch=-.45); s.cone(hip+V(0,-.22,-.06),kn+V(0,-.02,-.03),.112,.064,u,"body",.04)
            s.cone(kn+V(0,-.02,-.03),an,.064,.044,l,"leg",.025); s.cone(an,foot,.044,.050,l,"leg",.022)
        toe=foot+V(0,-.01,-.04); s.ell(toe,V(.088,.060,.110),l,"paw",.025)
        for x in(-.045,0,.045): s.ell(toe+V(x,-.012,-.078),V(.028,.030,.036),l,"paw",.010)
    for n_,p_ in(("tail2",V(0,1.22,.80)),("tail3",V(0,1.56,.86))): J[n_][:]=p_; s.bones[n_]=(p_,s.bones[n_][1])
    jt=[J["tail1"],J["tail2"],J["tail3"],V(0,1.82,.70)]
    s.cone(V(0,1.04,.40),J["tail1"],.10,.070,"root","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; ax=np.abs(x)
        c=cmap(m,lilac); c=paint_on(c,smooth(.4,.95,n[:,1])*.7,deep)
        c=paint_on(c,smooth(-.25,-.7,n[:,1])*smooth(.72,.86,y)*smooth(.16,.09,ax),cream)
        c=paint_on(c,smooth(-.2,-.62,n[:,2])*smooth(.13,.06,ax)*smooth(.74,.9,y)*smooth(1.36,1.24,y),cream)
        c=paint_on(c,part(m,"muzzle"),cream)
        c=paint_on(c,np.maximum(part(m,"paw"),part(m,"leg")*smooth(.32,.24,y+np.sin(x*80+z*60)*.014)),cream)
        # rust rosettes over shoulder and haunch, a stripe down the back and two on the brow
        for z0,y0,r in((-.30,1.11,.050),(-.19,1.00,.034),(-.36,.94,.030),(.30,1.08,.055),(.39,.95,.040),(.21,.93,.033),(.33,.79,.030),(.10,1.09,.030)):
            d=np.sqrt((z-z0)**2+(y-y0)**2); side=smooth(.04,.08,ax)
            c=paint_on(c,smooth(r,r*.75,d)*side,rust); c=paint_on(c,smooth(r*.45,r*.3,d)*side,deep)
        c=paint_on(c,smooth(.05,.02,ax+np.sin(z*40)*.012)*smooth(.3,.8,n[:,1])*smooth(-.45,-.35,z),rust)
        for x0 in(-.055,.055): c=paint_on(c,smooth(.022,.010,np.abs(x-x0*(1+(z-H[2])*2)))*smooth(H[1]+.06,H[1]+.11,y),rust)
        return c
    m=bake(M,s,2400,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    # very tall ears with rust tips
    for q in(-1,1):
        base=H+V(q*.095,.095,.03); d=norm(V(q*.34,1,.22))
        ear(M,wh,base,d,norm(V(q*.35,0,-1)),.46,.095,lilac,mix(rust,cream,.45),deep)
        tuft(M,base+d*.43,d+V(0,0,.35),V(0,0,-1),.17,.028,wh,(deep,rust,mix(rust,WHITE,.25)),flick=.1,arch=.3,flut=.5)
        # cheek ruffs
        for dy,L in((-.03,.19),(-.085,.15),(.02,.13)):
            d2=norm(V(q*1,dy*3,.45)); p=s.surf(H+V(0,dy,0),norm(V(q,0,.1)))
            tuft(M,p-V(q*.025,0,0),d2,V(0,0,-1),L,.040,wh,(lilac,cream,mix(cream,WHITE,.5)),flick=.1,arch=.2,line=.6,flut=.2)
    for x,L in((0,.18),(-.045,.13),(.045,.13)):
        p=s.surf(H,norm(V(x*3,1,-.35)))
        tuft(M,p+V(0,-.012,0),V(x*1.5,.55,1),V(0,1,-.4),L,.032,wh,(deep,rust,mix(rust,cream,.35)),flick=.3,arch=.35)
    # the tail, and at its end a wide fan it steers with
    wf=chain(M,jt,["tail1","tail2","tail3"])
    pipe(M,[J["tail1"]+V(0,-.01,-.04),J["tail2"],J["tail3"],(0,1.74,.76)],[.085,.060,.055,.060],wf,(lilac,lilac,deep),7,rings=16,line=.9)
    base=V(0,1.60,.80); w3=_one(M,"tail3")
    for i,a in enumerate(np.linspace(-1.95,1.95,11)):
        d=norm(V(np.sin(a),np.cos(a)*.96+.02,.10)); L=.98-.16*abs(a)+(.05 if i%2==0 else -.03)
        up=V(0,.0,-1)
        keep_=len(M.c); leaf(M,base+d*.04+V(0,0,.006*abs(i-5)),d,up,L,.165,w3,deep,cream if i%2==0 else rust,mix(deep,rust,.4),flut=.22,droop=-.02)
        leaf(M,base+d*.04+V(0,0,-.022+.006*abs(i-5)),d,up,L*.50,.105,w3,deep,lilac if i%2==0 else mix(rust,cream,.3),deep*.8,flut=.15,droop=-.02)
    M.ball(tip+V(0,.022,-.026),V(.033,.024,.024),"head",hexc("#8a3450"),0,9,6,hexc("#4a1830"))
    pts=face(M,s,skin,H,.070,hexc("#f0a21e"),"proud",aim=(.62,.10,-.78),lidc=deep*.45)
    for p in pts: brow(M,skin,p,.070,deep*.6,.22,H,1.3)
    for q in(-1,1):
        faces.stroke(M,skin,[tip+V(0,-.030,-.012),tip+V(q*.026,-.043,.012),tip+V(q*.052,-.032,.05),tip+V(q*.062,-.014,.085)],norm(V(q*.6,-.2,-.8)),.0055,"head",INK,lift=.005)
        for dy in(-.008,-.032): pipe(M,[tip+V(q*.035,dy,.03),tip+V(q*.14,dy+.01,.05),tip+V(q*.24,dy-.02,.09)],[.0045,.0032,.001],lambda p:wh,(cream,WHITE),3,line=0,rings=5)
    finish(M,s,low=.3,stroke=.3)

HAND=dict(veyla=veyla,shinglop=shinglop,mimbry=mimbry,jerrik=jerrik,sootick=sootick,nettix=nettix,flurra=flurra,vaultail=vaultail)

import hand2
HAND.update(hand2.HAND)
import hand3
HAND.update(hand3.HAND)
import hand4
HAND.update(hand4.HAND)
import hand5
HAND.update(hand5.HAND)
import hand6
HAND.update(hand6.HAND)
import hand7
HAND.update(hand7.HAND)
import hand8
HAND.update(hand8.HAND)
import hand9
HAND.update(hand9.HAND)
import hand10
HAND.update(hand10.HAND)
import hand11
HAND.update(hand11.HAND)
import hand12
HAND.update(hand12.HAND)
import hand13
HAND.update(hand13.HAND)
import hand14
HAND.update(hand14.HAND)
import hand15
HAND.update(hand15.HAND)
import hand16
HAND.update(hand16.HAND)
import hand17
HAND.update(hand17.HAND)
import hand18
HAND.update(hand18.HAND)
import hand19
import hand20
import hand21
import hand22
import hand23
import hand24
import hand25
import hand26
import hand27
import hand28
import hand29
import hand30
HAND.update(hand19.HAND)
HAND.update(hand20.HAND)
HAND.update(hand21.HAND)
HAND.update(hand22.HAND)
HAND.update(hand23.HAND)
HAND.update(hand24.HAND)
HAND.update(hand25.HAND)
HAND.update(hand26.HAND)
HAND.update(hand27.HAND)
HAND.update(hand28.HAND)
HAND.update(hand29.HAND)
HAND.update(hand30.HAND)

def wants(b): return b["id"] in HAND
def build(b):
    s,J=rig(b["id"]); M=Mesh(s.bones); HAND[b["id"]](b,s,J,M,np.random.default_rng(zlib.crc32(b["id"].encode())))
    return s,M
