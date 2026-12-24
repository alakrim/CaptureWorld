class_name Ruins extends Node3D
## The first two ruins, from data/finds.json "ruins". The Old Toll House: three stone weights and three notched plates that
## hold its strong room. The Charcoal Burners Lodge: three cold kilns to be lit as the wind comes to them.
## Made and asked by Finds; what has happened is kept in Game.P["ruins"].

const BUILD := 150.0
const FREE := 190.0
const MORNING := 0.27
const RELIGHT_DAYS := 5
## what stands where, in each ruin's own ground plan: [prop, x, z, turn in degrees, scale, solid]
const TOLL := [["toll_ruin", 0.0, 0.0, 0, 1.0, 0.0], ["crates", 5.6, 1.6, 20, 1.0, 0.6], ["barrels", -5.3, 2.1, 70, 1.0, 0.6], ["cart", 6.1, -3.4, 115, 1.0, 1.1],
	["slabs", -5.6, -3.6, 40, 0.7, 0.8], ["slabs", 2.0, 5.6, 200, 0.6, 0.0], ["bush", -4.9, 3.9, 0, 0.9, 0.0], ["bush", 5.0, 3.8, 90, 0.8, 0.0]]
const LODGE := [["burnt_cabin", 9.5, -5.0, 62, 1.0, 0.0], ["burnt_cabin", -9.5, -5.0, -62, 1.0, 0.0], ["woodpile", 0.0, 9.6, 0, 1.2, 0.8], ["crates", 2.7, 8.6, 30, 1.0, 0.6],
	["cart", -3.4, 9.2, 160, 1.0, 1.1], ["woodpile", 5.6, -9.6, 75, 1.0, 0.7], ["slabs", -5.0, -9.0, 10, 0.6, 0.0]]
const KILNS := [Vector2(0.0, -9.2), Vector2(8.2, 5.0), Vector2(-8.2, 5.0)]
const PLATES := [Vector2(-2.7, 1.3), Vector2(-1.45, 1.3), Vector2(-0.2, 1.3)]     # one, two and three notches
const SIZES := [0.15, 0.27, 0.43]      # small, middling, large
const RESTS := [Vector2(2.7, -1.8), Vector2(-5.2, -1.3), Vector2(1.0, 4.7)]
const WANTS := [2, 1, 0]               # the weight each plate takes: heaviest pays least
const TOLL_BOX := Vector2(2.8, 2.1)
const TOLL_DESK := Vector2(1.45, 0.0)
const LODGE_BOX := Vector2(0.0, 3.2)
const LODGE_SLATE := Vector2(2.6, -2.4)

var main: Main
var world: World
var live := {}              # ruin id -> {node, ...}
var carried := -1           # the weight in the Warden's hands
var plates := [-1, -1, -1]  # which weight lies on each plate
var home := [0, 1, 2]       # where each weight lies when it is on no plate (index of RESTS), -1 where it was put down
var loose := [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
var lit: Array = []         # kilns burning while the puzzle is being done
var _inside := {}
var _fires: Array = []      # what a lit lodge added to the world
var _smoke: Array = []
var _t := 0.0
var _locked := false        # the plates are on their way up

static func data() -> Dictionary: return Finds.data().ruins
static func state() -> Dictionary:
	if not Game.P.get("ruins") is Dictionary: Game.P["ruins"] = {}
	return Game.P["ruins"]
static func marks() -> Array:
	var out := []
	for id in data():
		if state().has("seen_" + id): out.append([Vector2(data()[id].x, data()[id].z), str(data()[id].name)])
	return out

# ---- where things are ----
static func dir2(id: String, v: Vector2) -> Vector2: return Towns.turn(v, float(data()[id].yaw))
func at(id: String, v: Vector2) -> Vector3:
	var r: Dictionary = data()[id]; var q := dir2(id, v); var p := Vector3(float(r.x) + q.x, 0, float(r.z) + q.y); p.y = world.height_at(p.x, p.z); return p
func centre(id: String) -> Vector3: return at(id, Vector2.ZERO)
## A kiln looks into the yard.
func kiln_yaw(i: int) -> float:
	var d := dir2("ruin_lodge", -KILNS[i]).normalized(); return atan2(-d.x, -d.y)
func mouth(i: int) -> Vector3:
	var p := at("ruin_lodge", KILNS[i] - KILNS[i].normalized() * 2.55); return p
func plate_spot(i: int) -> Vector3: return at("ruin_toll", PLATES[i])
func weight_spot(w: int) -> Vector3:
	var on := plates.find(w)
	if on >= 0: return plate_spot(on) + Vector3(0, 0.14, 0)
	if home[w] >= 0: return at("ruin_toll", RESTS[home[w]])
	var p := Vector3(loose[w].x, 0, loose[w].y); p.y = world.height_at(p.x, p.z); return p

func _ready() -> void:
	world = Game.world
	for q in [["ruin_toll", TOLL], ["ruin_lodge", LODGE]]:
		var id: String = q[0]; var turn := float(data()[id].yaw)
		for part in q[1]:
			var p := at(id, Vector2(part[1], part[2])); var yaw := turn + deg_to_rad(part[3]); var sc := float(part[4])
			var kind: Dictionary = Towns.data().kinds.get(part[0], {})
			if kind.has("solids"):
				var f := Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * sc), p)
				for s in kind.solids:
					var a := f * Vector3(s[0], 0, s[1]); a.y = world.height_at(a.x, a.z); world.solids.append([a, s[2] * sc])
			elif float(part[5]) > 0.0: world.solids.append([p, float(part[5])])
	for i in 3:
		var p := at("ruin_lodge", KILNS[i]); var f := Transform3D(Basis(Vector3.UP, kiln_yaw(i)), p)
		for s in Towns.data().kinds.kiln_ruin.solids:
			var a := f * Vector3(s[0], 0, s[1]); a.y = world.height_at(a.x, a.z); world.solids.append([a, s[2]])
	world.solids.append([at("ruin_toll", TOLL_BOX), 0.45]); world.solids.append([at("ruin_lodge", LODGE_BOX), 0.45]); world.solids.append([at("ruin_lodge", LODGE_SLATE), 0.45])
	if burning(): _warm()

# ---- the lodge's warmth ----
static func now() -> float: return float(int(Game.P.day)) + float(Game.P.clock)
static func burning() -> bool: return now() < float(state().get("lodge_until", -1.0))
func _warm() -> void:
	if not _fires.is_empty(): return
	for i in 3:
		var m := mouth(i); _fires.append(m); world.eco.fires.append(m)
	var top := [at("ruin_lodge", KILNS[0]) + Vector3(0, 2.6, 0), 1.0]; _smoke.append(top); world.smoke.append(top)
	drop("ruin_lodge"); _t = 0.0
func _cool() -> void:
	for m in _fires: world.eco.fires.erase(m)
	for s in _smoke: world.smoke.erase(s)
	_fires.clear(); _smoke.clear(); lit.clear()
	drop("ruin_lodge"); _t = 0.0

# ---- building ----
func _process(dt: float) -> void:
	if main == null or main.player == null: return
	var p := main.player.global_position
	if not _fires.is_empty() and not burning(): _cool()
	elif _fires.is_empty() and burning(): _warm()
	if carried >= 0: _carry()
	_t -= dt
	if _t <= 0.0:
		_t = 0.3; refresh(p)
	if live.has("ruin_lodge") and FX.one != null and FX.one.on: _breeze(dt)
func refresh(p: Vector3) -> void:
	for id in data():
		var c := centre(id); var d := Vector2(p.x - c.x, p.z - c.z).length()
		if live.has(id):
			if d > FREE: drop(id)
		elif d < BUILD:
			if id == "ruin_toll": _raise_toll()
			else: _raise_lodge()
		if d < 10.0 and not _inside.get(id, false): _inside[id] = true; _visit(id)
		elif d > 16.0: _inside[id] = false
func drop(id: String) -> void:
	if not live.has(id): return
	live[id].node.queue_free(); live.erase(id)
	if id == "ruin_toll" and carried >= 0: carried = -1
## Said every time the Warden comes, for a task may be taken on long after the first visit.
func _visit(id: String) -> void:
	var r: Dictionary = data()[id]
	Game.journal.emit("place", id, 1, {})
	if state().has("seen_" + id): return
	state()["seen_" + id] = true; Game.gain_xp(60); Sfx.play("place_name", 1.0, -9)
	if main.hud: main.banner(str(r.name))
	Game.toast.emit(str(r.first), Color("#f4e4c0")); Game.save()

func _put(n: Node3D, mesh: String, p: Vector3, yaw: float, sc := 1.0) -> MeshInstance3D:
	var m := world.place_static(mesh, p, yaw, sc, n); m.visibility_range_end = 260.0; return m
func _clutter(n: Node3D, id: String, parts: Array) -> void:
	var turn := float(data()[id].yaw); var many := {}
	for part in parts:
		var f := Transform3D(Basis(Vector3.UP, turn + deg_to_rad(part[3])).scaled(Vector3.ONE * float(part[4])), at(id, Vector2(part[1], part[2])))
		if not many.has(part[0]): many[part[0]] = []
		many[part[0]].append(f)
	# long grass and fallen stone about the place
	var rng := RandomNumberGenerator.new(); rng.seed = hash(id); var far := 6.0 if id == "ruin_toll" else 13.0
	for i in 110:
		var a := rng.randf() * TAU; var v := Vector2(cos(a), sin(a)) * rng.randf_range(far * 0.55, far * 1.25)
		if id == "ruin_toll" and absf(v.x) < 4.4 and absf(v.y) < 3.7: v *= 1.7
		if KILNS.any(func(k): return id == "ruin_lodge" and v.distance_to(k) < 3.0): continue
		if not many.has("grasstuft"): many["grasstuft"] = []
		many["grasstuft"].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.7, 1.35)), at(id, v)))
	for i in 24:
		var a := rng.randf() * TAU; var v := Vector2(cos(a), sin(a)) * rng.randf_range(far * 0.7, far * 1.15)
		if id == "ruin_toll" and absf(v.x) < 4.6 and absf(v.y) < 3.9: v *= 1.5
		if not many.has("rock_a"): many["rock_a"] = []
		many["rock_a"].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.1, 0.24)), at(id, v)))
	for k in many:
		var mm := world.place_many(k, many[k], not k in ["grasstuft", "bush"])
		if mm: mm.reparent(n); mm.visibility_range_end = 260.0

func _plate_mesh(marks_: int) -> ArrayMesh:
	var v := []
	for i in 14:
		var a := i * TAU / 14.0; var b := (i + 1) * TAU / 14.0; var p := Vector3(cos(a), 0, sin(a)) * 0.52; var q := Vector3(cos(b), 0, sin(b)) * 0.52; var up := Vector3(0, 0.13, 0)
		v.append_array([up, p * 0.94 + up, q * 0.94 + up, p * 0.94 + up, p, q, p * 0.94 + up, q, q * 0.94 + up])
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tri := func(list_: Array, c: Color):
		for k in range(0, list_.size(), 3):
			var nn: Vector3 = (list_[k + 2] - list_[k]).cross(list_[k + 1] - list_[k]).normalized()
			var order := [0, 1, 2]
			if nn.y < 0.0: nn = -nn; order = [0, 2, 1]
			for j in order: st.set_color(c); st.set_normal(nn); st.add_vertex(list_[k + j])
	tri.call(v, Color("#9b968c"))
	# the notches, cut deep and dark, along the edge one walks up to
	for m in marks_:
		var x := (m - (marks_ - 1) * 0.5) * 0.2
		var a := Vector3(x - 0.05, 0.137, -0.4); var b := Vector3(x + 0.05, 0.137, -0.4); var c := Vector3(x + 0.05, 0.137, 0.08); var d := Vector3(x - 0.05, 0.137, 0.08)
		tri.call([a, b, c, a, c, d], Color("#2c2620"))
	return st.commit()

## A toll weight is dark dressed stone with an iron ring let into the top, so it is not taken for rubble.
func _dress(w: MeshInstance3D) -> void:
	var stone := StandardMaterial3D.new(); stone.albedo_color = Color("#585466"); stone.roughness = 0.9
	w.material_override = stone
	if w.mesh == null: return
	var box := w.mesh.get_aabb(); var wide := minf(box.size.x, box.size.z)
	var ring := TorusMesh.new(); ring.inner_radius = wide * 0.13; ring.outer_radius = wide * 0.21; ring.rings = 12; ring.ring_segments = 6
	var iron := StandardMaterial3D.new(); iron.albedo_color = Color("#d09038"); iron.metallic = 0.4; iron.roughness = 0.5
	var r := MeshInstance3D.new(); r.mesh = ring; r.material_override = iron; r.rotation.x = PI * 0.5; r.position = Vector3(box.get_center().x, box.end.y + wide * 0.08, box.get_center().z); r.visibility_range_end = 60.0; w.add_child(r)

func _raise_toll() -> void:
	var id := "ruin_toll"; var n := Node3D.new(); add_child(n); var e := {"node": n}; var turn := float(data()[id].yaw)
	_clutter(n, id, TOLL)
	var shown := []; var weights := []
	for i in 3:
		var m := MeshInstance3D.new(); m.mesh = _plate_mesh(i + 1); m.material_override = Finds.paint(); m.position = plate_spot(i); m.rotation.y = turn; m.visibility_range_end = 90.0; n.add_child(m); shown.append(m)
	for i in 3:
		var w := _put(n, "rock_a", weight_spot(i), turn + i * 1.7, SIZES[i])
		_dress(w)
		weights.append(w)
	e["plates"] = shown; e["weights"] = weights
	e["box"] = _put(n, "strongbox_open" if state().has("toll") else "strongbox", at(id, TOLL_BOX), turn, 1.3)
	live[id] = e

func _raise_lodge() -> void:
	var id := "ruin_lodge"; var n := Node3D.new(); add_child(n); var e := {"node": n}; var turn := float(data()[id].yaw)
	_clutter(n, id, LODGE)
	for i in 3: _put(n, "kiln_ruin", at(id, KILNS[i]), kiln_yaw(i))
	e["box"] = _put(n, "strongbox_open" if burning() else "strongbox", at(id, LODGE_BOX), turn, 1.3)
	_put(n, "waystone", at(id, LODGE_SLATE), turn + deg_to_rad(40.0), 1.0)
	# Wat's tin cup, dented, by the step of the west cabin
	var cup := CylinderMesh.new(); cup.top_radius = 0.09; cup.bottom_radius = 0.065; cup.height = 0.16; cup.radial_segments = 8; cup.rings = 0
	var tin := StandardMaterial3D.new(); tin.albedo_color = Color("#c4ccd4"); tin.metallic = 0.5; tin.roughness = 0.35
	var c := MeshInstance3D.new(); c.mesh = cup; c.material_override = tin; c.position = at(id, Vector2(-7.0, -3.6)) + Vector3(0, 0.09, 0); c.rotation.z = 0.2; c.visibility_range_end = 40.0; n.add_child(c)
	# a pole with a rag that hangs out downwind
	var pole := CylinderMesh.new(); pole.top_radius = 0.04; pole.bottom_radius = 0.07; pole.height = 3.4; pole.radial_segments = 5; pole.rings = 0
	var wood := StandardMaterial3D.new(); wood.albedo_color = Color("#4a3626")
	var stick := MeshInstance3D.new(); stick.mesh = pole; stick.material_override = wood; stick.position = centre(id) + Vector3(0, 1.7, 0); stick.visibility_range_end = 120.0; n.add_child(stick)
	var rag := MeshInstance3D.new(); rag.mesh = Finds.tris([Vector3(0, 0.2, 0), Vector3(0.75, 0.06, 0.05), Vector3(0, -0.16, 0), Vector3(0, -0.16, 0), Vector3(0.75, 0.06, 0.05), Vector3(1.25, -0.16, -0.04)], Color("#e8e0cc")); rag.material_override = Finds.paint(); rag.position = centre(id) + Vector3(0, 3.15, 0); rag.visibility_range_end = 120.0; n.add_child(rag)
	e["rag"] = rag
	if burning():
		var fires := []
		for i in 3:
			fires.append(Transform3D(Basis().scaled(Vector3.ONE * 0.8), mouth(i)))
			var l := OmniLight3D.new(); l.light_color = Color("#ff9a4a"); l.light_energy = 1.1; l.omni_range = 8.0; l.position = mouth(i) + Vector3(0, 1.0, 0); n.add_child(l)
		world.place_halos({"campfire": fires}, n)
	live[id] = e

var _puff := 0.0
func _breeze(dt: float) -> void:
	var rag: MeshInstance3D = live.ruin_lodge.rag; var t := Time.get_ticks_msec() * 0.001
	rag.rotation = Vector3(0, atan2(-Wind.dir.y, Wind.dir.x) + sin(t * 3.1) * 0.15, sin(t * 4.7) * 0.1)
	_puff -= dt
	if _puff > 0.0 or burning(): return
	# a smell of smoke and no fire: now and then a thin grey thread from the kilns
	_puff = 0.8
	for i in lit: FX.one.put(FX.PUFF, mouth(i) + Vector3(0, 0.9, 0), Wind.at(mouth(i)) * 0.3 + Vector3(0, 0.9, 0), 3.0, 0.15, 0.7, Color("#e8e4dc"), 0.0, 0.03, 0.1, 0.2, 1.0, randf() * TAU); FX.one.put(FX.GLOW, mouth(i) + Vector3(0, 0.6, 0), Vector3(0, 0.3, 0), 0.9, 0.7, 0.4, Color("#ff9040"), 0.8)
	var k := randi() % 3
	if not k in lit: var top := at("ruin_lodge", KILNS[k]) + Vector3(0, 2.4, 0); FX.one.put(FX.PUFF, top, Wind.at(top) * 0.3 + Vector3(0, 0.5, 0), 3.5, 0.12, 0.55, Color("#9a948c"), 0.0, 0.02, 0.1, 0.2, 1.0, randf() * TAU)

## Where the meadow should lie low, so that the weights are not lost in it: place and radius.
func pressed() -> Array:
	var out := []
	if live.has("ruin_toll") and not state().has("toll"):
		for w in 3:
			if w != carried and plates.find(w) < 0: out.append([weight_spot(w), 0.9])
	return out

# ---- using them ----
func _act(a: String, hint: String, i := 0) -> Dictionary: return {"k": "find", "v": {"act": a, "i": i}, "hint": hint}
static func _flat(a: Vector3, b: Vector3) -> float: return Vector2(a.x - b.x, a.z - b.z).length()
## Whether the kilns can be worked: never yet, or long enough ago.
static func can_light() -> bool: return not burning() and (not state().has("lodge") or int(Game.P.day) - int(state().lodge) >= RELIGHT_DAYS)
func near(p: Vector3) -> Dictionary:
	var toll := centre("ruin_toll")
	if _flat(p, toll) < 14.0:
		if carried >= 0:
			for i in 3:
				if plates[i] < 0 and _flat(p, plate_spot(i)) < 1.25: return _act("set", "Set it on the plate", i)
			return _act("drop", "Put it down")
		if not _locked:
			var best := -1; var bd := 1.7
			for i in 3:
				var d := _flat(p, weight_spot(i))
				if d < bd and not state().has("toll"): bd = d; best = i
			if best >= 0: return _act("lift", "Lift", best)
		if _flat(p, at("ruin_toll", TOLL_BOX)) < 1.7 and not state().has("toll"): return _act("box", "Open")
		if _flat(p, at("ruin_toll", TOLL_DESK)) < 1.8: return _act("desk", "Read")
	elif _flat(p, centre("ruin_lodge")) < 18.0:
		if can_light():
			for i in 3:
				if not i in lit and _flat(p, mouth(i)) < 1.9: return _act("light", "Light", i)
		if _flat(p, at("ruin_lodge", LODGE_SLATE)) < 1.9: return _act("slate", "Read")
	return {}

func use(v: Dictionary) -> void:
	var i := int(v.i); var pl := main.player
	match v.act:
		"lift":
			carried = i; var on := plates.find(i)
			if on >= 0: plates[on] = -1
			home[i] = -1; pl.gesture("pick"); Sfx.play("pick", 0.7, -8)
		"set": _set_down(i)
		"drop":
			var w := carried; carried = -1
			var q := pl.global_position + Vector3(-sin(pl.yaw), 0, -cos(pl.yaw)) * 0.8
			loose[w] = Vector2(q.x, q.z); home[w] = -1; pl.gesture("pick"); Sfx.play("place", 1.2, -10); _lay(w)
		"box": Sfx.play("dud", 1.0, -8); Game.toast.emit("Locked. Bars run from the lid to the three plates.", Color("#ffd0a0"))
		"desk": _read("ruin_toll", "The toll counter", "The day book")
		"slate": _read("ruin_lodge", "Wat's slate", "The other side")
		"light": _light_kiln(i)

func _read(id: String, title: String, more: String) -> void:
	var r: Dictionary = data()[id]; main.player.gesture("point"); Sfx.play("open", 0.9, -8)
	main.player.busy = true; main.hud.visible = false
	main.dialog.say(title, str(r.clue), [[more, _page.bind(id)], ["Done"]])
## The page of the island's past that was left in this house.
func _page(id: String) -> void:
	var r: Dictionary = data()[id]
	if not state().has("page_" + id): state()["page_" + id] = true; Game.gain_xp(40 + int(r.lvl[0]) * 7); Game.save()
	main.player.busy = true; main.hud.visible = false
	main.dialog.say(str(r.name), str(r.page), [["Done"]])

func _carry() -> void:
	var pl := main.player
	if pl.riding or pl.downed or _flat(pl.global_position, centre("ruin_toll")) > 30.0:
		var w := carried; carried = -1; home[w] = w; _lay(w); return
	if live.has("ruin_toll"):
		var m: Node3D = live.ruin_toll.weights[carried]
		m.global_position = pl.global_position + Vector3(-sin(pl.yaw), 0, -cos(pl.yaw)) * 0.48 + Vector3(0, 0.95, 0)
func _lay(w: int) -> void:
	if live.has("ruin_toll"): (live.ruin_toll.weights[w] as Node3D).position = weight_spot(w)

func _set_down(i: int) -> void:
	var w := carried
	if w < 0 or plates[i] >= 0: return
	carried = -1; plates[i] = w; main.player.gesture("pick"); Sfx.play("place", 0.8 + 0.2 * (2 - w), -6); _lay(w)
	FX.one.dust(plate_spot(i) + Vector3(0, 0.15, 0), Color("#d0c8b8"), 6, 0.5, 0.8)
	_sink(i, -0.07)
	if plates.has(-1): return
	if plates == WANTS: _solve_toll()
	else:
		_locked = true
		FX.one.after(0.9, _reject)
func _sink(i: int, by: float) -> void:
	if not live.has("ruin_toll"): return
	var m: Node3D = live.ruin_toll.plates[i]; var w: Node3D = live.ruin_toll.weights[plates[i]] if plates[i] >= 0 else null
	m.create_tween().tween_property(m, "position:y", plate_spot(i).y + by, 0.25)
	if w: w.create_tween().tween_property(w, "position:y", weight_spot(plates[i]).y + by, 0.25)
## Wrong: the plates come up again and the weights roll off beside them, nothing lost.
func _reject() -> void:
	_locked = false
	var front := dir2("ruin_toll", Vector2(0, -1.0))
	for i in 3:
		var w: int = plates[i]
		if w < 0: continue
		var q := plate_spot(i); loose[w] = Vector2(q.x, q.z) + front; home[w] = -1
	for i in 3: _sink(i, 0.0)
	plates = [-1, -1, -1]
	for w in 3: _lay(w)
	Sfx.play("fail", 1.0, -10); Game.toast.emit("The plates rise again", Color("#ffc0a0"))
	for i in 3: FX.one.dust(plate_spot(i), Color("#d0c8b8"), 4, 0.5, 1.0)

func _solve_toll() -> void:
	var r: Dictionary = data().ruin_toll
	state()["toll"] = int(Game.P.day)
	var p := at("ruin_toll", TOLL_BOX)
	if live.has("ruin_toll") and not world.headless: (live.ruin_toll.box as MeshInstance3D).mesh = world.prop_mesh("strongbox_open")
	Sfx.play("open", 0.8, -4); Sfx.play("quest", 1.0, -10)
	_reward("The strong room", r.chest, int(r.xp), p)
	Game.toast.emit("Something clunks behind the counter and the strong box swings open", Color("#f4e4c0"))

func _reward(title: String, loot: Dictionary, xp: int, p: Vector3) -> void:
	var line := PackedStringArray([title])
	for k in loot: Game.give(k, int(loot[k]), true); line.append("%d %s" % [int(loot[k]), DB.item_name(k)])
	Game.gain_xp(xp); line.append("%d XP" % xp)
	Game.toast.emit("  ·  ".join(line), Color("#ffe6a0"))
	FX.one.burst(p + Vector3(0, 0.8, 0), Color("#ffe8a0"), 18, 1.2, 0.9); FX.one.ring(p, Color("#ffe8a0"), 2.0, 0.7)
	Game.save()

## How far along the wind each kiln stands: the smallest is reached first.
func reach_of(i: int) -> float:
	var p := at("ruin_lodge", KILNS[i]); return Vector2(p.x, p.z).dot(Wind.dir)
func next_kilns() -> Array:
	var low := 1e9
	for i in 3: if not i in lit: low = minf(low, reach_of(i))
	return [0, 1, 2].filter(func(i): return not i in lit and reach_of(i) - low < 1.5)

func _light_kiln(i: int) -> void:
	var pl := main.player; var m := mouth(i); var face := m - pl.global_position
	pl.yaw = atan2(-face.x, -face.z); pl.gesture("point")
	if not i in next_kilns():
		for k in lit + [i]:
			var q := mouth(k)
			for j in 10: FX.one.put(FX.PUFF, q + Vector3(randf_range(-0.3, 0.3), randf_range(0.3, 1.0), randf_range(-0.3, 0.3)), Wind.at(q) + Vector3(randf_range(-0.4, 0.4), randf_range(0.4, 1.2), randf_range(-0.4, 0.4)), randf_range(1.2, 2.2), 0.3, 1.1, Color("#8e8880"), 0.0, 0.0, 0.6, randf_range(-1, 1), 1.0, randf() * TAU)
		lit.clear(); Sfx.play("dud", 0.8, -4); Game.toast.emit("The wind blows the smoke back and the fire goes out", Color("#ffc0a0"))
		return
	lit.append(i); Sfx.play("cast_ember", 1.0, -8)
	FX.one.burst(m + Vector3(0, 0.7, 0), Color("#ffa040"), 16, 0.9, 1.0)
	if lit.size() == 3: _solve_lodge()

func _solve_lodge() -> void:
	var r: Dictionary = data().ruin_lodge; var again := state().has("lodge")
	state()["lodge"] = int(Game.P.day)
	state()["lodge_until"] = float(int(Game.P.day)) + MORNING + (0.0 if float(Game.P.clock) < MORNING else 1.0)
	_warm()
	Sfx.play("open", 0.8, -4); Sfx.play("quest", 1.0, -10)
	_reward("The lodge chest", r.again if again else r.chest, int(r.xp) / (3 if again else 1), at("ruin_lodge", LODGE_BOX))
	Game.toast.emit("All three draw. The lodge will stay warm until morning.", Color("#ffd8a0"))
