"""Species with a silhouette of their own: what each crab carries, how each ray and worm is told apart."""
import numpy as np
from sculpt import V, norm, mix, hexc
import grove, drift, locks

INK=V(.13,.07,.09); CREAM=V(1,.95,.82)

def ring(M,c,R,r,bone,col,axis=V(0,1,0),seg=18,sides=6,squash=1.,glow=0.,c1=None):
    a=norm(np.cross(axis,V(.21,.13,.97))); b=np.cross(norm(axis),a)
    M.tube([np.asarray(c)+a*np.cos(q)*R+b*np.sin(q)*R*squash for q in np.linspace(0,2*np.pi,seg+1)],[r]*(seg+1),bone,col,col if c1 is None else c1,sides,glow=glow)

def lathe(M,c,prof,bone,cols,axis=V(0,1,0),seg=16,glow=0.,line=.9):
    """a turned solid: prof is (radius, height) from bottom to top, one colour per step"""
    axis=norm(axis); a=norm(np.cross(axis,V(.21,.13,.97))); b=np.cross(axis,a); c=np.asarray(c,float); P=[];N=[];C=[]
    for i,(r,h) in enumerate(prof):
        p0,p1=prof[max(i-1,0)],prof[min(i+1,len(prof)-1)]; dr,dh=p1[0]-p0[0],p1[1]-p0[1]
        for k in range(seg):
            q=2*np.pi*k/seg; o=a*np.cos(q)+b*np.sin(q); P.append(c+o*r+axis*h); N.append(norm(o*dh-axis*dr+o*1e-3)); C.append(cols[min(i,len(cols)-1)])
    F=[]
    for i in range(len(prof)-1):
        for k in range(seg):
            x,y=i*seg+k,i*seg+(k+1)%seg; F+=[(x,y,x+seg),(y,y+seg,x+seg)]
    P=np.array(P); N=np.array(N); F=np.array(F); M.add(P,M._orient(P,F,N),N,np.clip(np.array(C),0,1),(glow,0),bone,line=line)

def bell(M,c,r,h,bone,col,axis=V(0,1,0)):
    lite=mix(col,CREAM,.45); axis=norm(axis); c=np.asarray(c,float)
    lathe(M,c,[(r*1.18,0),(r,h*.14),(r*.78,h*.45),(r*.68,h*.75),(r*.45,h*.93),(r*.02,h)],bone,[lite,col,col,col,lite,lite],axis,14)
    ring(M,c+axis*h*.02,r*1.14,r*.09,bone,col*.75,axis,14,5); M.ball(c+axis*h*1.05,r*.17,bone,lite,0,7,5); M.ball(c-axis*h*.05,r*.3,bone,col*.55,0,8,5)

# ---- crabs: each carries its own house
def crab(M,s,A,b,main,belly,acc,G,rng,sf):
    bid=b["id"]; F=set(b["visual"]["features"]); dark=mix(main,INK,.35)
    def lump(c,R,col,bone="root",n=6,moss=None,cuts=5,p=2.5,**kw):
        B=grove.Boulder(np.asarray(c),V(*R),rng,cuts=cuts,p=p); B.add(M,col,bone,n,moss=moss,**kw); return B
    if bid=="slagor":   # a walking scrapheap: plates, a cog and pipes
        iron=hexc("#7f8a96"); rust=hexc("#b4632f"); brass=hexc("#d9a441")
        lump((0,.66,.1),(.36,.17,.32),mix(main,INK,.25),p=3.5)
        for x,y,z,rx,ry,rz,col in((-.2,.82,.0,.17,.05,.15,iron),(.18,.86,.18,.19,.055,.16,rust),(-.06,.93,.22,.15,.05,.14,brass),(.22,.80,-.04,.12,.04,.12,iron)):
            lump((x,y,z),(rx,ry,rz),col,n=3,p=4.5,cuts=4)
        c=V(-.16,1.04,.16); ax=norm(V(-.5,.55,-.65)); ring(M,c,.14,.042,"root",brass,ax,18,6); 
        a=norm(np.cross(ax,V(.21,.13,.97))); bb=np.cross(ax,a)
        for k in range(8): o=a*np.cos(k*np.pi/4)+bb*np.sin(k*np.pi/4); M.tube([c+o*.14,c+o*.23],[.038,.03],"root",brass,brass*.85,5)
        for q in range(3): o=a*np.cos(q*np.pi/3)+bb*np.sin(q*np.pi/3); M.tube([c-o*.13,c+o*.13],[.018,.018],"root",brass*.8,brass*.8,4)
        for p0,p1,r in((V(.16,.86,.2),V(.34,1.18,.26),.055),(V(.02,.9,.3),V(.05,1.12,.44),.04)):
            M.tube([p0,p1],[r,r],"root",iron*.8,iron,8); ring(M,p1,r,r*.3,"root",mix(iron,CREAM,.35),norm(p1-p0),12,5); M.ball(p1,V(r*.7,r*.3,r*.7),"root",acc,.8,8,4)
    elif bid=="quagclaw":   # a mossy stone on its back and a boot from the collection
        lump((0,.70,.12),(.40,.22,.34),mix(main,hexc("#77727a"),.65),n=8,moss=hexc("#6f9a3a"),cuts=8)
        lea=hexc("#a9512f"); c=V(.10,.88,.12); ax=norm(V(.22,1,.1))
        lathe(M,c,[(.085,0),(.082,.12),(.092,.24),(.108,.27)],"root",[lea,lea,lea,mix(lea,CREAM,.5)],ax,12)
        M.ball(c+ax*.262,V(.085,.02,.085),"root",INK,0,10,4)
        M.tube([c+V(0,.04,0),c+V(.0,.03,-.11),c+V(-.01,.035,-.19)],[.085,.075,.062],"root",lea,lea,9); M.ball(c+V(-.01,.035,-.19),.062,"root",lea,0,9,6)
        ring(M,c+V(0,-.015,-.07),.10,.02,"root",lea*.55,V(0,1,0),14,5,1.4)
        for i in range(3): M.tube([c+ax*(.09+.05*i)+V(-.06,0,-.07),c+ax*(.11+.05*i)+V(.06,0,-.07)],[.009,.009],"root",CREAM,CREAM,4)
        for q in(-1,1): M.ball(V(q*.09,.6,-.34),V(.035,.07,.03),"chest",CREAM,0,7,5)
    elif bid=="mudpin":   # a crusted dome of dried fen clay with a sprig growing in it
        clay=mix(main,hexc("#c2a276"),.72)
        B=lump((0,.70,.11),(.33,.26,.30),clay,n=8,cuts=3,p=2.2)
        for pts in((V(-.2,.9,-.4),V(-.4,.6,-.3),V(-.35,.35,-.6),V(-.7,.2,-.5)),(V(.3,.9,.1),V(.5,.55,.25),V(.3,.4,.65),V(.6,.15,.6)),(V(.1,.7,-.7),V(.45,.6,-.5),V(.75,.45,-.4))):
            B.crack(M,clay*.62,"root",list(pts),rng,.045,0.)
        for x,z,h in((-.04,.14,.26),(.08,.06,.18),(-.14,.0,.14)):
            p=B.on(norm(V(x,1,z-.1))); M.tube([p-V(0,.03,0),p+V(x*.3,h,0)],[.016,.01],"root",hexc("#5f7f35"),hexc("#8fbf4a"),5)
            for q in(-1,1): M.blade(p+V(x*.3,h-.01,0),norm(V(q,.7,0)),V(0,0,-1),h*.55,h*.2,"root",hexc("#6f9a3a"),hexc("#b7df62"),0,.3,curl=.2,shape="leaf")
    elif bid=="cobblet":   # moved into a teacup from the drowned city
        china=hexc("#f1ead8"); blue=hexc("#3f68b8"); ax=norm(V(-.12,1,.42)); c=V(0,.60,.10)
        lathe(M,c,[(.14,0),(.15,.04),(.27,.12),(.32,.24),(.33,.31),(.335,.36),(.35,.47),(.315,.475),(.29,.40)],"root",[china,china,china,china,blue,china,china,blue,mix(china,INK,.25)],ax,20)
        M.ball(c+ax*.40,V(.29,.03,.29),"root",hexc("#5a3a30"),0,16,4)
        a=norm(np.cross(ax,V(0,0,1))); a=a if a[0]>0 else -a
        M.tube([c+ax*.40+a*.33,c+ax*.38+a*.47,c+ax*.26+a*.5,c+ax*.16+a*.40,c+ax*.16+a*.28],[.035,.038,.038,.034,.03],"root",blue,blue,8)
    elif bid=="clangour":   # three bronze bells from the drowned city
        bronze=hexc("#c08a3e"); lump((0,.66,.1),(.40,.14,.33),mix(main,INK,.2),moss=hexc("#4f8f6a"),p=3.)
        bell(M,V(0,.76,.18),.17,.34,"root",bronze,V(0,1,.12))
        for q in(-1,1): bell(M,V(q*.25,.73,.05),.11,.22,"root",mix(bronze,hexc("#5fae92"),.35 if q>0 else .1),V(q*.45,1,-.05))
    elif bid=="campanox":   # an entire belfry
        stone=hexc("#cdbfa4"); roof=mix(main,INK,.1); gold=hexc("#e2b14a")
        lump((0,.67,.12),(.42,.15,.34),stone*.82,p=4.,cuts=3)
        def tower(x,z,w,h,y):
            for i,(sx,sz) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
                M.tube([V(x+sx*w,y,z+sz*w),V(x+sx*w*.92,y+h,z+sz*w*.92)],[w*.24,w*.2],"root",stone,mix(stone,CREAM,.3),7)
            lathe(M,V(x,y+h,z),[(w*1.45,0),(w*1.5,w*.28),(w*1.2,w*.34)],"root",[stone,CREAM*.93,stone],seg=8)
            lathe(M,V(x,y+h+w*.34,z),[(w*1.45,0),(w*.95,w*.55),(w*.5,w*1.35),(w*.08,w*2.4)],"root",[roof,mix(roof,acc,.2),mix(roof,acc,.4),acc],seg=8)
            bell(M,V(x,y+h*.28,z),w*.62,h*.58,"root",gold)
            M.ball(V(x,y+h+w*2.8,z),w*.2,"root",acc,.9,7,5)
        tower(0,.17,.16,.42,.76)
        for q in(-1,1): tower(q*.29,.05,.07,.2,.74)
    elif bid=="skulkrab":   # its shell has grown the face of whatever it saw last
        pale=mix(main,CREAM,.25); B=lump((0,.74,.13),(.36,.31,.27),pale,n=8,cuts=2,p=2.3)
        for q in(-1,1):
            lump((q*.24,1.04,.14),(.085,.17,.06),pale*.93,n=4,cuts=2)
            c=B.on(norm(V(q*.42,.22,-.85)),.004)
            M.ball(c,V(.085,.115,.025),"root",INK,0,14,8); M.ball(c+V(-q*.012,-.012,-.022),V(.026,.04,.012),"root",acc,1.,9,6)
        B.strip(M,[V(x,-.28+.16*x*x*(1 if i%2 else 0)-.06*(i%2),-.85) for i,x in enumerate(np.linspace(-.45,.45,9))],.045,(INK,INK,INK),"root",.008)

# ---- rays: markings laid on the upper side of the wings
def ray(M,s,A,b,main,belly,acc,G,rng,sf):
    bid=b["id"]; up=V(0,1,0)
    def lay(pts,width,col,bone,glow=0.,lift=.012,taper=True):
        P=[];C=[];n=len(pts); pts=[np.asarray(p,float) for p in pts]
        for i,p in enumerate(pts):
            t=norm(pts[min(i+1,n-1)]-pts[max(i-1,0)]); x=norm(np.cross(t,up)); w=width*(np.sin(np.pi*(i+.5)/n) if taper else 1)
            for q in(-1,0,1):
                o=p+x*q*w; o=V(o[0],.45,o[2]); P.append(sf(o,up)+V(0,lift,0)); C.append(mix(col,CREAM,.3) if q==0 else col)
        F=[]
        for i in range(n-1):
            for j in range(2): a=i*3+j; F+=[(a,a+1,a+3),(a+1,a+4,a+3)]
        P=np.array(P); N=np.tile(up,(len(P),1)); M.add(P,M._orient(P,np.array(F),N),N,np.array(C),(glow,0),bone,line=0.)
    def arc(cx,cz,R,a0,a1,k=12): return [V(cx+np.cos(a)*R,.45,cz+np.sin(a)*R) for a in np.linspace(a0,a1,k)]
    for i,q in enumerate((-1,1)):
        w,wb=f"wing{i}",f"wing{i}b"
        if bid=="veyla":   # calm rings, like ripples spreading outward
            c=(q*.46,.02)
            for R,col,g in((.20,acc,G*.5+.3),(.115,mix(acc,CREAM,.5),.2),(.04,acc,.8)): lay(arc(c[0],c[1],R,0,2*np.pi,19 if R>.1 else 9),.022 if R>.05 else .035,col,w,g,taper=False)
        elif bid=="nimbray":   # forked lightning running to the tips
            gold=hexc("#ffd84a")
            lay([V(q*x,.45,z) for x,z in((.22,-.14),(.42,.10),(.50,-.04),(.66,.14))],.04,gold,w,.9)
            lay([V(q*x,.45,z) for x,z in((.62,.08),(.80,.20),(.86,.12),(1.04,.23))],.03,gold,wb,.9)
        else:   # sandrel: broad sandy chevrons
            for k,(x,col) in enumerate(((.24,acc),(.46,mix(belly,CREAM,.3)),(.68,acc))):
                lay([V(q*(x-.06),.45,-.22+k*.05),V(q*(x+.02),.45,-.1+k*.05),V(q*(x+.09),.45,.04+k*.05),V(q*(x+.05),.45,.17+k*.04),V(q*(x-.01),.45,.28+k*.03)],.052,col,w)
    if bid=="veyla":   # a trailing veil and two long lures that bring the calm
        veil=mix(acc,CREAM,.35)
        for i,q in enumerate((-1,1)):
            for k in range(5):
                x=.14+k*.16; bn=f"wing{i}" if x<.6 else f"wing{i}b"; p=V(q*x,.45,.36-.02*k if x<.6 else .36); p=sf(V(p[0],.45,.12),V(0,0,1))-V(0,0,.04)
                M.blade(p,norm(V(q*.25,-.08,1)),up,.30-.02*k,.085,bn,mix(main,veil,.4),veil,G*.3,.9,curl=.12,th=.1,shape="feather")
            p=V(q*.1,.62,-.48); P=drift.path([p,p+V(q*.12,.28,-.08),p+V(q*.3,.34,.08),p+V(q*.42,.20,.22)],10)
            drift.strand(M,P,(.022,.015,.01,.008),.6,up,"head",main,acc,.4,.5,5,line=.3); M.ball(P[-1],.055,"head",mix(acc,CREAM,.4),1.,10,7)
    elif bid=="nimbray":   # storm cloud riding on its back
        cl=hexc("#dfe4f2")
        for x,y,z,r in((0,.62,.14,.15),(-.14,.58,.06,.11),(.15,.58,.08,.115),(.03,.60,.32,.11),(-.09,.56,.27,.085)):
            grove.puff(M,V(x,y,z),(r,r*.8,r),"root",(mix(main,cl,.45),cl,V(1,1,1)),rng,3,.12,G*.15)
    else:   # sandrel: one tall sail that cuts the sand
        sail=hexc("#e8743a")
        for k,(z,h,w) in enumerate(((-.12,.34,.10),(.04,.52,.13),(.22,.36,.11),(.37,.22,.08))):
            M.blade(V(0,.50,z),norm(V(0,1,.45)),V(1,0,0),h,w,"root" if z>-.1 else "chest",mix(main,sail,.45),sail,G*.3,.15,curl=.1,th=.12,shape="leaf")

# ---- worms
def worm(M,s,A,b,main,belly,acc,G,rng,sf,nearbone):
    bid=b["id"]; H=np.asarray(A["head"]); hr=A["head_r"]; bk=[np.asarray(q) for q in A["back"]]
    def mouth(y,w,curve,col=INK,r=.012,z=-1):
        pts=[sf(H,norm(V(x*w,y+curve*(x*x-.5),z)))+V(0,0,-.008) for x in np.linspace(-1,1,9)]
        M.tube(pts,list(np.sin(np.linspace(.35,np.pi-.35,9))*r*hr/.2),"head",col,col,5)
        return pts
    def sucker(rad,col):
        p=sf(H,norm(V(0,-.35,-1))); ring(M,p+V(0,0,-.012),rad,rad*.42,"head",col,V(0,-.3,-1),14,6); M.ball(p,V(rad*.7,rad*.7,.03),"head",INK,0,10,6)
    if bid=="sluve":   # a fen leech: round sucker mouth and a frilled ribbon along the back
        sucker(hr*.27,mix(belly,hexc("#ff8a9a"),.55))
        path=[H+V(0,hr*.6,.06)]+bk
        for i in range(12):
            u=i/11; q=np.array([np.interp(u*(len(path)-1),range(len(path)),[p[k] for p in path]) for k in range(3)]); p=sf(q,V(0,1,0))
            M.blade(p-V(0,.04,0),norm(V(0,1,.55)),V(1,0,0),.20-.07*u,.10,nearbone(p),mix(main,acc,.3),acc,G*.4,.6,curl=.15,th=.1,shape="leaf")
    elif bid=="silgrit":   # drags its little sand tube
        mouth(-.36,.2,.12)
        sand=hexc("#dcc08a"); cols=(sand,mix(sand,CREAM,.35),mix(sand,hexc("#8a6a4a"),.4),sand,mix(sand,acc,.3))
        P=[bk[-3]+V(0,.03,0),bk[-2]+V(0,.02,0),bk[-1]+V(0,.02,.02),bk[-1]+V(-.02,.02,.3)]
        bones=("root","tail1","tail2","tail2")
        for i in range(3):
            a,c=P[i],P[i+1]; d=norm(c-a); L=np.linalg.norm(c-a); r=.37-.055*i
            for k in range(2):
                o=a+d*L*k*.5; rr=r-.02*k; col=cols[(i*2+k)%5]
                lathe(M,o,[(rr*.9,-.02),(rr*1.08,L*.06),(rr,L*.3),(rr*.9,L*.52)],bones[i],[col*.8,col,col,col*.92],d,13)
                for j in range(3):
                    q=rng.uniform(0,6.28); e=norm(np.cross(d,V(np.cos(q),np.sin(q),.2))); M.ball(o+d*L*.2+e*rr,.035,bones[i],cols[(j+k)%5],0,6,4)
    elif bid=="lumlet":   # a glow-worm: lantern tail and beaded threads
        mouth(-.34,.22,.2)
        t=bk[-1]+V(0,.52,-.06); lite=mix(acc,CREAM,.3)
        M.tube([bk[-1]+V(0,-.02,-.08),bk[-1]+V(0,.2,.1),bk[-1]+V(0,.36,.04),t+V(0,-.1,0)],[.08,.05,.038,.032],"tail2",main,mix(main,acc,.4),8)
        M.ball(t,V(.17,.17,.19),"tail2",lite,1.,16,10); ring(M,t+V(0,0,-.06),.165,.022,"tail2",mix(main,INK,.2),V(0,.25,1),16,5)
        for k in range(5):
            u=(k+.5)/5; a=(k%2)*2-1; o=bk[1]*(1-u)+bk[3]*u; p=sf(o,norm(V(a,-.15,0))); e=p+V(a*(.13+.05*(k%3)),0,.02)
            P=drift.path([p,e,V(e[0]+a*.02,.16,e[2]),V(e[0]+a*.03,.06,e[2]+.02)],7)
            drift.strand(M,P,(.008,.006,.005,.005),1.,V(a,0,0),nearbone(p),mix(acc,CREAM,.6),acc,.6,.7,4,line=0.)
            for j in(3,6): M.ball(P[j],.026 if j==6 else .018,nearbone(p),acc,1.,7,5)
    elif bid=="furrowmaw":   # a broad snow-plough lip and a fringe of sieve bristles
        c=sf(H,norm(V(0,-.45,-1))); lip=mix(belly,CREAM,.2)
        M.ball(c+V(0,-.03,-.04),V(hr*.82,hr*.2,hr*.42),"head",lip,0,18,9,lip*.75)
        for i,x in enumerate(np.linspace(-1,1,11)):
            p=c+V(x*hr*.68,-.06,-hr*.36*np.sqrt(max(0,1-x*x*.7))-.04)
            M.blade(p,norm(V(x*.25,-1,-.1)),V(0,0,-1),.14+.03*(i%2),.028,"head",CREAM*.92,mix(CREAM,acc,.35),0,.4,curl=.1,th=.3,rings=3,shape="feather")
        for q in(-1,1): M.ball(sf(H,norm(V(q*.22,-.08,-1))),V(.03,.022,.02),"head",INK,0,7,5)
    elif bid=="vexulon":   # it lies open: a wide gape ringed with stones for teeth
        c=sf(H,norm(V(0,-.3,-1)))+V(0,0,-.01); W,Hh=hr*.78,hr*.50
        M.ball(c+V(0,0,.05),V(W,Hh,.1),"head",hexc("#2a0f1a"),0,20,10)
        M.ball(c+V(0,-Hh*.4,.0),V(W*.55,Hh*.35,.07),"head",mix(acc,hexc("#c2405a"),.75),.15,14,7)
        lipc=mix(main,belly,.45)
        M.tube([c+V(np.cos(a)*W,np.sin(a)*Hh,-.04*abs(np.sin(a))) for a in np.linspace(0,2*np.pi,25)],[hr*.11]*25,"head",lipc,lipc,8)
        for i,x in enumerate((-.66,-.34,0,.34,.66)):
            for sg,L in((1,.34),(-1,.24)):
                p=c+V(x*W,sg*Hh*np.sqrt(1-x*x)*.86,-.07); M.tube([p,p+V(0,-sg*hr*L*(1.25 if abs(x)==.66 else .8),-.03)],[hr*.085,.006],"head",CREAM,CREAM*.85,7)
    elif bid=="slimarch":   # fungus grows wherever it has been
        mouth(-.4,.24,.06)
        caps=(hexc("#e8743a"),hexc("#f0c24a"),hexc("#d9506a"))
        for i,(u,side,r) in enumerate(((.05,.15,.19),(.3,-.55,.14),(.5,.45,.17),(.68,-.2,.13),(.84,.35,.10),(.95,-.4,.08),(.22,.7,.09))):
            q=np.array([np.interp(u*(len(bk)-1),range(len(bk)),[p[k] for p in bk]) for k in range(3)]); d=norm(V(side,1,.1)); p=sf(q,d); bn=nearbone(p); top=p+d*r*1.15
            M.tube([p-d*.04,top],[r*.3,r*.24],bn,CREAM*.9,CREAM,7); col=caps[i%3]
            lathe(M,top-d*r*.12,[(r*.28,0),(r*1.02,-r*.02),(r,r*.14),(r*.66,r*.46),(r*.05,r*.62)],bn,[CREAM*.85,col*.8,col,col,mix(col,CREAM,.3)],d,12)
            for k in range(3): a=k*2.1+i; M.ball(top+d*r*.38+V(np.cos(a)*r*.55,0,np.sin(a)*r*.55),V(r*.13,r*.08,r*.13),bn,CREAM,0,6,4)

# ---- motes: one clear face, and company that circles well below it
def cluster(M,s,A,b,main,belly,acc,G,rng,sf):
    bid=b["id"]; H=np.asarray(A["head"]); hr=A["head_r"]; O=np.asarray(A["orbit"]); lite=mix(acc,CREAM,.35)
    def wing(q,c0,c1,up):
        p=sf(H,V(q,-.15,.25)); P=[p,p+V(q*.16,up,.06),p+V(q*.34,up*1.3,.14),p+V(q*.45,up*.8,.24)]
        drift.strand(M,drift.path(P,9),(.02,.08,.12,.09,.012),.12,V(0,0,-1),"chest",c0,c1,.25,.8,8,line=.5)
    if bid=="wispen":   # a firefly of the fungus woods: a toadstool hat, leaf wings and a lantern tail
        top=sf(H,V(0,1,.12))-V(0,.07,0); cap=mix(main,hexc("#e0542a"),.55)
        lathe(M,top,[(hr*.5,0),(hr*1.5,-.01),(hr*1.42,.075),(hr*1.0,.19),(hr*.5,.255),(.01,.28)],"head",[CREAM*.9,mix(cap,CREAM,.25),cap,cap,cap,mix(cap,CREAM,.2)],V(0,1,.2),18)
        for a,h,r in((0.3,.13,.045),(2.0,.19,.035),(3.6,.10,.05),(5.2,.2,.03),(4.4,.22,.035)):
            rr=np.interp(h,(.075,.19,.255),(hr*1.42,hr*1.0,hr*.5)); M.ball(top+V(np.cos(a)*rr,h-.02,np.sin(a)*rr*.95+h*.2),V(r,r*.6,r),"head",CREAM,.15,9,5)
        for q in(-1,1): wing(q,hexc("#7a8f38"),hexc("#c9e266"),.13)
        t=V(0,H[1]-hr*1.2,.17)
        M.tube([sf(H,V(0,-.8,.5))-V(0,-.04,0),t+V(0,.07,0)],[.09,.06],"chest",main,mix(main,acc,.4),8)
        M.ball(t,V(.13,.15,.13),"chest",mix(acc,CREAM,.2),1.,16,10); ring(M,t+V(0,.07,0),.11,.028,"chest",mix(main,INK,.25),V(0,1,0),16,6)
    else:   # mirrit: it stands in its own mirror, and a paler twin hangs beneath
        c=H+V(0,hr*.05,hr*.75); ax=V(0,0,1); frame=mix(acc,CREAM,.2)
        ring(M,c,hr*1.45,.05,"head",frame,ax,28,8)
        M.ball(c+V(0,0,.02),V(hr*1.45,hr*1.45,.022),"head",mix(main,CREAM,.65),.25,28,6)
        for k in range(8):
            a=k*np.pi/4+np.pi/8; d=V(np.cos(a),np.sin(a),0)
            M.crystal(c+d*hr*1.45,d,(.2,.12)[k%2],.05,"head",mix(acc,main,.3),lite,.5,5)
        t=V(0,H[1]-hr*1.6,.04)
        M.ball(t,V(hr*.55,hr*.36,hr*.5),"chest",mix(main,CREAM,.55),.35,16,9)
        for q in(-1,1): M.ball(t+V(q*hr*.2,.01,-hr*.46),V(.022,.028,.012),"chest",INK,0,8,5)
    for k in range(4):
        a=2*np.pi*(k+.5)/4; p=O+V(np.cos(a)*.56,-.3+.05*(k%2),np.sin(a)*.42)
        M.ball(p,.042,"orbit",lite,1.,10,7)
        for j in range(3): d=V(np.cos(j*2.1),np.sin(j*2.1),0); M.crystal(p+d*.03,d,.055,.014,"orbit",lite,CREAM,.9,4)

# ---- beetles: six builds, no two alike
def beetle(M,s,A,b,main,belly,acc,G,rng,sf):
    bid=b["id"]; H=np.asarray(A["head"]); hr=A["head_r"]; dark=mix(main,INK,.35)
    def lump(c,R,col,bone="root",n=7,cuts=4,p=2.4,glow=0.):
        B=grove.Boulder(np.asarray(c),V(*R),rng,cuts=cuts,p=p); B.add(M,col,bone,n,glow=glow); return B
    def seam(B,col,glow=0.):
        B.strip(M,[V(0,np.sin(a),np.cos(a)) for a in np.linspace(2.6,.2,9)],.035,(col,col,col),"root",.006,glow,taper=False)
    if bid=="pumiro":   # a pumice raft it rides on: flat keel, bow and stern curled up
        stone=hexc("#e8ddc8")
        B=lump((0,.74,.2),(.36,.16,.46),stone,p=3.)
        for sg,z in((1,.62),(-1,-.2)):
            P=drift.path([V(0,.76,z-sg*.14),V(0,.82,z+sg*.04),V(0,.97,z+sg*.1),V(0,1.07,z+sg*.02)],8); drift.strand(M,P,(.12,.1,.065,.025),.7,V(0,1,0),"root",stone,mix(stone,acc,.5),0,0,8,line=.8)
        for i in range(11):
            d=norm(V(np.cos(i*2.4)*.8,.75,np.sin(i*2.4)*.8)); p=B.on(d,.002); r=.028+.022*rng.random(); M.ball(p,V(r,r*.5,r),"root",mix(stone,hexc("#8a6a58"),.55),0,8,4)
        ring(M,V(0,.73,.2),.37,.028,"root",acc,V(0,1,0),24,6,1.27,.6)
    elif bid=="obsidune":   # black glass: tall keeled ridge and one long blade of a horn
        glass=mix(main,hexc("#4b3a6a"),.45); lump((0,.80,.22),(.41,.29,.50),glass,cuts=12,p=2.8)
        for i,(z,h) in enumerate(((-.1,.28),(.13,.5),(.38,.38),(.6,.2))):
            M.crystal(V(0,1.0-.04*abs(i-1.5),z),norm(V(0,1,.45)),h,.09,"root",glass,acc,.45,4)
        for q in(-1,1): M.crystal(V(q*.28,.92,.3),norm(V(q*.8,.8,.3)),.24,.07,"root",glass,mix(acc,CREAM,.3),.45,4)
        P=drift.path([H+V(0,hr*.7,-hr*.5),H+V(0,hr*1.5,-hr*1.2),H+V(0,hr*2.4,-hr*1.25),H+V(0,hr*3.0,-hr*.6)],10)
        drift.strand(M,P,(.075,.065,.045,.004),.4,V(1,0,0),"head",glass,mix(acc,CREAM,.4),.5,0,6,line=.9)
    elif bid=="sootick":   # a soot bead: wing cases lifted like a lid over a glowing back
        M.ball(V(0,.82,.2),V(.3,.27,.33),"root",mix(acc,CREAM,.15),.8,18,11)
        soot=hexc("#3a3440")
        for q in(-1,1):
            B=lump((q*.3,1.02,.22),(.17,.085,.36),soot,cuts=1,p=2.2)
            for d in((V(q*.3,1,-.3),V(q*.1,1,.45))): M.ball(B.on(norm(d),.002),V(.05,.02,.05),"root",mix(main,CREAM,.3),0,10,4)
        for i,(y,z,r) in enumerate(((1.22,.55,.085),(1.38,.68,.06),(1.5,.82,.04))): M.ball(V((i%2-.5)*.08,y,z),r,"root",mix(soot,CREAM,.25+.15*i),0,10,7)
    elif bid=="rollek":   # rides behind a great rolled ball of damp sand
        sand=hexc("#d8b67a"); c=V(0,1.02,.34)
        M.ball(c,V(.42,.42,.42),"root",sand,0,22,14,sand*.78)
        for k,ax in enumerate((V(.2,1,.25),V(1,.3,-.2),V(.15,.25,1))): ring(M,c,.415,.018,"root",mix(sand,hexc("#8a6440"),.5),norm(ax),30,5)
        for i in range(14): y=1-2*(i+.5)/14; rr=np.sqrt(1-y*y); a=i*2.4; M.ball(c+V(np.cos(a)*rr,y,np.sin(a)*rr)*.41,.034,"root",mix(sand,CREAM,.4),0,6,4)
        for q in(-1,1): M.tube([V(q*.24,.6,-.05),V(q*.42,.98,.08),V(q*.34,1.2,.16)],[.05,.038,.026],"chest",dark,dark,7)
    elif bid=="tumbarok":   # it carries the tower it builds
        clay=mix(acc,hexc("#d9b184"),.5); lump((0,.76,.22),(.38,.2,.46),main,p=3.)
        y=.9
        for i,(w,h) in enumerate(((.27,.22),(.215,.2),(.16,.19))):
            lathe(M,V(0,y,.24),[(w*1.04,0),(w,h*.2),(w*.86,h*.85),(w*.97,h*.9),(w*.97,h),(w*.7,h*1.02)],"root",[clay*.75,clay,clay,mix(clay,CREAM,.35),mix(clay,CREAM,.35),INK],V(0,1,.1),14)
            for a in((-.5,.9,2.5) if i<2 else (-.3,)):
                o=V(np.sin(a),0,-np.cos(a)); M.ball(V(0,y+h*.5,.24+h*.05)+o*w*.9,V(.038,.062,.038),"root",INK,0,9,6)
            y+=h*.98
        for x,z in((-1,-1),(1,-1),(1,1),(-1,1)): M.ball(V(x*.09,y+.03,.24+z*.09+.06),V(.038,.06,.038),"root",clay,0,7,5)
    else:   # zappeg: a tuning fork of a snout, a current jumping across it
        lump((0,.80,.22),(.32,.27,.40),main,cuts=1,p=2.2)
        for q in(-1,1):
            B=grove.Boulder(V(q*.17,.93,.3),V(.14,.12,.34),rng,cuts=0,p=2.2); B.add(M,mix(main,acc,.3),"root",5)
            M.tube([H+V(q*hr*.3,hr*.62,-hr*.55),H+V(q*hr*.75,hr*1.3,-hr*.95),H+V(q*hr*.8,hr*2.45,-hr*1.1)],[.05,.038,.036],"head",dark,mix(dark,acc,.5),8)
            M.ball(H+V(q*hr*.8,hr*2.55,-hr*1.1),.058,"head",acc,1.,10,7)
        y=H[1]+hr*2.55; M.tube([V(x,y+dy,H[2]-hr*1.1) for x,dy in zip(np.linspace(-hr*.75,hr*.75,7),(0,.06,-.03,.05,-.05,.04,0))],[.013]*7,"head",CREAM,CREAM,4,glow=1)

# ---- long necks: a frill from crown to shoulder, and a soft dewlap under the throat
def sauro(M,s,A,b,main,belly,acc,G,rng,sf):
    H=np.asarray(A["head"]); hr=A["head_r"]; nk=[np.asarray(q) for q in A["neck"]]; bk=[np.asarray(q) for q in A["back"]]
    path=locks.Spine([H+V(0,0,hr*.5),nk[1]*.5+nk[0]*.5+V(0,0,.04),nk[0],bk[0],bk[1]])
    n=12
    for i in range(n):
        u=.03+.9*i/(n-1); o=path.at(u); t=path.tan(u); d=norm(np.cross(V(1,0,0),t)); d=d if d[1]+d[2]>0 else -d
        p=sf(o,d); h=.075+.11*np.sin(np.pi*(i+1.5)/(n+2)); bn="head" if u<.08 else "neck" if u<.6 else "chest"
        M.blade(p-d*.03,norm(d+t*.75),V(1,0,0),h*1.25,h*.55,bn,mix(main,acc,.35),mix(acc,CREAM,.2),G*.3,.1,curl=.12,th=.22,shape="leaf")
    if b["id"]=="orrowen":   # mapped as a hill: turf, a few stones and little trees ride on its back
        c=(bk[0]+bk[1])*.5+V(0,A["body_r"]*.62,.12); turf=hexc("#8cb84e")
        B=grove.Boulder(c,V(.34,.22,.46),rng,cuts=3,p=2.2); B.add(M,hexc("#a89878"),"root",7,moss=turf)
        for x,z,h in((-.1,.14,.36),(.14,.3,.26),(-.04,-.14,.22),(.17,-.02,.16)):
            p=B.on(norm(V(x*2.5,1,z*1.6-.1))); M.tube([p-V(0,.03,0),p+V(0,h*.55,0)],[.028,.017],"root",hexc("#7a5236"),hexc("#8d6a46"),6)
            grove.puff(M,p+V(0,h*.75,0),(h*.34,h*.32,h*.34),"root",(hexc("#4f8a3a"),hexc("#79b04a"),hexc("#c6e079")),rng,3,.3)

# ---- spiders: what rides on the abdomen
def spider(M,s,A,b,main,belly,acc,G,rng,sf):
    bid=b["id"]; bk=[np.asarray(q) for q in A["back"]]; mid=bk[1]; lite=mix(acc,CREAM,.4)
    up=lambda dx,dz: sf(mid,norm(V(dx,1,dz)))
    if bid=="vashqar":   # a crimson hourglass and a crown of hooked silk spines
        for z,sg in((-.25,1),(.3,-1)):
            c=up(0,z); M.blade(c+V(0,.012,-sg*.11),V(0,.05,sg),V(0,1,0),.2,.11,"root",acc*.7,acc,.5,0,curl=.0,th=.12,shape="spike")
        for i in range(10):
            a=i*np.pi/5+.3; p=sf(mid,norm(V(np.cos(a)*.85,.55,np.sin(a)*.85))); d=norm(p-mid)
            M.tube([p-d*.03,p+d*.11+V(0,.05,0),p+d*.17+V(0,.16,0),p+d*.12+V(0,.23,0)],[.035,.026,.015,.003],"root",mix(main,acc,.3),acc,6)
    elif bid=="auroweft":   # bright thread streaming off it like the aurora
        M.ball(up(0,.1),V(.13,.06,.16),"root",lite,.8,12,7)
        for i,x in enumerate((-.16,-.05,.07,.17)):
            p=up(x*2,.45); col=(acc,hexc("#62d8ff"),hexc("#c58bff"),acc)[i]
            P=drift.path([p,p+V(x*.8,.3,.18),p+V(x*1.8,.18+.05*i,.48),p+V(x*1.2,.42,.74),p+V(x*2.2,.3,.95)],13)
            drift.strand(M,P,(.02,.05,.06,.045,.006),.15,V(0,1,0),"root",col,mix(col,CREAM,.5),.9,.9,6,line=.2)
    elif bid=="rimelid":   # its frozen lid, hinged open, with icicles along the rim
        ice=hexc("#bfe6f4"); c=up(0,.15); h=c+V(0,.02,.2); ax=norm(V(0,.55,-.83)); ctr=h+norm(V(0,.83,.55))*.25
        lathe(M,ctr,[(.01,-.045),(.27,-.03),(.28,0),(.23,.05),(.1,.085),(.01,.095)],"root",[ice*.8,ice*.85,ice,mix(ice,acc,.25),ice,CREAM],V(0,-.5,.87),18)
        for k in range(9):
            a=np.pi*(k/8); o=ctr+V(np.cos(a)*.27,-np.sin(a)*.27*.87,-np.sin(a)*.27*.5); M.crystal(o,V(0,-1,0),.07+.04*(k%2),.022,"root",ice,CREAM,.2,4)
    elif bid=="hushling":   # pretends to be a knot of old web
        for k,ax in enumerate((V(.3,1,.2),V(1,.2,.4),V(.2,.3,1),V(.8,.8,-.3))):
            ring(M,mid+V(0,.02,0),.37*b["visual"]["bulk"]**.4,.008,"root",CREAM*.9,norm(ax),24,4)
    elif bid=="teelo":   # round dew floats on its back
        for x,z,r in((0,.05,.11),(-.2,.3,.07),(.19,.34,.08)):
            p=up(x*2.2,z); M.ball(p+V(0,r*.5,0),r,"root",mix(acc,CREAM,.35),.2,14,9); M.ball(p+V(-r*.35,r*1.1,-r*.45),r*.22,"root",V(1,1,1),.6,6,4)

# ---- serpents and lizards
def serpent(M,s,A,b,main,belly,acc,G,rng,sf,nearbone):
    bid=b["id"]; H=np.asarray(A["head"]); hr=A["head_r"]; bk=[np.asarray(q) for q in A["back"]]
    if bid=="sluvereth":   # a broad frilled hood, and lily pads from the mats it coils under
        c=H+V(0,-hr*.15,hr*.55)
        for k in range(9):
            a=-.55+k*(np.pi+1.1)/8; d=V(np.cos(a),np.sin(a),.22); L=hr*(1.35+.35*(k%2==0))
            M.blade(c,norm(d),V(0,0,-1),L,hr*.46,"head",mix(main,acc,.15),acc,G*.5,.25,curl=.06,th=.1,rings=5,shape="leaf")
        pad=hexc("#4f9a5a")
        for p,r in((bk[2],.2),(bk[4],.17),(bk[5],.12)):
            q=sf(p,V(0,1,0))+V(0,.012,0); bn=nearbone(q)
            lathe(M,q,[(r,0),(r*.96,.018),(r*.55,.028),(.01,.03)],bn,[pad*.8,mix(pad,CREAM,.3),pad,pad*.9],seg=15)
        q=sf(bk[2],V(0,1,0))+V(0,.05,0)
        for k in range(7): a=k*2*np.pi/7; M.blade(q,norm(V(np.cos(a),.75,np.sin(a))),V(0,1,0),.14,.055,nearbone(q),CREAM,hexc("#ff9ac0"),.2,.1,curl=.2,th=.15,shape="leaf")
    else:   # nettix: looks like a vine with fruit on it
        green=hexc("#5f9a3c"); pts=[sf(H,V(0,1,.3))]+[sf(p,V((i%2*2-1)*.7,.7,0)) for i,p in enumerate(bk)]
        M.tube([p+V(0,.012,0) for p in pts],[.022]*len(pts),"chest",green*.8,green,6)
        for i,p in enumerate(pts[1:6]):
            sd=(i%2*2-1); bn=nearbone(p)
            M.blade(p,norm(V(sd,.55,.25)),V(0,1,0),.24-.02*i,.095,bn,green,hexc("#b4d85a"),0,.5,curl=.2,th=.1,rings=5,shape="leaf")
            f=p+V(-sd*.09,.04,.05)
            for d in(V(0,0,0),V(.06,-.035,.02),V(-.02,-.05,-.05)): M.ball(f+d,.052,bn,hexc("#d8344a"),.1,10,7); M.ball(f+d+V(-.015,.025,-.04),.012,bn,V(1,.85,.85),.3,5,4)

def lizard(M,s,A,b,main,belly,acc,G,rng,sf,nearbone):
    bid=b["id"]; H=np.asarray(A["head"]); hr=A["head_r"]; bk=[np.asarray(q) for q in A["back"]]
    if bid=="grimharn":   # waits so long that moss grows on it and a frog sits on its brow
        turf=hexc("#6f9440")
        for p,r in((bk[0],.2),(bk[1],.24),(bk[2],.17)):
            q=sf(p,V(0,1,0)); grove.puff(M,q+V(0,.0,0),(r*1.15,r*.36,r*1.1),nearbone(q),(turf*.7,turf,mix(turf,CREAM,.35)),rng,3,.1)
        green=hexc("#8fd455"); t=sf(H,V(0,1,.1))+V(0,.055,0)
        M.ball(t,V(.11,.075,.1),"head",green,0,14,9,mix(green,CREAM,.5))
        for q in(-1,1):
            e=t+V(q*.058,.072,-.045); M.ball(e,.038,"head",CREAM,.1,10,7); M.ball(e+V(q*.004,.004,-.033),.018,"head",INK,0,8,5)
            M.ball(t+V(q*.1,-.045,-.04),V(.05,.022,.06),"head",green*.8,0,8,5)
    else:   # prickwin: a water barrel on its back, in bloom
        skin=hexc("#4f9a5c"); c=sf(bk[1],V(0,1,0))+V(0,.17,.02)
        for k in range(9):
            a=k*2*np.pi/9; M.ball(c+V(np.cos(a)*.085,0,np.sin(a)*.085),V(.085,.21,.085),"root",mix(skin,CREAM,.12*(k%2)),0,9,8,skin*.7)
            for y in(-.03,.08): p=c+V(np.cos(a)*.17,y,np.sin(a)*.17); M.crystal(p,norm(V(np.cos(a),.25,np.sin(a))),.06,.008,"root",CREAM,CREAM,.1,3)
        for p,r,col in((c+V(0,.23,0),.11,hexc("#ff6f9c")),(c+V(.13,.13,.05),.06,hexc("#ffd447")),(c+V(-.12,.11,-.09),.055,hexc("#ffd447"))):
            for k in range(7): a=k*2*np.pi/7; M.blade(p,norm(V(np.cos(a),.55,np.sin(a))),V(0,1,0),r,r*.42,"root",mix(col,CREAM,.25),col,.15,.2,curl=.15,th=.15,shape="leaf")
            M.ball(p+V(0,r*.25,0),r*.28,"root",hexc("#ffe27a"),.5,8,5)
