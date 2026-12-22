"""Hand-rebuilt beasts, fifth batch: the quilled look-alikes get plans of their own (a snowball, a snow plough, a star
urchin, a crystal organ) and the dam builder sits up with its snorkel."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, ear, bake, _one, add
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import wmix, edge, toes
from hand3 import on, mouth
from hand5 import circle

def spread(n,k=2.39996,lo=-1.,hi=1.):
    """directions evenly over a ball"""
    for i in range(n):
        y=hi-(i+.5)/n*(hi-lo); r=np.sqrt(max(0,1-y*y)); yield V(np.cos(i*k)*r,y,np.sin(i*k)*r)

def shard(M,o,d,L,W,w,c0,c1,glow=.2,sides=5):
    M.crystal(o,norm(d),L,W,M.names[int(np.argmax(w))],c0,c1,glow,sides)

def stub(M,s,J,rng,i,foot,r,col,nail,T=1.):
    """a short thick leg ending in a rounded mitten with three nails"""
    u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); f=V(*foot)
    pipe(M,[J[f"leg{i}u"],J[f"leg{i}l"],f+V(0,r*.5,0)],[r*1.25,r,r*.85],lambda p:u if p[1]>J[f"leg{i}l"][1] else l,(col,col),8,line=1.0,rings=9)
    lump(M,f+V(0,r*.55,-r*.35),V(r*1.15,r*.72,r*1.35),V(0,1,0),col,l,rng,11,6,.02,1.0)
    for dx in(-.6,0,.6): M.crystal(f+V(dx*r,r*.45,-r*1.45),V(dx*.3,-.35,-1),r*.7*T,r*.2,f"leg{i}l",nail,nail,0,4)

def rimeburr(b,s,J,M,rng):
    main,belly,acc=cols_of(b); indigo=main; snow=mix(belly,hexc("#dbe8ff"),.35); pink=acc; dk=mix(indigo,hexc("#070a1e"),.55); ice=mix(snow,hexc("#7ab8f0"),.5)
    C=V(0,.62,.0); R=.46
    s.ell(C,V(R,R*.96,R),"chest","body",.05); s.ell(V(0,.50,.12),V(.36,.30,.34),"root","body",.10); s.ell(V(0,.60,-.20),V(.32,.30,.26),"head","body",.10)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,snow); c=paint_on(c,smooth(.3,-.4,n[:,1])*.6,ice)
        d=np.sqrt((x/.33)**2+((y-.58-.04*np.cos(x*14))/.27)**2); c=paint_on(c,smooth(1.0,.9,d)*smooth(-.20,-.28,z),indigo)
        d2=np.sqrt((x/.14)**2+((y-.49)/.09)**2); c=paint_on(c,smooth(1.0,.85,d2)*smooth(-.3,-.36,z),mix(snow,pink,.12))
        return c
    m=bake(M,s,1700,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    for d in spread(17,lo=-.35):   # clods of snow packed on, and blunt icicles poking through them
        if d[2]<-.55 and d[1]<.75: continue
        p=C+d*R; w=wh if d[2]<-.3 else wc if d[1]>0 else wr
        lump(M,p,V(.125,.082,.125)*rng.uniform(.8,1.2),d,snow,w,rng,9,5,.14,.8)
    for d in spread(21,k=2.39996,lo=-.15):
        d=norm(d+V(0,.05,.22))
        if d[2]<-.35 and d[1]<.80: continue
        w=wh if d[2]<-.3 else wc if d[1]>0 else wr
        shard(M,C+d*(R-.04),d,.23+.07*(d[1]>.4),.050,w,ice,pink if d[1]>.8 else WHITE*.95,.12)
    for q in(-1,1):
        for dx,L in((0,.20),(.08,.14)): leaf(M,C+V(q*(.21+dx),.40-dx,-.14),norm(V(q*(.5+dx*4),.9,-.1)),V(0,0,-1),L,.062,wh,indigo,ice,dk,flut=.1,droop=.02)
    for i,q in enumerate((-1,1,-1,1)): stub(M,s,J,rng,i,(q*.30,0,-.26 if i<2 else .24),.085,indigo,snow)
    pts=face(M,s,skin,V(0,.60,-.14),.092,pink,"bright",aim=(.34,.10,-.93),lidc=dk)
    tip=s.surf(V(0,.52,-.15),norm(V(0,-.05,-1))); lump(M,tip+V(0,0,-.012),V(.055,.042,.038),V(0,1,0),pink,wh,rng,10,6,.0,.9)
    mouth(M,skin,on(s,V(0,.45,-.15),norm(V(0,-.3,-1))),.042,.026,"head",dk,hexc("#4a1424"),pink)
    for q in(-1,1):
        for dy in(.0,-.04): pipe(M,[tip+V(q*.07,dy-.01,.03),tip+V(q*.20,dy*1.8,.04),tip+V(q*.31,dy*2.8-.01,.07)],[.007,.005,.003],lambda p:wh,(dk,dk),3,line=0,rings=5)
    finish(M,s,low=.4,stroke=.4)

def floestoke(b,s,J,M,rng):
    main,belly,acc=cols_of(b); navy=mix(main,hexc("#4658a8"),.3); frost=mix(belly,hexc("#e6fff8"),.25); pink=acc; dk=mix(main,hexc("#05071a"),.55); ice=mix(frost,hexc("#58b8e8"),.45)
    H=V(0,.55,-.66)
    # a long low wedge: heavy shoulders, a back that slopes away, the head carried low behind its blade
    s.ell(V(0,.60,-.22),V(.40,.35,.38),"chest","body",.14); s.ell(V(0,.47,.26),V(.30,.25,.40),"root","body",.14); s.ell(H,V(.27,.23,.25),"head","body",.12)
    s.cone(V(0,.46,.50),V(0,.36,.96),.19,.05,"tail1","body",.08)
    s.ell(H+V(0,-.10,-.20),V(.15,.12,.17),"head","snout",.06)
    for i,q in enumerate((-1,1,-1,1)):
        hind=i>=2; u,l=f"leg{i}u",f"leg{i}l"; ft=V(q*(.44 if not hind else .38),.08,-.46 if not hind else .34)
        el=V(q*.50,.30,-.26) if not hind else V(q*.45,.30,.20)
        s.ell(J[u]+V(q*.04,.02,0),V(.17,.20,.20),u,"body",.09); s.cone(J[u],el,.14 if not hind else .12,.095,u,"body",.06); s.cone(el,ft,.092,.085,l,"leg",.035)
        toes(s,ft,l,.16 if not hind else .13,.052,.6,(-.55,0,.55))
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,navy)
        c=paint_on(c,smooth(.25,-.3,n[:,1])*(1-part(m,"leg")),frost); c=paint_on(c,part(m,"snout"),mix(frost,pink,.12))
        c=paint_on(c,smooth(.55,.85,np.sin(z*14+np.abs(x)*9))*smooth(.4,.75,n[:,1])*.8,dk)
        c=paint_on(c,part(m,"leg")*smooth(.17,.10,y),frost)
        return c
    m=bake(M,s,1900,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    for i,q in enumerate((-1,1,-1,1)): 
        ft=V(q*(.44 if i<2 else .38),.08,-.46 if i<2 else .34)
        for a in(-.55,0,.55): M.crystal(ft+V(np.sin(a)*.15,-.02,-np.cos(a)*.15),norm(V(np.sin(a),-.3,-np.cos(a))),.085,.022,f"leg{i}l",frost,WHITE*.95,0,4)
    # the plough: a broad curved blade of glazed ice from brow to snow, its lip turned forward
    cols=5; rows=13; g=np.zeros((rows,cols,3)); C=np.zeros((rows,cols,3))
    for i,u in enumerate(np.linspace(-1,1,rows)):
        for k,t in enumerate(np.linspace(0,1,cols)):
            a=abs(u); top=.54-.02*a-.20*a**3; y=mix(top,.035,t); x=u*(.30+.40*t); z=-.98+.34*u*u-.20*t**2+.05*np.sin(t*np.pi)
            g[i,k]=(x,y,z); C[i,k]=WHITE*.95 if k==cols-1 else frost if k==0 else mix(ice,navy,.15) if (i%3)==0 else ice
    W=np.tile(wh,(rows,cols,1))
    sheet(M,g,C,W,.060,line=1.0)
    edge(M,g[:,-1],W[:,-1],.030,frost,0.); edge(M,g[:,0],W[:,0],.028,navy,0.)
    for i in(1,3,6,9,11): p=g[i,-1]; M.crystal(p+V(0,.02,0),norm(V(p[0]*.3,-.1,-1)),.12 if i!=6 else .16,.030,"head",frost,WHITE*.95,.15,4)
    for q in(-1,1):   # tusks curving up round the blade
        pipe(M,[H+V(q*.20,-.14,-.14),H+V(q*.46,-.26,-.34),H+V(q*.62,-.08,-.44),H+V(q*.64,.16,-.38)],[.062,.052,.034,.008],lambda p:wh,(mix(frost,pink,.2),WHITE*.95),8,line=1.0,rings=16)
        ear(M,wh,H+V(q*.20,.16,.08),norm(V(q*.8,.55,.4)),norm(V(q*.15,.3,-1)),.15,.085,navy,mix(pink,frost,.4),dk)
    # ranks of icicle quills swept back over it like a glazed roof
    k=0
    for z,L,y0,n,w in((-.44,.42,.82,3,wc),(-.22,.62,.90,5,wc),(.02,.70,.86,5,wc),(.26,.64,.70,5,wr),(.48,.52,.62,3,wr),(.68,.40,.52,3,_one(M,"tail1"))):
        for j in range(n):
            a=(j-(n-1)/2)*(.55 if n>3 else .7); p=s.surf(V(0,.48,z),norm(V(np.sin(a),np.cos(a),0)))
            d=norm(V(np.sin(a)*.55,np.cos(a)*.55,1.0))
            shard(M,p-d*.05,d,L*(1-.25*abs(a)/1.2),.052 if j!=(n-1)//2 else .066,w,ice,pink if (k%4==0) else WHITE*.95,.14); k+=1
    pts=face(M,s,skin,H,.078,pink,"fierce",aim=(.55,.58,-.60),lidc=dk)
    for p in pts: brow(M,skin,p,.078,frost,.30,H,1.3)
    finish(M,s,low=.32,stroke=.4)

def prismet(b,s,J,M,rng):
    main,belly,acc=cols_of(b); night=mix(main,hexc("#4a3c8a"),.4); pearl=mix(belly,hexc("#e8d0e8"),.25); mint=acc; dk=mix(main,hexc("#06030f"),.5); viol=mix(night,mint,.3)
    C=V(0,.68,.02)
    s.ell(C,V(.29,.29,.29),"chest","body",.04); s.ell(C+V(0,0,-.06),V(.25,.25,.25),"head","body",.06)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,night)
        fac=np.round((n+1)*1.6); c=paint_on(c,(((fac[:,0]+fac[:,1]*2+fac[:,2])%3)==0)*.55,viol)
        d=np.sqrt((x/.235)**2+((y-.66)/.205)**2); c=paint_on(c,smooth(1.0,.9,d)*smooth(-.14,-.20,z),pearl)
        return c
    m=bake(M,s,900,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    wc=_one(M,"chest"); wh=_one(M,"head"); wr=_one(M,"root")
    # a star of long quills: every way but the face, long and short by turns
    for k,d in enumerate(spread(30,lo=-.62)):
        if d[2]<-.50 and d[1]<.70: continue
        L=.46 if k%3==0 else .28
        shard(M,C+d*.23,d,L*(1+.15*(d[1]>.5)),.052 if k%3==0 else .042,wc if d[1]>-.2 else wr,mix(night,mint,.55),mint if k%3 else pearl,.45 if k%3==0 else .25,4)
    # four needle legs with bright knees
    for i,q in enumerate((-1,1,-1,1)):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); K=J[f"leg{i}l"]; f=V(q*.44,.02,-.28 if i<2 else .32)
        pipe(M,[J[f"leg{i}u"],(J[f"leg{i}u"]+K)*.5+V(q*.03,.05,0),K],[.052,.040,.032],lambda p,u=u:u,(night,night),6,line=1.0,rings=7)
        pipe(M,[K,f],[.032,.012],lambda p,l=l:l,(night,mint),6,line=1.0,rings=5)
        lump(M,K,V(.050,.050,.050),V(0,1,0),mint,l,rng,8,5,.0,1.0,.4)
    pts=face(M,s,skin,C+V(0,-.01,-.02),.090,mint,"bright",aim=(.42,.04,-.91),lidc=dk)
    g=s.surf(C,norm(V(0,.55,-1))); shard(M,g-V(0,0,-.02),V(0,.35,-1),.10,.045,wh,mint,WHITE*.95,.8,6)
    mouth(M,skin,on(s,C+V(0,-.12,-.02),norm(V(0,-.2,-1))),.030,.022,"head",dk,hexc("#2a0a40"),hexc("#f09ac8"))
    finish(M,s,low=.35,stroke=.4)

def prismarch(b,s,J,M,rng):
    main,belly,acc=cols_of(b); plum=mix(main,hexc("#7a2e90"),.25); pearl=mix(belly,hexc("#f0c8d8"),.25); gold=acc; dk=mix(main,hexc("#0a0214"),.55); rose=mix(plum,hexc("#ff7ac8"),.45); mint=hexc("#5fffd0")
    H=V(0,.62,-.56)
    s.ell(V(0,.68,.12),V(.43,.33,.48),"root","body",.10); s.ell(V(0,.68,-.18),V(.36,.31,.32),"chest","body",.14); s.ell(H,V(.24,.22,.22),"head","body",.09)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum)
        fac=np.round((n+1)*1.7); c=paint_on(c,(((fac[:,0]*2+fac[:,1]+fac[:,2])%3)==0)*.6*smooth(-.3,-.1,z),dk)
        c=paint_on(c,smooth(.55,.46,y),pearl)
        d=np.sqrt((x/.19)**2+((y-.59)/.17)**2); c=paint_on(c,smooth(1.0,.88,d)*smooth(-.62,-.68,z),pearl)
        c=paint_on(c,smooth(.03,.012,np.abs(y-.63-.02*np.sin(z*22)))*smooth(-.35,-.25,z),gold)
        return c
    m=bake(M,s,1500,.024,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # the organ of crystal: columns round the rear of its back, tallest at the middle, joined by gold collars
    for x,z,L,W,w in((-.40,.30,1.04,.105,wr),(.40,.30,.82,.090,wr),(-.45,.05,.60,.075,wc),(.45,.05,.52,.070,wc),(-.30,.52,.62,.075,wr),(.30,.52,.50,.070,wr),(0,.50,.22,.085,_one(M,"tail1")),(-.14,.60,.26,.060,_one(M,"tail1")),(.14,.60,.24,.060,_one(M,"tail1"))):  # an open V: the rider looks out between the tall pipes
        p=s.surf(V(0,.62,.12),norm(V(x,.34,z-.12))); d=norm(V(x*.55,1,(z-.12)*.55))
        shard(M,p-d*.06,d,L,W,w,mix(plum,rose,.6),gold if x<-.35 else pearl if abs(x)>.35 else mint,.4,6)
        pipe(M,[p+d*.03+(np.cos(t)*norm(np.cross(d,V(0,0,1)))+np.sin(t)*norm(np.cross(d,np.cross(d,V(0,0,1)))))*W*1.12 for t in np.linspace(0,2*np.pi,9)],[.022]*9,lambda q,w=w:w,(gold,gold),4,line=.6,rings=10)
    # a low ring of small crystals for a skirt, and a crown of three
    for k in range(13):
        a=(k/12-.5)*4.6; p=s.surf(V(0,.58,.12),norm(V(np.sin(a),-.05,np.cos(a)*1.1)))
        shard(M,p,V(np.sin(a),.25,np.cos(a)),.17 if k%2 else .25,.042,wr,rose,gold if k%2==0 else pearl,.3,4)
    for x,L in((0,.32),(-.13,.21),(.13,.21)): shard(M,H+V(x,.17,-.01),V(x*1.6,1,-.25),L,.046,wh,gold,WHITE*.95,.5,5)
    g=s.surf(H,norm(V(0,.55,-1))); shard(M,g,V(0,.3,-1),.11,.050,wh,mint,WHITE*.95,.85,6)
    for i,q in enumerate((-1,1,-1,1)):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); f=V(q*.47,.0,-.34 if i<2 else .36)
        pipe(M,[J[f"leg{i}u"],V(q*.44,.40,f[2]*.85),f+V(0,.14,0)],[.130,.105,.085],lambda p,u=u,l=l:u if p[1]>.38 else l,(plum,dk),7,line=1.0,rings=9)
        shard(M,f+V(0,.20,0),V(q*.05,-1,0),.20,.095,l,gold,pearl,.2,6)
    pts=face(M,s,skin,H,.078,gold,"proud",aim=(.50,.10,-.86),lidc=dk)
    for p in pts: brow(M,skin,p,.078,gold,.18,H,1.28)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.55+.5*x*x,-1))) for x in np.linspace(-.24,.24,7)],V(0,0,-1),.012,"head",dk,lift=.008)
    finish(M,s,low=.32,stroke=.45)

def dabble(b,s,J,M,rng):
    main,belly,acc=cols_of(b); plum=main; cream=mix(belly,hexc("#f4d8a8"),.25); orange=acc; dk=mix(plum,hexc("#14061c"),.55); wood=hexc("#9a6a42"); bark=hexc("#6a4228")
    H=V(0,.82,-.36)
    # sat back on its haunches like a mason at work: a pear of a body with the chest held up
    s.ell(V(0,.36,.14),V(.34,.30,.34),"root","body",.12); s.cone(V(0,.38,.10),V(0,.66,-.20),.27,.19,"chest","body",.14); s.ell(H,V(.26,.24,.23),"head","body",.09)
    s.ell(H+V(0,-.08,-.19),V(.17,.11,.12),"head","muzzle",.05)
    for i,q in enumerate((-1,1,-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"
        if i>=2: s.ell(J[u]+V(q*.06,-.04,0),V(.14,.17,.19),u,"body",.07); s.cone(V(q*.28,.20,.20),V(q*.31,.06,-.10),.085,.06,l,"foot",.05); toes(s,V(q*.31,.06,-.08),l,.20,.045,.9,(-.45,0,.45))
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum)
        c=paint_on(c,smooth(-.15,-.5,n[:,2]+n[:,1]*.1)*smooth(.24,.14,np.abs(x))*smooth(.75,.62,y),cream); c=paint_on(c,part(m,"muzzle"),cream)
        c=paint_on(c,part(m,"foot"),orange); c=paint_on(c,smooth(.05,.02,np.abs(x))*smooth(.9,1.0,y)*smooth(-.4,-.5,z),cream)
        return c
    m=bake(M,s,1450,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # the snorkel: a long ringed snout that bends up over its head and ends in two nostrils in a soft cup
    o=H+V(0,-.02,-.27); path=[o+V(0,0,.05),o+V(0,.01,-.20),o+V(0,.20,-.36),o+V(0,.52,-.34),o+V(0,.74,-.20),o+V(0,.78,-.02)]
    pipe(M,path,[.098,.080,.068,.064,.070,.092],lambda p:wh,(plum,mix(plum,orange,.3)),11,line=1.0,rings=30)
    import locks
    S=locks.Spine(path)
    for u,r in((.30,.072),(.46,.070),(.62,.070),(.76,.074)):
        c=S.at(u); t=S.tan(u); a=norm(np.cross(t,V(1,0,0))); bb=np.cross(t,a)
        pipe(M,[c+(a*np.cos(q)+bb*np.sin(q))*r for q in np.linspace(0,2*np.pi,13)],[.013]*13,lambda p:wh,(cream,cream),4,line=.5,rings=16)
    end=path[-1]; d=norm(path[-1]-path[-2]); lump(M,end+d*.01,V(.112,.050,.112),d,orange,wh,rng,14,5,.0,1.0)
    for q in(-1,1): lump(M,end+d*.055+V(q*.040,0,0),V(.026,.016,.034),d,dk,wh,rng,8,4,.0,0.)
    for k,(dx,dy) in enumerate(((.10,.14),(-.08,.24),(.03,.36))): lump(M,end+V(dx,dy,.02),V(1,1,1)*(.035+.012*k),V(0,1,0),hexc("#bfefff"),wh,rng,9,6,.0,.7,.35)
    # two buck teeth, whiskers and round ears
    for q in(-1,1):
        lump(M,H+V(q*.030,-.205,-.275),V(.028,.050,.016),V(0,1,0),WHITE*.94,wh,rng,8,5,.0,1.0)
        for dy in(.02,-.03,-.08): pipe(M,[H+V(q*.12,-.08+dy*.5,-.29),H+V(q*.27,-.08+dy,-.28),H+V(q*.42,-.10+dy*1.8,-.22)],[.009,.006,.003],lambda p:wh,(cream,cream),3,line=0,rings=6)
        lump(M,H+V(q*.22,.19,.04),V(.090,.090,.045),V(0,1,0),plum,wh,rng,12,7,.0,1.0); lump(M,H+V(q*.215,.19,.000),V(.052,.052,.020),V(0,1,0),orange,wh,rng,10,5,.0,0.)
    # a gnawed log held across its belly
    for i,q in enumerate((-1,1)):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l")
        pipe(M,[V(q*.20,.60,-.14),V(q*.34,.46,-.28),V(q*.20,.42,-.44)],[.080,.062,.050],lambda p,u=u,l=l:u if p[2]>-.30 else l,(plum,plum),8,line=1.0,rings=10)
        lump(M,V(q*.19,.42,-.47),V(.066,.060,.068),V(0,1,0),orange,l,rng,10,6,.04,1.0)
    lg=wmix(M,(("chest",1.),))
    pipe(M,[V(-.44,.40,-.45),V(0,.42,-.48),V(.44,.40,-.45)],[.080,.090,.080],lambda p:lg,(bark,bark),10,line=1.0,rings=10)
    for q in(-1,1):
        lump(M,V(q*.452,.40,-.45),V(.080,.024,.080),V(q,0,0),mix(cream,wood,.2),lg,rng,12,4,.0,.8); lump(M,V(q*.476,.40,-.45),V(.040,.010,.040),V(q,0,0),wood,lg,rng,10,3,.0,.3)
    leaf(M,V(.24,.47,-.49),norm(V(.4,1,-.2)),V(0,0,-1),.20,.065,lg,hexc("#6aa83a"),hexc("#b8e06a"),hexc("#3a6a20"),flut=.4,droop=.05)
    # the broad flat tail it slaps the dam with
    path=[V(0,.26,.40),J["tail1"]+V(0,-.22,.02),J["tail2"]+V(0,-.30,0),J["tail3"]+V(0,-.34,-.02)]
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    K=(-1,-.6,0,.6,1); g=[];C=[];W=[]
    S=locks.Spine(path)
    for u,wd in zip(np.linspace(0,1,10),(.07,.09,.16,.24,.28,.30,.29,.25,.17,.03)):
        o=S.at(u); g.append([o+V(k*wd,-.02*k*k,0) for k in K]); W.append([wf(o+V(0,.3,0))]*5)
        C.append([orange if abs(k)>.8 or u>.93 else mix(plum,dk,.5 if (int(u*20)+int((k+1)*3))%2 else .15) if u>.18 else plum for k in K])
    g=np.array(g); C=np.array(C); W=np.array(W); sheet(M,g,C,W,.055,line=1.0)
    for k in(0,4): edge(M,g[:,k],W[:,k],.026,dk,0.)
    pts=face(M,s,skin,H,.090,orange,"bright",aim=(.56,.34,-.75),lidc=dk)
    for p in pts: brow(M,skin,p,.090,cream,-.06,H,1.22)
    finish(M,s,low=.35,stroke=.4)

HAND=dict(rimeburr=rimeburr,floestoke=floestoke,prismet=prismet,prismarch=prismarch,dabble=dabble)
