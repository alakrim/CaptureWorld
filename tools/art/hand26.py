"""One idea each, readable from across a field: a lake king who drags a waterspout, a spider under a silk sail, a skater
in four lily-pad shoes, a king who carries the last drop of the sea, a ray that holds up a mirror."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, bake, _one, closed
from hand import INK, WHITE, cmap, paint_on, part, face, brow, chain, pipe, lump, sheet, finish, cols_of, tube
from hand2 import wmix, edge, wing
from hand3 import on, mouth

def jleg(s,u,l,hip,knee,foot,r0,r1,r3,names=("leg","knee","leg"),mid=.45):
    """a leg with a full thigh, a knee and a shin that tapers to the foot: never a tube"""
    hip,knee,foot=V(*hip),V(*knee),V(*foot); d=knee-hip
    s.cone(hip,hip+d*mid,r0*.8,r0*1.12,u,names[0],.04); s.cone(hip+d*mid,knee,r0*1.12,r1*.8,u,names[0],.025)
    s.ell(knee,V(r1,r1,r1)*1.05,l,names[1],.012); e=knee+(foot-knee)*.32
    s.cone(knee,e,r1*.72,r1*.98,l,names[2],.015); s.cone(e,foot,r1*.98,r3,l,names[2],.015)

def scallop(u,n,depth): return 1-depth*(1-abs(np.sin(u*np.pi*n)))

# ------------------------------------------------------------------ glassvane: the lake's king, dragging a waterspout behind him
def glassvane(b,s,J,M,rng):
    main,belly,acc=cols_of(b); ink=mix(main,hexc("#1f7488"),.45); dk=mix(main,hexc("#040c16"),.35); glass=mix(belly,WHITE,.15); pink=acc; foam=mix(belly,WHITE,.55)
    H=V(0,.78,-.62)
    s.ell(V(0,.70,-.24),V(.27,.27,.32),"chest","body",.10); s.ell(H,V(.31,.27,.25),"head","body",.06)
    tl=[V(0,.68,-.02),V(0,.66,.50),V(0,.56,1.03),V(0,.50,1.50),V(0,.62,1.88)]
    for i,(a,b_) in enumerate(zip(tl,tl[1:])): s.cone(a,b_,(.20,.155,.12,.085)[i],(.155,.12,.085,.06)[i],("tail1","tail2","tail3","tail4")[i],"tail",.03)
    for i in range(6):   # short strong legs folded under the chest
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(q*.04,0,0); kn=J[l]+V(q*.03,-.02,(i//2-1)*.07); ft=V(q*.26,.20,-.60+(i//2)*.23)
        jleg(s,u,l,hip,kn,ft,.078,.052,.022)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,ink); c=paint_on(c,smooth(.35,.85,n[:,1]),dk)
        c=paint_on(c,smooth(.05,-.35,n[:,1]),glass)
        c=paint_on(c,part(m,"tail")*smooth(.45,.75,np.sin(z*11.5)),glass); c=paint_on(c,part(m,"leg")*smooth(.40,.30,y),pink)
        return c
    m=bake(M,s,800,.02,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wc=_one(M,"chest")
    # four great wings held in an X: a heavy dark leading edge, a pale painted pane, a pink eye near the tip
    for q in(-1,1):
        for hind,(lead,trail,x1,yk) in enumerate((((-.40,-.60,-.66,-.56,-.30),(.02,.02,-.04,-.12,-.22),1.80,.42),((-.04,.02,.16,.34,.62),(.55,.64,.74,.82,.74),1.50,-.02))):
            ld=lambda u,l=lead:float(np.interp(u,(0,.25,.55,.8,1),l)); tr=lambda u,t=trail:float(np.interp(u,(0,.25,.55,.8,1),t))
            yy=lambda u,v,yk=yk,h=hind:.90-h*.12+yk*u-.10*v*(1-u)
            def col(u,v,x,z):
                if .66<u<.84 and .25<v<.75: return pink
                if u>.93 or v<.14: return dk
                return mix(ink,glass,.25) if v>.82 else mix(glass,ink,.10+.5*max(0,.3-u))
            g,W=wing(M,q,.10,x1,ld,tr,yy,col,mix(glass,ink,.2),dk,rows=(),nu=9,nv=6,scal=.03,teeth=4,thick=.05,flut=.18,glow=.10,at=(.0,.16,.36,.62))
            pts=[g[i,0] for i in range(9)]
            pipe(M,pts,[.058,.052,.040,.028,.012],lambda p,pts=pts,W=W:W[int(np.argmin([np.linalg.norm(p-a) for a in pts])),0],(dk,dk),4,line=1.0,rings=9)
            for k in(2,4): edge(M,g[:7,k],W[:7,k],.011,ink,.1)
    # the waterspout its tail pulls up: a twisted funnel of foam standing out of the lake
    w4=_one(M,"tail4"); base=V(0,0,2.22); n=12; rows=13
    water=mix(glass,hexc("#2fa8d8"),.65); P=[];N=[];C=[]
    def spine(t): return base+V(np.sin(t*4.6)*.11*t**.5,.02+t*1.50,-.14*np.sin(t*np.pi))
    def width(t): return float(np.interp(t,(0,.06,.18,.34,.55,.75,.90,1.0),(.36,.19,.08,.09,.13,.21,.30,.36)))
    for i in range(rows):
        t=i/(rows-1); r=width(t)
        for k in range(n):
            a=2*np.pi*k/n; tw=a+t*7.0; rr=r*(1+.17*np.sin(tw*3))
            o=V(np.cos(a),0,np.sin(a)); P.append(spine(t)+o*rr); N.append(norm(o+V(0,.25,0)))
            C.append(foam if np.sin(tw*3)>.30 or t<.05 or t>.96 else water if np.sin(tw*3)<-.25 else mix(water,glass,.6))
    F=[]
    for i in range(rows-1):
        for k in range(n): q_,r_=i*n+k,i*n+(k+1)%n; F+=[(q_,r_,q_+n),(r_,r_+n,q_+n)]
    for i in(0,rows-1):
        m_=len(P); P.append(np.mean(P[i*n:i*n+n],0)); N.append(V(0,1,0)); C.append(water)
        F+=[(m_,i*n+k,i*n+(k+1)%n) if i else (m_,i*n+(k+1)%n,i*n+k) for k in range(n)]
    M.keep=getattr(M,"keep",[])+[len(M.c)]
    closed(M,P,F,N,np.array(C),w4,.25,.12,.7)
    for k in range(6):
        a=k*2.4; r=.44+.08*(k%3); lump(M,base+V(np.cos(a)*r,.05+.05*(k%2),np.sin(a)*r*.8),V(.060,.085,.060),V(np.cos(a)*.6,1,np.sin(a)*.4),foam,w4,rng,5,3,.0,.4,.25)
    top=spine(1.0)
    pipe(M,[top+V(np.cos(a)*(.38+.04*np.sin(a*5)),.02+.04*np.sin(a*5),np.sin(a)*(.38+.04*np.sin(a*5))) for a in np.linspace(0,2*np.pi,25)],[.055]*25,lambda p:w4,(foam,foam),4,line=.6,rings=18)
    for k in range(6):     # water flung off the lip
        a=k*2.39996; r=.46+.08*(k%3); lump(M,top+V(np.cos(a)*r,.10+.09*(k%4),np.sin(a)*r),V(.045,.065,.045),V(np.cos(a),.8,np.sin(a)),foam if k%2 else water,w4,rng,5,3,.0,.4,.3)
    # the face, a crown of three pink horns and two whiskers
    for q in(-1,1):
        pipe(M,[H+V(q*.14,-.08,-.19),H+V(q*.36,-.13,-.30),H+V(q*.50,-.34,-.16),H+V(q*.55,-.46,.02)],[.040,.026,.016,.007],lambda p:wh,(glass,pink),5,line=.6,rings=12)
    for x,L,h in((0,.34,.25),(-.15,.24,.20),(.15,.24,.20)):
        M.crystal(H+V(x,h-.02,-.02),norm(V(x*2.0,1,-.15)),L,.060,"head",pink,glass,.2,5)
    pts=face(M,s,skin,H,.145,pink,"proud",aim=(.66,.18,-.73),lidc=dk)
    for p in pts: brow(M,skin,p,.145,glass,.26,H,1.14)
    mouth(M,skin,on(s,H+V(0,-.10,0),(0,-.25,-1)),.085,.030,"head",dk,hexc("#3a0a20"),pink)
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ vellaquin: a small round spinner carried by one great silk sail
def vellaquin(b,s,J,M,rng):
    main,belly,acc=cols_of(b); rust=mix(main,hexc("#e8561c"),.3); cream=mix(belly,WHITE,.15); cyan=acc; dk=hexc("#4a1c2a")
    H=V(0,.82,-.36)
    s.ell(V(0,.68,.18),V(.27,.25,.31),"root","body",.07); s.ell(V(0,.67,-.10),V(.19,.17,.18),"chest","body",.07)
    s.ell(H,V(.30,.27,.25),"head","body",.06)
    for i in range(8):   # legs dangling: thick thighs out to the knee, shins hanging down to two-toed feet
        q=-1 if i%2==0 else 1; k=i//2; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]+V(-q*.02,0,0)
        kn=V(q*(.56,.64,.64,.52)[k],.74+.03*k,(-.62,-.22,.22,.62)[k]); ft=V(q*(.66,.80,.80,.62)[k],.10+.03*(k%2),(-.70,-.24,.34,.76)[k])
        J[l][:]=kn; s.bones[l]=(kn,u)
        jleg(s,u,l,hip,kn,ft,.098,.070,.024)
        for d in(-1,1): s.cone(ft,ft+V(d*.05,-.07,-.06),.026,.008,l,"foot",.008)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,rust); leg=np.maximum(part(m,"leg"),part(m,"foot"))
        c=paint_on(c,(1-leg)*smooth(.0,-.45,n[:,1]*.8+n[:,2]*.6),cream)
        c=paint_on(c,(1-leg)*smooth(.55,.85,np.sin(z*19+np.abs(x)*9))*smooth(.02,.14,z)*smooth(.05,.45,n[:,1]),cream)
        c=paint_on(c,leg*smooth(.46,.34,y),cream); c=paint_on(c,part(m,"knee"),cream); c=paint_on(c,part(m,"foot"),dk)
        return c
    m=bake(M,s,2400,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest")
    # the sail: one billowing dome of silk, scalloped at the rim, in eight painted gores
    C=V(0,2.30,.20); nr,na=7,49
    def pt(t,a,off=0.):
        rim=scallop(a/(2*np.pi),8,.16*t**3); r=np.sin(t*1.62)*rim
        return C+V(np.sin(a)*1.12*r,(np.cos(t*1.62))*.64-.10+off+.10*t**4*(1-abs(np.sin(a*4))),np.cos(a)*.74*r+.16*(1-t))
    g=np.array([[pt(t,a) for a in np.linspace(0,2*np.pi,na)] for t in np.linspace(.0,1.0,nr)])
    def scol(t,a):
        gore=int(a/(2*np.pi)*8)%2
        if t>.86: return rust
        return mix(cream,cyan,.75) if gore and t>.14 else cream
    cols=np.array([[scol(t,a) for a in np.linspace(.01,2*np.pi-.01,na)] for t in np.linspace(0,1,nr)])
    W=np.array([[wmix(M,(("root",1-.45*(i/(nr-1))*abs(np.sin(a))),("wing0" if np.sin(a)<0 else "wing1",.45*(i/(nr-1))*abs(np.sin(a))))) for a in np.linspace(0,2*np.pi,na)] for i in range(nr)])
    fl=np.array([[.30*(i/(nr-1))**3 for a in range(na)] for i in range(nr)])
    sheet(M,g,cols,W,.035,glow=.12,flut=fl,line=1.0,under=cols*.80+cyan*.20)
    for k in range(8):   # seams, and four silk lines down to the body
        a=2*np.pi*k/8; pts=[pt(t,a,.02) for t in(0,.25,.5,.75,1.0)]
        pipe(M,pts,[.016,.016,.016,.014,.012],lambda p:wr,(rust,rust),4,line=.4,rings=10)
    for a in(np.pi*.25,np.pi*.75,np.pi*1.25,np.pi*1.75):
        end=pt(1.0,a); start=V(np.sign(end[0])*.10,.86,.14+np.sign(end[2]-.2)*.10)
        pipe(M,[start,(start+end)*.5+V(np.sign(end[0])*.03,-.03,0),end],[.014,.011,.014],lambda p:wr,(cream,cream),4,line=.3,rings=6)
    lump(M,V(0,2.85,.34),V(.09,.11,.09),V(0,1,0),cyan,wr,rng,10,7,.0,.9,.5)
    for q in(-1,1):
        p=[H+V(q*.10,.20,-.06),H+V(q*.26,.42,-.18),H+V(q*.42,.44,-.14)]
        pipe(M,p,[.030,.020,.014],lambda x:wh,(dk,rust),5,line=.5,rings=9); lump(M,p[-1],V(.058,.058,.058),V(0,1,0),cyan,wh,rng,9,6,.0,.8,.5)
        M.crystal(H+V(q*.07,-.19,-.17),norm(V(-q*.2,-.9,-.3)),.13,.038,"head",cream,dk,0,5)
    pts=face(M,s,skin,H,.135,cyan,"bright",aim=(.48,.14,-.86),lidc=dk)
    for p in pts: brow(M,skin,p,.135,cream,.12,H,1.16)
    mouth(M,skin,on(s,H+V(0,-.11,0),(0,-.2,-1)),.060,.024,"head",dk,hexc("#4a1010"),hexc("#ff9a70"))
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ teelo: it skates on the water in four lily-pad shoes
def teelo(b,s,J,M,rng):
    main,belly,acc=cols_of(b); orange=mix(main,hexc("#ff9418"),.3); cream=mix(belly,WHITE,.1); teal=acc; dk=hexc("#4a2430"); leaf_d=mix(teal,hexc("#0c4a44"),.45)
    H=V(0,.72,-.24)
    s.ell(V(0,.66,.16),V(.25,.25,.27),"root","body",.07); s.cone(V(0,.70,.22),V(0,1.02,.40),.17,.012,"root","body",.10)   # a water-drop of a back
    s.ell(V(0,.62,-.05),V(.19,.16,.17),"chest","body",.07); s.ell(H,V(.29,.25,.23),"head","body",.05)
    big={0:(-.70,-.55),1:(.70,-.55),6:(-.72,.62),7:(.72,.62)}
    for i in range(8):
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]
        if i in big:
            x,z=big[i]; kn=V(x*.68,.80,z*.72); ft=V(x,.10,z); J[l][:]=kn; s.bones[l]=(kn,u)
            jleg(s,u,l,hip,kn,ft,.092,.062,.034)
        else:      # the middle pairs are little arms, tucked up under the chin
            k=i//2-1; kn=V(q*(.30,.28)[k],.48,(-.20,.06)[k]); ft=V(q*(.16,.20)[k],.30,(-.38,-.14)[k]); J[l][:]=kn; s.bones[l]=(kn,u)
            jleg(s,u,l,hip,kn,ft,.052,.038,.026)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,orange); leg=part(m,"leg")
        c=paint_on(c,(1-leg)*smooth(.0,-.40,n[:,1]*.8+n[:,2]*.6),cream)
        d=np.sqrt(x*x+((z-.16)*1.0)**2); c=paint_on(c,(1-leg)*smooth(.55,.80,np.cos(d*38))*smooth(.30,.19,d)*smooth(.25,.6,n[:,1]),teal)   # ripple rings on its back
        c=paint_on(c,leg*smooth(.38,.26,y),cream); c=paint_on(c,part(m,"knee"),teal)
        return c
    m=bake(M,s,2400,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head"); wr=_one(M,"root")
    for i,(x,z) in big.items():   # broad notched lily pads, rim turned up, a ring of ripple under each
        w=_one(M,f"leg{i}l"); c=V(x,.045,z); a0=np.arctan2(x,z)+np.pi      # the notch faces the body
        T=(0,.45,.80,1.0); A=np.linspace(a0+.32,a0+2*np.pi-.32,17)
        g=np.array([[c+V(np.sin(a)*.27*t,.085*t**4-.006,np.cos(a)*.27*t) for a in A] for t in T])
        cols=np.array([[mix(teal,leaf_d,.45) if (k%4==0 and 0<t<1) else (mix(teal,cream,.75) if t==1.0 else mix(teal,WHITE,.12)) for k,a in enumerate(A)] for t in T])
        sheet(M,g,cols,np.tile(w,(len(T),len(A),1)),.038,glow=.3,line=.12,under=cols*.9)
        lump(M,c+V(0,.050,0),V(.055,.050,.055),V(0,1,0),cream,w,rng,8,5,.0,.7)
    for q in(-1,1):
        p=[H+V(q*.10,.18,-.04),H+V(q*.17,.40,-.10),H+V(q*.29,.48,-.02)]
        pipe(M,p,[.028,.018,.014],lambda x:wh,(dk,dk),5,line=.5,rings=9)
        lump(M,p[-1],V(.066,.066,.066),V(0,1,0),teal,wh,rng,9,6,.0,.8)
        lump(M,H+V(q*.19,-.08,-.15),V(.050,.030,.030),V(0,0,1),hexc("#ff7a5a"),wh,rng,8,5,.0,0.)
    pts=face(M,s,skin,H,.135,teal,"bright",aim=(.48,.16,-.86),lidc=dk)
    for p in pts: brow(M,skin,p,.135,dk,-.14,H,1.16)
    mouth(M,skin,on(s,H+V(0,-.10,0),(0,-.2,-1)),.065,.028,"head",dk,hexc("#6a1a20"),hexc("#ff9a80"))
    finish(M,s,low=.3,stroke=.3)

# ------------------------------------------------------------------ khazrun: the dry king who carries the last drop of the sea
def khazrun(b,s,J,M,rng):
    main,belly,acc=cols_of(b); sand=mix(main,hexc("#e8c890"),.28); wine=mix(belly,hexc("#8a1c30"),.2); bead=acc; dk=mix(wine,hexc("#160408"),.55); glass=mix(bead,WHITE,.5); gold=hexc("#f0b830")
    H=V(0,1.66,-.40)
    s.ell(V(0,1.06,.18),V(.40,.31,.45),"root","body",.10); s.cone(V(0,1.08,-.02),V(0,1.42,-.28),.31,.23,"chest","body",.10)
    s.cone(V(0,1.40,-.26),H,.19,.19,"neck","body",.07); s.ell(H,V(.31,.27,.26),"head","body",.06)
    for i in range(6):   # six legs: a heavy thigh to a high knee, a shin that runs out to a gold point
        q=-1 if i%2==0 else 1; u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]; K=J[l]; f=V(q*1.04,.05,(-.74,.02,.80)[i//2])
        jleg(s,u,l,hip,K,f,.145,.105,.030,mid=.40)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sand); leg=part(m,"leg")
        c=paint_on(c,(1-leg)*smooth(.05,.6,n[:,1]*.85+n[:,2]*.35)*smooth(-.20,-.02,z),wine)
        c=paint_on(c,(1-leg)*smooth(.80,.95,np.sin((z+np.abs(x)*.35)*24))*smooth(.2,.5,n[:,1])*smooth(-.02,.10,z),sand)
        c=paint_on(c,leg*smooth(.72,.50,y),glass); c=paint_on(c,leg*smooth(.20,.12,y),gold); c=paint_on(c,part(m,"knee"),wine)
        return c
    m=bake(M,s,2200,.020,colour); skin=faces.Skin(s,m["v"],m["f"])
    wr=_one(M,"root"); wc=_one(M,"chest"); wn=_one(M,"neck"); wh=_one(M,"head")
    # a king's cape: one wine-red mantle from the shoulders, its hem cut in points and painted with a sand border
    nu,nv=17,7
    def cape(i,k):
        a=(i/(nu-1)-.5)*3.6; t=k/(nv-1); pt=1-abs(((i*.5)%1)*2-1)
        r=.21+.43*t**.7+.05*(t>.99)*pt
        return V(np.sin(a)*r*1.15,1.54-.60*t**1.15+.05*np.cos(a)*(1-t)-.10*(k==nv-1)*pt,-.10+np.cos(a)*r*1.20+.06*t)
    g=np.array([[cape(i,k) for i in range(nu)] for k in range(nv)])
    cols=np.array([[sand if k==nv-2 else (wine if k<nv-2 else dk) for i in range(nu)] for k in range(nv)])
    W=np.array([[wmix(M,(("chest",1-k/(nv-1)),("root",k/(nv-1)))) for i in range(nu)] for k in range(nv)])
    sheet(M,g,cols,W,.045,line=1.0,under=cols*.7)
    # arms bent before him, each with a heavy claw of two pincers
    for i,q in enumerate((-1,1)):
        a,b_=_one(M,f"arm{i}"),_one(M,f"arm{i}b"); el=J[f"arm{i}b"]; h=V(q*.66,1.10,-.78)
        pipe(M,[V(q*.22,1.30,-.20),(V(q*.22,1.30,-.20)+el)*.5+V(0,.02,0),el],[.11,.14,.080],lambda p,a=a:a,(sand,sand),8,rings=9)
        pipe(M,[el,(el+h)*.5,h],[.076,.10,.12],lambda p,b_=b_:b_,(sand,wine),8,rings=8)
        lump(M,h,V(.17,.14,.19),V(0,1,0),wine,b_,rng,12,8,.02,1.0)
        for dy,L in((.09,.40),(-.08,.28)): M.crystal(h+V(0,dy*.7,-.13),norm(V(-q*.10,dy*1.3,-1)),L,.075,f"arm{i}b",wine,sand,0,5)
    # the crown: one low band with three tall points
    for x,L,y_ in((0,.34,.25),(-.17,.25,.20),(.17,.25,.20)):
        M.crystal(H+V(x,y_-.03,-.04),norm(V(x*1.5,1,-.1)),L,.070,"head",gold,mix(gold,WHITE,.55),.3,4)
    pipe(M,[H+V(np.sin(a)*.25,.18+.02*np.cos(a),-np.cos(a)*.20) for a in np.linspace(-2.2,2.2,7)],[.040]*7,lambda p:wh,(gold,gold),6,rings=16)
    # the tail: armour rings arching high, and in the curl of it the drop of the old sea
    TIP=V(.34,2.72,-.06); pts=[J["root"]+V(0,.04,.30),V(.44,1.34,.90),V(.92,1.98,.94),V(.98,2.62,.62),V(.68,2.90,.18),TIP]
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"]],["root","tail1","tail2","tail3","tail4"])
    J2=[V(0,1.04,.40),V(.60,1.55,.93),V(.98,2.28,.88),V(.80,2.80,.42)]
    for n,p in zip(("tail1","tail2","tail3","tail4"),J2): J[n][:]=p; s.bones[n]=(p,s.bones[n][1])
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"],J["tail4"]],["root","tail1","tail2","tail3","tail4"])
    import locks
    S=locks.Spine(pts)
    path=[S.at(u) for u in np.linspace(0,1,12)]
    pipe(M,path,[.19,.155,.12,.085,.055],wf,(sand,sand,mix(sand,glass,.6)),9,line=1.0,rings=26)
    for k,u0 in enumerate((.04,.20,.36,.52,.68)):   # five plates, each lapping the next, ending in two back-swept points
        u1=u0+.21; r=float(np.interp(u0,(0,.5,1),(.20,.13,.07)))
        nu_,nv_=9,4; g_=np.zeros((nu_,nv_,3))
        for i,a in enumerate(np.linspace(-2.1,2.1,nu_)):
            for j,v in enumerate(np.linspace(0,1,nv_)):
                u=u0+(u1-u0)*v*(1+.28*(abs(i-4)==3)*v); t=S.tan(u); side=norm(np.cross(t,V(1,0,0))); side=side if np.dot(side,S.at(u)-V(0,1.7,.1))>0 else -side
                rr=r*(1.12+.38*v)+(.09*v**3 if abs(i-4)==3 else 0)
                g_[i,j]=S.at(u)+(side*np.cos(a)+V(1,0,0)*np.sin(a))*rr
        col_=np.array([[(dk,wine,wine,glass if abs(i-4)!=3 else gold)[j] for j in range(nv_)] for i in range(nu_)])
        W_=np.array([[wf(S.at(u0+(u1-u0)*v)) for v in np.linspace(0,1,nv_)] for i in range(nu_)])
        sheet(M,g_,col_,W_,.035,line=1.0,under=col_*.75)
    B=V(.34,2.32,-.18); w=wf(TIP)
    # a great teardrop, point up, hung from the tip of the tail
    prof=((0,0),(.19,.035),(.27,.14),(.25,.25),(.17,.36),(.08,.46),(.012,.56)); n=16; P=[];N=[];Cc=[]
    for i,(r,h) in enumerate(prof):
        for k in range(n):
            a=2*np.pi*k/n; o=V(np.sin(a),0,np.cos(a)); P.append(B+V(0,h-.22,0)+o*r*1.12); N.append(norm(o+V(0,(i-2.5)*.35,0))); Cc.append(mix(mix(bead,hexc("#0a6a9a"),.55),glass,min(1,h/.45)))
    F=[]
    for i in range(len(prof)-1):
        for k in range(n): q_,r_=i*n+k,i*n+(k+1)%n; F+=[(q_,r_,q_+n),(r_,r_+n,q_+n)]
    M.keep=getattr(M,"keep",[])+[len(M.c)]
    closed(M,P,F,N,np.array(Cc),w,.55,0.,1.0)
    top=B+V(0,.34,0)
    for d in(0,2.1,4.2):   # three gold claws of the tail's tip hold the drop
        o=V(np.sin(d),0,np.cos(d)); pipe(M,[TIP,top+o*.08+V(0,.05,0),top+o*.17+V(0,-.11,0),top+o*.20+V(0,-.22,0)],[.050,.036,.024,.008],lambda p:w,(gold,gold),5,line=.8,rings=9)
    lump(M,B+V(-.13,.02,-.24),V(.045,.085,.03),V(.3,1,0),WHITE,w,rng,8,6,.0,0.,.9)
    lump(M,B+V(-.19,-.11,-.20),V(.026,.026,.02),V(0,1,0),WHITE,w,rng,6,4,.0,0.,.9)
    pts_=face(M,s,skin,H,.130,bead,"proud",aim=(.52,.02,-.85),lidc=dk)
    for p in pts_: brow(M,skin,p,.130,wine,.30,H,1.16)
    for q in(-1,1):   # two long moustaches of a king
        pipe(M,[s.surf(H,norm(V(q*.22,-.45,-1))),H+V(q*.20,-.20,-.27),H+V(q*.31,-.36,-.19),H+V(q*.40,-.35,-.10)],[.048,.036,.022,.006],lambda p:wh,(wine,sand),6,line=.8,rings=12)
    mouth(M,skin,on(s,H+V(0,-.11,0),(0,-.25,-1)),.070,.020,"head",dk,hexc("#4a1010"),hexc("#ff9a70"))
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ veyla: a silt ray that holds up a mirror of calm water
def veyla(b,s,J,M,rng):
    main,belly,acc=cols_of(b); silt=mix(main,hexc("#d9a45c"),.5); deep=mix(silt,hexc("#5a3560"),.55); vio=mix(acc,hexc("#9b4dff"),.3); cream=mix(belly,WHITE,.2)
    H=V(0,.74,-.46)
    s.ell(V(0,.44,.02),V(.42,.17,.50),"root","body",.14); s.ell(V(0,.47,-.24),V(.36,.19,.28),"chest","body",.12)
    s.cone(V(0,.46,-.28),H+V(0,-.04,.02),.24,.20,"neck","body",.11); s.ell(H,V(.40,.27,.23),"head","body",.08)
    s.cone(J["tail1"]+V(0,0,-.1),V(0,.47,.70),.13,.06,"tail1","body",.10)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,silt)
        c=paint_on(c,smooth(.3,.9,n[:,1])*smooth(-.10,.25,z),deep)
        c=paint_on(c,smooth(.05,-.45,n[:,2]*.8+n[:,1]*.6)*smooth(.26,.16,np.abs(x))*smooth(.84,.70,y),cream)
        return c
    m=bake(M,s,2000,.022,colour); skin=faces.Skin(s,m["v"],m["f"]); wh=_one(M,"head")
    # wings that curl up at the ends into a great open bowl: thick front edge, rings of calm water painted on them
    nu,nv=13,9
    for q in(-1,1):
        g=np.zeros((nu,nv,3)); C=np.zeros((nu,nv,3)); Cu=np.zeros((nu,nv,3)); W=np.zeros((nu,nv,len(M.names))); th=np.zeros((nu,nv)); fl=np.zeros((nu,nv))
        for i,u in enumerate(np.linspace(0,1,nu)):
            x=.22+1.24*u-.12*smooth(.78,1,u); y=.46+.46*u**2.2
            lead=np.interp(u,(0,.3,.62,.86,1),(-.42,-.48,-.32,-.04,.20)); trail=np.interp(u,(0,.25,.5,.75,.92,1),(.66,.66,.54,.44,.34,.26))
            for k,v in enumerate(np.linspace(0,1,nv)):
                z=lead+(trail-lead)*v+.08*abs(np.sin(u*np.pi*4))*smooth(.6,1,v)*(1-u*.5)
                g[i,k]=(q*x,y-.04*v*v+.30*(.55-v)*smooth(.05,.5,u),z); band=k>=nv-2 or k==4
                base=vio if band else mix(silt,deep,smooth(.6,1.0,u))
                C[i,k]=mix(base,cream,.55) if k==3 or k==5 else base; Cu[i,k]=C[i,k] if band else mix(cream,silt,.25)
                th[i,k]=.16*(1-u)**1.4*np.sin(np.pi*np.clip(v*.9+.05,0,1))+.02; fl[i,k]=.45*smooth(.7,1,v)*smooth(.2,1,u)
                a=smooth(.04,.30,u); bb=smooth(.44,.70,u)
                W[i,k]=wmix(M,(("chest",1-a),(f"wing{0 if q<0 else 1}",a*(1-bb)),(f"wing{0 if q<0 else 1}b",a*bb)))
        sheet(M,g,C,W,th,flut=fl,line=1.0,under=Cu)
        pts=[g[i,0] for i in range(nu)]
        pipe(M,pts,[.085,.070,.052,.034,.014],lambda p,pts=pts,W=W:W[int(np.argmin([np.linalg.norm(p-a) for a in pts])),0],(silt,deep),7,line=1.0,rings=18)
    # the brow gem, held high on its stalk: a round pane of still water in a violet rim
    G=H+V(0,.43,-.02)
    # the veil: a scalloped hood of the same calm-water rings, standing wide around her face
    mu,mv=25,5; hg=np.zeros((mu,mv,3)); hc=np.zeros((mu,mv,3))
    for i,u in enumerate(np.linspace(-1,1,mu)):
        a=u*2.15; sc=1-.07*abs(np.sin(u*np.pi*6))
        for k,v in enumerate(np.linspace(0,1,mv)):
            rx=.33+.40*v*sc; ry=.23+(.40-.10*abs(u))*v*sc
            hg[i,k]=H+V(np.sin(a)*rx,np.cos(a)*ry-.03,.06+.26*v-.09*v*v+.05*v*np.sin(u*np.pi*6))
            hc[i,k]=(deep,vio,mix(cream,vio,.15),vio,mix(cream,WHITE,.4))[k]
    M.keep=getattr(M,"keep",[])+[len(M.c)]; sheet(M,hg,hc,np.tile(wh,(mu,mv,1)),.030,flut=np.array([[.0,.0,.06,.12,.18]]*mu),line=1.0,under=hc*.8)
    pipe(M,[H+V(0,.20,.02),H+V(0,.27,.04),G+V(0,-.15,.05)],[.085,.045,.040],lambda p:wh,(silt,vio),7,rings=9)
    rad=((0,0),(.09,0),(.14,0),(.17,0)); n=20
    for sg in(-1,1):
        P=[G+V(np.cos(a)*r,np.sin(a)*r,sg*(.060*(1-(r/.19)**2)+.012)) for r,_ in rad for a in np.linspace(0,2*np.pi,n,endpoint=False)]
        N=[norm(V(np.cos(a)*r*2,np.sin(a)*r*2,sg)) for r,_ in rad for a in np.linspace(0,2*np.pi,n,endpoint=False)]
        cc=(mix(cream,WHITE,.6),mix(vio,WHITE,.65),mix(vio,hexc("#3ac8e8"),.6),vio)
        Cc=[cc[i] for i in range(4) for a in range(n)]
        F=[]
        for i in range(3):
            for k in range(n): q_,r_=i*n+k,i*n+(k+1)%n; F+=[(q_,r_,q_+n),(r_,r_+n,q_+n)]
        P=np.array(P); N=np.array(N); M.keep=getattr(M,"keep",[])+[len(M.c)]
        M.add(P,M._orient(P,np.array(F),N),N,np.array(Cc),np.tile((.75,0),(len(P),1)),w=np.tile(wh,(len(P),1)),line=0.)
    pipe(M,[G+V(np.cos(a)*.18,np.sin(a)*.18,0) for a in np.linspace(0,2*np.pi,13)],[.040]*13,lambda p:wh,(vio,vio),7,rings=28)
    for a in(.5,1.57,2.64): M.crystal(G+V(np.cos(a)*.20,np.sin(a)*.20,0),V(np.cos(a),np.sin(a),0),.11,.034,"head",vio,cream,.5,4)
    jt=[J["tail1"],J["tail2"],J["tail3"],V(0,.60,2.0)]; wf=chain(M,jt,["tail1","tail2","tail3"])
    pipe(M,[V(0,.47,.66),J["tail2"],J["tail3"],(0,.62,1.90),(0,.86,2.20)],[.066,.046,.032,.022,.014],wf,(silt,deep,vio),6,rings=16)
    M.crystal(V(0,.86,2.20),V(0,.65,1),.24,.065,"tail3",vio,mix(vio,WHITE,.6),.8,4)
    for q in(-1,1):   # soft barbels that stir the silt
        pipe(M,[H+V(q*.20,-.10,-.14),H+V(q*.34,-.24,-.22),H+V(q*.34,-.40,-.16),H+V(q*.25,-.44,-.10)],[.045,.032,.020,.008],lambda p:wh,(silt,vio),6,line=.7,rings=12)
    pts=face(M,s,skin,H,.120,vio,"calm",aim=(.56,.10,-.82),lidc=deep*.7)
    mouth(M,skin,on(s,H+V(0,-.10,0),(0,-.25,-1)),.095,.022,"head",deep*.45,hexc("#4a1030"),hexc("#ff9a9a"))
    finish(M,s,low=.3,stroke=.3)

HAND=dict(glassvane=glassvane,vellaquin=vellaquin,teelo=teelo,khazrun=khazrun,veyla=veyla)
