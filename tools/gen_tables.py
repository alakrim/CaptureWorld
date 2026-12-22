#!/usr/bin/env python3
"""Source of truth for data/items.json, structures.json, biomes.json, quests.json. Edit here, re-run, commit both."""
import json, pathlib
D=pathlib.Path(__file__).parent.parent/"data"
def w(n,o): (D/n).write_text(json.dumps(o,indent=1,ensure_ascii=False)+"\n"); print(n,len(o))
def cost(s): return {k:int(v) for k,v in (q.split(":") for q in s.split())} if s else {}
# id | name | kind | power/tier | craft station | recipe | description
I="""
wood|Wood|resource|0|||Felled or picked up under trees.
stone|Stone|resource|0|||Broken from boulders.
fibre|Fibre|resource|0|||Pulled from bushes, ferns and reeds.
ore|Raw Ore|resource|0|||Chipped from ore knobs in the hard biomes.
crystal|Raw Crystal|resource|0|||Grows in the Hollow Deep, Frostveil and Cinderlands.
ingot|Ingot|resource|0|forge|ore:3 wood:2|Smelted metal.
cloth|Cloth|resource|0|workbench|fibre:6|Rough woven cloth.
sweet_berry|Sweet Berry|bait|1|||Common berry. Grazers love it.
ember_pepper|Ember Pepper|bait|1|workbench|sweet_berry:3 ember_tuft:1|So hot it smokes.
river_minnow|River Minnow|bait|1|||Caught by the water's edge.
honey_comb|Honeycomb|bait|1|||Found in forest bushes.
salt_lick|Salt Lick|bait|1|workbench|stone:4 crystal_shard:1|Mineral craving, solved.
glow_mushroom|Glow Mushroom|bait|1|||Grows under cap trees.
raw_meat|Raw Meat|bait|1|||Dropped by prey beasts.
storm_nectar|Storm Nectar|bait|2|workbench|honey_comb:1 static_wool:1|Hums when shaken.
frost_melon|Frost Melon|bait|1|||Found in Frostveil.
bitter_root|Bitter Root|bait|1|||Dug from the fen.
sun_dates|Sun Dates|bait|1|||Fall from palms.
pearl_clam|Pearl Clam|bait|2|||Pried off the reef.
crystal_sugar|Crystal Sugar|bait|2|workbench|crystal:2 sweet_berry:4|Sweet enough for stone to notice.
dream_petal|Dream Petal|bait|2|||A flower that is only sometimes there.
stone_rough|Rough Bondstone|bondstone|1.0|workbench|stone:3 fibre:2|A simple tether. Most beasts laugh at it.
stone_carved|Carved Bondstone|bondstone|1.6|workbench|stone:4 crystal_shard:2 resin:1|Cut with the old spirals.
stone_runed|Runed Bondstone|bondstone|2.5|forge|ingot:2 crystal:3 light_dust:1 shadow_silk:1|Remembers a promise for you.
stone_firstborn|Firstborn Bondstone|bondstone|5.0|forge|firstborn_shard:1 ingot:4 crystal:6 dream_dust:2|Made from what they left behind.
salve|Herb Salve|heal|45|workbench|fibre:3 sweet_berry:2|Restores a beast or you.
deep_salve|Deep Salve|heal|140|workbench|salve:2 resin:2 light_dust:1|Closes serious wounds.
wake_draught|Wake Draught|revive|50|workbench|honey_comb:1 bitter_root:2|Brings a fainted beast to its feet.
clear_tonic|Clear Tonic|cure|0|workbench|bitter_root:1 sweet_berry:1|Clears burns, poison and worse.
berry_mash|Berry Mash|food|25|campfire|sweet_berry:3|Filling enough.
trail_stew|Trail Stew|food|60|campfire|raw_meat:2 glow_mushroom:1 sweet_berry:1|A proper meal. Restores health too.
roast|Fire Roast|food|40|campfire|raw_meat:1 wood:1|Simple and hot.
axe|Field Axe|tool|1|workbench|wood:4 stone:3 fibre:2|Doubles wood from trees.
pick|Field Pick|tool|1|workbench|wood:3 stone:5 fibre:2|Lets you break ore knobs and crystal.
glider|Leaf Glider|tool|1|workbench|cloth:4 feather:6 wood:6|Hold jump in the air to glide.
lantern|Wisp Lantern|tool|1|workbench|ingot:1 light_dust:2|Lights the dark. Night eyes stop following you.
warm_cloak|Warm Cloak|gear|1|workbench|cloth:4 soft_fur:6|Holds off the cold of Frostveil and high peaks.
cool_wrap|Cool Wrap|gear|1|workbench|cloth:4 ice_shard:3|Holds off desert and volcano heat.
fen_mask|Fen Mask|gear|1|workbench|cloth:2 resin:4 leaf_fibre:4|Filters the poison fog.
saddle|Beast Saddle|tool|1|workbench|tough_hide:6 cloth:3 ingot:2|Ride any willing beast that is large enough.
cinder_core|Cinder Core|evolution|0|||Warm even in snow. Cinderlands ore knobs.
tide_pearl|Tide Pearl|evolution|0|||From the deepest clams.
elder_seed|Elder Seed|evolution|0|||A giant tree lets one go per decade.
geode_heart|Geode Heart|evolution|0|||Hollow, and beating.
sky_plume|Sky Plume|evolution|0|||Dropped by great fliers.
storm_shard|Storm Shard|evolution|0|||Glass made by lightning on Stormcrest.
rime_crystal|Rime Crystal|evolution|0|||Ice that forgot how to melt.
venom_gland|Venom Gland|evolution|0|||Handle with gloves.
night_ink|Night Ink|evolution|0|||A bottle of dark.
dawn_glass|Dawn Glass|evolution|0|||Holds the first light of a day.
dream_shell|Dream Shell|evolution|0|||You hear your own voice in it.
war_totem|War Totem|evolution|0|workbench|hardwood_horn:3 beast_bone:4 tough_hide:3|Carved for a strong heart.
firstborn_shard|Firstborn Shard|evolution|0|||A piece of what made the land.
ember_tuft|Ember Tuft|material|0|||
tough_hide|Tough Hide|material|0|||
soft_fur|Soft Fur|material|0|||
leaf_fibre|Leaf Fibre|material|0|||
hardwood_horn|Hardwood Horn|material|0|||
stone_chip|Stone Chip|material|0|||
ore_nugget|Ore Nugget|material|0|||
crystal_shard|Crystal Shard|material|0|||
feather|Feather|material|0|||
scale|Scale|material|0|||
venom_sac|Venom Sac|material|0|||
static_wool|Static Wool|material|0|||
ice_shard|Ice Shard|material|0|||
shadow_silk|Shadow Silk|material|0|||
light_dust|Light Dust|material|0|||
dream_dust|Dream Dust|material|0|||
shell_plate|Shell Plate|material|0|||
beast_bone|Beast Bone|material|0|||
resin|Resin|material|0|||"""
items={}
for l in I.strip().splitlines():
    i,n,k,p,st,rc,de=l.split("|"); items[i]=dict(name=n,kind=k,power=float(p),station=st or None,recipe=cost(rc),desc=de or f"{n}, taken from beasts of the wild.")
w("items.json",items)
S="""
campfire|Campfire|wood:6 stone:5|kindling|Cook, warm up, and rest until morning. Some beasts come closer to fire.
workbench|Workbench|wood:10 stone:4 fibre:4|crafting|Craft tools, stones, baits and gear.
tent|Tent|wood:8 cloth:3||Your respawn point. Resting here heals everyone.
chest|Storage Chest|wood:12 ingot:1||Camp workers put what they make here.
planter|Planter|wood:10 stone:6 sweet_berry:5|planting|Grows berries when beasts with Planting or Watering work the camp.
pen|Beast Pen|wood:20 fibre:12 stone:6||Four more camp beasts can live and work here.
forge|Forge|stone:25 ore:6 wood:10|kindling|Smelts ingots and makes the strong bondstones. Kindling beasts speed it up.
totem|Bond Totem|wood:16 crystal_shard:4 resin:4|guarding|Beasts in camp grow their bond slowly.
wall|Stone Wall|stone:8|guarding|Keeps the night on the other side."""
st={}
for l in S.strip().splitlines(): i,n,c,wk,de=l.split("|"); st[i]=dict(name=n,cost=cost(c),work=wk or None,desc=de)
w("structures.json",st)
bio=dict(
 verdant_vale=dict(name="Verdant Vale",weather=dict(clear=6,rain=2,fog=1.5),temp=0,fog="#bfe0ee",sky="#3f8fe0",ambient="#a9c4e8",forage=["sweet_berry","sweet_berry","honey_comb"]),
 whisperwood=dict(name="Whisperwood",weather=dict(clear=4,rain=3,fog=3),temp=0,fog="#a9cdb8",sky="#4a90c8",ambient="#8fb8a8",forage=["honey_comb","glow_mushroom","dream_petal","sweet_berry"]),
 mirror_lakes=dict(name="Mirror Lakes",weather=dict(clear=5,rain=3,fog=2),temp=0,fog="#c4e4ec",sky="#4a9ae8",ambient="#b0cdea",forage=["river_minnow","sweet_berry"]),
 sunscar_dunes=dict(name="Sunscar Dunes",weather=dict(clear=6,sandstorm=2.5),temp=2,fog="#f0dcb0",sky="#4aa0e0",ambient="#d8c8b0",forage=["sun_dates"]),
 gloomfen=dict(name="Gloomfen",weather=dict(fog=5,rain=3,clear=1.5),temp=0,hazard="poison_fog",fog="#a3ab86",sky="#8a9a88",ambient="#909a80",forage=["bitter_root","glow_mushroom"]),
 stormcrest=dict(name="Stormcrest Peaks",weather=dict(clear=3,storm=4,rain=1,fog=1),temp=-1,fog="#c0cde0",sky="#4a80c8",ambient="#a8b4d8",forage=["sweet_berry","honey_comb"]),
 frostveil=dict(name="Frostveil",weather=dict(snow=4,clear=3,aurora=2),temp=-2,fog="#dcebf6",sky="#7ab4e0",ambient="#c0d4f0",forage=["frost_melon"]),
 cinderlands=dict(name="Cinderlands",weather=dict(ashfall=4,clear=4),temp=2,fog="#c09080",sky="#a87a78",ambient="#b89088",forage=["ember_pepper"]),
 sunken_coast=dict(name="Sunken Coast",weather=dict(clear=6,rain=2,storm=1.5),temp=0,fog="#c8ecf2",sky="#3a9ae8",ambient="#b4d4ea",forage=["pearl_clam","river_minnow","sun_dates"]),
 hollow_deep=dict(name="Hollow Deep",weather=dict(fog=3,clear=3),temp=-1,dark=1,fog="#3a3560",sky="#2a2a58",ambient="#7a70b8",forage=["glow_mushroom","crystal_sugar"]))
w("biomes.json",bio)
# quest steps: [type, target, count, text]
Q=[]
def q(i,n,giver,intro,steps,reward,after=None,main=False,lvl=1,done=""): Q.append(dict(id=i,name=n,giver=giver,intro=intro,steps=[dict(type=a,target=b,count=c,text=t) for a,b,c,t in steps],reward=reward,after=after,main=main,level=lvl,done=done))
E_,SM,SC,HE="npc_elder","npc_smith","npc_scout","npc_healer"
q("m01","Past the Wall",E_,"You have a pack, a bedroll and one beast that has not decided about you yet. Learn to feed yourself before you try to feed a legend.",[("gather","sweet_berry",5,"Gather sweet berries"),("gather","wood",10,"Gather wood"),("gather","stone",8,"Gather stone"),("build","campfire",1,"Build a campfire")],dict(xp=60,items=dict(stone_rough=5,salve=2)),None,True)
q("m02","The First Refusal",E_,"A bondstone is a question. Expect the answer to be no. Watch what a beast eats, when it sleeps and what frightens it, then ask again.",[("build","workbench",1,"Build a workbench"),("craft","stone_rough",5,"Craft rough bondstones"),("capture","any",1,"Bond with any wild beast")],dict(xp=120,items=dict(stone_rough=10,honey_comb=2)),"m01",True,2)
q("m03","The Grazing Hill",E_,"Orrun lay down here and became the Vale. Its altar still listens. It wants proof that you can keep company, not just win.",[("capture","biome:verdant_vale",4,"Bond with four beasts of the Vale"),("feed","any",10,"Feed your beasts"),("reach","verdant_vale",1,"Stand at the Vale altar"),("offer","sweet_berry",25,"Offer berries at the altar")],dict(xp=300,items=dict(stone_carved=6,elder_seed=1)),"m02",True,5)
q("m04","What the Root Heard",E_,"In Whisperwood, Sylhest heard everything and repeated none of it. Go at night. Keep quiet.",[("reach","whisperwood",1,"Find the Whisperwood altar"),("capture","element:shade",1,"Bond with a Shade beast"),("defeat","biome:whisperwood",12,"Best the beasts of Whisperwood"),("offer","glow_mushroom",15,"Offer glow mushrooms at the altar")],dict(xp=600,items=dict(stone_carved=8,night_ink=1,lantern=1)),"m03",True,10)
q("m05","The Still Eye",E_,"Maruun closed its eye and the lakes filled. Its altar shows you what you came with. Bring something worth seeing.",[("evolve","any",1,"Evolve a beast"),("capture","biome:mirror_lakes",5,"Bond with five beasts of the Mirror Lakes"),("reach","mirror_lakes",1,"Stand at the lake altar"),("offer","river_minnow",20,"Offer minnows at the altar")],dict(xp=900,items=dict(stone_carved=10,tide_pearl=1,dream_shell=1)),"m04",True,14)
q("m06","The Drowned Bell",SC,"Something rings under the Sunken Coast before every storm. Nobody who followed it wrote down what they found.",[("reach","sunken_coast",1,"Reach the coast altar"),("capture","biome:sunken_coast",5,"Bond with five beasts of the coast"),("offer","pearl_clam",12,"Offer pearl clams at the altar"),("echo","sunken_coast",1,"Calm the Firstborn echo of the coast")],dict(xp=1500,items=dict(stone_runed=3,tide_pearl=2,firstborn_shard=1)),"m05",True,20)
q("m07","The Dry King",SC,"Khassar ruled a sea, once. The dunes keep its temper. Carry water, and a way to stay cool.",[("craft","cool_wrap",1,"Craft a cool wrap"),("reach","sunscar_dunes",1,"Cross to the desert altar"),("capture","biome:sunscar_dunes",6,"Bond with six beasts of the dunes"),("offer","sun_dates",20,"Offer sun dates at the altar"),("echo","sunscar_dunes",1,"Calm the echo of the dunes")],dict(xp=2400,items=dict(stone_runed=4,geode_heart=2,firstborn_shard=1)),"m06",True,26)
q("m08","The Slow Mouth",HE,"The fen is not poisoned. The fen is digesting. Vexmire is very patient and we are walking on its tongue.",[("craft","fen_mask",1,"Craft a fen mask"),("reach","gloomfen",1,"Reach the fen altar"),("capture","biome:gloomfen",6,"Bond with six beasts of the fen"),("offer","bitter_root",25,"Offer bitter roots at the altar"),("echo","gloomfen",1,"Calm the echo of the fen")],dict(xp=3200,items=dict(stone_runed=5,venom_gland=2,firstborn_shard=1)),"m07",True,32)
q("m09","The Long Wing",SC,"Aeroth has not landed. Stand on Stormcrest in a storm and you will see its shadow cross the ground with nothing above it.",[("craft","glider",1,"Craft a glider"),("capture","element:volt",3,"Bond with three Volt beasts"),("reach","stormcrest",1,"Climb to the peak altar"),("offer","feather",40,"Offer feathers at the altar"),("echo","stormcrest",1,"Calm the echo of the peaks")],dict(xp=4200,items=dict(stone_runed=6,storm_shard=2,sky_plume=2,firstborn_shard=1)),"m08",True,38)
q("m10","The White Breath",HE,"Ysmere breathed out once and it is still falling. Do not go to Frostveil without a cloak. I have buried enough people who meant to be quick.",[("craft","warm_cloak",1,"Craft a warm cloak"),("capture","biome:frostveil",7,"Bond with seven beasts of Frostveil"),("reach","frostveil",1,"Reach the ice altar"),("offer","frost_melon",20,"Offer frost melons at the altar"),("echo","frostveil",1,"Calm the echo of the ice")],dict(xp=5400,items=dict(stone_runed=8,rime_crystal=2,firstborn_shard=2)),"m09",True,44)
q("m11","The Last Coal",SM,"I light my forge from a coal my grandmother carried out of the Cinderlands. It has never gone out. Pyrrhax is the fire it came from.",[("capture","biome:cinderlands",8,"Bond with eight beasts of the Cinderlands"),("reach","cinderlands",1,"Reach the volcano altar"),("offer","ingot",20,"Offer ingots at the altar"),("echo","cinderlands",1,"Calm the echo of the coal")],dict(xp=7000,items=dict(stone_firstborn=1,cinder_core=3,firstborn_shard=2)),"m10",True,50)
q("m12","The Unseen",E_,"Nine of them died and made the world. Noct was the tenth, and Noct did not die. It went down into the Hollow Deep and asked not to be looked for. I am asking you to look.",[("capture","any",90,"Bond with ninety beasts in all"),("reach","hollow_deep",1,"Descend to the Hollow Deep altar"),("offer","firstborn_shard",7,"Offer seven Firstborn shards"),("echo","hollow_deep",1,"Meet the Unseen")],dict(xp=12000,items=dict(stone_firstborn=3)),"m11",True,56,"It looked back, and it was not angry. That is more than the rest of us got.")
q("s01","A Better Edge",SM,"You hit trees like you are apologising to them. Make a proper axe.",[("craft","axe",1,"Craft a field axe"),("gather","wood",30,"Fell and gather wood")],dict(xp=80,items=dict(resin=4,crystal_shard=2)))
q("s02","Cold Iron",SM,"Bring me the makings of a forge and I will teach you to run one.",[("craft","pick",1,"Craft a field pick"),("gather","ore",12,"Mine raw ore"),("build","forge",1,"Build a forge"),("craft","ingot",4,"Smelt ingots")],dict(xp=350,items=dict(ingot=4,war_totem=1)),"s01",lvl=8)
q("s03","Room at the Fire",HE,"A beast that lives with you should have somewhere to live.",[("build","tent",1,"Pitch a tent"),("build","pen",1,"Build a beast pen"),("assign","any",3,"Give three beasts work in camp")],dict(xp=220,items=dict(salve=6,wake_draught=2)),lvl=4)
q("s04","Bedside Manner",HE,"Fear is the first thing to treat. Bond with something that runs from you.",[("capture","temper:skittish",3,"Bond with three skittish beasts"),("craft","salve",6,"Prepare herb salves")],dict(xp=260,items=dict(deep_salve=3,dream_petal=2)),lvl=5)
q("s05","High Road",SC,"Everything worth seeing here is uphill. Go and get some distance under your boots.",[("travel","any",6000,"Travel six kilometres"),("discover","any",5,"Set foot in five biomes")],dict(xp=300,items=dict(feather=10,cloth=4)),lvl=3)
q("s06","Eyes Up",SC,"The fliers know the weather a day before we do. I want one that answers when I whistle.",[("capture","loco:flying",4,"Bond with four flying beasts"),("craft","glider",1,"Craft a glider")],dict(xp=600,items=dict(sky_plume=1,storm_nectar=3)),"s05",lvl=12)
q("s07","The Hundred Names",E_,"My mother drew every beast she met. The book has gaps. Fill them.",[("seen","any",60,"Record sixty kinds of beast"),("capture","any",30,"Bond with thirty beasts")],dict(xp=1800,items=dict(stone_runed=3,dawn_glass=1)),lvl=15)
q("s08","Shoulder to Shoulder",SM,"Anybody can win with a strong beast. Win with one that trusts you.",[("bond","any",80,"Raise a beast's bond to 80"),("defeat","any",40,"Best forty wild beasts")],dict(xp=700,items=dict(war_totem=1,stone_carved=6)),lvl=10)
w("quests.json",Q)
