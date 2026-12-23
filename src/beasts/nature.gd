class_name Nature
## What a place and a moment are like: the likes and dislikes in the data, asked of the living world.
## Beasts drift towards what they like, settle where their lore says they live, and bond more or less readily for it.

const SAY := {"silence": "quiet", "shiny_things": "something bright", "warm_stones": "warm stones", "music": "music", "darkness": "the dark", "high_places": "high places", "sunlight": "sunlight",
	"wind": "wind", "rain": "rain", "shallow_water": "shallow water", "moonlight": "moonlight", "mud": "mud", "fire": "a fire", "strong_smells": "strong smells", "flowers": "flowers", "snow": "snow",
	"thunder": "thunder", "fog": "fog", "tall_grass": "tall grass", "smoke": "smoke", "cold": "the cold", "heat": "heat", "crowds": "a crowd", "loud_noise": "loud noise", "sudden_movement": "sudden movement"}

## Does this hold at `p` right now? `b` is the beast that asks, if any.
static func holds(tag: String, p: Vector3, b: Beast = null) -> bool:
	var W: World = Game.world; var E: Ecosystem = W.eco; var bio := W.biome_at(p.x, p.z); var B: Dictionary = DB.biomes[bio]; var wx := Game.weather_in(bio); var deep := int(B.get("dark", 0)) > 0
	match tag:
		"fire": return E.near_fire(p)
		"warm_stones": return E.near_fire(p) or bio == "cinderlands" or (B.temp >= 2 and not Game.is_night())
		"heat": return B.temp >= 2 and not (bio == "sunscar_dunes" and Game.is_night())
		"cold": return B.temp <= -1 and not E.near_fire(p)
		"rain": return wx in ["rain", "storm"]
		"thunder": return wx == "storm"
		"snow": return wx == "snow" or bio == "frostveil"
		"fog": return wx == "fog"
		"smoke": return wx == "ashfall" or E.near_fire(p)
		"wind": return wx in ["storm", "sandstorm"] or Wind.gust(p.x, p.z) > 0.55
		"darkness": return deep or Game.is_night()
		"moonlight": return not deep and Game.is_night() and wx in ["clear", "aurora"]
		"sunlight": return not deep and not Game.is_night() and wx == "clear"
		"high_places": return bio == "stormcrest" or W.height_at(p.x, p.z) > 24.0
		"shallow_water": return near_water(p, 5.0)
		"mud": return bio == "gloomfen" or (wx in ["rain", "storm"] and near_water(p, 5.0))
		"tall_grass": return bio in ["verdant_vale", "whisperwood"] and W.normal_at(p.x, p.z).y > 0.9 and W.site_near(p, 6.0) == ""
		"flowers": return bio in ["verdant_vale", "whisperwood"]
		"strong_smells": return bio == "gloomfen" or E.baits.any(func(q): return q.pos.distance_to(p) < 14.0)
		"crowds": return E.near(p, 13.0).size() >= 5
	var pl := E.nearest_person(p) as Player
	if pl == null or pl.global_position.distance_to(p) > 30.0: return tag == "silence"
	var c: Beast = pl.companion if is_instance_valid(pl.companion) else null
	var brawl := E.near(p, 18.0).any(func(q): return q != b and q.kind != Beast.COMPANION and q.state == "fight" and not q.dead)
	match tag:
		"silence": return not brawl and (pl.crouching or pl.speed_now < 0.6) and wx != "storm"
		"loud_noise": return brawl or wx == "storm" or pl.speed_now > 7.0
		"sudden_movement": return pl.speed_now > 7.0 or pl.roll > 0.0
		"music": return c != null and Traits.id(c) in ["charm", "toll"]
		"shiny_things": return (Game.count("lantern") > 0 and holds("darkness", p)) or Game.count("crystal") + Game.count("crystal_shard") >= 4
	return false
static func near_water(p: Vector3, r: float) -> bool:
	var W: World = Game.world
	for q in [Vector2.ZERO, Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r)]:
		var x: float = p.x + q.x; var z: float = p.z + q.y
		if W.height_at(x, z) < W.pool_level(x, z) - 0.05: return true
	return false

## Of its likes (or dislikes, with `bad`), those that hold here and now. Foods are not among them: they are bait.
static func liked(id: String, p: Vector3, bad := false, b: Beast = null) -> Array:
	return DB.beasts[id]["dislikes" if bad else "likes"].filter(func(t): return SAY.has(t) and holds(t, p, b))

## How much better one spot is than another for a beast looking for somewhere to be.
static func pull(d: Dictionary, p: Vector3) -> float:
	var s := 0.0
	for t in d.likes: if t in ["fire", "warm_stones", "shallow_water", "high_places"]: s += _place(t, p)
	for t in d.dislikes: if t in ["fire", "shallow_water", "high_places"]: s -= _place(t, p)
	return s
static func _place(t: String, p: Vector3) -> float:
	match t:
		"fire", "warm_stones": return 1.0 if Game.world.eco.near_fire(p) else 0.0
		"shallow_water": return 1.0 if near_water(p, 4.0) else 0.0
	return clampf(Game.world.height_at(p.x, p.z) / 60.0, 0.0, 1.0)

## The places named in a beast's page ("cliff ledges", "reed beds"), read as features of the land.
const WET := ["water", "pool", "shore", "bank", "lake", "river", "ford", "stream", "reed", "lily", "fall", "beach", "channel", "lagoon", "tide", "basin", "cove", "spring", "oasis", "pond", "floes", "sandbar"]
const HIGH := ["ridge", "cliff", "ledge", "crag", "spire", "summit", "high", "slope", "rim", "wind", "stack", "hill", "terrace", "face", "thermal", "nest", "scree", "tundra rise"]
const WOOD := ["tree", "bough", "trunk", "log", "grove", "root", "branch", "fern", "oak", "thicket", "bramble", "forest", "glade", "willow", "palm", "mushroom", "fungal"]
const ROCK := ["rock", "stone", "ruin", "cairn", "pillar", "crystal", "ore", "vent", "tower", "tomb", "gate", "wall", "step", "seam", "obsidian", "basalt", "gallery"]
const OPEN := ["meadow", "field", "flat", "open", "clover", "sand", "plain", "erg", "dune", "grass", "drift", "valley floor", "mound"]
static var _wants := {}
static func wants(id: String) -> Dictionary:
	if _wants.has(id): return _wants[id]
	var w := {"wet": 0.0, "high": 0.0, "wood": 0.0, "rock": 0.0, "open": 0.0}
	for s in DB.beasts[id].habitat.spots:
		for q in [["wet", WET], ["high", HIGH], ["wood", WOOD], ["rock", ROCK], ["open", OPEN]]:
			if q[1].any(func(k): return k in s): w[q[0]] += 1.0
	_wants[id] = w; return w
## 0 = nothing of what its page says, 1 or more = just the place.
static func suits(id: String, p: Vector3) -> float:
	var w := wants(id); var W: World = Game.world; var s := 0.0
	if w.wet > 0.0 and near_water(p, 7.0): s += 1.0
	if w.high > 0.0: s += clampf((1.0 - W.normal_at(p.x, p.z).y) * 5.0, 0.0, 0.6) + clampf(W.height_at(p.x, p.z) / 60.0, 0.0, 0.5)
	if w.wood + w.rock + w.open > 0.0:
		var about := W.solids_near(p, 7.0).size()
		if w.wood + w.rock > 0.0: s += minf(1.0, about * 0.3)
		if w.open > 0.0: s += 1.0 if about == 0 and W.normal_at(p.x, p.z).y > 0.93 else 0.0
	return s
