class_name Meadow extends Node3D
## Grass around the Warden in three layers: dense broad blades close by, light tufts further out, and drifts of small flowers.

var layers: Array = []         # MultiMesh of each layer, nearest first
var _ling: MultiMeshInstance3D  # heather tufts, drawn only about the storm heights
var _r := RandomNumberGenerator.new()
var _bare := true
var _keep: Array = []      # how many each layer holds when nothing thins it
var _walled := 1.0         # share of the blades drawn: the turf inside Hearthwall is walked on
const WAKE := 7
var _wake := PackedVector4Array()   # where the runner has just been: x, z, half width, strength
var _wake_t := 0.0

func build(W: World) -> void:
	_r.seed = 4
	var Q: int = Game.quality
	#       mesh                          how many                 width of the square
	_layer(W, _tuft(6, true, 0.038), [1000, 4300, 8600][Q], [14.0, 21.5, 27.5][Q], 0.0)
	_layer(W, _tuft(6, false, 0.053), [2600, 5500, 12500][Q], [38.0, 52.0, 72.0][Q], 0.0)
	_layer(W, _flower(), [260, 900, 2200][Q], [24.0, 34.0, 46.0][Q], 1.0)
	_layer(W, _heather(), [700, 1500, 2800][Q], [18.0, 25.0, 34.0][Q], 2.0); _ling = get_child(get_child_count() - 1)

## Presses the grass down in up to four circles (centre and radius).
func mow(spots: PackedVector4Array) -> void:
	spots.resize(4)
	for mm in get_children():
		if mm is MultiMeshInstance3D: mm.material_override.set_shader_parameter("mown", spots)

## A dark pool in the grass under the nearest beasts, so that they stand in the meadow and not on it.
## The grass the runner parted stays parted for a moment and closes behind.
func _trail(dt: float) -> void:
	if _wake.is_empty(): _wake.resize(WAKE)
	var pl: Player = Game.world.main.player; var live := false
	for i in WAKE: _wake[i].w = move_toward(_wake[i].w, 0.0, dt * 1.15); live = live or _wake[i].w > 0.0
	_wake_t -= dt
	if _wake_t <= 0.0 and pl.speed_now > 3.5 and pl.grounded:
		_wake_t = 0.11
		for i in range(WAKE - 1, 0, -1): _wake[i] = _wake[i - 1]
		var p := pl.global_position - pl.vel.normalized() * 0.6; _wake[0] = Vector4(p.x, p.z, 1.5 if pl.riding else 0.85, clampf((pl.speed_now - 3.0) / 4.0, 0.3, 1.0)); live = true
	elif not live: return
	for mm in get_children(): mm.material_override.set_shader_parameter("wake", _wake)

func _process(dt: float) -> void:
	if Game.world == null or Game.world.eco == null or Game.world.main.player == null: return
	_trail(dt)
	var at: Vector3 = Game.world.main.player.global_position; var near: Array = []
	var f := lerpf(0.5, 1.0, smoothstep(34.0, 48.0, Vector2(at.x, at.z - 360.0).length())); var t := Towns.at(at.x, at.z, 12.0)
	if not t.is_empty() and t.r > 40.0: f = lerpf(0.5, 1.0, smoothstep(t.r - 14.0, t.r + 12.0, Vector2(at.x - t.x, at.z - t.z).length()))      # mostly street there
	_share(f)
	_ling.visible = [Vector2.ZERO, Vector2(22, 0), Vector2(-22, 0), Vector2(0, 22), Vector2(0, -22)].any(func(d): return Game.world.biome_at(at.x + d.x, at.z + d.y) == "stormcrest")
	for b in Game.world.eco.beasts:
		if is_instance_valid(b) and b.model and b.is_inside_tree():
			var d: float = b.global_position.distance_squared_to(at)
			if d < 420.0: near.append([d, b])
	if near.size() > 6: near.sort_custom(func(u, v): return u[0] < v[0])
	var spots := PackedVector4Array()
	for q in near.slice(0, 6):
		var p: Vector3 = q[1].global_position; var up := clampf(1.0 - (p.y - Game.world.height_at(p.x, p.z)) * 0.45, 0.0, 1.0); spots.append(Vector4(p.x, p.y, p.z, (q[1].model.radius() * 1.25 + 0.30) * up))
	if spots.is_empty() and _bare: return
	_bare = spots.is_empty(); spots.resize(6)
	for mm in get_children(): mm.material_override.set_shader_parameter("shade", spots)

## Thins the meadow on a device that struggles.
func thin() -> void:
	for i in layers.size(): _keep[i] = maxi(200, _keep[i] * 2 / 3)
	_share(_walled, true)

func _share(f: float, force := false) -> void:
	if not force and absf(f - _walled) < 0.02: return
	_walled = f
	for i in layers.size(): layers[i].visible_instance_count = int(_keep[i] * (f if i < 2 else 1.0))

func _layer(W: World, mesh: Mesh, n: int, a: float, bloom: float) -> void:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mesh; mm.instance_count = n
	var side := int(ceil(sqrt(n))); var ord := range(n)
	for i in range(n - 1, 0, -1): var j := _r.randi() % (i + 1); var o: int = ord[i]; ord[i] = ord[j]; ord[j] = o
	for i in n:
		var at := Vector3(((i % side) + _r.randf()) * a / side - a / 2, 0, ((i / side) + _r.randf()) * a / side - a / 2)
		mm.set_instance_transform(ord[i], Transform3D(Basis(Vector3.UP, _r.randf() * TAU).scaled(Vector3.ONE * _r.randf_range(0.8, 1.3)), at))
	var mat: ShaderMaterial = W._mat("grass")
	if Game.quality == 0:      # the smallest devices skip shadows on the blades
		var s := Shader.new(); s.code = mat.shader.code.replace("specular_disabled;", "specular_disabled, shadows_disabled;"); mat.shader = s; for k in W._tex: mat.set_shader_parameter(k + "_tex", W._tex[k])
	mat.set_shader_parameter("area", a); mat.set_shader_parameter("bloom", bloom)
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-2000, -50, -2000), Vector3(4000, 400, 4000)); add_child(mi); layers.append(mm); _keep.append(n)

func _mesh(P: PackedVector3Array, N: PackedVector3Array, U: PackedVector2Array, C: PackedColorArray) -> Mesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = P; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_COLOR] = C
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m

## Blades that spring from one root and arch outwards; fine ones have a knee, coarse ones are a single triangle.
func _tuft(n: int, fine: bool, w: float) -> Mesh:
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var C := PackedColorArray()
	for i in n:
		var a := i * 2.4 + _r.randf_range(-0.4, 0.4); var out := Vector3(cos(a), 0, sin(a)); var spread := 0.05 + 0.24 * sqrt(float(i) / n) if fine else 0.10 + 0.42 * sqrt(float(i) / n)
		var h := (0.62 if i < 3 else 0.46) * _r.randf_range(0.82, 1.18) * (1.0 if fine else 0.86); var lean := h * _r.randf_range(0.16, 0.52); var hw := w * 0.5 * _r.randf_range(0.8, 1.2)
		var b := out * spread; var knee := b + out * lean * 0.26 + Vector3(0, h * 0.60, 0); var tip := b + out * lean + Vector3(0, h, 0); var c := Color(_r.randf(), 0, 0)
		var g0 := (knee - b).normalized(); var g1 := (tip - knee).normalized(); var gm := (g0 + g1).normalized()
		var put := func(p: Vector3, g: Vector3, s: float, u: float) -> void: P.append(p); N.append(g); U.append(Vector2(s, u)); C.append(c)
		if fine and i >= 4:       # the two short outer blades are one stiff triangle: nobody sees their missing knee
			g0 = (tip - b).normalized()
			for q in [[b, g0, -hw * 1.25, 0.0], [tip, g0, 0.0, 1.0], [b, g0, hw * 1.25, 0.0]]: put.call(q[0], q[1], q[2], q[3])
		elif fine:
			for q in [[b, g0, -hw * 0.8, 0.0], [knee, gm, -hw, 0.55], [b, g0, hw * 0.8, 0.0], [b, g0, hw * 0.8, 0.0], [knee, gm, -hw, 0.55], [knee, gm, hw, 0.55], [knee, gm, -hw, 0.55], [tip, g1, 0.0, 1.0], [knee, gm, hw, 0.55]]: put.call(q[0], q[1], q[2], q[3])
		else:
			for q in [[b, g0, -hw, 0.30], [tip, g1, 0.0, 1.0], [b, g0, hw, 0.30]]: put.call(q[0], q[1], q[2], q[3])
	return _mesh(P, N, U, C)

## A thin stalk with five petals around a gold heart, and a second smaller bloom beside it.
func _flower() -> Mesh:
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var C := PackedColorArray()
	for e in 2:
		var off := Vector3(0.10, 0, 0.05) * e; var h := 0.46 - 0.12 * e; var r := 0.072 - 0.014 * e; var top := off * 1.6 + Vector3(0.03, h, 0.02); var c := Color(0.4, 0, 0)
		for q in [[off, -0.008, 0.2], [top, 0.0, 0.7], [off, 0.008, 0.2]]: P.append(q[0]); N.append(Vector3.UP); U.append(Vector2(q[1], q[2])); C.append(c)
		var t := Basis(Vector3(0.6, 0, 0.8).normalized(), 0.42 * (1 - 2 * e))
		for k in 5:
			var a := k * TAU / 5.0 + e; var d := t * Vector3(cos(a), 0, sin(a)); var s := t * Vector3(-sin(a), 0, cos(a)); var up := t * Vector3.UP
			for q in [[top, 0.0], [top + d * r + s * r * 0.50 + up * r * 0.25, 1.0], [top + d * r - s * r * 0.50 + up * r * 0.25, 1.0]]: P.append(q[0]); N.append(Vector3.UP); U.append(Vector2(0, 0.8)); C.append(Color(0.5, 1.0, q[1]))
		for q in [Vector3(-0.024, 0.012, -0.016), Vector3(0.026, 0.012, -0.010), Vector3(0.0, 0.012, 0.028)]: P.append(top + t * (q * (r / 0.072)) + t * Vector3.UP * 0.006); N.append(Vector3.UP); U.append(Vector2(0, 0.8)); C.append(Color(0.5, 0.5, 0))
	return _mesh(P, N, U, C)

## A low cushion of heather: soft sprigs that bow a little, each hung with tiny bells.
func _heather() -> Mesh:
	var P := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var C := PackedColorArray()
	for i in 5:
		var a := i * 2.4; var out := Vector3(cos(a), 0, sin(a)); var q := sqrt((i + 0.5) / 5.0); var b := out * 0.20 * q; var h := (0.34 - 0.12 * q) * _r.randf_range(0.85, 1.2)
		var tip := b + out * 0.11 * q + Vector3(0, h, 0)
		var tone := _r.randf()
		for v in [[b, -0.009, 0.0], [b, 0.009, 0.0], [tip, 0.0, 0.55]]: P.append(v[0]); N.append(Vector3.UP); U.append(Vector2(v[1], v[2])); C.append(Color(tone, 0, 0))
		for k in 7:
			var t := 0.42 + 0.10 * k; var p := b.lerp(tip, t) + Vector3(_r.randf_range(-0.035, 0.035), _r.randf_range(-0.012, 0.012), _r.randf_range(-0.035, 0.035)); var w := _r.randf_range(0.015, 0.022) * (1.1 - 0.05 * k)
			var c := Color(clampf(tone * 0.4 + 0.09 * k + _r.randf() * 0.2, 0.0, 1.0), 0, 0)
			for v in [[p + Vector3(0, w * 2.2, 0), 0.0], [p, -w], [p, w]]: P.append(v[0]); N.append(Vector3.UP); U.append(Vector2(v[1], 0.85)); C.append(c)
	return _mesh(P, N, U, C)
