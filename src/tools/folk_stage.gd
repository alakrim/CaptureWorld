extends Node3D
## People from the maker, side by side: folk.tscn -- out.png <all|name,name,...> [face|full|both] [cell]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Folk.open(); _more(); var names: Array = Array(a[1].split(",")) if a[1] != "all" else Folk.people.named.keys(); var how := a[2] if a.size() > 2 else "both"; var cell := int(a[3]) if a.size() > 3 else 420; RenderingServer.global_shader_parameter_set("foe_size", 0.0)
	var shots := []      # [height looked at, height shown, turn]
	if how != "face": shots.append_array([[0.93, 2.06, 0.0], [0.93, 2.06, -0.62], [0.93, 2.06, PI]])
	if how != "full": shots.append_array([[1.62, 0.50, 0.0], [1.62, 0.50, -0.62], [1.62, 0.50, -1.45]])
	var view := SubViewport.new(); view.size = Vector2i(cell, cell); view.own_world_3d = true; view.msaa_3d = Viewport.MSAA_4X; view.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(view)
	var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color("#a9cfe0"); env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color("#a9c4e8"); env.environment.ambient_light_energy = 0.6; view.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-38, 205, 0); sun.light_color = Color("#fff2d8"); sun.light_energy = 0.6; view.add_child(sun)
	var cam := Camera3D.new(); view.add_child(cam); cam.fov = 12.0; cam.make_current()
	var out := Image.create(cell * shots.size(), cell * names.size(), false, Image.FORMAT_RGBA8); var row := 0
	for n: String in names:      # a name, or land:number[:trade] for a stranger
		var w := n.split(":"); var t0 := Time.get_ticks_usec(); var p := Folk.make(Strangers.make(w[0], int(w[1]), w[2] if w.size() > 2 else "") if w.size() > 1 else n); print("folk: ", n, " ", (Time.get_ticks_usec() - t0) / 1000, " ms ", p.find_child("Body", true, false).mesh.surface_get_array_index_len(0) / 3, " triangles"); view.add_child(p); _pose(p)
		for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false): m.material_override.set_shader_parameter("near_fade", 0.1); if m.material_override.next_pass: m.material_override.next_pass.set_shader_parameter("near_fade", 0.1)
		for i in shots.size():
			var s: Array = shots[i]; var far: float = s[1] * 0.5 / tan(deg_to_rad(6.0)); cam.position = Vector3(0, s[0] * p.scale.y + 0.02, -far); cam.look_at(Vector3(0, s[0] * p.scale.y, 0)); p.rotation.y = s[2]
			await get_tree().process_frame; await get_tree().process_frame; await RenderingServer.frame_post_draw; var im := view.get_texture().get_image(); im.convert(Image.FORMAT_RGBA8); out.blit_rect(im, Rect2i(0, 0, cell, cell), Vector2i(i * cell, row * cell))
		p.queue_free(); row += 1
	out.save_png(a[0]); get_tree().quit()
func _pose(p: Node3D) -> void:      # arms a little out, as they hang in the game
	var sk: Skeleton3D = p.get_node("Bones")
	for i in 2: sk.set_bone_pose_rotation(sk.find_bone("arm%d" % i), Quaternion(Vector3(0, 0, 1), (-1.0 if i == 0 else 1.0) * 0.10)); sk.set_bone_pose_rotation(sk.find_bone("arm%db" % i), Quaternion(Vector3(1, 0, 0), 0.24))
## LOOKS=file: also people whose looks are written but not yet in the game
func _more() -> void:
	if not OS.has_environment("LOOKS"): return
	var more: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LOOKS"))); Folk.people.named.merge(more.named, true)
