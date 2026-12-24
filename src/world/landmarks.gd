class_name Landmarks extends Node3D
## Set pieces worth walking to (data/landmarks.json): baked near and far meshes, moving parts, waterfalls.
## The data side is static and safe headless: clearing the scatter under a footprint and collision circles.

const NEAR_RANGE := 90.0
static var _data := {}
static func data() -> Dictionary:
	if _data.is_empty(): _data = JSON.parse_string(FileAccess.get_file_as_string("res://data/landmarks.json"))
	return _data
static func list() -> Array: return data().landmarks
static func by_id(id: String) -> Dictionary:
	for l in list(): if l.id == id: return l
	return {}
## is this spot under a set piece (so nothing else may grow there)
static func covers(x: float, z: float, margin := 0.0) -> bool:
	for l in list():
		var dx: float = x - l.x; var dz: float = z - l.z; var r: float = l.clear + margin
		if dx * dx + dz * dz < r * r: return true
	return false
## the set piece whose doorstep p is on, or "" (first visits)
static func near(p: Vector3, extra := 5.0) -> String:
	for l in list(): if Vector2(p.x - l.x, p.z - l.z).length() < float(l.clear) + extra: return l.id
	return ""
static func base_y(w: World, l: Dictionary) -> float: return float(l.base) if l.has("base") else w.height_at(l.x, l.z) - 0.1
static func solids(w: World) -> Array:
	var out := []
	for l in list():
		var y := base_y(w, l); var b := Basis(Vector3.UP, l.yaw).scaled(Vector3.ONE * l.scale)
		for s in l.solids:
			var p: Vector3 = Vector3(l.x, y, l.z) + b * Vector3(s[0], 0, s[1])
			out.append([p, float(s[2]) * float(l.scale)])
	return out

var world: World
var _parts := []      # {node, anim, axis, speed, amp, rest}
var _wet: ShaderMaterial
var _foam: Array[ShaderMaterial] = []
var _t := 0.0

func build(w: World) -> void:
	world = w
	for l in list(): _place(l)
	for f in data().falls: _fall(f)

func _mesh(n: String) -> Mesh: return world.prop_mesh(n)
func _instance(mesh: Mesh, mat: Material, begin: float, end: float, parent: Node) -> MeshInstance3D:
	var m := MeshInstance3D.new(); m.mesh = mesh; m.material_override = mat; m.visibility_range_begin = begin; m.visibility_range_end = end; parent.add_child(m); return m
func _place(l: Dictionary) -> void:
	var at := Node3D.new(); add_child(at); at.name = l.id
	at.position = Vector3(l.x, base_y(world, l), l.z); at.rotation.y = l.yaw; at.scale = Vector3.ONE * l.scale
	_instance(_mesh(l.mesh), world.prop_mat("land"), 0.0, NEAR_RANGE, at)
	var far := _instance(_mesh(l.mesh + "_far"), world.prop_mat("landfar"), NEAR_RANGE, 0.0, at); far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if l.has("beacon"): _beacon(at.position, l.beacon)
	for p in l.get("parts", []):
		var hub := Node3D.new(); at.add_child(hub); hub.position = Vector3(p.at[0], p.at[1], p.at[2]); hub.scale = Vector3.ONE * float(p.get("scale", 1.0))
		var m := _instance(_mesh(p.mesh), world.prop_mat("land"), 0.0, 520.0, hub); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var ax: Array = p.get("axis", [0, 1, 0])
		_parts.append({"node": m, "anim": p.anim, "axis": Vector3(ax[0], ax[1], ax[2]).normalized(), "speed": float(p.get("speed", 1.0)), "amp": float(p.get("amp", 0.3)), "seed": randf() * 10.0})

## A far light above a set piece that hills or a dark wall would hide: it is only there from a distance.
func _beacon(at: Vector3, b: Array) -> void:
	var quad := QuadMesh.new(); quad.size = Vector2(1, 1); quad.center_offset = Vector3(0, 0.5, 0); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/beacon.gdshader")
	sm.set_shader_parameter("tint", Color(b[2])); sm.set_shader_parameter("size", Vector2(b[1], b[0]))
	var mi := MeshInstance3D.new(); mi.mesh = quad; mi.material_override = sm; mi.position = at; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_begin = 45.0; mi.visibility_range_end = 700.0
	mi.custom_aabb = AABB(Vector3(-b[1], 0, -b[1]), Vector3(b[1] * 2.0, b[0], b[1] * 2.0)); add_child(mi)
## A waterfall: three ragged ribbons down the face of a scarp (found by walking the baked ground from the lip
## outwards) into the basin the bake carved for it, with foam, mist, mossy stones and the stream that leaves it.
func _fall(f: Dictionary) -> void:
	var dir := Vector3(f.dir[0], 0, f.dir[1]).normalized(); var side := Vector3(-dir.z, 0, dir.x); var w: float = f.width
	var lip := Vector3(f.x, 0, f.z); var top := world.height_at(f.x, f.z); var frozen: bool = f.get("frozen", false)
	var pool: Dictionary = {}
	for q in world.meta.get("pools", []):
		if q.id == f.id: pool = q
	var low := top; var far_u := 0.0
	for i in 60:
		var q: Vector3 = lip + dir * (i * 0.6); var h := world.height_at(q.x, q.z)
		if not pool.is_empty() and h < pool.y: far_u = i * 0.6; low = pool.y; break
		if h < low - 0.05: low = h; far_u = i * 0.6
		var on: Vector3 = q + dir * 2.4; if pool.is_empty() and top - h > 4.0 and h - world.height_at(on.x, on.z) < 1.2: break     # the foot of the cliff, not the slope below it
	var foot_y := low + (0.25 if pool.is_empty() else -0.15)
	var pts: Array[Vector3] = []; var u := 0.0; var steps := 16
	for i in steps + 1:
		var y := lerpf(top + 0.3, foot_y, float(i) / steps)
		var reach := u   # the outermost ground at this height, across the width of the fall
		for k in [-0.45, 0.0, 0.45]:
			var s := 0.0
			while s < far_u + 1.0:
				var q: Vector3 = lip + dir * s + side * (w * k)
				if world.height_at(q.x, q.z) >= y - 0.4: reach = maxf(reach, s)
				s += 0.4
		u = maxf(reach, u + 0.12)
		var p: Vector3 = lip + dir * (u + 1.2 + 1.0 * pow(float(i) / steps, 2.0)); p.y = y; pts.append(p)
	pts.push_front(lip + dir * 0.4 + Vector3(0, top + 0.45, 0)); pts.push_front(lip - dir * 2.6 + Vector3(0, world.height_at(f.x - dir.x * 2.6, f.z - dir.z * 2.6) + 0.1, 0))
	var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/fall.gdshader"); mat.set_shader_parameter("frozen", 1.0 if frozen else 0.0); mat.set_shader_parameter("noise_tex", world._tex.noise); _foam.append(mat)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# sideways offset, width, forward offset (all in widths / metres), speed, seed
	for r in [[0.0, 0.95, 0.0, 0.55, 0.0], [-0.56, 0.45, 0.5, 0.78, 0.37], [0.64, 0.26, 0.8, 0.40, 0.71]]:
		var row := func(i: int, run_: float) -> Array:
			var out := []; var t := float(i) / (pts.size() - 1); var wide: float = w * r[1] * (0.8 + 0.8 * t * t)
			for a in 5:
				var k := a / 4.0 - 0.5
				var bulge: Vector3 = dir * (cos(k * PI) * 0.6 * r[1] + float(r[2]) * smoothstep(0.05, 0.35, t) + (sin(a * 2.3 + i * 0.7) * 0.3 if frozen else 0.0))
				var drift: float = r[0] * w * (0.35 + 0.65 * smoothstep(0.0, 0.5, t)) + sin(t * 7.0 + r[4] * 20.0) * w * 0.05
				out.append([pts[i] + side * (drift + k * wide) + bulge, Vector2(k + 0.5, run_)])
			return out
		var prev: Array = row.call(0, 0.0); var run := 0.0; st.set_color(Color(r[3], r[4], 0.0 if r[1] > 0.5 else 1.0))
		for i in range(1, pts.size()):
			run += pts[i].distance_to(pts[i - 1]); var cur: Array = row.call(i, run)
			for a in 4:
				for v in [prev[a], prev[a + 1], cur[a + 1], prev[a], cur[a + 1], cur[a]]: st.set_uv(v[1]); st.add_vertex(v[0])
			prev = cur
	st.generate_normals()
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 700.0; add_child(mi)
	# the broken lip: two stones part the water where it leaves the rock
	for k in [[-0.58, 0.2, 1.3], [0.62, -0.4, 1.0], [0.16, -1.7, 0.6]]: _boulder(lip + side * (w * k[0]) + dir * k[1], k[2], k[0] * 7.0, -0.25)
	if frozen or pool.is_empty(): return
	var c := Vector3(pool.x, pool.y, pool.z); var R: float = pool.r; var land: Vector3 = pts[-1] + dir * 0.6; land.y = pool.y
	var rim := func(a: float) -> float: return R * (1.0 + 0.13 * sin(3.0 * a + pool.phase * 2.0) + 0.07 * sin(5.0 * a + pool.phase))
	var water := SurfaceTool.new(); water.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 32:
		var a := i * TAU / 32.0; var b := (i + 1) * TAU / 32.0
		var p: Vector3 = Vector3(cos(a), 0, sin(a)) * float(rim.call(a)) * 1.16; var q: Vector3 = Vector3(cos(b), 0, sin(b)) * float(rim.call(b)) * 1.16
		for v in [Vector3.ZERO, p * 0.5, q * 0.5, p * 0.5, p, q, p * 0.5, q, q * 0.5]: water.set_normal(Vector3.UP); water.add_vertex(c + v)
	var s: Array = pool.stream; var prev := []
	for i in s.size():   # the stream takes over where the pool's surface ends
		var p := Vector3(s[i][0], s[i][2], s[i][1]); var off := Vector2(p.x - c.x, p.z - c.z); var edge: float = rim.call(off.angle()) * 1.14
		if off.length() < edge - 2.5: continue
		if off.length() < edge: var o := off.normalized() * edge; p = Vector3(c.x + o.x, p.y, c.z + o.y)
		var a := Vector2(s[maxi(i - 1, 0)][0], s[maxi(i - 1, 0)][1]); var b := Vector2(s[mini(i + 1, s.size() - 1)][0], s[mini(i + 1, s.size() - 1)][1]); var t := (b - a).normalized()
		var half := Vector3(-t.y, 0, t.x) * (float(s[i][3]) + 0.7); var cur := [p - half, p + half]
		if not prev.is_empty():
			for v in [prev[0], prev[1], cur[1], prev[0], cur[1], cur[0]]: water.set_normal(Vector3.UP); water.add_vertex(v)
		prev = cur
	var wm := MeshInstance3D.new(); wm.mesh = water.commit(); wm.material_override = world.pool_mat; wm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; wm.visibility_range_end = 450.0; add_child(wm)
	# foam where the water lands
	var disc := SurfaceTool.new(); disc.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 20:
		var a := i * TAU / 20.0; var b := (i + 1) * TAU / 20.0
		for v in [[0.0, a, 0.0], [a, a, 1.0], [b, b, 1.0]]:
			var rr: float = v[2]; disc.set_uv(Vector2(float(v[1]) / TAU, rr)); disc.set_normal(Vector3.UP); disc.add_vertex(land + (side * cos(v[1]) * w * 1.5 + dir * sin(v[1]) * w * 1.1) * rr + Vector3(0, 0.05, 0))
	var fm := ShaderMaterial.new(); fm.shader = load("res://shaders/fall.gdshader"); fm.set_shader_parameter("pool", 1.0); fm.set_shader_parameter("noise_tex", world._tex.noise)
	var foam := MeshInstance3D.new(); foam.mesh = disc.commit(); foam.material_override = fm; foam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; foam.visibility_range_end = 300.0; add_child(foam)
	var rng := RandomNumberGenerator.new(); rng.seed = hash(f.id)
	var out_dir := (Vector2(s[mini(4, s.size() - 1)][0], s[mini(4, s.size() - 1)][1]) - Vector2(c.x, c.z)).angle()
	for k in 22:   # stones round the rim, in clusters of a big one and small ones, the outflow left open
		var a := k * TAU / 22.0 + rng.randf_range(-0.1, 0.1)
		if absf(wrapf(a - out_dir, -PI, PI)) < 0.42: continue
		var big := k % 4 == 0; var p: Vector3 = c + Vector3(cos(a), 0, sin(a)) * rim.call(a) * rng.randf_range(0.98, 1.16)
		if world.height_at(p.x, p.z) < pool.y + 3.0: _boulder(p, rng.randf_range(1.1, 1.7) if big else rng.randf_range(0.3, 0.7), rng.randf() * TAU, -0.2)
	for k in [-1.0, 1.0]: _boulder(land + side * (w * 0.85 * k) - dir * 0.6, 1.2 + 0.3 * k, k * 2.0, -0.5)
	for i in range(3, s.size() - 3, 3): _boulder(Vector3(s[i][0] + rng.randf_range(-1, 1) * s[i][3], 0, s[i][1] + rng.randf_range(-1, 1) * s[i][3]), rng.randf_range(0.3, 0.8), rng.randf() * TAU, -0.15)
	_spray(land + Vector3(0, 0.15, 0), Vector2(w * 0.5, w * 0.3), [18, 32, 46][Game.quality], 1.1, 1.3, Vector2(1.2, 3.8), 0.5)
	_spray(land + Vector3(0, 0.5, 0) + dir * 0.5, Vector2(w * 0.6, w * 0.3), [5, 9, 12][Game.quality], 4.0, 3.2, Vector2(0.2, 0.8), 0.24)
	if f.id == "vale_mesa": _rainbow(land + dir * 2.0, dir, w * 1.6)

func _boulder(p: Vector3, sc: float, rot: float, sink: float) -> void:
	if not _wet:
		_wet = world.prop_mat("rocknear").duplicate(); _wet.set_shader_parameter("moss", 1.0)
	p.y = world.height_at(p.x, p.z) + sink * sc
	var s := world.place_static("rock_a" if int(rot * 10.0) % 2 == 0 else "rock_b", p, rot, sc, self); s.material_override = _wet; s.visibility_range_end = 220.0

func _spray(p: Vector3, box: Vector2, n: int, size: float, life: float, vel: Vector2, strength: float) -> void:
	var spray := CPUParticles3D.new(); spray.amount = n; spray.lifetime = life; spray.preprocess = life; spray.position = p
	spray.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; spray.emission_box_extents = Vector3(box.x, 0.1, box.y); spray.direction = Vector3.UP; spray.spread = 35.0; spray.initial_velocity_min = vel.x; spray.initial_velocity_max = vel.y; spray.gravity = Vector3(0, -3.5 if vel.y > 1.0 else 0.0, 0); spray.scale_amount_min = 0.5; spray.scale_amount_max = 1.5
	var quad := QuadMesh.new(); quad.size = Vector2(size, size); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/spray.gdshader"); sm.set_shader_parameter("strength", strength); quad.material = sm; spray.mesh = quad; spray.visibility_range_end = 160.0; spray.visibility_aabb = AABB(Vector3(-8, -2, -8), Vector3(16, 8, 16)); add_child(spray)

func _rainbow(p: Vector3, dir: Vector3, r: float) -> void:
	var quad := QuadMesh.new(); quad.size = Vector2(r * 2.0, r); quad.center_offset = Vector3(0, r * 0.5, 0)
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/rainbow.gdshader"); quad.material = m
	var mi := MeshInstance3D.new(); mi.mesh = quad; mi.position = p; mi.rotation.y = atan2(dir.x, dir.z); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 200.0; add_child(mi)

func _process(dt: float) -> void:
	_t += dt
	for p in _parts:
		var n: MeshInstance3D = p.node
		match p.anim:
			"spin": n.transform = Transform3D(Basis(p.axis, _t * p.speed + p.seed), Vector3.ZERO)
			"swing": n.transform = Transform3D(Basis(p.axis, sin(_t * p.speed * 2.0 + p.seed) * p.amp), Vector3.ZERO)
			"bob": n.transform = Transform3D(Basis(Vector3.UP, _t * 0.15), Vector3.UP * sin(_t * p.speed + p.seed) * p.amp)
			"flicker":   # two or three quick strokes, then quiet
				var k: float = fposmod(_t + p.seed, 4.7)
				n.visible = k < 0.09 or (k > 0.17 and k < 0.22) or (k > 1.9 and k < 1.97)
