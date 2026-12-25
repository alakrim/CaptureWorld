extends Node3D
## Pictures of the rooms as the game's lens sees them: scenes/room_sheet.tscn -- out.png room[:yaw[:pitch[:dist]]] ...
## A room is a shell (room_quay_s), or an entry of data/rooms.json with all that stands in it. RAW=1 reads the baked files without an import.
static func light(world_env: Environment, sun: DirectionalLight3D, night := false) -> void:
	var a := Color("#e8c89c") if not night else Color("#a8845c")
	RenderingServer.global_shader_parameter_set("sky_fill", Vector3(a.r, a.g, a.b) * (0.42 if not night else 0.34)); RenderingServer.global_shader_parameter_set("ground_fill", Vector3(0.30, 0.23, 0.18))
	RenderingServer.global_shader_parameter_set("moonlit", 0.0); RenderingServer.global_shader_parameter_set("glow_far", 1.0); RenderingServer.global_shader_parameter_set("player_pos", Vector3(0, 0, 0))
	world_env.background_mode = Environment.BG_COLOR; world_env.background_color = Color("#17131a"); world_env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; world_env.ambient_light_color = a; world_env.ambient_light_energy = 0.04
	sun.light_color = Color("#ffe2b4") if not night else Color("#ffc68a"); sun.light_energy = 0.50 if not night else 0.42; sun.shadow_enabled = true; sun.directional_shadow_max_distance = 40.0
	sun.rotation = Vector3(deg_to_rad(-62), deg_to_rad(28), 0)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var pics: Array[Image] = []; var env := WorldEnvironment.new(); env.environment = Environment.new(); add_child(env)
	var sun := DirectionalLight3D.new(); add_child(sun); light(env.environment, sun, OS.get_environment("NIGHT") != "")
	var W := World.new(); var cam := Camera3D.new(); cam.fov = 58.0; add_child(cam); var rooms := {}
	if FileAccess.file_exists("res://data/rooms.json"): for r in JSON.parse_string(FileAccess.get_file_as_string("res://data/rooms.json")).rooms: rooms[r.id] = r
	for i in range(1, a.size()):
		var q := a[i].split(":"); var r: Dictionary = rooms.get(q[0], {}); var kind: String = "room_%s_%s" % [r.style, r.size] if not r.is_empty() else q[0]
		var holder := Node3D.new(); add_child(holder); var yaw := deg_to_rad(float(q[1]) if q.size() > 1 else 20.0); var pitch := deg_to_rad(float(q[2]) if q.size() > 2 else 45.0); var dist := float(q[3]) if q.size() > 3 else 6.5
		_put(W, holder, kind, Vector3.ZERO, 0.0)
		for t in r.get("things", []): _put(W, holder, t[0], Vector3(t[1], t[4] if t.size() > 4 else 0.0, t[2]), deg_to_rad(t[3]))
		var at := Vector3(0, 1.2, 0); cam.look_at_from_position(at + Vector3(sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch)) * dist, at)
		for k in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		pics.append(get_viewport().get_texture().get_image()); holder.free()
	var cols := mini(int(OS.get_environment("COLS")) if OS.get_environment("COLS") != "" else 2, pics.size()); var s := pics[0].get_size(); var out := Image.create(s.x * cols, s.y * ceili(float(pics.size()) / cols), false, pics[0].get_format())
	for i in pics.size(): out.blit_rect(pics[i], Rect2i(Vector2i.ZERO, s), Vector2i(i % cols * s.x, i / cols * s.y))
	out.save_png(a[0]); W.free(); get_tree().quit()
func _put(W: World, to: Node3D, n: String, at: Vector3, yaw: float) -> void:
	if not W._meshes.has(n) and OS.get_environment("RAW") != "":
		var doc := GLTFDocument.new(); var st := GLTFState.new(); if doc.append_from_file(ProjectSettings.globalize_path("res://assets/props/%s.glb" % n), st) != OK: printerr("SCRIPT no ", n); return
		var s: Node = doc.generate_scene(st); var f := s.find_children("*", "ImporterMeshInstance3D", true, false); if f.is_empty(): f = s.find_children("*", "MeshInstance3D", true, false)
		W._meshes[n] = W._prop_lod((f[0] as ImporterMeshInstance3D).mesh.get_mesh() if f[0] is ImporterMeshInstance3D else (f[0] as MeshInstance3D).mesh); s.free()
	var m := MeshInstance3D.new(); m.mesh = W.prop_mesh(n); var mat: ShaderMaterial = W.prop_mat("solid").duplicate(); m.material_override = mat; m.position = at; m.rotation.y = yaw
	if n.begins_with("room_"):
		mat.shader = load("res://shaders/room.gdshader"); var b := m.mesh.get_aabb(); mat.set_shader_parameter("room_half", Vector2(b.end.x - 0.24, b.end.z - 0.24)); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.add_child(m)
