class_name BeastMotion extends RefCounted
## Everything that moves on a beast: gaits with planted feet, breathing, springy follow-through,
## attacks with wind-up and recovery, flinches, falls and idle habits. Works in unscaled model space.

const HOVER := ["wisp", "cluster", "eyeling", "jelly", "bat", "moth", "dragonfly", "octopus"]
const BIRDS := ["avian", "raptor", "strider"]
const UPRIGHT := ["biped", "ape", "golem", "treant", "wisp", "eyeling", "cluster", "blob", "octopus", "jelly", "bat", "seahorse"]
const CURLERS := ["canine", "feline", "rodent", "hedgehog"]
const LOW_HEADS := ["flora_grazor", "bramlet"]   # heavy heads carried low: asleep they rest on the ground, not in it
const SWAYERS := ["fish", "serpent", "centipede", "seal", "worm", "lizard"]
const INSECT := ["moth", "dragonfly", "beetle"]
const GRAZE_DROP := {"bovine": -1.2, "elephant": -0.25, "sauropod": -1.35, "cervine": -1.55, "strider": -1.9, "turtle": -0.5, "hedgehog": -0.3}

## What a body does with each kind of move. First match wins.
const STYLE := {
	"melee": {"gore": ["bovine", "cervine"], "peck": ["avian", "raptor", "strider"], "swipe": ["ape", "biped", "golem", "treant", "mantis", "hopper"], "maul": ["ursine", "elephant", "sauropod", "feline"], "pinch": ["crab"], "sting": ["scorpion"], "bounce": ["blob", "snail", "hedgehog", "turtle", "beetle"], "whirl": ["cluster", "wisp", "eyeling", "jelly", "octopus", "seahorse", "bat", "moth", "dragonfly", "ray"], "bite": []},
	"projectile": {"hurl": ["ape", "biped", "golem", "treant"], "puff": ["blob", "snail", "cluster", "wisp", "eyeling", "jelly", "octopus", "seahorse", "crab", "beetle", "moth", "dragonfly", "spider"], "sting": ["scorpion"], "spit": []},
	"area": {"slam": ["ape", "biped", "golem", "treant", "mantis", "hopper"], "stomp": ["bovine", "cervine", "elephant", "sauropod", "ursine", "canine", "feline", "lizard", "rodent", "turtle", "hedgehog", "frog"], "nova": []},
	"dash": {"lunge": []},
	"roar": {"roar": []},
}
## Pose channels: pitch, height, forward, roll, yaw, chest, neck, head, jaw, arm, forearm, arm spread, tail, squash, wings, front feet lifted.
## First row is the wind-up, second the blow; the number is how long the blow is held.
const ACT := {
	"bite":   [[-0.08, -0.24, -0.34, 0, 0, -0.04, 0.42, -0.12, 0.65, 0.4, 0.5, 0.2, 0.35, 0.05, 0.6, 0], [0.04, -0.06, 0.62, 0, 0, 0.05, -0.42, 0.22, -0.02, 1.2, 0.3, 0, -0.35, -0.07, 0, 0], 0.05],
	"gore":   [[-0.16, -0.12, -0.34, 0, 0, -0.08, -0.72, 0.12, 0, 0, 0, 0, 0.3, 0.04, 0, 0], [0.24, 0.02, 0.62, 0, 0, 0.10, 0.62, 0.25, 0.3, 0, 0, 0, -0.4, -0.05, 0, 0.25], 0.07],
	"peck":   [[0.34, 0.05, -0.28, 0, 0, 0, 0.55, -0.2, 0.3, 0, 0, 0, -0.4, 0.04, 0.9, 0], [-0.50, -0.06, 0.52, 0, 0, 0, -0.55, 0.35, 0.5, 0, 0, 0, 0.5, -0.05, 0.25, 0], 0.05],
	"swipe":  [[0.10, 0.02, -0.18, 0, 0.42, 0.10, 0.10, 0, 0.2, 2.3, 0.7, 0.25, 0.1, 0, 0, 0], [-0.26, -0.12, 0.44, 0, -0.52, -0.14, -0.05, 0.12, 0.6, 0.55, 0.1, -0.2, -0.2, -0.04, 0, 0], 0.07],
	"maul":   [[0.50, 0.06, -0.20, 0.08, 0.12, 0.05, 0.10, -0.30, 0.6, 0, 0, 0, 0.3, 0, 0, 1], [-0.12, -0.16, 0.50, -0.05, -0.10, -0.05, -0.30, 0.2, 0.4, 0, 0, 0, -0.3, -0.06, 0, 0], 0.07],
	"pinch":  [[0.12, 0.02, -0.24, 0, 0.18, 0, 0, 0, 0, 0.5, 0.3, 0.8, 0, 0.05, 0, 0], [-0.08, -0.05, 0.56, 0, -0.10, 0, 0, 0, 0, -0.2, -0.3, -0.65, 0, -0.06, 0, 0], 0.08],
	"sting":  [[-0.06, -0.12, -0.16, 0, 0, 0, 0, 0, 0, 0.3, 0.2, 0.7, -0.22, 0.03, 0, 0], [0.10, 0.02, 0.32, 0, 0, 0, 0, 0, 0, 0.1, 0, 0.4, 0.62, -0.04, 0, 0], 0.08],
	"bounce": [[0.16, -0.10, -0.30, 0, 0, 0, -0.3, 0, 0.2, 0, 0, 0, 0.2, 0.26, 0, 0], [-0.20, 0.14, 0.70, 0, 0, 0, 0.25, 0, 0.4, 0, 0, 0, -0.2, -0.20, 0.4, 0], 0.06],
	"whirl":  [[0.30, 0.18, -0.40, 0, 0.5, 0, 0.1, 0, 0.2, 1.4, 0.4, 0.4, 0.3, 0.10, 0.9, 0], [-0.34, -0.10, 0.85, 0, -0.6, 0, -0.1, 0, 0.6, 0.4, 0, -0.2, -0.5, -0.14, -0.3, 0], 0.08],
	"spit":   [[0.16, -0.10, -0.18, 0, 0, 0.05, 0.52, 0.12, 0.12, 0.3, 0.3, 0.2, 0.2, 0.07, 0.7, 0], [-0.10, -0.03, 0.22, 0, 0, -0.04, -0.42, 0.10, 0.85, -0.5, 0, 0.2, -0.3, -0.08, 0.4, 0], 0.13],
	"hurl":   [[0.16, 0, -0.18, 0, 0.55, 0.12, 0.05, 0, 0.1, 2.75, 0.9, 0.2, 0.1, 0.03, 0, 0], [-0.28, -0.06, 0.30, 0, -0.55, -0.14, 0, 0.1, 0.5, 0.9, 0, -0.1, -0.2, -0.04, 0, 0], 0.08],
	"puff":   [[0.20, -0.08, -0.16, 0, 0, 0, 0.12, 0, 0.1, -0.4, 0, 0.3, 0.3, 0.22, 0.8, 0], [-0.20, 0.04, 0.26, 0, 0, 0, -0.12, 0, 0.7, 0.7, 0, 0.3, -0.4, -0.20, 0.2, 0], 0.11],
	"stomp":  [[0.62, 0.10, -0.08, 0, 0, 0.05, 0.10, -0.35, 0.4, 0.8, 0.5, 0.3, -0.2, 0, 0.8, 1], [-0.14, -0.26, 0.12, 0, 0, -0.05, -0.26, 0.20, 0.7, 0.2, 0, 0.5, 0.4, 0.12, -0.2, 0], 0.16],
	"slam":   [[0.26, 0.10, -0.12, 0, 0, 0.14, 0.25, 0, 0.3, 2.95, 0.4, 0.1, 0.2, -0.05, 0, 0], [-0.46, -0.30, 0.22, 0, 0, -0.20, 0.30, 0, 0.8, 0.75, 0, 0.25, -0.2, 0.08, 0, 0], 0.17],
	"nova":   [[0, -0.16, 0, 0, 0, 0, -0.3, 0, 0, -0.5, 0.4, -0.2, 0.3, 0.26, -0.5, 0], [0.12, 0.26, 0, 0, 0, 0, 0.4, 0, 0.8, 1.2, 0, 1.0, -0.5, -0.24, 1.2, 0], 0.18],
	"lunge":  [[-0.10, -0.34, -0.46, 0, 0, -0.06, -0.15, 0.1, 0, 0.2, 0.6, 0.2, 0.4, 0.10, 0.5, 0], [0.12, 0.10, 0.35, 0, 0, 0.12, 0.15, 0.05, 0.6, -0.9, 0, 0.2, -0.3, -0.16, -0.6, 0.4], 0.14],
	"roar":   [[-0.10, -0.16, -0.05, 0, 0, -0.05, -0.45, 0.2, 0, -0.3, 0.3, 0, 0.3, 0.10, -0.2, 0], [0.20, 0.03, 0.04, 0, 0, 0.12, 0.62, 0.18, 0.95, 0.5, 0.5, 0.9, -0.4, -0.07, 1.1, 0], 0.55],
}
const HABITS := ["look", "shake", "stretch", "scratch", "wag", "hop", "yawn"]
const HABIT_LEN := {"look": 2.6, "shake": 0.9, "stretch": 1.9, "scratch": 1.7, "wag": 1.6, "hop": 1.0, "yawn": 1.7}

var m: BeastModel
var phase := 0.0               # gait cycle, one unit per stride
var t := randf() * 50.0
var blink := 2.0
var near := true               # close enough for planted feet and habits
var emote := ""                # current habit
var emote_t := 0.0
var _next := randf_range(2.0, 7.0)
var _w := PackedFloat32Array([0, 0, 0, 0, 0, 0, 0])     # sleep graze fly alert down sit still
var _style := ""
var _wind := 0.0               # wind-up amount
var _wind_len := 0.4
var _rel := -1.0               # seconds since the blow was released
var _pace := 1.0               # heavy beasts recover slowly
var _flash := 0.0
var _recoil := 0.0             # spring: thrown back by a hit
var _recoil_v := 0.0
var _recoil_side := 0.0
var _lag := Vector3.ZERO       # spring: pitch, yaw, roll left behind by the body
var _lag_v := Vector3.ZERO
var _tip := Vector3.ZERO       # a second, slower spring for the ends of tails
var _tip_v := Vector3.ZERO
var _sq := 0.0                 # spring: squash and stretch
var _sq_v := 0.0
var _pos := Vector3.INF
var _yaw := 0.0
var _vy := 0.0
var _fall := 0.0
var _side := 1.0
var _air := 0.0                # hop progress above ground, for the landing
var _spin := 0.0
var _duty := 0.5
var _amp := 0.0
var _lift := 0.0
var freeze := 0.0              # a blow holds both sides still for an instant
var pant := 0.0               # out of breath: quick deep breathing, the head low
var tell := 0.0               # 0..1 through a wild wind-up: the last of it shows red, the moment to get out
var _back := Vector3.ZERO      # how far the back moves, so riders move with it
var _lin := Vector3.ZERO       # how the body travels, in its own frame and unscaled
var _om := 0.0                 # how fast it turns
var _mv := 0.0                 # 0 standing .. 1 stepping, so starts and stops settle
var _cad := 0.0                # strides per second
var _sweep: PackedVector3Array = []   # per leg: the way a planted foot travels under the body
var _rest: Array = []          # per leg: parent bone, hip, thigh, shin, foothold

func _init(model: BeastModel) -> void: m = model
func style(kind: String) -> String:
	var k: String = {"heal": "roar", "buff": "roar", "status": "projectile"}.get(kind, kind)
	var opts: Dictionary = STYLE.get(k, STYLE.melee)
	for s in opts: if opts[s].is_empty() or m.body in opts[s]: return s
	return "bite"
## Starts gathering for a move that lands after `secs`.
func windup(kind: String, secs: float) -> void: _style = style(kind); _wind_len = maxf(0.12, secs); _wind = 0.001; _rel = -1.0; emote = ""
## The blow itself. Without a wind-up it plays a quick one on its own.
func calm_down() -> void: _wind = 0.0; _rel = -1.0
func release(kind := "") -> void:
	if kind != "" or _style == "": _style = style(kind if kind != "" else "melee")
	_rel = 0.0; _wind = maxf(_wind, 0.35); emote = ""
func hurt(away: Vector3, force: float) -> void:
	_flash = 1.5; emote = ""; var local := away.rotated(Vector3.UP, -m.rotation.y) if away != Vector3.ZERO else Vector3(0, 0, 1)
	_recoil_v += (5.0 + 4.0 * force) * (0.6 if m.size > 2.5 else 1.0); _recoil_side = clampf(local.x, -1.0, 1.0); _sq_v += 2.2; _side = 1.0 if local.x >= 0.0 else -1.0
func land(force: float) -> void: _sq_v += clampf(force, 0.0, 3.0)
func habit(n: String) -> void: emote = n; emote_t = 0.0
func back_shift() -> Vector3: return _back * m.size

static func _x(a: float) -> Quaternion: return Quaternion(sin(a * 0.5), 0.0, 0.0, cos(a * 0.5))
func _rot(i: int, x := 0.0, y := 0.0, z := 0.0) -> void: if i >= 0: m.skel.set_bone_pose_rotation(i, Quaternion.from_euler(Vector3(x, y, z)))
func _ease(i: int, on: bool, dt: float, rate: float) -> float: _w[i] = move_toward(_w[i], 1.0 if on else 0.0, dt * rate); return smoothstep(0.0, 1.0, _w[i])

func step(dt: float) -> void:
	_flash = maxf(0.0, _flash - dt * 9.0)
	if freeze > 0.0: freeze -= dt; dt *= 0.06
	var body := m.body; var sz := m.size; var G := m.geo; var pose := m.pose; var speed := m.speed; t += dt
	var hover := body in HOVER; var hop := body == "hopper" or body == "frog" or body == "blob"; var bird := body in BIRDS; var up := body in UPRIGHT; var splay := body in BeastModel.SPLAY; var water := body in BeastModel.SWIM
	var sl := _ease(0, pose == "sleep", dt, 1.4); var gz := _ease(1, pose == "graze", dt, 2.0); var fl := _ease(2, pose == "fly" or pose == "swim", dt, 3.0); var al := _ease(3, pose == "alert", dt, 5.0); var si := _ease(5, pose == "sit" and (body in BeastModel.SITTERS or m.id == "grimharn"), dt, 2.2); var still := _ease(6, speed < 0.15, dt, 3.0)

	# ---- how the body really moved since the last frame drives the springs
	var gp := m.global_position; var yr := 0.0; var acc := 0.0; _moved = Vector3.ZERO
	if _pos.is_finite() and dt > 0.0:
		var v := (gp - _pos) / dt; if v.length() < 60.0: _moved = v; _vy = lerpf(_vy, v.y, minf(1.0, dt * 8.0))
		yr = clampf(wrapf(m.rotation.y - _yaw, -PI, PI) / dt, -7.0, 7.0); acc = clampf((speed - _spin) / maxf(dt, 0.004), -30.0, 30.0)
	_pos = gp; _yaw = m.rotation.y; _spin = speed
	var h := minf(dt, 0.034)
	var goal := Vector3(clampf(_vy * 0.05 + acc * 0.012, -0.5, 0.5), clampf(-yr * 0.20, -0.95, 0.95), clampf(yr * 0.05, -0.3, 0.3))
	_lag_v += ((goal - _lag) * 95.0 - _lag_v * 9.0) * h; _lag += _lag_v * h
	_tip_v += ((_lag * 1.35 - _tip) * 48.0 - _tip_v * 5.0) * h; _tip += _tip_v * h
	_recoil_v += (-_recoil * 210.0 - _recoil_v * 17.0) * h; _recoil += _recoil_v * h; var rc := clampf(_recoil, -0.4, 1.0)
	_sq_v += (-_sq * 240.0 - _sq_v * 15.0) * h; _sq += _sq_v * h

	# ---- attack channels
	var A := PackedFloat32Array(); A.resize(16); var roar := 0.0
	if _style != "":
		if _rel < 0.0: _wind = minf(1.0, _wind + dt / _wind_len)
		else: _rel += dt / _pace; _wind = maxf(0.0, _wind - dt * 14.0)
		var wu := 1.0 - pow(1.0 - _wind, 2.4); var row: Array = ACT[_style]; var hold: float = row[2]; var k := 0.0
		if _rel >= 0.0:
			if _rel < 0.07: k = smoothstep(0.0, 1.0, _rel / 0.07)
			elif _rel < 0.07 + hold: k = 1.0
			else: var q := _rel - 0.07 - hold; k = exp(-q * 7.5) * cos(q * 8.5)
			if _rel > 0.95 + hold: _style = ""; _rel = -1.0; _wind = 0.0
			if _style == "roar": roar = k
		var ra: Array = row[0]; var rb: Array = row[1]; var trem := sin(t * 47.0) * 0.015 * wu * float(_rel < 0.0)
		for i in 16: A[i] = ra[i] * wu + rb[i] * k
		A[0] += trem; A[7] += roar * sin(t * 41.0) * 0.05

	# ---- idle habits
	var e := 0.0; var et := 0.0; var fore := A[15]; var hroll := 0.0; var hyaw := 0.0; var wag := 0.0; var scratch := 0.0
	if emote == "" and near and still > 0.9 and pose in ["idle", "sit"] and _style == "":
		_next -= dt
		if _next < 0.0: _next = randf_range(3.5, 9.0); habit(HABITS[randi() % (5 if pose == "idle" else 7)] if pose == "idle" else (["look", "wag", "yawn", "scratch"][randi() % 4]))
	if emote != "":
		emote_t += dt / HABIT_LEN[emote]
		if emote_t >= 1.0 or speed > 0.6 or pose in ["sleep", "down", "alert"]: emote = ""
		else:
			et = emote_t; e = smoothstep(0.0, 0.2, et) * smoothstep(1.0, 0.75, et)
			match emote:
				"look": hyaw = sin(et * TAU) * 0.75 * e; hroll = sin(et * TAU + 0.8) * 0.12 * e
				"shake": A[3] += sin(t * 36.0) * 0.13 * e; hroll = -sin(t * 36.0 - 0.9) * 0.30 * e; A[12] += 0.1 * e
				"stretch": A[0] -= 0.26 * e * (0.0 if up or hover else 1.0); A[1] -= 0.18 * e; A[6] += 0.4 * e; A[8] += 0.5 * e; A[12] -= 0.3 * e; A[14] += 0.9 * e; A[9] += 1.6 * e if up else 0.0
				"scratch": if body in BeastModel.SITTERS: scratch = e; A[0] += 0.10 * e; A[3] += 0.14 * e; hroll = 0.35 * e; hyaw = 0.4 * e
				else: hyaw = 0.9 * e; A[6] -= 0.3 * e; A[14] += 0.35 * e
				"wag": wag = e; hroll = sin(et * PI) * 0.26
				"hop": var j := clampf((et - 0.25) / 0.45, 0.0, 1.0); A[1] += sin(j * PI) * 0.34; A[13] += 0.16 * smoothstep(0.0, 0.18, et) * (1.0 - smoothstep(0.18, 0.3, et)) + 0.18 * smoothstep(0.66, 0.74, et) * (1.0 - smoothstep(0.74, 1.0, et)); A[14] += 0.8 * e; fore = maxf(fore, 0.0)
				"yawn": A[6] += 0.32 * e; A[8] += 1.0 * e; A[0] += 0.05 * e

	# ---- gait: a planted foot travels back under the body exactly as fast as the ground passes, whatever way the beast moves or turns
	var L: float = G.leg; var scale := sz * m.scale.y
	if _rest.is_empty() and not m.legs.is_empty(): _read_legs()
	var lin := Vector3(0, 0, -speed / scale)
	if _moved.length() > speed * 0.4 and speed > 0.05: lin = _moved.rotated(Vector3.UP, -m.rotation.y) / scale; lin.y = 0.0
	_lin = _lin.lerp(lin, minf(1.0, dt * 14.0)); _om = lerpf(_om, yr, minf(1.0, dt * 10.0))
	if speed < 0.05 and _lin.length() * scale < 0.1: _lin = Vector3.ZERO
	var om := _om if absf(_om) > 0.35 else 0.0
	var u := _lin.length()
	for i in m.legs.size(): var F: Vector3 = _rest[i].foot; u = maxf(u, (_lin + Vector3(om * F.z, 0, -om * F.x)).length())
	if m.legs.is_empty(): u = maxf(u, speed / scale)
	var s := u * scale / sqrt(9.8 * L * sz); var run := smoothstep(0.75, 1.6, s); var trot := smoothstep(0.35, 0.75, s)
	var going := smoothstep(0.02, 0.12, s) * (1.0 - fl) * float(pose != "down" and pose != "sleep")
	_mv = move_toward(_mv, going, dt * 6.0); var mv := _mv
	_duty = lerpf(0.64, 0.36, run); _amp = lerpf(0.32, 0.62, clampf(s / 1.7, 0.0, 1.0))
	var sweep := 2.0 * sin(_amp) * L * clampf(s / 0.3, 0.4, 1.0); var cap := 4.6 if sz < 0.8 else 3.6
	if splay: _duty = 0.6; sweep = minf(0.62, 0.34 + s * 0.2) * maxf(L, 0.45); cap = 6.5 if sz < 0.8 else 4.5
	elif hop: _duty = 0.34; sweep = lerpf(1.0, 2.7, clampf(s, 0.0, 1.0)) * maxf(L, 0.4) * _duty
	elif m.legs.is_empty(): sweep = 1.3 * _duty
	var freq := u * _duty / sweep
	if freq > cap:
		# past the fastest cadence the feet leave the ground for longer instead of skating
		freq = cap
		if not hop: _duty = maxf(0.14, sweep * cap / u)
		else: sweep = u * _duty / cap
	if mv > 0.01: freq = maxf(freq, 1.5)   # a stopping beast puts its feet down where they belong
	_cad = freq; var per := _duty / maxf(freq, 0.001)
	_sweep.resize(m.legs.size())
	var far := minf(sweep * 1.5, maxf(L, 0.45) * 1.5)
	for i in m.legs.size(): var F: Vector3 = _rest[i].foot; _sweep[i] = ((_lin + Vector3(om * F.z, 0, -om * F.x)) * per).limit_length(far) if freq > 0.0 else Vector3.ZERO
	var was := phase; phase += dt * freq; var c := phase * TAU; _lift = L * lerpf(0.20, 0.34, run)
	if m.on_step.is_valid() and mv > 0.5 and not hover and fl < 0.5:
		if hop:
			if int(phase + 0.18) != int(was + 0.18): m.on_step.call(run)
		elif int(phase * 2.0) != int(was * 2.0): m.on_step.call(run)

	var pitch := A[0] + rc * 0.22 + _lag.x * 0.35; var y := A[1] * L; var z := A[2] * maxf(L, 0.35) - rc * 0.55; var roll := A[3] + rc * _recoil_side * 0.25; var yaw := A[4]; var chest := A[5]; var chest_y := 0.0; var sq := A[13] + _sq * 0.12
	var br := sin(t * (1.3 if sl > 0.5 else 2.3)); y += br * 0.010; sq += br * 0.008 * (1.0 + sl)
	if pant > 0.0: var pb := sin(t * 10.0); sq += pb * 0.030 * pant; y += pb * 0.018 * L * pant; pitch -= 0.10 * pant
	var air := 0.0; var hopk := 0.0
	if hop:
		var p := phase - floorf(phase); var gnd := 0.34
		if p < gnd: var g := p / gnd; sq += mv * (0.20 * sin(g * PI) if body == "blob" else 0.0); y -= sin(g * PI) * L * 0.30 * mv * float(body != "blob"); pitch += mv * lerpf(-0.20, 0.28, g)
		else: air = (p - gnd) / (1.0 - gnd); y += sin(air * PI) * maxf(L, 0.4) * lerpf(0.5, 0.95, run) * mv; pitch += mv * lerpf(0.28, -0.24, air); sq -= mv * (0.14 * sin(air * PI) if body == "blob" else 0.0)
		hopk = air; z += (maxf(0.0, (p - gnd) / (1.0 - gnd)) - p) * minf(sweep, L) * mv; roll *= 1.0 - mv
	elif m.legs.size() == 4 and not splay:
		y += (cos(c + 0.3) * 0.13 * run - absf(sin(c * 1.0)) * 0.045 * (1.0 - run)) * L * mv; pitch += (sin(c) * 0.15 * run + sin(c * 2.0) * 0.012) * mv; chest -= cos(c) * 0.15 * run * mv
		roll += sin(c) * 0.035 * (1.0 - run) * mv; yaw += cos(c) * 0.035 * (1.0 - run) * mv; chest_y = -cos(c) * 0.09 * (1.0 - run) * mv
	elif m.legs.size() == 2:
		y += (-absf(cos(c)) * 0.10 + 0.05 + run * 0.06 * absf(sin(c))) * L * mv; roll += sin(c) * 0.05 * mv; yaw += cos(c) * 0.08 * mv; chest_y = -cos(c) * 0.16 * mv; pitch -= (0.10 + run * (0.24 if bird else 0.18)) * mv
	elif m.legs.is_empty() and not water and not hover and fl < 0.5: sq += sin(c) * 0.07 * mv; z -= sin(c) * 0.05 * mv
	elif splay: y += sin(c * 2.0) * 0.015 * mv
	roll += clampf(_lag.z * speed * 0.16, -0.32, 0.32) * (1.0 + fl)
	if hover or fl > 0.0: y += (sin(t * 2.1) * 0.05 + sin(t * 1.27) * 0.025) * maxf(fl, 1.0 if hover else 0.0); pitch += clampf(_vy * 0.07, -0.55, 0.4) * fl; roll += sin(t * 0.9) * 0.03 * fl
	if bird: pitch -= fl * (0.30 + 0.25 * clampf(speed / 9.0, 0.0, 1.0))

	# lean into turns, look where it is going, and crouch just enough for long strides to reach
	chest_y += clampf(_om * 0.07, -0.3, 0.3); roll += clampf(_om * _lin.length() * scale * 0.012, -0.2, 0.2)
	if near and not splay and not hop and mv > 0.0:
		var sag := 0.0
		for i in m.legs.size():
			var q: Dictionary = m.legs[i]; var R: Dictionary = _rest[i]
			if not R.ground: continue
			var reach := (float(q.l1) + float(q.l2)) * 0.99; var high: float = R.hip.y - R.foot.y; var dz := absf(R.hip.z - R.foot.z) + absf(_sweep[i].z) * 0.5
			sag = maxf(sag, high - sqrt(maxf(reach * reach - dz * dz, high * high * 0.5)))
		y -= minf(sag, L * 0.2) * mv

	# ---- resting poses
	# a snail has nothing to lift: it creeps by drawing itself long and short, and what it carries lags behind
	var inch := 0.0; var rock := 0.0; var keel := 0.0
	if body == "snail": inch = sin(c) * mv; rock = sin(c - 1.4) * 0.11 * mv; keel = sin(c * 0.5) * 0.09 * mv
	var grounded := not hover and not water
	var long_sit := m.id.begins_with("ign")      # the hounds sit long and low, the head carried up and forward
	if si > 0.0: y = lerpf(y, G.sit_y - (0.035 if long_sit else 0.0), si); pitch = lerpf(pitch, G.sit * (0.84 if long_sit else 1.0), si) + A[0] * si
	if sl > 0.0 and grounded: y = lerpf(y, -maxf(0.0, float(G.belly) - (0.16 if m.id == "floestoke" else 0.03)), sl); pitch *= 1.0 - sl
	elif sl > 0.0: y -= 0.06 * sl; pitch -= 0.10 * sl
	if pose == "down": _fall += dt
	else: _fall = maxf(0.0, minf(_fall, 0.6) - dt * 1.6)
	var dn := 0.0
	if _fall > 0.0:
		var f := clampf(_fall / 0.42, 0.0, 1.0); dn = f * f; if _fall > 0.42: dn -= absf(sin((_fall - 0.42) * 11.0)) * exp(-(_fall - 0.42) * 7.0) * 0.16
		var over := 0.25 if m.id == "paddon" else 0.45 if m.id == "sandrel" else 2.9 if splay and not hover else (0.55 if hover or up else 1.42); y = lerpf(y, -(float(G.root) - float(G.half) * (0.80 if over < 2.0 else 1.1)) if not up else -float(G.root) * 0.55, dn); roll = lerpf(roll, _side * over, dn); pitch = lerpf(pitch, 1.25 if up and not hover else 0.0, dn)
	m.skel.set_bone_pose_position(m.b_root, m.rest_root + Vector3(sin(_flash * 38.0) * 0.03 * _flash, y - sq * float(G.root) * 0.5, -z)); _rot(m.b_root, pitch, yaw, roll); m.skel.set_bone_pose_scale(m.b_root, Vector3(1.0 + sq * 0.5, 1.0 - sq - inch * 0.05, 1.0 + sq * 0.5 + inch * 0.10))
	_back = Vector3(0, y - sq * float(G.root), -z)
	var curl := sl * (0.42 if body in CURLERS else 0.0)
	_rot(m.b_chest, chest + br * 0.010 + rock, chest_y + curl, keel)
	var mane := m.skel.find_bone("mane")      # a great mane hangs back from its own joint: level when its owner sits, lifting at a run
	if mane >= 0: _rot(mane, -(pitch + chest) * 0.20 * (1.0 - dn) - run * mv * 0.10 + sin(t * 2.3) * 0.025, sin(t * 1.7) * 0.02, 0.0)

	# ---- neck and head keep the eyes level while the body works
	var nd: float = GRAZE_DROP.get(body, -0.35 if up else -0.95); var nib := maxf(0.0, sin(t * 5.5)) * gz; var calm := (1.0 - mv) * (1.0 - gz) * (1.0 - sl) * (1.0 - al)
	var steady := -(pitch * 0.55 + chest * 0.7) * (0.0 if up else 1.0) * (1.0 - sl) * (1.0 - dn) * (1.0 if _style == "" else 0.25)
	var ny := m.look_yaw * 0.45 + clampf(yr * 0.14, -0.55, 0.55) + hyaw * 0.5 + sin(t * 0.45) * 0.10 * calm + curl * 1.5; var bob := sin(c * 2.0 + 0.5) * (0.14 if bird else 0.045) * mv * (1.0 - run * 0.5)
	_rot(m.b_neck, nd * gz + nib * 0.10 - (-0.16 if m.id == "floestoke" else (0.0 if up else (0.12 if m.id in LOW_HEADS else 0.42))) * sl + al * 0.14 + br * 0.018 + A[6] + steady * 0.6 + bob - rc * 0.55 - dn * 0.3 - si * G.sit * 0.35 - (0.16 * si if long_sit else 0.0) - rock - absf(inch) * 0.06 - cos(c) * 0.13 * mv * float(body == "snail"), ny, -keel)
	_rot(m.b_head, _tip.x * 0.16 + (0.12 * si if long_sit else 0.0) - nd * 0.35 * gz - (0.0 if m.id in LOW_HEADS else 0.18) * sl + A[7] + steady * 0.4 + (0.08 * sl if m.id == "floestoke" else 0.0) - bob * 0.8 + sin(t * 0.7) * 0.03 + rc * 0.25 - si * G.sit * 0.25, _tip.y * 0.18 + m.look_yaw * 0.45 + hyaw * 0.6 + sin(t * 0.45 - 0.5) * 0.12 * calm + curl * 0.8, hroll + _lag.z * 0.4 + _recoil_side * rc * 0.3)
	_rot(m.b_jaw, -clampf(A[8], -0.05, 1.0) * 0.62 - nib * 0.22 - al * 0.06 - rc * 0.35 - dn * 0.25 - run * mv * (0.16 + 0.08 * sin(c)))
	blink -= dt; if blink < -0.13: blink = randf_range(1.4, 5.0) if randf() > 0.2 else 0.12
	if m.b_eyes >= 0:
		var open := clampf((1.0 + al * 0.10 - 0.35 * clampf(_wind, 0.0, 1.0) - (1.0 if blink < 0.0 else 0.0) - clampf(rc * 2.2, 0.0, 0.85) - (0.85 * e if emote == "yawn" or emote == "shake" else 0.0)) * (1.0 - sl) * (1.0 - dn), 0.07, 1.12)
		m.skel.set_bone_pose_scale(m.b_eyes, Vector3.ONE * 0.001 if m.b_lids >= 0 and open < 0.3 else Vector3(1, open, 1))
	var white := minf(_flash, 1.0); var red := smoothstep(0.55, 0.75, tell) * (0.30 + 0.22 * sin(t * 30.0))
	m.mat.set_shader_parameter("flash", Color(1.0, 0.96, 0.88, white * white * 0.5) if white * white * 0.5 >= red else Color(1.0, 0.22, 0.12, red))

	# ---- legs
	if not m.legs.is_empty(): _legs(c, y, z, mv, fl if hover or not splay else 0.0, sl, dn, al, fore, scratch, hop, hopk, bird, splay, run, trot, si)

	# ---- tails, trunks, wings, arms
	var n := m.tails.size(); var sway := body in SWAYERS; var ta := (0.20 + 0.24 * minf(1.0, s) if sway else 0.09 + 0.05 * mv) * (1.0 - sl * 0.75) * (1.0 - dn); var tf := (2.2 + minf(s, 1.6) * 5.0) if sway else 1.7 + mv * 2.2
	for i in n:
		var k := float(i + 1) / n; var lx := lerpf(_lag.x, _tip.x, k); var ly := lerpf(_lag.y, _tip.y, k); var soft := 1.9 / n
		var tx := A[12] * (1.0 if body == "scorpion" else soft * 0.55) + lx * soft * 0.8 + rc * 0.25 * soft - run * mv * 0.12 * soft + cos(c - k * 2.0) * 0.18 * run * mv * soft - gz * 0.05 - si * float(i == 0) * (0.30 if body == "canine" else float(G.sit) * 1.05 + 0.12)
		var ts := si if body == "canine" and i < 3 else 0.0; tx -= ([0.42, 0.04, 0.06] if m.id.begins_with("ign") else [0.42, -0.06, 0.05])[mini(i, 2)] * ts
		tx -= (0.34 if m.id == "grimharn" else 0.14) * si   # the tail lies along the ground, not through it
		if body in ["jelly", "wisp"]: tx += 0.12 * sin(t * 2.0 - k * 2.0) - speed * 0.05
		_rot(m.tails[i], tx, sin(t * tf - k * 2.4) * ta + ly * soft + (sin(t * 15.0 - k * 1.4) * 0.42 * wag * soft) + curl * 1.1 * soft + ([0.24, 0.10, 0.04] if m.id.begins_with("ign") else [0.55, 0.22, 0.10])[mini(i, 2)] * ts, 0.0)
	for i in m.trunk.size(): _rot(m.trunk[i], sin(t * 1.2 - i * 0.7) * 0.10 - gz * (0.15 - nib * 0.2) + A[8] * 0.45 - A[0] * 0.2 + _lag.x * 0.5, sin(t * 0.8 - i * 0.5) * 0.08 + _tip.y * 0.35)
	for q in m.wings: _wing(q, body, sz, speed, hover, fl, mv, s, c, dn, A[14] + e * 0.0, air)
	for q in m.arms:
		var sd: float = q[2]; var pa := c + (PI if sd > 0.0 else 0.0); var lead := 1.0 if (sd > 0.0 or _style in ["slam", "nova", "roar", "stomp", "pinch", "sting", "lunge"]) else 0.35
		if splay: _rot(q[0], 0.0, sd * (A[11] * 0.8 + sin(t * 1.1 + sd) * 0.07 + al * 0.25), sd * A[9] * -0.35); _rot(q[1], A[10], sd * (sin(t * 1.7) * 0.06 + A[11] * 0.3)); continue
		var knuckle := body == "ape"; var sw := cos(pa) * (0.55 if knuckle else 0.42 + 0.25 * run) * mv
		_rot(q[0], sw + A[9] * lead + sin(t * 1.5 + sd) * 0.04 - _lag.x * 0.3 - rc * 0.5 + dn * 1.9, 0.0, sd * (0.04 + A[11] * 0.55 + rc * 0.4 + absf(_lag.z) * 0.3 + dn * 0.5)); _rot(q[1], maxf(0.0, cos(pa)) * 0.35 * mv + run * 0.5 * mv + A[10] * lead)
	if m.b_orbit >= 0: _rot(m.b_orbit, _lag.x, t * 0.8 + _orbit, 0.15 + _lag.z); _rot(m.b_orbit2, 0.2, -t * 0.55 - _orbit * 1.2, 0.0); _orbit += dt * (mv * 2.0 + absf(A[13]) * 30.0 + _wind * 6.0)
var _orbit := 0.0
var _moved := Vector3.ZERO

func _read_legs() -> void:
	for q in m.legs:
		var par := m.skel.get_bone_parent(q.u); var hip := m.skel.get_bone_global_rest(q.u).origin
		var R := {"par": par, "hip": hip, "seat": m.skel.get_bone_rest(q.u).origin, "a": Vector3.DOWN * 0.2, "c": Vector3.DOWN * 0.2, "foot": hip + Vector3.DOWN * 0.3, "ground": false, "two": q.has("l1")}
		if R.two:
			var knee := m.skel.get_bone_global_rest(q.l).origin; R.foot = Vector3(q.get("fx", knee.x), q.fy, q.fz); R.a = knee - hip; R.c = R.foot - knee
			# arms held up, hanging fins and the like are not feet that carry weight
			R.ground = q.fy < maxf(0.14, rest_height() * 0.22)
		_rest.append(R)
func rest_height() -> float: return m.rest_root.y
## Puts the foot of one leg at `goal` (model space) by bending the knee and aiming the hip, whatever the body is doing.
func _reach(q: Dictionary, R: Dictionary, goal: Vector3, side_on: bool, fold: float) -> Array:
	var a: Vector3 = R.a; var c: Vector3 = R.c; var want: Vector3 = m.skel.get_bone_global_pose(R.par).affine_inverse() * goal - R.seat
	var n := Vector3.RIGHT
	if side_on:
		n = a.cross(c)
		if n.length_squared() < 1e-6: n = a.cross(Vector3.UP)
		n = n.normalized()
	var ap := a - n * a.dot(n); var cp := c - n * c.dot(n); var l1 := maxf(ap.length(), 0.01); var l2 := maxf(cp.length(), 0.01); var h := a.dot(n) + c.dot(n)
	var D := clampf(sqrt(maxf(want.length_squared() - h * h, 0.0001)), absf(l1 - l2) + 0.02, l1 + l2 - 0.002)
	var bend := ap.signed_angle_to(cp, n)
	var rho := acos(clampf((D * D - l1 * l1 - l2 * l2) / (2.0 * l1 * l2), -1.0, 1.0)) * (signf(bend + 0.0001) if side_on else float(q.fold))
	var knee := Quaternion(n, wrapf(rho - bend, -PI, PI))
	var v := a + knee * c
	var hipq := Quaternion(v.normalized(), want.normalized()) if want.length_squared() > 1e-6 else Quaternion.IDENTITY
	if fold != 0.0: knee = Quaternion(n, fold) * knee   # the wrist folds as the foot swings through
	return [hipq, knee]

# Foot path over one cycle: x is +0.5 where the foot lands, -0.5 where it leaves the ground, y its height while it swings back.
func _foot(p: float) -> Vector2:
	p -= floorf(p)
	if p < _duty: return Vector2(0.5 - p / _duty, 0.0)
	var q := (p - _duty) / (1.0 - _duty); return Vector2(-0.5 * cos(q * PI), pow(maxf(sin(q * PI), 0.0), 0.6))
func _legs(c: float, y: float, z: float, mv: float, fl: float, sl: float, dn: float, al: float, fore: float, scratch: float, hop: bool, air: float, bird: bool, splay: bool, run: float, trot: float, sit: float) -> void:
	var four := m.legs.size() == 4; var L: float = m.geo.leg; var loose := maxf(fl, dn)
	for li in m.legs.size():
		var q: Dictionary = m.legs[li]; var R: Dictionary = _rest[li]; var i: int = q.i; var back: bool = q.back
		var sd := -1.0 if i % 2 == 0 else 1.0; var pair := i / 2
		if m.body == "octopus": sd = 1.0 if i < 4 else -1.0; pair = i % 4
		var off: float
		if hop: off = 0.0
		elif splay: off = 0.5 * ((pair + i % 2) % 2) + pair * 0.07
		elif four: off = lerpf(lerpf([0.25, 0.75, 0.0, 0.5][i], [0.5, 1.0, 0.0, 0.5][i], trot), [0.5, 0.64, 0.0, 0.14][i], run)
		else: off = 0.5 * i
		var ft := _foot(phase + off)
		var idle := sin(t * 1.3 + i * 1.7) * 0.02
		var hipq := Quaternion.IDENTITY; var kneeq := Quaternion.IDENTITY; var solved := false
		if near and R.two and R.ground and loose < 1.0:
			var goal: Vector3 = R.foot + _sweep[li] * ft.x * mv; goal.y += ft.y * _lift * mv
			if hop:
				var a := smoothstep(0.0, 0.16, air) * (1.0 - smoothstep(0.86, 1.0, air)) * mv; goal.y += y * a + sin(air * PI) * L * 0.22 * mv; goal.z += (-z) * a + (0.30 * cos(air * PI) * L * a if back else -0.25 * L * a)
			if sl > 0.0: goal = goal.lerp(goal + (R.foot - R.hip) * Vector3(0.35, 0, 0) + Vector3(0, 0, -L * (0.05 if back else 0.62)), sl) if not splay else goal.lerp(R.foot + (R.foot - R.hip) * Vector3(0.22, 0, 0.22), sl)
			if sit > 0.0 and back and not splay: goal += Vector3(signf(R.foot.x) * L * 0.08, 0, -L * 0.5) * sit   # hind paws come forward so the haunch can fold flat
			if sit > 0.0 and back and m.id.begins_with("ign"): goal.y += L * 0.13 * sit     # their long hind foot lies along the ground, not through it
			if scratch > 0.0 and back and i == 3: goal = goal.lerp(R.hip + Vector3(0, L * 0.1 + y, -L * (0.75 + 0.14 * sin(t * 32.0))), scratch)
			if al > 0.0 and splay: goal += (R.foot - R.hip) * Vector3(0.08, 0, 0.08) * al
			var s := _reach(q, R, goal, splay, 0.0 if bird or splay else -ft.y * 0.3 * mv); hipq = s[0]; kneeq = s[1]; solved = true
		if not solved:
			if splay or (not R.ground and not four):
				hipq = Quaternion.from_euler(Vector3(0.0, sd * ft.x * 0.7 * mv + idle, sd * (ft.y * 0.3 * mv + sl * 0.2 - fl * 0.5 + al * 0.10))); kneeq = Quaternion.from_euler(Vector3(0, 0, -sd * (sl * 0.3 + ft.y * 0.2 * mv + al * 0.12)))
			else: hipq = _x(ft.x * 2.0 * _amp * mv + idle * 0.5); kneeq = _x(-ft.y * (0.7 + run * 0.5) * mv * (-1.0 if bird else 1.0))
		if splay:
			if dn > 0.0: hipq = hipq.slerp(Quaternion.from_euler(Vector3(0, 0, sd * 0.9 + sin(t * 9.0 + i * 2.0) * 0.12 * exp(-_fall))), dn); kneeq = kneeq.slerp(Quaternion.from_euler(Vector3(0, 0, -sd * 1.5)), dn)
		else:
			if fore > 0.0 and not back and four: hipq = hipq.slerp(_x(0.95 - 0.25 * (i % 2)), fore); kneeq = kneeq.slerp(_x(-1.25), fore)
			if loose > 0.0: var fu := (-0.6 if bird else (-0.95 if not four else 0.2)) if fl > dn else (0.35 if i % 2 else -0.1); var fo := (-0.15 if bird else -0.7) if fl > dn else -0.35; hipq = hipq.slerp(_x(fu), loose); kneeq = kneeq.slerp(_x(fo), loose)
		m.skel.set_bone_pose_rotation(q.u, hipq); if q.l >= 0: m.skel.set_bone_pose_rotation(q.l, kneeq)
func _wing(q: Array, body: String, sz: float, speed: float, hover: bool, fl: float, mv: float, s: float, c: float, dn: float, spread: float, _air_k: float) -> void:
	var sd: float = q[2]
	if body == "ray" or body == "seal":
		var w := t * (1.6 + minf(s, 1.5) * 2.4); var f := sin(w) * 0.38 if body == "ray" else sin(c) * 0.32 * mv
		_rot(q[0], cos(w) * 0.10 if body == "ray" else 0.0, sd * spread * -0.2, sd * (f + spread * 0.4)); _rot(q[1], 0, 0, sd * sin(w - 0.9) * 0.42); return
	var fr := 34.0 if body in ["dragonfly", "beetle"] else (13.0 if body == "moth" else clampf(9.5 / sqrt(maxf(sz, 0.4)), 3.0, 12.0)); fr *= 1.0 + clampf(_vy * 0.12, -0.25, 0.6)
	var air := (1.0 if hover else fl) * (1.0 - dn); var glide := 0.18 if speed > 6.0 and fmod(t, 7.0) > 3.2 and not hover and _vy < 0.6 else 1.0; _beat = lerpf(_beat, glide, 0.08)
	_wph += 0.0; var w2 := t * fr; var f2 := sin(w2); var open := clampf(air + clampf(spread, 0.0, 1.0) * 0.8, 0.0, 1.15)
	if body in INSECT: _rot(q[0], 0.0, -sd * 0.9 * (1.0 - open), sd * (f2 * 0.6 * open + 0.15)); _rot(q[1], 0.0, 0.0, sd * sin(w2 - 0.7) * 0.2 * open); return
	# the outer wing trails the stroke and folds on the way up; a folded wing tucks in short against the flank
	if body not in INSECT: var tuck := clampf(open * 1.5, 0.0, 1.0); m.skel.set_bone_pose_scale(q[0], Vector3.ONE * lerpf(0.74, 1.0, tuck)); m.skel.set_bone_pose_scale(q[1], Vector3.ONE * lerpf(0.62, 1.0, tuck))
	_rot(q[0], cos(w2) * 0.16 * air * _beat, -sd * 1.22 * (1.0 - open), sd * (f2 * 0.66 * _beat * air + 0.12 * air - 0.55 * (1.0 - open) + spread * 0.55 + _lag.z * 0.4)); _rot(q[1], 0.0, -sd * (0.35 * (1.0 - open) + maxf(0.0, cos(w2)) * 0.30 * air * _beat), sd * (sin(w2 - 1.0) * 0.50 * _beat * air - dn * 0.4))
var _beat := 1.0
var _wph := 0.0
