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

## The kit (modelled, `tools/art/prop_room.py`)
Shells `room_<style>_<size>`; styles `quay`, `wood`, `salt`, `forge`; sizes inside, x by z: s 6 x 5, m 8.5 x 7, l 14 x 10 metres.
The floor lies at y = 0, the middle of the room is the origin, the door is in the middle of the front wall (-Z), 1.3 m wide;
one comes in heading +Z. Furniture `in_*`, foot and solids in `tools/world/kinds_room.json`.
