class_name Finds extends Node3D
## Forty hidden things to come across, from data/finds.json. Each has a small tell that shows from some way off, one word to
## use it, and something to carry home. Nothing is marked on the map until it has been found. A find is only built while the
## Warden is near; what has been taken, and on which day, is Game.P["finds"].

const BUILD := 150.0
const FREE := 190.0
const REACH := {"cache": 2.0, "chest": 2.0, "wall": 2.6, "berry": 2.4, "tablet": 2.2, "lamps": 2.0, "nest": 2.0, "bloom": 2.0, "eddy": 4.8, "ore": 2.3}
const STONE := {"sunscar_dunes": Color(1.15, 0.98, 0.76), "cinderlands": Color(0.62, 0.55, 0.55), "frostveil": Color(1.05, 1.1, 1.2), "gloomfen": Color(0.8, 0.9, 0.75), "hollow_deep": Color(0.8, 0.76, 1.05)}

static var _d := {}
static func data() -> Dictionary:
	if _d.is_empty(): _d = JSON.parse_string(FileAccess.get_file_as_string("res://data/finds.json"))
	return _d
static func list() -> Array: return data().finds
static func by_id(id: String) -> Dictionary:
	for f in list(): if f.id == id: return f
	return {}
static func state() -> Dictionary:
	if not Game.P.get("finds") is Dictionary: Game.P["finds"] = {}
	return Game.P["finds"]
## Loot and reward go up in four steps with the level of the ground.
static func band(f: Dictionary) -> int:
	var lv := int(f.lvl[0])
	return 0 if lv <= 12 else (1 if lv <= 28 else (2 if lv <= 40 else 3))
static func repeat_days(f: Dictionary) -> int: return int(data().kinds[f.kind].repeat)
## Still to be had today.
static func ready_to_take(f: Dictionary) -> bool:
	var had: Dictionary = state()
	if not had.has(f.id): return true
	var days := repeat_days(f)
	return days > 0 and int(Game.P.day) - int(had[f.id]) >= days
## For the big map: the places found so far, as [world xz, name].
static func marks() -> Array:
	var out := []
	for id in state():
		var f := by_id(id)
		if not f.is_empty(): out.append([Vector2(f.x, f.z), str(f.name)])
	out.append_array(Ruins.marks())
	return out

var main: Main
var world: World
var ruins: Ruins
var live := {}               # id -> {node, f, ...what moves}
var _solids := {}            # id of a cracked wall -> the solid of its loose stone
var _t := 0.0
var _clock := 0.0

func _ready() -> void:
	world = Game.world
	for f in list(): _solid(f)
	ruins = Ruins.new(); ruins.main = main; add_child(ruins)

static func forward(f: Dictionary) -> Vector3: return Vector3(-sin(float(f.yaw)), 0, -cos(float(f.yaw)))
static func aside(f: Dictionary) -> Vector3: var d := forward(f); return Vector3(-d.z, 0, d.x)
func ground(p: Vector3) -> Vector3: p.y = world.height_at(p.x, p.z); return p
## Where the thing itself stands: on the ground, on a ledge of a cliff, or on the water.
func spot(f: Dictionary) -> Vector3:
	var p := Vector3(f.x, 0, f.z)
	if f.kind == "eddy": p.y = world.pool_level(p.x, p.z); return p
	p = ground(p)
	if f.has("y"): p.y = float(f.y)
	return p
func lamp_spots(f: Dictionary) -> Array:
	var at := Vector3(f.x, 0, f.z); var side := aside(f)
	return [ground(at - side * 2.3), ground(at), ground(at + side * 2.3)]
## The loose stone before a niche, where it lies now.
func stone_spot(f: Dictionary) -> Vector3:
	var p := spot(f) + forward(f) * 0.6 + aside(f) * 0.25
	if state().has(f.id): p += aside(f) * 1.9
	return ground(p)

func _solid(f: Dictionary) -> void:
	var p := spot(f)
	match f.kind:
		"chest": world.solids.append([p, 0.45, 0.9])
		"wall":
			world.solids.append([ground(p - forward(f) * 2.3), 1.9]); world.solids.append([p, 0.45])
			var s := [stone_spot(f), 0.6]; _solids[f.id] = s; world.solids.append(s)
		"berry": world.solids.append([p, 0.75])
		"tablet": world.solids.append([p, 0.45])
		"lamps": for q in lamp_spots(f): world.solids.append([q, 0.22])
		"ore": world.solids.append([p, 0.7]); world.solids.append([ground(p - forward(f) * 1.7), 0.7])

# ---- what is near enough to be there ----
func _process(dt: float) -> void:
	if main == null or main.player == null: return
	_clock += dt; _t -= dt
	if _t <= 0.0:
		_t = 0.4; refresh(main.player.global_position); _part_grass(main.player.global_position)
	if FX.one == null or not FX.one.on: return
	for id in live: _move(live[id], dt)
func refresh(at: Vector3) -> void:
	for f in list():
		var d := Vector2(at.x - f.x, at.z - f.z).length()
		if live.has(f.id):
			if d > FREE: drop(f.id)
			else: _state_of(live[f.id])
		elif d < BUILD: _raise(f)
## The meadow is pressed down where something lies, or it would never be seen. A fight needs the same, and has it first.
const PRESSED := {"cache": 1.7, "chest": 1.3, "wall": 2.0, "tablet": 1.5, "lamps": 1.3, "nest": 1.8, "bloom": 1.0, "ore": 1.6, "berry": 1.0}
var _mown := PackedVector4Array()
func _part_grass(at: Vector3) -> void:
	if world.meadow == null or main.player.lock != null: _mown.clear(); return
	var by := []
	for id in live:
		var f: Dictionary = live[id].f
		if PRESSED.has(f.kind):
			var d := Vector2(at.x - f.x, at.z - f.z).length()
			if d < 60.0: by.append([d, f])
	by.sort_custom(func(a, b): return a[0] < b[0])
	var spots := PackedVector4Array()
	for q in ruins.pressed():
		var p: Vector3 = q[0]
		if at.distance_to(p) < 40.0: spots.append(Vector4(p.x, p.y, p.z, float(q[1])))
	for q in by:
		var f: Dictionary = q[1]
		for p in (lamp_spots(f) if f.kind == "lamps" else [spot(f)]):
			if spots.size() < 4: spots.append(Vector4(p.x, p.y, p.z, float(PRESSED[f.kind])))
	if spots == _mown: return
	_mown = spots; world.meadow.mow(spots.duplicate())
func drop(id: String) -> void:
	if live.has(id): live[id].node.queue_free(); live.erase(id)

func _prop(n: Node3D, mesh: String, p: Vector3, yaw: float, sc := 1.0, tint := Color.WHITE) -> MeshInstance3D:
	var m := world.place_static(mesh, p, yaw, sc, n)
	m.visibility_range_end = 220.0
	if tint != Color.WHITE and not world.headless:
		var mat: ShaderMaterial = world.prop_mat("solid").duplicate(); mat.set_shader_parameter("tint", tint); mat.set_shader_parameter("glow_mul", 0.0 if tint.v < 0.5 else 1.0); m.material_override = mat
	return m
## A plain flat-coloured material for the little things this file makes itself.
static func paint(glow := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.vertex_color_use_as_albedo = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.roughness = 1.0; m.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	if glow: m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return m
static func tris(points: Array, colour: Color) -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(0, points.size(), 3):
		var a: Vector3 = points[i]; var b: Vector3 = points[i + 1]; var c: Vector3 = points[i + 2]
		var nn := (c - a).cross(b - a).normalized()
		# wound so that the lit face is the one seen from above, or it comes out black
		if nn.y < 0.0: nn = -nn; var swap := b; b = c; c = swap
		for v in [a, b, c]: st.set_color(colour); st.set_normal(nn); st.add_vertex(v)
	return st.commit()
func _mesh(n: Node3D, mesh: Mesh, p: Vector3, glow := false, far := 90.0) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = paint(glow); m.position = p; m.visibility_range_end = far; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(m); return m
func _many(n: Node3D, mesh: Mesh, at: Array, glow := false, far := 90.0) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mesh; mm.instance_count = at.size()
	for i in at.size(): mm.set_instance_transform(i, at[i])
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = paint(glow); mi.visibility_range_end = far; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(mi); return mi
func _light(n: Node3D, p: Vector3, c: Color, e: float, r: float) -> OmniLight3D:
	var l := OmniLight3D.new(); l.light_color = c; l.light_energy = e; l.omni_range = r; l.position = p; n.add_child(l); return l

## three dark wings that go round above a place
func _birds(n: Node3D, count: int) -> MultiMeshInstance3D:
	var v := [Vector3(0, 0, -0.14), Vector3(-0.62, 0.02, 0.06), Vector3(0, 0, 0.14), Vector3(0, 0, -0.14), Vector3(0.62, 0.02, 0.06), Vector3(0, 0, 0.14)]
	var at := []; for i in count: at.append(Transform3D())
	return _many(n, tris(v, Color(0.16, 0.14, 0.17)), at, true, 130.0)
## a stick with a red ribbon on it
func _ribbon(n: Node3D, p: Vector3) -> Node3D:
	var pole := CylinderMesh.new(); pole.top_radius = 0.03; pole.bottom_radius = 0.05; pole.height = 2.5; pole.radial_segments = 5; pole.rings = 0
	var stick := MeshInstance3D.new(); stick.mesh = pole; var wood := StandardMaterial3D.new(); wood.albedo_color = Color("#6a4a2c"); stick.material_override = wood; stick.position = p + Vector3(0, 1.2, 0); stick.visibility_range_end = 120.0; n.add_child(stick)
	var v := []
	for i in 4:
		var a := i * 0.27; var b := a + 0.27; var ha := 0.19 - i * 0.03; var hb := 0.19 - (i + 1) * 0.03; var za := sin(i * 1.9) * 0.07; var zb := sin((i + 1) * 1.9) * 0.07
		v.append_array([Vector3(a, ha, za), Vector3(b, hb - i * 0.04, zb), Vector3(a, -ha, za), Vector3(a, -ha, za), Vector3(b, hb - i * 0.04, zb), Vector3(b, -hb - i * 0.04, zb)])
	return _mesh(n, tris(v, Color("#d8342c")), p + Vector3(0, 2.3, 0), false, 120.0)
## flat things strewn on the ground: feathers, prints, a stain
func _strewn(n: Node3D, list_: Array, size: Vector2, colour: Color, lift := 0.0) -> void:
	var v := [Vector3(0, 0, -size.y), Vector3(-size.x, 0, 0), Vector3(size.x, 0, 0), Vector3(-size.x, 0, 0), Vector3(0, 0, size.y), Vector3(size.x, 0, 0)]
	var at := []
	for q in list_:
		var p := ground(Vector3(q[0], 0, q[1])); var up := world.normal_at(p.x, p.z)
		var side := Vector3.FORWARD.rotated(Vector3.UP, q[2]).slide(up).normalized()
		at.append(Transform3D(Basis(up.cross(side), up, side).orthonormalized(), p + up * (0.05 + lift)))
	_many(n, tris(v, colour), at, false, 70.0)

func _raise(f: Dictionary) -> void:
	var n := Node3D.new(); n.name = f.id; add_child(n)
	var e := {"node": n, "f": f, "t": randf() * 3.0}
	var p := spot(f); var yaw := float(f.yaw); var d := forward(f); var side := aside(f)
	var rng := RandomNumberGenerator.new(); rng.seed = hash(f.id)
	var stone: Color = STONE.get(f.land, Color.WHITE)
	match f.kind:
		"cache":
			_prop(n, "cache_stones", p, yaw, 1.3)
			# three stones stood on end in a triangle round the spot
			var at := []
			for i in 3:
				var q := ground(p + d.rotated(Vector3.UP, i * TAU / 3.0 + 0.5) * 1.5)
				at.append(Transform3D(Basis(Vector3.UP, i * 2.1).scaled(Vector3(0.19, 0.16 + 0.015 * i, 0.19)), q))
			var mm := world.place_many("menhir", at)
			if mm: mm.reparent(n); mm.visibility_range_end = 120.0
		"chest":
			e["box"] = _prop(n, "strongbox_open" if state().has(f.id) else "strongbox", p, yaw, 1.15)
			var pole := p - d * 0.55 + side * 0.85
			pole.y = maxf(world.height_at(pole.x, pole.z), maxf(world.ledge_at(Vector3(pole.x, p.y + 0.4, pole.z)), p.y - 0.4))
			e["ribbon"] = _ribbon(n, pole)
		"wall":
			var back := ground(p - d * 2.3)
			_prop(n, "rock_c", back - Vector3(0, 0.25, 0), yaw, 0.78, stone)
			e["box"] = _prop(n, "strongbox_open" if state().has(f.id) else "strongbox", p - Vector3(0, 0.04, 0), yaw)
			e["stone"] = _prop(n, "rock_a", stone_spot(f), yaw + 1.2, 0.72, stone)
			# the crack above the niche
			var v := []; var last := Vector3(0.0, 2.3, 0.0)
			for i in 7:
				var next := Vector3((0.13 if i % 2 else -0.11) + rng.randf_range(-0.05, 0.05), 2.3 - (i + 1) * 0.24, 0.0)
				var w := 0.015 + 0.012 * i
				v.append_array([last + Vector3(-w, 0, 0), last + Vector3(w, 0, 0), next + Vector3(-w - 0.012, 0, 0), next + Vector3(-w - 0.012, 0, 0), last + Vector3(w, 0, 0), next + Vector3(w + 0.012, 0, 0)])
				last = next
			var crack := _mesh(n, tris(v, Color(0.09, 0.07, 0.08)), back + d * 1.72, true, 60.0); crack.rotation.y = yaw
		"berry":
			_prop(n, "berrybush", p, yaw, 1.7)
			var ball := SphereMesh.new(); ball.radius = 0.085; ball.height = 0.17; ball.radial_segments = 6; ball.rings = 3
			var arr := ball.get_mesh_arrays(); var cols := PackedColorArray(); cols.resize((arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()); cols.fill(Color("#ffd23c")); arr[Mesh.ARRAY_COLOR] = cols
			var gold := ArrayMesh.new(); gold.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			var at := []
			for i in 22:
				var a := rng.randf() * TAU; var h := rng.randf_range(0.5, 2.15); var r := 1.55 * sqrt(maxf(0.15, 1.0 - pow((h - 1.1) / 1.25, 2.0)))
				at.append(Transform3D(Basis(), p + Vector3(cos(a) * r, h, sin(a) * r)))
			e["fruit"] = _many(n, gold, at, true, 90.0)
		"tablet":
			# turned its back on whoever comes, and leaning
			var st := _prop(n, "waystone", p - Vector3(0, 0.05, 0), yaw + PI, 1.3, stone); st.rotation.z = 0.13
			var at := []
			for i in 5: at.append(Transform3D(Basis(Vector3.UP, i * 1.3).scaled(Vector3.ONE * 0.13), ground(p + d.rotated(Vector3.UP, i * 0.42 - 0.85) * 1.2)))
			var mm := world.place_many("rock_a", at, false)
			if mm: mm.reparent(n); mm.visibility_range_end = 80.0
		"lamps":
			var lit := state().has(f.id); var spots := lamp_spots(f); var lamps := []
			for q in spots: lamps.append(_prop(n, "crystal_lamp", q, yaw, 1.35, Color.WHITE if lit else Color(0.34, 0.33, 0.38)))
			e["lamps"] = lamps; e["burn"] = [true, true, true] if lit else [false, false, false]
			if lit:
				world.place_halos({"crystal_lamp": spots.map(func(q): return Transform3D(Basis().scaled(Vector3.ONE * 1.35), q))}, n)
				_light(n, spots[1] + Vector3(0, 2.0, 0), Color("#ffb860"), 0.9, 8.0)
		"nest":
			_prop(n, "nest", p, yaw, 1.7)
			var feathers := []; var prints := []
			for i in 9:
				var q := p + Vector3(rng.randf_range(-2.4, 2.4), 0, rng.randf_range(-2.4, 2.4))
				feathers.append([q.x, q.z, rng.randf() * TAU])
			for i in 11:
				var q := p + d * (1.1 + i * 0.62) + side * ((0.22 if i % 2 else -0.22) + sin(i * 0.5) * 0.5)
				prints.append([q.x, q.z, atan2(d.x, d.z)])
			var dark: bool = f.land in ["stormcrest", "whisperwood", "gloomfen"]
			_strewn(n, feathers, Vector2(0.08, 0.3), Color("#f4f2ec"), 0.16)
			_strewn(n, prints, Vector2(0.12, 0.2), Color("#6a5c4c") if dark else Color("#8a7458"))
			# one long plume caught upright by the nest
			var tall := _mesh(n, tris([Vector3(0, 0, 0), Vector3(-0.14, 0.62, 0), Vector3(0.04, 1.15, 0), Vector3(0, 0, 0), Vector3(0.04, 1.15, 0), Vector3(0.13, 0.55, 0)], Color("#f4f2ec")), ground(p + side * 0.8), false, 80.0); tall.rotation.y = yaw
			e["birds"] = _birds(n, 2)
		"bloom":
			_prop(n, "glowfrond", p, yaw, 1.0)
			for i in 6:
				var q := ground(p + d.rotated(Vector3.UP, i * 1.047) * (0.8 + 0.25 * (i % 2)))
				_prop(n, "glowfrond", q, i * 1.3, 0.4 + 0.1 * (i % 3))
			e["light"] = _light(n, p + Vector3(0, 1.3, 0), Color("#9fd8ff"), 1.3, 7.0)
		"eddy":
			e["birds"] = _birds(n, 3)
		"ore":
			_prop(n, "oreknob", p, yaw, 1.0, stone)
			_prop(n, "menhir", ground(p - d * 1.7) - Vector3(0, 1.1, 0), yaw + 0.3, 0.5, Color(1.25, 0.72, 0.48) * stone)
			var v := []
			var at := func(u: float, w: float) -> Vector3:
				var q := ground(p + d * u + side * (w + sin(u * 2.3) * 0.18)); return q - p + Vector3(0, 0.06, 0)
			for i in 8:
				var u := -1.0 + i * 0.45; var w := 0.42 - i * 0.045; var w2 := 0.42 - (i + 1) * 0.045
				v.append_array([at.call(u, -w), at.call(u, w), at.call(u + 0.45, -w2), at.call(u + 0.45, -w2), at.call(u, w), at.call(u + 0.45, w2)])
			_mesh(n, tris(v, Color("#a8481c")), p, false, 70.0)
	live[f.id] = e
	_state_of(e)

## Day, night and whether it has been taken today.
func _state_of(e: Dictionary) -> void:
	var f: Dictionary = e.f
	if f.kind == "bloom": (e.node as Node3D).visible = Game.is_night() and ready_to_take(f)
	if e.has("fruit"): (e.fruit as Node3D).visible = ready_to_take(f)
	if e.has("birds") and f.kind == "eddy": (e.birds as Node3D).visible = ready_to_take(f)

func _move(e: Dictionary, dt: float) -> void:
	var f: Dictionary = e.f; var p := spot(f); var F := FX.one
	e.t -= dt
	if e.has("birds") and (e.birds as Node3D).visible:
		var mm: MultiMesh = (e.birds as MultiMeshInstance3D).multimesh
		for i in mm.instance_count:
			var a := _clock * (0.55 + 0.07 * i) + i * TAU / mm.instance_count; var r := 2.6 + 0.9 * i
			var q := p + Vector3(cos(a) * r, 5.5 + i * 0.8 + sin(_clock * 0.8 + i) * 0.5, sin(a) * r)
			var flap := 0.55 + 0.45 * absf(sin(_clock * 4.0 + i * 2.0))
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, -a).scaled_local(Vector3(flap, 1.0, 1.0)), q))
	if e.has("ribbon"):
		(e.ribbon as Node3D).rotation = Vector3(0, atan2(-Wind.dir.y, Wind.dir.x) + sin(_clock * 3.0) * 0.22, sin(_clock * 4.3) * 0.12 - 0.08)
	if e.t > 0.0 or not F.seen(p, 60.0) or not (e.node as Node3D).visible: return
	var noon := clampf(1.0 - absf(float(Game.P.clock) - 0.5) / 0.14, 0.0, 1.0)
	match f.kind:
		"berry":
			e.t = 0.35 - 0.2 * noon
			if ready_to_take(f): F.put(FX.STAR, p + Vector3(randf_range(-1.1, 1.1), randf_range(0.6, 2.3), randf_range(-1.1, 1.1)), Vector3.ZERO, 0.6, 0.06, 0.24 + 0.2 * noon, Color("#fff2a0"), 0.9, 0.0, 0.0, 1.0)
		"cache":
			e.t = randf_range(2.5, 4.5) - noon * 1.6
			if ready_to_take(f): F.put(FX.STAR, p + Vector3(0, 0.6, 0), Vector3.ZERO, 0.7, 0.05, 0.3, Color("#ffe8a0"), 0.9, 0.0, 0.0, 0.8)
		"tablet":
			e.t = randf_range(1.6, 3.0) - noon
			F.put(FX.STAR, p + Vector3(randf_range(-0.2, 0.2), 1.6, randf_range(-0.2, 0.2)), Vector3.ZERO, 0.7, 0.04, 0.26, Color("#d8f4ff"), 0.9, 0.0, 0.0, 0.8)
		"wall":
			e.t = randf_range(0.9, 1.6)
			if not state().has(f.id):
				var from := p + forward(f) * 0.1 + Vector3(0, 0.7, 0)
				for i in 3: F.put(FX.PUFF, from, forward(f) * randf_range(0.7, 1.4) + Vector3(randf_range(-0.2, 0.2), randf_range(0.1, 0.6), randf_range(-0.2, 0.2)), randf_range(1.2, 1.9), 0.08, randf_range(0.3, 0.5), world.dust_color(p).lightened(0.3), 0.0, -0.1, 1.2)
		"nest":
			e.t = randf_range(0.7, 1.5)
			F.put(FX.LEAF, p + Vector3(randf_range(-1.6, 1.6), randf_range(1.5, 3.2), randf_range(-1.6, 1.6)), Wind.at(p) * 0.2 + Vector3(0, -0.45, 0), 3.0, 0.14, 0.12, Color("#f4f2ec"), 0.0, -0.1, 0.6, randf_range(-2, 2), 1.0, randf() * TAU)
		"bloom":
			e.t = 0.14
			F.put(FX.GLOW, p + Vector3(randf_range(-0.9, 0.9), randf_range(0.2, 1.5), randf_range(-0.9, 0.9)), Vector3(0, randf_range(0.15, 0.55), 0), randf_range(1.6, 2.6), 0.09, 0.03, Color("#a8e4ff"), 0.95)
			if randf() < 0.2: F.put(FX.GLOW, p + Vector3(0, 1.3, 0), Vector3.ZERO, 1.6, 0.6, 0.95, Color("#7cbcff"), 0.55)
		"eddy":
			e.t = 0.75
			if ready_to_take(f): F.ripple(p + Vector3(randf_range(-0.4, 0.4), 0, randf_range(-0.4, 0.4)), 0.8); if randf() < 0.18: F.splash(p, 0.35)
		"ore":
			e.t = randf_range(1.0, 2.2) - noon * 0.6
			if ready_to_take(f): F.put(FX.STAR, p + Vector3(randf_range(-0.6, 0.6), randf_range(0.5, 1.1), randf_range(-0.6, 0.6)), Vector3.ZERO, 0.55, 0.04, 0.3, Color("#ffd080"), 0.9, 0.0, 0.0, 1.2)
		"lamps":
			e.t = 0.12
			var spots := lamp_spots(f)
			for i in 3:
				if e.burn[i]: F.put(FX.GLOW, spots[i] + Vector3(0, 1.38, 0), Vector3(0, 0.12, 0), 0.5, 0.22, 0.1, Color("#ffc060"), 0.9)

# ---- using them ----
## What can be done from where the Warden stands, or {}.
func near(p: Vector3) -> Dictionary:
	var there: Dictionary = ruins.near(p)
	if not there.is_empty(): return there
	var best := {}; var bd := 1e9
	for f in list():
		if absf(p.x - f.x) > 9.0 or absf(p.z - f.z) > 9.0: continue
		var at := spot(f); var d := Vector2(p.x - at.x, p.z - at.z).length()
		if f.kind == "lamps": for q in lamp_spots(f): d = minf(d, Vector2(p.x - q.x, p.z - q.z).length())
		if d > float(REACH[f.kind]) or d >= bd or f.kind != "eddy" and absf(p.y - at.y) > 2.2: continue
		var hint: String = data().kinds[f.kind].word
		if f.kind == "lamps" and state().has(f.id): hint = "Rest"
		elif f.kind == "bloom" and not Game.is_night(): continue
		elif f.kind != "tablet" and not ready_to_take(f): continue
		bd = d; best = {"k": "find", "v": f, "hint": hint}
	return best

## A companion big enough to move a stone, standing by.
func heavy_beside() -> bool:
	var c := main.player.companion
	if c == null or not is_instance_valid(c) or c.dead or c.global_position.distance_to(main.player.global_position) > 14.0: return false
	return float(DB.beasts[c.data.id].visual.size) >= 1.3

func use(f: Dictionary) -> void:
	if f.has("act"): ruins.use(f); return
	var p := spot(f); var pl := main.player
	var k: Dictionary = data().kinds[f.kind]
	if f.kind == "tablet": _read(f); return
	if f.kind == "lamps" and state().has(f.id): _camp_at(f); return
	if not ready_to_take(f) or f.kind == "bloom" and not Game.is_night(): return
	if f.kind == "wall" and not heavy_beside():
		Game.toast.emit("The stone will not budge. A big companion at your side could shift it.", Color("#ffd0a0")); Sfx.play("dud", 1.0, -8); return
	if f.kind == "ore" and Game.count("pick") < 1:
		Game.toast.emit("You need a %s" % DB.item_name("pick"), Color("#ffc0a0")); return
	var face := p - pl.global_position
	if Vector2(face.x, face.z).length() > 0.2: pl.yaw = atan2(-face.x, -face.z)
	pl.tool_in_hand = "tool_pick" if f.kind in ["ore", "cache"] else ""
	pl.gesture(k.gesture)
	Sfx.play(k.sound, 1.0, -7)
	match f.kind:
		"wall":
			var from := stone_spot(f)
			var to := ground(from + aside(f) * 1.9); _solids[f.id][0] = to; world.solids_moved()
			FX.one.dust(from + Vector3(0, 0.2, 0), world.dust_color(from), 10, 0.6, 1.4); FX.one.quake(from, 0.25); Sfx.play("mine", 0.7, -8)
			if live.has(f.id):
				var e: Dictionary = live[f.id]
				var tw := (e.stone as Node3D).create_tween().set_trans(Tween.TRANS_QUAD)
				tw.tween_property(e.stone, "position", to, 0.9)
				if not world.headless: (e.box as MeshInstance3D).mesh = world.prop_mesh("strongbox_open")
		"chest":
			if live.has(f.id) and not world.headless: (live[f.id].box as MeshInstance3D).mesh = world.prop_mesh("strongbox_open")
		"nest": _lure(f)
		"eddy": FX.one.splash(p, 0.7)
		"ore": FX.one.chips(p + Vector3(0, 0.8, 0), "stone", (pl.global_position - p).normalized())
		"cache": FX.one.dust(p, world.dust_color(p), 8, 0.5, 1.2)
		"lamps": _kindle(f); return
	_take(f, p)

## The loot and the lesson of a find, once per visit.
func _take(f: Dictionary, p: Vector3) -> void:
	var had: Dictionary = state(); var first := not had.has(f.id); var b := band(f)
	had[f.id] = int(Game.P.day)
	var loot := {}
	if data().loot.has(f.kind): loot = (data().loot[f.kind][b] as Dictionary).duplicate()
	if f.kind == "wall" and b > 0: var c: String = data().charm[f.land]; loot[c] = int(loot.get(c, 0)) + 1
	var line := PackedStringArray([str(f.name)])
	for i in loot: Game.give(i, int(loot[i]), true); line.append("%d %s" % [int(loot[i]), DB.item_name(i)])
	var xp := 30 + int(f.lvl[0]) * 7
	if repeat_days(f) == 0: xp *= 2
	elif not first: xp /= 3
	Game.gain_xp(xp); line.append("%d XP" % xp)
	Game.toast.emit("  ·  ".join(line), Color("#ffe6a0"))
	FX.one.burst(p + Vector3(0, 0.8, 0), Color("#ffe8a0"), 16, 1.1, 0.9); FX.one.ring(p, Color("#ffe8a0"), 1.6, 0.6)
	if first: Game.journal.emit("secret", f.id, 1, {}); Sfx.play("quest", 1.1, -11)
	if live.has(f.id): _state_of(live[f.id])
	Game.save()

## One page of the island's past and a word on where something else lies. It pays once and can always be read again.
func _read(f: Dictionary) -> void:
	var t: Dictionary = data().tablets[f.id]
	var p := spot(f); var face := p - main.player.global_position; main.player.yaw = atan2(-face.x, -face.z); main.player.gesture("point"); Sfx.play("open", 0.9, -8)
	if not state().has(f.id): _take(f, p)
	main.player.busy = true; main.hud.visible = false
	main.dialog.say(str(f.name), str(t.page) + "\n\n" + str(t.hint), [["Done"]])

## The lamps catch one after another; once all three burn they stay lit.
func _kindle(f: Dictionary) -> void:
	var spots := lamp_spots(f)
	for i in 3:
		var light := func():
			if not live.has(f.id): return
			var e: Dictionary = live[f.id]; e.burn[i] = true
			if not world.headless: (e.lamps[i] as MeshInstance3D).material_override = world.prop_mat("solid")
			FX.one.burst(spots[i] + Vector3(0, 1.4, 0), Color("#ffc060"), 12, 0.7, 0.8); Sfx.play("good", 0.8 + 0.15 * i, -10)
		FX.one.after(0.15 + 0.55 * i, light)
	# the lamps are counted as lit at once, so that walking off half way loses nothing
	_take(f, spots[1])
	FX.one.after(1.9, func():
		drop(f.id); _t = 0.0
		Game.toast.emit("The lamps will stay lit. You can rest here.", Color("#ffd8a0")))

func _camp_at(f: Dictionary) -> void:
	main.player.busy = true; main.hud.visible = false
	main.dialog.say(str(f.name), "The three lamps are burning. It is warm enough to sleep here.", [["Rest", main._rest.bind({"id": "lamps"})], ["Leave"]])

## The feathers are a token, and something rare of this ground comes to see who has been at the nest.
func _lure(f: Dictionary) -> void:
	if not Net.is_authority(): return
	var z := Atlas.at(f.x, f.z)
	var kinds: Array = z.rare if not z.rare.is_empty() else z.beasts
	if kinds.is_empty(): return
	var at := spot(f)
	for i in 24:
		var a := randf() * TAU; var q := at + Vector3(cos(a), 0, sin(a)) * randf_range(18.0, 30.0)
		q.y = world.height_at(q.x, q.z)
		if q.y < 0.5 or world.normal_at(q.x, q.z).y < 0.8 or absf(q.y - at.y) > 12.0: continue
		var lv := randi_range(int(z.levels[0]), maxi(int(z.levels[0]), int(z.levels[1])))
		var b := world.eco.spawn(kinds[randi() % kinds.size()], lv, q)
		Sfx.voice(b, -4.0, 0.9)
		Game.toast.emit("Something rare has heard you", Color("#d8c0ff"))
		return
