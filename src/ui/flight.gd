class_name Flight extends Node
## The camera over the Vale behind the title: a slow closed loop south of the village, looking at
## the roofs and the mesas beyond, coming down to the grass where there is a clearing. Its height is measured against the real ground, trees and rock
## before it starts, so it never passes through anything even when the island is rebuilt.

const PERIOD := 38.0
const STEPS := 72
var t := 0.0
var cam: Camera3D
var active := true
var height := PackedFloat32Array()
var dip := PackedFloat32Array()   # 0..1, how far the lens has come down to meadow height
var dips := []                    # sample index of each low pass
var _clock := PackedFloat32Array()  # seconds at each sample: the lens lingers where it is low
var _near := []                   # [beast, seconds of its pass, flies]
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
	_come_down()

## What the lens needs when skimming the grass: only what is right around and just ahead of it.
func need_low(a: float) -> float:
	var p := flat(a)
	var y := maxf(Game.world.height_at(p.x, p.y) + 3.0, top_at(p, 2.0) + 1.0)
	var dir := (aim(a) - p).normalized()
	for d in [5.0, 9.0, 13.0, 17.0, 21.0]: y = maxf(y, top_at(p + dir * d, 1.5) - 0.02 * d + 0.3)
	return y

# Finds the two longest clearings on the loop and brings the flight down through them.
func _come_down() -> void:
	var W: World = Game.world
	var low := PackedFloat32Array()
	var hard := PackedFloat32Array()     # never brush anything, on the way down or up
	for i in STEPS:
		low.append(need_low(i * TAU / STEPS))
		hard.append(top_at(flat(i * TAU / STEPS), 3.0) + 1.2)
	var floor_at := PackedFloat32Array()
	for i in STEPS:
		var y := 0.0
		for k in range(-4, 5): y = maxf(y, hard[posmod(i + k, STEPS)] - absi(k) * 0.9)
		floor_at.append(maxf(y, maxf(low[i], (low[posmod(i - 1, STEPS)] + low[i] + low[(i + 1) % STEPS]) / 3.0)))
	var rank := []                       # [how low it can go there (five samples of height over the grass), sample]
	for i in STEPS:
		var p := flat(i * TAU / STEPS)
		var worst := 0.0
		for k in range(-2, 3):
			var q := flat((i + k) * TAU / STEPS)
			worst += floor_at[posmod(i + k, STEPS)] - W.height_at(q.x, q.y)
			var on := q + (aim((i + k) * TAU / STEPS) - q).normalized() * 14.0
			worst += maxf(0.0, W.height_at(q.x, q.y) - W.height_at(on.x, on.y) - 1.0) * 2.0      # not off the edge of a ledge
		rank.append([worst, i])
	rank.sort_custom(func(x, y): return x[0] < y[0])
	dips = []
	for r in rank:
		if dips.size() < 2 and r[0] < 30.0 and dips.all(func(d): return absi(wrapi(r[1] - d, -STEPS / 2, STEPS / 2)) >= 20): dips.append(r[1])
	dip.resize(STEPS)
	for i in STEPS:
		var w := 0.0
		for d in dips: w = maxf(w, 1.0 - smoothstep(1.0, 11.0, absf(wrapf(float(i - d), -STEPS / 2.0, STEPS / 2.0))))
		dip[i] = w
		var p := flat(i * TAU / STEPS)
		height[i] = minf(height[i], maxf(lerpf(height[i], W.height_at(p.x, p.y) + 3.2, w), floor_at[i]))
		height[i] = maxf(height[i], floor_at[i])
	# seconds along the loop, spending longer down low
	_clock.resize(STEPS + 1)
	_clock[0] = 0.0
	for i in STEPS: _clock[i + 1] = _clock[i] + 1.0 + 1.4 * dip[i]
	for i in STEPS + 1: _clock[i] *= PERIOD / _clock[STEPS] if i < STEPS else 1.0
	_clock[STEPS] = PERIOD

## Position on the loop, in samples, at a moment.
func _at(secs: float) -> float:
	var s := fposmod(secs, PERIOD)
	var i := clampi(_clock.bsearch(s, false) - 1, 0, STEPS - 1)
	return i + (s - _clock[i]) / maxf(_clock[i + 1] - _clock[i], 0.001)

func eye(secs: float) -> Vector3:
	var u := _at(secs)
	var i := int(u) % STEPS
	var y := lerpf(height[i], height[(i + 1) % STEPS], u - int(u))
	var p := flat(u * TAU / STEPS)
	return Vector3(p.x, y, p.y)

func place(secs: float) -> void:
	var W: World = Game.world
	var u := _at(secs)
	var a := u * TAU / STEPS
	var from := eye(secs)
	var to := aim(a)
	cam.position = from
	cam.look_at(Vector3(to.x, W.height_at(to.x, to.y) + lerpf(7.0 + sin(a), 2.5, dip[int(u) % STEPS]), to.y))
	W.update_focus(ground_ahead(cam))
	_drive(secs)

## Beasts that the lens brushes past on each low pass: two grazing, one crossing in the air.
func wildlife(E: Ecosystem) -> void:
	var W: World = Game.world
	for d in dips:
		var secs := _clock[d]
		var from := eye(secs)
		var f := aim(d * TAU / STEPS) - Vector2(from.x, from.z)
		f = f.normalized()
		var r := Vector2(-f.y, f.x)
		for q in [["flora_grazor", 10.0, 3.5], ["sowkin", 8.0, -1.0], ["daisel", 14.0, 7.0]]:
			var p: Vector2 = Vector2(from.x, from.z) + f * q[1] + r * q[2]
			for k in 12:                  # not standing in a wall or a bush
				if top_at(p, 2.2) - W.height_at(p.x, p.y) < 0.9: break
				p += f * (0.6 if k % 2 else -0.3) + r * (0.9 if q[2] > 0.0 else -0.9)
			var b := E.spawn(q[0], 5, Vector3(p.x, 0, p.y))
			b.set_process(false)
			b.model.pose = "graze" if q[0] != "sowkin" else "alert"
			b.global_position.y = W.height_at(p.x, p.y)
			b.model.rotation.y = atan2(-r.x, -r.y) + 0.5
			_near.append([b, secs, false])
		var fly := E.spawn("piffinch", 5, Vector3(from.x, 0, from.z))
		fly.set_process(false)
		fly.model.pose = "fly"
		_near.append([fly, secs, true])

func _drive(secs: float) -> void:
	for q in _near:
		var b: Beast = q[0]
		if not is_instance_valid(b): continue
		var off := wrapf(secs - q[1], -PERIOD * 0.5, PERIOD * 0.5)
		if q[2]:
			# across the foreground, right to left, just as the lens is lowest
			b.visible = absf(off) < 3.0
			var from := eye(q[1])
			var fw := -cam.global_basis.z
			var at := from + Vector3(fw.x, 0, fw.z).normalized() * 9.0 - cam.global_basis.x * off * 4.5
			b.global_position = at + Vector3(0, 0.6 + sin(off * 2.0) * 0.4, 0)
			var v := -cam.global_basis.x
			b.model.rotation.y = atan2(-v.x, -v.z)
		if b.visible: b.model.animate(minf(get_process_delta_time(), 0.05))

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
