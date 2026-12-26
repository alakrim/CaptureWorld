class_name Towns extends Node3D
## The places people live in beyond Hearthwall, all from data/towns.json: buildings and clutter, lamps, collision, a brook,
## and the people, who are only there while the Warden is near enough to see them. What they say is data/town_people.json.

const SEEN := 125.0            # people step out when the Warden is this near to the edge of a town ...
const GONE := 165.0            # ... and are put away beyond this
const SHARE := [0.5, 0.75, 1.0]      # how many of the strangers a weak phone gets
const BIG := ["house", "house_b", "house_c", "house_d", "house_e", "hall", "gate_timber", "lookout", "giant", "lake_house_a", "lake_house_b", "lake_house_c", "lake_shed", "lake_deck", "quay_wall", "quay_stairs", "quay_crane", "quay_wall_town", "salt_wall", "salt_well", "salt_sail", "moor_walk", "moor_round", "gale_wall", "gale_mast"]
const IN_BLOCKS := ["salt_wall"]
const BLOCK := 32.0
const LOW_SEEN := 80.0
const HOUSES := ["house", "house_b", "house_c", "house_d", "house_e", "hall", "gate_timber", "lake_house_a", "lake_house_b", "lake_house_c", "lake_shed",
	"quay_house_a", "quay_house_b", "quay_house_c", "quay_house_d", "quay_corner", "quay_inn", "quay_hall", "quay_tower", "quay_arch", "quay_ship", "camp_hut", "camp_ladder",
	"salt_house_a", "salt_house_b", "salt_house_c", "salt_house_d", "salt_wind", "salt_hall", "salt_gate",
	"moor_house_a", "moor_house_b", "moor_house_c", "moor_brew", "moor_gate",
	"gale_house_a", "gale_house_b", "gale_house_c", "gale_hall", "gale_gate", "gale_watch"]
const SOLID := {"well": 1.25, "bench": 0.6, "tent": 1.4, "campfire": 0.9, "workbench": 0.8, "forge": 1.1, "signpost": 0.3, "lantern_post": 0.25, "lamp_tall": 0.3,
	"cart": 1.1, "barrels": 0.6, "crates": 0.6, "woodpile": 0.7, "haybale": 0.9, "waystone": 0.45, "berrybush": 0.6, "giant": 1.9, "nest": 0.5, "strongbox": 0.45, "cache_stones": 0.6, "pen": 0.0, "planter": 0.8}
const USE := {"campfire": "campfire", "workbench": "workbench", "forge": "forge"}      # these work as a Warden's own do

static var _d := {}
static var _p := {}
static func data() -> Dictionary:
	if _d.is_empty(): _d = JSON.parse_string(FileAccess.get_file_as_string("res://data/towns.json"))
	return _d
static func words() -> Dictionary:
	if _p.is_empty(): _p = JSON.parse_string(FileAccess.get_file_as_string("res://data/town_people.json"))
	return _p
static func all() -> Array: return data().towns
static func by_id(id: String) -> Dictionary:
	for t in all(): if t.id == id: return t
	return {}
static func named(name_: String) -> String:
	for id in words().people: if words().people[id].name == name_: return id
	return ""
static func person(id: String) -> Dictionary: return words().people.get(id, {})
## The town a spot lies in (or within `extra` metres of), or {}.
static func at(x: float, z: float, extra := 0.0) -> Dictionary:
	for t in all(): if Vector2(x - t.x, z - t.z).length() < t.r + extra: return t
	return {}
static func inside(p: Vector3, extra := 0.0) -> bool: return not at(p.x, p.z, extra).is_empty()
## Where somebody can be found, whether they are out now or not.
static func whereabouts(id: String) -> Vector3:
	var who := person(id)
	if who.is_empty(): return Vector3.INF
	var t := by_id(who.town); var s: Array = t.folk[id].day; var p := Vector3(t.x + s[0], 0, t.z + s[1]); p.y = Game.world.height_at(p.x, p.z); return p

## Decks, piers and quays: a floor over the water, kept as a grid of half metres so that asking costs next to nothing.
static var _decks: Array = []      # {x, z, w, h, cells, list: [centre, yaw, half x, half z, height, ramp]}
static var _laid := false
static var _planked := PackedByteArray()      # squares of 32 m, 1 where there is any deck
static func _lay() -> void:
	_laid = true
	for t in all():
		if not t.has("deck"): continue
		var list := []; var lo := Vector2(1e9, 1e9); var hi := -lo
		for q in t.parts:
			var k: Dictionary = data().kinds.get(q[0], {})
			if not k.has("deck") and not k.has("ramp"): continue
			var c := Vector2(t.x + q[1], t.z + q[2]); var far := Vector2(k.foot[0], k.foot[1]).length() + 2.5; lo = lo.min(c - Vector2(far, far)); hi = hi.max(c + Vector2(far, far)); list.append([c, deg_to_rad(q[3]), float(k.foot[0]), float(k.foot[1]), float(t.deck), k.get("ramp", []), k.get("flight", [])])
		var d := {"x": floorf(lo.x), "z": floorf(lo.y), "w": int(hi.x - floorf(lo.x)) * 2 + 2, "h": int(hi.y - floorf(lo.y)) * 2 + 2, "list": list}; var cells := PackedByteArray(); cells.resize(d.w * d.h)
		for i in list.size():
			var e: Array = list[i]
			if not (e[6] as Array).is_empty():      # a flight of steps down the face of a wall
				for a in range(int(e[6][0] * 4.0), int(e[6][2] * 4.0) + 1): for b in range(int(e[6][1] * 4.0), int(e[6][3] * 4.0) + 1):
					var p: Vector2 = e[0] + turn(Vector2(a, b) * 0.249, e[1]); cells[int((p.y - d.z) * 2.0) * int(d.w) + int((p.x - d.x) * 2.0)] = i + 1
			for a in range(int(-e[2] * 4.0), int(e[2] * 4.0) + 1): for b in range(int(-e[3] * 4.0), int(e[3] * 4.0) + 1):
				var p: Vector2 = e[0] + turn(Vector2(a, b) * 0.249, e[1]); var at := int((p.y - d.z) * 2.0) * int(d.w) + int((p.x - d.x) * 2.0)
				if cells[at] == 0 or not (e[5] as Array).is_empty(): cells[at] = i + 1
		d["cells"] = cells; _decks.append(d)
	_planked.resize(128 * 128)
	for d in _decks:
		for j in range(int(d.z + 2048.0) >> 5, (int(d.z + 2048.0 + d.h * 0.5) >> 5) + 1): for i in range(int(d.x + 2048.0) >> 5, (int(d.x + 2048.0 + d.w * 0.5) >> 5) + 1): _planked[j * 128 + i] = 1
## The height of the planks at a spot, or -99.
static func deck_at(x: float, z: float) -> float:
	if not _laid: _lay()
	if absf(x) >= 2048.0 or absf(z) >= 2048.0 or _planked[(int(z + 2048.0) >> 5) * 128 + (int(x + 2048.0) >> 5)] == 0: return -99.0
	for d in _decks:
		var i := int((x - d.x) * 2.0); var j := int((z - d.z) * 2.0)
		if x < d.x or z < d.z or i >= d.w or j >= d.h: continue
		var k: int = d.cells[j * int(d.w) + i]
		if k == 0: return -99.0
		var e: Array = d.list[k - 1]
		if (e[5] as Array).is_empty() and (e[6] as Array).is_empty(): return e[4]
		var l := turn(Vector2(x, z) - e[0], -e[1])
		if not (e[6] as Array).is_empty(): return e[4] if l.y > e[6][3] else e[4] + lerpf(e[6][4], e[6][5], clampf((l.x - e[6][0]) / (e[6][2] - e[6][0]), 0.0, 1.0))
		return e[4] - clampf((l.y - e[5][0]) / (e[5][1] - e[5][0]), 0.0, 1.0) * e[5][2]
	return -99.0

static func dir_of(yaw: float) -> Vector2: return Vector2(-sin(yaw), -cos(yaw))
static func turn(v: Vector2, yaw: float) -> Vector2: return Vector2(v.x * cos(yaw) + v.y * sin(yaw), -v.x * sin(yaw) + v.y * cos(yaw))

var main: Main
var world: World
var live := {}                 # town id -> TownLife
var fresh := true
var nodes := {}                # town id -> what stands of it, so that a city can let the others go

func build(m: Main) -> void:
	main = m; world = Game.world
	for t in all():
		var had := world.get_child_count(); var own := get_child_count(); _raise(t)
		nodes[t.id] = (world.get_children().slice(had) + get_children().slice(own)).filter(func(n): return n is Node3D)
	for q in world.meta.pools: if not by_id(q.id).is_empty() and not world.headless: _water(q)

## What of a thing is in the way, added to `into`.
static func solids_of(n: String, f: Transform3D, sc: float, k: Dictionary, into: Array) -> void:
	if k.has("solids"):
		for s in k.solids:
			var at := f * Vector3(s[0], 0, s[1]); at.y = Game.world.height_at(at.x, at.z); into.append([at, s[2] * sc] if s.size() < 4 else [at, s[2] * sc, s[3]])
	elif n == "wall": for i in [-2.0, -1.0, 0.0, 1.0, 2.0]: into.append([f * Vector3(i, 0, 0), 0.72, 1.2])
	elif n == "fence": for i in [-0.9, 0.0, 0.9]: into.append([f * Vector3(i, 0, 0), 0.3, 1.0])
	elif n == "lamp_line": for i in [-3.0, 3.0]: into.append([f * Vector3(i, 0, 0), 0.18])
	elif n == "bridge_side": for i in range(-6, 7): into.append([f * Vector3(i * 0.5, 0, 0.0), 0.28, 1.5])
	elif float(SOLID.get(n, 0.0)) > 0.0: into.append([f.origin, float(SOLID[n]) * sc])

func _ground(t: Dictionary, x: float, z: float) -> Vector3:
	var p := Vector3(t.x + x, 0, t.z + z); p.y = world.height_at(p.x, p.z); return p

func _raise(t: Dictionary) -> void:
	var many := {}; var kinds: Dictionary = data().kinds
	var put := func(n: String, x: float, z: float, yaw: float, sc := 1.0, lift := 0.0) -> Transform3D:
		var p := _ground(t, x, z); p.y += lift
		var key := n if not n in IN_BLOCKS else "%s#%d%s" % [n, floori(x / BLOCK) * 100 + floori(z / BLOCK), "#low" if sc < 1.0 else ""]      # long runs in blocks: what is behind is not drawn, what is far is drawn plainer
		if not many.has(key): many[key] = []
		var f := Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * sc), p); many[key].append(f); return f
	var rng := RandomNumberGenerator.new(); rng.seed = hash(t.id)
	for q in t.parts:
		var n: String = q[0]; var yaw := deg_to_rad(q[3]); var sc := float(q[4]) if q.size() > 4 and q[4] is float else 1.0; var lift := 0.0
		if n in ["lake_skiff", "quay_ship", "camp_raft", "moor_punt"]: lift = -_ground(t, q[1], q[2]).y + 0.02
		if n in ["float_lamp", "bridge_side"]:
			var base := _ground(t, q[1], q[2]).y; lift = _level(t) + (0.72 if n == "bridge_side" else 0.02) - base
		var f: Transform3D = put.call(n, q[1], q[2], yaw, sc, lift); var k: Dictionary = kinds.get(n, {})
		solids_of(n, f, sc, k, world.solids)
		if k.has("smoke"): world.smoke.append([f * Vector3(k.smoke[0], k.smoke[1], k.smoke[2]), 0.8])
		if USE.has(n): main.built.append({"node": null, "town": t.id, "data": {"id": USE[n], "x": f.origin.x, "z": f.origin.z, "r": yaw}})
		if n == "campfire": main._fire(f.origin, world)
		if n in ["board", "signpost"]: main.boards.append({"town": t.id, "k": n, "pos": f.origin})
		if k.has("door") and not k.has("deck") and not k.has("paved"): _yard(t, q, k, put, rng)
		if q.size() > 5: _number(f, q[5])
	_green(t, put, rng)
	for n in many:
		if n in HOUSES:      # each on its own: out of sight it costs nothing, and far off its stand-in is drawn
			for f in many[n]: world.place_building(n, f.origin, f.basis.get_euler().y, f.basis.get_scale().x, self)
			continue
		var kind: String = n.get_slice("#", 0); var small: bool = not kind in BIG
		var mi := world.place_many(kind, many[n], not kind in ["flowerpatch", "flowerpot", "fence", "bench", "signpost", "grasstuft", "lamp_line", "float_lamp", "fern"])
		if mi: mi.visibility_range_end = (190.0 if small else 900.0) + float(t.r)
		if mi and n.ends_with("#low"): mi.visibility_range_end = LOW_SEEN      # garden walls: further off the ring wall hides them
	world.place_halos(many)

func _level(t: Dictionary) -> float:
	for q in world.meta.pools: if q.id == t.id: return q.y
	return 0.0

## What gathers about a house: pots by the door, barrels and wood along the sides, bushes and long grass behind.
func _yard(t: Dictionary, q: Array, k: Dictionary, put: Callable, rng: RandomNumberGenerator) -> void:
	var yaw := deg_to_rad(q[3]); var hx: float = k.foot[0]; var hz: float = k.foot[1]
	var spot := func(lx: float, lz: float) -> Vector2: return Vector2(q[1], q[2]) + turn(Vector2(lx, lz), yaw)
	var add := func(n: String, lx: float, lz: float, turned: float, sc := 1.0, solid := 0.0):
		var p: Vector2 = spot.call(lx, lz)
		if _busy(t, p, 0.5 if solid > 0.0 else 0.1): return
		var f: Transform3D = put.call(n, p.x, p.y, yaw + turned, sc)
		if solid > 0.0: world.solids.append([f.origin, solid])
	if q[0] == "hall":
		for e in [-1.0, 1.0]: add.call("planter", e * 4.0, -hz - 1.6, 0.0, 0.8, 0.7)
	else:
		add.call("flowerpot", 1.15, float(k.door[1]) + 0.65, 0.0); if rng.randf() < 0.6: add.call("flowerpot", -1.2, float(k.door[1]) + 0.7, 1.0)
		var side := 1.0 if rng.randf() < 0.5 else -1.0
		add.call(["barrels", "crates", "woodpile", "barrels"][rng.randi() % 4], side * (hx + 0.75), rng.randf_range(-0.6, 0.8), PI / 2, 1.0, 0.55)
		if rng.randf() < 0.35: add.call("laundry", rng.randf_range(-0.6, 0.6), hz + 2.6, 0.0)
		if rng.randf() < 0.5: add.call("fence", -side * (hx + 2.0), -hz + 0.2, 0.0)
	for i in 3: add.call("bush" if i < 2 else "fern", rng.randf_range(-hx, hx) * 1.1, hz + rng.randf_range(0.7, 1.4), rng.randf() * TAU, rng.randf_range(0.6, 1.0))
	for i in 9:
		var back := i < 5; var e := 1.0 if i % 2 else -1.0
		add.call("grasstuft", rng.randf_range(-hx, hx) if back else e * (hx + rng.randf_range(0.2, 0.6)), hz + rng.randf_range(0.2, 0.6) if back else rng.randf_range(-hz, hz), rng.randf() * TAU, rng.randf_range(0.6, 1.2))

## Lamps along the streets and green in the corners nobody walks through.
func _green(t: Dictionary, put: Callable, rng: RandomNumberGenerator) -> void:
	if t.kind == "city":
		for s in t.streets:
			var run := 6.0; var side := 1.0
			for i in s.p.size() - 1:
				var a := Vector2(s.p[i][0], s.p[i][1]); var b := Vector2(s.p[i + 1][0], s.p[i + 1][1]); var d := (b - a).normalized(); var len := a.distance_to(b)
				while run < len:
					var p := a + d * run + Vector2(-d.y, d.x) * side * (float(s.w) * 0.5 + 0.55); run += 13.0; side = -side
					if _busy(t, p, 0.9) or _on_street(t, p) or p.length() > t.r + 4.0: continue
					var f: Transform3D = put.call("lantern_post", p.x, p.y, atan2(side * -d.y, side * d.x) + PI); world.solids.append([f.origin, 0.25])
				run -= len
	if t.has("paved") or t.land in ["sunscar_dunes", "frostveil", "hollow_deep"]: return      # no ferns in the sand, the snow or the deep
	for i in int(t.r * (3.4 if t.kind == "city" else 2.0)):
		var p := Vector2.from_angle(rng.randf() * TAU) * float(t.r) * sqrt(rng.randf()) * 0.98; var n: String = ["fern", "grasstuft", "flowerpatch", "grasstuft", "bush", "fern"][i % 6]
		if _on_street(t, p, 0.9) or _busy(t, p, 1.2) or world.trodden(t.x + p.x, t.z + p.y) > 0.15 or world.pool_level(t.x + p.x, t.z + p.y) != 0.0 or world.height_at(t.x + p.x, t.z + p.y) < 0.6 or deck_at(t.x + p.x, t.z + p.y) > -90.0: continue
		put.call(n, p.x, p.y, rng.randf() * TAU, rng.randf_range(0.6, 1.15))

static func _on_street(t: Dictionary, p: Vector2, room := 0.2) -> bool:
	for s in t.streets:
		for i in s.p.size() - 1:
			if Geometry2D.get_closest_point_to_segment(p, Vector2(s.p[i][0], s.p[i][1]), Vector2(s.p[i + 1][0], s.p[i + 1][1])).distance_to(p) < float(s.w) * 0.5 + room: return true
	return t.squares.any(func(q): return Vector2(q[0], q[1]).distance_to(p) < q[2] + room)
## Something stands there already.
func _busy(t: Dictionary, p: Vector2, room: float) -> bool:
	for q in t.parts:
		var k: Dictionary = data().kinds.get(q[0], {}); var foot: Array = k.get("foot", [0.6, 0.6])
		var l := turn(p - Vector2(q[1], q[2]), -deg_to_rad(q[3])); if absf(l.x) < foot[0] + room and absf(l.y) < foot[1] + room: return true
	return false

## The level cut into a way stone.
func _number(f: Transform3D, what: String) -> void:
	if world.headless: return
	var l := Label3D.new(); l.text = what; l.font_size = 96; l.pixel_size = 0.0036; l.modulate = Color("#5a1f18"); l.outline_modulate = Color("#f0d8b0", 0.5); l.outline_size = 10; l.shaded = false; l.font = UI.display()
	l.transform = f * Transform3D(Basis(Vector3.UP, PI), Vector3(0, 0.85, -0.115)); l.visibility_range_end = 60.0; add_child(l)

## A still pool and the brook that leaves it.
func _water(q: Dictionary) -> void:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_normal(Vector3.UP); var c := Vector3(q.x, q.y, q.z)
	var rim := func(a: float) -> float: return float(q.r) * (1.0 + 0.13 * sin(3.0 * a) + 0.07 * sin(5.0 * a)) * 1.12
	for i in 40:
		var a := i * TAU / 40.0; var b := (i + 1) * TAU / 40.0; var p := Vector3(cos(a), 0, sin(a)) * float(rim.call(a)); var r := Vector3(cos(b), 0, sin(b)) * float(rim.call(b))
		for v in [Vector3.ZERO, p * 0.5, r * 0.5, p * 0.5, p, r, p * 0.5, r, r * 0.5]: st.add_vertex(c + v)
	var prev := []; var s: Array = q.stream
	for i in s.size():
		var p := Vector3(s[i][0], q.y, s[i][1]); var a := Vector2(s[maxi(i - 1, 0)][0], s[maxi(i - 1, 0)][1]); var b := Vector2(s[mini(i + 1, s.size() - 1)][0], s[mini(i + 1, s.size() - 1)][1]); var d := (b - a).normalized()
		var half := Vector3(-d.y, 0, d.x) * (float(s[i][3]) + 0.7); var cur := [p - half, p + half]
		if not prev.is_empty() and Vector2(p.x - c.x, p.z - c.z).length() > float(q.r) * 0.95:
			for v in [prev[0], prev[1], cur[1], prev[0], cur[1], cur[0]]: st.add_vertex(v)
		prev = cur
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = world.pool_mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 450.0; add_child(mi)

func _process(_dt: float) -> void:
	if main == null or main.player == null: return
	var p := Rooms.on_map(main.player.global_position)
	for t in all():
		var d := Vector2(p.x - t.x, p.z - t.z).length() - float(t.r)
		if live.has(t.id):
			if d > GONE: live[t.id].leave(); live.erase(t.id)
		elif d < SEEN: var l := TownLife.new(); add_child(l); live[t.id] = l; l.setup(self, t)
## The one talking to the Warden, knocked out of bed perhaps.
func answer(id: String) -> void: for t in live: if live[t].homes.has(id): live[t].answer(id)
func indoors(id: String) -> bool: return live.values().any(func(l): return l.homes.has(id) and l.asleep(id))
