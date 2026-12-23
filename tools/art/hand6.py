"""Hand-rebuilt beasts, third batch: the two crab lines (clay plasterers and bell carriers)."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import eyes, faces
from hero import leaf, shape, bake, _one
from hand import INK, WHITE, cmap, paint_on, part, face, brow, pipe, lump, sheet, finish, cols_of
from hand2 import wmix, edge
from hand3 import on, mouth
from hand5 import limb, circle

def crab(M,s,J,b,rng,pal,T,body,footx,claw,by=None,stalk=(.20,.88,-.45),eye=.13,tris=1800,extra=None):
    """the shared crab: a low broad body, six jointed legs that end in points, two heavy pincers and eyes on stalks"""
    shell,under,accent,dk=pal; ry=J["root"][1] if by is None else by
    s.ell(V(0,ry,.02),V(*body),"root","body",.06); s.ell(V(0,ry-.02,-.14),V(body[0]*.70,body[1]*.85,body[2]*.62),"chest","body",.05)
    feet=[]
    for i in range(6):
        q=-1 if i%2==0 else 1; z=(-.38,.10,.55)[i//2]*footx/1.0
        feet.append(limb(s,J,i,(q*footx*(1.0 if i//2!=1 else 1.08),.04,z),.080*T))
    tips=[]
    for q,i in((-1,0),(1,1)):
        a,a2=f"arm{i}",f"arm{i}b"; sh=J[a]; el=J[a2]; R=claw
        s.cone(sh,el,.085*T,.10*T,a,"leg",.03); s.ell(el,V(.10,.10,.10)*T,a2,"knee",.02)
        c=el+V(q*.02,.03,-.17)*R; s.cone(el,c,.095*T,.12*R,a2,"claw",.03); s.ell(c,V(.155,.13,.175)*R,a2,"claw",.03)
        s.cone(c+V(-q*.05,.04,-.09)*R,c+V(-q*.11,.07,-.36)*R,.085*R,.018*R,a2,"claw",.02)
        s.cone(c+V(-q*.06,-.07,-.06)*R,c+V(-q*.13,-.06,-.30)*R,.060*R,.012*R,a2,"claw",.012); tips.append(c)
    def colour(v,n,m):
        y=v[:,1]; c=cmap(m,shell); cl=part(m,"claw")
        c=paint_on(c,(1-part(m,"leg"))*(1-cl)*smooth(.0,-.35,n[:,1]*.8+n[:,2]*.7),under)
        c=paint_on(c,part(m,"knee"),accent); c=paint_on(c,part(m,"leg")*smooth(.20,.08,y),accent)
        c=paint_on(c,cl*smooth(.1,-.3,n[:,1]),under)
        for q,cc in zip((-1,1),tips): c=paint_on(c,cl*smooth(.12,.22,np.hypot((v[:,0]-cc[0])*.6,v[:,2]-cc[2]))*smooth(cc[2]-.04,cc[2]-.14,v[:,2]),accent)
        if extra is not None: c=extra(c,v,n,m)
        return c
    m=bake(M,s,tris,.018*max(1,T*.8),colour); skin=faces.Skin(s,m["v"],m["f"])
    wh=_one(M,"head")
    return m,skin,feet,tips

def stalk_eyes(M,s,J,rng,H,x,eye,col,dk,iris,lid,browc,tilt,T):
    """two thick stalks that carry big eyes, clear of the shell"""
    pts=[]; wh=_one(M,"head")
    for q in(-1,1):
        base=V(q*x*.55,H[1]-.34,H[2]+.14); top=V(q*x,H[1],H[2])
        pipe(M,[base,mix(base,top,.55)+V(q*.02,.02,-.03),top],[.060*T,.046*T,.052*T],lambda p:wh,(col,col),7,line=.9,rings=9)
        c=top+V(0,eye*.45,0); lump(M,c,V(eye,eye,eye*.9),V(0,1,0),col,wh,rng,13,9,.0,.9)
        n=norm(V(q*.30,.05,-1)); up=norm(V(0,1,0)-n*n[1]); xx=np.cross(up,n)
        if eyes.now():      # the ball itself is the eye: an iris over most of it, and a hood of skin
            import types
            ball=types.SimpleNamespace(cast=lambda p,nn,reach,c=c: c+norm(np.asarray(p)-c+nn*eye*.55)*eye)
            eyes.draw(M,ball,c+n*eye,n,eye*.92,iris,"eyes","calm" if tilt<.2 else "fierce",V(0,c[1],c[2])); pts.append(c+n*eye*.8); continue
        def disc(r,colr,off,dx=0.,dy=0.,sq=1.0,n=n,xx=xx,up=up,c=c):
            A=np.linspace(0,2*np.pi,13,endpoint=False); rings_=(1.0,.6,.0)
            P=[]; 
            for t in(1.0,.62):
                for a in A:
                    lx,ly=dx+np.cos(a)*r*t,dy+np.sin(a)*r*t*sq; z=np.sqrt(max(0,1-((lx/eye)**2+(ly/eye)**2)*.86))*eye*.9
                    P.append(c+xx*lx+up*ly+n*(z+off))
            z=np.sqrt(max(0,1-((dx/eye)**2+(dy/eye)**2)*.86))*eye*.9; P.append(c+xx*dx+up*dy+n*(z+off+.002))
            F=[]
            for k in range(13):
                k2=(k+1)%13; F+=[(k,k2,13+k),(k2,13+k2,13+k),(13+k,13+k2,26)]
            from hero import add
            add(M,P,F,np.tile(n,(len(P),1)),np.tile(colr,(len(P),1)),_one(M,"eyes"),0.,0.,0.)
        disc(eye*.86,V(.97,.96,.95),.004); disc(eye*.58,iris,.009,-q*eye*.06,-eye*.04); disc(eye*.34,INK,.013,-q*eye*.06,-eye*.04)
        disc(eye*.15,WHITE,.018,q*eye*.12,eye*.18)
        lidp=[c+xx*np.sin(a)*eye*.93+up*(np.cos(a)*eye*.93)+n*eye*.55 for a in np.linspace(-1.25,1.25,7)]
        pipe(M,lidp,[eye*.07,eye*.13,eye*.15,eye*.16,eye*.15,eye*.13,eye*.07],lambda p:_one(M,"eyes"),(lid,lid),5,line=.5,rings=11)
        bl=[c+up*(eye*(1.18+tilt*t*q*np.sign(xx[0]) ))+xx*t*eye*.75+n*eye*.50 for t in np.linspace(-1,1,5)]
        pipe(M,bl,[eye*.05,eye*.11,eye*.12,eye*.11,eye*.05],lambda p:wh,(browc,browc),5,line=.5,rings=8)
        pts.append(c+n*eye*.8)
    s.bones["eyes"]=(np.mean(pts,0),"head")

def grin(M,skin,s,c,w,col,dk):
    faces.stroke(M,skin,[s.surf(V(*c),norm(V(x,-.04+w*x*x,-1))) for x in np.linspace(-.42,.42,9)],V(0,0,-1),.013,"head",dk,lift=.008)

def legmud(M,J,rng,col,T):
    """caked plates of clay on the upper legs"""
    for i in range(6):
        a,k=J[f"leg{i}u"],J[f"leg{i}l"]; d=norm(k-a)
        lump(M,mix(a,k,.62)+V(0,.075*T,0),V(.09*T,.055*T,.13*T),norm(V(-d[1]*np.sign(d[0]),abs(d[0]),0)),col,_one(M,f"leg{i}u"),rng,8,5,.14,.8)

# ------------------------------------------------------------------ mudpin and quagclaw: fen clay dried into armour
def mudpin(b,s,J,M,rng):
    main,belly,acc=cols_of(b); clay=mix(main,hexc("#e0703a"),.25); under=belly; plum=acc; dk=mix(plum,hexc("#1c0818"),.5); dried=mix(clay,hexc("#e8c494"),.55); moss=hexc("#86a83a")
    H=V(0,.88,-.42)
    m,skin,feet,tips=crab(M,s,J,b,rng,(clay,under,plum,dk),1.0,(.40,.25,.32),.95,1.05)
    wr=_one(M,"root"); wc=_one(M,"chest")
    # one big pot-lid of dried clay, cracked into plates
    C=V(0,.48,.06); lump(M,C,V(.44,.30,.38),V(0,1,.12),mix(clay,dk,.35),wr,rng,16,9,.05,1.0)
    for az,el,r in((0,1.45,.19),(0,.65,.16),(1.25,.72,.16),(-1.25,.72,.16),(2.45,.55,.15),(-2.45,.55,.15),(.65,.2,.11),(-.65,.2,.11),(1.9,.18,.12),(-1.9,.18,.12),(3.14,.2,.12)):
        d=V(np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)); p=C+d*V(.44,.30,.38); nn=norm(d/V(.44,.30,.38))
        lump(M,p+nn*.005,V(r,r*.30,r*.92),nn,dried,wr,rng,7,4,.14,.9)
    for x,z,L in((-.16,.02,.34),(.18,.16,.28),(.02,.28,.22)):   # sprigs stuck in the plaster
        o=C+V(x,.28,z)
        for k in range(3):
            d=norm(V(np.cos(k*2.1)*.5,1,np.sin(k*2.1)*.5)); leaf(M,o,d,V(0,0,-1),L,.055,wr,moss*.75,mix(moss,WHITE,.35),moss*.5,flut=.4,droop=.12)
    legmud(M,J,rng,dried,1.0)
    for q,c,i in((-1,tips[0],0),(1,tips[1],1)): lump(M,c+V(q*.02,.11,0),V(.13,.07,.15),V(0,1,0),dried,_one(M,f"arm{i}b"),rng,9,5,.14,.9)
    stalk_eyes(M,s,J,rng,H,.19,.135,clay,dk,plum,dk,dk,-.10,1.0)
    for q in(-1,1):
        o=V(q*.09,.55,-.34); pipe(M,[o,o+V(q*.13,.14,-.20),o+V(q*.30,.14,-.27)],[.018,.012,.008],lambda p:_one(M,"head"),(dk,plum),5,line=.5,rings=9)
        for k in range(1): lump(M,o+V(q*.31,.14,-.27),V(.036,.036,.036),V(0,1,0),plum,_one(M,"head"),rng,7,5,.0,.7)
        circle(M,skin,s,(0,.37,-.14),(q*.62,-.10,-.78),.052,mix(plum,under,.45),"head",.008)
    grin(M,skin,s,(0,.36,-.14),.9,dk,dk)
    finish(M,s,low=.3,stroke=.35)

def quagclaw(b,s,J,M,rng):
    main,belly,acc=cols_of(b); slate=mix(main,hexc("#2a6a70"),.3); under=belly; rose=acc; dk=mix(slate,hexc("#081418"),.6); clay=hexc("#c26a3d"); dried=mix(clay,hexc("#e8c494"),.5)
    H=V(0,1.04,-.55)
    m,skin,feet,tips=crab(M,s,J,b,rng,(slate,under,rose,dk),1.15,(.47,.24,.45),1.20,1.45,tris=1900)
    wr=_one(M,"root"); wc=_one(M,"chest")
    # a long low shield of crust plates with a saw of spikes, and a boot it kept
    for z,w,h,y,col in((-.14,.50,.19,.76,slate),(.14,.55,.22,.79,mix(slate,dk,.3)),(.44,.45,.19,.75,slate)):
        lump(M,V(0,y,z),V(w,h,.22),V(0,1,.22),col,wr,rng,13,7,.07,1.0)
        pipe(M,[V(np.sin(a)*w*.98,y-.03+np.cos(a)*h*.25,z-.17-.02*np.cos(a)) for a in np.linspace(-1.55,1.55,9)],[.030]*9,lambda p:wr,(dried,dried),5,line=.7,rings=14)
    for x,y,z,L,dx in((0,.95,-.10,.34,0),(0,1.00,.18,.42,0),(0,.92,.46,.34,0),(-.28,.90,.06,.28,-.55),(.28,.90,.06,.28,.55),(-.26,.86,.36,.24,-.6),(.26,.86,.36,.24,.6)):
        M.crystal(V(x,y-.07,z),norm(V(dx,1,.55)),L,L*.20,"root",rose,mix(under,WHITE,.3),0,5)
    bt=V(.26,1.14,.34); boot=hexc("#8a4a28")
    pipe(M,[bt+V(0,.20,.01),bt,bt+V(0,-.04,-.14)],[.060,.070,.052],lambda p:wr,(boot,boot*.8),7,line=1.0,rings=10)
    pipe(M,[bt+V(.075*np.cos(t),.20,.075*np.sin(t)) for t in np.linspace(0,2*np.pi,11)],[.020]*11,lambda p:wr,(dried,dried),5,line=.6,rings=16)
    legmud(M,J,rng,mix(slate,dried,.35),1.25)
    for q,c,i in((-1,tips[0],0),(1,tips[1],1)):
        w_=_one(M,f"arm{i}b")
        for k,(dx,dz) in enumerate(((0,.06),(.06,-.07),(-.05,-.18))): M.crystal(c+V(q*dx,.15,dz),norm(V(q*dx*3,1,.25)),.17-.02*k,.040,f"arm{i}b",rose,under,0,5)
    stalk_eyes(M,s,J,rng,H,.24,.130,slate,dk,rose,dk,dried,.30,1.15)
    for q in(-1,1):
        pipe(M,[(q*.13,.55,-.45),(q*.20,.42,-.62),(q*.16,.50,-.74)],[.060,.040,.008],lambda p:_one(M,"head"),(under,mix(under,WHITE,.5)),6,line=.9,rings=9)
        o=V(q*.10,.82,-.34); pipe(M,[o,o+V(q*.30,.30,-.20),o+V(q*.62,.30,-.08)],[.020,.013,.008],lambda p:_one(M,"head"),(dk,rose),5,line=.5,rings=12)
    faces.stroke(M,skin,[s.surf(V(0,.60,-.16),norm(V(x,-.10-.5*x*x,-1))) for x in np.linspace(-.45,.45,9)],V(0,0,-1),.018,"head",dk,lift=.01)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ cobblet, clangour, campanox: cups, then a bell, then a belfry
def cup(M,o,ax,r,h,col,rim,w,rng,handle=True):
    ax=norm(ax); a=norm(np.cross(ax,V(0,0,1) if abs(ax[2])<.9 else V(1,0,0))); bb=np.cross(ax,a)
    pipe(M,[o,o+ax*h*.5,o+ax*h],[r*.72,r*.92,r*1.05],lambda p:w,(col,mix(col,WHITE,.2)),9,line=1.0,rings=6)
    top=o+ax*h
    pipe(M,[top+(a*np.cos(t)+bb*np.sin(t))*r*1.05 for t in np.linspace(0,2*np.pi,11)],[r*.16]*11,lambda p:w,(rim,rim),4,line=.6,rings=16)
    if handle: pipe(M,[o+ax*h*.8+a*r*.95,o+ax*h*.62+a*r*1.65,o+ax*h*.3+a*r*.85],[r*.15,r*.15,r*.15],lambda p:w,(rim,rim),5,line=.7,rings=8)

def bell(M,o,h,r,col,rim,dk,w,rng,clapper=True):
    """a flared bell standing on the shell, rim down"""
    T=np.array((0,.10,.28,.55,.80,.93,1.0)); R=np.array((1.16,1.0,.80,.70,.62,.42,.08))
    A=np.linspace(0,2*np.pi,15)
    g=np.array([[o+V(np.sin(a)*r*rr,h*t,np.cos(a)*r*rr) for a in A] for t,rr in zip(T,R)])
    C=np.array([[mix(mix(col,WHITE,.35),col,min(1,abs(a-4.2)/1.4)) if t>.1 else rim for a in A] for t in T])
    sheet(M,g,C,np.tile(w,(len(T),15,1)),.03,line=1.0,under=np.tile(dk,(len(T),15,1)))
    for t,rr,th,cc in((.015,1.165,.030,rim),(.30,.81,.016,rim),(.80,.64,.013,rim)):
        pipe(M,[o+V(np.sin(a)*r*rr,h*t,np.cos(a)*r*rr) for a in A],[r*th*2.4]*15,lambda p:w,(cc,cc),4,line=.6,rings=17)
    pipe(M,[o+V(np.sin(a)*r*.22,h*1.0+np.cos(a)*r*.22,0) for a in np.linspace(-2.1,2.1,9)],[r*.09]*9,lambda p:w,(rim,rim),5,line=.8,rings=12)

def cobblet(b,s,J,M,rng):
    main,belly,acc=cols_of(b); gold=mix(main,hexc("#ffb81a"),.3); under=belly; blue=acc; dk=mix(blue,hexc("#0a0c20"),.55); china=mix(under,WHITE,.6)
    H=V(0,1.00,-.50)
    m,skin,feet,tips=crab(M,s,J,b,rng,(gold,under,blue,dk),.85,(.31,.23,.27),.72,.95,tris=1800)
    wr=_one(M,"root")
    lump(M,V(0,.48,.08),V(.33,.24,.30),V(0,1,.15),gold,wr,rng,16,9,.03,1.0)
    # a stack of lost cups worn as a hat, a thimble beside it
    cup(M,V(.02,.66,.10),V(.05,1,.10),.16,.19,china,blue,wr,rng)
    cup(M,V(.035,.85,.12),V(.16,1,.12),.105,.13,blue,china,wr,rng)
    cup(M,V(.06,.97,.135),V(.28,1,.14),.065,.085,china,blue,wr,rng,False)
    cup(M,V(-.23,.60,.12),V(-.6,1,.1),.072,.12,mix(gold,hexc("#9aa8c0"),.75),china,wr,rng,False)
    for x,z in((.20,-.04),(-.10,-.14),(.22,.22),(-.16,.28)):
        p,n=on(s,(0,.42,.04),(x*3,.8,z*3)); lump(M,V(x,.69-abs(x)*.25,z+.08),V(.04,.018,.04),n,china,wr,rng,8,4,.0,0.)
    for q,c,i in((-1,tips[0],0),(1,tips[1],1)):
        if q>0: cup(M,c+V(.02,.09,-.02),V(.2,1,-.1),.085,.11,china,blue,_one(M,f"arm{i}b"),rng,False)
    stalk_eyes(M,s,J,rng,H,.17,.138,gold,dk,blue,dk,dk,-.14,.9)
    for q in(-1,1): circle(M,skin,s,(0,.37,-.14),(q*.62,-.06,-.78),.044,hexc("#f08a5a"),"head",.008)
    grin(M,skin,s,(0,.37,-.14),1.0,dk,dk)
    finish(M,s,low=.3,stroke=.35)

def clangour(b,s,J,M,rng):
    main,belly,acc=cols_of(b); green=mix(main,hexc("#2f9a72"),.3); under=belly; bronze=acc; dk=mix(green,hexc("#08180f"),.6); gilt=mix(bronze,hexc("#ffd872"),.55); moss=hexc("#9ab83a")
    H=V(0,1.02,-.50)
    m,skin,feet,tips=crab(M,s,J,b,rng,(green,under,bronze,dk),1.15,(.43,.24,.36),1.05,1.25,tris=1900)
    wr=_one(M,"root")
    lump(M,V(0,.68,.08),V(.45,.24,.40),V(0,1,.12),green,wr,rng,17,9,.05,1.0)
    pipe(M,[V(np.sin(a)*.44,.69,.08+np.cos(a)*.39) for a in np.linspace(0,2*np.pi,19)],[.036]*19,lambda p:wr,(gilt,gilt),5,line=.7,rings=30)
    bell(M,V(0,.78,.12),.58,.27,bronze,gilt,dk,wr,rng)
    for x,z,r in((.30,-.06,.09),(-.32,.10,.11),(.22,.36,.08),(-.18,.38,.07)):
        lump(M,V(x,.82,z),V(r,r*.45,r),V(x,1,0),moss,wr,rng,9,5,.22,.7)
    for q,c,i in((-1,tips[0],0),(1,tips[1],1)):
        w_=_one(M,f"arm{i}b")
        if q>0:   # one claw is a knocker
            lump(M,c+V(.03,.15,-.06),V(.095,.095,.095),V(0,1,0),gilt,w_,rng,10,7,.0,.9)
        for k in(-1,1): pipe(M,[c+V(k*.11,.02,.10),c+V(k*.12,.04,-.04),c+V(k*.09,.03,-.14)],[.020,.024,.012],lambda p,w_=w_:w_,(gilt,gilt),4,line=.5,rings=7)
    stalk_eyes(M,s,J,rng,H,.21,.130,green,dk,bronze,dk,gilt,.12,1.1)
    for q in(-1,1):
        pipe(M,[(q*.12,.54,-.40),(q*.17,.44,-.52),(q*.12,.50,-.62)],[.050,.032,.006],lambda p:_one(M,"head"),(under,WHITE),6,line=.9,rings=8)
    grin(M,skin,s,(0,.62,-.14),.5,dk,dk)
    finish(M,s,low=.3,stroke=.35)

def campanox(b,s,J,M,rng):
    main,belly,acc=cols_of(b); wine=mix(main,hexc("#7a2a48"),.25); under=belly; gold=acc; dk=mix(wine,hexc("#12040c"),.6); verd=hexc("#3f9a80"); bronze=hexc("#d9883a")
    H=V(0,1.20,-.62)
    m,skin,feet,tips=crab(M,s,J,b,rng,(wine,under,gold,dk),1.15,(.46,.22,.42),1.18,1.35,by=.80,tris=1350)
    wr=_one(M,"root")
    lump(M,V(0,.92,.06),V(.50,.22,.46),V(0,1,.08),wine,wr,rng,15,8,.05,1.0)
    pipe(M,[V(np.sin(a)*.49,.92,.06+np.cos(a)*.45) for a in np.linspace(0,2*np.pi,17)],[.040]*17,lambda p:wr,(under,under),5,line=.7,rings=26)
    # the belfry: four posts, a pointed roof, a great bell inside and two small ones at the sides
    base,top=1.06,1.66
    for x in(-.27,.27):
        for z in(-.13,.33):
            pipe(M,[(x*1.08,base,z),(x,top,z*.96+.01)],[.052,.040],lambda p:wr,(under,mix(under,verd,.3)),6,line=1.0,rings=4)
    for y,k in((top,1.06),(base+.02,1.14)):
        pipe(M,[(-.27*k,y,-.14),(.27*k,y,-.14),(.27*k,y,.34),(-.27*k,y,.34),(-.27*k,y,-.14)],[.038]*5,lambda p:wr,(mix(under,verd,.3),)*2,5,line=.8,rings=33)
    apex=V(0,2.02,.10); cs=[V(-.38,top,-.23),V(.38,top,-.23),V(.38,top,.43),V(-.38,top,.43)]
    for i in range(4):
        a,b_=cs[i],cs[(i+1)%4]; g=np.array([[mix(mix(a,b_,u),apex,t)+V(0,-.06*np.sin(np.pi*u)*(1-t)+.0,0) for u in np.linspace(0,1,5)] for t in(0,.45,.97)])
        C=np.array([[mix(verd,dk,.25*(k%2)) for k in range(5)] for t in range(3)])
        sheet(M,g,C,np.tile(wr,(3,5,1)),.04,line=1.0,under=np.tile(dk,(3,5,1)))
        pipe(M,[a,mix(a,apex,.5),apex],[.035,.030,.022],lambda p:wr,(gold,gold),5,line=.7,rings=6)
    M.crystal(apex-V(0,.04,0),V(0,1,0),.26,.055,"root",gold,WHITE,.6,6)
    bell(M,V(0,1.14,.10),.46,.20,bronze,gold,dk,wr,rng)
    for q in(-1,1):
        bell(M,V(q*.44,1.02,.20),.24,.10,bronze,gold,dk,wr,rng)
        for k,(z,L) in enumerate(((-.10,.26),(.38,.20))): M.crystal(V(q*.40,.96,z),norm(V(q*.8,1,.1*k)),L,L*.2,"root",gold,WHITE,.45,6)
    for i in range(6):
        k=J[f"leg{i}l"]; M.crystal(k+V(0,.02,0),norm(V(np.sign(k[0])*.5,1,0)),.14,.036,f"leg{i}l",gold,WHITE,.3,4)
    M.crystal(H+V(0,-.34,-.02),V(0,.5,-1),.34,.070,"head",gold,WHITE,.5,6)
    stalk_eyes(M,s,J,rng,H,.27,.125,wine,dk,gold,dk,under,.26,1.15)
    for q in(-1,1):
        o=V(q*.16,.94,-.36); pipe(M,[o,o+V(q*.36,.22,-.26),o+V(q*.72,.10,-.10)],[.022,.014,.008],lambda p:_one(M,"head"),(dk,gold),5,line=.5,rings=12)
    faces.stroke(M,skin,[s.surf(V(0,.78,-.16),norm(V(x,-.08-.4*x*x,-1))) for x in np.linspace(-.4,.4,9)],V(0,0,-1),.016,"head",dk,lift=.01)
    finish(M,s,low=.3,stroke=.35)

HAND=dict(mudpin=mudpin,quagclaw=quagclaw,cobblet=cobblet,clangour=clangour,campanox=campanox)
