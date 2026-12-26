class_name TownLife extends Node
## The people of one town while the Warden is near: those with a name keep their hours, strangers wander between the places
## where there is something to do or somebody to talk to, go home, and come out again.

var towns: Towns
var t: Dictionary
var c := Vector3.ZERO
var homes := {}                # who -> door, on the town's own plan
var people := {}               # who -> Villager
var _makes: Array = []         # still to be made: [who, recipe or name]
var _doors: Array = []
var _extra: Array = []         # the strangers who only come when the Warden is inside the walls
var _wait := 0.0
var _web := AStar2D.new()      # the streets, as points to walk along
var _next := {}                # who -> when a stranger moves on
var _spot := {}                # who -> the spot they hold
var _phase := {}
var _clock := -1.0
var _lines := 0
var _lamp: OmniLight3D
var _talk := 9.0
var _said := {}                # who -> how many lines a stranger has given

func setup(all: Towns, town: Dictionary) -> void:
	towns = all; t = town; c = Vector3(t.x, Game.world.height_at(t.x, t.z), t.z); _weave()
	var doors: Array = t.get("doors", []).duplicate(); var kinds: Dictionary = Towns.data().kinds
	for q in t.parts: if kinds.get(q[0], {}).has("door"): var d: Array = kinds[q[0]].door; doors.append(Vector2(q[1], q[2]) + Towns.turn(Vector2(d[0], d[1]), deg_to_rad(q[3])))
	for id in t.folk:
		var f: Dictionary = t.folk[id]; homes[id] = doors[int(f.house)] if f.has("house") else Vector2(f.tent[0], f.tent[1])
		_makes.append([id, null])
	var n := int(ceil(float(t.strangers) * Towns.SHARE[Game.quality]))
	for i in n:
		var who := "%s/%d" % [t.id, i]; homes[who] = doors[(i * 7 + 2) % doors.size()] if not doors.is_empty() else Vector2(t.spots[i % t.spots.size()][0], t.spots[i % t.spots.size()][1])
		_makes.append([who, Strangers.make(t.land, i * 3 + 11, t.trades[i % t.trades.size()])])
	_doors = doors
	_lines = hash(t.id) + int(Game.P.day) * 5
	if t.has("deck") and t.kind != "camp": var r := int(t.r) + 8; _grid = AStarGrid2D.new(); _grid.region = Rect2i(-r, -r, r * 2, r * 2); _grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; _grid.update()

var _goods: Array = []         # squares of the planks that only the finer things of the city block
## Inside a city's walls twice as many strangers are about, with more places to stand; outside they are gone again.
func crowd(on: bool, spots: Array) -> void:
	if on == not _extra.is_empty(): return
	var main := towns.main
	if on:
		var n := int(ceil(float(t.strangers) * Towns.SHARE[Game.quality])); t = t.duplicate(); t.spots = t.spots + spots
		for i in range(int(t.strangers), int(t.strangers) + n):
			var who := "%s/%d" % [t.id, i]; homes[who] = _doors[(i * 7 + 2) % _doors.size()]; _extra.append(who)
			_makes.append([who, Strangers.make(t.land, i * 3 + 11, t.trades[i % t.trades.size()])])
		if _grid:      # whoever finds a way over the planks goes round the goods too
			for q in main.city._solids:
				var at := Vector2(q[0].x - t.x, q[0].z - t.z); var r := float(q[1])
				for k in 25: var v := Vector2i(at.round()) + Vector2i(k % 5 - 2, k / 5 - 2); if _grid.is_in_boundsv(v) and at.distance_to(v) <= r and not _grid.is_point_solid(v): _grid.set_point_solid(v); _goods.append(v)
		return
	for v in _goods: _grid.set_point_solid(v, false)
	_goods.clear()
	for who in _extra:
		if people.has(who): Game.world.movers.erase(people[who].solid); people[who].queue_free(); people.erase(who)
		homes.erase(who); _spot.erase(who); _next.erase(who)
	_makes = _makes.filter(func(q): return not q[0] in _extra)
	main.npcs = main.npcs.filter(func(e): return not e.id in _extra)
	_extra = []; t = Towns.by_id(t.id)

func leave() -> void:
	for id in people:
		Game.world.movers.erase(people[id].solid); people[id].queue_free()
	towns.main.npcs = towns.main.npcs.filter(func(e): return e.get("town", "") != t.id)
	if _lamp: _lamp.queue_free()
	queue_free()

func ground(at: Vector2) -> Vector3: var p := Vector3(t.x + at.x, 0, t.z + at.y); p.y = Game.world.height_at(p.x, p.z); return p
func local(p: Vector3) -> Vector2: return Vector2(p.x - t.x, p.z - t.z)

## Points every few metres along the streets, joined where they meet.
func _weave() -> void:
	var n := 0
	for s in t.streets:
		var last := -1
		for i in s.p.size() - 1:
			var a := Vector2(s.p[i][0], s.p[i][1]); var b := Vector2(s.p[i + 1][0], s.p[i + 1][1]); var k := maxi(1, int(a.distance_to(b) / 5.0))
			for j in k + (1 if i == s.p.size() - 2 else 0): _web.add_point(n, a.lerp(b, float(j) / k)); (_web.connect_points(last, n) if last >= 0 else null); last = n; n += 1
	for q in t.squares:
		for i in 6: _web.add_point(n + i, Vector2(q[0], q[1]) + Vector2.from_angle(i * TAU / 6.0) * float(q[2]) * 0.72)
		for i in 6: _web.connect_points(n + i, n + (i + 1) % 6)
		n += 6
	for a in _web.get_point_ids(): for b in _web.get_point_ids():
		if a < b and _web.get_point_position(a).distance_to(_web.get_point_position(b)) < 4.6 and not _web.are_points_connected(a, b): _web.connect_points(a, b)
## A town over the water keeps a grid of a metre: nobody walks through a house or off the edge, and the streets come first.
var _grid: AStarGrid2D
var _done := 0                # cells of the grid looked at so far
var _paved := {}              # cells close by a street, noted once before the first of them
const SURVEY_USEC := 2000     # what a frame may spend on it
## Looks the grid over, cell by cell, until it is complete or `usec` microseconds have gone (0: all of it now).
func _survey(usec := 0) -> void:
	var W: World = Game.world; var n := _grid.region.size.x; var o := _grid.region.position; var all := n * _grid.region.size.y; var t0 := Time.get_ticks_usec()
	if _done == 0:
		for id in _web.get_point_ids():
			var w := _web.get_point_position(id)
			for y in range(floori(w.y - 3.2), ceili(w.y + 3.2) + 1):
				for x in range(floori(w.x - 3.2), ceili(w.x + 3.2) + 1):
					if Vector2(x, y).distance_squared_to(w) <= 3.2 * 3.2: _paved[Vector2i(x, y)] = true
	while _done < all:
		var q := Vector2i(o.x + _done % n, o.y + _done / n); var x := c.x + q.x; var z := c.z + q.y; var h := W.height_at(x, z)
		if h < 0.45 or W.in_stone(Vector3(x, h + 0.6, z), 0.3): _grid.set_point_solid(q)
		elif absf(W.height_at(x + 0.6, z) - h) > 0.7 or absf(W.height_at(x, z + 0.6) - h) > 0.7: _grid.set_point_weight_scale(q, 6.0)
		elif not _paved.has(q): _grid.set_point_weight_scale(q, 2.0)
		_done += 1
		if usec > 0 and _done % 16 == 0 and Time.get_ticks_usec() - t0 >= usec: return
	_paved.clear()
func _surveyed() -> bool: return _done >= _grid.region.size.x * _grid.region.size.y
func _free(v: Vector2) -> Vector2i:
	var q := Vector2i(v.round()); var best := q; var far := 99.0
	for i in 81: var p := q + Vector2i(i % 9 - 4, i / 9 - 4); if _grid.is_in_boundsv(p) and not _grid.is_point_solid(p) and v.distance_to(p) < far: far = v.distance_to(p); best = p
	return best
func _clear(a: Vector2, b: Vector2) -> bool:
	var k := int(a.distance_to(b) * 2.0) + 1
	for i in k + 1: if _grid.is_point_solid(Vector2i(a.lerp(b, float(i) / k).round())) or _grid.get_point_weight_scale(Vector2i(a.lerp(b, float(i) / k).round())) > 1.5: return false
	for i in k + 1: var q := a.lerp(b, float(i) / k); if Game.world.height_at(c.x + q.x, c.z + q.y) < 0.4: return false      # no short cut over the water beside a narrow walk
	return true
func path(from: Vector2, to: Vector2) -> Array:
	var out := []
	if _grid:
		if not _surveyed(): _survey()
		var way := _grid.get_id_path(_free(from), _free(to), true); var at := from; var i := 0
		while i < way.size():
			var j := i; while j + 1 < way.size() and j - i < 14 and _clear(at, Vector2(way[j + 1])): j += 1
			at = Vector2(way[j]); out.append(ground(at)); i = j + 1
		if at.distance_to(to) < 2.5 or out.is_empty(): out.append(ground(to))
		return out
	if from.distance_to(to) > 7.0 and _web.get_point_count() > 0:
		var a := _web.get_closest_point(from); var b := _web.get_closest_point(to); var way := _web.get_point_path(a, b)
		for i in way.size():
			if i == 0 and way.size() > 1 and from.distance_to(way[1]) < from.distance_to(way[0]) + 1.0: continue
			out.append(ground(way[i] + Vector2(randf_range(-0.8, 0.8), randf_range(-0.8, 0.8))))
	out.append(ground(to)); return out

static func night() -> bool: return Game.P.clock < 0.245 or Game.P.clock >= 0.835
func phase(id: String) -> String:
	var k: float = Game.P.clock; var f: Dictionary = t.folk[id]; var off := float(hash(id) % 7 - 3) * 0.004
	if k + off < 0.25 or k + off >= (0.93 if f.get("late", false) else 0.835): return "night"
	return "eve" if k + off >= 0.70 else "day"
func asleep(id: String) -> bool: return people.has(id) and people[id].indoors

func _make() -> void:
	var q: Array = _makes.pop_front(); var id: String = q[0]; var n := Villager.new(); n.look = id
	if q[1] != null: n.recipe = q[1]
	Game.world.add_child(n); people[id] = n; n.solid = [Villager.AWAY, 0.35]; Game.world.movers.append(n.solid)
	towns.main.npcs.append({"node": n, "id": id, "pos": n.global_position, "town": t.id, "stranger": q[1] != null})
	if q[1] == null: _place(id, phase(id), true)
	elif night() and hash(id) % 5 > 0: _hide(id, homes[id]); _next[id] = randf_range(5.0, 20.0)
	else: var i := _free_spot(id); if i >= 0: _stand(n, t.spots[i]); _next[id] = randf_range(12.0, 60.0)
	if q[1] != null and n.global_position == Vector3.ZERO: _hide(id, homes[id]); _next[id] = randf_range(2.0, 15.0)      # no place free yet

func _stand(n: Villager, s: Array) -> void: n.place(ground(Vector2(s[0], s[1])), deg_to_rad(s[2])); n.work = s[3] if s.size() > 3 else ""; n.indoors = false; n.visible = true
func _hide(id: String, at: Vector2) -> void: var n: Villager = people[id]; n.route = []; n.global_position = ground(at); n.indoors = true; n.visible = false; n.speaking = false; n.solid[0] = Villager.AWAY
func _place(id: String, ph: String, now: bool) -> void:
	_phase[id] = ph; var n: Villager = people[id]
	if ph == "night":
		if now: _hide(id, homes[id])
		else: n.route = path(local(n.global_position), homes[id])
		return
	var s: Array = t.folk[id][ph]
	if now: _stand(n, s); return
	if n.indoors: n.place(ground(homes[id]), 0.0); n.indoors = false; n.visible = true; Sfx.at("open", n.global_position, 0.8, -10.0, 28.0)
	n.route = path(local(n.global_position), Vector2(s[0], s[1])); n.home_yaw = deg_to_rad(s[2]); n.work = s[3] if s.size() > 3 else ""

func _free_spot(id: String) -> int:
	var free := []
	for i in t.spots.size(): if not _spot.values().has(i): free.append(i)
	if free.is_empty(): return -1
	var i: int = free.pick_random(); _spot[id] = i; return i

var _turn := 0
func _process(dt: float) -> void:
	var main := towns.main
	if main.player == null: return
	_wait -= dt
	if not _makes.is_empty() and _wait <= 0.0 and Folk.ready(_makes[0][1] if _makes[0][1] != null else _makes[0][0]): _wait = 0.1; _make()
	if _grid and not _surveyed(): _survey(SURVEY_USEC)
	var clock: float = Game.P.clock; var jump: bool = _clock >= 0.0 and absf(wrapf(clock - _clock, -0.5, 0.5)) > 0.01; _clock = clock
	# a quarter of them in each frame: who stands about for minutes is in no hurry
	var ids := people.keys(); _turn = (_turn + 1) % 4; if not jump: dt *= 4.0
	for k in range(0 if jump else _turn, ids.size(), 1 if jump else 4):
		var id: String = ids[k]; if main.talking_to == id or people[id].within: continue
		var n: Villager = people[id]
		if t.folk.has(id):
			var ph := phase(id)
			if jump: _place(id, ph, true)
			elif _phase.get(id, "") != ph: _place(id, ph, false)
			elif ph == "night" and not n.walking() and not n.indoors: _hide(id, homes[id]); Sfx.at("close", n.global_position, 0.8, -10.0, 28.0)
		else: _stroll(id, n, dt, jump)
		n.solid[0] = Villager.AWAY if n.indoors or n.walking() else n.global_position
	if not jump: dt *= 0.25
	if _turn == 0 or jump: for e in main.npcs: if people.has(e.id): e.pos = ground(homes[e.id]) if people[e.id].indoors else people[e.id].global_position
	if _lamp and main.talking_to == "":
		_lamp.queue_free(); _lamp = null
		for id in t.folk: if people.has(id) and phase(id) == "night": _hide(id, homes[id])
	_chat(dt)

func _stroll(id: String, n: Villager, dt: float, jump: bool) -> void:
	var up: bool = not night() or hash(id) % 5 == 0
	if jump:
		if not up: _spot.erase(id); _hide(id, homes[id])
		elif n.indoors: var i := _free_spot(id); if i >= 0: _stand(n, t.spots[i])
	if n.walking(): return
	if _spot.get(id, 0) == -2 and not n.indoors: _spot.erase(id); _hide(id, homes[id]); Sfx.at("close", n.global_position, 0.9, -14.0, 22.0); _next[id] = randf_range(15.0, 50.0); return
	if n.speaking: return
	_next[id] = float(_next.get(id, 20.0)) - dt
	if _next[id] > 0.0: return
	_next[id] = randf_range(22.0, 70.0)
	if not up or (not n.indoors and randf() < 0.3 and local(n.global_position).distance_to(homes[id]) < 45.0):
		if n.indoors: return
		_spot[id] = -2; n.work = ""; n.route = path(local(n.global_position), homes[id]); return
	_spot.erase(id); var i := _free_spot(id)
	if i < 0: return
	var s: Array = t.spots[i]
	if n.indoors: n.place(ground(homes[id]), 0.0); n.indoors = false; n.visible = true
	n.route = path(local(n.global_position), Vector2(s[0], s[1])); n.home_yaw = deg_to_rad(s[2]); n.work = s[3]

## A knock at night: they come to the door with a lamp.
func answer(id: String) -> void:
	if not asleep(id): return
	var n: Villager = people[id]; var p := towns.main.player.global_position; var at := ground(homes[id]); var d := p - at; d.y = 0.0
	n.indoors = false; n.visible = true; n.place(at, atan2(-d.x, -d.z)); Sfx.at("open", at, 0.8, -10.0, 28.0)
	if Game.world.headless or _lamp: return
	_lamp = OmniLight3D.new(); _lamp.light_color = Color("#ffc070"); _lamp.light_energy = 1.6; _lamp.omni_range = 5.0; Game.world.add_child(_lamp); _lamp.global_position = at + Vector3(0, 2.2, 0)

## A stranger's word in passing: the next of the town's lines, never the same twice in a row from one of them.
func word(id: String) -> String:
	var lines: Array = Towns.words().strangers.get(t.id, [])
	if lines.is_empty(): return "Morning."
	_said[id] = int(_said.get(id, 0)) + 1
	var i := (_lines + hash(id) % 97 * 3 + int(_said[id]) * 11) % lines.size(); var l: Dictionary = lines[i]
	if people.has(id): people[id].motion.face.mood = {"grumpy": "angry", "friendly": "happy", "worried": "worried", "bored": "tired", "proud": "happy", "chatty": "happy"}.get(l.mood, "calm")
	return l.line

## Two who stand together have something to say to each other.
func _chat(dt: float) -> void:
	_talk -= dt; var B := VillageTalk.one
	if _talk > 0.0 or B == null or B.busy(): return
	_talk = 5.0; var p := towns.main.player.global_position; var near := []
	for id in people:
		var n: Villager = people[id]
		if not n.indoors and not n.within and not n.walking() and n.work != "hammer" and n.global_position.distance_to(p) < 20.0 and homes.has(id) and not t.folk.has(id): near.append(n)
	for a in near: for b in near:
		if a == b or a.global_position.distance_to(b.global_position) > 3.6: continue
		var L: Array = Towns.words().chatter.get(t.id, [])
		if L.is_empty(): return
		var talk: Array = L[_lines % L.size()]; _lines += 1; var at := 0.0
		for q in talk: at += B.say(a if q[0] == "A" else b, q[1], at)
		_talk = 22.0 + at; return
