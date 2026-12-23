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
- The hunt: what flees has five to seven seconds of breath, then stands winded and is easier to hold. The plate shows the breath, guests of a shared world see the same.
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

## First thing next session
Both come from the owner playing the game and go before everything under "Still open".

**1. The people are still off, too thin above all.**
- Every person is built by `tools/art/build_humans.py` on one skeleton: arms and hands from line 257, legs from 284, trunk from 322. Only `bulk` widens them, and only the smith uses it, so fix the shared body first and the looks after.
- Compare the Warden with `docs/art/style_reference.jpg` side by side, from behind, from the side and from the front: shoulder and hip width, thickness of upper arm, forearm, thigh and calf, neck, size of the head against the body, fall of the cloth, stance.
- Then give each villager a build of their own instead of the same body in other clothes.
- Check that the hands still meet the holds (climb), the saddle (ride) and the pack straps afterwards.

**2. The eyes of the beasts do not fit them, on any of them.**
- Nearly all share one kind: a large white disc, a big round iris and a heavy brow, laid on the head like a sticker. It comes from `tools/art/faces.py` `eye()` line 35, and from own versions in `sculpt.py`, `grove.py` `almond()`, `hand6.py` `stalk_eyes()` and `hand8.py` `eyes_flat()`.
- Wanted: eyes that belong to the animal. Set into a socket with lids that follow the skull, sized and placed by kind (hunter forward, grazer at the side, small and dark for the burrowers, many or slit where it suits), less white, one clean light in them, a colour from the beast's own palette. Flora-Grazor and Ignis in the reference show the tone.
- Try it on about eight very different beasts first and show the owner, before all 152 are done. Blinking and mood (`eyes` bone, lids) must keep working, and portraits, heads and shapes are made again after.

## Still open
1. **World**: the border of Vale and Stormcrest at (-144,-128) draws 442k triangles at medium, over the limit of 420k; blue patches on Frostveil's cliffs; Gloomfen's paths, the viaduct's pillars, the icefall, the rock walls of the Cinderlands.
2. **Beasts**: no beast of the first builder is left untouched; the next pass goes by a contact sheet of all 152. Lumlet half sunk has not been looked at. Beasts at your side crowd the buttons on the right. All three first beasts now have three stages (Cisternel and Granavel were added, 152 beasts).
3. **Budget**: near-oak stands at 393k and the village at 385k of 420k triangles at medium (`tools/play.sh out.jpg budget`). `tools/phone_cost.sh` measures a phone's picture.
4. **First steps**: `tools/newcomer.sh outdir 9` plays the first minutes with stick and buttons only and writes down where it gets stuck; a real stranger has not played yet.
5. **Real devices**: frame rate, pinch and the on-screen keyboard have not been tried on a phone; no iOS build yet. Nobody has listened to the capture sounds, the panting or the hunting drums.
6. Windows and Linux builds are old; rebuild them before anyone plays on a computer or handheld.

## Things to know
- After beasts were rebuilt and imported, run `tools/shapes.sh`; a test fails otherwise.
- `tools/validate_data.py` reads every data file, not only the beasts, and `tests/run.sh` ends with an error when any group failed. After `tools/check.sh` has passed, `COMPILED=1 tests/run.sh ...` saves its twenty seconds.
- The fight test draws moves at random and judges Ignis only against its equals three levels below (about nine of ten won); Gustle, Jerrakan and Tumbarok are stronger by birth.
