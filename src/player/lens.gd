class_name Lens
## Finds the side from which no trunk, rock, crown or wall stands before the Warden or the foe: a few
## swings of the camera are tried against upright cylinders, without physics.

const SWINGS := [0.0, 0.28, -0.28, 0.55, -0.55, 0.85, -0.85, 1.15, -1.15]
const PULLS := [1.0, 0.68, 1.38]     # closer, or back and higher: never past 1.4 times the distance, the rest is thinned
const MIDDLE := 0.62          # Warden and foe stay within this share of the half width
static var _size := {}        # prop type -> [half width, height] of its mesh

## Things that can hide someone near `at`: [x, z, radius, bottom, top].
static func blockers(at: Vector3, r: float) -> Array:
	var out := []
	var W: World = Game.world
	for q in W.props_around(at, r):
		if not _size.has(q.type):
			var box: AABB = W.prop_mesh(q.type).get_aabb()
			_size[q.type] = [maxf(box.size.x, box.size.z) * 0.5, box.end.y]
		var half: float = _size[q.type][0] * q.scale
		var h: float = _size[q.type][1] * q.scale
		if h < 1.1: continue
		var y: float = q.pos.y
		var trunk: float = float(World.RADII.get(q.type, 0.0)) * q.scale
		if h > 3.0 and trunk > 0.0 and trunk < half * 0.6:      # a tree: stem below, crown above
			out.append([q.pos.x, q.pos.z, trunk * 1.25 + 0.3, y, y + h * 0.65])
			out.append([q.pos.x, q.pos.z, half * 0.72, y + h * 0.42, y + h])
		else:
			out.append([q.pos.x, q.pos.z, half * 0.75, y, y + h * 0.9])
	for s in W.solids_near(at, r):
		if Vector2(s[0].x - at.x, s[0].z - at.z).length() < r + s[1]:
			out.append([s[0].x, s[0].z, s[1] * 0.9, s[0].y, s[0].y + (s[2] if s.size() > 2 else (4.2 if s[1] > 1.5 else 2.2))])
	return out

## How much of the way from the Warden to the lens is free of houses: it stops short of a wall instead of standing in the room
## behind it, where shutters and window bars would hang in the air. Slim things and low ones do not count.
static func indoors(focus: Vector3, want: Vector3) -> float:
	var a := Vector2(focus.x, focus.z); var way := Vector2(want.x, want.z) - a; var far := way.length(); if far < 0.5: return 1.0
	var d := way / far; var free := far
	for s in (Game.world as World).solids_near((focus + want) * 0.5, far * 0.5 + 0.4):
		var r: float = s[1]; var at: Vector3 = s[0]
		if s.size() > 2 or r < 1.5 or want.y > at.y + 4.6: continue
		r += 0.35; var to := Vector2(at.x, at.z) - a; var along := to.dot(d); var off := absf(to.cross(d))
		if along <= 0.0 or off >= r or to.length() < r: continue
		free = minf(free, along - sqrt(r * r - off * off))
	return maxf(free / far, 0.3)
static func hidden(eye: Vector3, to: Vector3, things: Array) -> bool:
	var d := Vector2(to.x - eye.x, to.z - eye.z)
	var a := d.length_squared()
	if a < 0.01: return false
	for b in things:
		var f := Vector2(eye.x - b[0], eye.z - b[1])
		var half := f.dot(d)
		var disc: float = half * half - a * (f.length_squared() - b[2] * b[2])
		if disc <= 0.0: continue
		var root := sqrt(disc)
		var t0 := maxf((-half - root) / a, 0.0)
		var t1 := minf((-half + root) / a, 0.9)      # what stands beside the target does not count
		if t0 >= t1: continue
		var y0 := lerpf(eye.y, to.y, t0)
		var y1 := lerpf(eye.y, to.y, t1)
		if maxf(y0, y1) > b[3] and minf(y0, y1) < b[4]: return true
	return false

## Where the lens stands for a swing and pull: pulling back also climbs.
static func eye(focus: Vector3, q: Basis, shift: float, dist: float, pull: float) -> Vector3:
	var at: Vector3 = focus + q.x * shift + q.z * dist * pull
	at.y += maxf(0.0, pull - 1.0) * dist * 0.3
	return at

## How far the view must turn from `yaw` so both points lie in the middle of the picture (0 when they
## already do), and whether that is possible at all from here.
static func frame(from: Vector3, yaw: float, a: Vector3, b: Vector3, half_tan: float, middle := MIDDLE, centre := 0.45) -> Array:
	var lim := atan(middle * half_tan)
	var x := wrapf(atan2(from.x - a.x, from.z - a.z) - yaw, -PI, PI)
	var y := x + wrapf(atan2(from.x - b.x, from.z - b.z) - yaw - x, -PI, PI)
	var lo := maxf(x, y) - lim
	var hi := minf(x, y) + lim
	if lo <= hi: return [lerpf(clampf(0.0, lo, hi), (x + y) * 0.5, centre), true]     # in bounds, leaning to centre both
	return [(x + y) * 0.5, false]

## The swing and pull to use, staying with the present ones unless another is clearly better.
static func pick(focus: Vector3, yaw: float, pitch: float, shift: float, dist: float, half_tan: float, targets: Array, things: Array, swing: float, pull: float, duel := 0.0, free := Callable()) -> Vector2:
	var best := Vector2(0.0, 1.0)
	var low := 1e9
	# a wall or a slope at the back: only then is it worth asking every side how much room it has
	var tight: bool = duel < 0.5 and free.is_valid() and float(free.call(focus, eye(focus, Basis.from_euler(Vector3(pitch, yaw, 0)), shift, dist, 1.0))) < 0.75
	for s in SWINGS:
		var q := Basis.from_euler(Vector3(pitch, yaw + s, 0))
		var shut := 0.0
		if tight: shut = 9.0 * pow(1.0 - float(free.call(focus, eye(focus, q, shift, dist, 1.0))), 2.0)
		for p in PULLS:
			var from := eye(focus, q, shift, dist, p)
			from.y = maxf(from.y, Game.world.height_at(from.x, from.z) + 0.4)
			var cost: float = absf(s) * (2.6 + 9.0 * duel) + absf(p - 1.0) * (2.0 + 9.0 * duel) + absf(s - swing) * 0.8 + absf(p - pull) + shut
			if targets.size() > 1:
				var f := frame(from, yaw + s, targets[0][0], targets[1][0], half_tan, lerpf(MIDDLE, 0.86, duel), 0.45 * (1.0 - duel))
				cost += absf(f[0]) * 1.5 + (0.0 if f[1] else 40.0)
			for t in targets:
				if hidden(from, t[0], things): cost += t[1]
			if cost < low:
				low = cost
				best = Vector2(s, p)
	return best

# Points are (where across, how near the lens, how far out of the middle it may stand at one metre).
## How far back the lens must stand for every low point to be inside its edge and every high one inside the other.
static func fit(lows: Array, highs: Array) -> float:
	var back := 0.0
	for a: Vector3 in lows: for b: Vector3 in highs: back = maxf(back, (b.x - a.x + b.z * b.y + a.z * a.y) / (a.z + b.z))
	return back
## From there, the smallest step across that brings them all in.
static func shift(lows: Array, highs: Array, back: float) -> float:
	var least := -INF; var most := INF
	for b: Vector3 in highs: least = maxf(least, b.x - b.z * (back - b.y))
	for a: Vector3 in lows: most = minf(most, a.x + a.z * (back - a.y))
	return (least + most) * 0.5 if least > most else clampf(0.0, least, most)
