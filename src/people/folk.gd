class_name Folk
## Puts people together: pieces from one wardrobe (assets/people/kit.bin, baked by tools/art/folk), dyed, and set on a
## skeleton whose joints carry the build and the features. A person is a short recipe (data/people.json); the same
## recipe always gives the same person. Bodies share their pieces, so a whole town costs no more on disk than one.

const KIT := "res://assets/people/kit.bin"
const LODS := [0.007, 0.018, 0.045]
const OPEN_HATS := ["hat_goggles", "hat_wreath", "hat_band"]      # these leave the hair as it is
static var _head := {}
static var _raw := PackedByteArray()
static var _base := 0
static var _bank := {}             # pieces already unpacked
static var _meshes := {}           # what somebody wears -> the finished mesh, the latest KEPT of them
const KEPT := 64                   # more than any town holds; half a megabyte each
static var _sewing := {}           # what somebody wears -> [the task at work on it, [what it made]]
static var _lock := Mutex.new()    # over _bank
static var _shader: Shader
static var _ink: Shader
static var people := {}

static func open() -> bool:
	if not _head.is_empty(): return true
	var b := FileAccess.get_file_as_bytes(KIT)
	if b.is_empty(): return false
	var all := b.slice(4).decompress(b.decode_u32(0), FileAccess.COMPRESSION_DEFLATE); var n := all.decode_u32(0)
	_head = JSON.parse_string(all.slice(4, 4 + n).get_string_from_utf8()); _raw = all; _base = 4 + n
	people = JSON.parse_string(FileAccess.get_file_as_string("res://data/people.json"))
	return true
## Near the lens people thin out dot by dot; further off they are drawn whole, which costs a phone much less.
static func cut(m: ShaderMaterial, near: bool) -> void:
	var s: Shader = load("res://shaders/folk.gdshader" if near else "res://shaders/folk_solid.gdshader")
	if m.shader == s: return
	m.shader = s
	if m.next_pass is ShaderMaterial: m.next_pass.shader = load("res://shaders/folk_outline.gdshader" if near else "res://shaders/folk_outline_solid.gdshader")
static func has(who: String) -> bool: return open() and people.named.has(who)
static func _cut(r: Array) -> PackedByteArray: return _raw.slice(_base + int(r[0]), _base + int(r[0]) + int(r[1]))
static func piece(n: String) -> Dictionary:
	_lock.lock(); var p := _piece(n); _lock.unlock(); return p
static func _piece(n: String) -> Dictionary:
	if not _bank.has(n):
		var p: Dictionary = _head.pieces[n]; var lod := []
		for l in p.lod: lod.append(_cut(l[1]).to_int32_array())
		_bank[n] = {"v": _cut(p.v).to_vector3_array(), "n": _cut(p.nr).to_vector3_array(), "c": _cut(p.c).to_color_array(), "uv": _cut(p.uv).to_vector2_array(), "uv2": _cut(p.uv2).to_vector2_array(), "rest": _cut(p.rest).to_float32_array(), "b": _cut(p.b).to_int32_array(), "w": _cut(p.w).to_float32_array(), "f": _cut(p.f).to_int32_array(), "lod": lod, "hid": p.hid}
	return _bank[n]

## Has this person's body sewn beside the game, so that a town fills without a stutter: true once it lies ready.
static func ready(who: Variant) -> bool:
	open(); var w := wear(who if who is Dictionary else recipe(who)); var key := ",".join(w)
	if _meshes.has(key): return true
	if not _sewing.has(key): var out := [null]; _sewing[key] = [WorkerThreadPool.add_task(func(): out[0] = _sew(w)), out]
	if not WorkerThreadPool.is_task_completed(_sewing[key][0]): return false
	dress(w); return true
## Before the game closes: a task left at work holds the whole program up.
static func finish() -> void:
	for k in _sewing: WorkerThreadPool.wait_for_task_completion(_sewing[k][0])
	_sewing.clear()
## One mesh out of all the pieces somebody wears.
static func dress(wear: Array) -> ArrayMesh:
	var key := ",".join(wear); var m: ArrayMesh = _meshes.get(key)
	if m: return m
	var q: Array
	if _sewing.has(key): WorkerThreadPool.wait_for_task_completion(_sewing[key][0]); q = _sewing[key][1][0]; _sewing.erase(key)
	else: q = _sew(wear)
	m = ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q[0], [], {LODS[0]: q[1][0], LODS[1]: q[1][1], LODS[2]: q[1][2]}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	_meshes[key] = m
	if _meshes.size() > KEPT: _meshes.erase(_meshes.keys()[0])      # whoever still wears it keeps it
	return m
static func _sew(wear: Array) -> Array:
	var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var rest := PackedFloat32Array(); var b := PackedInt32Array(); var w := PackedFloat32Array(); var f := PackedInt32Array(); var less := [PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
	var bare := wear.map(func(x: String) -> String: return x.get_slice(" ", 0))
	for full: String in wear:
		var q := full.get_slice(" ", 0)
		if not _head.pieces.has(q): push_warning("no such piece: " + q); continue
		var p := piece(q); var at := v.size(); v.append_array(p.v); n.append_array(p.n); c.append_array(p.c); uv.append_array(p.uv); uv2.append_array(_redyed(p.uv2, full)); rest.append_array(p.rest); b.append_array(p.b); w.append_array(p.w)
		_shift(p.f, at, f, _hidden(p, bare, 0))
		for l in 3:
			var own: bool = p.lod.size() > l; _shift(p.lod[l] if own else p.f, at, less[l], _hidden(p, bare, l + 1 if own else 0))
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_COLOR] = c; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2; a[Mesh.ARRAY_CUSTOM0] = rest; a[Mesh.ARRAY_BONES] = b; a[Mesh.ARRAY_WEIGHTS] = w; a[Mesh.ARRAY_INDEX] = f
	return [a, less]
## "over_vest over=leather" takes the vest's cloth from another pot than the rest of what is called `over`.
static func _redyed(uv2: PackedVector2Array, full: String) -> PackedVector2Array:
	if not full.contains(" "): return uv2
	var to := range(16); var names: Array = _head.dyes
	for w in full.split(" ").slice(1): var ab := w.split("="); to[names.find(ab[0])] = names.find(ab[1])
	var o := uv2.duplicate()
	for i in o.size(): var s := int(o[i].x); o[i].x = float(to[s & 15] + to[(s >> 4) & 15] * 16 + to[(s >> 8) & 15] * 256)
	return o
## Which faces of a piece lie out of sight under what else is worn: one bit each, for the finest mesh (0) and every
## lighter one, noted when the kit was baked.
static func _hidden(p: Dictionary, wear: Array, level: int) -> PackedByteArray:
	var o := PackedByteArray()
	for g: String in wear:
		if not p.hid.has(g): continue
		var m := _cut(p.hid[g][level])
		if o.is_empty(): o = m
		else: for i in m.size(): o[i] = o[i] | m[i]
	return o
static func _shift(f: PackedInt32Array, by: int, to: PackedInt32Array, hid: PackedByteArray) -> void:
	var at := to.size(); var n := f.size()
	if hid.is_empty():
		to.resize(at + n)
		for i in n: to[at + i] = f[i] + by
		return
	for t in n / 3:
		if hid[t >> 3] >> (t & 7) & 1: continue
		to.push_back(f[t * 3] + by); to.push_back(f[t * 3 + 1] + by); to.push_back(f[t * 3 + 2] + by)

## A person as a node: a Skeleton3D called "Bones" with the dressed body on it.
static func make(who: Variant) -> Node3D:
	open(); var r: Dictionary = who if who is Dictionary else recipe(who); var root := Node3D.new(); var sk := Skeleton3D.new(); sk.name = "Bones"; root.add_child(sk)
	var bones: Array = _head.bones; var at := []; var shape := build(r)
	for i in bones.size(): sk.add_bone(bones[i][0]); at.append(Vector3(bones[i][1][0], bones[i][1][1], bones[i][1][2]))
	var here := []
	for i in bones.size(): here.append(at[i] + shape.get(bones[i][0], [Vector3.ONE, Vector3.ZERO, Vector3.ZERO])[1])
	var skin := Skin.new()
	for i in bones.size():
		var up := int(bones[i][2]); var s: Array = shape.get(bones[i][0], [Vector3.ONE, Vector3.ZERO, Vector3.ZERO])
		if up >= 0: sk.set_bone_parent(i, up)
		sk.set_bone_rest(i, Transform3D(Basis(), here[i] - (here[up] if up >= 0 else Vector3.ZERO)))
		skin.add_named_bind(bones[i][0], Transform3D(Basis.from_scale(s[0]), s[2]) * Transform3D(Basis(), -at[i]))
	sk.set_meta("staff", "gear_staff" in r.get("wear", [])); sk.reset_bone_poses(); sk.set_bone_pose_scale(sk.find_bone("gape"), Vector3(0.6, 0.001, 0.6))
	var mi := MeshInstance3D.new(); mi.name = "Body"; mi.mesh = dress(wear(r)); mi.skin = skin; sk.add_child(mi); mi.skeleton = NodePath(".."); mi.material_override = paint(r); mi.extra_cull_margin = 0.5
	root.scale = Vector3.ONE * float(r.get("tall", 1.0)); root.set_meta("recipe", r); return root
## Nobody goes about as a bare head: a name without a recipe gets the looks of a stranger, always the same ones.
static func recipe(who: String) -> Dictionary: open(); return people.named[who] if people.named.has(who) else Strangers.make(str(Towns.by_id(Towns.person(who).get("town", "")).get("land", "verdant_vale")), absi(hash(who)) % 9973)

## Every joint that is not plain: [how much fuller it is, where it sits, how far its flesh is pushed].
static func build(r: Dictionary) -> Dictionary:
	var b: Dictionary = r.get("body", {}); var g := func(k: String, d := 1.0) -> float: return float(b.get(k, d))
	var o := {}; var wide: float = g.call("chest"); var deep: float = g.call("depth"); var hd: float = g.call("head")
	o.root = [Vector3(g.call("hips"), 1, lerpf(1.0, g.call("hips"), 0.8)), Vector3.ZERO, Vector3.ZERO]; o.spine = [Vector3(g.call("waist"), 1, lerpf(1.0, g.call("waist"), 0.7)), Vector3.ZERO, Vector3.ZERO]; o.chest = [Vector3(wide, 1, deep), Vector3.ZERO, Vector3.ZERO]
	var bl: float = g.call("belly", 0.0); o.belly = [Vector3(g.call("waist") * (1.0 + bl * 0.45), 1.0 + bl * 0.18, 1.0 + bl * 0.6), Vector3.ZERO, Vector3(0, -0.02 * bl, -0.085 * bl)]
	var bu: float = g.call("bust", 0.0); o.bust = [Vector3(wide * (1.0 + bu * 0.10), 1.0 + bu * 0.12, deep), Vector3.ZERO, Vector3(0, -0.004 * bu, -0.030 * bu)]
	o.neck = [Vector3(g.call("neck"), 1, g.call("neck")), Vector3.ZERO, Vector3.ZERO]
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0; var out := Vector3(sd * ((wide - 1.0) * 0.17 + g.call("shoulder", 0.0)), 0, 0); var a: float = g.call("arm"); var fo: float = g.call("fore"); var ha: float = g.call("hand"); var th: float = g.call("thigh"); var ca: float = g.call("calf"); var fe: float = g.call("foot")
		o["coll%d" % i] = [Vector3(1, 1, lerpf(1.0, deep, 0.6)), out * 0.3, out * 0.3]; o["arm%d" % i] = [Vector3(a, 1, a), out, Vector3.ZERO]; o["arm%db" % i] = [Vector3(fo, 1, fo), out, Vector3.ZERO]; o["hand%d" % i] = [Vector3(ha, ha, ha), out, Vector3.ZERO]
		o["leg%du" % i] = [Vector3(th, 1, th), Vector3.ZERO, Vector3.ZERO]; o["leg%dl" % i] = [Vector3(ca, 1, ca), Vector3.ZERO, Vector3.ZERO]; o["foot%d" % i] = [Vector3(fe, 1, fe), Vector3.ZERO, Vector3.ZERO]; o["toe%d" % i] = [Vector3(fe, 1, fe), Vector3(0, 0, -0.085 * (fe - 1.0)), Vector3.ZERO]
	# the head grows from the neck; the features sit in it, moved and sized one by one
	var f: Dictionary = r.get("face", {}); var h := func(k: String, d := 0.0) -> float: return float(f.get(k, d))
	var foot := Vector3(0, 1.47, 0.006)
	var put := func(n: String, size: Vector3, move: Vector3) -> void: var p := bone_at(n); o[n] = [size * hd, (p - foot) * (hd - 1.0) + move * hd, Vector3.ZERO]
	put.call("head", Vector3(1.0 + h.call("wide") * 0.10, 1.0, 1.0), Vector3.ZERO); put.call("eyes", Vector3.ONE, Vector3.ZERO)
	put.call("jaw", Vector3(1.0 + h.call("jaw") * 0.30, 1.0 + h.call("chin") * 0.16, 1.0 + h.call("jaw") * 0.06), Vector3(0, -0.006 * h.call("chin"), -0.004 * h.call("chin"))); put.call("nose", Vector3(1.0 + h.call("nose_w") * 0.55, 1.0 + h.call("nose_l") * 0.35, 1.0 + h.call("nose") * 0.45), Vector3(0, -0.004 * h.call("nose_l"), -0.007 * h.call("nose")))
	put.call("mouth", Vector3(1.0 + h.call("mouth") * 0.30, 1.0 + h.call("lips") * 0.40, 1.0 + h.call("lips") * 0.10), Vector3(0, 0.005 * h.call("mouth_y"), -0.0015 * h.call("lips"))); put.call("gape", Vector3(1.0 + h.call("mouth") * 0.25, 1, 1), Vector3(0, 0.005 * h.call("mouth_y"), 0))
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0; put.call("smile%d" % i, Vector3.ONE, Vector3(sd * 0.006 * h.call("mouth"), 0.005 * h.call("mouth_y") + 0.0035 * h.call("smile", 0.45), 0)); put.call("cheek%d" % i, Vector3.ONE * (1.0 + h.call("cheek") * 0.16), Vector3(sd * 0.007 * h.call("cheek"), 0.004 * h.call("bones"), -0.003 * h.call("bones")))
		var e: Vector3 = Vector3.ONE * (1.0 + float(h.call("eye")) * 0.16); e.y *= 1.0 + h.call("eye_h") * 0.14; var em := Vector3(sd * 0.005 * h.call("eye_x"), 0.006 * h.call("eye_y"), 0); put.call("eye%d" % i, e, em); put.call("lid%d" % i, e, em)
		put.call("brow%d" % i, Vector3(1, 1.0 + h.call("brow") * 0.35, 1.0 + h.call("brow") * 0.08), Vector3(sd * 0.004 * h.call("eye_x"), 0.006 * h.call("brow_y") + 0.004 * h.call("eye_y"), -0.0015 * h.call("brow"))); put.call("ear%d" % i, Vector3.ONE * (1.0 + h.call("ear") * 0.35), Vector3(sd * 0.006 * h.call("wide"), 0, 0))
	return o
static func bone_at(n: String) -> Vector3:
	for b in _head.bones: if b[0] == n: return Vector3(b[1][0], b[1][1], b[1][2])
	return Vector3.ZERO
static func wear(r: Dictionary) -> Array:
	var w: Array = ["head", "mouth", "eyes_" + r.get("eyes", "calm"), "brows_" + r.get("brows", "soft")]
	w.append_array(r.get("wear", []))
	# what one thing asks of another: trousers go into boots, hair lies flat under a hat, a belt goes over what is worn
	var names := w.map(func(x: String) -> String: return x.get_slice(" ", 0)); var high := names.any(func(x: String) -> bool: return x in ["shoes_tall", "shoes_fur"]); var hat := names.any(func(x: String) -> bool: return x.begins_with("hat_") and not x in OPEN_HATS)
	var over := names.any(func(x: String) -> bool: return x in ["over_vest", "over_jacket", "over_coat", "over_furcoat"]); var wide := names.any(func(x: String) -> bool: return x in ["top_tunic", "top_robe", "top_dress", "top_wrap"])
	var full := names.any(func(x: String) -> bool: return x in ["top_dress", "legs_skirt", "legs_kilt"])
	if "shoes_sandals" in names:      # sandals come with the bare leg
		for q in ["hose", "calves"]: if q in names: w.remove_at(names.find(q)); names.erase(q)
	elif (full or "legs_breeches" in names or "legs_baggy" in names) and not high and not "calves" in names and not "hose" in names: w.append("hose"); names.append("hose")
	for i in w.size():
		var x: String = names[i]; var y := x
		if "hat_headwrap" in names and x.begins_with("hair_"): y = "hair_crop_hat"      # under the wrap only the brow is seen
		elif high and _head.pieces.has(x + "_in"): y += "_in"
		elif hat and x.begins_with("hair_"): y += "_hat"
		elif x == "over_apron" and full: y += "_wide"
		elif x in ["belt", "sash"]: y += "_over" if over else "_wide" if wide else ""
		w[i] = y + (w[i] as String).substr(x.length())
	return w

## The colours somebody is dyed in, and the skin's own blood.
static func paint(r: Dictionary) -> ShaderMaterial:
	if _shader == null: _shader = load("res://shaders/folk_solid.gdshader"); _ink = load("res://shaders/folk_outline_solid.gdshader")
	var d: Dictionary = r.get("dye", {}); var skin := Color(d.get("skin", "#f3cba8")); var hair := Color(d.get("hair", "#5a3c2c")); var out := PackedVector3Array()
	for n: String in _head.dyes:
		var c := Color.WHITE
		if d.has(n): c = Color(d[n])
		elif n == "blood": c = skin.lerp(Color("#d64a42"), 0.62) * Color(0.98, 0.92, 0.92)
		elif n == "white": c = Color("#f4eeea")
		elif n == "lash": c = hair.darkened(0.72).lerp(Color("#241418"), 0.5)
		elif n == "leather": c = Color("#7a5638")
		elif n == "metal": c = Color("#dcb058")
		elif n == "shoe": c = Color("#6e4e36")
		elif n == "iris": c = Color("#5a7fae")
		elif n == "hair": c = hair
		elif n == "skin": c = skin
		else: c = Color("#8a8478")
		out.append(Vector3(c.r, c.g, c.b))
	var a := ShaderMaterial.new(); a.shader = _shader; a.set_shader_parameter("dye", out); BeastModel.dress_skin(a, "human", 1.0 if Game.quality > 0 else 0.0)
	if Game.quality > 0: var o := ShaderMaterial.new(); o.shader = _ink; o.render_priority = -1; o.set_shader_parameter("width", 0.5); o.set_shader_parameter("dye", out); a.next_pass = o
	return a
