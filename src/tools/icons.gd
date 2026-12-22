extends Node
## Bakes assets/icons/<id>.png portraits: godot --path . res://scenes/icons.tscn [-- id ...]
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute("res://assets/icons"); var V := SubViewport.new(); V.size = Vector2i(384, 384); V.transparent_bg = true; V.own_world_3d = true; V.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(V)
	var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_CLEAR_COLOR; env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color("#b8cdea"); env.environment.ambient_light_energy = 0.7; V.add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-42, 200, 0); sun.light_color = Color("#fff0d4"); sun.light_energy = 1.05; V.add_child(sun); var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; V.add_child(cam)
	var ids: Array = OS.get_cmdline_user_args(); if ids.is_empty(): ids = DB.order
	for id in ids:
		var m := BeastModel.new(); V.add_child(m); m.setup(id); var s := 1.0 / m.size; m.scale = Vector3.ONE * s; m.rotation.y = PI - 0.72; m.motion.t = 0.4; m.motion.blink = 3.0; if DB.beasts[id].ecology.locomotion in ["flying", "hover"]: m.pose = "fly"
		for k in 20: m.animate(0.05)
		cam.size = 3.4; cam.position = Vector3(0, 0.8, 8); cam.rotation = Vector3.ZERO; for k in 2: await RenderingServer.frame_post_draw
		var u := V.get_texture().get_image().get_used_rect(); if u.size.x < 4: push_error("empty icon " + id); continue
		var px := cam.size / 384.0; var c := Vector2(u.position) + Vector2(u.size) * 0.5; cam.position += Vector3((c.x - 192) * px, -(c.y - 192) * px, 0); cam.size *= minf(maxf(u.size.x, u.size.y) / 384.0 * 1.06, 1.3); for k in 2: await RenderingServer.frame_post_draw
		var im := V.get_texture().get_image(); im.resize(192, 192, Image.INTERPOLATE_LANCZOS); im.save_png("res://assets/icons/%s.png" % id); m.free()
	print("icons ", ids.size()); get_tree().quit()
