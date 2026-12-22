class_name Lens
## Finds the side from which no trunk, rock, crown or wall stands before the Warden or the foe: a few
## swings of the camera are tried against upright cylinders, without physics.

const SWINGS := [0.0, 0.28, -0.28, 0.55, -0.55, 0.85, -0.85, 1.15, -1.15]
const PULLS := [1.0, 0.68]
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
	for s in W.solids:
		if Vector2(s[0].x - at.x, s[0].z - at.z).length() < r + s[1]:
			out.append([s[0].x, s[0].z, s[1] * 0.9, s[0].y, s[0].y + (4.2 if s[1] > 1.5 else 2.2)])
	return out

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

## The swing and pull to use, staying with the present ones unless another is clearly better.
static func pick(focus: Vector3, yaw: float, pitch: float, shift: float, dist: float, targets: Array, things: Array, swing: float, pull: float) -> Vector2:
	var best := Vector2(0.0, 1.0)
	var low := 1e9
	for s in SWINGS:
		for p in PULLS:
			var q := Basis.from_euler(Vector3(pitch, yaw + s, 0))
			var eye: Vector3 = focus + q.x * shift + q.z * dist * p
			eye.y = maxf(eye.y, Game.world.height_at(eye.x, eye.z) + 0.4)
			var cost: float = absf(s) * 1.5 + (1.0 - p) * 2.0 + absf(s - swing) * 0.8 + absf(p - pull)
			for t in targets:
				if hidden(eye, t[0], things): cost += t[1]
			if cost < low:
				low = cost
				best = Vector2(s, p)
	return best
