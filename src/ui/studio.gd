class_name Studio
## The little portrait studio: one warm key light with cool fill, and ways to frame a beast.

static func light(V: Viewport, fill := Color("#b8cdea")) -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_CLEAR_COLOR
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = fill
	env.environment.ambient_light_energy = 0.7
	V.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 200, 0)
	sun.light_color = Color("#fff0d4")
	sun.light_energy = 1.05
	V.add_child(sun)

## Bounds of the posed mesh in world space; with `only` set, just the vertices those bones own.
static func bounds(m: BeastModel, only := {}) -> AABB:
	var skel := m.skel
	var mi: MeshInstance3D = null
	for q: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		if q.mesh and q.skin: mi = q
	if mi == null: return AABB(Vector3(-0.6, 0, -0.6), Vector3(1.2, 1.4, 1.2))
	var move := []
	var owner := []
	for i in mi.skin.get_bind_count():
		var bn := mi.skin.get_bind_name(i)
		var bone := skel.find_bone(bn) if bn != &"" else mi.skin.get_bind_bone(i)
		owner.append(bone)
		move.append(skel.global_transform * skel.get_bone_global_pose(bone) * mi.skin.get_bind_pose(i))
	var arr := mi.mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var B: PackedInt32Array = arr[Mesh.ARRAY_BONES]
	var W: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
	var per := B.size() / verts.size()
	var out := AABB()
	var first := true
	for i in range(0, verts.size(), 2):
		var best := 0
		for k in per:
			if W[i * per + k] > W[i * per + best]: best = k
		var slot := B[i * per + best]
		if not only.is_empty() and not only.has(owner[slot]): continue
		var p: Vector3 = move[slot] * verts[i]
		if first:
			out = AABB(p, Vector3.ZERO)
			first = false
		else:
			out = out.expand(p)
	return out

## The head with its horns, ears and jaw; the whole creature when it has no head of its own.
static func head_box(m: BeastModel) -> AABB:
	var whole := bounds(m)
	if m.b_head < 0: return whole
	var set := {m.b_head: true}
	for i in m.skel.get_bone_count():
		var p := m.skel.get_bone_parent(i)
		if p >= 0 and set.has(p): set[i] = true
	var head := bounds(m, set)
	if head.size.length() < whole.size.length() * 0.12: return whole
	# keep a little chest in frame so that tiny heads are not blown up out of proportion
	var want := maxf(whole.size.x, whole.size.y) * 0.46
	var have := maxf(head.size.x, head.size.y)
	if have < want:
		var grow := (want - have) * 0.5
		head = head.grow(grow)
		head.position.y -= grow * 0.5
	return head
