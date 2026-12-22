class_name BeastModel extends Node3D
## Loads a baked beast and drives its skeleton procedurally. Knows nothing about gameplay.

const SPLAY := ["crab", "beetle", "spider", "scorpion", "mantis", "centipede", "octopus", "moth", "dragonfly"]
const SITTERS := ["canine", "feline", "ursine", "rodent", "mustelid", "hedgehog"]
const SWIM := ["fish", "ray", "seahorse", "jelly"]
static var _sh: Shader
static var _osh: Shader
var id := ""
var body := ""
var size := 1.0
var pose := "idle"           # idle graze sleep fly swim down alert
var speed := 0.0
var look_yaw := 0.0
var mat: ShaderMaterial
var outline: ShaderMaterial
var skel: Skeleton3D
var _b := {}
var _rest := {}
var _legs: Array = []
var _tails: Array = []
var _wings: Array = []
var _arms: Array = []
var _trunk: Array = []
var _ph := 0.0
var _t := randf() * 50.0
var _atk := 0.0
var _hurt := 0.0
var _w := {}                 # smoothed pose weights
var _blink := 2.0
var _legy := 0.5
var _tw: Tween

func setup(beast_id: String) -> void:
	for c in get_children(): c.queue_free()
	id = beast_id; var d: Dictionary = DB.beasts[id]; body = d.visual.body; size = float(d.visual.size); _b.clear(); _legs.clear(); _tails.clear(); _wings.clear(); _arms.clear(); _trunk.clear()
	var s: Node3D = DB.model(id).instantiate(); add_child(s); s.scale = Vector3.ONE * size
	skel = s.find_children("*", "Skeleton3D", true, false)[0]
	if _sh == null: _sh = load("res://shaders/beast.gdshader"); _osh = load("res://shaders/outline.gdshader")
	mat = ShaderMaterial.new(); mat.shader = _sh
	if Game.quality > 0: var o := ShaderMaterial.new(); o.shader = _osh; o.set_shader_parameter("scale_comp", size); mat.next_pass = o; outline = o
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): m.material_override = mat; m.visibility_range_end = 190.0; m.extra_cull_margin = size * 1.5
	for i in skel.get_bone_count(): var n := skel.get_bone_name(i); _b[n] = i; _rest[n] = skel.get_bone_rest(i).origin
	for i in 16: if _b.has("leg%du" % i): _legs.append([_b["leg%du" % i], _b.get("leg%dl" % i, -1), i])
	for i in range(1, 9): if _b.has("tail%d" % i): _tails.append(_b["tail%d" % i])
	for i in range(1, 5): if _b.has("trunk%d" % i): _trunk.append(_b["trunk%d" % i])
	for i in 2:
		if _b.has("wing%d" % i): _wings.append([_b["wing%d" % i], _b.get("wing%db" % i, -1), -1.0 if i == 0 else 1.0])
		if _b.has("arm%d" % i): _arms.append([_b["arm%d" % i], _b.get("arm%db" % i, -1), -1.0 if i == 0 else 1.0])
	_legy = (_rest["root"] as Vector3).y
func height() -> float: return size * {"sauropod": 2.2, "strider": 1.6, "cervine": 1.6, "serpent": 1.2, "treant": 1.4, "jelly": 1.2}.get(body, 1.25)
static var _seats := {}
## Where a rider sits, read from the mesh: x = height of the back, y = how far the body reaches behind it.
func seat(id: String) -> Vector2:
	if not _seats.has(id):
		var top := 0.0; var tail := 0.0; var all := 0.0
		for mi in find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null: continue
			var V: PackedVector3Array = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]; var ys := PackedFloat32Array()
			for v in V:
				tail = maxf(tail, v.z); all = maxf(all, v.y)
				if absf(v.x) < 0.10 and absf(v.z) < 0.16: ys.append(v.y)
			ys.sort()
			if ys.size() > 0: top = maxf(top, ys[int(ys.size() * 0.86)])
		_seats[id] = Vector2(top if top > 0.0 else all * 0.7, tail)
	return _seats[id] * size
func radius() -> float: return size * {"sauropod": 0.9, "elephant": 0.75, "bovine": 0.7, "serpent": 0.7, "worm": 0.7, "cervine": 0.65}.get(body, 0.55) + 0.15
func attack() -> void: _atk = 1.0
func hurt() -> void:
	_hurt = 1.0
func set_dissolve(v: float) -> void:
	mat.set_shader_parameter("dissolve", v)
	if outline: outline.set_shader_parameter("fade", 0.0 if v > 0.02 else 1.0)
func _r(i: int, x := 0.0, y := 0.0, z := 0.0) -> void: if i >= 0: skel.set_bone_pose_rotation(i, Quaternion.from_euler(Vector3(x, y, z)))
func _s(k: String, on: bool, dt: float, rate := 5.0) -> float: _w[k] = move_toward(_w.get(k, 0.0), 1.0 if on else 0.0, dt * rate); return smoothstep(0.0, 1.0, _w[k])

func animate(dt: float) -> void:
	if skel == null: return
	_t += dt; var sc := maxf(size, 0.4); _ph += dt * clampf(speed / (sc * 0.95), 0.0, 5.2) * 3.1
	var mv := clampf(speed / (sc * 2.2), 0.0, 1.0); var run := clampf(speed / (sc * 2.2) - 0.6, 0.0, 1.0); var sl := _s("sleep", pose == "sleep", dt, 1.6); var gz := _s("graze", pose == "graze", dt, 2.2); var fl := _s("fly", pose in ["fly", "swim"], dt, 3.0); var al := _s("alert", pose == "alert", dt, 5.0); var dn := _s("down", pose == "down", dt, 3.0); var si := _s("sit", pose == "sit" and body in SITTERS, dt, 2.0)
	_atk = maxf(0.0, _atk - dt * 2.6); _hurt = maxf(0.0, _hurt - dt * 4.0); var ak := sin(_atk * PI); mat.set_shader_parameter("flash", Color(1, 1, 1, _hurt * 0.75))
	var br := sin(_t * (1.4 if sl > 0.5 else 2.3)) * 0.02; var hop := body == "hopper" or body == "frog"; var splay := body in SPLAY; var hover := body in ["wisp", "cluster", "eyeling", "jelly", "bat", "moth", "dragonfly", "octopus"]
	var y := br * 0.6 - si * _legy * 0.24 + (absf(sin(_ph)) * 0.05 + run * 0.05) * mv; var pitch := si * 0.62
	if hop: y = maxf(0.0, sin(_ph * 0.8)) * 0.42 * mv; pitch = -cos(_ph * 0.8) * 0.22 * mv
	if hover or fl > 0.0: y += sin(_t * 2.1) * 0.05 * maxf(fl, 1.0 if hover else 0.0)
	y -= sl * _legy * 0.48 * (0.0 if hover or body in SWIM else 1.0) + dn * _legy * 0.3
	if body == "strider" or body in ["avian", "raptor"]: pitch -= run * 0.25 + fl * 0.35
	var ri: int = _b["root"]; skel.set_bone_pose_position(ri, _rest["root"] + Vector3(sin(_hurt * 40.0) * 0.05 * _hurt, y, -ak * 0.28)); _r(ri, pitch - ak * 0.12, 0.0, dn * 1.35 + sin(_ph) * 0.03 * mv)
	_r(_b.get("chest", -1), br + run * sin(_ph * 2.0) * 0.07, sin(_ph) * 0.05 * mv)
	var up := body in ["biped", "ape", "golem", "treant", "wisp", "eyeling", "cluster", "blob", "octopus", "jelly", "bat", "seahorse"]
	var nd: float = {"bovine": -1.2, "elephant": -0.25, "sauropod": -1.35, "cervine": -1.55, "strider": -1.9, "turtle": -0.5, "hedgehog": -0.3}.get(body, -0.35 if up else -0.95); var nib := sin(_t * 5.0) * 0.06 * gz
	_r(_b.get("neck", -1), nd * gz + nib - 0.45 * sl * (0.0 if up else 1.0) + al * 0.12 + br - sin(_ph * 2.0) * 0.05 * mv - ak * 0.25 - si * 0.30, look_yaw * 0.45, 0.0)
	_r(_b.get("head", -1), -nd * 0.35 * gz - 0.2 * sl + sin(_ph * 2.0 + 0.6) * 0.05 * mv + sin(_t * 0.7) * 0.03, look_yaw * 0.45 + sin(_t * 0.45) * 0.12 * (1.0 - mv) * (1.0 - gz) * (1.0 - sl), 0.0); _r(_b.get("jaw", -1), -ak * 0.55 - maxf(0.0, nib) * 2.5 - al * 0.12)
	_blink -= dt
	if _blink < -0.12: _blink = randf_range(1.6, 5.0)
	if _b.has("eyes"): skel.set_bone_pose_scale(_b.eyes, Vector3(1, clampf(1.0 - sl - (1.0 if _blink < 0.0 else 0.0) - dn - (gz if body == "bovine" else 0.0), 0.08, 1.0), 1))
	for L in _legs:
		var i: int = L[2]; var side := -1.0 if i % 2 == 0 else 1.0; var back := _legs.size() == 4 and i >= 2
		if splay:
			var p := _ph * 1.3 + (i / 2) * 1.9 + (PI if i % 2 else 0.0); _r(L[0], 0.0, sin(p) * 0.36 * mv + sin(_t * 1.3 + i) * 0.02, side * (maxf(0.0, cos(p)) * 0.28 * mv + sl * 0.25 - fl * 0.5 * (1.0 if hover else 0.0))); _r(L[1], 0.0, 0.0, -side * sl * 0.4); continue
		var p2 := _ph * (0.8 if hop else 1.0) + (0.0 if hop else (PI if (i % 2 == 1) != back else 0.0)) + run * (0.7 if back else 0.0); var a := lerpf(0.42, 0.72, run) * mv
		var u := sin(p2) * a; var lo := -maxf(0.0, cos(p2)) * (0.75 + run * 0.5) * mv * (-1.0 if body in ["avian", "raptor", "strider"] else 1.0)
		if hop: u = cos(p2) * 0.7 * mv; lo = -maxf(0.0, sin(p2)) * 0.8 * mv
		if si > 0.0: u = lerpf(u, 0.95 if back else -0.62, si); lo = lerpf(lo, -1.75 if back else 0.0, si)
		_r(L[0], lerpf(lerpf(u, 0.9, sl), -0.7, fl) + (0.35 * ak if not back and _legs.size() == 4 else 0.0), 0.0, 0.0); _r(L[1], lerpf(lerpf(lo, -1.9 if not back else 1.5, sl), 0.5, fl), 0.0, 0.0)
	for i in _tails.size():
		var k := float(i + 1) / _tails.size(); var sw := body in ["fish", "serpent", "centipede", "seal", "worm"]; var amp := (0.22 + 0.25 * mv if sw else 0.10 + 0.05 * mv) * (1.0 - sl * 0.7); var f := 2.2 + mv * 5.0 if sw else 1.8 + mv * 2.0
		_r(_tails[i], (0.03 if body in ["jelly", "wisp"] else 0.0) * sin(_t * 2.0 - k * 2.0) * 4.0 - ak * (0.5 if body == "scorpion" else 0.0), sin(_t * f - k * 2.4) * amp, 0.0)
	for i in _trunk.size(): _r(_trunk[i], sin(_t * 1.2 - i * 0.7) * 0.10 - gz * 0.15 + ak * 0.35, sin(_t * 0.8 - i * 0.5) * 0.08)
	for q in _wings:
		var sd: float = q[2]; var insect := body in ["moth", "dragonfly", "beetle"]; var water := body in ["ray", "seal"]
		if water: var fp := sin(_t * (1.6 + mv * 2.0)) * 0.35 if body == "ray" else sin(_ph) * 0.3 * mv; _r(q[0], 0, 0, sd * fp); _r(q[1], 0, 0, sd * sin(_t * (1.6 + mv * 2.0) - 0.9) * 0.4); continue
		var fr := 34.0 if body in ["dragonfly", "beetle"] else (13.0 if body == "moth" else clampf(9.5 / sqrt(sc), 3.2, 12.0)); var air := 1.0 if hover else fl; var glide := 0.25 if (speed > 6.0 and fmod(_t, 7.0) > 3.2 and not hover) else 1.0; var f2 := sin(_t * fr)
		if insect: _r(q[0], 0.0, -sd * 0.9 * (1.0 - air), sd * (f2 * 0.6 * air + 0.15))
		else: _r(q[0], 0.0, -sd * 1.22 * (1.0 - air), sd * (f2 * 0.62 * glide * air + 0.12 * air - 0.55 * (1.0 - air))); _r(q[1], 0.0, -sd * 0.35 * (1.0 - air), sd * (sin(_t * fr - 0.9) * 0.45 * glide * air))
	for q in _arms:
		var sd2: float = q[2]; var pa := _ph + (PI if sd2 > 0 else 0.0); var knuckle := body == "ape"
		if splay: _r(q[0], 0.0, sd2 * ak * 0.7 + sin(_t * 1.1 + sd2) * 0.07, 0.0); _r(q[1], ak * 0.4, sd2 * sin(_t * 1.7) * 0.06); continue
		_r(q[0], sin(pa) * (0.5 if knuckle else 0.45) * mv + ak * 1.5 + sin(_t * 1.5 + sd2) * 0.04, 0.0, sd2 * 0.03); _r(q[1], maxf(0.0, cos(pa)) * 0.4 * mv + ak * 0.5)
	if _b.has("orbit"): _r(_b.orbit, 0.0, _t * (0.8 + mv * 2.0 + ak * 6.0), 0.15); _r(_b.orbit2, 0.2, -_t * (0.55 + mv * 1.5 + ak * 6.0), 0.0)
