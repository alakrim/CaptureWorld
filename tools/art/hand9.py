"""Hand-rebuilt beasts: three swimmers with three plans (a cloud-bellied ray, a sailfish, a lance-nosed diver) and the
marsh otter-crocodile."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import tuft, ear, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge, wing, toes, claws
from hand3 import on, fan
from hand5 import circle
from hand7 import puffs, whisk

def nimbray(b,s,J,M,rng):
    main,belly,acc=cols_of(b); navy=mix(main,hexc("#4a54b0"),.3); cloud=mix(belly,hexc("#d9d4ee"),.4); gold=acc; dk=mix(navy,hexc("#05061a"),.55); lilac=mix(navy,cloud,.45)
    H=V(0,.56,-.46)
    s.ell(V(0,.53,.04),V(.54,.34,.54),"root","body",.14); s.ell(V(0,.52,-.22),V(.44,.27,.34),"chest","body",.14); s.ell(H,V(.33,.23,.25),"head","body",.10)
    s.cone(V(0,.50,.40),J["tail1"],.20,.10,"root","body",.10); s.cone(J["tail1"],J["tail2"],.10,.055,"tail1","body",.04); s.cone(J["tail2"],J["tail3"],.055,.032,"tail2","body",.02); s.cone(J["tail3"],J["tail3"]+V(0,.12,.50),.032,.020,"tail3","body",.02)
    for q in(-1,1): s.cone(H+V(q*.22,-.02,-.12),H+V(q*.34,-.10,-.42),.085,.040,"head","horn",.05); s.cone(H+V(q*.34,-.10,-.42),H+V(q*.26,-.17,-.50),.040,.015,"head","horn",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,navy); c=paint_on(c,smooth(.0,-.35,n[:,1]+n[:,2]*.25)+smooth(.50,.40,y)*(z<.45),cloud)
        c=paint_on(c,smooth(.6,.95,n[:,1])*smooth(.35,0,np.abs(x)),dk); c=paint_on(c,part(m,"horn")*smooth(-.70,-.80,z),gold)
        band=smooth(.03,.0,np.abs(np.abs(x)-.20-.05*np.sin(z*9)))*smooth(.62,.70,y)*smooth(.5,.3,z)
        return paint_on(c,band,gold)
    m=bake(M,s,1700,.024,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # thick wings: broad at the root, curling tips, a gold hem
    for q in(-1,1):
        lead=lambda u:-.46+.16*u+.50*u**2.2; trail=lambda u:.52-.22*u+.34*u**3
        def y(u,v,lead=lead): return .51+.30*u**2-.05*u+.05*np.sin(np.pi*v)*(1-u)
        def cols(u,v,x,z):
            c=navy if v<.60 else lilac
            if v>.80: c=cloud
            if u>.82: c=mix(c,gold,.85)
            return c
        g,W=wing(M,q,.30,2.05,lead,trail,y,cols,cloud,gold,(),12,8,.08,5,.20,.35,0.,"root",(.0,.22,.42,.66))
    # the thunderhead it wears under its chin and belly
    for x,y_,z,r,w in((0,.24,-.36,.19,wc),(-.27,.23,-.18,.19,wc),(.27,.23,-.18,.19,wc),(0,.14,-.08,.23,wr),(-.36,.24,.10,.19,wr),(.36,.24,.10,.19,wr),(-.17,.15,.20,.22,wr),(.18,.16,.24,.21,wr),(0,.21,.44,.17,wr),(-.54,.34,-.02,.14,wc),(.54,.34,-.02,.14,wc)):
        lump(M,V(x,y_,z),V(r,r*.80,r),V(0,1,0),cloud,w,rng,10,6,.10,.7)
    for x,z,L,w in((-.20,-.08,.30,wc),(.14,.16,.38,wr),(-.02,.34,.26,wr)):   # little bolts hanging in the cloud
        p=V(x,.04,z); pts=[p,p+V(.07,-L*.35,.02),p+V(-.04,-L*.55,.03),p+V(.04,-L,.05)]
        pipe(M,pts,[.028,.024,.018,.004],lambda q,w=w:w,(gold,WHITE),4,glow=.85,flut=.25,line=.5,rings=10)
    # a charge bead at the end of the tail, a small crest fin
    end=J["tail3"]+V(0,.12,.50); lump(M,end,V(.085,.085,.10),V(0,1,0),gold,_one(M,"tail3"),rng,9,6,.05,.8,.8)
    for d in((.4,.4,.8),(-.4,.4,.8),(0,-.5,1)): M.crystal(end,norm(V(*d)),.24,.030,"tail3",gold,WHITE,.85,4)
    fan(M,V(0,.74,.18),[(0,1,.15),(0,.75,.65),(0,.35,1)],[.36,.34,.30],V(1,0,0),wr,(navy,lilac),gold,.022,0,.3)
    pts=face(M,s,skin,H,.105,gold,"gentle",aim=(.62,.34,-.70),lidc=dk)
    for p in pts: brow(M,skin,p,.105,cloud,-.08,H,1.2)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.30+.45*x*x,-1))) for x in np.linspace(-.6,.6,9)],V(0,0,-1),.015,"head",dk,lift=.008)
    finish(M,s,low=.35,stroke=.4)

def sailbrim(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rose=main; cream=mix(belly,hexc("#f0d8c4"),.35); teal=acc; dk=mix(rose,hexc("#2a0818"),.55); deep=mix(teal,hexc("#062a30"),.45)
    H=V(0,.55,-.50)
    s.ell(V(0,.54,-.12),V(.17,.30,.36),"chest","body",.12); s.ell(V(0,.53,.16),V(.15,.25,.34),"root","body",.12); s.ell(H,V(.15,.21,.22),"head","body",.09)
    s.cone(V(0,.52,.36),J["tail1"],.17,.085,"root","body",.08); s.cone(J["tail1"],J["tail2"],.085,.050,"tail1","body",.04); s.cone(J["tail2"],J["tail3"],.050,.042,"tail2","body",.03)
    s.cone(H+V(0,.03,-.14),H+V(0,.06,-.72),.075,.010,"head","bill",.04); s.cone(V(0,.44,-.58),V(0,.45,-.80),.060,.016,"jaw","jaw",.025)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,rose); c=paint_on(c,smooth(.50,.40,y+.03*np.sin(z*9))*smooth(.75,.55,z),cream)
        stripe=smooth(.55,.85,np.sin((z+(y-.5)*.5)*30))*smooth(.50,.60,y)*smooth(-.25,-.18,z); c=paint_on(c,stripe*.85,dk)
        c=paint_on(c,smooth(.3,.8,n[:,1])*smooth(.68,.76,y),deep); c=paint_on(c,part(m,"bill")*smooth(-.70,-.82,z),deep); c=paint_on(c,part(m,"jaw"),cream)
        return c
    m=bake(M,s,1380,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # the tall ribbed sail, from brow to tail stalk
    zs=np.array([-.52,-.38,-.22,-.05,.13,.31,.48,.62]); hs=np.array([.18,.62,.86,.82,.64,.54,.42,.14]); sw=np.array([.02,.06,.12,.18,.24,.27,.27,.22])
    base=[s.surf(V(0,.53,z),V(0,1,0))-V(0,.03,0) for z in zs]; tip=[base[i]+V(0,hs[i],sw[i]) for i in range(len(zs))]
    W=np.array([wc,wc,wc,wc,wr,wr,wr,wr])
    cols_g=[]; grid=[]; wg=[]
    ks=[]
    for i in range(len(zs)):
        ks.append((base[i],tip[i],W[i]))
        if i<len(zs)-1: ks.append(((base[i]+base[i+1])*.5,base[i]*.5+base[i+1]*.5+(tip[i]-base[i]+tip[i+1]-base[i+1])*.5*.84,W[i]))
    T=(0,.42,.62,.86,1.0)
    g=np.array([[a+(t_-a)*t for a,t_,_ in ks] for t in T])
    C=np.array([[ (rose,rose,cream,teal,deep)[j] for _ in ks] for j,t in enumerate(T)])
    sheet(M,g,C,np.tile(np.array([w for _,_,w in ks]),(len(T),1,1)),.020,flut=np.array([[.35*t*t]*len(ks) for t in T]),line=.9)
    edge(M,g[-1],[w for _,_,w in ks],.016,deep,.35)
    for i in range(len(zs)):
        a,t_=base[i],tip[i]; pipe(M,[a,(a+t_)*.5+V(0,0,-.015),t_+(t_-a)*.07],[.022,.017,.007],lambda p,w=W[i]:w,(deep,teal),4,flut=.2,line=.5,rings=7)
    for i,k in((1,1),(2,1),(3,1),(4,1)):   # pale eyespots on the sail
        c=base[i]+(tip[i]-base[i])*.52+V(0,0,.07)
        for q in(-1,1): lump(M,c+V(q*.016,0,0),V(.012,.052,.052),V(0,1,0),cream,W[i],rng,8,5,.0,0.)
    # crescent tail, a keel fin, broad side fins and two long ribbons
    t3=J["tail3"]; wt=_one(M,"tail3")
    for q in(-1,1): fan(M,t3+V(0,q*.02,-.02),[(0,q*1,.20),(0,q*.85,.75),(0,q*.35,.9)],[.62,.46,.24],V(1,0,0),wt,(rose,teal),deep,.024,0,.35,.8)
    fan(M,V(0,.33,.30),[(0,-1,.3),(0,-.7,.9),(0,-.25,1)],[.30,.30,.22],V(1,0,0),wr,(rose,teal),deep,.018,0,.35)
    for q in(-1,1):
        lead=lambda u:-.34+.18*u+.34*u*u; trail=lambda u:-.04+.20*u+.40*u*u
        y=lambda u,v:.46+.20*u-.06*np.sin(u*np.pi)
        wing(M,q,.13,.92,lead,trail,y,lambda u,v,x,z:rose if v<.45 else cream if v<.62 else teal,cream,deep,(4,),10,7,.06,4,.05,.5,0.,"chest",(.0,.25,.45,.7))
        p=V(q*.07,.30,-.20); pipe(M,[p,p+V(q*.08,-.20,.18),p+V(q*.10,-.30,.52),p+V(q*.12,-.24,.86)],[.026,.018,.012,.004],lambda x,w=wc:w,(rose,teal),4,flut=.55,line=.5,rings=14)
    pts=face(M,s,skin,H,.092,teal,"proud",aim=(.82,.16,-.55),lidc=dk)
    for p in pts: brow(M,skin,p,.092,deep,.16,H,1.22)
    finish(M,s,low=.3,stroke=.45)

def narvisk(b,s,J,M,rng):
    main,belly,acc=cols_of(b); plum=main; cream=mix(belly,hexc("#e8d0c8"),.35); mint=acc; dk=mix(plum,hexc("#1a0616"),.55); ice=mix(mint,WHITE,.35)
    H=V(0,.60,-.56)
    s.ell(V(0,.54,-.14),V(.40,.38,.46),"chest","body",.14); s.ell(V(0,.50,.22),V(.30,.29,.42),"root","body",.14); s.ell(H,V(.31,.33,.30),"head","body",.12); s.ell(H+V(0,.13,-.08),V(.22,.21,.21),"head","body",.09)
    s.ell(H+V(0,-.11,-.22),V(.20,.12,.18),"head","snout",.07); s.ell(V(0,.36,-.66),V(.19,.08,.20),"jaw","jaw",.04)
    s.cone(V(0,.50,.46),J["tail1"],.20,.12,"root","body",.10); s.cone(J["tail1"],J["tail2"],.12,.085,"tail1","body",.05); s.cone(J["tail2"],J["tail3"],.085,.060,"tail2","body",.04); s.cone(J["tail3"],J["tail3"]+V(0,.01,.14),.060,.042,"tail3","body",.02)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum); c=paint_on(c,smooth(.52,.40,y+.07*np.sin(z*6+1))*smooth(.95,.6,z),cream)
        c=paint_on(c,smooth(.4,.85,n[:,1])*smooth(.62,.78,y),dk); c=paint_on(c,part(m,"jaw"),cream)
        pl=smooth(.80,.96,np.sin(z*27)*smooth(.20,.05,np.abs(y-.47-.04*np.sin(z*6))))*smooth(-.40,-.30,z); c=paint_on(c,pl*.8,dk)
        for q in(-1,1):
            d=np.linalg.norm((v-V(q*.34,.62,-.30))*np.array([1,1.5,.8]),axis=1); c=paint_on(c,smooth(.18,.12,d)*.9,cream)
        return c
    m=bake(M,s,1900,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # the spiral lance
    o=H+V(0,.06,-.28); d=norm(V(0,.14,-1)); a=V(1,0,0); c=np.cross(d,a); L=1.05
    for k in range(2):
        P=[]; R=[]
        for t in np.linspace(0,1,22):
            r=.078*(1-t)+.006; ph=t*4.2*np.pi+k*np.pi; P.append(o+d*L*t+(a*np.cos(ph)+c*np.sin(ph))*r*.55); R.append(r*.78)
        pipe(M,P,R,lambda p:wh,(cream if k==0 else mint,ice),6,glow=.12 if k else 0.,line=.9,rings=44)
    lump(M,o+d*.02,V(.13,.07,.13),d,dk,wh,rng,11,5,.03,.9)
    # broad flukes, level, and short paddle flippers
    t3=J["tail3"]+V(0,.01,.10); wt=_one(M,"tail3")
    for q in(-1,1):
        fan(M,t3+V(q*.02,0,-.04),[(q*1,0,.32),(q*.80,0,.80),(q*.28,0,1)],[.72,.50,.30],V(0,1,0),wt,(plum,dk),mint,.050,0,.18,.80,False)
        fan(M,V(q*.33,.36,-.20),[(q*1,-.55,.15),(q*.8,-.55,.60),(q*.45,-.45,1)],[.42,.46,.34],V(0,1,0),wc,(plum,dk),mint,.055,0,.15,.92,False)
    # ice plates along the back
    for k,(z,h) in enumerate(((-.38,.17),(-.16,.24),(.08,.27),(.32,.22),(.53,.16),(.76,.11))):
        p=s.surf(V(0,.52,z),V(0,1,0)); w=wc if z<0 else wr if z<.5 else _one(M,"tail1")
        M.crystal(p-V(0,.03,0),norm(V(0,1,.55)),h,h*.30,M.names[int(np.argmax(w))],mint,ice,.25,4)
    for q in(-1,1): whisk(M,H+V(q*.17,-.13,-.36),q,.20,wh,cream)
    pts=face(M,s,skin,H,.100,mint,"bright",aim=(.76,.02,-.64),lidc=dk)
    for p in pts: brow(M,skin,p,.100,dk,-.05,H,1.2)
    for q in(-1,1): faces.stroke(M,skin,[s.surf(H+V(0,-.11,-.22),norm(V(q*x,-.22-.25*x*x+.4*x**3,-1+.6*x))) for x in np.linspace(.12,1.0,7)],V(q*.6,0,-.8),.016,"head",dk,lift=.008)
    finish(M,s,low=.3,stroke=.4)

def grimharn(b,s,J,M,rng):
    main,belly,acc=cols_of(b); khaki=main; cream=mix(belly,hexc("#e8cc98"),.25); plum=acc; dk=mix(khaki,hexc("#20180a"),.55); moss=mix(khaki,hexc("#5a7a3a"),.55); stone=hexc("#a89c94")
    H=V(0,.84,-.98)
    s.ell(V(0,.61,-.26),V(.31,.29,.36),"chest","body",.14); s.ell(V(0,.55,.36),V(.28,.26,.38),"root","body",.14); s.cone(V(0,.58,-.05),V(.0,.55,.20),.27,.24,"root","body",.12)
    tube(s,[(0,.66,-.48),(0,.75,-.70),(0,.82,-.90)],[.21,.18,.19],"neck",k=.10)
    s.ell(H,V(.25,.20,.22),"head","body",.08)
    s.cone(H+V(0,-.02,-.10),V(0,.79,-1.62),.155,.095,"head","snout",.07); s.ell(V(0,.80,-1.63),V(.13,.085,.11),"head","snout",.04)
    s.ell(V(0,.67,-1.28),V(.20,.065,.34),"jaw","jaw",.04); s.ell(V(0,.67,-1.56),V(.15,.055,.14),"jaw","jaw",.04)
    for q in(-1,1): s.ell(H+V(q*.13,.14,-.10),V(.095,.085,.10),"head","body",.05)
    # a heavy tail, deep and flattened
    s.cone(V(0,.54,.60),J["tail1"],.24,.19,"root","body",.10); s.cone(J["tail1"],J["tail2"],.19,.13,"tail1","body",.07); s.cone(J["tail2"],J["tail3"],.13,.085,"tail2","body",.05); s.cone(J["tail3"],V(0,.14,2.16),.085,.035,"tail3","body",.03)
    for i,q in enumerate((-1,1,-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hind=i>=2
        if not hind:
            el=V(q*.52,.30,-.30); ft=V(q*.50,.075,-.48)
            s.ell(J[u]+V(q*.02,.02,.02),V(.17,.22,.20),u,"body",.09); s.cone(J[u],el,.135,.090,u,"body",.06); s.cone(el,ft,.088,.070,l,"leg",.035)
        else:
            knee=V(q*.50,.34,.32); hock=V(q*.47,.20,.62); ft=V(q*.48,.075,.46)
            s.ell(J[u]+V(q*.04,-.03,0),V(.17,.23,.25),u,"body",.09,pitch=-.5); s.cone(J[u],knee,.15,.10,u,"body",.06); s.cone(knee,hock,.090,.062,u,"body",.035); s.cone(hock,ft,.062,.062,l,"leg",.035)
        toes(s,ft,l,.17,.042,.55,(-.75,-.25,.25,.75))
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,khaki)
        c=paint_on(c,smooth(.3,.85,n[:,1])*smooth(.62,.74,y)*smooth(-.85,-.5,z),moss)
        c=paint_on(c,smooth(-.05,-.5,n[:,1])*(1-part(m,"foot")),cream); c=paint_on(c,smooth(.70,.55,y)*smooth(-.45,-.7,z),cream)
        bars=smooth(.55,.85,np.sin(z*15))*smooth(.6,.8,z); c=paint_on(c,bars*.85,plum)
        c=paint_on(c,part(m,"jaw"),stone); c=paint_on(c,part(m,"jaw")*smooth(.5,.8,np.sin(x*40+z*7)*np.sin(z*31)),mix(stone,dk,.35))
        c=paint_on(c,part(m,"foot")+part(m,"leg")*smooth(.26,.14,y),dk)
        return c
    m=bake(M,s,2500,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head"); wj=_one(M,"jaw")
    for i in range(4):
        q=-1 if i%2==0 else 1; ft=V(q*(.50 if i<2 else .48),.075,-.48 if i<2 else .46); claws(M,ft,f"leg{i}l",.17,cream,(-.75,-.25,.25,.75))
    # teeth along the snout, a dark nose, whiskers
    for q in(-1,1):
        for k,z in enumerate((-1.10,-1.24,-1.38,-1.52)):
            x=q*(.135-.012*k); p=s.surf(V(q*.03,.775,z),V(q,-.35,0)); M.crystal(p+V(0,.012,0),V(q*.15,-1,0),.085 if k%2==0 else .060,.019,"head",WHITE*.92,WHITE*.92,0,4)
        lump(M,V(q*.05,.875,-1.66),V(.030,.022,.034),V(0,1,0),dk,wh,rng,8,4,.0,.3)
        whisk(M,V(q*.12,.79,-1.52),q,.26,wh,cream)
        ear(M,wh,H+V(q*.20,.11,.06),norm(V(q*.8,.7,.25)),norm(V(q*.1,.2,-1)),.14,.085,khaki,mix(plum,cream,.3),dk)
    # purple scutes down the back and the paddle edge of the tail
    for z,h,w in((-.55,.11,"neck"),(-.34,.15,"chest"),(-.10,.14,"chest"),(.56,.15,"root"),(.82,.17,"tail1"),(1.06,.17,"tail1"),(1.30,.16,"tail2"),(1.52,.14,"tail2"),(1.74,.13,"tail3"),(1.96,.11,"tail3")):
        for q in((-1,1) if z<.7 else (0,)):
            p=s.surf(V(q*.09,.50 if z<1.0 else J["tail2"][1] if z<1.5 else .24,z),V(0,1,0))
            M.crystal(p-V(0,.03,0),norm(V(q*.2,1,.7)),h,h*.36,w,plum,mix(plum,WHITE,.3),0,4)
    # the passenger: a frog sitting on its back
    F=V(0,.88,.56); fg=mix(hexc("#8fd03a"),acc,.0); wf=wr
    lump(M,F,V(.13,.10,.14),V(0,1,-.2),fg,wf,rng,12,7,.02,1.0); lump(M,F+V(0,.075,-.09),V(.11,.085,.09),V(0,1,0),fg,wf,rng,11,6,.02,1.0)
    lump(M,F+V(0,-.015,-.11),V(.085,.055,.06),V(0,1,-.4),cream,wf,rng,9,5,.0,.4)
    for q in(-1,1):
        e=F+V(q*.062,.155,-.11); lump(M,e,V(.048,.048,.048),V(0,1,0),WHITE*.93,wf,rng,10,6,.0,.9); lump(M,e+V(q*.008,0,-.040),V(.022,.026,.016),V(0,0,-1),INK,wf,rng,8,4,.0,0.)
        pipe(M,[F+V(q*.10,-.02,.04),F+V(q*.21,-.02,-.01),F+V(q*.15,-.08,-.08)],[.050,.036,.020],lambda p:wf,(fg*.9,fg),6,line=.9,rings=8)
        pipe(M,[F+V(q*.06,-.02,-.09),F+V(q*.08,-.10,-.14)],[.028,.018],lambda p:wf,(fg,fg*.9),5,line=.9,rings=4)
    pts=face(M,s,skin,H,.098,plum,"sleepy",aim=(.56,.62,-.55),lidc=mix(khaki,dk,.35))
    for p in pts: brow(M,skin,p,.098,dk,.12,H,1.25)
    finish(M,s,low=.3,stroke=.45)

HAND=dict(nimbray=nimbray,sailbrim=sailbrim,narvisk=narvisk,grimharn=grimharn)
