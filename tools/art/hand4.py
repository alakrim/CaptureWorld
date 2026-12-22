"""Hand-rebuilt beasts, continued: the mould line (cream bodies, magenta seams, round spore heads) and the weir golem."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, shape, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge
from hand3 import on, mouth

def spore(M,p,d,L,r,w,rng,stalk,head,dot,glow=.35):
    """the family mark: a bent stalk holding a round dark spore head, freckled with light"""
    d=norm(d); pts=[p,p+d*L*.55+V(0,L*.12,0),p+d*L*.8+V(0,L*.32,0)]
    pipe(M,pts,[r*.34,r*.24,r*.20],lambda q:w,(stalk,mix(stalk,head,.5)),5,line=.6,rings=8)
    c=pts[-1]+V(0,r*.6,0); lump(M,c,V(r,r,r),V(0,1,0),head,w,rng,9,7,.04,.9)
    for k in range(6):
        a=k*2.4; o=norm(V(np.cos(a),.7-.25*(k%3),np.sin(a)))
        lump(M,c+o*r*.95,V(r*.22,r*.10,r*.22),o,dot,w,rng,6,3,.0,0.,glow)

def bloom(M,p,n,r,w,petal,heart,rng):
    a=norm(np.cross(n,V(.3,.1,1))); b=np.cross(n,a)
    for k in range(5):
        t=a*np.cos(k*1.2566)+b*np.sin(k*1.2566); leaf(M,p+n*.012,norm(t+n*.35),n,r,r*.46,w,petal,mix(petal,WHITE,.35),petal*.8,flut=.2,droop=.05,line=.6)
    lump(M,p+n*.03,V(r*.28,r*.2,r*.28),n,heart,w,rng,6,4,.0,.4,.3)

def dampling(b,s,J,M,rng):
    main,belly,acc=cols_of(b); cream=main; mag=mix(belly,hexc("#e0308a"),.3); ink=acc; gold=hexc("#ffc44a")
    # a puddle of lobes with a soft mound that carries the face
    for i,(a,d,r) in enumerate(((0,.34,.17),(.75,.45,.13),(1.5,.40,.16),(2.3,.47,.12),(3.1,.40,.17),(3.95,.46,.13),(4.75,.41,.15),(5.6,.45,.12))):
        p=V(np.sin(a)*d,.055,-np.cos(a)*d); s.cone(V(0,.10,0),p,.13,.055,"root","skirt",.09); s.ell(p,V(r,.055,r),"root","skirt",.07)
    s.ell(V(0,.10,0),V(.36,.11,.36),"root","skirt",.1); s.ell(V(0,.30,0),V(.31,.27,.29),"chest","body",.12); s.ell(V(0,.53,-.02),V(.26,.23,.24),"head","body",.09)
    def colour(v,n,m):
        c=cmap(m,cream); y=v[:,1]
        c=paint_on(c,smooth(.085,.045,y),mag)
        for q in(-1,1): c=paint_on(c,smooth(.085,.04,np.linalg.norm(v-V(q*.19,.46,-.17),axis=1))*.8,mix(mag,cream,.35))
        vein=np.abs(np.sin(np.arctan2(v[:,0],v[:,2])*6+np.sin(y*23)*.9)); c=paint_on(c,smooth(.16,.04,vein)*smooth(.26,.12,y)*smooth(.05,.09,y),mag)
        for p,r in(((-.12,.72,.02),.055),((.14,.66,.12),.045),((.02,.50,.24),.075),((-.24,.34,.12),.05),((.27,.28,.06),.04)):
            c=paint_on(c,smooth(r,r*.7,np.linalg.norm(v-V(*p),axis=1)),ink)
        return c
    m=bake(M,s,2300,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root")
    for d,L,r in(((-.5,1,.1),.34,.082),((.62,.9,.25),.26,.066),((.05,.8,.7),.20,.054)):
        p,n=on(s,(0,.50,0),d); spore(M,p-n*.02,n,L,r,wh,rng,cream,ink,gold)
    for d,r,w_ in(((.85,.55,-.15),.085,wh),((-.8,.1,.6),.075,wc),((.55,-.1,.85),.065,wc)):
        p,n=on(s,(0,.45,0),d); bloom(M,p,n,r,w_,mag,gold,rng)
    pts=face(M,s,skin,V(0,.52,-.02),.090,mag,"bright",aim=(.46,.04,-.88),lidc=ink)
    for p in pts: brow(M,skin,p,.090,ink,-.12,V(0,.52,-.02),1.3)
    mouth(M,skin,on(s,(0,.45,0),(0,-.13,-1)),.050,.036,"head",ink,hexc("#3a0c28"),mag)
    finish(M,s,low=.35,stroke=.3)

def slimarch(b,s,J,M,rng):
    main,belly,acc=cols_of(b); cream=mix(main,hexc("#f4e8d4"),.4); mag=mix(belly,hexc("#c8246e"),.3); ink=acc; gold=hexc("#ffc44a"); leafc=hexc("#6f9a46")
    H=V(0,1.02,-.68)
    body=[J["tail2"]+V(-.05,-.03,.22),J["tail2"],J["tail1"],J["root"]+V(0,.05,.05),J["chest"],J["neck"],H]
    rad=(.06,.14,.22,.30,.31,.25,.28); bones=["tail2","tail2","tail1","root","chest","neck"]
    for i in range(6): s.cone(body[i],body[i+1],rad[i],rad[i+1],bones[i],"body",.07)
    s.ell(H+V(0,0,-.05),V(.30,.28,.26),"head","body",.07)
    for i,p in enumerate(((.13,.13,.60),(0,.20,.17),(0,.33,-.05))): s.ell(V(*p),V(.33-.02*i,.15,.24),("tail1","root","root")[i],"foot",.08)
    lips=H+V(0,-.10,-.27)
    def colour(v,n,m):
        c=cmap(m,cream); y=v[:,1]; x,z=v[:,0],v[:,2]
        c=paint_on(c,smooth(.0,-.5,n[:,1]*.9+n[:,2]*.25),mag)
        sp=np.array([np.linalg.norm(v-p,axis=1) for p in body[1:6]]).min(0)
        ring=smooth(.80,.97,np.sin((z*1.0-y*.85)*24)); c=paint_on(c,ring*smooth(.1,.6,n[:,1]+.2)*.8*smooth(-.55,-.40,z),mix(cream,ink,.45))
        c=paint_on(c,smooth(.11,.04,y),mag)
        return c
    m=bake(M,s,2200,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    # a round ringed mouth: magenta lip, cream teeth, dark throat
    ax=norm(V(0,-.35,-1)); a=V(1,0,0); bb=np.cross(ax,a); bb=bb if bb[1]>0 else -bb
    lump(M,lips+ax*.0,V(.17,.045,.17),ax,hexc("#2a0618"),wh,rng,14,4,.0,.3)
    ring=[lips+ax*.025+(a*np.cos(t)+bb*np.sin(t))*.175 for t in np.linspace(0,2*np.pi,17)]
    pipe(M,ring,[.058]*17,lambda p:wh,(mag,mag),7,line=.9,rings=26)
    for k in range(10):
        t=2*np.pi*(k+.5)/10; r_=a*np.cos(t)+bb*np.sin(t)
        M.crystal(lips+r_*.135+ax*.04,norm(-r_+ax*.55),.085,.026,"head",cream,WHITE,0,5)
    # leaves along the back, pale spines between them, spore heads as antennae
    for i,(p,bone,L) in enumerate((((0,.95,-.33),"neck",.36),((0,.70,-.04),"chest",.46),((0,.46,.22),"root",.42),((.09,.33,.55),"tail1",.34),((-.01,.26,.86),"tail2",.24))):
        sp,n=on(s,p,(0,1,.45)); w_=_one(M,bone)
        leaf(M,sp-n*.02,norm(V(0,.85,.5)),V(1,0,0),L*.62,.055,w_,cream,mag,mix(cream,mag,.4),flut=.2,droop=-.08,line=1.0)
        for q in(-1,1):
            lp,ln=on(s,p,(q*.75,.75,.1))
            leaf(M,lp,norm(V(q*.8,.45,.6)),ln,L,L*.27,w_,leafc*.8,mix(leafc,cream,.3),leafc*.55,flut=.45,droop=.12)
    for q in(-1,1):
        p,n=on(s,H,(q*.55,.85,.1)); spore(M,p-n*.02,norm(V(q*.55,1,.0)),.36,.085,wh,rng,cream,ink,gold)
    for bone,p in(("chest",(.3,.72,-.10)),("root",(-.28,.45,.20))):
        sp,n=on(s,(0,p[1]-.1,p[2]),(p[0]*3,.6,0)); bloom(M,sp,n,.085,_one(M,bone),mag,gold,rng)
    pts=face(M,s,skin,H,.095,gold,"gentle",aim=(.55,.55,-.66),lidc=ink)
    for p in pts: brow(M,skin,p,.095,ink,.05,H,1.3)
    finish(M,s,low=.35,stroke=.3)

def morwarden(b,s,J,M,rng):
    main,belly,acc=cols_of(b); cream=mix(main,hexc("#f6ecd8"),.3); mag=mix(belly,hexc("#b81e6a"),.25); ink=hexc("#2e2a44"); mint=acc; bark=mix(cream,hexc("#9a7a70"),.45)
    H=V(0,1.20,-.02)
    s.cone(V(0,.50,0),V(0,.90,0),.27,.19,"root","body",.08); s.cone(V(0,.84,0),V(0,1.12,0),.19,.21,"chest","body",.08); s.ell(H,V(.245,.235,.22),"head","body",.07)
    for q,i in((-1,0),(1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(0,.06,0); knee=J[l]+V(q*.03,.01,-.02); foot=V(q*.44,.07,-.04)
        s.cone(hip,knee,.15,.095,u,"body",.07); s.cone(knee,foot,.095,.075,l,"root_",.03)
        for dx,dz,L in((q*.20,-.16,1),(q*.24,.12,1),(q*.02,-.24,1),(0,.22,1)):
            s.cone(foot,foot+V(dx,-.055,dz),.062,.022,l,"root_",.025)
        a,a2=f"arm{i}",f"arm{i}b"
        s.cone(J[a]+V(-q*.10,-.02,0),J[a2],.095,.066,a,"arm",.05); s.cone(J[a2],V(q*1.04,1.05,-.08),.066,.040,a2,"arm",.03)
        for k,(dx,dy,dz) in enumerate(((.10,.10,-.04),(.12,-.04,-.08),(.06,-.12,.04))): s.cone(V(q*1.02,1.05,-.08),V(q*(1.04+dx),1.05+dy,-.08+dz),.034,.012,a2,"arm",.015)
    s.cone(V(0,.45,.14),V(0,.07,.46),.14,.040,"root","root_",.09)
    def colour(v,n,m):
        c=cmap(m,cream); y=v[:,1]; x=v[:,0]
        c=paint_on(c,part(m,"root_"),bark); c=paint_on(c,smooth(.13,.04,y),mag)
        groove=smooth(.20,.03,np.abs(np.sin(np.arctan2(x,v[:,2])*7+np.sin(y*9)*1.2)))
        c=paint_on(c,groove*smooth(1.02,.90,y)*(1-part(m,"arm")),bark)
        c=paint_on(c,part(m,"arm")*smooth(.55,.85,np.abs(x)),mix(cream,mag,.55))
        return c
    m=bake(M,s,2200,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    # the hood: a broad layered cap, magenta above with cream gills and freckles
    def cap(y,R,h,col,under,droop,w_,n=21):
        A=np.linspace(0,2*np.pi,n); T=(.06,.45,.78,1.0)
        g=np.array([[V(np.sin(a)*R*t,y+h*(1-t*t)-droop*t**4*(1+.6*(k%2)),np.cos(a)*R*t*.92+.03) for k,a in enumerate(A)] for t in T])
        C=np.array([[col if i<3 else mix(col,cream,.55) for k in range(n)] for i in range(4)])
        U=np.array([[under if k%2 else mix(under,mag,.45) for k in range(n)] for i in range(4)])
        sheet(M,g,C,np.tile(w_,(4,n,1)),.035,line=1.0,under=U)
        edge(M,g[-1],[w_]*n,.022,cream,.15)
    cap(1.46,.58,.23,mag,cream,.10,wh); cap(1.70,.34,.21,mix(mag,ink,.4),cream,.07,wh,15)
    lump(M,V(0,1.95,.03),V(.075,.085,.075),V(0,1,0),mint,wh,rng,9,7,.0,.5,.8)
    for az,t,r in((0,.55,.060),(1.25,.66,.052),(-1.25,.66,.052),(2.5,.55,.058),(-2.5,.55,.058),(.62,.82,.034),(-.62,.82,.034),(3.14,.80,.040)):
        p=V(np.sin(az)*.58*t,1.46+.23*(1-t*t)+.015,np.cos(az)*.58*t*.92+.03); nn=norm(V(np.sin(az)*t*.8,1,np.cos(az)*t*.8))
        lump(M,p,V(r,r*.3,r),nn,cream,wh,rng,9,4,.0,.5)
    # hanging curtains from the arms, their hems dripping light
    for q,i in((-1,0),(1,1)):
        a,a2=f"arm{i}",f"arm{i}b"; nu=13
        U_=np.linspace(0,1,nu); top=[V(q*(.26+.76*u),1.02+.07*np.sin(u*np.pi),-.05) for u in U_]
        g=np.array([[p+V(0,-(.20+.42*np.sin(np.pi*(u*.85+.08))+(.11 if k%2==0 else 0))*t,.10*t+.05*np.sin(u*11)*t) for k,(u,p) in enumerate(zip(U_,top))] for t in(0,.4,.75,1.0)])
        C=np.array([[mix(cream,mag,.25) if i_==0 else cream if i_==1 else mix(cream,mag,.6) if i_==2 else mag for k in range(nu)] for i_ in range(4)])
        ww=[wmix(M,((a,1-smooth(.55,.75,abs(p[0]))),(a2,smooth(.55,.75,abs(p[0]))))) for p in top]
        W=np.array([ww for _ in range(4)])
        sheet(M,g,C,W,.022,flut=np.array([[t*t*.9]*nu for t in(0,.4,.75,1.0)]),line=.9)
        edge(M,g[-1],ww,.012,ink,.9)
        for k in range(0,nu,2): lump(M,g[-1,k]+V(0,-.035,0),V(.028,.042,.028),V(0,1,0),mint,ww[k],rng,6,4,.0,.4,.9)
        p=J[a2]+V(0,.06,0); spore(M,p,V(q*.3,1,0),.20,.060,_one(M,a2),rng,cream,ink,mint,.8)
    for k in range(13):
        a=2*np.pi*k/13; p,n=on(s,(0,1.02,0),(np.sin(a),0,-np.cos(a)))
        leaf(M,p,norm(n*.55+V(0,-1,0)),n,.24,.065,wc,mag,cream,ink,flut=.3,droop=-.06)
    for k,a in enumerate(np.linspace(0,2*np.pi,14,endpoint=False)):
        M.crystal(V(np.sin(a)*.82,1.55+.07*np.cos(a*3),np.cos(a)*.48+.08),V(0,1,0),.085,.030,"head",mint,WHITE,.95,4)
    pts=face(M,s,skin,H,.078,mint,"calm",aim=(.46,-.08,-.88),lidc=ink)
    for p in pts: brow(M,skin,p,.078,ink,.20,H,1.25)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.55-1.2*x*x,-1))) for x in np.linspace(-.22,.22,8)],V(0,0,-1),.008,"head",ink,lift=.006)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ basaltide: shinglop stood up, its cobbles locked into a weir
def basaltide(b,s,J,M,rng):
    main,belly,acc=cols_of(b); stone=mix(main,hexc("#5a6072"),.45); st2=mix(stone,WHITE,.22); st3=mix(stone,hexc("#1c1420"),.35); soft=mix(belly,hexc("#f4d9b0"),.4); teal=acc; orange=hexc("#e06a3c"); moss=hexc("#86a83a")
    H=V(0,.95,-.18)
    s.ell(V(0,.40,0),V(.38,.25,.32),"root","body",.12); s.ell(V(0,.68,.02),V(.50,.34,.34),"chest","body",.12); s.ell(H,V(.27,.24,.23),"head","body",.07)
    for q,i in((-1,0),(1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; s.cone(J[u]+V(0,.06,0),J[l],.17,.14,u,"body",.07); s.cone(J[l],V(q*.36,.07,-.07),.14,.15,l,"body",.04)
        a,a2=f"arm{i}",f"arm{i}b"; s.cone(V(q*.44,.82,0),J[a],.16,.13,"chest" if False else a,"body",.09)
        s.cone(J[a],J[a2],.125,.135,a,"body",.04); s.cone(J[a2],V(q*1.14,.12,-.12),.135,.17,a2,"body",.04)
    def colour(v,n,m):
        c=cmap(m,soft); c=paint_on(c,smooth(.15,.04,v[:,1]),mix(soft,hexc("#8a5a40"),.6))
        for q in(-1,1): c=paint_on(c,smooth(.11,.05,np.linalg.norm(v-V(q*.19,.89,-.37),axis=1))*.7,mix(orange,WHITE,.2))
        return c
    m=bake(M,s,1700,.028,colour); skin=faces.Skin(s,m["v"],m["f"])
    wc=_one(M,"chest"); wh=_one(M,"head"); wr=_one(M,"root")
    def cob(c,d,R,col,w_,h=.55,lift=.18):
        p,n=on(s,c,d); lump(M,p+n*R*lift,V(R*1.08,R*h*.85,R),n,col,w_,rng,8,5,.17,.9)
        return p+n*R*(lift+h),n
    # back wall of cobbles, shoulders and brow
    for d,R,col in(((-.9,.25,.5),.24,st3),((.9,.25,.5),.24,stone),((-.35,.1,1),.23,stone),((.38,.15,1),.25,st2),((-.6,.75,.6),.23,st2),((.55,.8,.55),.22,st3),((0,.7,.8),.27,stone),((-.3,1,.15),.21,stone),((.35,1,.1),.22,st2),((0,-.35,1),.20,st3)):
        cob((0,.66,.02),d,R,col,wc)
    for d,R,col in(((-.75,-.2,.7),.19,stone),((.75,-.2,.7),.19,st3),((-.95,0,-.2),.16,st2),((.95,0,-.2),.16,stone),((0,-.1,1),.20,st2)): cob((0,.40,0),d,R,col,wr)
    for d,R,col in(((-.6,.85,-.45),.135,st3),((.6,.85,-.45),.13,stone),((0,1,-.40),.155,st2),((0,.9,.45),.17,st3),((-.95,.15,.3),.13,stone),((.95,.15,.3),.13,st3)): cob(H,d,R,col,wh,.55,.10)
    for q,i in((-1,0),(1,1)):
        a,a2=_one(M,f"arm{i}"),_one(M,f"arm{i}b")
        cob((q*.55,.82,0),(q*.3,1,.15),.27,stone,a,.65,.25)
        cob(tuple(J[f"arm{i}"]),(q,.45,0),.20,st3,a,.6,.2); cob(tuple((J[f"arm{i}"]+J[f"arm{i}b"])*.5),(q,.2,-.3),.16,st2,a)
        for u,R,col,d in((.28,.155,stone,(q*.1,1,-.2)),(.55,.165,st3,(q*.1,1,.25)),(.80,.15,st2,(q*.3,1,-.2))):
            cob(tuple(mix(J[f"arm{i}"],J[f"arm{i}b"],u)),d,R,col,a,.55,.12)
        for y,R,col,d in((.46,.19,stone,(q,.3,-.2)),(.27,.23,st3,(q,.1,-.45)),(.20,.20,st2,(q*.2,.3,1)),(.16,.19,stone,(-q*.3,.1,-1))):
            cob((q*(1.04+(.45-y)*.25),y,-.10),d,R,col,a2,.6,.12)
        cob((q*.35,.14,-.06),(q*.3,.5,-1),.17,st3,_one(M,f"leg{i}l"),.6,.2)
        # river crystals breaking out of the shoulders
        o=V(q*.60,1.08,.06)
        for dx,dy,dz,L in((.25,1,.1,.38),(.75,.8,.0,.27),(-.15,.9,.45,.24)):
            M.crystal(o,norm(V(q*dx,dy,dz)),L,L*.20,f"arm{i}",mix(teal,hexc("#105a60"),.5),mix(teal,WHITE,.35),.45,6)
    # the cairn it built as a youngster, still on its head
    y=s.surf(H,V(0,1,0))[1]+.085
    for R,h,col,x in((.15,.078,stone,0),(.11,.064,st2,.022),(.075,.056,orange,-.012),(.045,.040,st3,.01)):
        lump(M,V(x,y+h*.6,-.12),V(R,h,R*.92),norm(V(x*3,1,.05)),col,wh,rng); y+=h*1.35
    for d,c,w_ in(((-.55,.8,.1),(0,.66,.02),wc),((.6,.7,.3),(0,.66,.02),wc),((.2,.5,.9),(0,.66,.02),wc),((-.8,.5,-.3),(0,.4,0),wr)):
        p,n=on(s,c,d)
        for k in range(4):
            a=k*1.7+d[0]; t=norm(np.cross(n,V(np.cos(a),.3,np.sin(a))))
            leaf(M,p+n*.15,t+n*.2,n,.17,.062,w_,moss*.8,mix(moss,WHITE,.3),moss*.55,droop=.15)
    pts=face(M,s,skin,H,.080,hexc("#d2741f"),"gentle",aim=(.44,.02,-.90),lidc=hexc("#4a2c22"))
    for p in pts: brow(M,skin,p,.080,st3,.08,H,1.35)
    faces.stroke(M,skin,[s.surf(H,norm(V(x,-.42+1.1*x*x,-1))) for x in np.linspace(-.30,.30,9)],V(0,0,-1),.011,"head",INK,lift=.006)
    finish(M,s,low=.35,stroke=.4)

HAND=dict(dampling=dampling,slimarch=slimarch,morwarden=morwarden,basaltide=basaltide)
