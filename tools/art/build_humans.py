#!/usr/bin/env python3
"""Bakes the Warden and the villagers to assets/props/<name>.glb. Usage: build_humans.py [name ...]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from build_props import OUT, X
from sculpt import *
from locks import lock, add, catmull
import faces, paint
from human_head import BONES, HC, mul, rig, piece, head, hairdo, beard

def weights(s,pts):
    """the same soft-min skinning bake() uses, for hand-built pieces"""
    names=list(s.bones); D=np.stack([q.d(pts) for q in s.prims],1); W=np.exp(-(D-D.min(1,keepdims=True))/.028); B=np.zeros((len(pts),len(names)))
    for j,q in enumerate(s.prims): B[:,names.index(q.bone)]+=W[:,j]
    return B

def solid(M,s,tris,cell,color,shade=.0):
    return piece(M,s,tris,cell,lambda v,n,P: np.clip(np.tile(color,(len(v),1))*(1+shade*n[:,1:2]),0,1))

def wrap(M,s,a,b,ts,angles,off,col,skin=None,flare=None,closed=False,reach=.42,thick=.0,edge=None):
    """a sleeve of cloth laid around sculpt s along the axis a->b: vests, belts, cuffs, skirts.
    angles: 0 = front (-Z), pi/2 = +X. off and flare may be functions of (i, angle)."""
    a,b=np.asarray(a,float),np.asarray(b,float); ax=norm(b-a); fw=norm(V(0,0,-1)-ax*np.dot(V(0,0,-1),ax)); sd=V(1,0,0); sd=norm(sd-ax*np.dot(sd,ax)-fw*np.dot(sd,fw))
    P=[];N=[];C=[]; na=len(angles)
    for i,t in enumerate(ts):
        o=a+(b-a)*t
        for g in angles:
            d=fw*np.cos(g)+sd*np.sin(g); p=s.surf(o,d,reach); k=off(i,g) if callable(off) else off; r=np.dot(p-o,d)+k
            if flare: r=flare(i,g,r)
            P.append(o+d*r); N.append(d); C.append(col(i,g) if callable(col) else col)
    P=np.array(P); F=[]
    for i in range(len(ts)-1):
        for k in range(na if closed else na-1):
            q,r=i*na+k,i*na+(k+1)%na; F+=[(q,r,q+na),(r,r+na,q+na)]
    N=np.array(N); F=np.array(F); w=weights(skin or s,P)
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=np.einsum("ij,ij->i",fn,N[F].mean(1))<0; F[bad]=F[bad][:,::-1]
    M.add(P,F,N,np.array(C),(0,0),w=w)
    if edge is not None:   # piping along the two open ends
        for row in ([P[i*na] for i in range(len(ts))],[P[i*na+na-1] for i in range(len(ts))]):
            tube(M,s,row,[edge[1]]*len(row),edge[0],skin,4)
    return P.reshape(len(ts),na,3)

def tube(M,s,pts,rads,col,skin=None,sides=5,bone=None):
    k=Mesh(["root"]); k.tube(pts,rads,"root",col,col,sides); v,n,c,uv,_,_,f=k.arrays()
    if bone: M.add(v,f,n,c,uv,bone)
    else: M.add(v,f,n,c,uv,w=weights(skin or s,v))

def pad(M,c,half,col,bone,p=4.,seg=12,ring=8,col2=None,yaw=0.,pitch=0.):
    """a rounded box (bags, pouches, buckles)"""
    seg=max(6,int(round(seg*.62))); ring=max(3,int(ring*.62)); c=np.asarray(c,float); h=np.asarray(half,float); P=[];N=[];C=[]
    cy,sy,cx,sx=np.cos(yaw),np.sin(yaw),np.cos(pitch),np.sin(pitch); R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    for i in range(ring+1):
        a=np.pi*i/ring
        for k in range(seg):
            b=2*np.pi*(k+.5)/seg; o=V(np.sin(a)*np.cos(b),np.cos(a),np.sin(a)*np.sin(b)); r=(np.sum(np.abs(o)**p))**(-1/p); q=o*r
            P.append(c+R@(q*h)); N.append(R@norm(np.sign(q)*np.abs(q)**(p-1)/h)); C.append(mix(col,col2 if col2 is not None else col,i/ring))
    F=[]
    for i in range(ring):
        for k in range(seg):
            x,y=i*seg+k,i*seg+(k+1)%seg; F+=[(x,y,x+seg),(y,y+seg,x+seg)]
    P=np.array(P); M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0),bone)

# ------------------------------------------------------------------ body
def hand(M,q,i,skin,glove,size=1.):
    k0=len(M.v); s=rig(); b=f"hand{i}"; w=V(q*.224,.862,-.008)
    s.ell(w+V(0,-.026,-.004),V(.021,.040,.033),b,"glove",.014)
    for k,z in enumerate((-.027,-.009,.009,.025)):
        a=w+V(0,-.052,z); m=a+V(-q*.004,-.030+.004*abs(k-1),-.001); e=m+V(-q*.016,-.018,0)
        s.cone(a,m,.0105,.0095,b,"glove" if glove is not None else "skin",.006); s.cone(m,e,.0095,.0082,b,"skin",.004)
    t=w+V(-q*.006,-.014,-.030); s.cone(t,t+V(-q*.010,-.030,-.014),.0135,.011,b,"glove",.01); s.cone(t+V(-q*.010,-.030,-.014),t+V(-q*.016,-.052,-.012),.0105,.0088,b,"skin",.004)
    piece(M,s,170,.0048,lambda v,n,P: np.where((P=="glove")[:,None],glove if glove is not None else skin,skin))
    for j in range(k0,len(M.v)): M.v[j]=w+(M.v[j]-w)*size

def arms(M,o):
    sk=o["skin"]; sh=o["shirt"]; under=o.get("under"); w=o.get("bulk",1.); glove=o.get("glove")
    for i,q in enumerate((-1,1)):
        sho,elb,wri=V(q*.178,1.345,0),V(q*.212,1.10,.012),V(q*.224,.868,-.006)
        short=o.get("short"); s=rig(); s.ell(sho+V(q*.004,-.014,0),V((.052 if short else .058)*w,.064,.058*w),f"arm{i}","sleeve",.03)
        if short: s.cone(sho+V(0,-.02,0),mix(sho,elb,.42),.049*w,.047*w,f"arm{i}","sleeve",.03)
        else: s.cone(sho+V(0,-.02,0),elb+V(0,.02,0),.052*w,.043*w,f"arm{i}","sleeve",.03)
        s.ell(sho+V(-q*.034,.004,0),V(.044,.042,.048),f"coll{i}","sleeve",.04)
        solid(M,s,180,.011,sh)
        f=rig(); f.cone(elb,mix(elb,wri,.4),.0345*w,.040*w,f"arm{i}b","a",.02); f.cone(mix(elb,wri,.4),wri,.040*w,.024*w,f"arm{i}b","b",.02); f.cone(elb+V(0,.05,0),elb,.040*w,.036*w,f"arm{i}","c",.015)
        if short:
            u=rig(); u.cone(sho,elb,.041*w,.036*w,f"arm{i}","u",.02); u.cone(elb,wri,.036*w,.03*w,f"arm{i}b","u",.02)
            tube(M,u,[mix(sho,elb,t) for t in(.30,.50,.62,.76,.90,1.02,1.10)],np.array([.034,.040,.0375,.041,.0365,.038,.036])*w,mul(under,.96),sides=9)
        tube(M,f,[mix(elb,wri,t)+(V(0,.035,0) if t<0 else 0) for t in(-.02,.0,.2,.42,.68,.88,1.04)],np.array([.026,.036,.040,.039,.031,.024,.022])*w,under if under is not None else sk,sides=8)
        g=[2*np.pi*k/10 for k in range(10)]
        # rolled cuff above the elbow
        if short:   # the sleeve opens wide and ends in a leather hem
            wrap(M,s,sho,elb,[.16,.34,.50,.64],g,lambda k,a:(.004,.011,.020,.031)[k]+.004*np.cos(3*a+k),lambda k,a:mul(sh,(1.0,1.03,.98,.9)[k]),s,closed=True)
            wrap(M,s,sho,elb,[.605,.63,.695,.705],g,lambda k,a:(.026,.037,.039,.010)[k]+.004*np.cos(3*a+3),lambda k,a:mul(o.get("vtrim",mul(sh,.7)),(.9,1.1,1.0,.5)[k]),s,closed=True)
        else: wrap(M,s,sho,elb,[.70,.76,.84,.90],g,lambda k,a:(.008,.022,.021,.007)[k],lambda k,a:mul(sh,(.86,1.06,1.0,.8)[k]),f,closed=True)
        if o.get("bracer") is not None:
            br=o["bracer"]
            wrap(M,f,elb,wri,[.24,.28,.58,.90,.95],g,lambda k,a:((.004,.021,.015,.012,.002) if short else (.001,.008,.008,.007,.001))[k],lambda k,a:mul(br,(.8,1.05,1.0,.95,.75)[k]),f,closed=True)
            for t in(.42,.76): wrap(M,f,elb,wri,[t-.03,t+.03],g,.0215 if short else .0115,mul(br,.6),f,closed=True)
            pad(M,f.surf(mix(elb,wri,t),V(q,0,-.25))+V(q*(.02 if short else .01),0,-.002),V(.006,.012,.009),X("#c8a050"),f"arm{i}b",3,8,4)
        hand(M,q,i,sk,glove,1.24 if short else 1.)

def legs(M,o):
    pc=o["pants"]; w=o.get("bulk",1.)**.6*(.8 if o.get("robe") is not None else 1); boot=o["boot"]
    s=rig()
    s.ell(V(0,.935,.004),V(.132*w,.105,.098*w),"root","p",.04); s.cone(V(0,.95,0),V(0,.99,0),.112*w,.106*w,"root","p",.04)
    for i,q in enumerate((-1,1)):
        hip,knee,low=V(q*.082*w,.89,.004),V(q*.107,.49,-.012),V(q*.112,.315,.002)
        s.cone(hip,knee,.084*w,.054*w,f"leg{i}u","p",.035); s.cone(knee,low,.055*w,(.066 if o.get("adventurer") else .056)*w,f"leg{i}l","p",.03); s.ell(low+V(0,.02,0),V(.07*w,.042,.07*w)*(1. if o.get("adventurer") else .84),f"leg{i}l","p",.02)
        if o.get("adventurer"):
            s.ell(mix(hip,knee,.34)+V(q*.012,0,-.004),V(.083*w,.15,.088*w),f"leg{i}u","p",.04); s.ell(knee+V(0,.012,-.018),V(.054*w,.05,.050*w),f"leg{i}l","p",.03)
            s.ell(low+V(0,.058,.004),V(.081*w,.030,.083*w),f"leg{i}l","p",.012); s.ell(low+V(0,.102,.006),V(.074*w,.026,.076*w),f"leg{i}l","p",.016)
        s.ell(V(q*.07,.915,.05),V(.066*w,.072,.058*w),"root","p",.04)
    def cloth(v,n,P):
        k=1-.14*smooth(.02,.0,np.abs(v[:,0])-.006)*(v[:,1]<.86)
        if o.get("adventurer"):   # painted folds: behind the knee, under the seat, where the cloth bunches
            y,z=v[:,1],v[:,2]; back=smooth(-.02,.05,z)
            k=k*(1-.30*back*np.maximum(0,np.sin(y*120+np.abs(v[:,0])*22))*smooth(.075,.0,np.abs(y-.50)))*(1-.26*back*smooth(.022,.0,np.abs(y-.845+np.abs(v[:,0])*.30)))*(1-.34*smooth(.010,.0,np.abs(y-.392))-.30*smooth(.009,.0,np.abs(y-.436)))*(1+.10*smooth(.0,.05,np.abs(v[:,0])-.10))
        return np.tile(pc,(len(v),1))*k[:,None]
    piece(M,s,620 if o.get("adventurer") else 420,.0115,cloth)
    for i,q in enumerate((-1,1)):
        if o.get("adventurer") and q>0:   # a pouch strapped to the thigh
            t0,t1=V(q*.088,.79,.004),V(q*.094,.66,-.002); lt=o["belt"]; g=[2*np.pi*k/12 for k in range(12)]
            for y in(.745,.665): wrap(M,s,V(q*.093,y+.013,.002),V(q*.094,y-.013,.0),[0,.2,.8,1],g,lambda k,a:(.002,.009,.009,.002)[k],lambda k,a:mul(lt,(.7,1.0,.95,.7)[k]),s,closed=True,reach=.3)
            pad(M,V(q*.196*w,.70,.022),V(.026,.062,.044),mul(lt,1.16),f"leg{i}u",4,12,8,mul(lt,.86)); pad(M,V(q*.203*w,.742,.022),V(.028,.026,.049),mul(lt,1.36),f"leg{i}u",4,12,6); pad(M,V(q*.231*w,.722,.022),V(.006,.012,.009),X("#d8b058"),f"leg{i}u",3,8,4)
        elif o.get("cargo",True) and not o.get("adventurer"):
            y=.66; x=q*.172*w; pad(M,V(x,y,-.004),V(.019,.066,.048),mul(pc,1.12),f"leg{i}u",4,12,6); pad(M,V(x+q*.008,y+.055,-.004),V(.02,.019,.054),mul(pc,1.3),f"leg{i}u",4,12,4); pad(M,V(x+q*.028,y+.048,-.004),V(.005,.008,.008),X("#c8a050"),f"leg{i}u",3,8,4)
        b=rig(); ankle=V(q*.112,.095,.012)
        slim=1.02 if o.get("adventurer") else 1.; toe=-.022 if o.get("adventurer") else 0.
        b.cone(V(q*.112,.34,.002),V(q*.112,.22,.006),.064*w*slim,.052*w*slim,f"leg{i}l","shaft",.02); b.cone(V(q*.112,.22,.006),ankle,.052*w*slim,.046*w*slim,f"leg{i}l","shaft",.02)
        b.ell(V(q*.113,.064,-.006),V(.056*slim,.052,.072),f"foot{i}","foot",.03); b.cone(V(q*.113,.06,-.03),V(q*.117,.054,-.075),.055*slim,.050*slim,f"foot{i}","foot",.035); b.cone(V(q*.117,.054,-.080),V(q*.120,.048,-.11+toe),.050*slim,.045*slim,f"toe{i}","foot",.035); b.ell(V(q*.114,.026,-.005),V(.062*slim,.026,.092),f"foot{i}","sole",.012); b.ell(V(q*.117,.026,-.098+toe*.5),V(.064*slim,.026,.068-toe*.6),f"toe{i}","sole",.012)
        piece(M,b,220,.0095,lambda v,n,P: np.where((v[:,1]<.032)[:,None],mul(boot,.45),np.where((P=="foot")[:,None]&(v[:,2:3]<-.085),mul(boot,.82),boot))*(1+.1*n[:,1:2]))
        g=[2*np.pi*k/11 for k in range(11)]
        if o.get("adventurer"):   # a deep folded top, a little lower in front
            wrap(M,b,V(q*.112,.375,.002),V(q*.112,.215,.004),[0,.06,.45,.80,.84],g,lambda k,a:(.012,.028,.031,.033,.006)[k]+.004*np.cos(2*a),lambda k,a:mul(boot,(1.1,1.62,1.45,1.30,.6)[k]),closed=True)
        else: wrap(M,b,V(q*.112,.36,.002),V(q*.112,.26,.004),[0,.12,.55,.62],g,lambda k,a:(.006,.017,.013,.002)[k],lambda k,a:mul(boot,(1.45,1.3,1.18,.8)[k]),closed=True)
        for y in((.165,.115) if o.get("adventurer") else (.215,.125)):
            wrap(M,b,V(q*.112,y+.015,.006),V(q*.112,y-.015,.008),[0,1],g,.006,mul(boot,.6),closed=True)
            pad(M,b.surf(V(q*.112,y,.007),V(q,0,-.45))+V(q*.007,0,-.003),V(.007,.015,.012),X("#c8a050"),f"leg{i}l",3,8,4)

def torso(M,o):
    sh=o["shirt"]; w=o.get("bulk",1.); male=o.get("male",True)
    s=rig()
    s.ell(V(0,1.265,.004),V(.147*w,.145,.104*w**.6),"chest","s",.055); s.ell(V(0,1.10,.004),V((.104 if not male else .114)*w,.12,.084*w),"spine","s",.06)
    s.cone(V(0,1.0,.004),V(0,1.1,.004),.110*w,.098*w,"root","s",.05)
    for i,q in enumerate((-1,1)): s.cone(V(q*.030,1.428,.016),V(q*.146,1.346,.010),.046,.056,f"coll{i}","s",.045)      # the shoulders slope down from the neck
    if male:
        for q in(-1,1): s.ell(V(q*.058*w,1.300,-.040*w**.6),V(.064,.050,.046),"chest","s",.05)
    if not male:
        for q in(-1,1): s.ell(V(q*.05,1.25,-.052),V(.052,.05,.05),"chest","s",.045)
    solid(M,s,480,.011,sh,.06)
    return s

def collar(M,s,o,col):
    """a soft folded collar or scarf"""
    def ring(y,rx,rz,dip,n=13): return [V(np.sin(a)*rx,y-dip*max(0,np.cos(a))**3,.012-np.cos(a)*rz) for a in np.linspace(-np.pi-.22,np.pi+.22,n)]      # the ends overlap at the nape, so no seam shows
    fz=1.06*o.get("bulk",1.)**.75
    if o.get("scarf"): tube(M,s,ring(1.447,.058,.064,.028),[.023]*13,col,bone="chest",sides=5)
    else:      # a tall collar, folded over: high at the nape, open at the throat
        tube(M,s,ring(1.474,.062,.066,.052),[.022]*13,mul(col,.94),bone="chest",sides=6); tube(M,s,ring(1.446,.082,.086,.052),[.026]*13,col,bone="chest",sides=6)
    if o.get("scarf"):
        tube(M,s,ring(1.425,.078,.082,.045),[.027]*13,mul(col,.88),bone="chest",sides=5)
        for dx,L in(() if o.get("outfit") in("elder","healer") else ((-.02,.2),(.035,.15))): lock(M,(V(dx,1.385,-.086*fz),V(dx*1.3,1.33,-.129*fz),V(dx*1.8,1.33-L*.6,-.128*fz),V(dx*2.6,1.33-L,-.124*fz)),.032,V(0,0,-1),"chest",(mul(col,.82),col,mul(col,1.08)),0,.12,"fur",rings=6,th=.22)
    else:
        for q in(-1,1): lock(M,(V(q*.030,1.436,-.056),V(q*.060,1.426,-.098),V(q*.070,1.392,-.118),V(q*.060,1.352,-.122)),.042,V(q*.2,.3,-1),"chest",(col,mul(col,1.02),mul(col,1.04)),0,0,"petal",rings=6,th=.10,line=(.25,.5))

def vest(M,s,o):
    ve=o["vest"]; trim=o.get("vtrim",mul(ve,.6))
    open_=[.58,.56,.52,.44,.36,.34,.5,.75]; ys=[.99,1.05,1.12,1.19,1.26,1.33,1.385,1.42]
    pts=[]; na=15
    for i,(y,op) in enumerate(zip(ys,open_)):
        pass
    a=V(0,.99,.006); b=V(0,1.42,.01); ts=[(y-.99)/.43 for y in ys]
    P=[];N=[];C=[]; 
    for i,y in enumerate(ys):
        for g in np.linspace(open_[i],2*np.pi-open_[i],na):
            d=V(np.sin(g),0,-np.cos(g)); o_=V(0,y,.008)
            p=s.surf(o_,d,.45); r=np.dot(p-o_,d)
            if i>=6: r=min(r,(.17 if i==6 else .085)/max(.55,abs(d[0])+.55*abs(d[2])))
            P.append(o_+d*(r+(.020 if i<6 else .019))); N.append(d); C.append(mul(ve,(.74,.92,1.0,1.02,1.05,1.08,1.1,1.02)[i]))
    P=np.array(P);F=[]
    for i in range(len(ys)-1):
        for k in range(na-1): q=i*na+k; F+=[(q,q+1,q+na),(q+1,q+na+1,q+na)]
    M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0),w=weights(s,P))
    for k in(0,na-1): tube(M,s,[P[i*na+k] for i in range(len(ys))],[.009]*len(ys),trim,sides=3)
    tube(M,s,[P[k] for k in range(na)],[.008]*na,trim,sides=3)
    for y in(1.07,1.15,1.23): p=s.surf(V(0,y,.008),V(np.sin(-.5),0,-np.cos(-.5))); pad(M,p+V(-.004,0,-.02),V(.009,.009,.006),X("#c8a050"),"chest",2.4,8,4)

def belt(M,s,o,legs_s):
    lt=o["belt"]; g=[2*np.pi*k/13 for k in range(13)]; w=o.get("bulk",1.)
    core=rig(); rb=o.get("robe") is not None; core.ell(V(0,.975,.004),V((.158 if rb else .116)*w,.1,(.118 if rb else .09)*w),"root","p",.04); rb or core.cone(V(0,.95,.004),V(0,1.04,.004),.115*w,.108*w,"root","p",.04)
    wrap(M,core,V(0,.955,.006),V(0,1.02,.006),[0,.1,.9,1],g,lambda k,a:(.006,.019,.019,.006)[k],lambda k,a:mul(lt,(.7,1.0,1.06,.75)[k]),closed=True)
    pad(M,V(0,.988,-.116*w),V(.030,.028,.01),X("#e0b858"),"root",4,12,6); pad(M,V(0,.988,-.124*w),V(.016,.014,.006),mul(lt,.55),"root",4,8,4)
    if o.get("adventurer"):
        sl=lambda i,a:(.006,.020,.020,.006)[i]; tilt=[V(0,.90,.006),V(0,.945,.006)]
        P=[]; core2=core
        for g_ in np.linspace(0,2*np.pi,15): d=V(np.sin(g_),0,-np.cos(g_)); y=.945-.035*np.sin(g_); P.append(core.surf(V(0,y,.006),d)+d*.020)
        tube(M,s,P,[.014]*len(P),mul(lt,.72),bone="root",sides=4)
    for ang,sc in(((1.0,1.18),(-1.0,1.0),(-2.35,1.10),(2.05,1.22),(2.95,.92)) if o.get("adventurer") else ((.95,1.0),(-1.0,.85),(-2.05,.95),(2.2,.8))):
        d=V(np.sin(ang),0,-np.cos(ang)); p=core.surf(V(0,.935,.006),d)+d*.042
        pad(M,p,V(.036,.047,.024)*sc,mul(lt,1.14),"root",4,12,6,mul(lt,.82),yaw=-ang+np.pi)
        pad(M,p+d*.006+V(0,.030*sc,0),V(.04,.022,.027)*sc,mul(lt,1.32),"root",4,12,4,yaw=-ang+np.pi)
        pad(M,p+d*.033*sc+V(0,.018*sc,0),V(.008,.009,.006),X("#c8a050"),"root",2.5,8,4,yaw=-ang+np.pi)

def backpack(M,s,o):
    k0=len(M.v)
    lt=o["pack"]; dk=mul(lt,.56); hi=mul(lt,1.24); brass=X("#e0b858")
    pad(M,V(0,1.165,.185),V(.128,.180,.084),lt,"chest",3.4,20,12,mul(lt,.76))
    pad(M,V(0,1.300,.190),V(.138,.060,.094),hi,"chest",3.4,18,8,mul(lt,1.04))                 # top flap
    pad(M,V(0,1.235,.272),V(.118,.046,.014),mul(lt,1.10),"chest",4,14,6,mul(lt,.98)); tube(M,s,[V(x,1.192+.004*abs(x)/.1,.283) for x in(-.112,-.05,0,.05,.112)],[.0065]*5,dk,bone="chest",sides=4)
    pad(M,V(0,1.075,.272),V(.088,.076,.030),mul(lt,.98),"chest",3.6,14,8,mul(lt,.74))         # front pocket
    pad(M,V(0,1.130,.286),V(.094,.034,.026),hi,"chest",3.6,14,6,mul(lt,1.08)); pad(M,V(0,1.112,.314),V(.012,.018,.006),brass,"chest",3,8,4)
    for q in(-1,1):
        tube(M,s,[V(q*.060,1.352,.215),V(q*.062,1.330,.278),V(q*.062,1.25,.292),V(q*.062,1.165,.290)],[.012]*4,dk,bone="chest",sides=4); pad(M,V(q*.062,1.205,.301),V(.017,.019,.006),brass,"chest",4,8,4); pad(M,V(q*.062,1.205,.305),V(.008,.010,.005),dk,"chest",4,8,4)
        pad(M,V(q*.140,1.095,.185),V(.034,.082,.058),mul(lt,.92),"chest",3.4,12,8,mul(lt,.70)); pad(M,V(q*.146,1.162,.185),V(.039,.028,.063),mul(lt,1.12),"chest",3.4,12,5,mul(lt,.98)); pad(M,V(q*.180,1.140,.185),V(.006,.014,.010),brass,"chest",3,8,4)
        # shoulder straps over to the chest
        path=[V(q*.10,1.33,.125),V(q*.112,1.425,.07),V(q*.115,1.445,.0),V(q*.118,1.40,-.082),V(q*.122,1.30,-.118),V(q*.128,1.19,-.105),V(q*.15,1.09,-.04),V(q*.13,1.05,.10)]
        tube(M,s,path,[.019]*len(path),dk,sides=4); pad(M,V(q*.123,1.29,-.137),V(.022,.018,.007),brass,"chest",4,8,4)
    if o.get("roll",True):
        rc=o.get("bedroll",X("#c4a672")); xs=(-.176,-.164,-.095,0,.095,.164,.176); rr=(.046,.072,.075,.073,.075,.072,.046)
        tube(M,s,[V(x,1.348,.19) for x in xs],rr,rc,bone="chest",sides=12)
        for q in(-1,1):
            tube(M,s,[V(q*.179,1.348+np.cos(a)*.058*(1-a/19),.19+np.sin(a)*.058*(1-a/19)) for a in np.linspace(0,14,22)],[.0055]*22,mul(rc,.66),bone="chest",sides=3)
            tube(M,s,[V(q*.09,1.348+np.cos(a)*.080,.19+np.sin(a)*.080) for a in np.linspace(0,6.29,11)],[.012]*11,dk,bone="chest",sides=4)
    for j in range(k0,len(M.v)):   # a full pack: it grows away from the back, the shoulder straps stay where they are
        v=M.v[j]; f=smooth(.09,.17,v[:,2]); M.v[j]=np.stack([v[:,0]*(1+.13*f),v[:,1]+(v[:,1]-1.06)*.09*f,v[:,2]+(v[:,2]-.10)*.12*f],1)

def satchel(M,s,o):
    lt=o["pack"]; path=[V(.14,1.41,.0),V(.085,1.33,-.118),V(-.03,1.18,-.106),V(-.13,1.02,-.108),V(-.18,.94,-.03)]
    def laid(pts):
        out=[]
        for p in catmull(pts,4):
            if p[1]>1.02 and p[1]<1.36: o_=V(0,p[1],.008); d=norm(V(p[0],0,p[2]-.008)); r=np.linalg.norm(p-o_); p=o_+d*max(r,np.dot(s.surf(o_,d,.45)-o_,d)+.034)
            elif p[1]>=1.36: p=p+V(0,.020,0)
            out.append(p)
        return out
    P=laid(path); tube(M,s,P,[.016]*len(P),mul(lt,.65),bone="chest"); P=laid([V(.14,1.41,.0),V(.08,1.33,.125),V(-.04,1.18,.118),V(-.18,.94,.02)]); tube(M,s,P,[.016]*len(P),mul(lt,.65),bone="chest")
    pad(M,V(-.19,.87,-.005),V(.045,.085,.095),lt,"root",3.6,14,8,mul(lt,.75)); pad(M,V(-.20,.92,-.005),V(.05,.038,.1),mul(lt,1.2),"root",3.6,14,6); pad(M,V(-.248,.895,-.005),V(.006,.013,.013),X("#d8b058"),"root",3,8,4)

def robe(M,legs_s,o):
    col=o["robe"]; trim=o.get("trim",mul(col,.65)); w=o.get("bulk",1.); g=[2*np.pi*k/28 for k in range(28)]
    core=rig(); core.cone(V(0,1.03,0),V(0,.9,0),.11*w,.135*w,"root","r",.05); core.cone(V(0,.9,0),V(0,.3,0),.135*w,.16,"root","r",.05)
    sk=rig(); sk.cone(V(0,1.05,0),V(0,.86,0),.11,.13,"root","r",.05)
    for i,q in enumerate((-1,1)): sk.cone(V(q*.11,.82,0),V(q*.12,.48,0),.09,.09,f"leg{i}u","r",.05); sk.cone(V(q*.12,.48,0),V(q*.13,.2,0),.09,.09,f"leg{i}l","r",.05)
    g=[2*np.pi*k/40 for k in range(40)]; ys=[1.02,.92,.78,.62,.46,.32,.235,.215,.17]
    # eight deep pleats that open towards the hem; the valleys are painted darker, the crests catch light
    pl=lambda i,a: np.cos(a*8+.5*np.sin(a*2))*min(1.,max(0,i-.6)/3.4)
    flare=lambda i,a,r:(.160,.176,.184,.194,.207,.222,.234,.238,.236)[i]*(w**.6)*(1+.095*pl(i,a))*(1-.14*np.sin(a)**2*(i<2))*(1-.24*np.cos(a)**2)
    def paint_(i,a):
        k=(1.05,1.04,1.0,.98,.95,.93,.9,.9,.7)[i]*(1+(.20 if pl(i,a)<0 else .12)*pl(i,a)); return mul(mix(col,trim,.0) if i<6 else trim,k*(1. if i<8 else .8))
    wrap(M,core,V(0,1.02,0),V(0,.17,0),[(1.02-y)/.85 for y in ys],g,0,paint_,sk,flare=flare,closed=True)

def apron(M,s,o):
    ap=o["apron"]; na=9; ys=[1.27,1.16,1.03,.96,.8,.62,.5]; half=[.085,.10,.125,.14,.15,.155,.15]; P=[];N=[];C=[]
    zs=[-.134,-.130,-.138,-.142,-.126,-.112,-.106]
    for i,y in enumerate(ys):
        for k in range(na):
            x=(k/(na-1)-.5)*2; P.append(V(x*half[i],y,zs[i]*o.get("bulk",1.)**.6+.075*x*x)); N.append(norm(V(x*.7,0,-1))); C.append(mul(ap,(1.1,1.02,.96,1.0,.96,.9,.72)[i]))
    P=np.array(P);F=[]
    for i in range(len(ys)-1):
        for k in range(na-1): q=i*na+k; F+=[(q,q+1,q+na),(q+1,q+na+1,q+na)]
    sk=rig(); sk.cone(V(0,1.35,0),V(0,1.1,0),.12,.11,"chest","a",.05); sk.cone(V(0,1.05,0),V(0,.86,0),.11,.13,"root","a",.05)
    for i,q in enumerate((-1,1)): sk.cone(V(q*.1,.82,0),V(q*.11,.48,0),.09,.08,f"leg{i}u","a",.05)
    M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(0,0),w=weights(sk,P))
    for q in(-1,1): tube(M,s,[V(q*.08,1.27,-.128),V(q*.075,1.40,-.09),V(q*.05,1.46,-.01),V(0,1.47,.06)],[.012]*4,mul(ap,.7),bone="chest")
    pad(M,V(0,.88,-.150*o.get("bulk",1.)**.6),V(.078,.052,.014),mul(ap,.82),"root",8,20,8)

def ring(M,c,R,r,col,bone,axis=(0,0,1),seg=12,sides=4,squash=1.):
    axis=norm(np.asarray(axis,float)); a=norm(np.cross(axis,V(.11,.95,.2))); b=np.cross(axis,a)
    M.tube([np.asarray(c)+a*np.cos(q)*R+b*np.sin(q)*R*squash for q in np.linspace(0,2*np.pi,seg+1)],[r]*(seg+1),bone,col,col,sides)

def mantle(M,col,trim,a0,a1,drop,wide,seg=20,fringe=False,back=0.):
    """a cape or shawl lying on the shoulders. a0..a1: angles covered, 0 = front; drop: how far it hangs"""
    rows=((1.468,.07,.076),(1.437,.168,.116),(1.380,wide+.012,.142),(1.385-drop*.55,wide*1.08,.156),(1.385-drop,wide*.98,.158+back))
    P=[];N=[];C=[]; na=seg+1
    for i,(y,rx,rz) in enumerate(rows):
        for k,g in enumerate(np.linspace(a0,a1,na)):
            fold=1+.06*np.cos(g*9)*(i/4)**2; hang=(.035*np.cos(g*4.5) if i==4 else 0)-(.11*max(0,-np.cos(g))**2 if i>2 else 0)
            z=np.cos(g); P.append(V(np.sin(g)*rx*fold,y+hang-(.03 if i<3 else 0)*max(0,z),.012-z*(rz*fold))); N.append(norm(V(np.sin(g),.5 if i<3 else .15,-z))); C.append(mul(col,(1.14,1.1,1.04,.95,.86)[i]))
    P=np.array(P); F=[]
    for i in range(len(rows)-1):
        for k in range(seg): q=i*na+k; F+=[(q,q+1,q+na),(q+1,q+na+1,q+na)]
    N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,C,(0,0),"chest")
    hem=[P[4*na+k]+N[4*na+k]*.006 for k in range(na)]
    M.tube(hem,[.011]*na,"chest",trim,trim,4)
    if a1-a0<6.2:
        for k in(0,seg): M.tube([P[i*na+k]+N[i*na+k]*.005 for i in range(5)],[.009]*5,"chest",trim,trim,4)
    if fringe:
        for k in range(1,na,2): M.tube([hem[k],hem[k]+V(0,-.05,0)],[.008,.003],"chest",trim,mul(trim,1.15),3)

def outfit_elder(M,o):
    wool=X("#8e4a3c"); gold=X("#e4c070"); wood=X("#7a5234"); brass=X("#e0b858")
    mantle(M,wool,gold,-np.pi,np.pi,.27,.255,24,True,.02)
    ring(M,V(0,1.335,-.138),.024,.008,brass,"chest"); M.ball(V(0,1.335,-.138),V(.018,.018,.01),"chest",X("#4fb8b0"),.4,8,5)
    for q in(-1,1):   # round spectacles
        ring(M,V(q*.045,1.588,-.129),.027,.0036,brass,"head",seg=14)
        M.tube([V(q*.072,1.59,-.125),V(q*.107,1.596,-.07),V(q*.112,1.585,.0)],[.0032]*3,"head",brass,brass,4)
        for a in(0,1): faces.stroke(M,o["_skin"],[V(q*(.072+.008*i),1.579-.006*a-i*.004*(1+a*1.5),-.108) for i in range(3)],V(q*.4,0,-1),.0016,"head",mul(o["skin"],.72),.003)
    M.tube([V(-.02,1.70,.17),V(.075,1.625,.085)],[.008,.008],"head",wood,wood,5); M.ball(V(-.028,1.706,.176),.022,"head",X("#4fb8b0"),.3,8,5)
    # a crooked staff across her back, with a little lamp
    M.tube([V(.24,.34,.20),V(.12,.8,.215),V(.02,1.2,.215),V(-.14,1.62,.20),V(-.20,1.80,.19),V(-.29,1.87,.18),V(-.37,1.82,.18),V(-.36,1.73,.18)],[.018,.022,.023,.023,.026,.024,.02,.014],"chest",wood,mul(wood,1.25),7)
    lamp=V(-.36,1.62,.18); M.tube([V(-.36,1.73,.18),lamp+V(0,.055,0)],[.004,.004],"chest",brass,brass,3)
    M.ball(lamp,V(.042,.05,.042),"chest",X("#ffd98a"),.9,10,7)
    for dy in(.052,-.052): ring(M,lamp+V(0,dy,0),.03,.009,brass,"chest",(0,1,0),10,4)

def outfit_smith(M,o):
    lea=X("#6b4028"); iron=X("#59606c"); brass=X("#d8a850"); h=o["hair"]
    for q in(-1,1):   # thick sideburns cover the edge of the cropped hair
        M.tube([V(q*.106,1.60,-.040),V(q*.110,1.565,-.040),V(q*.102,1.535,-.050),V(q*.080,1.51,-.068)],[.007,.011,.015,.010],"head",mul(h,.92),h,7,ridges=.3)
    for q in(-1,1):   # goggles pushed up on the brow
        c=V(q*.043,1.690,-.122); ring(M,c,.027,.009,brass,"head",(q*.25,.45,-1),12,5); M.ball(c+V(0,.000,-.002),V(.022,.022,.012),"head",X("#7fc8d8"),.25,8,5)
    M.tube([V(np.sin(a)*.134,1.688-.03*(1-np.cos(a))*.5,.012-np.cos(a)*.136) for a in np.linspace(.5,2*np.pi-.5,19)],[.010]*19,"head",lea,lea,4)
    for q in(-1,1): M.tube([V(q*.03,1.47,-.12),V(q*.045,1.41,-.135),V(q*.038,1.36,-.142),V(q*.045,1.31,-.145)],[.026,.022,.017,.008],"head",h,mul(h,1.15),7,ridges=.45); ring(M,V(q*.04,1.385,-.14),.02,.006,brass,"head",(0,1,0),8,4)
    for k,(dy,r) in enumerate(((0,1.0),(-.04,.93),(-.076,.82))):   # a layered leather pauldron on the hammer shoulder's partner
        pad(M,V(-.232-.014*k,1.402+dy,.0),V(.072*r,.028,.095*r),mul(lea,1.15-.12*k),"arm0",2.6,14,8)
    for x in(-.26,-.205,-.232): pad(M,V(x-.006,1.425,-.052 if x!=-.232 else .06),V(.012,.012,.012),brass,"arm0",2,8,4)
    for q in(-1,1):   # long tongs and a file at the back of the belt
        M.tube([V(q*.09,1.16,.135),V(.0,.93,.15),V(-q*.055,.76,.155),V(-q*.02,.66,.155)],[.011,.014,.012,.008],"root",iron,mul(iron,1.3),6); ring(M,V(q*.09,1.19,.135),.026,.008,iron,"root",(0,0,1),10,4)
    M.ball(V(0,.93,.158),.017,"root",brass,0,8,5)

def outfit_scout(M,o):
    cloak=X("#2f6650"); trim=X("#e0b354"); wood=X("#8a5a34"); red=X("#d8583a")
    mantle(M,cloak,trim,.55,5.0,.52,.262,18,False,.05)          # thrown back off her drawing arm
    pad(M,V(0,1.39,.135),V(.085,.07,.045),mul(cloak,.85),"chest",2.3,12,8)   # the hood lying down
    ring(M,V(.07,1.435,-.075),.02,.008,X("#e0b354"),"chest")
    bow=[V(-.34,.62,.19),V(-.30,.80,.235),V(-.14,1.02,.23),V(0,1.17,.215),V(.14,1.34,.23),V(.28,1.58,.235),V(.30,1.76,.19)]
    M.tube(bow,[.008,.015,.022,.025,.022,.015,.008],"chest",wood,mul(wood,1.3),7); M.tube([bow[0],bow[-1]],[.0035,.0035],"chest",X("#f0e8d8"),X("#f0e8d8"),3)
    a,b=V(.14,.92,.205),V(-.13,1.43,.215); M.tube([a,a*.9+b*.1,a*.15+b*.85,b],[.035,.052,.058,.062],"chest",X("#8c5a3a"),X("#a8704a"),10)
    d=norm(b-a)
    for k,(x,z) in enumerate(((-.025,0),(.02,.018),(.012,-.02),(-.005,.03))):
        p=b+V(x,x*.4,z); e=p+d*(.13+.02*(k%2)); M.tube([p-d*.05,e],[.006,.006],"chest",wood,wood,4)
        for side in(V(1,.5,0),V(-1,-.5,0),V(0,0,1)): M.blade(e-d*.07,norm(d+side*.2),norm(side),.09,.022,"chest",red,mul(red,1.25),0,0,curl=.0,th=.15,rings=3,shape="feather")
    M.blade(V(.075,1.70,.045),norm(V(.5,.75,.5)),V(0,0,-1),.2,.035,"head",X("#f4efe0"),red,0,.2,curl=-.15,th=.12,rings=5,shape="feather")

def outfit_healer(M,o):
    wick=X("#c69a5a"); dark=mul(wick,.66); cloth=X("#5f8a5a"); c=V(0,1.02,.235)
    # a herb basket on his back, higher than his shoulders with what grows out of it
    prof=((.085,0),(.115,.05),(.135,.17),(.148,.31),(.155,.385))
    for i in range(len(prof)-1):
        (r0,h0),(r1,h1)=prof[i],prof[i+1]; M.tube([c+V(0,h0,0),c+V(0,h1,0)],[r0,r1],"chest",mul(wick,1.0 if i%2 else .84),mul(wick,1.08 if i%2 else .9),14)
    for r,h in((.117,.05),(.137,.17),(.157,.385)): ring(M,c+V(0,h,0),r,.013,dark,"chest",(0,1,0),18,5)
    rng=np.random.default_rng(3); top=c+V(0,.39,0)
    for k in range(11):
        a=k*2.4; rr=.04+.09*rng.random(); p=top+V(np.cos(a)*rr,-.03,np.sin(a)*rr); g=X(("#6f9f44","#8fbf52","#4f8a4a")[k%3])
        M.blade(p,norm(V(np.cos(a)*.5,1,np.sin(a)*.35+.1)),norm(V(np.cos(a),.2,np.sin(a))),.15+.09*rng.random(),.04,"chest",g,mul(g,1.3),0,.35,curl=.18,th=.12,rings=4,shape="leaf")
    for k,(x,y,z,col) in enumerate(((-.09,.14,.02,"#f2f0ff"),(.08,.18,.0,"#ffcf58"),(.01,.21,.06,"#ff86a8"),(-.02,.13,-.06,"#f2f0ff"))):
        p=top+V(x,y,z); M.tube([top+V(x*.5,-.02,z*.5),p],[.005,.004],"chest",cloth,cloth,4); M.ball(p,V(.028,.018,.028),"chest",X(col),.15,9,5); M.ball(p+V(0,.012,0),.01,"chest",X("#e8a020"),.2,6,4)
    for q in(-1,1): M.tube([c+V(q*.09,.36,-.07),V(q*.105,1.455,.04),V(q*.10,1.41,-.085),V(q*.11,1.27,-.115),V(q*.13,1.12,-.09)],[.016]*5,"chest",dark,dark,5)
    pad(M,V(0,1.415,.115),V(.10,.055,.05),mul(o["robe"],.86),"chest",2.3,12,8)   # his hood
    for q in(-1,1): M.tube([V(q*.055,1.40,-.105),V(q*.07,1.22,-.132),V(q*.075,1.04,-.128),V(q*.08,.72,-.19),V(q*.085,.46,-.215)],[.024,.03,.03,.033,.034],"chest" if False else "root",cloth,mul(cloth,.9),4)
    g=V(.15,.90,-.11); M.ball(g,.042,"root",X("#d8a24a"),0,12,8); M.ball(g+V(0,.05,0),.026,"root",X("#d8a24a"),0,10,6); M.tube([g+V(0,.065,0),g+V(.01,.095,0)],[.008,.006],"root",dark,dark,4)

def lathe(M,c,rows,bone,seg=22,wob=lambda i,a:(1.,0.)):
    """a turned shape around the upright axis. rows: (radius, height, colour); wob gives (radius factor, lift)"""
    P=[];N=[];C=[]
    for i,(r,h,col) in enumerate(rows):
        r0,h0,_=rows[max(0,i-1)]; r1,h1,_=rows[min(len(rows)-1,i+1)]; t=V(r1-r0,h1-h0,0); n=norm(V(t[1],-t[0],0))
        for k in range(seg):
            g=2*np.pi*k/seg; f,l=wob(i,g); P.append(c+V(np.sin(g)*r*f,h+l,-np.cos(g)*r*f)); N.append(V(np.sin(g)*n[0],n[1],-np.cos(g)*n[0])); C.append(col)
    F=[]
    for i in range(len(rows)-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; F+=[(a,b,a+seg),(b,b+seg,a+seg)]
    P=np.array(P); N=np.array(N); M.add(P,M._orient(P,np.array(F),N),N,C,(0,0),bone)

def outfit_carter(M,o):
    felt=X("#b98a48"); dk=mul(felt,.66); band=X("#2f7a78"); h=o["hair"]; brass=X("#e0b858"); lea=X("#6b4028")
    # a broad travelling hat, one side of the brim turned up, with a barred feather
    up=lambda i,a:(1.+.05*np.cos(2*a),(.075*max(0,np.sin(a-.25))**3-.018*max(0,-np.cos(a+.2)))*{3:1.,4:1.,2:.45,5:.45}.get(i,0))
    lathe(M,V(0,1.668,.004),((.120,.010,dk),(.128,.0,dk),(.205,-.010,mul(felt,.70)),(.262,-.018,mul(felt,.80)),(.264,-.006,mul(felt,1.14)),(.200,.008,mul(felt,1.05)),(.132,.022,felt)),"head",26,up)
    lathe(M,V(0,1.680,.006),((.134,.006,mul(felt,.8)),(.131,.055,mul(felt,1.0)),(.120,.110,mul(felt,1.1)),(.088,.146,mul(felt,1.18)),(.040,.140,mul(felt,1.02)),(.0,.128,mul(felt,.92))),"head",20,lambda i,a:(1.-.10*np.cos(a)**2*(i>1),0))
    lathe(M,V(0,1.684,.006),((.1345,.004,mul(band,.8)),(.140,.012,band),(.137,.040,mul(band,1.15)),(.130,.046,mul(band,.8))),"head",20)
    for k,(d,L,c0,c1) in enumerate(((V(.55,.62,.55),.23,"#f4e9d0","#d8583a"),(V(.35,.8,.62),.17,"#3f9a92","#f0d88a"))): M.blade(V(.128,1.705,.03),norm(d),norm(V(1,.0,-.4)),L,.036,"head",X(c0),X(c1),0,.2,curl=-.18,th=.12,rings=6,shape="feather")
    pad(M,V(.137,1.704,.012),V(.010,.017,.017),brass,"head",2.4,10,5)
    for q in(-1,1):   # a proud moustache, and hair that shows below the hat
        M.tube([V(q*.004,1.545,-.136),V(q*.032,1.540,-.142),V(q*.062,1.530,-.126),V(q*.088,1.548,-.102),V(q*.094,1.572,-.092)],[.011,.017,.014,.009,.003],"head",mul(h,1.06),mul(h,1.25),7,ridges=.4)
        M.tube([V(q*.108,1.665,-.02),V(q*.120,1.61,-.012),V(q*.110,1.55,-.02)],[.014,.021,.008],"head",mul(h,.95),h,7,ridges=.35)
    for k in range(9):   # shaggy hair falls from under the hat at the back
        a=np.pi*(.62+.76*k/8)-0; x,z=np.sin(a),-np.cos(a); L=.085+.02*(k%3); M.tube([V(x*.112,1.665,z*.112+.01),V(x*.126,1.615,z*.126+.012),V(x*.116,1.665-L-.03,z*.118+.014)],[.024,.027,.006],"head",mul(h,.82+.06*(k%2)),mul(h,1.05),7,ridges=.35)
    M.ball(V(0,1.565,-.143),V(.017,.015,.014),"head",mix(o["skin"],X("#e07a5a"),.35),0,10,7)
    # patches on the waistcoat, a watch chain, a rolled map and a coil of rope on his hip
    for x,y,c in((-.105,1.10,"#8a3f34"),(.112,1.16,"#5f8a5a")): pad(M,V(x*1.12,y,-.092),V(.028,.026,.008),X(c),"chest",4,10,4,yaw=-x*4.6)
    M.tube([V(.10,1.12,-.128),V(.05,1.07,-.150),V(-.03,1.09,-.148)],[.005]*3,"chest",brass,brass,4)
    for k in range(3): ring(M,V(.200,.86-.012*k,.03),.066-.004*k,.012,mul(X("#d8c090"),1.-.1*k),"root",(1,.15*(k-1),0),14,5)
    M.tube([V(-.10,.98,.150),V(.16,1.16,.176)],[.024,.024],"chest",X("#efe2c0"),X("#efe2c0"),8); ring(M,V(.02,1.063,.163),.026,.006,X("#c8503a"),"chest",norm(V(.26,.18,.026)),10,4)

OUTFIT=dict(elder=outfit_elder,smith=outfit_smith,scout=outfit_scout,healer=outfit_healer,carter=outfit_carter)

# how much fuller each part is than the plain figure the clothes are cut for; every person has a build of their own
BUILD=dict(head=(1.11,1.14,1.11),drop=.012,out=.010,chest=1.05,depth=1.16,waist=1.01,belly=1.05,hips=1.05,arm=1.08,fore=1.16,hand=1.16,thigh=1.09,knee=1.14,calf=1.17,foot=1.16,neck=1.10)
def build_up(M,o,bones):
    """fills out the finished figure along its bones: clothes, straps and bags move with the body and keep their own size"""
    b={**BUILD,**o.get("build",{})}; N=M.names; at={k:np.asarray(v[0],float) for k,v in BONES.items()}; hx,hy,hz=b["head"]; top=V(0,1.47,.006)
    robed=o.get("robe") is not None
    def radial(v,a,c,k0,k1,cap):
        ab=c-a; t=(v-a)@ab/(ab@ab); q=v-(a+np.clip(t,-.3,1.2)[:,None]*ab); q=q-np.outer((q@ab)/(ab@ab),ab)*((t>-.3)&(t<1.2))[:,None]; r=np.linalg.norm(q,axis=1)+1e-6
        return q*((mix(k0,k1,np.clip(t,0,1))-1)*np.minimum(1.,cap/r))[:,None]
    def trunk(v):
        y=v[:,1]; kx=np.interp(y,(.90,1.06,1.24,1.36,1.44),(b["hips"],b["waist"],b["chest"],b["chest"],b["neck"])); kz=np.interp(y,(.90,1.06,1.24,1.36,1.44),(b["hips"],b["belly"],b["depth"],mix(b["depth"],1.,.35),b["neck"]))
        z=v[:,2]-.004; kb=np.interp(y,(.90,1.06,1.24),(b["hips"],1+(b["belly"]-1)*.25,b["depth"])); kz=np.where((z>0)&(y<1.24),kb,kz); return np.stack([(kx-1)*np.clip(v[:,0],-.17,.17),0*y,(kz-1)*np.clip(z,-.115,.115)],1)      # a belly grows to the front
    def headed(v): return (v-top)*(V(hx,hy,hz)-1)-V(0,b["drop"],0)
    def move(v,n):
        if n in("root","spine","chest","coll0","coll1"): return trunk(v)
        if n=="neck": f=smooth(1.40,1.50,v[:,1])[:,None]; return trunk(v)*(1-f)+(headed(v)*V(.6,1,.6))*f
        if n in("head","eyes","lids"): return headed(v)
        i="0" if "0" in n else "1"; q=-1 if i=="0" else 1; side=V(q*((b["chest"]-1)*.17+b["out"]),0,0)
        if n in("arm0","arm1"): return side+radial(v,at[n],at[n+"b"],b["arm"],mix(b["arm"],b["fore"],.5),.075)
        if n in("arm0b","arm1b","hand0","hand1"):
            w_=V(q*.224,.862,-.008); f=smooth(.875,.845,v[:,1])[:,None]; return side+radial(v,at["arm%sb"%i],w_,mix(b["arm"],b["fore"],.5),b["fore"],.06)*(1-f)+(v-w_)*(b["hand"]-1)*f
        if n.startswith(("foot","toe")): c=at["foot"+i]; return (v-c)*V(b["foot"]-1,0,b["foot"]-1)
        if robed: return trunk(v)*0+radial(v,at[n],at["leg%sl"%i] if n[4]=="u" else at["foot"+i],1.03,1.03,.1)
        return radial(v,at[n],at["leg%sl"%i],b["thigh"],b["knee"],.105) if n[4]=="u" else radial(v,at[n],at["foot"+i],b["knee"],b["calf"],.13)
    v=np.concatenate(M.v); j=np.concatenate(M.j); w=np.concatenate(M.w); d=np.zeros_like(v)
    for k,n in enumerate(N):
        x=(w*(j==k)).sum(1); hit=x>0
        if hit.any(): d[hit]+=move(v[hit],n)*x[hit,None]
    v=v+d; i=0
    for k in range(len(M.v)): m=len(M.v[k]); M.v[k]=v[i:i+m]; i+=m
    for n,(p,par) in list(bones.items()):
        if n not in("root","spine","chest") and not n.startswith(("leg","foot","toe")): bones[n]=(p+move(p[None],n)[0],par)

def human(name,o):
    """1 unit = 1 m, height about 1.8, facing -Z"""
    o=dict(o); o={k:(X(v) if isinstance(v,str) and v.startswith("#") else v) for k,v in o.items()}
    bones=dict(rig().bones); M=Mesh(bones)
    k0=len(M.v); hs=head(M,o); face_=(M.v[k0],M.f[k0]); hairdo(M,hs,o)
    if o.get("beard"): beard(M,hs,o)
    ts=torso(M,o)
    if o.get("vest") is not None: vest(M,ts,o)
    collar(M,ts,o,o.get("collar",mul(o["shirt"],1.04)))
    arms(M,o); legs(M,o)
    if o.get("robe") is not None: robe(M,ts,o)
    belt(M,ts,o,None)
    if o.get("outfit"):
        o["_skin"]=faces.Skin(hs,face_[0],face_[1]); OUTFIT[o["outfit"]](M,o)
    if o.get("apron") is not None: apron(M,ts,o)
    if o.get("pack") is not None: (satchel if o.get("satchel") else backpack)(M,ts,o)
    build_up(M,o,bones)
    # the outline thins on small parts (straps, buckles, fingers of cloth), so they do not turn into ink
    for i,v in enumerate(M.v): M.a[i]=M.a[i]*np.clip(np.sort(np.ptp(v,axis=0))[1]/.2,.22,.8)
    paint.light(M,strength=.85,reach=.16,soften=o["skin"],low_shade=.7)
    M.calm="head"; write_glb(OUT/f"{name}.glb",M,bones); return name,len(np.concatenate(M.f))

BASE=dict(boot="#7e5e42",belt="#6c4d35",pants="#554a42",male=True)
HUM=dict(
 warden=dict(adventurer=True,short=True,hair="#4e392e",skin="#f6cba6",iris="#5a7fae",style="tousled",shirt="#ece0c4",under="#6f6258",vest="#304960",vtrim="#8a6442",glove="#544032",bracer="#806042",pack="#896646",pants="#4a4039",collar="#ece0c4"),
 warden_b=dict(build=dict(chest=1.03,depth=1.12,waist=.98,belly=1.0,hips=1.13,arm=1.08,fore=1.12,hand=1.08,thigh=1.16,knee=1.14,calf=1.16,foot=1.12,out=.004),adventurer=True,short=True,hair="#2c2534",skin="#cd9069",iris="#4f9a6a",style="long",male=False,shirt="#e6e8da",under="#6c7080",vest="#76404c",vtrim="#c89a58",glove="#40302c",bracer="#785846",pack="#867258",pants="#3f4652",scarf=True,collar="#c8a058",bulk=.92),
 npc_elder=dict(build=dict(head=(1.12,1.12,1.12),drop=.026,chest=1.04,depth=1.18,waist=1.14,belly=1.42,hips=1.16,arm=1.10,fore=1.08,hand=1.08,foot=1.12,out=.0),outfit="elder",hair="#e8e2da",skin="#eabc98",iris="#6a7a6a",style="bun",old=True,male=False,shirt="#4f4a74",robe="#5e5a86",trim="#e4c070",cargo=False,collar="#d8c8a0",scarf=True,bulk=1.04,belt="#8a5a36",face=1.04),
 npc_smith=dict(build=dict(head=(1.06,1.08,1.08),drop=.020,chest=1.12,depth=1.24,waist=1.06,belly=1.34,hips=1.03,arm=1.20,fore=1.30,hand=1.30,thigh=1.12,knee=1.14,calf=1.22,foot=1.24,neck=1.25,out=.026),outfit="smith",hair="#a8401c",skin="#d99c72",iris="#6a4a2a",style="short",beard=.85,bdrop=.024,shirt="#8f9aa8",pants="#3c3a40",apron="#7a4a2e",bracer="#54382a",glove="#3c2a22",bulk=1.3,face=1.14,sweep=.05),
 npc_scout=dict(build=dict(chest=1.02,depth=1.10,waist=.98,belly=.98,hips=1.10,arm=1.06,fore=1.10,hand=1.06,thigh=1.14,knee=1.10,calf=1.12,foot=1.10,out=.002),outfit="scout",hair="#e8a83c",skin="#f6d2b2",iris="#3f8a68",style="tail",male=False,shirt="#f0e9d8",under="#6a7a5a",vest="#8a5a3a",vtrim="#e0c078",bracer="#86603e",glove="#54402c",pants="#4a5648",scarf=True,collar="#c8663c",bulk=.88,trim="#c8663c",boot="#5c3a28"),
 npc_carter=dict(build=dict(head=(1.08,1.10,1.08),drop=.018,chest=1.05,depth=1.18,waist=1.20,belly=1.72,hips=1.16,arm=1.12,fore=1.14,hand=1.20,thigh=1.14,knee=1.14,calf=1.12,foot=1.18,out=.008),outfit="carter",adventurer=True,short=True,hair="#c9beaa",skin="#e2ab80",iris="#4a7a6a",style="crop",beard=0,scarf=True,shirt="#efe3c8",under="#9a8466",vest="#c08a34",vtrim="#7a4a2a",glove="#5a3c28",bracer="#7a4a2e",pants="#54503f",collar="#2f7a78",pack="#9a6438",satchel=True,bulk=1.26,face=1.12,belt="#5e3a24",boot="#6a4228"),
 npc_healer=dict(build=dict(head=(1.10,1.12,1.10),drop=.010,chest=1.06,depth=1.16,waist=1.06,belly=1.14,hips=1.06,arm=1.10,fore=1.12,hand=1.18,foot=1.16,out=.014),outfit="healer",hair="#6a4428",skin="#ac7452",iris="#5a6a3a",style="tonsure",old=False,beard=.45,bdrop=.022,scarf=True,shirt="#7f5a40",robe="#9a6a48",trim="#e8d8a8",cargo=False,collar="#d8c8a8",bulk=1.14,face=1.1,belt="#e8d8a8"),
)
if __name__=="__main__":
    a=[n for n in sys.argv[1:] if n in HUM] or list(HUM)
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(human,a,[{**BASE,**HUM[n]} for n in a])])
