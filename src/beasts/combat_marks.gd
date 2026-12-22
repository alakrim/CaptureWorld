class_name CombatMarks extends Node3D
## Who is who in a fight, drawn on the ground: a ring in its danger colour under the foe you hold, red
## rings under whatever is attacking (filling as a blow winds up), a pale one under your companion, and
## a run of chevrons from companion to foe at the moment it is ordered.

const SEG := 32
var pl: Player
var _mesh := ImmediateMesh.new()
var _clock := 0.0
var _ordered: Beast
var _trail := 0.0
var _held: Beast
var _grow := 0.0
var _lift := 0.0              # extra height for marks that must show over the grass
var _mown := {}               # beast id -> how far its patch of grass has been pressed down, 0..1

func _ready() -> void:
	top_level = true
	# drawn once plainly and once faintly through grass and slopes
	for through in [false, true]:
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.no_depth_test = through
		m.albedo_color = Color(1, 1, 1, 0.36 if through else 1.0)
		m.render_priority = 0 if through else 1
		var mi := MeshInstance3D.new()
		mi.mesh = _mesh
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)

## The wild beasts that have turned on the Warden or the companion.
static func attackers(p: Player) -> Array:
	var out := []
	for b in Game.world.eco.near(p.global_position, 40.0):
		if is_instance_valid(b) and b.kind == Beast.WILD and not b.dead and not b.bonding and b.state == "fight" and (b.target == p or (p.companion != null and b.target == p.companion)):
			out.append(b)
	return out

func _process(dt: float) -> void:
	_mesh.clear_surfaces()
	if pl == null or not is_instance_valid(pl) or not Game.world.main.hud.visible:
		if not _mown.is_empty() and Game.world.meadow: _mown = {}; Game.world.meadow.mow(PackedVector4Array())
		return
	_clock += dt
	var lock: Beast = pl.lock if is_instance_valid(pl.lock) else null
	var foes := attackers(pl)
	var c: Beast = pl.companion if pl.companion != null and is_instance_valid(pl.companion) else null
	var order: Beast = c.order_target if c and is_instance_valid(c.order_target) else null
	if order != _ordered:
		_ordered = order
		_trail = 1.3 if order else 0.0
	_trail = maxf(0.0, _trail - dt)
	if lock != _held:
		_held = lock
		_grow = 0.0
	_grow = minf(1.0, _grow + dt / 0.18)
	_mow(lock, c, foes, dt)
	if lock == null and foes.is_empty() and _trail <= 0.0: return
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	_mesh.surface_add_vertex(Vector3.ZERO)          # a surface may not be empty
	_mesh.surface_add_vertex(Vector3.ZERO)
	_mesh.surface_add_vertex(Vector3.ZERO)
	if lock and not lock.dead:
		var col := HudPlate.danger_color(lock.data.level, Game.P.level).lightened(0.2)
		var r := _radius(lock) * lerpf(1.5, 1.0, ease(_grow, -2.0))
		_band(lock.global_position, r - 0.16 - r * 0.035, r, Color(col, 0.95))
		_band(lock.global_position, r, r + 0.05, Color(0.02, 0.08, 0.06, 0.6))
		for i in 4: _notch(lock.global_position, r, i * PI / 2 + _clock * 0.5, col)
	for b in foes:
		var r := _radius(b) * (1.0 if b != lock else 0.86)
		var red := Color("#ff5a40")
		if b != lock: _band(b.global_position, r - 0.13, r, Color(red, 0.85))
		if b._cast > 0.0 and b.cast_move != "":
			var k := 1.0 - clampf(b._cast / maxf(0.05, float(DB.moves[b.cast_move].windup)), 0.0, 1.0)
			_timing(b, k)
			_band(b.global_position, 0.0, r * k, Color(red, 0.22 + 0.2 * k))
			_band(b.global_position, r * k - 0.08, r * k, Color(1.0, 0.75, 0.6, 0.9))
	if c and not c.dead and (lock or not foes.is_empty()):
		var r := _radius(c) * 0.8
		_band(c.global_position, r - 0.07, r, Color(0.72, 0.98, 0.92, 0.75))
	if _trail > 0.0 and order:
		var from := c.global_position
		var to := order.global_position
		var d := Vector3(to.x - from.x, 0, to.z - from.z)
		var length := d.length() - _radius(order) - _radius(c)
		if length > 0.6:
			var f := d.normalized()
			var side := Vector3(-f.z, 0, f.x)
			var at := _radius(c) + fmod(_clock * 3.0, 0.9)
			while at < _radius(c) + length:
				var a := clampf(_trail * 2.0, 0.0, 1.0) * 0.9
				var tip := from + f * (at + 0.26)
				var col := Color(1.0, 0.86, 0.45, a)
				for s in [-1.0, 1.0]:
					_quad(tip, tip - f * 0.14, from + f * (at - 0.14) + side * s * 0.3, from + f * at + side * s * 0.3, col)
				at += 0.9
	_mesh.surface_end()

# A ring closes on whoever the blow is meant for and turns white as it meets the inner one: move now.
func _timing(b: Beast, k: float) -> void:
	var t: Node3D = b.target
	if not is_instance_valid(t) or DB.moves[b.cast_move].kind == "area": return
	var inner := _radius(t) * 0.8 if t is Beast else 0.6
	var col := Color(1.0, 0.95, 0.85, 1.0) if k > 0.7 else Color(1.0, 0.42, 0.25, 0.9)
	var dark := Color(0.02, 0.07, 0.06, 0.75)
	var at := t.global_position
	_lift = 0.42                                  # over the grass blades, edged dark so it reads on pale green
	_band(at, inner - 0.09, inner - 0.04, dark)
	_band(at, inner - 0.04, inner + 0.04, Color(col, 0.75))
	_band(at, inner + 0.04, inner + 0.09, dark)
	var r := inner * lerpf(2.8, 1.0, k)
	var wide := 0.18 if k > 0.7 else 0.12
	_band(at, r - wide - 0.05, r - wide, dark)
	_band(at, r - wide, r, col)
	_band(at, r, r + 0.05, dark)
	_lift = 0.0

# The grass lies down under whoever is marked, so rings and small beasts can be seen.
func _mow(lock: Beast, c: Beast, foes: Array, dt: float) -> void:
	var W: World = Game.world
	if W.meadow == null: return
	var want: Array = []
	if lock: want.append(lock)
	if c and not c.dead and (lock or not foes.is_empty()): want.append(c)
	for b in foes:
		if b != lock and want.size() < 4: want.append(b)
	var spots := PackedVector4Array()
	var next := {}
	for b in want:
		var id: int = b.get_instance_id()
		next[id] = minf(1.0, float(_mown.get(id, 0.0)) + dt / 0.25)
		var p: Vector3 = b.global_position
		spots.append(Vector4(p.x, p.y, p.z, (_radius(b) * (0.8 if b == c else 1.0) + 0.7) * next[id]))
	if next.is_empty() and _mown.is_empty(): return
	_mown = next
	W.meadow.mow(spots)

func _radius(b: Beast) -> float:
	return b.model.radius() * 1.2 + 0.35

func _ground(p: Vector3) -> Vector3:
	return Vector3(p.x, maxf(Game.world.height_at(p.x, p.z), 0.02) + 0.18 + _lift, p.z)

func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	_mesh.surface_set_color(col)
	for v in [a, b, c, a, c, d]: _mesh.surface_add_vertex(_ground(v))

func _band(at: Vector3, r0: float, r1: float, col: Color) -> void:
	if r1 <= 0.02: return
	r0 = maxf(r0, 0.0)
	# the ground is asked once per point of the two rims, not once per corner of every triangle
	var was_in := Vector3.ZERO; var was_out := Vector3.ZERO
	_mesh.surface_set_color(col)
	for i in SEG + 1:
		var way := Vector3(cos(i * TAU / SEG), 0, sin(i * TAU / SEG))
		var into := _ground(at + way * r0); var out := _ground(at + way * r1)
		if i > 0:
			for v in [was_in, was_out, out, was_in, out, into]: _mesh.surface_add_vertex(v)
		was_in = into; was_out = out

func _notch(at: Vector3, r: float, angle: float, col: Color) -> void:
	var f := Vector3(cos(angle), 0, sin(angle))
	var side := Vector3(-f.z, 0, f.x) * 0.17
	var p := at + f * r
	_quad(p - f * 0.34, p + side, p + f * 0.14, p - side, Color(col.lightened(0.3), 0.95))
