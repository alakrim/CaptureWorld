# Where the polish pass stands

The goal is the picture in `docs/art/style_reference.jpg`. Compare with `tools/play.sh out.jpg poster 95,262,-0.7`.

## In the game
- Ten houses can be entered (`src/world/rooms.gd`, `data/rooms.json`): six in Hearthwall, one of them the Warden's own, four in Amberquay. People are home at night; one can rest, cook, craft, read, trade.
- Amberquay, Lanternford and Saltwell are areas of their own (`src/world/city.gd`): inside the ring the land far out is let go, finer things and more people come in.
- A benchmark in the settings runs thirteen scenes from calm to busy, then the wood eight times with something left out each time (sharpness, grass, shadows, interface, beasts, order of painting, held at 30), so that one sees what holds a device back. Every frame is split into scripts, late work, drawing and waiting; long stops are listed with their cause under "Copy" (`src/ui/bench.gd`).
- The ground is painted by one of seven recipes, by what a tile can show (`World.ground_of`, `shaders/terrain_body.gdshaderinc`, `tools/art/bake_kinds.py`); cliffs, far cliffs and boulders have one each. What a shader costs on a phone's chip: `tools/adreno/shade.sh`.
- Aim holds the next beast and sends the companion at once; a second button beside it lets go and calls it back (`aim`, `unaim` in `src/main.gd`; Q and Z, LB and LB held).
- The Warden and all beasts not quick by nature go about an eighth slower (`Steering`, `Beast.pace_of`).
- Nothing outruns a slow companion for good: each flight is shorter than the one before, flyers come down as they tire, and a companion strikes with whatever carries that far (tests `hunt_*`, `willing_*`).
- A phone starts on the detail its graphics chip can bear, holds 60 frames a second (or 30, or no limit: Options) and gives up sharpness only where that helps (`first_quality`, `steady` in `src/core/game.gd`).
- The first start warms every shader behind the title ("Waking the island…"; `src/world/warmup.gd`), so that nothing is built in the middle of play; people are sewn beside the game; the interface is drawn from one sheet in 5 to 9 draw calls; the land rests under the open journal. State, open steps and what was tried and left out: `docs/PERFORMANCE_PLAN.md`. Tools: `tools/programs.sh` (shaders built late), `tools/cpuprof.sh` (script time), `tools/hud_draws.sh`, `tools/play.sh out.jpg cast` (triangles of the Warden and the companion).
- Not taken in yet: `docs/pending/README.md`.
- Every spot of the island belongs to one of 70 hunting grounds with levels and beasts of its own (`data/zones.json`, `src/world/atlas.gd`); hunted grounds thin out and fill again. A round chart in the corner shows roads, beasts and levels (`src/ui/hud_map.gd`), the map shows all grounds.
- The other beasts of the party stand as small faces at the edge: a tap (keys 5 to 8, or Y held on a controller, which takes the next one) changes them, in a fight too (`swap` in `src/main.gd`).
- Trees, bushes and flowers fade in over their distant shapes instead of growing out of the ground (`soft` in `shaders/prop_body.gdshaderinc`).
- Everybody in the village speaks in a way of their own (`src/core/voices.gd`), and the beast book is written by five of them.
- Meadow of short turf with stands of tall grass and flower drifts; people and beasts cast a dark pool into it. Hollow Deep has its own glowing meadow.
- Trees in separate sunlit clumps with boughs and sky between, round leafy bushes, snow pines and palms to match; stones, bushes and lone trees dot the middle distance.
- Cliffs of one painted stone in big leaning masses. The Warden climbs them by hand and foot: every limb takes a hold in the stone as it really stands out (`tools/art/cliff_relief.py`), one can hang, climb down or along, leap up, push off, and stand on ledges.
- Movement: steering with weight (`src/player/steering.gd`), walk or run by how far the stick is pushed, about-turns on a planted foot, short and long jumps. Steps look ahead and stand in the world (`footwork.gd`), key poses in `gait.gd`, everything else on top in `warden_motion.gd`; look at it with `tools/stride.sh`, in the world with the `drive` scenario of `tools/play.sh`. Beasts plant their feet as well.
- The lens sits closer, follows softly and drifts round behind a runner when nobody touches it. It tips with the slope it looks along, and grass between lens and Warden stays below the shins.
- One wind for grass, trees, cloth, smoke and dust (`src/world/wind.gd`, `shaders/wind.gdshaderinc`), painted wind lines, dust, prints and splashes from running feet.
- Gusts cross the meadow as a light band and lean the crowns; cloud shadows sail with them. Each land has small life of its own (whirling leaves, seeds, butterflies, embers, motes, cat's paws on water). Film motion with `tools/gust.sh`, which renders every frame; strips made by `tools/play.sh` hold the shader clock still.
- 27 more beasts redrawn after the look-alikes were sorted out; all ten lands have their own shapes, ground and landmark sizes.
- Swimmers sit in the water and leave rings. Nights have stars, silver-edged clouds and fireflies. Far ranges fade into a calm blue haze.
- The Warden rebuilt after the reference (both looks), and more than 90 of the 150 beasts redrawn by hand (`tools/art/hero.py`, `tools/art/hand*.py`). Riders sit on the back, or hang on piggyback behind tall mounts.
- Villagers follow a daily routine; Osk the carter comes on foot on day 2 and every third day after (`data/trades.json`). Companions can be named.
- Fights stay in view: with a companion out the lens goes over to the duel (`_duel_lens` in `src/player/player.gd`): fifty degrees beside the line to the foe, both beasts large in the middle, the Warden ready at the left; next to cliffs it looks for the free side. Obstacles thin out, rings and arrows mark danger. Film it with `tools/fightfilm.sh`, or any foe anywhere with `tools/play.sh out.jpg duel <beast> x,z,yaw`.
- The capture has a quickening heart, a tone that climbs with the ring, and a held breath before it is decided.
- Water has a pale strand, clear shallows, a lip of foam and painted sky; rain leaves puddles.
- Score, sounds and ambience; over-the-shoulder talks; a calm HUD that shows moves only in a fight.
- The hunt: what flees has five to seven seconds of breath, then turns at bay, winded and at half its speed, and is easier to hold. The plate shows the breath, guests of a shared world see the same.
- Herds behave like their kind (`_kin` in `src/beasts/beast.gd`): the mild and shy scatter when one is hit, packs send one helper at first and more as the Warden grows. The wild hits softer until Warden level ten (`Combat.wild_edge`). All three first beasts win most first fights (`tests/run.sh first`).
- When no beast can stand, a marker leads to the nearest fire and the portrait sleeps.
- The big moments (a new shape, a new friend, a new level) take the lens for two to four seconds (`src/ui/moments.gd`); a tap skips them.
- The lens stays out of rock and looks for a freer side when a wall is at the back (`tests/run.sh lens` looks four ways from forty cliff feet, with and without a foe). Its distance is a setting, a pinch or the mouse wheel; left-handed play mirrors buttons and fights.
- A new Warden is led by one hint at a time (`src/core/guide.gd`, `src/ui/hint_view.gd`), kept in the save and switchable; markers lead the way through the first two tasks: missing goods, flat ground, the bench, the first beast. Controllers and arrow keys work everywhere, menus included.

- Every beast has a signature trait (`src/beasts/traits.gd`), and what the pages say it likes, hates and where it lives is asked of the world (`src/beasts/nature.gd`). Diggers wait half buried or run under the ground. The ten echoes have a last move of their own. The sums are in `docs/DESIGN.md`.
- Echoes return after three days, so Firstborn shards never run out; levels between chapters are earned in about 45 bonds and fights.
- The Warden vaults low walls with one hand; a mount moves its own legs under the rider; a lantern lights itself at night.
- Stone, props, beasts and people are drawn without discard unless they must dither, for phones that skip hidden pixels.
- Picture mode, a camp grid with filters, likes that light up when they hold, tonic at hand in a fight, controller in the bonding.

## The eyes of the beasts, redrawn
- `tools/art/eyes.py` holds them: eleven kinds for beasts (bead, almond, bird, soft, facet, gold, glow, dew, fish, lone, doll) and one for people, set into the head on a smooth bowl. The table `EYES` has one line per beast; the head of the file says which kind belongs to which sort of animal.
- A closed lid lies behind each eye on the bone `lids` and takes the pattern of the coat around it, so blinking and sleeping show a real shut eye. Stone and wood (`stone=1`) have no lid; their light goes out.
- Eyes on stalks are drawn with `eyes.ball`. Not in the table on purpose: the Ignis line, Pyrrhion, Umbrant and Noctael (eyes of their own), Bramlet, Flora-Grazor, Ysmirel and Palefin (always shut).
- To change one: edit its line, then `tools/art/build_beasts.py <ids>`, import, `tools/shapes.sh`, and the head icons (`src/tools/heads.gd`; `HEADS_SHUT=1` shows them asleep, `HEADS_DIR` writes elsewhere).

## The people, rebuilt
- `tools/art/build_humans.py` builds the body, `tools/art/human_head.py` the head, hair and beard. `BUILD` is the common figure and `build=dict(...)` gives each person their own; all numbers are factors on width, so making everybody stouter is one line.
- The Warden now stands slightly broader than the figure in `docs/art/style_reference.jpg` at the same height.
- Look at people with `SPAN=.62 EYE=1.58 tools/sheet.sh out.png 4 warden@180 ...`; `SHUT=1` closes their eyes.

## The island, as it stands
| Place | x, z | What is there |
|---|---|---|
| Fork Camp, Hollybank, Ringward Gate | 168,203 · 338,467 · 324,-48 | the first camps |
| Lanternford | 628,503 | first city, lamps and timber houses |
| Reedholm | -532,320 | town on decks over the lake; lures that call rare beasts |
| Ferry Cross, Osier Halt, Shell Steps, Tidewatch | -786,284 · -410,752 · 80,846 · 561,925 | camps with board, signpost and people |
| Amberquay | 124,1176 | the harbour capital: dug basin (`dig`), stone ways (`paved`), 39 houses, seven people |
| Trial ring | 190,1240 | eight rank trials (`src/world/trials.gd`, `data/trials.json`); a rank counts as one more level when a bond is offered |
| Saltwell | 1075,110 | walled oasis city of the dunes: two gates, wall, lanes between house blocks, deep well and domed hall, market under sails, salt pans (`tools/world/saltwell.py`) |
| Rib Camp | 902,262 | water stop under the great ribs |
| Dune altar | 1215,240 | moved to make room for Saltwell; the road ends at the city gate |
| Coast altar, The Grey Heron, Gull Pool | 40,1285 · -14,1316 · 188,1354 | moved to make room for the city |

Twelve caves with mouths that fit their land (`docs/CAVES.md`), forty finds, two ruins, 32 tasks from the townsfolk.
The towns are laid out by the scripts in `tools/world/` (run one, then `tools/art/bake_world.py`, then import).

## Next up
1. **Trials** are weighed (`trials_worth`: one in three at the asked level, about three in four four levels above, by eight fights each, so rough).
2. **Benchmark**: Settings, then Picture, then Benchmark plays thirteen scenes, calm to busy, and shows frames a second, the slowest one in a hundred, scripts, drawing, triangles and draw calls; the last ten runs are kept to compare. `tools/bench.sh` runs the same without a phone (there only triangles, draw calls, script time and memory mean something).
3. **Next places**: Stiltmoor and Galecrest, then Cinderforge, Snowhold and four camps. Saltwell from outside the salt gate draws about 465k triangles (gate, square, market are under 420k).
4. **People of those ten places**: a list of 44 characters is in `docs/world/people_next.md`; lines, tasks and looks are not written, and the services in the list are unchecked.
5. **Play it**: nobody has walked these towns, caves and trials with a finger on a phone yet. The web and Android builds are older than this work and have to be made again.
6. **Outside files** for movement and bodies (`docs/PEOPLE_AND_MOVEMENT.md`) only after the player's yes.
7. **Text**: item, move and trait descriptions still have one voice.

## Still open
1. **World**: the border of Vale and Stormcrest at (-144,-128) draws 458k triangles at medium (479k with beasts), over the limit of 420k; Whisperwood (600,420) 300k (342k with beasts).
2. **Beasts**: Lumlet half sunk, the rider hidden behind Orrowen's tree.
3. **First steps**: `tools/newcomer.sh outdir 9` plays the first minutes with stick and buttons only and writes down where it gets stuck.
4. **Real devices**: frame rate, pinch and the on-screen keyboard have not been measured on a phone; no iOS build yet.
5. Windows and Linux builds are old; rebuild them before anyone plays on a computer or handheld.

## Things to know
- After beasts were rebuilt and imported, run `tools/shapes.sh`; a test fails otherwise.
- `tools/validate_data.py` reads every data file, not only the beasts, and `tests/run.sh` ends with an error when any group failed. After `tools/check.sh` has passed, `COMPILED=1 tests/run.sh ...` saves its twenty seconds.
- The fight test draws moves at random and judges Ignis only against its equals three levels below (about nine of ten won); Gustle, Jerrakan and Tumbarok are stronger by birth.
