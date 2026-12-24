# Caves

A cave is a list of rooms and ways in `data/caves.json`. `tools/art/bake_caves.py` carves it into one hollow shape, paints it, works out its light once for good and writes `assets/world/caves/<id>.bin`. `src/world/caves.gd` shows it, keeps its walls, fills it with beasts and looks after its chests. Caves lie on ground of their own east of the island (`at`: x 2000, y 60, and z in steps of 400 or more, between -1500 and 1500), so everybody walks there by the same rules as outside.

All places inside are metres from the cave's own mouth: x east, z south (the way in leads north, towards smaller z), `y` the height of the floor there.

| Key | What it is |
|---|---|
| `at` | where the cave lies in the world, `[2000, 60, z]` |
| `door` | `x, z, yaw` of its mouth on the island. Yaw in degrees, the way one looks when stepping out (0 north, 90 west, 180 south). Behind the mouth the ground should rise by 2 to 5 m, before it lie flat for 10 m |
| `levels`, `land` | what the beasts there are worth, and which land it belongs to |
| `look` | `stone` and `soil` colours from dark to light, `moss`, `damp` 0 to 1 (how much moss), `fog` and `sight` (metres until the fog closes), `amb` (light where no lamp reaches: never darker than about `#3a3e50`, a telephone in the sun shows nothing below that), `rough` 0.4 to 0.8, `ledge` 0.1 to 0.3 (shelves in the rock), `built` names of rooms laid in stone, `water` colour |
| `rooms` | `name: [x, z, floor y, half width, half depth, height]`, with `"box"` added for a room with corners. `mouth` must be at 0, 0 |
| `ways` | `[name, half width, height, [[x, z, y], ...]]`. Every cave has `day` from the mouth to `[0, 11, 2.2]`: the light of the entrance. Ways a fight or the lens has to pass: half width 2.4 or more, height 3.8 or more. Hidden ways: 1.8 to 2.0 |
| `pillars` | `[x, z, radius]`, rock left standing |
| `pools` | `[x, z, half width, half depth, how deep]` |
| `spikes` | 0 to 1, how many cones hang from the roof |
| `lamps` | `[kind, x, z, height, colour, strength, reach]`. `day` and `shaft` are daylight and follow the clock; `lamp`, `ember`, `fungus` and `crystal` have a soft bloom. Put a thing that glows where a lamp is |
| `things` | `[prop, x, z, yaw, scale]`, melted into the walls' mesh: they cost no draw call but cannot be moved or walked round, so keep them near the walls. Any solid prop from `assets/props` without leaves |
| `ore` | `[prop, x, z, yaw, scale]` of what can be mined or picked (a key of `World.HARVEST`); it blocks the way and grows back |
| `heart` | `[x, z, yaw]` where a task sends one; `found` says what is there: `prop`, `beast` or `person`, and the `text` or `bubble` |
| `chest`, `cache` | `[x, z, yaw]`. The chest stands in the last room behind the named beast and fills up again after three days. The cache lies behind a narrow way that is easy to miss, and gives once |
| `lairs` | `[beast, x, z, how many, 0 to 1 how deep in the span of levels, chance to be there]`. No swimmers |
| `elite` | the named beast of the last room: `id`, `name`, `level`, `x`, `z` |

What makes a good one: two or three rooms one remembers, each with a light of its own colour; a loop, so that nobody walks the same way twice; a look into a room before one is in it; quiet dark between lit places; one thing no other cave has.

    python3 tools/art/bake_caves.py cave_echo      # about 10 seconds; says which things stand in the wall
    tests/run.sh caves                                       # every place can be reached, everything is there

Beasts under the ground find their way with `Caves.way`; `Caves.open` says whether rock lies between two spots.
