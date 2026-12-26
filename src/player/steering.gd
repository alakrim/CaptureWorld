class_name Steering extends RefCounted
## How a body on foot gains, keeps and loses speed. The thumb is answered at once, but by a push that has to add up:
## speed grows and shrinks by a steady force, a turn begins and ends softly, and to go back the Warden plants a foot,
## sinks into it, comes round and pushes off again.

const WALK := 1.7
const RUN := 4.7
const SPRINT := 7.5
const PUSH := 14.0          # metres a second gained each second, up to the run
const PUSH_ON := 7.5        # and from the run up to the sprint
const BRAKE := 14.0
const SETTLE := 0.12        # the last of the speed arrives this softly
const FACE := 17.0          # how firmly the body turns towards where it is going
const BACK := 2.0           # radians: a turn wider than this is an about-turn

var gain := 0.0             # speed won in the last moment, below zero while braking
var goal := 0.0             # the speed asked for
var heading := 0.0          # and the direction, as an angle of the body
var pivot := 0.0            # an about-turn from 0 to 1; 0 when there is none
var side := 1.0             # which way round: 1 is to the left
var prefer := 0.0           # the side the feet would rather take when both are equally far
var _om := 0.0              # how fast the course bends
var _spin := 0.0            # how fast the body turns
var _from := Vector3.ZERO   # speed and facing at the beginning of an about-turn
var _yaw0 := 0.0
var _long := 0.4

static func angle(d: Vector3) -> float: return atan2(-d.x, -d.z)
static func way(a: float) -> Vector3: return Vector3(-sin(a), 0.0, -cos(a))

## The new speed after `dt` seconds of wanting `want`. `sure`: both feet have ground under them.
func go(vel: Vector3, want: Vector3, yaw: float, dt: float, sure := true) -> Vector3:
	var v := vel.length()
	goal = want.length()
	if goal > 0.01: heading = angle(want)
	if pivot > 0.0:
		var out := _about(want, dt)
		gain = (out.length() - v) / maxf(dt, 0.001)
		return out
	if goal < 0.01:
		_om = 0.0
		var slow := BRAKE * lerpf(0.45, 1.0, clampf(v / 1.6, 0.0, 1.0))
		gain = -slow if v > 0.02 else 0.0
		return vel / v * maxf(0.0, v - slow * dt) if v > 0.02 else Vector3.ZERO
	var at := angle(vel) if v > 0.7 else heading
	var off := wrapf(heading - at, -PI, PI)
	if sure and v > 2.9 and absf(off) > BACK:
		pivot = 0.001; _from = vel; _yaw0 = yaw; _long = lerpf(0.36, 0.50, clampf((v - 2.9) / 4.6, 0.0, 1.0))
		side = prefer if prefer != 0.0 and absf(off) > 2.6 else signf(off)
		return go(vel, want, yaw, dt, sure)
	# the course bends: quickly at a walk, in a wider curve the faster it goes
	var top := lerpf(13.0, 8.0, clampf((v - WALK - 0.4) / 2.0, 0.0, 1.0)) if v < RUN else lerpf(8.0, 5.0, clampf((v - RUN) / 2.8, 0.0, 1.0))
	_om = move_toward(_om, clampf(off * 11.0, -top, top), 110.0 * dt)
	at += clampf(_om * dt, -absf(off), absf(off))
	var most := goal * (1.0 - 0.28 * clampf(absf(off) / 1.6, 0.0, 1.0))
	# still turned away: come round first, then step off
	if v < 2.2: most *= lerpf(1.0, 0.22, smoothstep(0.8, 2.3, absf(wrapf(heading - yaw, -PI, PI))))
	var by := minf(PUSH if v < RUN else PUSH_ON, (most - v) / SETTLE) if most > v else maxf(-BRAKE * 0.6, (most - v) / 0.05)
	gain = by
	return way(at) * maxf(0.0, v + by * dt)

## An about-turn: half of it brakes on the planted foot, half pushes off the other way.
func _about(want: Vector3, dt: float) -> Vector3:
	var old := _from.normalized()
	if pivot < 0.5 and (goal < 0.01 or want.normalized().dot(old) > 0.35):      # a change of mind
		var left := _from * (1.0 - pivot * 2.0); pivot = 0.0; return left
	pivot += dt / _long
	if pivot >= 1.0 or goal < 0.01: pivot = 0.0; _om = 0.0; _spin = 0.0; return way(heading) * minf(goal, RUN) * 0.55 if goal > 0.01 else Vector3.ZERO
	if pivot < 0.5: return _from * (1.0 - pivot * 2.0)
	return way(heading) * minf(goal, RUN) * 0.55 * (pivot * 2.0 - 1.0)

## The way the body faces, after `dt` seconds of turning towards `to`. Every angle takes about the same time.
func face(yaw: float, to: float, dt: float) -> float:
	if pivot > 0.0:
		var round_ := wrapf(heading - _yaw0, -PI, PI)
		if signf(round_) != side and absf(round_) > 1.2: round_ += TAU * side
		var x := clampf((pivot - 0.10) / 0.80, 0.0, 1.0); _spin = 0.0
		return _yaw0 + round_ * x * x * (3.0 - 2.0 * x)
	var n := maxi(1, ceili(dt / 0.012)); var h := dt / n
	for i in n:
		_spin += (wrapf(to - yaw, -PI, PI) * FACE * FACE - _spin * 2.0 * FACE) * h
		_spin = clampf(_spin, -13.0, 13.0); yaw += _spin * h
	return yaw

## Where the body will be in `t` seconds if the thumb stays as it is: [way covered, speed, facing].
func peek(vel: Vector3, want: Vector3, yaw: float, t: float) -> Array:
	var keep := [gain, goal, heading, pivot, side, _om, _spin, _from, _yaw0, _long]
	var n := clampi(ceili(t / 0.035), 1, 10); var h := t / n; var way_ := Vector3.ZERO
	for i in n:
		vel = go(vel, want, yaw, h); way_ += vel * h
		if vel.length() > 0.3 or pivot > 0.0: yaw = face(yaw, heading if vel.length() < 2.5 else angle(vel), h)
	gain = keep[0]; goal = keep[1]; heading = keep[2]; pivot = keep[3]; side = keep[4]; _om = keep[5]; _spin = keep[6]; _from = keep[7]; _yaw0 = keep[8]; _long = keep[9]
	return [way_, vel, yaw]

## How far it still is until the body stands, and in how many seconds.
static func halt(v: float) -> Vector2:
	var t := 0.0; var s := 0.0
	while v > 0.02 and t < 1.5: v -= BRAKE * lerpf(0.45, 1.0, clampf(v / 1.6, 0.0, 1.0)) * 0.02; s += maxf(v, 0.0) * 0.02; t += 0.02
	return Vector2(s, t)
