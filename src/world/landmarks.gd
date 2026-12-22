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
	for p in l.get("parts", []):
		var hub := Node3D.new(); at.add_child(hub); hub.position = Vector3(p.at[0], p.at[1], p.at[2]); hub.scale = Vector3.ONE * float(p.get("scale", 1.0))
		var m := _instance(_mesh(p.mesh), world.prop_mat("land"), 0.0, 520.0, hub); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var ax: Array = p.get("axis", [0, 1, 0])
		_parts.append({"node": m, "anim": p.anim, "axis": Vector3(ax[0], ax[1], ax[2]).normalized(), "speed": float(p.get("speed", 1.0)), "amp": float(p.get("amp", 0.3)), "seed": randf() * 10.0})

## a ribbon of water down the face of a scarp, found by walking the baked ground from the lip outwards
func _fall(f: Dictionary) -> void:
	var dir := Vector3(f.dir[0], 0, f.dir[1]).normalized(); var side := Vector3(-dir.z, 0, dir.x); var w: float = f.width
	var lip := Vector3(f.x, 0, f.z); var top := world.height_at(f.x, f.z)
	var low := top; var far_u := 0.0
	for i in 40:
		var q: Vector3 = lip + dir * (i * 0.6); var h := world.height_at(q.x, q.z)
		if h < low - 0.05: low = h; far_u = i * 0.6
	var pts: Array[Vector3] = []; var u := 0.0; var steps := 16
	for i in steps + 1:
		var y := lerpf(top + 0.3, low + 0.25, pow(float(i) / steps, 1.0))
		var reach := u   # the outermost ground at this height, across the width of the fall
		for k in [-0.45, 0.0, 0.45]:
			var s := 0.0
			while s < far_u + 1.0:
				var q: Vector3 = lip + dir * s + side * (w * k)
				if world.height_at(q.x, q.z) >= y - 0.4: reach = maxf(reach, s)
				s += 0.4
		u = maxf(reach, u + 0.12)
		var p: Vector3 = lip + dir * (u + 1.5 + 0.8 * float(i) / steps); p.y = y; pts.append(p)
	pts.push_front(lip - dir * 2.5 + Vector3(0, top + 0.25, 0))
	var foot: Vector3 = pts[-1] + dir * 1.2; foot.y = world.height_at(foot.x, foot.z) + 0.12
	var frozen: bool = f.get("frozen", false)
	var mat := ShaderMaterial.new(); mat.shader = load("res://shaders/fall.gdshader"); mat.set_shader_parameter("frozen", 1.0 if frozen else 0.0); mat.set_shader_parameter("noise_tex", world._tex.noise); _foam.append(mat)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var run := 0.0; var across := 6
	var row := func(i: int, run_: float) -> Array:
		var out := []; var wide := w * (0.85 + 0.35 * float(i) / pts.size())
		for a in across + 1:
			var k := float(a) / across - 0.5
			var bulge := dir * (cos(k * PI) * 0.7 + (sin(a * 2.3 + i * 0.7) * 0.35 if frozen else 0.0))
			out.append([pts[i] + side * (k * wide) + bulge, Vector2(k + 0.5, run_)])
		return out
	var prev: Array = row.call(0, 0.0)
	for i in range(1, pts.size()):
		run += pts[i].distance_to(pts[i - 1]); var cur: Array = row.call(i, run)
		for a in across:
			for v in [prev[a], prev[a + 1], cur[a + 1], prev[a], cur[a + 1], cur[a]]: st.set_uv(v[1]); st.add_vertex(v[0])
		prev = cur
	st.generate_normals()
	var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 700.0; add_child(mi)
	if frozen: return
	# the pool it has worn, with foam where the water lands
	var disc := SurfaceTool.new(); disc.begin(Mesh.PRIMITIVE_TRIANGLES); var R := w * 1.45; var c := foot + dir * (w * 0.45)
	var ring := func(a: float, r: float) -> Vector3:
		var p: Vector3 = c + (dir * cos(a) + side * sin(a)) * r * (1.0 + 0.12 * sin(a * 3.0 + w)); p.y = maxf(c.y, world.height_at(p.x, p.z) + 0.07); return p
	for i in 24:
		var a := i * TAU / 24.0; var b := (i + 1) * TAU / 24.0
		for k in [[0.0, 0.55], [0.55, 1.0]]:
			var q := [[ring.call(a, R * k[0]), k[0], i / 24.0], [ring.call(a, R * k[1]), k[1], i / 24.0], [ring.call(b, R * k[1]), k[1], (i + 1) / 24.0], [ring.call(b, R * k[0]), k[0], (i + 1) / 24.0]]
			for n in [0, 1, 2, 0, 2, 3]: disc.set_uv(Vector2(q[n][2], q[n][1])); disc.add_vertex(q[n][0])
	disc.generate_normals()
	var pm := ShaderMaterial.new(); pm.shader = load("res://shaders/fall.gdshader"); pm.set_shader_parameter("pool", 1.0); pm.set_shader_parameter("noise_tex", world._tex.noise)
	var pool := MeshInstance3D.new(); pool.mesh = disc.commit(); pool.material_override = pm; pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pool.visibility_range_end = 400.0; add_child(pool)
	for k in 9:   # wet stones round the rim, open towards the fall
		var a := (k - 4) * 0.55; var p: Vector3 = ring.call(a, R * 1.02); p.y -= 0.35
		var s := world.place_static("rock_a", p, k * 2.3, 0.55 + 0.25 * (k % 3), self); s.material_override = world.prop_mat("rocknear"); s.visibility_range_end = 150.0
	var spray := CPUParticles3D.new(); spray.amount = [14, 24, 36][Game.quality]; spray.lifetime = 1.3; spray.preprocess = 1.0; spray.position = foot + Vector3(0, 0.2, 0)
	spray.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; spray.emission_box_extents = Vector3(w * 0.5, 0.1, w * 0.3); spray.direction = Vector3.UP; spray.spread = 35.0; spray.initial_velocity_min = 1.0; spray.initial_velocity_max = 3.2; spray.gravity = Vector3(0, -3.5, 0); spray.scale_amount_min = 0.5; spray.scale_amount_max = 1.6
	var quad := QuadMesh.new(); quad.size = Vector2(0.9, 0.9); var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/spray.gdshader"); quad.material = sm; spray.mesh = quad; spray.visibility_range_end = 160.0; spray.visibility_aabb = AABB(Vector3(-8, -2, -8), Vector3(16, 8, 16)); add_child(spray)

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
