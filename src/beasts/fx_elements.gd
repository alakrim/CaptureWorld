class_name FXElements
## What each of the twelve elements looks like: gathering, shots, impacts, ground effects, boons and ailments.

## main, light, dark
const COL := {
	"ember": ["#ff6a1f", "#ffd24a", "#6a3a30"], "tide": ["#2488e8", "#8edcff", "#1656a8"], "flora": ["#6cc23c", "#e4f58a", "#3a7a34"], "stone": ["#a48860", "#dcc496", "#6a5640"],
	"gale": ["#4fd0bc", "#b8f6e4", "#2f9488"], "volt": ["#ffc21a", "#fff08a", "#c07a08"], "frost": ["#58bcf4", "#c4eeff", "#2f7cc4"], "venom": ["#a854d0", "#c8f060", "#5a2a7a"],
	"shade": ["#5a3f98", "#c79cff", "#241a3c"], "lumen": ["#ffc84a", "#fff2b8", "#d08a28"], "mind": ["#ee5cb4", "#ffb4e4", "#8238c0"], "brawn": ["#e0602e", "#ffd08a", "#84462e"]}
const SHOT := {"ember": {"speed": 21.0, "arc": 0.05}, "tide": {"speed": 23.0, "arc": 0.06}, "flora": {"speed": 20.0, "arc": 0.10}, "stone": {"speed": 19.0, "arc": 0.15}, "gale": {"speed": 28.0, "arc": 0.0}, "volt": {"speed": 0.0, "arc": 0.0}, "frost": {"speed": 27.0, "arc": 0.03}, "venom": {"speed": 17.0, "arc": 0.18}, "shade": {"speed": 18.0, "arc": 0.04}, "lumen": {"speed": 0.0, "arc": 0.0}, "mind": {"speed": 20.0, "arc": 0.0}, "brawn": {"speed": 25.0, "arc": 0.02}}
## [sprite, how many, outward speed, upward speed, start size, end size, seconds, gravity, drag, light, colour 0-2, stretch, spin, upright]
const HIT := {
	"ember": [[FX.PUFF, 4, 1.4, 2.4, 0.14, 0.36, 1.0, 1.2, 2.2, 0.0, 2, 1, 1, 0], [FX.FLAME, 9, 3.2, 1.6, 0.62, 0.12, 0.60, 2.4, 3.2, 0.10, 0, 1.45, 0.5, 1], [FX.FLAME, 8, 2.2, 1.4, 0.40, 0.06, 0.50, 2.4, 3.0, 0.35, 1, 1.4, 0.5, 1], [FX.BURST, 1, 0, 0, 0.7, 1.15, 0.16, 0, 0, 0.35, 1, 1, 0, 0], [FX.SHOCK, 1, 0, 0, 0.3, 1.5, 0.30, 0, 0, 0.5, 0, 1, 1, 0], [FX.ALONG + FX.DOT, 9, 5.5, 2.5, 0.05, 0.02, 0.6, -7.0, 1.2, 0.6, 1, 2.6, 0, 0]],
	"tide": [[FX.SPLASH, 4, 2.0, 1.6, 0.35, 0.85, 0.38, 0, 2.0, 0.10, 1, 1, 2, 0], [FX.ALONG + FX.DROP, 14, 4.2, 4.2, 0.11, 0.04, 0.7, -13.0, 0.6, 0.05, 0, 1.5, 0, 0], [FX.PUFF, 6, 2.4, 0.8, 0.15, 0.39, 0.5, -1.0, 2.5, 0.25, 1, 1, 1, 0], [FX.SHOCK, 1, 0, 0, 0.3, 1.2, 0.34, 0, 0, 0.3, 1, 1, 1, 0]],
	"flora": [[FX.LEAF, 13, 3.6, 2.2, 0.20, 0.13, 0.95, -2.8, 2.6, 0.0, 0, 1, 7, 0], [FX.PETAL, 5, 2.4, 2.4, 0.11, 0.08, 1.15, -1.6, 2.4, 0.0, 1, 1, 5, 0], [FX.SLASH, 2, 0.4, 0, 0.6, 0.95, 0.24, 0, 0, 0.1, 1, 1, 9, 0], [FX.GLOW, 1, 0, 0, 0.8, 1.3, 0.3, 0, 0, 0.6, 0, 1, 0, 0]],
	"stone": [[FX.BURST, 1, 0, 0, 0.6, 1.0, 0.15, 0, 0, 0.2, 1, 1, 0, 0], [FX.CHUNK, 11, 3.8, 3.8, 0.19, 0.12, 0.85, -14.0, 0.5, 0.0, 0, 1, 11, 0], [FX.CHUNK, 5, 2.5, 3.2, 0.11, 0.07, 0.8, -14.0, 0.5, 0.0, 2, 1, 14, 0], [FX.PUFF, 11, 4.4, 0.7, 0.2, 0.52, 0.9, -0.3, 3.0, 0.0, 1, 1, 1, 0]],
	"gale": [[FX.SLASH, 3, 0.9, 0.3, 0.55, 1.15, 0.32, 0, 1, 0.25, 0, 1, 14, 0], [FX.WIND, 6, 3.6, 0.7, 0.35, 0.65, 0.5, 0, 2.0, 0.2, 1, 1, 3, 0], [FX.PUFF, 4, 3.1, 0.5, 0.12, 0.33, 0.45, 0, 3.0, 0.15, 1, 1, 1, 0]],
	"volt": [[FX.BURST, 1, 0, 0, 0.8, 1.2, 0.14, 0, 0, 0.45, 1, 1, 0, 0], [FX.BOLT, 6, 0.6, 0.0, 0.55, 0.95, 0.17, 0, 0, 0.35, 1, 1, 0, 0], [FX.STAR, 7, 3.6, 1.5, 0.26, 0.05, 0.42, -3.0, 3.0, 0.5, 0, 1, 6, 0], [FX.SHOCK, 1, 0, 0, 0.3, 1.1, 0.22, 0, 0, 0.4, 0, 1, 1, 0]],
	"frost": [[FX.ALONG + FX.SHARD, 12, 4.6, 1.7, 0.10, 0.06, 0.62, -7.0, 2.2, 0.05, 0, 2.6, 0, 0], [FX.FLAKE, 6, 1.7, 1.1, 0.17, 0.10, 1.15, -0.8, 2.4, 0.2, 1, 1, 2, 0], [FX.PUFF, 8, 2.7, 0.4, 0.16, 0.47, 0.7, -0.4, 3.0, 0.25, 1, 1, 1, 0], [FX.STAR, 1, 0, 0, 0.9, 1.4, 0.2, 0, 0, 0.5, 1, 1, 0, 0]],
	"venom": [[FX.PUFF, 9, 3.1, 0.8, 0.17, 0.47, 0.85, 0.2, 2.8, 0.0, 0, 1, 1, 0], [FX.ALONG + FX.DROP, 10, 3.2, 3.4, 0.11, 0.05, 0.75, -12.0, 0.6, 0.0, 1, 1.4, 0, 0], [FX.BUBBLE, 8, 1.2, 1.5, 0.08, 0.16, 0.95, 0.8, 1.6, 0.1, 1, 1, 0, 0]],
	"shade": [[FX.SWIRL, 2, 0, 0, 0.45, 1.25, 0.45, 0, 0, 0.0, 2, 1, 8, 0], [FX.FLAME, 9, 2.2, 1.2, 0.36, 0.08, 0.7, 0.8, 2.8, 0.0, 2, 1.4, 1, 1], [FX.FLAME, 5, 1.6, 1.2, 0.20, 0.05, 0.6, 0.8, 2.8, 0.3, 0, 1.4, 1, 1], [FX.SLASH, 2, 0.3, 0, 0.7, 1.0, 0.22, 0, 0, 0.35, 1, 1, 7, 0]],
	"lumen": [[FX.STAR, 1, 0, 0, 1.5, 0.5, 0.35, 0, 0, 0.6, 1, 1, 0.8, 0], [FX.LINES, 1, 0, 0, 0.6, 1.4, 0.25, 0, 0, 0.5, 0, 1, 0, 0], [FX.STAR, 12, 2.6, 2.0, 0.17, 0.04, 0.85, 1.0, 2.4, 0.5, 0, 1, 3, 0], [FX.GLOW, 1, 0, 0, 1.0, 1.6, 0.3, 0, 0, 0.8, 0, 1, 0, 0]],
	"mind": [[FX.SPIRAL, 1, 0, 0, 0.4, 1.2, 0.5, 0, 0, 0.2, 0, 1, -9, 0], [FX.SHOCK, 3, 0, 0, 0.2, 1.15, 0.45, 0, 0, 0.3, 1, 1, 1, 0], [FX.STAR, 8, 2.0, 1.4, 0.20, 0.05, 0.8, 0.5, 2.0, 0.35, 0, 1, 4, 0]],
	"brawn": [[FX.BURST, 1, 0, 0, 0.75, 1.3, 0.18, 0, 0, 0.3, 1, 1, 0, 0], [FX.LINES, 1, 0, 0, 0.7, 1.6, 0.22, 0, 0, 0.35, 0, 1, 0, 0], [FX.PUFF, 9, 5.1, 0.6, 0.14, 0.39, 0.6, 0, 3.5, 0.0, 1, 1, 1, 0], [FX.CHUNK, 5, 3.6, 3.0, 0.10, 0.06, 0.7, -13.0, 0.5, 0.0, 2, 1, 12, 0]],
}
static func col(el: String, k := 0) -> Color: return Color(COL[el][k])
static func rows(F: FX, table: Array, el: String, p: Vector3, r: float, toward := Vector3.ZERO, amount := 1.0) -> void:
	for q in table:
		var n: int = 1 if q[1] == 1 else F.count(q[1] * amount); var c := col(el, q[10])
		for i in n:
			var d := FX.any_dir(); if toward != Vector3.ZERO: d = (d + toward * 0.7).normalized()
			var j := randf_range(0.75, 1.2); var ang := randf_range(-0.25, 0.25) if q[13] else randf() * TAU
			F.put(q[0], p + d * r * (0.50 if q[0] == FX.PUFF else 0.22) * float(n > 1), Vector3(d.x * q[2], d.y * q[2] * 0.6 + q[3] * randf_range(0.6, 1.2), d.z * q[2]) * j * sqrt(r), q[6] * j, q[4] * r * j, q[5] * r * j, c.lightened(randf() * 0.12), q[9], q[7], q[8], q[12] * (1.0 if i % 2 else -1.0), q[11], ang, 0.0 if n == 1 else randf() * 0.04)

## The blow lands. `how` is the attacker's style: bites leave jaws, claws leave marks.
static func impact(F: FX, p: Vector3, el: String, r: float, how := "", power := 0.5, toward := Vector3.ZERO) -> void:
	if not F.seen(p): return
	var cam := F.get_viewport().get_camera_3d(); var front := p + (cam.global_position - p).normalized() * r * 0.8; r = clampf(r, 0.45, 2.6) * lerpf(0.55, 0.85, power)      # a burst marks the spot; it must not hide who was struck
	rows(F, HIT[el], el, front, r, toward); F.light(front, col(el, 0).lightened(0.2), 0.7 + power * 0.9)
	var ink := col(el, 1)
	match how:
		"bite", "peck": F.put(FX.JAWS, front, Vector3.ZERO, 0.26, r * 1.25, r * 0.62, ink, 0.15, 0, 0, 0, 1.0, 0.0)
		"swipe", "maul": F.put(FX.CLAWS, front, Vector3(0, -1.0, 0), 0.28, r * 0.85, r * 1.15, ink, 0.2, 0, 0, 0, 1.0, randf_range(-0.6, -0.3))
		"gore", "pinch", "sting", "whirl": F.put(FX.SLASH, front, Vector3.ZERO, 0.24, r * 0.8, r * 1.25, ink, 0.2, 0, 0, 7.0, 1.0, randf() * TAU)

static func muzzle(F: FX, p: Vector3, dir: Vector3, el: String, sz: float) -> void:
	if not F.seen(p): return
	var c := col(el); F.put(FX.GLOW, p, Vector3.ZERO, 0.16, sz * 0.5, sz * 0.9, c, 0.6); F.put(FX.SHOCK, p, Vector3.ZERO, 0.22, sz * 0.15, sz * 0.7, col(el, 1), 0.35, 0, 0, 1)
	for i in F.count(4): F.put(FX.ALONG + FX.DOT, p, (dir + FX.any_dir() * 0.5) * 5.0, 0.25, 0.05 * sz, 0.02, col(el, 1), 0.4, 0, 2.0, 0, 3.0)

## Called every frame while a shot flies: draws its head and leaves its trail.
static func trail(F: FX, s: Dictionary, was: Vector3, dt: float) -> void:
	var p: Vector3 = s.p; var el: String = s.el; if el in ["volt", "lumen"] or not F.seen(p, 80.0): return
	var z: float = 0.30 * s.sz; var v := (p - was) / maxf(dt, 0.004); var vd := v.normalized(); var c := col(el); var c1 := col(el, 1); var c2 := col(el, 2); s.out += dt * 60.0 * F._rich; var t: float = F.clock
	var n := int(s.out); s.out -= n
	match el:
		"ember":
			F.put(FX.ALONG + FX.FLAME, p, -v * 0.02, 0.07, z * 1.0, z * 0.9, c, 0.15, 0, 0, 0, 1.6); F.put(FX.GLOW, p, Vector3.ZERO, 0.06, z * 1.8, z * 1.8, c, 0.7); F.put(FX.DOT, p, Vector3.ZERO, 0.06, z * 0.75, z * 0.7, c1, 0.3)
			for i in n: F.put(FX.FLAME, was.lerp(p, randf()) + FX.any_dir() * z * 0.3, FX.any_dir() * 0.7 + Vector3(0, 0.8, 0), randf_range(0.25, 0.45), z * 0.75, z * 0.1, c if i % 2 else c1, 0.25, 1.5, 2, randf_range(-2, 2), 1.2, randf() * TAU)
		"tide":
			F.put(FX.ALONG + FX.DROP, p, v * 0.02, 0.07, z * 0.95, z * 0.95, c, 0.05, 0, 0, 0, 1.4); F.put(FX.SHOCK, p, Vector3.ZERO, 0.10, z * 0.9, z * 1.2, c1, 0.3, 0, 0, 4, 1, t * 9)
			for i in n: F.put(FX.ALONG + FX.DROP, was.lerp(p, randf()), vd * 3.0 + FX.any_dir() * 1.6, 0.45, z * 0.36, 0.02, c1 if i % 3 == 0 else c, 0.05, -9, 0.5, 0, 1.6)
		"flora":
			for k in 3: var a := t * 16.0 + k * TAU / 3; F.put(FX.LEAF, p + (F.global_basis.x * cos(a) + Vector3.UP * sin(a)) * z * 0.8, Vector3.ZERO, 0.07, z * 0.8, z * 0.8, c.lightened(0.2 * k), 0.0, 0, 0, 0, 1, a + 1.5)
			for i in n: if randf() < 0.5: F.put(FX.LEAF, was.lerp(p, randf()), FX.any_dir() * 1.2, 0.6, z * 0.45, z * 0.3, c1.lerp(c, randf()), 0.0, -2.5, 2, randf_range(-8, 8), 1, randf() * TAU)
		"stone":
			F.put(FX.CHUNK, p, Vector3.ZERO, 0.06, z * 1.25, z * 1.25, c, 0.0, 0, 0, 0, 1, t * 9.0)
			for i in n: if randf() < 0.4: F.put(FX.PUFF, was.lerp(p, randf()), FX.any_dir() * 0.5, 0.5, z * 0.5, z * 1.0, c1, 0.0, 0, 2, 1, 1, randf() * TAU)
		"gale":
			F.put(FX.SLASH, p, Vector3.ZERO, 0.08, z * 1.5, z * 1.6, c, 0.15, 0, 0, 0, 1, t * 22.0); F.put(FX.SLASH, p, Vector3.ZERO, 0.08, z * 1.1, z * 1.2, c1, 0.3, 0, 0, 0, 1, t * 22.0 + PI)
			for i in n: if randf() < 0.45: F.put(FX.WIND, was.lerp(p, randf()), vd * 2.0 + FX.any_dir(), 0.35, z * 0.7, z * 1.1, c1, 0.2, 0, 2, 0, 1, randf() * TAU)
		"frost":
			F.put(FX.ALONG + FX.SHARD, p, v * 0.02, 0.07, z * 0.62, z * 0.62, c, 0.0, 0, 0, 0, 2.8); F.put(FX.GLOW, p, Vector3.ZERO, 0.06, z * 1.7, z * 1.7, c, 0.6)
			for i in n: F.put(FX.FLAKE if i % 2 else FX.PUFF, was.lerp(p, randf()), FX.any_dir() * 0.6, 0.55, z * 0.35, z * 0.45, c1, 0.25, -0.8, 1.5, 3, 1, randf() * TAU)
		"venom":
			F.put(FX.DOT, p, Vector3.ZERO, 0.07, z * 1.15, z * 1.1, c, 0.0); F.put(FX.BUBBLE, p, Vector3.ZERO, 0.07, z * 1.1, z * 1.1, c1, 0.1, 0, 0, 0, 1, t * 5)
			for i in n: F.put(FX.ALONG + FX.DROP if i % 2 else FX.BUBBLE, was.lerp(p, randf()), FX.any_dir() * 0.8, 0.5, z * 0.35, z * 0.15, c1 if i % 2 else c, 0.0, -7.0 * float(i % 2), 0.5, 0, 1.4)
		"shade":
			F.put(FX.DOT, p, Vector3.ZERO, 0.07, z * 1.2, z * 1.1, c2, 0.0); F.put(FX.SWIRL, p, Vector3.ZERO, 0.08, z * 1.9, z * 1.9, c, 0.25, 0, 0, 0, 1, t * 12); F.put(FX.DOT, p, Vector3.ZERO, 0.06, z * 0.4, z * 0.4, c1, 0.5)
			for i in n: F.put(FX.FLAME, was.lerp(p, randf()), FX.any_dir() * 0.5 + Vector3(0, 0.5, 0), 0.55, z * 0.75, z * 0.1, c2 if i % 2 else c, 0.0, 0.5, 1, 2, 1.3, randf() * TAU)
		"mind":
			F.put(FX.SPIRAL, p, Vector3.ZERO, 0.07, z * 1.5, z * 1.5, c, 0.2, 0, 0, 0, 1, -t * 14)
			for i in n:
				if randf() < 0.35: F.put(FX.SHOCK, p, Vector3.ZERO, 0.40, z * 0.5, z * 1.9, c1, 0.3, 0, 0, 1)
				else: F.put(FX.STAR, was.lerp(p, randf()), FX.any_dir() * 0.9, 0.5, z * 0.4, 0.02, c1, 0.35, 0, 1, 4)
		_:
			F.put(FX.BURST, p, Vector3.ZERO, 0.07, z * 1.2, z * 1.2, c, 0.1, 0, 0, 0, 1, t * 10); F.put(FX.SHOCK, p, Vector3.ZERO, 0.2, z * 0.6, z * 1.8, c1, 0.3)
			for i in n: F.put(FX.PUFF, was.lerp(p, randf()), FX.any_dir() * 0.6, 0.35, z * 0.4, z * 0.9, c1, 0.0, 0, 2, 1, 1, randf() * TAU)

## Lightning and light arrive at once.
static func beam(F: FX, a: Vector3, b: Vector3, el: String, sz: float) -> void:
	if not F.seen(a): return
	var c := col(el); var c1 := col(el, 1); var d := b - a; var L := d.length(); if L < 0.2: return
	if el == "volt":
		for strike in 3:
			var n := clampi(int(L / 1.1), 3, 9); var q := a; var side := d.cross(Vector3.UP).normalized(); var dl := strike * 0.055
			for i in n:
				var w := a + d * (float(i + 1) / n); if i < n - 1: w += (side * randfn(0, 1) + Vector3.UP * randfn(0, 1)) * 0.26
				var e := w - q; var l := e.length() * 0.5; var wd := 0.075 * sz; F.put(FX.ALONG + FX.BEAM, (q + w) * 0.5, e * 0.002, 0.11, wd * 1.7, wd * 0.5, c, 0.25, 0, 0, 0, l / (wd * 1.6) * 1.35, 0, dl); F.put(FX.ALONG + FX.BEAM, (q + w) * 0.5, e * 0.002, 0.09, wd * 0.6, wd * 0.3, Color.WHITE, 0.3, 0, 0, 0, l / (wd * 0.55) * 1.35, 0, dl); q = w
	else:
		var w := 0.26 * sz; for k in 2: F.put(FX.ALONG + FX.BEAM, (a + b) * 0.5, d * 0.001, 0.34 - k * 0.08, w * (1.3 - k * 0.8), w * (0.4 - k * 0.3), c if k == 0 else Color.WHITE, 0.35, 0, 0, 0, L * 0.5 / (w * (1.3 - k * 0.8)) * 1.25)
		for i in F.count(L * 1.6): F.put(FX.STAR, a.lerp(b, randf()), FX.any_dir() * 0.9, randf_range(0.3, 0.7), 0.16 * sz, 0.02, c1, 0.5, 0.5, 1, 3)

## A beast gathers power: motes stream towards it while it winds up.
static func charge(F: FX, b: Beast, el: String, kind: String, secs: float) -> void:
	var p := b.mid() + b.facing() * b.model.radius() * 0.7; if not F.seen(p, 60.0): return
	var r := clampf(b.model.radius() * 1.5, 0.7, 4.0); var spr: int = {"ember": FX.FLAME, "tide": FX.DROP, "flora": FX.LEAF, "stone": FX.CHUNK, "gale": FX.WIND, "frost": FX.FLAKE, "venom": FX.BUBBLE, "shade": FX.FLAME}.get(el, FX.STAR); var c := col(el); var c1 := col(el, 1); var strong := 0.5 if kind == "melee" else 1.0
	for i in F.count(13 * strong): var d := FX.any_dir(); var life := randf_range(0.24, 0.40); var dl := randf() * maxf(0.0, secs - 0.2); F.put(spr, p + d * r, -d * r / life * 0.62, life, 0.16 * sqrt(r), 0.05, c if i % 2 else c1, 0.3 if el != "shade" else 0.0, 0, -1.6, 3, 1, randf() * TAU, dl)
	if kind != "melee": F.put(FX.GLOW, p, Vector3.ZERO, secs + 0.1, r * 0.2, r * 0.62, c, 0.65); F.put(FX.SHOCK, p, Vector3.ZERO, maxf(0.15, secs * 0.6), r * 0.95, r * 0.12, c1, 0.3, 0, 0, 3, 1, 0, secs * 0.4)
## Shows where a wild beast's ground attack will land, so it can be dodged.
static func danger(F: FX, p: Vector3, r: float, secs: float) -> void:
	if F.seen(p, 60.0): F.put(FX.FLAT + FX.DANGER, p + Vector3(0, 0.14, 0), Vector3.ZERO, secs, r, r, Color("#ff5a3a"), 0.15)

## Everything within `r` of the caster erupts, wave after wave.
static func area(F: FX, p: Vector3, el: String, r: float) -> void:
	if not F.seen(p, 120.0): return
	var W: World = Game.world; var c := col(el); var c1 := col(el, 1); var c2 := col(el, 2)
	F.put(FX.FLAT + FX.SHOCK, p + Vector3(0, 0.15, 0), Vector3.ZERO, 0.5, r * 0.2, r * 1.1, c1, 0.3, 0, 0, 1); F.put(FX.FLAT + FX.GLOW, p + Vector3(0, 0.12, 0), Vector3.ZERO, 0.6, r * 0.6, r * 1.25, c, 0.5)
	if el in ["mind", "lumen", "shade", "volt"]: F.put(FX.FLAT + FX.RUNE, p + Vector3(0, 0.16, 0), Vector3.ZERO, 0.95, r * 0.75, r * 1.0, c1 if el != "shade" else c, 0.35, 0, 0, 1.4)
	if el in ["stone", "brawn"]: F.put(FX.FLAT + FX.CRACKS, p + Vector3(0, 0.10, 0), Vector3.ZERO, 1.7, r * 0.85, r * 1.0, c2.darkened(0.45), 0.0, 0, 0, 0, 1, randf() * TAU)
	F.light(p + Vector3(0, 1, 0), c.lightened(0.2), 4.5)
	for wave in 2:
		var rr := r * (0.42 if wave == 0 else 0.86); var n := F.count(clampf(rr * 2.6, 5, 15)); var dl := 0.02 + wave * 0.11
		for i in n:
			var a := (i + 0.5 * wave + randf() * 0.3) * TAU / n; var q := p + Vector3(cos(a), 0, sin(a)) * rr; q.y = maxf(W.height_at(q.x, q.z), -0.05) + 0.02 if absf(p.y - W.height_at(p.x, p.z)) < 3.0 else p.y; var out := Vector3(cos(a), 0, sin(a)); var j := randf_range(0.8, 1.25) * clampf(r / 4.5, 0.7, 1.7)
			match el:
				"ember": F.put(FX.RISE + FX.FLAME, q, Vector3(0, 0.4, 0), 0.60 * j, 0.40 * j, 0.50 * j, c, 0.12, 0, 0, 0, 1.9, 0, dl); F.put(FX.RISE + FX.FLAME, q, Vector3(0, 0.6, 0), 0.45 * j, 0.24 * j, 0.24 * j, c1, 0.35, 0, 0, 0, 1.7, 0, dl + 0.03); F.put(FX.PUFF, q + Vector3(0, 1.0, 0), Vector3(0, 2.4, 0), 0.9, 0.12, 0.42, c2, 0.0, 0, 1, 1, 1, randf() * TAU, dl + 0.3)
				"tide":
					F.put(FX.RISE + FX.SPLASH, q - Vector3(0, 0.15, 0), out * 2.0, 0.45, 0.5 * j, 0.95 * j, c1, 0.08, 0, 1, 0, 1.2, 0, dl)
					for k in 3: F.put(FX.ALONG + FX.DROP, q, out * randf_range(1, 3) + Vector3(randf_range(-1, 1), randf_range(4, 7.5), randf_range(-1, 1)), 0.8, 0.13 * j, 0.05, c, 0.05, -13, 0.4, 0, 1.6, 0, dl)
				"flora":
					F.put(FX.RISE + FX.PETAL, q - Vector3(0, 0.1, 0), Vector3.ZERO, 0.75, 0.20 * j, 0.26 * j, c2, 0.0, 0, 0, 0, 3.4, 0, dl); F.put(FX.RISE + FX.PETAL, q + out * 0.2, Vector3.ZERO, 0.7, 0.15 * j, 0.18 * j, c, 0.0, 0, 0, 0, 3.0, 0, dl + 0.05)
					for k in 2: F.put(FX.LEAF, q + Vector3(0, 0.6, 0), out * 1.5 + FX.any_dir() * 1.5 + Vector3(0, 2, 0), 1.1, 0.17, 0.12, c1.lerp(c, randf()), 0.0, -2.6, 2, randf_range(-7, 7), 1, randf() * TAU, dl)
				"stone": F.put(FX.RISE + FX.SHARD, q - Vector3(0, 0.25, 0), Vector3.ZERO, 0.95, 0.42 * j, 0.54 * j, c, 0.0, 0, 0, 0, 2.3, 0, dl); F.put(FX.CHUNK, q, out * 2.0 + Vector3(0, randf_range(4, 6.5), 0), 0.95, 0.15 * j, 0.10, c2, 0.0, -14, 0.3, randf_range(-12, 12), 1, 0, dl); F.put(FX.PUFF, q + Vector3(0, 0.25, 0), out * 2.2, 0.9, 0.24 * j, 0.62 * j, c1, 0.0, 0, 3, 1, 1, randf() * TAU, dl)
				"gale": F.put(FX.FLAT + FX.SLASH, q + Vector3(0, 0.3 + randf() * 1.2, 0), Vector3(-out.z, 0.3, out.x) * 7.0, 0.5, 0.6 * j, 1.1 * j, c1 if i % 2 else c, 0.2, 0, 1.5, 9, 1, a, dl); F.put(FX.WIND, q + Vector3(0, randf_range(0.4, 2.2), 0), Vector3(-out.z, 0.2, out.x) * 6.0, 0.55, 0.5 * j, 0.8 * j, c1, 0.2, 0, 1, 1, 1, a, dl); F.put(FX.PUFF, q + Vector3(0, 0.2, 0), Vector3(-out.z, 0.4, out.x) * 4.0, 0.6, 0.2, 0.7, c1, 0.1, 0, 2, 1, 1, 0, dl)
				"volt": F.put(FX.RISE + FX.BOLT, q - Vector3(0, 0.1, 0), Vector3.ZERO, 0.20, 0.9 * j, 0.7 * j, c1, 0.3, 0, 0, 0, 3.0, 0, dl + randf() * 0.16); F.put(FX.FLAT + FX.SHOCK, q + Vector3(0, 0.1, 0), Vector3.ZERO, 0.3, 0.2, 0.9 * j, c, 0.4, 0, 0, 1, 1, 0, dl + 0.08); F.put(FX.STAR, q + Vector3(0, 0.3, 0), Vector3(0, 2.5, 0) + FX.any_dir() * 2, 0.45, 0.22, 0.04, c1, 0.5, -4, 1, 5, 1, 0, dl + 0.08)
				"frost": F.put(FX.RISE + FX.SHARD, q + out * 0.1 - Vector3(0, 0.2, 0), Vector3.ZERO, 0.95, 0.20 * j, 0.25 * j, c, 0.05, 0, 0, 0, 4.0, 0, dl); F.put(FX.RISE + FX.SHARD, q - out * 0.25 - Vector3(0, 0.2, 0), Vector3.ZERO, 0.9, 0.13 * j, 0.16 * j, c1, 0.1, 0, 0, 0, 3.4, 0, dl + 0.05); F.put(FX.PUFF, q + Vector3(0, 0.25, 0), out * 1.4, 0.9, 0.35, 1.0 * j, c1, 0.25, 0, 3, 1, 1, 0, dl); F.put(FX.FLAKE, q + Vector3(0, 1.2, 0), FX.any_dir() + Vector3(0, 1, 0), 1.2, 0.18, 0.12, c1, 0.25, -1, 1.5, 2, 1, 0, dl)
				"venom":
					F.put(FX.FLAT + FX.PUFF, q + Vector3(0, 0.08, 0), Vector3.ZERO, 1.3, 0.5 * j, 0.9 * j, c, 0.0, 0, 0, 0, 1, randf() * TAU, dl); F.put(FX.PUFF, q + Vector3(0, 0.4, 0), Vector3(0, 0.8, 0) + out * 0.6, 1.1, 0.35, 0.95 * j, c, 0.0, 0, 1, 1, 1, randf() * TAU, dl)
					for k in 2: F.put(FX.BUBBLE, q + FX.any_dir() * 0.4 + Vector3(0, 0.4, 0), Vector3(0, randf_range(0.8, 1.8), 0), 1.0, 0.07, 0.19, c1, 0.1, 0.4, 0.5, 0, 1, 0, dl + randf() * 0.3)
				"shade": F.put(FX.RISE + FX.FLAME, q, Vector3(0, 0.3, 0), 0.9 * j, 0.42 * j, 0.52 * j, c2, 0.0, 0, 0, 0, 2.2, 0, dl); F.put(FX.RISE + FX.FLAME, q, Vector3(0, 0.5, 0), 0.7 * j, 0.22 * j, 0.22 * j, c, 0.3, 0, 0, 0, 2.0, 0, dl + 0.04)
				"lumen": F.put(FX.RISE + FX.BEAM, q, Vector3.ZERO, 0.7, 0.34 * j, 0.10, c, 0.55, 0, 0, 0, 7.0, 0, dl); F.put(FX.STAR, q + Vector3(0, 0.4, 0), Vector3(0, randf_range(1.5, 3.5), 0), 0.9, 0.24, 0.04, c1, 0.5, 0, 0.5, 3, 1, 0, dl)
				"mind": F.put(FX.FLAT + FX.SHOCK, p + Vector3(0, 0.2 + i * 0.18, 0), Vector3.ZERO, 0.6, 0.2, rr * 1.1, c if i % 2 else c1, 0.3, 0, 0, 1, 1, 0, dl + i * 0.05); F.put(FX.SPIRAL if i % 3 == 0 else FX.STAR, q + Vector3(0, randf_range(0.4, 1.6), 0), Vector3(0, 0.9, 0), 0.9, 0.30, 0.12, c, 0.25, 0, 0, -5, 1, 0, dl)
				_: F.put(FX.PUFF, q + Vector3(0, 0.2, 0), out * 5.0, 0.7, 0.3, 0.95 * j, c1, 0.0, 0, 3, 1, 1, randf() * TAU, dl); F.put(FX.CHUNK, q, out * 2.5 + Vector3(0, randf_range(3, 5.5), 0), 0.85, 0.12 * j, 0.08, c2, 0.0, -14, 0.3, 10, 1, 0, dl); F.put(FX.FLAT + FX.LINES, p + Vector3(0, 0.2, 0), Vector3.ZERO, 0.35, r * 0.5, r * 1.15, c1, 0.3, 0, 0, 0, 1, randf() * TAU, dl)

## Strength, shelter, speed and healing rise from a circle under the beast.
static func boon(F: FX, b: Beast, el: String, what: String) -> void:
	var p := b.global_position; if not F.seen(p): return
	var r := clampf(b.model.radius() * 1.35 + 0.5, 0.9, 5.0); var h := b.model.height(); var c := Color("#6ee08a") if what == "heal" else col(el); var c1 := Color("#e4ffd8") if what == "heal" else col(el, 1); var spr: int = {"heal": FX.PLUS, "guard": FX.SHARD, "haste": FX.WIND}.get(what, FX.UP)
	F.put(FX.FLAT + FX.RUNE, p + Vector3(0, 0.14, 0), Vector3.ZERO, 1.25, r * 0.4, r * 1.15, c, 0.3, 0, 0, 1.6); F.put(FX.RISE + FX.BEAM, p, Vector3.ZERO, 0.7, r * 0.75, r * 0.55, c, 0.75, 0, 0, 0, h * 0.8 / (r * 0.7)); F.put(FX.FLAT + FX.SHOCK, p + Vector3(0, 0.2, 0), Vector3(0, h * 1.1, 0), 0.8, r * 1.0, r * 0.8, c1, 0.3, 0, 0, 1, 1, 0, 0.1)
	for i in F.count(12): var a := randf() * TAU; F.put(spr, p + Vector3(cos(a), 0.1, sin(a)) * r * randf_range(0.5, 1.0), Vector3(0, h * randf_range(0.7, 1.3), 0), randf_range(0.7, 1.1), 0.17 * sqrt(r), 0.10 * sqrt(r), c if i % 2 else c1, 0.2, 0, 0.6, 0, 1, 0, randf() * 0.35)
	F.light(b.mid(), c, 2.6)
static func dash(F: FX, a: Vector3, b: Vector3, el: String, r: float) -> void:
	if not F.seen(b): return
	var n := F.count(clampf(a.distance_to(b) * 2.0, 5, 16)); var d := (b - a).normalized(); var spr: int = {"ember": FX.FLAME, "tide": FX.SPLASH, "flora": FX.LEAF, "stone": FX.CHUNK, "frost": FX.SHARD, "venom": FX.BUBBLE, "shade": FX.FLAME, "volt": FX.BOLT, "gale": FX.WIND}.get(el, FX.STAR)
	for i in n: var k := float(i) / n; var p := a.lerp(b, k) + Vector3(0, r * 0.5, 0); F.put(spr, p + FX.any_dir() * r * 0.5, -d * 1.2 + Vector3(0, 0.8, 0), randf_range(0.3, 0.6), 0.45 * r, 0.12 * r, col(el, i % 2), 0.15, 0, 1, randf_range(-3, 3), 1, randf() * TAU, k * 0.14); F.put(FX.PUFF, p - Vector3(0, r * 0.35, 0), -d * 0.8, 0.6, 0.25 * r, 0.7 * r, Color("#d8cdb4"), 0.0, 0, 2, 1, 1, randf() * TAU, k * 0.14)
	for i in F.count(5): F.put(FX.ALONG + FX.BEAM, a.lerp(b, randf()) + FX.any_dir() * r * 0.6 + Vector3(0, r * 0.5, 0), d * 9.0, 0.22, 0.05 * r, 0.02, col(el, 1), 0.4, 0, 0, 0, 14.0, 0, randf() * 0.1)

## Small reminders of what ails a beast, a few sprites at a time.
static func ailment(F: FX, b: Beast, s: String) -> void:
	var m := b.model; var r := m.radius(); var p := b.mid() + Vector3(randf_range(-1, 1) * r * 0.7, randf_range(-0.3, 0.4) * m.height(), randf_range(-1, 1) * r * 0.7); var top := b.global_position + Vector3(0, m.height() * 1.05, 0); var z := clampf(sqrt(m.size), 0.6, 1.8); var a := F.clock * 4.0
	match s:
		"burn": F.put(FX.FLAME, p, Vector3(0, 1.4, 0), 0.55, 0.22 * z, 0.05, col("ember", randi() % 2), 0.25, 0, 1, 0, 1.3, randf_range(-0.3, 0.3))
		"poison": F.put(FX.BUBBLE, p, Vector3(0, 0.9, 0), 0.9, 0.06 * z, 0.14 * z, col("venom", randi() % 2), 0.1)
		"chill": F.put(FX.FLAKE, p, Vector3(0, -0.5, 0), 0.9, 0.12 * z, 0.08 * z, col("frost", 1), 0.2, 0, 0, 2, 1, randf() * TAU)
		"soak": F.put(FX.ALONG + FX.DROP, p, Vector3(0, -0.4, 0), 0.6, 0.07 * z, 0.05 * z, col("tide", randi() % 2), 0.05, -7, 0, 0, 1.6)
		"stun": for k in 3: F.put(FX.STAR, top + Vector3(cos(a + k * 2.09), 0, sin(a + k * 2.09)) * r * 0.6, Vector3.ZERO, 0.20, 0.17 * z, 0.12 * z, col("volt", k % 2), 0.3, 0, 0, 4)
		"daze": F.put(FX.SPIRAL, top + Vector3(cos(a), 0.05, sin(a)) * r * 0.45, Vector3(0, 0.2, 0), 0.5, 0.14 * z, 0.2 * z, col("mind"), 0.2, 0, 0, -7)
		"sleep": F.put(FX.SNORE, top + b.facing() * r * 0.5, Vector3(0.25, 0.75, 0.1), 1.4, 0.07 * z, 0.18 * z, Color("#d4dcff"), 0.1, 0, 0.3, 0.3, 1, 0.2)
		"root": F.put(FX.LEAF, b.global_position + Vector3(cos(a * 3) * r, 0.2, sin(a * 3) * r), Vector3(0, 0.5, 0), 0.7, 0.16 * z, 0.12 * z, col("flora", randi() % 3), 0.0, 0, 0, 2, 1, randf() * TAU)
		"fear": F.put(FX.FLAME, p, Vector3(0, 0.8, 0), 0.7, 0.22 * z, 0.06, col("shade", 2 * (randi() % 2)), 0.0, 0, 0, 1, 1.4)
		"bleed": F.put(FX.ALONG + FX.DROP, p, Vector3(0, 0.3, 0), 0.5, 0.06 * z, 0.05 * z, Color("#d83a3a"), 0.0, -8, 0, 0, 1.4)
		"blind": F.put(FX.PUFF, top - Vector3(0, m.height() * 0.2, 0) + b.facing() * r * 0.6, Vector3(0, 0.3, 0), 0.7, 0.18 * z, 0.3 * z, col("stone", 1), 0.0, 0, 0, 1, 1, randf() * TAU)
## Light leaves a beast that has fallen.
static func depart(F: FX, b: Beast) -> void:
	var p := b.global_position; if not F.seen(p): return
	var r := b.model.radius(); var el: String = b.def.elements[0]
	for i in F.count(clampf(16 * sqrt(b.model.size), 12, 34)): var a := randf() * TAU; F.put(FX.DOT if i % 3 else FX.STAR, p + Vector3(cos(a) * r * randf(), randf() * b.model.height() * 0.5, sin(a) * r * randf()), Vector3(randf_range(-0.3, 0.3), randf_range(0.9, 2.2), randf_range(-0.3, 0.3)), randf_range(0.9, 1.7), 0.10, 0.02, Color("#9af4ff").lerp(col(el, 1), randf()), 0.5, 0, 0.2, 2, 1, 0, randf() * 0.8)
## Evolution and bonding: a column of light, turning runes and rising stars.
static func ascend(F: FX, p: Vector3, c: Color, r: float, h: float, secs := 1.6) -> void:
	if not F.seen(p): return
	F.put(FX.RISE + FX.BEAM, p, Vector3.ZERO, secs, r * 0.9, r * 0.35, c, 0.6, 0, 0, 0, h * 1.3 / r); F.put(FX.RISE + FX.BEAM, p, Vector3.ZERO, secs * 0.8, r * 0.4, r * 0.15, Color.WHITE, 0.5, 0, 0, 0, h * 2.9 / r)
	for k in 3: F.put(FX.FLAT + FX.RUNE, p + Vector3(0, 0.15 + k * h * 0.28, 0), Vector3(0, 0.25, 0), secs, r * (1.5 - k * 0.3), r * (1.1 - k * 0.3), c.lightened(0.2 * k), 0.35, 0, 0, 1.8 * (1 if k % 2 else -1), 1, k, k * 0.12)
	for i in F.count(34): var a := i * 0.7; var d := randf() * secs * 0.7; F.put(FX.STAR if i % 2 else FX.DOT, p + Vector3(cos(a), 0, sin(a)) * r * randf_range(0.6, 1.2), Vector3(-sin(a) * 1.6, randf_range(1.6, 3.6), cos(a) * 1.6), randf_range(0.8, 1.4), 0.17 if i % 2 else 0.08, 0.02, c.lerp(Color.WHITE, randf() * 0.35), 0.5, 0, 0.8, 3, 1, 0, d)
	F.put(FX.GLOW, p + Vector3(0, h * 0.5, 0), Vector3.ZERO, 0.7, r * 1.7, r * 0.5, c, 0.9, 0, 0, 0, 1, 0, secs * 0.5); F.put(FX.FLAT + FX.SHOCK, p + Vector3(0, 0.2, 0), Vector3.ZERO, 0.8, r * 0.4, r * 3.2, c, 0.35, 0, 0, 1, 1, 0, secs * 0.55); F.light(p + Vector3(0, 1.5, 0), c, 6.0)

## A quiet sign of a beast's element while it simply lives: sparks, petals, drops, motes. `k` scales the rate.
static func aura(F: FX, b: Beast, dt: float, k := 1.0) -> void:
	var el: String = b.def.elements[0]; var rate: float = {"ember": 7.0, "volt": 2.2, "frost": 4.0, "lumen": 5.0, "shade": 3.5, "flora": 1.2, "tide": 1.6, "venom": 1.6, "mind": 1.4, "gale": 1.0, "stone": 0.4, "brawn": 0.0}.get(el, 0.0) * k; if randf() > rate * dt: return
	var r := b.model.radius(); var h := b.model.height(); var a := randf() * TAU; var back := Vector3(sin(b.model.rotation.y), 0, cos(b.model.rotation.y)); var p := b.global_position + Vector3(cos(a) * r * 0.8, h * randf_range(0.25, 1.0), sin(a) * r * 0.8) + back * r * randf_range(0.0, 0.9); var c := Color(COL[el][0]); var c1 := Color(COL[el][1]); var z := clampf(r, 0.4, 2.2)
	match el:
		"ember": F.put(FX.FLAME if randf() < 0.35 else FX.DOT, p, Vector3(randf_range(-0.3, 0.3), randf_range(0.6, 1.4), randf_range(-0.3, 0.3)) + back * 0.4, randf_range(0.8, 1.6), 0.075 * z, 0.015, c.lerp(c1, randf()), 0.6, 0.35, 0.4, randf_range(-3, 3))
		"volt": F.put(FX.BOLT, p, Vector3.ZERO, 0.12, 0.16 * z, 0.10 * z, c1, 0.6, 0, 0, 0, 1.6, a)
		"frost": F.put(FX.FLAKE if randf() < 0.5 else FX.STAR, p, Vector3(0.1, -0.35, 0.1), 1.5, 0.06 * z, 0.03, c1, 0.5, 0, 0, 1.0, 1.0, a)
		"lumen": F.put(FX.GLOW if randf() < 0.6 else FX.STAR, p, Vector3(0, 0.35, 0), 1.4, 0.10 * z, 0.02, c.lerp(c1, randf()), 0.85)
		"shade": F.put(FX.FLAME, p - Vector3(0, h * 0.2, 0), Vector3(0, 0.5, 0), 1.1, 0.13 * z, 0.05, Color("#3a2c5a"), 0.0, 0.2, 0, 0.6)
		"flora": F.put(FX.LEAF if randf() < 0.6 else FX.PETAL, p, Vector3(randf_range(-0.4, 0.4), -0.1, randf_range(-0.4, 0.4)), 2.2, 0.075 * z, 0.05 * z, c1 if randf() < 0.4 else c, 0.0, -0.5, 1.2, 2.0, 1.0, a)
		"tide": F.put(FX.DROP, p, Vector3(0, 0.1, 0), 0.7, 0.06 * z, 0.04 * z, c1, 0.3, -4.0)
		"venom": F.put(FX.BUBBLE, p, Vector3(0, 0.45, 0), 1.2, 0.05 * z, 0.10 * z, c1, 0.2)
		"mind": F.put(FX.SHOCK, b.global_position + Vector3(0, h * 1.02, 0), Vector3(0, 0.15, 0), 1.3, 0.05, 0.28 * z, c, 0.6)
		"gale": F.put(FX.WIND, p, back * 0.8 + Vector3(0, 0.2, 0), 0.9, 0.14 * z, 0.3 * z, c1, 0.5, 0, 0, 0.6)
		"stone": F.put(FX.DOT, p, Vector3(0, -0.1, 0), 0.8, 0.05 * z, 0.03, c, 0.0, -2.0)
