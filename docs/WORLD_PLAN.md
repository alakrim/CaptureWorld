# The plan of the island

Two planners argued this out, one for people and roads, one for danger and discovery. The settled plan is here; the full lists are in `docs/world/settlements.json` and `docs/world/places.json`. The hunting grounds are already in the game (`data/zones.json`, read by `src/world/atlas.gd`).

## Built
- 70 hunting grounds with levels and beasts of their own. The level belongs to the place, not to the kind of beast.
- Neighbouring grounds differ by 7 levels at most in the middle; only the ring cliff of the Hollow Deep is a hard border.
- Within 20 m of a road only the weaker half of a ground is met, and nothing that attacks lies in wait there.
- A hunted ground thins out and fills again after its own time (3 to 6 minutes).
- Ground names with levels on the small chart, on the map, and as a title when one walks in.
- Changing beasts anywhere, in a fight too.

## To build, in this order

1. Ringward Gate and the Hollow ring cliff with posted levels
2. Hearthwall voices rewritten, Fork Camp, Hollybank, Lanternford
3. Reedholm, Shell Steps, Amberquay; then both ring roads
4. Ferry Cross, Stiltmoor, Rib Camp, Saltwell, quick travel
5. Mast Camp, Galecrest, Cairn Camp, Snowhold
6. Stair Camp, Saltwell to Cinderforge road, Cinderforge, Slag Rest, Osier Halt, Tidewatch

Caves, ruins and secrets go in together with the settlement next to them, dungeons after the first two cities.

## Settlements

| Place | Size | Land | Levels around | Why go there |
|---|---|---|---|---|
| Amberquay (80, 1050) | capital | Sunken Coast | 15 to 19 | Capital on the drowned city: exchange, rank trials, divers, records of every beast. |
| Lanternford (680, 500) | city | Whisperwood | 15 to 19 | First city, the first real goal: bond market, breeders, naming hall. |
| Saltwell (1090, 60) | city | Sunscar Dunes | 29 to 33 | Caravan city: expeditions, water, bounty board, the one city beside a dungeon. |
| Cinderforge (370, -680) | city | Cinderlands | 29 to 33 | Forge city: the best bondstones and gear, made from what you bring. |
| Hearthwall (0, 360) | town | Verdant Vale | 1 to 8 | Home. Learn to feed, build and bond; keep your beasts. |
| Reedholm (-390, 360) | town | Mirror Lakes | 15 to 19 | Fishing town: bait and lures that change what comes to you. |
| Stiltmoor (-880, 220) | town | Gloomfen | 22 to 26 | Brew town: antidotes and tonics; needed to work the fen. |
| Galecrest (-160, -410) | town | Stormcrest | 22 to 26 | Climbers' town: riding gear and ways up to high dens. |
| Snowhold (-440, -880) | town | Frostveil | 36 to 40 | Last warm place north: hot springs, furs, retired wardens who teach beast skills. |
| Fork Camp (180, 180) | camp | Verdant Vale | 8 to 12 | Crossroads signpost and first task board. |
| Hollybank (340, 470) | camp | Whisperwood | 8 to 12 | Foragers: cooking and feed that wins beasts over. |
| Ringward Gate (330, -54) | camp | Hollow Deep | 14 to 18 | Manned gate before the Hollow ring: warns you, never stops you. |
| Shell Steps (76, 824) | camp | Sunken Coast | 15 to 19 | Last stop before the coast; warns about the drowned grounds. |
| Osier Halt (-420, 790) | camp | Mirror Lakes | 15 to 19 | Halfway on the south-west ring: basket traps and net work. |
| Tidewatch (560, 780) | camp | Whisperwood | 15 to 19 | Halfway on the south-east ring: lookout over coast and wood. |
| Mast Camp (-72, -304) | camp | Stormcrest | 16 to 18 | Storm watchers: tells you when charged beasts come out. |
| Ferry Cross (-660, 330) | camp | Mirror Lakes | 22 to 26 | Lake crossing and fen guide. |
| Rib Camp (910, 270) | camp | Sunscar Dunes | 22 to 26 | Water stop under the great ribs; digger contracts. |
| Cairn Camp (-370, -670) | camp | Frostveil | 29 to 33 | Warden way station: warmth and rare-beast sightings. |
| Slag Rest (416, -792) | camp | Cinderlands | 29 to 33 | Miners' halt below the summit altar. |
| Stair Camp (430, -370) | camp | Hollow Deep | 48 to 52 | Deep camp: light, repairs, cave maps. |

## Caves

| Name | Land | Levels | What is there | How one finds it |
|---|---|---|---|---|
| Mill Cellar (-236, 392) | Verdant Vale | 9 to 13 | grain cellars fallen into a warm burrow | warm air and orange light from a grate behind the mill; its level is carved on a waystone at the mouth |
| Gribble Warren (611, 354) | Whisperwood | 15 to 19 | tight tunnels with glowing fungus | scratching sounds and a ring of chewed bark; its level is carved on a waystone at the mouth |
| Echo Grotto (234, 70) | Verdant Vale | 16 to 20 | a long chamber behind the mesa water | the waterfall sounds hollow on one side; its level is carved on a waystone at the mouth |
| Cistern Under the Vale (-110, 70) | Verdant Vale | 16 to 20 | flooded vaults with stepping stones | a well with a rope and no bucket; its level is carved on a waystone at the mouth |
| Thunder Throat (-259, -224) | Stormcrest | 20 to 22 | a shaft lit by arcs between ore veins | thunder from below on a clear day; its level is carved on a waystone at the mouth |
| Salt Cave (-420, 1070) | Sunken Coast | 23 to 27 | white galleries that flood on a tide timer | white crust spreading from a crack; its level is carved on a waystone at the mouth |
| Fen Sinkhole (-951, -41) | Gloomfen | 29 to 33 | a collapsed pit with rope ledges | bubbles and a smell of pitch; its level is carved on a waystone at the mouth |
| Mere Undercroft (-600, 450) | Mirror Lakes | 30 to 34 | a dry cave under the lake bed, dripping roof | ripples that circle one rock; its level is carved on a waystone at the mouth |
| Cracked Kiva (1196, 220) | Sunscar Dunes | 37 to 41 | round sunken rooms under the sand | a circle where sand keeps pouring down; its level is carved on a waystone at the mouth |
| Blue Crevasse (-790, -1000) | Frostveil | 40 to 44 | an ice split going down in ledges | blue light and cold mist at night; its level is carved on a waystone at the mouth |
| Glass Tube (726, -1000) | Cinderlands | 47 to 51 | a lava tube with cooled side chambers | a vent that glows in rain; its level is carved on a waystone at the mouth |
| Deep Well (608, -230) | Hollow Deep | 53 to 57 | a spiral shaft full of small grown beasts | a lamp left burning at the lip; its level is carved on a waystone at the mouth |

## Ruins

| Name | Land | Levels | What is there | How one finds it |
|---|---|---|---|---|
| Old Toll House (-200, 300) | Verdant Vale | 1 to 5 | roofless toll house and weigh stones | a chimney standing alone |
| Broken Aqueduct (29, -88) | Verdant Vale | 15 to 19 | arches that once fed Hearthwall | arches on the skyline from Altar Green |
| Charcoal Burners Lodge (520, 220) | Whisperwood | 15 to 19 | burnt cabins and kilns | smoke smell, no fire |
| The Low Village (-520, 700) | Mirror Lakes | 15 to 19 | roofs sticking out of the shallows | chimneys in the water |
| Keepers Steps (-600, 1100) | Sunken Coast | 15 to 19 | a fallen light and its cellar | a stair that goes into the sea |
| Storm Relay (80, -508) | Stormcrest | 22 to 26 | a mast station with cable runs | sparks on a wire you can follow |
| Tilted Chapel (-1069, 177) | Gloomfen | 29 to 33 | a tilted hall half in mud | one bell rope moving |
| Lost Caravan (1000, -220) | Sunscar Dunes | 29 to 33 | wagons and toppled wells | a line of ox skulls |
| First Foundry (200, -720) | Cinderlands | 29 to 33 | moulds and cranes | iron crane against the sky |
| Warden Winter House (-700, -740) | Frostveil | 36 to 40 | a long house under snow | a door frame standing in a drift |

## Dungeons

| Name | Land | Levels | What is there | How one finds it |
|---|---|---|---|---|
| The Sunk Granary (-170, 700) | Verdant Vale | 12 to 16 | 4 rooms and a guardian; guardian Old Furrow (harrowell, level 18) | a silo roof poking out of the downs |
| Rootvault (660, 60) | Whisperwood | 26 to 30 | 5 rooms and a guardian; guardian The Grey Keeper (morwarden, level 32) | a tree larger than the rest with a door in it |
| Belltide Halls (309, 1304) | Sunken Coast | 33 to 37 | 5 rooms and a guardian; guardian Mother of Tolls (campanox, level 39) | bell heard at low tide |
| House of the Long Count (1140, -140) | Sunscar Dunes | 33 to 37 | 5 rooms and a guardian; guardian The Tallyman (vaultorn, level 39) | one obelisk that casts its shadow the wrong way; Saltwell people send you |
| Rime Cathedral (-560, -1150) | Frostveil | 47 to 51 | 6 rooms and a guardian; guardian The Patient Winter (glacimaw, level 53) | twin ice spires |
| The Crucible (930, -998) | Cinderlands | 54 to 58 | 6 rooms and a guardian; guardian Furnace Regent (calderax, level 60) | a ring of chimneys, one still smoking |

## Named beasts

| Name | Land | Levels | What is there | How one finds it |
|---|---|---|---|---|
| Thornback Dunnow (-69, 576) | Verdant Vale | 9 to 9 | a named elite, larger, with its own marking | tall torn-up turf and a low rumble |
| Cinderwhisker (250, -60) | Verdant Vale | 23 to 23 | a named elite, larger, with its own marking | scorch marks, smoke seen from Altar Green |
| Widow Loom (540, 96) | Whisperwood | 30 to 30 | a named elite, larger, with its own marking | a web wide enough to see from the road |
| Old Oarbreaker (-700, 700) | Mirror Lakes | 30 to 30 | a named elite, larger, with its own marking | broken boats along one bank |
| Whitecrest (-200, -638) | Stormcrest | 30 to 30 | a named elite, larger, with its own marking | its shadow passes over you |
| Barnacle Jory (250, 1220) | Sunken Coast | 30 to 30 | a named elite, larger, with its own marking | a clang from the reef |
| Ninefold Sand (1094, -270) | Sunscar Dunes | 37 to 37 | a named elite, larger, with its own marking | a moving furrow |
| The Sallow King (-1149, -289) | Gloomfen | 44 to 44 | a named elite, larger, with its own marking | crows circling |
| Grandmother Drift (-914, -760) | Frostveil | 44 to 44 | a named elite, larger, with its own marking | huge round tracks |
| Ironjaw Hekk (880, -760) | Cinderlands | 51 to 51 | a named elite, larger, with its own marking | dragged anvils and gouged rock |

## Secrets

40 in 10 kinds. They are never shown on the map before they are found; each settlement gives a hint about two or three.
- buried cache: Miller's Tin, Birch Ring Cache, Fen Offering Box, Mast Foot Box, Sled Cache
- glint tree: Gatepost Berries, Dune Fig, Wreck Garden
- cracked wall: Shepherd's Niche, Rib Hollow, Ice Window, Shell Arch Cache, Stair Niche
- ledge chest: Red Ledge Box, Last Well Chest, Prayer Rope Perch, Sulphur Stair
- lone tablet: Backward Stone, Staked Stone, Seventh Cairn, Organ Tablet
- lamp riddle: Sleeper's Lanterns, Lamp Chain, Shelf Lamps, Brazier Line
- beast nest: Silk Cradle, Black Nest, White Ash Egg
- night bloom: Moonbell Ring, White Lily Water, Pale Orchid, Cap Ring
- fishing eddy: Ferrier's Lost Creel, Gull Pool, Tide Eddy, Blind Lake Eddy
- ore seam: Crystal Root, Red Vein, Sky Iron, Anvil Seam

## Grounds by land

- **Verdant Vale**: Mill Meadows 1-5, Hearth Fields 1-5, Standing Grass 8-12, Altar Green 8-12, Eastbank Copse 8-12, South Downs 8-12, Long Fallows 8-12, Mesa Ledges 15-19, Old Cistern Heights 21-25
- **Whisperwood**: Birch Gate 8-12, Sleeper Glade 15-19, Mossway 15-19, Webbed Rise 15-19, Lantern Walk 22-26, Ringshade 22-26, Rootdeep 22-26, Eastern Deeps 22-26
- **Mirror Lakes**: East Mere 8-12, Bell Shallows 15-19, North Mere 15-19, Southwater Isles 15-19, Ferry Flats 22-26, Panacea Banks 22-26, The Glass Flats 22-26, Reed Sea 27-31
- **Sunscar Dunes**: Rib Sands 22-26, Orrery Flats 22-26, Dry Wadi 29-33, Sunwell Pans 29-33, Obelisk Field 29-33, The Burnt Erg 29-33, Caravan Skirts 36-40
- **Gloomfen**: Stiltfields 22-26, Sunken Row 22-26, Lampmire 29-33, Blackmaw Reach 29-33, South Sink 29-33, Rotwood 36-40
- **Stormcrest**: Mast Slopes 16-18, Wethertop 16-18, Sparkfields 22-26, Galecrest Shoulder 22-26, Ravock Crags 22-26, Sky Road Heights 29-33, The Anvil 44-48
- **Frostveil**: Cairn Fields 29-33, Bluepine Hollow 29-33, Still Cascade 36-40, Whitebacks 36-40, The Last Shelf 36-40, Snowhold Heights 43-47, Longdrift 43-47
- **Cinderlands**: Ember Gate Flats 29-33, Slag Run 36-40, Forge Road 36-40, Soot Terraces 43-47, Ringfire 50-54, The White Burn 54-58
- **Sunken Coast**: Westing Sands 9-11, Shell Steps 15-19, Salt Pans 15-19, Gullwrack 15-19, Breaker Shelf 15-19, Harbour Sands 22-26, Atoll Reach 29-33, Drowned Quarter 36-40
- **Hollow Deep**: Glowmouth 41-45, Organ Galleries 45-49, Stair Shelf 48-52, Blind Lake 52-56

## What the planners argued about

**Agreed from the start.** A level belongs to a place, not to a whole land. The player sees the ground's name and band before the beast. Ladder of goals: Hearthwall, Lanternford, Amberquay, Saltwell, Cinderforge.

**1. Safe roads.** Mason wanted 60 m each side of a road held at the lowest level: the complaint was a level 25 pack right beside level 5 fights. Delver: that cuts a 120 m tame ribbon through every hunting ground, and the flats beside roads are the best ones. Decision: the ground's band runs to the road; within 20 m nothing above the band's lower half; no aggressive or apex beast spawns within 30 m, and none can notice you from the road.

**2. Size of a jump.** Mason proposed at most 8 levels between neighbours, Delver 6. Decision: 6 between middles, otherwise a border you can see. Mason lowered Mast Camp and Galecrest, which made a 12 level wall north of the Vale. Ground bands were then re-levelled to hold the rule everywhere; the Hollow ring cliff is the only forced border left, and settlement bands follow the ground.

**3. Fast travel.** Mason wanted every settlement. Delver: the far lands stop being far. Decision: only between towns and cities already walked to. Camps give rest and storage, and you leave from them but never travel to them.

**4. Secrets.** Mason wanted every secret mentioned by someone. Delver: then nothing is found, only fetched. Decision: each settlement hints at two or three; the rest are never spoken of.

**5. Camps beside dungeons.** Delver wanted nothing within 150 m of a dungeon mouth except Saltwell. Mason: a nearby camp is what lets a phone player try a dungeon in ten minutes. Decision: towns and cities keep 150 m; camps may sit 60 to 150 m away. No cave mouth inside a town.

**6. Beast swapping.** Both agreed it is a fault, not map design: swap the carried party anywhere, mid fight too. Storage swap at any camp or town. Build it first.

**7. Hollow Deep.** It is level 40+ and close to the start. Decision: a visible cliff ring and a manned warden gate on the road. It warns and never locks.

**Also settled.** One capital and three cities, not a city per land. Two new ring roads so travel is not always back through the middle, and a north road from Saltwell to Cinderforge, because the old way runs through level 40 to 50 Hollow ground to reach a level 30 city. Respawn 3 to 6 minutes (6 to 8 by roads), rare beasts 20 to 30, named elites 45 to 90.

**Still to prove in play.** Camp pads in hilly Stormcrest need levelling. New ring roads are routed on the height map only and must be walked. Level bands have not been playtested. Some ground bands (Cinderlands 29 to 40) sit below today's species ranges, so those ranges must follow the ground.
