# Where the polish pass stands

The goal is the picture in `docs/art/style_reference.jpg`. Compare with `tools/play.sh out.jpg poster 95,262,-0.7`.

## In the game
- Meadow of short turf with stands of tall grass and flower drifts; people and beasts cast a dark pool into it. Hollow Deep has its own glowing meadow.
- Trees in separate sunlit clumps with boughs and sky between, round leafy bushes, snow pines and palms to match; stones, bushes and lone trees dot the middle distance.
- Cliffs of one painted stone in big leaning masses. The Warden climbs them by hand and foot: every limb takes a hold in the stone as it really stands out (`tools/art/cliff_relief.py`), one can hang, climb down or along, leap up, push off, and stand on ledges.
- Movement: own steering with quick starts, hard stops and skids, walk or run by how far the stick is pushed, short and long jumps. Feet are planted in the world and roll from heel to toe (`src/player/warden_motion.gd`; measure slide with the `drive` scenario of `tools/play.sh`). Beasts plant their feet as well.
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
- A new Warden is led by one hint at a time (`src/core/guide.gd`, `src/ui/hint_view.gd`), kept in the save and switchable; markers lead the way until the first task is done. Controller sticks and in-game buttons work, menus do not yet.

## Still open
1. **World**: the lake shores and the coast's grass lag behind the meadow; the strand is painted by height and so shows up away from water; steep shores end abruptly.
2. **Beasts**: fifteen are still weak or too alike and are being redrawn in groups of five: gelipeep, gustle, ashmaw, blorp, atollar, skulkrab, zappeg, prickwin, grimharn, vexulon, paddon, squeel, vantorix, zallus, sandrel.
3. **Budget**: `tools/play.sh out.jpg budget` reads the world alone (repeatable) and with beasts; near-oak stands at 410k and the village at 405k of 420k. `tools/phone_cost.sh` measures a phone's picture.
4. **First steps** were checked in staged scenes, not in ten real minutes of play by a stranger.
5. **Real devices**: frame rate and the on-screen keyboard have not been tried on a phone; no iOS build yet. Nobody has listened to the capture sounds on a phone speaker.
6. Windows and Linux builds are old; rebuild them before anyone plays on a computer or handheld.

## Things to know
- After beasts were rebuilt and imported, run `tools/shapes.sh`; a test fails otherwise.
- The fight test draws moves at random. The true odds against foes three levels weaker are about 60%, so a poor first round is followed by two more and all 21 bouts are judged together.
