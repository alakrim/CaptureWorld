class_name Flight extends Node
## The camera over the Vale behind the title: a slow closed loop south of the village, looking at
## the roofs and the mesas beyond. Its height is measured against the real ground, trees and rock
## before it starts, so it never passes through anything even when the island is rebuilt.

const PERIOD := 38.0
const STEPS := 72
var t := 0.0
var cam: Camera3D
var active := true
var height := PackedFloat32Array()
var _rock := []                   # [centre, radius, top] of the hewn cliff pieces near the loop

func _ready() -> void:
	cam = Camera3D.new()
	cam.fov = 50
	cam.near = 0.2
	cam.far = 2600.0
	add_child(cam)
	_gather_rock()
	_measure()
	place(0.0)
	cam.make_current()

static func flat(a: float) -> Vector2: return Vector2(12.0 + 78.0 * sin(a), 438.0 + 30.0 * cos(a))
static func aim(a: float) -> Vector2: return Vector2(16.0 * sin(a), 330.0)

func _gather_rock() -> void:
	var W: World = Game.world
	var f := FileAccess.get_file_as_bytes("res://assets/world/cliffs.bin").to_float32_array()
	for i in range(0, f.size(), 7):
		var p := Vector3(f[i], f[i + 1], f[i + 2])
		if absf(p.x - 12.0) > 130.0 or absf(p.z - 420.0) > 110.0: continue
		var k := int(f[i + 6])
		var box: AABB = W.prop_mesh("cliff_%d_%d" % [[4, 8, 13][k / 2], k % 2]).get_aabb()
		_rock.append([Vector2(p.x, p.z), maxf(box.size.x, box.size.z) * 0.5 * f[i + 4], p.y + box.end.y * f[i + 5]])

## The top of whatever stands within `r` of a point: ground, trees, boulders, cliff stone.
func top_at(at: Vector2, r := 3.0) -> float:
	var W: World = Game.world
	var top := W.height_at(at.x, at.y)
	for k in 8:
		var q := at + Vector2.from_angle(k * TAU / 8.0) * r
		top = maxf(top, W.height_at(q.x, q.y))
	for q in W.props_around(Vector3(at.x, 0, at.y), r + 6.0):
		var box: AABB = W.prop_mesh(q.type).get_aabb()
		if Vector2(q.pos.x, q.pos.z).distance_to(at) < r + maxf(box.size.x, box.size.z) * 0.5 * q.scale:
			top = maxf(top, q.pos.y + box.end.y * q.scale)
	for c in _rock:
		if at.distance_to(c[0]) < r + c[1]: top = maxf(top, c[2])
	return top

## The height the lens needs at one moment of the loop.
func need(a: float) -> float:
	var p := flat(a)
	var y := maxf(Game.world.height_at(p.x, p.y) + 8.0 - 2.5 * cos(a), top_at(p) + 3.0)
	# and nothing near may stand up into the view: everything stays below a line falling away from the eye
	var dir := (aim(a) - p).normalized()
	var side := Vector2(-dir.y, dir.x)
	for k in range(1, 10):
		var d := k * 4.0
		for s in [-0.45, 0.0, 0.45]:
			y = maxf(y, top_at(p + dir * d + side * d * s, 2.0) + d * 0.11)
	return y

func _measure() -> void:
	var raw := PackedFloat32Array()
	for i in STEPS: raw.append(need(i * TAU / STEPS))
	height.resize(STEPS)
	var high := PackedFloat32Array()
	for i in STEPS:
		var m := 0.0
		for k in range(-6, 7): m = maxf(m, raw[posmod(i + k, STEPS)])
		high.append(m)
	for i in STEPS:
		var s := 0.0
		for k in range(-6, 7): s += high[posmod(i + k, STEPS)]
		height[i] = s / 13.0

func eye(secs: float) -> Vector3:
	var u := fposmod(secs / PERIOD, 1.0) * STEPS
	var i := int(u)
	var y := lerpf(height[i % STEPS], height[(i + 1) % STEPS], u - i)
	var p := flat(secs / PERIOD * TAU)
	return Vector3(p.x, y, p.y)

func place(secs: float) -> void:
	var W: World = Game.world
	var a := secs / PERIOD * TAU
	var from := eye(secs)
	var to := aim(a)
	cam.position = from
	cam.look_at(Vector3(to.x, W.height_at(to.x, to.y) + 7.0 + sin(a) * 1.0, to.y))
	W.update_focus(ground_ahead(cam))

## Where the world should be detailed: the ground a little way ahead of the lens.
static func ground_ahead(c: Camera3D) -> Vector3:
	var f := -c.global_basis.z
	var p := c.global_position + Vector3(f.x, 0, f.z).normalized() * 24.0
	p.y = Game.world.height_at(p.x, p.z)
	return p

func _process(dt: float) -> void:
	if not active: return
	t += dt
	place(t)
