"""Seven of the common kind: a bird that is a dead branch, a twig that wants to play, a plough with a face, a well-finder
with a seat behind its ears, a lamp-maker with a canopy of threads, a boxer with boiling fists, a magnet's scrapheap."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces, locks
from hero import leaf, bake, _one, closed, tongue, grad, ear
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge
from hand3 import on, mouth
from hand26 import jleg
from hand27 import keep, smile
from hand28 import ramp, near

def limb(M,pts,rads,w,cols,sides=6,rings=None,line=1.0,glow=0.):
    pipe(M,pts,rads,lambda p:w,cols,sides,line=line,rings=rings or len(pts)*2,glow=glow)

# ------------------------------------------------------------------ gauntle: a dead branch with a patient eye
def gauntle(b,s,J,M,rng):
    main,belly,acc=cols_of(b); bark=mix(main,hexc("#6a5c50"),.45); bone=belly; gold=acc; dk=mix(bark,hexc("#140f0c"),.55); lichen=mix(gold,hexc("#a8b860"),.5)
    H=V(0,1.50,-.36)
    s.cone(V(0,.82,.14),V(0,1.02,-.12),.14,.17,"root","body",.07); s.cone(V(0,.84,.12),V(0,.72,.34),.12,.02,"root","body",.05)
    nk=[V(0,1.02,-.14),V(0,1.13,-.30),V(0,1.27,-.22),V(0,1.38,-.24),H]
    for i,(a,c) in enumerate(zip(nk,nk[1:])): s.cone(a,c,(.10,.065,.060,.055)[i],(.065,.060,.055,.075)[i],"neck" if i<3 else "head","body",.035)
    s.ell(nk[2],V(.085,.075,.085),"neck","knot",.02); s.ell(H,V(.13,.11,.14),"head","body",.035)
    # one leg stands, the other is drawn up into the belly feathers
    hip=V(.09,.82,.04); kn=V(.11,.50,-.04); ft=V(.11,.08,.04); J["leg1l"][:]=kn; s.bones["leg1l"]=(kn,"leg1u")
    s.cone(hip,kn,.085,.038,"leg1u","thigh",.03); s.ell(kn,V(.045,.045,.045),"leg1l","shin",.01); s.cone(kn,ft,.030,.024,"leg1l","shin",.01)
    hip2=V(-.09,.82,.04); kn2=V(-.13,.66,-.18); ft2=V(-.12,.70,.02); J["leg0l"][:]=kn2; s.bones["leg0l"]=(kn2,"leg0u")
    s.cone(hip2,kn2,.085,.038,"leg0u","thigh",.03); s.ell(kn2,V(.045,.045,.045),"leg0l","shin",.01); s.cone(kn2,ft2,.030,.022,"leg0l","shin",.01)
    for d in((-.12,-.05,-.15),(0,-.05,-.19),(.12,-.05,-.15),(0,-.05,.11)): s.cone(ft,ft+V(*d),.026,.010,"leg1l","shin",.008)
    for d in((-.05,-.09,.04),(.03,-.10,.05)): s.cone(ft2,ft2+V(*d),.022,.008,"leg0l","shin",.008)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,bark)
        g=np.sin(x*60+np.sin(y*14)*2+z*46); c=paint_on(c,smooth(.6,.95,g),dk); c=paint_on(c,smooth(-.7,-.95,g),mix(bark,bone,.45))
        c=paint_on(c,smooth(.6,.9,np.sin(x*17+y*11)*np.sin(z*19+y*7))*smooth(.2,.6,n[:,1]+.3),lichen)
        c=paint_on(c,part(m,"shin"),mix(dk,gold,.25)); c=paint_on(c,part(m,"knot"),dk)
        return c
    m=bake(M,s,1300,.012,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wn=_one(M,"neck")
    # crooked wings: limbs of a dead tree that fork and fork again, with rags of bark hanging
    for q in(-1,1):
        w0,w0b=_one(M,f"wing{0 if q<0 else 1}"),_one(M,f"wing{0 if q<0 else 1}b")
        sh=V(q*.12,1.06,-.08); el=V(q*.48,1.42,-.14); wr=V(q*.70,1.22,-.02); tip=V(q*1.06,1.52+.08*q,.02)
        limb(M,[sh,(sh+el)*.5+V(0,.02,0),el],[.085,.062,.055],w0,(bark,dk),7)
        limb(M,[el,(el+wr)*.5+V(q*.03,0,0),wr],[.058,.048,.042],w0b,(dk,bark),6)
        lump(M,el,V(.066,.066,.066),V(0,1,0),dk,w0,rng,8,5,.08,.9)
        limb(M,[wr,(wr+tip)*.5+V(0,-.03,0),tip],[.046,.030,.006],w0b,(bark,bone),6)
        for base,d,L,w in((el,V(q*.2,1,.1),.30,w0b),(wr,V(q*1,-.35,.1),.30,w0b),((wr+tip)*.5,V(-q*.1,1,0),.24,w0b),(el*.45+sh*.55,V(-q*.3,1,.05),.18,w0),(tip*.82+wr*.18,V(q*.9,.1,.3),.22,w0b)):
            mid=base+norm(d)*L*.55+V(q*.03,0,.02); limb(M,[base,mid,base+norm(d+V(q*.3,.1,0))*L],[.026,.017,.004],w,(dk,bone),5)
        for k,(a_,c_,w,L) in enumerate(((sh,el,w0,.30),(sh,el,w0,.38),(el,wr,w0b,.34),(el,wr,w0b,.42),(wr,tip,w0b,.34),(wr,tip,w0b,.26),(wr,tip,w0b,.18))):
            t=(.45,.85,.35,.80,.15,.5,.82)[k]; p=a_+(c_-a_)*t
            keep(M); leaf(M,p,norm(V(q*(.15+.1*(k%2)),-1,.22)),V(0,0,-1),L,.070,w,mix(bark,bone,.12+.2*(k%2)),mix(bone,bark,.25),dk,flut=.35,droop=.02,line=1.0)
    for k in range(5):     # a ragged fan of a tail
        leaf(M,V((k-2)*.035,.76,.28),norm(V((k-2)*.3,-.55,1)),V(0,1,.4),.34-.03*abs(k-2),.050,_one(M,"tail1"),bark,bone if k%2 else dk,dk,flut=.25,droop=.0)
    # a long grey bill, a snapped-twig crest, a gold eye
    keep(M); limb(M,[H+V(0,-.01,-.11),H+V(0,-.03,-.32),H+V(0,-.07,-.52)],[.055,.034,.005],wh,(gold,mix(bone,gold,.3),dk),7)
    limb(M,[H+V(0,-.06,-.10),H+V(0,-.075,-.30),H+V(0,-.085,-.44)],[.030,.018,.004],wh,(mix(gold,dk,.45),dk),5)
    for x,d,L in((0,V(0,1,.6),.30),(-.03,V(-.45,1,.3),.19),(.03,V(.5,.8,.7),.21)):
        p=H+V(x,.08,.04); limb(M,[p,p+norm(d)*L*.6,p+norm(d+V(0,.3,.4))*L],[.022,.014,.004],wh,(dk,bone),5)
    keep(M); leaf(M,H+V(0,.12,.10),norm(V(.3,.5,1)),V(0,1,-.4),.14,.05,wh,lichen,gold,mix(lichen,dk,.3),flut=.4)
    pts=face(M,s,skin,H,.062,gold,"calm",aim=(.85,.14,-.52),lidc=dk)
    for p in pts: brow(M,skin,p,.062,dk,.22,H,1.18)
    finish(M,s,low=.3,stroke=.45)

# ------------------------------------------------------------------ snagrel: a twig that waves at you, hoping to be asked to play
def snagrel(b,s,J,M,rng):
    main,belly,acc=cols_of(b); wood=mix(main,hexc("#8a5a3a"),.35); pale=belly; lime=acc; dk=mix(wood,hexc("#140a06"),.55)
    H=V(0,1.40,-.24)
    sp=[V(0,.66,.46),V(0,.72,.20),V(0,.78,-.04),V(0,1.04,-.16),V(0,1.28,-.22)]
    for i,(a,c) in enumerate(zip(sp,sp[1:])): s.cone(a,c,(.035,.11,.10,.075)[i],(.11,.10,.075,.065)[i],("root","root","chest","neck")[i],"body",.035)
    for p,r,bn in((sp[1],.125,"root"),(sp[3],.092,"neck")): s.ell(p,V(r,r*.7,r),bn,"knot",.02)
    s.ell(H,V(.20,.17,.17),"head","body",.05)
    for i in range(4):
        q=-1 if i%2==0 else 1; hind=i>1; u,l=f"leg{i}u",f"leg{i}l"; hip=V(q*.07,.70,.24 if hind else .0)
        kn=V(q*.36,.82,.40 if hind else -.08); ft=V(q*.46,.03,.56 if hind else -.16); J[l][:]=kn; s.bones[l]=(kn,u)
        s.cone(hip,kn,.050,.030,u,"body",.02); s.ell(kn,V(.048,.048,.048),l,"knot",.008); mid=(kn+ft)*.5+V(q*.06,.02,0); s.cone(kn,mid,.032,.026,l,"body",.008); s.cone(mid,ft,.028,.010,l,"body",.008)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,wood)
        g=np.sin(x*55+np.sin(y*13)*2.4+z*40); c=paint_on(c,smooth(.65,.95,g),dk); c=paint_on(c,smooth(-.75,-.95,g),pale)
        c=paint_on(c,part(m,"knot"),dk); f=smooth(-.2,-.6,n[:,2])*smooth(1.30,1.36,y); c=paint_on(c,f,pale)
        return c
    m=bake(M,s,1700,.011,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest"); wn=_one(M,"neck")
    def sprig(p,d,L,w,n=3):
        d=norm(V(*d)); side=norm(np.cross(d,V(0,0,1)))
        for k in range(n):
            keep(M); leaf(M,p,norm(d+side*(k-(n-1)*.5)*.9),V(0,0,-1),L*(1. if k==1 else .8),L*.34,w,mix(lime,hexc("#3a8a20"),.45),lime,hexc("#3a6a14"),flut=.45,droop=.05)
    # two long arms up and waving, each ending in a soft hook
    for i,q in enumerate((-1,1)):
        a,bb=f"arm{i}",f"arm{i}b"; sh=V(q*.07,1.14,-.20); el=V(q*.42,1.12+.10*i,-.30); hand=V(q*.52,1.52+.14*i,-.32); J[bb][:]=el; s.bones[bb]=(el,a)
        w1,w2=_one(M,a),_one(M,bb)
        limb(M,[sh,(sh+el)*.5+V(0,-.02,0),el],[.052,.038,.040],w1,(wood,dk),7)
        lump(M,el,V(.052,.052,.052),V(0,1,0),dk,w2,rng,8,5,.06,.9)
        limb(M,[el,(el+hand)*.5+V(q*.04,0,0),hand],[.036,.030,.034],w2,(dk,wood),7)
        limb(M,[hand,hand+V(q*.04,.13,-.02),hand+V(-q*.07,.20,-.03),hand+V(-q*.14,.11,-.03)],[.034,.028,.018,.004],w2,(wood,pale),6,rings=10)
        limb(M,[hand,hand+V(q*.12,.01,-.02),hand+V(q*.17,.07,-.02)],[.022,.012,.003],w2,(wood,pale),5)
        sprig(el+V(0,-.01,0),(q*.5,-.8,.3),.17,w2,2); sprig((el+hand)*.5,(q*1,.1,.2),.15,w2,2)
    for x,q in((-.08,-1),(.08,1)):     # twig feelers with a bud each
        p=H+V(x,.13,0); t=p+V(q*.17,.28,.02); limb(M,[p,p+V(q*.04,.17,.03),t],[.022,.015,.009],wh,(dk,wood),5)
        limb(M,[p+V(q*.05,.16,.02),p+V(q*.17,.17,0)],[.012,.004],wh,(dk,wood),4)
        sprig(t,(q*.4,1,0),.14,wh,3)
    sprig(sp[0]+V(0,.01,0),(0,.5,1),.26,wr,3); sprig(sp[1]+V(0,.08,0),(.2,1,.4),.20,wr,3); sprig(sp[2]+V(0,.08,.03),(-.3,1,.3),.16,wc,2)
    pts=face(M,s,skin,H,.098,mix(lime,hexc("#4a9a20"),.35),"bright",aim=(.46,.08,-.88),lidc=dk)
    for p in pts: brow(M,skin,p,.098,dk,-.20,H,1.14)
    mouth(M,skin,on(s,H+V(0,-.085,0),(0,-.2,-1)),.040,.028,"head",dk,hexc("#4a1010"),hexc("#ff9a80"))
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ furrowmaw: a ploughshare with a contented face
def furrowmaw(b,s,J,M,rng):
    main,belly,acc=cols_of(b); plum=mix(main,hexc("#8a4a9a"),.25); cream=belly; ice=acc; dk=mix(plum,hexc("#140820"),.55); snow=mix(ice,WHITE,.6)
    H=V(0,.74,-.60)
    s.ell(H,V(.45,.38,.34),"head","body",.12); s.ell(V(0,.66,-.24),V(.46,.42,.32),"neck","body",.12); s.ell(V(0,.54,.08),V(.43,.38,.32),"chest","body",.10)
    s.ell(V(0,.38,.36),V(.34,.31,.28),"root","body",.09); s.ell(V(.10,.28,.60),V(.26,.23,.24),"tail1","body",.07); s.ell(V(.01,.21,.82),V(.18,.16,.20),"tail2","body",.06); s.cone(V(.01,.21,.90),V(-.06,.20,1.12),.11,.02,"tail2","body",.05)
    s.ell(V(0,.34,-.74),V(.34,.17,.22),"head","belly",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum)
        c=paint_on(c,smooth(.3,-.3,n[:,1]),cream)
        seg=np.sin((z+.10*y)*24); c=paint_on(c,smooth(.80,.97,seg)*smooth(-.36,-.24,z),dk); c=paint_on(c,smooth(.3,.75,seg)*smooth(-.36,-.24,z)*smooth(.2,.7,n[:,1]),mix(plum,cream,.35))
        c=paint_on(c,part(m,"belly"),cream); c=paint_on(c,smooth(.95,1.05,y)*smooth(-.3,-.5,z),mix(plum,cream,.2))
        return c
    m=bake(M,s,1750,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wj=_one(M,"head"); wc=_one(M,"chest")
    # the plough: a broad bone blade, pointed in the middle, curling up from the ground, snow riding on it
    nu,nv=17,6
    def blade(u,v):     # a pointed share that splits the snow and throws it off two curled boards
        x=(u-.5)*2; a=abs(x)
        return V(x*(.40+.34*v),.02+(.17+.34*a*a)*v**1.1,-1.40+.66*a**.85+.20*v*(1-a)+.04*np.sin(np.pi*v))
    g=np.array([[blade(u,v) for v in np.linspace(0,1,nv)] for u in np.linspace(0,1,nu)])
    C=np.array([[(snow,mix(cream,snow,.3),cream,cream,mix(cream,plum,.35),dk)[k] for k in range(nv)] for i in range(nu)])
    keep(M); sheet(M,g,C*.8,np.tile(wj,(nu,nv,1)),.070,line=1.0,under=C)
    keep(M); limb(M,[g[i,0] for i in range(nu)],[.012,.030,.052,.030,.012],wj,(ice,snow,ice),6,rings=20)
    keep(M); limb(M,[blade(.5,v)+V(0,.035,-.025) for v in(0,.35,.7,1.0)],[.050,.046,.036,.020],wj,(ice,mix(ice,plum,.4)),6,rings=8)
    for q in(-1,1):   # the arms of the lip that carry it, and the snow curling off its boards
        limb(M,[V(q*.34,.46,-.62),V(q*.50,.40,-.76),blade(.5+q*.34,.75)],[.10,.075,.05],wj,(cream,mix(cream,plum,.3)),7)
        top=blade(.5+q*.5,1.0)
        keep(M); limb(M,[top+V(-q*.04,0,-.02),top+V(q*.10,.10,.02),top+V(q*.20,.04,.14),top+V(q*.22,-.10,.22)],[.085,.070,.045,.006],wj,(snow,WHITE*.98,snow),7,rings=9,line=.6)
    # a crest of frosty bristle over head and back, two feelers, small happy eyes
    for k,(z,L) in enumerate(((-.62,.34),(-.44,.38),(-.26,.36),(-.07,.32),(.12,.28),(.31,.24),(.49,.20))):
        d=V(0,1,0); p=V(0,float(s.surf(V(0,.3,z),d)[1])-.03,z); w=wh if z<-.45 else _one(M,"neck" if z<-.1 else "chest" if z<.2 else "root")
        for x in(-.09,.0,.09):
            tongue(M,p+V(x,-abs(x)*.3,.0),norm(V(x*3,.8,.75)),V(0,.6,-1),L*(1. if x==0 else .72),.062,ramp(mix(plum,ice,.45),snow,WHITE*.98),w,sway=.20,flut=.3,line=.7)
    for q in(-1,1):
        limb(M,[H+V(q*.20,.28,-.18),H+V(q*.38,.50,-.30),H+V(q*.52,.46,-.34)],[.028,.016,.012],wh,(plum,dk),5,rings=9)
        lump(M,H+V(q*.52,.46,-.34),V(.052,.052,.052),V(0,1,0),ice,wh,rng,8,5,.0,.6,.6)
        p=s.surf(H,norm(V(q*.62,.02,-.8))); keep(M); lump(M,p+norm(p-H)*.004,V(.070,.040,.030),norm(p-H),hexc("#ff8aa8"),wh,rng,9,5,.0,.0)
    pts=face(M,s,skin,H,.095,mix(ice,hexc("#3a7ac0"),.55),"gentle",aim=(.46,.44,-.78),lidc=dk)
    smile(M,s,skin,H,.0,.40,dk,1.3,.012)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ humra: the well-finder, a saddle between its ears and its water hump
def humra(b,s,J,M,rng):
    main,belly,acc=cols_of(b); slate=mix(main,hexc("#7a86b0"),.25); cream=belly; red=acc; gold=hexc("#e8b040"); dk=mix(slate,hexc("#0c1020"),.55)
    H=V(0,1.14,-.82)
    s.ell(V(0,.84,-.22),V(.37,.34,.36),"chest","body",.14); s.ell(V(0,.82,.26),V(.38,.36,.36),"root","body",.14)
    s.ell(V(0,1.10,.42),V(.29,.29,.24),"root","hump",.13)                                    # the water hump, well back
    s.cone(V(0,.94,-.42),H+V(0,-.05,.08),.27,.24,"neck","body",.10); s.ell(H,V(.29,.28,.26),"head","body",.08)
    for i in range(4):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; front=i<2; hip=V(q*.26,.80,-.36 if front else .34)
        kn=V(q*.31,.44,-.40 if front else .42); ft=V(q*.31,.10,-.40 if front else .34)
        jleg(s,u,l,hip,kn,ft,.16,.105,.10,names=("body","body","body"))
        s.ell(ft+V(0,-.025,-.01),V(.14,.085,.14),l,"foot",.03)
    tr=[H+V(0,-.06,-.18),J["trunk2"],J["trunk3"],J["trunk4"]]
    for i,(a,c) in enumerate(zip(tr,tr[1:])): s.cone(a,c,(.15,.095,.070)[i],(.095,.070,.052)[i],("trunk1","trunk2","trunk3")[i],"trunk",.05)
    tl=[V(0,.98,.58),J["tail2"],J["tail3"]]
    for i,(a,c) in enumerate(zip(tl,tl[1:])): s.cone(a,c,(.05,.035)[i],(.035,.022)[i],("tail1","tail2")[i],"body",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,slate)
        c=paint_on(c,smooth(-.1,-.6,n[:,1])*smooth(1.0,.8,y),cream)
        c=paint_on(c,part(m,"hump")*smooth(.3,.8,np.sin(y*27+np.sin(x*9)))*smooth(1.14,1.23,y),mix(slate,cream,.6))
        c=paint_on(c,part(m,"trunk")*smooth(.75,.45,y),cream); c=paint_on(c,part(m,"trunk")*smooth(.8,.97,np.sin(y*44+z*20)),dk)
        c=paint_on(c,part(m,"foot"),dk); c=paint_on(c,part(m,"foot")*smooth(.02,-.3,n[:,2]*-1-0.3),cream)
        return c
    m=bake(M,s,1700,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root"); wn=_one(M,"neck"); w3=_one(M,"trunk4")
    # the saddle cloth: trade-road red with a gold hem and tassels, in the dip between head and hump
    nu,nv=13,7; g=np.zeros((nu,nv,3)); C=np.zeros((nu,nv,3))
    for i,u in enumerate(np.linspace(-1,1,nu)):
        a=u*1.95
        for k,z in enumerate(np.linspace(-.40,.06,nv)):
            d=V(np.sin(a),np.cos(a),0); p=s.surf(V(0,.86,z),d); g[i,k]=p+d*.035
            hem=abs(u)>.82 or k in(0,nv-1); C[i,k]=gold if hem else (cream if k==nv//2 else red)
    keep(M); sheet(M,g,C,np.tile(wc,(nu,nv,1)),.03,line=.9)
    for i in(0,nu-1):
        for k in(0,2,4,6):
            keep(M); M.crystal(g[i,k]+V(0,.01,0),V(0,-1,0),.14,.030,"chest",red,gold,0,4)
    seat=s.surf(V(0,.86,-.17),V(0,1,0))
    keep(M); limb(M,[seat+V(-.16,.0,-.19),seat+V(0,.11,-.20),seat+V(.16,.0,-.19)],[.045,.060,.045],wc,(red,gold,red),7,rings=9)   # the pommel to hold on to
    keep(M); limb(M,[seat+V(-.18,-.02,.17),seat+V(0,.06,.18),seat+V(.18,-.02,.17)],[.045,.055,.045],wc,(red,gold,red),7,rings=9)
    keep(M); limb(M,[V(np.sin(a)*.30,.96+np.cos(a)*.29,-.56) for a in np.linspace(1.9,4.38,9)],[.028]*9,wn,(red,red),5,rings=14)
    keep(M); lump(M,V(0,.63,-.60),V(.085,.095,.085),V(0,1,0),gold,wn,rng,9,6,.0,.9,.15)
    # great fan ears, short tusks, the drill at the end of the trunk
    for q in(-1,1):
        root=H+V(q*.22,.10,.04)
        O=[V(q*x,y,.03+x*.22) for x,y in((.04,.24),(.16,.34),(.32,.34),(.46,.22),(.54,.02),(.50,-.18),(.38,-.32),(.20,-.36),(.06,-.24))]
        gg=np.array([[root+o*t+V(0,0,-.05*np.sin(np.pi*t)) for o in O] for t in(.0,.45,.80,1.0)])
        cc=np.array([[(mix(cream,red,.30),mix(cream,red,.12),cream,slate)[j] for o in O] for j in range(4)])
        sheet(M,gg,np.tile(slate,(4,len(O),1)),np.tile(wh,(4,len(O),1)),.05,line=1.0,flut=np.array([[.10*(j==3)]*len(O) for j in range(4)]),under=cc)
        limb(M,[H+V(q*.17,-.14,-.18),H+V(q*.25,-.28,-.34),H+V(q*.27,-.24,-.50)],[.055,.040,.006],wh,(cream,WHITE*.96),7,rings=9)
    end=J["trunk4"]+V(0,.0,.0); d=norm(V(0,-.85,-.5))
    keep(M); limb(M,[end+V(0,.04,.01),end+d*.05],[.085,.085],w3,(gold,gold),9,rings=3)
    keep(M); M.crystal(end+d*.04,d,.27,.072,"trunk4",mix(gold,dk,.25),mix(gold,WHITE,.5),.15,7)
    a_=V(1,0,0); b_=np.cross(d,a_)
    keep(M); limb(M,[end+d*(.05+.20*t)+(a_*np.cos(t*14)+b_*np.sin(t*14))*.082*(1-t*.85) for t in np.linspace(0,1,22)],[.016,.012,.006],w3,(cream,WHITE*.95),4,rings=30,line=.6)
    for k in range(5):
        a=k*1.3; keep(M); M.crystal(end+d*.26+V(np.cos(a)*.11,-.02,np.sin(a)*.08),norm(V(np.cos(a),.8,np.sin(a))),.075,.022,"trunk4",hexc("#4ac8f0"),WHITE,.8,4)
    keep(M); limb(M,[J["tail3"],J["tail3"]+V(0,-.16,.04)],[.05,.008],_one(M,"tail3"),(red,dk),7,rings=5)
    pts=face(M,s,skin,H,.085,mix(red,gold,.35),"gentle",aim=(.66,.18,-.73),lidc=dk)
    for p in pts: brow(M,skin,p,.085,cream,-.04,H,1.14)
    finish(M,s,low=.3,stroke=.4)

# ------------------------------------------------------------------ lumlet: a small lamp-maker under its own canopy of beaded threads
def lumlet(b,s,J,M,rng):
    main,belly,acc=cols_of(b); peach=mix(main,hexc("#ff8a5a"),.2); cream=belly; cyan=mix(acc,hexc("#20e8ff"),.3); dk=hexc("#5a2430"); white=mix(cyan,WHITE,.65)
    H=V(0,1.18,-.44)
    s.ell(H,V(.33,.29,.27),"head","body",.08); s.ell(V(0,.90,-.26),V(.24,.23,.22),"neck","body",.09); s.ell(V(0,.60,-.06),V(.24,.23,.22),"chest","body",.08)
    s.ell(V(0,.32,.14),V(.25,.23,.25),"root","body",.08); s.ell(V(.08,.19,.50),V(.19,.17,.24),"tail1","body",.07); s.ell(V(-.04,.14,.84),V(.13,.12,.18),"tail2","tip",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,peach)
        c=paint_on(c,smooth(-.1,-.6,n[:,2]+n[:,1]*.3)*smooth(1.0,.9,y),cream)
        c=paint_on(c,smooth(.75,.95,np.sin(y*34+z*24))*smooth(.98,.86,y),mix(peach,hexc("#c84a3a"),.5))
        c=paint_on(c,part(m,"tip"),cyan); c=paint_on(c,smooth(-.3,-.7,n[:,2])*smooth(1.12,1.06,y)*smooth(.98,1.02,y),cream)
        return c
    m=bake(M,s,1300,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wn=_one(M,"neck"); wc=_one(M,"chest")
    def bead(p,r,w,col=None):
        col=cyan if col is None else col; keep(M); lump(M,p,V(r,r*1.25,r),V(0,1,0),col,w,rng,8,6,.0,.35,1.0); keep(M); M.crystal(p+V(0,r*.9,0),V(0,1,0),r*1.3,r*.42,M.names[int(np.argmax(w))],col,white,1.0,4)
    def thread(a,c,sag,w,n=9):
        pts=[a+(c-a)*t+V(0,-sag*np.sin(np.pi*t),0) for t in np.linspace(0,1,n)]; keep(M); limb(M,pts,[.010,.010],w,(white,cyan),3,rings=n+3,line=.0,glow=.9); return pts
    # two stalks arch out from its brow and hold the loom of threads
    tips=[]
    for q in(-1,1):
        p=[H+V(q*.16,.22,.02),H+V(q*.34,.52,.0),H+V(q*.58,.56,-.06),H+V(q*.70,.40,-.10)]
        limb(M,p,[.048,.032,.022,.016],wh,(peach,dk),6,rings=12); tips.append(p)
        bead(p[-1]+V(0,-.04,0),.055,wh)
    for q,p in zip((-1,1),tips):
        for t,L,r in((p[1],.34,.042),(p[2],.44,.052),(p[3],.30,.036)):
            end=t+V(q*.01,-L,0); thread(t,end,0,wh,3); bead(end+V(0,-.02,0),r,wh)
            bead(t+V(0,-L*.48,0),r*.45,wh,white)
    for sag,a,c in((.14,tips[0][2],tips[1][2]),(.26,tips[0][3],tips[1][3])):
        pts=thread(a+V(0,0,.04),c+V(0,0,.04),sag,wh,13)
        for k in(2,4,6,8,10): bead(pts[k]+V(0,-.035,0),.024 if k!=6 else .040,wh,white if k%4 else cyan)
    # little hands reeling one in
    for q in(-1,1):
        h=V(q*.12,.90,-.62); limb(M,[V(q*.18,.86,-.34),V(q*.24,.82,-.54),h],[.060,.045,.032],wn,(peach,cream),7,rings=8)
        lump(M,h,V(.045,.045,.045),V(0,1,0),cream,wn,rng,8,5,.0,.8)
    keep(M); limb(M,[V(-.12,.90,-.64),V(0,.86,-.66),V(.12,.90,-.64)],[.009]*3,wn,(white,white),3,rings=7,line=0.,glow=.9)
    bead(V(0,.78,-.66),.046,wn)
    pts=face(M,s,skin,H,.125,mix(cyan,hexc("#2060c0"),.4),"bright",aim=(.44,.08,-.89),lidc=dk)
    for p in pts: brow(M,skin,p,.125,dk,-.08,H,1.12)
    for q in(-1,1):
        p=s.surf(H,norm(V(q*.66,-.32,-.68))); keep(M); lump(M,p+norm(p-H)*.003,V(.055,.032,.026),norm(p-H),hexc("#ff5a6a"),wh,rng,8,5,.0,0.)
    mouth(M,skin,on(s,H+V(0,-.11,0),(0,-.2,-1)),.042,.030,"head",dk,hexc("#6a1020"),hexc("#ff9a80"))
    finish(M,s,low=.25,stroke=.3)

# ------------------------------------------------------------------ reefknock: a prize-fighter whose fists set the water boiling
def reefknock(b,s,J,M,rng):
    main,belly,acc=cols_of(b); green=mix(main,hexc("#18a050"),.3); peach=belly; red=acc; dk=mix(green,hexc("#04140c"),.6); teal=hexc("#20b8a8"); foam=hexc("#dff8ff"); gold=hexc("#ffb030")
    H=V(0,1.20,-.32)
    s.cone(V(0,.66,-.06),V(0,1.04,-.28),.17,.15,"chest","body",.08); s.ell(H,V(.19,.15,.16),"head","body",.05)
    seg=[V(0,.62,.02),V(0,.54,.24),V(0,.46,.45),V(0,.42,.64),V(0,.46,.80)]
    for i,p in enumerate(seg[:-1]): s.ell((p+seg[i+1])*.5,V(.22-.03*i,.15-.018*i,.14),"root","body",.035)
    for i in range(4):
        q=-1 if i%2==0 else 1; hind=i>1; u,l=f"leg{i}u",f"leg{i}l"; hip=V(q*.12,.54,.28 if hind else .0)
        kn=V(q*.42,.66,.42 if hind else -.10); ft=V(q*.52,.03,.56 if hind else -.14); J[l][:]=kn; s.bones[l]=(kn,u)
        jleg(s,u,l,hip,kn,ft,.072,.050,.014,names=("leg","knee","leg"))
    for i,q in enumerate((-1,1)):
        a,bb=f"arm{i}",f"arm{i}b"; sh=V(q*.14,.96,-.28); el=V(q*.46,.66,-.34); wr=V(q*.36,.86,-.58); J[bb][:]=el; s.bones[bb]=(el,a)
        jleg(s,a,bb,sh,el,wr,.085,.072,.062,names=("leg","knee","leg"),mid=.5)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,green)
        c=paint_on(c,smooth(-.1,-.6,n[:,2]*.6+n[:,1]*.6),peach)
        ridge=np.sin(z*31); c=paint_on(c,smooth(.75,.95,ridge)*smooth(.06,.16,z),dk); c=paint_on(c,smooth(.3,.8,ridge)*smooth(.06,.16,z)*smooth(.3,.8,n[:,1]),teal)
        c=paint_on(c,part(m,"knee"),red); c=paint_on(c,part(m,"leg")*smooth(.22,.10,y),red)
        return c
    m=bake(M,s,1500,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    for i,q in enumerate((-1,1)):    # the clubs: two great knuckled balls, and the boil around them
        w=_one(M,f"arm{i}b"); c=V(q*.34,.86,-.68)
        keep(M); lump(M,c,V(.18,.185,.19),V(0,1,0),red,w,rng,12,9,.03,1.0)
        keep(M); limb(M,[c+V(np.cos(a)*.14,-.02+.0*a,.10+np.sin(a)*.05)+V(0,np.sin(a)*.14,0) for a in np.linspace(0,2*np.pi,11)],[.040]*11,w,(peach,peach),6,rings=18)
        for dx,dy in((-.075,.06),(.075,.06),(0,-.03)): keep(M); lump(M,c+V(dx,dy,-.165),V(.052,.052,.040),V(0,.2,-1),gold,w,rng,8,5,.0,.9)
        for k in range(7):
            a=k*.9+i; r=.022+.020*((k*3)%4)/3
            keep(M); lump(M,c+V(np.cos(a)*.27*q,np.sin(a)*.25+.03,-.06-.14*((k%3)/2)),V(r,r,r),V(0,1,0),foam,w,rng,8,5,.0,.5,.6)
    for q in(-1,1):   # eyes on stalks, feelers, the plates of its face
        base=H+V(q*.08,.09,-.04); top=base+V(q*.09,.17,-.03)
        limb(M,[base,top],[.036,.034],wh,(green,teal),7,rings=4)
        keep(M); lump(M,top+V(0,.05,0),V(.078,.078,.070),V(0,1,0),hexc("#f6f0e4"),wh,rng,11,8,.0,.9)
        keep(M); lump(M,top+V(-q*.005,.05,-.052),V(.042,.052,.030),V(0,1,0),red,wh,rng,9,6,.0,.4,.2)
        keep(M); lump(M,top+V(-q*.010,.055,-.078),V(.019,.028,.012),V(0,1,0),dk,wh,rng,8,5,.0,0.)
        keep(M); lump(M,top+V(q*.012,.075,-.082),V(.009,.009,.008),V(0,1,0),WHITE,wh,rng,6,4,.0,0.,1.0)
        limb(M,[top+V(-q*.075,.11,-.05),top+V(q*.085,.14,-.04)],[.022,.018],wh,(dk,dk),5,rings=4)
        limb(M,[H+V(q*.07,.07,-.12),H+V(q*.30,.34,-.34),H+V(q*.52,.30,-.30)],[.018,.010,.004],wh,(red,peach),4,rings=10)
        leaf(M,H+V(q*.15,-.02,-.08),norm(V(q*.8,-.2,-.6)),V(0,1,0),.20,.07,wh,teal,peach,dk,flut=.3)
    s.bones["eyes"]=(H+V(0,.31,-.12),"head")
    for q in(-1,0,1): limb(M,[H+V(q*.05,-.08,-.13),H+V(q*.075,-.17,-.17)],[.030,.008],wh,(peach,dk),5,rings=4)
    smile(M,s,skin,H,-.25,.34,dk,-.4,.011)
    tail=seg[-1]+V(0,-.02,.02)
    for k in(-2,-1,0,1,2):
        keep(M); leaf(M,tail+V(k*.03,0,0),norm(V(k*.42,.22,1-.12*abs(k))),V(0,1,0),.36 if k==0 else .30,.085,wr,teal,red,dk,flut=.3,droop=.03)
    for x,L in((0,.20),(0,.16),(0,.13)):
        z={.20:.18,.16:.38,.13:.56}[L]; p=V(0,float(s.surf(V(0,.30,z),V(0,1,0))[1])-.02,z)
        keep(M); leaf(M,p,norm(V(0,.8,.6)),V(0,-.6,.8),L,L*.32,wr,red,mix(red,gold,.4),dk,flut=.2,droop=-.02)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ slagor: a horseshoe magnet with legs, wearing everything it has found
def slagor(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rust=mix(main,hexc("#a0502a"),.25); bone=belly; cyan=acc; dk=mix(rust,hexc("#14080a"),.6); iron=hexc("#7a8290"); steel=hexc("#b4bcc8"); brass=hexc("#d8a840"); red=hexc("#d83a30")
    H=V(0,.52,-.24)
    s.ell(V(0,.52,.06),V(.52,.23,.40),"root","body",.09); s.ell(H,V(.34,.18,.22),"head","body",.07); s.ell(V(0,.42,.02),V(.42,.14,.33),"chest","belly",.06)
    for i in range(6):
        q=-1 if i%2==0 else 1; k=i//2; u,l=f"leg{i}u",f"leg{i}l"; hip=V(q*.42,.48,(-.14,.08,.28)[k])
        kn=V(q*(.82,.90,.84)[k],.70,(-.24,.10,.46)[k]); ft=V(q*(1.02,1.14,1.02)[k],.04,(-.30,.14,.62)[k]); J[u][:]=hip; s.bones[u]=(hip,"root"); J[l][:]=kn; s.bones[l]=(kn,u)
        jleg(s,u,l,hip,kn,ft,.090,.064,.014,names=("leg","knee","leg"))
    for i,q in enumerate((-1,1)):
        a,bb=f"arm{i}",f"arm{i}b"; sh=V(q*.36,.48,-.20); el=V(q*.76,.52,-.34); wr=V(q*.66,.50,-.60); J[a][:]=sh; s.bones[a]=(sh,"chest"); J[bb][:]=el; s.bones[bb]=(el,a)
        jleg(s,a,bb,sh,el,wr,.090,.078,.070,names=("leg","knee","leg"),mid=.5)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,rust)
        c=paint_on(c,smooth(.0,-.5,n[:,1]),bone); c=paint_on(c,part(m,"belly"),bone)
        c=paint_on(c,smooth(.6,.9,np.sin(x*19+z*7)*np.sin(z*23-x*5))*smooth(.2,.6,n[:,1]),dk)
        c=paint_on(c,part(m,"knee"),bone); c=paint_on(c,part(m,"leg")*smooth(.22,.08,y),dk)
        return c
    m=bake(M,s,1100,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root")
    for i,q in enumerate((-1,1)):    # heavy claws
        w=_one(M,f"arm{i}b"); c=V(q*.66,.50,-.68)
        lump(M,c,V(.14,.115,.16),V(0,1,0),rust,w,rng,10,7,.04,1.0)
        for dy,L,r in((.055,.28,.075),(-.075,.20,.052)):
            limb(M,[c+V(-q*.02,dy,-.08),c+V(-q*.07,dy*1.5,-.21),c+V(-q*.13,dy*.3,-.08-L)],[r,r*.66,.008],w,(rust,bone),7,rings=8)
    # the horseshoe: stood on its bend across the shell, poles to the sky
    C=V(0,1.05,.10); R=.34
    arc=[C+V(np.sin(a)*R,-np.cos(a)*R,0) for a in np.linspace(-np.pi*.5,np.pi*.5,9)]
    U=[C+V(-R,.34,0),C+V(-R,.17,0)]+arc+[C+V(R,.17,0),C+V(R,.34,0)]
    keep(M); limb(M,U,[.105]*len(U),wr,(red,red),9,rings=34)
    for q in(-1,1):
        keep(M); limb(M,[C+V(q*R,.33,0),C+V(q*R,.52,0)],[.110,.110],wr,(steel,mix(steel,WHITE,.4)),9,rings=3)
        keep(M); limb(M,[C+V(q*R,.335,0),C+V(q*R,.375,0)],[.122,.122],wr,(dk,dk),9,rings=3)
    for k,h in enumerate((.60,.74)):     # the pull between the poles, visible
        pts=[C+V((t-.5)*2*R,.52+(h-.52)*np.sin(np.pi*t)*1.6,0) for t in np.linspace(0,1,9)]
        for j in range(0,8,2):
            keep(M); limb(M,[pts[j],pts[j+1]],[.016,.016],wr,(cyan,mix(cyan,WHITE,.5)),4,rings=2,line=0.,glow=1.0)
    # everything it has found
    def ring(p,n,r,t,col,sides=12,teeth=0):
        n=norm(V(*n)); a=norm(np.cross(n,V(0,1,.01))); bb=np.cross(n,a)
        keep(M); limb(M,[p+(a*np.cos(q)+bb*np.sin(q))*r for q in np.linspace(0,2*np.pi,sides+1)],[t]*(sides+1),wr,(col,col),5,rings=sides+1)
        for k in range(teeth):
            q=2*np.pi*k/teeth; d=a*np.cos(q)+bb*np.sin(q); keep(M); M.crystal(p+d*r,d,t*3.2,t*1.3,"root",col,mix(col,WHITE,.3),0,4)
    ring(V(.34,.80,-.02),(.25,.45,-1),.135,.038,brass,10,8)
    keep(M); lump(M,V(.34,.80,-.02),V(.045,.045,.045),V(0,1,0),dk,wr,rng,7,5,.0,.6)
    ring(V(-.30,.79,.0),(-.3,.55,-1),.095,.026,steel,4); keep(M); limb(M,[V(-.36,.85,-.04),V(-.24,.73,-.02)],[.016,.016],wr,(iron,iron),5,rings=2)    # a buckle
    ring(V(-.50,.92,.24),(0,.2,-1),.070,.024,brass,9); keep(M); limb(M,[V(-.45,.87,.24),V(-.28,.70,.22)],[.026,.026],wr,(brass,brass),6,rings=3)    # a key
    for d in(0,.07): keep(M); limb(M,[V(-.36+d,.78+d*.3,.23),V(-.32+d,.73+d*.3,.23)],[.018,.018],wr,(brass,brass),4,rings=2)
    for p,d,L in(((.20,.72,.30),(.5,.8,.6),.30),((-.12,.73,.34),(-.2,.8,.8),.26),((.42,.66,.18),(1,.5,.2),.26),((-.45,.66,.10),(-1,.6,-.1),.24),((.05,.74,.26),(.1,1,1),.22),((.50,.62,-.05),(.9,.4,-.4),.18)):
        d=norm(V(*d)); p=V(*p); keep(M); limb(M,[p,p+d*L],[.024,.017],wr,(iron,steel),5,rings=2); keep(M); limb(M,[p+d*(L-.01),p+d*(L+.022)],[.055,.052],wr,(steel,iron),7,rings=2)
    keep(M); lump(M,V(.0,.77,-.08),V(.14,.075,.13),V(.1,1,-.2),iron,wr,rng,9,6,.12,1.0)
    for q in(-1,1):
        base=H+V(q*.11,.13,-.10); top=base+V(q*.05,.21,-.07); limb(M,[base,top],[.038,.032],wh,(rust,bone),7,rings=4)
        keep(M); lump(M,top+V(0,.05,0),V(.085,.085,.075),V(0,1,0),hexc("#f6f2e8"),wh,rng,11,8,.0,.9)
        keep(M); lump(M,top+V(-q*.008,.05,-.058),V(.045,.052,.030),V(0,1,0),cyan,wh,rng,9,6,.0,.4,.4)
        keep(M); lump(M,top+V(-q*.012,.052,-.084),V(.022,.028,.012),V(0,1,0),dk,wh,rng,8,5,.0,0.)
        keep(M); lump(M,top+V(q*.012,.078,-.088),V(.010,.010,.008),V(0,1,0),WHITE,wh,rng,6,4,.0,0.,1.0)
        limb(M,[top+V(-q*.085,.125,-.06),top+V(q*.09,.145,-.05)],[.022,.018],wh,(dk,dk),5,rings=4)
    s.bones["eyes"]=(H+V(0,.40,-.2),"head")
    smile(M,s,skin,H,-.12,.36,dk,1.0,.012)
    finish(M,s,low=.3,stroke=.45)

HAND=dict(gauntle=gauntle,snagrel=snagrel,furrowmaw=furrowmaw,humra=humra,lumlet=lumlet,reefknock=reefknock,slagor=slagor)
