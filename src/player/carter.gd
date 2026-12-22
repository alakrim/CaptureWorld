class_name Carter
## The carter borrows a villager's figure in his own colours: a road-green coat, a rust sash and grey hair.

static var _mesh := {}         # source mesh -> recoloured copy

static func dress(model: Node3D) -> void:
	if DisplayServer.get_name() == "headless": return
	for q: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if not _mesh.has(q.mesh): _mesh[q.mesh] = _recolour(q.mesh)
		q.mesh = _mesh[q.mesh]

static func _recolour(src: Mesh) -> ArrayMesh:
	var a: Array = src.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var c: PackedColorArray = a[Mesh.ARRAY_COLOR]
	for i in c.size():
		var k := c[i]
		var warm := k.h > 0.02 and k.h < 0.14
		if not warm or k.s < 0.25: continue
		var to := k
		if v[i].y > 1.56:
			if k.v < 0.5: to = Color.from_hsv(0.09, 0.08, minf(1.0, k.v * 1.75), k.a)      # hair and brows
		elif k.v < 0.59: to = Color.from_hsv(0.43, k.s * 0.72, k.v * 0.92, k.a)              # coat
		elif k.s < 0.45: to = Color.from_hsv(0.025, minf(1.0, k.s * 2.0), k.v * 0.72, k.a)   # sash and hems
		c[i] = to
	a[Mesh.ARRAY_COLOR] = c
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, src.surface_get_format(0) & ~Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	return out
