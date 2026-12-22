# Where the polish pass stands

The goal is the picture in `docs/art/style_reference.jpg`. Compare with `tools/play.sh out.jpg poster 95,262,-0.7`.

## In the game
- Meadow of short turf with stands of tall grass and flower drifts; people and beasts cast a dark pool into it. Hollow Deep has its own glowing meadow.
- Trees in separate sunlit clumps with boughs and sky between, round leafy bushes, snow pines and palms to match; stones, bushes and lone trees dot the middle distance.
- Cliffs of one painted stone in big leaning masses. The Warden climbs them hand over hand for stamina and vaults over the brow; the lens stays out of the stone.
- Movement: own steering with quick starts, hard stops and skids, walk or run by how far the stick is pushed, short and long jumps. Feet are planted in the world and roll from heel to toe (`src/player/warden_motion.gd`; measure slide with the `drive` scenario of `tools/play.sh`). Beasts plant their feet as well.
- The lens sits closer, follows softly and drifts round behind a runner when nobody touches it.
- One wind for grass, trees, cloth, smoke and dust (`src/world/wind.gd`, `shaders/wind.gdshaderinc`), painted wind lines, dust, prints and splashes from running feet.
- Swimmers sit in the water and leave rings. Nights have stars, silver-edged clouds and fireflies. Far ranges fade into a calm blue haze.
- The Warden rebuilt after the reference (both looks), and 86 of the 150 beasts redrawn by hand (`tools/art/hero.py`, `tools/art/hand*.py`). Riders sit on the back, or hang on piggyback behind tall mounts.
- Villagers follow a daily routine; Osk the carter comes on foot on day 2 and every third day after (`data/trades.json`). Companions can be named.
- Fights stay in view: the camera steps around trunks, obstacles thin out, rings and arrows mark danger.
- Score, sounds and ambience; over-the-shoulder talks; a calm HUD that shows moves only in a fight.
- A new Warden is led by one hint at a time (`src/core/guide.gd`, `src/ui/hint_view.gd`), kept in the save and switchable; markers lead the way until the first task is done. Controller sticks and in-game buttons work, menus do not yet.

## Still open
1. **Stone close up**: ledges beside a climber are paper-thin, jagged shadow borders in places.
2. **Beasts, next in line**: ysmirel, pyrrhion against eldroot, khazrun; mirrit, miravel, palefin; the four bugs zappeg, sootick, pumiro, obsidune at small size. Then a motion pass on everything redrawn (grimharn needs a real sit, floestoke's belly hangs in sleep), and the ten weakest of the 64 still generated. From behind, the riders of oculmere and prismarch are hidden.
3. **The other lands**: Dunes, Cinderlands, Whisperwood, Mirror Lakes and Gloomfen have shapes and ground of their own; Stormcrest, Frostveil, Sunken Coast and Hollow Deep are next. Some landmarks are still hidden from camps and paths.
4. **First steps** were checked in staged scenes, not in ten real minutes of play by a stranger.
5. **Real devices**: frame rate and the on-screen keyboard have not been tried on a phone; no iOS build yet.
6. Windows and Linux builds are old; rebuild them before anyone plays on a computer or handheld.

## Things to know
- After beasts were rebuilt and imported, run `tools/shapes.sh`; a test fails otherwise.
- The fight test draws moves at random. The true odds against foes three levels weaker are about 60%, so a poor first round is followed by two more and all 21 bouts are judged together.
