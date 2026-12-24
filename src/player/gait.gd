class_name Gait extends RefCounted
## The drawn movement of a walk, a run and a sprint: poses set by hand at moments of the cycle and joined by soft curves.
## A cycle is two steps. It begins when the left foot comes down; the right foot is half a cycle later.
## Angles in degrees, ways in centimetres. "both": the same on either step. "turn": mirrored on the other step.
## "limb": drawn for the left, the right one follows half a cycle later.

enum {Y, X, PITCH, YAW, ROLL, CX, CY, CZ, A, E, T, O, W, CF, CU}
const N := 64
const KIND := {Y: "both", X: "turn", PITCH: "both", YAW: "turn", ROLL: "turn", CX: "both", CY: "turn", CZ: "turn", A: "limb", E: "limb", T: "limb", O: "limb", W: "limb", CF: "limb", CU: "limb"}
const NAMES := ["y", "x", "pitch", "yaw", "roll", "cx", "cy", "cz", "a", "e", "t", "o", "w", "cf", "cu"]

# y height of the hips, x their way over the standing foot; pitch yaw roll of the hips; cx cy cz the trunk above them;
# a: arm forward, e: elbow, t: forearm across the body, o: arm out, w: wrist, cf cu: shoulder forward and up.
const WALK := {
	"y": [[0.0, -3.8], [0.06, -4.6], [0.28, -0.8], [0.40, -1.6]], "x": [[0.0, 0.0], [0.10, -1.8], [0.28, -3.0], [0.42, -1.4]],
	"pitch": [[0.0, -2.6], [0.12, -3.2], [0.32, -1.8]], "yaw": [[0.0, -7.0], [0.10, -5.5], [0.28, 0.6], [0.43, 6.6]], "roll": [[0.0, 0.4], [0.13, -4.6], [0.28, -2.2], [0.42, 0.8]],
	"cx": [[0.0, -2.0], [0.10, -3.4], [0.32, -1.0]], "cy": [[0.0, 14.0], [0.12, 11.0], [0.30, -1.5], [0.45, -13.0]], "cz": [[0.0, -0.4], [0.15, 5.2], [0.30, 2.6], [0.43, -0.6]],
	"a": [[0.0, -25.0], [0.10, -21.0], [0.26, 1.0], [0.42, 20.0], [0.52, 23.0], [0.63, 15.0], [0.78, -7.0], [0.92, -24.0]], "e": [[0.0, 11.0], [0.18, 15.0], [0.40, 34.0], [0.54, 38.0], [0.70, 24.0], [0.88, 11.0]],
	"t": [[0.0, 5.0], [0.30, 10.0], [0.52, 20.0], [0.75, 10.0]], "o": [[0.0, 8.0], [0.28, 5.0], [0.52, 4.0], [0.78, 6.0]], "w": [[0.05, -3.0], [0.25, -12.0], [0.55, 6.0], [0.75, 14.0], [0.93, 3.0]],
	"cf": [[0.0, -5.0], [0.25, 0.0], [0.52, 6.0], [0.77, 0.0]], "cu": [[0.0, 1.0], [0.25, -1.0], [0.55, 1.5], [0.80, 0.0]]}
const RUN := {
	"y": [[0.0, -4.5], [0.095, -9.5], [0.235, -3.0], [0.36, 1.8], [0.44, -0.6]], "x": [[0.0, -0.6], [0.12, -2.0], [0.28, -1.0], [0.40, 0.2]],
	"pitch": [[0.0, -11.0], [0.10, -14.0], [0.24, -12.0], [0.38, -9.5]], "yaw": [[0.0, -7.5], [0.10, -5.0], [0.24, 2.5], [0.42, 8.5]], "roll": [[0.0, 1.0], [0.11, -5.5], [0.25, -2.0], [0.38, 1.6]],
	"cx": [[0.0, -8.0], [0.12, -12.5], [0.27, -6.0], [0.40, -5.5]], "cy": [[0.0, 19.0], [0.10, 15.0], [0.26, -4.0], [0.42, -20.0]], "cz": [[0.0, 0.5], [0.13, 6.5], [0.28, 2.5], [0.41, -1.2]],
	"a": [[0.0, -45.0], [0.09, -36.0], [0.21, -6.0], [0.33, 22.0], [0.44, 33.0], [0.54, 29.0], [0.67, 4.0], [0.80, -28.0], [0.92, -47.0]], "e": [[0.0, 74.0], [0.12, 72.0], [0.24, 88.0], [0.36, 107.0], [0.47, 114.0], [0.58, 107.0], [0.71, 92.0], [0.85, 82.0]],
	"t": [[0.0, 4.0], [0.25, 14.0], [0.47, 30.0], [0.72, 14.0]], "o": [[0.0, 17.0], [0.25, 10.0], [0.47, 7.0], [0.72, 12.0]], "w": [[0.0, -2.0], [0.16, -14.0], [0.46, 6.0], [0.66, 16.0], [0.88, 4.0]],
	"cf": [[0.0, -8.0], [0.22, 0.0], [0.45, 9.0], [0.70, 0.0]], "cu": [[0.0, 3.0], [0.12, 0.0], [0.35, 4.0], [0.62, 0.0], [0.85, 4.0]]}
const SPRINT := {
	"y": [[0.0, -6.0], [0.085, -10.5], [0.20, -3.0], [0.34, 2.4], [0.43, -0.6]], "x": [[0.0, -0.4], [0.12, -1.4], [0.28, -0.6], [0.40, 0.2]],
	"pitch": [[0.0, -18.0], [0.10, -21.0], [0.24, -18.5], [0.38, -16.5]], "yaw": [[0.0, -9.0], [0.10, -6.0], [0.23, 3.0], [0.41, 10.0]], "roll": [[0.0, 1.0], [0.11, -5.0], [0.25, -1.5], [0.38, 1.6]],
	"cx": [[0.0, -11.0], [0.12, -14.0], [0.27, -9.0], [0.40, -9.0]], "cy": [[0.0, 23.0], [0.10, 18.0], [0.25, -5.0], [0.41, -24.0]], "cz": [[0.0, 0.5], [0.13, 5.5], [0.28, 2.0], [0.41, -1.0]],
	"a": [[0.0, -58.0], [0.08, -48.0], [0.20, -8.0], [0.32, 34.0], [0.43, 52.0], [0.53, 47.0], [0.66, 10.0], [0.79, -34.0], [0.92, -61.0]], "e": [[0.0, 80.0], [0.12, 74.0], [0.24, 86.0], [0.36, 108.0], [0.47, 118.0], [0.58, 110.0], [0.71, 88.0], [0.85, 82.0]],
	"t": [[0.0, 2.0], [0.25, 12.0], [0.47, 32.0], [0.72, 12.0]], "o": [[0.0, 16.0], [0.25, 9.0], [0.47, 6.0], [0.72, 11.0]], "w": [[0.0, 0.0], [0.16, -10.0], [0.46, 4.0], [0.66, 12.0], [0.88, 4.0]],
	"cf": [[0.0, -9.0], [0.22, 0.0], [0.45, 11.0], [0.70, 0.0]], "cu": [[0.0, 4.0], [0.12, 1.0], [0.35, 5.0], [0.62, 1.0], [0.85, 5.0]]}
# the ankle on its way through the air, from lifting off to coming down: [moment, behind the hip, height]
const SWING := [
	[[0.0, 40.0, 14.5], [0.16, 33.0, 19.5], [0.36, 13.0, 18.5], [0.56, -9.0, 13.0], [0.76, -29.0, 12.8], [0.90, -40.0, 13.6], [1.0, -39.0, 10.8]],
	[[0.0, 44.0, 15.5], [0.17, 45.0, 32.0], [0.36, 32.0, 43.0], [0.54, 11.0, 34.0], [0.70, -11.0, 24.0], [0.85, -31.0, 17.5], [0.95, -36.0, 13.0], [1.0, -33.0, 10.3]],
	[[0.0, 46.0, 16.5], [0.16, 48.0, 37.0], [0.34, 35.0, 53.0], [0.52, 11.0, 45.0], [0.68, -15.0, 33.0], [0.84, -36.0, 21.0], [0.95, -39.0, 14.0], [1.0, -35.0, 10.3]]]

static var _t: Array[PackedFloat32Array] = []
static var _p: Array[PackedVector2Array] = []

static func _bake() -> void:
	for g: Dictionary in [WALK, RUN, SPRINT]:
		var out := PackedFloat32Array(); out.resize(N * NAMES.size())
		for c in NAMES.size():
			var keys: Array = []; var kind: String = KIND[c]
			for k: Array in g[NAMES[c]]:
				keys.append(k)
				if kind != "limb": keys.append([k[0] + 0.5, k[1] * (1.0 if kind == "both" else -1.0)])
			keys.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
			for i in N: out[c * N + i] = _curve(keys, float(i) / N, 1.0) * (0.01 if c <= X else PI / 180.0)
		_t.append(out)
	for s: Array in SWING:
		var way := PackedVector2Array()
		for i in N + 1:
			var k := float(i) / N; way.append(Vector2(_curve(s.map(func(q: Array) -> Array: return [q[0], q[1]]), k, 0.0), _curve(s.map(func(q: Array) -> Array: return [q[0], q[2]]), k, 0.0)) * 0.01)
		_p.append(way)

## A soft curve through keys [moment, value]; `round_` is the length after which it repeats, 0 if it does not.
static func _curve(keys: Array, x: float, round_: float) -> float:
	var n := keys.size(); var i := 0
	while i < n and keys[i][0] <= x: i += 1
	var at := func(j: int) -> Vector2:
		if round_ > 0.0: return Vector2(keys[posmod(j, n)][0] + round_ * floorf(float(j) / n), keys[posmod(j, n)][1])
		return Vector2(keys[clampi(j, 0, n - 1)][0] + (0.0 if j >= 0 and j < n else (j if j < 0 else j - n + 1) * 0.1), keys[clampi(j, 0, n - 1)][1])
	var a: Vector2 = at.call(i - 2); var b: Vector2 = at.call(i - 1); var c: Vector2 = at.call(i); var d: Vector2 = at.call(i + 1)
	var l := c.x - b.x; if l <= 0.0: return b.y
	var m0 := (c.y - a.y) / maxf(c.x - a.x, 0.001) * l; var m1 := (d.y - b.y) / maxf(d.x - b.x, 0.001) * l
	var u := clampf((x - b.x) / l, 0.0, 1.0); var u2 := u * u; var u3 := u2 * u
	return (2.0 * u3 - 3.0 * u2 + 1.0) * b.y + (u3 - 2.0 * u2 + u) * m0 + (3.0 * u2 - 2.0 * u3) * c.y + (u3 - u2) * m1

## One movement at one moment, between walk (0), run (1) and sprint (spr on top of the run).
static func at(c: int, phase: float, run: float, spr: float) -> float:
	if _t.is_empty(): _bake()
	var x := (phase - floorf(phase)) * N; var i := int(x) % N; var j := (i + 1) % N; var f := x - floorf(x); i += c * N; j += c * N; var out := 0.0
	if run < 1.0: out += lerpf(_t[0][i], _t[0][j], f) * (1.0 - run)
	if run > 0.0: out += (lerpf(_t[1][i], _t[1][j], f) * (1.0 - spr) + lerpf(_t[2][i], _t[2][j], f) * spr) * run
	return out

## The ankle in the air, k from 0 to 1: (behind the hip, height).
static func swing(k: float, run: float, spr: float) -> Vector2:
	if _p.is_empty(): _bake()
	var x := clampf(k, 0.0, 1.0) * N; var i := mini(int(x), N - 1); var f := x - i
	return _p[0][i].lerp(_p[0][i + 1], f).lerp(_p[1][i].lerp(_p[1][i + 1], f).lerp(_p[2][i].lerp(_p[2][i + 1], f), spr), run)
