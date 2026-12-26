class_name World extends Node3D
## Streams the baked island around the focus point: terrain LOD, props, grass, water, sky, weather.

const HALF := 1600.0
const CHUNK := 64.0
const NC := 50
var NEAR: float = [40.0, 56.0, 96.0][Game.quality]
var _super := []              # 13 x 13 merged far terrain tiles of 256 m
var _super_mesh := []
var _slod := PackedByteArray()
var meadow: Meadow
const RADII := {"icespire": 3.2, "oak": .36, "birch": .25, "pine": .5, "giant": 1.9, "mushtree": .6, "palm": .4, "cactus": .6, "deadtree": .5, "snowpine": .5, "charred": .5, "crystal": 1.1, "coral": .7, "stormpine": .45, "rock_a": 1.1, "rock_b": 1.3, "rock_c": 2.7, "oreknob": .9, "berrybush": .7}
## a region may dress a kind of thing its own way: same collision and harvest, another mesh (chosen by index)
## small things lying beside another, picture only: [mesh, every nth, distance, height (NAN = on the ground)]
const SPIRES := [["icespire", -534.0, -992.0, 1.3, 0.4], ["icespire", -503.0, -999.0, 0.6, 2.6]]
const LITTER := {"frostveil": {"snowpine": ["drift", 2, 0.9, NAN], "rock_a": ["drift", 2, 0.8, NAN], "rock_b": ["drift", 1, 1.6, NAN], "rock_c": ["drift", 1, 2.8, NAN]}, "gloomfen": {"reeds": ["lilypads", 1, 0.0, 0.09]}, "mirror_lakes": {"reeds": ["lilypads", 1, 0.0, 0.11]}, "sunken_coast": {"coral": ["shells", 1, 1.5, NAN], "palm": ["driftwood", 2, 2.6, NAN], "rock_a": ["shells", 1, 2.0, NAN], "flowerpatch": ["shells", 4, 1.3, NAN], "bush": ["driftwood", 9, 2.4, NAN]}}
const REGIONAL := {"rock_b": {"sunscar_dunes": ["sandrock_b"], "sunken_coast": ["rock_stack", "rock_b", "rock_b"], "cinderlands": ["basalt_b"], "hollow_deep": ["vine_b"], "mirror_lakes": ["moonstone", "rock_b", "rock_b"]}, "rock_c": {"stormcrest": ["menhir", "rock_c", "menhir"], "sunscar_dunes": ["sandrock_c"], "cinderlands": ["basalt_c"], "hollow_deep": ["vine_c"]}, "crystal": {"frostveil": ["ice_crystal"], "cinderlands": ["ember_crystal"], "hollow_deep": ["great_crystal", "crystal", "great_crystal"]}, "oreknob": {"cinderlands": ["ember_vent", "oreknob"]},
	"deadtree": {"gloomfen": ["willow", "deadtree", "willow"]}, "mushtree": {"gloomfen": ["lantern_fungus", "lantern_fungus", "mushtree"], "hollow_deep": ["glowcap"]},
	"bush": {"sunscar_dunes": ["drybush", "drybush", "bones"], "cinderlands": ["charstump", "slabs", "charstump"], "whisperwood": ["bush", "mossroot", "toadstool"], "mirror_lakes": ["lupine", "bush", "lupine"], "gloomfen": ["bogpod", "mossstump", "bogpod"], "stormcrest": ["heather", "slate", "heather", "slate", "fulgurite"], "frostveil": ["rimebush", "cairn", "snowmound", "rimebush", "cairn"], "sunken_coast": ["marram", "hibiscus", "marram", "fancoral"], "hollow_deep": ["glowfrond", "geode", "glowfrond", "sporepod"]}, "flowerpatch": {"sunken_coast": ["marram"], "sunscar_dunes": ["drytuft"], "stormcrest": ["moorgrass", "scree", "moorgrass"]}, "fern": {"hollow_deep": ["glowfrond", "fern", "glowfrond", "sporepod"], "whisperwood": ["fern", "fern", "toadstool", "fern"]},
	"oak": {"mirror_lakes": ["silverwillow"], "whisperwood": ["mossoak"]}, "oak_b": {"mirror_lakes": ["silverwillow"], "whisperwood": ["mossoak"]}, "oak_c": {"mirror_lakes": ["silverwillow"], "whisperwood": ["mossoak"]}}
const BUSHY := ["bush", "drybush", "bones", "charstump", "slabs", "toadstool", "mossroot", "lupine", "bogpod", "mossstump", "heather", "slate", "fulgurite", "rimebush", "snowmound", "cairn", "marram", "hibiscus", "fancoral", "glowfrond", "geode", "sporepod"]   # the low shapes of the middle distance
const SMALL := ["footgrass", "moorgrass", "marram", "hibiscus", "fancoral", "glowfrond", "geode", "sporepod", "scree", "heather", "slate", "fulgurite", "rimebush", "snowmound", "cairn", "drytuft", "lupine", "bogpod", "mossstump", "drybush", "bones", "charstump", "slabs", "toadstool", "mossroot", "bush", "reeds", "fern", "berrybush", "flowerpatch", "coral", "oreknob", "rock_a"]
## these have no far shape of their own: their own light one stands in the middle distance
const MIDWAY := ["crystal", "coral", "oreknob", "berrybush"]
const HAS_FAR := ["icespire", "oak", "birch", "pine", "giant", "mushtree", "palm", "cactus", "deadtree", "snowpine", "charred", "stormpine"]
## stones and low things that also dot the middle distance of these lands
const DRESSED := ["verdant_vale", "mirror_lakes", "sunscar_dunes", "cinderlands", "whisperwood", "gloomfen", "stormcrest", "frostveil", "sunken_coast", "hollow_deep"]
## what a prop gives: [item, min, max, tool that doubles or unlocks, hits]
const HARVEST := {"oak": ["wood", 3, 5, "axe", 4], "birch": ["wood", 2, 4, "axe", 3], "pine": ["wood", 3, 5, "axe", 4], "giant": ["wood", 6, 10, "axe", 7], "snowpine": ["wood", 3, 5, "axe", 4], "stormpine": ["wood", 3, 4, "axe", 4], "deadtree": ["wood", 2, 3, "axe", 3], "charred": ["wood", 2, 3, "axe", 3], "palm": ["wood", 2, 3, "axe", 3],
	"mushtree": ["glow_mushroom", 1, 3, "", 2], "cactus": ["fibre", 2, 4, "", 3], "rock_a": ["stone", 2, 3, "pick", 3], "rock_b": ["stone", 3, 5, "pick", 4], "rock_c": ["stone", 5, 9, "pick", 7], "oreknob": ["ore", 2, 4, "pick!", 5], "crystal": ["crystal", 1, 3, "pick!", 5],
	"coral": ["pearl_clam", 1, 1, "", 2], "bush": ["fibre", 1, 2, "", 1], "fern": ["fibre", 1, 2, "", 1], "reeds": ["fibre", 1, 3, "", 1], "berrybush": ["sweet_berry", 2, 4, "", 1], "flowerpatch": ["", 0, 0, "", 1]}

var meta := {}
var h_raw: PackedByteArray
var biome_raw: PackedByteArray
var props_raw: PackedByteArray
var props_idx: PackedInt32Array
var types: Array = []
var focus := Vector3(0, 0, 360)
var shader_pos := Vector3(0, 0, 360)      # where the shaders take the Warden to be (the lens of a moment may lend it to another)
var env: Environment
var sun: DirectionalLight3D
var sky_mat: ShaderMaterial
var weather := "clear"
var eco: Ecosystem
var main: Node
var headless := false
var _tex := {}
var _soils := {}               # the ground's materials by shader, see ground_of
var _kinds: PackedByteArray    # what each quarter of a tile could ever show: the bits of tools/art/bake_kinds.py, and TOWN and FALL
var _laid: Array = []          # for each tile, near by and far off: the paint of the whole, or of its four quarters where that is lighter
var _off := PackedByteArray()  # 1 where a tile is so far off that its pebbles, leaves and joints cannot be seen
var _water_mat: ShaderMaterial
var pool_mat: ShaderMaterial   # the same water at the level of the pools under the falls
var _chunks: Array = []
var _lod: PackedByteArray
var ground: Packs              # the land's tiles, put together
var scatter: Packs             # the far trees, stones and cliffs: one pack to each shape and material
var _strewn := {}              # far tile -> [[pack, square, middle, radius, low, high, transforms, the things]]
var _grids: Array[Mesh] = []
var _parts: Array[Mesh] = []  # a quarter of a tile, for the two finest
var _near := {}               # chunk -> {node, props:[{i,type,pos,scale,rot,mm,mi}]}
var _far := {}
var _meshes := {}
var _mats := {}
var _water: MeshInstance3D
var _fx := {}
var _t := 0.0
var _last := Vector3(1e9, 0, 0)
var _under := 0.0
var _wet := 0.0
var _flash := 0.0
var _mix := {}

func _init() -> void:
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/world.json")); types = meta.prop_types
	h_raw = FileAccess.get_file_as_bytes("res://assets/world/height.bin"); biome_raw = FileAccess.get_file_as_bytes("res://assets/world/biome.bin")
	props_raw = FileAccess.get_file_as_bytes("res://assets/world/props.bin"); props_idx = FileAccess.get_file_as_bytes("res://assets/world/props_index.bin").to_int32_array()

# ---- queries (safe headless) ----
func _h(i: int, j: int) -> float: return float(h_raw.decode_u16((clampi(j, 0, 1600) * 1601 + clampi(i, 0, 1600)) * 2)) / 200.0 - 30.0
func height_at(x: float, z: float) -> float:
	if x > Caves.EAST: return Caves.floor_at(x, z)
	var y := _land(x, z); var d := Towns.deck_at(x, z); return d if d > y else y
func _land(x: float, z: float) -> float:
	var gx := (x + HALF) * 0.5; var gz := (z + HALF) * 0.5; var i := int(floor(gx)); var j := int(floor(gz)); var fx := gx - i; var fz := gz - j
	var b := _h(i + 1, j); var c := _h(i, j + 1)
	if fx + fz < 1.0: var a := _h(i, j); return a + (b - a) * fx + (c - a) * fz
	var d := _h(i + 1, j + 1); return d + (c - d) * (1.0 - fx) + (b - d) * (1.0 - fz)
## skies of their own: cloud light and shade, how strongly, a low ceiling, stars by day, sight, colour of the sun
const MOODS := {"verdant_vale": ["#ffffff", "#b4cfe8", 0.0, 0.0, 0.0, 470.0, "#ffffff"], "cinderlands": ["#c8705a", "#2c1c28", 0.94, 0.42, 0.0, 760.0, "#ffe0d4"], "gloomfen": ["#d6dcae", "#5f7c74", 0.85, 0.40, 0.0, 420.0, "#eef0c0"], "hollow_deep": ["#6a66c4", "#1c1c48", 0.95, 0.0, 0.9, 520.0, "#b8c0ff"], "frostveil": ["#ffffff", "#b4cfe8", 0.0, 0.0, 0.0, 840.0, "#fff0d2"]}
const DUST := {"verdant_vale": "#cfd6a4", "whisperwood": "#b9b98e", "mirror_lakes": "#d8dcc0", "sunscar_dunes": "#f0d8a0", "cinderlands": "#8a7470", "frostveil": "#f4faff", "hollow_deep": "#8f86a8", "stormcrest": "#c0c4c8"}
func dust_color(p: Vector3) -> Color: return Color(DUST.get(biome_at(p.x, p.z), "#d6ccac"))
var _aux: Image
var _shore: Image             # metres to open water * 16
var _rock: Image              # for its alpha: where heather lies
## Whether grass (1) or heather (2) may stand anywhere on a square of ground, by the same paint and water the grass
## shader reads, and generously; 4 is always set, so that the answer is never 0.
func turf(x: float, z: float, span: float) -> int:
	if _aux == null or _shore == null: return 7
	var w := _aux.get_width(); var k := float(w) / (HALF * 2.0); var most := 0.0
	for j in range(maxi(int((z - 1.0 + HALF) * k) - 1, 0), mini(int((z + span + 1.0 + HALF) * k) + 1, w - 1) + 1):
		for i in range(maxi(int((x - 1.0 + HALF) * k) - 1, 0), mini(int((x + span + 1.0 + HALF) * k) + 1, w - 1) + 1): most = maxf(most, _aux.get_pixel(i, j).r)
	var bank := false; var n := _shore.get_width(); var s := float(n) / (HALF * 2.0)
	for j in range(maxi(int((z - 1.0 + HALF) * s) - 1, 0), mini(int((z + span + 1.0 + HALF) * s) + 1, n - 1) + 1):
		for i in range(maxi(int((x - 1.0 + HALF) * s) - 1, 0), mini(int((x + span + 1.0 + HALF) * s) + 1, n - 1) + 1):
			if _shore.get_pixel(i, j).r * 15.94 < 16.0: bank = true
	if bank:      # turf comes down to the water only on low ground
		var lowest := INF; var high := -INF
		for j in int(span / 2.0) + 2:
			for i in int(span / 2.0) + 2: var h := _land(x - 1.0 + i * 2.0, z - 1.0 + j * 2.0); lowest = minf(lowest, h); high = maxf(high, h)
		bank = high > 0.2 and lowest < 5.2
	var heather: bool = _rock != null and most >= 0.02 or bank
	if heather:
		var any := false; var r := _rock.get_width(); var q := float(r) / (HALF * 2.0)
		for j in range(maxi(int((z + HALF) * q) - 1, 0), mini(int((z + span + HALF) * q) + 1, r - 1) + 1):
			for i in range(maxi(int((x + HALF) * q) - 1, 0), mini(int((x + span + HALF) * q) + 1, r - 1) + 1):
				if _rock.get_pixel(i, j).a > 0.1: any = true
		heather = any
	return 4 + (1 if most >= 0.05 or bank else 0) + (2 if heather else 0)
## How worn the ground is: 0 meadow, 1 middle of a path.
func trodden(x: float, z: float) -> float:
	if x > Caves.EAST: return 0.42
	if _aux == null: return 0.0
	var n := _aux.get_width(); return _aux.get_pixel(clampi(int((x + HALF) / (HALF * 2.0) * n), 0, n - 1), clampi(int((z + HALF) / (HALF * 2.0) * n), 0, n - 1)).b
func normal_at(x: float, z: float) -> Vector3:
	if Towns.deck_at(x, z) > -90.0: return Vector3.UP
	return Vector3(height_at(x - 1, z) - height_at(x + 1, z), 2.0, height_at(x, z - 1) - height_at(x, z + 1)).normalized()
func biome_at(x: float, z: float) -> String:
	if x > Caves.EAST: return Caves.at(x, z).get("land", "verdant_vale") if x < Rooms.EAST else str(Towns.by_id(Rooms.at(x, z).get("town", "")).get("land", "verdant_vale"))
	var i := clampi(int((x + HALF) / 8.0), 0, 400); var j := clampi(int((z + HALF) / 8.0), 0, 400); return meta.biomes[biome_raw[j * 401 + i]]
func site_near(p: Vector3, extra := 0.0) -> String:
	for s in meta.sites: var q: Array = meta.sites[s]; if Vector2(p.x - q[0], p.z - q[2]).length() < q[3] * 0.5 + extra: return s
	return ""
## the water surface at a point: a pool or its stream where there is one, else the sea at 0
func pool_level(x: float, z: float) -> float:
	if x > Caves.EAST: return Caves.water_at(x, z)
	for p in meta.get("pools", []):
		var d := Vector2(x - p.x, z - p.z)
		if absf(d.x) > 80.0 or absf(d.y) > 80.0: continue
		if d.length() < p.r * 1.2: return p.y
		var s: Array = p.stream
		for i in s.size() - 1:
			var a := Vector2(s[i][0], s[i][1]); var e := Vector2(s[i + 1][0], s[i + 1][1]) - a; var q := Vector2(x, z) - a; var t := clampf(q.dot(e) / e.length_squared(), 0.0, 1.0)
			if q.distance_to(e * t) < s[i][3]: return lerpf(s[i][2], s[i + 1][2], t)
	return 0.0
func site_pos(s: String) -> Vector3: var q: Array = meta.sites[s]; return Vector3(q[0], height_at(q[0], q[2]), q[2])
func chunk_props(c: int) -> Array:
	var out := []
	for k in range(props_idx[c], props_idx[c + 1]):
		var o := k * 8; var x := props_raw.decode_u16(o) / 20.0 - HALF; var z := props_raw.decode_u16(o + 2) / 20.0 - HALF
		if Landmarks.covers(x, z, 1.5) or Caves.covers(x, z): continue   # nothing grows through a set piece
		var type: String = types[props_raw[o + 4]]; var scale := props_raw[o + 5] / 100.0
		# no monoliths round the first village: a new Warden's road stays open to the eye
		if type == "rock_c" and meta.sites.has("hearthwall"):
			var home := site_pos("hearthwall")
			if Vector2(x - home.x, z - home.z).length_squared() < 130.0 * 130.0: scale *= 0.45
		out.append({"i": k, "type": type, "pos": Vector3(x, height_at(x, z), z), "scale": scale, "rot": props_raw[o + 6] / 255.0 * TAU})
	for q in SPIRES:      # set pieces that are only shapes: something to walk towards
		if int((q[1] + HALF) / CHUNK) + int((q[2] + HALF) / CHUNK) * NC == c: out.append({"i": -2, "type": q[0], "pos": Vector3(q[1], height_at(q[1], q[2]) - 1.0, q[2]), "scale": q[3], "rot": q[4]})
	return out
func props_around(p: Vector3, r: float) -> Array:
	if p.x > Caves.EAST: return caves.ores_near(p, r) if caves else []
	var gone: Dictionary = Game.P.harvest; var some := not gone.is_empty()
	var out := []; var x0 := int((p.x - r + HALF) / CHUNK); var x1 := int((p.x + r + HALF) / CHUNK); var z0 := int((p.z - r + HALF) / CHUNK); var z1 := int((p.z + r + HALF) / CHUNK)
	for cz in range(maxi(z0, 0), mini(z1, NC - 1) + 1):
		for cx in range(maxi(x0, 0), mini(x1, NC - 1) + 1):
			var c := cz * NC + cx; var L: Array = _near[c].props if _near.has(c) else chunk_props(c)
			for q in L: if Vector2(q.pos.x - p.x, q.pos.z - p.z).length_squared() < r * r and not (some and gone.has(str(q.i))): out.append(q)
	return out
# Whoever walks asks in every step what stands there, and of all that grows only trunks and rocks are in the way. They lie in
# squares of 8 m, each with all that reaches within WIDE of it, so one look is enough.
const WIDE := 1.5
var _stems := {}              # square -> [x, z, radius, height one stands above it from: four to a thing], their numbers
var _stemmed := {}            # tiles whose things lie in the squares
func _stems_at(x: float, z: float) -> Array:
	var c := floori(z / 8.0) * 1000 + floori(x / 8.0); var got = _stems.get(c)
	if got != null and got.size() > 2: return got
	if _stemmed.size() > 90: _stems.clear(); _stemmed.clear()
	var a := floori(x / 8.0) * 8.0; var b := floori(z / 8.0) * 8.0
	for cz in range(maxi(int((b - 10.0 + HALF) / CHUNK), 0), mini(int((b + 18.0 + HALF) / CHUNK), NC - 1) + 1): for cx in range(maxi(int((a - 10.0 + HALF) / CHUNK), 0), mini(int((a + 18.0 + HALF) / CHUNK), NC - 1) + 1): _stem(cz * NC + cx)
	if not _stems.has(c): _stems[c] = [PackedFloat32Array(), PackedStringArray()]
	_stems[c].append(true); return _stems[c]      # the tiles about it are in: it is whole
func _stem(tile: int) -> void:
	if _stemmed.has(tile): return
	_stemmed[tile] = true
	for q in (_near[tile].props if _near.has(tile) else chunk_props(tile)):
		var R: float = float(RADII.get(q.type, 0.0)) * q.scale; if R <= 0.0: continue
		var over: float = q.pos.y + R * 1.7 + 1.0 if q.type.begins_with("rock") else INF; var w := R + WIDE
		for j in range(floori((q.pos.z - w) / 8.0), floori((q.pos.z + w) / 8.0) + 1): for i in range(floori((q.pos.x - w) / 8.0), floori((q.pos.x + w) / 8.0) + 1):
			var c := j * 1000 + i; if not _stems.has(c): _stems[c] = [PackedFloat32Array(), PackedStringArray()]
			_stems[c][0].append_array([q.pos.x, q.pos.z, R, over]); _stems[c][1].append(str(q.i))
## pushes a circle out of trees, rocks and buildings
func collide(p: Vector3, r: float) -> Vector3:
	if p.x > Caves.EAST or r > WIDE:
		for q in props_around(p, 4.5 + r):
			var R: float = float(RADII.get(q.type, 0.0)) * q.scale
			if R <= 0.0 or p.y > q.pos.y + R * 1.7 + 1.0 and q.type.begins_with("rock"): continue
			var d := Vector2(p.x - q.pos.x, p.z - q.pos.z); var l := d.length()
			if l < R + r and l > 0.001: d = d / l * (R + r); p.x = q.pos.x + d.x; p.z = q.pos.z + d.y
	else:
		var here := _stems_at(p.x, p.z); var F: PackedFloat32Array = here[0]
		for i in range(0, F.size(), 4):
			var x := p.x - F[i]; var z := p.z - F[i + 1]; var gap := F[i + 2] + r; var l := x * x + z * z
			if l >= gap * gap or l < 0.000001 or p.y > F[i + 3] or Game.P.harvest.has(here[1][i >> 2]): continue
			l = gap / sqrt(l); p.x = F[i] + x * l; p.z = F[i + 1] + z * l
	low = []
	if _shelved != solids.size(): _put_away()
	for s in movers: if absf(s[0].x - p.x) < 4.0 and absf(s[0].z - p.z) < 4.0: p = _press(p, r, s)
	var w := r + _widest
	for x in range(floori((p.x - w) / 16.0), floori((p.x + w) / 16.0) + 1): for z in range(floori((p.z - w) / 16.0), floori((p.z + w) / 16.0) + 1):
		for s in _shelf.get(Vector2i(x, z), NONE): p = _press(p, r, s)
	return _stone(p, r)
const NONE := []
func _press(p: Vector3, r: float, s: Array) -> Vector3:
	var at: Vector3 = s[0]; var x := p.x - at.x; var z := p.z - at.z; var gap: float = s[1] + r; var l := x * x + z * z
	if l >= gap * gap or l < 0.000001: return p
	if s.size() > 2:
		if p.y > at.y + s[2] - 0.12: return p      # over the top of it
		low = s
	l = gap / sqrt(l); p.x = at.x + x * l; p.z = at.z + z * l; return p
var low := []                 # the low wall or fence last run into, if any: something to vault over
## Where a vault from p along `dir` comes down, or INF when something tall, a slope or water is in the way.
func beyond(p: Vector3, dir: Vector3) -> Vector3:
	var met := false
	for i in range(2, 15):
		var q := p + dir * (0.3 * i); q.y = height_at(q.x, q.z)
		if absf(q.y - p.y) > 1.5 or q.y < pool_level(q.x, q.z) - 0.8 or in_stone(q, 0.35): return Vector3.INF
		if _in_stem(q, 0.35): return Vector3.INF
		var here := false
		for s in solids_near(q, 0.35):
			if Vector2(q.x - s[0].x, q.z - s[0].z).length() < s[1] + 0.35:
				if s.size() < 3: return Vector3.INF
				here = true
		if here: met = true
		elif met: return q
	return Vector3.INF
## The solids that reach within r of p. The standing ones lie in 16 m squares; those who walk are few and always looked at.
func solids_near(p: Vector3, r: float) -> Array:
	if _shelved != solids.size(): _put_away()
	var out := movers.duplicate(); var w := r + _widest
	for x in range(floori((p.x - w) / 16.0), floori((p.x + w) / 16.0) + 1):
		for z in range(floori((p.z - w) / 16.0), floori((p.z + w) / 16.0) + 1):
			if _shelf.has(Vector2i(x, z)): out.append_array(_shelf[Vector2i(x, z)])
	return out
func solids_moved() -> void: _shelved = -1
func _put_away() -> void:
	_shelved = solids.size(); _shelf.clear(); _widest = 0.0
	for s in solids:
		var k := Vector2i(floori(s[0].x / 16.0), floori(s[0].z / 16.0)); _widest = maxf(_widest, s[1])
		if not _shelf.has(k): _shelf[k] = []
		_shelf[k].append(s)
## Is the spot within r of a trunk or a rock?
func _in_stem(p: Vector3, r: float) -> bool:
	if p.x > Caves.EAST: return props_around(p, 4.5).any(func(t): return RADII.has(t.type) and Vector2(p.x - t.pos.x, p.z - t.pos.z).length() < float(RADII[t.type]) * t.scale + r)
	var here := _stems_at(p.x, p.z); var F: PackedFloat32Array = here[0]
	for i in range(0, F.size(), 4): var x := p.x - F[i]; var z := p.z - F[i + 1]; var gap := F[i + 2] + r; if x * x + z * z < gap * gap and not Game.P.harvest.has(here[1][i >> 2]): return true
	return false
var _shelf := {}; var _shelved := -1; var _widest := 0.0
var _faces := {}              # 16 m cell -> cliff pieces standing there: [foot, right, out, breadth, profile row, height of the brow, lean]
var stone_out := Vector2.ZERO   # the way out of the face last touched, for climbers
var _front := PackedFloat32Array(); var _relief := PackedFloat32Array(); var _tops := PackedFloat32Array()      # 6 kinds, 33 columns; the relief in 32 rows upwards, the tops in 20 rows outwards, half a metre apart
func _index_cliffs() -> void:
	_front = FileAccess.get_file_as_bytes("res://assets/world/cliff_front.bin").to_float32_array(); _relief = FileAccess.get_file_as_bytes("res://assets/world/cliff_relief.bin").to_float32_array(); _tops = FileAccess.get_file_as_bytes("res://assets/world/cliff_tops.bin").to_float32_array()
	var f := FileAccess.get_file_as_bytes("res://assets/world/cliffs.bin").to_float32_array()
	for i in range(0, f.size(), 7):
		var a := f[i + 3]; var sxz := f[i + 4]; var q := [Vector3(f[i], f[i + 1], f[i + 2]), Vector2(cos(a), -sin(a)), Vector2(sin(a), cos(a)), sxz, int(f[i + 6]) * 17, [4.0, 8.0, 13.0][int(f[i + 6]) / 2] * f[i + 5] * 0.84, 0.19 * sxz / f[i + 5], f[i + 5]]
		var R := 5.2 * sxz
		for cz in range(floori((f[i + 2] - R) / 16.0), floori((f[i + 2] + R) / 16.0) + 1):
			for cx in range(floori((f[i] - R) / 16.0), floori((f[i] + R) / 16.0) + 1):
				var c := Vector2i(cx, cz)
				if not _faces.has(c): _faces[c] = []
				_faces[c].append(q)
## cliff faces are walls: whoever walks up to one stops where the stone is seen to stand, further in the higher they hang
func _stone(p: Vector3, r: float) -> Vector3:
	stone_out = Vector2.ZERO
	if p.x > Caves.EAST: return Caves.hold(p, r)
	for q in _faces.get(Vector2i(floori(p.x / 16.0), floori(p.z / 16.0)), []):
		var foot: Vector3 = q[0]
		if p.y > foot.y + q[5] - 0.5 or p.y < foot.y - 2.5: continue
		var d := Vector2(p.x - foot.x, p.z - foot.z); var sxz: float = q[3]; var right: Vector2 = q[1]; var out: Vector2 = q[2]
		var u: float = (d.dot(right) / sxz + 4.8) / 0.6; var v: float = d.dot(out)
		if u < 0.0 or u > 16.0 or v < -1.5 * sxz: continue
		var i := mini(int(u), 15); var z: float = lerpf(_front[q[4] + i], _front[q[4] + i + 1], u - i)
		if z < -3.0: continue
		var push: float = z * sxz - q[6] * maxf(0.0, p.y - foot.y) + r - v
		if push > 0.0: p.x += out.x * push; p.z += out.y * push; stone_out = out
	return p
func in_stone(p: Vector3, r: float) -> bool: return _stone(p, r) != p if p.x < Caves.EAST else not Caves.clear(p, r)
## the turf or ledge of a cliff under someone's feet, as long as they are not well below it; -INF elsewhere
func ledge_at(p: Vector3) -> float:
	var best := -INF
	for q in _faces.get(Vector2i(floori(p.x / 16.0), floori(p.z / 16.0)), []):
		var foot: Vector3 = q[0]; var d := Vector2(p.x - foot.x, p.z - foot.z); var sxz: float = q[3]; var u: float = (d.dot(q[1]) / sxz + 4.8) / 0.3; var w: float = (d.dot(q[2]) / sxz + 6.0) * 2.0
		if u < 0.0 or u >= 32.0 or w < 0.0 or w >= 19.0: continue
		var i := int(u); var j := int(w); var at: int = q[4] / 17 * 660 + j * 33 + i; var lim: float = (p.y + 0.6 - foot.y) / q[7]; var hi := -1.0
		for c in 4: var y: float = _tops[at + (c & 1) + (c >> 1) * 33]; if y <= lim: hi = maxf(hi, y)
		if hi < 0.3: continue
		var sum := 0.0; var all := 0.0
		for c in 4:
			var y: float = _tops[at + (c & 1) + (c >> 1) * 33]; if y > lim or y < hi - 0.8: continue
			var k: float = ((u - i) if c & 1 else 1.0 - (u - i)) * ((w - j) if c >> 1 else 1.0 - (w - j)); sum += y * k; all += k
		if all > 0.45: best = maxf(best, foot.y + sum / all * q[7])
	return best
## how far a point is in front of the stone that is seen there, going by the finished models; negative inside it, INF where no cliff stands
func stone_gap(p: Vector3, out: Vector2) -> float:
	var best := INF
	for q in _faces.get(Vector2i(floori(p.x / 16.0), floori(p.z / 16.0)), []):
		var way: Vector2 = q[2]; if way.dot(out) < 0.5: continue
		var foot: Vector3 = q[0]; var d := Vector2(p.x - foot.x, p.z - foot.z); var sxz: float = q[3]; var u: float = (d.dot(q[1]) / sxz + 4.8) / 0.3; var w: float = (p.y - foot.y) / q[7] * 2.0
		if u < 0.0 or u >= 32.0 or w < -1.0 or w >= 31.0: continue
		w = maxf(w, 0.0); var i := int(u); var j := int(w); var at: int = q[4] / 17 * 1056 + j * 33 + i; var sum := 0.0; var all := 0.0
		for c in 4:
			var z: float = _relief[at + (c & 1) + (c >> 1) * 33]; if z < -4.0: continue
			var k: float = ((u - i) if c & 1 else 1.0 - (u - i)) * ((w - j) if c >> 1 else 1.0 - (w - j)) + 0.0001; sum += z * k; all += k
		if all > 0.3: best = minf(best, d.dot(way) - sum / all * sxz)
	return best
var smoke: Array = []         # [where, how much] chimneys that are lit
var solids: Array = []        # [pos, radius] from village and camp structures, and [pos, radius, height] where one can vault over
var caves: Caves
var movers: Array = []        # the same for people and the trader's cart: these entries change place

# ---- building the view ----
func _unpack(n: String) -> Image:
	if n == "noise": var nz := FastNoiseLite.new(); nz.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nz.frequency = 0.012; nz.fractal_octaves = 4; var ni := nz.get_seamless_image(256, 256); ni.generate_mipmaps(); return ni
	var im := Image.new(); im.load_png_from_buffer(FileAccess.get_file_as_bytes("res://assets/%s/%s.bin" % ["paint" if n in ["rockp", "groundp", "clouds"] else "world", n]))
	match n:
		"aux": _aux = im.duplicate(); _aux.convert(Image.FORMAT_RGB565)     # read for one value only: half the memory
		"shore": _shore = im.duplicate()
		"rock": _rock = im.duplicate(); _rock.convert(Image.FORMAT_LA8)     # only its alpha is asked for
		"normal": im.convert(Image.FORMAT_RG8)
	im.generate_mipmaps(); return im
func _ready() -> void:
	headless = DisplayServer.get_name() == "headless"
	solids.append_array(Landmarks.solids(self)); _index_cliffs()
	if headless: return
	var ht := Image.create_from_data(1601, 1601, false, Image.FORMAT_RG8, h_raw); _tex.height = ImageTexture.create_from_image(ht)
	# unpacked side by side: one after another these pictures were a good part of the wait at the start
	var maps := ["ground", "normal", "aux", "rock", "shore", "wood", "rockp", "groundp", "clouds", "noise"]; var ims := []; ims.resize(maps.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void: ims[i] = _unpack(maps[i]), maps.size(), -1, true); WorkerThreadPool.wait_for_group_task_completion(job)
	for i in maps.size(): _tex[maps[i]] = ImageTexture.create_from_image(ims[i])
	for n in ["rockp", "groundp"]: BeastModel._paint[n] = _tex[n]      # the beasts are painted from the same two
	Land.of(self).msaa_3d = Viewport.MSAA_2X if Game.quality > 0 else Viewport.MSAA_DISABLED; RenderingServer.directional_shadow_atlas_set_size(2048 if Game.quality > 0 else 1024, true)
	Land.it.px = Land.PX[Game.quality]     # lighter meshes as soon as the change is two pixels small
	for k in SOILS: _soils[k] = _mat(k); _soils[k].render_priority = 1      # after all that stands on it: what is hidden behind grass, trees and houses is then not painted at all
	_water_mat = _mat("water"); _water_mat.set_shader_parameter("cloud_tex", _tex.clouds if _tex.has("clouds") else _tex.cloud)
	for s in [2, 4, 8, 16]: _grids.append(_grid(s))
	for s in [2, 4]: _parts.append(_grid(s, CHUNK * 0.5))
	for s in [8, 16]: _super_mesh.append(_grid(s, 256.0))
	_lod.resize(NC * NC); _lod.fill(255)
	ground = Packs.new(); add_child(ground); scatter = Packs.new(); scatter.widen = 14.0; scatter.turn_ = 6.0; scatter.slack = 5.0; scatter.share = 14; add_child(scatter)
	for c in NC * NC:
		var lo := 999.0; var hi := -99.0
		for i in 9: for j in 9: var v := _h((c % NC) * 32 + i * 4, (c / NC) * 32 + j * 4); lo = minf(lo, v); hi = maxf(hi, v)
		_chunks.append(Vector2(lo - 14.0, hi + 10.0) if hi >= -16.0 else null)
	_merge_far()
	var falls := PackedVector4Array(); for q in meta.pools: if falls.size() < 3 and Towns.by_id(q.id).is_empty(): falls.append(Vector4(q.x, q.z, q.r, q.y))
	var stone := PackedVector4Array(); for t in Towns.all(): if t.has("paved") and stone.size() < 4: stone.append(Vector4(t.x, t.z, float(t.r) + 6.0, float(t.paved) if t.paved is float else 0.0))
	_know_ground(stone, falls); stone.resize(4)
	for m in _soils.values(): m.set_shader_parameter("paved", stone); m.set_shader_parameter("fall_pools", falls); m.set_shader_parameter("cinder", Vector2(meta.centers.cinderlands[0], meta.centers.cinderlands[1]))
	var cv: Dictionary = meta.cave; var lit := PackedVector4Array(); for l in cv.lamps: lit.append(Vector4(l[0], l[1], l[2], l[3]))
	lit.resize(16); _water_mat.set_shader_parameter("lamps", lit)
	for w in [_water_mat] + _soils.values(): w.set_shader_parameter("cave", Vector3(cv.x, cv.z, cv.r))
	pool_mat = _water_mat.duplicate(); for k in [["tint_depth", 1.7], ["shore", 0.09], ["wave", 0.15], ["soft", 1.0], ["shallow", Color(0.34, 0.82, 0.82)], ["deep", Color(0.05, 0.34, 0.60)]]: pool_mat.set_shader_parameter(k[0], k[1])
	_water = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(2600, 2600); pm.subdivide_width = 60; pm.subdivide_depth = 60; _water.mesh = pm; _water.material_override = _water_mat; _water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_water)
	_build_cliffs(); meadow = Meadow.new(); add_child(meadow); meadow.build(self); _build_sky(); _build_weather(); _build_altars(); var marks := Landmarks.new(); add_child(marks); marks.build(self); add_child(Ambience.new()); add_child(WindLines.new())

func _merge_far() -> void:
	_slod.resize(169); _slod.fill(255)
	for s in 169:
		var span := Vector2(INF, -INF)
		for q in 16:
			var x: int = (s % 13) * 4 + q % 4; var z: int = (s / 13) * 4 + q / 4
			if x >= NC or z >= NC or _chunks[z * NC + x] == null: continue
			span.x = minf(span.x, _chunks[z * NC + x].x); span.y = maxf(span.y, _chunks[z * NC + x].y)
		_super.append(span if span.x < INF else null)
## The ground's paint comes in several lengths (shaders/terrain_body.gdshaderinc); a tile takes the shortest that can paint
## whatever may be seen on it. With the long one on every tile the chip of a phone was busier with the grass underfoot than
## with all that stands on it.
const SOILS := ["terrain", "terrain_green", "terrain_open", "terrain_town", "terrain_stone", "terrain_rough", "terrain_far"]
const DRY := 1; const LAVA := 2; const HEATH := 4; const STEEP := 8; const DARK := 16; const TOWN := 32; const FALL := 64
static func ground_of(k: int, off: bool) -> String:
	if k & FALL or (k & TOWN and k & (LAVA | HEATH | STEEP)): return "terrain"
	if k & TOWN: return "terrain_town"
	if not k & STEEP: return "terrain_open" if k & (DRY | LAVA | HEATH) else "terrain_green"
	if off: return "terrain_far"
	return "terrain_rough" if k & (DRY | LAVA | HEATH | DARK) else "terrain_stone"
func _know_ground(paved: PackedVector4Array, falls: PackedVector4Array) -> void:
	var n := NC * 2; var w := CHUNK * 0.5; _kinds = FileAccess.get_file_as_bytes("res://assets/world/kinds.bin").slice(0, n * n); _off.resize(NC * NC)
	var spots := [[Vector2(0, 360), 38.0, TOWN]]      # Hearthwall's square
	for q in paved: spots.append([Vector2(q.x, q.y), q.z, TOWN])
	for q in falls: spots.append([Vector2(q.x, q.y), q.z * 2.8, FALL])
	for c in n * n:
		var box := Rect2((c % n) * w - HALF, (c / n) * w - HALF, w, w).grow(1.0)
		for q in spots: if q[0].distance_to(q[0].clamp(box.position, box.end)) < q[1]: _kinds[c] |= q[2]
	for c in NC * NC:
		var both := []
		for off in [false, true]:
			var soil := [ground_of(_kind(c, 1), off)]; var four := []
			for q in 4: four.append(ground_of(_kinds[((c / NC) * 2 + q / 2) * n + (c % NC) * 2 + q % 2], off))
			both.append(soil if four.count(soil[0]) == 4 else four)
		_laid.append(both)
## All that a square of `span` tiles could show, by its first tile.
func _kind(c: int, span: int) -> int:
	var k := 0; var n := NC * 2
	for z in range((c / NC) * 2, mini((c / NC + span) * 2, n)): for x in range((c % NC) * 2, mini((c % NC + span) * 2, n)): k |= _kinds[z * n + x]
	return k

## The land is one pack for each fineness and each paint: a tile is one copy of a flat grid, which the shader lifts.
func _lay_ground() -> void:
	ground.clear()
	for s in 169:
		if _super[s] == null or _slod[s] == 9: continue
		var soil := ground_of(_kind((s / 13) * 4 * NC + (s % 13) * 4, 4), true); _lay(ground.pack("super%d%s" % [_slod[s], soil], _super_mesh[_slod[s]], _soils[soil]), s, s % 13, s / 13, 256.0, _super[s])
	for c in NC * NC:
		if _chunks[c] == null or _lod[c] == 9: continue
		var soil: Array = _laid[c][_off[c]] if _lod[c] < 2 else [ground_of(_kind(c, 1), _off[c] == 1)]
		if soil.size() == 1: _lay(ground.pack("tile%d%s" % [_lod[c], soil[0]], _grids[_lod[c]], _soils[soil[0]]), c, c % NC, c / NC, CHUNK, _chunks[c])
		else: for q in 4: _lay(ground.pack("part%d%s" % [_lod[c], soil[q]], _parts[_lod[c]], _soils[soil[q]]), c * 4 + q, (c % NC) * 2 + q % 2, (c / NC) * 2 + q / 2, CHUNK * 0.5, _chunks[c])
func _lay(p: Packs.Pack, id: int, i: int, j: int, size: float, span: Vector2) -> void:
	var x := i * size - HALF; var z := j * size - HALF
	ground.put(p, id, Vector2(x + size * 0.5, z + size * 0.5), size * 0.7072, span.x, span.y, PackedFloat32Array([1, 0, 0, x, 0, 1, 0, 0, 0, 0, 1, z]))
func _mat(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % n)
	for k in _tex: m.set_shader_parameter(k + "_tex", _tex[k])
	return m
func _grid(step: int, span := CHUNK) -> Mesh:
	var n := int(span) / step; var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array()
	for j in n + 1: for i in n + 1: v.append(Vector3(i * step, 0, j * step)); uv.append(Vector2.ZERO)
	for j in n: for i in n: var a := j * (n + 1) + i; ix.append_array([a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1])
	var edge := []
	for i in n: edge.append([Vector3(i * step, 0, 0), Vector3((i + 1) * step, 0, 0)]); edge.append([Vector3((i + 1) * step, 0, n * step), Vector3(i * step, 0, n * step)]); edge.append([Vector3(0, 0, (i + 1) * step), Vector3(0, 0, i * step)]); edge.append([Vector3(n * step, 0, i * step), Vector3(n * step, 0, (i + 1) * step)])
	for e in edge: var b := v.size(); v.append_array([e[0], e[1], e[1], e[0]]); uv.append_array([Vector2.ZERO, Vector2.ZERO, Vector2(0, step * 2.5), Vector2(0, step * 2.5)]); ix.append_array([b, b + 2, b + 1, b, b + 3, b + 2])
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = v; A[Mesh.ARRAY_TEX_UV] = uv; A[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); return m
func prop_mesh(n: String) -> Mesh:
	if not _meshes.has(n):
		var s: Node = load("res://assets/props/%s.glb" % n).instantiate(); var f := s.find_children("*", "MeshInstance3D", true, false); _meshes[n] = _prop_lod((f[0] as MeshInstance3D).mesh); s.free(); _meshes[n].resource_name = n
	return _meshes[n]
## baked props may carry coarser stand-ins (vertex alpha 0.5 and 0.25, see tools/art/prop_kit.py): make them mesh LODs
func _prop_lod(m: Mesh) -> Mesh:
	var a := m.surface_get_arrays(0); var col: PackedColorArray = a[Mesh.ARRAY_COLOR]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var full := PackedInt32Array(); var mid := PackedInt32Array(); var low := PackedInt32Array()
	for i in range(0, ix.size(), 3):
		var w := col[ix[i]].a
		if w > 0.75: full.append_array(ix.slice(i, i + 3))
		elif w > 0.4: mid.append_array(ix.slice(i, i + 3))
		else: low.append_array(ix.slice(i, i + 3))
	if mid.size() >= full.size(): mid.clear()      # a stand-in must be lighter than the shape before it, the engine refuses it otherwise
	if low.size() >= (full.size() if mid.is_empty() else mid.size()): low.clear()
	if mid.is_empty() and low.is_empty(): return m
	var lods := {}
	if not mid.is_empty(): lods[0.075] = mid
	if not low.is_empty(): lods[0.2] = low
	a[Mesh.ARRAY_INDEX] = full; var out := ArrayMesh.new(); out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], lods); return out
# A shader with discard stops a phone's chip from rejecting hidden pixels, so rock and plain props are drawn by the
# variant without it and swapped for the dithering one only while they may stand between the lens and the Warden.
var _solid := {}             # dithering material -> the same without discard
var _hiders: Array = []      # [instance, without, with, box in the world or null, is rock]
var _cards := {}             # mesh -> does it carry leaf cut-outs
var _hide_t := 0
var _nearby: Array = []
func watch(mi: GeometryInstance3D) -> void:
	var m := mi.material_override as ShaderMaterial; if m == null or m.shader == null: return
	var path := m.shader.resource_path; var rock := path in ["res://shaders/rock.gdshader", "res://shaders/cliff.gdshader"]
	if not rock and not path in ["res://shaders/prop.gdshader", "res://shaders/prop_far.gdshader"]: return
	var mesh: Mesh = (mi as MultiMeshInstance3D).multimesh.mesh if mi is MultiMeshInstance3D else (mi as MeshInstance3D).mesh
	if mesh == null or (not rock and _has_cards(mesh)): return
	if not _solid.has(m):
		var s := m.duplicate() as ShaderMaterial; s.shader = load(path.replace(".gdshader", "_solid.gdshader")); _solid[m] = s
	mi.material_override = _solid[m]
	var near_limit = m.get_shader_parameter("near_limit")
	if mi.visibility_range_begin > 0.0 or (near_limit != null and near_limit > 0.0): return     # never near the lens
	_hiders.append([mi, _solid[m], m, null, rock])
func _has_cards(mesh: Mesh) -> bool:
	if not _cards.has(mesh):
		var found := false
		for s in mesh.get_surface_count():
			var uv2 = mesh.surface_get_arrays(s)[Mesh.ARRAY_TEX_UV2]
			if uv2 != null:
				for v in uv2: if v.x > 0.0: found = true; break
		_cards[mesh] = found
	return _cards[mesh]
# Only what stands within 60 m is tested; that list is drawn up anew three times a second.
func _unhide() -> void:
	_hide_t += 1; var cam := get_viewport().get_camera_3d()
	if _hide_t % 2 != 0 or cam == null or main.player == null: return
	var eye := cam.global_position; var head: Vector3 = main.player.global_position + Vector3(0, 1.2, 0); var lock = main.player.lock
	var reach := clampf(eye.distance_to(head) * 0.42, 1.6, 6.5) + 2.4
	if _hide_t % 20 == 0 or _nearby.is_empty():
		_nearby.clear(); _hiders = _hiders.filter(func(h): return is_instance_valid(h[0]) and (h[0].material_override == h[1] or h[0].material_override == h[2]))     # not repainted by its owner
		for h in _hiders:
			var mi: GeometryInstance3D = h[0]
			if not mi.is_inside_tree(): continue
			if h[3] == null: h[3] = mi.global_transform * mi.get_aabb()
			var b: AABB = h[3]
			if head.distance_squared_to(head.clamp(b.position, b.end)) < 3600.0: _nearby.append(h)
			elif mi.material_override != h[1]: mi.material_override = h[1]
	for h in _nearby:
		if not is_instance_valid(h[0]): continue
		var mi: GeometryInstance3D = h[0]
		var box: AABB = (h[3] as AABB).grow(1.8)
		var cut: bool = box.intersects_segment(eye, head) != null or box.has_point(eye)
		if not cut and not h[4]:      # props also open round the lens itself, and towards a beast held in a fight
			cut = eye.distance_squared_to(eye.clamp(box.position, box.end)) < reach * reach
			if not cut and lock and is_instance_valid(lock): cut = (h[3] as AABB).grow(lock.model.radius() * 1.1 + 1.6).intersects_segment(eye, lock.mid()) != null
		var want: ShaderMaterial = h[2] if cut else h[1]
		if mi.material_override != want: mi.material_override = want

func prop_mat(kind: String) -> ShaderMaterial:
	if not _mats.has(kind):
		if kind.begins_with("rock"):
			var rk := _mat("rock"); rk.set_shader_parameter("near_limit" if kind == "rockfar" else "far_limit", NEAR * 0.9 if kind == "rockfar" else NEAR); rk.set_shader_parameter("soft", {"rockfar": 0.92, "rocknear": 1.0}.get(kind, 0.62)); if kind == "rockfar": rk.set_shader_parameter("far_limit", [340.0, 520.0, 760.0][Game.quality])
			_mats[kind] = rk; return rk
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/prop_far.gdshader" if kind.trim_suffix("_still") in ["far", "fbush", "landfar"] else "res://shaders/prop.gdshader"); var far: float = [340.0, 520.0, 760.0][Game.quality]
		m.set_shader_parameter("leaf_tex", load("res://assets/props/foliage.png")); m.set_shader_parameter("paint_tex", load("res://assets/props/paint.png"))
		if _tex.has("ground"): m.set_shader_parameter("ground_tex", _tex.ground); m.set_shader_parameter("noise_tex", _tex.noise)
		if kind.ends_with("_still"): m.set_shader_parameter("height_sway", 0.0)
		match kind.trim_suffix("_still"):
			"near": m.set_shader_parameter("far_limit", NEAR); m.set_shader_parameter("soft", 1.0)
			"small": m.set_shader_parameter("far_limit", NEAR + 8.0); m.set_shader_parameter("soft", 0.6)      # inside the tiles that are loaded, or a whole tile of flowers appears at once
			"far": m.set_shader_parameter("near_limit", NEAR * 0.9); m.set_shader_parameter("far_limit", far)
			"fbush": m.set_shader_parameter("soft", 0.8); m.set_shader_parameter("near_limit", NEAR * 0.9); m.set_shader_parameter("far_limit", [200.0, 280.0, 360.0][Game.quality])
			"solid": m.set_shader_parameter("far_limit", 900.0); m.set_shader_parameter("height_sway", 0.0)   # walls stand, cloth and vines move
			"land", "landfar": m.set_shader_parameter("far_limit", 1e5); m.set_shader_parameter("height_sway", 0.0)
		_mats[kind] = m
	return _mats[kind]
# Hewn rock in front of the scarps: full detail near by, one light mesh per larger tile further away.
func _build_cliffs() -> void:
	var f := FileAccess.get_file_as_bytes("res://assets/world/cliffs.bin").to_float32_array(); var near := {}; var mat := _mat("cliff"); var light := _mat("cliff_far") if Game.quality > 0 else mat; var reach: float = [90.0, 130.0, 180.0][Game.quality]
	for i in range(0, f.size(), 7):
		var p := Vector3(f[i], f[i + 1], f[i + 2]); var t := Transform3D(Basis(Vector3.UP, f[i + 3]).scaled_local(Vector3(f[i + 4], f[i + 5], f[i + 4])), p); var k := int(f[i + 6])
		var a := Vector3i(int((p.x + HALF) / 100.0), int((p.z + HALF) / 100.0), k)
		if not near.has(a): near[a] = []
		near[a].append(t)
	var n := 0
	for k in near:
		var L: Array = near[k]; var mid := Vector3.ZERO; for t in L: mid += t.origin
		mid /= L.size(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = prop_mesh("cliff_%d_%d" % [[4, 8, 13][k.z / 2], k.z % 2]); mm.instance_count = L.size()
		var rows := PackedFloat32Array()
		for i in L.size():
			var B: Basis = L[i].basis; var o: Vector3 = L[i].origin; mm.set_instance_transform(i, Transform3D(B, o - mid))
			rows.append_array(PackedFloat32Array([B.x.x, B.y.x, B.z.x, o.x, B.x.y, B.y.y, B.z.y, o.y, B.x.z, B.y.z, B.z.z, o.z]))
		var m := MultiMeshInstance3D.new(); m.multimesh = mm; m.material_override = mat; m.position = mid; m.visibility_range_end = reach; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON; add_child(m); watch(m)
		# the light shape of the very same pieces takes over where these end, a little early: never a gap in the wall
		var far := prop_mesh("cliff_%d_0_far" % [4, 8, 13][k.z / 2]); var p := scatter.pack("cliff%d" % (k.z / 2), far, light)
		if p.near == 0.0:
			p.near = reach - scatter.slack - 7.0; p.far = [500.0, 800.0, 1200.0][Game.quality] * [0.38, 0.55, 1.0][k.z / 2] - 60.0
			p.node.visibility_range_begin = 0.1; watch(p.node); p.node.visibility_range_begin = 0.0      # never near the lens, so it need not open for it
		var box := mm.get_aabb(); var at := mid + box.get_center(); n += 1
		scatter.put(p, n, Vector2(at.x, at.z), Vector2(box.size.x, box.size.z).length() * 0.5, at.y - box.size.y * 0.5, at.y + box.size.y * 0.5, rows)
func _build_altars() -> void:
	for s in meta.sites:
		if s == "hearthwall": continue
		var p := site_pos(s); var tinted := "altar_" + biome_at(p.x, p.z); place_static(tinted if ResourceLoader.exists("res://assets/props/%s.glb" % tinted) else "altar", p, 0.0); solids.append([p, 0.9])
		for i in 7: var a := i * TAU / 7.0 + 0.22; solids.append([p + Vector3(cos(a), 0, sin(a)) * 3.45, 0.45])
## where the lit things are on the village props (local position, halo size, strength)
const _PANES := [[Vector3(-1.68, 1.92, -2.05), 2.1, 0.6], [Vector3(1.68, 1.92, -2.05), 2.1, 0.6], [Vector3(-2.52, 1.95, 0.85), 1.8, 0.45], [Vector3(2.52, 1.95, 0.85), 1.8, 0.45], [Vector3(0, 1.95, 2.05), 1.8, 0.45], [Vector3(0.86, 2.1, -2.4), 2.3, 0.7]]
const _FIRELIGHT := Color(1.0, 0.62, 0.25); const _GLASS := Color(0.32, 0.85, 0.78); const _SALTLIGHT := Color(1.0, 0.77, 0.345); const _FENLIGHT := Color(0.72, 0.94, 0.35); const _GALELIGHT := Color(1.0, 0.745, 0.32)      # the lake people burn fish oil behind green glass
const LAMPS := {"tent": [[Vector3(0.27, 1.5, -1.52), 2.0, 0.6]], "workbench": [[Vector3(0.82, 1.62, 0.3), 1.6, 0.5]], "pen": [[Vector3(1.22, 1.95, 2.96), 2.4, 0.7], [Vector3(0.0, 1.95, 3.2), 2.4, 0.7]], "house": _PANES, "house_b": _PANES, "house_c": _PANES,
	"quay_house_a": [[Vector3(-0.55, 2.25, -2.66), 2.0, 0.6]], "quay_house_b": [[Vector3(-1.1, 2.35, -3.0), 1.9, 0.6], [Vector3(1.1, 2.35, -3.0), 1.9, 0.6]], "quay_house_c": [[Vector3(1.15, 2.3, -2.8), 2.0, 0.6]], "quay_house_d": [[Vector3(0.35, 2.3, -2.66), 1.9, 0.55]],
	"quay_corner": [[Vector3(-1.3, 2.4, -4.06), 1.9, 0.6], [Vector3(-4.06, 2.4, -1.3), 1.9, 0.6]], "quay_inn": [[Vector3(-1.3, 2.35, -2.96), 1.9, 0.6], [Vector3(1.3, 2.35, -2.96), 1.9, 0.6]], "quay_hall": [[Vector3(-1.35, 3.6, -4.56), 2.4, 0.7], [Vector3(1.35, 3.6, -4.56), 2.4, 0.7]],
	"quay_tower": [[Vector3(0, 11.9, 0), 7.5, 1.0]], "quay_arch": [[Vector3(0, 5.3, -1.23), 2.2, 0.7], [Vector3(0, 5.3, 1.23), 2.2, 0.7]], "quay_lamp": [[Vector3(0, 2.98, 0), 3.0, 0.85]], "quay_crane": [[Vector3(0, 3.1, -0.36), 1.8, 0.6]], "quay_awning": [[Vector3(1.45, 1.75, -0.92), 1.6, 0.6]], "quay_ship": [[Vector3(-5.2, 3.55, 0), 2.2, 0.7]],
	"salt_house_a": [[Vector3(0.15, 2.05, -2.52), 1.9, 0.6]], "salt_house_b": [[Vector3(2.05, 2.1, -2.72), 1.9, 0.6]], "salt_house_c": [[Vector3(0.95, 2.0, -3.52), 1.9, 0.6]], "salt_house_d": [[Vector3(1.95, 1.95, -1.72), 1.8, 0.55]], "salt_wind": [[Vector3(0.35, 2.1, -1.95), 1.8, 0.55]],
	"salt_hall": [[Vector3(-1.85, 2.7, -6.55), 2.4, 0.7], [Vector3(1.85, 2.7, -6.55), 2.4, 0.7]], "salt_gate": [[Vector3(0, 4.45, -0.95), 2.2, 0.7], [Vector3(0, 4.45, 0.95), 2.2, 0.7]], "salt_stall": [[Vector3(-1.55, 1.7, -1.22), 1.6, 0.6]], "salt_lamp": [[Vector3(0, 2.16, -0.42), 2.8, 0.85]],
	"moor_house_a": [[Vector3(1.75, 1.5, -2.75), 1.8, 0.6]], "moor_house_b": [[Vector3(0.35, 1.6, -1.95), 1.8, 0.6]], "moor_house_c": [[Vector3(1.35, 1.5, -2.05), 1.8, 0.6]], "moor_brew": [[Vector3(1.2, 1.8, -4.3), 2.4, 0.7], [Vector3(-3.75, 1.75, -3.15), 2.0, 0.6], [Vector3(3.75, 1.75, -3.15), 2.0, 0.6]],
	"moor_lamp": [[Vector3(0, 2.08, -0.48), 3.2, 0.9]], "moor_gate": [[Vector3(-2.35, 1.3, -0.15), 2.2, 0.7], [Vector3(2.35, 1.3, -0.15), 2.2, 0.7]], "moor_stall": [[Vector3(-1.62, 1.62, -1.0), 1.6, 0.6]], "moor_punt": [[Vector3(-1.62, 1.08, -0.1), 1.4, 0.6]],
	"gale_house_a": [[Vector3(0.42, 1.5, -2.38), 1.8, 0.6]], "gale_house_b": [[Vector3(-0.28, 1.35, -3.5), 1.8, 0.6]], "gale_house_c": [[Vector3(0.1, 1.5, -1.95), 1.8, 0.6]], "gale_hall": [[Vector3(-1.55, 1.85, -5.35), 2.4, 0.7], [Vector3(1.55, 1.85, -5.35), 2.4, 0.7]],
	"gale_gate": [[Vector3(-1.55, 2.35, -0.75), 2.2, 0.7], [Vector3(1.55, 2.35, -0.75), 2.2, 0.7]], "gale_lamp": [[Vector3(0, 1.8, -0.5), 2.8, 0.85]], "gale_watch": [[Vector3(1.45, 1.62, -1.15), 2.2, 0.7]],
	"camp_ferrypost": [[Vector3(0.5, 2.08, 0.18), 1.8, 0.6]], "camp_hut": [[Vector3(1.35, 1.17, -1.25), 1.8, 0.6]],
	"house_d": [[Vector3(0.84, 2.04, -2.54), 2.0, 0.6]], "house_e": [[Vector3(-2.05, 2.13, -2.85), 1.9, 0.55], [Vector3(0, 2.13, -2.85), 1.9, 0.55], [Vector3(2.05, 2.13, -2.85), 1.9, 0.55]],
	"hall": [[Vector3(-2.15, 2.23, -5.73), 2.6, 0.7], [Vector3(2.15, 2.23, -5.73), 2.6, 0.7], [Vector3(-1.75, 2.36, -3.9), 2.0, 0.5], [Vector3(1.75, 2.36, -3.9), 2.0, 0.5]],
	"lake_house_a": [[Vector3(0.12, 1.82, -1.55), 2.0, 0.6]], "lake_house_b": [[Vector3(-0.92, 1.75, -1.6), 2.0, 0.6]], "lake_house_c": [[Vector3(0.28, 1.85, -1.98), 2.0, 0.6]], "lake_shed": [[Vector3(-2.45, 1.85, -2.22), 1.8, 0.55]], "lake_lamp": [[Vector3(0, 2.06, -0.48), 2.6, 0.8]], "stall": [[Vector3(-0.4, 1.55, 0), 1.9, 0.6]], "lamp_tall": [[Vector3(-0.58, 2.32, 0), 2.6, 0.75], [Vector3(0.58, 2.04, 0), 2.6, 0.75]], "board": [[Vector3(1.08, 1.72, -0.1), 1.5, 0.5]], "lean_to": [[Vector3(0, 1.35, -0.76), 1.8, 0.55]],
	"lamp_line": [[Vector3(-2, 2.39, 0), 1.1, 0.5], [Vector3(-1, 2.29, 0), 1.1, 0.5], [Vector3(0, 2.19, 0), 1.1, 0.5], [Vector3(1, 2.29, 0), 1.1, 0.5], [Vector3(2, 2.39, 0), 1.1, 0.5]],
	"gate_timber": [[Vector3(-3.28, 2.43, -1.28), 2.4, 0.7], [Vector3(3.28, 2.43, -1.28), 2.4, 0.7]], "lookout": [[Vector3(-1.45, 5.38, -1.5), 2.6, 0.7]], "cave_mouth": [[Vector3(-1.18, 2.12, -3.3), 2.6, 0.75]],
	"bridge_side": [[Vector3(-3, 1.28, 0), 1.6, 0.55], [Vector3(3, 1.28, 0), 1.6, 0.55]], "float_lamp": [[Vector3(0, 0.15, 0), 1.3, 0.6]], "crystal_lamp": [[Vector3(0, 1.0, 0), 1.6, 0.6]],
	"gatepost": [[Vector3(0, 2.4, 0), 2.6, 0.75]], "lantern_post": [[Vector3(0, 1.82, -0.5), 2.8, 0.8]], "forge": [[Vector3(0, 1.0, 0.1), 2.6, 0.35]], "campfire": [[Vector3(0, 0.6, 0), 3.6, 0.3]]}
## one draw call of soft additive cards round every lamp and window placed with place_many
func place_halos(many: Dictionary, parent: Node = null) -> void:
	if headless: return
	_flames(many, parent if parent else self)
	var at := []
	for n in many: if LAMPS.has(n): for t in many[n]: for l in LAMPS[n]: at.append([t * (l[0] as Vector3), l[1], l[2], _GLASS if n.begins_with("lake_") else _SALTLIGHT if n.begins_with("salt_") else _FENLIGHT if n.begins_with("moor_") else _GALELIGHT if n.begins_with("gale_") else _FIRELIGHT])
	if at.is_empty(): return
	var q := QuadMesh.new(); q.size = Vector2.ONE; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = at.size()
	for i in at.size(): mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * at[i][1]), at[i][0])); mm.set_instance_custom_data(i, Color(at[i][2], 0, 0)); mm.set_instance_color(i, at[i][3])
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/halo.gdshader"); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 2.0; (parent if parent else self).add_child(mi)
## fires: foot, width, height and how broad (see flame.gdshader)
const FLAMES := {"gale_hearth": [[Vector3(0, 0.15, 0.1), 1.0, 0.9, 1.0]], "moor_kettle": [[Vector3(0, 0.15, 0), 0.9, 0.7, 1.0]], "moor_brew": [[Vector3(-2.35, 0.15, -3.75), 0.6, 0.6, 0.9]], "campfire": [[Vector3(0, 0.10, 0), 0.95, 1.05, 1.0]], "forge": [[Vector3(-0.30, 0.80, 0.18), 0.46, 0.50, 0.9], [Vector3(0.12, 0.80, 0.10), 0.56, 0.62, 1.0], [Vector3(0.44, 0.80, 0.22), 0.36, 0.40, 0.7]]}
func _flames(many: Dictionary, parent: Node) -> void:
	var at := []; for n in many: if FLAMES.has(n): for t in many[n]: for f in FLAMES[n]: at.append([t * (f[0] as Vector3), f[1], f[2], f[3]])
	if at.is_empty(): return
	var q := QuadMesh.new(); q.size = Vector2.ONE; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = at.size()
	for i in at.size(): mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(at[i][1], at[i][2], at[i][1])), at[i][0])); mm.set_instance_custom_data(i, Color(fposmod(i * 0.37 + 0.13, 1.0), at[i][3], 0))
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/flame.gdshader"); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.extra_cull_margin = 1.0; parent.add_child(mi)
## many copies of one still prop in one draw call (village clutter, walls, houses)
func place_many(n: String, at: Array, shadows := true) -> MultiMeshInstance3D:
	if headless: return null
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = prop_mesh(n); mm.instance_count = at.size()
	for i in at.size(): mm.set_instance_transform(i, at[i])
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = prop_mat("solid"); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); watch(mi); return mi
## A building by itself: out of sight it costs nothing, from 27 m on its plainer stand-in is drawn, from 72 m on the plainest,
## however wide the screen is.
func place_building(n: String, p: Vector3, rot: float, sc := 1.0, parent: Node = null) -> MeshInstance3D:
	var m := place_static(n, p, rot, sc, parent); m.visibility_range_end = 900.0
	if not headless: m.lod_bias = Land.bias(27.0, 0.075)
	return m
func place_static(n: String, p: Vector3, rot: float, sc := 1.0, parent: Node = null) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = prop_mesh(n) if not headless else null; m.material_override = prop_mat("solid") if not headless else null; m.position = p; m.rotation.y = rot; m.scale = Vector3.ONE * sc; (parent if parent else self).add_child(m); watch(m); return m

var sky: Sky                  # the open one
var roof: Sky                 # what stands in for it under a roof: one flat colour
## The colour of what lies beyond the walls down there.
func backdrop(c: Color) -> void: env.background_color = c; (roof.sky_material as ShaderMaterial).set_shader_parameter("shade", c)
func _build_sky() -> void:
	var we := WorldEnvironment.new(); env = Environment.new(); we.environment = env; add_child(we); sky_mat = ShaderMaterial.new(); sky_mat.shader = load("res://shaders/sky.gdshader"); sky_mat.set_shader_parameter("noise_tex", _tex.noise); sky_mat.set_shader_parameter("cloud_tex", _tex.clouds)
	roof = Sky.new(); var plain := ShaderMaterial.new(); plain.shader = load("res://shaders/roof.gdshader"); roof.sky_material = plain; roof.radiance_size = Sky.RADIANCE_SIZE_32; roof.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	var sk := Sky.new(); sky = sk; sk.sky_material = sky_mat; sk.radiance_size = Sky.RADIANCE_SIZE_32; sk.process_mode = Sky.PROCESS_MODE_INCREMENTAL; env.sky = sk; env.background_mode = Environment.BG_SKY; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_sky_affect = 0.0; env.fog_aerial_perspective = 0.0; env.tonemap_mode = Environment.TONE_MAPPER_LINEAR

	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL if Game.quality < 2 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; sun.directional_shadow_max_distance = [40.0, 56.0, 110.0][Game.quality]; sun.shadow_bias = 0.06; sun.shadow_normal_bias = 1.5; sun.shadow_opacity = 0.85; add_child(sun)
func _build_weather() -> void:
	for d in [["rain", 700, Vector2(0.02, 0.7), Color(0.75, 0.88, 1.0, 0.5), 26.0, 0.9], ["snow", 420, Vector2(0.07, 0.07), Color(1, 1, 1, 0.9), 3.0, 6.0], ["ashfall", 300, Vector2(0.06, 0.06), Color(0.35, 0.3, 0.3, 0.9), 2.0, 7.0], ["sandstorm", 420, Vector2(0.5, 0.03), Color(0.95, 0.82, 0.55, 0.5), 1.0, 1.4], ["motes", 60, Vector2(0.05, 0.05), Color(1, 0.95, 0.6, 0.9), -0.15, 6.0]]:
		var p := CPUParticles3D.new(); p.amount = int(d[1] * [0.4, 0.75, 1.0][Game.quality]); p.lifetime = d[5]; p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; p.emission_box_extents = Vector3(18, 2 if d[0] != "motes" else 5, 18); p.direction = Vector3(1, 0, 0.3) if d[0] == "sandstorm" else Vector3.DOWN; p.spread = 8.0; p.gravity = Vector3.ZERO; p.initial_velocity_min = absf(d[4]) * (16.0 if d[0] == "sandstorm" else 0.85); p.initial_velocity_max = absf(d[4]) * (22.0 if d[0] == "sandstorm" else 1.1)
		var q := QuadMesh.new(); q.size = d[2]; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = d[3]; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y if d[0] == "rain" else BaseMaterial3D.BILLBOARD_ENABLED; m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; m.distance_fade_min_distance = 1.5; m.distance_fade_max_distance = 6.0; q.material = m; p.mesh = q; p.emitting = false; p.position.y = 14.0 if d[0] != "motes" else 2.0; p.preprocess = 2.0; p.local_coords = false; _fx[d[0]] = p; add_child(p)

## The weather's own materials, for the warm-up.
func airs() -> Array: return _fx.values().map(func(p): return [p.mesh.material, "m"])

# ---- per frame ----
func update_focus(p: Vector3) -> void:
	focus = p
	if headless: return
	RenderingServer.global_shader_parameter_set("player_pos", p); shader_pos = p
	if p.x > Rooms.EAST: return      # the town outside stays as it is, ready for the way out
	_water.position = Vector3(snappedf(p.x, 40), 0, snappedf(p.z, 40))
	for k in _fx: _fx[k].global_position = p + Vector3(0, 13.0 if k != "motes" else 2.5, 0)
	if p.distance_squared_to(_last) > 64.0:
		var jumped := p.distance_squared_to(_last) > 1600.0      # a door, an altar, a new start
		_last = p; _stream()
		if jumped: stream_all()
func _stream() -> void:
	var K: float = [0.7, 1.0, 1.4][Game.quality]; var relay := false
	for s in 169:
		if _super[s] == null: continue
		var e := maxf(absf((s % 13 + 0.5) * 256.0 - HALF - focus.x), absf((s / 13 + 0.5) * 256.0 - HALF - focus.z)) - 96.0; var l := 9 if e < 230.0 * K else (0 if e < 480.0 * K else 1)
		if not _kept(s, 256.0): l = 1
		if l != _slod[s]: _slod[s] = l; relay = true
	for c in NC * NC:
		if _chunks[c] == null: continue
		var big: bool = _slod[(c / NC / 4) * 13 + (c % NC) / 4] < 9
		if big:
			if _lod[c] != 9: _lod[c] = 9; relay = true
			continue
		var d := maxf(absf((c % NC + 0.5) * CHUNK - HALF - focus.x), absf((c / NC + 0.5) * CHUNK - HALF - focus.z))
		var l := 0 if d < 110 * K else (1 if d < 230 * K else (2 if d < 480 * K else 3))
		# from inside Hearthwall's walls the land behind the houses is half hidden: the next coarser grid serves
		if l == 0 and Vector2(focus.x, focus.z - 360.0).length() < 40.0 and Vector2(maxf(0.0, absf((c % NC + 0.5) * CHUNK - HALF) - CHUNK * 0.5), maxf(0.0, absf((c / NC + 0.5) * CHUNK - HALF - 360.0) - CHUNK * 0.5)).length() > 20.0: l = 1
		if not _kept(c, CHUNK): l = 3
		var off := int(d > 126.0)      # no spot of it nearer than sixty metres, wherever the lens hangs about the Warden
		if l != _lod[c] or off != _off[c]: _lod[c] = l; _off[c] = off; relay = true
	if relay: _lay_ground()
	# what is to be seen now, and what is made ready a little further out, so that nothing is seen to appear
	var want := {}; var ahead := {}; var R := NEAR + 10.0 + LEAD; var r := int(ceil(R / CHUNK)); var cx := int((focus.x + HALF) / CHUNK); var cz := int((focus.z + HALF) / CHUNK)
	for j in range(cz - r, cz + r + 1):
		for i in range(cx - r, cx + r + 1):
			if i < 0 or j < 0 or i >= NC or j >= NC: continue
			var d := Vector2(maxf(0.0, absf((i + 0.5) * CHUNK - HALF - focus.x) - CHUNK * 0.5), maxf(0.0, absf((j + 0.5) * CHUNK - HALF - focus.z) - CHUNK * 0.5)).length()
			if d < R: ahead[j * NC + i] = d
			if d < NEAR + 10.0: want[j * NC + i] = true
	_bring(_near, ahead, want, false)
	var fw := {}; var fa := {}; var F: float = prop_mat("far").get_shader_parameter("far_limit"); var sc := 256.0; var fr := int(ceil((F + 180 + LEAD) / sc)); var fx := int((focus.x + HALF) / sc); var fz := int((focus.z + HALF) / sc)
	for j in range(fz - fr, fz + fr + 1):
		for i in range(fx - fr, fx + fr + 1):
			if i < 0 or j < 0 or i >= 13 or j >= 13: continue
			var d := Vector2((i + .5) * sc - HALF - focus.x, (j + .5) * sc - HALF - focus.z).length()
			if d < F + 180 + LEAD: fa[j * 13 + i] = d
			if d < F + 180: fw[j * 13 + i] = true
	_bring(_far, fa, fw, true)
	_jobs.sort_custom(func(u, v): return u.d > v.d)      # the nearest last: it is taken first

# ---- inside a city (City) ----
var held := Rect2()          # the ground that stays as it is; all beyond it takes its plainest shape and stands bare
func hold(box: Rect2, forest := false) -> void:
	if box == held: return
	held = box; _forest = forest
	if headless: return
	_stream()      # which lays the land anew and says what is to be seen
## Is the tile of this number, `size` metres square, on the ground that is held?
func _kept(key: int, size: float) -> bool:
	if not held.has_area(): return true
	var n := NC if size == CHUNK else 13
	return held.intersects(Rect2((key % n) * size - HALF, (key / n) * size - HALF, size, size))
## Trees and rocks of the far field go altogether, unless the city stands in a forest: then the wood about it stays.
var _forest := false
func _wooded(key: int, far: bool) -> bool: return not held.has_area() or (_forest and _kept(key, 256.0) if far else _kept(key, CHUNK))

## Land arrives quietly: what is missing is written down and made a piece at a time, a little each frame.
const LEAD := 48.0            # how much further out than it is seen a tile is made
const PIECE_USEC := 1000      # what a frame spends on it, one piece at least
var _jobs: Array = []         # {key, far, d, todo, at, by, all, node}
func _bring(have: Dictionary, ahead: Dictionary, want: Dictionary, far: bool) -> void:
	for c in have.keys():
		if not ahead.has(c):
			have[c].node.queue_free(); have.erase(c)
			if far: _show_far(c, false); _strewn.erase(c)
		else: _show(c, have[c].node, want.has(c), far)
	var coming := {}
	for j in _jobs.duplicate():
		if j.far != far: continue
		if not ahead.has(j.key):
			if j.node: j.node.queue_free()
			if far: _strewn.erase(j.key)
			_jobs.erase(j)
		else: j.d = ahead[j.key]; j.show = want.has(j.key); coming[j.key] = true
	for c in ahead:
		if have.has(c) or coming.has(c): continue
		var cs := []
		if far:
			for b in 4: for a in 4: var X: int = (c % 13) * 4 + a; var Z: int = (c / 13) * 4 + b; if X < NC and Z < NC: cs.append(Z * NC + X)
		else: cs = [c]
		var job := _job(c, cs, far); job.d = ahead[c]; job.show = want.has(c); _jobs.append(job)

## How many tiles that should be in sight are not there yet (the walk in tools/perf.sh counts them).
func late() -> int: return _jobs.filter(func(j): return j.show).size()
## Makes pieces of the waiting land until the frame's share of time is used up.
func stream_step(_dt := 0.0) -> void:
	var t0 := Time.get_ticks_usec()
	while not _jobs.is_empty():
		var j: Dictionary = _jobs.back()
		if _piece(j):
			_jobs.pop_back(); _show(j.key, j.node, j.show, j.far)
			(_far if j.far else _near)[j.key] = {"node": j.node, "props": j.all}
		if Time.get_ticks_usec() - t0 >= PIECE_USEC: return
## Everything waiting, at once: after a jump the picture is dark anyway.
func stream_all() -> void:
	while not _jobs.is_empty():
		var j: Dictionary = _jobs.pop_back()
		while not _piece(j): pass
		_show(j.key, j.node, j.show, j.far); (_far if j.far else _near)[j.key] = {"node": j.node, "props": j.all}

func _job(key: int, cs: Array, far: bool) -> Dictionary:
	var todo: Array = []
	for c in cs:
		todo.append(["things", c])
		if not far: todo.append(["lip", c]); todo.append(["poles", c]); todo.append(["roots", c])
	todo.append(["sort", 0])
	return {"key": key, "far": far, "todo": todo, "at": 0, "by": {}, "all": [], "node": null, "d": 0.0, "show": true}
## One step of making a tile. True when the tile is complete.
func _piece(j: Dictionary) -> bool:
	var step: Array = j.todo[j.at]; j.at += 1; var by: Dictionary = j.by
	match step[0]:
		"things": _things(step[1], j.far, by, j.all)
		"lip": _lip(step[1], by)
		"poles": _poles(step[1], by)
		"roots": _roots(step[1], by)
		"sort":      # now the kinds are known: each loads its model, then stands up its copies, one piece apiece
			j.node = Node3D.new(); j.node.visible = false; add_child(j.node)
			for t in by:
				var shape := _shape(t, j.far)
				if not _meshes.has(shape): j.todo.append(["load", shape])
				j.todo.append(["stand", t])
		"load": _has_cards(prop_mesh(step[1]))
		"stand": _stand(j.node, step[1], by[step[1]], j.far, j.key)
	if j.at < j.todo.size(): return false
	if not j.far: for q in j.all: if Game.P.harvest.has(str(q.i)): q.mm.set_instance_transform(q.mi, _xf(q))      # gathered while it was in the making
	return true

func _things(c: int, far: bool, by: Dictionary, all: Array) -> void:
	for q in chunk_props(c):
		if far and not q.type in HAS_FAR and not q.type in MIDWAY and not (q.type in ["bush", "rock_b", "rock_c"] and biome_at(q.pos.x, q.pos.z) in DRESSED): continue
		var t: String = q.type
		# three habits of oak, one to each stretch of country: variety without another draw call in a tile
		if t == "oak": t = ["oak", "oak_b", "oak_c"][(int((q.pos.x + HALF) / 256.0) + 2 * int((q.pos.z + HALF) / 256.0)) % 3]
		if REGIONAL.has(t):
			var alt: Array = REGIONAL[t].get(biome_at(q.pos.x, q.pos.z), []); if not alt.is_empty(): t = alt[q.i % alt.size()]
		if not far: _litter(q, by)
		if not by.has(t): by[t] = []
		by[t].append(q); all.append(q)
var _far_shapes := {}         # kind -> the name of its model for the middle distance
func _shape(t: String, far: bool) -> String:
	if not far: return t
	if not _far_shapes.has(t): _far_shapes[t] = t + "_far" if ResourceLoader.exists("res://assets/props/%s_far.glb" % t) else t
	return _far_shapes[t]
func _show(key: int, node: Node3D, on: bool, far: bool) -> void:
	node.visible = on and _wooded(key, far)
	if far: _show_far(key, node.visible)
func _show_far(tile: int, on: bool) -> void:
	for e in _strewn.get(tile, []):
		if not on: scatter.drop(e[0], e[1])
		elif not e[0].cells.has(e[1]): scatter.put(e[0], e[1], e[2], e[3], e[4], e[5], e[6])
## Far things of one kind go by squares of 64 m into the pack of their shape: only what lies in view is drawn, all of it at once.
func _strew(t: String, L: Array, tile: int, mat: ShaderMaterial) -> void:
	var mesh := prop_mesh(_shape(t, true)); var p := scatter.pack("%s|%d" % [mesh.resource_name, mat.get_instance_id()], mesh, mat)
	if not p.node.has_meta("seen"): p.node.set_meta("seen", true); watch(p.node); p.far = mat.get_shader_parameter("far_limit")
	var box := mesh.get_aabb(); var reach := box.size.length(); var squares := {}
	for q in L:
		var c := clampi(int((q.pos.z + HALF) / CHUNK), 0, NC - 1) * NC + clampi(int((q.pos.x + HALF) / CHUNK), 0, NC - 1)
		if not squares.has(c): squares[c] = []
		squares[c].append(q)
	if not _strewn.has(tile): _strewn[tile] = []
	for c in squares:
		var lo := 1e9; var hi := -1e9; var wide := 0.0
		for q in squares[c]: lo = minf(lo, q.pos.y - 2.0); hi = maxf(hi, q.pos.y + box.end.y * q.scale); wide = maxf(wide, reach * q.scale)
		_strewn[tile].append([p, c, Vector2((c % NC + 0.5) * CHUNK - HALF, (c / NC + 0.5) * CHUNK - HALF), CHUNK * 0.72 + wide, lo, hi, _rows(squares[c]), squares[c]])
func _rows(L: Array) -> PackedFloat32Array:
	var data := PackedFloat32Array(); data.resize(L.size() * 12); var k := 0
	for q in L:
		var x := _xf(q); var B := x.basis; var o := x.origin
		data[k] = B.x.x; data[k + 1] = B.y.x; data[k + 2] = B.z.x; data[k + 3] = o.x; data[k + 4] = B.x.y; data[k + 5] = B.y.y; data[k + 6] = B.z.y; data[k + 7] = o.y
		data[k + 8] = B.x.z; data[k + 9] = B.y.z; data[k + 10] = B.z.z; data[k + 11] = o.z; k += 12
	return data
## Something was gathered or has grown back: the squares it stands in are written anew. `i` null: all of them.
func _restrew(i: Variant) -> void:
	for tile in _strewn: for e in _strewn[tile]:
		if i != null and not e[7].any(func(q): return q.i == i): continue
		e[6] = _rows(e[7])
		if e[0].cells.has(e[1]): scatter.put(e[0], e[1], e[2], e[3], e[4], e[5], e[6])
func _stand(node: Node3D, t: String, L: Array, far: bool, tile := -1) -> void:
	if far: _strew(t, L, tile, prop_mat("fbush" if t in BUSHY or t in MIDWAY else (("rock" if t.begins_with("rock_") else "") + "far" + ("_still" if not t.begins_with("rock_") and _stony(t) else "")))); return
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = prop_mesh(_shape(t, far)); mm.instance_count = L.size()
	for i in L.size(): var q: Dictionary = L[i]; q["mm"] = mm; q["mi"] = i; mm.set_instance_transform(i, _xf(q))
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = prop_mat("fbush" if far and (t in BUSHY or t in MIDWAY) else (("rock" if t.begins_with("rock_") else "") + ("far" if far else ("small" if t in SMALL and not t in MIDWAY and not (t in BUSHY and biome_at(L[0].pos.x, L[0].pos.z) in DRESSED) else "near")) + ("_still" if not t.begins_with("rock_") and _stony(t) else ""))); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if far or t in ["fern", "reeds", "flowerpatch", "drytuft", "scree", "marram", "moorgrass", "glowfrond", "drift"] or (Game.quality == 0 and t in SMALL) else GeometryInstance3D.SHADOW_CASTING_SETTING_ON; node.add_child(mi); watch(mi)
## Is the land of this name anywhere on the tile?
func _has_land(c: int, land: String) -> bool:
	var want: int = meta.biomes.find(land)
	var i0 := (c % NC) * 8; var j0 := (c / NC) * 8      # the chart of the lands has a square every 8 m
	for j in range(j0, mini(j0 + 9, 401)):
		for i in range(i0, mini(i0 + 9, 401)):
			if biome_raw[j * 401 + i] == want: return true
	return false
## Stone and crystal never lean with the wind.
func _stony(t: String) -> bool:
	for k in ["crystal", "coral", "cactus", "oreknob", "vent", "rock", "basalt", "shells", "driftwood", "charred", "deadtree", "bones", "charstump", "slabs", "mossroot", "moonstone", "mossstump", "slate", "fulgurite", "snowmound", "cairn", "scree", "fancoral", "geode", "menhir", "drift", "icespire", "pathroot"]:
		if k in t: return true
	return false
## Poles with red cloth stand beside the roads over the snow, so that the way is never lost.
func _poles(c: int, by: Dictionary) -> void:
	if not _has_land(c, "frostveil"): return
	var x0 := (c % NC) * CHUNK - HALF; var z0 := (c / NC) * CHUNK - HALF
	for j in 5:
		for i in 5:
			var rng := RandomNumberGenerator.new(); rng.seed = hash(Vector2i(int(x0) + i, int(z0) + j))
			for k in 6:
				var p := Vector3(x0 + (i + rng.randf()) * CHUNK / 5.0, 0, z0 + (j + rng.randf()) * CHUNK / 5.0); var t := trodden(p.x, p.z)
				if t < 0.12 or t > 0.45 or biome_at(p.x, p.z) != "frostveil": continue
				p.y = height_at(p.x, p.z)
				if not by.has("snowpole"): by["snowpole"] = []
				by["snowpole"].append({"i": -1, "type": "snowpole", "pos": p, "scale": rng.randf_range(0.9, 1.15), "rot": rng.randf_range(-0.3, 0.3)})
				break
## Mossy roots of the old trees lie across the ways through the wood.
func _roots(c: int, by: Dictionary) -> void:
	if not _has_land(c, "whisperwood"): return
	var x0 := (c % NC) * CHUNK - HALF; var z0 := (c / NC) * CHUNK - HALF
	for j in 3:
		for i in 3:
			var rng := RandomNumberGenerator.new(); rng.seed = hash(Vector2i(int(x0) * 3 + i, int(z0) * 3 + j))
			for k in 24:
				var p := Vector3(x0 + (i + rng.randf()) * CHUNK / 3.0, 0, z0 + (j + rng.randf()) * CHUNK / 3.0)
				if trodden(p.x, p.z) < 0.9 or biome_at(p.x, p.z) != "whisperwood" or Towns.inside(p, 14.0): continue
				var best := 0.0; var along := 0.0       # the way runs where the ground stays trodden
				for a in 8:
					var u := Vector2.from_angle(a * PI / 8.0) * 5.0; var s := trodden(p.x + u.x, p.z + u.y) + trodden(p.x - u.x, p.z - u.y)
					if s > best: best = s; along = a * PI / 8.0
				p.y = height_at(p.x, p.z); var across := Vector2.from_angle(along + PI * 0.5) * 2.8
				if absf(height_at(p.x + across.x, p.z + across.y) - p.y) > 0.3 or absf(height_at(p.x - across.x, p.z - across.y) - p.y) > 0.3: continue     # only where the ground lies level under its whole length
				if not by.has("pathroot"): by["pathroot"] = []
				by["pathroot"].append({"i": -1, "type": "pathroot", "pos": p, "scale": rng.randf_range(0.85, 1.15), "rot": atan2(-cos(along), -sin(along))})
				break
## Reeds and water-worn stones stand in groups at the lip of the lakes; scattered here, nothing to gather.
func _lip(c: int, by: Dictionary) -> void:
	var x0 := (c % NC) * CHUNK - HALF; var z0 := (c / NC) * CHUNK - HALF; var n := _shore.get_width()
	for j in 16:
		for i in 16:
			var at := Vector2(x0 + i * 4.0 + 2.0, z0 + j * 4.0 + 2.0)
			if _shore.get_pixel(clampi(int((at.x + HALF) / (HALF * 2.0) * n), 0, n - 1), clampi(int((at.y + HALF) / (HALF * 2.0) * n), 0, n - 1)).r * 15.94 > 6.0: continue
			var rng := RandomNumberGenerator.new(); rng.seed = hash(Vector2i(int(at.x), int(at.y)))
			if rng.randf() > 0.34 or not biome_at(at.x, at.y) in ["mirror_lakes", "verdant_vale", "whisperwood", "stormcrest"]: continue
			var stones := rng.randf() < 0.55
			for k in rng.randi_range(2, 5):
				var p := Vector3(at.x + rng.randf_range(-1.8, 1.8), 0, at.y + rng.randf_range(-1.8, 1.8)); p.y = height_at(p.x, p.z)
				if p.y < (-0.05 if stones else -0.25) or p.y > 0.9: continue
				var t := "rock_a" if stones else "reeds"
				if not by.has(t): by[t] = []
				by[t].append({"i": -1, "type": t, "pos": p, "scale": (rng.randf_range(0.14, 0.5) if k else rng.randf_range(0.4, 0.75)) if stones else rng.randf_range(0.45, 0.85), "rot": rng.randf() * TAU})
func _litter(q: Dictionary, by: Dictionary) -> void:
	var here: Dictionary = LITTER.get(biome_at(q.pos.x, q.pos.z), {})
	if not here.has(q.type): return
	var l: Array = here[q.type]; if q.i % int(l[1]) != 0: return
	var d: Dictionary = q.duplicate(); d.pos += Vector3(cos(q.rot * 3.0), 0, sin(q.rot * 3.0)) * float(l[2])
	if l[0] == "drift": d.pos = q.pos + Vector3(0.86, 0, 0.50) * float(l[2]) * q.scale; d.rot = -0.53     # snow lies in the lee, all one way
	if is_nan(l[3]): d.pos.y = height_at(d.pos.x, d.pos.z)
	else:      # pads float on open water: beside the reed, or a few strides out from it
		var wet := false
		for k in [0.0, 3.0, 5.5, 8.0]:
			for j in 4:
				d.pos = q.pos + Vector3(cos(q.rot * 3.0 + j * 1.57), 0, sin(q.rot * 3.0 + j * 1.57)) * k; var h := height_at(d.pos.x, d.pos.z)
				if h < -0.25 and h > -2.5: wet = true; break
			if wet: break
		if not wet: return
		d.pos.y = l[3]
	if d.pos.y < 0.05: return
	if not by.has(l[0]): by[l[0]] = []
	by[l[0]].append(d)
func _xf(q: Dictionary) -> Transform3D:
	if Game.P.harvest.has(str(q.i)): return Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), q.pos - Vector3(0, 40, 0))
	return Transform3D(Basis(Vector3.UP, q.rot).scaled(Vector3.ONE * q.scale), q.pos - Vector3(0, 0.05, 0))
func refresh_props() -> void:
	stream_all()
	for c in _near: for q in _near[c].props: q.mm.set_instance_transform(q.mi, _xf(q))
	_restrew(null)
func hide_prop(i: Variant) -> void:
	if i is String: caves.take_ore(i)
	Game.P.harvest[str(i)] = Game.P.day
	for c in _near: for q in _near[c].props: if q.i == i: q.mm.set_instance_transform(q.mi, _xf(q)); break
	_restrew(i)
func shake_prop(q: Dictionary) -> void:
	if q.has("cave"): caves.shake(q); return
	if q.has("mm"): var tw := create_tween(); tw.tween_method(func(a: float): q.mm.set_instance_transform(q.mi, _xf(q) * Transform3D(Basis(Vector3.FORWARD, sin(a * 30.0) * 0.05 * (1.0 - a)))), 0.0, 1.0, 0.35)

var hour := -1.0               # a picture may be lit for another hour than the world is at
func _process(dt: float) -> void:
	if headless: return
	if main: _unhide()
	stream_step(dt)
	Game.adapt(dt)
	_t += dt
	var c: float = hour if hour >= 0.0 else Game.P.clock; var ang := (c - 0.25) * TAU; var alt := sin(ang); var day := smoothstep(-0.16, 0.10, alt); var gold := smoothstep(0.0, 0.75, 1.0 - absf(alt - 0.10) / 0.36)
	var B: Dictionary = DB.biomes[Game.biome]; weather = Game.weather_in(Game.biome); var k := clampf(dt * 0.5, 0.0, 1.0) if _t > 0.3 else 1.0
	var over: float = {"rain": .85, "storm": 1.0, "fog": .55, "snow": .7, "ashfall": .8, "sandstorm": .6}.get(weather, 0.0); var dark: float = B.get("dark", 0.0)
	var T := {"fog": Color(B.fog), "sky": Color(B.sky), "amb": Color(B.ambient)}
	for q in T: _mix[q] = _mix.get(q, T[q]).lerp(T[q], k)
	var mo: Array = MOODS.get(Game.biome, ["#ffffff", "#b4cfe8", 0.0, 0.0, 0.0, 840.0, "#ffffff"]); for q in [["cl", 0], ["cd", 1], ["sc", 6]]: _mix[q[0]] = _mix.get(q[0], Color(mo[q[1]])).lerp(Color(mo[q[1]]), k)
	for q in [["ct", mo[2]], ["veil", mo[3]], ["ds", mo[4]], ["over", over], ["dark", dark], ["fogd", {"fog": 150.0, "storm": 420.0, "rain": 480.0, "snow": 340.0, "sandstorm": 130.0, "ashfall": 330.0}.get(weather, mo[5]) * (0.7 if dark and weather != "clear" else 1.0)], ["au", 1.0 if weather == "aurora" else 0.0]]: _mix[q[0]] = lerpf(_mix.get(q[0], q[1]), q[1], k)
	var night := Color("#2a3f74"); var o: float = _mix.over; var lum := lerpf(0.10, 1.0, day)
	var hor: Color = (_mix.fog as Color).lerp(Color("#9aa6b0"), o * 0.6).lerp(Color("#ffb27a"), gold * 0.82 * (1.0 - o)).lerp(night * 0.9, 1.0 - day); var top: Color = (_mix.sky as Color).lerp(Color("#76828e"), o * 0.8).lerp(Color("#6f7cc4"), gold * 0.62).lerp(Color("#0e1a4a"), 1.0 - day)
	_flash = maxf(0.0, _flash - dt * 3.5)
	if weather == "storm" and randf() < dt * 0.14: _flash = 1.0; Sfx.play("thunder")
	sky_mat.set_shader_parameter("top", top); sky_mat.set_shader_parameter("horizon", hor); sky_mat.set_shader_parameter("grey", maxf(smoothstep(0.35, 0.95, o), _mix.veil)); sky_mat.set_shader_parameter("stars", maxf((1.0 - day) * (1.0 - o), _mix.ds)); sky_mat.set_shader_parameter("aurora", _mix.au)
	var up := alt > -0.04; var fogc: Color = _mix.fog; var tint := clampf(fogc.s * 1.5 - 0.30 + _mix.dark * 0.5, 0.0, 0.62) * day; sky_mat.set_shader_parameter("cloud_lit", Color("#ffffff").lerp(Color("#ffd3a0"), gold * 0.95).lerp(Color("#98a0a8"), o * 0.7).lerp(Color("#5d74b4"), 1.0 - day).lerp(fogc.lightened(0.18), tint).lerp(_mix.cl, _mix.ct * day) * lerpf(0.72, 1.0, day)); sky_mat.set_shader_parameter("cloud_dark", Color("#b4cfe8").lerp(Color("#d1909c"), gold * 0.85).lerp(Color("#6c747c"), o * 0.8).lerp(Color("#1c2850"), 1.0 - day).lerp(fogc.darkened(0.35), tint).lerp(_mix.cd, _mix.ct * day)); sky_mat.set_shader_parameter("moon", 0.0 if up else 1.0)
	var a2 := ang if up else ang + PI; var dir := Vector3(cos(a2) * 0.85, maxf(absf(sin(a2)), 0.22), 0.42 + 0.2 * sin(a2)).normalized(); sun.look_at_from_position(dir * 10.0, Vector3.ZERO, Vector3.UP); sky_mat.set_shader_parameter("sun_dir", dir); sky_mat.set_shader_parameter("sun_col", Color("#fff0c8") if up else Color("#c8d8ff") * 0.5)
	sun.light_color = Color("#fff3dc").lerp(Color("#ffa257"), gold * 0.88) if up else Color("#8aa8f0"); sun.light_color *= _mix.sc; sun.light_energy = lerpf(0.74, 0.70 + gold * 0.10, day) * (1.0 - o * 0.45) * (1.0 - _mix.dark * 0.62) + _flash * 1.4
	var amb: Color = (_mix.amb as Color).lerp(Color("#4a62b8"), 1.0 - day); var fill: float = lerpf(0.25, 0.45, day) * (1.0 - _mix.dark * 0.25) + o * 0.10 + _flash * 0.5; var gw := gold * day * (1.0 - o); var sf: Color = amb.lerp(Color("#b2c2e4"), 0.62).lerp(Color("#b79ac8"), gw * 0.70) * fill; var gf: Color = amb.lerp(Color("#d0b478"), 0.5).lerp(Color("#e0905c"), gw * 0.60) * fill * (0.62 + gw * 0.16)
	RenderingServer.global_shader_parameter_set("moonlit", (1.0 - day) * (1.0 - _mix.dark * 0.5)); RenderingServer.global_shader_parameter_set("glow_far", clampf(maxf(1.0 - day, _mix.dark * 1.4), 0.12, 1.0)); RenderingServer.global_shader_parameter_set("sky_fill", Vector3(sf.r, sf.g, sf.b)); _under = move_toward(_under, 1.0 if Game.biome == "cinderlands" else 0.0, dt * 0.5 if _t > 0.3 else 1.0); gf = gf.lerp(Color(1.0, 0.34, 0.08) * 0.85, _under)     # the burnt country is lit warm from below
	RenderingServer.global_shader_parameter_set("ground_fill", Vector3(gf.r, gf.g, gf.b))
	env.ambient_light_color = amb; env.ambient_light_energy = 0.04; env.fog_light_color = hor.lerp(top, 0.44 * day * (1.0 - o) * (1.0 - gold * 0.6)) * (1.0 - 0.31 * day * (1.0 - o * 0.6)) * (1.0 - 0.24 * o); env.fog_light_energy = 1.0; env.fog_density = lerpf(0.86, 1.0, o); env.fog_depth_begin = _mix.fogd * 0.03; env.fog_depth_end = _mix.fogd; env.fog_depth_curve = 0.92; env.fog_sky_affect = 0.0
	sky_mat.set_shader_parameter("ridges", move_toward(float(sky_mat.get_shader_parameter("ridges") if sky_mat.get_shader_parameter("ridges") != null else 0.0), 1.0 if Game.biome in ["verdant_vale", "whisperwood", "mirror_lakes"] else 0.0, k))
	for q in [["crags", Game.biome in ["stormcrest", "frostveil"]], ["snowy", Game.biome == "frostveil"], ["volcano", Game.biome == "cinderlands"]]:
		var was = sky_mat.get_shader_parameter(q[0]); sky_mat.set_shader_parameter(q[0], move_toward(0.0 if was == null else float(was), 1.0 if q[1] else 0.0, k))
	sky_mat.set_shader_parameter("sea", env.fog_light_color.darkened(0.06)); sky_mat.set_shader_parameter("lava_haze", move_toward(float(sky_mat.get_shader_parameter("lava_haze") if sky_mat.get_shader_parameter("lava_haze") != null else 0.0), 1.0 if Game.biome == "cinderlands" else 0.0, k))
	_wet = move_toward(_wet, 1.0 if weather in ["rain", "storm"] else 0.0, dt * 0.1); for w in _soils.values(): w.set_shader_parameter("wet", _wet); w.set_shader_parameter("sky_col", hor)
	for w in [_water_mat, pool_mat]: w.set_shader_parameter("sky_col", hor); w.set_shader_parameter("sky_top", top); for q in ["cloud_lit", "cloud_dark", "sun_dir", "sun_col", "grey"]: w.set_shader_parameter(q, sky_mat.get_shader_parameter(q))
	_water_mat.set_shader_parameter("murk", lerpf(_water_mat.get_shader_parameter("murk") if _water_mat.get_shader_parameter("murk") != null else 0.0, 1.0 if Game.biome == "gloomfen" else 0.0, k))
	if caves: caves.air(dt); main.rooms.air(dt)
	Wind.advance(dt, c, weather, focus)
	# what falls from the sky slants with the gust that is passing
	var air := Wind.at(focus)
	for q in ["rain", "snow", "ashfall", "motes"]: _fx[q].gravity = air * (1.6 if q == "rain" else 0.22)
	_fx.sandstorm.direction = Vector3(Wind.dir.x, 0.05, Wind.dir.y)
	for q in _fx: _fx[q].emitting = q == weather or (q == "rain" and weather == "storm")
