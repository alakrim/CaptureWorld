"""Hand-rebuilt beasts, continued: the ring seahorses, the bellows blobs, the pumice beetles, the moulds and the weir golem."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, tuft, shape, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge, wing


def on(s,c,d):
    """a point of the sculpted skin seen from c along d, with its normal"""
    p=s.surf(V(*c),norm(V(*d))); return p,norm(s.grad(p[None])[0])

def fan(M,o,dirs,lens,side,w,cols,edgec,thick=.012,glow=0.,flut=.4,scal=.82,struts=True):
    """a webbed fin: struts from one root with skin scalloped between them, a second colour outside and a drawn rim"""
    D=[norm(V(*d)) for d in dirs]; R=[]; L=[]
    for i in range(len(D)):
        R.append(D[i]); L.append(lens[i])
        if i<len(D)-1: R.append(norm(D[i]+D[i+1])); L.append((lens[i]+lens[i+1])*.5*scal)
    T=(0,.55,.80,1.0); g=np.array([[o+d*l*t for d,l in zip(R,L)] for t in T]); n=len(R)
    C=np.array([[cols[0] if i<2 else cols[1] for k in range(n)] for i in range(4)]); C[0]=mix(cols[0],cols[1],.3)
    sheet(M,g,C,np.tile(w,(4,n,1)),thick,glow=glow,flut=np.array([[flut*t*t]*n for t in T]),line=.9)
    edge(M,g[-1],[w]*n,thick*.9+.004,edgec,flut)
    if struts:
        for k in range(0,n,2): pipe(M,[g[0,k],g[1,k],g[3,k]+(g[3,k]-g[2,k])*.15],[thick*1.2,thick*.9,thick*.4],lambda p:w,(edgec,edgec),4,flut=flut*.6,line=.4,rings=7)

# ------------------------------------------------------------------ ringlit and tethrane: a pot belly and a tail that closes into a ring
def seahorse(M,s,J,b,rng,colr,H,k,neck,belly_r):
    s.ell(J["chest"]+V(0,-.05,-.02),V(.20,.24,belly_r)*k,"chest","body",.10); s.ell(J["root"]+V(0,-.02,.0),V(.15,.17,.16)*k,"root","body",.09)
    tube(s,[J["chest"]+V(0,.08*k,.0),J["neck"]+V(0,.04,.05),H-V(0,.07*k,-.03)],[.135*k,neck*k,.105*k],"neck",k=.07)
    s.ell(H,V(.185,.180,.180)*k,"head","body",.05)
    tip=H+V(0,-.06,-.40)*k; s.cone(H+V(0,-.03,-.10)*k,tip,.092*k,.050*k,"head","snout",.05); s.ell(tip,V(.066,.064,.050)*k,"head","snout",.03)
    pts=[J["root"]+V(0,-.06,.02),J["tail1"]+V(0,-.10,.06),J["tail2"],J["tail3"],J["tail4"],J["tail5"],J["tail5"]+V(0,.11,.035)*k]
    bones=["root","tail1","tail2","tail3","tail4","tail5"]
    for i in range(6): s.cone(pts[i],pts[i+1],(.135,.115,.093,.077,.064,.053,.040)[i]*k,(.135,.115,.093,.077,.064,.053,.040)[i+1]*k,bones[i],"tail",.025)
    def colour(v,n,m):
        c=cmap(m,colr[0]); y=v[:,1]; tail=part(m,"tail")
        front=smooth(-.15,-.55,n[:,2])*smooth(.15*k,.09*k,np.abs(v[:,0]))*smooth(H[1]-.05*k,H[1]-.16*k,y)*(1-tail*smooth(.20,.10,y))
        c=paint_on(c,front,colr[1])
        rib=smooth(.55,.85,np.sin(y*62/k)); c=paint_on(c,front*rib*.45,mix(colr[0],colr[1],.35))
        ringd=np.sin((np.linalg.norm(v-J["chest"],axis=1))*44/k); c=paint_on(c,tail*smooth(.35,.7,ringd),colr[2])
        c=paint_on(c,part(m,"snout")*smooth(tip[2]+.07*k,tip[2],v[:,2]),mix(colr[0],hexc("#5a1c28"),.4))
        return c
    return tip,colour

def ringlit(b,s,J,M,rng):
    main,belly,acc=cols_of(b); coral=mix(main,hexc("#ff6a4a"),.25); deep=mix(coral,hexc("#6a1a34"),.5); cream=mix(belly,WHITE,.15); teal=mix(acc,hexc("#2fb8c0"),.3)
    H=V(0,1.10,-.05); k=1.0
    tip,colour=seahorse(M,s,J,b,rng,(coral,cream,teal),H,k,.095,.25)
    m=bake(M,s,2400,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    # a little crown of five round-tipped points
    for x,z,L in((0,-.02,.22),(.085,.03,.17),(-.085,.03,.17),(.12,.11,.12),(-.12,.11,.12)):
        p,n=on(s,H,(x*4,1,z*5)); d=norm(n+V(x*1.5,.6,z))
        pipe(M,[p-n*.02,p+d*L*.6,p+d*L],[.042,.022,.014],lambda q:wh,(teal,teal),5,line=.6,rings=6)
        lump(M,p+d*(L+.015),V(.030,.030,.030),d,cream,wh,rng,8,5,.0,.5,.25)
    for q in(-1,1):   # star fins at the cheeks and a pair on the back
        fan(M,H+V(q*.15,-.04,.05),[(q*.7,.6,.4),(q*1,.05,.35),(q*.7,-.55,.4)],[.20,.24,.18],V(0,0,1),wh,(teal,cream),deep)
        fan(M,J["chest"]+V(q*.12,.08,.13),[(q*.55,.75,.6),(q*.8,.15,.8),(q*.55,-.45,.75)],[.34,.36,.24],V(0,0,1),wc,(teal,mix(teal,cream,.55)),deep)
    for i in range(5):
        p,n=on(s,V(0,.93-.13*i,.02),(0,.15,1)); w_=wc if i<3 else _one(M,"root")
        lump(M,p+n*.012,V(.036,.050,.036),n,cream,w_,rng,7,5,.05,.5,.15)
    for x,y,r in((.10,.78,.030),(.15,.66,.022),(.13,.92,.020),(.09,.55,.022)):
        for q in(-1,1):
            p,n=on(s,V(0,y,.0),(q,0,.25)); up=norm(V(0,1,0)-n*n[1]); xx=np.cross(up,n)
            shape(M,skin,p,xx,up,n,[(np.cos(a)*r,np.sin(a)*r) for a in np.linspace(0,2*np.pi,8,endpoint=False)],cream,"chest",.006)
    pts=face(M,s,skin,H,.082,teal,"bright",aim=(.80,.10,-.56),lidc=deep*.6)
    for p in pts: brow(M,skin,p,.082,deep*.8,-.12,H,1.3)
    faces.stroke(M,skin,[tip+V(x,-.035+8*x*x,-.05) for x in np.linspace(-.04,.04,6)],V(0,0,-1),.007,"head",deep*.5)
    finish(M,s,low=.3,stroke=.3)

def tethrane(b,s,J,M,rng):
    main,belly,acc=cols_of(b); red=mix(main,hexc("#c4263c"),.3); deep=mix(red,hexc("#35061e"),.55); cream=mix(belly,WHITE,.1); teal=acc
    H=V(0,1.27,-.09); k=1.08
    tip,colour=seahorse(M,s,J,b,rng,(red,cream,teal),H,k,.095,.24)
    m=bake(M,s,2400,.017,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wn=_one(M,"neck")
    # the marshal's crest: a tall red sail from brow to nape, teal at the edge
    fan(M,H+V(0,.11,.03),[(0,.90,-.45),(0,1,.02),(0,.82,.55),(0,.50,.86),(0,.05,1)],[.46,.62,.50,.40,.30],V(1,0,0),wh,(red,teal),cream,.022,glow=.12,flut=.3,scal=.80)
    for q in(-1,1):
        fan(M,H+V(q*.16,-.03,.04),[(q*.55,.55,.65),(q*.8,.0,.6),(q*.6,-.5,.6)],[.25,.30,.21],V(0,0,1),wh,(teal,cream),deep)
        fan(M,J["chest"]+V(q*.13,.06,.12),[(q*.6,.80,.4),(q*.95,.30,.55),(q*.85,-.25,.65),(q*.5,-.70,.6)],[.55,.52,.42,.28],V(0,0,1),wc,(red,teal),cream,.016)
    # a high frilled collar, two rows like a marshal's sash
    for row,(y,L,c1) in enumerate(((.98,.20,cream),(.88,.25,teal))):
        for i in range(13):
            a=2*np.pi*i/13; p,n=on(s,(0,y,.0),(np.sin(a),0,-np.cos(a)))
            leaf(M,p,norm(n*.8+V(0,-.8,0)),norm(n+V(0,.6,0)),L*(1-.25*max(0,-np.cos(a))),.058,wn if row==0 else wc,deep if row else red,c1,deep,flut=.35,droop=-.02)
    for i in range(5):
        p,n=on(s,V(0,.94-.14*i,.02),(0,.15,1)); w_=wc if i<3 else _one(M,"root")
        leaf(M,p-n*.01,norm(n+V(0,.55,0)),V(1,0,0),.22-.022*i,.055,w_,cream,teal,deep,flut=.2,droop=-.08,line=1.0)
    pts=face(M,s,skin,H,.078,hexc("#ffc23a"),"proud",aim=(.80,.10,-.56),lidc=deep*.8)
    for p in pts: brow(M,skin,p,.078,cream,.35,H,1.28)
    faces.stroke(M,skin,[tip+V(x,-.038,-.05) for x in np.linspace(-.04,.04,6)],V(0,0,-1),.007,"head",deep*.5)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ squeel and dirgebell: living bellows with a round singing mouth
def mouth(M,skin,c,r,h,bone,lip,dark,tongue):
    """a wide open O: a lip ring, a dark throat and a tongue"""
    p,n=c; up=norm(V(0,1,0)-n*n[1]); x=np.cross(up,n); A=np.linspace(0,2*np.pi,14,endpoint=False)
    shape(M,skin,p,x,up,n,[(np.cos(a)*r*1.28,np.sin(a)*h*1.28) for a in A],lip,bone,.010)
    shape(M,skin,p,x,up,n,[(np.cos(a)*r,np.sin(a)*h) for a in A],dark,bone,.018)
    shape(M,skin,p,x,up,n,[(np.cos(a)*r*.66,-h*.42+np.sin(a)*h*.40) for a in A],tongue,bone,.025)

def pleats(s,y0,R,n,step,bone,squash=.62):
    for i in range(n): s.ell(V(0,y0+step*i,0),V(R[i],step*squash,R[i]*.92),bone[i],"bellows",.018)

def squeel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rose=mix(main,hexc("#ff7a9c"),.3); deep=mix(rose,hexc("#6a1a48"),.5); cream=belly; navy=acc
    pleats(s,.075,(.33,.29,.24),3,.095,["root","root","chest"])
    H=V(0,.64,-.01); s.ell(H,V(.43,.40,.41),"head","body",.05); s.ell(V(0,.45,0),V(.20,.14,.20),"chest","body",.05)
    for q in(-1,1): s.ell(V(q*.21,.06,-.26),V(.13,.07,.16),"root","foot",.025)
    def colour(v,n,m):
        c=cmap(m,rose); y=v[:,1]; be=part(m,"bellows")
        c=paint_on(c,smooth(.40,.33,y),mix(rose,cream,.55)); c=paint_on(c,be*smooth(.1,.7,-np.cos((y-.075)/.095*2*np.pi)),navy)
        c=paint_on(c,smooth(-.3,-.75,n[:,2])*smooth(.62,.50,y)*smooth(.36,.46,y),cream)
        c=paint_on(c,part(m,"foot"),navy)
        for q in(-1,1): c=paint_on(c,smooth(.10,.05,np.linalg.norm(v-V(q*.31,.56,-.27),axis=1))*.75,deep)
        for p,r in(((-.20,1.0,.12),.075),((.17,.98,.20),.06),((.0,.82,.40),.09),((-.33,.72,.24),.055),((.35,.66,.20),.05)):
            c=paint_on(c,smooth(r,r*.7,np.linalg.norm(v-V(*p),axis=1)),mix(cream,rose,.25))
        return c
    m=bake(M,s,2500,.019,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    for q in(-1,1):
        # round ears like two soft dishes
        d=norm(V(q*.82,.62,0)); p,n=on(s,H,d); c=p+d*.13
        for off,r,col,dep in((0.,.175,rose,.055),(-.040,.115,navy,.030),(-.052,.060,mix(navy,rose,.5),.022)):
            lump(M,c+V(0,0,off),V(r,r,dep),V(0,1,0),col,wh,rng,13,7,.0,.9 if off==0 else .3)
        a,_=on(s,H,(q*.30,1,-.18)); pts=[a-V(0,.02,0),a+V(q*.04,.24,-.05),a+V(q*.17,.38,-.02)]
        pipe(M,pts,[.028,.019,.016],lambda p:wh,(rose,navy),5,line=.6,rings=9)
        lump(M,pts[-1]+V(q*.035,.015,0),V(.062,.062,.062),V(q,.4,0),navy,wh,rng,9,6,.0,.8)
        M.ball(pts[-1]+V(q*.05,.035,-.045),.020,"head",hexc("#ffb8d0"),.6,6,4)
        leaf(M,V(q*.38,.52,-.06),norm(V(q*1,-.35,-.25)),V(0,1,0),.24,.085,wh,rose,deep,deep,flut=.4,droop=.08)
    pts=face(M,s,skin,H,.105,navy,"bright",aim=(.42,.28,-.86),lidc=deep*.6)
    for p in pts: brow(M,skin,p,.105,deep,-.15,H,1.28)
    mouth(M,skin,on(s,H,(0,-.20,-1)),.110,.090,"head",deep,hexc("#2a0a24"),hexc("#ff6a84"))
    finish(M,s,low=.35,stroke=.3)

def dirgebell(b,s,J,M,rng):
    main,belly,acc=cols_of(b); wine=mix(main,hexc("#7a2458"),.3); deep=mix(wine,hexc("#160418"),.5); blush=belly; cyan=acc
    pleats(s,.20,(.40,.36,.30),3,.11,["root","chest","chest"])
    H=V(0,.74,0); s.ell(H,V(.47,.42,.43),"head","body",.06); s.ell(V(0,.50,0),V(.22,.16,.22),"chest","body",.06)
    for q in(-1,1): s.ell(V(q*.42,.66,.07),V(.18,.14,.15),"head","body",.08)
    def colour(v,n,m):
        c=cmap(m,wine); y=v[:,1]; be=part(m,"bellows")
        c=paint_on(c,smooth(.86,1.1,y),deep)
        c=paint_on(c,smooth(-.15,-.65,n[:,2])*smooth(.82,.64,y),blush)
        c=paint_on(c,be,blush); c=paint_on(c,be*smooth(.1,.7,-np.cos((y-.20)/.11*2*np.pi)),deep)
        for p in((-.22,1.08,-.14),(.22,1.08,-.14),(0,1.15,.08),(-.26,.95,.30),(.26,.95,.30),(0,.82,.43)):
            c=paint_on(c,smooth(.055,.032,np.linalg.norm(v-V(*p),axis=1)),cyan)
        return c
    m=bake(M,s,2000,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    for q in(-1,1):
        # tall ears with a dark rim and a pale inside
        base,_=on(s,H,(q*.45,1,.0)); pts=[base-V(0,.04,0),base+V(q*.13,.27,.0),base+V(q*.24,.52,.03),base+V(q*.27,.72,.10)]
        g=np.array([[p+V(t,0,0)*w_ for t in np.linspace(-1,1,5)] for p,w_ in zip(pts,(.09,.15,.11,.006))])
        C=np.array([[wine if abs(t)>.6 else blush for t in np.linspace(-1,1,5)] for i in range(4)]); C[-1]=deep; C[0]=wine
        g[:,1:4,2]+=.045; sheet(M,g,C,np.tile(wh,(4,5,1)),.035,line=.9,under=np.tile(mix(wine,blush,.25),(4,5,1)))
        for col_ in(0,4): edge(M,g[:,col_],[wh]*4,.018,deep,0.)
        # two skin sails on struts
        yy=lambda u,v:.86+.62*np.sin(u*2.2)*.7-.80*v*(1-u*.62)
        lead=lambda u:float(np.interp(u,(0,.35,.7,1),(-.14,-.18,.00,.16)))
        trail=lambda u:float(np.interp(u,(0,.35,.7,1),(.55,.42,.32,.24)))
        col=lambda u,v,x,z:cyan if v>.80 else blush if v>.55 else mix(wine,blush,.18)
        g,W=wing(M,q,.36,2.05,lead,trail,yy,col,mix(wine,blush,.62),deep,nu=13,nv=8,scal=.04,teeth=4,thick=.12,flut=.45,root="head",at=(.0,.20,.42,.62))
        for i in(3,6,9,12):
            edge(M,g[i,:],W[i,:],.020,deep,.3)
        # antennae arching forward
        a,_=on(s,H,(q*.20,.85,-.55)); ap=[a,a+V(q*.05,.24,-.20),a+V(q*.12,.28,-.44)]
        pipe(M,ap,[.026,.017,.014],lambda p:wh,(wine,deep),5,line=.6,rings=9)
        lump(M,ap[-1]+V(q*.01,-.02,-.03),V(.055,.075,.055),V(0,1,0),cyan,wh,rng,9,6,.0,.5,.8)
    # streaming tentacles with lit tips
    for i,a in enumerate(np.linspace(0,2*np.pi,7,endpoint=False)):
        o=V(np.sin(a)*.24,.17,-np.cos(a)*.22); d=V(np.sin(a),0,-np.cos(a)); L=.60+.16*(i%2)
        pts=[o,o+d*.12+V(0,-L*.35,.05),o+d*.06+V(0,-L*.68,.14),o+d*.16+V(0,-L*.90,.26)]
        pipe(M,pts,[.060,.040,.024,.012],lambda p:wr,(wine,blush,cyan),6,glow=.2,flut=.8,line=.8,rings=12)
        lump(M,pts[-1],V(.030,.040,.030),V(0,1,0),cyan,wr,rng,7,5,.0,.3,.8)
    pts=face(M,s,skin,H,.098,cyan,"calm",aim=(.44,.22,-.86),lidc=deep)
    for p in pts: brow(M,skin,p,.098,blush,.10,H,1.28)
    mouth(M,skin,on(s,H,(0,-.34,-1)),.13,.085,"head",deep,hexc("#12041a"),cyan)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ pumiro and obsidune: six-legged stone rowers
def insect_leg(s,J,i,T,footx,foot_y=.06):
    """a fat thigh out to a high knee, a shin down to the ground"""
    u,l=f"leg{i}u",f"leg{i}l"; a=J[u]; k=J[l]; q=np.sign(a[0]); z=(-1,0,1)[i//2]
    f=V(q*footx,foot_y,k[2]+z*.10*T); mid=(a+k)*.5+V(0,.03*T,0)
    s.cone(a,mid,.075*T,.095*T,u,"leg",.03); s.cone(mid,k,.095*T,.052*T,u,"leg",.02); s.ell(k,V(.062,.062,.062)*T,l,"knee",.012)
    s.cone(k,(k+f)*.5+V(q*.03*T,0,0),.050*T,.040*T,l,"leg",.015); s.cone((k+f)*.5+V(q*.03*T,0,0),f,.040*T,.046*T,l,"leg",.015)
    return f,V(q,0,z*.25)

def pumiro(b,s,J,M,rng):
    main,belly,acc=cols_of(b); pumice=mix(main,hexc("#f4e6cf"),.4); shade=mix(pumice,hexc("#8a6a5c"),.5); dk=mix(belly,hexc("#2e1c28"),.25); ember=mix(acc,hexc("#ff6a1a"),.35); yellow=hexc("#ffd35a")
    s.ell(V(0,.45,.08),V(.32,.17,.37),"root","body",.09); s.ell(V(0,.47,-.22),V(.27,.17,.22),"chest","body",.09)
    H=V(0,.56,-.50); s.ell(H,V(.245,.215,.200),"head","body",.06)
    feet=[insect_leg(s,J,i,1.25,.80) for i in range(6)]
    def colour(v,n,m):
        c=cmap(m,dk); c=paint_on(c,part(m,"knee"),ember); c=paint_on(c,smooth(.16,.05,v[:,1]),ember)
        c=paint_on(c,smooth(.56,.66,v[:,1])*smooth(-.3,-.42,v[:,2]),mix(dk,ember,.25))
        return c
    m=bake(M,s,1750,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    for i,(f,d) in enumerate(feet):
        w_=_one(M,f"leg{i}l"); dd=norm(d)
        lump(M,f+dd*.07+V(0,-.025,0),V(.095,.040,.165),V(0,1,0),ember,w_,rng,9,5,.0,.9)
    # one great float of pumice: a tall rounded loaf pitted with glowing holes
    C=V(0,.55,.13); R=V(.55,.40,.56)
    lump(M,C,R,V(0,1,0),pumice,wr,rng,22,13,.035,1.0)
    ring=[V(np.sin(a)*R[0]*.99,C[1]-.09,C[2]+np.cos(a)*R[2]*.99) for a in np.linspace(0,2*np.pi,23)]
    pipe(M,ring,[.040]*23,lambda p:wr,(shade,shade),6,line=.6,rings=45)
    seam=[C+V(0,np.cos(a)*R[1]*1.005,np.sin(a)*R[2]*1.005) for a in np.linspace(-1.35,1.75,14)]
    pipe(M,seam,[.022]*14,lambda p:wr,(dk,dk),5,line=.5,rings=30)
    for az,el,r in((.45,1.25,.095),(.9,.80,.085),(-.9,.95,.085),(-.4,.62,.075),(1.8,.55,.080),(-1.8,.55,.080),(2.65,.85,.070),(-2.65,.85,.070),(.35,.25,.05),(-1.0,.22,.048),(2.2,.2,.05),(-2.3,.25,.045),(1.3,.35,.035),(3.14,.35,.085)):
        d=V(np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)); p=C+d*R; nn=norm(d/R)
        for off,rr,col,g in((-.012,r,shade,0.),(.004,r*.72,ember,.55),(.014,r*.36,yellow,.9)):
            lump(M,p+nn*off,V(rr,rr*.30,rr),nn,col,wr,rng,9,4,.06 if col is shade else 0,.5 if g==0 else 0.,g)
    for q in(-1,1):
        base=s.surf(H,norm(V(q*.45,.85,-.25))); pts=[base-V(0,.02,0),base+V(q*.07,.17,-.07),base+V(q*.20,.24,-.07)]
        pipe(M,pts,[.026,.020,.017],lambda p:wh,(dk,dk),5,line=.6,rings=9)
        lump(M,pts[-1]+V(q*.03,0,0),V(.062,.062,.062),V(0,1,0),ember,wh,rng,9,6,.1,.8,.4)
        pipe(M,[s.surf(H,norm(V(q*.3,-.5,-.8))),H+V(q*.07,-.17,-.24),H+V(q*.01,-.19,-.27)],[.040,.028,.006],lambda p:wh,(pumice,pumice),5,line=.8,rings=7)
    pts=face(M,s,skin,H,.102,hexc("#ff9a2a"),"bright",aim=(.52,.22,-.83),lidc=hexc("#1c1018"))
    for p in pts: brow(M,skin,p,.102,pumice,-.12,H,1.28)
    finish(M,s,low=.3,stroke=.45)

def obsidune(b,s,J,M,rng):
    main,belly,acc=cols_of(b); glass=mix(main,hexc("#3a2458"),.35); deep=mix(main,hexc("#0c0612"),.4); rose=belly; cyan=acc
    s.ell(V(0,.60,.08),V(.37,.22,.46),"root","body",.1); s.ell(V(0,.63,-.30),V(.31,.22,.25),"chest","body",.1)
    H=V(0,.72,-.66); s.ell(H,V(.25,.22,.215),"head","body",.06)
    feet=[insect_leg(s,J,i,1.30,.94,.10) for i in range(6)]
    def colour(v,n,m):
        c=cmap(m,deep); c=paint_on(c,smooth(.1,-.4,n[:,1])*(1-part(m,"leg")),rose); c=paint_on(c,part(m,"knee"),rose)
        c=paint_on(c,smooth(.34,.20,v[:,1]),rose)
        return c
    m=bake(M,s,1900,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    for i,(f,d) in enumerate(feet):
        w=_one(M,f"leg{i}l"); dd=norm(d)
        for a in(-.5,.5):
            e=V(dd[0]*np.cos(a)-dd[2]*np.sin(a),0,dd[0]*np.sin(a)+dd[2]*np.cos(a))
            M.crystal(f+e*.02,norm(e+V(0,-.45,0)),.20,.045,f"leg{i}l",glass,cyan,.35,4)
        M.crystal(J[f"leg{i}l"],norm(dd+V(0,1.1,0)),.17,.050,f"leg{i}l",glass,cyan,.45,4)
    # black glass plates, overlapping, every edge chiming bright
    def plate(z0,z1,rx,ry,cy,w,lift):
        nu,nv=9,4; g=np.zeros((nv,nu,3)); C=np.zeros((nv,nu,3))
        for i,t in enumerate(np.linspace(0,1,nv)):
            for k,e in enumerate(np.linspace(-1,1,nu)):
                a=e*1.55; sc=.86+.14*t
                g[i,k]=(rx*np.sin(a)*sc,cy+ry*np.cos(a)*sc+lift*t+(.035 if k%2==0 else 0)*(abs(e)<.9),z0+(z1-z0)*t+.09*abs(e)*(t-.5)*2)
                C[i,k]=mix(glass,WHITE,.22) if (k in(2,3) and i in(1,2)) else (glass if k%2 else mix(glass,deep,.6))
        sheet(M,g,C,np.tile(w,(nv,nu,1)),.045,line=1.0,under=np.tile(deep,(nv,nu,1)))
        edge(M,g[-1],[w]*nu,.020,cyan,0.,.7)
    plate(-.48,-.10,.45,.34,.60,wc,.07); plate(-.20,.26,.57,.46,.58,wr,.08); plate(.12,.64,.50,.40,.58,wr,.06)
    # a ridge of crystals along the spine
    for z,y,L,w in((-.28,.95,.34,"chest"),(-.02,1.05,.56,"root"),(.22,1.05,.44,"root"),(.46,.98,.30,"root")):
        M.crystal(V(0,y-.06,z),V(0,1,.45),L,L*.19,w,glass,cyan,.45,6)
        for q in(-1,1): M.crystal(V(q*.09,y-.09,z+.05),V(q*.7,1,.5),L*.55,L*.12,w,glass,cyan,.4,5)
    M.crystal(H+V(0,.15,-.08),V(0,.75,-.66),.46,.085,"head",glass,cyan,.45,6)
    for q in(-1,1):
        base=s.surf(H,norm(V(q*.55,.75,-.25))); pts=[base-V(0,.02,0),base+V(q*.16,.24,-.06),base+V(q*.40,.32,.10),base+V(q*.54,.24,.34)]
        pipe(M,pts,[.028,.021,.015,.009],lambda p:wh,(glass,rose),5,line=.7,rings=14)
        M.crystal(pts[-1],norm(pts[-1]-pts[-2]),.14,.040,"head",rose,cyan,.6,4)
        pipe(M,[s.surf(H,norm(V(q*.4,-.45,-.8))),H+V(q*.15,-.16,-.27),H+V(q*.03,-.19,-.34)],[.055,.036,.006],lambda p:wh,(glass,rose),5,line=.9,rings=8)
    pts=face(M,s,skin,H,.085,cyan,"calm",aim=(.55,.18,-.82),lidc=deep)
    for p in pts: brow(M,skin,p,.085,rose,.18,H,1.28)
    finish(M,s,low=.3,stroke=.3)

HAND=dict(ringlit=ringlit,tethrane=tethrane,squeel=squeel,dirgebell=dirgebell,pumiro=pumiro,obsidune=obsidune)
