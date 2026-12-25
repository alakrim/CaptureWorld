# The big cities: areas of their own, with houses you can enter

Amberquay, Lanternford, Saltwell and Cinderforge. Towns and camps stay as they are, part of the open land.

## Why
Standing in a city, a third of what is drawn is land outside it: ground, grass, rocks, trees, water (110k to 160k of
370k to 420k triangles), and scripts for beasts and grass nobody sees. Let go of that and the city may be finer and fuller
at the same cost, and houses can have an inside.

## In and out
- One node, `City` (`src/world/city.gd`), knows the city the Warden is in: `City.here` (a town, or empty).
- A city is where it always was: same coordinates, same chart, tasks, friends and saves. No second map.
- `data/towns.json` gives each big city a `ring` (the line of its walls, or the water's edge, as points round it).
  In: inside the ring and less than 14 m above the ground. Out: 3 m beyond the ring, or more than 16 m up.
  So it works on foot, in the saddle, on the wing, by signpost, and after loading a journey inside.
- Crossing it is a short dip of the picture (`main.dip`), never more than half a second on a phone. The heavy part is
  made ready while the Warden is still walking up to the gate (from 60 m), a little a frame.

## Inside
Let go: the grass (`meadow`), wild beasts and their spawning, the land beyond 40 m outside the ring in all but its coarsest
shape, trees, rocks and finds out there, other towns. The companion, birds, weather, sky, sea and the far hills stay: over a
wall one still sees that the city lies in a land.
Comes in: `data/cities/<id>.json`, laid like `parts` of a town: goods, plants, lines, furniture before the doors, more
strangers (their share doubled), shapes that stay fine for longer, lights.
Aim: at most 380k triangles and 420 draw calls in any street at Medium, script time no higher than before.

## From outside
The city is drawn as now, in its light shapes. Nothing of `data/cities` exists out there.

## Rooms
- A door that opens has a room: `data/rooms.json`, one entry each:
  `{"id", "town", "door": n, "style", "size": "s|m|l", "name", "things": [[kind, x, z, yaw], ...], "folk": {id: [x, z, yaw, work]}, "uses": [[use, x, z], ...], "find": {...}}`
- Rooms stand far in the east beside the caves, one at a time in memory. Going through a door is the same short dip.
  `Game.indoors` is true; no riding, no fighting, no building. The companion comes along if its radius is under 0.8 m, else it waits at the door.
- The walls are drawn from inside only, there is no ceiling: the lens stands outside the room and looks in over the near
  wall, 6.5 m away, looking down 35 to 60 degrees, turning freely. It is never pushed in by walls.
- Folk who are at home (at night, or in the rain) are really in there and talk to you. A shop's keeper trades at the counter.
- What one can do in a room: rest in a bed till morning (inn, own house), cook at a stove, craft at a bench, read a book or a
  letter (a line or two, in the voice of who lives there), open a chest once, look into the records in the hall.
- A door without a room says who lives there and that nobody opens. No door does nothing.

## The kit (modelled: `tools/art/prop_room.py` the shells, `tools/art/prop_inside.py` the furniture)
- Shells `room_<style>_<size>`; styles `quay`, `wood`, `salt`, `forge`; inside, x by z: s 6 x 5, m 8.5 x 7, l 14 x 10 metres.
  Floor y = 0, the middle of the room is the origin, the door in the middle of the front wall (-Z), 1.3 m wide, seen with
  its step and mat from above; one comes in heading +Z. One mesh, one draw call, 1300 to 7400 triangles.
- `shaders/room.gdshader`: every wall knows its number and folds away while the lens is behind it; set `room_half` (half
  the inner size, x and z). Furniture uses the usual prop material. What hangs (`wall` in the measurements) must be hidden
  by the code together with its wall: when the lens is beyond that wall's line.
- 38 pieces `in_*`, 75 to 3100 triangles. Measurements, solids, what one can do there: `tools/world/kinds_room.json`.
- `tools/world/rooms.py` writes `data/rooms.json` and checks that nothing overlaps, stands before the door or cannot be
  reached. `tools/room_sheet.sh out.png dry_berth:15:42:11` shows a room as the game's lens sees it; `light()` in
  `src/tools/room_sheet.gd` holds the light to use in the game.
- The first four rooms (the inn, a diver's home, a shop, the Hall of Records in Amberquay) are the yardstick for the rest.

## How rooms work in the game (`src/world/rooms.gd`, test `rooms`)
- Room number n stands at x = 3060 + 60 (n mod 16), z = 60 (n / 16 - 4), floor 40; its number may change, saves keep the id.
  `Caves` hands on every question about floor, walls and light beyond x = 3000, so walking, talking and saving are the same.
- The town outside stays loaded and awake. Whatever asks "which town, which city is this" must ask with `Rooms.on_map(p)`,
  the spot before the door.
- `door` is counted as `house` in a town's `folk` (parts whose kind has a `door`, in the order of `data/towns.json`), so
  somebody whose `house` it is needs the room. `Rooms` finds them there at night; by day they are at work.
- An entry may have: `folk` {id: [x, z, yaw, work]}; `guests` [[x, z, yaw, work, trade]] (strangers: all of them by day,
  every other one at night and only with `late`); `inn` (its beds give rest); `keeper` (who trades over the counter, while in);
  `texts` {piece: [title, line, line ...]} (one line at a time, anything in the room can carry one); `find` {item: count}
  (once, in a chest).
- Stove and hearth count as a campfire, a workbench as a workbench. A beast broader than 0.85 m waits outside.
- A picture of a room as played: `tools/play.sh out.jpg room <id> [clock] [x,z,yaw,pitch] [clean|door]`.
