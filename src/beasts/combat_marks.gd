class_name CombatMarks extends Node3D
## Who is who in a fight, drawn on the ground: a ring in its danger colour under the foe you hold, red
## rings under whatever is attacking (filling as a blow winds up), a pale one under your companion, and
## a run of chevrons from companion to foe at the moment it is ordered.

const SEG := 32
var pl: Player
var _mesh := ArrayMesh.new()
var _v := PackedVector3Array()   # the corners and their colours, filled anew when something has moved
var _c := PackedColorArray()
static var _ways := PackedVector3Array()      # once round the circle
var _clock := 0.0
var _ordered: Beast
var _trail := 0.0
var _held: Beast
var _grow := 0.0
var _lift := 0.0              # extra height for marks that must show over the grass
var _mown := {}               # beast id -> how far its patch of grass has been pressed down, 0..1
const RIM := 12               # points round a beast at which the ground is asked; all its rings are laid over these
var _lie := {}                # beast id -> the ground about it this frame: middle, how far out, heights
var _now: Array               # the one of those that is being drawn on
var _was := 0                 # what the mesh on screen was built from

static func paints() -> Array[StandardMaterial3D]:
	var out: Array[StandardMaterial3D] = []
	for through in [false, true]:
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.no_depth_test = through
		m.albedo_color = Color(1, 1, 1, 0.36 if through else 1.0)
		m.render_priority = 0 if through else 1
		out.append(m)
	return out

func _ready() -> void:
	top_level = true
	# drawn once plainly and once faintly through grass and slopes
	for m in paints():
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
	if pl == null or not is_instance_valid(pl) or not Game.world.main.hud.visible:
		_wipe()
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
	if lock == null and foes.is_empty() and _trail <= 0.0:
		_wipe()
		return
	var sign := _sign(lock, c, foes, order)
	if sign == _was: return
	_was = sign; _lie.clear()
	_v.clear(); _c.clear()
	if lock and not lock.dead:
		var col := HudPlate.danger_color(lock.data.level, Game.P.level).lightened(0.2)
		var r := _radius(lock) * lerpf(1.5, 1.0, ease(_grow, -2.0))
		_about(lock, _radius(lock))
		_band(lock.global_position, r - 0.16 - r * 0.035, r, Color(col, 0.95))
		_band(lock.global_position, r, r + 0.05, Color(0.02, 0.08, 0.06, 0.6))
		for i in 4: _notch(lock.global_position, r, i * PI / 2 + _clock * 0.5, col)
	for b in foes:
		var r := _radius(b) * (1.0 if b != lock else 0.86)
		var red := Color("#ff5a40")
		_about(b, _radius(b))
		if b != lock: _band(b.global_position, r - 0.13, r, Color(red, 0.85))
		if b._cast > 0.0 and b.cast_move != "":
			var k := 1.0 - clampf(b._cast / maxf(0.05, float(DB.moves[b.cast_move].windup)), 0.0, 1.0)
			_timing(b, k)
			_about(b, _radius(b))
			_band(b.global_position, 0.0, r * k, Color(red, 0.22 + 0.2 * k))
			_band(b.global_position, r * k - 0.08, r * k, Color(1.0, 0.75, 0.6, 0.9))
	if c and not c.dead and (lock or not foes.is_empty()):
		var r := _radius(c) * 0.8
		_about(c, r)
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
				var tip := _ground(from + f * (at + 0.26)); var nick := _ground(from + f * (at + 0.12))
				var col := Color(1.0, 0.86, 0.45, a)
				for s in [-1.0, 1.0]:
					_quad(tip, nick, _ground(from + f * (at - 0.14) + side * s * 0.3), _ground(from + f * at + side * s * 0.3), col)
				at += 0.9
	_mesh.clear_surfaces()
	if _v.is_empty(): return
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = _v; A[Mesh.ARRAY_COLOR] = _c
	_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)

func _wipe() -> void:
	if _was != 0: _was = 0; _mesh.clear_surfaces()

## Everything the drawing hangs on. The same again means the mesh on screen is still right.
func _sign(lock: Beast, c: Beast, foes: Array, order: Beast) -> int:
	var all: Array = [_grow]
	if lock: all.append_array([lock.get_instance_id(), lock.global_position, lock.dead, _clock])      # its notches turn
	for b in foes:
		all.append_array([b.get_instance_id(), b.global_position, b._cast, b.cast_move])
		if b._cast > 0.0 and b.target != null and is_instance_valid(b.target): all.append(b.target.global_position)
	if c: all.append_array([c.get_instance_id(), c.global_position, c.dead])
	if _trail > 0.0 and order: all.append_array([_clock, order.global_position])
	return hash(all)

# A ring closes on whoever the blow is meant for and turns white as it meets the inner one: move now.
func _timing(b: Beast, k: float) -> void:
	var t: Node3D = b.target
	if not is_instance_valid(t) or DB.moves[b.cast_move].kind == "area": return
	var inner := _radius(t) * 0.8 if t is Beast else 0.6
	var col := Color(1.0, 0.95, 0.85, 1.0) if k > 0.7 else Color(1.0, 0.42, 0.25, 0.9)
	var dark := Color(0.02, 0.07, 0.06, 0.75)
	var at := t.global_position
	_about(t, inner * 1.6)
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

## The ground about one beast (or whoever is aimed at), asked once a frame at its middle and round its rim.
func _about(n: Node3D, r: float) -> void:
	var id := n.get_instance_id()
	if not _lie.has(id):
		var at := n.global_position
		var h := PackedFloat32Array(); h.resize(RIM + 1)
		for i in RIM: h[i] = _height(at.x + cos(i * TAU / RIM) * r, at.z + sin(i * TAU / RIM) * r)
		h[RIM] = _height(at.x, at.z)
		var rim := PackedFloat32Array(); rim.resize(SEG + 1)      # and as the rings need it, corner by corner
		for i in SEG + 1: var u := float(i) * RIM / SEG; var k := int(u); rim[i] = lerpf(h[k % RIM], h[(k + 1) % RIM], u - k)
		_lie[id] = [at.x, at.z, r, h, rim]
	_now = _lie[id]

func _height(x: float, z: float) -> float: return maxf(Game.world.height_at(x, z), 0.02)

## A point laid on that ground: between the middle and the rim, and on beyond it by the same slope.
func _on(x: float, z: float) -> Vector3:
	var dx: float = x - float(_now[0]); var dz: float = z - float(_now[1]); var h: PackedFloat32Array = _now[3]
	var u := fposmod(atan2(dz, dx) / TAU, 1.0) * RIM; var i := int(u) % RIM
	var rim := lerpf(h[i], h[(i + 1) % RIM], u - int(u))
	return Vector3(x, lerpf(h[RIM], rim, sqrt(dx * dx + dz * dz) / float(_now[2])) + 0.18 + _lift, z)

func _ground(p: Vector3) -> Vector3:
	return Vector3(p.x, _height(p.x, p.z) + 0.18 + _lift, p.z)

## The corners come already laid on the ground.
func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	_v.append_array([a, b, c, a, c, d])
	for i in 6: _c.append(col)

## A ring about the middle of whoever `_about` was asked for last.
func _band(at: Vector3, r0: float, r1: float, col: Color) -> void:
	if r1 <= 0.02: return
	r0 = maxf(r0, 0.0)
	if _ways.is_empty(): for i in SEG + 1: _ways.append(Vector3(cos(i * TAU / SEG), 0, sin(i * TAU / SEG)))
	var h: PackedFloat32Array = _now[3]; var rim: PackedFloat32Array = _now[4]; var mid: float = h[RIM]; var k0 := r0 / float(_now[2]); var k1 := r1 / float(_now[2]); var up := 0.18 + _lift
	var was_in := Vector3.ZERO; var was_out := Vector3.ZERO; var n := _v.size(); _v.resize(n + SEG * 6); _c.resize(n + SEG * 6)
	for i in SEG + 1:
		var way := _ways[i]; var rise := rim[i] - mid
		var into := Vector3(at.x + way.x * r0, mid + rise * k0 + up, at.z + way.z * r0); var out := Vector3(at.x + way.x * r1, mid + rise * k1 + up, at.z + way.z * r1)
		if i > 0:
			_v[n] = was_in; _v[n + 1] = was_out; _v[n + 2] = out; _v[n + 3] = was_in; _v[n + 4] = out; _v[n + 5] = into
			for q in 6: _c[n + q] = col
			n += 6
		was_in = into; was_out = out

func _notch(at: Vector3, r: float, angle: float, col: Color) -> void:
	var f := Vector3(cos(angle), 0, sin(angle))
	var side := Vector3(-f.z, 0, f.x) * 0.17
	var p := at + f * r
	var a := p - f * 0.34; var b := p + side; var c := p + f * 0.14; var d := p - side
	_quad(_on(a.x, a.z), _on(b.x, b.z), _on(c.x, c.z), _on(d.x, d.z), Color(col.lightened(0.3), 0.95))
