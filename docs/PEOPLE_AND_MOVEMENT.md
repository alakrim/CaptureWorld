# People and movement: what was found, what to build

Research of 24 December 2026. No outside file is in the repository yet; the sources below wait for a yes.

## Built since: movement of our own making
Everything here is ours, without outside files. Clips can still be laid over it later.
- **Skeleton** (`tools/art/human_head.py`): 25 joints; new are a spine joint, collar bones, both wrists and the balls of the feet. All seven people have it.
- **Steering** (`src/player/steering.gd`): 14 m/s² up to the run and in braking, 7.5 from the run to the sprint. The run is won in 0.40 s, the sprint in 0.70 s; a stop takes 1.0 m from the run, 2.6 m from the sprint. Turning wider than about 115 degrees above 3.2 m/s is an about-turn: plant, sink, come round, push off, 0.36 to 0.50 s.
- **Gait** (`src/player/gait.gd`): hand-set key poses for walk, run and sprint; every joint has its own timing.
- **Feet** (`src/player/footwork.gd`): a standing foot keeps its place in the world; one in the air lands where the body will need it, looked up with `Steering.peek`. Starts go off the hindmost foot, stops fall short, the boot swivels on its ball.
- **Mistake found on the way**: hips, shoulders and the shift of weight used to be mirrored against the legs. The hip went back as its leg went forward, and the body leaned away from the leg it stood on. That was a good part of the puppet look; `steps` in the tests now watches it.
- **Measured** (`tools/stride.sh out.png "r60 rb50 g20" 4 8 side`): standing feet slide under 0.1 cm a frame, 0.4 in about-turns, where the boot swivels.

## Why the Warden moves like a marionette
1. **No animation exists.** Walk, run, talk and throw are all sums of sine curves in `src/player/warden_motion.gd`. Every joint swings evenly; nothing has weight, delay or a push.
2. **Too few joints.** 15 in the body (and two for eyes and lids): a pelvis, one stiff chest, no collar bones, no toes, one wrist of two. A person's run lives in the spine, the shoulders and the ball of the foot. The recordings below have 23 without fingers, the clip libraries 53 to 65 with them.
3. **Speed without a body.** `_steer` in `src/player/player.gd` speeds up at 30 m/s² and brakes at 34: from standing to 90 % of the run in 0.17 s and 0.44 m, stopped again in 0.15 s. No start or stop can be seen in that time.
4. **No in-between.** There is no start, stop, turn on the spot or pivot, only the same cycle at another speed.

Measured on real people (100STYLE, neutral walk, run and changes): speeding up and slowing down peak at 3 to 5.6 m/s²; a start takes 0.4 to 0.85 s. They were filmed in a small room at up to 2 m/s, so this is a floor and not the goal: a game has to answer faster than a body.

## Movement: the choice

| Option | Licence | Verdict |
|---|---|---|
| **Universal Animation Library 1 and 2** (free parts: 45 and 43 clips) | CC0 | **Base set.** Run travels at 5.3 m/s (ours 5.4), sprint about 8.2. Also idle, talking, sitting, jump, roll, swimming, harvest, sowing, watering, chopping, carrying, throwing. No starts, stops, pivots. |
| **100STYLE** (100 ways to walk, recorded) | CC BY 4.0, credit needed | **Starts, stops, turns and personality**: Old, WalkingStick, Proud, Rushed, Heavyset, Strutting, HandsInPockets, Skip, Elated, StartStop. |
| **Kimodo** (text to motion, NVIDIA) | SOMA and G1 models: commercial use allowed, no claim on what they make. The SMPL-X model is for research only | **Later, for gaps**: gestures of a trade, pivots at full speed. Up to 10 s a clip, 30 frames a second, 30 joints. About 17 GB of graphics memory, or under 3 GB with the text part on the processor. Not tried yet. |
| Mixamo | free inside a finished game, raw files may not be passed on | No: this repository is public. |
| BONES-SEED, LaFAN1, SFU recordings | no passing on, or not commercial | No. |
| Motion matching add-ons for Godot | MIT (the older one) | Not now: needs hours of recordings, is unfinished, and nothing was found on phones or browsers. The steps below give most of the look at a small part of the cost. |
| Our own sines | ours | Stay for climbing, gliding, riding, and as a layer on top (breath, lean, look). |

### What to build
1. **One new skeleton for everybody**, Warden and townsfolk: hips, three spine joints, neck, head, collar bones, arms, wrists, legs, ankles, toes, thumb and mitten: about 28 joints. Clips are fitted once with Godot's humanoid profile and then serve everyone.
2. **Steering with weight.** Values to begin with, to be tuned by hand:

| | now | first try |
|---|---|---|
| speeding up / braking | 30 / 34 m/s² | 12 / 13 m/s² |
| standing to 90 % of the run | 0.17 s | about 0.40 s |
| run to standing | 0.15 s, 0.4 m | about 0.40 s, 1.1 m |
| speeding up | full force at once | eases in, braking stays even |
| turning the body | follows at a fixed rate | S-shaped, about the same time for any angle |
| about-turn above 3 m/s | brakes, then turns | **pivot**: plant the outer foot, sink, push off; about 0.3 s |

   The answer to the thumb must not wait: lean, shoulders and the first step begin in the first two frames while the speed builds up.
3. **A set of states**: idle, start (ahead, left, right, about), walk-run-sprint mixed by speed with the feet in step, stop (left or right foot), pivot, turn on the spot, jump, soft and hard landing. Changes fade by inertia instead of cross-fading.
4. **Feet**: the clip plays at the speed really travelled (within 15 %, the rest by a longer stride), stops are timed by the distance left, and our planted feet with leg IK stay as the last step. Godot 4.6 has `TwoBoneIK3D`, `LookAtModifier3D` for head and eyes and `SpringBoneSimulator3D` for hair, scarf and satchel.
5. **Check**: `tools/play.sh out.jpg drive` prints foot slide; film walk, start, stop, pivot from the side beside today's version. All tests stay green, and jump lengths, dodges and escapes from beasts are measured again, because slower starts make fights harder.

## People: the choice
Five villagers and two Wardens are sculpted one by one in code (`tools/art/build_humans.py`), and all share one stamped face. A capital, three cities and four towns need well over a hundred.

| Option | Licence | Verdict |
|---|---|---|
| **MakeHuman base body** (in the MPFB package) | body, sliders and rigs CC0, only its program code GPL | **Base.** One mesh, 1258 shape files (age, build, weight, nose, jaw, eyes) and 34 expression sliders among them, ready skin weights, clothing shells that follow every body. |
| Universal Base Characters and Outfits | CC0; free part: 2 bodies, 5 hairstyles, 2 outfits, the rest is paid | Good work, but heroic and muscular, far from our picture. Perhaps single parts. |
| VRoid, Character Creator and the like | allowed, but worked by hand in a window | No: not made for quantity. |
| Text or picture to 3D (TRELLIS.2 is MIT; Hunyuan3D shuts out the EU, UK and South Korea) | mixed | Hats, tools, stalls perhaps. Not people: every result has another mesh, so faces, clothes and movements cannot be shared. |
| Sculpting each in code, as now | ours | No longer for bodies and faces; our hair, cloth and paint tools stay in use. |

A trial (`tools/trials/folk.py`) turned eight short recipes into eight different people in 1.5 seconds. Hair, beards and clothes in it are crude stand-ins, and at 31,000 triangles each they are three times too heavy.

### What to build
1. **The people maker**: body and sliders, then *our look* on top (larger head and eyes, small nose, soft folds, painted cheeks and brows). One recipe is about a dozen numbers in `data/people.json`; the same recipe always gives the same person.
2. **A wardrobe**: 14 hairstyles, 6 beards, 10 tops, 6 trousers and skirts, 4 shoes, 12 hats and tools, in palettes for each land, so a Frostveil crowd differs from a dune market.
3. **Named and unnamed**: named people get a recipe by hand, a voice (`src/core/voices.gd`) and a walk of their own; passers-by are drawn from the land's palette.
4. **Faces that live**: blinking, looking, talking and six moods from the expression sliders.
5. **Phones**: at most 9,000 triangles near and 2,500 far, one material and one texture sheet each. Only what a town needs is loaded.
6. **Order**: the Warden and the five of Hearthwall first, beside today's versions for a decision, then Fork Camp and Lanternford.

## Sources
- Universal Animation Library 1: https://opengameart.org/content/universal-animation-library (zip sha256 18ff1a72…3ac2); 2: https://opengameart.org/content/universal-animation-library-2 (ec0e40d6…9217)
- 100STYLE by Ian Mason: https://zenodo.org/records/8127870 ; `tools/trials/zip_part.py` fetches single styles out of the large file
- MPFB 2.0.18: https://extensions.blender.org/add-ons/mpfb/ (c075b3e9…2dad); licence: https://static.makehumancommunity.org/about/license.html
- Kimodo: https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1
- How a movement model gets its weight: https://theorangeduck.com/page/new-movement-model and https://theorangeduck.com/page/code-vs-data-driven-displacement
- IK in Godot 4.6: https://godotengine.org/releases/4.6/

## The trials
`tools/trials/` holds only our own code. `film.sh` films the running game with library clips on the Warden (`LIBGLB=` the clip file, `NOW=1` for today's movement); `folk.py` makes the eight people (`HUMAN=` the unpacked package); `bvh.py` measures speed and braking in recordings.
