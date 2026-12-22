"""Trees and bushes: a tapered trunk with roots, limbs running into rounded tufts of leaf cards over a
small dark core. Near and far versions share the tuft layout and the colour ramp so nothing pops."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc
from prop_kit import *

def noise3(p,f=1.7,seed=0.):
    p=np.asarray(p,float)*f+seed
    return (np.sin(p[...,0]*1.7+np.sin(p[...,2]*2.3))+np.sin(p[...,1]*2.9+np.sin(p[...,0]*1.3))+np.sin(p[...,2]*2.1+p[...,1]))/3

def bark(lo,hi,moss="#4a6030",moss_amt=1.,height=5.):
    lo,hi,moss=hexc(lo),hexc(hi),hexc(moss)
    def c(p,n):
        t=smooth(0,height,p[1]); q=mix(lo,hi,t)*(1+.10*noise3(p,3.1))
        m=smooth(.05,.55,noise3(p,1.9,2.)+.5*n[0]-.35*n[2]-p[1]*.22+.25)*moss_amt
        return mix(q,moss*(1+.15*noise3(p,5.)),m*.85)
    return c

# shade .. lit tops; aimed at #37542f / #5e7d4c / #7f9f50 on screen
OAK_C=["#45663a","#587c40","#729648","#8cae50","#a4c058"]
BIRCH_C=["#45683e","#5a8042","#729648","#8aaa4e","#a2ba5c"]
GIANT_C=["#3a5c3c","#4b7040","#638744","#7c9e4c","#94b054"]
def shade_of(stops,y0,y1,local=.76):
    def c(p,d,s):
        h=(p[1]-y0)/(y1-y0); t=local*(d[1]*.55+.45)+(1-local)*h+s
        return ramp(stops,t)*V(.95,.95,1.08)*(1+.05*noise3(p,1.3))
    return c
def hue(rng):
    """one tuft a touch yellower, the next cooler"""
    h=rng.uniform(-1,1); return np.array([1+.10*h,1+.025*h,1-.11*h])

def roots(M,rng,n,r,reach,col):
    for i in range(n):
        a=i*2*np.pi/n+rng.uniform(-.4,.4); d=V(np.cos(a),0,np.sin(a)); l=reach*rng.uniform(.75,1.2)
        limb(M,spline([d*r*.35+V(0,r*1.5,0),d*r*.95+V(0,r*.32,0),d*l+V(0,-.12,0)],2),np.linspace(r*.42,r*.07,5),col,5,cap=True,rng=rng)

def crown_tree(M,rng,far,clumps,trunk_pts,trunk_r,col,stops,cards,cell="leaf",card=1.,root=(5,1.2),limbs=True,paint=(-.55,.35),far_cards=5,far_size=1.65):
    cs=np.array([c for c,r in clumps]); rs=np.array([r for c,r in clumps])
    y0=(cs[:,1]-rs*.75).min(); y1=(cs[:,1]+rs*.8).max(); C=(cs*rs[:,None]**2).sum(0)/(rs**2).sum(); R=np.linalg.norm(cs-C,axis=1).max()+rs.mean()
    color=shade_of(stops,y0,y1)
    M.paint=paint
    if far==2:   # horizon stand-in: a few facets per tuft
        limb(M,[trunk_pts[0],trunk_pts[-2]],[trunk_r[1],trunk_r[-2]],col,3,cap=False); M.paint=(0,0)
        for c,r in clumps: octa(M,c,r*.95,lambda p,d: ramp(stops,.22+.5*np.clip(d[1]*.55+.45,0,1)*np.clip((p[1]-y0)/(y1-y0)+.3,0,1)),rng,.25,.82)
        return
    if far:
        limb(M,trunk_pts,trunk_r,col,5,cap=False)
    else:
        pts=spline(trunk_pts,3); limb(M,pts,np.interp(np.linspace(0,1,len(pts)),np.linspace(0,1,len(trunk_r)),trunk_r),col,11 if trunk_r[0]>1.2 else 9,ridge=.11,rng=rng,cap=False)
        if root: roots(M,rng,root[0],trunk_r[1],root[1],col)
        if limbs:
            tp=np.asarray(trunk_pts,float); top=tp[-1,1]
            for c,r in clumps:
                y=np.clip(c[1]-rng.uniform(2.2,3.6)*r*.8,top*.55,top*.98)
                a=V(np.interp(y,tp[:,1],tp[:,0]),y,np.interp(y,tp[:,1],tp[:,2])); b=np.asarray(c,float)
                m=mix(a,b,.5)+V(0,-.18*np.linalg.norm((b-a)[[0,2]]),0)+rng.normal(0,.12,3)
                w=np.interp(y,tp[:,1],np.interp(np.linspace(0,1,len(tp)),np.linspace(0,1,len(trunk_r)),trunk_r))
                limb(M,spline([a,m,b],2),np.linspace(w*.62,.05,5),col,5,cap=False)
    M.paint=(0,0)
    core=lambda p,d: ramp(stops,.14+.36*np.clip(d[1]*.6+.4,0,1)*np.clip((p[1]-y0)/(y1-y0)+.45,0,1))
    for c,r in clumps:
        tint=hue(rng)
        if far:
            leafy(M,c,r*.78,core,rng,cell,-1,tint=tint)
            clump(M,c,r,far_cards,rng,color,(C,R),far_size,cell,.15,tilt=.45,out=.7,tint=tint)
        else:
            leafy(M,c,r*.6,core,rng,cell,0,tint=tint)
            clump(M,c,r,max(14,int(cards*(r/rs.mean())**1.4)),rng,color,(C,R),card,cell,.3,tint=tint)

def ring(rng,n,rad,y,r,a0=0.,jy=.35,jr=.12):
    out=[]
    for i in range(n):
        a=a0+i*2*np.pi/n+rng.uniform(-.22,.22); q=rad*rng.uniform(.92,1.08)
        out.append((V(np.cos(a)*q,y+rng.uniform(-jy,jy),np.sin(a)*q),r*rng.uniform(1-jr,1+jr)))
    return out

def oak(far):
    def f(M,rng):
        g=np.random.default_rng(11)
        cl=[(V(.2,9.9,-.1),1.75)]+ring(g,5,2.85,6.9,1.55,.3,.55)+ring(g,3,1.75,8.75,1.5,1.0,.3)+ring(g,2,2.55,5.25,1.02,2.2,.2)+[(V(-.1,7.5,.2),1.7)]
        crown_tree(M,rng,far,cl,[V(0,-.45,0),V(.04,.35,0),V(.16,2.2,.05),V(-.05,4.1,0),V(.08,6.0,-.05),V(.1,8.2,0)],[.92,.58,.46,.38,.26,.12],
                   bark("#63463a","#8d6e4c"),OAK_C,40,"leaf",1.0,(6,1.35))
    return f
def birch(far):
    def f(M,rng):
        g=np.random.default_rng(5)
        cl=[(V(.25,8.7,0),1.15),(V(-.55,7.7,.4),1.2),(V(1.0,7.2,-.5),1.15),(V(-1.35,6.4,-.55),1.0),(V(.9,5.9,.9),1.05),(V(-.3,5.6,1.3),.8),(V(.1,6.9,-.9),.95),(V(1.65,6.3,.2),.85),(V(-1.3,7.0,.9),.8)]
        white,dark=hexc("#e6e2d4"),hexc("#4a4440")
        def col(p,n):
            band=smooth(.30,.46,noise3(V(p[0]*.6,p[1]*3.4,p[2]*.6),1.6))
            q=mix(white,hexc("#c4bfb4"),smooth(-.2,.8,-n[0])); q=mix(q,dark,band*.9)
            return mix(q,hexc("#5a5448"),smooth(1.1,0,p[1]))
        crown_tree(M,rng,far,cl,[V(0,-.45,0),V(0,.3,0),V(.18,2.3,.05),V(.02,4.6,0),V(.16,6.7,-.05),V(.25,8.3,0)],[.45,.29,.23,.18,.12,.06],
                   col,BIRCH_C,34,"small",1.08,(4,.65),paint=(-.25,.6))
    return f
def giant(far):
    def f(M,rng):
        g=np.random.default_rng(23)
        cl=[(V(.4,17.6,-.3),3.0)]+ring(g,6,5.6,12.6,2.7,.2,.9)+ring(g,4,3.4,15.6,2.8,.9,.5)+ring(g,3,5.6,10.1,1.9,1.9,.4)+[(V(-.3,13.4,.4),3.2),(V(.5,11,-.6),2.4)]
        crown_tree(M,rng,far,cl,[V(0,-.6,0),V(.05,.5,0),V(.3,3.6,.1),V(-.15,7.2,0),V(.15,10.8,-.1),V(.2,14.6,0)],[2.0,1.32,1.02,.86,.62,.3],
                   bark("#55402f","#7d6044",moss_amt=1.5,height=9.),GIANT_C,46,"leaf",.86,(8,3.0),paint=(-.65,.3),far_cards=3,far_size=1.9)
    return f

# ---- conifers
def skirt_cone(M,base,top,r,color0,color1,sides,rng,jag=.28,sway=.1,apex_lift=0.):
    """a cone whose rim zigzags: a distant fir, or the dense inside of a near one"""
    a0=rng.uniform(0,6.3); n=sides*2
    ring_=[]
    for i in range(n):
        a=a0+i*2*np.pi/n; q=r*((1.0 if i%2==0 else 1-jag)*rng.uniform(.9,1.08))
        ring_.append(base+V(np.cos(a)*q,(-.10 if i%2==0 else .06)*r+rng.uniform(-.04,.04)*r,np.sin(a)*q))
    for i in range(n):
        P=np.array([ring_[i],ring_[(i+1)%n],top]); N=[norm(norm(p-base)*V(1,0,1)+V(0,.75,0)) for p in P[:2]]; N.append(norm(N[0]+N[1]+V(0,.6,0)))
        M.add(P,M._orient(P,np.array([(0,1,2)]),np.array(N)),N,[color0*(1 if i%2 else 1.07),color0*(1.07 if i%2 else 1),color1],(0,sway))

def pine(height,radius,tiers,per,stops,barkc=("#4a342a","#6e4e38"),lean=0.,snow=False,sweep=0.):
    def mk(far):
        def f(M,rng):
            col=bark(*barkc,moss_amt=.5,height=height*.6)
            axis=lambda t: V(lean*t*t,height*t,0)
            frost=lambda c,k: mix(c,hexc("#e8f4ff"),k) if snow else c
            y_first=.17
            if far:   # stacked jagged cones
                limb(M,[axis(0)+V(0,-.45,0),axis(.25)],[radius*.16,radius*.13],col,3 if far==2 else 5,cap=False)
                nt=2 if far==2 else 5
                for i in range(nt):
                    t=i/nt; y=y_first-.02+(.9-y_first)*t; rr=radius*((1-t)**.85*.9+.12)*(1.08 if far==2 else 1)
                    skirt_cone(M,axis(y),axis(min(1.02,y+(.55 if far==2 else .36))),rr,frost(ramp(stops,.22+.25*t),.25),frost(ramp(stops,.62+.3*t),.65),5 if far==2 else 7,rng,.34,apex_lift=0)
                return
            M.paint=(-.55,.3)
            limb(M,[axis(t)+V(0,-.45 if t==0 else 0,0) for t in np.linspace(0,.93,6)],np.linspace(radius*.17,.05,6),col,8,ridge=.1,rng=rng,cap=False)
            roots(M,rng,4,radius*.13,radius*.34,col)
            M.paint=(0,0)
            for i in range(5):   # a dense heart, so the silhouette stays a full cone
                t=i/5; y=y_first+.05+(.86-y_first)*t; rr=radius*((1-t)**.85*.62+.08)
                skirt_cone(M,axis(y),axis(min(.99,y+.27)),rr,frost(ramp(stops,.16+.3*t),.2),frost(ramp(stops,.4+.3*t),.45),6,rng,.25)
            for i in range(tiers):
                t=i/(tiers-1); y=y_first+(.92-y_first)*t; rr=radius*((1-t)**.85*.92+.14)
                for k in range(per):
                    a=2*np.pi*(k+.5*(i%2)+i*.17)/per+rng.uniform(-.2,.2); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0])
                    l=rr*rng.uniform(.82,1.14)*(1+sweep*d[0]); p=axis(y)+V(0,rng.uniform(-.3,.3)*height/tiers,0)
                    droop=(.46-.26*t)*rng.uniform(.8,1.2)
                    pts=[p+d*l*.05+V(0,l*.24,0),p+d*l*.6+V(0,l*(.10-droop*.5),0),p+d*l*1.05+V(0,-l*droop*.95,0)]
                    wid=[l*.26,l*.40,l*.13]
                    tw=rng.uniform(-.3,.3); sv=[norm(s+V(0,tw,0))]*3
                    base=.24+.42*t+rng.uniform(-.09,.09)
                    cols=[ramp(stops,base-.1),ramp(stops,base+.16),ramp(stops,base+.36)]
                    if snow: cols=[frost(cols[0],.15),frost(cols[1],.55),hexc("#f4f9ff")]
                    nr=[norm(d*.35+V(0,.9,0)),norm(d*.6+V(0,.8,0)),norm(d*.85+V(0,.55,0))]
                    ribbon(M,pts,sv,wid,cols,nr,[0,.12,.3],"needle")
            top=axis(.89); tc=ramp(stops,.8) if not snow else hexc("#f4f9ff")
            for k in range(3):
                a=k*np.pi/3; s=V(np.cos(a),0,np.sin(a))
                ribbon(M,[top+V(0,-height*.02,0),axis(1.04)],[s,s],[radius*.2,radius*.04],[ramp(stops,.55),tc],[norm(V(s[2],.8,-s[0]))]*2,[.1,.25],"needle")
        return f
    return mk
PINE=pine(10.6,2.85,13,12,["#2a4c46","#355c4a","#47704c","#5f8852","#7ea05c"])
SNOWPINE=pine(9.7,2.75,12,12,["#2e505a","#3d6462","#527a6c","#6e9280","#94b09c"],snow=True,barkc=("#43343a","#665058"))
STORMPINE=pine(6.6,2.15,9,11,["#2c4c56","#3a5e62","#4c746c","#668a78","#8aa68c"],barkc=("#453840","#6a5656"),lean=1.15,sweep=.28)

# ---- palm
def palm(far):
    def f(M,rng):
        pts=np.array([V(1.15*t*t,7.4*t,0) for t in np.linspace(-.05,1,5 if far else 15)])
        rr=np.linspace(.29,.15,len(pts))
        if not far: rr=rr*(1+.13*(np.arange(len(pts))%2)); rr[0]*=1.4; rr[1]*=1.15
        M.paint=(-.4,1.6)
        limb(M,pts,rr,lambda p,n: ramp(["#6e5236","#98744e","#bb9866"],p[1]/7.4)*(1+.13*np.sin(p[1]*9)),5 if far else 9,cap=False)
        M.paint=(0,0); top=V(1.15,7.45,0)
        n=9 if far!=2 else 5
        for ringi,(cnt,L,lift,dark) in enumerate(((n,3.5,.45,0.),(5,2.5,1.15,.12)) if not far else ((n,3.6,.55,0.),)):
            for i in range(cnt):
                a=i*2*np.pi/cnt+ringi*.6+rng.uniform(-.2,.2); d=V(np.cos(a),0,np.sin(a)); s=V(-d[2],0,d[0]); l=L*rng.uniform(.85,1.12)
                m=2 if far==2 else 3 if far else 6
                path=[top+d*l*t+V(0,l*(lift*t-(lift+.32)*t*t),0) for t in np.linspace(.03,1,m)]
                w=[l*.27*np.sin(np.pi*(.16+.8*t))+.02 for t in np.linspace(0,1,m)]
                cols=[ramp(["#2c5a32","#47823a","#73a23e","#aebc4c"],.12+.8*t+rng.uniform(-.08,.08)-dark) for t in np.linspace(0,1,m)]
                nr=[norm(d*.25*(j/m)+V(0,1,0)) for j in range(m)]
                for q in ((-1,1) if not far else (0,)):   # two halves folded down from the rib
                    if far: ribbon(M,path,[s]*m,[x*1.15 for x in w],cols,nr,list(np.linspace(0,.4,m)),"frond")
                    else:
                        sv=norm(s*q+V(0,-.42,0)); 
                        half_ribbon(M,path,sv,w,cols,[norm(x+s*q*.5) for x in nr],list(np.linspace(0,.4,m)),q)
        if not far:
            for k,a in enumerate((0,2.1,4.2,5.4)):
                lump(M,top+V(np.cos(a)*.24,-.22-.08*(k%2),np.sin(a)*.24),.2,lambda p,d: ramp(["#4a3020","#80582e","#b08844"],d[1]*.5+.5),rng,1,.04)
    return f
def half_ribbon(M,pts,sv,widths,colors,normals,sway,side):
    n=len(pts); P=[];N=[];C=[];U=[];U2=[]
    for i in range(n):
        for j in (0,1):
            P.append(pts[i]+sv*widths[i]*j); N.append(normals[i]); C.append(colors[i]*(1 if j else .9)); U.append((0,sway[i])); U2.append(cell_uv("frond",i/(n-1),.5+.5*j*side))
    F=[]
    for i in range(n-1): a=i*2; F+=[(a,a+1,a+3),(a,a+3,a+2)]
    P=np.array(P); F=M._orient(P,np.array(F),np.array(N)); F=np.vstack([F,F[:,::-1]]); M.add(P,F,N,C,np.array(U),uv2=np.array(U2),occ=.4)

# ---- giant mushrooms
def cap(M,c,r,h,seg,col_top,col_rim,gill,glow_gill=.55):
    prof=[(0,h),(.34*r,h*.93),(.66*r,h*.70),(.90*r,h*.36),(1.0*r,h*.04),(.90*r,-h*.10)]
    cols=[ramp(col_top,v) for v in (1,.85,.62,.42,.28)]+[hexc(col_rim)]
    def lathe(pr,cols,glows,sign):
        P=[];N=[];C=[];U=[]
        for i,(q,y) in enumerate(pr):
            j0,j1=max(i-1,0),min(i+1,len(pr)-1); tq,ty=pr[j1][0]-pr[j0][0],pr[j1][1]-pr[j0][1]
            for k in range(seg):
                a=2*np.pi*k/seg; wob=1+.05*np.sin(a*3+c[0])*(q/r)
                P.append(V(c[0]+np.cos(a)*q*wob,c[1]+y*wob,c[2]+np.sin(a)*q*wob)); nn=norm(V(np.cos(a)*-ty,tq,np.sin(a)*-ty))*sign
                N.append(nn if q>0 else V(0,sign,0)); C.append(cols[i]*(1 if k%2 or sign>0 else .72)); U.append((glows[i],0))
        F=[]
        for i in range(len(pr)-1):
            for k in range(seg):
                a,b=i*seg+k,i*seg+(k+1)%seg; F+=[(a,b,a+seg),(b,b+seg,a+seg)]
        P=np.array(P); M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,np.array(U))
    lathe(prof,cols,[0,0,0,0,.15,.5],1)
    lathe([(.90*r,-h*.10),(.55*r,h*.02),(.14*r,h*.16)],[hexc(gill),hexc(gill),hexc(gill)*.7],[glow_gill,glow_gill,.2],-1)
def mushtree(far):
    def f(M,rng):
        for (x,z,h,r) in ((0,0,4.15,1.9),(1.15,.6,2.4,1.0),(-.95,.7,1.7,.75)):
            M.paint=(-.3,.3)
            limb(M,spline([V(x,-.3,z),V(x+.02,.35,z),V(x+.14,h*.55,z),V(x,h+.1,z)],1 if far else 3),
                 np.interp(np.linspace(0,1,4 if far else 10),[0,.2,.6,1],[r*.30,r*.19,r*.12,r*.17]),lambda p,n: ramp(["#8f86a0","#d8ccc4","#f4ead8"],p[1]/(h*.8)),3 if far==2 else 6 if far else 10,cap=False)
            M.paint=(0,0)
            cap(M,V(x,h-.08,z),r,r*.58,6 if far==2 else 10 if far else 18,["#53308c","#7a48b8","#a868d8"],"#e6b4f8","#c8a0f0")
            if not far:
                for k in range(9):
                    a=k*2.4+x; q=.22+.6*((k*.37)%1); y=h-.08+r*.58*(1-q*q*.85)
                    lump(M,V(x+np.cos(a)*r*q,y,z+np.sin(a)*r*q),r*(.09+.05*(k%3==0)),lambda p,d: hexc("#f2e4ff"),rng,0,.08,squash=.45,normal_up=1.,glow=.7)
                skirt=V(x+.06,h*.78,z)
                cap(M,skirt,r*.34,r*.16,10,["#c8b0d8","#e8dcf0","#f6eefc"],"#e0c8f0","#d8c0f0",.25)
    return f

# ---- bushes
BUSH_C=["#456a38","#577e3e","#6e9444","#88aa4c","#a2bc56"]; BERRY_C=["#47683c","#5a7c40","#709046","#8aa84e","#a4ba58"]
BUSH_P=[(V(0,.62,0),.66),(V(.6,.38,.12),.5),(V(-.55,.4,-.18),.52),(V(.08,.34,.52),.45),(V(-.1,.35,-.52),.42)]
BERRY_P=[(V(0,.55,0),.56),(V(.45,.36,.12),.42),(V(-.4,.38,-.15),.44),(V(0,.32,.4),.36)]
def bush_body(M,rng,parts,stops,n,cell,size,far=False):
    cs=np.array([c for c,r in parts]); top=max(c[1]+r*.8 for c,r in parts); C=V(cs[:,0].mean(),.2,cs[:,2].mean()); color=shade_of(stops,-.1,top,.45)
    for c,r in parts:
        core=lambda p,d: ramp(stops,.1+.45*np.clip(p[1]/top,0,1))
        tint=hue(rng)
        if far: leafy(M,c,r*.78,core,rng,cell,-1,tint=tint); clump(M,c,r,4,rng,color,(C,1.),1.6,cell,.18,tilt=.45,out=.68,tint=tint)
        else: leafy(M,c,r*.72,core,rng,cell,0,tint=tint); clump(M,c,r,n,rng,color,(C,1.),size,cell,.18,tilt=.55,out=.82,tint=tint)
def bush(M,rng,far=False): bush_body(M,rng,BUSH_P,BUSH_C,27,"leaf",1.14,far)
def bush_far(M,rng): bush(M,rng,True)
def berries(M,rng,n,r,per):
    for i in range(n):
        c,rr=BERRY_P[i%4]; d=norm(V(np.cos(i*2.4),rng.uniform(.05,.9),np.sin(i*2.4))); p=c+d*rr*V(1,.8,1)*1.04
        for k in range(per):
            q=p+V(rng.uniform(-.08,.08),-.07*k,rng.uniform(-.08,.08))
            octa(M,q,r,lambda pp,dd: ramp(["#7a1030","#d8264a","#ff5a5a","#ffb0a0"],dd[1]*.55+.45),rng,.02,glow=.1)
def berrybush(M,rng): bush_body(M,rng,BERRY_P,BERRY_C,24,"leaf",1.02); berries(M,rng,13,.075,2)
def berrybush_far(M,rng): bush_body(M,rng,BERRY_P,BERRY_C,0,"leaf",1.,True); berries(M,rng,6,.09,1)
