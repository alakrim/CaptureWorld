class_name BeastModel extends Node3D
## Loads a baked beast, measures it and hands its bones to BeastMotion. Knows nothing about gameplay.

const SPLAY := ["crab", "beetle", "spider", "scorpion", "mantis", "centipede", "octopus", "moth", "dragonfly"]
const SITTERS := ["canine", "feline", "ursine", "rodent", "mustelid", "hedgehog"]
const SWIM := ["fish", "ray", "seahorse", "jelly"]
static var _sh: Shader
static var _osh: Shader
var id := ""
var body := ""
var size := 1.0
var pose := "idle"           # idle graze sleep fly swim down alert sit
var speed := 0.0
var look_yaw := 0.0
var tilt := Vector2.ZERO     # ground slope under the beast: pitch, roll
var mat: ShaderMaterial
var outline: ShaderMaterial
static var _soft: Shader      # the variants without discard
static var _osoft: Shader
var skel: Skeleton3D
var motion: BeastMotion
var on_step := Callable()    # called with 0..1 (walk..run) when feet land
# measured once per species, in unscaled model space
var geo := {}
var legs: Array = []
var tails: PackedInt32Array = []
var trunk: PackedInt32Array = []
var wings: Array = []
var arms: Array = []
var b_root := 0
var b_chest := -1
var b_neck := -1
var b_head := -1
var b_jaw := -1
var b_eyes := -1
var b_lids := -1      # closed lids lie behind the eyes
var b_orbit := -1
var b_orbit2 := -1
var rest_root := Vector3.ZERO
var chest_off := Vector2.ZERO
var _inner: Node3D
var _tilt := Vector2.ZERO
static var _geos := {}
static var _baked := {}         # measured beforehand by tools/shapes.sh
static var _paint := {}
## strokes per metre, strength, hewn stone or brush, how far the strokes bend the light
const PAINT := {"human": [1.5, 0.17, 0.0, 0.18], "golem": [0.42, 0.62, 1.0, 0.55], "treant": [0.60, 0.55, 1.0, 0.50], "turtle": [0.9, 0.34, 0.0, 0.35], "jelly": [0.5, 0.16, 0.0, 0.10], "blob": [0.5, 0.18, 0.0, 0.12], "octopus": [0.6, 0.22, 0.0, 0.15], "worm": [0.7, 0.24, 0.0, 0.18], "eyeling": [0.6, 0.18, 0.0, 0.1], "wisp": [0.6, 0.14, 0.0, 0.0], "fish": [0.7, 0.22, 0.0, 0.18], "frog": [0.7, 0.24, 0.0, 0.2], "crab": [0.7, 0.30, 0.0, 0.25], "beetle": [0.7, 0.26, 0.0, 0.2], "ray": [0.6, 0.24, 0.0, 0.2]}
static func dress_skin(m: ShaderMaterial, plan: String, sz: float) -> void:
	if sz <= 0.0 or DisplayServer.get_name() == "headless": m.set_shader_parameter("paint", Vector4.ZERO); return
	var pt: Array = PAINT.get(plan, [1.0, 0.34, 0.0, 0.32]); m.set_shader_parameter("paint_tex", paint_tex("groundp")); m.set_shader_parameter("stone_tex", paint_tex("rockp")); m.set_shader_parameter("paint", Vector4(pt[0] * sqrt(maxf(sz, 0.3)), pt[1], pt[2], pt[3]))
static func paint_tex(n: String) -> ImageTexture:
	if not _paint.has(n): var im := Image.new(); im.load_png_from_buffer(FileAccess.get_file_as_bytes("res://assets/paint/%s.bin" % n)); im.generate_mipmaps(); _paint[n] = ImageTexture.create_from_image(im)
	return _paint[n]

func setup(beast_id: String) -> void:
	for c in get_children(): c.queue_free()
	id = beast_id; _wide = 0.0; var d: Dictionary = DB.beasts[id]; body = d.visual.body; size = float(d.visual.size); legs.clear(); wings.clear(); arms.clear(); tails = PackedInt32Array(); trunk = PackedInt32Array()
	_inner = DB.model(id).instantiate(); add_child(_inner); _inner.scale = Vector3.ONE * size
	skel = _inner.find_children("*", "Skeleton3D", true, false)[0]
	if _sh == null: _sh = load("res://shaders/beast.gdshader"); _osh = load("res://shaders/outline.gdshader"); _soft = load("res://shaders/beast_solid.gdshader"); _osoft = load("res://shaders/outline_solid.gdshader")
	mat = ShaderMaterial.new(); mat.shader = _sh; outline = null     # _process picks the variant
	dress_skin(mat, body, size if Game.quality > 0 else 0.0)
	if Game.quality > 0: outline = ShaderMaterial.new(); outline.shader = _osh; outline.render_priority = -1; outline.set_shader_parameter("scale_comp", size); mat.next_pass = outline
	for m: MeshInstance3D in _inner.find_children("*", "MeshInstance3D", true, false): m.material_override = mat; m.visibility_range_end = 190.0; m.extra_cull_margin = size * 1.5; m.lod_bias = [0.25, 0.35, 1.0][Game.quality]     # herds were drawn in full forty metres off, three times over
	var b := {}
	for i in skel.get_bone_count(): b[skel.get_bone_name(i)] = i
	b_root = b.root; b_chest = b.get("chest", -1); b_neck = b.get("neck", -1); b_head = b.get("head", -1); b_jaw = b.get("jaw", -1); b_eyes = b.get("eyes", -1); b_lids = b.get("lids", -1); b_orbit = b.get("orbit", -1); b_orbit2 = b.get("orbit2", -1)
	rest_root = skel.get_bone_rest(b_root).origin; var co := skel.get_bone_rest(b_chest).origin if b_chest >= 0 else Vector3.ZERO; chest_off = Vector2(co.z, co.y)
	for i in range(1, 9): if b.has("tail%d" % i): tails.append(b["tail%d" % i])
	for i in range(1, 5): if b.has("trunk%d" % i): trunk.append(b["trunk%d" % i])
	for i in 2:
		if b.has("wing%d" % i): wings.append([b["wing%d" % i], b.get("wing%db" % i, -1), -1.0 if i == 0 else 1.0])
		if b.has("arm%d" % i): arms.append([b["arm%d" % i], b.get("arm%db" % i, -1), -1.0 if i == 0 else 1.0])
	if not _geos.has(id):
		if _baked.is_empty(): var f := FileAccess.open("res://assets/world/shapes.bin", FileAccess.READ); _baked = f.get_var() if f else {"": 0}
		var kept: Array = _baked.get(id, []); _geos[id] = kept[1] if kept.size() == 2 and kept[0] == _print() else _measure(b)
	geo = _geos[id]; legs = geo.legs
	if motion == null: motion = BeastMotion.new(self)
	motion._pace = clampf(sqrt(size), 0.85, 1.7)
## Tells a rebuilt model from the one that was measured.
func _print() -> String:
	var mi: MeshInstance3D
	for q: MeshInstance3D in _inner.find_children("*", "MeshInstance3D", true, false): if q.mesh and q.skin: mi = q
	var bb := mi.mesh.get_aabb(); return "%d %s %s" % [mi.mesh.surface_get_array_len(0), bb.position.snapped(Vector3.ONE * 0.001), bb.size.snapped(Vector3.ONE * 0.001)]
## Reads leg lengths, footholds, belly height and body width from the mesh, so poses fit every shape.
func _measure(b: Dictionary) -> Dictionary:
	var mi: MeshInstance3D
	for q: MeshInstance3D in _inner.find_children("*", "MeshInstance3D", true, false): if q.mesh and q.skin: mi = q
	var arr := mi.mesh.surface_get_arrays(0); var V: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]; var B: PackedInt32Array = arr[Mesh.ARRAY_BONES]; var W: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]; var per := B.size() / V.size()
	var bind := PackedInt32Array(); for i in mi.skin.get_bind_count(): var bn := mi.skin.get_bind_name(i); bind.append(skel.find_bone(bn) if bn != &"" else mi.skin.get_bind_bone(i))
	var crown := 0.0; for v in V: crown = maxf(crown, v.y)
	var own := PackedInt32Array(); own.resize(V.size()); var low := {}; var ys := PackedFloat32Array(); var xs := PackedFloat32Array(); var trunkish := [b.root, b.get("chest", -1)]; var cz: float = skel.get_bone_global_rest(b.root).origin.z
	for i in V.size():
		var best := 0; for k in per: if W[i * per + k] > W[i * per + best]: best = k
		var o := bind[B[i * per + best]]; own[i] = o; low[o] = minf(low.get(o, 9.0), V[i].y)
		if o in trunkish: xs.append(absf(V[i].x)); if absf(V[i].x) < 0.14: ys.append(V[i].y)
	ys.sort(); xs.sort(); var tip := {}
	# a back heaped with trees or bells can push the belly estimate above the hips: then only what hangs below them counts
	if ys.size() and ys[int(ys.size() * 0.03)] > rest_root.y:
		var under := PackedFloat32Array()
		for y in ys: if y < rest_root.y: under.append(y)
		if under.size(): ys = under
	for i in V.size():
		var o := own[i]; if V[i].y < low[o] + 0.05: var e: Array = tip.get(o, [Vector3.ZERO, 0]); e[0] += V[i]; e[1] += 1; tip[o] = e
	var out := {"legs": [], "leg": 0.0, "hind": rest_root.y, "belly": ys[int(ys.size() * 0.03)] if ys.size() else 0.1, "half": xs[int(xs.size() * 0.9)] if xs.size() else 0.3, "root": rest_root.y, "sit": 0.62}; var fz := -0.3; var bz := 0.3; var count := 0
	for i in 16: if b.has("leg%du" % i): count += 1
	for i in count:
		var u: int = b["leg%du" % i]; var l: int = b.get("leg%dl" % i, -1); var back: bool = skel.get_bone_parent(u) == b.root; var H := skel.get_bone_global_rest(u).origin; var par := skel.get_bone_global_rest(skel.get_bone_parent(u)).origin; var h := H - par
		var q := {"i": i, "u": u, "l": l, "back": back, "hy": h.y, "hz": h.z}
		if l >= 0:
			var K := skel.get_bone_global_rest(l).origin; var F := K + Vector3(0, -0.2, 0); if tip.has(l): F = tip[l][0] / float(tip[l][1]); F.y = maxf(low[l], 0.0)
			var a := Vector2(K.y - H.y, K.z - H.z); var c := Vector2(F.y - K.y, F.z - K.z); var bend := wrapf(c.angle() - a.angle(), -PI, PI); var bird := body in BeastMotion.BIRDS
			q.merge({"ay": a.x, "az": a.y, "ab": c.angle(), "l1": maxf(a.length(), 0.03), "l2": maxf(c.length(), 0.03), "bend": bend, "fx": F.x, "fy": F.y, "fz": F.z, "fold": 1.0 if bird or (count == 4 and not back) else -1.0})
			if absf(bend) > 0.30 and not bird: q.fold = signf(bend)
			out.leg += (q.l1 + q.l2) / count
		if back: bz = H.z; out.hind = H.y
		else: fz = H.z
		out.legs.append(q)
	if out.leg <= 0.0: out.leg = maxf(rest_root.y, 0.2)
	out.sit = asin(clampf((float(out.hind) * 0.60 - 0.02) / maxf(0.25, cz - fz), 0.45, 0.80)); out["crown"] = crown
	# sitting: as upright as it can be with the rump on the ground, not in it, and both front paws still down
	var rump := PackedVector3Array(); for i in V.size(): if own[i] in trunkish and V[i].z > rest_root.z - 0.1: rump.append(V[i] - rest_root)
	var top: float = out.sit; out["sit_y"] = -float(out.hind) * 0.60
	for step in 12:
		var a := top * (1.0 - step * 0.075); var cs := cos(a); var sn := sin(a); var need := PackedFloat32Array(); var gap := -9.0
		for v in rump: need.append(0.02 - rest_root.y - v.y * cs + v.z * sn)
		need.sort(); out.sit = a; out.sit_y = maxf(-float(out.hind) * 0.60, need[int(need.size() * 0.97)] if need.size() else -9.0)
		for q in out.legs: if not q.back and q.has("l1"): var h := skel.get_bone_global_rest(q.u).origin - rest_root; gap = maxf(gap, rest_root.y + out.sit_y + h.y * cs - h.z * sn - q.fy - (q.l1 + q.l2) * 0.985)
		if gap <= 0.0: break
	out["seat"] = _find_seat(V, arr[Mesh.ARRAY_NORMAL], own, trunkish); out["girth"] = _girth(V, arr[Mesh.ARRAY_INDEX]); return out
## How wide it really is on the ground: the circle that holds all but the outermost sixth of its skin, tail and hind parts left out.
func _girth(V: PackedVector3Array, I: PackedInt32Array) -> float:
	var rows := []; var all := 0.0
	for k in range(0, I.size(), 3):
		var a := V[I[k]]; var b := V[I[k + 1]]; var c := V[I[k + 2]]; var s := (b - a).cross(c - a).length(); var m := (a + b + c) / 3.0; if m.z > rest_root.z + 0.15: continue
		rows.append(Vector2(Vector2(m.x, m.z).length(), s)); all += s
	rows.sort_custom(func(p, q): return p.x < q.x); var got := 0.0
	for r: Vector2 in rows: got += r.y; if got > all * 0.84: return r.x
	return 0.5
func height() -> float: return size * {"sauropod": 2.2, "strider": 1.6, "cervine": 1.6, "serpent": 1.2, "treant": 1.4, "jelly": 1.2}.get(body, 1.25)
## How deep it sits when out of its depth: about to the chest.
func draught() -> float: return clampf(rest_root.y * size * 0.92, height() * 0.26, height() * 0.55) * lerpf(0.72, 1.0, smoothstep(0.5, 1.2, size))
## Highest point of the model in its rest pose: antlers, crests and all.
func crown() -> float: return maxf(float(geo.crown) * size, height()) * scale.y
## Shapes the rule below cannot read: a bell tower, a skirt of tentacles, a neck full of wool.
const SEATS := {"campanox": Vector3(0.92, 0.6, -0.42), "dirgebell": Vector3(0.92, 0.6, 0.30), "sonnavar": Vector3(0.86, 0.75, -0.26), "obeliskar": Vector3(1.76, 0.6, 0.34), "orrowen": Vector3(1.62, 2.3, -1.22), "furrowmaw": Vector3(1.08, 1.38, -0.10), "miasmaw": Vector3(0.92, 0.9, 0.12), "sailbrim": Vector3(0.74, 1.2, -0.30), "nimbray": Vector3(0.82, 2.2, -0.08), "oculmere": Vector3(1.27, 0.6, 0.06), "khazrun": Vector3(1.45, 1.3, 0.34), "pyrrhion": Vector3(1.47, 0.95, 0.66), "calderax": Vector3(1.33, 1.0, 0.76), "trunkcoil": Vector3(1.18, 2.0, 0.79), "panacell": Vector3(1.68, 0.7, 0.26), "pyrelle": Vector3(1.18, 0.8, 0.54), "thalimar": Vector3(1.80, 0.5, 0.34), "lumivra": Vector3(1.46, 2.2, -0.34), "aerovane": Vector3(1.28, 1.9, -0.18), "amphorel": Vector3(1.36, 0.6, 0.50), "forgrun": Vector3(1.22, 0.9, -0.08), "auroweft": Vector3(0.90, 0.9, -0.12), "dynashell": Vector3(0.99, 1.2, -0.20), "atollar": Vector3(0.90, 1.0, 0.72), "grimharn": Vector3(0.95, 1.9, 0.02), "vexulon": Vector3(0.45, 1.1, 0.46), "sandrel": Vector3(0.62, 1.6, -0.30), "morrayne": Vector3(1.57, 0.7, 0.30), "aubade": Vector3(1.03, 1.9, -0.20), "umbrant": Vector3(0.90, 1.0, 0.08), "ignirath": Vector3(0.90, 0.7, 0.14), "ignavarr": Vector3(0.98, 0.7, 0.34), "vellaquin": Vector3(0.93, 0.6, 0.18), "morblight": Vector3(0.98, 0.8, 0.32), "glacimaw": Vector3(1.08, 0.8, 0.30), "humra": Vector3(1.32, 0.9, -0.18), "cisternel": Vector3(1.04, 0.9, -0.14), "granavel": Vector3(1.22, 1.1, -0.16)}
## Where a rider sits: height of the back, how far the body reaches behind it, how far behind the middle the seat is.
func seat() -> Vector3: return SEATS.get(id, geo.seat) * size
## Level backs carry the rider between hip and shoulder; upright bodies carry them piggyback. Heads, crests and tails do not count.
func _find_seat(V: PackedVector3Array, N: PackedVector3Array, own: PackedInt32Array, trunkish: Array) -> Vector3:
	var ys := PackedFloat32Array(); var zs := PackedFloat32Array(); var tail := 0.0; var idx := PackedInt32Array(); var all := 0.0
	for i in V.size():
		tail = maxf(tail, V[i].z); all = maxf(all, V[i].y)
		if own[i] in trunkish and absf(V[i].x) < 0.16: ys.append(V[i].y); zs.append(V[i].z); idx.append(i)
	if ys.size() < 12: return Vector3(all * 0.7, tail, 0.0)
	ys.sort(); zs.sort(); var n := ys.size(); var y0 := ys[int(n * 0.05)]; var y1 := ys[int(n * 0.95)]; var z0 := zs[int(n * 0.05)]; var z1 := zs[int(n * 0.95)]
	var got := PackedFloat32Array()
	if y1 - y0 > 1.25 * (z1 - z0) or body in ["treant", "octopus"]:
		for i in idx: if N[i].z > 0.3 and absf(V[i].x) < 0.13 and V[i].y > lerpf(y0, y1, 0.40) and V[i].y < lerpf(y0, y1, 0.75): got.append(V[i].z)
		got.sort(); return Vector3(lerpf(y0, y1, 0.62), tail, (got[int(got.size() * (0.97 if body in ["treant", "octopus"] else 0.55))] if got.size() else z1) + 0.04)
	var hip: float = skel.get_bone_global_rest(b_root).origin.z; var sho: float = skel.get_bone_global_rest(b_chest).origin.z if b_chest >= 0 else hip; var at := clampf(lerpf(hip, sho, 0.40), z0, z1)
	for i in idx: if N[i].y > 0.3 and absf(V[i].z - at) < 0.15 and absf(V[i].x) < 0.12: got.append(V[i].y)
	got.sort(); return Vector3(got[int(got.size() * 0.60)] if got.size() else lerpf(y0, y1, 0.9), tail, at)
## How much room it takes on the ground, as measured from its real shape; wings sweep above the others and count for half.
var _wide := 0.0
func radius() -> float:
	if _wide <= 0.0: _wide = clampf(float(geo.get("girth", 0.55)) * {"flying": 0.55, "hover": 0.80}.get(String(DB.beasts[id].ecology.locomotion), 1.0), 0.42, 1.15)
	return size * _wide + 0.15
func windup(kind: String, secs: float) -> void: motion.windup(kind, secs)
func strike(kind := "") -> void: motion.release(kind)
func hurt(away := Vector3.ZERO, force := 0.5) -> void: motion.hurt(away, force)
func habit(n: String) -> void: motion.habit(n)
## Drawn without discard (a phone then skips hidden pixels) unless it must dither: thinning out, dissolving, or the
## lens near enough to cut into it.
func _cut(yes: bool) -> void:
	var s: Shader = _sh if yes else _soft
	if mat.shader != s: mat.shader = s
	if outline:
		var o: Shader = _osh if yes else _osoft
		if outline.shader != o: outline.shader = o
var veil := 0.0:             # how far it is thinned out before the lens
	set(v): veil = v; mat.set_shader_parameter("veil", v)
var near_fade := 1.0:        # small where the lens is meant to come close
	set(v): near_fade = v; for m in [mat, outline]: if m: m.set_shader_parameter("near_fade", v)
var _gone := 0.0             # how far it is dissolved
var _wait := 0               # frames until the lens is looked at again: far from it nothing changes at once
func _process(_dt: float) -> void:
	_wait -= 1; if _wait > 0: return
	if mat == null or not is_visible_in_tree(): return
	var cam := get_viewport().get_camera_3d(); if cam == null: return
	var tall := height(); var gap := cam.global_position.distance_to(global_position + Vector3(0, tall * 0.5, 0)) - maxf(radius(), tall)
	_wait = 1 if gap < 8.0 else (6 if gap < 40.0 else 20)
	_cut(veil > 0.0 or _gone > 0.0 or gap < 2.6 * near_fade)

func set_dissolve(v: float) -> void:
	_gone = v; _wait = 0; if v > 0.0: _cut(true)
	mat.set_shader_parameter("dissolve", v)
	if outline: outline.set_shader_parameter("fade", 0.0 if v > 0.02 else 1.0)
func animate(dt: float) -> void:
	if skel == null: return
	motion.step(dt); _tilt = _tilt.lerp(tilt, minf(1.0, dt * 7.0)); _inner.rotation = Vector3(_tilt.x, 0.0, _tilt.y)
