# saltwell.py [plan.png] : the walled oasis city of the dunes into data/towns.json (re-runnable). Lanes, squares and the
# things that matter are set by hand; the house blocks fill the sides of the lanes, wall to wall, fronts to the lane.
import json,math,sys,pathlib,random
ROOT=pathlib.Path(__file__).resolve().parents[2]; p=ROOT/'data/towns.json'; d=json.loads(p.read_text()); K=d['kinds']
Q={"salt_house_a":{"foot":[2.9,2.5],"solids":[[-0.6,0,2.35],[0.6,0,2.35]],"door":[-0.85,-2.9]},
"salt_house_b":{"foot":[3.9,2.6],"solids":[[-0.6,0,2.5],[0.6,0,2.5],[3.45,-1.6,0.5],[3.45,-0.7,0.5],[3.45,0.2,0.5],[3.45,1.2,0.5]],"door":[0.9,-3.1]},
"salt_house_c":{"foot":[2.8,3.3],"solids":[[0,0,2.7],[-0.45,-2.65,0.75],[0.45,-2.65,0.75]],"door":[0,-3.9]},
"salt_house_d":{"foot":[2.6,2.55],"solids":[[-0.5,0.35,1.85],[0.5,0.35,1.85],[-1.8,-2.05,0.5],[-0.95,-2.05,0.5],[-0.25,-2.05,0.5]],"door":[1.15,-2.2]},
"salt_wind":{"foot":[3.2,2.1],"solids":[[-0.6,0,1.85],[1.6,0.3,1.6]],"door":[-0.6,-2.4]},
"salt_hall":{"foot":[5.9,6.6],"solids":[[0,0.4,5.65],[0,-5.3,0.9],[-1.3,-5.3,0.9],[1.3,-5.3,0.9],[-2.35,-5.65,0.6],[2.35,-5.65,0.6],[-3.4,-6.0,0.5],[3.4,-6.0,0.5]],"door":[0,-7.3]},
"salt_well":{"foot":[3.3,3.3],"solids":[[0,0,1.8],[-2.05,0,0.45],[2.05,0,0.45]]},
"salt_wall":{"foot":[2,0.66],"solids":[[-1.5,0,0.6],[-0.5,0,0.6],[0.5,0,0.6],[1.5,0,0.6]]},
"salt_gate":{"foot":[4.4,1.5],"solids":[[-3.1,0,1.35],[3.1,0,1.35],[-1.75,0.9,0.2],[-1.65,1.6,0.2],[1.75,0.9,0.2],[1.65,1.6,0.2]]},
"salt_sail":{"foot":[3.3,2.3],"solids":[[-3.15,-2.12,0.18],[3.15,-2.12,0.18],[-3.15,2.12,0.18],[3.15,2.12,0.18]]},
"salt_stall":{"foot":[2,1.35],"solids":[[-0.9,-0.45,0.45],[0,-0.45,0.45],[0.9,-0.45,0.45],[0.9,0.55,0.35],[-1.65,0.35,0.35],[1.75,0.3,0.3]]},
"salt_lamp":{"foot":[0.3,0.3],"solids":[[0,0,0.25]]},
"salt_jars":{"foot":[1.6,0.75],"solids":[[-0.7,0.2,0.75],[0.65,0.1,0.6]]},
"salt_pans":{"foot":[3.3,2.6],"solids":[[1.4,1.55,0.65],[2.75,-1.2,0.6]]},
"salt_bench":{"foot":[2,1.2],"solids":[[-0.8,0.4,0.65],[0.1,0.4,0.65],[1.0,0.4,0.6],[-1.2,-0.6,0.5],[1.75,0.45,0.35]]}}
for k,q in Q.items():
    if 'door' in q: q['paved']=True
K.update(Q)
CX,CZ,R,WALL=1075,110,72,63.0
GATE_ROAD=(-.675,.738); GATE_SALT=(.952,.306)      # which way out of the city the two gates look
def face(x,z,tx,tz): return round(math.degrees(math.atan2(-(tx-x),-(tz-z))),1)      # the yaw that turns a front (-Z) to a point
def on(dirn,r): n=math.hypot(*dirn); return (dirn[0]/n*r,dirn[1]/n*r)
GR=on(GATE_ROAD,WALL); GS=on(GATE_SALT,WALL)
SQ=(0,-4,13); BACK=(-27,-33,8)
# lanes: the two gate ways, the market lane, and the narrow ones between the blocks
LANES=[
 ("road",   5.0,[on(GATE_ROAD,R+14),GR,(-36,37),(-32,26),(-22,20),(-19,9),(-9,3)]),
 ("market", 6.4,[(10,0),(20,4),(30,5),(40,11),(50,13),GS,on(GATE_SALT,R+8)]),
 ("north",  3.6,[(-8,-13),(-12,-22),(-20,-26),(-27,-33)]),
 ("west",   3.4,[(-27,-33),(-39,-28),(-44,-16),(-40,-4),(-45,8),(-41,20),(-32,26)]),
 ("ne",     3.6,[(9,-13),(17,-24),(27,-28),(31,-37),(35,-40)]),
 ("east",   3.4,[(30,5),(31,-8),(40,-14),(47,-10),(55,-15)]),
 ("south",  3.6,[(0,9),(-4,20),(2,29),(-1,40),(5,49),(4,52)]),
 ("se",     3.4,[(2,29),(13,31),(20,40),(31,39),(39,44)]),
 ("sw",     3.4,[(-32,26),(-22,36),(-12,36),(-1,40)]),
 ("back",   3.4,[(-27,-33),(-20,-44),(-8,-48),(4,-46),(14,-50),(24,-52)])]
def seg_d(px,pz,a,b):
    ex,ez=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((px-a[0])*ex+(pz-a[1])*ez)/max(ex*ex+ez*ez,1e-9))); return math.hypot(px-a[0]-t*ex,pz-a[1]-t*ez)
def axes(yaw):
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); return (c,-s),(s,c)      # the model's x and z in the town
def corners(x,z,yaw,fx,fz):
    u,v=axes(yaw); return [(x+u[0]*a*fx+v[0]*b*fz, z+u[1]*a*fx+v[1]*b*fz) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
def apart(a,b,gap):
    """two rectangles keep at least gap between them (negative: may sink into each other that far)"""
    for poly in (a,b):
        for i in range(4):
            ex,ez=poly[(i+1)%4][0]-poly[i][0],poly[(i+1)%4][1]-poly[i][1]; n=math.hypot(ex,ez); nx,nz=-ez/n,ex/n
            pa=[q[0]*nx+q[1]*nz for q in a]; pb=[q[0]*nx+q[1]*nz for q in b]
            if max(min(pa)-max(pb),min(pb)-max(pa))>=gap: return True
    return False
def outline(c,step=.5):
    for i in range(4):
        a,b=c[i],c[(i+1)%4]; k=int(math.hypot(b[0]-a[0],b[1]-a[1])/step)+1
        for j in range(k): yield (a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k)
    yield (sum(q[0] for q in c)/4,sum(q[1] for q in c)/4)
def inside(c,px,pz):
    s=[(c[(i+1)%4][0]-c[i][0])*(pz-c[i][1])-(c[(i+1)%4][1]-c[i][1])*(px-c[i][0]) for i in range(4)]
    return all(v>=0 for v in s) or all(v<=0 for v in s)
P=[]; H=[]; boxes=[]      # parts, houses, and everything that takes room
def put(n,x,z,yaw,house=False,box=None):
    q=[n,round(x,2),round(z,2),yaw]; P.append(q)
    if house: H.append(q)
    if box is None:
        f=K.get(n,{}).get('foot')
        if f: boxes.append(corners(x,z,yaw,*f))
    elif box: boxes.append(corners(x,z,yaw,*box))
    return q
def clear(c,lane_gap=0.0,wall_gap=1.6,squares=True,own=None):
    for o in boxes:
        if not apart(c,o,-.15): return False
    for px,pz in outline(c):
        if math.hypot(px,pz)>WALL-wall_gap: return False
        for name,w,pts in LANES:
            if any(seg_d(px,pz,a,b)<w/2+lane_gap for a,b in zip(pts[:-1],pts[1:])): return False
        if squares:
            for sx,sz,r in (SQ,BACK):
                if math.hypot(px-sx,pz-sz)<r: return False
    for name,w,pts in LANES:      # no lane runs through a house
        for a,b in zip(pts[:-1],pts[1:]):
            for j in range(9):
                if inside(c,a[0]+(b[0]-a[0])*j/8,a[1]+(b[1]-a[1])*j/8): return False
    return True
# ---- the wall, its two gates and the towers in it
for g in (GR,GS): put("salt_gate",g[0],g[1],face(g[0],g[1],g[0]*2,g[1]*2))
def ang(v): return math.atan2(v[1],v[0])%math.tau
gaps=sorted([ang(GR),ang(GS)]); half=(4.4+2.0)/WALL
towers=[math.radians(a) for a in (5+270,200,345,60,160)]
arcs=[(gaps[0]+4.3/WALL,gaps[1]-4.3/WALL),(gaps[1]+4.3/WALL,gaps[0]+math.tau-4.3/WALL)]
for a0,a1 in arcs:
    length=(a1-a0)*WALL; n=math.ceil(length/3.92)
    for i in range(n):
        a=a0+(a1-a0)*(i+.5)/n; x,z=WALL*math.cos(a),WALL*math.sin(a); put("salt_wall",x,z,face(x,z,x*2,z*2),box=False)
# ---- the square: the deep well, the domed hall north of it
put("salt_well",SQ[0],SQ[1],0)
put("salt_hall",0,-25.0,180,True)
# ---- wind towers, seen from either gate, and each at the end of a way
for x,z,tx,tz in ((40.5,-44.5,31,-37),(5,58.5,5,49),(-38,-42,-27,-33)):
    put("salt_wind",x,z,face(x,z,tx,tz),True)
# ---- the market lane under its sails, stalls along it
def along(pts,s):
    for a,b in zip(pts[:-1],pts[1:]):
        l=math.dist(a,b)
        if s<=l: t=s/l; return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),((b[0]-a[0])/l,(b[1]-a[1])/l)
        s-=l
    return pts[-1],((1,0))
mk=LANES[1][2]
for s in (8.0,15.5,23.0,31.0,39.0):
    (x,z),(dx,dz)=along(mk,s); put("salt_sail",x,z,face(x,z,x+dx,z+dz),box=False)
STALLS=[]
for s,side in ((10.5,1),(14,-1),(22,1),(27,-1),(36,1),(41,-1)):
    (x,z),(dx,dz)=along(mk,s); nx,nz=-dz*side,dx*side; x+=nx*4.7; z+=nz*4.7
    put("salt_stall",x,z,face(x,z,x-nx,z-nz)); STALLS.append((x,z,nx,nz))
# ---- what stands at the end of the lanes and in the squares
def thing(n,x,z,tx=None,tz=None,yaw=0,**kw): return put(n,x,z,face(x,z,tx,tz) if tx is not None else yaw,**kw)
thing("salt_jars",57.5,-17,47,-10)      # east lane
thing("salt_bench",41.5,45.5,31,39)     # south-east lane
thing("salt_jars",27.5,-53,14,-50)      # behind the hall
for x,z in ((-31.5,-38),(-22,-38.5),(-32.5,-29)): thing("salt_bench",x,z,BACK[0],BACK[1])
thing("salt_jars",-21.6,-29.5,BACK[0],BACK[1])
thing("salt_bench",-11.5,4.5,SQ[0],SQ[1]); thing("salt_bench",11,-12,SQ[0],SQ[1]); thing("salt_jars",4,9.5,SQ[0],SQ[1])
# the salt side: pans and jars outside the gate
def out(dirn,r,side): n=math.hypot(*dirn); u=(dirn[0]/n,dirn[1]/n); return (u[0]*r-u[1]*side,u[1]*r+u[0]*side)
for r,side in ((73,-9),(73,9),(81,-10),(81,10),(73,18),(88,3)):
    x,z=out(GATE_SALT,r,side); thing("salt_pans",x,z,x-GATE_SALT[0],z-GATE_SALT[1])
for r,side in ((68.5,-7),(68.5,8),(78,1.0 and 17)):
    x,z=out(GATE_SALT,r,side); thing("salt_jars",x,z,0,0)
x,z=out(GATE_SALT,69,-13); thing("cart",x,z,yaw=30,box=(1.2,1.2))
x,z=out(GATE_SALT,75,-18); thing("crates",x,z,yaw=70,box=(.7,.7))
# the road gate: the board, the signpost, the mule and its cart
gu=GATE_ROAD; gx,gz=GR
def gate(r,side): return out(GATE_ROAD,r,side)
x,z=gate(55,5.6); board=thing("board",x,z,x+gu[1],z-gu[0],box=(1.3,.5))
x,z=gate(70,-5); thing("signpost",x,z,0,0,box=(.4,.4))
x,z=gate(56,-6.5); thing("cart",x,z,yaw=-40,box=(1.2,1.2))
x,z=gate(52,-7.5); thing("barrels",x,z,box=(.6,.6))
x,z=gate(70,7); thing("salt_jars",x,z,0,0)
# the cook's fire, on the west of the square
thing("campfire",-9.5,-10.5,box=(1.0,1.0)); thing("salt_stall",-13.8,-11,SQ[0],SQ[1])
# the dyer's pots and Zeb's awning
thing("crates",-9,10.5,yaw=20,box=(.7,.7)); thing("barrels",9.5,9.0,box=(.6,.6))
# ---- people
def doors():
    out_=[]
    for q in P:
        if 'door' in K.get(q[0],{}):
            u,v=axes(q[3]); dd=K[q[0]]['door']; out_.append((q[1]+u[0]*dd[0]+v[0]*dd[1],q[2]+u[1]*dd[0]+v[1]*dd[1]))
    return out_
def stand(x,z,tx,tz,mode=""): return [round(x,2),round(z,2),face(x,z,tx,tz),mode]
def behind(i,k=1.0): x,z,nx,nz=STALLS[i]; return (x+nx*k*.95,z+nz*k*.95)
def front(i,k=2.2,sid=0.0): x,z,nx,nz=STALLS[i]; return (x-nx*k-nz*sid,z-nz*k+nx*sid)
def S(x,z,tx,tz,mode=""): return stand(x,z,tx,tz,mode)
F={}
def folk(who,day,eve,late=False):
    F[who]={"day":day,"eve":eve,"house":0}
    if late: F[who]["late"]=True
b=behind(2); folk("dunya",S(b[0],b[1],*front(2),"tend"),S(5.0,1.0,SQ[0],SQ[1]))
rx,rz=gate(54,3.6); folk("rusk",S(rx,rz,*gate(54,0),""),S(*gate(51,3.0),*gate(40,0),"gaze"),True)
folk("pim",S(-6.0,-17.0,SQ[0],SQ[1],"talk"),S(-7.6,-12.6,-9.5,-10.5,"talk"),True)
folk("farida",S(-9.4,-8.4,-9.5,-10.5,"tend"),S(-11.0,-9.2,-9.5,-10.5,"tend"),True)
folk("yusuf",S(-25.0,-29.5,BACK[0],BACK[1],""),S(-24.0,-31.0,BACK[0],BACK[1],"gaze"))
folk("niko",S(3.6,-1.0,SQ[0],SQ[1],""),S(-3.4,-.8,SQ[0],SQ[1],""))
z_=front(4,1.9); folk("zeb",S(z_[0],z_[1],*behind(4),"tend"),S(-29.0,-30.5,BACK[0],BACK[1],"talk"))
hx,hz=gate(53,-5.6); folk("haro",S(hx,hz,*gate(56,-6.5),""),S(*gate(50,-3.6),*gate(56,0),""))
spots=[S(-4.5,4.5,SQ[0],SQ[1],"talk"),S(-5.8,5.6,-4.5,4.5,"talk"),S(5.5,-9,SQ[0],SQ[1],"gaze"),S(7.5,4,SQ[0],SQ[1],""),S(-12,0,SQ[0],SQ[1],""),
 S(*front(0),*behind(0),""),S(*front(1),*behind(1),"talk"),S(*front(1,2.4,1.2),*front(1),"talk"),S(*front(3),*behind(3),""),S(*front(5),*behind(5),"gaze"),S(*behind(5),*front(5),"tend"),S(*behind(0),*front(0),"tend"),
 S(-28,-36,BACK[0],BACK[1],""),S(-31,-33,-27,-33,"talk"),S(*gate(50,1.4),*gate(60,0),""),S(*gate(72,3),*gate(90,0),"gaze"),
 S(*out(GATE_SALT,74,1),*out(GATE_SALT,80,8),"tend"),S(*out(GATE_SALT,80,1),*out(GATE_SALT,90,0),"gaze"),S(*out(GATE_SALT,69,3),*GS,""),
 S(-3,20,0,9,""),S(1,29,2,40,"talk"),S(16,32,13,31,""),S(-42,-6,-40,8,""),S(30,-30,27,-28,""),S(-8,-47,0,-40,"gaze"),S(38,-13,47,-10,""),S(0,-15.5,0,-25,"gaze")]
for q in [v for f in F.values() for v in (f["day"],f["eve"])]+spots: boxes.append(corners(q[0],q[1],0,.6,.6))
# ---- houses fill the lanes: walk along both sides and set one down wherever it goes, wall to wall
rng=random.Random(7)
MIX=["salt_house_a","salt_house_c","salt_house_b","salt_house_d"]
order={"road":0,"market":1,"north":2,"south":3,"ne":4,"west":5,"back":6,"se":7,"sw":8,"east":9}
walk=[]
for name,w,pts in LANES:
    L=sum(math.dist(a,b) for a,b in zip(pts[:-1],pts[1:]))
    for side in (1,-1):
        s=3.0
        while s<L:
            walk.append((order[name],name,w,pts,side,s)); s+=.5
last={}
def fill(limit,rounds):
    global rng
    taken={}
    for turn in range(rounds):
        for name in sorted(order,key=order.get):
            for side in (1,-1):
                if len(H)>=limit: return
                key=(name,side)
                for _,nm,w,pts,sd,s in walk:
                    if nm!=name or sd!=side or s<taken.get(key,0): continue
                    (x,z),(dx,dz)=along(pts,s); nx,nz=-dz*side,dx*side
                    kinds=MIX[:3]; rng.shuffle(kinds); kinds.sort(key=lambda k:k==last.get(key)); kinds.insert(0 if rng.random()<.2 else 3,MIX[3])
                    done=False
                    for n,more in [(n,m) for n in kinds[:3] for m in (0,.9,1.8)]+[(kinds[3],0),(kinds[3],.9)]:
                        fx,fz=K[n]["foot"]; off=w/2+max(fz,-K[n]["door"][1]-1.0)+.2+more
                        hx,hz=x+nx*off,z+nz*off; yaw=face(hx,hz,x,z); c=corners(hx,hz,yaw,fx,fz)
                        if not clear(c): continue
                        u,v=axes(yaw); door=(hx+u[0]*K[n]["door"][0]+v[0]*K[n]["door"][1],hz+u[1]*K[n]["door"][0]+v[1]*K[n]["door"][1])
                        if any(inside(o,*door) for o in boxes): continue
                        put(n,hx,hz,yaw,True); last[key]=n; taken[key]=s+fx; done=True; break
                    if done: break
fill(33,12)
# ---- towers of the wall: tall houses with their backs to it, where there is room
for a in towers:
    for r in (WALL-3.4,):
        x,z=r*math.cos(a),r*math.sin(a); yaw=face(x,z,0,0); c=corners(x,z,yaw,2.6,2.55)
        if len(H)<40 and clear(c,wall_gap=-.2): put("salt_house_d",x,z,yaw,True)
# ---- lamps along the lanes
lamps=[]
for name,w,pts in LANES:
    L=sum(math.dist(a,b) for a,b in zip(pts[:-1],pts[1:])); s=6.0; side=1
    while s<L-2:
        for sd in (side,-side):
            (x,z),(dx,dz)=along(pts,s); nx,nz=-dz*sd,dx*sd; lx,lz=x+nx*(w/2-.15),z+nz*(w/2-.15)
            c=corners(lx,lz,0,.3,.3)
            if all(apart(c,o,.1) for o in boxes) and math.hypot(lx,lz)<WALL-2 and all(math.dist((lx,lz),q)>9 for q in lamps):
                put("salt_lamp",lx,lz,face(lx,lz,x,z),box=(.3,.3)); lamps.append((lx,lz)); break
        s+=13.0; side=-side
for x,z in ((-6.5,-14),(9,-16.5),(12.5,5),(-13,-1)):
    if all(apart(corners(x,z,0,.3,.3),o,.1) for o in boxes): thing("salt_lamp",x,z,SQ[0],SQ[1])
# garden walls wherever no house stands, so that every lane stays narrow
G=.7
for name,w,pts in LANES:
    L=sum(math.dist(a,b) for a,b in zip(pts[:-1],pts[1:]))
    for side in (1,-1):
        u_=2.0
        while u_<L-1.0:
            (x,z),(dx,dz)=along(pts,u_); nx,nz=-dz*side,dx*side; wx,wz=x+nx*(w/2+.65),z+nz*(w/2+.65); yaw=face(wx,wz,x,z); c=corners(wx,wz,yaw,2*G,.66*G)
            if name!="market" and clear(c,wall_gap=1.0) and not any(math.dist((wx,wz),d_)<2.2 for d_ in doors()): put("salt_wall",wx,wz,yaw,box=(2*G,.66*G)); P[-1].append(G); u_+=4*G
            else: u_+=.6
extra=0
for _ in range(900):
    if extra>=16: break
    a=rng.random()*math.tau; r=math.sqrt(rng.random())*(WALL-2.5); x,z=r*math.cos(a),r*math.sin(a)
    near=min(seg_d(x,z,a_,b_)-w/2 for n_,w,pts in LANES for a_,b_ in zip(pts[:-1],pts[1:]))
    if not .3<near<6: continue
    n,f=rng.choice((("salt_jars",(1.6,.75)),("salt_jars",(1.6,.75)),("salt_bench",(2,1.2)),("crates",(.7,.7)),("barrels",(.6,.6))))
    yaw=rng.choice((0,90,180,270)); c=corners(x,z,yaw,*f)
    if clear(c) and all(apart(c,o,.2) for o in boxes): put(n,x,z,yaw,box=f); extra+=1
# palms in the yards behind the walls, and either side of the square: an oasis
K["palm"]={"foot":[.5,.5],"solids":[[0,0,.35]]}
palms=[]
for _ in range(3000):
    if len(palms)>=22: break
    a_=rng.random()*math.tau; r=math.sqrt(rng.random())*(WALL-3); x,z=r*math.cos(a_),r*math.sin(a_); c=corners(x,z,0,1.2,1.2)
    if clear(c,lane_gap=.6) and all(math.dist((x,z),q)>9 for q in palms) and all(apart(c,o,.6) for o in boxes):
        put("palm",x,z,rng.randrange(360),box=(1.2,1.2)); P[-1].append(round(rng.uniform(.75,1.05),2)); palms.append((x,z))
D=doors()      # everybody goes home to the door nearest their day's place
for f in F.values(): f["house"]=min(range(len(D)),key=lambda i:math.dist(D[i],f["day"][:2]))
streets=[{"w":w,"p":[[round(a,1),round(b,1)] for a,b in pts]} for _,w,pts in LANES]
streets.append({"w":3,"p":[[round(v,1) for v in out(GATE_SALT,R+8,0)],[round(v,1) for v in out(GATE_SALT,92,-2)]]})
from rings import RING
t={"id":"saltwell","name":"Saltwell","kind":"city","x":CX,"z":CZ,"r":R,"land":"sunscar_dunes","paved":1,"flat":0,"ring":RING["saltwell"],
 "home":[round(v,1) for v in gate(50,0)],"pads":[[0,0,66,15.2,82,1]],"streets":streets,"squares":[list(SQ),list(BACK)],
 "parts":P,"folk":F,"strangers":16,"trades":["trader","","walker","cook","","digger","","trader","walker"],"spots":spots}
# ---- Rib Camp: the water stop under the great ribs, sailcloth shade beside the road
for k_,q_ in (("camp_ladder",{"foot":[1.5,1.9],"solids":[[-1.3,-1.3,.2],[1.3,-1.3,.2],[-1.3,1.3,.2],[1.3,1.3,.2]]}),("camp_driftwall",{"foot":[1.75,.4],"solids":[[-1.2,0,.35],[-.6,0,.35],[0,.05,.35],[.6,.05,.35],[1.2,0,.35]]})): K[k_]=q_
def at(n,x,z,tx=None,tz=None,yaw=0,sc=None):
    q=[n,x,z,face(x,z,tx,tz) if tx is not None else yaw]
    if sc: q.append(sc)
    return q
rp=[at("salt_sail",0,-4,yaw=35),at("salt_sail",-8,3,yaw=-20),at("salt_stall",6,-7,0,0),at("salt_jars",-3,-10,0,0),at("salt_jars",-6,-9.5,0,0),at("salt_jars",9,-4,yaw=80),
 at("barrels",3.2,-10.5),at("barrels",-6.8,-7.4),at("crates",12,1,yaw=20),at("cart",13.5,-2,yaw=-60),at("tent",-11,-6,0,0),at("tent",-13,5,0,0),at("tent",-4,13,0,0),at("campfire",-1,3),
 at("bench",-3.6,4.8,-1,3),at("bench",2.0,3.6,-1,3),at("bench",-8.6,2.4,yaw=110),at("board",9.4,4.4,0,0),at("signpost",14,15.5,0,0),at("camp_ladder",12,-11,yaw=30),
 at("camp_driftwall",-12,-12,0,0),at("camp_driftwall",-16,-6,0,0),at("camp_driftwall",-17.5,1,0,0),at("salt_lamp",9,10,4,6),at("salt_lamp",-1,-13,-1,0),at("salt_lamp",-9,10,-4,6),
 at("salt_lamp",4,-1.5,0,1),at("basket",-9.4,-1.6),at("basket",-8.6,-.6,yaw=80),at("bones",-19,11,yaw=40,sc=1.6),at("bones",16,-15,yaw=200,sc=1.9),at("bones",4,18,yaw=110,sc=1.4),at("palm",-15,-14,sc=.85),at("palm",-18,-10,sc=.7)]
K["palm"]={"foot":[.5,.5],"solids":[[0,0,.35]]}
rf={"sami":{"day":[8.6,5.6,face(8.6,5.6,2,2),""],"eve":[1.4,5.4,face(1.4,5.4,-1,3),"talk"],"tent":[-13,5]},
 "nadim":{"day":[6.6,-8.6,face(6.6,-8.6,0,0),"tend"],"eve":[-2.8,1.4,face(-2.8,1.4,-1,3),"tend"],"tent":[-11,-6],"late":True}}
r_={"id":"rib_camp","name":"Rib Camp","kind":"camp","x":902,"z":262,"r":22,"land":"sunscar_dunes","flat":0.6,"home":[6,6],"pads":[[0,0,14]],
 "streets":[{"w":3,"p":[[19,17],[9,8],[1,1],[-8,-4]]}],"squares":[[-1,2,6]],"parts":rp,"folk":rf,"strangers":3,"trades":["walker","forager","trader"],
 "spots":[[-3.4,1.0,face(-3.4,1,-1,3),"talk"],[0.8,5.4,face(.8,5.4,-1,3),"talk"],[4.8,-4.6,face(4.8,-4.6,6,-7),""],[-6,-2,face(-6,-2,-20,0),"gaze"],[11,-7,face(11,-7,20,-12),"gaze"],[14,13,face(14,13,24,26),"gaze"],[-9,-3,face(-9,-3,-9.4,-1.6),"tend"]]}
d['towns']=[q for q in d['towns'] if q['id'] not in ('saltwell','rib_camp')]+[t,r_]
s='{"kinds":'+json.dumps(K,separators=(',',':'))+',\n"towns":[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in d['towns'])+'\n]}\n'
p.write_text(s); from collections import Counter
print(len(P),'parts',len(H),'houses',Counter(q[0] for q in P))
if len(sys.argv)>1:
    from PIL import Image,ImageDraw
    S_=7; W=200*S_; im=Image.new('RGB',(W,W),(216,190,140)); g=ImageDraw.Draw(im); T=lambda a,b:((a+100)*S_,(b+100)*S_)
    for _,w,pts in LANES:
        g.line([T(*q) for q in pts],fill=(170,150,120),width=int(w*S_),joint='curve')
    for x,z,r in (SQ,BACK): g.ellipse([T(x-r,z-r),T(x+r,z+r)],fill=(170,150,120))
    col=dict(salt_wall=(120,90,60),salt_gate=(60,40,30),salt_wind=(40,80,200),salt_hall=(200,90,40),salt_well=(30,160,190),salt_sail=(220,80,80),salt_stall=(120,40,120),salt_lamp=(255,220,0),salt_pans=(240,240,255),board=(0,0,0))
    for q in P:
        k=K.get(q[0],{}); f=k.get('foot',[.6,.6]); c=corners(q[1],q[2],q[3],*f)
        g.polygon([T(*v) for v in c],outline=(0,0,0),fill=None if q[0]=='salt_sail' else col.get(q[0],(150,110,70) if 'house' in q[0] else (90,130,70)))
        if 'door' in k:
            u,v=axes(q[3]); dd=k['door']; a=T(q[1]+u[0]*dd[0]+v[0]*dd[1],q[2]+u[1]*dd[0]+v[1]*dd[1]); g.ellipse([a[0]-4,a[1]-4,a[0]+4,a[1]+4],fill=(0,60,255))
    for n,f in F.items(): a=T(f['day'][0],f['day'][1]); g.ellipse([a[0]-5,a[1]-5,a[0]+5,a[1]+5],fill=(255,0,0)); g.text((a[0]+6,a[1]),n,fill=(0,0,0))
    im.save(sys.argv[1])
