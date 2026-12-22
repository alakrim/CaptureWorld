#!/usr/bin/env python3
"""Bakes assets/props/*.glb: vegetation, rocks, structures, bondstones, and the human models."""
import sys, pathlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from sculpt import *; from bodies import BODY
from prop_kit import PMesh, write_prop, bake_ao
import prop_trees as T, prop_rocks as R, prop_plants as P, prop_village as H, prop_furniture as F
OUT=pathlib.Path(__file__).parents[2]/"assets/props"; OUT.mkdir(parents=True,exist_ok=True); X=hexc
def static(name,fn):
    M=PMesh(); base=name.split("_far")[0]; fn(M,np.random.default_rng(sum(map(ord,base))*7))
    if base in AO: bake_ao(M,*AO[base])
    near=M.tris()
    if name in LOD:
        L=PMesh(); LOD[name](L,np.random.default_rng(sum(map(ord,base))*7))
        if base in AO: bake_ao(L,*AO[base])
        M.add_lod(L)
    if base in HORIZON:
        L=PMesh(); HORIZON[base](L,np.random.default_rng(sum(map(ord,base))*7)); M.add_lod(L,.25)
    write_prop(OUT/f"{name}.glb",M); return name,near
def trunk(M,pts,r,c0,c1,sides=7): M.tube(pts,r,"root",c0,c1,sides)
def rock(parts,c0,c1,tris,seed=0,moss=None):
    def f(M,rng):
        s=Sculpt(); s.bone("root",V(0,0,0)); [s.ell(c,V(*r),"root",k=.08,yaw=y,pitch=p) for c,r,y,p in parts]; m=s.bake(tris,max(max(r) for _,r,_,_ in parts)*.12); v,F=m["v"],m["f"]
        v=v+m["n"]*(np.sin(v[:,0]*5.1+seed)*np.sin(v[:,1]*6.3)*np.sin(v[:,2]*5.7+1)*.09)[:,None]*max(parts[0][1])
        P=v[F].reshape(-1,3); fn=norm(np.cross(P[1::3]-P[0::3],P[2::3]-P[0::3])); fn=np.where((np.einsum("ij,ij->i",fn,m["n"][F[:,0]])<0)[:,None],-fn,fn); N=np.repeat(fn,3,0); N=norm(N*.8+m["n"][F].reshape(-1,3)*.2); t=np.clip(fn[:,1]*.5+.5+rng.uniform(-.08,.08,len(fn)),0,1); c=mix(np.tile(X(c0),(len(fn),1)),X(c1),t[:,None])
        if moss: q=smooth(.62,.85,fn[:,1]); c=mix(c,X(moss),q[:,None])
        M.add(P,np.arange(len(P)).reshape(-1,3),N,np.repeat(c,3,0),(0,0),"root")
    return f
def cactus(far):
    def f(M,rng):
        g0,g1=X("#4f8a4c"),X("#7fb562"); M.tube([V(0,-.3,0),V(0,1.4,0),V(0,3.0,0),V(0,3.3,0)],[.42,.44,.38,.2],"root",g0,g1,9,ridges=.05)
        for q,y,h in((1,1.3,1.3),(-1,1.8,.9)): M.tube([V(0,y,0),V(q*.7,y+.05,0),V(q*.85,y+.35,0),V(q*.85,y+h,0)],[.24,.26,.26,.16],"root",g0,g1,8)
        if not far: [M.blade(V(np.cos(a)*.1,3.4,np.sin(a)*.1),norm(V(np.cos(a),1,np.sin(a))),V(0,1,0),.3,.1,"root",X("#e85a8a"),X("#ffc0d8"),0,.1) for a in np.arange(5)*1.26]
    return f
def dead(c0,c1,ember=False):
    def mk(far):
        def f(M,rng):
            M.tube([V(0,-.4,0),V(.1,1.2,.05),V(-.15,2.6,0),V(.15,4.2,.1),V(0,5.2,0)],[.36,.26,.2,.12,.03],"root",X(c0),X(c1),5 if far else 8,ridges=.1)
            for i in range(6): a=i*2.2; y=1.8+i*.5; b=V(0,y,0); d=V(np.cos(a),.55,np.sin(a)); l=1.7-.17*i; M.tube([b,b+d*l*.5,b+d*l+V(0,.35,0),b+d*l*1.15+V(np.sin(a)*.3,.7,0)],[.12,.08,.05,.015],"root",X(c0),X(c1),5)
            if ember and not far: [M.crystal(V(np.cos(i*2.4)*.27,.3+i*.32,np.sin(i*2.4)*.27),norm(V(np.cos(i*2.4),.3,np.sin(i*2.4))),.14,.07,"root",X("#ff5a1e"),X("#ffc04a"),1.,4) for i in range(8)]
        return f
    return mk
def crystals(cols,n,h,g):
    def f(M,rng):
        for i in range(n): a=i*2.4; q=0 if i==0 else rng.uniform(.4,1.); M.crystal(V(np.cos(a)*q,-.2,np.sin(a)*q),norm(V(np.cos(a)*q*.55,1,np.sin(a)*q*.55)),h*(1 if i==0 else rng.uniform(.35,.7)),h*.13*(1 if i==0 else .75),"root",X(cols[0]),X(cols[1]),g,6)
    return f
def coral(M,rng):
    for i,(c,d) in enumerate((("#ff7a8a","#ffc2b8"),("#ffa04a","#ffe0a0"),("#b06ae0","#e8c0ff"))):
        for k in range(5): a=k*1.26+i; b=V(np.cos(i*2.1)*.5,-.1,np.sin(i*2.1)*.5); M.tube([b,b+V(np.cos(a)*.2,.4,np.sin(a)*.2),b+V(np.cos(a)*.42,.9,np.sin(a)*.42),b+V(np.cos(a)*.45,1.25,np.sin(a)*.45)],[.12,.1,.09,.07],"root",X(c),X(d),6,glow=.25)
# --- structures and items
W0,W1,ST=X("#6b4a30"),X("#a87c50"),X("#9a948c")
def box(M,c,h,col,glow=0,yaw=0,top=None):
    c=np.asarray(c,float); R=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]]); P=[];N=[];F=[];C=[]
    for ax_ in range(3):
        for sg in(-1,1):
            n=np.zeros(3);n[ax_]=sg;u=np.roll(n,1);w=np.cross(n,u);i=len(P)
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): P.append(c+R@((n+u*a+w*b)*h));N.append(R@n);C.append(np.asarray(col)*(1.12 if ax_==1 and sg>0 else .92 if ax_==0 else 1.) if top is None or not(ax_==1 and sg>0) else top)
            F+=[(i,i+1,i+2),(i,i+2,i+3)]
    P=np.array(P); M.add(P,M._orient(P,np.array(F),np.array(N)),N,C,(glow,0),"root")
def altar(M,rng):
    for i in range(3): M.tube([V(0,-.4+i*.3,0),V(0,-.1+i*.3,0)],[4.2-i*.8]*2,"root",ST*.75,ST*(.9+.05*i),14)
    for i in range(7): a=i*2*np.pi/7; b=V(np.cos(a)*3.3,.2,np.sin(a)*3.3); M.crystal(b,norm(V(-np.cos(a)*.12,1,-np.sin(a)*.12)),2.6+.8*(i%2),.42,"root",ST*.7,ST*1.08,0,5); M.crystal(b+V(-np.cos(a)*.4,1.2,-np.sin(a)*.4),norm(V(-np.cos(a),0,-np.sin(a))),.1,.12,"root",X("#6ff0e0"),X("#d0fff8"),1.,4)
    M.ball(V(0,1.2,0),V(.5,.7,.5),"root",X("#7af0e0"),.9,8,6,X("#e0fffa")); M.tube([V(0,.4,0),V(0,.75,0)],[.8,.5],"root",ST*.8,ST,8)
def bondstone(c0,c1,ring,g):
    def f(M,rng):
        M.ball(V(0,0,0),.16,"root",X(c0),0,10,8,X(c0)*.75); 
        for ax_ in range(3): 
            for sg in(-1,1): d=np.zeros(3); d[ax_]=sg; M.crystal(d*.1,d,.1,.055,"root",X(c1),mix(X(c1),V(1,1,1),.5),g,5)
        M.tube([V(np.cos(a)*.165,np.sin(a)*.165*.25,np.sin(a)*.165) for a in np.linspace(0,2*np.pi,17)],[.022]*17,"root",X(ring),X(ring),5,glow=g*.5)
    return f
def orb(M,rng): M.crystal(V(0,-.13,0),V(0,1,0),.3,.1,"root",V(.8,.8,.8),V(1,1,1),1.,6)
def boat(M,rng):
    M.ball(V(0,.15,0),V(.8,.4,1.7),"root",W1,0,12,6,W0)
def pickup(M,rng):
    s=Sculpt(); s.bone("root",V(0,0,0)); s.ell(V(0,.16,0),V(.17,.16,.17),"root"); s.ell(V(0,.33,0),V(.08,.06,.08),"root",k=.05); m=s.bake(160,.04); M.add(m["v"],m["f"],m["n"],X("#c89a5a"),(0,0),"root"); M.tube([V(np.cos(a)*.085,.285,np.sin(a)*.085) for a in np.linspace(0,6.283,9)],[.018]*9,"root",X("#7a3a2a"),X("#7a3a2a"),4)
def tool(kind):
    """held tools: grip at the origin, handle up +Y, working edge towards -Z"""
    def f(M,rng):
        wd,wl=X("#7a5236"),X("#a87a4e"); st,sl=X("#8a94a0"),X("#dfe8ee"); L=.62 if kind!="hammer" else .42
        M.tube([V(0,-.1,0),V(0,.12,.008),V(0,L*.6,-.004),V(0,L,0)],[.021,.019,.018,.022],"root",wd,wl,7); M.tube([V(0,-.06,0),V(0,.08,.004)],[.026,.024],"root",X("#4a3024"),X("#6a4432"),7)
        if kind=="axe": M.blade(V(0,L-.05,-.01),V(0,.05,-1),V(1,0,0),.2,.1,"root",st,sl,0,0,th=.35,rings=3,shape="leaf"); M.blade(V(0,L-.05,-.05),V(0,.75,-.7),V(1,0,0),.14,.07,"root",st,sl,0,0,th=.3,rings=2); M.blade(V(0,L-.05,-.05),V(0,-.75,-.7),V(1,0,0),.14,.07,"root",st,sl,0,0,th=.3,rings=2); M.ball(V(0,L-.05,.015),V(.03,.045,.04),"root",st,0,8,5)
        elif kind=="pick": [M.blade(V(0,L-.04,0),V(0,.12,-q),V(0,1,0),.27,.055,"root",st,sl,0,0,curl=-.35,th=.8,rings=4,shape="spike") for q in(1,-1)]; M.ball(V(0,L-.04,0),V(.032,.04,.045),"root",st,0,8,5)
        else: _box(M,(0,L,0),(.045,.045,.085),st,"root")
    return f
def glider(M,rng):
    """a stitched leaf wing with wooden ribs and a hand bar, hung below the origin"""
    a,b=X("#c8623a"),X("#f2c078"); wd=X("#7a5236"); N=9
    for q in(-1,1):
        P=[[V(q*u*1.75,.42-.34*u*u+.10*np.sin(v*np.pi)*(1-u*.5),(-.62+.30*u*u)+v*(1.18-.62*u**1.6)) for v in np.linspace(0,1,5)] for u in np.linspace(0,1,N)]
        for i in range(N-1):
            for j in range(4):
                p,r,s_,t_=P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]; col=mix(a,b,.25+.6*(i%2)) if j<3 else b*1.05
                n=norm(np.cross(s_-p,r-t_)); n=n if n[1]>0 else -n; vs=np.array([p,r,s_,t_]); cc=np.tile(col*(1-.12*j/3),(4,1)); f=np.array([[0,1,2],[0,2,3]]); f=f if np.dot(np.cross(vs[1]-vs[0],vs[2]-vs[0]),n)>0 else f[:,::-1]
                M.add(vs,f,np.tile(n,(4,1)),cc,(0,0),"root"); M.add(vs-n*.012,f[:,::-1],np.tile(-n,(4,1)),cc*.72,(0,0),"root")
        for i in(0,3,6,8): M.tube([x+V(0,-.012,0) for x in P[i]],[.014]*5,"root",wd,wd*1.2,5)
        M.tube([x[0] for x in P],[.02]*N,"root",wd,wd*1.2,5)
        M.tube([V(q*.55,.34,-.3),V(q*.3,.03,.02)],[.012,.012],"root",wd,wd,5); M.tube([V(q*.5,.36,.35),V(q*.3,.03,.02)],[.012,.012],"root",wd,wd,5)
    M.tube([V(-.36,.03,.02),V(.36,.03,.02)],[.02,.02],"root",X("#4a3024"),X("#6a4432"),7); M.tube([V(0,.42,-.66),V(0,.5,0),V(0,.44,.6)],[.022]*3,"root",wd,wd*1.2,6)
def _box(M,c,h,col,bone):
    k=Mesh(["root"]); box(k,c,V(*h),col); v,n,cc,uv,_,_,f=k.arrays(); M.add(v,f,n,cc,uv,bone)
JOBS={}
# occlusion per prop: (strength, radius m, ground darkening height m)
AO=dict(oak=(.3,1.4,.9),birch=(.3,1.2,.8),giant=(.3,2.4,1.6),pine=(.25,1.2,.8),snowpine=(.2,1.2,.6),stormpine=(.25,1.0,.7),palm=(.6,1.2,.8),mushtree=(.8,1.4,.8),bush=(.25,.5,.3),berrybush=(.25,.45,.25),
        rock_a=(.8,.7,.3,(.55,.54,.52)),rock_b=(.85,1.1,.5,(.55,.54,.52)),rock_c=(.85,1.9,1.,(.55,.54,.52)),oreknob=(.7,.6,.35),fern=(.35,.4,.2),reeds=(.3,.5,.45),flowerpatch=(.2,.3,.12),
        **{n:(.55,.9,.6) for n in ("house","house_b","house_c")},**{n:(.6,.55,.35) for n in ("wall","gatepost","forge","well","woodpile","cart","haybale","barrels","crates","workbench","chest","tent","totem","planter","flowerpot","campfire","bench","fence","signpost","lantern_post","pen","laundry")})
for n,mk in (TREES:=dict(oak=T.oak,birch=T.birch,giant=T.giant,pine=T.PINE,snowpine=T.SNOWPINE,stormpine=T.STORMPINE,mushtree=T.mushtree,palm=T.palm,cactus=cactus,deadtree=dead("#4a4038","#7a6c5c"),charred=dead("#241e1e","#4a3a36",True))).items(): JOBS[n]=mk(False); JOBS[n+"_far"]=mk(True)
# trees carry their far version and a horizon version as mesh LODs, so distant tiles stay cheap
LOD={n:JOBS[n+"_far"] for n in ("oak","birch","giant","pine","snowpine","stormpine","mushtree","palm")}
LOD.update(bush=T.bush_far,berrybush=T.berrybush_far)
LOD['oreknob']=lambda M,rng: R.oreknob(M,rng,True)
LOD['rock_c']=lambda M,rng: R.rock_c(M,rng,True)
LOD['rock_b']=lambda M,rng: R.rock_b(M,rng,True)
for k_ in ('flowerpatch','fern','reeds'): LOD[k_]=(lambda f: lambda M,rng: f(M,rng,True))(getattr(P,k_))
LOD['rock_a']=lambda M,rng: R.rock_a(M,rng,True)
HORIZON={n:TREES[n](2) for n in ("oak","birch","giant","pine","snowpine","stormpine","mushtree","palm")}
JOBS.update(bush=T.bush,rock_a=R.rock_a,rock_b=R.rock_b,rock_c=R.rock_c,oreknob=R.oreknob,reeds=P.reeds,fern=P.fern,grass=P.grass,flowerpatch=P.flowerpatch,
 berrybush=T.berrybush,coral=coral,crystal=crystals(("#5a4ab8","#a8f0ff"),7,3.4,.55),
 altar=altar,**{n:getattr(H,n) for n in ("house","house_b","house_c","wall","gatepost")},
 **{n:getattr(F,n) for n in ("campfire","workbench","forge","totem","tent","chest","pen","planter","barrels","crates","fence","signpost","lantern_post","flowerpot","well","laundry","haybale","cart","woodpile","bench")},stone_rough=bondstone("#8a8478","#7fd0c0","#5a5048",.5),stone_carved=bondstone("#4a6a8a","#7af0ff","#d0c8b8",.7),stone_runed=bondstone("#4a3a78","#e08aff","#e8c050",.9),stone_firstborn=bondstone("#f0ead8","#ffd84a","#ff8a4a",1.),orb=orb,pickup=pickup,tool_axe=tool("axe"),tool_pick=tool("pick"),tool_hammer=tool("hammer"),glider=glider)
def run(j): return static(j,JOBS[j])
if __name__=="__main__":
    a=sys.argv[1:]; js=[j for j in JOBS if not a or j in a]
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(run,js)])
