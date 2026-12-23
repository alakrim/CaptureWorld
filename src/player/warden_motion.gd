class_name WardenMotion extends RefCounted
## Moves a human skeleton: walking and running with planted feet, throwing, chopping, picking,
## jumping, gliding, swimming, climbing, riding, dodging, flinching and small idle habits.

const LEN := {"throw": 0.62, "chop": 0.62, "pick": 0.75, "wave": 1.7, "point": 0.8, "strap": 2.2, "stretch": 2.6, "brow": 3.0, "scatter": 0.9}
# hip to knee, knee to ankle (joints as in tools/art/build_humans.py), how far a leg reaches, and the slight bend it has at rest
const UPPER := 0.4001; const LOWER := 0.3856; const REACH := 0.783; const BEND := 0.0821
var p: Player
var phase := 0.0
var t := randf() * 30.0
var routine := ""              # what a villager does when left alone: hammer tend gaze talk
var look := Vector2.ZERO       # wanted head yaw and pitch towards something interesting
var on_step := Callable()
var on_stroke := Callable()
var act := ""
var act_t := 0.0
var _w := {}
var _look := Vector2.ZERO
var _yaw := 0.0
var _speed := 0.0
var _lean := Vector2.ZERO
var _lean_v := Vector2.ZERO
var _dip := 0.0                # spring: knees give after a landing or a hit
var _dip_v := 0.0
var _rec := 0.0
var _rec_v := 0.0
var _side := 0.0
var _vy := 0.0
var _y := INF
var _fall := 0.0
var _next := 4.0
var _was_air := false
var _swim := 0.0

func _init(player: Player) -> void: p = player
func play(n: String) -> void: act = n; act_t = 0.0
func hurt(side: float) -> void: _rec_v += 6.0; _dip_v += 1.6; _side = side
func land(fall_speed: float) -> void: _dip_v += clampf(fall_speed * 0.42, 0.6, 6.0)
func _s(k: String, on: bool, dt: float, rate := 6.0) -> float: _w[k] = move_toward(_w.get(k, 0.0), 1.0 if on else 0.0, dt * rate); return smoothstep(0.0, 1.0, _w[k])
func _r(n: String, x := 0.0, y := 0.0, z := 0.0) -> void: p.skel.set_bone_pose_rotation(p._b[n], Quaternion.from_euler(Vector3(x, y, z)))
static func _env(x: float, a: float, b: float, c: float, d: float) -> float: return smoothstep(a, b, x) * (1.0 - smoothstep(c, d, x))

func step(dt: float) -> void:
	t += dt; var v := p.speed_now; var h := minf(dt, 0.034)
	var yr := clampf(wrapf(p.model.rotation.y - _yaw, -PI, PI) / maxf(dt, 0.004), -8.0, 8.0); _yaw = p.model.rotation.y; var acc := clampf((v - _speed) / maxf(dt, 0.004), -25.0, 25.0); _speed = v
	var py := p.global_position.y; if is_finite(_y) and dt > 0.0: _vy = lerpf(_vy, clampf((py - _y) / dt, -30.0, 30.0), minf(1.0, dt * 14.0))
	_y = py
	_lean_v += ((Vector2(clampf(-acc * 0.012, -0.22, 0.26), clampf(yr * v * 0.011, -0.34, 0.34)) - _lean) * 90.0 - _lean_v * 12.0) * h; _lean += _lean_v * h
	_dip_v += (-_dip * 190.0 - _dip_v * 17.0) * h; _dip += _dip_v * h; _rec_v += (-_rec * 160.0 - _rec_v * 14.0) * h; _rec += _rec_v * h
	var free := not p.riding and not p.swimming; var airborne := not p.grounded and free
	if _was_air and not airborne and free: land(maxf(0.0, -_vy))
	_was_air = airborne
	var ride := _s("ride", p.riding, dt, 5.0); var swim := _s("swim", p.swimming and not p.riding, dt, 4.0); var air := _s("air", airborne and not p.gliding, dt, 9.0); var gl := _s("glide", p.gliding, dt, 7.0); var cr := _s("crouch", p.crouching and free, dt, 6.0); var climb := _s("climb", p.climbing, dt, 6.0)
	# Two gaits: a walk up to 1.9 m/s and a run from about 4; the way between is crossed quickly. A foot lands `_front`
	# before the hip, stays where it is on the ground, and leaves `_back` behind it, so a cycle covers just that way / duty.
	var wk := clampf(v / 1.9, 0.0, 1.0); var run := smoothstep(2.4, 3.9, v) * (1.0 - cr); var spr := smoothstep(6.0, 8.2, v) * (1.0 - cr); var still := (1.0 - ride) * (1.0 - swim) * (1.0 - maxf(air, gl)); var mv := smoothstep(0.05, 0.9, v) * still
	var calm := _s("calm", v < 0.15 and p.grounded and not p.climbing and not p.riding and act == "" and not p.crouching and not p.downed and not p.busy and p.lock == null, dt, 1.6); var skid := _s("skid", p.pivot > 0.0 and free, dt, 11.0); _skid = skid
	# a foe is held: knees bent, one foot ahead, hands ready
	_guard = _s("guard", p.lock != null and p.grounded and free and v < 0.8 and act == "" and not p.climbing and not p.crouching and not p.busy and not p.downed, dt, 5.0)
	_front = lerpf(lerpf(0.14, 0.37, wk), lerpf(0.29, 0.33, spr), run) * mv; _back = lerpf(lerpf(0.16, 0.45 - cr * 0.08, wk), lerpf(0.52, 0.60, spr), run) * mv; _spr = spr; _dt = dt
	var duty := lerpf(0.60, lerpf(0.25, 0.21, spr), run); var stride := maxf((_front + _back) / duty, 0.3); var was := phase
	phase += dt * minf(v / stride, 3.0) if climb < 0.5 else dt * 1.7; var c := phase * TAU
	if on_step.is_valid() and mv > 0.4 and int(phase * 2.0) != int(was * 2.0): on_step.call(run)
	var br := sin(t * 1.9)
	# standing at ease: the weight rests on one leg, the other foot is set out a little, and now and then they change
	_ease = lerpf(_ease, calm * (1.0 if fmod(t, 23.0) < 13.0 else -1.0), 1.0 - exp(-dt * 2.6))

	# ---- trunk
	var hip := Vector3(sin(c) * 0.018 * mv + 0.040 * _ease + sin(t * 0.55) * 0.006 * calm, 0.0, 0.0)
	# walking vaults over the standing leg; running sinks on the landing and flies between
	hip.y = lerpf(-0.042 + 0.022 * cos(2.0 * (c - TAU * 0.30)), -0.070 - 0.012 * spr - (0.036 + 0.010 * spr) * cos(2.0 * (c - TAU * duty * 0.55)), run) * mv - cr * 0.30 + br * 0.004 - clampf(_dip, -0.05, 0.42) - 0.11 * skid - 0.012 * (1.0 - mv) - (0.085 + 0.012 * sin(t * 3.1)) * _guard
	var pitch := -0.05 * mv - 0.17 * run - 0.15 * spr - p.grade * 0.13 * mv - cr * 0.34 + _lean.x - clampf(_dip, 0.0, 0.4) * 0.6 + _rec * 0.35 + 0.26 * skid - 0.17 * _guard; var yaw := cos(c) * lerpf(0.09, 0.17, run) * mv; var roll := sin(c) * lerpf(0.045, 0.03, run) * mv + _lean.y + _rec * _side * 0.3 + 0.060 * _ease
	var cx := br * 0.014 - cr * 0.10 - _dip * 0.3 - (0.06 + 0.04 * sin(2.0 * c + 0.6)) * run * mv; var cy := -cos(c - 0.25) * lerpf(0.19, 0.40 + 0.08 * spr, run) * mv; var cz := -sin(c) * 0.04 * mv - 0.085 * _ease - _lean.y * 0.35
	var ax := PackedFloat32Array([0.0, 0.0]); var ay := PackedFloat32Array([0.0, 0.0]); var az := PackedFloat32Array([0.0, 0.0]); var ex := PackedFloat32Array([0.0, 0.0])
	for i in 2:
		var q := cos(c + (PI if i == 0 else 0.0)); var sd := -1.0 if i == 0 else 1.0
		q = cos(c - 0.20 + (PI if i == 0 else 0.0))          # the arms trail the legs a little
		ax[i] = q * lerpf(0.42, 0.80 + 0.22 * spr, run) * mv - 0.14 * run * mv + br * 0.012 + cr * 0.35 + 0.05 * calm + 0.35 * skid; az[i] = sd * (0.10 + 0.04 * run + cr * 0.22 + absf(_rec) * 0.6 + _dip * 0.8 + 0.45 * skid)
		ax[i] += (0.42 if i == 0 else 0.20) * _guard; az[i] += sd * 0.10 * _guard
		ex[i] = 0.24 + (0.95 if i == 0 else 0.80) * _guard + (0.14 + maxf(0.0, q) * 0.34) * mv * (1.0 - run) + (1.22 + q * 0.42) * run * mv + cr * 0.6 + 0.4 * skid; ay[i] = -sd * 0.28 * run * mv
	cy += 0.3 * skid * signf(_lean.y) + 0.07 * _ease
	for i in 2: ex[i] += 0.16 * calm; ay[i] += (0.20 if i == 0 else -0.20) * calm; az[i] += (-0.02 if i == 0 else 0.02) * calm

	# ---- in the air
	if air > 0.0:
		var up := clampf(_vy / 6.0, -1.0, 1.0); pitch = lerpf(pitch, -0.10 - 0.12 * up, air); cx = lerpf(cx, -0.06, air); hip.y = lerpf(hip.y, 0.0, air)
		for i in 2: var sd := -1.0 if i == 0 else 1.0; var fl := sin(t * 13.0 + i * 2.0) * 0.12 * maxf(0.0, -up); ax[i] = lerpf(ax[i], (1.5 if i == 0 else -0.5) * maxf(0.0, up) + 0.5 * maxf(0.0, -up), air); az[i] = lerpf(az[i], sd * (0.35 + 0.85 * maxf(0.0, -up) + fl), air); ex[i] = lerpf(ex[i], 0.7, air)
	if gl > 0.0:
		pitch = lerpf(pitch, -0.42, gl); roll += clampf(yr * 0.12, -0.45, 0.45) * gl; cx = lerpf(cx, 0.10, gl); cy *= 1.0 - gl; hip.y = lerpf(hip.y, sin(t * 1.7) * 0.02, gl)
		for i in 2: ax[i] = lerpf(ax[i], 2.95, gl); ay[i] *= 1.0 - gl; az[i] = lerpf(az[i], (1.0 if i == 0 else -1.0) * 0.14, gl); ex[i] = lerpf(ex[i], 0.12, gl)
	# ---- water: front crawl when moving, treading when still
	if swim > 0.0:
		var go := smoothstep(0.3, 1.6, v); var past := _swim; _swim += dt * lerpf(2.2, 4.6 + 0.8 * clampf(v - 2.0, 0.0, 2.4), go); var w := _swim; pitch = lerpf(pitch, lerpf(-0.30, -1.27, go), swim); roll += sin(w) * 0.30 * go * swim; hip.y = lerpf(hip.y, lerpf(-0.42 + sin(t * 2.0) * 0.05, -0.18, go), swim); cx = lerpf(cx, 0.10 * go, swim); cy = 0.0
		# a hand goes into the water each half turn, right and left in turns
		var half := int(floor((w - PI * 0.5) / PI)); if go > 0.5 and on_stroke.is_valid() and half != int(floor((past - PI * 0.5) / PI)): on_stroke.call(1.0 if half % 2 == 0 else -1.0)
		for i in 2: var sd := -1.0 if i == 0 else 1.0; var pw := w + (PI if i == 0 else 0.0); ax[i] = lerpf(ax[i], lerpf(0.9 + sin(w * 1.3) * 0.25, PI - fposmod(pw, TAU) + PI * 0.5, go), swim); az[i] = lerpf(az[i], lerpf(sd * (0.75 + cos(w * 1.3) * 0.35), sd * 0.12, go), swim); ex[i] = lerpf(ex[i], lerpf(0.5, 0.25 + 0.7 * maxf(0.0, sin(pw)), go), swim)
	# ---- on the rock: holds in the stone that is seen, or hands reaching in turn on steep ground
	_rock = climb > 0.0 and _grips(dt, p.climbing)
	if climb > 0.0:
		if _rock:
			hip = hip.lerp(_hang, climb); pitch = lerpf(pitch, -0.16, climb); yaw = lerpf(yaw, 0.0, climb); roll = lerpf(roll, clampf(_hang.x * 0.9, -0.14, 0.14), climb); cx = lerpf(cx, -0.05, climb); cy = lerpf(cy, clampf((_grab[1].y - _grab[0].y) * 0.55, -0.24, 0.24), climb)
		else:
			pitch = lerpf(pitch, -0.30, climb); hip.y -= 0.08 * climb
			for i in 2: var up2 := sin(c + (PI if i == 0 else 0.0)); ax[i] = lerpf(ax[i], 2.15 + 0.55 * up2, climb); ex[i] = lerpf(ex[i], 0.75 - 0.45 * up2, climb); az[i] = lerpf(az[i], 0.0, climb)
	# ---- in the saddle
	if ride > 0.0:
		var fast := clampf(v / 14.0, 0.0, 1.0); pitch = lerpf(pitch, -0.12 - 0.34 * fast + _lean.x, ride); cx = lerpf(cx, 0.06 + 0.05 * br, ride); cy *= 1.0 - ride; roll = lerpf(roll, _lean.y * 1.2, ride); hip.y = lerpf(hip.y, -_dip * 0.4, ride)
		for i in 2: ax[i] = lerpf(ax[i], 0.85 + 0.35 * fast, ride); az[i] = lerpf(az[i], (1.0 if i == 0 else -1.0) * 0.12, ride); ex[i] = lerpf(ex[i], 0.45, ride)

	# ---- single gestures
	var hz := 0.0; var hx := 0.0; var hy := 0.0; var knee := 0.0; var stepf := 0.0
	if act != "":
		act_t += dt; var e: float = act_t; var T: float = LEN[act]
		match act:
			"throw":
				var a := _env(e, 0.0, 0.13, 0.15, 0.25); var b := _env(e, 0.15, 0.24, 0.30, T); cy += -0.65 * a + 0.55 * b; yaw += -0.30 * a + 0.22 * b; pitch += 0.12 * a - 0.20 * b; ax[1] = lerpf(lerpf(ax[1], 2.35, a), 1.05, b); az[1] = lerpf(az[1], 0.55, a) - 0.35 * b; ex[1] = lerpf(lerpf(ex[1], 1.75, a), 0.10, b); ax[0] = lerpf(lerpf(ax[0], 1.35, a), -0.55, b); ex[0] = lerpf(ex[0], 0.2, a); stepf = b; knee += 0.05 * b
			"chop":
				var a := _env(e, 0.0, 0.17, 0.20, 0.29); var b := _env(e, 0.20, 0.29, 0.37, T); pitch += 0.12 * a - 0.42 * b; cx += 0.16 * a - 0.22 * b; cy += -0.35 * a + 0.25 * b; knee += 0.14 * b; stepf = 0.6 * maxf(a, b)
				for i in 2: ax[i] = lerpf(lerpf(ax[i], 2.75, a), 1.05, b); az[i] = lerpf(az[i], (0.45 if i == 0 else -0.10), maxf(a, b)); ex[i] = lerpf(lerpf(ex[i], 1.15, a), 0.15, b)
			"pick": var a := _env(e, 0.0, 0.25, 0.42, T); pitch -= 0.62 * a; cx -= 0.30 * a; knee += 0.40 * a; ax[1] = lerpf(ax[1], 1.15, a); ex[1] = lerpf(ex[1], 0.15, a); ax[0] = lerpf(ax[0], 0.5, a); ex[0] = lerpf(ex[0], 0.9, a); hx += 0.25 * a
			"wave": var a := _env(e, 0.0, 0.25, T - 0.35, T); ax[1] = lerpf(ax[1], 0.35, a); az[1] = lerpf(az[1], 2.45 + sin(e * 13.0) * 0.18, a); ex[1] = lerpf(ex[1], 0.35, a); hz -= 0.10 * a
			"point": var a := _env(e, 0.0, 0.14, T - 0.3, T); ax[1] = lerpf(ax[1], 1.55, a); az[1] = lerpf(az[1], 0.05, a); ex[1] = lerpf(ex[1], 0.02, a); cy += 0.30 * a; stepf = 0.6 * a
			"strap":
				var a := _env(e, 0.0, 0.4, T - 0.5, T); for i in 2: ax[i] = lerpf(ax[i], 0.55, a); ex[i] = lerpf(ex[i], 2.15 + sin(e * 9.0) * 0.06, a); az[i] = lerpf(az[i], (1.0 if i == 0 else -1.0) * 0.10, a)
				hip.y += 0.02 * a * absf(sin(e * 4.5)); cx += 0.05 * a
			"stretch":
				var a := _env(e, 0.0, 0.7, T - 0.8, T); for i in 2: ax[i] = lerpf(ax[i], 2.9, a); az[i] = lerpf(az[i], (1.0 if i == 0 else -1.0) * (0.10 + 0.2 * sin(e * 1.4)), a); ex[i] = lerpf(ex[i], 0.25, a)
				cx += 0.24 * a; hx += 0.25 * a; roll += sin(e * 2.2) * 0.10 * a
			"scatter":      # a handful of grain, low and wide, with empty hands
				var a := _env(e, 0.0, 0.25, 0.3, 0.45); var b := _env(e, 0.3, 0.5, 0.6, T); ax[1] = lerpf(lerpf(ax[1], 0.25, a), 1.0, b); az[1] = lerpf(az[1], 0.05, a) + 0.45 * b; ex[1] = lerpf(lerpf(ex[1], 1.5, a), 0.25, b); ax[0] = lerpf(ax[0], 0.55, maxf(a, b)); ex[0] = lerpf(ex[0], 1.5, maxf(a, b)); pitch -= 0.16 * b; cy += 0.2 * a - 0.25 * b
			"brow": var a := _env(e, 0.0, 0.4, T - 0.5, T); ax[1] = lerpf(ax[1], 1.55, a); az[1] = lerpf(az[1], 0.45, a); ex[1] = lerpf(ex[1], 2.0, a); hy += sin(e * 1.8) * 0.6 * a; cy += sin(e * 1.8) * 0.2 * a
		if act_t >= T: act = ""
	elif calm < 0.5: _next = maxf(_next, 8.0)
	elif calm > 0.95:
		_next -= dt
		if _next < 0.0: _next = randf_range(7.0, 15.0); play(["strap", "stretch", "brow"].pick_random() if routine == "" else "brow")
	match routine:
		"hammer": var k := fposmod(t, 1.25) / 1.25; var a := _env(k, 0.05, 0.42, 0.48, 0.58); var b := _env(k, 0.48, 0.58, 0.66, 0.95); ax[1] = lerpf(lerpf(0.4, 2.4, a), 0.55, b); ex[1] = lerpf(lerpf(0.9, 1.3, a), 0.2, b); ax[0] = 0.55; ex[0] = 0.75; cx -= 0.14 + 0.18 * b - 0.10 * a; pitch -= 0.12 + 0.20 * b; hx -= 0.25
		"tend": var w := t * 1.6; ax[0] = 0.72 + sin(w) * 0.16; ax[1] = 0.78 + cos(w * 1.3) * 0.20; ex[0] = 0.55 + cos(w) * 0.15; ex[1] = 0.55 + sin(w) * 0.25; pitch -= 0.30; cx -= 0.30; hx -= 0.22
		"talk": var w := t * 2.1; ax[1] = lerpf(ax[1], 0.55 + sin(w) * 0.22, 0.9); ex[1] = 1.15 + sin(w * 1.7) * 0.3; az[1] = 0.25 + cos(w) * 0.12; ax[0] = 0.3 + sin(w * 0.8 + 2.0) * 0.15; ex[0] = 0.9 + sin(w * 1.1) * 0.25; hx += sin(w * 1.3) * 0.05; hz += sin(w * 0.7) * 0.05
		"umbrella": ax[1] = 0.85; ex[1] = 1.7; az[1] = 0.1
		"pull": for i in 2: ax[i] = -0.22; ex[i] = 0.35; az[i] = (1.0 if i == 0 else -1.0) * 0.06
		"gaze": if act == "": ax[0] = 0.15; ex[0] = 1.35; az[0] = 0.35

	# ---- dodge roll and collapse
	var tuck := 0.0
	if p.roll > 0.0: var k := 1.0 - p.roll; tuck = _env(k, 0.0, 0.18, 0.78, 1.0); pitch = -TAU * smoothstep(0.02, 0.92, k); hip.y = -0.33 * tuck; cx = -0.65 * tuck; roll *= 1.0 - tuck; yaw *= 1.0 - tuck
	# ---- over a wall: one hand on it, the hips swung up beside the hand, both legs passing over together
	var over := 0.0
	if p.vault > 0.0 and free: over = _env(p.vault, 0.0, 0.24, 0.66, 1.0); pitch = lerpf(pitch, -0.62, over); roll = lerpf(roll, 0.80 * vault_side, over); yaw = lerpf(yaw, 0.30 * vault_side, over); cx = lerpf(cx, -0.10, over); cy = lerpf(cy, -0.25 * vault_side, over); cz = lerpf(cz, 0.10 * vault_side, over); hip.y = lerpf(hip.y, 0.10, over); ax[0] = lerpf(ax[0], 0.5, over); az[0] = lerpf(az[0], -1.15, over); ex[0] = lerpf(ex[0], 0.5, over)
	_over = over
	if p.downed: _fall += dt
	else: _fall = maxf(0.0, minf(_fall, 0.8) - dt * 1.4)
	var dn := smoothstep(0.0, 0.7, _fall)
	if dn > 0.0: var kn := _env(_fall, 0.0, 0.3, 0.35, 0.7); pitch = lerpf(pitch, -1.42, smoothstep(0.35, 1.0, dn)); hip.y = lerpf(hip.y, -0.78, dn) + kn * 0.1; cx = lerpf(cx, 0.0, dn); roll = lerpf(roll, 0.12, dn)

	p.skel.set_bone_pose_position(p._b.root, p._rest.root + hip); _r("root", pitch, yaw, roll); _r("chest", cx, cy, cz)
	# ---- the head stays level and follows what is interesting
	_look = _look.lerp(look, minf(1.0, dt * 5.0)); var tilt := pitch if tuck == 0.0 else 0.0
	var ly := clampf(_look.x, -1.1, 1.1) + sin(t * 0.37) * 0.16 * calm + clampf(yr * 0.05, -0.3, 0.3) + hy; var steady := clampf(-(tilt + cx) * 0.75, -0.7, 1.0) * (1.0 - dn)
	_r("neck", steady * 0.4 - tuck * 0.5, -(cy + yaw) * 0.4 + ly * 0.4, 0.0); _r("head", steady * 0.6 - tuck * 0.4 + clampf(_look.y, -0.6, 0.6) + hx + (0.24 * climb if _rock else 0.0) - br * 0.01 - _rec * 0.3, -(cy + yaw) * 0.6 + ly * 0.6, -roll * 0.5 + hz + _rec * _side * 0.2)
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0
		if tuck > 0.0: ax[i] = lerpf(ax[i], 1.3, tuck); ex[i] = lerpf(ex[i], 1.6, tuck); az[i] *= 1.0 - tuck
		if dn > 0.0: ax[i] = lerpf(ax[i], 2.2 if i == 0 else 0.6, dn); az[i] = lerpf(az[i], sd * 0.5, dn); ex[i] = lerpf(ex[i], 0.7, dn)
		_r("arm%d" % i, ax[i], ay[i], az[i]); _r("arm%db" % i, ex[i])
	_legs(hip, pitch, yaw, roll, knee, stepf, mv, run, duty, cr, air, gl, swim, ride, climb, tuck, dn)
	if _rock: for i in 2: _reach(i, _grab[i] + Vector3(0.0, -0.10, 0.075), climb)
	if over > 0.0: _reach(1, p.skel.global_transform.affine_inverse() * (p.vault_hand + Vector3(0, 0.07, 0)), _env(p.vault, 0.0, 0.20, 0.58, 0.80))
	p.skel.set_bone_pose_scale(p._b.eyes, Vector3.ONE * (0.001 if dn > 0.5 or fmod(t, 3.7) < 0.12 or _rec > 0.12 or (act == "stretch" and act_t > 0.6 and act_t < 1.7) else 1.0))      # shut: the closed lids lie behind

var _guard := 0.0; var _front := 0.0; var _back := 0.0; var _spr := 0.0; var _dt := 0.016; var _skid := 0.0; var _sink := 0.0; var _ease := 0.0
# standing feet: where each one is on the ground, and the small step that brings it back under the body
var _plant := [Vector3.INF, Vector3.INF]; var _from := [Vector3.ZERO, Vector3.ZERO]; var _go := [1.0, 1.0]; var _last := [Vector3(-0.112, 0.095, 0.0), Vector3(0.112, 0.095, 0.0)]; var _deck := 0.0
var _grip := [Vector3.INF, Vector3.INF]; var _miss := [Vector3.ZERO, Vector3.ZERO]
# where the ankle is (z, y) when the boot tips over its ball (tip > 0, heel up) or its heel (tip < 0), from the spot it stands on
static func _ankle(tip: float) -> Vector2:
	var at := -0.11 if tip > 0.0 else 0.065; return Vector2(at - at * cos(tip) - 0.095 * sin(tip), -at * sin(tip) + 0.095 * cos(tip))
func _legs(hip: Vector3, pitch: float, yaw: float, roll: float, knee: float, stepf: float, mv: float, run: float, duty: float, cr: float, air: float, gl: float, swim: float, ride: float, climb: float, tuck: float, dn: float) -> void:
	var loose := maxf(maxf(maxf(air, gl), maxf(swim, ride)), maxf(tuck, dn)); var at := [Vector3.ZERO, Vector3.ZERO]; var tip := [0.0, 0.0]; var hold := [1.0, 1.0]; var rel := [0.0, 0.0]; var slope := [0.0, 0.0]
	var turned := Basis.from_euler(Vector3(pitch, yaw, roll)); hip.y -= knee; var xf := p.skel.global_transform; var back_ := xf.affine_inverse(); var still := 1.0 - loose; var here := p.global_position
	if loose < 1.0:
		var W: World = Game.world; var own: bool = W != null and not W.headless and W.main.player == p and climb < 0.5
		_deck = move_toward(_deck, 1.0 if own and absf(W.height_at(here.x, here.z) - here.y) > 0.2 else 0.0, _dt * 8.0); own = own and _deck < 1.0      # on boards and stones the feet stay level
		var strike := lerpf(-0.34, -0.10, run) * mv; var off := lerpf(0.60, 0.92 + 0.12 * _spr, run) * mv; var fly := (_front + _back) / duty * (1.0 - duty); var need := 0.0
		if mv > 0.95 or loose > 0.5: _plant = [Vector3.INF, Vector3.INF]
		if loose > 0.5: _grip = [Vector3.INF, Vector3.INF]; _miss = [Vector3.ZERO, Vector3.ZERO]
		if mv <= 0.0 and climb <= 0.0: phase = floorf(phase) + duty * 0.4; _grip = [Vector3.INF, Vector3.INF]; _miss = [Vector3.ZERO, Vector3.ZERO]      # the first step always starts with the same foot
		for i in 2:
			var sd := -1.0 if i == 0 else 1.0; var q := phase + 0.5 * i; q -= floorf(q); var A := Vector3(sd * lerpf(lerpf(0.112, 0.080, mv), 0.055, run), 0.0, 0.0); var spot := 0.0
			if q < duty:
				# on the ground: down on the heel, flat, then up over the ball
				var k := q / duty; tip[i] = strike * (1.0 - smoothstep(0.0, 0.18, k)) + off * pow(clampf((k - lerpf(0.50, 0.36, run)) / lerpf(0.50, 0.64, run), 0.0, 1.0), 1.5); var a := _ankle(tip[i]); spot = lerpf(-_front, _back, k)
				# it stays on its spot in the world while the body speeds up, turns or is held back; what is left over goes into the next step
				var due := Vector3(A.x, 0.0, spot); if _grip[i] == Vector3.INF: _grip[i] = _plant[i] if _plant[i] != Vector3.INF and _go[i] >= 1.0 else xf * due
				var real: Vector3 = back_ * (_grip[i] as Vector3); var miss := Vector3(real.x - due.x, 0.0, real.z - due.z); var most := 0.24 * still; if miss.length() > most: miss = miss.normalized() * most; _grip[i] = xf * (due + miss)
				_miss[i] = miss; A.x += miss.x; spot += miss.z; A.z = spot + a.x; A.y = a.y
			else:
				# through the air: it swings on behind for a moment, folds up, reaches out, and comes back a little to meet the ground
				var k := (q - duty) / (1.0 - duty); var a := _ankle(off); var b := _ankle(strike); var k2 := k * k; var k3 := k2 * k
				_grip[i] = Vector3.INF; var keep := 1.0 - smoothstep(0.0, 0.7, k); A.x += (_miss[i] as Vector3).x * keep
				A.z = (_miss[i] as Vector3).z * keep + (2.0 * k3 - 3.0 * k2 + 1.0) * (_back + a.x) + (k3 - 2.0 * k2 + k) * fly * 0.36 + (3.0 * k2 - 2.0 * k3) * (b.x - _front) + (k3 - k2) * fly * 0.16; spot = A.z
				A.y = lerpf(a.y, b.y, k * k * (3.0 - 2.0 * k)) + lerpf(0.055, 0.29 + 0.13 * _spr, run) * mv * sin(PI * pow(k, 0.8)); tip[i] = off if k < 0.5 else strike; hold[i] = maxf(1.0 - smoothstep(0.0, 0.3, k), smoothstep(0.68, 1.0, k)); rel[i] = -0.5 * (1.0 - smoothstep(0.25, 0.75, k))
			if own: var g := xf * Vector3(A.x, 0.0, spot); A.y += clampf(W.height_at(g.x, g.z) - here.y, -0.36, 0.36) * (1.0 - _deck)
			if mv < 0.95:
				A = _stand(i, sd, xf, own, maxf(cr, _guard * 0.95), _skid).lerp(A, mv); hold[i] = lerpf(1.0, hold[i], mv)
			if _skid > 0.0: A = A.lerp(Vector3(sd * 0.13, 0.10 if i == 1 else 0.13, -0.40 if i == 1 else 0.20), _skid); tip[i] = lerpf(tip[i], -0.12 if i == 1 else 0.4, _skid); hold[i] = lerpf(hold[i], 1.0, _skid)
			if _rock: A = A.lerp(_grab[i + 2] + Vector3(0.0, 0.05, 0.16), climb); tip[i] = lerpf(tip[i], 0.22, climb); hold[i] = lerpf(hold[i], 1.0, climb); rel[i] *= 1.0 - climb
			else: A.z -= climb * 0.22; A.y += climb * maxf(0.0, sin(phase * TAU + PI * i)) * 0.42
			A.z -= stepf * (0.26 if i == 0 else -0.16); at[i] = A; _last[i] = A
			if own and hold[i] > 0.0: var toe := xf * Vector3(A.x, 0.0, A.z - 0.11); var heel := xf * Vector3(A.x, 0.0, A.z + 0.06); slope[i] = atan(clampf((W.height_at(toe.x, toe.z) - W.height_at(heel.x, heel.z)) / 0.17, -0.6, 0.6)) * (1.0 - _deck)
			var j: Vector3 = p._rest.root + hip + turned * Vector3(sd * 0.1, -0.04, 0.0); need = maxf(need, (j.y - A.y - sqrt(maxf(0.05, REACH * REACH - Vector2(j.x - A.x, j.z - A.z).length_squared()))) * smoothstep(0.3, 0.9, hold[i]))
		# no leg is asked to reach further than it can: the hips give way instead, and the foot stays where it stands
		_sink = maxf(need, lerpf(_sink, need, 1.0 - exp(-_dt * 12.0))); hip.y -= _sink * (1.0 - loose)
	p.skel.set_bone_pose_position(p._b.root, p._rest.root + hip); var back := turned.transposed()
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0; var thigh := Quaternion.IDENTITY; var lo := 0.0; var foot := Quaternion.IDENTITY
		if loose < 1.0:
			var d: Vector3 = at[i] - (p._rest.root + hip + turned * Vector3(sd * 0.1, -0.04, 0.0)); var D := clampf(d.length(), 0.22, REACH); var y := -d.normalized(); var x := Vector3(1.0, 0.0, -sd * (0.10 + cr * 0.35 + (climb * 0.75 if _rock else 0.0)) * (1.0 - run)); x = (x - y * x.dot(y)).normalized()
			var B := -acos(clampf((D * D - UPPER * UPPER - LOWER * LOWER) / (2.0 * UPPER * LOWER), -1.0, 1.0)); var a := PI - atan2(-LOWER * sin(B), -(UPPER + LOWER * cos(B))) - 0.025
			var th := Basis(x, y, x.cross(y)) * Basis(Vector3.RIGHT, a); lo = B + BEND; var shin := th * Basis(Vector3.RIGHT, lo); thigh = (back * th).get_rotation_quaternion()
			var flat := Basis(Vector3.UP, -sd * lerpf(0.16, 0.05, mv)) * Basis(Vector3.RIGHT, slope[i] - tip[i]); foot = Quaternion(Vector3.RIGHT, rel[i]).slerp((shin.transposed() * flat).get_rotation_quaternion(), hold[i])
		var fu := 0.0; var fl := 0.0; var fz2 := 0.0; var ff := -0.35
		if tuck > 0.0: fu = 2.1; fl = -2.3
		elif dn > 0.0: fu = 0.15 if i == 0 else 0.7; fl = -0.4 if i == 0 else -1.2
		elif swim > 0.0 and swim >= ride: var go := smoothstep(0.3, 1.6, p.speed_now); fu = lerpf(0.55 + sin(_swim * 1.3 + PI * i) * 0.35, sin(_swim * 2.6 + PI * i) * 0.28, go); fl = lerpf(-0.9 + sin(_swim * 1.3 + PI * i + 1.0) * 0.4, -0.18 - 0.18 * maxf(0.0, sin(_swim * 2.6 + PI * i + 0.8)), go); fz2 = sd * 0.25 * (1.0 - go); ff = lerpf(-0.5, -0.95 + 0.25 * sin(_swim * 2.6 + PI * i + 1.4), go)
		elif ride > 0.0: fu = 1.05; fl = -1.25; fz2 = sd * clampf(ride_width, 0.35, 1.05); ff = 0.20
		elif gl >= air: fu = -0.35 + sin(t * 1.9 + i * 0.7) * 0.10; fl = -0.35 - 0.3 * i; ff = -0.7
		elif _over > 0.0 and gl < 0.5: fu = lerpf(0.75, 1.95 + 0.30 * i, _over); fl = lerpf(-0.6, -1.75 + 0.55 * i, _over); fz2 = -0.60 * vault_side * _over; ff = -0.45
		else: var up := clampf(_vy / 6.0, -1.0, 1.0); fu = lerpf(0.55 if i == 0 else 0.15, 1.15 if i == 0 else -0.35, clampf(up, 0.0, 1.0)); fl = lerpf(-0.65 if i == 0 else -0.25, -1.45 if i == 0 else -0.55, clampf(up, 0.0, 1.0)); ff = -0.25 - 0.35 * maxf(0.0, up)
		p.skel.set_bone_pose_rotation(p._b["leg%du" % i], thigh.slerp(Quaternion.from_euler(Vector3(fu, 0.0, fz2)), loose)); _r("leg%dl" % i, lerpf(lo, fl, loose)); p.skel.set_bone_pose_rotation(p._b["foot%d" % i], foot.slerp(Quaternion(Vector3.RIGHT, ff), loose))
## A standing foot keeps its place in the world. When the body has turned or drifted away from it, it takes a small step,
## one foot after the other. Returns the ankle, seen from the body.
func _stand(i: int, sd: float, xf: Transform3D, own: bool, cr: float, skid: float) -> Vector3:
	var W: World = Game.world; var want := xf * Vector3(sd * (0.112 + 0.05 * cr), 0.0, (-0.05 if i == 0 else 0.05) * (1.0 + 2.2 * cr)) + xf.basis * Vector3(sd * 0.035, 0.0, -0.075) * maxf(0.0, -_ease * sd); if own: want.y = lerpf(clampf(W.height_at(want.x, want.z), want.y - 0.36, want.y + 0.36), want.y, _deck)
	var now: Vector3 = _plant[i]
	if now == Vector3.INF:
		var was: Vector3 = _last[i]; now = xf * (was - Vector3(0, 0.095, 0)); _from[i] = now; _go[i] = 0.0 if was.y > 0.15 or skid > 0.0 else 1.0
		if _go[i] >= 1.0: now.y = want.y
	var away := Vector2(now.x - want.x, now.z - want.z).length()
	if away > 0.9: now = want; _go[i] = 1.0
	elif _go[i] >= 1.0 and _go[1 - i] >= 0.8 and away > (0.10 if absf(_ease) < 0.7 else 0.045): _from[i] = now; _go[i] = 0.0
	var lift := 0.0
	if _go[i] < 1.0: _go[i] = minf(1.0, _go[i] + _dt * 5.5); var k: float = _go[i]; now = _from[i].lerp(want, k * k * (3.0 - 2.0 * k)); lift = 0.055 * sin(PI * k)
	_plant[i] = now; return xf.affine_inverse() * now + Vector3(0, 0.095 + lift, 0)
var ride_width := 0.45

# ---- climbing: two hands (0, 1) and two feet (2, 3) on holds that stay where they are in the stone while the body goes past.
# When a hand and the opposite foot are left too far behind, they let go together and take the next hold ahead.
const NEAR := [Vector3(-0.25, 1.52, 0.0), Vector3(0.25, 1.52, 0.0), Vector3(-0.19, 0.36, 0.0), Vector3(0.19, 0.36, 0.0)]
var _over := 0.0; var vault_side := 1.0
var _rock := false; var _hang := Vector3.ZERO; var _grab := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]      # seen from the body
var _hold := [Vector3.INF, Vector3.INF, Vector3.INF, Vector3.INF]; var _left := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]; var _pull := [1.0, 1.0]; var _was_at := Vector3.INF; var _drift := Vector3.ZERO; var _turn := 0
func _grips(dt: float, on: bool) -> bool:
	var W: World = Game.world; if W == null: return false
	var xf := p.skel.global_transform; var here: Vector3 = p.global_position; var back3 := xf.basis.z; var out := Vector2(back3.x, back3.z).normalized(); var side := Vector3(-out.y, 0.0, out.x) * -1.0; var away := Vector3(out.x, 0.0, out.y)
	if side.dot(xf.basis.x) < 0.0: side = -side
	if not on: _was_at = Vector3.INF; _hold = [Vector3.INF, Vector3.INF, Vector3.INF, Vector3.INF]; return _rock      # letting go: the last pose fades out
	var mid := W.stone_gap(here + Vector3(0, 0.95, 0), out); if mid == INF or absf(mid) > 2.0: return false
	if _was_at == Vector3.INF: _was_at = here; _drift = Vector3.ZERO; _hang = Vector3(0, 0, 0)
	var go := (here - _was_at) / maxf(dt, 0.004); _was_at = here; _drift = _drift.lerp(go.limit_length(3.0), minf(1.0, dt * 12.0)); var pace := _drift.length()
	# how far the body has to stay out, so that neither hip nor chest nor knee is in the stone
	var chest := W.stone_gap(here + Vector3(0, 1.30, 0), out); var knee := W.stone_gap(here + Vector3(0, 0.55, 0), out); var need := 0.33 - mid
	if chest != INF: need = maxf(need, 0.34 - chest)
	if knee != INF: need = maxf(need, 0.27 - knee)
	var inv := xf.affine_inverse(); var ahead := _drift.normalized() * 0.26 * clampf(pace / 1.0, 0.0, 1.0)
	for i in 4:
		var k := (i + 1) % 2 if i < 2 else i % 2      # the right hand goes with the left foot
		var n: Vector3 = NEAR[i]; var want := here + side * n.x + Vector3(0, n.y, 0) + ahead
		if _hold[i] == Vector3.INF: _hold[i] = _on_stone(W, want, out, away, mid); _left[i] = _hold[i]
		var far := Vector3(_hold[i]) - (want - ahead); far -= away * far.dot(away)
		if _pull[k] >= 1.0 and _pull[1 - k] >= 0.85 and far.length() > (0.22 if pace > 0.3 else 0.14) and (_turn == k or far.length() > 0.34):
			_pull[k] = 0.0; _turn = 1 - k
			for m in [k ^ 1, k + 2]: _left[m] = _hold[m]; var nm: Vector3 = NEAR[m]; _hold[m] = _on_stone(W, here + side * nm.x + Vector3(0, nm.y, 0) + ahead * 1.0 + _drift * 0.10, out, away, mid)
	for k in 2: _pull[k] = minf(1.0, _pull[k] + dt / lerpf(0.34, 0.20, clampf(pace / 2.0, 0.0, 1.0)))
	var sway := 0.0; var lift := 0.0
	for i in 4:
		var k := (i + 1) % 2 if i < 2 else i % 2; var e: float = _pull[k]; var f := e * e * (3.0 - 2.0 * e); var at := Vector3(_left[i]).lerp(_hold[i], f) + away * sin(PI * e) * (0.13 if i < 2 else 0.10); _grab[i] = inv * at
		var w := 1.0 - 0.8 * sin(PI * e); sway += (_grab[i].x - NEAR[i].x) * 0.18 + signf(NEAR[i].x) * w * 0.035; lift += (_grab[i].y - NEAR[i].y) * 0.12
	_hang = _hang.lerp(Vector3(clampf(sway, -0.12, 0.12), clampf(lift, -0.10, 0.10) - 0.05, clampf(need, -0.4, 0.8)), 1.0 - exp(-dt * 11.0)); return true
## the place on the stone in front of a point
func _on_stone(W: World, at: Vector3, out: Vector2, away: Vector3, mid: float) -> Vector3:
	var g := W.stone_gap(at, out); if g == INF or absf(g - mid) > 0.55: g = mid + 0.19 * (at.y - p.global_position.y - 0.95)
	return at - away * g
## bends arm i so that the wrist comes to `want` (seen from the body), elbow out and down, palm to the stone
func _reach(i: int, want: Vector3, k: float) -> void:
	var sd := -1.0 if i == 0 else 1.0; var C: Transform3D = p.skel.get_bone_global_pose(p._b.chest); var l1: Vector3 = p._rest["arm%db" % i]; var l2 := Vector3(sd * 0.012, -0.245, -0.018)
	var d: Vector3 = C.affine_inverse() * want - p._rest["arm%d" % i]; var a := l1.length(); var b := l2.length(); var D := clampf(d.length(), 0.16, a + b - 0.006); var y := d.normalized(); var pole := Vector3(sd * 0.9, -0.55, 0.30); pole = (pole - y * pole.dot(y)).normalized()
	var ca := clampf((a * a + D * D - b * b) / (2.0 * a * D), -1.0, 1.0); var e := y * ca * a + pole * sqrt(1.0 - ca * ca) * a
	var up := _along(e, Vector3(1.0, 0.0, sd * 0.6)) * _along(l1, Vector3.RIGHT).transposed(); var low := up.transposed() * _along(y * D - e, Vector3(0.3, 0.0, sd)) * _along(l2, Vector3.RIGHT).transposed()
	for q in [["arm%d" % i, up], ["arm%db" % i, low]]: var bone: int = p._b[q[0]]; p.skel.set_bone_pose_rotation(bone, p.skel.get_bone_pose_rotation(bone).slerp((q[1] as Basis).get_rotation_quaternion(), k))
static func _along(d: Vector3, side: Vector3) -> Basis:
	var y := -d.normalized(); var x := (side - y * side.dot(y)).normalized(); return Basis(x, y, x.cross(y))
