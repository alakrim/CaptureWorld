"""The kiln that walks, the gardener that drinks rot, the tree with a stone heart; then three small powers: an aurora
with a sharp face, a seed in a wreath of dead leaves, a moth made of burnt pages."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, bake, _one, closed, tongue, grad
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge
from hand3 import on, mouth
from hand26 import jleg

def keep(M): M.keep=getattr(M,"keep",[])+[len(M.c)]      # the next part keeps its own colour under the painted light

def toes_round(M,o,q,r,n,col,w,rng,spread=.11,fwd=.17):
    for k in range(n):
        a=(k/(n-1)-.5)*1.9; lump(M,V(*o)+V(np.sin(a)*spread,0,-np.cos(a)*fwd),V(r,r*.85,r*1.15),V(0,1,0),col,w,rng,7,5,.04,.8)

def smile(M,s,skin,H,y,half,col,up=.5,w=.010):
    faces.stroke(M,skin,[s.surf(H,norm(V(x,y+up*x*x,-1))) for x in np.linspace(-half,half,9)],V(0,0,-1),w,"head",col,lift=.009)

# ------------------------------------------------------------------ forgrun: a kiln that walks on two great clay mitts
def forgrun(b,s,J,M,rng):
    main,belly,acc=cols_of(b); hide=mix(main,hexc("#2c6072"),.3); clay=mix(belly,hexc("#e8894a"),.25); pink=acc; dk=mix(hide,hexc("#06141c"),.55)
    slate=hexc("#565064"); stone=hexc("#8a7f8c"); hot=hexc("#ffd23a"); white=hexc("#fff4c0")
    H=V(0,.99,-.66)
    s.ell(V(0,.66,-.14),V(.46,.42,.42),"chest","body",.14); s.ell(V(0,.96,-.08),V(.34,.27,.34),"chest","body",.14)
    s.ell(V(0,.56,.34),V(.38,.34,.36),"root","body",.14); s.cone(V(0,.84,-.30),H,.24,.20,"neck","body",.10)
    s.ell(H,V(.25,.21,.22),"head","body",.06); s.ell(H+V(0,-.07,-.19),V(.14,.10,.13),"head","snout",.06); s.ell(H+V(0,-.17,-.13),V(.13,.07,.12),"jaw","snout",.04)
    s.cone(J["tail1"]+V(0,0,-.12),J["tail3"]+V(0,.02,.08),.11,.05,"tail1","body",.06)
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(q*.04,.02,0); front=i<2
        if front:    # long heavy arms: the elbow high and out, the forearm swelling into a mitt
            el=V(q*.56,.40,-.30); ft=V(q*.52,.13,-.54); jleg(s,u,l,hip,el,ft,.17,.13,.14,names=("body","body","mitt"),mid=.4)
            s.ell(ft+V(0,0,-.04),V(.19,.13,.21),l,"mitt",.05)
        else:
            kn=V(q*.48,.30,.24); ft=V(q*.44,.09,.34); jleg(s,u,l,hip,kn,ft,.16,.10,.085,names=("body","body","leg"))
            s.ell(ft+V(0,-.01,-.06),V(.13,.085,.16),l,"mitt",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,hide); mitt=part(m,"mitt")
        c=paint_on(c,smooth(.3,.9,n[:,1])*smooth(.9,1.1,y),dk)
        c=paint_on(c,smooth(.05,-.5,n[:,2]*.7+n[:,1]*.5)*smooth(.30,.18,np.abs(x))*smooth(.90,.75,y),clay)     # the clay apron round the kiln door
        c=paint_on(c,np.maximum(mitt,part(m,"snout")),clay); c=paint_on(c,mitt*smooth(.10,.04,y),mix(clay,hexc("#5a2a1a"),.6))
        d=np.sqrt(x*x+((y-.55)*1.1)**2)     # heat cracks running out from the door
        an=np.arctan2(y-.55,x); c=paint_on(c,smooth(.90,.985,np.cos(an*7+np.sin(d*19)*1.3))*smooth(.62,.30,d)*smooth(-.05,-.30,z),pink)
        return c
    m=bake(M,s,1100,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root"); wj=_one(M,"jaw")
    # the kiln door in its chest: white heat, an arch of fired stones, two iron bars
    o=s.surf(V(0,.55,0),V(0,0,-1)); G=V(0,.55,o[2]+.015)
    for R,col,dz,g in((.215,pink,0.,.8),(.165,hexc("#ff7a2a"),-.03,.9),(.11,hot,-.055,1.0),(.055,white,-.075,1.0)):
        keep(M); lump(M,G+V(0,0,dz),V(R,R*.95,.05),V(0,1,0),col,wc,rng,14,8,.0,.25,g)
    for x in(-.072,.072): pipe(M,[G+V(x,.19,-.04),G+V(x*1.1,0,-.125),G+V(x,-.19,-.04)],[.022]*3,lambda p:wc,(dk,dk),5,line=.3,rings=7)
    for k in range(9):
        a=-.45+k*(np.pi+.9)/8; p=G+V(np.cos(a)*.245,np.sin(a)*.235,-.015)
        lump(M,p,V(.062,.062,.062),norm(V(np.cos(a),np.sin(a),0)),stone if k%2 else slate,wc,rng,8,5,.12,.9)
    lump(M,G+V(0,-.225,-.05),V(.25,.050,.09),V(0,1,0),slate,wc,rng,10,5,.08,.9)     # the sill
    # ledges of slate down the back, two kiln chimneys on the haunches, a little stack of shaped stones
    for p,R,col,w in(((0,1.21,-.14),(.20,.050,.16),slate,wc),((0,1.14,.14),(.18,.050,.15),stone,wc),((-.30,1.02,-.08),(.14,.050,.15),stone,wc),((.30,1.02,-.08),(.14,.050,.15),slate,wc)):
        lump(M,V(*p),V(*R),norm(V(p[0]*1.2,1,(p[2]+.05)*.8)),col,w,rng,10,5,.14,1.0)
    for q in(-1,1):
        a=V(q*.20,.78,.38); t=a+V(q*.12,.40,.14)
        pipe(M,[a,(a+t)*.5+V(q*.01,0,0),t],[.15,.11,.095],lambda p:wr,(slate,stone),9,line=1.0,rings=6)
        pipe(M,[t+V(np.cos(k)*.095,0,np.sin(k)*.095) for k in np.linspace(0,2*np.pi,9)],[.034]*9,lambda p:wr,(clay,clay),5,line=.7,rings=16)
        keep(M); lump(M,t+V(0,.005,0),V(.075,.035,.075),V(0,1,0),hot,wr,rng,9,4,.0,.2,1.0)
        for dx,dz,L,W in((0,0,.30,.072),(q*.045,.04,.19,.050)):      # a lick of kiln flame out of each
            keep(M); tongue(M,t+V(dx,0,dz),V(dx*2,1,.30),V(0,.2,1),L,W,lambda P,T:np.array([mix(hot,pink,smooth(.25,.95,t)) for t in T]),wr,sway=.22,glow=.9,flut=.6,line=.4)
    for k,(dy,r) in enumerate(((0,.085),(.095,.065),(.165,.045))):
        lump(M,V(0,.90+dy,.46),V(r,r*.7,r),V((k-1)*.12,1,.1),(stone,clay,stone)[k],wr,rng,9,6,.06,.9)
    # the head: short swept horns, two tusks, small fierce eyes under heavy brows, a kiln-pink tuft of flame for a crest
    for q in(-1,1):
        h=H+V(q*.17,.12,.02); pipe(M,[h,h+V(q*.14,.08,.02),h+V(q*.20,.22,-.04),h+V(q*.16,.32,-.12)],[.075,.058,.036,.008],lambda p:wh,(dk,clay),7,line=1.0,rings=10)
        M.crystal(H+V(q*.095,-.17,-.24),norm(V(q*.55,1,-.25)),.105,.026,"jaw",mix(WHITE,clay,.45),WHITE,0,4)
        lump(M,H+V(q*.20,.05,.08),V(.055,.075,.04),norm(V(q,.5,0)),hide,wh,rng,8,5,.05,.9)
    for x,L in((0,.34),(-.10,.24),(.10,.24)):
        keep(M); tongue(M,H+V(x,.17,.0),V(x*.9,.75,.65),V(0,.5,-1),L,.075,lambda P,T:np.array([mix(pink,hot,t**2) for t in T]),wh,sway=.20,glow=.45,flut=.35)
    lump(M,H+V(0,-.025,-.305),V(.062,.042,.040),V(0,1,0),dk,wh,rng,8,5,.03,.6)
    pts=face(M,s,skin,H,.082,hot,"fierce",aim=(.56,.22,-.80),lidc=dk)
    for p in pts: brow(M,skin,p,.082,dk,.30,H,1.14)
    smile(M,s,skin,H+V(0,0,-.10),-.75,.45,dk,.5,.010)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ morblight: it drinks the rot through a long snout and wears it as flowers
def morblight(b,s,J,M,rng):
    main,belly,acc=cols_of(b); fur=mix(main,hexc("#e8d8b0"),.3); plum=mix(belly,hexc("#5a2a6e"),.25); lime=acc; dk=mix(plum,hexc("#12081a"),.5); pinkw=hexc("#f6e8ff")
    H=V(0,.95,-.90)
    s.ell(V(0,.80,-.24),V(.31,.34,.37),"chest","body",.14); s.ell(V(0,.96,-.20),V(.26,.24,.28),"chest","body",.14)
    s.ell(V(0,.68,.34),V(.25,.25,.30),"root","body",.14); s.cone(V(0,.86,-.44),H,.21,.14,"neck","body",.10)
    s.ell(H,V(.18,.17,.19),"head","body",.06)
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(q*.02,.02,0); front=i<2
        kn=V(q*.36,.40,-.50 if front else .46); ft=V(q*.36,.09,-.56 if front else .38)
        jleg(s,u,l,hip,kn,ft,.13 if front else .12,.085,.065,names=("body","leg","leg"))
        s.ell(ft+V(0,-.02,-.05),V(.10,.065,.13),l,"leg",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,fur); leg=part(m,"leg")
        c=paint_on(c,leg,plum)
        band=smooth(.09,.05,np.abs(y-.93+np.abs(x)*.55-(z+.9)*.20))*smooth(-.60,-.80,z)     # a plum mask through the eyes
        c=paint_on(c,band,plum)
        c=paint_on(c,(1-leg)*smooth(.0,-.45,n[:,1]),mix(plum,fur,.35))
        return c
    m=bake(M,s,560,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wj=_one(M,"jaw"); wc=_one(M,"chest"); wr=_one(M,"root"); wn=_one(M,"neck")
    for i in range(4):   # long pale digging claws
        q=-1 if i%2==0 else 1; w=_one(M,f"leg{i}l"); ft=V(q*.36,.06,-.66 if i<2 else .28)
        for d in(-.055,0,.055): M.crystal(ft+V(d,.0,-.03),norm(V(d*1.5,-.35,-1)),.14,.022,f"leg{i}l",mix(fur,WHITE,.3),WHITE,0,4)
    # the snout: long, loose, nosing the ground, ending in a soft flared trumpet
    path=[H+V(0,-.03,-.10),H+V(0,-.09,-.30),H+V(0,-.27,-.47),H+V(0,-.47,-.55),H+V(0,-.60,-.68)]
    sw=lambda p:wmix(M,(("head",float(np.clip((p[1]-.35)/.55,0,1))),("jaw",1-float(np.clip((p[1]-.35)/.55,0,1)))))
    pipe(M,path,[.125,.085,.062,.055,.066],sw,(fur,mix(fur,plum,.35),plum),9,line=1.0,rings=16)
    for k in(5,8,11):     # soft wrinkles
        import locks
        sp=locks.Spine(path); u=k/16; c=sp.at(u); t=norm(sp.tan(u)); a=norm(np.cross(t,V(1,0,0))); bb=np.cross(t,a); r=np.interp(u,(0,.25,.5,.75,1),(.125,.085,.062,.055,.066))
        pipe(M,[c+(a*np.cos(q)+bb*np.sin(q))*r for q in np.linspace(0,2*np.pi,9)],[.012]*9,sw,(plum,plum),4,line=.3,rings=14)
    end=path[-1]; d=norm(path[-1]-path[-2])
    a=V(1,0,0); bb=np.cross(d,a)
    pipe(M,[end+(a*np.cos(q)+bb*np.sin(q))*.078 for q in np.linspace(0,2*np.pi,11)],[.036]*11,sw,(plum,plum),6,line=.8,rings=20)
    lump(M,end+d*.005,V(.062,.062,.062),d,dk,wj,rng,10,5,.0,.2)
    for k in range(6):    # motes of rot being drawn in
        t=(k+1)/6; q=k*2.3; keep(M); lump(M,end+d*(.04+.11*t)+V(np.cos(q),np.sin(q)*.5,np.sin(q))*.09*t,V(.024,.024,.024),V(0,1,0),lime,wj,rng,6,4,.1,.0,.8)
    # long drooping ears, small content eyes, two feelers
    for q in(-1,1):
        root=H+V(q*.13,.10,.03); leaf(M,root,norm(V(q*.85,-.30,.45)),V(q*.2,1,0),.40,.105,wh,plum,fur,mix(plum,fur,.5),flut=.25,droop=.20)
        pipe(M,[H+V(q*.09,-.08,-.17),H+V(q*.26,-.10,-.28),H+V(q*.36,-.22,-.26)],[.018,.012,.005],lambda p:wh,(fur,lime),4,line=.3,rings=8)
    pts=face(M,s,skin,H,.072,lime,"gentle",aim=(.74,.20,-.66),lidc=dk)
    # a skirt of long hair from the spine, hanging in points over flank and hip
    nu,nv=15,5
    for q in(-1,1):
        g=np.zeros((nu,nv,3)); C=np.zeros((nu,nv,3)); W=np.zeros((nu,nv,len(M.names))); fl=np.zeros((nu,nv))
        for i,u in enumerate(np.linspace(0,1,nu)):
            z=-.46+1.14*u; tip=i%2
            for k,v in enumerate(np.linspace(0,1,nv)):
                zz=z+v*v*.16; top=s.surf(V(0,.72+.12*(u<.55),zz),norm(V(q*(.12+v*.95),1-v*1.05,0)))
                out=norm(V(q*(.3+v),1-v,0)); p=top+out*(.018+.050*np.sin(np.pi*v*.8))
                if k>=nv-2: p=p+V(q*.02,-(.06+.10*tip)*(1 if k==nv-1 else .25),.03*(k-nv+3)*tip)
                g[i,k]=p; C[i,k]=(fur,mix(fur,WHITE,.35),fur,mix(fur,plum,.45),plum)[k]
                W[i,k]=wmix(M,(("chest",1-float(smooth(.35,.75,u))),("root",float(smooth(.35,.75,u))))); fl[i,k]=.28*v*v
        sheet(M,g,C,W,.022,flut=fl,line=.8,under=C*.72)
    # the garden on its shoulders: mushrooms and blossoms where the rot came out clean
    cream=mix(fur,WHITE,.4)
    def shroom(x,z,h,r,tilt):
        base=V(x,float(s.surf(V(x*.5,.80,z),V(0,1,0))[1])-.03,z); top=base+norm(V(tilt,1,0))*h
        pipe(M,[base,(base+top)*.5+V(tilt*.04,0,0),top],[r*.34,r*.26,r*.22],lambda p:wc,(cream,cream),6,line=.7,rings=5)
        lump(M,top+V(0,r*.12,0),V(r,r*.55,r),norm(V(tilt*.8,1,.05)),plum,wc,rng,9,5,.04,1.0)
        for k in range(4):
            a=k*1.7+x*9; keep(M); lump(M,top+V(np.cos(a)*r*.55,r*.55,np.sin(a)*r*.55),V(r*.16,r*.10,r*.16),V(np.cos(a)*.6,1,np.sin(a)*.6),lime,wc,rng,6,4,.0,.2,.6)
    for args in((.02,-.22,.42,.22,.05),(-.22,-.08,.22,.14,-.5),(.24,-.30,.24,.13,.6),(.14,.00,.30,.11,.4),(-.14,-.38,.20,.10,-.3)): shroom(*args)
    def flower(x,z,r,w):
        p=V(x,float(s.surf(V(x*.5,.75,z),V(0,1,0))[1])+.03,z); n=norm(V(x*1.6,1,z*.2))
        a=norm(np.cross(n,V(0,0,1))); bb=np.cross(n,a)
        for k in range(5):
            q=k*np.pi*2/5+x*7; d=a*np.cos(q)+bb*np.sin(q); keep(M); leaf(M,p,norm(d+n*.35),n,r,r*.42,w,pinkw,lime,pinkw,flut=.15,droop=.05,line=.6)
        keep(M); lump(M,p+n*.025,V(r*.28,r*.2,r*.28),n,lime,w,rng,7,4,.0,.4,.7)
    for x,z,r in((-.30,-.30,.13),(.31,-.06,.12),(-.10,.08,.11),(.10,-.44,.10),(-.26,.14,.09),(.20,.22,.10)): flower(x,z,r,wc if z<0 else wr)
    for k,(x,L) in enumerate(((-.07,.55),(.07,.55),(0,.72),(-.04,.46),(.04,.46))):   # a heavy plume of a tail
        t=J["tail1"]+V(x,.0,-.06); w=_one(M,"tail1" if k<2 else "tail2")
        tongue(M,t,V(x*2.0,-.25-.1*(k>2),1),V(x,1,0),L,.14 if k<3 else .10,lambda P,T:np.array([mix(fur,plum,smooth(.55,1.,t)) for t in T]),w,sway=.14,flut=.3)
    finish(M,s,low=.3,stroke=.45)

# ------------------------------------------------------------------ eldroot: an old tree that has closed around a boulder and knocks on it
def eldroot(b,s,J,M,rng):
    main,belly,acc=cols_of(b); bark=mix(main,hexc("#6a4430"),.35); pale=mix(belly,hexc("#c8c4b4"),.4); red=acc; dk=mix(bark,hexc("#120a08"),.55); moss=hexc("#7a8a3a"); amber=hexc("#ffc23a")
    H=V(0,1.03,-.02); G=V(0,.63,-.14)
    for q in(-1,1):    # the trunk parts to hold the stone and closes above and below it
        tube(s,[(q*.10,.30,0),(q*.27,.45,-.02),(q*.31,.66,-.04),(q*.24,.86,-.02),(q*.10,.98,0)],[.16,.13,.13,.14,.16],["root","root","chest","chest"],k=.09)
    s.ell(V(0,.32,0),V(.27,.14,.19),"root","body",.10); s.ell(V(0,.62,.10),V(.26,.34,.13),"chest","body",.10)
    s.ell(H,V(.27,.19,.20),"head","body",.09); s.ell(H+V(0,.14,.02),V(.18,.14,.15),"head","body",.09)
    for q in(-1,1):
        s.cone(H+V(q*.02,.085,-.20),H+V(q*.20,.11,-.14),.050,.062,"head","body",.035)   # a brow of bark, low in the middle
    s.cone(H+V(0,.07,-.20),H+V(0,-.11,-.23),.040,.052,"head","body",.03)
    for q in(-1,1):   # roots for legs: thigh, knee and a foot that spreads
        u,l=("leg0u","leg0l") if q<0 else ("leg1u","leg1l"); hip=J[u]+V(q*.02,.02,0); kn=V(q*.40,.24,-.06); ft=V(q*.40,.07,-.04)
        jleg(s,u,l,hip,kn,ft,.13,.10,.075,names=("body","body","body"))
        for a,L in((-1.1,.28),(-.25,.30),(.7,.26),(1.9,.24),(3.0,.22)):
            e=ft+V(np.sin(a)*L*q,-.05,-np.cos(a)*L); s.cone(ft,(ft+e)*.5+V(0,.005,0),.070,.045,l,"body",.035); s.cone((ft+e)*.5+V(0,.005,0),e,.045,.016,l,"body",.02)
    hands={"arm0":V(-.36,.66,-.45),"arm1":V(.80,.40,-.16)}     # one fist raised to knock on the stone, one hanging
    for name,q in(("arm0",-1),("arm1",1)):
        a=J[name]+V(-q*.04,.02,0); el=J[name+"b"] if q>0 else V(-.70,.70,-.14); h=hands[name]; J[name+"b"][:]=el; s.bones[name+"b"]=(el,name)
        s.ell(a,V(.15,.13,.13),name,"body",.08); jleg(s,name,name+"b",a,el,h,.10,.085,.075,names=("body","body","body"),mid=.5)
        s.ell(h,V(.14,.13,.13),name+"b","fist",.05)
        d=norm(h-el); side=norm(np.cross(d,V(0,0,1)))
        for k in(-1,0,1):
            f0=h+d*.07+side*k*.075; f1=f0+d*(.12 if q>0 else .07)+V(-q*.02,-.04 if q<0 else 0,-.02); s.cone(f0,f1,.048,.024,name+"b","fist",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,bark); fist=part(m,"fist")
        g=np.sin(x*44+np.sin(y*9)*2.5+z*30); c=paint_on(c,smooth(.55,.9,g),dk); c=paint_on(c,smooth(-.6,-.92,g),mix(bark,pale,.30))
        c=paint_on(c,smooth(.45,.85,n[:,1])*smooth(.55,.8,y)*smooth(.9,.2,np.sin(x*19)*np.sin(z*23)+.2),moss)
        c=paint_on(c,fist*smooth(.4,.0,n[:,2]+n[:,1]*.3),pale*.85)
        e=np.minimum(np.linalg.norm(v-(H+V(.11,0,-.18)),axis=1),np.linalg.norm(v-(H+V(-.11,0,-.18)),axis=1)); c=paint_on(c,smooth(.13,.06,e),dk)
        return c
    m=bake(M,s,1900,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    # the boulder it carries, pale, with rings where it has been knocked on; a rim of root grips it
    lump(M,G,V(.245,.235,.22),V(.05,1,.04),pale,wc,rng,16,11,.05,1.0)
    for r,col in((.085,dk),(.045,amber)):
        keep(M); pipe(M,[G+V(np.cos(a)*r-.04,np.sin(a)*r+.01,-.222+r*r*1.8) for a in np.linspace(0,2*np.pi,11)],[.010]*11,lambda p:wc,(col,col),4,glow=.6 if col is amber else 0,line=.2,rings=20)
    for x,y,dx in((.09,-.13,.08),(-.10,.14,-.05)):
        pipe(M,[G+V(x,y,-.20),G+V(x+dx*.6,y-.04,-.21),G+V(x+dx,y+.01,-.18)],[.010,.008,.003],lambda p:wc,(bark,bark),4,line=.2,rings=8)
    for q in(-1,1):
        pipe(M,[V(q*.02,.37,-.17),V(q*.21,.44,-.24),V(q*.27,.66,-.22),V(q*.16,.85,-.22),V(q*.02,.87,-.18)],[.045,.062,.050,.040,.022],lambda p:wc,(bark,dk),7,line=1.0,rings=14)
    # deep old eyes like coals in two knots, and a long mouth line in the bark
    for q in(-1,1):
        p=s.surf(H,norm(V(q*.50,-.02,-.86)));
        faces.eye(M,skin,p,norm(V(q*.30,.02,-1)),.062,amber,"eyes","fierce",H,dk,white=hexc("#ffe2a0"))
    s.bones["eyes"]=(H+V(0,0,-.2),"head")
    for q in(-1,1):   # two bare pale branches, curved like horns, through the crown
        a=H+V(q*.17,.14,.02); pipe(M,[a,a+V(q*.30,.20,.02),a+V(q*.52,.34,-.06),a+V(q*.54,.56,-.16)],[.075,.052,.033,.008],lambda p:wh,(bark,pale),7,line=1.0,rings=14)
        pipe(M,[a+V(q*.40,.27,-.02),a+V(q*.66,.30,-.02),a+V(q*.76,.40,-.05)],[.030,.018,.005],lambda p:wh,(mix(bark,pale,.5),pale),5,line=.8,rings=7)
    # one red crown: a single broad mass, its edge all leaf points
    C=V(0,1.42,.06); crown=mix(red,hexc("#e8481c"),.3); deep=mix(red,hexc("#5a1020"),.5); light=mix(red,hexc("#ffa02a"),.6)
    pipe(M,[H+V(0,.20,.04),C+V(0,-.06,0)],[.12,.09],lambda p:wh,(bark,bark),7,line=.8,rings=4)
    clumps=((0,.10,.02,.33,.23),(-.36,-.01,.02,.24,.17),(.34,.05,.05,.25,.18),(.02,.02,.30,.24,.17),(-.20,.19,.10,.21,.16),(.22,.17,-.14,.20,.15),(-.14,-.02,-.24,.20,.13))
    for i,(dx,dy,dz,R,H_) in enumerate(clumps):
        c=C+V(dx,dy,dz); col=(crown,mix(crown,light,.4),mix(crown,deep,.35))[i%3]
        lump(M,c,V(R,H_,R*.9),V(dx*.3,1,dz*.3),col,wh,rng,10,6,.14,.9)
        for k in range(8):
            a=2*np.pi*k/8+i; o=V(np.cos(a),0,np.sin(a)*.9)
            if np.dot(o[[0,2]],V(dx,dz))<-.02 and i: continue      # no leaves buried inside the neighbours
            p=c+o*R*.82+V(0,(.55 if k%2 else -.25)*H_,0); up_=.75 if k%2 else -.45
            keep(M); leaf(M,p,norm(o+V(0,up_,0)),V(o[0]*.4,1,o[2]*.4),.22+.05*(k%3),.085,wh,col,mix(col,light,.4),deep,flut=.3,droop=.10)
    finish(M,s,low=.3,stroke=.5)

# ------------------------------------------------------------------ borealin: a curl of aurora with a sharp little face
def borealin(b,s,J,M,rng):
    main,belly,acc=cols_of(b); green=mix(main,hexc("#00e08a"),.4); white=belly; pink=acc; night=hexc("#123a52"); teal=hexc("#1aa0a8"); violet=mix(pink,hexc("#7a3ae0"),.55)
    H=V(0,.79,-.06)
    s.ell(H,V(.20,.16,.17),"head","body",.05); s.cone(H+V(0,-.04,-.07),H+V(0,-.11,-.25),.10,.028,"head","body",.06)
    s.cone(H+V(0,-.08,.03),V(0,.56,.02),.085,.11,"chest","body",.06)
    tl=[V(0,.58,.02),J["tail1"]+V(.02,-.04,0),J["tail2"]+V(.06,.04,0),J["tail3"]+V(-.02,.14,-.03),V(.22,.22,.36)]
    for i,(a,c) in enumerate(zip(tl,tl[1:])): s.cone(a,c,(.11,.10,.070,.038)[i],(.10,.070,.038,.006)[i],("chest","tail1","tail2","tail3")[i],"body",.05)
    for q in(-1,1): s.cone(H+V(q*.11,.07,.01),H+V(q*.27,.24,.10),.065,.008,"head","body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,night)
        w=y*17+x*6+z*8; c=paint_on(c,smooth(.50,.30,y),teal); c=paint_on(c,smooth(.3,.8,np.sin(w))*smooth(.66,.55,y),green)
        c=paint_on(c,smooth(.28,.16,y),pink)
        face_=smooth(-.05,-.55,n[:,2])*smooth(.62,.70,y)
        c=paint_on(c,face_,white); c=paint_on(c,face_*smooth(.055,.02,np.abs(y-(H[1]+.01)-np.abs(x)*.45))*smooth(.02,.06,np.abs(x)),pink)
        c=paint_on(c,smooth(.95,1.02,y),night)
        return c
    keep(M); m=bake(M,s,1600,.012,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    # the aurora itself: one sweep of curtain from its shoulder, up and over its head, ending in a long hooked point
    nu,nv=33,6
    def arc(u,v):
        a=-2.05+u*4.0+1.25*smooth(.78,1.,u)          # angle from straight up
        ray=abs(np.sin(u*np.pi*6.5))**4
        R0=.19+.03*u+.20*smooth(.76,1.,u)
        W_=.02+.46*u**1.3*(1-.93*smooth(.74,1.,u)); R1=R0+W_*(1+.60*ray*(1-smooth(.74,.9,u)))
        R=R0+(R1-R0)*v
        return V(np.sin(a)*R*1.08,.80+np.cos(a)*R,.11+.09*np.sin(u*8)*v-.22*smooth(.7,1.,u))
    g=np.array([[arc(u,v) for v in np.linspace(0,1,nv)] for u in np.linspace(0,1,nu)])
    flow=lambda u: grad((green,mix(green,white,.45),green,teal,violet,pink),u)
    cols=np.array([[(white,mix(white,flow(u),.65),flow(u),flow(u),mix(flow(u),violet,.6),mix(pink,violet,.25*(1-u)))[k] for k in range(nv)] for u in np.linspace(0,1,nu)])
    W=np.array([[wmix(M,(("head",float(smooth(.15,.35,u)*(1-.0*u))),("chest",float(1-smooth(.15,.35,u))))) for k in range(nv)] for u in np.linspace(0,1,nu)])
    fl=np.array([[.45*(k/(nv-1))**2 for k in range(nv)] for u in np.linspace(0,1,nu)])
    th=np.array([[.045*(1-k/(nv-1))+.006 for k in range(nv)] for u in np.linspace(0,1,nu)])
    keep(M); sheet(M,g,cols,W,th,glow=.55,flut=fl,line=.7)
    pipe(M,[g[i,0] for i in range(0,nu,2)],[.012,.030,.030,.010],lambda p:wh,(night,night),5,line=.6,rings=24)
    # two hands of light, spread to copy whatever it sees
    for name,q in(("arm0",-1),("arm1",1)):
        w=_one(M,name); a=J[name]+V(-q*.14,0,.02); h=V(q*.46,.60 if q<0 else .74,-.20)
        keep(M); pipe(M,[a,V(q*.30,.52,-.02),V(q*.42,.56 if q<0 else .64,-.12),h],[.065,.045,.026,.040],lambda p,w=w:w,(night,teal,green),7,glow=.2,line=.7,rings=12)
        for d in((q*.9,.55,-.3),(q*1.0,-.05,-.35),(q*.45,-.75,-.4)):
            keep(M); M.crystal(h,norm(V(*d)),.17,.030,name,green,pink,.7,4)
    for k,(x,y,z,r) in enumerate(((-.50,1.02,.0,.030),(.56,.34,.02,.038),(-.34,.34,.10,.024),(.12,1.52,-.02,.026))):
        keep(M); M.crystal(V(x,y-r*1.6,z),V(0,1,0),r*3.2,r,"chest" if y<.9 else "head",white,pink if k%2 else green,1.0,4)
    pts=face(M,s,skin,H,.078,pink,"fierce",aim=(.56,.20,-.80),lidc=night)
    for p in pts: brow(M,skin,p,.078,night,.34,H,1.12)
    smile(M,s,skin,H+V(0,-.04,-.06),-.52,.42,night,.9,.007)
    finish(M,s,low=.2,stroke=.2)

# ------------------------------------------------------------------ wispen: a lit seed that grins from inside a turning wreath of dead leaves
def wispen(b,s,J,M,rng):
    main,belly,acc=cols_of(b); dead=mix(main,hexc("#b0481c"),.3); pale=belly; seed=mix(acc,hexc("#ffd81a"),.35); dk=mix(dead,hexc("#1c0a06"),.6); husk=mix(dead,hexc("#4a2a18"),.5)
    H=V(0,.66,0)
    s.ell(H,V(.22,.22,.21),"head","body",.05); s.cone(H+V(0,.13,0),H+V(.04,.36,.02),.13,.012,"head","body",.09)
    s.ell(H+V(0,-.11,0),V(.17,.13,.16),"chest","body",.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,seed)
        c=paint_on(c,smooth(.12,.02,np.sqrt(x*x+(y-.63)**2))*smooth(-.1,-.6,n[:,2])*.75,WHITE*.98)
        c=paint_on(c,smooth(.80,.96,y),mix(seed,hexc("#ff8a1a"),.6))
        c=paint_on(c,smooth(.55,.49,y-.02*np.abs(np.sin(np.arctan2(x,z)*6))),husk)
        return c
    keep(M); m=s.bake(1100,.012); C=colour(m["v"],m["n"],m); M.add(m["v"],m["f"],m["n"],np.clip(C,0,1),(.55,0),w=m["w"]); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wo=_one(M,"orbit"); wo2=_one(M,"orbit2"); wc=_one(M,"chest")
    for k in range(7):    # its cup: little brown points holding the seed
        a=2*np.pi*(k+.5)/7; o=V(np.sin(a),0,np.cos(a)); leaf(M,H+o*.11+V(0,-.19,0),norm(o*.75+V(0,.68,0)),o,.19,.062,wc,husk,dead,dk,flut=.0,droop=.04)
    M.crystal(H+V(0,-.22,0),V(0,-1,0),.19,.050,"chest",husk,dk,0,5)
    # the wreath: nine curled dead leaves, each one lifting a little lamp at its tip
    for k in range(9):
        a=2*np.pi*k/9; o=V(np.sin(a),0,np.cos(a)); t=V(np.cos(a),0,-np.sin(a))
        base=o*.47+t*-.07+V(0,.31+.25*o[2],0); d=norm(o*.34+t*.55+V(0,.72,0)); L=.40+.09*(k%3)+.06*max(0,o[2])
        col=mix(dead,(hexc("#ff8a20"),hexc("#a82c14"),hexc("#e8541a"))[k%3],.8)
        up=norm(o+V(0,.35,0)); up=norm(up-d*np.dot(up,d)); x=np.cross(d,up); wid=(.10,.80,.52,1.0,.60,.84,.34,.0); T=(0,.14,.30,.42,.58,.70,.85,1.0)
        g=np.array([[base+d*L*t+up*L*(.14*np.sin(np.pi*t)-.10*t*t)+x*k_*L*.25*w_+up*abs(k_)*L*.06*w_+d*(.06*L*abs(k_) if w_>.7 else 0) for k_ in(-1,0,1)] for t,w_ in zip(T,wid)])
        C=np.array([[hexc("#ffb445") if k_==1 else mix(col,dk,.25*t) for k_ in range(3)] for t in T]); C[0]=dk
        keep(M); sheet(M,g,C,np.tile(wo,(8,3,1)),.014,flut=np.array([[.12*t*t]*3 for t in T]),line=.5,under=C*.75)
        tip=base+d*L-up*L*.10
        keep(M); lump(M,tip,V(.030,.040,.030),d,seed if k%3 else pale,wo,rng,7,5,.0,.4,1.0)
    for k in range(5):
        a=2*np.pi*k/5+.4; p=V(np.sin(a)*.70,.72+.20*np.sin(k*2.6),np.cos(a)*.70)
        keep(M); M.crystal(p+V(0,-.04,0),V(0,1,0),.09,.024,"orbit2",seed,pale,1.0,4)
    pts=face(M,s,skin,H,.085,hexc("#e8481c"),"fierce",aim=(.46,.10,-.88),lidc=dk)
    for p in pts: brow(M,skin,p,.085,dk,.36,H,1.10)
    # a wide crooked grin with two little points
    smile(M,s,skin,H,-.44,.42,dk,.85,.011)
    for q in(-1,1):
        p,n=on(s,H,(q*.17,-.40,-1)); M.crystal(p+n*.004,norm(V(0,-1,-.25)),.045,.016,"head",WHITE*.96,WHITE,.4,3)
    finish(M,s,low=.2,stroke=.25)

# ------------------------------------------------------------------ fumara: a moth whose four wings are half-burnt pages
def fumara(b,s,J,M,rng):
    main,belly,acc=cols_of(b); paper=mix(main,hexc("#e8d8b4"),.45); ash=belly; ember=acc; char=hexc("#241a1e"); hot=hexc("#ffd04a"); ink=mix(ash,paper,.25)
    H=V(0,.78,-.38)
    s.ell(V(0,.67,-.16),V(.13,.13,.17),"chest","body",.05); s.ell(H,V(.17,.15,.14),"head","body",.04)
    ab=[V(0,.66,-.06),J["tail1"],J["tail2"],J["tail3"],V(0,.33,.82)]
    for i,(a,c) in enumerate(zip(ab,ab[1:])): s.cone(a,c,(.10,.12,.095,.050)[i],(.12,.095,.050,.008)[i],("root","tail1","tail2","tail3")[i],"tail",.05)
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(-q*.05,.03,0); kn=V(q*.30,.46,(-.36,-.14)[i//2]); ft=V(q*.22,.20,(-.48,-.18)[i//2]); J[l][:]=kn; s.bones[l]=(kn,u)
        jleg(s,u,l,hip,kn,ft,.040,.028,.011)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,ash); leg=part(m,"leg")
        c=paint_on(c,part(m,"tail")*smooth(.5,.8,np.sin(z*30)),paper); c=paint_on(c,smooth(.58,.74,z),ember); c=paint_on(c,leg,mix(ash,char,.4)); c=paint_on(c,leg*smooth(.30,.20,y),ember)
        c=paint_on(c,(1-leg)*smooth(-.4,-.8,n[:,2])*smooth(.66,.74,y),mix(paper,WHITE,.2))
        return c
    m=bake(M,s,650,.011,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    # four pages: nearly square, lined with faded writing, charred along the torn edges, the char still alight
    nu,nv=9,11
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        for hind in(0,1):
            g=np.zeros((nu,nv,3)); C=np.zeros((nu,nv,3)); W=np.zeros((nu,nv,len(M.names)))
            x1=1.08 if not hind else .82
            for k,v in enumerate(np.linspace(0,1,nv)):
                torn=x1*(1-.13*abs(np.sin(k*2.3+hind*1.7+q))-.05*(k%2))
                for i,u in enumerate(np.linspace(0,1,nu)):
                    x=.08+(torn-.08)*u
                    if not hind: lead,trail,y=-.30-.16*u,.02+.06*u+(.04 if i%2 else 0)*(k==nv-1),.80+.46*u+.30*v*u**.5
                    else: lead,trail,y=-.04+.10*u,.28+.40*u+(.05 if i%2 else 0)*(k==nv-1),.72-.06*u+.20*v*u**.5
                    g[i,k]=(q*x,y,lead+(trail-lead)*v)
                    edge_=i>=nu-2 or (k==nv-1) or (hind and i==nu-3 and k%3==0)
                    line_=(k%2==1 and 2<=k<=nv-3 and 1<=i<=nu-4 and (i*7+k*3+hind)%9!=0)
                    c=paper if k>1 else mix(paper,WHITE,.3)
                    if line_: c=ink
                    if i==nu-3 or (k==nv-2): c=mix(paper,hexc("#9a5a2a"),.75)      # scorched brown before the black
                    if edge_: c=char
                    if i==0 or (k==0): c=char if not hind else ash
                    C[i,k]=c
                    a=float(smooth(.0,.30,u)); bb=float(smooth(.42,.70,u))
                    W[i,k]=wmix(M,(("chest",1-a),(w0,a*(1-bb)),(w0b,a*bb)))
            keep(M); sheet(M,g,C,W,.022,glow=.10,flut=np.array([[.20*(i/(nu-1))**2 for k in range(nv)] for i in range(nu)]),line=.9)
            lead_=[g[i,0] for i in range(nu)]
            pipe(M,lead_,[.040,.030,.012],lambda p,pts=lead_,W=W:W[int(np.argmin([np.linalg.norm(p-a) for a in pts])),0],(char,char),5,line=.8,rings=12)
            rim=[g[nu-1,k] for k in range(nv)]+[g[i,nv-1] for i in range(nu-2,0,-1)]
            rw=[W[nu-1,k] for k in range(nv)]+[W[i,nv-1] for i in range(nu-2,0,-1)]
            keep(M); pipe(M,rim,[.016]*len(rim),lambda p,pts=rim,W=rw:W[int(np.argmin([np.linalg.norm(p-a) for a in pts]))],(ember,hot,ember),3,glow=1.0,flut=.15,line=.15,rings=len(rim)*3//2)
            for i,k,r in(((5,3,.065),) if not hind else ((4,7,.050),)):     # a hole still burning
                n_=norm(np.cross(g[i+1,k]-g[i,k],g[i,k+1]-g[i,k])); n_=n_ if n_[1]>0 else -n_
                for sg in(1,-1):
                    for rr,col,gl,lift in((r*1.35,ember,1.0,.016),(r*.85,char,0.,.022)):
                        keep(M); lump(M,g[i,k]+n_*sg*lift*.6,V(rr,.008,rr*.85),n_,col,W[i,k],rng,9,4,.25,.0,gl)
    # a collar of ash fluff, curled feelers, and eyes like two coals
    for k in range(9):
        a=-2.4+k*.6; o=V(np.sin(a),np.cos(a),0)
        tongue(M,H+V(0,-.02,.09)+o*.08,V(o[0]*.5,o[1]*.5,1),o,.24 if k%2 else .18,.070,lambda P,T:np.array([mix(paper,ash,smooth(.5,1.,t)) for t in T]),wc if k%3 else wh,sway=.20,flut=.2,line=.7)
    for q in(-1,1):
        p=[H+V(q*.07,.12,-.04),H+V(q*.16,.32,-.14),H+V(q*.32,.42,-.14),H+V(q*.42,.34,-.10),H+V(q*.37,.27,-.09)]
        pipe(M,p,[.022,.018,.015,.012,.007],lambda x:wh,(char,char),5,line=.5,rings=15)
        import locks
        sp=locks.Spine(p)
        for u in(.25,.38,.50,.62): M.crystal(sp.at(u),norm(V(q*.2,-1,0)),.075,.012,"head",char,ash,0,3)
        keep(M); lump(M,p[-1],V(.028,.028,.028),V(0,1,0),ember,wh,rng,7,5,.0,.3,1.0)
    pts=face(M,s,skin,H,.078,ember,"fierce",aim=(.56,.08,-.82),lidc=char)
    for p in pts: brow(M,skin,p,.078,char,.32,H,1.10)
    finish(M,s,low=.3,stroke=.3)

HAND=dict(forgrun=forgrun,morblight=morblight,eldroot=eldroot,borealin=borealin,wispen=wispen,fumara=fumara)
