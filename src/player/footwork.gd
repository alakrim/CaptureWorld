class_name Footwork extends RefCounted
## Decides when each foot leaves the ground and where it comes down again. A foot that stands keeps its place in the
## world, whatever the body does above it. A foot in the air looks ahead: it lands where the body will need it when it
## arrives, so the last steps of a stop fall short, the first of a run push from behind, and an about-turn turns on a
## planted boot. Foot 0 is the left one.

const REACH := 0.783
const SOLE := 0.095                        # the ankle above a flat boot
var p: Player
var phase := 0.0
var going := false                         # the feet follow the cycle; else they stand and shuffle
var down := [true, true]
var spot := [Vector3.INF, Vector3.INF]     # where a foot stands, in the world
var turn := [0.0, 0.0]                     # and which way its toes point there
var k := [1.0, 1.0]                        # how far it is on its way through the air
var ankle := [Vector3(-0.112, SOLE, -0.05), Vector3(0.112, SOLE, 0.05)]      # what the legs have to reach, seen from the body
var tip := [0.0, 0.0]                      # boot tipped over the ball of the foot (above 0) or the heel (below)
var toe := [0.0, 0.0]
var hold := [1.0, 1.0]                     # 1: the boot lies as the ground wants it, 0: it hangs from the shin
var rel := [0.0, 0.0]
var duty := 0.6
var freq := 1.2
var lack := [0.0, 0.0]                     # how much too short the leg is that stands on it
var stood := 0.0                           # seconds since both feet came to rest
var _from := [Vector3.ZERO, Vector3.ZERO]
var _tip0 := [0.0, 0.0]
var _since := [1.0, 1.0]
var _strike := [0.0, 0.0]
var _small := [false, false]
var _about := false
var _travel := 0.5
var skip := 0.0                           # the cycle was cut short by this much: the body above catches up smoothly

func _init(player: Player) -> void: p = player
static func _s(x: float, a: float, b: float) -> float: return smoothstep(a, b, x)

## where the ankle is (back, up) when the boot has tipped over its ball or its heel, from the place it stands on
static func rolled(t: float) -> Vector2:
	if t > 0.0: return Vector2(-0.097 + 0.097 * cos(t) - 0.065 * sin(t), 0.030 + 0.065 * cos(t) + 0.097 * sin(t))
	return Vector2(0.065 - 0.065 * cos(t) - SOLE * sin(t), -0.065 * sin(t) + SOLE * cos(t))

func q(i: int) -> float: var x := phase + 0.5 * i; return x - floorf(x)
## which foot is about to come down: 1 right, -1 left, 0 neither
func landing() -> float:
	if not down[0] and (down[1] or k[0] > k[1]): return -1.0
	return 1.0 if not down[1] else 0.0

## feet lifted off all ground (a jump, the saddle, the water): they find a new place afterwards
func leave(at: Array) -> void: spot = [Vector3.INF, Vector3.INF]; going = false; ankle = at; down = [true, true]; _small = [false, false]; k = [1.0, 1.0]

func _touch(xf: Transform3D, v: float, yaw: float) -> void:
	if v < 1.0:
		for i in 2: down[i] = false; _small[i] = true; k[i] = 0.35 if i == 0 else 0.15; _from[i] = xf * ((ankle[i] as Vector3) - Vector3(0, SOLE, 0)); turn[i] = yaw
		return
	going = true; phase = 0.02; down = [true, false]; k = [1.0, 0.35]; spot[0] = xf * Vector3(-0.07, 0.0, -0.22); turn = [yaw, yaw]; _since = [0.0, 1.0]; _strike = [0.0, 0.0]; _from[1] = ankle[1]; _tip0[1] = 0.3

func step(dt: float, xf: Transform3D, inv: Transform3D, yaw: float, v: float, goal: float, run: float, spr: float, low: float, at_ease: float, guard: float, ground: Callable) -> void:
	if (spot[0] == Vector3.INF or spot[1] == Vector3.INF) and down[0] and down[1]: _touch(xf, v, yaw)
	var turning := p.pivot > 0.0; var move := v > 0.12 or goal > 0.1
	# ---- the beat: how many cycles a second, and for how much of one a foot stays down
	var fast := clampf(v / Steering.RUN, 0.0, 1.0)
	freq = lerpf(lerpf(0.86, 1.30, clampf(v / Steering.WALK, 0.0, 1.0)), lerpf(1.80, 1.42, fast) + 0.45 * spr, run)
	duty = lerpf(0.62, lerpf(0.60, 0.215, _s(fast, 0.05, 1.0)) - 0.025 * spr, run)
	if turning: freq = 1.75; duty = 0.52
	elif goal < 0.1: freq = maxf(freq, 1.55); duty = maxf(duty, 0.5)
	_travel = v * duty / freq
	if turning and not _about: _plant(xf)
	_about = turning
	if going and not move and down[0] and down[1]: going = false; stood = 0.0
	if not going and move: _set_off(inv, yaw)
	skip *= exp(-dt * 9.0)
	if going: phase += dt * freq
	else: stood += dt
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0; _since[i] += dt
		if down[i]: _stand(i, sd, dt, xf, inv, yaw, run, spr, low, at_ease, guard, ground)
		elif _small[i]: _shuffle(i, sd, dt, xf, inv, yaw, low, at_ease, guard, ground)
		else: _fly(i, sd, dt, xf, inv, yaw, v, goal, run, spr, ground)

## the foot that is furthest behind goes first
func _set_off(inv: Transform3D, _yaw: float) -> void:
	going = true; var w := p.way_wanted(); var d := inv.basis * w if w != Vector3.ZERO else Vector3(0, 0, -1); var far := [0.0, 0.0]
	for i in 2: far[i] = -(inv * (spot[i] as Vector3)).dot(d) if down[i] and spot[i] != Vector3.INF else 1.0
	var first := 0 if far[0] > far[1] else 1
	var next := duty + 0.01 - 0.5 * first; skip = wrapf(skip + phase - next, -0.5, 0.5); phase = next; _small = [false, false]
	for i in 2: if not down[i]: _lift(i, 0.25)
func _lift(i: int, from := 0.0) -> void: down[i] = false; _small[i] = false; k[i] = from; _from[i] = ankle[i]; _tip0[i] = tip[i]

## an about-turn: the next foot comes down quickly, far out in front, toes already turning
func _plant(_xf: Transform3D) -> void:
	var i := 1 if landing() > 0.0 else 0
	if landing() == 0.0: i = 1 if p.turn_side() > 0.0 else 0
	if down[i]: _lift(i, 0.3)
	going = true; var next := 1.0 - 0.09 * freq - 0.5 * i; skip = wrapf(skip + phase - next, -0.5, 0.5); phase = next

## coming down: where, seen from the body as it will be then
func _aim(i: int, sd: float, left: float, v: float, goal: float, run: float) -> Array:
	var ahead := p.peek(left); var vel: Vector3 = ahead[1]; var v1 := vel.length(); var yaw1: float = ahead[2]; var d := Vector3(0, 0, -1)
	if v1 > 0.25: d = Basis(Vector3.UP, -yaw1) * (vel / v1)
	var far := v1 * duty / freq * lerpf(0.47, 0.37, run) - clampf(p.gain_now(), -14.0, 14.0) * 0.006
	if p.pivot > 0.0 and i == (0 if q(0) > q(1) else 1) and _about:
		if v1 > 0.25 and vel.dot(p.vel) > 0.0: far = v1 * 0.055 + 0.24
	elif goal < 0.1: far = minf(Steering.halt(v1).x + (0.10 if v1 > 0.3 else -0.07), 0.42)
	var out := lerpf(0.105, lerpf(0.075, 0.055, run), clampf(v1 / 1.5, 0.0, 1.0))
	return [Vector3(sd * out, 0.0, 0.0) + d * far, yaw1 + (p.turn_side() * 0.75 if p.pivot > 0.0 and v1 > 0.25 and vel.dot(p.vel) > 0.0 else 0.0)]

func _fly(i: int, sd: float, dt: float, xf: Transform3D, inv: Transform3D, yaw: float, v: float, goal: float, run: float, spr: float, ground: Callable) -> void:
	var left := (1.0 - q(i)) / freq
	if q(i) < duty * 0.5: left = 0.0
	k[i] = 1.0 if left <= dt else k[i] + (1.0 - k[i]) * dt / left
	var aim := _aim(i, sd, left, v, goal, run); var e: Vector3 = aim[0]; var x: float = k[i]
	var size := lerpf(lerpf(0.55, 1.0, clampf(v / 1.5, 0.0, 1.0)), lerpf(0.42, 1.0, clampf((v - 0.6) / 4.2, 0.0, 1.0)), run)
	var c := Gait.swing(x, run, spr) * size; var c0 := Gait.swing(0.0, run, spr) * size; var c1 := Gait.swing(1.0, run, spr) * size
	var a: Vector3 = _from[i]; var gone := 1.0 - _s(x, 0.0, 0.8); var near := _s(x, 0.1, 1.0)
	var strike := lerpf(-0.30, lerpf(-0.10, 0.06, spr), run) if goal > 0.1 else -0.22
	var b := rolled(strike); var at := Vector3(lerpf(a.x, e.x, _s(x, 0.0, 0.85)), 0.0, 0.0)
	at.z = c.x + (a.z - c0.x) * gone + (e.z + b.x - c1.x) * near; at.y = maxf(c.y + (a.y - c0.y) * gone + (b.y - c1.y) * near, 0.10)
	var under: float = ground.call(xf * Vector3(at.x, 0.0, at.z)); at.y += under
	ankle[i] = at; tip[i] = lerpf(_tip0[i], strike, _s(x, 0.35, 0.9)); toe[i] = maxf(0.0, _tip0[i]) * 0.4 * (1.0 - _s(x, 0.0, 0.4))
	hold[i] = maxf(1.0 - _s(x, 0.0, 0.28), _s(x, 0.70, 1.0)); rel[i] = -0.5 * (1.0 - _s(x, 0.25, 0.75))
	turn[i] = lerp_angle(turn[i], float(aim[1]) - sd * 0.06, clampf(dt * 14.0, 0.0, 1.0)) if x < 1.0 else float(aim[1]) - sd * 0.06
	if x >= 1.0:
		var w := xf * Vector3(e.x, 0.0, e.z); w.y = xf.origin.y + float(ground.call(w)); spot[i] = w; down[i] = true; _since[i] = 0.0; _strike[i] = strike
		if p.motion.on_step.is_valid() and v > 0.6: p.motion.on_step.call(run)

func _stand(i: int, sd: float, dt: float, xf: Transform3D, inv: Transform3D, yaw: float, run: float, spr: float, low: float, at_ease: float, guard: float, ground: Callable) -> void:
	# turned too far away from the body: the boot swivels on its ball
	var twisted := wrapf(float(turn[i]) - yaw, -PI, PI)
	if absf(twisted) > 0.7: var to := yaw + 0.7 * signf(twisted); spot[i] += (Steering.way(turn[i]) - Steering.way(to)) * 0.097; turn[i] = to
	var l: Vector3 = inv * (spot[i] as Vector3)
	if l.length() > 1.6: spot[i] = _place(i, sd, xf, low, at_ease, guard, ground); l = inv * (spot[i] as Vector3); turn[i] = yaw
	k[i] = 1.0; hold[i] = 1.0; rel[i] = 0.0
	# the heel comes up as the body leaves the foot behind
	var gone := 0.0
	if going:
		var back := maxf(0.26, _travel * lerpf(0.53, 0.63, run)); var b := clampf(Vector2(l.x - sd * 0.08, l.z).length() / back, 0.0, 1.15) if l.z > 0.0 or p.pivot > 0.5 else 0.0
		gone = lerpf(0.62, 0.98 + 0.10 * spr, run) * pow(clampf((b - lerpf(0.40, 0.16, run)) / lerpf(0.60, 0.84, run), 0.0, 1.0), 1.5)
	var was: float = tip[i]; tip[i] = float(_strike[i]) * (1.0 - _s(_since[i], 0.0, 0.08)) + maxf(gone, was - dt * 5.0 if was > 0.0 and _since[i] > 0.1 else 0.0)
	toe[i] = maxf(0.0, tip[i])
	var a := rolled(tip[i]); ankle[i] = Vector3(l.x, l.y + a.y, l.z + a.x)
	if going:
		# time is up, or the leg cannot follow any longer
		if q(i) >= duty and q(i) < 0.96 and _since[i] > 0.06 or lack[i] > 0.035 and l.z > 0.15 and (down[1 - i] or k[1 - i] > 0.4) or Vector2(l.x, l.z).length() > 1.0: _lift(i)
		return
	# at rest: after a moment a foot that was left behind is drawn in, one after the other
	var want := _place(i, sd, xf, low, at_ease, guard, ground); var away := Vector2(want.x - spot[i].x, want.z - spot[i].z).length(); var twist := absf(wrapf(float(turn[i]) - yaw, -PI, PI))
	var due := away > lerpf(0.10 if absf(at_ease) < 0.7 else 0.05, 0.30, clampf(0.45 - stood, 0.0, 0.3) / 0.3) or twist > 0.6
	if due and down[1 - i] and _since[1 - i] > 0.05: down[i] = false; _small[i] = true; k[i] = 0.0; _from[i] = spot[i]; _tip0[i] = tip[i]

## the place a standing foot wants
func _place(i: int, sd: float, xf: Transform3D, low: float, at_ease: float, guard: float, ground: Callable) -> Vector3:
	var wide := maxf(low, guard * 0.95); var w := xf * (Vector3(sd * (0.112 + 0.05 * wide), 0.0, (-0.05 if i == 0 else 0.05) * (1.0 + 2.2 * wide) + 0.03) + Vector3(sd * 0.035, 0.0, -0.075) * maxf(0.0, -at_ease * sd))
	w.y = xf.origin.y + float(ground.call(w)); return w
## a small step at rest
func _shuffle(i: int, sd: float, dt: float, xf: Transform3D, inv: Transform3D, yaw: float, low: float, at_ease: float, guard: float, ground: Callable) -> void:
	k[i] = minf(1.0, k[i] + dt * 4.2); var x: float = k[i]; var want := _place(i, sd, xf, low, at_ease, guard, ground); var from: Vector3 = _from[i]; var now := from.lerp(want, _s(x, 0.05, 0.95)); var up := 0.05 * sin(PI * x) * clampf(from.distance_to(want) * 4.0, 0.4, 1.0)
	var t: float = maxf(0.0, _tip0[i]) * (1.0 - _s(x, 0.0, 0.5)) + 0.28 * sin(PI * minf(1.0, x * 1.3)) * (1.0 - x); var a := rolled(t); var l := inv * now
	tip[i] = t; toe[i] = t * 0.5; hold[i] = 1.0; rel[i] = 0.0; ankle[i] = Vector3(l.x, l.y + a.y + up, l.z + a.x); turn[i] = lerp_angle(turn[i], yaw - sd * 0.16, clampf(dt * 12.0, 0.0, 1.0))
	if x >= 1.0: spot[i] = want; turn[i] = yaw - sd * 0.16; down[i] = true; _small[i] = false; _since[i] = 0.0; _strike[i] = 0.0
