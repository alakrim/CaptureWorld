extends Node3D
## Contact sheet of props with the real prop shader: scenes/props_sheet.tscn -- out.png cols cell pitch yaw name name ...
## Every cell shows one prop at true size on a patch of ground, so sizes can be compared within a row.
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var cols := int(a[1]); var cell := float(a[2]); var pitch := deg_to_rad(float(a[3])); var yaw := deg_to_rad(float(a[4])); var names := a.slice(5); var rows := ceili(names.size() / float(cols))
	RenderingServer.global_shader_parameter_set("player_pos", Vector3(0, -500, 0))
	var env := WorldEnvironment.new(); env.environment = Environment.new(); add_child(env)
	var e := env.environment; e.background_mode = Environment.BG_COLOR; e.background_color = Color("#a9cfe8")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(DB.biomes["verdant_vale"].ambient); e.ambient_light_energy = 0.04; e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var sun := DirectionalLight3D.new(); sun.light_color = Color("#fff3dc"); sun.light_energy = 0.70; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 200.0; sun.shadow_bias = 0.06; sun.shadow_normal_bias = 1.5; sun.shadow_opacity = 0.85; add_child(sun); sun.look_at_from_position(Vector3(0.6, 0.75, 0.5).normalized() * 10.0, Vector3.ZERO, Vector3.UP)
	var W: World = World.new()
	if OS.get_environment("RAW") != "":      # straight from the baked files, without waiting for an import
		for n in names:
			var doc := GLTFDocument.new(); var st := GLTFState.new(); if doc.append_from_file(ProjectSettings.globalize_path("res://assets/props/%s.glb" % n), st) != OK: continue
			var s: Node = doc.generate_scene(st); var f := s.find_children("*", "ImporterMeshInstance3D", true, false); if f.is_empty(): f = s.find_children("*", "MeshInstance3D", true, false)
			var mesh: Mesh = (f[0] as ImporterMeshInstance3D).mesh.get_mesh() if f[0] is ImporterMeshInstance3D else (f[0] as MeshInstance3D).mesh
			W._meshes[n] = W._prop_lod(mesh); s.free()
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = rows * cell; cam.far = 600.0; add_child(cam)
	var back := Basis(Vector3.RIGHT, -pitch)
	var gm := StandardMaterial3D.new(); gm.albedo_color = Color("#7fa651")
	for i in names.size():
		var spot := Vector3((i % cols) * cell, -(i / cols) * cell, 0)
		var holder := Node3D.new(); add_child(holder); holder.position = spot; holder.basis = back.inverse()
		var m := MeshInstance3D.new(); var far: bool = names[i].ends_with("_far"); m.mesh = W.prop_mesh(names[i])
		var mat: ShaderMaterial = W.prop_mat("solid").duplicate(); m.material_override = mat; m.rotation.y = yaw; holder.add_child(m)
		var g := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = cell * 0.36; cm.bottom_radius = cell * 0.36; cm.height = 0.02; g.mesh = cm; g.material_override = gm; holder.add_child(g); g.position.y = -0.03
		var l := Label3D.new(); l.text = names[i]; l.position = spot + Vector3(0, -cell * 0.07, cell); l.pixel_size = cell * 0.0028; l.modulate = Color.BLACK; l.outline_modulate = Color.WHITE; add_child(l)
	var mid := Vector3((cols - 1) * cell * 0.5, -(rows - 1) * cell * 0.5 + cell * 0.38, 0)
	cam.position = mid + Vector3(0, 0, 100); cam.look_at(mid)
	for i in 8: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a[0]); W.free(); get_tree().quit()
