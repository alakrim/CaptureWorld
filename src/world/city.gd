class_name City extends Node3D
## The big city the Warden is in (docs/CITIES.md). A city is where it always was; inside its `ring` the land far out is
## let go, and the finer things of data/cities/<id>.json come in. Rooms share `cross`, the short dip through a door.

const HIGH := 14.0          # in: within the ring and no higher than this over the ground
const AWAY := 16.0          # out: higher than this ...
const BEYOND := 3.0         # ... or this far past the ring
const READY := 60.0         # the inside is made ready from this far out, a kind of thing a frame
const KEPT := 40.0          # outside the ring the land keeps its shape and its things this far
const BLOCK := 36.0         # the inside stands in blocks, so that what is behind or far off costs nothing
const SEEN_SMALL := 60.0    # beyond this a basket or a pot is a speck
const TALL := ["lamp_line", "quay_awning", "stall", "stall_b", "salt_stall", "quay_lamp", "salt_lamp", "lantern_post", "laundry"]      # seen from further

static var here := {}       # the town the Warden is in, or empty

var main: Main
var world: World
var _wanted := {}           # where the Warden is; `here` follows behind the dip
var _last := Vector3.INF
var _t := 0.0
var _made := ""             # the city whose inside is built or building
var _inside: Node3D
var _todo: Array = []       # blocks still to stand up, "" for the lamps at the end
var _many := {}            # "kind#block" -> transforms
var _by := {}              # kind -> transforms, for the lamps
var _solids: Array = []

static var _rings := {}     # town -> [its ring, the box about it]
static func ring(t: Dictionary) -> PackedVector2Array: return _ring(t)[0]
static func _ring(t: Dictionary) -> Array:
	if not _rings.has(t.id):
		var out := PackedVector2Array(); for q in t.ring: out.append(Vector2(t.x + q[0], t.z + q[1]))
		var box := Rect2(out[0], Vector2.ZERO); for q in out: box = box.expand(q)
		_rings[t.id] = [out, box]
	return _rings[t.id]
## Is the spot inside the ring of this city, or no more than `more` metres outside it?
static func within(t: Dictionary, p: Vector3, more := 0.0) -> bool:
	if not t.has("ring"): return false
	var at := Vector2(p.x, p.z); var its := _ring(t); if not (its[1] as Rect2).grow(more + 0.1).has_point(at): return false
	var R: PackedVector2Array = its[0]
	if Geometry2D.is_point_in_polygon(at, R): return true
	if more <= 0.0: return false
	for i in R.size(): if Geometry2D.get_closest_point_to_segment(at, R[i], R[(i + 1) % R.size()]).distance_to(at) <= more: return true
	return false
## A spot of the city the Warden is in: nothing wild is born about somebody who stands there.
static func holds(p: Vector3) -> bool: return not here.is_empty() and within(here, p, BEYOND)
static var _read := ["", {}]      # the last one read: [id, what it holds]
static func data(id: String) -> Dictionary:
	if _read[0] != id: var f := "res://data/cities/%s.json" % id; _read = [id, JSON.parse_string(FileAccess.get_file_as_string(f)) if FileAccess.file_exists(f) else {"parts": [], "spots": []}]
	return _read[1]

func build(m: Main) -> void:
	main = m; world = Game.world; here = {}

## The short dip of the picture while something behind it changes: walls of a city now, doors of rooms later.
func cross(then: Callable) -> void: main.dip(then, 0.04, 0.16, 0.24, false)

func _process(dt: float) -> void:
	if main == null or main.player == null: return
	var p := Rooms.on_map(main.player.global_position)
	var jumped := p.distance_squared_to(_last) > 400.0; _last = p      # a signpost, a friend, a journey taken up again
	var high := p.y - world.height_at(p.x, p.z); var next := _wanted
	if not next.is_empty() and (high > AWAY or not within(next, p, BEYOND)): next = {}
	if next.is_empty() and high < HIGH:
		for t in Towns.all(): if within(t, p): next = t; break
	if next.get("id", "") != _wanted.get("id", ""):
		_wanted = next
		if jumped or world.headless: _arrive()
		else: cross(_arrive)
	_ready_ahead(p)
	_t -= dt
	if _t <= 0.0:
		_t = 0.5
		if not here.is_empty(): _let_go(true)      # what has come since

## The change itself, out of sight: the one city is let go and the other taken in.
func _arrive() -> void:
	if here.get("id", "") == _wanted.get("id", ""): return
	if not here.is_empty():
		_let_go(false); _stand(false); here = {}
		if Net.is_authority(): for i in 6: if world.eco.beasts.size() < world.eco.MAX[Game.quality]: world.eco.try_spawn(main.player.global_position)
	here = _wanted
	if here.is_empty(): return
	_begin(here); while not _todo.is_empty(): _step()
	_stand(true); _let_go(true)

# ---- the finer inside ----
func _ready_ahead(p: Vector3) -> void:
	for t in Towns.all():
		if t.has("ring") and t.id != _made and within(t, p, READY): _begin(t); return
	if _made != "" and here.get("id", "") != _made and not within(Towns.by_id(_made), p, READY + 40.0): _drop()
	elif not _todo.is_empty(): _step()

func _drop() -> void:
	_stand(false); _todo.clear(); _many.clear(); _by.clear(); _solids.clear(); _made = ""
	if _inside: _inside.queue_free(); _inside = null

func _begin(t: Dictionary) -> void:
	if _made == t.id: return
	_drop(); _made = t.id; _inside = Node3D.new(); _inside.visible = false; add_child(_inside)
	var kinds: Dictionary = Towns.data().kinds
	for q in data(t.id).parts:
		var p := Vector3(t.x + q[1], 0, t.z + q[2]); p.y = world.height_at(p.x, p.z); var sc := float(q[4]) if q.size() > 4 else 1.0
		var f := Transform3D(Basis(Vector3.UP, deg_to_rad(q[3])).scaled(Vector3.ONE * sc), p)
		var key := "%s#%d" % [q[0], floori(float(q[1]) / BLOCK) * 100 + floori(float(q[2]) / BLOCK)]
		if not _many.has(key): _many[key] = []
		if not _by.has(q[0]): _by[q[0]] = []
		_many[key].append(f); _by[q[0]].append(f); Towns.solids_of(q[0], f, sc, kinds.get(q[0], {}), _solids)
	for n in _many: _todo.append(n)
	if not _todo.is_empty(): _todo.append("")

func _step() -> void:
	var key: String = _todo.pop_front()
	if world.headless: return
	if key == "": world.place_halos(_by, _inside); return
	var n := key.get_slice("#", 0); var mi := world.place_many(n, _many[key], not n in ["flowerpatch", "flowerpot", "bench", "grasstuft", "fern", "basket", "lamp_line"])
	mi.reparent(_inside); mi.visibility_range_end = SEEN_SMALL + (60.0 if n in TALL else 0.0)

var _standing := false
func _stand(on: bool) -> void:
	if on == _standing: return
	_standing = on
	if _inside: _inside.visible = on
	if on: world.solids.append_array(_solids)
	else: for s in _solids: world.solids.erase(s)
	world.solids_moved()

# ---- what is let go ----
## The one list of what a city lets go of, and `false` puts every bit of it back. Safe to say again and again.
func _let_go(on: bool) -> void:
	var t := here; var out := on and not t.is_empty()
	# grass, but for a city with lawns (a cave has its own say about it)
	var bare: bool = out and not t.get("woods", false) or Game.indoors
	if world.meadow: world.meadow.visible = not bare; world.meadow.process_mode = Node.PROCESS_MODE_DISABLED if bare else Node.PROCESS_MODE_INHERIT
	# wild beasts: alone they are put away and new ones are born outside later; in company they are only not drawn here
	for b in world.eco.beasts:
		if not is_instance_valid(b) or b.kind != Beast.WILD or b.echo or b.trial or b.bonding: continue
		if not out: b.visible = true
		elif Net.online: b.visible = false
		else: b.queue_free()
	# the land far out, and its trees and rocks
	var box := Rect2()
	if out:
		var R := ring(t); box = Rect2(R[0], Vector2.ZERO)
		for q in R: box = box.expand(q)
		box = box.grow(KEPT)
	world.hold(box, t.get("woods", false))
	# the other towns' houses and clutter
	for id in main.towns.nodes: for n in main.towns.nodes[id]: if is_instance_valid(n): n.visible = not out or id == t.id
	# finds out there
	if main.finds: for id in main.finds.live: var n: Node3D = main.finds.live[id].node; n.visible = not out or box.has_point(Vector2(n.global_position.x, n.global_position.z))
	if t.is_empty(): return
	# this city's own houses keep their fine shapes longer
	if not world.headless:
		for n in main.towns.nodes.get(t.id, []): if n is MeshInstance3D and is_instance_valid(n) and n.lod_bias != 1.0: n.lod_bias = World.lod_from(get_viewport(), 45.0 if on else 27.0, 0.075)
	# and twice as many strangers are about
	var life: TownLife = main.towns.live.get(t.id)
	if life: life.crowd(on, data(t.id).spots)
