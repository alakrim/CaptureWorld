class_name VillageLife extends Node
## The day of Hearthwall, read from the clock: out in the morning, work, the fire at midday and at
## dusk, indoors at night. Osk walks in with his cart and out again; a few tame beasts potter about.

const NAMES := ["npc_elder", "npc_smith", "npc_scout", "npc_healer"]
const HOMES := {"npc_elder": 5, "npc_smith": 2, "npc_scout": 1, "npc_healer": 0}      # which house
const FIRE := {"npc_elder": Vector2(2.6, 1.6), "npc_smith": Vector2(-2.3, 1.7), "npc_scout": Vector2(0.3, -2.9), "npc_healer": Vector2(2.5, -1.4)}
const HENS := Vector2(6.2, 10.6)
const ANVIL := Vector2(-7.76, 4.66)      # the anvil that stands before the forge

var main: Main
var c := Vector3.ZERO
var people := {}               # id -> Villager
var gates: Array = []
var bubbles: VillageTalk
var _carter := {}              # {node, cart, solid, leaving}
var _beasts: Array = []        # {m, at, goal, wait, kind}
var _phase := {}               # id -> phase they were last sent to
var _clock := -1.0
var _spark := 0.0
var _lamp: OmniLight3D
var _frame := 0

func setup(m: Main, centre: Vector3, gate_angles: Array) -> void:
	main = m; c = centre; gates = gate_angles
	var W: World = Game.world
	for id in NAMES:
		var n := Villager.new(); n.look = id; W.add_child(n); people[id] = n
		n.solid = [Vector3.ZERO, 0.35]; W.movers.append(n.solid)
		main.npcs.append({"node": n, "id": id, "pos": Vector3.ZERO})
	if not W.headless:
		for d in [["piffinch", HENS + Vector2(0.6, 0.3), "hen"], ["piffinch", HENS + Vector2(-0.9, 1.0), "hen"], ["piffinch", HENS + Vector2(1.2, -0.8), "hen"], ["piffinch", HENS + Vector2(-0.4, -1.1), "hen"], ["sonnel", Vector2(-5.0, -2.8), "snail"]]:
			var b := BeastModel.new(); W.add_child(b); b.setup(d[0]); b.scale = Vector3.ONE * (1.95 if d[2] == "hen" else 1.0); b.global_position = ground(d[1]); b.rotation.y = randf() * TAU
			_beasts.append({"m": b, "at": d[1], "goal": d[1], "wait": randf_range(1.0, 4.0), "kind": d[2]})

## Everybody else who lives here: strangers, as in every town, with the village's own paths and places to stand.
const SPOTS := [[8.0, -8.5, 9.5, -10.0, "tend"], [11.2, -9.0, 8.0, -8.5, "talk"], [-9.2, -14.4, -10.6, -16.0, "gaze"], [-11.4, -10.7, -13.0, -9.0, "tend"], [8.6, 12.4, 6.2, 10.6, "gaze"],
	[-1.5, 4.2, 0.6, 4.6, "talk"], [0.7, 4.7, -1.5, 4.2, "talk"], [11.0, 5.4, 13.0, 7.0, "tend"], [-10.3, 1.3, -11.4, 3.0, "tend"], [-1.7, -10.0, 0.0, -12.0, "gaze"], [-5.2, -4.0, 0.0, 0.0, ""],
	[17.4, -2.6, 16.2, -3.6, "talk"], [16.1, -3.8, 17.4, -2.6, "talk"], [-17.0, -3.0, 0.0, 0.0, ""], [3.6, 17.2, 0.0, 30.0, "gaze"]]
func _townsfolk() -> Dictionary:
	var ways := []
	for r: float in [17.4, 6.3]:
		var p := []; for i in 25: var q := Vector2.from_angle(i * TAU / 24.0) * r; p.append([q.x, q.y])
		ways.append({"w": 2.0, "p": p})
	for deg: float in [0.0, 90.0, 180.0, -70.0, -110.0]:
		var d := Vector2.from_angle(deg_to_rad(deg)); ways.append({"w": 2.0, "p": [[d.x * 6.3, d.y * 6.3], [d.x * 17.4, d.y * 17.4]]})
	for i in 6: var d := house_dir(i); ways.append({"w": 2.0, "p": [[d.x * 17.4, d.y * 17.4], [d.x * 21.8, d.y * 21.8]]})
	return {"id": "hearthwall", "x": c.x, "z": c.z, "r": 40, "land": "verdant_vale", "folk": {}, "parts": [], "streets": ways, "squares": [], "strangers": 9, "trades": ["", "cook", "forager", "", "walker", "", "smith", "", "guard"],
		"doors": [4, 4, 4, 1, 4, 0].map(func(i): return house_dir(i) * 22.3), "spots": SPOTS.map(func(s): return [s[0], s[1], rad_to_deg(face(Vector2(s[0], s[1]), Vector2(s[2], s[3]))), s[4]])}
func _call_folk(d: float) -> void:
	var T: Towns = main.towns
	if T == null: return
	if T.live.has("hearthwall"):
		if d > Towns.GONE + 40.0: T.live.hearthwall.leave(); T.live.erase("hearthwall")
	elif d < Towns.SEEN: var l := TownLife.new(); T.add_child(l); T.live["hearthwall"] = l; l.setup(T, _townsfolk())

func ground(at: Vector2) -> Vector3:
	var p := c + Vector3(at.x, 0, at.y); p.y = Game.world.height_at(p.x, p.z); return p

## The houses stand every sixth of the ring; the second steps aside so the south road runs free.
static func house_angle(i: int) -> float: return i * TAU / 6.0 + 0.45 + (0.27 if i == 1 else 0.0)
static func house_dir(i: int) -> Vector2: return Vector2.from_angle(house_angle(i))
static func door(id: String, out := 0.0) -> Vector2: return house_dir(HOMES[id]) * (22.3 - out)
static func ring(deg: float, r: float) -> Vector2: return Vector2.from_angle(deg_to_rad(deg)) * r
static func face(from: Vector2, to: Vector2) -> float: return atan2(from.x - to.x, from.y - to.y)

static func rainy() -> bool: return Game.weather_in("verdant_vale") in ["rain", "storm"]

## Which part of the day it is for someone; each keeps their own few minutes.
static func phase(id: String, clock: float) -> String:
	var t: float = clock - (NAMES.find(id) - 1.5) * 0.006
	if t < 0.235 or t >= 0.825: return "night"
	if t < 0.30: return "morning"
	if t < 0.47: return "forenoon"
	if t < 0.56: return "midday"
	if t < 0.69: return "afternoon"
	return "evening"

## Where to stand, what to look at and what to do there.
func plan(id: String, ph: String) -> Dictionary:
	var rain := rainy()
	if ph == "night": return {"at": door(id), "to": Vector2.ZERO, "work": ""}
	if ph in ["midday", "evening"]:
		if rain: return {"at": door(id, 0.5), "to": Vector2.ZERO, "work": ""}
		return {"at": FIRE[id], "to": Vector2.ZERO, "work": ""}
	match id:
		"npc_smith": return {"at": ANVIL + Vector2(0.34, -0.64), "to": ANVIL, "work": "hammer"}
		"npc_healer":
			if ph == "afternoon": return {"at": Vector2(6.08, -3.46), "to": Vector2(7, -4), "work": "tend"}      # sorting at the workbench
			return {"at": Vector2(-12.3, -8.5), "to": Vector2(-13, -9), "work": "tend"}
		"npc_elder":
			if ph == "morning": return {"at": Vector2(4.6, 9.4), "to": HENS, "work": "feed"}
			if ph == "afternoon": return {"at": Vector2(1.4, -10.0), "to": Vector2(0, -12), "work": "gaze"}
			return {"at": Vector2(2.6, 1.6), "to": Vector2.ZERO, "work": ""}
	var beat: Array = [ring(56, 34), ring(76, 34.5), ring(100, 34.5), ring(116, 34)]     # the lookout's beat along the wall
	var at: Vector2 = beat[[0, 1, 2, 3, 2, 1][int(Game.P.clock * 70.0) % 6]]
	return {"at": at, "to": at * 2.0, "work": "gaze"}

## Points to walk from where they are to the plan: the lookout goes round the houses, not through.
func path(n: Villager, id: String, to: Vector2) -> Array:
	var from := Vector2(n.global_position.x - c.x, n.global_position.z - c.z)
	var out := []
	var was_far := from.length() > 28.0; var is_far := to.length() > 28.0
	if was_far != is_far:
		var a := [ring(56, 34), ring(56, 21)]
		if is_far: a.reverse()
		for q in a: out.append(ground(q))
	elif id == "npc_scout" and is_far:
		var mid := (from + to).normalized() * 34.5
		out.append(ground(mid))
	out.append(ground(to))
	return out

func _process(dt: float) -> void:
	if main == null or main.player == null: return
	if bubbles == null and main.hud != null and not Game.world.headless: bubbles = VillageTalk.new(); bubbles.life = self; main.hud.add_child(bubbles)
	var clock: float = Game.P.clock
	var p := Rooms.on_map(main.player.global_position); _call_folk(p.distance_to(c))
	# a long sleep, a fresh load or nobody there to see: no walking, everyone is simply where they belong
	var jump: bool = _clock < 0.0 or absf(wrapf(clock - _clock, -0.5, 0.5)) > 0.01 or p.distance_to(c) > 75.0
	_clock = clock
	var rain := rainy()
	for id in people:
		var n: Villager = people[id]
		if main.talking_to == id or n.within: continue      # at home, and the Warden with them: see Rooms
		var ph := phase(id, clock)
		var pl := plan(id, ph)
		var key := "%s %s %s" % [ph, pl.at, rain]
		if jump:
			_phase[id] = key; n.work = pl.work
			n.place(ground(pl.at), face(pl.at, pl.to)); _indoors(n, ph == "night", false)
		elif _phase.get(id, "") != key:
			_phase[id] = key; n.work = pl.work
			if n.indoors and ph == "night": pass
			else:
				if n.indoors: n.place(ground(door(id)), face(door(id), Vector2.ZERO)); _indoors(n, false, true)
				n.route = path(n, id, pl.at); n.home_yaw = face(pl.at, pl.to)
		elif ph == "night" and not n.walking() and not n.indoors: _indoors(n, true, true)
		n.shade(rain and not n.indoors and n.work != "hammer")
	for e in main.npcs:
		if people.has(e.id):
			var n: Villager = people[e.id]
			e.pos = ground(door(e.id)) if n.indoors else n.global_position
			n.solid[0] = Villager.AWAY if n.indoors or n.walking() else n.global_position
	if _lamp and main.talking_to == "": _lamp.queue_free(); _lamp = null; _shut_doors()
	_sparks(dt); _grain(); _tend_carter(jump, clock); _tend_beasts(dt, clock)

func _indoors(n: Villager, on: bool, heard: bool) -> void:
	if n.indoors == on: return
	n.indoors = on; n.visible = not on; n.speaking = false
	if heard: Sfx.at("close" if on else "open", ground(door(n.look)), 0.8, -10.0, 28.0)

func indoors(id: String) -> bool: return people.has(id) and people[id].indoors

## A knock at night: they come to the door with the lamp.
func answer(id: String) -> void:
	if not indoors(id): return
	var n: Villager = people[id]; var at := door(id, 0.35)
	_indoors(n, false, true)
	n.place(ground(at), face(at, Vector2.ZERO))
	if not Game.world.headless:
		_lamp = OmniLight3D.new(); _lamp.light_color = Color("#ffc070"); _lamp.light_energy = 1.6; _lamp.omni_range = 5.0; Game.world.add_child(_lamp)
		_lamp.global_position = ground(door(id, 0.9)) + Vector3(0, 2.2, 0)

func _shut_doors() -> void:
	for id in people:
		if phase(id, Game.P.clock) == "night" and not people[id].walking(): _indoors(people[id], true, true)

func _sparks(dt: float) -> void:
	_spark -= dt
	var n: Villager = people.get("npc_smith")
	if n == null or n.motion.routine != "hammer" or _spark > 0.0: return
	var k := fposmod(n.motion.t, 1.25) / 1.25
	if k < 0.56 or k > 0.72: return
	_spark = 0.9
	var at := ground(ANVIL) + Vector3(0, 0.82, 0)
	if FX.one and FX.one.seen(at, 45.0):
		FX.one.burst(at, Color("#ffb040"), 7, 0.32, 0.8)
		Sfx.at("hammer", at, 1.15, -17.0, 22.0)

var _thrown := false
func _grain() -> void:
	var n: Villager = people.get("npc_elder")
	if n == null or n.motion.act != "scatter": _thrown = false; return
	if _thrown or n.motion.act_t < 0.45: return
	_thrown = true
	if FX.one and FX.one.seen(n.global_position, 30.0):
		var fwd := -n.model.global_basis.z
		for i in 9:
			var v := fwd * randf_range(1.0, 2.2) + Vector3(randf_range(-0.5, 0.5), randf_range(0.4, 1.2), randf_range(-0.5, 0.5))
			FX.one.put(FX.DOT, n.global_position + fwd * 0.45 + Vector3(0, 1.0, 0), v, 0.7, 0.045, 0.035, Color("#e8c25a"), 0.0, -7.0)

# ---- the carter ----
## The way in: the gate with the most room between the houses, the nearer to his pitch the better.
func _gate() -> float:
	var best := 2.2
	var top := -1e9
	for g in gates:
		var room := PI
		for i in 6: room = minf(room, absf(wrapf(g - house_angle(i), -PI, PI)))
		var score: float = minf(room, 0.4) * 3.0 - absf(wrapf(g - 2.18, -PI, PI)) * 0.3
		if score > top:
			top = score; best = g
	return best

func _road() -> Array:
	var g := Vector2.from_angle(_gate())
	return [g * 45.0, g * 36.0, g * 18.0, Vector2(-8.4, 13.6), Vector2(-5.6, 10.6)]

func _tend_carter(jump: bool, clock: float) -> void:
	var here := Trade.is_here(int(Game.P.day), clock)
	var W: World = Game.world
	if _carter.is_empty():
		if not here: return
		var n := Villager.new(); n.look = "npc_carter"; W.add_child(n)
		var road := _road(); var walks: bool = not jump or clock < Trade.FROM + 0.02
		n.pulling = true
		if walks and main.player.global_position.distance_to(c) < 75.0:
			n.place(ground(road[0]), face(road[0], road[1]))
			for q in road.slice(1): n.route.append(ground(q))
		else: n.place(ground(road[-1]), 0.0)
		n.home_yaw = face(road[-1], Vector2.ZERO)
		if not n.walking(): n.yaw = n.home_yaw; n.model.rotation.y = n.yaw
		var q := Vector2(-8.0, 11.6)
		var cart := W.place_static("cart", ground(q), _cart_yaw(road[-1] - q), 1.15)
		if n.walking(): _hitch(cart, n, true)
		n.solid = [n.global_position, 0.35]
		_carter = {"node": n, "cart": cart, "solid": [cart.position, 1.1], "leaving": false}
		W.movers.append(n.solid); W.movers.append(_carter.solid)
		n.look = "npc_trader"
		main.npcs.append({"node": n, "id": "npc_trader", "pos": n.global_position})
		if main.player.global_position.distance_to(c) < 120.0:
			main.note_carter(n.walking())
		return
	var n: Villager = _carter.node
	if main.talking_to == "npc_trader": return
	if not here and not _carter.leaving:
		_carter.leaving = true
		if jump: _drop_carter(); return
		var road := _road(); road.reverse()
		n.route = []
		for q in road.slice(1): n.route.append(ground(q))
		n.gesture("wave")
		main.npcs = main.npcs.filter(func(e): return e.id != "npc_trader")
	if _carter.leaving and (not n.walking() or jump): _drop_carter(); return
	if n.walking(): _hitch(_carter.cart, n, false)
	elif not _carter.leaving: _rest_cart(_carter.cart)
	_carter.solid[0] = Villager.AWAY if n.walking() else _carter.cart.position
	n.solid[0] = Villager.AWAY if n.walking() else n.global_position
	n.shade(rainy() and not n.walking())
	n.pulling = n.walking()
	for e in main.npcs:
		if e.id == "npc_trader": e.pos = n.global_position

func _cart_yaw(toward: Vector2) -> float: return atan2(-toward.y, toward.x)       # the shafts point along +x

## The cart rolls behind the man who has its shafts in hand.
func _hitch(cart: Node3D, n: Villager, fresh: bool) -> void:
	var at := n.global_position
	var was: Vector3 = cart.get_meta("at", cart.position)
	var back := Vector2(was.x - at.x, was.z - at.z)
	if fresh: back = Vector2(sin(n.yaw), cos(n.yaw))
	back = back.normalized() * CART_REACH
	var q := at + Vector3(back.x, 0, back.y); q.y = Game.world.height_at(q.x, q.z)
	_set_cart(cart, q, _cart_yaw(-back), CART_TILT)

const CART_REACH := 1.95       # from his heels to the middle of the cart
const CART_TILT := 0.20        # lifts the shaft ends from the ground to his hands

## Turns the cart about its axle, not about the ground under it.
static func _set_cart(cart: Node3D, at: Vector3, yaw: float, tilt: float) -> void:
	var sc := 1.15
	var turn := Basis(Vector3.UP, yaw); var tip := Basis(Vector3.BACK, tilt)
	var axle := Vector3(-0.1, 0.46, 0.0) * sc
	cart.transform = Transform3D(turn * tip * Basis.from_scale(Vector3.ONE * sc), at + turn * (axle - tip * axle))
	cart.set_meta("at", at); cart.set_meta("yaw", yaw)

func _rest_cart(cart: Node3D) -> void:
	if cart.has_meta("at"): _set_cart(cart, cart.get_meta("at"), cart.get_meta("yaw"), 0.0)

func _drop_carter() -> void:
	main.npcs = main.npcs.filter(func(e): return e.id != "npc_trader")
	Game.world.movers.erase(_carter.solid); Game.world.movers.erase(_carter.node.solid)
	_carter.node.queue_free(); _carter.cart.queue_free(); _carter = {}

# ---- tame beasts ----
func _tend_beasts(dt: float, clock: float) -> void:
	if _beasts.is_empty() or main.player.global_position.distance_to(c) > 90.0: return
	var night := clock < 0.235 or clock > 0.80
	_frame += 1; var cam := main.get_viewport().get_camera_3d(); var turn := 0
	for b in _beasts:
		var m: BeastModel = b.m; turn += 1
		# one that nobody can see is moved on every sixth frame, by all the time that has gone by
		b["owed"] = float(b.get("owed", 0.0)) + dt
		if cam and (cam.global_position.distance_squared_to(m.global_position) > 1600.0 or not cam.is_position_in_frustum(m.global_position + Vector3.UP * 0.5) and cam.global_position.distance_squared_to(m.global_position) > 64.0) and (_frame + turn) % 6 != 0: continue
		var step_t: float = b.owed; b.owed = 0.0
		var at := Vector2(m.global_position.x - c.x, m.global_position.z - c.z)
		var pl := main.player.global_position - m.global_position
		var shy: bool = b.kind == "hen" and Vector2(pl.x, pl.z).length() < 1.6
		var step: Vector2 = b.goal - at
		var speed := 0.0
		if shy and step.length() < 0.3: b.goal = b.at + (at - Vector2(main.player.global_position.x - c.x, main.player.global_position.z - c.z)).normalized() * 1.8
		if (not night or shy) and step.length() > 0.15:
			speed = (1.6 if shy else 0.55) if b.kind == "hen" else 0.12
			var v := step.normalized() * minf(speed * step_t, step.length())
			m.global_position = ground(at + v)
			m.rotation.y = lerp_angle(m.rotation.y, atan2(-v.x, -v.y), minf(1.0, step_t * 8.0))
		else:
			b.wait -= step_t
			if b.wait <= 0.0:
				b.wait = randf_range(2.0, 6.0) if b.kind == "hen" else randf_range(20.0, 40.0)
				b.goal = b.at + Vector2.from_angle(randf() * TAU) * randf_range(0.3, 1.6)
		m.speed = speed
		m.pose = "sleep" if night or (b.kind == "snail" and speed == 0.0) else ("graze" if speed == 0.0 and fmod(b.wait, 3.0) > 1.2 else "idle")
		m.animate(step_t)
