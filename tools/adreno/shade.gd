extends SceneTree
# One small quad for each shader named in SHADERS, under a sun with shadows: so the engine writes them in the form the island uses.
func _initialize() -> void: _run()
func _run() -> void:
	var top := Node3D.new(); root.add_child(top); var c := Camera3D.new(); top.add_child(c); c.position = Vector3(0, 2, 6); c.current = true
	var L := DirectionalLight3D.new(); L.shadow_enabled = true; L.rotation_degrees = Vector3(-50, 30, 0); L.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; top.add_child(L)
	var we := WorldEnvironment.new(); we.environment = Environment.new(); we.environment.fog_enabled = true; top.add_child(we); var i := 0
	for p in OS.get_environment("SHADERS").split(",", false):
		var s := Shader.new(); s.code = FileAccess.get_file_as_string("res://" + p) + "\nuniform float zz_%s;\n" % p.get_file().get_basename()      # by this name it is found again
		var m := ShaderMaterial.new(); m.shader = s; var q := QuadMesh.new(); q.size = Vector2.ONE; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = q; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D(Basis(), Vector3(i * 1.2 - 3, 1, 0)))
		var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = m; n.custom_aabb = AABB(Vector3(-9, -9, -9), Vector3(18, 18, 18)); top.add_child(n); i += 1
	for k in 6: await process_frame
	quit()
