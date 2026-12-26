class_name Villager extends Player
## A person of Hearthwall or of a town. VillageLife or TownLife says where they should be and what they do there; this walks
## them over, turns heads when the Warden passes and keeps the hands busy.

const PACE := 1.35
const AWAY := Vector3(1e6, 0, 1e6)      # where a solid waits while its owner is not standing

var look := ""                 # who they are
var recipe: Variant = null      # how they look, when it is not one of the named recipes
var home_yaw := 0.0
var route: Array = []          # ground points still to walk
var work := ""                 # what to do on arrival: hammer tend gaze talk feed
var indoors := false
var within := false            # at home, and seen there: the Warden is in the same room (Rooms)
var pulling := false           # both hands at the cart shafts
var speaking := false
var solid: Array = []          # their own entry in World.solids
var _greeted := false
var _idle := 0.0
var _stuck := 0.0
var _umbrella: Node3D
var _line: Material
var _lod := -1
var _body: MeshInstance3D

func _ready() -> void:
	model = make_human(recipe if recipe != null else look, self); yaw = home_yaw
	_line = mat.next_pass

## No ink line beyond 14 m; the lighter shapes for the distance are in the mesh itself.
func _near_or_far() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var d := cam.global_position.distance_to(global_position)
	var l := 0 if d < 14.0 else (1 if d < 25.0 else 2)      # nor a shadow beyond 25
	if l == _lod: return
	_lod = l; mat.next_pass = _line if l == 0 else null
	if _body == null: _body = model.get_node_or_null("Bones/Body")
	if _body: _body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _body.lod_bias = World.lod_from(get_viewport(), 1.5, Folk.LODS[0])

func walking() -> bool: return not route.is_empty()

## Set down on the spot, without walking.
func place(p: Vector3, face: float) -> void:
	route = []; home_yaw = face; yaw = face; model.rotation.y = face
	global_position = Vector3(p.x, Game.world.height_at(p.x, p.z), p.z)

func _process(dt: float) -> void:
	var p: Player = Game.world.main.player
	if p == null or indoors: return
	# from some way off, or behind the lens, a few times a second is enough; between those moments they glide on as they went
	if _pause > 0.0:
		_due += dt
		if _due < _pause:
			if _drift != Vector3.ZERO:
				if not _coasting: _at = global_position; _coasting = true
				_coast = global_position + _drift * dt; global_position = _coast
			return
		dt = minf(_due, 0.25)
		if _coasting and global_position == _coast: global_position = _at
	_coasting = false; _due = 0.0; _pause = _rest_for(); _drift = Vector3.ZERO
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
	motion.face.mood = "happy" if mine or near else ("tired" if Game.is_night() else "calm")
	motion.face.talk = speaking or (mine and Game.world.main.dialog.writing())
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
	if _seen: pose(minf(dt, 0.1))      # nobody sees the limbs behind the lens
var _pause := randf() * 0.1; var _due := 0.0; var _seen := true
var _drift := Vector3.ZERO; var _coasting := false; var _at := Vector3.INF; var _coast := Vector3.INF      # as with the beasts
func _rest_for() -> float:
	var cam := get_viewport().get_camera_3d(); _seen = true
	if cam == null: return 0.0
	var to := global_position - cam.global_position; var far := to.length(); if far < 9.0: return 0.0
	_seen = to.dot(-cam.global_basis.z) > far * 0.45
	if not _seen: return 0.1 if far < 40.0 else 0.2
	return 0.0 if far < 18.0 else (0.030 if far < 34.0 else 0.047 if far < 60.0 else 0.1) * Beast.SLOWER[Game.quality]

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
		if absf(s[0].x - global_position.x) > 5.0 + s[1] or is_same(s, solid): continue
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
	global_position = next; _drift = (next - was) / maxf(dt, 0.001)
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
static var _cloth: StandardMaterial3D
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
		st.generate_normals(); _brolly = st.commit(); _cloth = StandardMaterial3D.new(); _cloth.vertex_color_use_as_albedo = true; _cloth.cull_mode = BaseMaterial3D.CULL_DISABLED; _cloth.roughness = 1.0
	var mi := MeshInstance3D.new(); mi.mesh = _brolly; mi.material_override = _cloth
	return mi
