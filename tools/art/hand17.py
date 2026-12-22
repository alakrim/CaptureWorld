"""The next look-alikes, told apart: a sap-wringer, a ruffed spark-hopper, a horned kicker and an ice-footed frog,
three octopuses that each wear their habit, and two scorpions known by what their tails hold up."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces, locks
from hero import leaf, ear, bake, _one
from hand import INK, WHITE, cmap, paint_on, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import toes
from hand3 import on, mouth
from hand14 import lathe
from hand15 import ring, shard, shut
from hand16 import lids, leg4, legs_jointed

def arc(M,c,a,b,r0,a0,a1,rads,w,cols,sides=6,n=20,glow=0.,line=1.0):
    """a tube bent round c in the plane a,b; the radius may wind in towards the end"""
    T=np.linspace(0,1,n); R0=np.atleast_1d(np.asarray(r0,float)); R=np.interp(T,np.linspace(0,1,len(R0)),R0)
    pts=[c+(a*np.cos(t)+b*np.sin(t))*r for t,r in zip(a0+(a1-a0)*T,R)]
    pipe(M,pts,rads,lambda p:w,cols,sides,glow=glow,line=line,rings=n)
def zap(M,p,q,w,col,rng,n=6,j=.07,t=.014):
    pts=[p+(q-p)*k/n+(V(rng.uniform(-j,j),rng.uniform(-j,j),rng.uniform(-j,j)) if 0<k<n else V(0,0,0)) for k in range(n+1)]
    for a,b in zip(pts[:-1],pts[1:]): pipe(M,[a,b],[t,t*.7],lambda x:w,(col,WHITE*.95),3,glow=.9,line=0,rings=2)

# ------------------------------------------------------------------ trunkcoil: it carries its chosen trunk and wrings it for sap
def trunkcoil(b,s,J,M,rng):
    rust,tan,moss=cols_of(b); dk=lids(rust); bark=hexc("#5c3a22"); wood=hexc("#d8a866"); sap=hexc("#ffb424"); deep=mix(rust,hexc("#2a0a08"),.45)
    wh=_one(M,"head"); H=V(0,.70,-.80)
    s.ell(H,V(.34,.29,.30),"head","body",.05); s.cone(V(.12,.42,-.34),H,.22,.23,"neck","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,rust); c=paint_on(c,smooth(.64,.52,y)*smooth(-.80,-.90,z),tan)
        c=paint_on(c,smooth(.84,.94,y),deep); c=paint_on(c,smooth(.36,.26,y),tan); return c
    m=bake(M,s,900,.020,colour); skin=faces.Skin(s,m["v"],m["f"])
    segs=((V(.13,.41,-.30),"chest",.255),(V(.17,.35,.08),"tail1",.27),(V(.11,.33,.45),"tail2",.265),(V(.02,.33,.80),"tail3",.255),(V(-.08,.33,1.15),"tail4",.24),(V(-.11,.34,1.50),"tail5",.22),(V(-.11,.33,1.83),"tail5",.18))
    for k,(p,bn,r) in enumerate(segs):
        w=_one(M,bn)
        lump(M,p,V(r*1.10,r*.90,r*.95),V(0,1,0),tan,w,rng,9,6,.02,1.0)
        lump(M,p+V(0,r*.30,0),V(r*1.20,r*.74,r*.86),V(0,1,0),rust if k%2 else mix(rust,deep,.45),w,rng,10,6,.05,1.0)
        lump(M,p+V((-.05,.07,-.02)[k%3],r*.96,.02),V(r*.55,r*.20,r*.45),V(0,1,0),moss,w,rng,7,4,.22,.7)
    for i in range(14):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); q=-1 if i%2==0 else 1; a=J[f"leg{i}u"]; K=J[f"leg{i}l"]; f=V(K[0]+q*.14,0,K[2]-.03)
        pipe(M,[a,K+V(0,.05,0),f+V(0,.03,0)],[.085,.070,.030],lambda p,u=u,l=l,a=a,K=K,q=q:u if q*(p[0]-a[0])<q*(K[0]-a[0])*.7 else l,(deep,dk),4,line=1.0,rings=6)
    # the chosen trunk, upright on its hindquarters, and the last of its length wound tight round it
    w=_one(M,"root"); base=V(-.02,.46,.86); top=V(.0,1.16,.89)
    pipe(M,[base,(base+top)*.5,top],[.165,.150,.140],lambda p:w,(bark,mix(bark,wood,.25)),10,line=1.0,rings=9)
    lump(M,top,V(.140,.030,.140),V(0,1,0),wood,w,rng,12,4,.04,1.0); ring(M,top+V(0,.030,0),.075,V(0,1,0),.012,w,bark,3,12,line=0)
    for a,h,L in((.6,.0,.20),(2.4,-.02,.13),(4.3,.02,.26)):
        o=top+V(np.cos(a)*.11,h,np.sin(a)*.11); M.crystal(o,norm(V(np.cos(a)*.3,1,np.sin(a)*.3)),L*.7,.050,"root",bark,wood,0,4)
    br=top+V(.10,-.14,0); pipe(M,[br,br+V(.22,.12,.02),br+V(.30,.30,0)],[.050,.034,.016],lambda p:w,(bark,bark),5,line=1.0,rings=7)
    for d in((1,.5,0),(.4,1,-.3),(.8,.9,.4)): leaf(M,br+V(.30,.30,0),norm(V(*d)),V(0,0,-1),.28,.10,w,moss,mix(moss,sap,.35),dk,flut=.3)
    C=V(-.01,0,.88)
    pts=[V(-.11,.36,1.80),V(.16,.46,1.45)]+[C+V(np.cos(a)*r,y,np.sin(a)*r) for a,y,r in zip(np.linspace(.2,.2+3.8*np.pi,26),np.linspace(.58,1.06,26),np.linspace(.25,.215,26))]
    pipe(M,pts,[.150,.130,.112,.098,.082,.055],lambda p:w,(mix(rust,deep,.3),rust),7,line=1.0,rings=46)
    sp=locks.Spine(pts)
    for i,u in enumerate(np.linspace(.12,.90,9)): ring(M,sp.at(u),np.interp(u,np.linspace(0,1,6),(.150,.130,.112,.098,.082,.055))*1.02,sp.tan(u),.017,w,tan if i%2 else moss,3,10,line=.4)
    for a,y in((-1.9,.86),(-.8,1.02),(3.4,.72),(-2.5,1.08)):
        p=C+V(np.cos(a)*.155,y,np.sin(a)*.155)
        pipe(M,[p+V(0,.10,0),p,p+V(.01,-.11,0)],[.008,.030,.010],lambda x:w,(sap,sap),5,glow=.7,line=0,rings=6); lump(M,p+V(.012,-.16,0),V(.034,.046,.034),V(0,1,0),sap,w,rng,8,6,.0,1.0,.6)
    # a wrestler's head: broad brow, two great hooked jaws, one stub horn, feelers laid back
    lump(M,H+V(0,.17,.03),V(.36,.17,.30),V(0,1,0),deep,wh,rng,14,9,.04,1.0)
    for q in(-1,1):
        pipe(M,[H+V(q*.24,-.10,-.14),H+V(q*.44,-.18,-.30),H+V(q*.36,-.22,-.50),H+V(q*.14,-.20,-.52)],[.090,.072,.048,.008],lambda x:wh,(deep,wood),8,line=1.0,rings=14)
        p=[H+V(q*.20,.26,-.02),H+V(q*.42,.44,.08),H+V(q*.56,.40,.30)]
        pipe(M,p,[.030,.020,.016],lambda x:wh,(dk,rust),5,line=.8,rings=10); leaf(M,p[-1],norm(V(q*.5,-.1,1)),V(0,1,0),.20,.08,wh,moss,mix(moss,sap,.3),dk,flut=.4)
    M.crystal(H+V(0,.29,-.10),norm(V(0,1,-.55)),.28,.085,"head",wood,mix(wood,WHITE,.5),0,5)
    pts_=face(M,s,skin,H+V(0,-.01,0),.110,moss,"proud",aim=(.48,.06,-.87),lidc=dk)
    for p in pts_: brow(M,skin,p,.110,dk,.24,H,1.16)
    shut(M,skin,s,H,[(x,-.50-.25*x*x+.18) for x in np.linspace(-.3,.3,7)],dk,.015)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ tiklet: all ruff and two stiff ears with a spark running between them
def tiklet(b,s,J,M,rng):
    violet,lilac,mint=cols_of(b); dk=lids(violet); horn=hexc("#e8b45a"); wool=mix(lilac,WHITE,.35); shade=mix(lilac,violet,.25)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,.86,-.14)
    s.ell(H,V(.22,.20,.20),"head","body",.06); s.ell(V(0,.55,.06),V(.17,.20,.17),"root","body",.10); s.cone(V(0,.58,.04),V(0,.78,-.08),.14,.13,"chest","body",.08)
    s.ell(V(0,.80,-.30),V(.105,.075,.085),"jaw","body",.05)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; s.ell(V(q*.17,.47,.08),V(.085,.13,.12),u,"leg",.03); s.cone(V(q*.17,.47,.08),K,.07,.045,u,"leg",.02)
        an=V(q*.25,.09,.08); s.cone(K,an,.042,.036,l,"leg",.02); s.cone(an,V(q*.30,.045,-.24),.045,.050,l,"leg",.02); toes(s,V(q*.30,.05,-.24),l,.09,.036,.6,(-.45,0,.45))
        a,ab=f"arm{i}",f"arm{i}b"; s.cone(J[a],J[ab],.050,.040,a,"arm",.02); s.cone(J[ab],V(q*.16,.55,-.22),.040,.045,ab,"arm",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,violet); c=paint_on(c,smooth(.84,.76,y)*smooth(-.16,-.24,z),lilac); c=paint_on(c,smooth(.12,.05,np.abs(x))*smooth(-.0,-.10,z)*smooth(.74,.66,y),lilac)
        c=paint_on(c,smooth(.10,.05,y),mint); return c
    m=bake(M,s,1400,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    lump(M,V(0,.83,-.385),V(.036,.026,.024),V(0,0,-1),mint,_one(M,"jaw"),rng,8,5,.0,1.0,.6)
    # the charge ruff: a great round collar of puffs standing out all the way round
    C=V(0,.82,-.02)
    for n,R,r,z,col in((13,.37,.135,.02,wool),(10,.25,.125,.10,shade)):
        for k in range(n):
            a=2*np.pi*(k+.5*(n==10))/n; p=C+V(np.sin(a)*R*1.06,np.cos(a)*R,z)
            lump(M,p,V(r,r,r*.80),norm(V(np.sin(a),np.cos(a),0)),col,wc,rng,9,6,.14,.8)
    for q in(-1,1):
        base=H+V(q*.11,.16,.02); tip=base+V(q*.30,.66,.02)
        ear(M,wh,base,norm(tip-base),V(0,0,-1),float(np.linalg.norm(tip-base)),.092,violet,lilac,mint)
        arc(M,base+V(q*.06,-.01,-.03),V(q,0,0),V(0,1,0),(.075,.06,.035),2.0,-2.6,[.036,.032,.022,.010],wh,(horn,mix(horn,WHITE,.4)),6,18)
        lump(M,tip,V(.048,.048,.048),V(0,1,0),mint,wh,rng,8,6,.0,.6,.85)
    zap(M,H+V(-.40,.84,.03),H+V(.40,.84,.03),wh,mint,rng,8,.06,.015)
    zap(M,V(0,.83,-.42),V(.14,.93,-.56),wh,mint,rng,4,.035,.010)
    wt=_one(M,"tail2")
    pipe(M,[V(0,.46,.20),V(0,.30,.42),V(0,.34,.58)],[.045,.028,.022],chain(M,[J["root"],J["tail1"],J["tail2"]],["root","tail1","tail2"]),(violet,violet),6,line=1.0,rings=10)
    lump(M,V(0,.36,.62),V(.105,.105,.105),V(0,1,0),wool,wt,rng,10,7,.16,.8)
    pts=face(M,s,skin,H+V(0,.015,0),.090,mint,"bright",aim=(.48,.08,-.87),lidc=dk)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ tarrigan: two coiled horns, two hammering feet and a tail to lean on
def tarrigan(b,s,J,M,rng):
    indigo,lilac,mint=cols_of(b); dk=lids(indigo); horn=hexc("#e8a83c"); wool=mix(lilac,WHITE,.3); deep=mix(indigo,hexc("#0c0624"),.45)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,1.16,-.24)
    s.ell(V(0,.66,.10),V(.25,.24,.25),"root","body",.10); s.cone(V(0,.68,.08),V(0,.98,-.06),.21,.23,"chest","body",.09); s.ell(H,V(.21,.19,.21),"head","body",.06)
    s.cone(V(0,1.12,-.34),V(0,1.06,-.52),.12,.085,"jaw","body",.05); s.cone(V(0,.98,-.06),H,.15,.14,"neck","body",.06)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; K=V(q*.36,.44,-.14); s.ell(V(q*.27,.56,.08),V(.15,.20,.20),u,"leg",.03); s.cone(V(q*.27,.56,.08),K,.13,.085,u,"leg",.02)
        an=V(q*.36,.13,.14); s.cone(K,an,.078,.060,l,"leg",.02); s.cone(an,V(q*.40,.10,-.30),.090,.125,l,"leg",.03)
        a,ab=f"arm{i}",f"arm{i}b"; el=V(q*.40,.80,-.04); s.cone(J[a],el,.085,.060,a,"arm",.03); s.cone(el,V(q*.20,.78,-.34),.055,.070,ab,"arm",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,indigo); c=paint_on(c,smooth(1.15,1.05,y)*smooth(-.38,-.46,z),lilac)
        c=paint_on(c,smooth(.16,.08,np.abs(x))*smooth(-.04,-.14,z)*smooth(1.02,.9,y),lilac); c=paint_on(c,smooth(.22,.14,y),deep); return c
    m=bake(M,s,1600,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    lump(M,V(0,1.09,-.555),V(.055,.040,.030),V(0,0,-1),deep,_one(M,"jaw"),rng,8,5,.0,1.0)
    for q in(-1,1):
        l=_one(M,"leg0l" if q<0 else "leg1l")
        lump(M,V(q*.40,.085,-.34),V(.135,.085,.155),V(0,1,0),horn,l,rng,11,7,.04,1.0); ring(M,V(q*.40,.125,-.32),.125,V(0,1,0),.022,l,mint,4,14,.6,sq=1.1)
        # horns: each one winds a full turn and a half beside the head
        c=H+V(q*.36,.08,.06)
        arc(M,c,V(0,0,1),V(0,1,0),(.30,.27,.22,.17,.11),2.2,2.2-np.pi*2.9,[.105,.098,.082,.062,.040,.010],wh,(horn,mix(horn,WHITE,.45)),8,40)
        for t,r in((1.3,.29),(.4,.275),(-.5,.262),(-1.4,.24),(-2.3,.215)):
            p=c+V(0,np.sin(t)*r,np.cos(t)*r); ring(M,p,.094*(r/.29),V(0,np.cos(t),-np.sin(t)),.013,wh,mix(horn,dk,.45),3,10,line=0)
        pipe(M,[H+V(q*.10,.13,0),H+V(q*.22,.26,.02),c+V(0,np.sin(2.2)*.30,np.cos(2.2)*.30)],[.085,.095,.095],lambda x:wh,(horn,horn),8,line=1.0,rings=8)
    # wool swept back by its own speed
    for k,(p,r) in enumerate(((V(0,1.04,.06),.17),(V(-.17,.96,.10),.14),(V(.17,.96,.10),.14),(V(0,.90,.24),.16),(V(-.10,.80,.34),.11),(V(.10,.80,.34),.11),(V(0,1.00,.28),.10))):
        lump(M,p,V(r,r*.85,r*1.2),norm(V(0,1,.5)),wool if k%2==0 else mix(wool,lilac,.5),wc,rng,9,6,.16,.8)
    for x,z in((0,.02),(-.09,.06),(.09,.06)): M.crystal(V(x,1.20+(.04 if x==0 else 0),z),norm(V(x,.5,1)),.30,.060,"chest",wool,mint,.3,4)
    # the third leg: a tail as thick as a post, set on the ground behind
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    pts=[V(0,.58,.28),V(0,.34,.55),V(0,.09,.80),V(0,.07,1.06)]
    pipe(M,pts,[.165,.130,.095,.070],wf,(indigo,deep),9,line=1.0,rings=18)
    sp=locks.Spine(pts)
    for i,u in enumerate((.25,.45,.62)): ring(M,sp.at(u),np.interp(u,np.linspace(0,1,4),(.165,.130,.095,.070))*1.03,sp.tan(u),.022,wf(sp.at(u)),mint if i%2==0 else horn,4,12,.3,line=.5)
    wt=_one(M,"tail3")
    for d in((0,.5,1),(.8,.1,1),(-.8,.1,1)): M.crystal(V(0,.09,1.06),norm(V(*d)),.20,.055,"tail3",horn,WHITE*.95,.1,5)
    for q in(-1,1): zap(M,H+V(q*.36,.40,.06),H+V(q*.55,.62,.02),wh,mint,rng,4,.05,.013)
    pts_=face(M,s,skin,H+V(0,.0,0),.088,mint,"proud",aim=(.44,.08,-.89),lidc=dk)
    for p in pts_: brow(M,skin,p,.088,dk,.30,H,1.18)
    shut(M,skin,s,H,[(x,-.52+.20*x) for x in np.linspace(-.24,.24,6)],dk,.012)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ thawbok: a lookout frog standing tall on two mauls of ice
def thawbok(b,s,J,M,rng):
    wine,pale,ice=cols_of(b); dk=lids(wine); white=mix(pale,WHITE,.5); deep=mix(ice,hexc("#1a4a9a"),.45); brown=mix(wine,hexc("#c8643a"),.3)
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,1.18,-.14)
    s.ell(V(0,.74,.06),V(.25,.27,.23),"root","body",.11); s.ell(V(0,.93,-.02),V(.21,.21,.19),"chest","body",.11); s.ell(H,V(.34,.19,.25),"head","body",.09); s.ell(V(0,1.09,-.22),V(.30,.11,.19),"jaw","body",.06)
    for q in(-1,1): s.ell(H+V(q*.20,.18,-.02),V(.135,.135,.13),"head","body",.04)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; K=V(q*.52,.56,-.16); s.cone(V(q*.17,.70,.08),K,.145,.085,u,"leg",.04); an=V(q*.34,.22,.20); s.cone(K,an,.085,.052,l,"leg",.02); s.cone(an,V(q*.38,.16,-.06),.055,.065,l,"leg",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,brown)
        c=paint_on(c,smooth(1.0,.82,np.sqrt((x/.22)**2+((y-.80)/.30)**2))*smooth(-.04,-.14,z),white); c=paint_on(c,smooth(1.14,1.08,y)*smooth(-.20,-.30,z),white)
        spots=smooth(.72,.9,np.sin(x*21+1)*np.sin(y*19)*np.sin(z*23+2)*.5+np.sin(x*11)*np.sin(z*13+y*9)*.5+.25)
        c=paint_on(c,spots*smooth(-.02,.08,z),mix(wine,dk,.35)); return c
    m=bake(M,s,2200,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    shut(M,skin,s,H,[(x,-.34+.20*x*x) for x in np.linspace(-.85,.85,13)],dk,.017)
    for i,q in enumerate((-1,1)):
        a,ab=_one(M,f"arm{i}"),_one(M,f"arm{i}b"); sh=J[f"arm{i}"]; el=V(q*.45,.86,-.08); hd=V(q*.44,.66,-.26)
        pipe(M,[sh*V(.6,1,1),sh,el],[.040,.062,.048],lambda p,a=a:a,(brown,brown),9,line=1.0,rings=8); lump(M,el,V(.048,.048,.048),V(0,1,0),brown,ab,rng,9,7,.0,.8)
        pipe(M,[el,(el+hd)*.5,hd],[.044,.039,.036],lambda p,ab=ab:ab,(brown,brown),8,line=1.0,rings=7)
        for d in(-.06,.0,.06):
            tip=hd+V(q*d,-.09,-.06); pipe(M,[hd,tip],[.028,.018],lambda p,ab=ab:ab,(brown,brown),6,line=1.0,rings=3); lump(M,tip,V(.030,.030,.030),V(0,1,0),mix(brown,white,.35),ab,rng,7,5,.0,.8)
    for i,q in enumerate((-1,1)):
        l=_one(M,f"leg{i}l"); c=V(q*.40,.19,-.14)
        # the maul: a block of its own ice grown round each foot, bands and broken points
        lathe(M,V(c[0],0,c[2]),((.165,.005),(.215,.06),(.205,.24),(.14,.33),(.04,.35)),lambda t,u,p:mix(deep,ice,min(1,t*1.4)) if int(u*7)%2 else mix(ice,white,t*.7),l,7,0.,.004,line=1.0,glow=.15)
        ring(M,V(c[0],.15,c[2]),.215,V(0,1,0),.020,l,white,4,14,.3)
        for a,L in((-.9,.22),(.9,.22),(0,.28)):
            d=norm(V(np.sin(a)*1.0+q*.15,.16,-np.cos(a))); M.crystal(c+d*.17,d,L,.060,f"leg{i}l",ice,white,.3,4)
        M.crystal(c+V(q*.10,.12,.06),norm(V(q*1.2,1,.5)),.22,.060,f"leg{i}l",ice,white,.3,4)
    # a floe of old ice carried on the back, cracked in three, and its drips frozen into a cape
    C=V(0,1.00,.34); up=norm(V(0,.42,1.)); ax=V(1,0,0); ay=np.cross(up,ax); ay=ay if ay[1]>0 else -ay
    def at(x,y,d=0.): return C+ax*x+ay*y+up*d
    def slab(P,w,d):
        n=len(P); c=np.mean(P,0); F=[at(x,y,d) for x,y in P]; B=[at(c[0]+(x-c[0])*1.06,c[1]+(y-c[1])*1.06,d-.085) for x,y in P]; mid=at(c[0],c[1],d+.018)
        def flat(pts,cs,away):
            m=norm(np.cross(pts[1]-pts[0],pts[2]-pts[0])); m=m if np.dot(m,away)>0 else -m
            T=np.array([(0,1,2),(0,2,3)][:len(pts)-2]); M.add(pts,M_orient(np.array(pts),T,m),[m]*len(pts),cs,(.12,0),w=np.tile(w,(len(pts),1)),line=1.0)
        def M_orient(P_,T,m):
            fn=np.cross(P_[T[:,1]]-P_[T[:,0]],P_[T[:,2]]-P_[T[:,0]]); bad=fn@m<0; T=T.copy(); T[bad]=T[bad][:,::-1]; return T
        for k in range(n):
            l=(k+1)%n; hi=mix(ice,white,.35+.4*(k%2))
            flat([F[k],F[l],mid],[hi,hi,white],up); flat([B[k],B[l],at(c[0],c[1],d-.085)],[deep,deep,deep],-up); flat([B[k],B[l],F[l],F[k]],[deep,deep,ice,ice],(F[k]+F[l])*.5-at(c[0],c[1],d))
    for P,w,d in ((((-.40,-.02),(-.36,.24),(-.16,.36),(-.03,.14),(-.08,-.10),(-.28,-.16)),wc,.0),
                  (((-.12,.36),(.14,.42),(.38,.22),(.19,.10),(.02,.14)),wc,.035),
                  (((.02,.08),(.21,.05),(.42,.16),(.38,-.12),(.14,-.20),(-.02,-.10)),wc,.01)): slab(P,w,d)
    for x,y,L in ((-.37,-.06,.22),(-.27,-.17,.36),(-.15,-.14,.24),(-.05,-.11,.42),(.05,-.14,.26),(.15,-.21,.38),(.27,-.17,.22),(.37,-.12,.30),(-.40,.12,.18),(.42,.10,.18)):
        o=at(x,y,-.03); M.crystal(o,norm(V(x*.25,-1,.28)),L,.040,"chest",ice,white,.3,5)
    for x,y,L in ((-.22,.33,.20),(.16,.40,.26),(.32,.27,.15)): M.crystal(at(x,y,-.02),norm(V(x*.7,1,.35)),L,.055,"chest",ice,white,.3,4)
    for q in(-1,1):
        ring(M,V(q*.445,.70,-.23),.048,V(q*.2,1,.9),.018,_one(M,"arm0b" if q<0 else "arm1b"),ice,4,10,.3)
        p,n=on(s,H+V(q*.02,-.02,0),norm(V(q*.22,.0,-1))); lump(M,p+n*.004,V(.018,.014,.008),n,dk,wh,rng,6,3,.0,0.)
    pts=[]
    for q in(-1,1):
        c=H+V(q*.20,.18,-.02); d=norm(V(q*.50,.10,-.86)); p=s.surf(c,d); nn=norm(s.grad(p[None])[0]*.5+d*.5); pts.append(p)
        faces.eye(M,skin,p,nn,.105,ice,"eyes","proud",c,mix(brown,dk,.45))
        pipe(M,[c+V(q*(-.11),.085,-.09),c+V(q*.01,.150,-.085),c+V(q*.13,.135,-.02)],[.014,.034,.010],lambda x:wh,(mix(wine,dk,.2),mix(wine,dk,.2)),5,line=.8,rings=9)
    s.bones["eyes"]=(np.mean(pts,0),"head")
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ the octopuses: one family of domed head, gem and eight arms; three lives
def _arm(M,pts,rads,i,knee,cols,sides,rings,suck=None,bands=None,glow=0.):
    u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l")
    sp=locks.Spine(pts); k=knee
    def wf(p):
        t=np.clip((np.hypot(p[0],p[2])-k+.10)/.20,0,1); return u*(1-t)+l*t      # a soft elbow: a hard split tears when it bends
    pipe(M,pts,rads,wf,cols,sides,line=1.0,rings=rings,glow=glow)
    if suck is not None:
        for t in np.linspace(.42,.90,4):
            o=sp.at(t); r=np.interp(t,np.linspace(0,1,len(rads)),rads); tg=sp.tan(t); dn=norm(V(0,-1,0)+tg*tg[1]); out=norm(V(o[0],0,o[2]))
            lump(M,o+norm(out*.5+dn*.0+V(0,.8,0)*(1 if suck[1] else 0))*r*.92,V(r*.42,r*.22,r*.42),norm(out*.5+V(0,.8,0)),suck[0],wf(o),rng_,6,3,.0,0.,.2)
    if bands is not None:
        col,n=bands
        for j,t in enumerate(np.linspace(.18,.84,n)):
            o=sp.at(t); ring(M,o,np.interp(t,np.linspace(0,1,len(rads)),rads)*1.02,sp.tan(t),np.interp(t,(0,1),(.022,.012)),wf(o),col,3,9,glow,line=0)
rng_=np.random.default_rng(5)

def flowlet(b,s,J,M,rng):
    teal,cream,coral=cols_of(b); dk=lids(teal); crust=hexc("#4a3038"); hot=hexc("#ffb02e"); deep=mix(teal,hexc("#04282c"),.4)
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.72,.0)
    s.ell(H,V(.29,.27,.28),"head","body",.06); s.ell(V(0,.52,0),V(.20,.13,.20),"root","body",.09)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal); c=paint_on(c,smooth(.70,.60,y)*smooth(-.08,-.18,z),cream); c=paint_on(c,smooth(.56,.48,y),cream); return c
    m=bake(M,s,1500,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    # on tiptoe: every arm arches high and only its tip touches the hot ground
    for i in range(8):
        a=(i+.5)*np.pi/4; d=V(np.sin(a),0,-np.cos(a)) if True else None; K=J[f"leg{i}l"]; d=norm(V(K[0],0,K[2]))
        lift=.16 if i in(0,6) else 0.      # one front arm is always held up off the heat
        low=.15 if i in(0,7) else 0.      # the front pair stays under the chin
        pts=[V(0,.50-low*.6,0)+d*.12,d*.33+V(0,.60-low,0),d*.55+V(0,.50+lift*.4-low,0),d*.66+V(0,.20+lift,0),d*.72+V(0,.025+lift*1.3,0),d*.82+V(0,.040+lift*1.8,0)]
        _arm(M,pts,[.085,.066,.050,.038,.030,.014],i,.46,(teal,deep),6,16,suck=(cream,True))
        lump(M,pts[4],V(.050,.040,.050),V(0,1,0),coral,_one(M,f"leg{i}l"),rng,8,5,.0,1.0,.3)
    for a0,r,z in((.0,.10,-.52),(1.0,.09,.55)): pass
    # a cap of crust it peeled off the flow, still warm along the cracks
    lump(M,H+V(0,.24,.03),V(.31,.12,.29),V(0,1,0),crust,wh,rng,13,8,.14,1.0)
    for k in range(5):
        a=k*2*np.pi/5+.4; p=[H+V(0,.375,.03),H+V(np.sin(a)*.16,.36,.03+np.cos(a)*.15),H+V(np.sin(a+.25)*.295,.27,.03+np.cos(a+.25)*.275)]
        pipe(M,p,[.022,.018,.006],lambda x:wh,(hot,mix(hot,coral,.6)),4,glow=.9,line=0,rings=8)
    lump(M,H+V(0,.40,.03),V(.055,.075,.055),V(0,1,0),hot,wh,rng,7,5,.1,0.,.8)
    g=s.surf(H,norm(V(0,.42,-1))); shard(M,g+V(0,0,.015),V(0,.2,-1),.075,.062,wh,coral,WHITE*.95,.7,6)
    pts_=face(M,s,skin,H+V(0,-.03,0),.108,coral,"bright",aim=(.46,.04,-.89),lidc=dk)
    mouth(M,skin,on(s,H,norm(V(0,-.55,-1))),.036,.030,"head",dk,hexc("#54101c"),hexc("#ff8a80"))
    finish(M,s,low=.3,stroke=.35)

def braidarm(b,s,J,M,rng):
    teal,cream,rose=cols_of(b); dk=lids(teal); deep=mix(teal,hexc("#04282c"),.45); rock=hexc("#7a665e"); rock2=hexc("#a08878"); shade=hexc("#4a3a3a")
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.74,-.04)
    s.ell(H,V(.34,.28,.31),"head","body",.06); s.ell(V(0,.52,0),V(.27,.17,.27),"root","body",.10)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal); c=paint_on(c,smooth(.66,.56,y)*smooth(-.14,-.24,z),cream); c=paint_on(c,smooth(.50,.42,y),cream); return c
    m=bake(M,s,1100,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # thick braided arms; the four forward and side ones curl up round a stone apiece
    held={0:(.15,rock),7:(.17,rock2),2:(.13,shade),5:(.14,rock)}
    for i in range(8):
        K=J[f"leg{i}l"]; d=norm(V(K[0],0,K[2]))
        if i in held:
            side=norm(np.cross(V(0,1,0),d)); r,c=held[i]; o=d*(1.02 if i in(0,7) else 1.06)
            pts=[V(0,.54,0)+d*.20,d*.50+V(0,.40,0),d*.72+V(0,.12,0),d*.96+V(0,.09,0),d*1.20+V(0,.22,0),d*1.20+V(0,.46,0),d*.98+V(0,.52,0)]
            _arm(M,pts,[.130,.112,.098,.082,.064,.046,.018],i,.55,(teal,deep),6,19,bands=(cream,5))
            lump(M,o+V(0,.31,0),V(r*1.1,r*.95,r),V(0,1,0),c,_one(M,f"leg{i}l"),rng,8,6,.20,1.0)
        else:
            pts=[V(0,.54,0)+d*.20,d*.48+V(0,.34,0),d*.70+V(0,.09,0),d*.98+V(0,.055,0),d*1.14+V(0,.04,0)]
            _arm(M,pts,[.130,.108,.085,.050,.016],i,.50,(teal,deep),6,12,bands=(cream,3))
    # the disguise: a heap of rubble piled on its head, moss and all
    for k,(p,r,c) in enumerate(((V(0,1.10,.06),.21,rock),(V(-.24,.99,.04),.17,rock2),(V(.25,.98,.08),.16,shade),(V(.02,.97,.28),.20,rock2),(V(.10,1.29,.08),.14,rock2),(V(-.11,1.26,.02),.11,shade),(V(-.19,.86,.24),.15,rock),(V(.20,.85,.25),.14,rock),(V(.01,1.43,.07),.085,rock),(V(0,.78,.33),.14,shade))):
        lump(M,p,V(r,r*.82,r*.94),norm(V(rng.uniform(-.4,.4),1,rng.uniform(-.4,.4))),c,wh if p[1]>.9 and p[2]<.2 else wr,rng,7,5,.22,1.0)
    for p,r in((V(-.08,1.33,-.02),.07),(V(.22,1.08,.02),.08),(V(-.24,1.11,.0),.06)):
        lump(M,p,V(r,r*.45,r),V(0,1,0),hexc("#6a9a48"),wh,rng,8,5,.3,.7)
    for q in(-1,1): pipe(M,[H+V(q*.20,.20,-.12),H+V(q*.38,.38,-.16),H+V(q*.42,.60,-.10),H+V(q*.34,.72,.0)],[.075,.056,.036,.005],lambda x:wh,(hexc("#6a4030"),rock2),7,line=1.0,rings=12)
    g=s.surf(H,norm(V(0,.62,-1))); shard(M,g+V(0,0,.015),V(0,.3,-1),.10,.085,wh,rose,WHITE*.95,.7,6)
    pts_=face(M,s,skin,H+V(0,-.02,0),.108,rose,"proud",aim=(.44,.02,-.90),lidc=dk)
    for p in pts_: brow(M,skin,p,.108,dk,.22,H,1.14)
    shut(M,skin,s,H,[(x,-.54+.35*x*x) for x in np.linspace(-.3,.3,7)],dk,.015)
    finish(M,s,low=.3,stroke=.4)

def calderax(b,s,J,M,rng):
    abyss,mint,flame=cols_of(b); dk=mix(abyss,hexc("#010a0c"),.55); teal=mix(abyss,hexc("#1a9a94"),.35); stone=mix(abyss,hexc("#4a3438"),.55); hot=hexc("#ff7a14"); gold=hexc("#ffd23a")
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.84,-.16)
    s.ell(H,V(.40,.30,.34),"head","body",.06); s.ell(V(0,.66,0),V(.36,.20,.36),"root","body",.10)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal); c=paint_on(c,smooth(.78,.66,y)*smooth(-.28,-.38,z),mint); c=paint_on(c,smooth(.60,.50,y),mint); return c
    m=bake(M,s,1000,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    for i in range(8):
        K=J[f"leg{i}l"]; d=norm(V(K[0],0,K[2])); side=norm(np.cross(V(0,1,0),d))
        pts=[V(0,.66,0)+d*.26,d*.62+V(0,.46,0),d*.86+V(0,.12,0),d*1.14+V(0,.075,0)+side*.05,d*1.38+V(0,.06,0)-side*.05]
        _arm(M,pts,[.165,.140,.110,.068,.016],i,.62,(abyss,teal),7,15,bands=(mint,3),glow=.0)
        lump(M,d*.90+V(0,.19,0),V(.070,.055,.070),norm(d+V(0,1.2,0)),stone,_one(M,f"leg{i}l"),rng,7,4,.2,.8)
    # the mantle grown into a second caldera: a cone of crusted stone brim-full of lava
    C=V(0,0,.20)
    prof=((.52,.86),(.47,1.10),(.37,1.40),(.29,1.72),(.33,1.90),(.40,1.96))
    def flank(t,u,p): return mix(stone,dk,.5) if int(u*13+t*3)%4==0 else mix(teal,stone,min(1,t*1.8))
    lathe(M,C,prof,flank,wh,26,0.,.05,lambda t,u,p:mix(dk,hot,max(0,t-.6)*2.5),line=1.0,wavy=.10,lobes=9)
    lathe(M,C,((.355,1.885),(.24,1.91),(.12,1.93),(.01,1.94)),lambda t,u,p:mix(hot,gold,t),wh,20,0.,.004,line=0,glow=.85)
    ring(M,C+V(0,1.965,0),.395,V(0,1,0),.045,wh,stone,5,24)
    # a cooled ledge on its back, where a rider can sit out of the spill
    wk=_one(M,"head")
    lump(M,V(0,1.22,.74),V(.30,.090,.24),V(0,1,0),mix(stone,dk,.3),wk,rng,12,6,.12,1.0)
    ring(M,V(0,1.30,.76),.16,V(0,1,0),.022,wk,hot,4,14,.8)
    for q in(-1,1): M.crystal(V(q*.25,1.22,.74),norm(V(q*.6,1,.1)),.30,.060,"head",stone,flame,.15,4)
    # it tips out: runs of lava down the side facing its anger
    for a,y1,wd in((3.14,.98,.060),(2.55,1.28,.045),(3.85,1.42,.040),(1.2,1.20,.045),(5.3,1.52,.036)):
        rr=lambda y: float(np.interp(y,[q[1] for q in prof],[q[0] for q in prof]))
        pts=[C+V(np.sin(a+.10*np.sin(k*2.3))*(rr(y)+.028),y,np.cos(a+.10*np.sin(k*2.3))*(rr(y)+.028)) for k,y in enumerate(np.linspace(1.975,y1,6))]
        pipe(M,pts,[wd,wd*.7,wd*.8,wd*.6,wd*.9,wd*1.15],lambda p:wh,(gold,hot),5,glow=.85,line=0,rings=12)
    for p,r in(((.0,2.14,.20),.070),((.20,2.22,.10),.042),((-.18,2.18,.30),.050),((.06,2.36,.24),.032)):
        lump(M,V(*p),V(r,r*1.25,r),V(0,1,0),gold,wh,rng,7,5,.1,0.,.85)
    for q in(-1,1):
        M.crystal(V(q*.34,1.14,.20),norm(V(q,.75,0)),.46,.085,"head",stone,flame,.15,5)
        M.crystal(V(q*.27,1.45,.34),norm(V(q*.8,.9,.4)),.30,.065,"head",stone,flame,.15,4)
    g=s.surf(H,norm(V(0,.52,-1))); shard(M,g+V(0,0,.02),V(0,.3,-1),.13,.11,wh,flame,WHITE*.97,.85,6)
    pts_=face(M,s,skin,H+V(0,-.02,0),.108,flame,"proud",aim=(.42,.0,-.91),lidc=dk)
    for p in pts_: brow(M,skin,p,.108,dk,.34,H,1.08)
    for q in(-1,1): pipe(M,[s.surf(H,norm(V(q*.18,-.40,-1))),H+V(q*.16,-.24,-.34),H+V(q*.20,-.38,-.30),H+V(q*.30,-.42,-.28)],[.050,.040,.024,.006],lambda x:wh,(mint,teal),6,line=1.0,rings=10)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ lurrik: lies flat and dangles one little light
def lurrik(b,s,J,M,rng):
    teal,sand,glow_=cols_of(b); dk=lids(teal); dune=mix(sand,hexc("#c89a58"),.45); deep=mix(teal,hexc("#052825"),.45); hot=hexc("#ffb830")
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.25,-.20)
    s.ell(V(0,.20,.08),V(.38,.12,.36),"root","body",.08); s.ell(H,V(.27,.14,.22),"head","body",.09)
    for q in(-1,1): s.cone(H+V(q*.13,.02,-.03),H+V(q*.17,.22,-.07),.085,.075,"head","body",.05); s.ell(H+V(q*.17,.23,-.07),V(.105,.10,.10),"head","body",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal); c=paint_on(c,smooth(.19,.12,y),sand)
        # its back wears the sand it lives under, ripples and all
        c=paint_on(c,smooth(.22,.27,y)*smooth(-.10,.02,z),dune); c=paint_on(c,smooth(.22,.27,y)*smooth(-.10,.02,z)*smooth(.5,.85,np.sin(np.hypot(x,z-.08)*52)),sand)
        return c
    m=bake(M,s,1500,.012,colour); skin=faces.Skin(s,m["v"],m["f"])
    for p,r in((V(-.18,.31,.14),.055),(V(.20,.30,.04),.042),(V(.05,.32,.26),.034),(V(-.06,.32,-.02),.026),(V(.24,.28,.24),.030)):
        lump(M,p,V(r,r*.7,r),V(0,1,0),mix(dune,dk,.25),wr,rng,7,5,.2,.9)
    feet=[V((-1 if i%2==0 else 1)*(.70,.76,.68)[i//2],0,(-.34,.06,.46)[i//2]) for i in range(6)]
    legs_jointed(M,J,rng,feet,.040,teal,dune,.4,band=sand,tuft=dune)
    for i,q in enumerate((-1,1)):
        a,ab=_one(M,f"arm{i}"),_one(M,f"arm{i}b"); el=J[f"arm{i}b"]; h=V(q*.46,.16,-.54)
        pipe(M,[V(q*.20,.22,-.28),el,h],[.052,.048,.060],lambda p,a=a,ab=ab,el=el,q=q:a if q*p[0]<q*el[0] else ab,(teal,deep),7,line=1.0,rings=9)
        for dx,L in((.055,.19),(-.035,.14)): M.crystal(h+V(q*dx*.6,0,-.02),norm(V(q*dx*4,0,-1)),L,.038,f"arm{i}b",deep,sand,.0,5)
    # the lamp: a thin stalk of a tail holding one drop of white heat high over its own nose
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"]],["root","tail1","tail2","tail3","tail4"])
    pts=[V(0,.24,.38),V(0,.45,.70),V(0,.92,.82),V(0,1.32,.55),V(0,1.42,.14),V(0,1.28,-.05)]
    pipe(M,pts,[.095,.070,.048,.034,.026,.022],wf,(teal,sand),7,line=1.0,rings=30)
    sp=locks.Spine(pts)
    for i,u in enumerate(np.linspace(.10,.62,7)): ring(M,sp.at(u),np.interp(u,np.linspace(0,1,6),(.095,.070,.048,.034,.026,.022))*1.03,sp.tan(u),.014,wf(sp.at(u)),dune if i%2 else deep,3,9,line=.4)
    B=V(0,1.08,-.08); wt=wf(B)
    lump(M,B,V(.140,.165,.140),V(0,1,0),glow_,wt,rng,13,10,.0,0.,.95)
    shard(M,B+V(0,-.14,0),V(0,-1,-.05),.17,.070,wt,glow_,hot,.95,7)
    for k in range(5):
        a=k*2*np.pi/5; M.crystal(B+V(np.cos(a)*.06,.14,np.sin(a)*.06),norm(V(np.cos(a),.35,np.sin(a))),.12,.030,"tail4",deep,sand,0,4)
    for a0 in(.4,2.5,4.6): ring(M,B,.245,V(0,0,1),.009,wt,hot,3,6,.8,0,0,a0,a0+.8)
    pts_=[]
    for q in(-1,1):
        c=H+V(q*.17,.23,-.07); d=norm(V(q*.30,.14,-.94)); p=s.surf(c,d); pts_.append(p); faces.eye(M,skin,p,d,.082,glow_,"eyes","bright",c,dk)
    s.bones["eyes"]=(np.mean(pts_,0),"head")
    shut(M,skin,s,H,[(x,-.20+.55*x*x-.14) for x in np.linspace(-.30,.30,7)],dk,.013)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ basqira: rears its tail and opens every lit plate at once
def basqira(b,s,J,M,rng):
    teal,bronze,glow_=cols_of(b); dk=lids(teal); deep=mix(teal,hexc("#04222a"),.45); hot=hexc("#ff8a1c"); gold=mix(bronze,hexc("#ffcc40"),.4)
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.45,-.48)
    s.ell(V(0,.41,.12),V(.30,.19,.36),"root","body",.09); s.ell(V(0,.41,-.20),V(.27,.18,.24),"chest","body",.09); s.ell(H,V(.24,.19,.20),"head","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal); c=paint_on(c,smooth(.36,.28,y),bronze)
        c=paint_on(c,smooth(.72,.92,np.sin(z*24))*smooth(.46,.54,y)*smooth(-.2,-.1,z),bronze); c=paint_on(c,smooth(.56,.62,y)*smooth(-.36,-.46,z),deep); return c
    m=bake(M,s,900,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    feet=[V((-1 if i%2==0 else 1)*(1.0,1.08,.98)[i//2],0,(-.52,.04,.66)[i//2]) for i in range(6)]
    legs_jointed(M,J,rng,feet,.058,teal,bronze,.5,band=gold,tuft=hot)
    # claws like two half-shields, held before the face
    for i,q in enumerate((-1,1)):
        a,ab=_one(M,f"arm{i}"),_one(M,f"arm{i}b"); el=J[f"arm{i}b"]; h=V(q*.62,.40,-.92)
        pipe(M,[V(q*.22,.40,-.40),el,h],[.085,.072,.075],lambda p,a=a,ab=ab,el=el,q=q:a if q*p[0]<q*el[0] else ab,(teal,deep),6,line=1.0,rings=8)
        c=h+V(0,.02,-.08)
        lump(M,c,V(.21,.17,.10),norm(V(q*.3,1,0)),deep,ab,rng,11,7,.02,1.0)
        for dx,dy in((-q*.13,.02),(q*.02,-.01),(q*.17,.04)): M.crystal(c+V(dx,dy,-.05),norm(V(dx*.5,dy,-1)),.24,.052,f"arm{i}b",bronze,glow_,.1,5)
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"]],["root","tail1","tail2","tail3","tail4"])
    pts=[V(0,.43,.42),V(0,.66,.78),V(0,1.07,.90),V(0,1.44,.64),V(0,1.52,.30)]
    pipe(M,pts,[.15,.125,.100,.082,.066],wf,(teal,deep),8,line=1.0,rings=24)
    sp=locks.Spine(pts)
    for i,u in enumerate((.14,.32,.5,.68,.86)): ring(M,sp.at(u),np.interp(u,np.linspace(0,1,5),(.15,.125,.100,.082,.066))*1.03,sp.tan(u),.018,wf(sp.at(u)),bronze,3,10,line=.4)
    # the fan: nine broad plates standing in a half wheel behind the sting
    O=V(0,1.12,.78); wt=_one(M,"tail3")
    U=np.linspace(0,1,7)
    for k in range(9):
        a=(k/8-.5)*3.75; d=V(np.sin(a),np.cos(a),0); side=V(np.cos(a),-np.sin(a),0); L=1.02-.06*abs(k-4); z=.012*(k%2)
        g=[];C=[];G=[]
        for u,wd in((0,.035),(.22,.075),(.45,.125),(.68,.165),(.84,.150),(.95,.095),(1.0,.008)):
            o=O+d*(.08+L*u)+V(0,0,z+.10*u*u)
            g.append([o-side*wd,o+V(0,0,-.025*np.sin(np.pi*u)),o+side*wd]); c=mix(bronze,hot,min(1,u*1.35)); C.append([mix(c,deep,.25),mix(c,glow_,smooth(.45,.85,u)),mix(c,deep,.25)]); G.append([wt]*3)
        g=np.array(g); sheet(M,g,np.array(C),np.array(G),.030,glow=.45,line=1.0)
        lump(M,O+d*(.08+L*.70)+V(0,0,z+.02),V(.052,.052,.022),V(0,0,-1),glow_,wt,rng,8,4,.0,0.,.95)
    B=V(0,1.50,.16); wb=_one(M,"tail4")
    lump(M,B,V(.115,.105,.125),V(0,1,0),gold,wb,rng,11,8,.0,1.0,.2)
    M.crystal(B+V(0,-.02,-.10),norm(V(0,-.45,-1)),.30,.070,"tail4",glow_,WHITE*.97,.95,6)
    for q in(-1,1):
        p=[H+V(q*.10,.15,-.08),H+V(q*.22,.34,-.18),H+V(q*.38,.38,-.24)]
        pipe(M,p,[.022,.016,.012],lambda x:wh,(deep,bronze),5,line=.8,rings=9); lump(M,p[-1],V(.045,.045,.045),V(0,1,0),glow_,wh,rng,8,5,.0,0.,.7)
        pipe(M,[s.surf(H,norm(V(q*.34,-.45,-1))),H+V(q*.11,-.19,-.19),H+V(q*.04,-.22,-.21)],[.040,.028,.004],lambda x:wh,(bronze,glow_),5,line=1.0,rings=7)
    pts_=face(M,s,skin,H+V(0,.015,0),.096,glow_,"proud",aim=(.44,.14,-.89),lidc=dk)
    for p in pts_: brow(M,skin,p,.096,dk,.20,H,1.2)
    finish(M,s,low=.35,stroke=.4)

HAND=dict(trunkcoil=trunkcoil,tiklet=tiklet,tarrigan=tarrigan,thawbok=thawbok,flowlet=flowlet,braidarm=braidarm,calderax=calderax,lurrik=lurrik,basqira=basqira)
