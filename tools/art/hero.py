"""The two beasts on the poster, built by hand: the fire hounds (ignis line) and the leaf-backed grazer
(bramlet, flora_grazor). Same bone names as the four-legged plan, so the animation code drives them unchanged."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc, Sculpt, Mesh
import faces, locks, paint

DARK=V(.14,.08,.08)

def weigh(s,pts):
    """the same soft-min skinning bake() uses, for hand-built pieces"""
    pts=np.atleast_2d(pts); names=list(s.bones); D=np.stack([q.d(pts) for q in s.prims],1); W=np.exp(-(D-D.min(1,keepdims=True))/.028)
    B=np.zeros((len(pts),len(names)))
    for j,q in enumerate(s.prims): B[:,names.index(q.bone)]+=W[:,j]
    return B/B.sum(1,keepdims=True)

def add(M,P,F,N,C,w,glow=0.,flut=0.,line=1.0,geo=None):
    P=np.asarray(P,float); N=norm(np.asarray(N,float)); F=np.asarray(F)
    F=M._orient(P,F,N if geo is None else norm(np.asarray(geo,float)))
    n=len(P); uv=np.zeros((n,2)); uv[:,0]=glow; uv[:,1]=flut
    w=np.asarray(w,float); w=np.tile(w,(n,1)) if w.ndim==1 else w
    M.add(P,F,N,np.clip(np.asarray(C,float),0,1),uv,w=w,line=line)

def flame(M,P,W,out,w,cols,glow=0.,flut=.4,line=.45):
    """one thick flame of the mane on a bezier path: rounded at the root, S-shaped, a soft ridge lighter than its edges"""
    prof=(.46,.90,1.0,.78,.50,.25); ts=(0,.12,.32,.52,.70,.85); V_=[];N=[];C=[];gl=[];fl=[];a=[]; root,mid,tip_=cols
    ring=((-1,0),(-.62,.78),(0,1),(.62,.78),(1,0)); m=len(ring)
    for t,pw in zip(ts,prof):
        c,d=locks.bezier(P,t); d=norm(d); u=norm(out-d*np.dot(out,d)); x=np.cross(d,u)
        for a_,b_ in ring:
            V_.append(c+x*a_*W*pw+u*b_*W*.44*pw); N.append(norm(u*(.35+.75*b_)+x*a_*.45+V(0,.55,0)))
            col=grad((root,mid,tip_),min(1,max(0,t*1.35+.34*abs(a_)-.30))); C.append(col)   # red at the root and along the ridge, yellow at the edges and point; gl.append(glow*(.6+.4*t)); fl.append(flut*t*t); a.append(line*smooth(.35,.75,t))
    tp,d=locks.bezier(P,1.); V_.append(tp); N.append(norm(out+V(0,.55,0))); C.append(tip_); gl.append(glow); fl.append(flut); a.append(line*.7)
    n=len(ts); F=[]
    for i in range(n-1):
        for k in range(m): q,q2=i*m+k,i*m+(k+1)%m; F+=[(q,q2,q+m),(q2,q2+m,q+m)]
    for k in range(m): F.append(((n-1)*m+k,(n-1)*m+(k+1)%m,n*m))
    F+=[(0,2,1),(0,3,2),(0,4,3)]
    closed(M,V_,F,N,C,w,np.array(gl),np.array(fl),np.array(a))

def closed(M,P,F,N,C,w,glow=0.,flut=0.,line=1.0):
    """a closed shell: wound outward by the sign of its volume, so no face can show its outline from the front"""
    P=np.asarray(P,float); F=np.asarray(F); q=P-P.mean(0)
    if np.einsum("ij,ij->i",q[F[:,0]],np.cross(q[F[:,1]],q[F[:,2]])).sum()<0: F=F[:,::-1]
    n=len(P); uv=np.zeros((n,2)); uv[:,0]=glow; uv[:,1]=flut
    w=np.asarray(w,float); w=np.tile(w,(n,1)) if w.ndim==1 else w
    M.add(P,F,norm(np.asarray(N,float)),np.clip(np.asarray(C,float),0,1),uv,w=w,line=line)

def grad(cols,t):
    k=len(cols)-1; t=min(max(t,0),1)*k; i=min(int(t),k-1)
    return mix(cols[i],cols[i+1],t-i)

def tuft(M,p0,flow,up,L,W,w,cols,flick=.25,arch=.16,side=0.,twist=.7,glow=0.,flut=.35,soft=None,rings=5,line=.36):
    """one slim lock: rooted at p0, sweeping along flow, S-curved, tapered, a little twisted, its tip lifting"""
    f=norm(flow); o=norm(np.asarray(up,float)-f*np.dot(up,f)); r=norm(np.cross(f,o)); Y=V(0,1,0)
    B=(p0-o*W*.3, p0+f*L*.34+o*L*arch+r*L*side-Y*L*flick*.55, p0+f*L*.72+o*L*arch*.25-r*L*side*.7-Y*L*flick*.2, p0+f*L*.95+o*L*.06+Y*L*flick*1.15)
    prof,ts=((.62,1.0,.74,.44,.19),(0,.2,.43,.66,.85)) if rings==5 else ((.62,1.0,.62,.25),(0,.23,.52,.80))
    P=[];N=[];G=[];C=[];gl=[];fl=[];a=[]
    for i,t in enumerate(ts[:rings]):
        c,d=locks.bezier(B,t); d=norm(d); u=norm(o-d*np.dot(o,d)); x=np.cross(d,u); an=twist*(t-.3); u,x=u*np.cos(an)+x*np.sin(an),x*np.cos(an)-u*np.sin(an)
        wd=W*prof[i]; sf=soft(c) if callable(soft) else soft
        for k,(a_,b_) in enumerate(((-1,0),(0,.55),(1,0))):
            nl=norm(x*a_*.75+u*(1.0 if b_ else .35)); P.append(c+x*a_*wd+u*b_*wd); G.append(nl)
            N.append(nl if soft is None else norm(nl*.16+sf+V(0,.25,0))); C.append(grad(cols,t**.9+(.05 if b_ else -.04))); gl.append(glow*(.45+.55*smooth(.3,.95,t))); fl.append(flut*t*t); a.append(line*smooth(.1,.6,t))
    tip,d=locks.bezier(B,1.); P.append(tip); G.append(norm(d)); N.append(norm(d if soft is None else norm(d)*.3+(soft(tip) if callable(soft) else soft)+V(0,.25,0))); C.append(cols[-1]); gl.append(glow); fl.append(flut); a.append(line*.8)
    F=[]; n=len(ts[:rings])
    for i in range(n-1):
        for k in range(3):
            q,q2=i*3+k,i*3+(k+1)%3; F+=[(q,q2,q+3),(q2,q2+3,q+3)]
    for k in range(3): F.append(((n-1)*3+k,(n-1)*3+(k+1)%3,n*3))
    F.append((0,2,1))
    closed(M,P,F,N,C,w,np.array(gl),np.array(fl),np.array(a))

def leaf(M,p,d,up,L,W,w,c0,c1,rib,flut=.25,droop=.06,line=.8):
    """a pointed leaf with a dark midrib, gently cupped, with its own underside"""
    d=norm(d); u=norm(np.asarray(up,float)-d*np.dot(up,d)); r=np.cross(d,u)
    pts=[p]; cols=[mix(c0,rib,.3)]; ts=[0]
    for t,wd in((.32,1.02),(.70,.74)):
        c=p+d*L*t+u*L*(.07*np.sin(np.pi*t)-droop*t*t)
        for k in(-1,0,1): pts.append(c+r*k*W*wd+u*(W*.22*abs(k)*wd)); cols.append(mix(mix(c0,c1,t),rib,.72 if k==0 else 0)); ts.append(t)
    pts.append(p+d*L-u*L*droop); cols.append(c1); ts.append(1)
    F=[(0,1,2),(0,2,3),(1,4,2),(2,4,5),(2,5,3),(3,5,6),(4,7,5),(5,7,6)]
    P=np.array(pts); n=len(P); N=[norm(u+r*(.3 if i in(3,6) else -.3 if i in(1,4) else 0)) for i in range(n)]; C=np.array(cols); fl=flut*np.array(ts)**2
    add(M,P,F,N,C,w,0,fl,line*np.array([.2,1,.3,1,1,.3,1,1]),geo=np.tile(u,(n,1)))
    add(M,P-u*.006,F,[norm(-u+V(0,.9,0)*.6)]*n,C*V(.72,.76,.7),w,0,fl,line*.6,geo=np.tile(-u,(n,1)))

def ribbon(M,s,skin,v,w,pts,width,side,core,edge,glow=0.,lift=.009,top=False):
    """a flame-shaped stripe lying on the skin: a bezier in (z, y) projected from the side, or in (z, x) from above"""
    B=[V(side*y,.75,z) for z,y in pts] if top else [V(side*.1,y,z) for z,y in pts]; n=V(0,1,0) if top else V(side,0,0); P=[];N=[];C=[];W=[]; steps=10
    for i in range(steps):
        t=i/(steps-1); p,dv=locks.bezier(B,t); across=norm(np.cross(n,norm(dv)))
        wd=width*np.interp(t,(0,.14,.34,.66,1),(.08,.80,1.0,.46,0))
        for x in(-1,0,1):
            q=skin.cast(p+across*wd*x,n,.55); g=s.grad(q[None])[0]; P.append(q+g*(lift if x==0 else lift*.6)); N.append(g)
            C.append(core if x==0 else edge); W.append(w[np.linalg.norm(v-q,axis=1).argmin()])
    F=[]
    for i in range(steps-1):
        q=i*3; F+=[(q,q+1,q+3),(q+1,q+4,q+3),(q+1,q+2,q+4),(q+2,q+5,q+4)]
    add(M,P,F,N,C,np.array(W),glow,0,0.)

def shape(M,skin,c,x,up,n,pts,col,bone,lift,glow=0.):
    """a flat painted patch on the skin; pts in the (x, up) frame around c, fanned from their centre"""
    def put(a,b): q=c+x*a+up*b; return skin.cast(q,n,.07)+n*lift
    pts=np.asarray(pts,float); m=pts.mean(0); ring=len(pts)
    P=[put(*m)]+[put(*((q+m)/2)) for q in pts]+[put(*q) for q in pts]; F=[]
    for k in range(ring):
        k2=(k+1)%ring; F+=[(0,1+k,1+k2),(1+k,1+ring+k,1+k2),(1+k2,1+ring+k,1+ring+k2)]
    add(M,P,F,np.tile(n,(len(P),1)),np.tile(col,(len(P),1)),_one(M,bone),glow,0,0.)

def _one(M,bone):
    w=np.zeros(len(M.names)); w[M.names.index(bone)]=1; return w

def ear(M,w,base,d,face,L,W,outer,inner,tipc):
    """a tall pointed ear: a cupped outer shell and a pale inside"""
    d=norm(d); f=norm(face-d*np.dot(face,d)); r=np.cross(d,f)
    def shell(rows,cols,dep,off,scale,line):
        P=[];N=[];C=[]
        for (t,wd),col in zip(rows,cols):
            c=base+d*L*t+off
            for k in(-1,-.55,0,.55,1):
                P.append(c+r*k*W*wd*scale+f*(dep*W*(k*k-1)*wd)); N.append(norm(f*(1 if dep>0 else 1)+r*(-k*.5))); C.append(col)
        P.append(base+d*L+off); N.append(f); C.append(cols[-1]); F=[]
        for i in range(len(rows)-1):
            for k in range(4): q=i*5+k; F+=[(q,q+1,q+5),(q+1,q+6,q+5)]
        for k in range(4): q=(len(rows)-1)*5+k; F.append((q,q+1,len(P)-1))
        return P,F,N,C
    rows=((0,.8),(.3,1.0),(.62,.66))
    P,F,N,C=shell(rows,(outer,outer,mix(outer,tipc,.5)),.55,V(0,0,0),1.,1)
    add(M,P,F,N,C,w,line=.9)
    add(M,[p-f*W*.12 for p in P],F,[-x for x in N],[mix(c,tipc,.15) for c in C],w,line=.9)
    P,F,N,C=shell(((.08,.55),(.34,.66),(.60,.34)),(mix(inner,outer,.25),inner,mix(inner,outer,.3)),.3,f*W*.1,.9,0)
    P[-1]=base+d*L*.84+f*W*.08
    add(M,P,F,N,C,w,line=.2)

def bake(M,s,tris,cell,colour):
    m=s.bake(tris,cell); C=colour(m["v"],m["n"],m); M.add(m["v"],m["f"],m["n"],np.clip(C,0,1),(0,0),w=m["w"]); return m

def quad_bones(s,shoulder,hip,front,hind,neck,head,hr,tail):
    """front / hind: (upper pivot, knee, ankle, paw) for the right side; x is mirrored"""
    s.bone("root",V(0,hip,.2)); s.bone("chest",V(0,shoulder,0),"root"); s.bone("neck",V(*neck),"chest")
    h=V(*head); s.bone("head",h+V(0,-.2*hr,.55*hr),"neck"); s.bone("jaw",h+V(0,-.5*hr,-.25*hr),"head")
    for i,(q,chain) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        up,kn=chain[0],chain[1]; s.bone(f"leg{i}u",V(q*up[0],up[1],up[2]),"root" if i>1 else "chest"); s.bone(f"leg{i}l",V(q*kn[0],kn[1],kn[2]),f"leg{i}u")
    for i in range(len(tail)-1): s.bone(f"tail{i+1}",V(*tail[i]),"root" if i==0 else f"tail{i}")
    s.bone("eyes",h+V(0,0,-.08),"head")   # moved onto the eyes once they are placed

# ======================================================================== fire hounds
def hound(b):
    st=b.get("stage",1); vis=b["visual"]; rng=np.random.default_rng(40+st)
    main,belly,acc=(hexc(vis["colors"][k]) for k in("main","belly","accent")); G=vis["glow"]
    k=st-1; wide=(1.0,1.10,1.22)[k]; mz=(1.0,1.16,1.32)[k]; hz=(1.22,1.45,1.7)[k]; bold=(1.0,1.2,1.42)[k]; tz=(1.0,1.14,1.28)[k]
    dark=main.mean()<.25
    if dark:   # the old hound: a charcoal coat under a white-gold mane
        coat=mix(main,V(.36,.11,.08),.22); shade=mix(main,DARK,.5); mane=(hexc("#a8340c"),hexc("#ff8a14"),hexc("#ffc948"),hexc("#fff6cc")); cream=hexc("#b58c72"); glowc=hexc("#ffb02a")
    else:
        coat=mix(hexc("#d44c18"),main,.3); shade=mix(coat,V(.36,.05,.02),.62); glowc=hexc("#ffa41c")
        mane=(hexc("#d83806"),hexc("#ff6408"),hexc("#ffa012"),hexc("#ffe468")) if st==1 else (hexc("#b82408"),hexc("#f04a06"),hexc("#ff880c"),hexc("#ffd44a"))
        cream=hexc("#ffd68a")
    HR=.182*(1+.04*k); H=V(0,1.17,-.62)
    front=((.135,.70,-.27),(.145,.43,-.235),(.14,.17,-.30),(.14,.055,-.33))
    hind=((.13,.72,.30),(.155,.47,.20),(.145,.22,.40),(.145,.055,.33))
    TAIL=[(0,.75,.45),(.08,.64,.64),(.22,.61,.82),(.37,.69,.97)]
    s=Sculpt(); quad_bones(s,.75,.73,front,hind,(0,.82,-.36),H,HR,TAIL)
    X=V(wide,1,1)
    # deep chest, narrow waist, round haunch
    s.ell(V(0,.71,-.23)*1,V(.175,.225,.25)*X,"chest","body",.10); s.ell(V(0,.645,-.27),V(.13,.165,.165)*X,"chest","body",.09)
    s.cone(V(0,.72,-.12),V(0,.755,.14),.165*wide,.112*wide,"chest","body",.11); s.cone(V(0,.755,.14),V(0,.735,.30),.112*wide,.15*wide,"root","body",.10)
    s.ell(V(0,.735,.31),V(.155,.165,.18)*X,"root","body",.10)
    s.cone(V(0,.78,-.34),V(0,1.08,-.55),.15*wide,.092*wide,"neck","body",.10)
    s.ell(V(0,.84,-.27),V(.15,.15,.17)*X,"chest","body",.11)
    s.ell(V(0,1.05,-.46),V(.135,.16,.13)*X,"neck","mane",.09,pitch=.5); s.ell(V(0,.93,-.33),V(.19,.175,.17)*X,"neck","mane",.09,pitch=.6); s.ell(V(0,.88,-.17),V(.185,.15,.17)*X*(1+.07*k),"chest","mane",.09)
    # the head: a wedge skull and a slender muzzle
    s.ell(H,V(HR*.86,HR*.82,HR*1.02),"head","body",.05); s.ell(H+V(0,.035,-.02),V(HR*.70,HR*.55,HR*.85),"head","body",.04)
    for q in(-1,1): s.ell(H+V(q*.062,-.052,-.028),V(.058,.062,.078),"head","body",.05)
    tip=H+V(0,-.074,-.315)
    s.cone(H+V(0,-.028,-.09),tip+V(0,.008,.035),.067,.038,"head","muzzle",.045); s.cone(tip+V(0,.008,.035),tip+V(0,.004,.004),.038,.027,"head","muzzle",.02)
    s.cone(H+V(0,.035,-.11),tip+V(0,.035,.06),.030,.016,"head","body",.03)   # the straight nose bridge
    s.cone(H+V(0,-.085,-.07),tip+V(0,-.040,.045),.046,.019,"jaw","muzzle",.022)
    for i,(q,c) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        u,l=f"leg{i}u",f"leg{i}l"; P=[V(q*p[0]*(wide if j<2 else 1+(wide-1)*.6),p[1],p[2]) for j,p in enumerate(c)]; up,kn,an,pw=P; t=1+.14*k
        if i<2:
            s.ell(up+V(-q*.012,.015,.01),V(.062*t,.17,.092*t),u,"body",.07,pitch=.34)      # shoulder blade
            s.cone(up+V(0,-.06,.01),kn,.078*t,.048*t,u,"body",.05); s.cone(kn+V(0,.02,.015),kn+V(0,.03,.062),.033*t,.012,u,"body",.028)
            s.cone(kn,an,.050*t,.033*t,l,"leg",.028); s.cone(an,pw+V(0,.012,.012),.034*t,.040*t,l,"leg",.022)
        else:
            s.ell(up+V(q*.01,-.085,-.015),V(.075*t,.17,.125*t),u,"body",.075,pitch=-.42)  # thigh
            s.cone(up+V(0,-.1,-.05),kn,.085*t,.050*t,u,"body",.05); s.cone(kn,an,.056*t,.030*t,l,"leg",.035)
            s.cone(an+V(0,.0,.0),an+V(0,.035,.035),.030*t,.012,l,"leg",.02)               # point of the hock
            s.cone(an,pw+V(0,.015,.015),.031*t,.039*t,l,"leg",.022)
        f=.066*(1+.16*k); toe=pw+V(0,-.002,-.022)
        s.ell(toe,V(f*.92,f*.70,f*1.08),l,"paw",.022)
        for j,x in enumerate((-.62,0,.62)): s.ell(toe+V(x*f,-f*.16,-f*(.86-.22*abs(x))),V(f*.36,f*.42,f*.48),l,"paw",.010)
    s.cone(V(*TAIL[0]),V(*TAIL[1]),.085*wide,.060,"tail1","body",.07)
    M=Mesh(s.bones)

    def colour(v,n,m):
        W=m["w"]; names=list(s.bones); x,y,z=v[:,0],v[:,1],v[:,2]; ax=np.abs(x)
        headw=W[:,[names.index("head"),names.index("jaw")]].sum(1); legw=W[:,[i for i,q in enumerate(names) if q.startswith("leg")]].sum(1)
        c=np.tile(coat,(len(v),1))
        c=mix(c,shade,(smooth(.3,.95,n[:,1])*(1-headw*.7)*.75)[:,None])
        c=mix(c,shade,(smooth(.46,.22,y)*legw*.8)[:,None])
        jag=np.sin(x*61+z*23)*.011+np.sin(y*83+z*47)*.009
        # cream throat, chest and belly: what faces forward or down along the middle
        thr=smooth(-.10,-.52,n[:,2]+np.minimum(n[:,1],0)*.9+jag*9)*smooth(.135*wide,.075,ax+jag)*smooth(.42,.52,y)*smooth(1.14,1.07,y)*(1-headw*.9)
        bel=smooth(-.30,-.66,n[:,1]+jag*8)*smooth(.15*wide,.08,ax)*smooth(.40,.50,y)*smooth(.92,.8,y)*(1-legw*.7)
        # muzzle, chin and cheeks
        d=-(z-H[2]); line=H[1]-.028-np.clip((d-.09)*.19,0,1)+smooth(.14,.02,d)*(-.012)+smooth(.02,.10,ax)*smooth(.2,.05,d)*.012
        face=headw*smooth(line+.008,line-.008,y+jag*.6)*smooth(-.02,.05,d+np.maximum(0,H[1]-.06-y))
        feet=smooth(.150,.128,y+jag*1.6+(z-np.where(z<0,-.31,.36))*.12)
        inner=legw*smooth(.0,-.5,n[:,0]*np.sign(x))*smooth(.62,.4,y)*.55
        t=np.clip(np.maximum.reduce([thr,bel,face,feet,inner]),0,1)
        c=mix(c,mix(cream,V(1,1,.96),.18)*np.ones((len(v),3)),t[:,None])
        c=mix(c,mix(cream,coat,.32)*np.ones((len(v),3)),(smooth(.55,.2,t)*smooth(.02,.2,t)*.6)[:,None])   # a warm fringe at the border
        brow=headw*smooth(.0,.05,y-H[1]-.045)*smooth(.02,.09,d)
        c=mix(c,shade*np.ones((len(v),3)),(brow*.35)[:,None])
        mn=smooth(.2,.55,m["pw"].get("mane",np.zeros(len(v))))*(1-thr)
        fl=smooth(-.3,.7,np.sin(np.arctan2(y-.86,ax+.05)*9+z*17+np.sin(z*23)))
        c=mix(c,mix(mane[0],mane[1],.5)+fl[:,None]*(mane[2]-mix(mane[0],mane[1],.5)),mn[:,None])
        if dark: c=mix(c,hexc("#7a2410")*np.ones((len(v),3)),(smooth(.5,.15,y)*legw*(1-t)*.5)[:,None])
        back=smooth(.15,.75,n[:,1])*smooth(-.20,.02,z)*smooth(.62,.76,y)*(1-headw)*(1-t)*(1-mn)
        c=mix(c,(mix(main,DARK,.62) if dark else mix(coat,V(.42,.03,.015),.72))*np.ones((len(v),3)),(back*.92)[:,None])
        return c
    m=bake(M,s,(1800,1800,1800)[k],.0165,colour); v,f=m["v"],m["f"]; skin=faces.Skin(s,v,f)
    ws=lambda p: weigh(s,p)[0]

    # ---- flame stripes on shoulder, flank and thigh
    core,edge=(hexc("#ffd45a"),hexc("#ff9416")) if not dark else (hexc("#ffe07a"),hexc("#ff6a10"))
    for side in(-1,1):
        for pts,wd in((((-.34,.53),(-.36,.70),(-.19,.67),(-.10,.86)),.034),(((-.25,.52),(-.23,.62),(-.14,.58),(-.03,.70)),.022),
                      (((-.01,.68),(.06,.76),(.10,.68),(.22,.82)),.019),
                      (((.25,.50),(.19,.66),(.36,.66),(.40,.86)),.037),(((.31,.46),(.34,.58),(.42,.54),(.50,.68)),.022),(((.17,.60),(.20,.70),(.24,.68),(.25,.80)),.015),
                      (((-.29,.22),(-.31,.30),(-.25,.32),(-.245,.45)),.017)):
            ribbon(M,s,skin,v,m["w"],pts,wd*bold,side,core,edge,G*.55)

    for side in(-1,1):
        ribbon(M,s,skin,v,m["w"],((.45,.02),(.31,.12),(.18,.03),(.02,.11)),.064*bold,side,core,edge,G*.55,.010,top=True)

    # ---- the mane, drawn lock by lock in side profile: ordered rows of S-shaped flames, the front rows over the back ones
    def side_x(y,z):
        p=s.surf(V(0,y,z),V(1,0,0),.5); return max(abs(p[0]),.055)
    A0=V(0,1.08,-.52)
    def grow(z,y): return V(0,A0[1]+(y-A0[1])*(1+(mz-1)*.8),A0[2]+(z-A0[2])*mz)
    lick=(hexc("#cc2204"),hexc("#ff7408"),hexc("#fff05a")) if not dark else (mane[0],mane[1],mane[3])   # every lock: red-orange, orange, bright yellow
    pal={0:(mix(lick[0],lick[1],.45),mix(lick[1],lick[2],.3),mix(lick[2],V(1,1,.8),.3)),1:(mix(lick[0],lick[1],.2),lick[1],lick[2]),2:lick,3:(mix(lick[0],shade,.2),lick[1],lick[2])}
    def place(side,row,root,end,wd,off,bend,long=1.0):
        a=grow(*root); b=grow(*end); b=a+(b-a)*1.24*long; d=b-a; L=np.linalg.norm(d); q=norm(V(0,-d[2],d[1])); q=q if q[1]>0 else -q      # across the lock, upward, in the side plane
        P=[a,a+d*.36-q*L*bend*1.15,a+d*.70+q*L*bend*.30,b+q*L*bend*1.05]
        xo=(off*.4,off+.030,off+.038,off+.034)
        P=[V(side*(side_x(p[1],p[2])+o) if side else 0,p[1],p[2]) for p,o in zip(P,xo)]
        flame(M,P,wd*(1+.5*(mz-1))*(.86+.14*long),V(side if side else 1,0,0),ws(P[0]),pal[row],glow=G*(.92-.12*row),flut=.4,line=.5 if row>1 or not side else .28)
    MANE=(
     (0,((-.56,1.22),(-.27,1.23),.074),((-.56,1.10),(-.25,1.00),.080),((-.55,.99),(-.33,.82),.064)),
     (1,((-.44,1.21),(-.05,1.17),.094),((-.44,1.07),(-.05,.93),.104),((-.44,.93),(-.16,.71),.080)),
     (2,((-.31,1.12),(-.02,1.06),.088),((-.30,.99),(-.02,.83),.096),((-.31,.86),(-.11,.64),.074)),
    )
    offs=(.042,.046,.050); LONG=((1.30,.76,1.05),(1.38,1.0,.74),(.98,1.16,.70))      # three clearly different lengths, never two alike side by side
    for side in(-1,1):
        for row,*locks_ in MANE[::-1]:
            for i,(root,end,wd) in enumerate(locks_): place(side,row,root,end,wd,offs[row]+.004*(i==1),(.21,.25,.20)[i],LONG[row][i])
        if st>1: place(side,3,(-.19,1.02),(.08,.93),.078,.004,.22)
        # throat locks falling past the chest ruff, and long ones off the nape
        for row,root,end,wd,off,long in((1,(-.56,.95),(-.47,.70),.074,.050,1.25),(2,(-.47,.89),(-.33,.64),.078,.062,.92),(0,(-.60,.99),(-.55,.82),.056,.036,.90),(1,(-.45,1.20),(-.12,1.24),.064,.050,1.35),(0,(-.47,1.12),(-.22,1.10),.046,.078,.80)):
            place(side,row,root,end,wd,off,.20,long)
    # the crest along the middle, lying back from the brow to the withers
    for row,root,end,wd in((1,(-.52,1.27),(-.22,1.31),.066),(2,(-.38,1.23),(-.02,1.21),.082),(3,(-.22,1.13),(.04,1.09),.078)):
        place(0,row,root,end,wd,0,.21,(.95,1.32,.82)[row-1])
    # brow locks sweeping back between the horns
    for x,L in((0,.17),(-.045,.14),(.045,.14),(-.085,.11),(.085,.11)):
        d=norm(V(x*4,.9,-.45)); p=s.surf(H,d)-d*.01
        tuft(M,p,V(x*1.4,.38,1),d,L*(1+.2*k),L*.17*(1+.2*k),ws(p),(mane[0],mane[1],mane[2]),flick=.2,arch=.22,glow=G*.8,soft=d)
    # ---- cream ruff falling down the chest
    cr=(mix(cream,mane[2],.12),mix(cream,V(1,1,.95),.1),mix(cream,V(1,1,.97),.25))
    for y,xs,L in((.95,(-.045,.045),.17),(.85,(-.078,.0,.08),.19),(.74,(-.04,.042),.15)):
        for x in xs:
            p=s.surf(V(x*wide,y,-.28),V(x*.5,0,-1))+V(0,0,.008); d=s.grad(p[None])[0]
            tuft(M,p,V(x*.8,-1,.06),d,L*mz*rng.uniform(.85,1.15),.062*wide,ws(p),cr,flick=.0,arch=.14,side=x*.5,twist=rng.uniform(-.5,.5),flut=.15,soft=V(0,.2,-.9),line=0.,glow=.16)
    # elbow and hip tufts
    for i,(q,c) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        kn=V(q*c[1][0]*wide,c[1][1],c[1][2])
        if i<2:
            for dy,L in((.03,.10),(-.02,.07)): tuft(M,kn+V(0,dy,.035),V(q*.1,-.35,1),V(q*.4,0,1),L*mz,.022,ws(kn+V(0,.03,0)),(coat,mane[1],mane[2]),flick=.15,glow=G*.25,soft=V(q,0,0))

    # ---- ears, long and upright, behind the horns' roots
    for q in(-1,1):
        base=H+V(q*.100,.070,.022); d=norm(V(q*.62,1,.18))
        ear(M,ws(H),base,d,norm(V(q*.45,0,-1)),.255*(1+.08*k),.070,mix(coat,shade,.25),mix(cream,V(.95,.6,.45),.2),shade*.7)
    # ---- two dark ridged horns sweeping back and up
    hd=hexc("#3a211d"); hm=hexc("#6a3524"); hot=hexc("#e8601c")
    for q in(-1,1):
        root=s.surf(H,norm(V(q*.34,.9,-.22)))-V(q*.0,.015,0)
        ctrl=[root+V(q*x,y,z)*hz for x,y,z in((0,-.02,0),(.022,.07,.008),(.056,.14,.045),(.092,.19,.11),(.118,.22,.19),(.132,.26,.265),(.134,.33,.31))]
        sp=locks.Spine(ctrl); u=np.linspace(0,1,17); pts=[sp.at(t) for t in u]
        rad=np.interp(u,(0,.3,.65,.86,1),(.047,.039,.027,.015,.002))*(1+.18*k)*(1+.15*(np.arange(17)%2*2-1)*(u<.7))
        M.tube(pts[:12],rad[:12],"head",hd,hm,7)
        M.tube(pts[11:],rad[11:],"head",hm,hot if not dark else hexc("#ffb13a"),7,glow=G*.6)

    # ---- face: a narrowed amber eye under a dark lid, a dark nose, a calm mouth
    amber=hexc("#ffc12a") if not dark else hexc("#ffdb55"); ink=hexc("#2a0f0b")
    eyes=[]
    for q in(-1,1):
        d=norm(V(q*.70,.12,-.70)); p=s.surf(H+V(0,.004,0),d); nn=norm(s.grad(p[None])[0]*.6+d*.4)
        eyes.append(p)
        up=norm(V(0,1,0)-nn*nn[1]); x=np.cross(up,nn); x=x if x[2]>0 else -x      # +x runs from the nose towards the ear
        ca,sa=np.cos(.24),np.sin(.24); x,up=x*ca+up*sa,up*ca-x*sa
        e=.047*(1-.04*k)
        al=lambda pts,sc=1.0:[(a*e*sc,bb*e*sc) for a,bb in pts]
        white=((-1.02,-.16),(-.55,.34),(0,.46),(.55,.42),(1.05,.22),(.55,-.28),(0,-.46),(-.55,-.42))
        shape(M,skin,p,x,up,nn,al(((-1.3,-.3),(-.7,.45),(0,.66),(.66,.60),(1.55,.46),(1.0,.0),(.5,-.46),(-.2,-.66),(-.8,-.52))),ink,"eyes",.004)
        shape(M,skin,p,x,up,nn,al(white),hexc("#fff3d4"),"eyes",.0075,.1)
        circ=lambda cx,cy,rx,ry,m=10:[(cx+np.cos(t)*rx,cy+np.sin(t)*ry) for t in np.linspace(0,2*np.pi,m,endpoint=False)]
        shape(M,skin,p,x,up,nn,al(circ(-.12,.0,.52,.45)),amber,"eyes",.0100,.35)
        shape(M,skin,p,x,up,nn,al(circ(-.20,.0,.15,.30,8)),ink,"eyes",.0118)
        shape(M,skin,p,x,up,nn,al(circ(-.34,.18,.11,.10,6)),V(1,1,1),"eyes",.0135,.6)
        shape(M,skin,p,x,up,nn,al(((-1.28,-.2),(-.6,.34),(0,.50),(.6,.46),(1.6,.52),(.66,.74),(0,.80),(-.66,.60))),ink,"eyes",.0142)
        faces.stroke(M,skin,[p+x*e*a+up*e*bb for a,bb in((-1.35,.75),(-.6,1.12),(.2,1.34),(1.1,1.34),(1.8,1.12))],nn,e*.20,"head",mix(shade,ink,.45),lift=.008)
        faces.stroke(M,skin,[p+x*e*a+up*e*bb for a,bb in((-1.15,-.3),(-1.9,-.8),(-2.5,-1.05))],nn,e*.09,"head",mix(coat,ink,.45),lift=.006)
    s_eyes=np.mean(eyes,0); s.bone("eyes",s_eyes,"head")
    # the nose and mouth
    nb=tip+V(0,.016,-.020)
    M.ball(nb,V(.031,.023,.025),"head",hexc("#3a1a14"),0,10,7,hexc("#1d0c0a"))
    M.ball(nb+V(-.008,.012,-.017),V(.007,.005,.005),"head",hexc("#a8786a"),0,6,4)
    faces.stroke(M,skin,[nb+V(0,-.020,.002),tip+V(0,-.020,.0)],V(0,0,-1),.004,"head",ink,lift=.004)
    for q in(-1,1):
        pts=[tip+V(q*.006,-.022,.004),tip+V(q*.028,-.027,.045),tip+V(q*.045,-.030,.10),H+V(q*.066,-.082,-.135),H+V(q*.085,-.068,-.105)]
        faces.stroke(M,skin,pts,norm(V(q,-.15,-.35)),.0048,"head",ink,lift=.004)
        if st>1: M.blade(tip+V(q*.026,-.022,.035),V(q*.05,-1,-.1),V(0,0,-1),.042*(1+.2*k),.011,"head",hexc("#fff6e0"),V(1,1,1),th=1.,curl=-.12,shape="spike",rings=3)
    # ---- dark claws
    for i,(q,c) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        pw=V(q*c[3][0]*(1+(wide-1)*.6),c[3][1],c[3][2]); f_=.066*(1+.16*k); toe=pw+V(0,-.002,-.022)
        for x in(-.62,0,.62):
            p=toe+V(x*f_,-f_*.18,-f_*(1.18-.22*abs(x)))
            M.tube([p+V(0,.006,.012),p+V(0,-.004,-.012),p+V(0,-.019,-.026)],[f_*.17,f_*.12,f_*.02],f"leg{i}l",hexc("#4a2418"),hexc("#24100c"),5)

    # ---- the tail: a plume that swells in the middle and ends in flame tongues
    T=[V(*q) for q in TAIL]
    path=locks.Spine(T+[V(.47,.84,1.06),V(.52,1.02,1.05)])
    chain=locks.chain_weights(T,["tail1","tail2","tail3"])
    def tw(p):
        d=chain(p); w=np.zeros(len(M.names))
        if isinstance(d,str): w[M.names.index(d)]=1
        else:
            for kk,x in d.items(): w[M.names.index(kk)]+=x
        return w
    U=np.linspace(0,1,13); R=np.interp(U,(0,.14,.34,.55,.74,.9,1),(.050,.064,.100,.128,.108,.068,.02))*tz
    tc=(mix(coat,shade,.3),mane[0],mane[1],mane[2],mane[3])
    P=[];N=[];C=[];WW=[]; sides=10
    for i,u in enumerate(U):
        t=path.tan(u); a=V(1,0,0); bb=norm(np.cross(t,a)); o=path.at(u)
        for k_ in range(sides):
            q=2*np.pi*k_/sides; dr=a*np.cos(q)+bb*np.sin(q)
            P.append(o+dr*R[i]*(1+.07*(k_%2))); N.append(dr); C.append(grad(tc,u**1.5*.82+.04*(k_%2))); WW.append(tw(o))
    F=[]
    for i in range(len(U)-1):
        for k_ in range(sides):
            q,r=i*sides+k_,i*sides+(k_+1)%sides; F+=[(q,r,q+sides),(r,r+sides,q+sides)]
    add(M,P,F,N,C,np.array(WW),0,.25,.9)
    def along(u): return path.at(u) if u<=1 else path.at(1.)+path.tan(1.)*(u-1)*path.L[-1]
    def around(u,ang,lift):
        t=path.tan(min(u,1)); a=V(1,0,0); bb=norm(np.cross(t,a)); dr=a*np.cos(ang)+bb*np.sin(ang)
        return along(u)+dr*(np.interp(min(u,1),U,R)*lift),dr
    tp=((mane[0],mane[1],mane[2]),(mix(mane[0],mane[1],.5),mane[2],mane[3]),(mane[1],mane[2],mane[3]))
    for row,(u0,cnt,du,off) in enumerate(((.14,4,.40,.3),(.38,5,.42,.0),(.60,4,.40,.4))):
        for i in range(cnt):
            ang=2*np.pi*(i+off)/cnt; d_=du*rng.uniform(.8,1.25); P=[]
            for q_,(f_,lift) in enumerate(((0,.62),(.34,1.20),(.70,1.14),(1.0,1.05))):
                o,dr=around(u0+d_*f_,ang+f_*.5,lift); P.append(o+(dr*.07*tz if q_==3 else 0))
            flame(M,P,.056*tz*rng.uniform(.9,1.15),norm(around(u0+d_*.4,ang,1)[1]),tw(P[0]),tp[(row+i)%3],glow=G*.8,flut=.5)
    tip_=path.at(.9)
    for dy,dz,dx,L,wd in((.95,.05,.15,.34,.072),(.60,.75,.35,.28,.058),(.80,-.25,-.25,.24,.050),(.30,.90,-.15,.22,.046)):
        d=norm(V(dx,dy,dz)); p=tip_+V(dx*.07,0,0); q=norm(V(0,-d[2],d[1])); q=q if q[2]<0 else -q
        P=[p,p+d*L*tz*.36+q*L*.16,p+d*L*tz*.70-q*L*.03,p+d*L*tz+q*L*.06]
        flame(M,P,wd*tz,norm(V(1 if dx>=0 else -1,0,0)),tw(p),(mane[1],mane[2],mane[3]),glow=G*1.2,flut=.9)
    if "sparks" in vis["features"]:
        for i in range(10):
            a=i*2.4; q=V(np.cos(a)*.34,.95+.35*abs(np.sin(a*1.7)),-.35+i*.12)
            M.crystal(q,norm(V(rng.normal()*.4,1,rng.normal()*.4)),.05,.014,"chest" if i<5 else "root",hexc("#ffb030"),hexc("#fff0b0"),1.,4)
    return s,M

# ======================================================================== the leaf-backed grazer
def grazer(b):
    st=b.get("stage",1); vis=b["visual"]; calf=st==1; rng=np.random.default_rng(70+st)
    main,belly,acc=(hexc(vis["colors"][k]) for k in("main","belly","accent"))
    hide=mix(main,hexc("#8fb352"),.45); deep=mix(hide,hexc("#3f6b2a"),.55); cream=mix(belly,hexc("#eee8bc"),.55)
    bark=hexc("#6a4c2c"); hoofc=hexc("#3c3226")
    g=1.0 if not calf else .76                    # leg height
    HR=.198 if not calf else .235
    ly=lambda p:(p[0],p[1]*g,p[2])
    H=V(0,.99*g+(0 if not calf else .06),-.90 if not calf else -.78)
    front=[ly(p) for p in((.215,.74,-.31),(.235,.44,-.30),(.235,.19,-.33),(.235,.065,-.345))]
    hind=[ly(p) for p in((.20,.73,.37),(.23,.47,.28),(.225,.24,.47),(.225,.065,.42))]
    TAIL=[ly(p) for p in((0,.86,.64),(0,.72,.86),(0,.62,1.08),(0,.66,1.30))]
    Y=V(0,g,1)
    s=Sculpt(); quad_bones(s,.82*g,.76*g,front,hind,V(0,.95,-.46)*Y,H,HR,TAIL)
    bk=1.0 if not calf else .9
    s.ell(V(0,.82,-.27)*Y,V(.31,.34,.35)*bk,"chest","body",.14)
    s.ell(V(0,1.04,-.20)*Y,V(.235,.23,.29)*bk,"chest","body",.16)          # the shoulder hump
    s.ell(V(0,.72,.04)*Y,V(.265,.25,.36)*bk,"root","belly",.14)
    s.ell(V(0,.78,.38)*Y,V(.265,.28,.29)*bk,"root","body",.14)
    s.cone(V(0,.93,-.45)*Y,H+V(0,-.01,.10),.235 if not calf else .19,.135,"neck","body",.11)
    s.cone(V(0,.80,-.50)*Y,H+V(0,-.12,.10),.14 if not calf else .1,.07,"neck","body",.08)   # dewlap line under the neck
    s.ell(H,V(HR,HR*.92,HR*1.08),"head","body",.06)
    ml=.28 if not calf else .22; tip=H+V(0,-.135,-ml)
    s.cone(H+V(0,-.035,-.08),tip+V(0,.01,.03),.143 if not calf else .135,.102 if not calf else .108,"head","muzzle",.07)
    s.ell(tip+V(0,.002,.035),V(.108,.082,.076),"head","muzzle",.035)
    s.cone(H+V(0,-.11,-.06),tip+V(0,-.072,.08),.095,.05,"jaw","muzzle",.03)
    for q in(-1,1): s.ell(H+V(q*.095,.045,-.085),V(.062,.038,.078),"head","body",.04)     # heavy brow
    for i,(q,c) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        u,l=f"leg{i}u",f"leg{i}l"; up,kn,an,pw=[V(q*p[0],p[1],p[2]) for p in c]; t=1.0 if not calf else 1.04
        if i<2:
            s.ell(up+V(-q*.03,.04,.01),V(.125*t,.25,.165*t),u,"body",.10,pitch=.3)
            s.cone(up+V(0,-.08,0),kn,.140*t,.092*t,u,"body",.07); s.cone(kn+V(0,.02,.04),kn+V(0,.04,.10),.06,.025,u,"body",.04)
            s.cone(kn,an,.096*t,.068*t,l,"leg",.04); s.cone(an,pw+V(0,.04,.0),.072*t,.084*t,l,"leg",.03)
        else:
            s.ell(up+V(q*.0,-.07,-.01),V(.135*t,.25,.19*t),u,"body",.11,pitch=-.38)
            s.cone(up+V(0,-.12,-.05),kn,.15*t,.092*t,u,"body",.07); s.cone(kn,an,.10*t,.062*t,l,"leg",.05)
            s.cone(an,an+V(0,.05,.055),.058,.02,l,"leg",.03); s.cone(an,pw+V(0,.045,.012),.064*t,.082*t,l,"leg",.03)
        s.cone(pw+V(0,.035,-.012),pw+V(0,-.028,-.036),.079,.102,l,"hoof",.008)
    s.tube([V(*p) for p in TAIL],[.095,.052,.037,.028],["tail1","tail2","tail3"],"body",.07)
    M=Mesh(s.bones)

    def colour(v,n,m):
        W=m["w"]; names=list(s.bones); x,y,z=v[:,0],v[:,1],v[:,2]; ax=np.abs(x); PW=m["pw"]; zz=np.zeros(len(v))
        headw=W[:,[names.index("head"),names.index("jaw")]].sum(1); legw=W[:,[i for i,q in enumerate(names) if q.startswith("leg")]].sum(1)
        c=np.tile(hide,(len(v),1))
        c=mix(c,deep,(smooth(.35,.95,n[:,1])*(1-headw*.5)*.6)[:,None])
        mott=np.sin(x*13+z*9+np.sin(y*11)*2)*np.sin(y*14-z*11+1.3)+.5*np.sin(x*29-y*23+z*19)
        c=mix(c,deep,(smooth(.25,.75,mott)*(1-headw)*.34)[:,None])
        c=mix(c,mix(hide,V(1,1,.72),.3),(smooth(.35,.85,-mott)*.25)[:,None])
        jag=np.sin(x*47+z*19)*.014+np.sin(y*61+z*33)*.012
        bel=smooth(-.05,-.55,n[:,1]+jag*7)*smooth(.28,.17,ax)*(1-legw*.8)*(1-headw)
        chest=smooth(-.25,-.7,n[:,2]+np.minimum(n[:,1],0)+jag*7)*smooth(.24,.13,ax)*smooth(1.06*g,.9*g,y)*(1-headw)*(1-legw*.8)
        d=-(z-H[2]); line=H[1]-.03-np.clip(d-.06,0,1)*.28+jag
        face=headw*np.maximum(smooth(line+.015,line-.015,y),smooth(ml*.62,ml*.78,d+jag))
        c=mix(c,cream*np.ones((len(v),3)),np.clip(np.maximum.reduce([bel,chest,face]),0,1)[:,None])
        low=smooth(.47*g,.27*g,y+jag*2.5)*smooth(.1,.4,legw)
        c=mix(c,bark*np.ones((len(v),3)),low[:,None]); c=mix(c,bark*.72*np.ones((len(v),3)),(smooth(.24*g,.08,y)*low)[:,None])
        c=mix(c,hoofc*np.ones((len(v),3)),smooth(.35,.6,PW.get("hoof",zz))[:,None])
        return c
    m=bake(M,s,3000,.022,colour); v,f=m["v"],m["f"]; skin=faces.Skin(s,v,f)
    ws=lambda p: weigh(s,p)[0]
    for i,(q,c) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        pw=V(q*c[3][0],c[3][1],c[3][2])
        for x in(-.6,0,.6):
            a=pw+V(x*.075,.012,-.118+.02*abs(x)); M.tube([a+V(0,.022,.02),a,a+V(0,-.035,-.022)],[.028,.025,.008],f"leg{i}l",hexc("#b8b0a0"),hexc("#6e665a"),5)
    # shaggy points where the pale belly and the brown stockings begin
    for q in(-1,1):
        for z,y,L in((-.34,.60,.13),(-.24,.56,.11),(.34,.56,.11),(.44,.60,.12)):
            p=s.surf(V(q*.1,y*g,z),V(q,-.25,0)); d=s.grad(p[None])[0]; tuft(M,p-d*.02,V(q*.15,-1,.25),d,L,.033,ws(p),(deep,hide,mix(hide,cream,.5)),flick=0,arch=.1,flut=.1,soft=d,line=.5)

    # ---- the mantle of leaves: layered rows from the brow over neck and back to the rump
    spine=[H+V(0,.02,-.02),V(0,.97*g,-.66),V(0,.99*g,-.40),V(0,1.0*g,-.14),V(0,.86*g,.10),V(0,.80*g,.38),V(0,.78*g,.56)]
    sp=locks.Spine(spine)
    lime=hexc("#b8da50"); g0=mix(acc,hexc("#3f7a28"),.35); g1=mix(acc,hexc("#86bb3c"),.65); rib=hexc("#2c5420")
    # (place along the spine, leaves, arc, length)
    rows=[(.04,5,.85,.16),(.11,7,1.05,.23),(.19,9,1.2,.30),(.27,10,1.4,.36),(.35,11,1.55,.42),(.43,11,1.62,.45),(.52,11,1.56,.40),(.61,11,1.48,.33),(.70,11,1.36,.26),(.79,10,1.22,.21),(.87,9,1.05,.18),(.94,7,.8,.15)]
    if calf: rows=[(uu,max(4,cc-3),arc,ll*.66) for uu,cc,arc,ll in rows[2:-2]]
    for j,(u,cnt,arc,L) in enumerate(rows):
        o=sp.at(u); T=sp.tan(u); side=V(1,0,0); top=norm(np.cross(T,side)); top=top if top[1]>0 else -top
        for i in range(cnt):
            a=((i+.5+.5*(j%2)-.25+rng.uniform(-.18,.18))/cnt*2-1)*arc
            dr=norm(top*np.cos(a)+side*np.sin(a)); p=s.surf(o,dr,.8)
            n=s.grad(p[None])[0]; low=abs(a)/arc
            flow=T+V(0,-.45*low*low,0); flow=norm(flow-n*np.dot(flow,n))
            ll=L*rng.uniform(.84,1.18)*(1-.18*low)*(.9 if calf else 1.0)
            lift=.34+.52*max(0,np.cos(a))**2*(u>.1 and u<.62)+rng.uniform(-.08,.08)
            sh=rng.uniform(.9,1.1); c0=mix(g0,g1,rng.uniform(0,.5))*sh; c1=mix(g1,lime,rng.uniform(.35,1.0))*sh
            leaf(M,p-n*.012,flow+n*lift,n,ll,ll*.28,ws(p),c0,c1,rib,flut=.3,droop=.11)
    # a forelock of leaves between the antlers
    for x,y,z,L in((0,.55,-.83,.17),(-.30,.80,-.52,.20),(.30,.80,-.52,.20),(0,.98,-.2,.25),(-.55,.74,-.1,.19),(.55,.74,-.1,.19),(0,.82,.55,.27)):
        dr=norm(V(x,y,z)); p=s.surf(H,dr); n=s.grad(p[None])[0]; fl_=V(x*.5,.25,1); fl_=norm(fl_-n*np.dot(fl_,n))
        leaf(M,p-n*.01,fl_+n*.28,n,L*(.75 if calf else 1),L*.29*(.75 if calf else 1),ws(p),g0,mix(g1,lime,.55),rib,flut=.3,droop=.1)
    # leaves framing the cheeks
    for q in(-1,1):
        for dy,dz,L in((.07,.11,.19),(-.07,.14,.16)):
            p=s.surf(H+V(0,dy,dz),V(q,0,0)); n=V(q,0,0); leaf(M,p-n*.01,V(q*.35,-.15+dy,1),n,L,L*.27,ws(p),g0,mix(g1,lime,.5),rib)

    # ---- two branching wooden antlers with blossom and twigs
    w0=hexc("#6e4a2c"); w1=hexc("#c9a574"); az=1.0 if not calf else .40
    def flower(p,d,r):
        d=norm(d); a=norm(np.cross(d,V(.2,.3,.9))); bb=np.cross(d,a); col=hexc("#fff3e4") if rng.random()<.6 else hexc("#ffd9b8")
        P=[p+d*r*.12];C=[hexc("#ffb24a")]
        for k_ in range(20):
            q=2*np.pi*k_/20; e=k_%4; rr=r*(.50,.95,1.10,.95)[e]; P.append(p+(a*np.cos(q)+bb*np.sin(q))*rr+d*r*(.08,.20,.24,.20)[e]); C.append(mix(col,hexc("#ffb060"),.4) if e==0 else col)
        F=[(0,1+k_,1+(k_+1)%20) for k_ in range(20)]; w=_one(M,"head")
        add(M,P,F,[d+V(0,.4,0)]*21,C,w,.12,line=.7,geo=np.tile(d,(21,1)))
        add(M,[x-d*.008 for x in P],F,[d+V(0,.4,0)]*21,[c*.85 for c in C],w,0,line=.5,geo=np.tile(-d,(21,1)))
        M.ball(p+d*r*.22,r*.28,"head",hexc("#f7a21c"),.25,6,4)
    lean=.62; cl,sl=np.cos(lean),np.sin(lean)   # swept back at rest, so they stand upright when the head goes down to graze
    for q in(-1,1):
        root=s.surf(H,norm(V(q*.55,.83,.0)))-V(q*.01,.02,0)
        at=lambda x,y,z,root=root,q=q:root+V(q*x,cl*y-sl*z,sl*y+cl*z)*az
        P=lambda *a:[at(*p) for p in a]
        main_=P((0,-.02,0),(.11,.09,.01),(.20,.20,.0),(.24,.33,-.01),(.22,.45,-.04),(.15,.54,-.07))
        M.tube(main_[:5],np.array([.072,.062,.052,.042,.031])*(1 if not calf else .85),"head",w0,w1,7,ridges=.07)
        M.tube(main_[4:],np.array([.031,.012])*(1 if not calf else .85),"head",w1,hexc("#f1e2bc"),7)
        for tine,r0 in((P((.13,.11,.0),(.11,.20,-.11),(.09,.30,-.14)),.040),(P((.23,.29,-.01),(.34,.34,.0),(.41,.44,-.01)),.034),(P((.23,.41,-.03),(.30,.49,-.02),(.31,.58,-.02)),.024))[:3 if not calf else 2]:
            M.tube(tine,np.array([1,.72,.28])*r0*(1 if not calf else .8),"head",mix(w0,w1,.45),hexc("#f1e2bc"),6)
        for x,y,z in((.42,.47,-.03),(.11,.33,-.17),(.16,.57,-.09))[:3 if not calf else 1]:
            flower(at(x,y,z),V(q*.5,.25+sl*.3,-.82),.074 if not calf else .06)
        for x,y,z,dx in((.12,.12,.03,-1),(.24,.27,.02,1),(.34,.35,.02,1),(.21,.44,-.03,-1)):
            leaf(M,at(x,y,z),V(q*.5*dx,.55,-.1),V(0,.3,-1),.13*az+.02,.04,_one(M,"head"),g0,lime,rib,droop=.05)

    # ---- ears, sleepy closed eyes, soft nose and mouth
    for q in(-1,1):
        base=H+V(q*HR*.86,-.005,.0); d=norm(V(q*1,.02,.30))
        ear(M,ws(H),base,d,norm(V(q*.1,.25,-1)),.27 if not calf else .28,.085,mix(hide,deep,.3),hexc("#9a6654"),deep)
    ink=hexc("#22301a"); er=.052 if not calf else .066
    eyes=[]
    for q in(-1,1):
        d=norm(V(q*.66,.08,-.72)); p=s.surf(H+V(0,.005,0),d); nn=norm(s.grad(p[None])[0]*.6+d*.4); eyes.append(p)
        up=norm(V(0,1,0)-nn*nn[1]); x=np.cross(up,nn); x=x if x[2]>0 else -x
        faces.stroke(M,skin,[p+x*er*a+up*er*(.34*a*a-.14) for a in np.linspace(-1,1.05,9)],nn,er*.17,"eyes",ink,lift=.008)
        for a in(.55,.92): faces.stroke(M,skin,[p+x*er*(a+.34*t)+up*er*(.34*a*a-.16-.34*t) for t in np.linspace(0,1,3)],nn,er*.085,"eyes",ink,lift=.007)
        faces.stroke(M,skin,[p+x*er*a+up*er*(.78-.12*a*a) for a in np.linspace(-.8,.9,6)],nn,er*.09,"head",mix(deep,ink,.2),lift=.007)
        np_=s.surf(tip+V(0,.015,.04),V(q*.55,.2,-.8)); nd=s.grad(np_[None])[0]
        faces.stroke(M,skin,[np_+V(q*x_,y_,0) for x_,y_ in((-.012,-.008),(.0,.006),(.014,.004))],nd,.008,"head",mix(ink,cream,.15),lift=.005)
        pts=[tip+V(0,-.052,.0),tip+V(q*.04,-.056,.012),tip+V(q*.074,-.050,.05),tip+V(q*.088,-.036,.095)]
        faces.stroke(M,skin,pts,norm(V(q*.6,-.1,-.8)),.0058,"head",mix(ink,cream,.2),lift=.005)
    s.bone("eyes",np.mean(eyes,0),"head")

    # ---- the leafy tuft at the end of the thin tail
    tp=V(*TAIL[-1]); tw=_one(M,"tail3")
    for k_ in range(15 if not calf else 9):
        a=k_*2.4; spread=.25+.55*(k_%3)/2
        d=norm(V(np.cos(a)*spread*.8,.28+np.sin(a)*spread,1))
        L=(.27+.11*rng.random())*(.75 if calf else 1)
        leaf(M,tp+d*.02-V(0,0,.02*(k_%4)),d,V(-np.sin(a),np.cos(a),0)+V(0,.3,0),L,L*.29,tw,g0,mix(g1,lime,rng.uniform(.3,1)),rib,flut=.5,droop=.05)
    return s,M

def build(b):
    s,M=(hound if b["visual"]["body"]=="canine" else grazer)(b)
    for i,v in enumerate(M.v): M.a[i]=M.a[i]*np.clip(np.sort(np.ptp(v,axis=0))[1]/.16,.35,1.)   # thin outline on small parts
    hb=b["visual"]["body"]=="canine"; paint.light(M,strength=.45 if hb else .6,reach=.2,low_shade=.2 if hb else .5)
    M.stroke_k=.18 if hb else .6
    return s,M

def wants(b):
    F=b["visual"]["features"]; body=b["visual"]["body"]
    return (body=="canine" and "mane_flame" in F) or (body=="bovine" and "tail_leaf" in F)
