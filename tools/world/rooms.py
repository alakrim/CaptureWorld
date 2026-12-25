#!/usr/bin/env python3
"""Writes data/rooms.json: what stands in every room behind a door, who is in, what one can do there. A room is written with
at(kind, x, z, yaw) for the open floor and by(wall, kind, along) for what belongs against a wall ("back" +Z, "front" -Z, "left" -X,
"right" +X); hanging things go the same way. check() finds what overlaps, stands before the door, or cannot be walked to."""
import json, math, pathlib, sys
from collections import deque
ROOT=pathlib.Path(__file__).parents[2]; K=json.load(open(ROOT/"tools/world/kinds_room.json"))["kinds"]
SIZE=dict(s=(6.,5.),m=(8.5,7.),l=(14.,10.)); YAW=dict(back=0.,left=-90.,right=90.,front=180.); ROOMS=[]; BODY=.34
def turn(x,z,yaw): a=math.radians(yaw); return x*math.cos(a)+z*math.sin(a),-x*math.sin(a)+z*math.cos(a)
class Room:
    def __init__(s,id,town,door,style,size,name,**k): s.d=dict(id=id,town=town,door=door,style=style,size=size,name=name,things=[],**k); s.hx,s.hz=(v/2 for v in SIZE[size]); ROOMS.append(s)
    def at(s,kind,x,z,yaw=0.,y=0.): s.d["things"].append([kind,round(x,2),round(z,2),yaw]+([y] if y else [])); return s
    def by(s,wall,kind,along,gap=.05,turn_=0.):
        q=K[kind]; d=0. if q.get("wall") else q.get("back",q["foot"][3])+gap
        x,z=dict(back=(along,s.hz-d),front=(along,-s.hz+d),left=(-s.hx+d,along),right=(s.hx-d,along))[wall]; return s.at(kind,x,z,YAW[wall]+turn_)
    def folk(s,**who): s.d["folk"]={k:list(v) for k,v in who.items()}; return s
    def solids(s): return [(t[1]+turn(c[0],c[1],t[3])[0],t[2]+turn(c[0],c[1],t[3])[1],c[2],t[0]) for t in s.d["things"] for c in K[t[0]].get("solids",[])]
def corners(t):
    a,b,c,d=K[t[0]]["foot"]; return [(t[1]+turn(x,z,t[3])[0],t[2]+turn(x,z,t[3])[1]) for x,z in ((a,b),(c,b),(c,d),(a,d))]
def apart(A,B,slack=.06):
    for P in (A,B):
        for i in range(4):
            ex,ez=P[(i+1)%4][0]-P[i][0],P[(i+1)%4][1]-P[i][1]; L=math.hypot(ex,ez); n=(ez/L,-ex/L); a=[p[0]*n[0]+p[1]*n[1] for p in A]; b=[p[0]*n[0]+p[1]*n[1] for p in B]
            if max(a)<=min(b)+slack or max(b)<=min(a)+slack: return True
    return False
def check(r):
    bad=[]; T=[t for t in r.d["things"] if not K[t[0]].get("wall") and not K[t[0]].get("flat")]
    for t in T:
        C=corners(t)
        if any(abs(x)>r.hx+.02 or abs(z)>r.hz+.02 for x,z in C): bad.append(f"{t[0]} at {t[1:3]} goes through a wall")
        if not apart(C,[(-.8,-r.hz),(.8,-r.hz),(.8,-r.hz+1.3),(-.8,-r.hz+1.3)],0): bad.append(f"{t[0]} at {t[1:3]} stands before the door")
    for i,a in enumerate(T):
        for b in T[i+1:]:
            if {a[0],b[0]}&{"in_chair","in_stool"} and {a[0],b[0]}&{"in_table","in_table_long","in_desk","in_workbench","in_loom","in_counter"}: continue      # seats go under a table
            if not apart(corners(a),corners(b)): bad.append(f"{a[0]} at {a[1:3]} and {b[0]} at {b[1:3]} overlap")
    # walk in from the door and see what can be reached
    S=r.solids(); g=.125; free=lambda x,z: abs(x)<r.hx-BODY and -r.hz-.2<z<r.hz-BODY and all((x-a)**2+(z-b)**2>(c+BODY)**2 for a,b,c,_ in S); q=deque([(0,round((-r.hz+.5)/g))]); seen=set(q)
    while q:
        i,j=q.popleft()
        for n in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if n not in seen and free(n[0]*g,n[1]*g): seen.add(n); q.append(n)
    near=lambda x,z,d: any((i*g-x)**2+(j*g-z)**2<d*d for i,j in seen)
    for t in r.d["things"]:
        if K[t[0]].get("use"):
            fx,fz=K[t[0]]["foot"][:2]; x,z=turn(0,fz-.35,t[3]); ok=near(t[1]+x,t[2]+z,1.05 if t[0]=="in_desk" else .55) or t[0].startswith(("in_bed","in_bunk")) and any(near(t[1]+turn(s*(K[t[0]]["foot"][2]+.4),-.2,t[3])[0],t[2]+turn(s*(K[t[0]]["foot"][2]+.4),-.2,t[3])[1],.45) for s in (-1,1))
            if not ok: bad.append(f"nobody gets to {t[0]} at {t[1:3]}")
    for k,v in list(r.d.get("folk",{}).items())+[(f"guest {i}",v) for i,v in enumerate(r.d.get("guests",[]))]:
        if any((v[0]-a)**2+(v[1]-b)**2<(c+.2)**2 for a,b,c,_ in S if not _ in ("in_chair","in_stool","in_settle")): bad.append(f"{k} stands in something")
        if not near(v[0],v[1],2.6): bad.append(f"nobody gets to {k}")
    return bad
def write():
    n=0
    for r in ROOMS:
        for b in check(r): print(f"{r.d['id']}: {b}"); n+=1
    out=",\n".join(json.dumps(r.d,separators=(",",":"),ensure_ascii=False) for r in ROOMS); used={t[0] for r in ROOMS for t in r.d["things"]}; (ROOT/"data/rooms.json").write_text('{"kinds":'+json.dumps({k:K[k] for k in sorted(used)},separators=(",",":"))+',\n"rooms":[\n'+out+'\n]}\n'); print(len(ROOMS),"rooms,",n,"faults"); return n

# ---------------- Amberquay (doors are counted as the homes of its people are: "house" in data/towns.json)
r=Room("dry_berth","amberquay",1,"quay","l","The Dry Berth",inn=True,late=True,
    texts=dict(in_books=["The guest book","'Boots. Mud on the third stair. Third. - P.'","'Slept well. The tub is a boat, did you know? - F.'","'Six nights, no draughts, one ghost, very polite.'"]),
    guests=[[-3.0,-2.75,0,"talk"],[-4.2,-.45,180,"talk"],[2.3,-3.3,-120,"gaze"],[.9,1.2,170,"talk"],[-5.0,1.0,-60,""]])
r.by("back","in_hearth",0).at("in_rug",0,2.6).at("in_settle",-1.9,2.5,-90).at("in_settle",1.9,2.5,90).by("back","in_books",-2.4).by("back","in_plant",2.0,.1)
r.by("right","in_kegs",3.0).at("in_counter",4.7,2.2,90).by("right","in_shelf",1.2).by("right","in_shelf",-.6).by("right","in_wall_picture",-2.4)
r.at("in_table_long",-3.6,-1.6,0); [r.at("in_chair",-3.6+x,-1.6+s*.80,0 if s>0 else 180) for x in (-.6,.6) for s in (-1,1)]
r.at("in_table",3.3,-2.6); [r.at("in_stool",3.3+1.0*math.cos(a),-2.6+1.0*math.sin(a)) for a in (.6,2.7,4.4)]
r.by("left","in_stairs",2.7).by("left","in_wall_nets",-3.9).by("front","in_plant",-6.3,.1).by("front","in_lamp",6.4,.2).by("front","in_perch",1.7,.15).at("in_nest",-5.7,-2.6).at("in_rug_long",0,-2.9,90)
r.by("left","in_bed_big",-.6)
r.folk(pargeter=(5.55,2.2,90,"tend"))

r=Room("fitch_home","amberquay",8,"quay","s","Fitch's room",
    texts=dict(in_chest=["A box of finds","A spoon. Another spoon. Half a bell. A label on each, in very small letters: 'nearly'."]),find=dict(river_minnow=2,pearl_clam=1))
r.by("back","in_bed",-2.3).by("back","in_stove",.35).by("back","in_wall_shelf",-.95).by("right","in_tank",.9).by("right","in_chest",-.9).by("left","in_wall_nets",-.9).at("in_rug",.3,-.3).at("in_table",-1.75,-1.35).at("in_stool",-1.45,-.45).at("in_stool",-2.55,-.75).by("right","in_lamp",-2.1,.1)
r.folk(fitch=(.5,.55,160,"talk"))

r=Room("exchange","amberquay",5,"quay","m","The Exchange",keeper="lovell",late=True,
    texts=dict(in_books=["The scale book","'Item: one tooth, large. Weighed fair. Item: same tooth, wet. Weighed again.'","'Do not lean on the counter. The counter is also a scale.'"]),
    guests=[[-1.6,-.5,-150,"talk"],[2.6,-1.4,-90,"tend"]])
r.at("in_counter",.3,.9).by("back","in_shelf",-.95).by("back","in_shelf",.8).by("right","in_cupboard",.6).by("right","in_workbench",-1.6).by("left","in_books",1.0).by("left","in_settle",-1.7).at("in_rug_long",0,-1.3).by("back","in_plant",-3.2,.2).by("back","in_lamp",3.8,.15).by("front","in_perch",3.7,.2).by("front","in_chest",-3.2).by("right","in_wall_tools",-1.6)
r.folk(lovell=(.1,1.62,0,"tend"))

r=Room("hall_records","amberquay",0,"quay","l","The Hall of Records",late=True,
    texts=dict(in_books=["A bound register","'Sowkin, Verdant Vale. Friendly. Ate the pencil this was written with.'","'Sightings near the drowned square: nine. Of those sober: four.'","'Correction to page 112: it was a rock.'"],
               in_desk=["An open letter","'To the Registrar. My beast is not on your list. I have enclosed a drawing. Please ignore the hat.'","'Quay Rules, nineteenth: nobody reads the first eighteen, so here it is again. Be kind to them.'"]),
    guests=[[-4.2,.55,180,"tend"],[3.0,2.9,0,"gaze"],[-1.4,-1.6,-160,"talk"],[4.9,-1.7,120,""]])
r.by("back","in_records",-1.15).by("back","in_records",1.15).by("back","in_books",-3.1).by("back","in_books",3.1).by("left","in_books",0).by("right","in_books",0)
r.at("in_desk",-4.2,1.4,0).at("in_chair",-4.2,.65,180).at("in_desk",4.2,1.4,0).at("in_chair",4.2,.65,180).at("in_globe",0,0)
r.by("left","in_settle",-3.2).by("right","in_settle",-3.2).by("front","in_plant",-1.5,.15).by("front","in_plant",1.5,.15).by("back","in_lamp",-6.4,.2).by("back","in_lamp",6.4,.2).by("front","in_wall_cloth",-3.6).by("front","in_wall_cloth",3.6).by("front","in_perch",5.0,.3).by("front","in_screen",-5.6,.1)
r.folk(ode=(1.2,2.6,180,"tend"))
if __name__=="__main__": sys.exit(1 if write() else 0)
