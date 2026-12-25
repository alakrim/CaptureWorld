#!/usr/bin/env python3
"""Bakes assets/props/*.glb: vegetation, rocks, structures, bondstones, and the human models."""
import sys, pathlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from sculpt import *; from bodies import BODY
from prop_kit import PMesh, write_prop, bake_ao
import prop_trees as T, prop_rocks as R, prop_plants as P, prop_village as H, prop_furniture as F, prop_desert as D, prop_frost as I, prop_fen as N, prop_cinder as E, prop_deep as G, prop_coast as K, prop_sacred as Q
OUT=pathlib.Path(__file__).parents[2]/"assets/props"; OUT.mkdir(parents=True,exist_ok=True); X=hexc
# wind weight (UV.y): 0 at the foot, 1 at the leaf tips, so a plant bends instead of sliding
TALL=("mossoak","oak","oak_b","oak_c","birch","giant","pine","snowpine","stormpine","palm","willow","silverwillow","mushtree","glowcap","lantern_fungus","deadtree","charred")
# at 1 a tip swings about a metre in a gust (shaders/prop.gdshader), so low plants get only their share
LOW=dict(bush=.6,berrybush=.55,fern=.4,reeds=.7,flowerpatch=.2,drybush=.45,toadstool=.12,lupine=.45,bogpod=.4,marram=.35,moorgrass=.8,footgrass=.45,hibiscus=.3,glowfrond=.3,sporepod=.2,heather=.15,rimebush=.3)
def bend(M,base,H):
    if base not in TALL and base not in LOW: return
    for k,(v,uv,u2,c) in enumerate(zip(M.v,M.uv,M.uv2,M.c)):
        t=np.clip(v[:,1]/H,0,1); w=np.array(uv,float)
        if base in LOW: w[:,1]=t**.85*LOW[base]
        else:
            leaf=(w[:,1]>0)|(u2[:,0]>0)|((c.mean(1)>.74)&(base=="snowpine"))   # snow rides on its bough
            bough=.6*np.clip((t-.33)/.57,0,1)                                  # trunks stand in the lower third
            w[:,1]=np.where(leaf,(.7+.3*t)*np.clip(t/.22,0,1),bough)
        M.uv[k]=w
GROW=dict(heather=1.1,scree=1.15,fulgurite=1.15,rimebush=1.35,cairn=1.4,snowmound=1.2,slate=1.25)
def static(name,fn):
    M=PMesh(); base=name.split("_far")[0]; fn(M,np.random.default_rng(sum(map(ord,base))*7))
    if base in AO: bake_ao(M,*AO[base])
    for M_ in [M]: M_.v=[v*GROW.get(base,1.) for v in M_.v]
    near=M.tris(); H=max(v[:,1].max() for v in M.v); bend(M,base,H)
    if name in LOD:
        L=PMesh(); LOD[name](L,np.random.default_rng(sum(map(ord,base))*7))
        if base in AO: bake_ao(L,*AO[base])
        L.v=[v*GROW.get(base,1.) for v in L.v]; bend(L,base,H); M.add_lod(L)
    if base in HORIZON:
        L=PMesh(); HORIZON[base](L,np.random.default_rng(sum(map(ord,base))*7)); bend(L,base,H); M.add_lod(L,.25)
    import prop_standin as _PS
    if name in _PS.STAND: near=" / ".join(map(str,[near,*_PS.stand_ins(M,name,fn,AO.get(base))]))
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
def orb(M,rng): M.crystal(V(0,-.13,0),V(0,1,0),.3,.1,"root",V(.8,.8,.8),V(1,1,1),1.,6)
def boat(M,rng):
    M.ball(V(0,.15,0),V(.8,.4,1.7),"root",W1,0,12,6,W0)
def pickup(M,rng):
    s=Sculpt(); s.bone("root",V(0,0,0)); s.ell(V(0,.16,0),V(.17,.16,.17),"root"); s.ell(V(0,.33,0),V(.08,.06,.08),"root",k=.05); m=s.bake(160,.04); M.add(m["v"],m["f"],m["n"],X("#c89a5a"),(0,0),"root"); M.tube([V(np.cos(a)*.085,.285,np.sin(a)*.085) for a in np.linspace(0,6.283,9)],[.018]*9,"root",X("#7a3a2a"),X("#7a3a2a"),4)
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
AO=dict(mossoak=(.10,1.0,.9,(.66,.76,.82)),oak=(.10,1.0,.9,(.70,.78,.80)),oak_b=(.10,1.0,.9,(.70,.78,.80)),oak_c=(.10,1.0,.9,(.70,.78,.80)),birch=(.08,1.0,0.,(.74,.80,.82)),giant=(.16,2.0,1.6,(.66,.72,.76)),pine=(.25,1.2,.8),snowpine=(.2,1.2,.6),stormpine=(.25,1.0,.7),palm=(.6,1.2,.8),mushtree=(.5,1.3,.8),glowcap=(.4,1.3,.8),vine_b=(.6,.9,.6),vine_c=(.6,1.5,1.),basalt_b=(.85,1.0,.6,(.8,.7,.7)),basalt_c=(.85,1.5,1.,(.8,.7,.7)),willow=(.35,1.4,.9),silverwillow=(.2,1.4,.9,(.70,.78,.84)),moonstone=(.5,1.2,.7,(.6,.62,.74)),mossstump=(.5,.8,.4),hibiscus=(.25,.5,.35),geode=(.4,.7,.4),slate=(.5,.9,.6,(.55,.58,.68)),cairn=(.5,.6,.4),lantern_fungus=(.3,.6,.4),cactus=(.45,.9,.7),deadtree=(.35,1.,.7),charred=(.35,1.,.7),sandrock_b=(.6,1.0,.6,(.62,.52,.55)),sandrock_c=(.6,1.6,1.,(.62,.52,.55)),bush=(.2,.4,.16),berrybush=(.2,.4,.16),
        rock_a=(.8,.7,.3,(.55,.54,.52)),rock_b=(.85,1.1,.5,(.55,.54,.52)),rock_c=(.85,1.9,1.,(.55,.54,.52)),menhir=(.7,2.2,.8,(.55,.56,.68)),menhir_far=(.7,2.2,.8,(.55,.56,.68)),moorgrass=(.2,.4,.16),oreknob=(.7,.6,.35),fern=(.35,.4,.2),reeds=(.3,.5,.45),flowerpatch=(.2,.3,.12),
        **{n:(.55,.9,.6) for n in ("house","house_b","house_c")},**{n:(.6,.55,.35) for n in ("wall","gatepost","forge","well","woodpile","cart","haybale","barrels","crates","workbench","chest","tent","totem","planter","flowerpot","campfire","bench","fence","signpost","lantern_post","pen","laundry")})
for n,mk in (TREES:=dict(mossoak=T.mossoak,oak=T.oak,oak_b=T.oak_b,oak_c=T.oak_c,birch=T.birch,giant=T.giant,pine=T.PINE,snowpine=I.snowpine,stormpine=T.STORMPINE,mushtree=T.mushtree,palm=T.palm,cactus=D.cactus,deadtree=D.snag("#6e5a48","#bca890"),charred=D.snag("#201a1c","#4c3c38",True),willow=N.willow,silverwillow=N.silverwillow,lantern_fungus=N.lantern_fungus)).items(): JOBS[n]=mk(False); JOBS[n+"_far"]=mk(True)
JOBS.update(glowcap=G.GLOWCAP,glowcap_far=G.GLOWCAP_FAR)
# trees carry their far version and a horizon version as mesh LODs, so distant tiles stay cheap
LOD={n:JOBS[n+"_far"] for n in ("mossoak","oak","oak_b","oak_c","birch","giant","pine","snowpine","stormpine","mushtree","palm","cactus","deadtree","charred","willow","silverwillow","lantern_fungus","glowcap")}
LOD.update(bush=T.bush_far,berrybush=T.berrybush_far)
LOD['oreknob']=lambda M,rng: R.oreknob(M,rng,True)
LOD['rock_c']=lambda M,rng: R.rock_c(M,rng,True)
LOD['rock_b']=lambda M,rng: R.rock_b(M,rng,True)
for k_ in ('flowerpatch','fern','reeds'): LOD[k_]=(lambda f: lambda M,rng: f(M,rng,True))(getattr(P,k_))
LOD['drytuft']=lambda M,rng: __import__('prop_lands').drytuft(M,rng,True)
LOD['rock_stack']=lambda M,rng: K.rock_stack(M,rng,True)
LOD['rock_a']=lambda M,rng: R.rock_a(M,rng,True)
HORIZON={n:TREES[n](2) for n in ("mossoak","willow","silverwillow","oak","oak_b","oak_c","birch","giant","pine","snowpine","stormpine","mushtree","palm")}
import prop_lands as L
for n in ("drybush","bones","charstump","slabs","toadstool","mossroot","lupine","moonstone","bogpod","mossstump","drytuft","heather","slate","fulgurite","rimebush","snowmound","cairn","scree","grasstuft","marram","hibiscus","fancoral","glowfrond","geode","sporepod"):
    JOBS[n]=getattr(L,n); JOBS[n+"_far"]=(lambda f: lambda M,rng: f(M,rng,True))(getattr(L,n))
def far_stones(cols,parts):
    def f(M,rng):
        for c,r,sq in parts: K.octa(M,V(*c),r,lambda p,d: K.ramp(cols,.45+.5*d[1]),rng,.18,squash=sq)
    return f
JOBS.update(sandrock_b_far=far_stones(["#8a4c2e","#bc7444","#dca266","#eebe84"],[((-.2,.5,0),.75,1.0),((-.1,1.9,0),1.3,.55),((1.05,.6,.45),.6,1.3)]),
    basalt_b_far=far_stones(["#0e0c12","#1c1a22","#3c3846","#8a828c"],[((-.35,.7,-.15),.7,1.5),((.4,.35,.2),.75,.9)]))
JOBS.update(sandrock_c_far=far_stones(["#8a4c2e","#bc7444","#dca266","#eebe84"],[((-.35,1.2,0),1.1,1.5),((0,4.4,.1),2.1,.6),((1.85,1.7,.55),.95,1.7)]),
    basalt_c_far=far_stones(["#0e0c12","#1c1a22","#3c3846","#8a828c"],[((-.7,1.8,-.3),1.3,1.7),((.7,1.0,.3),1.4,1.0)]),
    rock_c_far=far_stones(["#5a5a60","#86868a","#b4b0a8","#d0ccc0"],[((-.6,1.0,0),1.9,.9),((1.2,.7,.4),1.4,.8)]))
JOBS.update(rock_stack_far=far_stones(["#6a6258","#9a8c74","#c8b898","#e8dcc0"],[((0,.9,0),1.0,1.5),((.1,2.4,0),.8,.9),((.9,.4,.4),.55,.8)]),
    vine_b_far=far_stones(["#221e40","#3c3868","#5c5890","#7cb4b8"],[((0,1.2,0),.85,1.9),((.6,.4,.3),.6,.9)]),
    vine_c_far=far_stones(["#221e40","#3c3868","#5c5890","#7cb4b8"],[((0,2.4,0),1.5,2.0),((1.1,.8,.5),1.0,1.0)]))
import prop_lands as _PL
JOBS.update(menhir=_PL.menhir,menhir_far=lambda M,rng: _PL.menhir(M,rng,True),moorgrass=_PL.moorgrass)
import prop_frost as _PF
JOBS.update(drift=_PF.drift,snowpole=_PF.snowpole,icespire=_PF.icespire,icespire_far=lambda M,rng: _PF.icespire(M,rng,True))
LOD['drift']=lambda M,rng: _PF.drift(M,rng,True)
JOBS['pathroot']=_PL.pathroot
JOBS['footgrass']=_PL.footgrass
LOD['menhir']=lambda M,rng: _PL.menhir(M,rng,True); LOD['moorgrass']=lambda M,rng: _PL.moorgrass(M,rng,True)
JOBS.update(bush_far=T.bush_horizon,rock_b_far=lambda M,rng: R.rock_b(M,rng,True))
JOBS.update(vine_b=G.vine_pillar(False),vine_c=G.vine_pillar(True),great_crystal=I.GREAT,basalt_b=E.basalt_b,basalt_c=E.basalt_c,ember_vent=E.ember_vent,ember_crystal=E.EMBER_CRYSTAL,lilypads=N.lilypads,sandrock_b=D.sand_b,sandrock_c=D.sand_c,bush=T.bush,rock_a=R.rock_a,rock_b=R.rock_b,rock_c=R.rock_c,oreknob=R.oreknob,reeds=P.reeds,fern=P.fern,grass=P.grass,flowerpatch=P.flowerpatch,
 berrybush=T.berrybush,coral=K.coral,shells=K.shells,driftwood=K.driftwood,rock_stack=K.rock_stack,crystal=I.CRYSTAL,ice_crystal=I.ICE,
 altar=Q.altar(""),**{"altar_"+n:Q.altar(n) for n in Q.THEMES},**{n:getattr(H,n) for n in ("house","house_b","house_c","wall","gatepost")},
 **{n:getattr(F,n) for n in ("campfire","workbench","forge","totem","tent","chest","pen","planter","barrels","crates","fence","signpost","lantern_post","flowerpot","well","laundry","haybale","cart","woodpile","bench")},stone_rough=Q.stone_rough,stone_carved=Q.stone_carved,stone_runed=Q.stone_runed,stone_firstborn=Q.stone_firstborn,orb=orb,pickup=pickup,tool_axe=Q.tool("axe"),tool_pick=Q.tool("pick"),tool_hammer=Q.tool("hammer"),glider=glider)
import prop_town as _PT; JOBS.update({n:getattr(_PT,n) for n in _PT.NAMES})
AO.update({n:(.55,.9,.6) if n in _PT.BIG else (.6,.55,.35) for n in _PT.NAMES})
import prop_caves as _PC; JOBS.update({n:getattr(_PC,n) for n in _PC.NAMES}); AO.update({n:(.5,.5,0. if n=='root_curtain' else .3) for n in _PC.NAMES})
AO.update({n:(.55,.9,.6) for n in _PC.MOUTHS})
import prop_lake as _PK, prop_quay as _PQ, prop_salt as _PSA, prop_ring as _PRI, prop_moor as _PMO, prop_gale as _PGA, prop_cindertown as _PCI, prop_hold as _PHO, prop_room as _PRO, prop_inside as _PIN, prop_trade as _PTR
for _m in (_PK,_PQ,_PSA,_PRI,_PMO,_PGA,_PCI,_PHO,_PRO,_PIN,_PTR): JOBS.update({n:getattr(_m,n) for n in _m.NAMES}); AO.update({n:(.55,.9,0.) if n in _m.STAND else (.55,.55,0.) for n in _m.NAMES})
def run(j): return static(j,JOBS[j])
if __name__=="__main__":
    a=sys.argv[1:]; js=[j for j in JOBS if not a or j in a]
    with ProcessPoolExecutor(3) as ex: print(*[f"{n}:{t}" for n,t in ex.map(run,js)])
