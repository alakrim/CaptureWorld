# Where the polish pass stands

The goal is the picture in `docs/art/style_reference.jpg`. Compare with `tools/play.sh out.jpg poster 95,262,-0.7`.

## In the game
- Meadow of short turf with stands of tall grass and flower drifts; people and beasts cast a dark pool into it. Hollow Deep has its own glowing meadow.
- Trees in separate sunlit clumps with boughs and sky between, round leafy bushes, snow pines and palms to match; stones, bushes and lone trees dot the middle distance.
- Cliffs of one painted stone in big leaning masses. The Warden climbs them hand over hand for stamina and vaults over the brow; the lens stays out of the stone.
- Swimmers sit in the water and leave rings. Nights have stars, silver-edged clouds and fireflies. Far ranges fade into a calm blue haze.
- The Warden rebuilt after the reference (both looks), and 76 of the 150 beasts redrawn by hand (`tools/art/hero.py`, `tools/art/hand*.py`). Riders sit on the back, or hang on piggyback behind tall mounts.
- Villagers follow a daily routine; Osk the carter comes on foot on day 2 and every third day after (`data/trades.json`). Companions can be named.
- Fights stay in view: the camera steps around trunks, obstacles thin out, rings and arrows mark danger.
- Score, sounds and ambience; over-the-shoulder talks; a calm HUD that shows moves only in a fight.

## Still open
1. **Stone close up**: large flat facets, blotches and stair-step shadow borders at arm's length, where the climber sees it; ledge turf looks thin from below.
2. **Beasts**: a few look-alikes are left (small quilled animals, two octopuses, dragonflies) and some legends need more presence; then a motion pass on everything redrawn.
3. **The other nine lands** beside the Vale: middle distance and a landmark in every view, above all in Cinderlands and Sunscar Dunes.
4. **First steps**: hints for a new player, one at a time.
5. **Real devices**: frame rate and the on-screen keyboard have not been tried on a phone; no iOS build yet.

## Things to know
- After beasts were rebuilt and imported, run `tools/shapes.sh`; a test fails otherwise.
- The fight test draws moves at random. The true odds against foes three levels weaker are about 60%, so a poor first round is followed by two more and all 21 bouts are judged together.
