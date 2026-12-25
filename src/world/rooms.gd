class_name Rooms extends Node3D
## The insides of houses. Each room lies on a floor of its own, further east than the caves (which hand every question about
## floor, walls and light on to here), so whoever is in it walks, talks and saves as anywhere. data/rooms.json, written by
## tools/world/rooms.py, says what stands in it and whose door it lies behind. There is no ceiling: the lens looks in from
## outside and above, and the walls before it fold away (shaders/room.gdshader). The town outside stays as it is meanwhile.

const EAST := 3000.0
const FLOOR := 40.0
const STEP := 60.0
const LINE := 16
const SIZE := {"s": Vector2(3.0, 2.5), "m": Vector2(4.25, 3.5), "l": Vector2(7.0, 5.0)}      # half of what is inside
const DOOR := 0.65
const WIDE := 0.85             # a companion broader than this waits before the door
const HIGH := 1.3              # what is taller and stands against a wall goes with that wall when it folds away
const LOOK := {"quay": ["#e2ccaa", "#4c3e34", "#ffe8c4"], "wood": ["#e4ccaa", "#4c3a2c", "#ffe4c0"], "salt": ["#e4d0b0", "#584430", "#ffe8c4"], "forge": ["#d8a080", "#4a2c24", "#ffc090"]}
const LAMPS := {"in_hearth": [Vector3(0, 0.55, -0.55), "#ff9a4a", 1.1, 5.5], "in_stove": [Vector3(0, 0.6, -0.9), "#ff9a4a", 0.55, 3.2], "in_lamp": [Vector3(0, 1.75, 0), "#ffcf86", 0.55, 4.2], "in_workbench": [Vector3(-0.35, 1.35, 0.1), "#ffd08a", 0.34, 2.6], "in_table": [Vector3(-0.26, 1.1, -0.12), "#ffc070", 0.4, 2.2], "in_table_long": [Vector3(-0.45, 1.15, 0), "#ffc070", 0.4, 2.4], "in_desk": [Vector3(0.6, 1.15, 0.1), "#ffc070", 0.4, 2.2]}
const WORDS := {"sleep": "Rest", "cook": "Cook", "craft": "Craft", "read": "Read", "records": "Look into the records", "open": "Open", "trade": "Trade"}

static var here := {}          # the room the Warden is in
static var _d := {}
static var _circles := {}      # room id -> [centre, radius] of what stands there
static var _doors := {}        # room id -> [spot before the door, which way one comes out]
static var _bodies: Array = [] # where people stand in there now
static func data() -> Dictionary:
	if _d.is_empty():
		_d = JSON.parse_string(FileAccess.get_file_as_string("res://data/rooms.json"))
		for i in _d.rooms.size(): _d.rooms[i]["n"] = i
	return _d
static func all() -> Array: return data().rooms
static func by_id(id: String) -> Dictionary:
	for r in all(): if r.id == id: return r
	return {}
static func at(x: float, z: float) -> Dictionary:
	if x < EAST: return {}
	var i := roundi((x - EAST) / STEP) - 1; var j := roundi(z / STEP) + 4; var n := j * LINE + i
	return all()[n] if i >= 0 and i < LINE and j >= 0 and n < all().size() else {}
static func origin(r: Dictionary) -> Vector3: var n := int(r.n); return Vector3(EAST + STEP * (n % LINE + 1), FLOOR, STEP * (n / LINE - 4))
static func half(r: Dictionary) -> Vector2: return SIZE[r.size]
static func circles(r: Dictionary) -> Array:
	if not _circles.has(r.id):
		var out := []
		for t in r.things: for s in data().kinds[t[0]].get("solids", []): out.append([Vector2(t[1], t[2]) + Towns.turn(Vector2(s[0], s[1]), deg_to_rad(t[3])), float(s[2])])
		_circles[r.id] = out
	return _circles[r.id]
## How far the nearest wall or thing is; less than nothing inside it. The way out is a short passage in the front wall.
static func gap(x: float, z: float) -> float:
	var r := at(x, z); if r.is_empty(): return -8.0
	var o := origin(r); var h := half(r); var l := Vector2(x - o.x, z - o.z)
	var d := maxf(minf(h.x - absf(l.x), h.y - absf(l.y)), minf(DOOR + 0.35 - absf(l.x), minf(l.y + h.y + 1.8, 1.0 - h.y - l.y)))
	for c in circles(r): d = minf(d, l.distance_to(c[0]) - float(c[1]))
	return d
## Keeps a circle clear of walls, furniture and people.
static func hold(p: Vector3, rad: float) -> Vector3:
	var r := at(p.x, p.z); if r.is_empty(): return p
	var o := origin(r); var h := half(r); var l := Vector2(p.x - o.x, p.z - o.z)
	for k in 3:
		for c in circles(r): l = _off(l, c[0], float(c[1]) + rad)
		if r.id == here.get("id", ""): for b in _bodies: if b.distance_to(l) > 0.05: l = _off(l, b, 0.3 + rad)
		if absf(l.x) < DOOR and l.y < -h.y + rad: l.y = maxf(l.y, -h.y - 1.6); l.x = clampf(l.x, rad - DOOR - 0.35, DOOR + 0.35 - rad) if rad < DOOR + 0.35 else 0.0
		else: l = l.clamp(Vector2(rad, rad) - h, h - Vector2(rad, rad))
	return Vector3(o.x + l.x, p.y, o.z + l.y)
static func _off(l: Vector2, c: Vector2, r: float) -> Vector2:
	var v := l - c; var d := v.length(); return l if d >= r else c + (v / d if d > 0.001 else Vector2(0, -1)) * r
static func inside(p: Vector3) -> bool: return p.x > EAST

## Where the door of a room is in its town, and which way one comes out of it. Doors are counted as the homes of people are.
static func door_of(r: Dictionary) -> Array:
	if _doors.has(r.id): return _doors[r.id]
	if r.town == "hearthwall": var d := VillageLife.house_dir(int(r.door)); var c: Vector3 = Game.world.site_pos("hearthwall") + Vector3(d.x, 0, d.y) * 22.3; c.y = Game.world.height_at(c.x, c.z); _doors[r.id] = [c, atan2(d.x, d.y)]; return _doors[r.id]
	var t := Towns.by_id(r.town); var kinds: Dictionary = Towns.data().kinds; var n := 0; var out := [Vector3(t.x, 0, t.z), 0.0]
	for q in t.parts:
		var k: Dictionary = kinds.get(q[0], {})
		if not k.has("door"): continue
		if n == int(r.door): var v := Vector2(q[1], q[2]) + Towns.turn(Vector2(k.door[0], k.door[1]), deg_to_rad(q[3])); out = [Vector3(t.x + v.x, 0, t.z + v.y), deg_to_rad(q[3])]; break
		n += 1
	out[0].y = Game.world.height_at(out[0].x, out[0].z); _doors[r.id] = out; return out
## The town of a room; the village is not on their list.
static func town_of(r: Dictionary) -> Dictionary:
	if r.town != "hearthwall": return Towns.by_id(r.town)
	var c: Vector3 = Game.world.site_pos("hearthwall"); return {"id": "hearthwall", "land": "verdant_vale", "x": c.x, "z": c.z, "folk": {}, "trades": ["", "cook", "forager", "walker", "", "smith", "guard"]}
## Where somebody in a room is on the map of the island: at its door.
static func on_map(p: Vector3) -> Vector3:
	var r := at(p.x, p.z); return p if r.is_empty() else door_of(r)[0]
## A journey saved in a room goes on in it, wherever its floor lies by now, or before its door.
static func settle(P: Dictionary) -> void:
	if float(P.pos[0]) < EAST: return
	var r := by_id(str(P.get("room", ""))); var p := Vector3(0, 0, 372)
	if not r.is_empty(): p = origin(r) + Vector3(0, 0, 1.0 - half(r).y)
	P.pos = [p.x, p.y, p.z]

var main: Main
var world: World
var view: Node3D
var _shell: ShaderMaterial
var _hung: Array = []          # [node, the wall it goes with]
var _fires: Array = []         # lights that flicker
var _folk: Array = []          # people of the town who are at home: [villager, id]
var _guests: Array = []        # and those who are only here
var _look := 0.0
var _busy := 0.0
var _t := 0.0

func build(m: Main) -> void: main = m; world = Game.world; here = {}; _doors = {}

# ---- in and out ----
func enter(r: Dictionary) -> void:
	_busy = 1.6; Sfx.play("open", 0.9, -8.0); _pass(origin(r) + Vector3(0, 0, 1.0 - half(r).y), PI, -0.78)
func leave() -> void:
	if here.is_empty(): return
	var d := door_of(here); var out := Towns.dir_of(d[1]); _busy = 1.6; Sfx.play("close", 0.9, -8.0); _pass(d[0] + Vector3(out.x, 0, out.y) * 0.5, d[1], -0.15)
func _pass(to: Vector3, yaw: float, pitch: float) -> void:
	var p := main.player; if p.riding: p.dismount()
	main.city.cross(func():
		p.global_position = to; p.vel = Vector3.ZERO; p.yaw = yaw; p.cam_yaw = yaw; p.cam_pitch = pitch; p.set_lock(null); world.update_focus(to); _follow(); main.summon(); fit(); Game.save())
## A big companion does not come through a house door.
func fit() -> void:
	var c := main.player.companion
	if here.is_empty() or c == null or not is_instance_valid(c): return
	if c.model.radius() > WIDE: main.player.companion = null; c.queue_free(); return
	c.global_position = hold(main.player.global_position + Vector3(0.9, 0, 0.5), maxf(0.3, c.model.radius() * 0.7))

func _process(dt: float) -> void:
	if main == null or main.player == null: return
	_busy -= dt; _t += dt; _follow()
	if here.is_empty(): return
	var o := origin(here); var h := half(here); var p := main.player.global_position
	if _busy <= 0.0 and not main.player.busy and p.z - o.z < -h.y - 0.5: leave(); return
	_look -= dt; if _look <= 0.0: _look = 1.0; _homes(here)
	_bodies.clear()
	for q in _folk + _guests: if is_instance_valid(q[0]): var v: Vector3 = q[0].global_position; _bodies.append(Vector2(v.x - o.x, v.z - o.z))
	for e in main.npcs: if e.has("room"): e.pos = e.node.global_position
	if world.headless: return
	var cam := get_viewport().get_camera_3d(); if cam == null: return
	var eye := cam.global_position - o; var shut := [eye.z < -h.y, eye.z > h.y, eye.x < -h.x, eye.x > h.x]
	for q in _hung: q[0].visible = not shut[q[1]]
	for f in _fires: f[0].light_energy = float(f[1]) * (0.92 + 0.08 * sin(_t * 9.0 + f[2]) * sin(_t * 5.3))

func _follow() -> void:
	var p := main.player.global_position; var r := at(p.x, p.z)
	if r.get("id", "") == here.get("id", ""): return
	_empty(); here = r; Game.indoors = not r.is_empty() or Caves.inside(p); main.caves._indoors(Game.indoors); Game.P["room"] = r.get("id", ""); if world.env: world.env.fog_enabled = r.is_empty()      # with fog on, the sky is drawn whatever the background says
	if r.is_empty(): return
	view = Node3D.new(); add_child(view); view.global_position = origin(r); _people(r)
	if world.headless: return
	var o := origin(r); var h := half(r); var shell := MeshInstance3D.new(); shell.mesh = world.prop_mesh("room_%s_%s" % [r.style, r.size]); shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if _shell == null: _shell = world.prop_mat("solid").duplicate(); _shell.shader = load("res://shaders/room.gdshader")
	_shell.set_shader_parameter("room_half", h); shell.material_override = _shell; view.add_child(shell)
	for t in r.things:
		var yaw := deg_to_rad(t[3]); var k: Dictionary = data().kinds[t[0]]; var n := world.place_static(t[0], o + Vector3(t[1], t[4] if t.size() > 4 else 0.0, t[2]), yaw, 1.0, null); n.reparent(view)
		if k.has("wall") or k.has("back") and float(k.high) > HIGH: _hung.append([n, {0: 1, -90: 2, 90: 3, 180: 0}.get(roundi(t[3]), 1)])
		if LAMPS.has(t[0]) and _fires.size() < 6:
			var q: Array = LAMPS[t[0]]; var l := OmniLight3D.new(); l.light_color = Color(q[1]); l.light_energy = q[2]; l.omni_range = q[3]; l.light_specular = 0.0; l.omni_attenuation = 1.0; view.add_child(l); l.position = Vector3(t[1], 0, t[2]) + Basis(Vector3.UP, yaw) * (q[0] as Vector3); _fires.append([l, q[2], _fires.size() * 1.7])
func _empty() -> void:
	for q in _folk:
		if not is_instance_valid(q[0]): continue
		if VillageLife.HOMES.has(q[1]): _home_again(q[0], q[1]); continue
		q[0].within = false; var l: TownLife = main.towns.live.get(q[2]); if l: l._hide(q[1], l.homes[q[1]])
	for q in _guests: if is_instance_valid(q[0]): q[0].queue_free()
	main.npcs = main.npcs.filter(func(e): return not e.has("room")); _folk = []; _guests = []; _bodies = []; _hung = []; _fires = []
	if view: view.queue_free(); view = null

## Who lives here and is at home stands in the room; a few others are about while it is day, or late in an inn. Looked at
## every second: people come home while the Warden sits there, and go out to their work in the morning.
var _spots: Array = []         # places nobody has taken yet
func _people(r: Dictionary) -> void:
	_spots = r.get("guests", []).duplicate(); _homes(r); var night := TownLife.night(); var town := town_of(r); var o := origin(r)
	for i in r.get("guests", []).size():
		var s: Array = r.guests[i]; if night and (i % 2 == 1 or not r.get("late", false)) or not s in _spots: continue
		_spots.erase(s); var n := Villager.new(); n.look = "%s/%d" % [r.id, i]; n.recipe = Strangers.make(town.land, int(r.n) * 7 + i * 3 + 101, s[4] if s.size() > 4 else town.trades[i % town.trades.size()]); world.add_child(n)
		n.place(o + Vector3(s[0], 0, s[1]), deg_to_rad(s[2])); n.work = s[3] if s.size() > 3 else ""; n.solid = [Villager.AWAY, 0.3]; _guests.append([n, n.look, r.town]); main.npcs.append({"node": n, "id": n.look, "pos": n.global_position, "town": r.town, "stranger": true, "room": true})
func _homes(r: Dictionary) -> void:
	if r.town == "hearthwall": _villagers(r)
	var l: TownLife = main.towns.live.get(r.town); if l == null: return
	for q in _folk.duplicate():
		if VillageLife.HOMES.has(q[1]): continue
		if main.talking_to == q[1] or not is_instance_valid(q[0]) or not l.t.folk.has(q[1]) or l.phase(q[1]) == "night": continue
		_folk.erase(q); q[0].within = false; l._hide(q[1], l.homes[q[1]])
	var town := town_of(r); var door: Vector3 = door_of(r)[0]; var o := origin(r)
	for id in l.people:
		var n: Villager = l.people[id]; var home: Vector2 = l.homes[id]
		if not n.indoors or n.within or Vector2(home.x + town.x - door.x, home.y + town.z - door.z).length() > 0.3 or l.t.folk.has(id) and l.phase(id) != "night": continue
		var s: Array = r.get("folk", {}).get(id, [])
		if s.is_empty():
			if _spots.is_empty(): continue
			s = _spots.pop_back()
		n.within = true; n.indoors = false; n.visible = true; n.place(o + Vector3(s[0], 0, s[1]), deg_to_rad(s[2])); n.work = s[3] if s.size() > 3 else ""; _folk.append([n, id, r.town])

## The four of the village have a life of their own to come home from.
func _villagers(r: Dictionary) -> void:
	var o := origin(r)
	for id: String in VillageLife.HOMES:
		if int(VillageLife.HOMES[id]) != int(r.door) or not r.folk.has(id): continue
		var n: Villager = main.life.people[id]; var night := VillageLife.phase(id, Game.P.clock) == "night"
		if n.within and not night and main.talking_to != id: _folk = _folk.filter(func(q): return q[1] != id); _home_again(n, id)
		elif n.indoors and not n.within and night: var s: Array = r.folk[id]; n.within = true; n.indoors = false; n.visible = true; n.place(o + Vector3(s[0], 0, s[1]), deg_to_rad(s[2])); n.work = s[3]; _folk.append([n, id, r.town])
func _home_again(n: Villager, id: String) -> void: n.within = false; n.place(main.life.ground(VillageLife.door(id)), 0.0); n.indoors = true; n.visible = false; n.speaking = false

# ---- what one can do there ----
func near(p: Vector3) -> Dictionary:
	if here.is_empty():
		if p.x > Caves.EAST: return {}
		for r in all():
			var d: Vector3 = door_of(r)[0]
			if absf(d.x - p.x) < 1.9 and absf(d.z - p.z) < 1.9 and absf(d.y - p.y) < 2.0: var back := Towns.dir_of(door_of(r)[1]) * 0.7; return {"k": "room", "v": {"do": "enter", "room": r}, "hint": "Go in", "at": Vector3(d.x - back.x, p.y, d.z - back.y)}
		return {}
	var o := origin(here); var best := {}; var far := 1.35
	for t in here.things:
		var k: Dictionary = data().kinds[t[0]]; var u: String = k.get("use", "")
		if not (WORDS.has(u) and _can(u, t)): u = "read"      # whatever has something written about it can be looked at
		if not _can(u, t): continue
		var a := deg_to_rad(t[3]); var foot: Array = k.foot; var l := Towns.turn(Vector2(p.x - o.x - t[1], p.z - o.z - t[2]), -a); var d := Vector2(maxf(maxf(foot[0] - l.x, l.x - foot[2]), 0.0), maxf(maxf(foot[1] - l.y, l.y - foot[3]), 0.0)).length()
		if d < far: far = d; best = {"k": "room", "v": {"do": u, "thing": t}, "hint": WORDS[u] if u != "read" or k.get("use", "") == "read" else "Look", "at": Vector3(o.x + t[1], p.y, o.z + t[2])}
	return best
func _can(u: String, t: Array) -> bool:
	match u:
		"sleep": return here.get("inn", false)
		"read": return here.get("texts", {}).has(t[0])
		"open": return here.has("find") and not here.id in Game.P.get("rooms_found", [])
		"trade": return here.has("keeper") and _folk.any(func(q): return q[1] == here.keeper)
	return true
func use(v: Dictionary) -> void:
	match v.do:
		"enter": enter(v.room)
		"sleep": main._rest({"id": "inn", "town": here.town})
		"cook", "craft": main.menu.open("Craft")
		"records": main.menu.open("Beasts")
		"trade": Trade.who = here.keeper; main.menu.open("Trade")
		"read":
			var L: Array = here.texts[v.thing[0]]; main.player.busy = true; main.hud.visible = false; main.dialog.say(L[0], L[1 + randi() % (L.size() - 1)], [["Put it back"]])
		"open":
			Game.P["rooms_found"] = Game.P.get("rooms_found", []) + [here.id]; main.player.gesture("pick"); Sfx.play("quest"); var said := []
			if here.get("texts", {}).has(v.thing[0]): use({"do": "read", "thing": v.thing})
			for i: String in here.find: Game.give(i, int(here.find[i]), true); said.append("%d %s" % [int(here.find[i]), DB.item_name(i)])
			Game.toast.emit(", ".join(said), Color("#ffe0a0")); Game.save()
## A stove is as good as a campfire, a bench as good as one's own.
func stations() -> Array:
	if here.is_empty(): return []
	var p := main.player.global_position; var o := origin(here); var out := []
	for t in here.things: var s: String = {"in_stove": "campfire", "in_hearth": "campfire", "in_workbench": "workbench"}.get(t[0], ""); if s != "" and Vector2(p.x - o.x - t[1], p.z - o.z - t[2]).length() < 3.0: out.append(s)
	return out
## Where to head for `to` from in here: the thing itself, or the way out.
func via(to: Vector3) -> Vector3: return to if here.is_empty() or at(to.x, to.z).get("id", "?") == here.get("id", "") else origin(here) - Vector3(0, 0, half(here).y + 0.4)

## The light of a lived-in room, called when the World has done its own sky.
func air(_dt: float) -> void:
	if here.is_empty(): return
	var day := smoothstep(-0.16, 0.10, sin((float(Game.P.clock) - 0.25) * TAU)); var L: Array = LOOK[here.style]; var a := Color(L[0]).lerp(Color(L[0]) * Color("#b89a80"), 1.0 - day); var g := Color(L[1]); var f := lerpf(0.31, 0.38, day)
	RenderingServer.global_shader_parameter_set("sky_fill", Vector3(a.r, a.g, a.b) * f); RenderingServer.global_shader_parameter_set("ground_fill", Vector3(g.r, g.g, g.b)); RenderingServer.global_shader_parameter_set("moonlit", 0.0); RenderingServer.global_shader_parameter_set("glow_far", 1.0)
	var dark := Color("#17131a"); world.env.background_color = dark; world.env.ambient_light_color = a; world.env.ambient_light_energy = 0.04
	world.sun.rotation = Vector3(deg_to_rad(-62), deg_to_rad(28), 0); world.sun.light_color = Color(L[2]).lerp(Color("#ffc68a"), 1.0 - day); world.sun.light_energy = lerpf(0.30, 0.42, day); world.sun.shadow_opacity = 0.7
	if _shell: _shell.set_shader_parameter("night", 1.0 - day)
