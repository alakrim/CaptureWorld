import json,math
R='/home/user/CaptureWorld/'; p=R+'data/towns.json'; d=json.load(open(p)); K=d['kinds']
K.update({
"camp_willow":{"foot":[2.5,1.65],"solids":[[-1.9,0.65,0.45],[-0.65,0.85,0.45],[0.7,1.0,0.45],[1.9,0.9,0.45],[-1.75,-0.75,0.35],[1.6,-0.65,0.55]]},
"camp_raft":{"foot":[1.6,2.0],"solids":[[0,-1.0,1.4],[0,1.0,1.4]]},
"camp_ferrypost":{"foot":[1.0,0.5],"solids":[[0,0.25,0.4],[-0.45,-0.25,0.3],[0.45,-0.25,0.3]]},
"camp_shellheap":{"foot":[2.2,1.6],"solids":[[0,0.4,1.05],[-1.0,0.35,0.7],[1.0,0.35,0.7]]},
"camp_ladder":{"foot":[1.5,1.9],"solids":[[-1.3,-1.3,0.2],[1.3,-1.3,0.2],[-1.3,1.3,0.2],[1.3,1.3,0.2]]},
"camp_driftwall":{"foot":[1.75,0.4],"solids":[[-1.2,0,0.35],[-0.6,0,0.35],[0,0.05,0.35],[0.6,0.05,0.35],[1.2,0,0.35]]},
"camp_hut":{"foot":[2.5,1.65],"solids":[[-0.85,0,1.25],[0.85,0,1.25]],"door":[0.55,-2.1]}})
T=[]
T.append({"id":"ferry_cross","name":"Ferry Cross","kind":"camp","x":-786,"z":284,"r":24,"land":"mirror_lakes","deck":1.15,"flat":0,"home":[9,-5],
 "pads":[[4,0,13,1.25,24]],"streets":[{"w":3,"p":[[24,8],[12,2],[3,1],[-8,0.4]]},{"w":2.6,"p":[[12,2],[10,-10],[14,-22]]}],"squares":[[3,1,5.5]],
 "parts":[["lake_deck",-11,0,0],["lake_deck",-15,0,0],["lake_deck",-19,0,0],["lake_deck",-23,0,0],["lake_deck_edge",-15,-2.8,0],["lake_deck_edge",-19,-2.8,0],["lake_deck_edge",-15,2.8,180],
  ["camp_ferrypost",-20.4,1.3,180],["camp_raft",-20.4,5.4,0],["lake_skiff",-12.4,-5.4,10],["lake_skiff",-21,-5,-20],["lake_lamp",-24.4,-1.4,0],["lake_lamp",-8.6,2.6,30],
  ["lake_shed",5,-11.4,180],["camp_hut",13.4,7.6,55],["tent",3.4,12.2,-10],["campfire",3,1.4,0],["bench",0.4,3.2,-52],["bench",5.6,3.2,55],["signpost",-6.2,-2.6,80],["board",7.8,-2.6,-40],
  ["barrels",-4.6,5.2,0],["crates",-22.6,1.2,20],["lake_nets",-3.4,-9.4,20],["lake_fishrack",10.6,-6.4,-30],["lake_traps",-6,7.4,40],["woodpile",8.4,12.6,-20],["float_lamp",-27,-3,0],["float_lamp",-25,6,1],["float_lamp",-16,9,2],["lantern_post",15.4,-1.6,-60]],
 "folk":{"nell":{"day":[-7.0,-0.9,60,""],"eve":[-23.4,0.4,90,"gaze"],"tent":[3.4,12.2],"late":True},"barnaby":{"day":[-12.6,-1.2,0,"tend"],"eve":[4.7,0.4,60,"tend"],"tent":[13.4,7.6]}},
 "strangers":2,"trades":["forager","walker"],"spots":[[6.8,-0.8,-140,"gaze"],[-18,1.4,180,"gaze"],[0.9,0.0,-120,"talk"],[2.0,3.6,-10,"talk"],[9.4,-4.8,-20,"tend"]]})
T.append({"id":"osier_halt","name":"Osier Halt","kind":"camp","x":-410,"z":752,"r":22,"land":"mirror_lakes","deck":0.95,"flat":0.5,"home":[-4,-7],
 "streets":[{"w":2.6,"p":[[-22,-8],[-9,-4],[0,0],[9,1]]},{"w":2.4,"p":[[0,0],[-4,11],[-10,22]]}],"squares":[[0,1,5.5]],
 "parts":[["lake_deck",16,-6,0],["lake_deck",20,-6,0],["lake_deck_edge",20,-8.8,0],["lake_skiff",20,-2,170],["lake_lamp",21.4,-4.6,180],["camp_willow",8.4,-6.4,-70],["camp_willow",10.6,6.6,-110],
  ["tent",-7.6,7.4,-40],["lean_to",2.6,9.6,190],["campfire",0,1.6,0],["bench",-2.4,3.2,-55],["bench",2.2,0,125],["board",-8.4,-7.0,55],["signpost",-14.4,-8.6,70],["work_table",5.4,-3.4,20],["basket",6.4,-1.6,30],["basket",7.2,-1.0,110],["basket",4.2,-5.2,0],
  ["lake_traps",12.4,1.4,20],["lake_traps",11.8,-2.6,80],["crates",-4.6,9.8,20],["woodpile",-9.8,2.4,70],["laundry",-2,12.8,10],["lantern_post",-6.4,-1.6,30],["float_lamp",27,-9,0],["float_lamp",26,3,1],["flowerpatch",-12,-2,0],["fence",-11.5,10.5,60]],
 "folk":{"teal":{"day":[9.9,-4.4,110,"tend"],"eve":[1.4,3.0,40,""],"tent":[-7.6,7.4]},"corin":{"day":[-7.6,-5.4,55,"gaze"],"eve":[14.6,-4.8,-150,"gaze"],"tent":[2.6,9.6]}},
 "strangers":2,"trades":["forager","trader"],"spots":[[-9.9,-5.2,40,"gaze"],[18.6,-6.6,-60,"gaze"],[-1.0,-0.6,-150,"talk"],[0.6,-0.9,150,"talk"],[8.4,4.4,-110,"tend"]]})
T.append({"id":"shell_steps","name":"Shell Steps","kind":"camp","x":80,"z":846,"r":22,"land":"sunken_coast","flat":0.7,"home":[-6,-8],
 "streets":[{"w":3.4,"p":[[-4,-24],[-3,-10],[-1,0],[3,12],[9,24]]}],"squares":[[1,1,6.5]],
 "parts":[["cart",-8.6,-1.6,70],["cart",-6.2,6.8,140],["cart",7.6,-7.4,-40],["camp_shellheap",9.6,3.4,95],["camp_shellheap",-1.2,13.6,195],["camp_shellheap",13.4,-3.2,60],["camp_hut",11.6,10.8,40],["camp_driftwall",-11.8,3.6,100],["camp_driftwall",-10.4,9.4,130],
  ["tent",-12.6,-7.6,-120],["campfire",1.4,0.6,0],["bench",-1.0,2.6,-50],["bench",2.2,-2.0,170],["board",-6.6,-9.4,30],["signpost",-0.6,-13.4,20,1.5],["crates",-9.6,1.4,10],["barrels",-4.2,9.0,0],["stall",6.6,-11.2,-20],["lantern_post",-4.4,-5.2,40],["shells",5.6,12.4,0],["shells",12.6,6.4,50],["laundry",8.2,14.8,30],["driftwood",16,2,30]],
 "folk":{"cob":{"day":[-6.4,-3.0,-150,"talk"],"eve":[0.2,-0.8,-140,""],"tent":[-12.6,-7.6]},"winnie":{"day":[8.0,2.0,75,"tend"],"eve":[8.0,2.0,75,""],"tent":[11.6,10.8]}},
 "strangers":2,"trades":["trader","walker"],"spots":[[-5.4,-7.6,30,"gaze"],[2.8,2.4,40,"talk"],[-0.4,-1.6,-150,"talk"],[-8.4,4.8,60,"tend"],[4.4,-6.2,-60,""]]})
T.append({"id":"tidewatch","name":"Tidewatch","kind":"camp","x":561,"z":925,"r":20,"land":"sunken_coast","flat":0.35,"home":[-6,7],"pads":[[0,0,8]],
 "streets":[{"w":2.6,"p":[[-20,18],[-9,8],[-1,1],[7,-5]]}],"squares":[[-1,1,5]],
 "parts":[["camp_ladder",9.6,-7.6,-45],["camp_hut",-7.6,-5.0,-140],["camp_driftwall",3.4,7.0,190],["camp_driftwall",-0.6,8.6,170],["tent",7.4,2.8,60],["campfire",-0.6,1.2,0],["bench",-2.6,3.0,-55],["bench",1.4,-1.0,130],["board",-10.0,3.6,70],["signpost",-13.4,8.6,60],["crates",5.2,-8.8,30],["barrels",-4.2,-7.2,0],["woodpile",-10.4,-1.6,80],["lantern_post",3.8,-4.4,20],["basket",1.6,3.2,0],["laundry",-4.6,-10.6,20]],
 "folk":{"juno":{"day":[8.0,-4.9,-150,"gaze"],"eve":[-6.4,-2.8,-160,""],"tent":[-7.6,-5.0],"late":True},"pettit":{"day":[-1.6,-0.4,-130,"tend"],"eve":[-5.0,-3.8,-120,""],"tent":[7.4,2.8]}},
 "strangers":1,"trades":["walker"],"spots":[[-8.4,3.0,70,"gaze"],[1.0,2.6,50,"talk"],[5.4,-6.4,-40,"gaze"]]})
ids=[t['id'] for t in T]; d['towns']=[q for q in d['towns'] if q['id'] not in ids]+T
s='{"kinds":'+json.dumps(K,separators=(',',':'))+',\n"towns":[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in d['towns'])+'\n]}\n'
open(p,'w').write(s); print(ids)
