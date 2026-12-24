import json,re
R='/home/user/CaptureWorld/'; p=R+'data/towns.json'; d=json.load(open(p))
K=d['kinds']
K.update({
 "lake_house_a":{"foot":[2.6,2.85],"solids":[[-0.6,0.4,1.55],[0.6,0.4,1.55]],"door":[-0.55,-2.0],"smoke":[1.15,5.27,1.15],"deck":True},
 "lake_house_b":{"foot":[4.5,2.75],"solids":[[-2.2,0.28,1.65],[0,0.28,1.65],[2.2,0.28,1.65]],"door":[-1.7,-2.1],"smoke":[-2.5,5.27,1.1],"deck":True},
 "lake_house_c":{"foot":[3.9,2.9],"solids":[[-2.2,0.75,1.35],[-1.0,0.75,1.35],[1.65,-0.05,1.65]],"door":[0.95,-2.4],"smoke":[-2.5,4.77,1.45],"deck":True},
 "lake_shed":{"foot":[3.2,2.7],"solids":[[-1.1,-0.15,0.8],[0,-0.15,0.8],[1.1,-0.15,0.8],[-2.75,0.4,0.4],[-2.75,1.2,0.4],[2.75,0.4,0.4],[2.75,1.2,0.4],[-1.9,1.95,0.45],[-0.95,1.95,0.45],[0,1.95,0.45],[0.95,1.95,0.45],[1.9,1.95,0.45]],"deck":True},
 "lake_deck":{"foot":[2,2],"deck":True},"lake_deck_edge":{"foot":[2,0.8],"deck":True,"solids":[]},
 "lake_steps":{"foot":[0.9,1.5],"ramp":[1.5,-1.5,1.0]},
 "lake_skiff":{"foot":[1.8,0.7],"solids":[[-1.0,0,0.6],[0,0,0.65],[1.0,0,0.6]]},
 "lake_nets":{"foot":[1.6,0.5],"solids":[[-1.2,0,0.3],[0,0,0.3],[1.2,0,0.3]]},
 "lake_fishrack":{"foot":[1.4,0.5],"solids":[[-1.0,0,0.35],[0,0,0.35],[1.0,0,0.35]]},
 "lake_lamp":{"foot":[0.2,0.2],"solids":[[0,0,0.18]]},"lake_traps":{"foot":[0.9,0.7],"solids":[[0,0,0.7]]},"lake_bell":{"foot":[0.9,0.6],"solids":[[-0.7,0,0.2],[0.7,0,0.2],[0,0,0.35]]}})
P=[]
def deck(x0,z0,nx,nz):
    for i in range(nx):
        for j in range(nz): P.append(["lake_deck",x0+2+4*i,z0+2+4*j,0])
def rail(x0,z,n,yaw,skip=()):
    for i in range(n):
        if i not in skip: P.append(["lake_deck_edge",x0+2+4*i,z,yaw])
def railz(x,z0,n,yaw,skip=()):
    for i in range(n):
        if i not in skip: P.append(["lake_deck_edge",x,z0+2+4*i,yaw])
# the bridge is the high street: x -40..0 along z 11
deck(-40,9,10,1)
rail(-40,8.2,10,0,(4,5,6,7)); rail(-40,13.8,10,180,(1,2,4,5,6))
# the platform in the middle, then the pier north towards the drowned tower
deck(-24,-7,4,4); deck(-18,-39,1,8)
railz(-18.8,-39,8,90,(0,3,4,5,6)); railz(-13.2,-39,8,-90,(0,1,3,4,5,6)); 
deck(-22,-39,1,1); deck(-14,-39,1,1)
for x in (-20,-16,-12): P.append(["lake_deck_edge",x,-39.8,0])
P+=[["lake_deck_edge",-22.8,-37,90],["lake_deck_edge",-9.2,-37,-90]]
H=[["lake_house_b",-20.2,16.6,0],["lake_house_a",-33.8,16.65,0],["lake_house_c",-26.9,-2.6,-90],["lake_house_a",-20.85,-14.2,-90],["lake_house_b",-11.25,-16.4,90],["lake_shed",-20.7,-22.4,-90],["lake_house_c",-5.1,-1.2,90],
   ["lake_house_b",25.5,-3,90],["lake_house_c",14,-15.5,180],["lake_house_a",26,20,0],["lake_house_c",13.6,20.3,0],["lake_house_a",37,5.6,180],["lake_shed",1.5,-15,90],["lake_house_a",3.6,20.2,0]]
P+=H
P+=[["lake_bell",-15.6,1.2,0],["lake_nets",-9.6,6.6,0],["lake_traps",-10,-5.6,0.0],["lake_fishrack",-20.6,-37.4,0],["lake_fishrack",18,-9.6,20],["lake_nets",5.4,-8.6,75],["lake_nets",7.6,-24,30],
    ["lake_steps",-12.9,-32.6,-90],["lake_steps",-5.2,8.3,0],
    ["lake_skiff",-26.5,-20.5,80],["lake_skiff",-9.2,-31.4,100],["lake_skiff",-29,6.2,8],["lake_skiff",-3.4,-10.8,60],["lake_skiff",-12.5,18.8,-20],["lake_skiff",-21,-44.6,5],
    ["lake_lamp",-23.4,8.2,0],["lake_lamp",-8.6,8.2,0],["lake_lamp",-0.6,13.8,180],["lake_lamp",-39.4,8.4,0],["lake_lamp",-8.6,-6.6,0],["lake_lamp",-17.6,-8.0,90],["lake_lamp",-14.4,-26,-90],["lake_lamp",-19.6,-39.6,0],["lake_lamp",-12.4,-39.6,0],["lake_lamp",14.4,9.4,30],["lake_lamp",8.6,-5.4,120],["lake_lamp",31,15.4,180],["lake_lamp",-44.6,14.8,180],
    ["campfire",14.6,1.6,0],["bench",12.2,3.4,-52],["bench",17.2,3.0,50],["bench",14.6,-1.6,180],["board",20.6,9.0,0],["workbench",9.4,-1.4,75],["crates",-22.6,-5.6,20],["barrels",-10.2,3.4,0],["crates",32,12.6,0],["cart",21,16.8,15],["signpost",43,10.4,-120],["signpost",-46,8.4,60],["work_table",-21.6,3.4,90],["barrels",-21.2,-35.8,0],["lake_traps",10,-19.4,40],["lake_traps",-22.6,14.2,0],["laundry",31,-4,90],["woodpile",20.4,-8,0],["bench",-16,-37.6,180],
    ["float_lamp",-31,-6,0],["float_lamp",-6,-27,1],["float_lamp",-27,-31,2],["float_lamp",-3,-22,3],["float_lamp",-32,2,4],["float_lamp",-16,-46,5],["float_lamp",-34,9.0-5,6]]
n=len(P)-len(P)
first=next(i for i,q in enumerate(P) if q==H[0])
FOLK={"meg":{"day":[-17.4,-21,90,"tend"],"eve":[12.9,3.0,-160],"house":3},"lio":{"day":[-14.4,-37.8,0,"gaze"],"eve":[17.9,1.0,80],"house":11},
 "ottilie":{"day":[13.1,0.7,-120,"tend"],"eve":[25.2,16.3,0],"house":8,"late":True},"dessa":{"day":[18.8,8.5,25,"tend"],"eve":[-10.3,5.4,180,"tend"],"house":0},
 "sprake":{"day":[-8.7,-1.2,90],"eve":[-8.7,-1.2,90],"house":5},"hask":{"day":[-14.1,1.3,150],"eve":[-14.1,1.3,150],"house":2,"late":True}}
t={"id":"reedholm","name":"Reedholm","kind":"town","x":-532,"z":320,"r":46,"land":"mirror_lakes","deck":1.3,"flat":0,"home":[5,11.5],
 "pads":[[3,11,5,1.25,9,1],[17,3,16,1.2,27],[34,11,9,1.3,18],[8,-20,7,0.9,13],[-45,11,7.5,1.25,20,1]],
 "streets":[{"w":5,"p":[[-1,11],[12,11.6],[26,12.6],[38,13.4],[50,15]]},{"w":3,"p":[[10,10.5],[9.4,3],[8.6,-6],[7.6,-16],[5,-24]]},{"w":4.6,"p":[[-40,11],[-48,11],[-58,10]]},{"w":4,"p":[[-39,11],[-1,11]]},{"w":3,"p":[[-16,9],[-16,-37]]}],
 "squares":[[14.6,2,7.4],[-16,1,6]],"parts":P,
 "folk":FOLK,"strangers":9,"trades":["forager","","trader","","cook","","","walker",""],
 "spots":[[-20.4,2.6,-90,"tend"],[-12.4,5.2,-120,"tend"],[-13.2,-5.4,60,"talk"],[-14.6,-4.6,-120,"talk"],[-19.4,-36.2,0,"tend"],[-11.2,-37.6,-20,"gaze"],[-9.8,-4.0,0,""],[-32.6,11.2,0,"gaze"],[16.6,0.2,130,"talk"],[16.8,4.4,50,""],[20.4,7.6,180,"gaze"],[6.8,-9.4,75,"tend"],[17.6,-7.8,20,"tend"],[29,14.4,20,"talk"],[30.4,15.2,-120,"talk"],[-28.4,12.6,180,"talk"],[-27.4,11.4,60,"talk"]]}
d['towns']=[q for q in d['towns'] if q['id']!='reedholm']+[t]
s='{"kinds":'+json.dumps(d['kinds'],separators=(',',':')).replace('}],"',"}],\"")+',\n"towns":[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in d['towns'])+'\n]}\n'
open(p,'w').write(s); print(len(P),'parts')
