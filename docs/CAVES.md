# Caves

A cave is a list of rooms and ways in `data/caves.json`. `tools/art/bake_caves.py` carves it into one hollow shape, paints it, works out its light once for good and writes `assets/world/caves/<id>.bin`. `src/world/caves.gd` shows it, keeps its walls, fills it with beasts and looks after its chests. Caves lie on ground of their own east of the island (`at`: x 2000 or 2600, y 60, and z in steps of 400 or more, between -1500 and 1500), so everybody walks there by the same rules as outside.

All places inside are metres from the cave's own mouth: x east, z south (the way in leads north, towards smaller z), `y` the height of the floor there.

| Key | What it is |
|---|---|
| `at` | where the cave lies in the world, `[2000, 60, z]` |
| `door` | `x, z, yaw` of its mouth on the island. Yaw in degrees, the way one looks when stepping out (0 north, 90 west, 180 south). Behind the mouth the ground should rise by 2 to 5 m, before it lie flat for 10 m |
| `mouth` | the dress of the mouth, a prop: `cave_mouth` (the default, grey and mossy) or `cave_mouth_sand`, `_ice`, `_ember`, `_salt`, `_fen`, `_storm`, `_deep`, `_lake` |
| `levels`, `land` | what the beasts there are worth, and which land it belongs to |
| `look` | `stone` and `soil` colours from dark to light, `moss`, `damp` 0 to 1 (how much moss), `fog` and `sight` (metres until the fog closes), `amb` (light where no lamp reaches: never darker than about `#3a3e50`, a telephone in the sun shows nothing below that), `rough` 0.4 to 0.8, `ledge` 0.1 to 0.3 (shelves in the rock), `built` names of rooms laid in stone, `water` colour. Optional: `walls: "salt"` (level beds of salt instead of broken courses), `drop` (metres of fall within a metre and a half that one cannot walk, default 2.2), `strew` (how thick the small stones lie, default 1) |
| `rooms` | `name: [x, z, floor y, half width, half depth, height]`, with `"box"` added for a room with corners. `mouth` must be at 0, 0 |
| `ways` | `[name, half width, height, [[x, z, y], ...]]`. Every cave has `day` from the mouth to `[0, 11, 2.2]`: the light of the entrance. Ways a fight or the lens has to pass: half width 2.4 or more, height 3.8 or more. Hidden ways: 1.8 to 2.0 |
| `voids` | as rooms: they carve air and lay no floor (an open shaft) |
| `pits` | `{"edge": [[x, z], ...], "y": floor, "over": [[[[x, z], ...], half width], ...]}`: inside the edge the floor drops to `y`. The ways named under `over` cross it on their own floor. This is how a ledge gets its edge exactly where it is drawn |
| `pillars` | `[x, z, radius]`, rock left standing |
| `pools` | `[x, z, half width, half depth, how deep]` |
| `liquid` | what flows, lava or tar: `{"path": [[x, z], ...], "width": half width, "depth", "colour", "crust", "glow": 0 (tar) to 1, "light": [colour, strength, reach]}`. One point makes a round pond. Nobody can walk into it; leave a gap where a way crosses |
| `sky` | `[x, z, radius, from y, to y, streaks]`: a hole in the roof with the sky at the top, a beam of light and rain falling through |
| `spikes` | 0 to 1, how many cones hang from the roof |
| `lamps` | `[kind, x, z, height, colour, strength, reach]`. `day` and `shaft` are daylight and follow the clock; `lamp`, `ember`, `fungus` and `crystal` have a soft bloom. Put a thing that glows where a lamp is |
| `things` | `[prop, x, z, yaw, scale, lift]` (lift: metres above the floor, or `"roof"` to hang it with its top in the stone above: `root_curtain`, `drip_stone`; skipped with a warning where it would hang into people's faces), melted into the walls' mesh: they cost no draw call but cannot be moved or walked round, so keep them near the walls. Any solid prop from `assets/props` without leaves |
| `ore` | `[prop, x, z, yaw, scale]` of what can be mined or picked (a key of `World.HARVEST`); it blocks the way and grows back |
| `heart` | `[x, z, yaw]` where a task sends one; `found` says what is there: `prop`, `beast` or `person`, and the `text` or `bubble` |
| `chest`, `cache` | `[x, z, yaw]`. The chest stands in the last room behind the named beast and fills up again after three days. The cache lies behind a narrow way that is easy to miss, and gives once |
| `lairs` | `[beast, x, z, how many, 0 to 1 how deep in the span of levels, chance to be there]`. No swimmers |
| `elite` | the named beast of the last room: `id`, `name`, `level`, `x`, `z` |

The height of the floor is one number for each spot, so nothing walkable lies under anything else walkable: a spiral has to narrow as it goes down. A drop (between a ledge and a pit, say) is rock one cannot walk; the lens and what flies still pass over it (`Caves.space`, as against `Caves.room`).

What makes a good one: two or three rooms one remembers, each with a light of its own colour; a loop, so that nobody walks the same way twice; a look into a room before one is in it; quiet dark between lit places; one thing no other cave has.

    python3 tools/art/bake_caves.py cave_echo      # about 10 seconds; says which things stand in the wall, and fails
                                                             # if the chest, heart, cache, named beast, a lair or ore cannot be walked to
    tests/run.sh caves                                       # every place can be reached, everything is there

Beasts under the ground find their way with `Caves.way`; `Caves.open` says whether rock lies between two spots.
