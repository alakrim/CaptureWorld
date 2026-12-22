"""Meadow and undergrowth: grass clumps, flower groups with clover, ferns, reeds with cattails."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *
from prop_rocks import blades

def grass(M,rng):
    """one tuft, white (coloured by shaders/grass.gdshader, red = blade tone): five tall bent blades of
    three triangles and twelve short single ones, 27 in all"""
    P=[];N=[];F=[];C=[]
    for i in range(17):
        tall=i<5
        a=i*2.4+rng.uniform(-.4,.4); o=V(np.cos(a),0,np.sin(a)); s=V(-o[2],0,o[0]); b=o*(.34 if tall else .48)*np.sqrt((i+.4 if tall else i-4.5)/(5 if tall else 12))
        h=rng.uniform(.56,.8) if tall else rng.uniform(.34,.56); w=(.0175 if tall else .0145)*rng.uniform(.8,1.2); tone=rng.uniform(0,1); i0=len(P)
        out=norm(o*rng.uniform(.3,1)+s*rng.uniform(-1,1)); lean=out*h*rng.uniform(.18,.6)
        tip=b+lean+V(0,h*(1.0-.12*(i%3==0)),0)
        if tall:
            m=b+lean*.3+V(0,h*.66,0)
            P+=[b-s*w,b+s*w,m-s*w*.6,m+s*w*.6,tip]; F+=[(i0,i0+2,i0+1),(i0+1,i0+2,i0+3),(i0+2,i0+4,i0+3)]
        else:
            P+=[b-s*w,b+s*w,tip]; F+=[(i0,i0+2,i0+1)]
        n=5 if tall else 3; N+=[V(0,1,0)]*n; C+=[V(tone,tone,tone)]*n
    M.add(np.array(P),np.array(F),np.array(N),np.array(C),np.zeros((len(P),2)))

def petals(M,p,up,n,r,col,heart,rng,sway):
    """one bloom: n pointed petals around a raised yellow eye"""
    up=norm(up); a=norm(np.cross(up,V(.3,.1,.9))); b=np.cross(up,a); turn=rng.uniform(0,6.3)
    for k in range(n):
        q=turn+2*np.pi*k/n; d=a*np.cos(q)+b*np.sin(q); s=np.cross(up,d); w=r*np.pi/n*.8
        P=np.array([p,p+d*r*.62+s*w+up*r*.22,p+d*r*1.06+up*r*.28,p+d*r*.62-s*w+up*r*.22]); N=[norm(up+d*.25)]*4
        F=M._orient(P,np.array([(0,1,2),(0,2,3)]),np.array(N)); M.add(P,F,N,[col*.82,col,col,col],(.04,sway),occ=.05)
    Q=[p+up*r*.42]+[p+(a*np.cos(q)+b*np.sin(q))*r*.34+up*r*.14 for q in np.arange(5)*1.2566]; Q=np.array(Q); N=[up]+[norm(up+(x-p)*6) for x in Q[1:]]
    F=np.array([(0,1+k,1+(k+1)%5) for k in range(5)]); M.add(Q,M._orient(Q,F,np.array(N)),N,[heart*1.1]+[heart*.85]*5,(.04,sway),occ=.05)

def stem(M,b,t,bend,c0,c1,w=.011,sway=.5):
    m=mix(b,t,.55)+bend; s=norm(np.cross(t-b,V(.2,0,1)))*w
    P=np.array([b-s,b+s,m+s*.8,m-s*.8,t+s*.6,t-s*.6]); N=[norm(V(0,1,.4))]*6
    F=np.array([(0,1,2),(0,2,3),(3,2,4),(3,4,5)]); F=np.vstack([F,F[:,::-1]]); M.add(P,F,N,[c0,c0,mix(c0,c1,.6),mix(c0,c1,.6),c1,c1],np.array([(0,0),(0,0),(0,sway*.5),(0,sway*.5),(0,sway),(0,sway)]),occ=.1)

def clover(M,p,r,rng,col):
    turn=rng.uniform(0,6.3)
    for k in range(3):
        a=turn+k*2.0944; d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0])
        P=np.array([p,p+d*r*.7+s*r*.55+V(0,.012,0),p+d*r*.92+V(0,.004,0),p+d*r*1.1+s*r*.18,p+d*r*.7-s*r*.55+V(0,.012,0)]); P[3]=p+d*r*1.08-s*r*.1+V(0,.014,0)
        N=[norm(V(0,1,0)+d*.2)]*5; F=M._orient(P,np.array([(0,1,2),(0,2,3),(0,3,4)]),np.array(N)); M.add(P,F,N,[col*.78,col*1.08,col*1.18,col*1.08,col],(0,0),occ=.1)

def flowerpatch(M,rng,coarse=False):
    """a loose drift some 2.2 m wide: fifteen small blooms on thin stems, standing at the grass tips.
    Petals carry UV2.y = 1: shaders/prop.gdshader turns them white, yellow or violet, patch by patch."""
    white,heart=V(1,.98,.93),hexc("#ffbe22")
    for i in range(15):
        a=i*2.39996+rng.uniform(-.5,.5); q=1.08*np.sqrt((i+.5)/15)*rng.uniform(.75,1.1); b=V(np.cos(a)*q,0,np.sin(a)*q*.8)
        h=rng.uniform(.29,.44); lean=V(rng.uniform(-.05,.05),0,rng.uniform(-.05,.05)); t=b+V(0,h,0)+lean; r=rng.uniform(.055,.072)
        up=norm(V(0,1,0)+lean*4+V(rng.uniform(-.25,.25),0,rng.uniform(-.25,.25))); u=norm(np.cross(up,V(.3,.1,.9))); v=np.cross(up,u); turn=rng.uniform(0,6.3)
        if coarse:   # one broad quad: still a white or yellow dot at sixty metres
            r*=1.6; P=np.array([t+u*r,t+v*r,t-u*r,t-v*r]); N=[up]*4
            M.add(P,M._orient(P,np.array([(0,1,2),(0,2,3)]),np.array(N)),N,white,(.12,.4),uv2=(0,1),occ=.05); continue
        P=[t-up*.008]+[t+(u*np.cos(turn+k*np.pi/5)+v*np.sin(turn+k*np.pi/5))*r*(1. if k%2==0 else .48)+up*(.02 if k%2==0 else .004) for k in range(10)]
        P=np.array(P); N=[up]*11; F=M._orient(P,np.array([(0,1+k,1+(k+1)%10) for k in range(10)]),np.array(N))
        M.add(P,F,N,[white*.9]+[white]*10,(.07,.5),uv2=(0,1),occ=.05)
        Q=np.array([t+up*.012+(u*np.cos(k*1.5708)+v*np.sin(k*1.5708))*r*.36 for k in range(4)])
        M.add(Q,M._orient(Q,np.array([(0,1,2),(0,2,3)]),np.array([up]*4)),[up]*4,heart,(.1,.5),occ=.05)
        side=norm(np.cross(up,V(np.cos(a),0,np.sin(a))))*.009   # stem: one blade, seen from both sides
        S=np.array([b-side,b+side,t-up*.012]); M.add(S,np.array([(0,1,2),(0,2,1)]),[V(0,1,0)]*3,[hexc("#4a7a2c"),hexc("#4a7a2c"),hexc("#86a842")],np.array([(0,0),(0,0),(0,.5)]),occ=.1)
    if not coarse:
        for k in range(5):
            c=V(rng.uniform(-.7,.7),0,rng.uniform(-.55,.55)); blades(M,c,rng,2,.24,.1,"#3c6428","#96ae46",.022)

def shroom(M,p,h,r,cap0,cap1,rng,spots=True):
    limb(M,[p+V(0,-.03,0),p+V(.01,h*.6,0),p+V(0,h,0)],[r*.34,r*.26,r*.24],lambda q,n: hexc("#e8dcc4")*(.8+.2*min(1,(q[1]-p[1])/h)),5,cap=False)
    seg=8; top=p+V(0,h+r*.75,0)
    rim=[p+V(np.cos(a)*r,h,np.sin(a)*r) for a in np.arange(seg)*2*np.pi/seg]; mid=[p+V(np.cos(a)*r*.68,h+r*.55,np.sin(a)*r*.68) for a in np.arange(seg)*2*np.pi/seg]
    Q=np.array(rim+mid+[top,p+V(0,h+r*.12,0)]); N=[norm(x-(p+V(0,h-r*.3,0))) for x in Q[:-1]]+[V(0,-1,0)]
    F=[];
    for i in range(seg):
        j=(i+1)%seg; F+=[(i,j,seg+j),(i,seg+j,seg+i),(seg+i,seg+j,2*seg)]
    F=M._orient(Q,np.array(F),np.array(N)); under=np.array([(2*seg+1,i,(i+1)%seg) for i in range(seg)]); under=M._orient(Q,under,np.tile(V(0,-1,0),(len(Q),1)))
    M.add(Q,np.vstack([F,under]),N,[hexc(cap0)]*seg+[mix(hexc(cap0),hexc(cap1),.6)]*seg+[hexc(cap1),hexc("#d8c4a0")],(0,0))
    if spots:
        for k in range(4):
            a=k*1.7+.4; q=p+V(np.cos(a)*r*.5,h+r*.64,np.sin(a)*r*.5); octa(M,q,r*.12,lambda pp,d: hexc("#fff6e4"),rng,.2,.5)

def fern(M,rng,coarse=False):
    for i in range(6 if coarse else 11):
        inner=i>=8; a=i*2.4+rng.uniform(-.25,.25); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0])
        l=(rng.uniform(.62,.95) if not inner else rng.uniform(.5,.65)); lift=1.15 if not inner else 2.2; droop=.95 if not inner else 1.1
        ts=np.linspace(0,1,3 if coarse else 5); path=[d*(.04+l*t)+V(0,l*(lift*t-droop*t*t)+.02,0) for t in ts]
        w=[l*.26*np.sin(np.pi*(.18+.76*t)) for t in ts]
        cols=[ramp(["#1f4c2e","#356b30","#5e9236","#a4bc4a"],(.05 if not inner else .3)+.75*t+rng.uniform(-.08,.08)) for t in ts]
        nr=[norm(V(0,1,0)+d*(t-.35)*.8) for t in ts]
        ribbon(M,path,[norm(s+V(0,rng.uniform(-.25,.25),0))]*len(ts),[x*(1.3 if coarse else 1) for x in w],cols,nr,list(ts*.5),"frond")
    for k,(x,z,h,r) in enumerate(() if coarse else ((.52,.34,.13,.11),(.66,.2,.08,.075),(.45,.52,.06,.055))):
        shroom(M,V(x,0,z),h,r,"#b8341e","#e8622e",rng,k<2)

def reeds(M,rng,coarse=False):
    for i in range(9 if coarse else 20):
        a=i*2.4+rng.uniform(-.3,.3); o=V(np.cos(a),0,np.sin(a)); s=norm(V(-o[2],0,o[0])+o*rng.uniform(-.5,.5)); b=o*rng.uniform(.04,.45); h=rng.uniform(.75,1.6); lean=o*h*rng.uniform(.1,.45)
        ts=(0,.5,.82,1.); path=[b+lean*t*t+V(0,h*(t-.12*t**3*(1.5 if i%4==0 else 0)),0) for t in ts]
        w=[x*(1.6 if coarse else 1) for x in (.034,.03,.02,.002)]; tone=rng.uniform(-.1,.1)
        cols=[ramp(["#2c4c30","#4c7432","#86a040","#c2c264"],t*.9+tone) for t in ts]
        ribbon(M,path,[s]*4,w,cols,[norm(V(0,1,0)+o*.5)]*4,[0,.25,.55,.8])
    for i in range(6):
        a=i*1.9+.5; o=V(np.cos(a),0,np.sin(a)); b=o*rng.uniform(.05,.32); h=rng.uniform(1.25,1.85); lean=o*h*rng.uniform(.03,.14); t=b+V(0,h,0)+lean
        if not coarse: stem(M,b,t,-lean*.25,hexc("#4c6e30"),hexc("#9aa84c"),.012,.6)
        d=norm(t-b); limb(M,[t-d*.26,t-d*.22,t-d*.02,t+d*.02],[.018,.046,.044,.014],lambda p,n: hexc("#6e4426")*(1.05+.25*n[1]+.15*n[0]),3 if coarse else 6,cap=False,sway=.55)
        if not coarse: stem(M,t,t+d*.16,V(0,0,0),hexc("#8a7a44"),hexc("#cbb878"),.006,.65)
