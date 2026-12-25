"""Cinderforge, the forge city in the Cinderlands: walls of standing basalt columns, roofs of overlapping bronze plates like the back
of a pill bug, bottle kilns of pale fire brick, doors of teal enamel, six-sided windows. y=0 is the ground. Fronts face -Z."""
from prop_gale import *

FAR=0   # set by the stand-in pass
BAS=(X("#332f3c"),X("#6f6877")); ASH=X("#a39aa0"); BRZ=(X("#86502a"),X("#dc9f4c")); PATI=X("#58a08e"); BRICK=(X("#b98a68"),X("#ecd0a6")); SOOT=X("#3a3036")
TEAL=X("#1f9a96"); TEALD=X("#0f5f66"); EMB=X("#ff7a22"); HOT=X("#ffd060"); IRONC=(X("#33323a"),X("#74727c")); LEATH=X("#8a4a2a")
BP=(-.55,.35); MET=(-.3,1.); BRK=(-.55,1.); SIX=[np.pi/6+i*np.pi/3 for i in range(6)]
HOLLOW=X("#241d22")

def yaw_of(n): return np.arctan2(-n[0],-n[2])
def line_(a,b,r=.3):
    """places for columns along a wall, shoulder to shoulder; they look to the side that lies left of a->b seen from above"""
    a,b=V(*a),V(*b); L=np.linalg.norm(b-a); r=r*(1,1.9,3.6)[FAR]; n=max(1,int(round(L/(1.86*r)))); d=(b-a)/L; out=-norm(np.cross(V(0,1,0),d))
    return [(a+d*L*(i+.5)/n,out) for i in range(n)],L/n/1.86

def column(M,rng,p,n,h,r,y0=-.35,sides=(-1,0,1),top=True,ember=0.):
    """one basalt column: the faces that look outwards, broken across in two or three places, ash on its head"""
    p=V(*p); t=np.cross(V(0,1,0),n); C=lambda a: (n*np.cos(a)+t*np.sin(a))*r
    k=int(rng.integers(2,4)) if not FAR and h-y0>1.2 else 1; ys=[y0]+sorted(rng.uniform(y0+.5,h-.4,k-1)) + [h] if k>1 else [y0,h]
    for a0,a1 in zip(ys,ys[1:]):
        c=mix(*BAS,rng.uniform(.05,.85)); c=mix(c,X("#7a5a58"),.35) if rng.random()<.15 else c; e=0.
        for s in sides:
            u,v=C((s-.5)*np.pi/3),C((s+.5)*np.pi/3); nn=norm(u+v); q=nn*e; f=(.86,1.06,.94)[(s+1)%3]
            face(M,[p+u+q+V(0,a0,0),p+v+q+V(0,a0,0),p+v+q+V(0,a1-(.02 if a1==h else 0),0),p+u+q+V(0,a1-(.02 if a1==h else 0),0)],nn,[c*f*.72,c*f*.72,c*f*1.15,c*f*1.15],BP)
    if top and FAR<2: face(M,[p+C(a)+V(0,h-.02,0) for a in SIX],V(0,1,0),mix(mix(*BAS,.8),ASH,rng.uniform(.3,.8)),BP)
    if ember and not FAR:
        s=int(rng.integers(-1,2)); u=norm(C(s*np.pi/3)); w=np.cross(V(0,1,0),u); q=p+u*(r*.875+.02); pts=[(0,0),(.05,.18),(-.04,.36),(.03,.62)]
        for (x0,y),(x1,z) in zip(pts,pts[1:]): face(M,[q+w*(x0-.03)+V(0,y,0),q+w*(x0+.03)+V(0,y,0),q+w*(x1+.02)+V(0,z,0),q+w*(x1-.02)+V(0,z,0)],u,mix(HOT,EMB,z),(0,0),glow=.8)

def wall_(M,rng,a,b,h,r=.3,hs=.0,ember=.1,skip=(),top=False,y0=-.35):
    """a wall of columns from a to b; h a height or a function of 0..1; skip: spans (0..1, 0..1, from which height it goes on)"""
    P,r=line_(a,b,r)
    for i,(p,n) in enumerate(P):
        t=(i+.5)/len(P); H=h(t) if callable(h) else h; y=y0
        for s in skip:
            if s[0]<t<s[1]: y=s[2]
        if H-y<.1: continue
        if FAR==2:
            c=mix(*BAS,.25+.3*(i%2)); d=np.cross(V(0,1,0),n)*r*.95; q=p+n*r*.6; face(M,[q-d+V(0,y,0),q+d+V(0,y,0),q+d+V(0,H,0),q-d+V(0,H,0)],n,[c*.8,c*.8,c*1.15,c*1.15],BP); continue
        column(M,rng,p+n*(rng.uniform(-.07,.07) if not FAR else 0),n,H+rng.uniform(-hs,hs),r*1.02,y0=y,top=top or hs>0,ember=ember if rng.random()<ember else 0)

def pillar(M,rng,x,z,h,r,ember=0.,y0=-.35):
    column(M,rng,(x,0,z),NF,h,r,y0,sides=range(-2,4) if FAR<2 else (0,-1,1),ember=ember)
def organ(M,rng,x,z,hs,r=.36,ember=.2):
    """a cluster of columns of different heights, tallest first"""
    P=[(0,0)]+[(np.cos(i*np.pi/3+.0)*1.75,np.sin(i*np.pi/3+.0)*1.75) for i in range(6)]+[(np.cos(i*np.pi/3+.52)*3.05,np.sin(i*np.pi/3+.52)*3.05) for i in range(6)]
    if FAR==2: hs=hs[:1]; r=r*2.
    for (a,b),h in zip(P,hs):
        if h: pillar(M,rng,x+a*r,z+b*r,h,r,1. if rng.random()<ember else 0.)

def plate(M,rng,A,B,out_,c,lip=.07,rivets=0):
    """one plate between the inner edge A and the flared outer edge B, with its turned lip and rivets"""
    n=len(A)-1; wear=rng.uniform(.35,1.3)
    for i in range(n):
        nn=norm(np.cross(B[i]-A[i],A[i+1]-A[i])); nn=nn if np.dot(nn,(A[i]+A[i+1])/2-out_)>0 else -nn
        e=abs(i+.5-n/2)/(n/2); g=lambda j,k: mix(c,PATI,min(.62,max(0,abs(j-n/2)/(n/2)-.42)*wear*k))*(1.-.16*max(0,abs(j-n/2)/(n/2)-.6))
        face(M,[A[i],A[i+1],B[i+1],B[i]],nn,[g(i,.6)*.80,g(i+1,.6)*.80,g(i+1,1.2)*1.10,g(i,1.2)*1.10],MET)
        if FAR<2:
            d=norm((B[i]+B[i+1])-(A[i]+A[i+1])); u,v=B[i],B[i+1]; k=-norm((u+v)/2-out_)*lip
            face(M,[u,v,v+k,u+k],d,BRZ[1]*1.12 if e<.75 else mix(BRZ[1],PATI,.5),MET)
        if rivets and not FAR and i%rivets==0:
            m=(B[i]+B[i+1])/2-norm((B[i]+B[i+1])-(A[i]+A[i+1]))*.13+nn*.025; a=norm(B[i+1]-B[i])*.055; b=np.cross(nn,a); face(M,[m-a,m-b,m+a,m+b],nn,BRZ[1]*1.3,MET)

def armour(M,rng,L,W,y,rise,lames=7,cx=0.,cz=0.,k=9,yaw=0.,drop=.45,ends=.72,crest=False,brick=True,wins=True):
    """the roof along x (half length L, half width W at the eaves): bands of bronze, each tucked under the one nearer the middle"""
    if FAR: k,lames=(7,max(3,lames//2)) if FAR==1 else (4,2)
    if lames%2==0: lames+=1 if FAR<2 else 0
    with turned(M,yaw,(cx,0,cz)):
        sc=lambda t: (1-(1-ends)*abs(t)**2.4,1-drop*abs(t)**2.2)
        def rim(x,o=0.):
            w,h=sc(x/L); out=[]
            for i in range(k+1):
                a=np.pi*i/k; c,s=np.cos(a),np.sin(a); out.append(V(x,y+(rise*h+o)*s**.85 if s>1e-6 else y-o*.6,-(W*w+o)*np.sign(c)*abs(c)**.82))
            return out
        xs=np.linspace(-L,L,lames+1); mid=(lames-1)/2; q=V(0,y,0)
        if FAR==2:
            for a,b in ((-L,0),(0,L)): plate(M,rng,rim(b if a<0 else a),rim(a if a<0 else b),q,mix(*BRZ,.45+.2*(a<0)))
        else:
            for i in range(lames):
                a,b=xs[i],xs[i+1]; c=mix(*BRZ,rng.uniform(.25,.95)); c=mix(c,SOOT,.25) if rng.random()<.2 else c
                if abs(i-mid)<.1:       # the middle band lies over both its neighbours
                    m=(a+b)/2; plate(M,rng,rim(m,.10),rim(a-.09,.10),V(m,y,0),c,rivets=2); plate(M,rng,rim(m,.10),rim(b+.09,.10),V(m,y,0),c*1.03,rivets=2)
                elif i<mid: plate(M,rng,rim(b,-.02),rim(a-.08,.07),V(a,y,0),c,rivets=2)
                else: plate(M,rng,rim(a,-.02),rim(b+.08,.07),V(b,y,0),c,rivets=2)
        if brick:
            for s in (-1,1):    # the round ends are bricked up
                R=[V(s*(L-.34),p[1],p[2]*.96) for p in rim(s*L,-.05)]; n=V(s,0,0); face(M,R,n,mix(*BRICK,.4),BRK)
                if not FAR:
                    H=max(p[1] for p in R)-y
                    for _ in range(int(W*4)):
                        z,yy=rng.uniform(-W*.6,W*.6),y+rng.uniform(.08,H*.8)
                        if (z/(W*ends))**2+((yy-y)/H)**2<.62: face(M,[V(s*(L-.315),yy+b,z+a) for a,b in ((-.17,-.06),(.17,-.06),(.17,.06),(-.17,.06))],n,mix(*BRICK,rng.uniform(.1,1.)),BRK)
                if wins and H_ok(rise,drop): hexwin(M,rng,(s*(L-.34),y+rise*(1-drop)*.42,0),(s,0),min(.34,rise*(1-drop)*.28))
        for s in (-1,1):      # an iron gutter carries the plates
            if FAR<2: beam(M,[V(-L*.97,y-.04,s*W*ends*1.03),V(-L*.5,y-.04,s*W*.99),V(L*.5,y-.04,s*W*.99),V(L*.97,y-.04,s*W*ends*1.03)],.14,IRONC[0],rng,paint=MET)
        if crest and FAR<2:
            for i in range(lames):
                x=(xs[i]+xs[i+1])/2; h=y+rise*sc(x/L)[1]+.06; face(M,[V(x-.42,h,0),V(x+.42,h,0),V(x+.12*np.sign(x+1e-6)+.05,h+.62,0),V(x+.12*np.sign(x+1e-6)-.05,h+.62,0)],NF,mix(*BRZ,.8),MET,both=True)
def H_ok(rise,drop): return rise*(1-drop)>.55

def helm(M,rng,cx,cz,R,y,H,rings=4,k=8,spike=True):
    """a round cap of bronze rings one over the other, like a helmet"""
    if FAR: k,rings=(6,2) if FAR==1 else (5,1)
    c0=V(cx,0,cz); ring_=lambda r,yy: [c0+V(np.cos(i*TWO/k+.2)*r,yy,np.sin(i*TWO/k+.2)*r) for i in range(k+1)]; rad=lambda t: R*(1-t**1.7)*.94+R*.06; hh=lambda t: y+H*t
    for j in range(rings):
        a,b=j/rings,(j+1)/rings; plate(M,rng,ring_(rad(b)-.02,hh(b)),ring_(rad(a)+.10,hh(a)-.05),c0+V(0,y-.4,0),mix(*BRZ,rng.uniform(.3,.95)),rivets=2)
    if spike: rod(M,(cx,y+H-.05,cz),(cx,y+H+.75,cz),.09,.02,BRZ[1],5,paint=MET); lump(M,(cx,y+H+.16,cz),.16,lambda p,d: BRZ[1]*(1+.25*d[1]),rng,0,0)

def hexwin(M,rng,c,out,r=.34,shutter=False):
    """a six-sided window: a bronze ring, warm glass, an iron cross"""
    at,n=fr(c,out); P=lambda q,d: [at(np.cos(a)*q,np.sin(a)*q,d) for a in SIX]
    face(M,P(r*(1. if not FAR else 1.15),.035),n,[X("#ffd98a") if np.sin(a)>.2 else X("#ff9a38") for a in SIX],(0,0),glow=.55)
    if FAR: return
    A,B,C=P(r*.95,.06),P(r*1.32,.10),P(r*1.4,-.05)
    for i in range(6):
        j=(i+1)%6; c_=mix(*BRZ,.55+.3*np.sin(SIX[i]+.5)); face(M,[A[i],A[j],B[j],B[i]],n,c_,MET); face(M,[B[i],B[j],C[j],C[i]],norm(B[i]+B[j]-2*at(0,0,.1)),c_*.8,MET)
    for i in range(3): strip(M,at(np.cos(SIX[i])*r,np.sin(SIX[i])*r,.05),at(-np.cos(SIX[i])*r,-np.sin(SIX[i])*r,.05),n,.035,IRONC[0])
    if shutter:
        a0=r*1.34; face(M,[at(a0,-r*.72,.10),at(a0+r*.95,-r*.55,.22),at(a0+r*.95,r*.55,.22),at(a0,r*.72,.10)],n,[TEALD,TEAL,TEAL*1.1,TEALD],MET,both=True)

def iron_door(M,rng,c,out,w=.56,h=2.1,col=None,step=True):
    """a plate door in teal enamel with bronze bands, in a frame of three heavy stones"""
    at,n=fr(c,out); yaw=yaw_of(n); col=TEAL if col is None else col; sh=lambda q,d: [at(-w*q,0,d),at(w*q,0,d),at(w*q,h-w*.62*q,d),at(w*.5*q,h+.1*(q-1),d),at(-w*.5*q,h+.1*(q-1),d),at(-w*q,h-w*.62*q,d)]
    face(M,sh(1.,.10),n,[col*.52,col*.52,col*.95,col*1.12,col*1.12,col*.95],MET)
    for s in (-1,1): obox(M,at(s*(w+.17),(h-.3)*.5,.12),(.19,(h-.3)*.5+.1,.24),mix(*BAS,.35+.25*(s>0)),yaw=yaw,paint=BP); obox(M,at(s*(w*.80+.12),h-.12,.12),(.17,.33,.24),mix(*BAS,.55),yaw=yaw,roll=-s*.62,paint=BP)
    obox(M,at(0,h+.2,.14),(w*.72,.19,.30),mix(*BAS,.85),yaw=yaw,paint=BP)
    if step and FAR<2: obox(M,at(0,.02,.55),(w+.35,.10,.42),mix(mix(*BAS,.8),ASH,.35),yaw=yaw,paint=BP)
    if FAR: return
    for y in (.32,h*.5,h-.55):
        strip(M,at(-w,y,.115),at(w,y,.115),n,.11,mix(*BRZ,.75),MET)
        for a in (-.75,-.25,.25,.75): face(M,[at(a*w+u,y+v,.13) for u,v in ((-.028,0),(0,-.028),(.028,0),(0,.028))],n,BRZ[1]*1.35,MET)
    face(M,[at(w*.55+np.cos(a)*.085,h*.40+np.sin(a)*.085,.15) for a in SIX],n,BRZ[1]*1.2,MET)
    face(M,[at(np.cos(a)*.13,h-.26+np.sin(a)*.13,.12) for a in SIX],n,HOT,(0,0),glow=.5)

def kiln(M,rng,x,z,r,h,y0=-.3,lit=True,k=None,hoops=3,fire=False):
    """a bottle kiln: pale brick, bellied below, drawn in to a sooty neck with a flared lip, iron hoops round it"""
    k=(12 if r>.9 else 9) if not FAR else (8 if r>.9 else 6) if FAR==1 else 5; c0=V(x,0,z)
    prof=[(0,.92),(.10,1.),(.28,1.02),(.44,.90),(.58,.66),(.70,.47),(.86,.38),(.95,.38),(1.,.50)] if not FAR else [(0,.96),(.30,1.02),(.60,.62),(.86,.38),(1.,.48)] if FAR==1 else [(0,1.),(.4,.98),(.68,.5),(1.,.42)]
    at=lambda t,a: c0+V(np.cos(a)*np.interp(t,*zip(*prof))*r,y0+(h-y0)*t,np.sin(a)*np.interp(t,*zip(*prof))*r)
    base=mix(*BRICK,rng.uniform(.4,.7)); tone=lambda t: mix(mix(SOOT,base,min(1,.45+t*3)),SOOT,np.clip((t-.62)*2.1,0,.85))
    for (t0,_),(t1,_) in zip(prof,prof[1:]):
        for i in range(k):
            a,b=i*TWO/k,(i+1)*TWO/k; m=(a+b)/2; nn=norm(np.cross(at(t1,m)-at(t0,m),at(t0,a)-at(t0,b))); nn=nn if np.dot(nn,V(np.cos(m),0,np.sin(m)))>0 else -nn
            j=rng.uniform(.9,1.1); face(M,[at(t0,a),at(t0,b),at(t1,b),at(t1,a)],nn,[tone(t0)*j,tone(t0)*j,tone(t1)*j,tone(t1)*j],BRK)
    if lit and FAR<2:
        q=lambda i,d,f: c0+(at(1.,i*TWO/k)-c0)*V(f,1,f)-V(0,d,0)
        for i in range(k): a=(i+.5)*TWO/k; face(M,[q(i,0,1),q(i+1,0,1),q(i+1,.5*r,.72),q(i,.5*r,.72)],norm(V(-np.cos(a),.5,-np.sin(a))),[SOOT,SOOT,EMB*.75,EMB*.75],BP,glow=.25)
        face(M,[q(i,.5*r,.72) for i in range(k)],V(0,1,0),mix(EMB,HOT,.25),(0,0),glow=.8)
    if FAR: return
    for _ in range(int(r*r*5+9)):       # bricks that stand proud, paler or burnt
        t=rng.uniform(.06,.62); a=rng.uniform(0,TWO); da=.17/(np.interp(t,*zip(*prof))*r); dt=.055/(h-y0)*1.; o=V(np.cos(a),0,np.sin(a))*.03
        face(M,[at(t-dt,a-da)+o,at(t-dt,a+da)+o,at(t+dt,a+da)+o,at(t+dt,a-da)+o],V(np.cos(a),.1,np.sin(a)),mix(tone(t),(BRICK[1]*1.08 if rng.random()<.6 else X("#94583c")),.65),BRK)
    for t in (.17,.47,.80,.93)[:hoops+1]:
        for i in range(k):
            a,b=i*TWO/k,(i+1)*TWO/k; o=lambda q: V(np.cos(q),0,np.sin(q))*.035; e=V(0,.05+.012*r,0); face(M,[at(t,a)+o(a)-e,at(t,b)+o(b)-e,at(t,b)+o(b)+e,at(t,a)+o(a)+e],V(np.cos((a+b)/2),0,np.sin((a+b)/2)),IRONC[0]*(1.5 if i%3 else 1.9),MET)

def fire_mouth(M,rng,c,out,w,h,deep=.9,hood=True):
    """a stoking hole: thick jambs of basalt, a round head, coals and a throat of fire"""
    at,n=fr(c,out); yaw=yaw_of(n); k=8 if not FAR else 4; H=h-w
    arc=lambda q,d: [at(-np.cos(i*np.pi/k)*w*q,H+np.sin(i*np.pi/k)*w*q,d) for i in range(k+1)]
    inner,outer=arc(1.,.05),arc(1.,deep); wide=arc(1.34,deep); 
    red=X("#a8280e"); O=at(0,h*.30,.05); R_=[at(-w,-.1,.05),at(w,-.1,.05)]+inner[::-1]
    for i in range(len(R_)): a,b=R_[i],R_[(i+1)%len(R_)]; low=lambda q: EMB if q[1]<at(0,.2,0)[1] else red; face(M,[a,b,O],n,[low(a),low(b),mix(EMB,HOT,.45)],(0,0),glow=.75)
    T=[(-.72,.42,.30),(-.38,.66,.34),(.02,.86,.40),(.42,.60,.34),(.74,.38,.28)] if not FAR else [(0,.8,.8)]
    for lay,(kk,cc,ct) in enumerate(((1.,mix(EMB,HOT,.35),EMB),(.62,HOT,mix(EMB,HOT,.7)))):
        for x,y,b in T:
            g=lambda u,v: at((x+u*b*kk)*w,max(-.08,v*h*kk),.12+.10*lay); face(M,[g(-.5,0),g(.5,0),g(.62,y*.35),g(.16+.10*np.sign(x+.01),y),g(-.55,y*.42)],n,[cc,cc,cc,ct,cc],(0,0),glow=.9)
    for s in (-1,1):
        face(M,[at(s*w*.985,-.1,.05),at(s*w*.985,-.1,deep-.03),at(s*w*.985,H,deep-.03),at(s*w*.985,H,.05)],np.cross(V(0,1,0),n)*-s,[HOT,EMB*.75,EMB*.6,EMB],BP,glow=.5)
        o=s*w*1.17; obox(M,at(o,H*.5-.1,deep*.5),(w*.17,H*.5+.12,deep*.5+.06),mix(*BAS,.5),yaw=yaw,paint=BP); 
        if FAR<2: obox(M,at(o,.10,deep*.52),(w*.25,.2,deep*.5+.14),mix(*BAS,.75),yaw=yaw,paint=BP)
    for i in range(k):
        m=np.pi*(i+.5)/k; r_=at(-np.cos(m),np.sin(m),0)-at(0,0,0); c_=mix(*BAS,.35+.45*(i%2)+.1*(i==k//2))
        face(M,[inner[i],inner[i+1],outer[i+1],outer[i]],-r_,[EMB,EMB,EMB*.55,EMB*.55],BP,glow=.4)
        face(M,[outer[i],outer[i+1],wide[i+1],wide[i]],n,c_,BP); a=arc(1.34,0.); face(M,[wide[i],wide[i+1],a[i+1],a[i]],r_,c_*1.1,BP)
        if not FAR and i%2==0: face(M,[p+n*.02 for p in (at(-np.cos(m)*w*1.17+u,H+np.sin(m)*w*1.17+v,deep) for u,v in ((-.04,0),(0,-.04),(.04,0),(0,.04)))],n,BRZ[1]*1.2,MET)
    if not FAR:
        for i in range(int(6+w*5)): lump(M,at(rng.uniform(-w*.85,w*.85),.08,rng.uniform(.15,deep*.8)),rng.uniform(.09,.16)*(1+w*.2),lambda p,d,f=rng.random(): mix(SOOT,EMB,.35+.65*(f>.45)),rng,0,.2,glow=.45)

def basket_lamp(M,rng,p,s=1.):
    """an iron fire basket with coals"""
    p=V(*p); k=6; r0,r1=.15*s,.27*s
    for i in range(8 if not FAR else 1): a=i*2.4; q=.13*s*(i%3>0); lump(M,p+V(np.cos(a)*q,(.10+.05*(i%3))*s,np.sin(a)*q),(.12 if not FAR else .3)*s,lambda P,d,f=i: mix(EMB,HOT,.5+.5*d[1]) if f%3 else mix(SOOT,EMB,.6),rng,0,.2,glow=.85)
    if FAR: rod(M,p,p+V(0,.3*s,0),r0,r1,IRONC[0],5,paint=MET); return
    for i in range(k):
        a=i*TWO/k; d=V(np.cos(a),0,np.sin(a)); beam(M,[p+d*r0,p+d*r1+V(0,.30*s,0),p+d*(r1*.9)+V(0,.42*s,0)],.045*s,IRONC[0]*1.3,rng,paint=MET)
    for y,r in ((0,r0),(.24*s,r1*.97)):
        for i in range(k): a,b=i*TWO/k,(i+1)*TWO/k; beam(M,[p+V(np.cos(a)*r,y,np.sin(a)*r),p+V(np.cos(b)*r,y,np.sin(b)*r)],.05*s,IRONC[0]*1.2,rng,paint=MET)
    face(M,[p+V(np.cos(a)*r0,.02,np.sin(a)*r0) for a in SIX],V(0,-1,0),IRONC[0],MET)

def body(M,rng,hx,hz,h,r=.32,cx=0.,cz=0.,skip=(),corner=.42,hs=0.,back=True):
    """four walls of columns with a heavy one at each corner"""
    A=[(-hx,-hz),(hx,-hz),(hx,hz),(-hx,hz)]
    for i in range(4):
        (x0,z0),(x1,z1)=A[i],A[(i+1)%4]; wall_(M,rng,(cx+x1,0,cz+z1),(cx+x0,0,cz+z0),h,r,skip=skip if i==0 else (),hs=hs)
    if corner:
        for x,z in A: pillar(M,rng,cx+x,cz+z,h+rng.uniform(.0,.12),corner,.3)

# ---------------- houses
def cind_house_a(M,rng):
    """one floor under a bronze back, a small kiln at the gable"""
    body(M,rng,2.7,1.9,2.35); armour(M,rng,3.35,2.65,2.35,1.75,7)
    iron_door(M,rng,(-.9,0,-2.2),(0,-1),.55,2.0); hexwin(M,rng,(.75,1.35,-2.22),(0,-1),.36,True); hexwin(M,rng,(-.9,1.35,2.22),(0,1),.32); hexwin(M,rng,(1.2,1.35,2.22),(0,1),.32)
    kiln(M,rng,3.15,.9,.72,5.2); organ(M,rng,-3.2,-1.6,(1.5,1.0,0,.6,0,0,.75),.3)
    beam(M,[V(-1.95,2.1,-2.2),V(-1.95,2.25,-2.75)],.09,IRONC[0],rng,paint=MET); chain(M,[(-1.95,2.22,-2.7),(-1.95,2.0,-2.72)],.05,IRONC[1]); basket_lamp(M,rng,(-1.95,1.6,-2.72),.7)

def cind_house_b(M,rng):
    """two floors: basalt below, pale brick between bronze ribs above, a big kiln let into its side"""
    body(M,rng,2.9,2.2,2.5)
    hx,hz,y0,y1=3.15,2.45,2.55,4.9; obox(M,(0,2.55,0),(hx+.12,.13,hz+.12),IRONC[0]*1.4,paint=MET)
    for s,(a,b) in (((0,-1),((-hx,-hz),(hx,-hz))),((0,1),((hx,hz),(-hx,hz))),((-1,0),((-hx,hz),(-hx,-hz))),((1,0),((hx,-hz),(hx,hz)))):
        n=V(s[0],0,s[1]); a,b=V(a[0],0,a[1]),V(b[0],0,b[1]); L=np.linalg.norm(b-a); m=int(round(L/2.1)) if FAR<2 else 1
        for i in range(m):
            p,q=a+(b-a)*i/m,a+(b-a)*(i+1)/m; c=mix(*BRICK,rng.uniform(.35,.75)); face(M,[p+V(0,y0,0),q+V(0,y0,0),q+V(0,y1,0),p+V(0,y1,0)],n,[c*.8,c*.8,c*1.05,c*1.05],BRK)
            for x in ((p,q) if i==m-1 else (p,)): beam(M,[x+n*.05+V(0,y0,0),x+n*.05+V(0,y1,0)],.17,mix(*BRZ,.45),rng,paint=MET)
            if not FAR:
                for _ in range(7): u,y=rng.uniform(.14,.86),rng.uniform(y0+.2,y1-.15); o=p+(q-p)*u+n*.025; t=(q-p)/np.linalg.norm(q-p); face(M,[o+t*g+V(0,y+e,0) for g,e in ((-.16,-.06),(.16,-.06),(.16,.06),(-.16,.06))],n,mix(X("#94583c"),BRICK[1],rng.random()),BRK)
        if FAR<2: beam(M,[a+n*.06+V(0,3.72,0),b+n*.06+V(0,3.72,0)],.10,mix(*BRZ,.35),rng,paint=MET) if s[1]>=0 else None
    armour(M,rng,3.75,3.1,4.9,1.95,7)
    iron_door(M,rng,(.7,0,-2.5),(0,-1),.6,2.05); hexwin(M,rng,(-1.35,1.35,-2.52),(0,-1),.34)
    for x in (-2.1,2.1): hexwin(M,rng,(x,3.75,-2.47),(0,-1),.46,x<0)
    hexwin(M,rng,(0,3.75,-2.47),(0,-1),.46); hexwin(M,rng,(-1.05,4.25,2.47),(0,1),.34); hexwin(M,rng,(1.9,4.25,2.47),(0,1),.34)
    for z in (-1.22,1.22): hexwin(M,rng,(-3.17,4.25,z),(-1,0),.34)
    kiln(M,rng,3.75,.55,1.15,8.6); organ(M,rng,-3.35,-1.9,(2.2,1.5,0,.9,0,.6,1.2),.33)
    basket_lamp(M,rng,(1.95,1.75,-2.95),.75); beam(M,[V(1.95,2.45,-2.5),V(1.95,2.4,-2.98)],.09,IRONC[0],rng,paint=MET); chain(M,[(1.95,2.4,-2.95),(1.95,2.08,-2.95)],.05,IRONC[1])

def cind_house_c(M,rng):
    """a six-sided tower of tall columns with a bronze helmet, a low wing leaning on it"""
    R=1.75; P=[V(np.cos(a)*R+1.1,0,np.sin(a)*R+.2) for a in [i*np.pi/3 for i in range(6)]]
    for i in range(6): wall_(M,rng,P[(i+1)%6],P[i],5.6,.34,ember=.1)
    for i in range(6): pillar(M,rng,P[i][0],P[i][2],5.75+.0*i,.36,.3) if FAR<2 else None
    helm(M,rng,1.1,.2,2.75,5.6,2.3,5,9)
    body(M,rng,1.5,1.45,2.1,.3,-1.75,.35); armour(M,rng,2.0,2.1,2.1,1.35,5,-1.85,.35)
    iron_door(M,rng,(1.1,0,-1.62),(0,-1),.55,2.0)
    for o,y in (((0,-1),4.2),((.87,.5),4.2),((-.87,.5),4.2),((0,1),2.8),((.87,-.5),2.2)): hexwin(M,rng,(1.1+o[0]*1.84,y,.2+o[1]*1.84),o,.36)
    hexwin(M,rng,(-1.75,1.2,-1.42),(0,-1),.32,True); organ(M,rng,3.35,-.9,(1.7,1.1,.7,0,0,0,0),.32); kiln(M,rng,-3.5,1.1,.55,4.4)
    beam(M,[V(.05,2.35,-1.6),V(.05,2.5,-2.2)],.09,IRONC[0],rng,paint=MET); chain(M,[(.05,2.47,-2.15),(.05,2.2,-2.17)],.05,IRONC[1]); basket_lamp(M,rng,(.05,1.8,-2.17),.7)

def anvil(M,rng,c,yaw=0.,s=1.,hot=True):
    with turned(M,yaw,c):
        rod(M,(0,-.05,0),(0,.42*s,0),.30*s,.26*s,mix(*TIMB,.35),7,paint=BOARD); col=IRONC[1]
        obox(M,(0,.48*s,0),(.22*s,.07*s,.15*s),col*.8,paint=MET); obox(M,(0,.58*s,0),(.13*s,.07*s,.10*s),col*.7,paint=MET); obox(M,(0,.72*s,0),(.32*s,.09*s,.13*s),col*1.05,paint=MET)
        rod(M,(-.30*s,.74*s,0),(-.68*s,.77*s,0),.10*s,.015*s,col,5,paint=MET)
        if hot and not FAR: obox(M,(.05,.84*s,-.02),(.24*s,.03,.035),mix(EMB,HOT,.6),yaw=.4,glow=.9)
def hammer(M,rng,a,b,s=1.,col=None):
    """handle from a to b, the head across its end"""
    a,b=V(*a),V(*b); d=norm(b-a); rod(M,a,b,.028*s,.032*s,TIMB[1],5,paint=BOARD); u=norm(np.cross(d,V(0,0,1)) if abs(d[2])<.9 else V(1,0,0)); rod(M,b-u*.15*s,b+u*.15*s,.075*s,.075*s,IRONC[1] if col is None else col,6,paint=MET)
def barrel__(M,rng,c,r=.32,h=.72,water=False):
    for i in range(8):
        a,b=i*TWO/8,(i+1)*TWO/8; q=lambda t,y,k: V(c[0]+np.cos(t)*r*k,c[1]+y,c[2]+np.sin(t)*r*k); cc=mix(*TIMB,rng.uniform(.3,.8))
        for (y0,k0),(y1,k1) in (((0,.86),(h*.5,1.)),((h*.5,1.),(h,.88))): face(M,[q(a,y0,k0),q(b,y0,k0),q(b,y1,k1),q(a,y1,k1)],V(np.cos((a+b)/2),0,np.sin((a+b)/2)),cc,BOARD)
        for y,k in ((.14,.92),(h-.14,.93)): face(M,[q(a,y-.03,k+.04),q(b,y-.03,k+.04),q(b,y+.03,k+.04),q(a,y+.03,k+.04)],V(np.cos((a+b)/2),0,np.sin((a+b)/2)),IRONC[0]*1.5,MET)
    face(M,[V(c[0]+np.cos(i*TWO/8)*r*.86,c[1]+h-.06,c[2]+np.sin(i*TWO/8)*r*.86) for i in range(8)],V(0,1,0),X("#4a90b8") if water else mix(*TIMB,.7),(0,0) if water else BOARD)

def cind_house_d(M,rng):
    """a workshop: the front open on its hearth, an apron of plates over the anvil, two kilns behind"""
    body(M,rng,3.3,2.1,2.7,skip=((.30,.70,2.1),)); armour(M,rng,3.95,2.9,2.7,1.8,7)
    fire_mouth(M,rng,(0,0,-1.75),(0,-1),1.0,2.1,.85)
    # the apron: bronze plates on two bent iron legs
    with turned(M,0,(0,0,0)):
        for j in range(3 if not FAR else 1):
            a,b=(j/3,(j+1)/3) if not FAR else (0,1); y=lambda t: 2.95-.62*t**1.4; z=lambda t: -2.3-1.75*t; A=[V(x,y(a)-.03,z(a)) for x in np.linspace(-2.1,2.1,5 if not FAR else 2)]; B=[V(x,y(b)+.05+.05*np.cos(x*3),z(b)-.06) for x in np.linspace(-2.1,2.1,5 if not FAR else 2)]
            for i in range(len(A)-1):
                c=mix(*BRZ,rng.uniform(.3,.95)); nn=norm(V(0,1,-.4)); face(M,[A[i],A[i+1],B[i+1],B[i]],nn,[c*.8,c*.8,c*1.08,c*1.08],MET); face(M,[p-V(0,.05,0) for p in (A[i],A[i+1],B[i+1],B[i])],-nn,c*.45,MET); face(M,[B[i],B[i+1],B[i+1]-V(0,.08,0),B[i]-V(0,.08,0)],NF,BRZ[1]*1.1,MET)
        for x in (-1.95,1.95): beam(M,[V(x,0,-3.95),V(x,1.6,-4.0),V(x*.99,2.36,-3.85)],.12,IRONC[0]*1.2,rng,paint=MET); lump(M,(x,.08,-3.95),.2,lambda p,d: mix(*BAS,.8),rng,0,.1,squash=.7)
    for x in (-2.35,2.35): hexwin(M,rng,(x,1.4,-2.42),(0,-1),.34); hexwin(M,rng,(x*.6,1.4,2.42),(0,1),.32)
    iron_door(M,rng,(-3.6,0,.2),(-1,0),.52,1.95); kiln(M,rng,1.7,2.3,.85,7.2); kiln(M,rng,-1.5,2.35,.6,5.6)
    if not FAR:
        anvil(M,rng,(-.75,0,-3.2),.35,1.05); barrel__(M,rng,(1.35,0,-3.1),.32,.7,True); beam(M,[V(.95,1.62,-2.45),V(2.15,1.62,-2.45)],.07,IRONC[0]*1.4,rng,paint=MET)
        for i,x in enumerate((1.05,1.35,1.65,1.98)): hammer(M,rng,(x,1.0,-2.52),(x+.02,1.55,-2.5),.7+.12*(i%2))

def cind_forge(M,rng):
    """the master forge: a hall of tall columns, a mouth of fire two men high, three great kilns, and a ladle on its crane"""
    hx,hz,h=6.2,3.9,4.3
    body(M,rng,hx,hz,h,.42,skip=((.36,.64,3.4),),corner=.6); armour(M,rng,7.2,5.1,h,3.3,11,k=11,crest=True)
    # the hood over the mouth: a block of columns stepped like an organ, its own bronze back
    fire_mouth(M,rng,(0,0,-4.05),(0,-1),1.7,3.7,1.5)
    for s in (-1,1):
        for i,(x,hh) in enumerate(((2.62,4.9),(3.25,3.6),(3.85,2.5),(4.4,1.5))): pillar(M,rng,s*x,-5.0+.1*i,hh+rng.uniform(-.1,.1),.40,.5 if i>1 else 0)
        pillar(M,rng,s*2.62,-5.75,2.3,.4,1.); basket_lamp(M,rng,(s*2.62,2.32,-5.75),1.25)
    armour(M,rng,1.7,2.6,4.35,1.6,5,0,-5.2,k=9,yaw=np.pi/2,drop=.12,ends=.95,brick=False)
    face(M,[V(-2.3,4.4,-6.0),V(2.3,4.4,-6.0),V(1.9,5.2,-6.0),V(1.0,5.75,-6.0),V(0,5.9,-6.0),V(-1.0,5.75,-6.0),V(-1.9,5.2,-6.0)],NF,mix(*BRICK,.35),BRK)
    beam(M,[V(-2.6,4.32,-5.95),V(2.6,4.32,-5.95)],.34,mix(*BAS,.7),rng,paint=BP)
    # the sign of the forge: a bronze hammer over a glowing six-sided stone
    face(M,[V(np.cos(a)*.62,5.08+np.sin(a)*.62,-6.05) for a in SIX],NF,[X("#7af0e0") if np.sin(a)>0 else X("#2fb0b8") for a in SIX],(0,0),glow=.7)
    for i in range(6):
        a,b=SIX[i],SIX[(i+1)%6]; f=lambda t,q,d: V(np.cos(t)*q,5.08+np.sin(t)*q,-6.05-d); face(M,[f(a,.62,.0),f(b,.62,.0),f(b,.80,.12),f(a,.80,.12)],NF,mix(*BRZ,.5+.4*np.sin(a)),MET)
    rod(M,(0,5.6,-6.12),(0,6.35,-6.12),.10,.11,mix(*TIMB,.5),6,paint=BOARD); obox(M,(.12,6.5,-6.12),(.42,.24,.24),mix(*BRZ,.8),paint=MET); obox(M,(.60,6.5,-6.12),(.10,.31,.31),BRZ[1]*1.1,paint=MET); face(M,[V(-.3,6.26,-6.36),V(-.95,6.42,-6.36),V(-.95,6.52,-6.36),V(-.3,6.74,-6.36)],NF,mix(*BRZ,.7),MET); face(M,[V(-.3,6.74,-6.36),V(-.95,6.52,-6.36),V(-.95,6.52,-5.88),V(-.3,6.74,-5.88)],norm(V(-.3,1,0)),BRZ[1]*1.1,MET)
    for x,z,r,hh in ((-3.9,3.7,1.75,12.6),(0,4.2,2.05,15.2),(3.9,3.7,1.75,11.6)): kiln(M,rng,x,z,r,hh,hoops=3)
    for x in (-5.0,5.0): hexwin(M,rng,(x,2.5,-4.32),(0,-1),.55); hexwin(M,rng,(x*1.31,2.6,1.2),(np.sign(x),0),.55); hexwin(M,rng,(x*1.31,2.6,-1.6),(np.sign(x),0),.55)
    iron_door(M,rng,(-6.65,0,-.2),(-1,0),.7,2.3); iron_door(M,rng,(6.65,0,-.2),(1,0),.7,2.3)
    # the crane with its ladle
    x,z=5.6,-6.3; organ(M,rng,x,z,(1.1,.8,.6,.9,.5,.7,.6),.33); rod(M,(x,.6,z),(x,5.2,z),.17,.13,IRONC[0]*1.5,7,paint=MET); beam(M,[V(x,4.9,z),V(x-1.4,5.05,z+.1),V(x-2.6,4.9,z+.2)],.2,IRONC[0]*1.4,rng,paint=MET); beam(M,[V(x,3.4,z),V(x-1.5,4.9,z+.1)],.13,IRONC[0]*1.2,rng,paint=MET); beam(M,[V(x,4.9,z),V(x+.9,4.6,z-.1)],.2,IRONC[0]*1.4,rng,paint=MET); weight(M,rng,(x+.8,4.6,z-.1),.36)
    p=V(x-2.45,0,z+.2); chain(M,[p+V(0,4.85,0),p+V(0,2.75,0)],.08,IRONC[1]*.9)
    for s in (-1,1): beam(M,[p+V(0,2.75,0),p+V(s*.5,2.3,0),p+V(s*.52,1.75,0)],.07,IRONC[0]*1.4,rng,paint=MET)
    pot(M,p+V(0,1.25,0),((.20,0),(.42,.14),(.50,.45),(.50,.70),(.56,.76)),IRONC[1]*.8,10,HOT)
    if not FAR: anvil(M,rng,(-4.3,0,-6.4),.5,1.35); barrel__(M,rng,(-5.6,0,-5.7),.4,.85,True); barrel__(M,rng,(-6.3,0,-5.2),.36,.75)

# ---------------- walls and ways
def cind_wall(M,rng):
    """4 m of standing columns, uneven as an organ, 2.4 to 3.4 m; joins end to end"""
    hs=[3.0,2.5,3.3,2.7,3.1,2.4,2.9]; g=lambda t: hs[int(t*7)%7]
    if FAR==2:
        for s in (-1,1): wall_(M,rng,(2*s,0,-.12*s),(-2*s,0,-.12*s),lambda t: g(t if s<0 else 1-t),.31)
        return
    for i in range(7): pillar(M,rng,-2+4*(i+.5)/7,rng.uniform(-.06,.06),hs[i],.34,1. if rng.random()<.22 else 0.)
def cind_gate(M,rng):
    """two tall clusters of columns, a bronze arch between them, chains with fire baskets; clear width 4.4 m"""
    for s in (-1,1):
        organ(M,rng,s*3.3,0,(6.6,5.6,4.9,3.9,5.2,4.4,5.9,2.6,2.0,3.1,1.7,2.4,2.9),.44,.3); basket_lamp(M,rng,(s*3.3,6.6,0),1.5)
    n=9 if not FAR else 5
    for j in range(n):       # the arch, plate over plate from the crown outwards
        a,b=np.pi*(.10+.80*j/n),np.pi*(.10+.80*(j+1)/n); m=(a+b)/2; e=.10 if j==n//2 else .0; P=lambda t,q,z: V(-np.cos(t)*(2.75+q),3.9+np.sin(t)*(1.7+q),z); c=mix(*BRZ,rng.uniform(.3,.95)); o=V(-np.cos(m),np.sin(m),0)
        for z in (-1,1): face(M,[P(a,0,z*.55),P(b,0,z*.55),P(b,.55+e,z*.6),P(a,.55+e,z*.6)],V(0,0,z),[c*.8,c*.8,c*1.1,c*1.1],MET)
        face(M,[P(a,.55+e,-.6),P(b,.55+e,-.6),P(b,.55+e,.6),P(a,.55+e,.6)],o,c*1.1,MET); face(M,[P(a,0,-.55),P(b,0,-.55),P(b,0,.55),P(a,0,.55)],-o,c*.6,MET)
        if not FAR:
            for z in (-1,1): q=P(a+.02,.3,z*.6); face(M,[q+V(u,v,z*.02) for u,v in ((-.06,0),(0,-.06),(.06,0),(0,.06))],V(0,0,z),BRZ[1]*1.3,MET)
    for z in (-1,1): face(M,[V(np.cos(a)*.5,5.95+np.sin(a)*.5,z*.7) for a in SIX],V(0,0,z),X("#5fe0d4"),(0,0),glow=.6); [face(M,[V(np.cos(t)*q,5.95+np.sin(t)*q,z*(.7+d)) for t,q,d in ((SIX[i],.5,0),(SIX[(i+1)%6],.5,0),(SIX[(i+1)%6],.68,.05),(SIX[i],.68,.05))],V(0,0,z),mix(*BRZ,.8),MET) for i in range(6)]
    for x in (-1.3,1.3): chain(M,[(x,5.1,0),(x,3.75,0)],.06,IRONC[1]); basket_lamp(M,rng,(x,3.3,0),.95)
def cind_channel(M,rng):
    """4 m of fire channel along x: a low kerb of cut columns and running slag between; joins end to end"""
    n=4 if not FAR else 1
    for i in range(n):
        a,b=-2+4*i/n,-2+4*(i+1)/n; z=lambda x: .0; q=lambda x,s: V(x,.055,s*.52)
        c=[mix(EMB,HOT,rng.uniform(.0,.35)) for _ in range(2)]; mid=[V(a,.075,0),V(b,.075,0)]
        for s in (-1,1): face(M,[q(a,s),q(b,s),mid[1],mid[0]],V(0,1,0),[EMB*.62,EMB*.62,HOT,HOT],(0,0),glow=1.)
        if not FAR:
            for _ in range(3): x=rng.uniform(a,b-.3); w=rng.uniform(.2,.5); zz=rng.uniform(-.4,.3); face(M,[V(x,.085,zz),V(x+w,.085,zz+.05),V(x+w*.8,.085,zz+.16),V(x+w*.1,.085,zz+.13)],V(0,1,0),SOOT*1.1,BP)
    for s in (-1,1):
        k=9 if not FAR else 3
        for i in range(k): x=-2+4*(i+.5)/k; h=.15+.03*np.sin(i*2.3)+rng.uniform(-.02,.03) if not FAR else .16; obox(M,(x,h-.13,s*.72),(2/k-.01,.13,.20),mix(mix(*BAS,rng.uniform(.4,1.)),ASH,.2),yaw=rng.uniform(-.04,.04) if not FAR else 0,paint=BP)
def cind_grate(M,rng):
    """the same 4 m of channel with an iron grate to walk across, 2 m wide"""
    cind_channel(M,rng)
    if FAR: obox(M,(0,.17,0),(1.0,.03,.95),IRONC[0]*1.3,paint=MET); return
    for i in range(11): z=-.75+.15*i; obox(M,(0,.18,z),(1.0,.022,.035),IRONC[0]*(1.3+.4*(i%2)),paint=MET)
    for x in (-1.,-.33,.33,1.): obox(M,(x,.165,0),(.05,.04,.98),IRONC[1]*.8,paint=MET)
    for s in (-1,1): face(M,[V(-1,.2,s*.92),V(1,.2,s*.92),V(1.05,-.02,s*1.45),V(-1.05,-.02,s*1.45)],V(0,1,s*.4),mix(*BRZ,.55),MET); [face(M,[V(x,.02,s*1.4),V(x+.05,.02,s*1.4),V(x+.05,.205,s*.95),V(x,.205,s*.95)],V(0,1,s*.4),BRZ[1]*1.2,MET) for x in (-.7,-.25,.2,.65)]
def cind_basin(M,rng):
    """the heart of the city: a six-sided pool of fire, an anvil on an island of columns, the oldest hammer lying on it"""
    R=2.5; k=6
    for i in range(k):
        a,b=i*np.pi/3,(i+1)*np.pi/3; p,q=V(np.cos(a)*R,0,np.sin(a)*R),V(np.cos(b)*R,0,np.sin(b)*R); wall_(M,rng,q,p,lambda t: .62,.27,hs=.08,ember=0,top=True); m=norm(p+q)
        face(M,[p*.9+V(0,.34,0),q*.9+V(0,.34,0),V(0,.42,0)],V(0,1,0),[EMB*.7,EMB*.7,HOT*1.1],(0,0),glow=1.)
        face(M,[p*.93+V(0,.6,0),q*.93+V(0,.6,0),q*.9+V(0,.3,0),p*.9+V(0,.3,0)],-m,EMB*.6,BP,glow=.3); pillar(M,rng,p[0],p[2],1.05 if i%2 else .85,.36,.0)
    organ(M,rng,0,0,(1.3,1.0,.8,1.1,.7,.95,.75),.38,.0)
    c=V(0,1.28,0); col=IRONC[1]*1.05
    obox(M,c+V(0,.10,0),(.50,.12,.34),col*.8,paint=MET); obox(M,c+V(0,.32,0),(.27,.14,.2),col*.7,paint=MET); obox(M,c+V(0,.60,0),(.68,.17,.28),col,paint=MET); rod(M,c+V(-.62,.64,0),c+V(-1.35,.70,0),.20,.03,col,6,paint=MET)
    hammer(M,rng,c+V(.75,.86,-.15),c+V(-.15,.92,.05),2.2,BRZ[1]); [basket_lamp(M,rng,(np.cos(i*np.pi/3)*R,1.05,np.sin(i*np.pi/3)*R),.8) for i in (1,3,5)]

# ---------------- things people work with
def cind_lamp(M,rng):
    """three columns and a fire basket"""
    for (x,z),h in zip(((0,0),(.36,.1),(.1,-.36)),(1.75,.8,.5)): pillar(M,rng,x,z,h,.21,.6)
    basket_lamp(M,rng,(0,1.76,0),1.15)
def cind_anvil(M,rng):
    """a smith's place under the sky: anvil, water barrel, a rack of hammers and tongs, coals in a stone ring"""
    anvil(M,rng,(-.2,0,-.5),.3,1.15); barrel__(M,rng,(.95,0,-.35),.34,.75,True)
    for x in (-1.1,.7): beam(M,[V(x,0,.85),V(x,1.55,.85)],.11,TIMB[0],rng)
    for y in (1.0,1.45): beam(M,[V(-1.25,y,.82),V(.85,y,.82)],.08,mix(*TIMB,.7),rng)
    for i,x in enumerate((-.95,-.62,-.28,.05,.4)): hammer(M,rng,(x,.75,.74),(x,1.38,.76),.8+.25*(i%2),BRZ[1] if i==2 else None)
    for i in range(6): a=i*np.pi/3; pillar(M,rng,1.35+np.cos(a)*.42,.75+np.sin(a)*.42,.45+.08*(i%2),.22)
    for i in range(7): a=i*2.4; lump(M,(1.35+np.cos(a)*.2*(i>0),.42,.75+np.sin(a)*.2*(i>0)),.15,lambda p,d,f=i: mix(EMB,HOT,.5+.4*d[1]) if f%3 else SOOT,rng,0,.2,glow=.7)
def cind_bellows(M,rng):
    """the great bellows: a leather lung between two boards on an iron frame, a long lever, a bronze snout blowing into a hearth"""
    for i in range(7):
        a=np.pi*(-.5+i/6*1.0)+np.pi/2; pillar(M,rng,np.cos(a)*.72,-1.9-np.sin(a)*.0+(.35 if i in(0,6) else 0)-.55*np.sin(a)+.2,.62+.1*(i%2),.24)
    face(M,[V(np.cos(i*TWO/8)*.6,.42,-1.95+np.sin(i*TWO/8)*.42) for i in range(8)],V(0,1,0),EMB*.8,(0,0),glow=.9)
    for i in range(6): a=i*2.4; lump(M,(np.cos(a)*.3*(i>0),.46,-1.95+np.sin(a)*.24),.17,lambda p,d,f=i: mix(EMB,HOT,.6+.4*d[1]) if f%2 else SOOT,rng,0,.2,glow=.8)
    y0=.75; Z=lambda t: -.75+2.1*t; W=lambda t: .20+.55*np.sin(np.pi*min(1,t*.72+.08)); up=lambda t: .14+.85*t
    k=6; folds=5
    for lev,(o,c) in enumerate(((0.,mix(*TIMB,.6)),(1.,mix(*TIMB,.85)))):
        for i in range(k):
            a,b=i/k,(i+1)/k; P=[V(-W(a),y0+o*up(a),Z(a)),V(W(a),y0+o*up(a),Z(a)),V(W(b),y0+o*up(b),Z(b)),V(-W(b),y0+o*up(b),Z(b))]
            face(M,P,V(0,1 if lev else -1,0),c*rng.uniform(.92,1.08),BOARD)
            for s in (-1,1):
                u,v=V(s*W(a),y0+o*up(a),Z(a)),V(s*W(b),y0+o*up(b),Z(b)); face(M,[u-V(0,.05,0),v-V(0,.05,0),v+V(0,.05,0),u+V(0,.05,0)],V(s,0,0),c*.7,BOARD)
    for i in range(k):
        a,b=i/k,(i+1)/k
        for j in range(folds):
            f=lambda t,q: (y0+up(t)*q/folds,W(t)*(1. if q%2==0 else .80))
            for s in (-1,1): (ya,wa),(yb,wb),(yc,wc),(yd,wd)=f(a,j),f(b,j),f(b,j+1),f(a,j+1); face(M,[V(s*wa,ya,Z(a)),V(s*wb,yb,Z(b)),V(s*wc,yc,Z(b)),V(s*wd,yd,Z(a))],V(s,.7 if j%2 else -.5,0),LEATH*(1.15 if j%2 else .75),CL)
    for j in range(folds): f=lambda q: (y0+up(1)*q/folds,W(1)*(1. if q%2==0 else .8)); (ya,wa),(yb,wb)=f(j),f(j+1); face(M,[V(-wa,ya,Z(1)),V(wa,ya,Z(1)),V(wb,yb,Z(1)),V(-wb,yb,Z(1))],V(0,.6 if j%2 else -.4,1),LEATH*(1.1 if j%2 else .75),CL)
    rod(M,(0,y0+.06,-.7),(0,y0-.12,-1.5),.15,.07,BRZ[1],7,paint=MET)
    for x in (-.85,.85): beam(M,[V(x,0,.1),V(x,1.1,.2),V(x,2.25,.35)],.14,IRONC[0]*1.3,rng,paint=MET)
    beam(M,[V(-.95,2.2,.35),V(.95,2.2,.35)],.13,IRONC[0]*1.4,rng,paint=MET); beam(M,[V(0,1.95,1.5),V(0,2.3,.35),V(.0,2.75,-1.2)],.11,mix(*TIMB,.8),rng); chain(M,[(0,1.95,1.42),(0,1.62,1.32)],.05,IRONC[1]); rope(M,[(0,2.73,-1.15),(0,1.75,-1.2)],.025,HEMP); lump(M,(0,1.7,-1.2),.08,lambda p,d: REDF,rng,0,0)
    for x in (-.6,.6): beam(M,[V(x,0,1.1),V(x*.9,.75,1.0)],.12,TIMB[0],rng)
def stone_gem(M,rng,c,r,col):
    """a bondstone: a cut six-sided stone with a light in it"""
    c=V(*c); P=lambda q,y,o=0.: [c+V(np.cos(a+o)*r*q,y*r,np.sin(a+o)*r*q) for a in SIX]; A,B,C=P(.45,1.5),P(1.,.7),P(.4,-.4)
    for i in range(6):
        j=(i+1)%6; m=V(np.cos(SIX[i]+.52),0,np.sin(SIX[i]+.52)); face(M,[B[i],B[j],A[j],A[i]],norm(m+V(0,.9,0)),[col,col,mix(col,1.,.6),mix(col,1.,.6)],(0,0),glow=.6); face(M,[C[i],C[j],B[j],B[i]],norm(m-V(0,.4,0)),[col*.6,col*.6,col,col],(0,0),glow=.45)
    face(M,A,V(0,1,0),mix(col,1.,.75),(0,0),glow=.6)
def cind_stall(M,rng):
    """the smith's counter: bondstones on cushions, breastplates for beasts, a roof of bronze plates"""
    for x in (-1.55,1.55):
        for z,h in ((-.85,2.25),(.85,2.7)): beam(M,[V(x,-.1,z),V(x,h,z)],.13,IRONC[0]*1.3,rng,paint=MET)
    for j in range(3 if not FAR else 1):
        t0,t1=(j/3,(j+1)/3) if not FAR else (0,1); f=lambda t,e: (2.95-.75*t**1.3+e,1.15-2.5*t); (ya,za),(yb,zb)=f(t0,-.02),f(t1,.05); X_=np.linspace(-1.95,1.95,5 if FAR<2 else 2)
        for a,b in zip(X_,X_[1:]):
            c=mix(*BRZ,rng.uniform(.3,.95)); nn=norm(V(0,1,-.35)); face(M,[V(a,ya,za),V(b,ya,za),V(b,yb,zb-.08),V(a,yb,zb-.08)],nn,[c*.8,c*.8,c*1.1,c*1.1],MET); face(M,[V(a,ya-.05,za),V(b,ya-.05,za),V(b,yb-.05,zb-.08),V(a,yb-.05,zb-.08)],-nn,c*.45,MET); face(M,[V(a,yb,zb-.08),V(b,yb,zb-.08),V(b,yb-.09,zb-.06),V(a,yb-.09,zb-.06)],NF,BRZ[1]*1.1,MET)
    wall_(M,rng,(1.5,0,-.62),(-1.5,0,-.62),.82,.24,ember=0.); obox(M,(0,.88,-.55),(1.68,.06,.42),mix(*TIMB,.6),paint=BOARD)
    if FAR: return
    face(M,[V(-1.4,.945,-.9),V(.35,.945,-.9),V(.35,.945,-.25),V(-1.4,.945,-.25)],V(0,1,0),X("#6a2438"),CL); face(M,[V(-1.4,.945,-.975),V(.35,.945,-.975),V(.35,.62,-.985),V(-1.4,.62,-.985)],NF,X("#7a2a40"),CL)
    for x,c,s in ((-1.12,"#46d6c8",.13),(-.72,"#f0a83a",.12),(-.32,"#8a6cf0",.14),(.08,"#5ab8f4",.12)): lump(M,(x,.97,-.58),.17,lambda p,d: X("#e8d8b4"),rng,0,.05,squash=.35); stone_gem(M,rng,(x,1.09,-.58),s,X(c))
    # plates on a stand, a helmet with ears for a beast
    beam(M,[V(-1.5,1.75,.8),V(1.5,1.75,.8)],.08,IRONC[0]*1.4,rng,paint=MET)
    for x,c in ((-1.0,TEAL),(.05,mix(*BRZ,.8)),(1.0,REDF)):
        for j in range(3): w0,w1,yy=.36-.05*j,.40-.05*j,1.72-.27*j; face(M,[V(x-w0,yy,.70),V(x+w0,yy,.70),V(x+w1*.86,yy-.30,.64),V(x,yy-.38,.60),V(x-w1*.86,yy-.30,.64)],NF,[c*1.1,c*1.1,c*.75,c*.7,c*.75],MET); strip(M,(x-w0,yy-.02,.68),(x+w0,yy-.02,.68),NF,.05,BRZ[1],MET)
    c=V(1.05,.94,-.55); n=8
    for j,(r0,y0,r1,y1) in enumerate(((.25,0,.25,.16),(.25,.16,.17,.30),(.17,.30,0,.35))): [face(M,[c+V(np.cos(t)*r,y,np.sin(t)*r) for t,r,y in ((i*TWO/n,r0,y0),((i+1)*TWO/n,r0,y0),((i+1)*TWO/n,r1,y1),(i*TWO/n,r1,y1))],norm(V(np.cos((i+.5)*TWO/n),.3+.8*j,np.sin((i+.5)*TWO/n))),mix(*BRZ,.6+.2*(j%2)),MET) for i in range(n)]
    for s in (-1,1): rod(M,c+V(s*.2,.2,0),c+V(s*.40,.48,0),.07,.01,X("#e8d8b4"),5,paint=MET)
    basket_lamp(M,rng,(-1.55,1.55,-1.0),.6); chain(M,[(-1.55,1.95,-1.0),(-1.55,2.2,-.95)],.045,IRONC[1])
def cind_cart(M,rng):
    """an ore cart on 3 m of rail along x, heaped with glowing ore"""
    for s in (-1,1): obox(M,(0,.12,s*.42),(1.6,.045,.045),IRONC[1],paint=MET)
    for i in range(5): obox(M,(-1.3+.65*i,.04,0),(.12,.06,.68),mix(*TIMB,rng.uniform(.1,.6)),yaw=rng.uniform(-.05,.05),paint=BOARD)
    P=lambda t: (.55+.18*t,.34+.13*t,.42+.62*t); (a0,b0,y0),(a1,b1,y1)=P(0),P(1)
    for n,q in ((V(0,-.2,-1),((-a0,-b0),(a0,-b0),(a1,-b1),(-a1,-b1))),(V(0,-.2,1),((-a0,b0),(a0,b0),(a1,b1),(-a1,b1))),(V(-1,-.2,0),((-a0,-b0),(-a0,b0),(-a1,b1),(-a1,-b1))),(V(1,-.2,0),((a0,-b0),(a0,b0),(a1,b1),(a1,-b1)))):
        c=mix(*IRONC,rng.uniform(.3,.7)); c=mix(c,X("#9a5230"),.3); face(M,[V(q[0][0],y0,q[0][1]),V(q[1][0],y0,q[1][1]),V(q[2][0],y1,q[2][1]),V(q[3][0],y1,q[3][1])],norm(n),[c*.7,c*.7,c*1.15,c*1.15],MET)
    for s in (-1,1): obox(M,(0,1.03,s*(b1+.01)),(a1+.05,.05,.04),mix(*BRZ,.7),paint=MET); obox(M,(s*(a1+.01),1.03,0),(.04,.05,b1),mix(*BRZ,.7),paint=MET); [rod(M,(x,.29,s*.36),(x,.29,s*.47),.20,.20,IRONC[1]*1.1,9,paint=MET) for x in (-.36,.36)]
    face(M,[V(-a1,.95,-b1),V(a1,.95,-b1),V(a1,.95,b1),V(-a1,.95,b1)],V(0,1,0),SOOT,BP)
    for i in range(11): lump(M,(rng.uniform(-.5,.5),1.0+.1*rng.random(),rng.uniform(-.28,.28)),rng.uniform(.13,.22),lambda p,d,f=i: mix(EMB,HOT,.4+.4*d[1]) if f%3==0 else mix(*BAS,.4+.4*d[1]),rng,0,.22,glow=.35 if i%3==0 else 0.)
def cind_ingots(M,rng):
    """bars stacked crosswise and a heap of coal"""
    for j in range(4):
        for i in range(4-j//2): x=(-.42+.28*i+.14*(j//2)); obox(M,((x,.09+.15*j,0) if j%2==0 else (0,.09+.15*j,x)),((.115,.065,.52) if j%2==0 else (.52,.065,.115)),mix(*((BRZ[0],BRZ[1]) if (i+j)%3 else (IRONC[0]*1.6,IRONC[1]*1.4)),rng.uniform(.5,1.)),paint=MET)
    for i in range(13): a=i*2.4; r=.11*np.sqrt(i)*1.6; lump(M,(1.35+np.cos(a)*r,.30-.4*r*r+.05,.1+np.sin(a)*r),.22-.03*(i%3),lambda p,d: mix(X("#1e1b22"),X("#4a4550"),.5+.5*d[1]),rng,0,.2)
    hammer(M,rng,(1.1,.0,-.75),(1.35,.62,-.25),1.1)
def pot(M,c,prof,col,n=9,inside=None):
    """something turned: (radius, height) from the foot up"""
    c=V(*c); n=n if not FAR else 5
    for (r0,y0),(r1,y1) in zip(prof,prof[1:]):
        for i in range(n): a,b=i*TWO/n,(i+1)*TWO/n; m=(a+b)/2; face(M,[c+V(np.cos(t)*r,y,np.sin(t)*r) for t,r,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1))],norm(V(np.cos(m)*(y1-y0),r0-r1,np.sin(m)*(y1-y0))),col*(.75+.45*y1/prof[-1][1]),MET)
    if inside is not None: r,y=prof[-1]; face(M,[c+V(np.cos(i*TWO/n)*r*.92,y-.03,np.sin(i*TWO/n)*r*.92) for i in range(n)],V(0,1,0),inside,(0,0),glow=.9 if inside is HOT else 0.)
def cind_table(M,rng):
    """the common table: a slab on column stumps, stools, mugs and a pot kept warm on coals"""
    for x in (-.8,.8): pillar(M,rng,x,0,.66,.34)
    obox(M,(0,.73,0),(1.45,.08,.55),mix(mix(*BAS,.9),ASH,.35),paint=BP); obox(M,(0,.73,0),(1.49,.04,.59),mix(*BRZ,.7),paint=MET)
    for x,z in ((-1.0,-1.0),(0,-1.1),(1.0,-.95),(-.55,1.0),(.6,1.05)): pillar(M,rng,x,z,.42,.24)
    if FAR: return
    for x,z in ((-1.0,-.25),(.05,-.3),(.95,.2),(-.5,.28)): rod(M,(x,.81,z),(x,.99,z),.065,.075,mix(*BRZ,.8),7,paint=MET); face(M,[V(x+np.cos(a)*.055,.985,z+np.sin(a)*.055) for a in SIX],V(0,1,0),X("#f4ead0"),(0,0))
    pot(M,(.35,.81,.05),((.13,0),(.23,.08),(.24,.18),(.19,.25),(.22,.28)),IRONC[1]*.8,9,X("#c8702e")); lump(M,(-.15,.86,.12),.13,lambda p,d: X("#d89a50")*(.9+.2*d[1]),rng,0,.06,squash=.6)

NAMES=("cind_house_a","cind_house_b","cind_house_c","cind_house_d","cind_forge","cind_wall","cind_gate","cind_channel","cind_grate","cind_basin","cind_lamp","cind_anvil","cind_bellows","cind_stall","cind_cart","cind_ingots","cind_table")
STAND=("cind_house_a","cind_house_b","cind_house_c","cind_house_d","cind_forge","cind_wall","cind_gate","cind_channel","cind_grate","cind_basin","cind_stall")
