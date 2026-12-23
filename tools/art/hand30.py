"""Two third stages: a walking village well, and a harvest beast with its field on its back."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
import faces
from hero import leaf, bake, _one, ear
from hand import WHITE, cmap, paint_on, part, face, brow, pipe, lump, sheet, finish, cols_of
from hand3 import on, mouth
from hand14 import lathe
from hand26 import jleg
from hand27 import smile

def keep(M): M.keep=getattr(M,"keep",[])+[len(M.c)]

def cisternel(b,s,J,M,rng):
    sea,cream,coral=cols_of(b); aqua=hexc("#9adce6"); teal=hexc("#14706e"); pearl=mix(cream,aqua,.3); dk=mix(teal,hexc("#04100e"),.5); moss=hexc("#5f9a44")
    wh=_one(M,"head"); wr=_one(M,"root"); wc=_one(M,"chest"); H=V(0,.74,-.50)
    s.ell(V(0,.34,.10),V(.38,.20,.48),"root","body",.10); s.cone(V(0,.34,-.26),H,.24,.25,"neck","body",.10); s.ell(H,V(.36,.28,.27),"head","body",.08)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,sea); c=paint_on(c,smooth(-.45,-.15,z)*smooth(.30,.48,y),teal); c=paint_on(c,smooth(.28,.20,y),cream)
        return paint_on(c,smooth(1.,.8,np.sqrt((x/.27)**2+((y-.67)/.19)**2))*smooth(-.62,-.70,z),cream)
    m=bake(M,s,1100,.022,colour); skin=faces.Skin(s,m["v"],m["f"])
    for i in range(8):     # eight arms, thick as columns
        u,l=_one(M,f"leg{i}u"),_one(M,f"leg{i}l"); a=(i+.5)*np.pi/4; d=V(np.sin(a),0,np.cos(a)*1.15)
        pipe(M,[d*.20+V(0,.40,.08),d*.48+V(0,.34,.08),d*.60+V(0,.10,.08),d*.68+V(0,.055,.08),d*.80+V(0,.10,.08)],[.13,.12,.105,.075,.02],lambda p,u=u,l=l,d=d:u if np.dot(p,d)<.45 else l,(sea,sea,teal),6,line=1.0,rings=10)
    C=V(0,0,.46)
    for y,R in((.32,.50),(.62,.34),(.88,.20)):      # three fluted basins on one stem
        keep(M); lathe(M,C,((R*.32,y),(R*.55,y+.05),(R*.90,y+.12),(R,y+.20)),lambda t,u,p:mix(pearl,WHITE,.3) if int(u*28)%2 else mix(sea,pearl,.45),wr,18,0.,.035,lambda t,u,p:mix(teal,aqua,t),line=1.0)
        keep(M); pipe(M,[C+V(np.cos(a)*R,y+.20,np.sin(a)*R) for a in np.linspace(0,2*np.pi,17)],[.034]*17,lambda p:wr,(WHITE*.95,pearl),4,line=1.0,rings=18)
        keep(M); lathe(M,C,((.02,y+.16),(R*.90,y+.18)),lambda t,u,p:aqua,wr,14,0.,.004,line=0,glow=.3)
        for a in(.6,2.5,3.9,5.6):      # still ribbons of water falling from tier to tier
            d=V(np.cos(a),0,np.sin(a)); p=C+d*R+V(0,y+.19,0)
            keep(M); pipe(M,[p,p+d*.08+V(0,-.05,0),p+d*.11+V(0,-.24,0)],[.046,.036,.022],lambda x:wr,(WHITE,aqua),4,glow=.35,flut=.2,line=.5,rings=5)
    keep(M); pipe(M,[C+V(0,.34,0),C+V(0,.94,0)],[.12,.075],lambda p:wr,(teal,sea),8,line=1.0,rings=4)
    keep(M); lump(M,C+V(0,1.14,0),V(.06,.09,.06),V(0,1,0),coral,wr,rng,8,6,.0,.8,.4)
    for i in range(9):     # the mossy lip the rider sits on
        a=(i-4)*.30; keep(M); lump(M,V(np.sin(a)*.30,.90+.02*(i%2),-.14-np.cos(a)*.14),V(.085,.060,.080),V(0,1,0),mix(moss,hexc("#a8d860"),(i%3)/3),wc,rng,7,4,.16,.8)
    keep(M); lump(M,V(0,.80,-.10),V(.27,.14,.27),V(0,1,0),moss,wc,rng,10,6,.08,.8)     # the cushion of moss she grows for a rider
    for q in(-1,1):
        p=[H+V(q*.15,.22,-.02),H+V(q*.34,.50,-.08),H+V(q*.56,.56,-.14),H+V(q*.68,.42,-.16)]
        pipe(M,p,[.050,.032,.022,.018],lambda x:wh,(teal,sea),5,line=.9,rings=10); keep(M); lump(M,p[-1],V(.070,.070,.070),V(0,1,0),coral,wh,rng,8,6,.0,1.0,.3)
    pts=face(M,s,skin,H,.118,teal,"bright",aim=(.47,.10,-.88),lidc=mix(sea,teal,.5))
    for p in pts: brow(M,skin,p,.118,teal,-.12,H,1.42)
    smile(M,s,skin,H,-.12,.30,dk,1.1,.012)
    finish(M,s,low=.3,stroke=.35)

def granavel(b,s,J,M,rng):
    moss,cream,straw=cols_of(b); clover=hexc("#f2709c"); dk=mix(moss,hexc("#0a1404"),.6); deep=mix(moss,hexc("#12301c"),.4); stone=hexc("#a9a396"); soil=hexc("#7a5230"); pump=hexc("#f08a24")
    wh=_one(M,"head"); wc=_one(M,"chest"); wr=_one(M,"root"); H=J["head"]+V(0,.05,-.04)
    s.ell(V(0,.60,.22),V(.46,.36,.48),"root","body",.12); s.ell(V(0,.66,-.20),V(.44,.36,.36),"chest","body",.12); s.cone(V(0,.68,-.40),H,.24,.22,"neck","body",.09); s.ell(H,V(.29,.26,.24),"head","body",.07)
    s.ell(H+V(0,-.07,-.19),V(.15,.11,.11),"head","snout",.05)
    for i in range(4):
        u,l=f"leg{i}u",f"leg{i}l"; hip=J[u]; q=np.sign(hip[0]); ft=V(q*.44,.10,hip[2]); jleg(s,u,l,hip,J[l],ft,.20,.14,.13,names=("body","body","body")); s.ell(ft+V(0,-.02,-.04),V(.17,.09,.19),l,"foot",.03)
    def colour(v,n,m):
        x,y,z=v[:,0],v[:,1],v[:,2]; c=cmap(m,moss); c=paint_on(c,smooth(-.1,-.5,n[:,1])*smooth(.75,.55,y),cream); c=paint_on(c,part(m,"snout"),cream)
        return paint_on(c,part(m,"foot"),deep)
    m=bake(M,s,1300,.024,colour); skin=faces.Skin(s,m["v"],m["f"])
    def stones(y,z,rx,rz,gap):
        for a in np.linspace(0,2*np.pi,15,endpoint=False):
            if gap and np.cos(a)<-.75: continue
            keep(M); lump(M,V(np.sin(a)*rx,y+rng.uniform(-.015,.015),z+np.cos(a)*rz),V(.092,.065,.076),V(0,1,0),mix(stone,soil,rng.uniform(0,.3)),wr,rng,6,4,.2,.9)
    for y,z,rx,rz,gap in((.94,.22,.46,.46,True),(1.02,.50,.24,.20,False)):     # two terraces held by dry stone
        keep(M); lump(M,V(0,y-.05,z),V(rx*.96,.11,rz*.96),V(0,1,0),soil,wr,rng,13,6,.05,.6); stones(y,z,rx,rz,gap)
    for x,y,z,L in((-.10,1.06,.54,.24),(.10,1.07,.56,.28),(.0,1.06,.44,.20),(-.33,.98,.46,.20),(.31,.98,.50,.20)):     # sheaves
        p=V(x,y,z)
        for k in(-2,-1,0,1,2): leaf(M,p,norm(V(k*.22,1,rng.uniform(-.2,.2))),V(0,0,-1),L,.040,wr,mix(straw,soil,.3),straw,soil,flut=.3,droop=.02)
        keep(M); pipe(M,[p+V(-.035,L*.3,0),p+V(.035,L*.3,0)],[.030,.030],lambda q_:wr,(clover,clover),5,rings=2)
    for x,y,z,r in((.34,1.02,.14,.10),(-.35,1.00,.12,.085),(.02,.98,.68,.11),(.14,1.08,.40,.06)):
        keep(M); lump(M,V(x,y,z),V(r,r*.78,r),V(0,1,0),pump,wr,rng,9,6,.08,1.0); keep(M); M.crystal(V(x,y+r*.6,z),V(.2,1,0),r*.6,r*.18,"root",deep,moss,0,4)
    keep(M); lump(M,V(0,1.06,-.16),V(.24,.11,.24),V(0,1,0),straw,wc,rng,10,6,.07,.8)     # a straw cushion in the gap of the wall
    for k in range(11):     # the straw hood over the brow
        a=(k/10-.5)*4.2; d=V(np.sin(a),0,-np.cos(a)); leaf(M,H+V(0,.23,0)+d*.06,norm(d+V(0,-.10,0)),V(0,1,0),.36,.09,wh,mix(straw,soil,.25),straw,soil,flut=.1,droop=.14)
    keep(M); lump(M,H+V(0,.25,0),V(.20,.11,.20),V(0,1,0),straw,wh,rng,10,6,.08,.8)
    for q in(-1,1): ear(M,wh,H+V(q*.18,.21,.05),V(q*.9,1,.2),V(0,0,-1),.38,.09,moss,mix(clover,cream,.45),deep)
    for p,w in((V(-.42,.92,-.14),wc),(V(.42,.92,-.14),wc),(V(-.20,1.00,-.30),wc),(H+V(.20,.21,-.15),wh)):
        for j in range(5): a=j*1.2566; keep(M); lump(M,p+V(np.cos(a)*.042,0,np.sin(a)*.042),V(.038,.022,.038),V(0,1,0),clover,w,rng,6,3,.0,.5)
        keep(M); lump(M,p+V(0,.016,0),V(.028,.024,.028),V(0,1,0),straw,w,rng,6,4,.0,.6)
    pts=face(M,s,skin,H,.092,hexc("#7a4a1a"),"gentle",aim=(.48,.14,-.86),lidc=dk)
    for p in pts: brow(M,skin,p,.092,dk,-.06,H,1.18)
    lump(M,H+V(0,-.05,-.31),V(.050,.036,.030),V(0,0,-1),dk,wh,rng,8,5,.0,.8)
    mouth(M,skin,on(s,H+V(0,-.10,-.10),norm(V(0,-.4,-1))),.055,.022,"head",dk,hexc("#40101c"),clover)
    finish(M,s,low=.3,stroke=.4)

HAND=dict(cisternel=cisternel,granavel=granavel)
