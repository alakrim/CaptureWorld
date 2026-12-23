class_name Villager extends Player
## A person of Hearthwall. VillageLife says where they should be and what they do there; this walks
## them over, turns heads when the Warden passes and keeps the hands busy.

const PACE := 1.35
const AWAY := Vector3(1e6, 0, 1e6)      # where a solid waits while its owner is not standing

var look := ""
var home_yaw := 0.0
var route: Array = []          # ground points still to walk
var work := ""                 # what to do on arrival: hammer tend gaze talk feed
var indoors := false
var pulling := false           # both hands at the cart shafts
var speaking := false
var solid: Array = []          # their own entry in World.solids
var _greeted := false
var _idle := 0.0
var _stuck := 0.0
var _umbrella: Node3D
var _skin: Array = []          # [mesh instance, full mesh, lighter stand-in]
var _line: Material
var _lod := -1
static var _stand_ins := {}

func _ready() -> void:
	model = make_human(look, self); yaw = home_yaw
	_line = mat.next_pass
	for q: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): _skin.append([q, q.mesh, _stand_in(q.mesh)])

## The same person with about a quarter of the triangles, for beyond a dozen paces.
static func _stand_in(m: Mesh) -> Mesh:
	if not _stand_ins.has(m):
		var a := m.surface_get_arrays(0); var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a); im.generate_lods(25.0, 60.0, [])
		var n := im.get_surface_lod_count(0)
		if n > 1:
			a[Mesh.ARRAY_INDEX] = im.get_surface_lod_indices(0, 1); var out := ArrayMesh.new(); out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, (m as ArrayMesh).surface_get_format(0)); _stand_ins[m] = out
		else: _stand_ins[m] = m
	return _stand_ins[m]

## Full shape close by, the stand-in from 14 m, and no ink line beyond 18 m.
func _near_or_far() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var d := cam.global_position.distance_to(global_position)
	var l := 0 if d < 14.0 else (1 if d < 18.0 else 2)
	if l == _lod: return
	_lod = l; mat.next_pass = _line if l < 2 else null
	for s in _skin: s[0].mesh = s[1] if l == 0 else s[2]

func walking() -> bool: return not route.is_empty()

## Set down on the spot, without walking.
func place(p: Vector3, face: float) -> void:
	route = []; home_yaw = face; yaw = face; model.rotation.y = face
	global_position = Vector3(p.x, Game.world.height_at(p.x, p.z), p.z)

func _process(dt: float) -> void:
	var p: Player = Game.world.main.player
	if p == null or indoors: return
	_near_or_far()
	_t += dt; var d := p.global_position - global_position
	var far := d.length() > 70.0
	var mine: bool = Game.world.main.talking_to == look
	var near := Vector2(d.x, d.z).length() < 2.6 and not p.riding      # close enough to be spoken to: they wait
	speed_now = 0.0
	if walking() and not mine and not near: _walk(dt)
	if far: return
	var face := home_yaw
	if speed_now > 0.0: face = yaw
	elif mine or near or (d.length() < 3.2 and not walking()): face = atan2(-d.x, -d.z)
	yaw = lerp_angle(yaw, face, minf(1.0, dt * 5.0)); model.rotation.y = yaw
	# they keep at their work while the Warden passes: a wave, a turn of the head
	var busy := speed_now == 0.0 and not walking() and not near
	motion.routine = "talk" if mine or speaking else (work if busy and act <= 0.0 and work != "feed" else ("pull" if pulling and speed_now > 0.0 else ""))
	if d.length() < 7.0 and not _greeted and not mine:
		_greeted = true
		if work not in ["hammer"] or speed_now > 0.0: gesture("wave")
	elif d.length() > 16.0: _greeted = false
	if _umbrella and _umbrella.visible and act <= 0.0 and not mine: motion.routine = "umbrella"
	motion.look = Vector2(clampf(wrapf(atan2(-d.x, -d.z) - yaw, -PI, PI), -1.0, 1.0), clampf((d.y + (0.5 if p.riding else 0.0)) * 0.2, -0.4, 0.4)) if d.length() < 9.0 else Vector2.ZERO
	if busy and not mine:
		_idle -= dt
		if _idle <= 0.0:
			_idle = randf_range(2.6, 4.2) if work == "feed" else randf_range(6.0, 11.0)
			var g: String = {"feed": "scatter", "tend": "pick", "gaze": "brow"}.get(work, "")
			if g != "": gesture(g)
	pose(dt)

func _walk(dt: float) -> void:
	var to: Vector3 = route[0]
	var flat := Vector2(to.x - global_position.x, to.z - global_position.z)
	var left := flat.length()
	if left < 0.3:
		route.remove_at(0); _stuck = 0.0
		return
	var dir := flat / left
	# step round what stands in the way rather than into it
	var steer := dir
	for s in Game.world.solids_near(global_position, 1.4):
		if is_same(s, solid): continue
		var rel := Vector2(s[0].x - global_position.x, s[0].z - global_position.z)
		var gap: float = rel.length() - s[1]
		if gap < 1.4 and rel.dot(dir) > 0.0 and rel.length() < left + s[1]:
			var side := Vector2(-rel.y, rel.x).normalized()
			if side.dot(dir) < 0.0: side = -side
			steer += side * (1.4 - gap) * 0.9
	var v := steer.normalized() * minf(PACE, left / maxf(dt, 0.001))
	var was := global_position
	var next := was + Vector3(v.x, 0, v.y) * dt
	var own := Vector3.ZERO
	if not solid.is_empty(): own = solid[0]; solid[0] = AWAY      # not pushed by their own feet
	next = Game.world.collide(next, 0.3)
	if not solid.is_empty(): solid[0] = own
	next.y = Game.world.height_at(next.x, next.z)
	global_position = next
	var moved := Vector2(next.x - was.x, next.z - was.z)
	speed_now = moved.length() / maxf(dt, 0.001)
	if speed_now > 0.05: yaw = atan2(-moved.x, -moved.y)
	_stuck = _stuck + dt if speed_now < PACE * 0.3 else maxf(0.0, _stuck - dt)
	if _stuck > 2.5:      # wedged: skip on to the point
		global_position = Vector3(to.x, Game.world.height_at(to.x, to.z), to.z); _stuck = 0.0

## A small oiled-cloth umbrella held over the head in rain.
func shade(on: bool) -> void:
	if on and _umbrella == null:
		_umbrella = _make_umbrella(); add_child(_umbrella)
	if _umbrella:
		_umbrella.visible = on
		if on: _umbrella.position = Basis(Vector3.UP, yaw) * Vector3(0.16, 0.0, -0.08)

static var _brolly: ArrayMesh
static func _make_umbrella() -> Node3D:
	if _brolly == null:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var top := Vector3(0, 2.30, 0)
		for i in 10:
			var a := i * TAU / 10.0; var b := (i + 1) * TAU / 10.0
			var p := Vector3(cos(a) * 0.62, 2.02, sin(a) * 0.62); var q := Vector3(cos(b) * 0.62, 2.02, sin(b) * 0.62)
			st.set_color(Color("#8a4a32") if i % 2 == 0 else Color("#c9a46a"))
			for v in [top, q, p]: st.add_vertex(v)
		st.set_color(Color("#4a3322"))
		for i in 4:
			var a := i * TAU / 4.0; var b := (i + 1) * TAU / 4.0
			var lo := Vector3(cos(a) * 0.018, 1.15, sin(a) * 0.018); var lo2 := Vector3(cos(b) * 0.018, 1.15, sin(b) * 0.018)
			var up := Vector3(0, 1.17, 0)
			for v in [lo, lo2, lo + up, lo2, lo2 + up, lo + up]: st.add_vertex(v)
		st.generate_normals(); _brolly = st.commit()
	var mi := MeshInstance3D.new(); mi.mesh = _brolly
	var m := StandardMaterial3D.new(); m.vertex_color_use_as_albedo = true; m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.roughness = 1.0
	mi.material_override = m
	return mi
