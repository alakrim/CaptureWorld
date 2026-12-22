"""Hand-rebuilt beasts: the watchers. Only the still eye stays a floating eye; the others have bodies: a lily-pad snail
with its eye on a stalk, a deep-sea angler, an owl-shaped observatory and a mask moth whose wings stare."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, tuft, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import wmix, edge
from hand3 import fan
from hand5 import circle
from hand8 import block

def pad(M,c,R,w,cols,rim,notch=.34,seg=24,cup=.05,thick=.025,flut=0.,yaw=np.pi):
    """a round floating leaf with a wedge cut out of it, seen from above"""
    A=np.linspace(notch,2*np.pi-notch,seg)+yaw; T=(.04,.45,.80,1.0)
    g=np.array([[c+V(np.sin(a)*R*t,cup*t*t+(.012 if i%2 else 0)*(t>.9),np.cos(a)*R*t) for i,a in enumerate(A)] for t in T])
    C=np.array([[cols[0] if t<.6 else cols[1] if t<.9 else rim for a in A] for t in T])
    sheet(M,g,C,np.tile(w,(4,seg,1)),thick,flut=np.array([[flut*t*t]*seg for t in T]),line=.9)
    edge(M,g[-1],[w]*seg,thick*.7,mix(cols[0],INK,.4),flut)
    for a in A[2::4]: pipe(M,[g[0,0],c+V(np.sin(a)*R*.5,cup*.25+.018,np.cos(a)*R*.5),c+V(np.sin(a)*R*.88,cup*.8+.018,np.cos(a)*R*.88)],[.014,.010,.004],lambda p:w,(rim,rim),4,line=.2,rings=8)

def glubbit(b,s,J,M,rng):
    main,belly,acc=cols_of(b); pink=main; cream=mix(belly,hexc("#f2dca8"),.35); leafg=acc; dk=mix(pink,hexc("#3a0a22"),.55); lime=mix(leafg,hexc("#a8e060"),.55)
    H=V(0,.97,-.10)
    # a soft snail: foot along the pad, a neck rising into one great stalk eye
    s.ell(V(0,.54,-.06),V(.15,.085,.30),"root","body",.07); s.cone(V(0,.55,-.14),V(0,.74,-.17),.12,.075,"chest","body",.08); s.cone(V(0,.74,-.17),H-V(0,.08,-.02),.075,.085,"neck","body",.05)
    s.ell(H,V(.185,.185,.175),"head","body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,cream); c=paint_on(c,smooth(.80,.90,y+n[:,2]*.06),pink)
        c=paint_on(c,smooth(.5,.85,np.sin(x*40)*np.sin(z*33+y*20))*smooth(.75,.6,y)*.7,mix(pink,cream,.4))
        return c
    m=bake(M,s,900,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    pad(M,V(0,.44,.02),.52,wr,(leafg,lime),lime,.30,22,.06)
    # the lily bud it carries for a shell, petals wound round each other
    C=V(0,.62,.20)
    lump(M,C+V(0,.06,0),V(.17,.19,.17),V(0,1,.5),pink,wr,rng,12,8,.03,.9)
    for ring,n,L,W,lean,col in((0,6,.34,.14,.75,pink),(1,5,.30,.11,.38,mix(pink,WHITE,.3)),(2,3,.24,.085,.14,cream)):
        for k in range(n):
            a=2*np.pi*(k+.5*ring)/n+.4; out=V(np.sin(a),0,np.cos(a)); d=norm(out*lean+V(0,1,.45))
            leaf(M,C+out*(.13-.03*ring)+V(0,-.06+.07*ring,0),d,out,L,W,wr,col,mix(col,WHITE,.45),dk,flut=.12,droop=-.10)
    # two short feelers and a small mouth; lids of petal on the eye
    for q in(-1,1):
        p=[V(q*.07,.66,-.24),V(q*.17,.70,-.34),V(q*.22,.66,-.40)]
        pipe(M,p,[.032,.022,.016],lambda x:wc,(cream,pink),6,flut=.2,line=.9,rings=8); lump(M,p[-1],V(.032,.032,.032),V(0,1,0),pink,wc,rng,8,5,.0,.8)
    faces.stroke(M,skin,[s.surf(V(0,.68,-.14),norm(V(x,-.05+.5*x*x,-1))) for x in np.linspace(-.5,.5,7)],V(0,0,-1),.012,"chest",dk,lift=.008)
    p=s.surf(H,V(0,-.02,-1)); faces.eye(M,skin,p,norm(V(0,.02,-1)),.150,leafg,"eyes","gentle",H,dk); s.bones["eyes"]=(p,"head")
    for k in range(5):
        a=(k-2)*.55; d=norm(V(np.sin(a),np.cos(a),.35)); q=s.surf(H,d)
        leaf(M,q-d*.02,norm(d+V(0,.1,.3)),V(0,0,-1),.17,.065,wh,pink,mix(pink,WHITE,.45),dk,flut=.25,droop=.0)
    # trailing roots with water beads
    for x,L in((-.18,.30),(.0,.38),(.17,.26)):
        pts=[V(x,.44,.12),V(x*1.2,.30,.22),V(x*1.1,.20,.32),V(x*1.4,.44-L-.04,.34)]
        pipe(M,pts,[.020,.014,.010,.005],chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"]),(lime,leafg),5,flut=.35,line=.6,rings=12)
    finish(M,s,low=.35,stroke=.4)

def curiole(b,s,J,M,rng):
    main,belly,acc=cols_of(b); deep=main; peach=belly; pink=acc; dk=mix(deep,hexc("#02141a"),.55); pearl=mix(peach,WHITE,.45); teal=mix(deep,hexc("#2a9a96"),.45)
    H=V(0,.90,-.14)
    s.ell(V(0,.90,.00),V(.45,.42,.40),"head","body",.10); s.ell(V(0,.84,.24),V(.30,.28,.30),"chest","body",.16)
    s.cone(V(0,.83,.34),J["tail2"],.20,.090,"tail1","body",.10); s.cone(J["tail2"],J["tail3"],.090,.045,"tail2","body",.04)
    s.ell(V(0,.62,-.19),V(.37,.12,.27),"jaw","jaw",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,teal); c=paint_on(c,smooth(.0,.6,n[:,1])*smooth(.9,1.15,y),dk); c=paint_on(c,part(m,"jaw"),peach)
        c=paint_on(c,smooth(-.2,-.6,n[:,1])*(1-part(m,"jaw")),mix(teal,peach,.6))
        sp=smooth(.86,.97,np.sin(x*19)*np.sin(y*23)*np.sin(z*17+1)+.55*np.sin(z*31))*smooth(-.05,.15,z); c=paint_on(c,sp*.9,pink)
        return c
    m=bake(M,s,1600,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head"); wj=_one(M,"jaw")
    # the wide mouth: a dark gape, then small uneven teeth from below and above
    gape=[V(np.sin(a)*.36,.715-.045*np.cos(a),-.08-np.cos(a)*.31) for a in np.linspace(-1.45,1.45,15)]
    pipe(M,gape,[.012]+[.034]*13+[.012],lambda p:wj,(hexc("#2a0612"),hexc("#2a0612")),6,line=.4,rings=30)
    for k in range(9):
        a=(k-4)*.32; L=.13 if k%2==0 else .085
        M.crystal(V(np.sin(a)*.34,.70,-.10-np.cos(a)*.31),norm(V(np.sin(a)*.25,1,-np.cos(a)*.25)),L,.022,"jaw",pearl,WHITE,0,4)
    for a in(-.95,-.35,.35,.95):
        M.crystal(V(np.sin(a)*.36,.765,-.07-np.cos(a)*.32),norm(V(np.sin(a)*.2,-1,-np.cos(a)*.2)),.070,.020,"head",pearl,WHITE,0,4)
    # the lure: a long rod from its brow with a glowing pearl in an open shell
    p=[V(0,1.28,-.10),V(0,1.55,-.22),V(.03,1.60,-.50),V(0,1.45,-.66)]
    pipe(M,p,[.045,.030,.020,.016],lambda x:wh,(dk,teal),7,line=.9,rings=20)
    lure=p[-1]+V(0,-.09,-.01); lump(M,lure,V(.095,.095,.095),V(0,1,0),mix(pink,WHITE,.35),wh,rng,12,8,.0,.5,.95)
    for k in range(5):
        a=k*1.256; leaf(M,p[-1]+V(0,-.01,0),norm(V(np.cos(a)*.75,-.55,np.sin(a)*.75)),V(0,1,0),.17,.055,wh,pearl,pink,mix(pink,dk,.3),flut=.3,droop=.14)
    # pearl plates down its back, like a half-open clam
    for z,R,y,w in((.02,.19,1.31,wh),(.24,.17,1.14,wc),(.44,.13,1.00,_one(M,"tail1")),(.62,.09,.93,_one(M,"tail2"))):
        fan(M,V(0,y-.10,z-.04),[(-1,.35,.35),(-.55,.85,.50),(0,1,.60),(.55,.85,.50),(1,.35,.35)],[R*1.1,R*1.35,R*1.5,R*1.35,R*1.1],V(0,0,1),w,(pearl,pink),deep,.035,0,.1,.82,False)
        lump(M,V(0,y-.04,z),V(R*.30,R*.30,R*.30),V(0,1,0),pearl,w,rng,9,6,.0,.8,.3)
    # paddle fins, chin barbels and a ragged tail
    for q in(-1,1):
        fan(M,V(q*.40,.74,.06),[(q*1,.25,.45),(q*1,-.30,.55),(q*.7,-.80,.60)],[.34,.38,.28],V(0,0,1),wc,(teal,pink),dk,.026,0,.5)
        pipe(M,[V(q*.20,.55,-.34),V(q*.27,.36,-.37),V(q*.30,.22,-.27),V(q*.36,.16,-.14)],[.030,.022,.015,.006],lambda x:wj,(teal,pink),5,flut=.4,line=.7,rings=12)
    wt=_one(M,"tail3")
    fan(M,J["tail3"]+V(0,0,-.03),[(0,1,.55),(0,.55,1),(0,0,1),(0,-.55,1),(0,-1,.55)],[.40,.34,.28,.32,.34],V(1,0,0),wt,(teal,pink),dk,.026,0,.5)
    pts=face(M,s,skin,H,.135,pink,"fierce",aim=(.50,.42,-.75),lidc=dk)
    for p_ in pts: brow(M,skin,p_,.135,peach,.28,H,1.2)
    finish(M,s,low=.3,stroke=.45)

def oculmere(b,s,J,M,rng):
    main,belly,acc=cols_of(b); navy=mix(main,hexc("#1c5080"),.3); mirror=mix(belly,hexc("#a8d8d8"),.3); pink=acc; dk=mix(main,hexc("#02040c"),.4); white=hexc("#e4eef0")
    H=V(0,.86,.02)
    s.ell(H,V(.40,.40,.37),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,navy)
        c=paint_on(c,smooth(.6,.95,np.sin(np.arctan2(x,y-.86)*9+z*6))*smooth(-.05,.2,z)*.8,mirror)
        return c
    m=bake(M,s,1100,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # two rings of mirror petals open round it like a water lily seen from above
    for ring,n,L,W,z,cols in((0,9,.72,.16,.16,(navy,mirror)),(1,9,.50,.14,.02,(mirror,white))):
        for k in range(n):
            a=2*np.pi*(k+.5*ring)/n; d=V(np.sin(a),np.cos(a),.0); L_=L*(1.0 if np.cos(a)<.5 else .82)
            if np.cos(a)>.70: continue      # parted at the top, where a rider looks out
            leaf(M,H+V(0,0,z)+d*.24,norm(d+V(0,0,.10-.16*ring)),V(0,0,-1),L_,W,wr if ring==0 else wc,cols[0],cols[1],pink if ring else mix(navy,pink,.45),flut=.16,droop=-.12*ring-.04)
    # the upper and lower lids: broad petals cupped over the ball
    for sy,col in((1,white),(-1,mirror)):
        for k,a in enumerate((-.75,0,.75)):
            d=V(np.sin(a)*.8,sy*np.cos(a),0); p=H+d*.36+V(0,0,.02)
            leaf(M,p,norm(V(-np.sin(a)*.25,sy*.25,-1)),d,.34 if k==1 else .28,.14,wh,col,pink,mix(col,navy,.3),flut=.05,droop=.25)
    # ripples of still water hanging below, and three trailing strands of droplets
    for y,R,w,col in((.30,.36,wr,mirror),(.19,.25,_one(M,"tail1"),pink)):
        pipe(M,[V(np.sin(a)*R,y+.012*np.sin(a*3),np.cos(a)*R) for a in np.linspace(0,2*np.pi,25)],[.020]*25,lambda p,w=w:w,(col,col),6,glow=.55,line=.5,rings=40)
    for x,z,L in((-.22,.08,.62),(0,.16,.80),(.22,.08,.62)):
        pts=[V(x,.52,z),V(x*1.15,.34,z+.14),V(x*1.3,.16,z+.24),V(x*1.2,.52-L,z+.30)]
        wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
        pipe(M,pts,[.026,.016,.011,.006],wf,(navy,mirror),5,flut=.3,line=.6,rings=14)
        lump(M,pts[-1],V(.045,.062,.045),V(0,1,0),pink,_one(M,"tail3"),rng,9,6,.0,1.0,.6)
    p=s.surf(H,V(0,0,-1)); faces.eye(M,skin,p,V(0,0,-1),.300,pink,"eyes","calm",H,mix(navy,dk,.4)); s.bones["eyes"]=(p,"head")
    finish(M,s,low=.3,stroke=.4)

def vaultorn(b,s,J,M,rng):
    main,belly,acc=cols_of(b); stone=mix(main,hexc("#c8b488"),.2); slate=belly; amber=acc; dk=mix(slate,hexc("#06141c"),.6); pale=mix(stone,WHITE,.3)
    H=V(0,.98,-.04)
    s.ell(V(0,.62,.03),V(.42,.44,.36),"chest","body",.12); s.ell(H,V(.44,.33,.35),"head","body",.10)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,stone)
        c=paint_on(c,smooth(1.14,1.17,y+z*.15),slate)
        row=np.floor(y*11); chev=smooth(.80,.95,np.sin((y*11+np.abs(np.sin(x*17+row*1.5))*.55)*2*np.pi))*smooth(-.1,-.3,z)*smooth(.80,.70,y)
        c=paint_on(c,chev*.75,slate); c=paint_on(c,smooth(.05,.15,z)*smooth(1.12,.95,y),mix(stone,slate,.55))
        return c
    m=bake(M,s,1640,.026,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    # the dome: a brass-rimmed band, and a slit open to the sky with a lens standing in it
    pipe(M,[V(np.sin(a)*.445,1.145-.03*np.cos(a)*0,-.04+np.cos(a)*.355) for a in np.linspace(0,2*np.pi,29)],[.030]*29,lambda p:wh,(amber,amber),6,glow=.15,line=.9,rings=46)
    slit=[s.surf(H,norm(V(0,np.cos(t),np.sin(t)))) for t in np.linspace(-.55,1.25,11)]
    for q in(-1,1): pipe(M,[p+V(q*.075,.008,0) for p in slit],[.028]*11,lambda p:wh,(pale,pale),6,line=.9,rings=20)
    pipe(M,[p+V(0,.004,0) for p in slit],[.055]*11,lambda p:wh,(dk,dk),6,line=0,rings=20)
    pipe(M,[V(0,1.20,-.02),V(0,1.38,-.16),V(0,1.48,-.25)],[.075,.068,.085],lambda p:wh,(slate,amber),10,line=1.0,rings=8)
    lump(M,V(0,1.515,-.278),V(.070,.030,.070),norm(V(0,.65,-.75)),mix(amber,WHITE,.6),wh,rng,12,5,.0,.3,.95)
    # the face disc: two round windows rimmed in stone, a hooked beak between
    for q in(-1,1):
        c=V(q*.185,.98,-.34)
        lump(M,c+V(0,0,.035),V(.19,.06,.19),V(q*.18,0,-1),pale,wh,rng,18,5,.0,.9)
        pipe(M,[c+V(np.cos(a)*.165+0,np.sin(a)*.165,-.028+abs(np.cos(a))*.0) for a in np.linspace(0,2*np.pi,19)],[.030]*19,lambda p:wh,(amber,amber),6,line=.9,rings=30)
        faces.eye(M,type("F",(),{"cast":lambda self,p,n,r,c=c:V(p[0],p[1],c[2]-.036)})(),V(c[0],c[1],c[2]-.036),V(0,0,-1),.125,amber,"eyes","calm",H,dk)
        block(M,V(q*.19,1.175,-.335),(.17,.030,.05),slate,wh,rng,.012,roll=q*.26)
        for k,(dx,dy,L) in enumerate(((.33,1.22,.30),(.40,1.14,.22))):   # ear finials
            M.crystal(V(q*(dx-k*.02),dy,-.06-k*.02),norm(V(q*(.35+.4*k),1,-.05)),L,L*.22,"head",slate,pale,0,4)
    s.bones["eyes"]=(V(0,.98,-.376),"head")
    M.crystal(V(0,.915,-.385),norm(V(0,-1,-.45)),.17,.060,"head",amber,mix(amber,dk,.35),0,4)
    # folded wings: tiers of stone slates down each side, a tail of them behind, amber keyhole on the breast
    for q in(-1,1):
        for k,(y,x,L,W,col) in enumerate(((.90,.40,.40,.13,slate),(.76,.45,.44,.12,pale),(.64,.46,.46,.11,slate),(.52,.42,.42,.10,pale))):
            leaf(M,V(q*x,y,-.02+k*.03),norm(V(q*.22,-.75,.55)),V(q,0,0),L,W,wc,col,mix(col,amber,.35),dk,flut=.08,droop=-.02)
        block(M,V(q*.42,.93,.02),(.07,.09,.16),amber,wc,rng,.02,roll=q*.4,jit=.01)
    for k,x in enumerate((-.22,0,.22)):
        leaf(M,V(x,.42,.30),norm(V(x*.5,-.55,.8)),V(0,1,0),.52,.14,_one(M,"tail1"),slate,pale,dk,flut=.1,droop=.1)
    lump(M,V(0,.70,-.335),V(.060,.060,.030),V(0,0,-1),amber,wc,rng,10,5,.0,0.,.85); block(M,V(0,.615,-.33),(.026,.055,.022),amber,wc,None,.008,glow=.85,line=0)
    # talons
    for q in(-1,1):
        pipe(M,[V(q*.18,.30,-.02),V(q*.20,.16,-.06)],[.085,.060],lambda p:wr,(stone,slate),8,line=1.0,rings=4)
        for a in(-.6,0,.6):
            e=V(q*.20+np.sin(a)*.17,.075,-.08-np.cos(a)*.17)
            pipe(M,[V(q*.20,.16,-.06),(V(q*.20,.16,-.06)+e)*.5+V(0,.045,0),e],[.048,.040,.028],lambda p:wr,(amber,amber),6,line=.9,rings=6)
            M.crystal(e,norm(V(np.sin(a)*.3,-.7,-np.cos(a)*.5)),.085,.024,"root",dk,slate,0,4)
    finish(M,s,low=.3,stroke=.45)

def noctael(b,s,J,M,rng):
    main,belly,acc=cols_of(b); night=mix(main,hexc("#32245c"),.6); violet=belly; rose=acc; black=mix(main,hexc("#000000"),.2); mask=hexc("#e2dcee"); dk=hexc("#1a1030")
    H=V(0,1.02,-.14)
    s.ell(V(0,.86,.02),V(.17,.21,.17),"chest","body",.08); s.ell(H,V(.20,.19,.17),"head","body",.05)
    s.cone(V(0,.74,.08),V(0,.42,.20),.15,.09,"root","body",.08); s.cone(V(0,.42,.20),V(0,.14,.30),.09,.025,"root","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,night); c=paint_on(c,smooth(.4,.8,np.sin(y*46))*smooth(.72,.6,y),violet)
        d=np.sqrt((x/.19)**2+((y-1.02)/.185)**2); c=paint_on(c,smooth(1.0,.88,d)*smooth(-.20,-.25,z),mask)
        return c
    m=bake(M,s,700,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    def disc(c,R,col,w,d=.02,glow=0.): lump(M,c,V(R,d,R*1.05),V(0,0,-1),col,w,rng,12,3,.0,0.,glow)
    for q in(-1,1):
        w0,w0b=f"wing{0 if q<0 else 1}",f"wing{0 if q<0 else 1}b"
        # fore wing: up and out, a ragged outer edge; hind wing: round with a long tail
        for name,root,top,bot,nu,z in(("fore",V(q*.10,.99,.05),((.30,1.42),(.66,1.66),(1.08,1.74),(1.30,1.56)),((.34,.84),(.70,.86),(1.02,1.00),(1.22,1.28)),13,.05),
                                  ("hind",V(q*.08,.82,.09),((.30,.90),(.58,.92),(.80,.80),(.86,.58)),((.14,.56),(.30,.30),(.50,.20),(.70,.30)),11,.11)):
            T=np.array([(abs(root[0]),root[1])]+list(top)); B=np.array([(abs(root[0]),root[1]-.10)]+list(bot))
            u=np.linspace(0,1,nu); k=np.linspace(0,1,len(T))
            tx=np.interp(u,k,T[:,0]); ty=np.interp(u,k,T[:,1]); bx=np.interp(u,k,B[:,0]); by=np.interp(u,k,B[:,1])
            V_=(0,.25,.55,.80,1.0)
            g=np.array([[V(q*mix(tx[i],bx[i],t),mix(ty[i],by[i],t)-(.05 if i%2 and t==1 else 0),z+.05*np.sin(np.pi*t)+.10*u[i]*u[i]) for t in V_] for i in range(nu)])
            C=np.array([[ (violet if t<.1 else night if t<.5 else mix(night,violet,.6) if t<.75 else violet if t<.95 else rose) if name=="fore" else (night if t<.4 else violet if t<.9 else rose) for t in V_] for i in range(nu)])
            C[-1,:]=rose; C[-2,:2]=violet
            W=np.array([[wmix(M,(("chest",1-smooth(.0,.2,u[i])),(w0,smooth(.0,.2,u[i])*(1-smooth(.45,.75,u[i]))),(w0b,smooth(.0,.2,u[i])*smooth(.45,.75,u[i])))) for t in V_] for i in range(nu)])
            fl=np.array([[.3*smooth(.6,1,t) for t in V_] for i in range(nu)])
            sheet(M,g,C,W,.026,flut=fl,line=.9)
            edge(M,g[:,0],W[:,0],.022,black,0.); edge(M,g[:,-1],W[:,-1],.016,rose,.3)
        # the staring eyes on the wings
        for c,R,w in((V(q*.82,1.36,-.0),.19,_one(M,w0b)),(V(q*.50,.58,.075),.13,_one(M,w0))):
            z=c[2]+.035
            disc(V(c[0],c[1],z),R,rose,w); disc(V(c[0],c[1],z-.018),R*.74,mask,w); disc(V(c[0],c[1],z-.036),R*.50,black,w)
            disc(V(c[0],c[1],z-.054),R*.24,rose,w,.02,.8); disc(V(c[0]-q*R*.22,c[1]+R*.22,z-.066),R*.11,mask,w,.014,.5)
            pipe(M,[V(c[0]+np.cos(a)*R*1.18,c[1]+np.sin(a)*R*1.18,z-.002) for a in np.linspace(.25,2.9,11)],[.010]+[.030]*9+[.010],lambda p,w=w:w,(black,black),4,line=.3,rings=12)
        # feathered antennae
        stem=[H+V(q*.06,.15,-.06),H+V(q*.20,.42,-.14),H+V(q*.42,.56,-.12)]
        pipe(M,stem,[.022,.016,.010],lambda p:wh,(violet,rose),5,line=.6,rings=12)
        for t in np.linspace(.25,.92,5):
            p=stem[0]*(1-t)**2+stem[1]*2*t*(1-t)+stem[2]*t*t
            for side in(-1,1): leaf(M,p,norm(V(q*(.3 if side>0 else .9),.9 if side>0 else -.25,0)),V(0,0,-1),.13*(1-t*.45),.028,wh,violet,mix(violet,WHITE,.4),night,flut=.35,droop=.0)
    # a ruff, little legs tucked under, and shards that circle it
    for k in range(13):
        a=(k/12-.5)*5.2; d=norm(V(np.sin(a),np.cos(a)*-1 if False else -np.cos(a),-.45)); p=V(0,.90,-.02)+d*.15
        leaf(M,p,norm(d+V(0,-.1,-.15)),V(0,0,-1),.17 if k%2 else .13,.055,wc,violet,mix(violet,mask,.5),night,flut=.2,droop=.05)
    for q in(-1,1):
        for y in(.72,.62): pipe(M,[V(q*.10,y,-.04),V(q*.20,y-.05,-.16),V(q*.17,y-.16,-.18)],[.030,.022,.008],lambda p:wc,(black,violet),5,line=.7,rings=8)
    for k in range(10):
        a=2*np.pi*k/10+.3; bone="orbit" if k%2 else "orbit2"; R=1.02 if k%2 else .80
        M.crystal(V(np.cos(a)*R,.86+np.sin(k*2.3)*.34,np.sin(a)*R*.62),norm(V(np.cos(a)*.4,1,np.sin(a)*.4)),.20 if k%2 else .14,.050,bone,rose if k%3==0 else violet,mask,.5,4)
    pts=face(M,s,skin,H,.078,rose,"proud",aim=(.44,.06,-.89),lidc=dk)
    for p in pts: brow(M,skin,p,.078,dk,.30,H,1.25)
    finish(M,s,low=.35,stroke=.4)

HAND=dict(glubbit=glubbit,curiole=curiole,oculmere=oculmere,vaultorn=vaultorn,noctael=noctael)
