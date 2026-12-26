class_name WindLines extends MultiMeshInstance3D
## A few painted strokes that ride the gust fronts past the Warden: one draw call, at most eight at once.

const COUNT := 8
const SEGMENTS := 40
# region: [colour, kind]; the rest get the pale default
const LOOKS := {"sunscar_dunes": [Color("#fbe6b4"), 0.0], "frostveil": [Color("#ffffff"), 1.0], "cinderlands": [Color("#ffd2a8"), 2.0], "gloomfen": [Color("#dfe8c8"), 0.0]}
var _mat: ShaderMaterial
var _clock := 1.0
var _due := 0.5
var _next := 0

func _ready() -> void:
	var v := PackedVector3Array(); var ix := PackedInt32Array()
	for i in SEGMENTS + 1:
		for s in [-1.0, 1.0]: v.append(Vector3(float(i) / SEGMENTS, s, 0.0))
		if i < SEGMENTS: var a := i * 2; ix.append_array([a, a + 1, a + 2, a + 1, a + 3, a + 2])
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = v; A[Mesh.ARRAY_INDEX] = ix
	var strip := ArrayMesh.new(); strip.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
	multimesh = MultiMesh.new(); multimesh.transform_format = MultiMesh.TRANSFORM_3D; multimesh.use_colors = true; multimesh.use_custom_data = true; multimesh.mesh = strip; multimesh.instance_count = COUNT
	for i in COUNT: multimesh.set_instance_custom_data(i, Color(-99, 1, 0, 0))
	_mat = ShaderMaterial.new(); _mat.shader = load("res://shaders/wind_line.gdshader"); material_override = _mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 900, 8000))

## How many strokes the air deserves where the Warden is.
func wanted(W: World, pl: Player) -> int:
	if Game.biome == "hollow_deep" or pl.swimming: return 0
	var at := pl.global_position; var n := 2.6
	var around := (W.height_at(at.x - 40, at.z) + W.height_at(at.x + 40, at.z) + W.height_at(at.x, at.z - 40) + W.height_at(at.x, at.z + 40)) * 0.25
	if at.y - around > 3.0: n += 2.0                                              # a ridge or a brow
	if Game.biome in ["sunscar_dunes", "stormcrest", "frostveil"]: n += 1.5
	if W.props_around(at, 14.0).size() < 3: n += 1.0                              # open meadow
	if pl.gliding or pl.speed_now > 7.0: n += 3.0
	n *= clampf(0.5 + 0.5 * Wind.strength, 0.7, 1.6)
	if Game.quality == 0: n *= 0.6
	return clampi(int(round(n)), 0, COUNT)

func _process(dt: float) -> void:
	_clock += dt
	if _clock > 3000.0: _clock = 1.0; for i in COUNT: multimesh.set_instance_custom_data(i, Color(-99, 1, 0, 0))
	_mat.set_shader_parameter("now", _clock)
	var W: World = Game.world
	if W == null or W.main == null or W.main.player == null: return
	_due -= dt
	if _due > 0.0: return
	var pl: Player = W.main.player; var n := wanted(W, pl)
	var life := 2.8 / sqrt(clampf(Wind.strength, 0.6, 2.4))
	if n == 0: _due = 1.0; return
	_due = life / n * randf_range(0.7, 1.3)
	_spawn(W, pl, life * randf_range(0.85, 1.2))

func _spawn(W: World, pl: Player, life: float) -> void:
	var cam: Camera3D = pl.cam; var fwd := -cam.global_basis.z; fwd.y = 0.0; fwd = fwd.normalized(); var right := Vector3(-fwd.z, 0, fwd.x)
	# the strongest of a few places in view: strokes ride the fronts that bend the grass
	var best := Vector3.ZERO; var most := -1.0
	for i in 4:
		var p := cam.global_position + fwd * randf_range(7.0, 22.0) + right * randf_range(-10.0, 10.0)
		var g := Wind.gust(p.x, p.z) + randf() * 0.15
		if g > most: most = g; best = p
	var dir := Vector3(Wind.dir.x, 0, Wind.dir.y)
	# a stroke seen end on is only a blot: lay it a little across the view, still going the wind's way
	var lean := dir.dot(fwd)
	if absf(lean) > 0.6: dir = (dir + right * (1.0 if dir.dot(right) >= 0.0 else -1.0) * (absf(lean) - 0.6) * 2.2).normalized()
	var side := Vector3(-dir.z, 0, dir.x)
	var long := randf_range(4.0, 7.5) * (1.25 if pl.gliding else 1.0); var curl := randf_range(0.38, 0.75)
	best -= dir * long * 0.6
	var floor_ := maxf(W.height_at(best.x, best.z), 0.0)
	best.y = floor_ + (randf_range(2.5, 8.0) if randf() < 0.3 else randf_range(0.9, 3.2))
	if pl.gliding: best.y = pl.global_position.y + randf_range(-2.5, 3.0)
	var look: Array = LOOKS.get(Game.biome, [Color("#fffdf2"), 0.0])
	var c: Color = look[0]; c.a = 0.55 if Game.is_night() else 0.85
	var i := _next; _next = (_next + 1) % COUNT
	multimesh.set_instance_transform(i, Transform3D(Basis(dir * long, Vector3.UP * curl, side * randf_range(0.15, 0.5)), best))
	multimesh.set_instance_color(i, c); multimesh.set_instance_custom_data(i, Color(_clock, life, randf(), look[1]))
