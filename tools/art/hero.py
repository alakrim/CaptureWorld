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

def ribbon(M,s,skin,v,w,pts,width,side,core,edge,glow=0.,lift=.009,top=False,under=None):
    """a flame-shaped stripe lying on the skin: a bezier in (z, y) projected from the side, or in (z, x) from above"""
    B=[V(side*y,.75,z) for z,y in pts] if top else [V(side*.1,y,z) for z,y in pts]; n=V(0,1,0) if top else V(side,0,0); P=[];N=[];C=[];W=[]; steps=10
    for i in range(steps):
        t=i/(steps-1); p,dv=locks.bezier(B,t); across=norm(np.cross(n,norm(dv)))
        wd=width*np.interp(t,(0,.14,.34,.66,1),(.08,.80,1.0,.46,0)); xs=(-1,0,1) if under is None else (-1,-.45,0,.45,1); soft=.007
        for x in xs:
            q=skin.cast(p+across*(wd+(soft if wd>0 else 0))*x,n,.55); g=s.grad(q[None])[0]; P.append(q+g*(lift if x==0 else lift*.6)); N.append(g)
            C.append(core if x==0 else edge if under is None else under(q,g) if abs(x)==1 else mix(under(q,g),core,.62)); W.append(w[np.linalg.norm(v-q,axis=1).argmin()])
    F=[]; m=len(xs)
    for i in range(steps-1):
        for k in range(m-1): q=i*m+k; F+=[(q,q+1,q+m),(q+1,q+m+1,q+m)]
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

def on(sc,p,lift=0.,steps=4):
    """p pulled onto the surface of a sculpt, and lifted off it"""
    p=np.array(p,float)[None]
    for _ in range(steps): p=p-sc.grad(p)*sc.sdf(p)[:,None]
    n=sc.grad(p)[0]; return p[0]+n*lift,n

def lock(M,sc,w,p0,flow,L,paint,lift=.22,side=0.,glow=0.,flut=.3,line=.08,W=None):
    """a slim curved lock (length about 4.5 widths) lying flat along the flow on a surface; only its last third lifts"""
    W=L/7.6 if W is None else W; ts=np.linspace(0,1,7); prof=(.5,.9,1.0,.96,.86,.64,0)
    cur,n=on(sc,p0); C_=[cur]; Nn=[n]; d=norm(flow)
    for i in range(1,7):
        t=ts[i]; d=norm(d+V(0,-.05,.04)); tg=d-n*np.dot(d,n); tg=norm(tg) if np.linalg.norm(tg)>.1 else d
        cur=cur+norm(tg+np.cross(n,tg)*side*np.sin(t*np.pi*1.6))*L/6
        q,n2=on(sc,cur); free=max(0,(t-.6)/.4)
        cur=q if free==0 else cur*.75+q*.25; n=norm(n*.5+n2*.5)
        C_.append(cur.copy()); Nn.append(n)
    P=[];N=[];T=[]
    for i,t in enumerate(ts):
        c=C_[i]; n=Nn[i]; dv=norm(C_[min(i+1,6)]-C_[max(i-1,0)]); x=norm(np.cross(dv,n)); free=max(0,(t-.55)/.45)
        c=c+n*(.004+.012*np.sin(np.pi*min(t*1.3,1))+L*lift*free**2)
        if i==6: P.append(c); N.append(n); T.append(t); break
        for a,b in((-1,-.10),(0,.55),(1,-.10),(0,-.34)):
            P.append(c+x*a*W*prof[i]+n*b*W*prof[i]); N.append(norm(n*(1.0 if b>0 else .8)+x*a*.35+(-n*1.6 if b<-.2 else 0))); T.append(t)
    P=np.array(P); N=np.array(N); T=np.array(T); F=[]
    for i in range(5):
        for k in range(4): q,q2=i*4+k,i*4+(k+1)%4; F+=[(q,q2,q+4),(q2,q2+4,q+4)]
    for k in range(4): F.append((20+k,20+(k+1)%4,24))
    F+=[(0,2,1),(0,3,2)]
    closed(M,P,F,N,paint(P,N,T),w,glow*(.45+.55*smooth(.3,.95,T)),flut*T*T,line+.85*smooth(.012,.04,sc.sdf(P)))

def tongue(M,root,flow,out,L,W,colour,w,sway=.16,glow=0.,flut=.3,line=1.0):
    """one broad flame tip (width about a third of its length), S-curved, to break an outline.
    colour(P,T) -> rgb; rooted inside the mass, sweeping along flow and leaving it outward"""
    f=norm(flow); o=norm(np.asarray(out,float)-f*np.dot(out,f)); x=np.cross(f,o); root=np.asarray(root,float)
    B=(root-o*W*.35, root+f*L*.32+o*L*(.20+sway), root+f*L*.66+o*L*(.27-sway*.8), root+f*L*.90+o*L*(.40+sway*.5))
    pts=[locks.bezier(B,t)[0] for t in np.linspace(0,1,8)]; prof=(.62,.92,1.0,.94,.80,.60,.36)
    P=[];N=[];T=[]
    for i,c in enumerate(pts[:7]):
        d=norm(pts[i+1]-pts[max(i-1,0)]); u=norm(o-d*np.dot(o,d)); r=np.cross(d,u); wd=W*prof[i]
        for a,b in((-1,0),(-.5,.30),(0,.40),(.5,.30),(1,0),(0,-.28)):
            P.append(c+r*a*wd+u*b*wd); N.append(norm(u*(b+.45)+r*a*.6)); T.append(i/7)
    P.append(pts[7]); N.append(o); T.append(1.); F=[]
    for i in range(6):
        for k in range(6): q,q2=i*6+k,i*6+(k+1)%6; F+=[(q,q2,q+6),(q2,q2+6,q+6)]
    for k in range(6): F.append((36+k,36+(k+1)%6,42))
    F+=[(0,k+1,k) for k in range(1,5)]
    P=np.array(P); T=np.array(T)
    closed(M,P,F,norm(np.array(N)+V(0,.55,0)),colour(P,T),w,glow*(.45+.55*T),flut*T*T,line*smooth(.1,.45,T))

# ======================================================================== fire hounds
# ---------------------------------------------------------------- the fire hounds' mane and brush: whole masses of painted flame
FIRE=[(0,"#da2a04"),(.20,"#f04004"),(.38,"#ff6806"),(.55,"#ff8c08"),(.74,"#ffb214"),(.88,"#ffd028"),(1,"#ffe866")]
FIRE_OLD=[(0,"#8a2008"),(.20,"#c8450a"),(.38,"#ff7e12"),(.55,"#ffa42a"),(.74,"#ffca58"),(.88,"#ffe69c"),(1,"#fff8dc")]   # white-gold
def fire(u,a,ramp=FIRE):
    """the painting's flame colour at u (root..tip), a = angle round the mass: long S streaks of light and of red run along the flow"""
    u=float(np.clip(u,0,1)); c=hexc(ramp[-1][1])
    for (p,x),(q,y) in zip(ramp,ramp[1:]):
        if u<=q: c=mix(hexc(x),hexc(y),(u-p)/(q-p)); break
    s=np.sin(a*6+1.7*np.sin(u*6.5+a))
    c=mix(c,hexc(ramp[-2][1]),float(smooth(.35,.95,s))*.85*float(smooth(.34,.60,u)))       # yellow only out in the tongues
    return mix(c,hexc(ramp[1][1]),float(smooth(.35,.95,-s))*.62*float(smooth(.06,.30,u))*float(smooth(1.0,.8,u)))

def painted(M,P,F,N,C,w,glow,flut,line):
    """a mass whose colours are final: the baked shade would turn its yellows olive"""
    M.keep=getattr(M,"keep",[])+[len(M.c)]
    closed(M,P,F,N,C,w,glow,flut,line)

# each cowl: three rings (y, z, half width, above, below) front to jagged edge, and how far its lower front is drawn back
COWLS=((((1.270,-.615,.120,.130,.11),(1.258,-.565,.236,.232,.18),(1.232,-.485,.278,.272,.20)),.10),
       (((1.215,-.530,.170,.180,.14),(1.172,-.430,.266,.262,.20),(1.122,-.310,.294,.278,.22)),.07),
       (((1.135,-.380,.190,.195,.17),(1.078,-.260,.262,.240,.21),(1.015,-.110,.262,.228,.215)),.05),
       (((1.055,-.230,.180,.170,.17),(1.012,-.130,.240,.212,.20),(.968,.010,.235,.195,.195)),.04))

def cowl(M,rings,shear,nt,phase,lf,weights,ramp,G,seed):
    """one tile of the mane: a thick sleeve whose rear edge is cut into short wide tongues, each bent in an S, up and back"""
    n=nt*4; ang=phase+2*np.pi*np.arange(n)/n; X,Y=V(1,0,0),V(0,1,0)
    P=[];N=[];C=[];U=[];Ln=[];Fl=[]
    def put(p,out,u,a,line,flut=0.):
        P.append(p); N.append(norm(out+V(0,.45,0))); C.append(fire(u,a,ramp)); U.append(u); Ln.append(line); Fl.append(flut); return len(P)-1
    def ring(t,a):
        l=(2*(t-.5)*(t-1),-4*t*(t-1),2*t*(t-.5)); y,z,w,up_,dn=[sum(k*r[i] for k,r in zip(l,rings)) for i in range(5)]
        co=np.cos(a); c=V(0,y,z); p=c+X*np.sin(a)*w+Y*co*(up_ if co>0 else dn)
        p=p+V(0,0,shear*max(0,.35-co)*(1-t*.6))
        return p,norm(p-c),c
    F=[]; grid=[]
    for j,t in enumerate((0,.25,.5,.75,1.0)):
        row=[]
        for a in ang: p,out,_=ring(t,a); row.append(put(p,out,.40*t,a,.55 if j else 0))
        grid.append(row)
    for a_,b_ in zip(grid,grid[1:]):
        for i in range(n): q,q2,s,s2=a_[i],a_[(i+1)%n],b_[i],b_[(i+1)%n]; F+=[(q,q2,s),(q2,s2,s)]
    edge=[ring(1.0,a) for a in ang]; rng=np.random.default_rng(seed); thick=.064
    for k in range(nt):
        cols=[(4*k+i)%n for i in range(5)]; mid_p,mid_out,c=edge[cols[2]]; a=ang[cols[2]]
        wd=np.linalg.norm(edge[cols[0]][0]-edge[cols[4]][0]); L=wd*rng.uniform(.72,1.00)*lf
        if np.cos(a)<-.80: L*=.35        # nothing hangs under the throat
        flow=norm(V(mid_out[0]*.30,.16+.22*np.cos(a),1.0)); tan=norm(np.cross(flow,mid_out))*(1 if np.sin(a)>=0 else -1)
        out_=[[grid[-1][i] for i in cols]]; in_=[[put(edge[i][0]-edge[i][1]*thick*(1-((m-2)/2)**2),edge[i][1],.38,ang[i],0) for m,i in enumerate(cols)]]
        for f in (.35,.66,.86,1.0):
            ro=[];ri=[]
            for m,i in enumerate(cols):
                s=(m-2)/2; g=f**2.5                              # broad nearly to the end, then a quick point
                p=mix(edge[i][0],mid_p,g)+flow*L*f+mid_out*L*(.30*f*f-.08*np.sin(np.pi*f))+tan*L*.16*np.sin(1.6*np.pi*f)+V(0,L*.46*f**3,0)
                u=.40+.60*f+(.08 if m==2 and f<.9 else 0)
                o=put(p,mid_out,u,ang[i],.5*(1-f),.2*f*f); ro.append(o)
                ri.append(o if m in(0,4) or f==1 else put(p-mid_out*thick*(1-f)*(1-s*s),mid_out,u,ang[i],0,.2*f*f))
            out_.append(ro); in_.append(ri)
        in_[0][0],in_[0][4]=out_[0][0],out_[0][4]
        for r in range(4):
            for m in range(4):
                q,q2,s,s2=out_[r][m],out_[r][m+1],out_[r+1][m],out_[r+1][m+1]; F+=[(q,q2,s),(q2,s2,s)]
                q,q2,s,s2=in_[r][m],in_[r][m+1],in_[r+1][m],in_[r+1][m+1]; F+=[(q,s,q2),(q2,s,s2)]
        if k==0: inner=[None]*n
        for m,i in enumerate(cols):
            if m%4==0: inner[i]=grid[-1][i]
            else: inner[i]=in_[0][m]
    # the wall goes back inside, so the whole tile is one closed skin
    back=[put(mix(P[i],ring(.45,ang[m])[2],.72),N[i],.1,ang[m],0) for m,i in enumerate(inner)]
    hub=put(ring(.4,0)[2],V(0,1,0),.1,0,0); front=put(ring(0,0)[2]+V(0,0,.01),V(0,0,-1),0,0,0)
    inside=[i for i in inner if i not in grid[-1]]+back+[hub]
    for i in inside: N[i]=V(0,1,0); C[i]=fire(.46,0,ramp)
    for i in range(n):
        j=(i+1)%n; q,q2,s,s2=inner[i],inner[j],back[i],back[j]
        F+=[(q,q2,s),(q2,s2,s),(s,s2,hub),(grid[0][j],grid[0][i],front)]
    P=np.array(P); F=[f for f in F if len(set(f))==3]; U=np.array(U); gl=.07+.19*smooth(.1,.45,U)+G*.24*smooth(.45,.9,U); gl[inside]=.30
    painted(M,P,F,np.array(N),np.array(C),np.array([weights(p) for p in P]),gl,np.array(Fl),np.array(Ln))

def mane(M,stage,wide,weights,ramp,G):
    """roof tiles of flame: behind the ears, over the neck, to the withers (and one more for the eldest)"""
    k=stage-1; size=(1.0,1.13,1.24)[k]; A0=V(0,1.20,-.60); X=V(1+(wide-1)*.7,1,1)
    count,nt,lf=((3,8,1.0),(3,8,1.34),(4,8,1.30))[k]
    for j,(rings,shear) in enumerate(COWLS[:count]):
        rr=[(A0[1]+(y-A0[1])*size,A0[2]+(z-A0[2])*size,w*size*X[0],u*size,d*size) for y,z,w,u,d in rings]
        cowl(M,rr,shear*size,nt,(j%2)*np.pi/nt,lf,weights,ramp,G,seed=7*stage+j)

def brush_tail(M,path,weights,coat,G,fat=1.0,ramp=FIRE,root="#8c1604"):
    """one burning brush: a broad body of flame that parts, over its last third, into curved tongues of unequal length"""
    n=16; rows=12; END=.76; X=V(1,0,0)
    ry=lambda t: fat*float(np.interp(t,(0,.14,.30,.46,.58,.66,.72,END),(.070,.072,.100,.150,.182,.160,.105,.030)))
    T={(6,4):(.40,.12),(9,4):(.34,.14),(7,12):(.42,.13),(9,11):(.30,.12),(9,1):(.30,.12),(9,7):(.30,.12)}      # small licks on the body
    pull={}
    for (i,q),(o,l) in T.items():
        for di,dq,k in ((0,0,1.),(0,1,.30),(0,-1,.30),(-1,0,.34)):
            key=(i+di,(q+dq)%n)
            if k>pull.get(key,(0,0,0))[2]: pull[key]=(o,l,k)
    def colour(u,a,t):
        col=fire(np.clip((u-.10)/.86,0,1),a+t*1.5,ramp)
        return mix(mix(col,hexc(root),float(smooth(.34,.10,u))),coat,float(smooth(.16,.02,u)))
    def put(P,F,N,C,U,line):
        P=np.array(P); U=np.array(U)
        painted(M,P,F,np.array(N),np.array(C),np.array([weights(p) for p in P]),.22+G*.22*smooth(.4,1,U),.22*U**2,line(U))
    def rings(rows_,n_):
        F=[]
        for i in range(rows_-1):
            for q in range(n_): a_,a2=i*n_+q,i*n_+(q+1)%n_; F+=[(a_,a2,a_+n_),(a2,a2+n_,a_+n_)]
        for q in range(n_): F+=[((rows_-1)*n_+q,(rows_-1)*n_+(q+1)%n_,rows_*n_),((q+1)%n_,q,rows_*n_+1)]
        return F
    P=[];N=[];C=[];U=[]
    for i in range(rows):
        t=i/(rows-1)*END; c=path.at(t); d=norm(path.tan(t)); rx=norm(X-d*d[0]); up=norm(np.cross(d,rx)); r=ry(t)
        for q in range(n):
            a=2*np.pi*q/n; o=rx*np.cos(a)*.56+up*np.sin(a); p=c+o*r; u=t
            if (i,q) in pull:
                out,lng,k=pull[(i,q)]; e=norm(path.tan(min(1,t+.14))); p=p+(o*r*out+e*lng)*k; u=min(1,t+.25*k)
            P.append(p); N.append(norm(rx*np.cos(a)+up*np.sin(a)*.6+V(0,.3,0))); C.append(colour(u,a,t)); U.append(u)
    for t,dr in ((END,norm(path.tan(END))),(0.,-norm(path.tan(0)))):
        P.append(path.at(t)+(dr*.02 if t else 0)); N.append(dr); C.append(colour(t,0,t)); U.append(t)
    put(P,rings(rows,n),N,C,U,lambda U:.4)
    # the tongues: (where it leaves the brush, where it ends, offset across at root and tip, swing, half width, sideways)
    arc=sum(np.linalg.norm(path.at((i+1)/20)-path.at(i/20)) for i in range(20))
    at=lambda t: path.at(min(t,1.))+norm(path.tan(1.))*max(0,t-1.)*arc
    m=8; nr=9
    for bt,te,o0,o1,sw,hw,side in ((.50,1.08,0.,.02,.060,.128,0.),(.55,.95,.090,.345,.040,.078,.045),(.50,.86,-.095,-.320,-.055,.076,-.045),(.38,.70,.095,.335,.035,.052,-.055)):
        P=[];N=[];C=[];U=[]
        for i in range(nr):
            s_=i/(nr-1)*.93; t=bt+(te-bt)*s_; d=norm(path.tan(min(t,1.))); rx=norm(X-d*d[0]); up=norm(np.cross(d,rx))
            c=at(t)+up*fat*(o0+(o1-o0)*s_**1.7+sw*np.sin(np.pi*s_*1.25))+rx*side*fat*(.4+s_)
            w=fat*hw*float(np.interp(s_,(0,.25,.50,.72,.93),(.90,1.0,.70,.36,.07))); u=min(1.,bt+(1-bt)*s_*1.04)
            for q in range(m):
                a=2*np.pi*q/m; o=rx*np.cos(a)*.56+up*np.sin(a)
                P.append(c+o*w); N.append(norm(rx*np.cos(a)+up*np.sin(a)*.5+V(0,.3,0))); C.append(colour(u,a+hw*40,t)); U.append(u)
        d=norm(path.tan(min(te,1.)))
        tip=at(te)+norm(np.cross(d,norm(X-d*d[0])))*fat*(o1+sw*np.sin(np.pi*1.25))+X*side*fat*1.4
        for p,dr,u,a in ((tip,d,1.,0),(at(bt),-d,bt,0)): P.append(p); N.append(dr); C.append(colour(u,a,u)); U.append(u)
        put(P,rings(nr,m),N,C,U,lambda U:.4*(1-.8*smooth(.7,1,U)))

def hound(b):
    st=b.get("stage",1); vis=b["visual"]; rng=np.random.default_rng(40+st)
    main=hexc(vis["colors"]["main"]); G=vis["glow"]; k=st-1
    wide=(1.0,1.10,1.22)[k]; mz=(1.0,1.15,1.28)[k]; hz=(1.14,1.36,1.55)[k]
    dark=main.mean()<.25
    R=lambda *h:[hexc(x) for x in h]
    if dark:   # the old hound: a charcoal coat under a white-gold mane
        coat=mix(main,V(.36,.11,.08),.22); shade=mix(main,DARK,.5); cream=hexc("#c49a80")
        ramp=R("#7c1c08","#c8450c","#ff8a14","#ffbe36","#ffe28a","#fff8da")
    else:
        coat=mix(hexc("#d4481a"),main,.25); shade=mix(coat,V(.36,.05,.02),.55); cream=hexc("#ffdc98")
        ramp=R("#8e1404","#c82c04","#f9580a","#ff8e10","#ffc324","#ffee8c") if st==1 else R("#6e0c04","#a81e04","#e24406","#fa720a","#ffa91a","#ffdc6a")
    def rp(u):
        u=np.clip(np.asarray(u,float),0,1)*(len(ramp)-1); i=np.minimum(u.astype(int),len(ramp)-2); R_=np.array(ramp); return R_[i]+(R_[i+1]-R_[i])*(u-i)[...,None]
    HR=.193*(1+.03*k); H=V(0,1.275,-.69)
    front=((.14,.72,-.27),(.15,.43,-.235),(.145,.17,-.29),(.145,.06,-.32))
    hind=((.135,.72,.28),(.175,.45,.14),(.155,.22,.42),(.155,.06,.34))
    TAIL=[(0,.76,.44),(.01,.68,.69),(.025,.66,.95),(.045,.69,1.20)]
    s=Sculpt(); quad_bones(s,.76,.73,front,hind,(0,.86,-.36),H,HR,TAIL)
    X=V(wide,1,1)
    # deep chest, tucked waist, strong haunch
    s.ell(V(0,.72,-.22),V(.20,.245,.25)*X,"chest","body",.10); s.ell(V(0,.66,-.28),V(.14,.17,.16)*X,"chest","body",.09)
    s.cone(V(0,.73,-.12),V(0,.77,.13),.180*wide,.128*wide,"chest","body",.11); s.cone(V(0,.77,.13),V(0,.74,.28),.128*wide,.165*wide,"root","body",.10)
    s.ell(V(0,.74,.29),V(.168,.178,.19)*X,"root","body",.10)
    s.cone(V(0,.82,-.34),V(0,1.185,-.63),.160*wide,.100*wide,"neck","body",.10)
    s.ell(V(0,.91,-.375),V(.170,.21,.165)*X,"neck","body",.10,pitch=.55)
    # the head: a wedge skull and a slender muzzle
    s.ell(H,V(HR*.86,HR*.82,HR*1.02),"head","body",.05); s.ell(H+V(0,.035,-.02),V(HR*.70,HR*.55,HR*.85),"head","body",.04)
    for q in(-1,1): s.ell(H+V(q*.064,-.052,-.028),V(.060,.064,.080),"head","body",.05)
    tip=H+V(0,-.072,-.322)
    s.cone(H+V(0,-.028,-.09),tip+V(0,.008,.035),.070,.040,"head","muzzle",.045); s.cone(tip+V(0,.008,.035),tip+V(0,.004,.004),.040,.028,"head","muzzle",.02)
    s.cone(H+V(0,.035,-.11),tip+V(0,.035,.06),.030,.016,"head","body",.03)
    s.cone(H+V(0,-.085,-.07),tip+V(0,-.040,.045),.048,.020,"jaw","muzzle",.022)
    def legpts(q,c,j2): return [V(q*p[0]*(wide if j2 else 1+(wide-1)*.6),p[1],p[2]) for p in c]
    f=.074*(1+.15*k); tk=1+.10*k
    for i,(q,c) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        u,l=f"leg{i}u",f"leg{i}l"; up,kn,an,pw=legpts(q,c,i<2)
        if i<2:
            s.ell(up+V(-q*.012,.0,.01),V(.072*tk,.18,.108*tk),u,"body",.07,pitch=.32)      # shoulder
            s.cone(up+V(0,-.07,.01),kn,.088*tk,.060*tk,u,"body",.05)
            s.cone(kn,an,.062*tk,.045*tk,l,"leg",.025); s.cone(an,pw+V(0,.016,.012),.045*tk,.052*tk,l,"leg",.02)
        else:
            s.ell(up+V(q*.022,-.085,-.030),V(.112,.215,.200)*(1+.08*k),u,"body",.055,pitch=-.5)  # the thigh: a full round haunch
            s.cone(up+V(q*.01,-.12,-.07),kn,.100*tk,.066*tk,u,"body",.04)
            s.cone(kn,an,.072*tk,.042*tk,l,"leg",.025)                                        # shin, running back to the hock
            s.ell(an+V(0,.004,.008),V(.040,.050,.048)*tk,l,"leg",.018)                        # point of the hock
            s.cone(an,pw+V(0,.018,.016),.041*tk,.050*tk,l,"leg",.018)
        toe=pw+V(0,-.004,-.028)
        s.ell(toe,V(f*.95,f*.72,f*1.12),l,"paw",.022)
        if i>1: s.cone(toe+V(0,.004,0),pw+V(0,.012,.10),f*.70,f*.50,l,"paw",.02)
        for x in(-.62,0,.62): s.ell(toe+V(x*f,-f*.14,-f*(.88-.22*abs(x))),V(f*.36,f*.44,f*.50),l,"paw",.010)
    s.cone(V(0,.855,-.16),V(0,.80,.27),.105*wide,.115*wide,"root","body",.11)      # the back runs down smoothly to the rump
    s.ell(V(0,.765,-.375),V(.150,.190,.150)*X,"chest","body",.10)                  # a full round breast
    s.bone("mane",V(0,1.14,-.42),"chest")
    M=Mesh(s.bones)

    def colour(v,n,m):
        W=m["w"]; names=list(s.bones); x,y,z=v[:,0],v[:,1],v[:,2]; ax=np.abs(x); one=np.ones((len(v),3))
        headw=W[:,[names.index("head"),names.index("jaw")]].sum(1); legw=W[:,[i for i,q in enumerate(names) if q.startswith("leg")]].sum(1)
        c=np.tile(coat,(len(v),1))
        c=mix(c,shade,(smooth(.3,.95,n[:,1])*(1-headw*.7)*.7)[:,None])
        jag=np.sin(x*61+z*23)*.009+np.sin(y*83+z*47)*.007
        # the cream bib, all of it paint: chin, the whole front of neck and breast, down between the legs, with a toothed edge
        tooth=np.abs(((y*6.4)%1)-.5)*2                                     # a few great points towards the back
        edge_=np.interp(y,(.42,.56,.72,.88,1.05,1.20,1.30),(-.27,-.325,-.335,-.415,-.540,-.650,-.69))+(tooth-.55)*.070
        half=np.interp(y,(.42,.55,.72,.86,1.0,1.12,1.24),(.060,.105,.175,.210,.160,.140,.160))*wide
        thr=smooth(edge_+.016,edge_-.016,z)*smooth(half+.020,half-.020,ax)*smooth(.42,.47,y)*smooth(1.27,1.19,y)*(1-headw*.6)*(1-legw*smooth(.075,.11,ax))
        bel=smooth(-.45,-.75,n[:,1]+jag*6)*smooth(.14*wide,.08,ax)*smooth(.40,.50,y)*smooth(.92,.8,y)*(1-legw*.8)
        d=-(z-H[2]); line=H[1]-.028-np.clip((d-.09)*.19,0,1)+smooth(.14,.02,d)*(-.012)+smooth(.02,.10,ax)*smooth(.2,.05,d)*(.034 if st==1 else .012)
        face=headw*smooth(line+.008,line-.008,y+jag*.6)*smooth(-.02 if st>1 else -.14,.05 if st>1 else -.02,d+np.maximum(0,H[1]-.06-y))
        fr=(z<0)
        sock=legw*smooth(.0,.022,np.where(fr,.34,.155)-y-jag*1.5-np.abs(np.sin(x*44+z*39))*.05)   # cream stockings, short behind
        fz=np.where(fr,-.32,.34)
        toes=legw*smooth(.086,.064,y)*smooth(-.042,-.072,z-fz)
        pt=lambda c_: np.clip(1-np.abs(y-(H[1]+c_))/.034,0,1)
        back_=H[2]+.035+.125*np.maximum(pt(-.038),pt(-.104))      # the cheek wedge and its two points towards the neck
        cheek=headw*smooth(.040,.062,ax)*smooth(back_+.012,back_-.012,z)*smooth(H[1]-.150,H[1]-.130,y)*smooth(H[1]-.004,H[1]-.022,y)*smooth(H[2]-.17,H[2]-.10,z)
        t=np.clip(np.maximum.reduce([thr,bel,face,sock,cheek]),0,1)
        c=mix(c,mix(cream,V(1,1,.96),.15)*one,t[:,None])
        c=mix(c,mix(cream,coat,.34)*one,(smooth(.55,.2,t)*smooth(.02,.2,t)*.55)[:,None])
        c=mix(c,mix(shade,DARK,.6)*one,toes[:,None])
        brow=headw*smooth(.0,.05,y-H[1]-.045)*smooth(.02,.09,d)
        c=mix(c,shade*one,(brow*.3)[:,None])
        nape=smooth(-.02,.10,z-(-.66)-(y-1.0)*.3)*smooth(.86,.96,y)*smooth(-.02,-.14,z)*(1-t)   # the coat under the mane glows red
        c=mix(c,ramp[2]*one,(nape*.8)[:,None])
        if dark: c=mix(c,hexc("#7a2410")*one,(smooth(.5,.15,y)*legw*(1-t)*.5)[:,None])
        return c
    m=bake(M,s,(3600,3300,2000)[k],.0140,colour); v,fc=m["v"],m["f"]; skin=faces.Skin(s,v,fc)
    ws=lambda p: weigh(s,p)[0]
    near=lambda p: m["w"][np.linalg.norm(v-p,axis=1).argmin()]

    # ---- flame stripes on shoulder, flank and thigh
    core,edge=(hexc("#ffd85c"),hexc("#ff9416")) if not dark else (hexc("#ffe07a"),hexc("#ff6a10"))
    bold=(1.0,1.2,1.4)[k]
    for side in(-1,1):
        for pts,wd in((((-.33,.50),(-.37,.70),(-.20,.66),(-.16,.84)),.030),(((-.20,.58),(-.17,.70),(-.09,.66),(.0,.76)),.018),
                      (((.22,.46),(.14,.66),(.34,.66),(.42,.86)),.034),(((.31,.45),(.33,.56),(.42,.55),(.48,.66)),.018)):
            ribbon(M,s,skin,v,m["w"],pts,wd*bold,side,core,edge,G*.4)

    def nw(p):
        a_=np.array(ws(p) if p[1]>1.05 and p[2]<-.50 else near(p),float); k_=float(smooth(-.44,-.08,p[2])); b_=a_*(1-k_); b_[M.names.index("mane")]+=k_; return b_
    flames=FIRE_OLD if dark else FIRE
    mane(M,st,wide,nw,flames,G)
    # one row of small tufts along the lower edge of the breast, sunk at the root
    paw=mix(cream,V(1,1,.96),.15)
    for x,L in((-.095,.110),(-.049,.145),(0,.170),(.049,.145),(.095,.110)):
        root=s.surf(V(x*.5,.675,-.33),norm(V(x*2.4,-.55,-1))); nn=norm(s.grad(root[None])[0]); p0=root-nn*.014+V(0,.030,0)
        side=norm(np.cross(nn,V(0,1,0))); W_=.048*wide; tip_=p0+nn*.030+V(0,-L*.86,.012)
        P=[p0+side*W_,p0+nn*.016,p0-side*W_,p0-nn*.024,tip_]; F=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,3,1),(1,3,2)]
        closed(M,P,F,np.tile(norm(nn+V(0,.35,0)),(5,1)),np.tile(paw,(5,1)),near(root),line=np.array([0,0,0,0,.4]))
    if st==3:   # a beard of white fire: it starts under the jaw and streams back along the throat
        for q,L in((-1,.85),(1,.85),(0,1.1)):
            p0=H+V(q*.045,-.092,-.035)
            M.keep.append(len(M.c))
            M.tube([p0,p0+V(q*.030,-.085*L,.050*L),p0+V(q*.050,-.150*L,.150*L),p0+V(q*.075,-.130*L,.260*L)],[.026,.030,.018,.002],"head",hexc("#ffa42a"),hexc("#ffe69c"),6,glow=G*.5,flut=.3)

    # ---- ears, standing out of the mane
    for q in(-1,1):
        base=H+V(q*.108,.066,.0); d=norm(V(q*.66,1,.30))
        ear(M,ws(H),base,d,norm(V(q*.55,0,-1)),.245*(1+.06*k),.080,mix(coat,shade,.3),mix(cream,V(.95,.55,.42),.25),shade*.55)
    # ---- two ridged horns sweeping back over the mane
    hd=hexc("#34201d"); hm=hexc("#6e3424"); hot=hexc("#ee6a1e") if not dark else hexc("#ffb13a")
    def horn(ctrl,r0,n_=16,tipn=11):
        sp=locks.Spine(ctrl); u_=np.linspace(0,1,n_); pts=[sp.at(t) for t in u_]
        rad=np.interp(u_,(0,.3,.65,.88,1),(1,.84,.56,.28,.03))*r0*(1+.14*(np.arange(n_)%2*2-1)*(u_<.68))
        M.tube(pts[:tipn+1],rad[:tipn+1],"head",hd,hm,7); M.tube(pts[tipn:],rad[tipn:],"head",hm,hot,7,glow=G*.6)
        return sp
    for q in(-1,1):
        root=s.surf(H,norm(V(q*.42,.9,-.30)))-V(0,.02,0)
        sp=horn([root+V(q*x,y,z)*hz for x,y,z in((0,-.01,0),(.024,.090,.015),(.060,.160,.08),(.095,.185,.18),(.116,.200,.28),(.122,.255,.355),(.114,.335,.385))],.045*(1+.16*k))
        for u_,d_,L in ([(.45,(q*.5,1,.1),.13)] if st==2 else [(.36,(q*.5,1,-.1),.19),(.62,(q*.7,.7,.2),.15)] if st==3 else []):
            a=sp.at(u_); d=norm(V(*d_)); horn([a,a+d*L*.5*hz+V(0,0,.01),a+d*L*hz*.8+V(0,.0,.05),a+d*L*hz+V(0,.01,.11)],.030*(1+.12*k),9,5)

    # ---- face: a narrowed amber eye under a dark lid, a dark nose, a calm mouth
    amber=hexc("#ffc12a") if not dark else hexc("#ffdb55"); ink=hexc("#2a0f0b")
    eyes=[]
    for q in(-1,1):
        d=norm(V(q*.70,.12,-.70)); p=s.surf(H+V(0,.004,0),d); nn=norm(s.grad(p[None])[0]*.6+d*.4)
        eyes.append(p)
        up=norm(V(0,1,0)-nn*nn[1]); x=np.cross(up,nn); x=x if x[2]>0 else -x
        ca,sa=np.cos(.24),np.sin(.24); x,up=x*ca+up*sa,up*ca-x*sa
        e=.050*(1-.05*k)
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
    s.bone("eyes",np.mean(eyes,0),"head")
    nb=tip+V(0,.016,-.020)
    M.ball(nb,V(.033,.024,.026),"head",hexc("#3a1a14"),0,10,7,hexc("#1d0c0a"))
    M.ball(nb+V(-.008,.012,-.018),V(.007,.005,.005),"head",hexc("#a8786a"),0,6,4)
    faces.stroke(M,skin,[nb+V(0,-.020,.002),tip+V(0,-.020,.0)],V(0,0,-1),.004,"head",ink,lift=.004)
    for q in(-1,1):
        pts=[tip+V(q*.006,-.022,.004),tip+V(q*.028,-.027,.045),tip+V(q*.045,-.030,.10),H+V(q*.066,-.082,-.135),H+V(q*.085,-.068,-.105)]
        faces.stroke(M,skin,pts,norm(V(q,-.15,-.35)),.0048,"head",ink,lift=.004)
        if st>1: M.blade(tip+V(q*.026,-.022,.035),V(q*.05,-1,-.1),V(0,0,-1),.042*(1+.2*k),.011,"head",hexc("#fff6e0"),V(1,1,1),th=1.,curl=-.12,shape="spike",rings=3)
    # ---- dark claws
    for i,(q,c) in enumerate(((-1,front),(1,front),(-1,hind),(1,hind))):
        pw=legpts(q,c,False)[3]; toe=pw+V(0,-.004,-.028)
        for x in(-.62,0,.62):
            p=toe+V(x*f,-f*.16,-f*(1.22-.22*abs(x)))
            M.tube([p+V(0,.006,.012),p+V(0,-.004,-.012),p+V(0,-.019,-.026)],[f*.17,f*.12,f*.02],f"leg{i}l",hexc("#4a2418"),hexc("#24100c"),5)

    # ---- the tail: a great brush of flame. Its broad part hangs on the last joint, so no pose can crumple it
    T=[V(*q) for q in TAIL]
    tz=(1.0,1.12,1.24)[k]
    path=locks.Spine(T[:3]+[T[2]+(V(*p)-T[2])*tz for p in((.06,.64,1.30),(.09,.69,1.55),(.11,.86,1.72),(.10,1.07,1.76),(.09,1.26,1.84))])
    chain=locks.chain_weights(T,["tail1","tail2","tail3"])
    def tw(p):
        if p[2]>T[2][2]+.02 or p[1]>.90: return _one(M,"tail3")
        d=chain(p); w=np.zeros(len(M.names))
        if isinstance(d,str): w[M.names.index(d)]=1
        else:
            for kk,x in d.items(): w[M.names.index(kk)]+=x
        return w
    brush_tail(M,path,tw,coat,G,fat=(1.0,1.10,1.20)[k],ramp=flames,root="#5a1206" if dark else "#8c1604")
    if "sparks" in vis["features"]:
        for i in range(10):
            a=i*2.4; q=V(np.cos(a)*.40,1.0+.40*abs(np.sin(a*1.7)),-.35+i*.12)
            M.crystal(q,norm(V(rng.normal()*.4,1,rng.normal()*.4)),.05,.014,"chest" if i<5 else "root",hexc("#ffb030"),hexc("#fff0b0"),1.,4)
    return s,M

# ======================================================================== the leaf-backed grazer
def grazer(b):
    st=b.get("stage",1); vis=b["visual"]; calf=st==1; rng=np.random.default_rng(70+st)
    main,belly,acc=(hexc(vis["colors"][k]) for k in("main","belly","accent"))
    hide=mix(main,hexc("#7e9a46"),.74); deep=mix(hide,hexc("#445532"),.6); cream=mix(belly,hexc("#eee8bc"),.55)
    bark=hexc("#55462a"); hoofc=hexc("#2e261e")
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
            s.cone(up+V(0,-.08,0),kn,.155*t,.104*t,u,"body",.07); s.cone(kn+V(0,.02,.04),kn+V(0,.04,.10),.06,.025,u,"body",.04)
            s.cone(kn,an,.108*t,.080*t,l,"leg",.04); s.cone(an,pw+V(0,.04,.0),.084*t,.096*t,l,"leg",.03)
        else:
            s.ell(up+V(q*.0,-.07,-.01),V(.135*t,.25,.19*t),u,"body",.11,pitch=-.38)
            s.cone(up+V(0,-.12,-.05),kn,.165*t,.104*t,u,"body",.07); s.cone(kn,an,.112*t,.074*t,l,"leg",.05)
            s.cone(an,an+V(0,.05,.055),.058,.02,l,"leg",.03); s.cone(an,pw+V(0,.045,.012),.076*t,.094*t,l,"leg",.03)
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
    lime=hexc("#a4cc3c"); g0=mix(acc,hexc("#1f5220"),.75); g1=mix(acc,hexc("#4e8c2a"),.75); rib=hexc("#1b3f18")
    # the cloak: broad leaves lying flat in rows, each row over the roots of the next, from the neck to the rump
    # (place along the spine, leaves, half-width of the arc, length)
    rows=[(.10,5,1.00,.20),(.18,7,1.30,.27),(.26,8,1.50,.32),(.34,9,1.72,.36),(.43,9,1.82,.38),(.52,9,1.75,.37),(.61,9,1.62,.35),(.70,9,1.50,.33),(.79,8,1.38,.31),(.88,7,1.22,.29),(.96,5,.95,.28)]
    if calf: rows=[(uu,max(4,cc-2),arc,ll*.72) for uu,cc,arc,ll in rows[1:-1]]
    for j,(u,cnt,arc,L) in enumerate(rows):
        o=sp.at(u); T=sp.tan(u); side=V(1,0,0); top=norm(np.cross(T,side)); top=top if top[1]>0 else -top
        for i in range(cnt):
            a=((i+.5+.5*(j%2)-.25+rng.uniform(-.08,.08))/cnt*2-1)*arc
            dr=norm(top*np.cos(a)+side*np.sin(a)); p=s.surf(o,dr,.8)
            n=s.grad(p[None])[0]; low=abs(a)/arc
            flow=T+V(0,-.75*low*low,0); flow=norm(flow-n*np.dot(flow,n))
            ll=L*rng.uniform(.92,1.10)*(1-.10*low)
            lift=.17+.10*max(0,np.cos(a))**3*(.15<u<.55)+rng.uniform(-.03,.03)
            sh=rng.uniform(.93,1.07)*(1.10 if j%2 else .90); c0=mix(g0,g1,rng.uniform(0,.2))*sh; c1=mix(g1,lime,rng.uniform(.55,1.0))*sh
            leaf(M,p+n*(.006+.016*(1-u)),flow+n*lift,n,ll*1.18,ll*.33,ws(p),c0,c1,rib,flut=.22,droop=.20)
    # a forelock of leaves between the antlers
    for x,y,z,L in((0,.55,-.83,.17),(-.30,.80,-.52,.20),(.30,.80,-.52,.20),(0,.98,-.2,.25),(-.55,.74,-.1,.19),(.55,.74,-.1,.19),(0,.82,.55,.27)):
        dr=norm(V(x,y,z)); p=s.surf(H,dr); n=s.grad(p[None])[0]; fl_=V(x*.5,.25,1); fl_=norm(fl_-n*np.dot(fl_,n))
        leaf(M,p-n*.01,fl_+n*.28,n,L*(.75 if calf else 1),L*.29*(.75 if calf else 1),ws(p),g0,mix(g1,lime,.55),rib,flut=.3,droop=.1)
    # leaves framing the cheeks
    for q in(-1,1):
        for dy,dz,L in((.07,.11,.19),(-.07,.14,.16)):
            p=s.surf(H+V(0,dy,dz),V(q,0,0)); n=V(q,0,0); leaf(M,p-n*.01,V(q*.35,-.15+dy,1),n,L,L*.27,ws(p),g0,mix(g1,lime,.5),rib)

    # ---- two branching wooden antlers with blossom and twigs
    w0=hexc("#6e4a2c"); w1=hexc("#c9a574"); az=1.16 if not calf else .44
    def flower(p,d,r):
        d=norm(d); a=norm(np.cross(d,V(.2,.3,.9))); bb=np.cross(d,a); col=hexc("#fff6ea")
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
        leaf(M,tp+d*.02-V(0,0,.02*(k_%4)),d,V(-np.sin(a),np.cos(a),0)+V(0,.3,0),L,L*.36,tw,g0,mix(g1,lime,rng.uniform(.3,1)),rib,flut=.5,droop=.05)
    return s,M

def build(b):
    s,M=(hound if b["visual"]["body"]=="canine" else grazer)(b)
    keep={i:M.c[i].copy() for i in getattr(M,"keep",[])}
    for i,v in enumerate(M.v): M.a[i]=M.a[i]*np.clip(np.sort(np.ptp(v,axis=0))[1]/.16,.35,1.)   # thin outline on small parts
    hb=b["visual"]["body"]=="canine"; paint.light(M,strength=.45 if hb else .6,reach=.2,low_shade=.2 if hb else .5)
    for i,c in keep.items(): M.c[i]=c
    M.stroke_k=.18 if hb else .6
    if hb: M.a=[a*.5 for a in M.a]; M.stroke_k=.08   # a finer line round the one that is always on screen
    return s,M

def wants(b):
    F=b["visual"]["features"]; body=b["visual"]["body"]
    return (body=="canine" and "mane_flame" in F) or (body=="bovine" and "tail_leaf" in F)
