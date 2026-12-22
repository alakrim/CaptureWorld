"""Second batch of hand-rebuilt beasts, grouped by evolution line so each family keeps its marks."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, tuft, ear, shape, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube

def wmix(M,parts):
    w=np.zeros(len(M.names))
    for k,x in parts: w[M.names.index(k)]+=x
    return w

def toes(s,an,bone,L,r,tip=.45,n=(-.6,0,.6),part="foot",drop=.3,back=False):
    """splayed toes from an ankle, lying on the ground"""
    for a in n:
        e=an+V(np.sin(a)*L,-an[1]*drop,-np.cos(a)*L); s.cone(an,e,r,r*tip,bone,part,.015)
    if back: s.cone(an,an+V(0,-an[1]*drop,L*.55),r*.8,r*.35,bone,part,.015)

def hoof_leg(s,J,i,foot,thick,hind):
    """shoulder or thigh mass, a joint bending the right way, a hoof"""
    u,l=f"leg{i}u",f"leg{i}l"; q=np.sign(foot[0]); hip=J[u]+V(q*.04*thick,0,0); T=thick
    if not hind:
        elbow=V(foot[0]*.92,J[l][1],foot[2]+.02)
        s.ell(hip+V(0,-.07*T,0),V(.095,.19,.13)*T,u,"body",.07); s.cone(hip+V(0,-.08*T,0),elbow,.095*T,.060*T,u,"body",.04)
        s.ell(elbow,V(.056,.058,.060)*T,l,"leg",.02); s.cone(elbow,foot+V(0,.06*T,0),.055*T,.052*T,l,"leg",.025)
    else:
        stifle=V(foot[0]*.88,J[l][1]+.17,foot[2]-.17); hock=V(foot[0],J[l][1]-.14,foot[2]+.15); mid=(stifle+hock)*.5
        s.ell(hip+V(0,-.07,-.03),V(.115,.19,.155)*T,u,"body",.07,pitch=.45); s.cone(hip+V(0,-.09,-.04),stifle,.110*T,.082*T,u,"body",.04)
        s.cone(stifle,mid,.078*T,.056*T,u,"leg",.03); s.cone(mid,hock,.056*T,.046*T,l,"leg",.02); s.ell(hock,V(.050,.052,.058)*T,l,"leg",.015)
        s.cone(hock,foot+V(0,.06*T,0),.043*T,.048*T,l,"leg",.015)
    s.cone(foot+V(0,.065*T,-.005),foot+V(0,0,-.03),.070*T,.096*T,l,"hoof",.01)

def bird_leg(s,J,i,foot,T,L):
    """feathered drumstick, a heel bending back, three long toes and a spur toe"""
    u,l=f"leg{i}u",f"leg{i}l"; q=-1 if i==0 else 1; hip=J[u]+V(q*.03,0,0); knee=V(foot[0],J[l][1]+.10,foot[2]-.12); heel=V(foot[0],J[l][1]*.62,foot[2]+.14); mid=(knee+heel)*.5
    s.ell(hip+V(0,-.05,-.02),V(.085,.15,.115)*T,u,"body",.05,pitch=.5); s.cone(hip,knee,.085*T,.055*T,u,"body",.03)
    s.cone(knee,mid,.050*T,.034*T,u,"shin",.02); s.cone(mid,heel,.034*T,.030*T,l,"shin",.015); s.ell(heel,V(.040,.040,.044)*T,l,"shin",.015)
    s.cone(heel,foot,.030*T,.030*T,l,"shin",.015); toes(s,foot,l,L,.034*T,part="shin",back=True)

def claws(M,foot,bone,L,col,n=(-.6,0,.6)):
    for a in n:
        d=V(np.sin(a),0,-np.cos(a)); M.crystal(foot+d*L*.92+V(0,-foot[1]*.3+.012,0),d+V(0,-.35,0),L*.28,L*.075,bone,col,col,0,4)

def edge(M,pts,ws,r,col,flut=.2,glow=0.):
    """a drawn line along the edge of a membrane, carried by the same bones"""
    pts=[V(*p) for p in pts]; A=np.array(pts)
    pipe(M,pts,[r*(1-.55*i/(len(pts)-1)) for i in range(len(pts))],lambda p:ws[int(np.argmin(np.linalg.norm(A-p,axis=1)))],(col,col),4,glow=glow,flut=flut,line=.4,rings=len(pts)*2)

def wing(M,q,x0,x1,lead,trail,y,cols,under,rim,rows=(),nu=13,nv=9,scal=.07,teeth=5,thick=.09,flut=.5,glow=0.,root="chest",at=(.0,.28,.45,.68)):
    """one wing from shoulder to tip: lead/trail give z along the span, y its height; the last rows are a second colour
    and both edges are drawn. cols(u,v,x,z) -> colour; under is the underside colour; rim the edge colour"""
    w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
    g=np.zeros((nu,nv,3)); C=np.zeros((nu,nv,3)); W=np.zeros((nu,nv,len(M.names))); th=np.zeros((nu,nv)); fl=np.zeros((nu,nv))
    for i,u in enumerate(np.linspace(0,1,nu)):
        x=x0+(x1-x0)*u; a_,b_=lead(u),trail(u)
        for k,v in enumerate(np.linspace(0,1,nv)):
            z=a_+(b_-a_)*v+scal*abs(np.sin(u*np.pi*teeth))*smooth(.55,1.,v)*(1-u*.6)
            g[i,k]=(q*x,y(u,v),z); C[i,k]=cols(u,v,q*x,z)
            th[i,k]=thick*(1-u)**1.3*np.sin(np.pi*np.clip(v*.9+.05,0,1))+.006; fl[i,k]=flut*smooth(.7,1.,v)*smooth(.2,1,u)
            a=smooth(at[0],at[1],u); c=smooth(at[2],at[3],u)
            W[i,k]=wmix(M,((root,1-a),(w0,a*(1-c)),(w0b,a*c)))
    U=np.tile(under,(nu,nv,1)); U[:,(nv*3)//5:]=C[:,(nv*3)//5:]*.82+np.asarray(under)*.18   # the hem colour shows below too
    sheet(M,g,C,W,th,glow=glow,flut=fl,line=.9,under=U)
    for row,r in((nv-1,.011),(0,.018)): edge(M,g[:,row],W[:,row],r,rim,.25 if row else 0.)
    for k in rows: edge(M,g[::1,k],W[:,k],.010,rim,.1)
    return g,W

# ------------------------------------------------------------------ jerrakan: the brow of jerrik grown into a battering plate
def jerrakan(b,s,J,M,rng):
    main,belly,acc=cols_of(b); coat=mix(main,hexc("#2c6a7c"),.45); deep=mix(coat,hexc("#10223c"),.6); cream=mix(belly,WHITE,.15); gold=acc; coral=hexc("#f2763e"); hoof=hexc("#3c2028")
    H=V(0,1.40,-.66)
    s.ell(V(0,.97,-.20),V(.32,.35,.31),"chest","body",.12); s.ell(V(0,.93,.30),V(.25,.27,.27),"root","body",.12)
    s.cone(V(0,.97,-.06),V(0,.94,.18),.25,.21,"chest","body",.10); s.ell(V(0,1.14,-.26),V(.19,.19,.21),"chest","body",.11)
    tube(s,[(0,1.05,-.34),(0,1.24,-.50),(0,1.36,-.60)],[.24,.18,.165],"neck",k=.09)
    s.ell(H,V(.225,.205,.215),"head","body",.06)
    tip=V(0,1.25,-1.05); s.cone(H+V(0,-.05,-.10),tip,.150,.095,"head","muzzle",.06); s.cone(V(0,1.21,-.74),tip+V(0,-.085,.05),.085,.052,"jaw","muzzle",.025)
    for q in(-1,1): s.ell(H+V(q*.12,-.09,-.04),V(.10,.095,.11),"head","body",.05)
    for i,q in enumerate((-1,1,-1,1)): hoof_leg(s,J,i,V(q*.25,.085,-.34 if i<2 else .34),1.30 if i<2 else 1.18,i>=2)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; ax=np.abs(x)
        c=cmap(m,coat); c=paint_on(c,smooth(.3,.9,n[:,1])*smooth(.95,1.15,y),deep)
        c=paint_on(c,smooth(-.15,-.6,n[:,1])*smooth(.55,.7,y),cream)
        c=paint_on(c,smooth(-.2,-.65,n[:,2])*smooth(.19,.10,ax)*smooth(.68,.85,y)*smooth(1.25,1.15,y),cream)
        c=paint_on(c,part(m,"muzzle"),cream)
        c=paint_on(c,smooth(.30,.44,z)*smooth(.1,.55,n[:,2])*smooth(.72,.86,y)*smooth(1.16,1.04,y),cream)
        c=paint_on(c,part(m,"leg")*smooth(.40,.33,y+np.sin(x*60+z*50)*.016),cream)
        c=paint_on(c,part(m,"hoof"),hoof)
        band=smooth(.45,.75,np.sin((z+.30*(y-1.0))*27))*smooth(.09,.16,ax)*smooth(.80,.96,y)*smooth(1.30,1.18,y)*smooth(-.36,-.20,z)*(1-part(m,"leg"))
        c=paint_on(c,band*.95,gold)
        return c
    m=bake(M,s,2500,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wn=_one(M,"neck"); wc=_one(M,"chest")
    # a slim bony shield between the horns: narrower than the skull, swept back, three ridges and a drawn edge
    bone=mix(cream,gold,.18); C=H+V(0,.165,-.155); up=norm(V(0,.60,.80)); ax=norm(np.cross(V(1,0,0),up)); ax=ax if ax[2]<0 else -ax; x=V(1,0,0)
    half=((0,.045),(.20,.092),(.45,.100),(.72,.064),(1.0,.008)); L_=.40
    def pt(e,t,off=0.): return C+up*L_*t+x*e*float(np.interp(t,[a_ for a_,_ in half],[b_ for _,b_ in half]))+ax*(.045*(1-e*e)*(1-.6*t)-.02*t+off)
    T=(0,.2,.45,.72,1.0); g=np.array([[pt(e,t) for e in(-1,-.5,0,.5,1)] for t in T])
    cols=np.array([[mix(bone,gold,.5*t) for e in range(5)] for t in T])
    sheet(M,g,cols,np.tile(wh,(5,5,1)),.045,line=1.0,under=cols*.85)
    ink=mix(deep,INK,.55)
    rim=[pt(-1,t) for t in T]+[pt(1,t) for t in T[::-1]]+[pt(-1,0)]
    pipe(M,rim,[.014]*len(rim),lambda p:wh,(ink,ink),4,line=.4,rings=34)
    for e,r in((-.52,.014),(0,.022),(.52,.014)): pipe(M,[pt(e,t,.028) for t in(.04,.3,.55,.8)],[r*.7,r,r*.8,r*.3],lambda p:wh,(mix(cream,WHITE,.4),gold),5,line=.6,rings=10)
    # horns curling back and down behind the plate
    for q in(-1,1):
        pts=[H+V(q*.13,.14,.02),H+V(q*.27,.27,.13),H+V(q*.37,.20,.31),H+V(q*.36,.00,.33),H+V(q*.33,-.08,.18),H+V(q*.35,-.02,.06)]
        pipe(M,pts,[.080,.068,.055,.042,.028,.010],lambda p:wh,(deep,mix(cream,gold,.3),cream),7,line=.9,rings=18)
        ear(M,wh,H+V(q*.20,-.01,.06),norm(V(q*1,.10,.45)),norm(V(q*.15,.2,-1)),.26,.085,coat,mix(coral,cream,.4),deep)
    # the sun-gold mane: rows of broad leaf-shaped locks all round the neck
    amber=mix(gold,hexc("#d9641c"),.45); pale=mix(gold,WHITE,.5)
    for row,(y,z,L,w_,c0,c1,n_) in enumerate(((1.31,-.57,.25,wn,gold,pale,13),(1.21,-.47,.33,wn,amber,gold,15),(1.08,-.36,.40,wc,amber,mix(gold,cream,.25),15))):
        axis=norm(V(0,.62,-.78)); a1=V(1,0,0); a2=np.cross(a1,axis); a2=a2 if a2[1]>0 else -a2
        for k in range(n_):
            th=2*np.pi*(k+.5*(row%2))/n_; d=a1*np.sin(th)+a2*np.cos(th); p=s.surf(V(0,y,z),d); nn=norm(s.grad(p[None])[0])
            flow=norm(d*.75-axis*.85+V(0,-.25,0))
            leaf(M,p-nn*.02,flow,norm(nn+axis*.5),L*(1.0-.22*max(0,np.cos(th)))*rng.uniform(.93,1.07),.085,w_,c0,c1,mix(c0,deep,.25),flut=.25,droop=-.02,line=.9)
    base=J["tail1"]+V(0,.02,.0)
    for d,L in(((0,.8,.6),.30),((.45,.5,.7),.25),((-.45,.5,.7),.25),((0,.2,1),.28),((.6,0,.7),.19),((-.6,0,.7),.19),((0,-.35,.9),.20),((.25,.9,.25),.22),((-.25,.9,.25),.22)):
        d=norm(V(*d)); tuft(M,base,d,V(0,1,0) if abs(d[1])<.7 else V(0,0,-1),L*1.3,.11,_one(M,"tail2"),(coat,cream,mix(cream,WHITE,.6)),flick=.1,arch=.15,flut=.3,line=.6)
    M.ball(tip+V(0,.045,-.05),V(.062,.043,.040),"head",hexc("#3c1c2c"),0,9,6,hexc("#1c0c14"))
    pts=face(M,s,skin,H,.072,hexc("#ffb02c"),"proud",aim=(.82,.0,-.57),lidc=deep*.6)
    for p in pts: brow(M,skin,p,.072,cream,.40,H,1.25)
    for q in(-1,1): faces.stroke(M,skin,[tip+V(0,-.04,-.01),tip+V(q*.05,-.06,.04),tip+V(q*.09,-.048,.12),tip+V(q*.108,-.022,.17)],norm(V(q*.8,-.2,-.5)),.007,"head",INK,lift=.006)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ hollavoc: mimbry grown into a robed choirmaster with a fan of eyes
def hollavoc(b,s,J,M,rng):
    main,belly,acc=cols_of(b); plum=mix(main,hexc("#5a3a86"),.55); dk=mix(main,hexc("#140a26"),.4); cream=mix(belly,hexc("#f6eed2"),.4); lime=mix(acc,hexc("#b8f02c"),.35); beakc=hexc("#f0a82c")
    H=V(0,2.04,-.40)
    s.ell(V(0,1.20,.06),V(.28,.30,.40),"root","body",.12,pitch=.25); s.ell(V(0,1.27,-.14),V(.25,.28,.26),"chest","body",.12)
    tube(s,[(0,1.33,-.24),(0,1.66,-.44),H-V(0,.09,-.04)],[.15,.082,.098],"neck",k=.08)
    s.ell(H,V(.215,.21,.215),"head","body",.05); s.ell(H+V(0,-.04,-.10),V(.15,.125,.15),"head","body",.05)
    feet=[V(q*.21,.085,.03) for q in(-1,1)]
    for i in range(2): bird_leg(s,J,i,feet[i],1.35,.25)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,cream)
        c=paint_on(c,smooth(.0,.45,n[:,1]*.6+n[:,2])*smooth(1.0,1.2,y),plum)
        c=paint_on(c,smooth(1.98,2.10,y+z*.25+.10),plum)
        c=paint_on(c,part(m,"shin"),mix(beakc,hexc("#6b3018"),.35))
        return c
    m=bake(M,s,1900,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wn=_one(M,"neck"); wc=_one(M,"chest"); wr=_one(M,"root"); w1=_one(M,"tail1"); w2=_one(M,"tail2")
    for i,f in enumerate(feet): claws(M,f,f"leg{i}l",.27,dk)
    # the choir robe: three rows of long feathers, cream under-points and a lime tip on the hem
    for row,(y,R,L,n_) in enumerate(((1.45,.21,.34,11),(1.33,.28,.46,13),(1.18,.31,.62,13))):
        for k in range(n_):
            a=(k/(n_-1)-.5)*5.0; c=V(0,y,.0); d=norm(V(np.sin(a),.15,np.cos(a)*1.15)); p=s.surf(c,d); nn=norm(s.grad(p[None])[0])
            leaf(M,p+nn*(.012+.008*row),norm(V(np.sin(a)*.22,-1,.30+.55*max(0,np.cos(a)))),nn,L*rng.uniform(.92,1.08),.080,wc if abs(a)>1.6 else wr,(dk,plum,plum)[row],lime if row==2 else mix(plum,WHITE,.18),dk,flut=.3,droop=-.05)
    # a tall ruff collar
    for k in range(15):
        a=2*np.pi*k/15; c=V(0,1.62,-.41); d=norm(V(np.sin(a),.0,-np.cos(a))); p=s.surf(c,d)
        leaf(M,p,norm(d*.9+V(0,-.75 if np.cos(a)>-.3 else .25,0)),norm(d+V(0,1,0)),.20,.058,wn,cream,mix(cream,WHITE,.5),mix(cream,plum,.35),flut=.2,droop=.02)
    # the fan of listening quills, each ending in an eye of light
    base=J["tail1"]+V(0,.06,.02)
    for k in range(9):
        a=(k/8-.5)*2.7; L=1.12-.16*abs(a)+.04*(k%2); d=norm(V(np.sin(a),np.cos(a),.55)); end=base+d*L; mid=base+d*L*.55+V(0,-.04,.10)
        wf=lambda p,base=base:wmix(M,(("tail1",1-smooth(.2,.7,np.linalg.norm(p-base))),("tail2",smooth(.2,.7,np.linalg.norm(p-base)))))
        pipe(M,[base,mid,end],[.022,.015,.010],wf,(dk,plum),4,flut=.15,line=.5,rings=7)
        f=norm(V(0,-.2,1)); f=norm(f-d*np.dot(f,d))
        leaf(M,end-d*.22,d,f,.36,.135,w2,plum,dk,mix(plum,lime,.4),flut=.2,droop=0.)
        for sg in(1,-1):
            for off,rr,col,g in((.012,.074,lime,.6),(.024,.050,cream,.0),(.036,.027,dk,.0)):
                lump(M,end-d*.035+f*off*sg,V(rr,rr*.22,rr*1.15),f*sg,col,w2,rng,8,3,.0,.4,g)
    for k in range(5):
        a=(k/4-.5)*1.6
        leaf(M,base+V(np.sin(a)*.1,-.04,.04),norm(V(np.sin(a)*.6,-.55,1)),V(0,1,.4),.55,.10,w1,dk,plum,dk*.8,flut=.4,droop=.05)
    # three curled crest plumes and a ring of small lights
    for q,L,lean in((0,1.0,0),(-1,.72,-.10),(1,.72,.10)):
        o=H+V(q*.07,.18,.0)
        pipe(M,[o+V(*p)*V(1,L,L)+V(lean*p[1]*2,0,0) for p in((0,0,0),(0,.20,.01),(0,.34,.09),(0,.32,.21),(0,.22,.20),(0,.24,.13))],[.040,.030,.024,.019,.014,.008],lambda p:wh,(plum,lime,lime),5,glow=.45,line=.6,rings=16)
    for k in range(8):
        a=2*np.pi*k/8; M.crystal(H+V(np.cos(a)*.36,.20+np.sin(a)*.05,np.sin(a)*.30),V(0,1,0),.075,.026,"head",lime,mix(lime,WHITE,.7),.9,4)
    # a long open singing beak
    up0=H+V(0,-.02,-.20)
    pipe(M,[up0,up0+V(0,-.005,-.18),up0+V(0,-.05,-.32),up0+V(0,-.13,-.37)],[.095,.062,.038,.008],lambda p:wh,(mix(beakc,WHITE,.25),beakc,mix(beakc,hexc("#8a3a1a"),.5)),7,line=.9,rings=12)
    pipe(M,[up0+V(0,-.08,.03),up0+V(0,-.155,-.12),up0+V(0,-.18,-.24)],[.055,.035,.008],lambda p:wh,(beakc*.85,beakc*.7),6,line=.8,rings=8)
    pts=face(M,s,skin,H,.085,lime,"proud",aim=(.82,.12,-.52),lidc=dk)
    for p in pts: brow(M,skin,p,.085,dk,.30,H,1.28)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ the skirl line: a swept sail crest, a dark eye mask, twin streamers
def crest(M,H,size,n,cols,w,glow=0.):
    """the family mark: a sail of feathers sweeping up and back from the brow"""
    for k in range(n):
        u=k/(n-1); base=H+V(0,size*(.17-.05*u),size*(-.08+.20*u)); d=norm(V(0,1.15-1.1*u,.45+.75*u))
        leaf(M,base,d,V(1,0,0),size*(.56-.16*u),size*.085,w,cols[0],cols[1 if k%2==0 else 2],cols[0]*.7,flut=.3,droop=-.04,line=.9)

def beak(M,H,L,r,col,w,open_=.6,hook=.0):
    o=H+V(0,-.01,0)
    pipe(M,[o,o+V(0,-.004,-L*.5),o+V(0,-L*.14,-L*.86),o+V(0,-L*(.30+hook),-L*.98)],[r,r*.66,r*.36,r*.07],lambda p:w,(mix(col,WHITE,.25),col,col*.62),7,line=.9,rings=12)
    pipe(M,[o+V(0,-r*.8,L*.08),o+V(0,-r*.8-L*.16*open_,-L*.34),o+V(0,-r*.8-L*.24*open_,-L*.66)],[r*.62,r*.38,r*.07],lambda p:w,(col*.82,col*.62),6,line=.8,rings=8)

def mask(c,v,n,H,r,col,sweep=1.0):
    """a band from the beak through each eye, sweeping back into the crest"""
    x,y,z=v[:,0],v[:,1],v[:,2]; dz=z-H[2]
    mid=H[1]+.02+.45*sweep*np.maximum(dz+r*.4,0); band=smooth(r*.42,r*.22,np.abs(y-mid))*smooth(r*.2,r*.5,np.abs(x))*smooth(r*1.5,r*1.0,np.abs(dz))
    return paint_on(c,band,col)

def streamers(M,J,L,rise,col,tip,dk,sw=.05):
    """two long ribbon feathers from the tail, each ending in a racket of colour"""
    a,b_=J["tail1"],J["tail2"]
    for q in(-1,1):
        e=b_+V(q*L*.30,rise,L); pts=[a+V(q*.03,.02,0),b_+V(q*.08,.03,0),(b_+e)*.5+V(q*.06,L*.06,0),e]
        wf=lambda p,a=a,b_=b_:wmix(M,(("tail1",1-smooth(a[2],b_[2]+.1,p[2])),("tail2",smooth(a[2],b_[2]+.1,p[2]))))
        pipe(M,pts,[sw,sw*.6,sw*.42,sw*.3],wf,(dk,col,col),5,flut=.35,line=.7,rings=18)
        d=norm(pts[-1]-pts[-2])
        leaf(M,pts[-1]-d*.02,d,V(0,1,0),L*.36,sw*2.4,_one(M,"tail2"),col,tip,dk,flut=.6,droop=.05)

def skirl(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rose=mix(main,hexc("#ff4f86"),.3); deep=mix(rose,hexc("#5a1440"),.55); cream=mix(belly,WHITE,.2); teal=acc
    H=V(0,1.55,-.36)
    s.ell(V(0,1.02,.05),V(.23,.24,.29),"root","body",.1,pitch=.25); s.ell(V(0,1.07,-.10),V(.215,.23,.22),"chest","body",.1)
    tube(s,[(0,1.10,-.18),(0,1.30,-.30),H-V(0,.09,-.02)],[.135,.080,.095],"neck",k=.08)
    s.ell(H,V(.205,.195,.200),"head","body",.05)
    feet=[V(q*.19,.07,.0) for q in(-1,1)]
    for i in range(2): bird_leg(s,J,i,feet[i],1.15,.22)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,cream)
        c=paint_on(c,smooth(-.15,.35,n[:,1]*.7+n[:,2])*smooth(.85,1.0,y),rose)
        c=paint_on(c,smooth(1.58,1.66,y+z*.2)*smooth(.02,.09,np.abs(x)+.05),rose)
        c=mask(c,v,n,H,.2,deep,.8)
        c=paint_on(c,part(m,"shin"),mix(teal,hexc("#1d6c66"),.35))
        return c
    m=bake(M,s,1800,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root"); w1=_one(M,"tail1")
    for i,f in enumerate(feet): claws(M,f,f"leg{i}l",.24,deep)
    crest(M,H,.62,7,(deep,teal,mix(teal,WHITE,.4)),wh)
    beak(M,H+V(0,-.015,-.17),.25,.080,hexc("#ffb13a"),wh,.8)
    # stubby practice wings held out
    for q in(-1,1):
        o=V(q*.20,1.16,-.06)
        for k,(d,L,c1) in enumerate((((q*.75,.35,.55),.46,teal),((q*.70,.05,.75),.52,rose),((q*.55,-.25,.80),.46,teal),((q*.42,-.50,.75),.36,rose))):
            leaf(M,o+V(q*k*.006,-k*.035,k*.02),norm(V(*d)),V(q*1,.4,0),L,.085,wc,deep,c1,deep,flut=.35,droop=.04)
    for d,L in(((0,.55,1),.36),((.4,.35,1),.30),((-.4,.35,1),.30),((0,0,1),.26)):
        leaf(M,J["tail1"]+V(0,.02,-.04),norm(V(*d)),V(0,1,-.3),L,.085,w1,deep,rose,deep*.7,flut=.4,droop=.02)
    pts=face(M,s,skin,H,.092,teal,"bright",aim=(.76,.10,-.62),lidc=deep*.6)
    for p in pts: brow(M,skin,p,.092,deep*.7,-.08,H,1.28)
    finish(M,s,low=.3,stroke=.3)

def raptor(M,s,J,b,rng,k,pal,H,span,wing_pal,neck_r):
    """the shared body of skirlamar and vantorix"""
    main,deep,cream=pal; cy,cz=J["chest"][1],J["chest"][2]; ry=J["root"][1]
    s.ell(V(0,ry+.10*k,.05*k),V(.23,.25,.34)*k,"root","body",.1,pitch=.6); s.ell(V(0,cy+.07*k,cz-.02),V(.255,.27,.26)*k,"chest","body",.11)
    tube(s,[V(0,cy+.14*k,cz-.10*k),(V(0,cy,cz)+H)*.5+V(0,.05*k,-.07*k),H-V(0,.08*k,-.02)],[.165*k*neck_r,.098*k*neck_r,.098*k],"neck",k=.08)
    s.ell(H,V(.195,.185,.200)*k,"head","body",.05); s.ell(H+V(0,-.02,-.09)*k,V(.125,.115,.13)*k,"head","body",.05)
    feet=[V(q*.21*k,.08*k+J["leg0l"][1]*.12-.03,-.04) for q in(-1,1)]
    for i in range(2): bird_leg(s,J,i,feet[i],1.15*k,.22*k)
    return feet

def bigwings(M,J,span,y0,pal,k):
    """two-colour swept wings with separate flight feathers along the hind edge and a pale drawn leading edge"""
    cover,band,tipc,rim,under=pal
    for q in(-1,1):
        lead=lambda u,:float(np.interp(u,(0,.3,.62,1),(-.40,-.46,-.20,.40)))*k
        trail=lambda u:float(np.interp(u,(0,.3,.62,.85,1),(.80,.56,.40,.50,.50)))*k
        yy=lambda u,v:y0+.62*k*np.sin(min(u,.85)*1.9)-k*v*(.30+.22*(1-u)**2)
        col=lambda u,v,x,z:band if v>.55 else mix(cover,rim,.25) if v<.16 else cover
        g,W=wing(M,q,.16*k,span*.80,lead,trail,yy,col,under,rim,nu=13,nv=7,scal=.02*k,thick=.18*k,flut=.35,at=(.02,.22,.40,.62))
        for n_,i in enumerate(range(2,13)):
            u=i/12; p=V(*g[i,-2]); d=norm(V(q*(.15+1.15*u**2),-.02+.35*u**2,1.0-.35*u)); L=k*(.34+.40*smooth(.3,1,u))
            leaf(M,p-d*.04*k,d,V(0,1,0),L,.095*k,W[i,-1],band if n_%2 else cover,tipc,rim*.55,flut=.45,droop=.03)

def skirlamar(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rose=mix(main,hexc("#e03468"),.35); deep=mix(rose,hexc("#35082c"),.55); cream=mix(belly,WHITE,.2); gold=acc
    H=V(0,1.46,-.34); k=1.0
    feet=raptor(M,s,J,b,rng,k,(rose,deep,cream),H,2.5,None,1.0)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,cream)
        c=paint_on(c,smooth(-.2,.3,n[:,1]*.75+n[:,2]*.8)*smooth(.62,.85,y),rose)
        c=paint_on(c,smooth(1.49,1.57,y+z*.2),rose)
        c=mask(c,v,n,H,.2,deep,.8)
        c=paint_on(c,part(m,"shin"),mix(gold,hexc("#8a4a10"),.25))
        for z0,y0 in((-.30,1.02),(-.33,.92),(-.24,.95),(-.31,1.12)):
            c=paint_on(c,smooth(.035,.018,np.sqrt((y-y0)**2+(np.abs(x)-.10)**2))*smooth(-.1,-.5,n[:,2]),deep)
        return c
    m=bake(M,s,2000,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    for i,f in enumerate(feet): claws(M,f,f"leg{i}l",.27,deep)
    crest(M,H,.80,9,(deep,gold,rose),wh)
    beak(M,H+V(0,-.015,-.18),.28,.088,hexc("#ffb52e"),wh,.5,.10)
    bigwings(M,J,2.5,1.14,(rose,gold,deep,cream,mix(cream,rose,.25)),1.0)
    streamers(M,J,1.05,-.02,rose,gold,deep,.052)
    for d,L in(((.45,-.15,1),.42),((-.45,-.15,1),.42),((0,-.1,1),.48)):
        leaf(M,J["tail1"],norm(V(*d)),V(0,1,.3),L,.11,_one(M,"tail1"),deep,rose,deep*.7,flut=.4,droop=.03)
    pts=face(M,s,skin,H,.078,gold,"proud",aim=(.80,.10,-.56),lidc=deep*.7)
    for p in pts: brow(M,skin,p,.078,cream,.25,H,1.3)
    finish(M,s,low=.3,stroke=.3)

def vantorix(b,s,J,M,rng):
    main,belly,acc=cols_of(b); white=mix(main,WHITE,.25); wine=mix(belly,hexc("#7a1c58"),.3); deep=mix(wine,hexc("#1c0418"),.45); gold=acc
    H=V(0,1.50,-.46); k=1.12
    feet=raptor(M,s,J,b,rng,k,(white,deep,wine),H,3.4,None,1.15)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,white)
        c=paint_on(c,smooth(.05,-.35,n[:,1]*.4+n[:,2]*.9)*smooth(.60,.75,y)*smooth(1.34,1.20,y),wine)
        c=mask(c,v,n,H,.22,wine,.8)
        c=paint_on(c,part(m,"shin"),mix(gold,hexc("#8a4a10"),.2))
        chev=np.abs(((y+np.abs(x)*.9)*9)%1-.5)
        c=paint_on(c,smooth(.22,.12,chev)*smooth(-.25,-.6,n[:,2])*smooth(.65,.8,y)*smooth(1.2,1.05,y)*.9,gold)
        return c
    m=bake(M,s,2000,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    for i,f in enumerate(feet): claws(M,f,f"leg{i}l",.31,deep)
    # the crest has become a sail: struts fanned from the brow with skin stretched between
    nu=9; A=np.linspace(-.20,1.65,nu); g=np.zeros((4,nu,3)); C=np.zeros((4,nu,3))
    for i,t in enumerate((0,.45,.78,1.0)):
        for j,a in enumerate(A):
            o=H+V(0,.14,-.06+.12*j/(nu-1)); L=(.95-.30*abs(a-.55))*(1-.14*(j%2)*(t>.9))
            g[i,j]=o+V(0,np.cos(a),np.sin(a))*L*t; C[i,j]=(wine,wine,gold,mix(gold,WHITE,.35))[i]
    sheet(M,g,C,np.tile(wh,(4,nu,1)),.022,glow=.25,line=1.0)
    for j in range(0,nu,2): pipe(M,[g[0,j],g[1,j],g[2,j],g[3,j]+(g[3,j]-g[2,j])*.25],[.030,.022,.015,.006],lambda p:wh,(white,white,gold),5,glow=.2,line=.6,rings=8)
    beak(M,H+V(0,-.02,-.20),.36,.108,hexc("#ffb11f"),wh,.45,.14)
    bigwings(M,J,3.4,1.04,(white,wine,gold,gold,mix(white,wine,.35)),1.32)
    streamers(M,J,1.45,-.04,white,gold,wine,.064)
    for d,L in(((.6,-.1,1),.60),((-.6,-.1,1),.60),((.25,-.2,1),.72),((-.25,-.2,1),.72)):
        leaf(M,J["tail1"],norm(V(*d)),V(0,1,.3),L,.13,_one(M,"tail1"),wine,white,gold,flut=.4,droop=.03)
    for i in range(9):
        a=(i/8-.5)*3.6; c=V(0,J["chest"][1]+.34,J["chest"][2]-.16); d=norm(V(np.sin(a),.1,-np.cos(a))); p=s.surf(c,d); nn=norm(s.grad(p[None])[0])
        leaf(M,p+nn*.01,norm(V(np.sin(a)*.3,-1,.1)),nn,.30,.085,_one(M,"chest"),white,white,mix(white,gold,.6),flut=.3,droop=-.03)
    ring=[H+V(np.cos(a)*.62,.22+np.sin(a)*.62,.18) for a in np.linspace(0,2*np.pi,21)]
    for i in range(0,20,2): pipe(M,ring[i:i+2],[.016,.016],lambda p:wh,(gold,mix(gold,WHITE,.6)),4,glow=.9,line=0,rings=3)
    pts=face(M,s,skin,H,.082,gold,"fierce",aim=(.80,.08,-.58),lidc=deep)
    for p in pts: brow(M,skin,p,.082,wine,.40,H,1.25)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ sandrel: an arrowhead that swims under the sand
def sandrel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); teal=mix(main,hexc("#1f8f8a"),.3); deep=mix(teal,hexc("#0f3448"),.55); sand=mix(belly,hexc("#f4d188"),.35); orange=acc
    s.ell(V(0,.45,-.02),V(.36,.17,.55),"root","body",.12); s.ell(V(0,.46,-.26),V(.32,.17,.30),"chest","body",.12)
    H=V(0,.53,-.46); s.ell(H,V(.25,.16,.22),"head","body",.09); s.cone(H+V(0,-.02,-.12),V(0,.44,-.90),.16,.055,"head","body",.07)
    for q in(-1,1): s.ell(V(q*.17,.62,-.42),V(.095,.090,.100),"head","body",.05)
    tube(s,[J["tail1"],(0,.47,.72),J["tail2"]],[.15,.085,.055],["tail1","tail1"],k=.1)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal)
        c=paint_on(c,smooth(.11,.04,np.abs(x))*smooth(.2,.6,n[:,1]),deep)
        for k_ in range(6):
            z0=-.18+.17*k_
            for q in(-1,1): c=paint_on(c,smooth(.055,.035,np.sqrt((x-q*(.22-.022*k_))**2+(z-z0)**2))*smooth(.2,.5,n[:,1]),sand)
        c=paint_on(c,smooth(.0,-.35,n[:,1])+smooth(.47,.42,y)*smooth(-.55,-.68,z),sand)
        c=paint_on(c,smooth(-.70,-.82,z)*smooth(.2,.6,n[:,1]),orange)
        return c
    m=bake(M,s,2100,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    for q in(-1,1):
        lead=lambda u:float(np.interp(u,(0,.25,.55,.8,1),(-.66,-.56,-.20,.26,.92)))
        trail=lambda u:float(np.interp(u,(0,.25,.5,.75,1),(.95,.84,.70,.76,1.02)))
        yy=lambda u,v:.45+.34*u**2.2+.06*np.sin(np.pi*v)*(1-u)
        def col(u,v,x,z):
            if v>.80: return mix(sand,WHITE,.3) if v>.93 else orange
            if v>.62: return deep
            return mix(teal,sand,smooth(.55,.9,np.sin(u*17+v*3.5))*smooth(.15,.3,u)*.85)
        wing(M,q,.24,1.86,lead,trail,yy,col,sand,deep,rows=(5,),nu=15,nv=10,scal=.085,teeth=5,thick=.20,flut=.5)
        # scoop horns either side of the snout
        pipe(M,[(q*.11,.47,-.72),(q*.23,.46,-.90),(q*.25,.50,-1.06),(q*.18,.58,-1.12)],[.070,.052,.030,.008],lambda p:wh,(teal,orange,mix(orange,WHITE,.3)),6,line=.9,rings=10)
    # a row of orange sail spines down the back
    for i,(z,L) in enumerate(((-.20,.30),(.02,.36),(.24,.33),(.44,.27),(.66,.20))):
        w_=_one(M,"chest" if z<0 else "root" if z<.45 else "tail1"); base=s.surf(V(0,.44,z),V(0,1,0))-V(0,.02,0)
        leaf(M,base,norm(V(0,.75,.66)),V(1,0,0),L,.070,w_,orange,mix(orange,sand,.55),orange*.72,flut=.2,droop=-.05,line=1.0)
    jt=[J["tail1"],J["tail2"],J["tail3"],V(0,.56,2.05)]; wf=chain(M,jt,["tail1","tail2","tail3"])
    pipe(M,[J["tail2"]-V(0,0,.12),J["tail2"],J["tail3"],(0,.55,1.95),(0,.62,2.35)],[.066,.052,.038,.026,.018],wf,(teal,teal,deep),6,rings=16)
    tip=V(0,.62,2.33)
    for a,L in((-.9,.46),(-.45,.55),(0,.62),(.45,.55),(.9,.46)):
        leaf(M,tip,norm(V(np.sin(a),.12,np.cos(a))),V(0,1,0),L,.085,_one(M,"tail3"),orange,mix(sand,WHITE,.2) if a==0 else sand,deep,flut=.6,droop=.04)
    face(M,s,skin,V(0,.56,-.42),.070,orange,"gentle",aim=(.62,.66,-.55),lidc=deep*.7)
    for q in(-1,1): faces.stroke(M,skin,[s.surf(V(0,.47,-.50),norm(V(q*x,-.05+.5*x*x,-1))) for x in(.0,.14,.28,.42)],V(0,0,-1),.011,"head",deep*.5)
    finish(M,s,low=.3,stroke=.4)

HAND=dict(jerrakan=jerrakan,hollavoc=hollavoc,skirl=skirl,skirlamar=skirlamar,vantorix=vantorix,sandrel=sandrel)
