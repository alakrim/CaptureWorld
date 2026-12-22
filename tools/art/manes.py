"""Manes built as one painted mass with slim locks lying on it and a few broad tips for the outline,
each beast with its own idea: a sun collar, a glowing kiln bib, a banded desert hood with tassels."""
import numpy as np
from sculpt import V, norm, mix, smooth, hexc, Sculpt
from hero import lock, tongue

def mass(M,bones,blobs,paint,tris,glow=0.,flut=.08,cell=.016):
    """blobs: (centre, radii, bone, k). Returns the sculpt and a function giving the skin weights near a point"""
    f=Sculpt(); f.bones=dict(bones)
    for c,r,bone,k in blobs: f.ell(V(*c),V(*r),bone,"body",k)
    m=f.bake(tris,cell); v=m["v"]
    M.add(v,m["f"],m["n"],np.clip(paint(v,m["n"]),0,1),np.stack([np.full(len(v),glow),np.full(len(v),flut*.3)],1),w=m["w"],line=1.0)
    return f,lambda q: m["w"][np.linalg.norm(v-q,axis=1).argmin()]

def around(s,o,ang,dz=0.,out=0.):
    """the point of the skin met walking out from o at this angle about the spine (0 = up), and that direction"""
    t=np.radians(ang); d=norm(V(np.sin(t),np.cos(t),dz)); return s.surf(V(*o),d)+d*out,d

def ramp(cols,u):
    cols=np.array(cols); u=np.clip(u,0,1)*(len(cols)-1); i=np.minimum(u.astype(int),len(cols)-2); return mix(cols[i],cols[i+1],(u-i)[:,None])

def soft(a,x): return smooth(.25,1.0,np.sin(x))*a

# ---- jerrakan: the sun collar, a round disc of gold standing about the neck, rays swept a little back
def jerrakan(M,s,b,rng):
    gold=hexc(b["visual"]["colors"]["accent"]); cols=(mix(gold,hexc("#a8440c"),.75),mix(gold,hexc("#d9701c"),.45),gold,mix(gold,V(1,1,1),.35),mix(gold,V(1,1,1),.65))
    C=V(0,1.19,-.45); a=norm(V(0,.62,-.78)); x=V(1,0,0); y=norm(V(0,.78,.62))
    dr=lambda t: x*np.sin(t)+y*np.cos(t)
    def paint(P,N,add_=0.,streak=True):
        q=P-C; q2=q-np.outer(q@a,a); r=np.linalg.norm(q2,axis=1); th=np.arctan2(q2@x,q2@y); u=smooth(.20,.50,r)
        if streak: u=u+soft(.22,th*13)-soft(.20,th*7+2)
        return ramp(cols,u+add_)
    blobs=[(tuple(C+dr(t)*.25),(.135,.135,.090),"neck",.09) for t in np.linspace(0,2*np.pi,10,endpoint=False)]+[(tuple(C),(.27,.28,.12),"neck",.10)]
    f,wt=mass(M,s.bones,blobs,paint,1900)
    for j,(cnt,R,L,off) in enumerate(((13,.19,.17,.02),(17,.28,.18,.10))):
        for k in range(cnt):
            t=2*np.pi*(k+.5*j)/cnt+rng.uniform(-.06,.06); d=dr(t); root=f.surf(C+d*R*.6,norm(d*.7+a*(.9-.3*j)))
            lock(M,f,wt(root),root,d-a*.25,L*rng.uniform(.88,1.12),lambda P,N,T,o=off:paint(P,N,o+.14*T**2,False),lift=.10,glow=.12,flut=.18)
    for k in range(12):
        t=2*np.pi*(k+.5)/12; d=dr(t); low=max(0,-np.cos(t)); L=(.24 if k%2 else .17)*(1-.30*low)
        root=C+d*.335+a*.01
        tongue(M,root,norm(d-a*.30),a,L*1.08,L/3.9,lambda P,T,k=k:ramp(cols,.50+.45*T+(.05 if k%2 else -.12)),wt(root),sway=.05*(1 if k%2 else -1),glow=.18,flut=.2)

# ---- forgrun: a kiln bib on the chest, hottest at the throat, cooling to plum, its tongues hanging like glaze
def forgrun(M,s,A,b,rng):
    acc=hexc(b["visual"]["colors"]["accent"]); H=A["head"]
    cols=(hexc("#fff0c4"),hexc("#ffb878"),mix(acc,hexc("#ff8a70"),.3),acc,mix(acc,hexc("#6a1452"),.45),mix(acc,hexc("#3a1040"),.65))
    K=V(0,.57,-.80)
    def paint(P,N,add_=0.,streak=True):
        q=P-K; u=np.maximum(.04+.56*smooth(.05,.34,np.sqrt((q[:,0]*.75)**2+q[:,1]**2+(q[:,2]*.4)**2)),smooth(.55,.25,P[:,1])*.8)
        if streak: th=np.arctan2(P[:,0],P[:,1]-1.0); u=u+soft(.15,th*15+P[:,1]*3)-soft(.12,th*9+1.7)
        return ramp(cols,u+add_)
    blobs=[(tuple(around(s,(0,.76,-.50),t,0,.0)[0]),(.105,.105,.09),"neck",.13) for t in range(-120,121,30) if abs(t)>0]+[(tuple(around(s,(0,.76,-.50),0)[0]),(.11,.09,.10),"neck",.13)]
    front=lambda x,y: float(s.surf(V(x*.6,max(y,.56),-.45),norm(V(x*.8,min(0,y-.56)*1.5,-1)))[2])
    zf=front; front=lambda x,y: max(zf(x,y),-.80)
    for x,y,rx,ry in((-.17,.70,.14,.12),(0,.69,.15,.12),(.17,.70,.14,.12),(-.09,.58,.14,.13),(.09,.58,.14,.13),(0,.47,.13,.14),(0,.37,.07,.10)):
        blobs.append(((x,y,front(x,y)-.005),(rx,ry,.075),"chest",.11))
    f,wt=mass(M,s.bones,blobs,paint,2300,glow=.28)
    for j,(z,angs,L) in enumerate(((-.56,(70,100,130,160),.22),(-.50,(52,84,116,146,180),.28),(-.45,(16,46,76,106),.27))):
        for a0 in angs:
            for q in((1,) if a0==180 else (-1,1)):
                t=np.radians(a0+rng.uniform(-6,6))*q; root=f.surf(V(0,.75,z),V(np.sin(t),np.cos(t),-.12))
                lock(M,f,wt(root),root,V(np.sin(t)*.22,-.75+.4*np.cos(t),.35+.3*j),L*rng.uniform(.85,1.15),lambda P,N,T:paint(P,N,.04+.16*T**2,False),lift=.16,glow=.4,flut=.22)
    warm=np.array((mix(acc,hexc("#ff7a50"),.45),hexc("#ff8a2a"),hexc("#ffc030"),hexc("#fff08a")))   # the kiln: hotter towards every tip
    heat=lambda P,T:ramp(warm,T*1.05)
    hang=lambda i,x,y,L,o: tongue(M,o,norm(V(x*.5,-1,-.04)),V(0,0,-1),L*1.1,L/4.3,heat,wt(o),sway=.07*(1 if i%2 else -1),glow=1.0,flut=.25)
    for i,(x,y,L) in enumerate(((-.19,.66,.20),(-.065,.65,.17),(.065,.65,.17),(.19,.66,.20),(-.13,.53,.21),(0,.54,.19),(.13,.53,.21),(-.055,.43,.19),(.055,.43,.19),(0,.34,.20))):
        o=f.surf(V(x,max(y,.40),front(x,y)+.03),V(0,0,-1)); hang(i,x,y,L,o+V(0,.045,.006))
    for i,(a0,z,L) in enumerate(((118,-.52,.24),(-118,-.52,.24),(94,-.46,.25),(-94,-.46,.25))):
        t=np.radians(a0); root=f.surf(V(0,.75,z),V(np.sin(t),np.cos(t),-.2)); n_=f.grad(root[None])[0]
        tongue(M,root-n_*.02,norm(V(np.sin(t)*.35,-1,.10)),n_,L,L/4.8,lambda P,T:paint(P,P,.06+.2*T,False),wt(root),sway=.08*(1 if i%2 else -1),glow=.45,flut=.25)
    for i,L in((0,.30),(1,.25),(-1,.25),(2,.20),(-2,.20)):   # the heat rising off the shoulders
        root=f.surf(V(i*.09,.80,-.50),norm(V(i*.4,1,.1)))
        tongue(M,root-V(0,.05,0),norm(V(i*.2,.75,.65)),V(0,.6,-.6),L,L/5.0,lambda P,T:ramp(cols,.50-.38*T),wt(root),sway=.14*(1 if i%2 else -1),glow=.6,flut=.55)

# ---- humra: a desert hood over nape and shoulders, woven in bands, ending in hanging tassels
def humra(M,s,A,b,rng):
    acc=hexc(b["visual"]["colors"]["accent"]); deep=mix(acc,hexc("#4a1420"),.55); sand=hexc("#f4ddb4"); gold=hexc("#e8a648")
    def paint(P,N,add_=0.,streak=True):
        h=P[:,1]+np.abs(P[:,0])*.30-(P[:,2]+.5)*.12
        C=ramp((mix(sand,acc,.35),sand,mix(sand,V(1,1,.95),.4)),smooth(.75,1.25,h)+add_)
        for lo,wd,col in((.86,.040,deep),(.96,.014,gold),(1.08,.042,acc),(1.19,.016,deep)):
            C=mix(C,np.tile(col,(len(P),1)),(smooth(wd+.010,wd-.006,np.abs(h-lo)))[:,None])
        return C
    O=(0,.80,-.52)
    blobs=[]
    for z,bone in((-.56,"neck"),(-.44,"chest")):
        top=around(s,(0,.80,z),0)[0]; blobs.append(((0,top[1]+.005,z),(.20,.055,.12),bone,.12))
        for q in(-1,1):
            a=around(s,(0,.80,z),q*55)[0]; c=around(s,(0,.80,z),q*92)[0]
            blobs+=[((a[0],a[1],z),(.085,.085,.11),bone,.13),((c[0]+q*.015,c[1]-.03,z),(.048,.20,.11),bone,.10)]
    f,wt=mass(M,s.bones,blobs,paint,3400,cell=.012)
    for q in(-1,1):
        for i,(z,a0) in enumerate(((-.60,112),(-.53,116),(-.46,118),(-.40,116),(-.34,112))):
            c=around(s,(0,.80,z),q*92)[0]; root=V(c[0]+q*.025,c[1]-.17,z); n_=V(q,0,0); L=.22-.008*i+rng.uniform(-.015,.015)
            tongue(M,root+V(0,.02,0),norm(V(q*.04,-1,.02)),n_,L,L/5.2,lambda P,T,i=i:ramp((acc,acc,gold) if i%2 else (deep,acc,sand),.1+.9*T),wt(root),sway=.03*(-1)**i,flut=.45)
    for a0 in(-64,-30,0,30,64):   # short combed locks along the crown of the hood
        t=np.radians(a0); root=f.surf(V(0,.80,-.57),V(np.sin(t),np.cos(t),-.15))
        lock(M,f,wt(root),root,V(np.sin(t)*.5,-.35,1),.22,lambda P,N,T:paint(P,N,.3*T,False),lift=.10,flut=.2)

GENERATED={"forgrun":forgrun,"humra":humra}
