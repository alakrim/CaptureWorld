# stiltmoor.py [plan.png] : the brewers' town on stilts in the fen, into data/towns.json (re-runnable). The ways are set
# by hand, the huts turn to them at odd angles wherever there is room.
import math,random,sys
from townkit import *
kinds('kinds_moor.json')
K.update({"willow":{"foot":[.8,.8],"solids":[[0,0,.6]]},"lantern_fungus":{"foot":[.7,.7],"solids":[[0,0,.45]]},"reeds":{"foot":[.5,.5],"solids":[]}})
K["moor_ramp"]["deck"]=False
CX,CZ,DECK=-880,220,1.0
rng=random.Random(5)
WAYS={"high":[(36,21),(29,16.5),(22,16.5),(16,11),(9,10),(3,4),(-4,3.5),(-10,-2.5),(-17,-3),(-23,-10),(-30,-11.5),(-35,-18),(-41,-21)],
 "brew":[(3,4),(6,-2),(3.5,-7),(5,-11)],
 "north":[(-10,-2.5),(-13,-10),(-9,-16),(-13,-24),(-9,-30)],
 "south":[(-4,3.5),(-7,11),(-2,17.5),(-6,25),(0,31)],
 "west":[(-17,-3),(-22,4),(-29,4),(-34,11)],
 "east":[(16,11),(20,3.5),(27,2),(29,-6),(35,-10)],
 "se":[(9,10),(13,18),(19,22.5),(20,30)]}
P=[]; H=[]; taken=[]
def put(n,x,z,yaw,box=None,sc=None):
    q=[n,round(x,2),round(z,2),round(yaw,1)]
    if sc: q.append(round(sc,2))
    P.append(q)
    f=box if box is not None else K.get(n,{}).get('foot')
    if f: taken.append(corners(x,z,yaw,*f))
    return q
def rnd(x,z): P.append(["moor_round",x,z,rng.randrange(360)])
# the boards: walks laid along every way, round places where ways meet and end
for name,pts in WAYS.items():
    for a,b in zip(pts[:-1],pts[1:]):
        l=math.dist(a,b); n=max(1,math.ceil((l-.4)/3.9)); d=((b[0]-a[0])/l,(b[1]-a[1])/l)
        for i in range(n):
            s=l/2 if n==1 else 2+(l-4)*i/(n-1)
            P.append(["moor_walk",round(a[0]+d[0]*s,2),round(a[1]+d[1]*s,2),round(math.degrees(math.atan2(-d[1],d[0])),1)])
for x,z in ((3,4),(-10,-2.5),(-17,-3),(16,11),(9,10),(-4,3.5)): rnd(x,z)
# the brew yard: round places before the brewhouse
BREW=put("moor_brew",5,-19.5,180); H.append(BREW)
YARD=[(5,-11.5),(0,-12),(10.2,-12.5),(-3.6,-14.5),(14.6,-15.5)]
for x,z in YARD: rnd(x,z)
put("moor_kettle",-.6,-13.2,face(-.6,-13.2,3,-10)); put("moor_stall",11,-13.6,face(11,-13.6,6,-10)); put("moor_rack",-4.6,-15.6,face(-4.6,-15.6,0,-11))
put("moor_rack",15.6,-16.4,face(15.6,-16.4,9,-11))
# round places at the far ends of ways, each with its use
ENDS={"deke":(-34.5,12.6),"sorrel":(-6.5,26.5),"nib":(28.5,-7.5),"lamp":(-12,-25.5)}
for x,z in ENDS.values(): rnd(x,z)
put("moor_eels",-36.2,13.8,face(-36.2,13.8,-30,8)); put("moor_rack",-8.6,28,face(-8.6,28,-5,23))
def room(c,gap=.1):
    return all(apart(c,o,gap) for o in taken)
def off_ways(c,keep=.55):
    return all(way_d(px,pz,pts)>keep for px,pz in outline(c) for pts in WAYS.values()) and all(math.dist((px,pz),y)>2.4 for px,pz in outline(c) for y in YARD)
def hut(n,pts,s,side,jit=None):
    (x,z),(dx,dz)=along(pts,s); nx,nz=-dz*side,dx*side; fx,fz=K[n]["foot"]; off=1.1+fz-.4
    hx,hz=x+nx*off,z+nz*off; yaw=face(hx,hz,x,z)+(rng.uniform(-11,11) if jit is None else jit); c=corners(hx,hz,yaw,fx,fz)
    if not (room(c,.15) and off_ways(c) and math.hypot(hx,hz)<44): return None
    door=local(hx,hz,yaw,*K[n]["door"])
    if min(way_d(*door,q) for q in WAYS.values())>1.75: return None
    q=put(n,hx,hz,yaw); H.append(q); return q
def near_end(name,n,back=0.0):
    pts=WAYS[name]; L=length(pts)
    for s in [L-i*.7-back for i in range(14)]:
        for side in (1,-1):
            if hut(n,pts,s,side): return True
    return False
# the huts in dead trees stand at the edges
for name in ("north","west","se","east"): near_end(name,"moor_house_c")
spots_=[(name,pts,s*1.0,side) for name,pts in WAYS.items() for s in range(2,int(length(pts)),2) for side in (1,-1)]
rng.shuffle(spots_)
for name,pts,s,side in spots_:
    if len(H)>=17: break
    if any(math.dist(along(pts,s)[0],(q[1],q[2]))<6.8 for q in H): continue
    hut(rng.choice(("moor_house_a","moor_house_a","moor_house_b")),pts,s,side)
for name,pts,s,side in spots_:      # what is still short is filled in closer
    if len(H)>=16: break
    hut("moor_house_a",pts,s,side)
# ramps back to land at the ends of five ways
RAMPS=[]
def ramp(pts):
    (x,z),d=along(pts,length(pts)); q=(x+d[0]*1.4,z+d[1]*1.4)
    put("moor_ramp",q[0],q[1],face(q[0],q[1],q[0]+d[0]*5,q[1]+d[1]*5),box=(.95,1.5)); RAMPS.append((x,z,d))
for n in ("high","south","east","north","se"): ramp(WAYS[n])
# the shore: land under every ramp, the road's end with the gate
x,z,d=RAMPS[0]
pads=[[0,1,38,-1.0,47]]
shore=[(q[0]+q[2][0]*6.5,q[1]+q[2][1]*6.5) for q in RAMPS]
W0=WAYS["high"][-1]; G=(36,21)
# the road comes in from the east on land: the high way starts there
gdir=((G[0]-29)/math.dist(G,(29,16.5)),(G[1]-16.5)/math.dist(G,(29,16.5)))
RAMPS[:]=RAMPS
del P[[i for i,q in enumerate(P) if q[0]=="moor_ramp"][0]]; del RAMPS[0]; shore=shore[1:]
x,z,d=(G[0],G[1],gdir); q=(x+d[0]*1.4,z+d[1]*1.4); put("moor_ramp",q[0],q[1],face(q[0],q[1],q[0]+d[0]*5,q[1]+d[1]*5),box=(.95,1.5))
(wx,wz),wd=along(WAYS["high"],length(WAYS["high"])); q=(wx+wd[0]*1.4,wz+wd[1]*1.4); put("moor_ramp",q[0],q[1],face(q[0],q[1],q[0]+wd[0]*5,q[1]+wd[1]*5),box=(.95,1.5))
gate=(G[0]+gdir[0]*4.6,G[1]+gdir[1]*4.6); land=(G[0]+gdir[0]*7.5,G[1]+gdir[1]*7.5)
shore.append((wx+wd[0]*7,wz+wd[1]*7))
for sx,sz in shore: pads.append([round(sx,1),round(sz,1),6,.55,11,1])
pads.append([round(land[0],1),round(land[1],1),8.5,.6,14,1])
put("moor_gate",gate[0],gate[1],face(gate[0],gate[1],0,0) if False else face(gate[0],gate[1],gate[0]-gdir[0]*5,gate[1]-gdir[1]*5),box=(2.3,.4))
def beside(r,side): return (G[0]+gdir[0]*r-gdir[1]*side,G[1]+gdir[1]*r+gdir[0]*side)
bx,bz=beside(8,3.8); put("board",bx,bz,face(bx,bz,*beside(8,0)),box=(1.3,.5))
x,z=beside(11,-3.2); put("signpost",x,z,face(x,z,0,0),box=(.4,.4))
# punts in the black water, willows and lantern fungus between the huts
def water(x,z): return all(math.dist((x,z),(p[0],p[1]))>p[2]+1.5 for p in pads if len(p)>5)
for x,z,y in ((-27,9,35),(-24,-16,-60),(12,26,80),(33,9,10),(-19,20,100),(19,-24,20),(-32,-3,-20)):
    c=corners(x,z,y,2.3,.6)
    if room(c,.2) and off_ways(c,1.5) and water(x,z): put("moor_punt",x,z,y,box=(2.3,.6))
def stand_(n,count,r0,r1,keep,sc):
    got=0
    for _ in range(4000):
        if got>=count: break
        a=rng.random()*math.tau; r=rng.uniform(r0,r1); x,z=r*math.cos(a),r*math.sin(a); c=corners(x,z,0,keep,keep)
        if room(c,.2) and off_ways(c,2.0): put(n,x,z,rng.randrange(360),box=(keep,keep),sc=rng.uniform(*sc)); got+=1
stand_("willow",9,16,45,2.0,(.6,1.0)); stand_("lantern_fungus",12,4,40,1.2,(.7,1.2)); stand_("reeds",26,8,42,.6,(.9,1.5))
# lamps every few steps and rails where a fall would be nasty, with plenty of gaps
lamps=[]
def free_edge(x,z): return all(not inside(corners(q[1],q[2],q[3],*[v+.25 for v in K[q[0]]["foot"]]),x,z) for q in P if q[0] in ("moor_house_a","moor_house_b","moor_house_c","moor_brew","moor_round"))
for name,pts in WAYS.items():
    L=length(pts); s=3.0; side=1
    while s<L:
        for sd in (side,-side):
            (x,z),(dx,dz)=along(pts,s); lx,lz=x-dz*sd*.95,z+dx*sd*.95
            if free_edge(lx,lz) and all(way_d(lx,lz,q)>.8 for q in WAYS.values()) and all(math.dist((lx,lz),q)>6 for q in lamps):
                put("moor_lamp",lx,lz,face(lx,lz,x,z),box=(.2,.2)); lamps.append((lx,lz)); break
        s+=8.5; side=-side
rails=[]
for name,pts in WAYS.items():
    L=length(pts); s=2.0; k=0
    while s<L-2:
        for sd in (1,-1):
            (x,z),(dx,dz)=along(pts,s); lx,lz=x-dz*sd*1.0,z+dx*sd*1.0
            if (k+(sd>0))%3!=0 and free_edge(lx,lz) and all(way_d(lx,lz,q)>.9 for q in WAYS.values()) and all(math.dist((lx,lz),q)>1.3 for q in lamps) and all(math.dist((lx,lz),q)>2.1 for q in rails):
                put("moor_rail",lx,lz,round(math.degrees(math.atan2(-dz,dx)),1),box=(1.0,.1)); rails.append((lx,lz))
        s+=2.3; k+=1
# ---- people
def S(x,z,tx,tz,mode=""): return [round(x,2),round(z,2),face(x,z,tx,tz),mode]
F={}; used=[BREW]
def folk(who,day,eve,home=None,late=False):
    if home is None:
        home=min((q for q in H if q not in used),key=lambda q:math.dist(local(q[1],q[2],q[3],*K[q[0]]["door"]),(day[0],day[1])))
    used.append(home); F[who]={"day":day,"eve":eve,"house":door_of(P,home)}
    if late: F[who]["late"]=True
folk("quill",S(2.6,-12.6,-.6,-13.2,"tend"),S(7,-11.8,5,-19,"talk"),BREW)
folk("deke",S(-33.6,11.6,-36,14,"tend"),S(-33,13.6,-20,4,"gaze"))
folk("sorrel",S(-5.8,25.4,-8.6,28,"tend"),S(-7,26.8,0,31,""),late=True)
folk("gummer",S(*beside(5.6,1.6),*beside(9,3),""),S(3.6,5.4,-4,3,"talk"))
folk("ilsabet",S(-11.6,-24.6,-12,-30,"gaze"),S(-16.4,-3.6,-23,-10,"tend"),late=True)
folk("nib",S(28.2,-7.8,35,-10,"gaze"),S(15.4,11.6,9,10,""))
spots=[S(-.2,-10.6,5,-12,"talk"),S(1.2,-11.4,-.2,-10.6,"talk"),S(9.6,-11.4,11,-13.6,""),S(6,-10.2,5,-19,"gaze"),S(3.6,3.0,3,-8,""),S(16.6,10.2,22,16,"talk"),S(15.2,11.8,16.6,10.2,"talk"),
 S(-10.6,-1.6,-17,-3,""),S(-16.8,-2.2,-22,4,"gaze"),S(-33.8,12.9,-36,14,"talk"),S(27.6,-6.6,35,-10,"gaze"),S(-6,27.6,0,33,"gaze"),S(-3.2,-14,-4.6,-15.6,"tend"),S(14,-15,15.6,-16.4,"tend"),S(8.6,10.4,3,4,"")]
streets=[{"w":2.2,"p":[list(p) for p in pts]} for pts in WAYS.values()]
streets[0]["p"]=[[round(v,1) for v in beside(14,0)],[round(v,1) for v in beside(7,0)]]+streets[0]["p"]
streets.append({"w":2.2,"p":[[5,-11],[0,-12],[-3.6,-14.5]]}); streets.append({"w":2.2,"p":[[5,-11],[10.2,-12.5],[14.6,-15.5]]})
for n,(x,z) in ENDS.items():
    name={"deke":"west","sorrel":"south","nib":"east","lamp":"north"}[n]
    a=min(WAYS[name],key=lambda p:math.dist(p,(x,z))); streets.append({"w":2.2,"p":[list(a),[x,z]]})
t={"id":"stiltmoor","name":"Stiltmoor","kind":"town","x":CX,"z":CZ,"r":50,"land":"gloomfen","deck":DECK,"flat":0,"home":[round(v,1) for v in beside(9,0)],
 "pads":pads,"streets":streets,"squares":[[5,-11.5,3],[0,-12,2.6],[10.2,-12.5,2.6]],"parts":P,"folk":F,"strangers":9,"trades":["forager","","trader","","cook","","","walker",""],"spots":spots}
write(t)
from collections import Counter
print(len(P),'parts',len(H),'huts',Counter(q[0] for q in P))
print('road ends',[round(CX+beside(14,0)[0]),round(CZ+beside(14,0)[1])],[round(CX+wx+wd[0]*7),round(CZ+wz+wd[1]*7)])
if len(sys.argv)>1: plan(sys.argv[1],t,55,11)
