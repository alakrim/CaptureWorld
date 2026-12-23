"""The ten plainest of the early beasts, redrawn: each with an outline of its own and one habit you can see."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces, locks
from hero import leaf, ear, bake, _one
from hand import INK, WHITE, cmap, paint_on, face, brow, chain, pipe, lump, sheet, finish, cols_of
from hand2 import toes, edge
from hand3 import on, mouth
from hand14 import lathe
from hand15 import ring, shard, shut

def lids(c): return mix(c,hexc("#14060c"),.6)
def leg4(M,s,J,i,foot,r,L=.07,part="leg",n=(-.55,0,.55)):
    """shoulder or thigh, shank, and a paw with toes on the ground"""
    u,l=f"leg{i}u",f"leg{i}l"; f=V(*foot); an=f+V(0,r*.75,0)
    s.cone(J[u],J[l],r*1.5,r*.95,u,part,.05); s.cone(J[l],an,r*.95,r*.75,l,part,.02); toes(s,an,l,L,r*.62,.55,n)
def legs_jointed(M,J,rng,feet,r,col,knee,arch=1.0,band=None,tuft=None,puff=False):
    """arthropod legs: fat thigh, knee ball, then a second joint halfway down with its tuft, a banded foot-piece"""
    band=knee if band is None else band; tuft=knee if tuft is None else tuft
    for i,f in enumerate(feet):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); q=-1 if i%2==0 else 1; a=J[f"leg{i}u"]; K=J[f"leg{i}l"]
        A=K+(f-K)*.52+V(q*r*2.4,r*.6,0); toe=f+V(0,r*.6,0)
        pipe(M,[a-V(q*.05,0,0),(a+K)*.5+V(0,r*arch,0),K],[r*.9,r*1.25,r*.7],lambda p,u=u:u,(col,col),5,line=1.0,rings=6)
        pipe(M,[K,(K+A)*.5+V(q*r*.7,0,0),A],[r*.70,r*1.00,r*.55],lambda p,l=l:l,(col,col),5,line=1.0,rings=5)
        pipe(M,[A,(A+toe)*.5,toe],[r*.45,r*.70,r*.40],lambda p,l=l:l,(col,band),5,line=1.0,rings=4)
        lump(M,K,V(1,1,1)*r*1.0,V(0,1,0),knee,l,rng,6,4,.05,.9)
        lump(M,A,V(1,1,1)*r*.82,V(0,1,0),band,l,rng,6,4,.05,.9)
        lump(M,A+(toe-A)*.5,V(r*.92,r*.34,r*.92),norm(toe-A),band,l,rng,6,3,.0,.8)
        if puff: lump(M,(K+A)*.5+V(q*r*.7,0,0),V(r*1.55,r*1.15,r*1.55),norm(A-K),tuft,l,rng,7,4,.28,.9)
        else:
            for dy,dz in((.9,0),(.2,.8),(.2,-.8)): M.crystal(A,norm(V(q,dy,dz)),r*3.0,r*.42,f"leg{i}l",col,tuft,.0,3)
        lump(M,f+V(0,r*.55,0),V(r*.85,r*.62,r*1.2),V(0,1,0),knee,l,rng,7,4,.05,.9)

# ------------------------------------------------------------------ ewerlin: a snail that carries a glass cupful of rain and pours it for you
def ewerlin(b,s,J,M,rng):
    sea,cream,coral=cols_of(b); aqua=hexc("#8fd6e4"); teal=hexc("#14706e"); deep=mix(aqua,hexc("#2a88a0"),.45); glass=mix(aqua,WHITE,.5); dk=lids(mix(sea,teal,.6))
    wr=_one(M,"chest"); wg=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.56,-.42)
    s.ell(V(0,.13,.02),V(.27,.13,.46),"root","body",.08); s.cone(V(0,.14,.34),V(0,.05,.66),.11,.02,"root","body",.05)
    s.cone(V(0,.15,-.22),H,.17,.17,"neck","body",.09); s.ell(H,V(.27,.24,.23),"head","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sea); c=paint_on(c,smooth(-.44,-.20,z)*smooth(.16,.30,y),teal)
        c=paint_on(c,smooth(.60,.90,np.sin(z*34+np.sin(x*11)*1.5))*smooth(-.40,-.28,z)*smooth(.22,.34,y),mix(teal,sea,.45))
        c=paint_on(c,smooth(.09,.05,y),cream)
        c=paint_on(c,smooth(1.0,.82,np.sqrt((x/.20)**2+((y-.50)/.17)**2))*smooth(-.52,-.58,z),cream); return c
    m=bake(M,s,1100,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    C=V(0,0,.20)
    ring(M,C+V(0,.26,0),.15,V(0,1,0),.05,wr,teal,6,18)
    body=((.10,.25),(.17,.30),(.31,.45),(.40,.66),(.42,.84),(.40,.94))
    lathe(M,C,body,lambda t,u,p:WHITE*.94 if (int((u+t*.55)*14)%7)==0 else mix(aqua,glass,smooth(.3,.9,t)),wr,28,0.,.035,lambda t,u,p:mix(deep,aqua,t),line=1.0,glow=.12)
    ring(M,C+V(0,.94,0),.40,V(0,1,0),.032,wr,WHITE*.93,6,30)
    lathe(M,C,((.385,.845),(.25,.86),(.12,.865),(.015,.87)),lambda t,u,p:mix(deep,glass,.5+.5*np.sin(t*9)),wr,24,0.,.004,line=0,glow=.3)
    for r in(.13,.26): ring(M,C+V(0,.875,0),r,V(0,1,0),.011,wr,WHITE*.95,3,18,.5,line=0)
    # the pour: a lip to one side and a ribbon of water running off it
    lip=C+V(-.40,.94,-.04)
    pipe(M,[lip+V(.08,-.04,0),lip,lip+V(-.14,-.03,-.02),lip+V(-.22,-.20,-.04),lip+V(-.25,-.52,-.06)],[.030,.075,.050,.034,.016],lambda p:wr,(glass,aqua),7,glow=.35,line=.6,rings=16)
    for k,(dx,y,r) in enumerate(((-.26,.30,.040),(-.24,.17,.032),(-.30,.08,.022),(-.20,.06,.018))):
        lump(M,C+V(dx-.40,y,-.10),V(r,r*1.35,r),V(0,1,0),glass,wr,rng,7,5,.0,.6,.45)
    ring(M,C+V(-.66,.012,-.10),.12,V(0,1,0),.014,wg,aqua,3,16,.5,line=0)
    # a lily of a shell-spiral painted on the side of the cup
    for q in(-1,1):
        a=np.linspace(0,3.2*np.pi,30); pipe(M,[C+V(q*(.43-.02*t/10),.62+.018*t*np.sin(t),.018*t*np.cos(t)) for t in a],[.013]*30,lambda p:wr,(WHITE*.95,glass),3,glow=.3,line=0,rings=34)
    for q in(-1,1):
        p=[H+V(q*.11,.17,-.03),H+V(q*.20,.34,-.08),H+V(q*.30,.38,-.14)]
        pipe(M,p,[.040,.024,.018],lambda x:wh,(teal,sea),6,line=.9,rings=9); lump(M,p[-1],V(.052,.052,.052),V(0,1,0),coral,wh,rng,8,6,.0,1.0,.3)
    for q in(-1,1):
        c=s.surf(H,norm(V(q*.70,-.28,-.64))); lump(M,c+norm(c-H)*.002,V(.046,.026,.020),norm(c-H),coral,wh,rng,8,5,.0,0.)
    pts=face(M,s,skin,H+V(0,.02,0),.108,teal,"gentle",aim=(.46,.12,-.88),lidc=dk)
    shut(M,skin,s,H,[(x,-.40+.9*x*x) for x in np.linspace(-.24,.24,7)],dk,.014)
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ sonnel: its shell is a horn that hums everything to sleep
def sonnel(b,s,J,M,rng):
    gold,cream,violet=cols_of(b); lav=mix(violet,WHITE,.45); deep=mix(violet,hexc("#0e0630"),.55); dk=mix(violet,hexc("#160828"),.5)
    wr=_one(M,"chest"); wg=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.46,-.46)
    s.ell(V(0,.12,.02),V(.26,.12,.48),"root","body",.08); s.cone(V(0,.13,.36),V(0,.04,.70),.10,.02,"root","body",.05)
    s.cone(V(0,.14,-.26),H,.16,.16,"neck","body",.09); s.ell(H,V(.27,.22,.23),"head","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,gold); c=paint_on(c,smooth(.09,.05,y),cream)
        c=paint_on(c,smooth(1.0,.82,np.sqrt((x/.20)**2+((y-.39)/.14)**2))*smooth(-.56,-.62,z),cream); return c
    m=bake(M,s,1100,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    # a coiled horn: the winding grows until it stands up and opens into a bell
    O=V(0,.50,.22); pts=[]; rad=[]
    for a in np.linspace(0,3.5*np.pi,26):
        u=a/(3.5*np.pi); r=.04+.27*u; pts.append(O+V(.09*(1-u),r*np.cos(a+np.pi*.0),r*np.sin(a))); rad.append(.04+.12*u)
    pts+= [V(0,.90,.10),V(0,1.04,.20),V(0,1.16,.34)]; rad+=[.14,.13,.13]
    sp=locks.Spine(pts)
    pipe(M,pts,list(np.interp(np.linspace(0,1,12),np.linspace(0,1,len(rad)),rad)),lambda p:wr,(deep,violet),9,line=1.0,rings=54)
    for u in np.linspace(.30,.94,7): ring(M,sp.at(u),np.interp(u,np.linspace(0,1,len(rad)),rad)*1.02,sp.tan(u),.018,wr,cream,3,14,line=.5)
    prof=((.12,1.08),(.15,1.22),(.23,1.34),(.36,1.42),(.47,1.45))
    lathe(M,V(0,0,.34),prof,lambda t,u,p:mix(violet,lav,t),wr,26,0.,.04,lambda t,u,p:mix(deep,violet,t*.7),line=1.0)
    ring(M,V(0,1.45,.34),.47,V(0,1,0),.034,wr,gold,6,30)
    # the one low note, going out in rings
    for y,r,g in((1.62,.18,.9),(1.78,.32,.7)):
        for a0 in(.3,2.4,4.5): ring(M,V(0,y,.34),r,V(0,1,0),.018,wr,lav,3,9,g,0.,0.,a0,a0+1.45)
    for q in(-1,1):
        p=[H+V(q*.12,.15,-.02),H+V(q*.30,.30,-.04),H+V(q*.46,.20,-.10),H+V(q*.52,.02,-.14)]
        pipe(M,p,[.040,.028,.018,.014],lambda x:wh,(gold,gold),6,line=.9,rings=13); lump(M,p[-1],V(.050,.066,.050),V(0,1,0),violet,wh,rng,8,6,.0,1.0,.25)
    shard(M,s.surf(H,norm(V(0,.66,-1)))-V(0,0,-.02),V(0,.35,-1),.10,.055,wh,violet,WHITE*.95,.8,6)
    pts=face(M,s,skin,H+V(0,.01,0),.104,violet,"sleepy",aim=(.46,.14,-.88),lidc=mix(gold,hexc("#8a5a18"),.45))
    mouth(M,skin,on(s,H,norm(V(0,-.36,-1))),.058,.062,"head",dk,hexc("#3c0c30"),hexc("#f08098"))
    finish(M,s,low=.3,stroke=.35)

# ------------------------------------------------------------------ nubbin: a little walking haycock that rakes the meadow home on its back
def nubbin(b,s,J,M,rng):
    plum,cream,straw=cols_of(b); dk=lids(plum); hay=mix(straw,hexc("#d8902a"),.25); pale=mix(straw,WHITE,.45); green=hexc("#7aa83c")
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.46,-.40)
    s.ell(V(0,.36,.04),V(.28,.22,.31),"root","body",.09); s.ell(H,V(.22,.20,.20),"head","body",.08); s.cone(V(0,.43,-.52),V(0,.39,-.69),.11,.052,"jaw","body",.05)
    for i in range(4):
        q=-1 if i%2==0 else 1; leg4(M,s,J,i,(q*.29,0,-.16 if i<2 else .19),.058,.09)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,plum)
        c=paint_on(c,smooth(.46,.38,y)*smooth(.25,.15,np.abs(x)),cream); c=paint_on(c,smooth(-.56,-.62,z)*smooth(.52,.46,y),cream)
        c=paint_on(c,smooth(.11,.06,y),mix(plum,hexc("#1a0a18"),.5)); return c
    m=bake(M,s,1200,.014,colour); skin=faces.Skin(s,m["v"],m["f"])
    lump(M,V(0,.40,-.70),V(.052,.045,.040),V(0,0,-1),dk,_one(M,"jaw"),rng,9,6,.0,1.0)
    # the haycock: stiff straws raked up into a tall sheaf, tied near the top
    base=V(0,.44,.12); tie=V(0,1.02,.17)
    for i in range(46):
        a=i*2.39996; r=np.sqrt((i+.5)/46); o=base+V(np.cos(a)*r*.30,-.05*r,np.sin(a)*r*.30)
        mid=base+V(np.cos(a)*r*.27,.34-.05*r,np.sin(a)*r*.27); top=tie+V(np.cos(a)*r*.10,.02,np.sin(a)*r*.10)
        end=top+V(np.cos(a)*r*.17,.16+.10*rng.random(),np.sin(a)*r*.17)
        c=(hay,straw,pale)[i%3]
        pipe(M,[o,mid,top,end],[.030,.032,.022,.004],lambda p:wr,(mix(c,plum,.25),c),3,line=.8,rings=7)
    for y,r,c in((1.0,.115,green),(.62,.265,hay)): ring(M,V(0,y,.15),r,V(0,1,0),.022,wr,c,4,20)
    for p,r,c in((V(.04,1.30,.14),.085,hexc("#c85a78")),(V(-.14,1.20,.24),.060,pale),(V(.16,1.16,.06),.055,WHITE*.93)):
        pipe(M,[tie,p],[.016,.012],lambda x:wr,(green,green),4,rings=5)
        lump(M,p,V(r,r*1.25,r),V(0,1,0),c,wr,rng,9,7,.16,.9)
        for q in(-1,1): leaf(M,p-V(0,r*.8,0),norm(V(q,.15,-.2)),V(0,1,0),.13,.04,wr,green,pale,mix(green,dk,.3),flut=.2)
    for q in(-1,1):
        o=H+V(q*.19,.14,.02); lump(M,o,V(.095,.105,.035),V(0,1,0),plum,wh,rng,10,6,.0,1.0); lump(M,o+V(q*.004,-.006,-.030),V(.055,.065,.016),V(0,1,0),cream,wh,rng,9,5,.0,0.)
        for k,dy in enumerate((.02,-.03)): pipe(M,[V(q*.05,.41+dy,-.66),V(q*.17,.43+dy*1.6,-.68),V(q*.30,.40+dy*2.4,-.64)],[.007,.005,.002],lambda x:wh,(pale,straw),3,flut=.2,line=0,rings=6)
    # a straw held crosswise in its mouth, the day's first find
    pipe(M,[V(-.22,.34,-.60),V(0,.355,-.70),V(.24,.40,-.62)],[.010,.012,.008],lambda x:_one(M,"jaw"),(straw,hay),4,line=.6,rings=8)
    pts=face(M,s,skin,H+V(0,.02,0),.084,straw,"bright",aim=(.50,.18,-.85),lidc=dk)
    for p in pts: brow(M,skin,p,.084,dk,-.14,H,1.3)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ piffinch: a round bird that trails a seed clock
def piffinch(b,s,J,M,rng):
    lil,cream,orange=cols_of(b); plum=mix(lil,hexc("#3a1c6a"),.55); floss=mix(cream,WHITE,.5); dk=lids(plum)
    wr=_one(M,"root"); wh=_one(M,"head"); wt=_one(M,"tail2")
    H=V(0,.82,-.18)
    s.ell(V(0,.53,-.02),V(.22,.21,.24),"chest","body",.10); s.ell(H,V(.215,.20,.19),"head","body",.12)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; s.cone(V(q*.12,.44,.03),J[l],.085,.040,u,"body",.04)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,lil); c=paint_on(c,smooth(-.02,-.14,z)*smooth(.80,.66,y),cream)
        c=paint_on(c,smooth(.90,.98,y)*smooth(.05,-.02,z*0+y*0-.0),lil); c=paint_on(c,smooth(.93,1.0,y),plum); return c
    m=bake(M,s,1100,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    for i,q in enumerate((-1,1)):
        l=_one(M,f"leg{i}l"); K=J[f"leg{i}l"]; an=V(q*.15,.05,-.02)
        pipe(M,[K,(K+an)*.5+V(0,0,.03),an],[.038,.028,.030],lambda p,l=l:l,(orange,orange),6,line=1.0,rings=6)
        for dx,dz in((-.08,-.10),(.0,-.14),(.08,-.10),(0,.09)): pipe(M,[an,an+V(dx*.6,-.02,dz*.6),V(an[0]+dx,.008,an[2]+dz)],[.026,.018,.004],lambda p,l=l:l,(orange,mix(orange,dk,.3)),4,line=.9,rings=5)
    # beak
    bk=H+V(0,-.035,-.17)
    M.crystal(bk,V(0,-.16,-1),.19,.075,"head",orange,mix(orange,WHITE,.4),.0,5); M.crystal(bk+V(0,-.05,.01),V(0,-.45,-1),.11,.050,"head",mix(orange,dk,.3),orange,.0,4)
    # short broad wings, lilac with plum tips
    for i,q in enumerate((-1,1)):
        w0,w1=_one(M,f"wing{i}"),_one(M,f"wing{i}b"); root=V(q*.19,.66,-.06)
        for k,(dy,dz,L) in enumerate(((.62,-.10,.36),(.42,.05,.40),(.20,.16,.40),(-.02,.24,.34),(-.24,.28,.27))):
            d=norm(V(q,dy,dz)); w=w1 if k<2 else w0
            leaf(M,root+d*.03,d,V(0,0,-1),L,.072,w,mix(lil,cream,.15),plum if k%2==0 else orange,plum,flut=.25,droop=.02)
        pipe(M,[root,root+V(q*.14,.13,-.05),root+V(q*.26,.17,-.06)],[.060,.045,.014],lambda p,w0=w0:w0,(lil,lil),6,line=1.0,rings=8)
    # the seed clock: a ball of floss carried up behind, taller than the bird
    C=V(0,1.02,.52)
    pipe(M,[V(0,.50,.18),V(0,.56,.44),V(0,.80,.56),C],[.055,.030,.022,.020],chain(M,[J["root"],J["tail1"],J["tail2"]],["root","tail1","tail2"]),(plum,hexc("#6a9a3c")),6,line=1.0,rings=14)
    lump(M,C,V(.085,.085,.085),V(0,1,0),mix(orange,hexc("#8a5a20"),.4),wt,rng,10,7,.15,1.0)
    n=40
    for i in range(n):
        y=1-2*(i+.5)/n; r=np.sqrt(1-y*y); a=i*2.39996; d=norm(V(np.cos(a)*r,y,np.sin(a)*r)); tip=C+d*(.33+.025*(i%3))
        pipe(M,[C+d*.06,tip],[.006,.005],lambda p:wt,(cream,floss),3,line=0,rings=3)
        a_=norm(np.cross(d,V(0,0,1) if abs(d[2])<.9 else V(1,0,0))); b_=np.cross(d,a_)
        for k in range(5):
            t=k*2*np.pi/5; M.crystal(tip,norm(d*.55+a_*np.cos(t)+b_*np.sin(t)),.095,.018,"tail2",floss,WHITE*.95 if i%2 else mix(floss,lil,.45),.15,3)
    for p in(C+V(.34,.34,.14),C+V(.20,.50,.30),C+V(-.30,.44,.34)):
        for k in range(4):
            t=k*np.pi/2; M.crystal(p,V(np.cos(t),.6,np.sin(t)),.065,.012,"tail2",floss,WHITE*.95,.2,3)
        pipe(M,[p,p-V(0,.09,0)],[.006,.006],lambda x:wt,(orange,orange),3,line=0,rings=3)
    for k,(x,L,c) in enumerate(((0,.26,orange),(-.07,.17,plum),(.07,.17,plum))):
        o=H+V(x,.17,-.03); pipe(M,[o,o+V(x*.6,L*.8,-.02),o+V(x*1.4,L,-.12),o+V(x*1.6,L*.72,-.17)],[.030,.022,.015,.004],lambda p:wh,(lil,c),5,flut=.2,line=.8,rings=10)
    pts=face(M,s,skin,H+V(0,.015,0),.092,plum,"bright",aim=(.60,.12,-.79),lidc=dk)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ sowkin: a squat sprout-headed thumper with a seed pod for a mallet
def sowkin(b,s,J,M,rng):
    moss,cream,straw=cols_of(b); dk=lids(moss); spring=mix(moss,hexc("#b8e858"),.6); green=mix(moss,hexc("#2a7a30"),.35); wood=mix(straw,hexc("#7a4c10"),.55); clover=hexc("#f2709c")
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.76,-.13)
    s.ell(V(0,.42,.06),V(.31,.29,.30),"root","body",.09); s.ell(V(0,.55,-.03),V(.23,.20,.22),"chest","body",.10); s.ell(H,V(.27,.22,.22),"head","body",.09)
    s.ell(V(0,.69,-.32),V(.13,.085,.10),"jaw","body",.05)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]
        s.ell(V(q*.24,.34,.05),V(.14,.19,.19),u,"leg",.04); s.cone(V(q*.24,.34,.05),K,.12,.085,u,"leg",.03)
        an=V(q*.29,.07,.06); s.cone(K,an,.08,.065,l,"leg",.02); s.cone(an,V(q*.34,.05,-.30),.075,.055,l,"leg",.03); toes(s,V(q*.34,.055,-.30),l,.08,.040,.5,(-.6,0,.6))
        a,ab=f"arm{i}",f"arm{i}b"; s.cone(J[a],J[ab],.070,.055,a,"arm",.03); s.cone(J[ab],V(q*.11,.40,-.34),.055,.048,ab,"arm",.02)
        for d in(-.03,.01,.05): s.cone(V(q*.11,.40,-.34),V(q*(.11+d*.6),.34,-.39),.028,.012,ab,"arm",.012)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,moss); c=paint_on(c,smooth(.30,.74,y)*smooth(.10,-.14,z),spring)
        c=paint_on(c,smooth(1.0,.8,np.sqrt((x/.21)**2+((y-.45)/.27)**2))*smooth(-.08,-.18,z),cream); c=paint_on(c,smooth(.76,.70,y)*smooth(-.24,-.30,z),cream)
        c=paint_on(c,smooth(.7,.92,np.sin(y*30+z*6))*smooth(.02,.12,z)*smooth(.3,.4,y),mix(moss,dk,.4))
        c=paint_on(c,smooth(.09,.04,y),green); return c
    m=bake(M,s,1700,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    lump(M,V(0,.735,-.42),V(.045,.032,.030),V(0,0,-1),clover,_one(M,"jaw"),rng,8,5,.0,1.0)
    # the husk it hatched from, still worn as a hood: thick, ribbed, split at the front, its tip curled like a shaving
    husk=straw; inner=mix(cream,husk,.35); rib=mix(husk,wood,.55)
    C=H+V(0,.015,.015); PH=np.linspace(-np.pi,np.pi,29); g=[]; col=[]
    for i,v in enumerate(np.linspace(0,1,8)):
        row=[];cr=[]
        for k,ph in enumerate(PH):
            back=.5+.5*np.cos(ph); th=.04+v*(.68+1.50*back**.8+.16*(k%4==0))
            ridge=1+.07*(k%4==0)*np.sin(np.pi*min(1,v*1.1))
            d=V(np.sin(th)*np.sin(ph)*.345,np.cos(th)*.285,np.sin(th)*np.cos(ph)*.31)
            p=C+d*ridge
            p[2]+=.10*(1-v)**2; p[1]+=.07*(1-v)**2
            row.append(p); cr.append(rib if k%4==0 else mix(husk,hexc("#fbe27a"),.6*(1-v)) if v<.99 else inner)
        g.append(row); col.append(cr)
    g=np.array(g)
    sheet(M,g,np.array(col),np.tile(wh,(8,len(PH),1)),.050,line=1.0,under=None)
    pipe(M,[p for p in g[-1]],[.026]*len(PH),lambda p:wh,(inner,inner),5,line=.9,rings=40)
    T=g[0,0]
    pipe(M,[T+V(0,-.03,0),T+V(0,.12,.03),T+V(0,.21,.14),T+V(0,.19,.27),T+V(0,.09,.29),T+V(0,.07,.20),T+V(0,.12,.18)],[.100,.082,.064,.048,.034,.022,.008],lambda p:wh,(husk,rib),8,line=1.0,rings=24)
    for q in(-1,1):
        o=H+V(q*.30,-.11,-.04)
        pipe(M,[o,o+V(q*.11,-.02,-.02),o+V(q*.16,.07,-.03),o+V(q*.11,.12,-.035),o+V(q*.08,.075,-.035)],[.062,.050,.035,.022,.006],lambda p:wh,(husk,inner),7,line=1.0,rings=16)
    # the mallet: a fat ribbed seed pod held high on a springy tail, ready to thump
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    B=V(0,1.20,.62)
    pipe(M,[V(0,.38,.28),V(0,.46,.62),V(0,.78,.78),B-V(0,.16,-.04)],[.085,.062,.052,.060],wf,(moss,green),8,line=1.0,rings=18)
    wt=_one(M,"tail3")
    lump(M,B,V(.24,.28,.24),V(0,.9,-.4),mix(straw,hexc("#e8a818"),.25),wt,rng,14,10,.03,1.0)
    for k in range(7):
        a=k*2*np.pi/7; up=norm(V(0,.9,-.4)); e=V(1,0,0); f=norm(np.cross(up,e))
        pipe(M,[B+(e*np.cos(a)+f*np.sin(a))*r+up*h for r,h in((.08,-.27),(.245,-.08),(.25,.09),(.10,.265))],[.018,.024,.024,.012],lambda p:wt,(wood,wood),4,line=.5,rings=9)
    for k,(d,L) in enumerate(((V(0,1,-.45),.22),(V(.5,.8,-.4),.17),(V(-.5,.8,-.4),.17))): leaf(M,B+norm(V(0,.9,-.4))*.25,norm(d),V(0,0,-1),L,.06,wt,green,spring,dk,flut=.3)
    for k in range(3): 
        a=k*2.1+.5; leaf(M,B-V(0,.25,-.08),norm(V(np.cos(a),-.35,np.sin(a))),V(0,1,0),.26,.09,wt,green,spring,mix(green,dk,.35),flut=.25)
    # the row it has planted: two sprouts at its heel
    for q in(-1,1):
        c=s.surf(H,norm(V(q*.68,-.30,-.66))); lump(M,c+norm(c-H)*.002,V(.046,.028,.022),norm(c-H),clover,wh,rng,8,5,.0,0.)
    pts=face(M,s,skin,H+V(0,.0,0),.100,hexc("#7a4a1a"),"bright",aim=(.50,.06,-.86),lidc=dk)
    for p in pts: brow(M,skin,p,.100,dk,.10,H,1.2)
    for q in(-1,1): pipe(M,[V(q*.022,.665,-.40),V(q*.024,.625,-.405)],[.022,.016],lambda x:_one(M,"jaw"),(cream,WHITE*.94),4,line=.6,rings=4)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ harrowell: a tall sower in a cloak of leaves, its tail a flail over its shoulder
def harrowell(b,s,J,M,rng):
    moss,cream,straw=cols_of(b); dk=lids(moss); green=hexc("#8cc63e"); deep=mix(moss,hexc("#12301c"),.45); wood=hexc("#8a6a22"); petal=hexc("#f6719e")
    wr=_one(M,"root"); wc=_one(M,"chest"); wh=_one(M,"head")
    H=V(0,1.18,-.03)
    s.ell(V(0,.62,.0),V(.19,.20,.16),"root","body",.08); s.cone(V(0,.66,0),V(0,.98,-.02),.17,.12,"chest","body",.08); s.ell(H,V(.20,.19,.18),"head","body",.05)
    s.cone(V(0,1.13,-.14),V(0,1.09,-.29),.095,.040,"jaw","body",.04)
    for i,q in enumerate((-1,1)):
        u,l=f"leg{i}u",f"leg{i}l"; K=J[l]; s.cone(V(q*.11,.62,.01),K,.115,.062,u,"leg",.04); an=V(q*.19,.06,.02); s.cone(K,an,.058,.048,l,"leg",.02); s.cone(an,V(q*.21,.04,-.17),.055,.038,l,"leg",.02); toes(s,V(q*.21,.04,-.17),l,.07,.030,.5,(-.6,0,.6))
        a,ab=f"arm{i}",f"arm{i}b"; el=V(q*.40,.74,-.08); s.cone(J[a],el,.062,.046,a,"arm",.03); hd=V(q*.43,.58,-.22); s.cone(el,hd,.048,.044,ab,"arm",.02)
        for d in(-.04,.0,.04): s.cone(hd,hd+V(q*d,-.085,-.04),.026,.010,ab,"arm",.012)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,moss)
        c=paint_on(c,smooth(.11,.07,np.abs(x))*smooth(-.04,-.12,z)*smooth(1.08,.98,y),cream); c=paint_on(c,smooth(1.14,1.09,y)*smooth(-.12,-.19,z),cream)
        c=paint_on(c,smooth(.22,.12,y),mix(moss,dk,.55)); return c
    m=bake(M,s,1600,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    lump(M,V(0,1.10,-.30),V(.040,.030,.028),V(0,0,-1),dk,_one(M,"jaw"),rng,8,5,.0,1.0)
    # the cloak: three tiers of leaves from the shoulders, open in front
    for y,R,n,L,w,c0,c1 in((1.02,.15,7,.30,.095,green,straw),(.83,.19,8,.36,.11,deep,green),(.62,.21,9,.40,.12,green,straw)):
        for k in range(n):
            a=(k/(n-1)-.5)*4.5; dr=V(np.sin(a),0,np.cos(a))
            leaf(M,V(0,y,0)+dr*R*.85,norm(dr*.55+V(0,-1,0)),dr+V(0,.3,0),L*(1.0 if k%2 else .84),w,wr if y<.7 else wc,c0,c1,deep,flut=.14,droop=-.05)
    ring(M,V(0,1.02,-.01),.15,V(0,1,0),.030,wc,wood,5,18)
    # a broad sower's hat of one great leaf pair, the long ears through it
    for q in(-1,1):
        ear(M,wh,H+V(q*.10,.14,.02),V(q*.55,1,.14),V(0,0,-1),.56,.085,moss,mix(petal,cream,.45),dk)
    for k in range(9):
        a=k*2*np.pi/9; dr=V(np.sin(a),0,np.cos(a)); front=np.cos(a)<-.5
        leaf(M,H+V(0,.17,.01)+dr*.07,norm(dr+V(0,-.06 if not front else .22,0)),V(0,1,0),.36 if not front else .24,.11,wh,mix(straw,wood,.25),straw if k%2 else mix(straw,cream,.45),wood,flut=.08,droop=.16 if not front else 0)
    for k in range(5):
        a=(k-2)*.55; p=H+V(np.sin(a)*.17,.23,-np.cos(a)*.17)
        for j in range(5):
            t=j*2*np.pi/5; lump(M,p+V(np.cos(t)*.032,0,np.sin(t)*.032),V(.030,.014,.030),V(0,1,0),petal,wh,rng,6,3,.0,.5)
        lump(M,p+V(0,.012,0),V(.022,.018,.022),V(0,1,0),cream,wh,rng,6,4,.0,.6,.2)
    # the flail: a jointed tail up over the shoulder, its drill of a seed head swinging at the end
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    E=V(.58,1.66,-.02)
    pts=[V(0,.56,.14),V(.06,.66,.52),V(.20,1.18,.66),V(.40,1.72,.40),E+V(0,.06,.02)]
    pipe(M,pts,[.075,.058,.047,.040,.032],wf,(moss,green),7,line=1.0,rings=26)
    sp=locks.Spine(pts)
    for u in(.3,.5,.7,.86): ring(M,sp.at(u),np.interp(u,(0,1),(.075,.032)),sp.tan(u),.016,wf(sp.at(u)),straw,3,10,line=.5)
    wt=_one(M,"tail3"); D=E+V(.02,-.24,-.04)
    pipe(M,[E+V(0,.06,.02),E+V(.03,-.05,-.02),D],[.022,.016,.016],lambda p:wt,(wood,wood),5,rings=6)
    lump(M,D-V(0,.07,0),V(.125,.165,.125),V(0,1,0),straw,wt,rng,12,8,.02,1.0,.12)
    for k in range(10):
        a=k*2.39996; y=1-(k+.5)/6; y=max(-1,y); r=np.sqrt(max(0,1-y*y)); d=V(np.cos(a)*r,y,np.sin(a)*r); M.crystal(D+V(0,-.07,0)+d*V(.11,.15,.11),norm(d),.11,.034,"tail3",wood,petal,.1,4)
    pts=face(M,s,skin,H,.078,hexc("#7a4a1a"),"gentle",aim=(.50,.10,-.86),lidc=dk)
    for p in pts: brow(M,skin,p,.078,dk,-.10,H,1.25)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ knockell: dish ears, one very long finger, and a nut kept in the curl of its tail
def knockell(b,s,J,M,rng):
    slate,cream,orange=cols_of(b); dk=lids(slate); deep=mix(slate,hexc("#10242c"),.45); nut=hexc("#a8682c")
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.82,-.46)
    s.ell(V(0,.66,.20),V(.20,.22,.24),"root","body",.09); s.cone(V(0,.66,.18),V(0,.62,-.22),.19,.14,"chest","body",.09); s.cone(V(0,.64,-.26),H,.11,.12,"neck","body",.07)
    s.ell(H,V(.19,.18,.18),"head","body",.06); s.cone(V(0,.79,-.58),V(0,.74,-.74),.090,.038,"jaw","body",.04)
    for i in range(4):
        q=-1 if i%2==0 else 1; leg4(M,s,J,i,(q*.19,0,-.30 if i<2 else .26),.050 if i<2 else .060,.09)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,slate); c=paint_on(c,smooth(.60,.50,y)*smooth(.16,.08,np.abs(x)),cream); c=paint_on(c,smooth(.80,.72,y)*smooth(-.52,-.60,z),cream)
        c=paint_on(c,smooth(.65,.9,np.sin(z*24))*smooth(.72,.80,y)*smooth(-.2,-.05,z),orange); c=paint_on(c,smooth(.12,.06,y),deep); return c
    m=bake(M,s,1600,.015,colour); skin=faces.Skin(s,m["v"],m["f"])
    lump(M,V(0,.755,-.75),V(.040,.033,.028),V(0,0,-1),orange,_one(M,"jaw"),rng,8,5,.0,1.0)
    # ears like two dishes held to the bark
    for q in(-1,1):
        o=H+V(q*.27,.24,.05)
        pipe(M,[H+V(q*.10,.10,.04),o+V(-q*.08,-.10,0)],[.055,.045],lambda p:wh,(slate,slate),6,rings=5)
        lump(M,o,V(.21,.23,.055),V(q*.35,1,0),slate,wh,rng,16,8,.0,1.0)
        lump(M,o+V(-q*.006,-.008,-.045),V(.155,.175,.024),V(q*.35,1,0),mix(cream,orange,.3),wh,rng,14,6,.0,0.)
        lump(M,o+V(-q*.02,-.04,-.066),V(.070,.085,.014),V(q*.35,1,0),mix(orange,dk,.2),wh,rng,10,4,.0,0.)
    # the knocking finger of its right hand, tapping out ahead
    l=_one(M,"leg1l")
    pipe(M,[V(.19,.055,-.31),V(.27,.30,-.55),V(.29,.34,-.76),V(.27,.12,-.93)],[.038,.026,.022,.018],lambda p:l,(deep,deep),6,line=1.0,rings=16)
    for p in(V(.27,.30,-.55),V(.29,.34,-.76)): lump(M,p,V(.042,.042,.042),V(0,1,0),slate,l,rng,7,5,.0,.9)
    lump(M,V(.27,.095,-.935),V(.045,.052,.045),V(0,1,0),orange,l,rng,8,6,.0,1.0,.15)
    for a0,r in((.2,.085),(2.3,.085),(4.4,.085)): ring(M,V(.27,.012,-.94),r,V(0,1,0),.010,wr,cream,3,6,.5,0,0,a0,a0+1.1)
    # the tail curls up over its back and keeps a nut
    wf=chain(M,[J["root"],J["tail1"],J["tail2"],J["tail3"]],["root","tail1","tail2","tail3"])
    pts=[V(0,.70,.38),V(0,.84,.64),V(0,1.14,.70),V(0,1.42,.52),V(0,1.48,.24),V(0,1.30,.10),V(0,1.16,.20)]
    pipe(M,pts,[.060,.095,.125,.130,.105,.070,.030],wf,(slate,cream),10,line=1.0,rings=30)
    sp=locks.Spine(pts)
    for i in range(16):
        u=.12+.74*i/15; t=sp.tan(u); o=sp.at(u); r=np.interp(u,np.linspace(0,1,7),(.06,.095,.125,.13,.105,.07,.03))
        for q in(-1,1):
            d=norm(V(q,0,0)+np.cross(t,V(q,0,0))*.0+(o-V(0,1.20,.38))*.9)
            M.crystal(o+d*r*.55,norm(d-t*.5),r*1.35,r*.36,M.names[int(np.argmax(wf(o)))],orange if i%4<2 else slate,cream,.0,4)
    N=V(0,1.24,.30)
    w2=wf(N); lump(M,N,V(.115,.135,.115),V(0,1,0),nut,w2,rng,12,9,.02,1.0); lump(M,N+V(0,.095,0),V(.125,.060,.125),V(0,1,0),mix(nut,dk,.45),w2,rng,12,6,.08,1.0); pipe(M,[N+V(0,.14,0),N+V(.02,.21,.01)],[.016,.010],lambda p:w2,(dk,dk),4,rings=4)
    pts=face(M,s,skin,H,.090,orange,"bright",aim=(.52,.10,-.85),lidc=dk)
    for p in pts: brow(M,skin,p,.090,dk,.16,H,1.22)
    for q in(-1,1):
        for dy in(.0,-.045): pipe(M,[V(q*.05,.77+dy,-.70),V(q*.19,.79+dy*1.5,-.71),V(q*.31,.76+dy*2,-.66)],[.006,.004,.002],lambda x:wh,(cream,cream),3,line=0,rings=6)
    finish(M,s,low=.35,stroke=.4)

# ------------------------------------------------------------------ hushling: a ball of thread on eight soft legs, one line out to whatever it wonders about
def hushling(b,s,J,M,rng):
    ink,pale,coral=cols_of(b); soft=mix(ink,hexc("#5a6a8a"),.35); silk=mix(pale,WHITE,.4); dk=lids(ink)
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.55,-.28)
    s.ell(H,V(.25,.23,.21),"head","body",.06); s.ell(V(0,.53,-.05),V(.18,.15,.18),"chest","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,ink); c=paint_on(c,smooth(.54,.44,y)*smooth(-.25,-.35,z),pale); c=paint_on(c,smooth(.70,.78,y),soft); return c
    m=bake(M,s,900,.016,colour); skin=faces.Skin(s,m["v"],m["f"])
    feet=[V((-1 if i%2==0 else 1)*(.72,.80,.80,.70)[i//2],0,(-.70,-.28,.20,.66)[i//2]) for i in range(8)]
    legs_jointed(M,J,rng,feet,.048,soft,coral,.6,band=pale,tuft=mix(soft,pale,.45),puff=True)
    # the wound ball: its whole back is the silk it has not used yet
    C=V(0,.80,.24); R=.33
    lump(M,C,V(R,R*.95,R),V(0,1,0),mix(pale,coral,.12),wr,rng,16,11,.02,1.0)
    for k,ax in enumerate((V(1,.2,0),V(.3,1,.2),V(0,.3,1),V(1,-.7,.4),V(-.5,.8,.9),V(.8,.9,-.5),V(-.9,.2,.8))):
        for off in(-.07,.07):
            a=norm(ax); ring(M,C+a*off,np.sqrt(R*R-off*off)*1.005,a,.015,wr,silk if k%3 else coral,3,14,line=.35)
    # the thread: up over its head, down to the thing it has tied
    end=V(.06,.92,-.72)
    pipe(M,[C+V(0,R*.9,-.05),V(0,1.38,.10),V(-.04,1.44,-.34),V(.02,1.22,-.66),end+V(0,.07,0)],[.014,.012,.011,.011,.010],lambda p:wr,(coral,coral),4,flut=.25,line=.4,rings=30)
    lump(M,end,V(.095,.095,.040),V(0,0,-1),hexc("#f8c030"),wh,rng,14,6,.0,1.0,.3)
    for q in(-1,1): lump(M,end+V(q*.024,0,-.042),V(.015,.015,.008),V(0,0,-1),dk,wh,rng,6,4,.0,0.)
    for q in(-1,1): leaf(M,end+V(0,.075,0),norm(V(q,.3,0)),V(0,0,-1),.11,.035,wh,coral,silk,dk,flut=.4)
    # round soft ears, two great eyes and two small ones above
    for q in(-1,1):
        o=H+V(q*.21,.19,.03); lump(M,o,V(.095,.105,.050),V(0,1,0),ink,wh,rng,11,7,.08,1.0); lump(M,o+V(0,-.01,-.042),V(.052,.060,.020),V(0,1,0),coral,wh,rng,9,5,.0,0.)
        p,n=on(s,H,norm(V(q*.20,.62,-.78))); lump(M,p+n*.010,V(.040,.040,.018),n,coral,wh,rng,9,4,.0,.7,.5)
        pipe(M,[s.surf(H,norm(V(q*.20,-.45,-1))),H+V(q*.075,-.19,-.21),H+V(q*.045,-.23,-.20)],[.028,.022,.004],lambda x:wh,(pale,silk),5,line=.8,rings=7)
    pts=face(M,s,skin,H+V(0,.0,0),.125,coral,"bright",aim=(.46,.04,-.89),lidc=dk)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ vashqar: it carries its web on its back like a great round dish that drinks sound
def vashqar(b,s,J,M,rng):
    ink,bone_,red=cols_of(b); soft=mix(ink,hexc("#4a4a78"),.45); silk=mix(bone_,WHITE,.35); dk=mix(ink,hexc("#030206"),.6); plum=mix(red,ink,.55)
    wr=_one(M,"root"); wh=_one(M,"head")
    H=V(0,.74,-.40)
    s.ell(H,V(.25,.21,.22),"head","body",.06); s.ell(V(0,.70,-.14),V(.23,.19,.23),"chest","body",.08); s.ell(V(0,.76,.22),V(.30,.27,.34),"root","body",.07)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,ink); c=paint_on(c,smooth(.70,.60,y)*smooth(-.3,-.4,z),bone_); c=paint_on(c,smooth(.86,.94,y),soft)
        c=paint_on(c,smooth(.10,.05,np.abs(x))*smooth(.80,.90,y)*smooth(.0,.1,z),red); return c
    m=bake(M,s,1200,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    feet=[V((-1 if i%2==0 else 1)*(1.02,1.14,1.14,1.00)[i//2],0,(-.92,-.38,.22,.80)[i//2]) for i in range(8)]
    legs_jointed(M,J,rng,feet,.062,soft,plum,.8,band=mix(bone_,plum,.25),tuft=red)
    # two hooked spars rise from the abdomen and hold the web between them
    C=V(0,1.56,.34); R=.66
    for q in(-1,1):
        pipe(M,[V(q*.14,.90,.28),V(q*.56,1.10,.36),V(q*.76,1.56,.36),V(q*.62,2.00,.34),V(q*.28,2.20,.34)],[.075,.060,.048,.034,.008],lambda p:wr,(soft,bone_),7,line=1.0,rings=18)
        for y,x in((1.20,.66),(1.56,.75),(1.92,.66)): M.crystal(V(q*x,y,.35),V(q,.35,0),.18,.040,"root",plum,red,.15,4)
    n=10; spoke=[C+V(np.sin(a)*R*1.04,np.cos(a)*R*1.0,0) for a in np.linspace(0,2*np.pi,n,endpoint=False)+.31]
    for p in spoke: pipe(M,[C,p],[.014,.012],lambda x:wr,(silk,silk),3,glow=.35,line=.4,rings=3)
    for k,f in enumerate((.24,.44,.64,.84,1.0)):
        for i in range(n):
            a,c_=C+(spoke[i]-C)*f,C+(spoke[(i+1)%n]-C)*f
            pipe(M,[a,(a+c_)*.5+(C-(a+c_)*.5)*.09,c_],[.011]*3,lambda x:wr,(silk if k<4 else red,silk if k<4 else red),3,glow=.35,flut=.08,line=.3,rings=4)
    lump(M,C,V(.085,.085,.05),V(0,0,1),red,wr,rng,10,6,.0,1.0,.45)
    for k,(dx,dy) in enumerate(((.30,.20),(-.36,-.14),(.12,-.44),(-.16,.42))): lump(M,C+V(dx,dy,-.02),V(.028,.036,.028),V(0,1,0),WHITE*.95,wr,rng,7,5,.0,.3,.7)
    # a low hood over four watchful eyes
    pipe(M,[H+V(-.27,.02,-.04),H+V(-.19,.19,-.13),H+V(0,.24,-.17),H+V(.19,.19,-.13),H+V(.27,.02,-.04)],[.018,.055,.062,.055,.018],lambda p:wh,(soft,soft),7,line=1.0,rings=18)
    for q in(-1,1):
        p,nn=on(s,H,norm(V(q*.86,.16,-.6))); lump(M,p+nn*.012,V(.044,.038,.020),nn,red,wh,rng,9,4,.0,.7,.7)
        pipe(M,[s.surf(H,norm(V(q*.30,-.36,-1))),H+V(q*.14,-.20,-.24),H+V(q*.07,-.34,-.20)],[.048,.034,.004],lambda x:wh,(bone_,silk),6,line=1.0,rings=9)
    pts=face(M,s,skin,H+V(0,.0,0),.090,red,"proud",aim=(.40,.02,-.92),lidc=dk)
    for p in pts: brow(M,skin,p,.090,red,.30,H,1.14)
    finish(M,s,low=.35,stroke=.35)

# ------------------------------------------------------------------ gribble: a string of wooden knockers that pass a warning down the line
def gribble(b,s,J,M,rng):
    moss,cream,amber=cols_of(b); bark=mix(amber,hexc("#6a3416"),.55); dk=lids(moss); leafc=mix(moss,hexc("#8ac83c"),.55)
    wh=_one(M,"head"); H=V(0,.55,-.64)
    s.ell(H,V(.27,.25,.23),"head","body",.05)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,moss); c=paint_on(c,smooth(1.0,.82,np.sqrt((x/.23)**2+((y-.48)/.18)**2))*smooth(-.74,-.80,z),cream); return c
    m=bake(M,s,800,.018,colour); skin=faces.Skin(s,m["v"],m["f"])
    segs=((V(.02,.37,-.34),"neck",.155),(V(.09,.30,-.10),"chest",.175),(V(.12,.25,.17),"tail1",.17),(V(.07,.25,.45),"tail2",.165),(V(-.02,.25,.73),"tail3",.155),(V(-.10,.26,1.01),"tail4",.145),(V(-.12,.28,1.28),"tail5",.135))
    for k,(p,bn,r) in enumerate(segs):
        w=_one(M,bn)
        lump(M,p,V(r*1.08,r*.92,r*.90),V(0,1,0),cream,w,rng,9,6,.02,1.0)
        lump(M,p+V(0,r*.34,.012),V(r*1.22,r*.78,r*.86),V(0,1,0),bark if k%2 else mix(bark,amber,.45),w,rng,11,6,.06,1.0)
        ring(M,p+V(0,r*.27,.012),r*1.17,V(0,1,0),.016,w,moss,3,9,sq=.72,line=.4)
        # the knocker: a stem and a wooden bead, lit one in turn
        hi=k%3==1; top=p+V(.03*(-1)**k,r*1.9+.03*(k%2),0)
        pipe(M,[p+V(0,r*.8,0),top],[.024,.018],lambda x,w=w:w,(bark,bark),5,rings=4)
        lump(M,top,V(.062,.058,.062),V(0,1,0),amber if not hi else hexc("#ffd850"),w,rng,7,5,.0,1.0,.75 if hi else 0.)
    for i in range(14):
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); q=-1 if i%2==0 else 1; a=J[f"leg{i}u"]; K=J[f"leg{i}l"]; f=V(K[0]+q*.10,0,K[2]-.02)
        pipe(M,[a,K,f+V(0,.02,0)],[.050,.042,.028],lambda p,u=u,l=l,a=a,K=K,q=q:u if q*(p[0]-a[0])<q*(K[0]-a[0])*.6 else l,(moss,bark),4,line=1.0,rings=6)
    # the tail stands up with a pair of clappers
    w=_one(M,"tail5"); E=V(-.04,.86,1.40)
    pipe(M,[V(-.12,.30,1.36),V(-.13,.46,1.56),V(-.08,.70,1.55),E],[.085,.052,.040,.036],lambda p:w,(moss,bark),7,line=1.0,rings=14)
    for q in(-1,1):
        o=E+V(q*.105,.09,-.02); lump(M,o,V(.075,.135,.095),V(q*.45,1,0),amber,w,rng,11,8,.02,1.0); lump(M,o+V(-q*.05,.0,0),V(.040,.100,.072),V(q*.45,1,0),cream,w,rng,9,6,.0,0.)
    for a0,side in((-.6,1),(2.55,1)): ring(M,E+V(0,.10,0),.27,V(0,0,1),.013,w,amber,3,8,.6,0,0,a0,a0+1.1)
    # a cap of bark and two long feelers ending in knockers
    lump(M,H+V(0,.14,.04),V(.285,.155,.24),V(0,1,0),bark,wh,rng,15,9,.06,1.0)
    ring(M,H+V(0,.11,.04),.262,norm(V(0,1,.12)),.024,wh,moss,4,22,sq=.84)
    leaf(M,H+V(.03,.29,.06),norm(V(.5,.7,.4)),V(0,0,-1),.24,.09,wh,leafc,amber,dk,flut=.3)
    for q in(-1,1):
        p=[H+V(q*.13,.24,-.08),H+V(q*.28,.46,-.16),H+V(q*.46,.50,-.28),H+V(q*.55,.38,-.40)]
        pipe(M,p,[.026,.019,.014,.012],lambda x:wh,(dk,bark),5,line=.8,rings=14); lump(M,p[-1],V(.058,.058,.058),V(0,1,0),amber,wh,rng,9,7,.0,1.0,.2)
        pipe(M,[s.surf(H,norm(V(q*.55,-.55,-.7))),H+V(q*.17,-.20,-.22),H+V(q*.06,-.23,-.28)],[.042,.030,.006],lambda x:wh,(bark,cream),6,line=1.0,rings=8)
    pts=face(M,s,skin,H+V(0,-.02,0),.105,amber,"bright",aim=(.50,.04,-.86),lidc=dk)
    for p in pts: brow(M,skin,p,.105,dk,-.14,H,1.18)
    finish(M,s,low=.35,stroke=.4)

HAND=dict(ewerlin=ewerlin,sonnel=sonnel,nubbin=nubbin,piffinch=piffinch,sowkin=sowkin,harrowell=harrowell,knockell=knockell,hushling=hushling,vashqar=vashqar,gribble=gribble)
