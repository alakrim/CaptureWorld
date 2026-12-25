# camps_high.py : Mast Camp, Cairn Camp and Stair Camp into data/towns.json (re-runnable). Offsets are from the middle of each.
import math,sys
from townkit import *
kinds('kinds_gale.json')
for k_,f_ in (("lean_to",[1.6,1.1]),("tent",[1.6,1.6]),("work_table",[1.0,.6]),("campfire",[1.0,1.0]),("forge",[1.1,1.0]),("workbench",[.9,.6]),("crystal_lamp",[.4,.4]),("cache_stones",[.6,.6]),("waystone",[.4,.4]),("woodpile",[.8,.6]),("cart",[1.2,1.2]),("board",[1.3,.5]),("signpost",[.4,.4])):
    K.setdefault(k_,{}).setdefault("foot",f_)
def at(P,n,x,z,tx=None,tz=None,yaw=0.0,sc=None):
    q=[n,x,z,face(x,z,tx,tz) if tx is not None else yaw]
    if sc: q.append(sc)
    P.append(q)
def S(x,z,tx,tz,mode=""): return [x,z,face(x,z,tx,tz),mode]
def camp(id,name,x,z,land,P,folk,streets,spots,home,pads,trades,flat=0.0):
    return {"id":id,"name":name,"kind":"camp","x":x,"z":z,"r":20,"land":land,"flat":flat,"home":home,"pads":pads,"streets":streets,"squares":[[0,0,5.5]],
      "parts":P,"folk":folk,"strangers":3,"trades":trades,"spots":spots}
# ---- Mast Camp: storm watchers on a knoll, everything looks west where the weather comes from
P=[]
at(P,"gale_watch",-9,-4,-30,-6); at(P,"gale_mast",-8,5); at(P,"gale_mast",4,-11,sc=.75)
for a,b in ((-11.5,2),(-11,-9.5),(-7,9.5)): at(P,"gale_wall",a,b,a*2,b*2)
at(P,"tent",7,-5,0,0); at(P,"tent",8.5,4,0,0); at(P,"campfire",0,0); at(P,"bench",-2.6,1.8,0,0); at(P,"bench",2.4,2.2,0,0)
at(P,"work_table",-4.5,-7.5,-9,-4); at(P,"crystal_lamp",-6.6,-8); at(P,"crystal_lamp",-6,1.4); at(P,"crystal_lamp",2,-8.5,sc=1.3)
at(P,"gale_line",2,9.5,yaw=8); at(P,"crates",5.5,-9,yaw=20); at(P,"barrels",9,-1); at(P,"gale_lamp",-2,-11,0,0); at(P,"gale_lamp",5,11,0,0)
at(P,"board",-2.6,13.5,-7,13); at(P,"signpost",-9.5,22,-7,18)
mast=camp("mast_camp","Mast Camp",-70,-306,"stormcrest",P,
 {"volta":{"day":S(-6.2,-4.4,-30,-6,"gaze"),"eve":S(-2.4,-2.4,0,0,"talk"),"tent":[7,-5]},"orla":{"day":S(1.4,-1.2,0,0,"tend"),"eve":S(1.8,.6,0,0,"tend"),"tent":[8.5,4],"late":True}},
 [{"w":2.6,"p":[[-7,30],[-6.5,21],[-5,13],[-2,6],[0,2],[1,-4],[-4,-5]]}],
 [S(-2.4,3.6,0,0,"talk"),S(3.4,-.6,0,0,""),S(-10,9,-30,12,"gaze"),S(-4,-9.4,-4.5,-7.5,"tend"),S(-9,8,-30,8,"gaze")],
 [-5,11],[[-7,24,7,74,14,1],[0,0,14,74.5,22,1]],["walker","","forager"])
# ---- Cairn Camp: a warden's way station in the snow, everything crowded round the warmth
P=[]
at(P,"gale_hearth",0,0,yaw=180); at(P,"lean_to",-6.5,-2.5,0,0); at(P,"lean_to",5.5,-5.5,0,0); at(P,"tent",7,3.5,0,0); at(P,"tent",-5,6,0,0)
for a in (195,230,265,300,335): x,z=12*math.cos(math.radians(a)),12*math.sin(math.radians(a)); at(P,"gale_wall",round(x,2),round(z,2),2*x,2*z)
for x,z,y in ((-9.5,-1,80),(-2,-8.5,10),(1,-9,-20),(9,-3,70)): at(P,"woodpile",x,z,yaw=y)
at(P,"bench",-2.8,2.4,0,0); at(P,"bench",3,2.6,0,0); at(P,"bench",-3.2,-2.6,0,0)
at(P,"gale_line",-9,9.5,yaw=30); at(P,"gale_line",9,10,yaw=-35); at(P,"cache_stones",-13,4); at(P,"cache_stones",12.5,-6); at(P,"cache_stones",3,14,sc=1.3)
at(P,"waystone",-3,13); at(P,"crates",8.4,-7,yaw=15); at(P,"barrels",-8.4,2.4); at(P,"board",4.5,10,0,0); at(P,"signpost",8,16,0,0)
at(P,"gale_lamp",-10,-6,0,0); at(P,"gale_lamp",0,11,0,0); at(P,"gale_lamp",11,6,0,0)
cairn=camp("cairn_camp","Cairn Camp",-384,-682,"frostveil",P,
 {"orrin":{"day":S(3.2,9.0,6,17,"gaze"),"eve":S(-2.4,1.8,0,0,"talk"),"tent":[7,3.5]},"signe":{"day":S(1.8,.8,0,0,"tend"),"eve":S(-1.6,-1.6,0,0,"tend"),"tent":[-5,6],"late":True}},
 [{"w":2.6,"p":[[20,26],[9,15],[2,9],[0,3]]},{"w":2.2,"p":[[2,9],[8,18],[20,30]]}],
 [S(2.2,-2.2,0,0,"talk"),S(-4.6,.4,0,0,""),S(-7.6,9.2,-9,9.5,"tend"),S(-1,13,-3,20,"gaze"),S(5,-1,0,0,"talk")],
 [2,8],[[0,0,14,28.6,24,1]],["walker","","forager"])
# ---- Stair Camp: light, repairs and maps before the deep; lamps run from the road to the stair
P=[]
at(P,"forge",-7,-3,0,0); at(P,"workbench",-7.5,1,0,0); at(P,"work_table",-4,-7,0,0); at(P,"work_table",-1.4,-8,0,0)
at(P,"tent",4.5,-7,0,0); at(P,"tent",9,-1.5,0,0); at(P,"lean_to",-10,-2,0,0); at(P,"campfire",1,0); at(P,"bench",-1.6,1.8,1,0); at(P,"bench",3.6,1.8,1,0)
for x,z in ((13,8),(8,6),(3,7),(-3,8),(-8,9),(-12.5,12),(-16,16)): at(P,"crystal_lamp",x,z,sc=1.2)
for x,z in ((-5,-10),(2,-10.5),(12,-5)): at(P,"gale_lamp",x,z,0,0)
at(P,"crates",-9,-7,yaw=30); at(P,"crates",7.4,-8.4); at(P,"barrels",-10.5,3); at(P,"cart",8,9.5,yaw=60); at(P,"woodpile",-5,4,yaw=90); at(P,"basket",-2.8,-5.6); at(P,"basket",.2,-6,yaw=50)
at(P,"board",10,4.4,0,0); at(P,"signpost",17,9,0,0)
stair=camp("stair_camp","Stair Camp",430,-370,"hollow_deep",P,
 {"mote":{"day":S(2.6,5.4,8,6,"tend"),"eve":S(-11,10,-16,16,"gaze"),"tent":[4.5,-7],"late":True},"garrick":{"day":S(-5.6,-1.6,-7,-3,"tend"),"eve":S(2.6,-.8,1,0,"tend"),"tent":[9,-1.5]}},
 [{"w":2.8,"p":[[24,8],[12,5.6],[2,4],[-6,6],[-12,10],[-20,19]]}],
 [S(-6,1.6,-7.5,1,"tend"),S(-3,-5.6,-4,-7,"tend"),S(3.2,-1.4,1,0,"talk"),S(-1,-1.6,1,0,"talk"),S(-9,12,-20,19,"gaze")],
 [9,3],[[0,0,14,6.6,24,1]],["walker","trader","forager"])
write(mast,cairn,stair); print('camps',[len(t['parts']) for t in (mast,cairn,stair)])
