class_name WardenMotion extends RefCounted
## Moves a human skeleton: walking and running with planted feet, throwing, chopping, picking,
## jumping, gliding, swimming, climbing, riding, dodging, flinching and small idle habits.

const LEN := {"throw": 0.62, "chop": 0.62, "pick": 0.75, "wave": 1.7, "point": 0.8, "strap": 2.2, "stretch": 2.6, "brow": 3.0, "scatter": 0.9}
const HIP := 0.88; const KNEE := 0.48; const L1 := 0.402; const L2 := 0.462; const LEG := 0.86
var p: Player
var phase := 0.0
var t := randf() * 30.0
var routine := ""              # what a villager does when left alone: hammer tend gaze talk
var look := Vector2.ZERO       # wanted head yaw and pitch towards something interesting
var on_step := Callable()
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
	var s := v / sqrt(9.8 * LEG); var run := smoothstep(1.25, 2.1, s) * (1.0 - cr); var mv := smoothstep(0.02, 0.3, s) * (1.0 - ride) * (1.0 - swim) * (1.0 - maxf(air, gl)); var calm := _s("calm", v < 0.15 and p.grounded and not p.riding and act == "" and not p.crouching and not p.downed and not p.busy and p.lock == null, dt, 1.6)
	var duty := lerpf(0.62, 0.33, run); var amp := lerpf(0.30, 0.62, clampf(s / 2.4, 0.0, 1.0)); var stride := 2.0 * sin(amp) * LEG / duty * (1.0 + 0.15 * run); var was := phase
	phase += dt * minf(v / stride, 2.9) if climb < 0.5 else dt * 1.7; var c := phase * TAU
	if on_step.is_valid() and mv > 0.4 and int(phase * 2.0 + 0.1) != int(was * 2.0 + 0.1): on_step.call(run)
	var br := sin(t * 1.9)

	# ---- trunk
	var hip := Vector3(sin(c) * 0.018 * mv + sin(t * 0.55) * 0.022 * calm, 0.0, 0.0)
	hip.y = ((-absf(cos(c)) * 0.035 - 0.012) * (1.0 - run) + (absf(sin(c + 0.5)) * 0.075 - 0.045) * run) * mv - cr * 0.30 + br * 0.004 - clampf(_dip, -0.05, 0.42)
	var pitch := -0.05 * mv - 0.20 * run - cr * 0.34 + _lean.x - clampf(_dip, 0.0, 0.4) * 0.6 + _rec * 0.35; var yaw := cos(c) * lerpf(0.07, 0.15, run) * mv; var roll := sin(c) * 0.035 * mv + _lean.y + _rec * _side * 0.3 - sin(t * 0.55) * 0.018 * calm
	var cx := br * 0.014 - cr * 0.10 - _dip * 0.3; var cy := -cos(c) * lerpf(0.16, 0.34, run) * mv; var cz := -sin(c) * 0.03 * mv + sin(t * 0.55) * 0.02 * calm
	var ax := PackedFloat32Array([0.0, 0.0]); var ay := PackedFloat32Array([0.0, 0.0]); var az := PackedFloat32Array([0.0, 0.0]); var ex := PackedFloat32Array([0.0, 0.0])
	for i in 2:
		var q := cos(c + (PI if i == 0 else 0.0)); var sd := -1.0 if i == 0 else 1.0
		ax[i] = q * lerpf(0.38, 0.85, run) * mv - 0.10 * run * mv + br * 0.012 + cr * 0.35; az[i] = sd * (0.07 + 0.05 * run + cr * 0.22 + absf(_rec) * 0.6 + _dip * 0.8); ex[i] = 0.16 + (0.18 + maxf(0.0, q) * 0.25) * mv * (1.0 - run) + (1.35 + q * 0.30) * run * mv + cr * 0.6; ay[i] = -sd * 0.25 * run * mv

	# ---- in the air
	if air > 0.0:
		var up := clampf(_vy / 6.0, -1.0, 1.0); pitch = lerpf(pitch, -0.10 - 0.12 * up, air); cx = lerpf(cx, -0.06, air); hip.y = lerpf(hip.y, 0.0, air)
		for i in 2: var sd := -1.0 if i == 0 else 1.0; var fl := sin(t * 13.0 + i * 2.0) * 0.12 * maxf(0.0, -up); ax[i] = lerpf(ax[i], (1.5 if i == 0 else -0.5) * maxf(0.0, up) + 0.5 * maxf(0.0, -up), air); az[i] = lerpf(az[i], sd * (0.35 + 0.85 * maxf(0.0, -up) + fl), air); ex[i] = lerpf(ex[i], 0.7, air)
	if gl > 0.0:
		pitch = lerpf(pitch, -0.42, gl); roll += clampf(yr * 0.12, -0.45, 0.45) * gl; cx = lerpf(cx, 0.10, gl); cy *= 1.0 - gl; hip.y = lerpf(hip.y, sin(t * 1.7) * 0.02, gl)
		for i in 2: ax[i] = lerpf(ax[i], 2.95, gl); ay[i] *= 1.0 - gl; az[i] = lerpf(az[i], (1.0 if i == 0 else -1.0) * 0.14, gl); ex[i] = lerpf(ex[i], 0.12, gl)
	# ---- water: front crawl when moving, treading when still
	if swim > 0.0:
		var go := smoothstep(0.3, 1.6, v); _swim += dt * lerpf(2.2, 5.0, go); var w := _swim; pitch = lerpf(pitch, lerpf(-0.30, -1.38, go), swim); roll += sin(w) * 0.30 * go * swim; hip.y = lerpf(hip.y, lerpf(-0.42 + sin(t * 2.0) * 0.05, -0.18, go), swim); cx = lerpf(cx, 0.10 * go, swim); cy = 0.0
		for i in 2: var sd := -1.0 if i == 0 else 1.0; var pw := w + (PI if i == 0 else 0.0); ax[i] = lerpf(ax[i], lerpf(0.9 + sin(w * 1.3) * 0.25, PI - fposmod(pw, TAU) + PI * 0.5, go), swim); az[i] = lerpf(az[i], lerpf(sd * (0.75 + cos(w * 1.3) * 0.35), sd * 0.12, go), swim); ex[i] = lerpf(ex[i], lerpf(0.5, 0.25 + 0.7 * maxf(0.0, sin(pw)), go), swim)
	# ---- steep rock: hands reach in turn
	if climb > 0.0:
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
	if p.downed: _fall += dt
	else: _fall = maxf(0.0, minf(_fall, 0.8) - dt * 1.4)
	var dn := smoothstep(0.0, 0.7, _fall)
	if dn > 0.0: var kn := _env(_fall, 0.0, 0.3, 0.35, 0.7); pitch = lerpf(pitch, -1.42, smoothstep(0.35, 1.0, dn)); hip.y = lerpf(hip.y, -0.78, dn) + kn * 0.1; cx = lerpf(cx, 0.0, dn); roll = lerpf(roll, 0.12, dn)

	p.skel.set_bone_pose_position(p._b.root, p._rest.root + hip); _r("root", pitch, yaw, roll); _r("chest", cx, cy, cz)
	# ---- the head stays level and follows what is interesting
	_look = _look.lerp(look, minf(1.0, dt * 5.0)); var tilt := pitch if tuck == 0.0 else 0.0
	var ly := clampf(_look.x, -1.1, 1.1) + sin(t * 0.37) * 0.16 * calm + clampf(yr * 0.05, -0.3, 0.3) + hy; var steady := clampf(-(tilt + cx) * 0.75, -0.7, 1.0) * (1.0 - dn)
	_r("neck", steady * 0.4 - tuck * 0.5, -(cy + yaw) * 0.4 + ly * 0.4, 0.0); _r("head", steady * 0.6 - tuck * 0.4 + clampf(_look.y, -0.6, 0.6) + hx - br * 0.01 - _rec * 0.3, -(cy + yaw) * 0.6 + ly * 0.6, -roll * 0.5 + hz + _rec * _side * 0.2)
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0
		if tuck > 0.0: ax[i] = lerpf(ax[i], 1.3, tuck); ex[i] = lerpf(ex[i], 1.6, tuck); az[i] *= 1.0 - tuck
		if dn > 0.0: ax[i] = lerpf(ax[i], 2.2 if i == 0 else 0.6, dn); az[i] = lerpf(az[i], sd * 0.5, dn); ex[i] = lerpf(ex[i], 0.7, dn)
		_r("arm%d" % i, ax[i], ay[i], az[i]); _r("arm%db" % i, ex[i])
	_legs(hip, pitch, yaw, mv, run, duty, amp, cr, air, gl, swim, ride, climb, tuck, dn, knee, stepf, roll)
	p.skel.set_bone_pose_scale(p._b.eyes, Vector3(1, 0.1 if dn > 0.5 or fmod(t, 3.7) < 0.12 or _rec > 0.12 or (act == "stretch" and act_t > 0.6 and act_t < 1.7) else 1.0, 1))

func _legs(hip: Vector3, pitch: float, yaw: float, mv: float, run: float, duty: float, amp: float, cr: float, air: float, gl: float, swim: float, ride: float, climb: float, tuck: float, dn: float, knee: float, stepf: float, roll: float) -> void:
	var loose := maxf(maxf(maxf(air, gl), maxf(swim, ride)), maxf(tuck, dn)); var drop := knee
	if drop > 0.0: hip.y -= drop; p.skel.set_bone_pose_position(p._b.root, p._rest.root + hip)
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0; var u := 0.0; var lo := 0.0; var z := -sd * roll * 0.5
		if loose < 1.0:
			var q := phase + 0.5 * i; q -= floorf(q); var fz := 0.0; var fy := 0.0; var sw := 0.0
			if q < duty: fz = 1.0 - 2.0 * q / duty
			else: sw = (q - duty) / (1.0 - duty); fz = -cos(sw * PI); fy = sin(pow(sw, 0.75) * PI)
			var ty := 0.018 + fy * lerpf(0.10, 0.36, run) * mv + climb * maxf(0.0, sin(phase * TAU + PI * i)) * 0.42; var tz := -0.005 - fz * sin(amp) * LEG * mv - run * 0.05 * mv - climb * 0.22 - stepf * (0.26 if i == 0 else -0.16) + cr * (0.12 if i == 1 else -0.10) * (1.0 - mv)
			var hy := 0.92 + hip.y - 0.04 * cos(pitch); var hzz := -0.04 * sin(pitch) - sd * sin(yaw) * 0.1
			var dy := ty - hy; var dz := tz - hzz; var D := clampf(sqrt(dy * dy + dz * dz), 0.24, L1 + L2 - 0.001)
			lo = -acos(clampf((D * D - L1 * L1 - L2 * L2) / (2.0 * L1 * L2), -1.0, 1.0)); u = wrapf(atan2(dz, dy) - atan2(-L2 * sin(lo), -(L1 + L2 * cos(lo))) - pitch, -PI, PI); z += -sd * cr * 0.10
		var fu := 0.0; var fl := 0.0; var fz2 := 0.0
		if tuck > 0.0: fu = 2.1; fl = -2.3
		elif dn > 0.0: fu = 0.15 if i == 0 else 0.7; fl = -0.4 if i == 0 else -1.2
		elif swim > 0.0 and swim >= ride: var go := smoothstep(0.3, 1.6, p.speed_now); fu = lerpf(0.55 + sin(_swim * 1.3 + PI * i) * 0.35, sin(_swim * 2.6 + PI * i) * 0.28, go); fl = lerpf(-0.9 + sin(_swim * 1.3 + PI * i + 1.0) * 0.4, -0.18 - 0.18 * maxf(0.0, sin(_swim * 2.6 + PI * i + 0.8)), go); fz2 = sd * 0.25 * (1.0 - go)
		elif ride > 0.0: fu = 1.05; fl = -1.25; fz2 = sd * clampf(ride_width, 0.35, 1.05)
		elif gl >= air: fu = -0.35 + sin(t * 1.9 + i * 0.7) * 0.10; fl = -0.35 - 0.3 * i
		else: var up := clampf(_vy / 6.0, -1.0, 1.0); fu = lerpf(0.55 if i == 0 else 0.15, 1.15 if i == 0 else -0.35, clampf(up, 0.0, 1.0)); fl = lerpf(-0.65 if i == 0 else -0.25, -1.45 if i == 0 else -0.55, clampf(up, 0.0, 1.0))
		_r("leg%du" % i, lerpf(u, fu, loose), 0.0, lerpf(z, fz2, loose)); _r("leg%dl" % i, lerpf(lo, fl, loose))
var ride_width := 0.45
