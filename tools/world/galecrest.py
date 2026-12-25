# galecrest.py [plan.png] : the climbers' town on three terraces above the drop, into data/towns.json (re-runnable).
# Everything is set out along the slope: a runs along the terraces (south east is plus), b runs uphill.
import math,sys
from townkit import *
kinds('kinds_gale.json')
CX,CZ=-172,-424
U=(.707,-.707)      # uphill
T=(-U[1],U[0])
def W(a,b): return (round(a*T[0]+b*U[0],2), round(a*T[1]+b*U[1],2))
def look(a,b,ta,tb): x,z=W(a,b); tx,tz=W(ta,tb); return face(x,z,tx,tz)
LEVELS=[80.0,83.0,86.0]; EDGES=[-5.5,10.5]; RAMPS=[-13.0,14.0]
P=[]
def put(n,a,b,ta=None,tb=None,yaw=None,off=0.0):
    x,z=W(a,b)
    if yaw is None: yaw=look(a,b,ta,tb)+off
    q=[n,x,z,round(yaw,1)]; P.append(q); return q
def down(n,a,b,off=0.0): return put(n,a,b,a,b-10,off=off)      # front looks down the slope
def up(n,a,b,off=0.0): return put(n,a,b,a,b+10,off=off)
def across(n,a,b,off=0.0): return put(n,a,b,a+10,b,off=off)    # its long side runs up and down the slope
# the hall and the huts, long sides across the wind
HALL=down("gale_hall",.5,19.5)
huts={}
for key,n,a,b,off,way in (("u1","gale_house_a",-15.5,19,6,-1),("u2","gale_house_c",17,18.5,-5,-1),("u3","gale_house_a",-27,15.5,12,-1),
  ("m1","gale_house_c",-23,8,-7,-1),("m2","gale_house_a",-4.5,7.2,4,-1),("m3","gale_house_a",5,7.4,-6,-1),("m4","gale_house_b",23.5,7.4,5,-1),
  ("l1","gale_house_a",-22,-9.6,-5,-1),("l2","gale_house_b",-3,-9.4,6,-1),("l3","gale_house_a",7,-9.8,-8,-1),("l4","gale_house_c",23,-9.5,4,-1),("m5","gale_house_a",26,-1.5,7,1)):
    huts[key]=(down if way<0 else up)(n,a,b,off)
# wind walls along the edges, with gaps to see and to go through
for a in (-26,-18,-9,-5,11,15.5,26): put("gale_wall",a,-21.6+(1.0 if a in (-26,26) else 0),a,-40)
for a in (-22,-18,-6.5,-2.5,5,9,20,24): put("gale_wall",a,9.6,a,-40)
for a,b in ((-31,-13),(-32,12)): across("gale_wall",a,b,90)
# the hoist over the drop, the mast on the highest spot
put("gale_hoist",3,-20.5,3,-40); put("gale_mast",-9,27.5,-9,0)
# each trade's things
down("gale_ropes",16,-17.5); across("gale_saddles",-12.5,-17.5,0); up("gale_hearth",1,-3.4); put("gale_nest",-21,.0,-30,0)
for a,b,o in ((-7.5,1.5,0),(9,1.5,6),(-6,-14.5,-5),(17,13.5,4)): across("gale_line",a,b,o)
# the gates: the road comes up from the south east and leaves north west for the altar
for ga,gb in ((32.5,1.5),(-33,3.5)):
    across("gale_gate",ga,gb)
    for b in (gb+5.6,gb-5.6): put("gale_wall",ga,b,ga+10,b)
for a,b in ((30,-3),(30,6),(18,4),(-17,4.6),(-3,-1.2),(12,-2.6),(-27,1),(-18,-13),(12,-14.5),(27,-14),(-7,12.5),(9,12.5),(-23,12),(37,-1.8)): put("gale_lamp",a,b,a,b-3 if b>2 else b+3)
put("board",35.8,5,35.8,0); put("signpost",38,-3.5,45,10)
put("crates",-9,-2,yaw=30); put("barrels",10.5,-3.6,yaw=0); put("woodpile",-1.6,13.2,yaw=20); put("barrels",-28,-6,yaw=10)
for a,b in ((-2.5,-.2),(4.5,-.4)): put("bench",a,b,1,-3.4)
# ---- people
def S(a,b,ta,tb,mode=""): x,z=W(a,b); return [x,z,look(a,b,ta,tb),mode]
F={}
def folk(who,day,eve,home,late=False):
    F[who]={"day":day,"eve":eve,"house":door_of(P,HALL if home=="hall" else huts[home])}
    if late: F[who]["late"]=True
folk("wren",S(16,-14.6,16,-17.5,"tend"),S(3.5,-1,1,-3.4,"talk"),"l3")
folk("bastian",S(4.8,-17,3,-20,"gaze"),S(-2.8,-2.6,1,-3.4,"talk"),"m2")
folk("halla",S(-10.4,-16,-12.5,-17.5,"tend"),S(-14,-1,-21,0,""),"l1")
folk("piet",S(-1.6,-1.8,1,-3.4,"tend"),S(2.8,-5.2,1,-3.4,"tend"),"m3",True)
folk("ingrid",S(-19,.8,-21,0,"tend"),S(-19.4,-2,-21,0,""),"m1",True)
folk("tuck",S(30,2.8,40,1,"gaze"),S(5,-18,3,-40,"gaze"),"m4")
spots=[S(0,13.6,0,19,""),S(-12,2,0,2,"talk"),S(-10.6,1.4,-12,2,"talk"),S(11,3,0,2,""),S(20,2,32,2,"gaze"),S(-1,-17.5,-1,-30,"gaze"),S(20,-14,20,-30,"gaze"),
 S(-24,-16,-24,-30,"gaze"),S(5.5,-1.2,1,-3.4,"talk"),S(-7,12.8,0,19,""),S(10,13,0,19,"talk"),S(-26,3.5,-33,3.5,""),S(28,1,32,1.5,""),S(-17,-13,-12.5,-17.5,"")]
def line(*p): return [list(W(*q)) for q in p]
streets=[{"w":3.6,"p":line((46,1.5),(32.5,1.5),(20,2),(8,1.6),(-6,2.2),(-18,3),(-33,3.5),(-40,4.5))},
 {"w":2.6,"p":line((-13,2.2),(-13,13),(-6,13),(.5,13.5),(9,12.6),(14,12.5))},{"w":2.6,"p":line((14,2),(14,12.5))},
 {"w":2.6,"p":line((-13,2.2),(-13,-14),(-20,-15.5),(-28,-13))},{"w":2.6,"p":line((14,2),(14,-14),(24,-16))},
 {"w":2.6,"p":line((-13,-14),(-4,-15.5),(5,-15.5),(14,-14))},{"w":2.4,"p":line((-13,13),(-22,13.2),(-30,11))},{"w":2.4,"p":line((14,12.5),(23,13),(27,14))}]
t={"id":"galecrest","name":"Galecrest","kind":"town","x":CX,"z":CZ,"r":46,"land":"stormcrest","flat":0,"home":list(W(36,1.5)),
 "terraces":{"up":list(U),"levels":LEVELS,"edges":EDGES,"ramps":RAMPS,"r":32,"low":-23.5},"streets":streets,"squares":[list(W(1,-1.5))+[5],list(W(0,13))+[3.5]],
 "parts":P,"folk":F,"strangers":8,"trades":["walker","","trader","cook","","forager","","walker",""],"spots":spots}
write(t)
from collections import Counter
print(len(P),'parts',len(huts),'huts',Counter(q[0] for q in P))
e=W(44,1.5); w=W(-40,4.5); print('road ends',[round(CX+e[0]),round(CZ+e[1])],[round(CX+w[0]),round(CZ+w[1])])
if len(sys.argv)>1: plan(sys.argv[1],t,50,11)
