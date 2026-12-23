extends Node3D
## Contact sheet renderer for art review: godot --path . res://scenes/sheet.tscn -- out.png cols id id id ...
## A closer look at people: SPAN=0.6 (metres of height in the picture) EYE=1.6 (height the lens looks at) SHUT=1 (eyes closed)
const POSES := ["idle", "graze", "sleep", "fly", "swim", "down", "alert", "sit"]

func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var cols := int(a[1]); var ids := a.slice(2); var rows := ceili(ids.size() / float(cols))
	for id in ids:      # a mistyped argument must end the run, not leave it standing
		var why := bad_arg(id)
		if why != "":
			printerr("SHEET ERROR: '%s': %s" % [id, why]); get_tree().quit(1); return
	var env := WorldEnvironment.new(); env.environment = Environment.new(); add_child(env)
	env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color("#a9cfe0")
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color("#a9c4e8"); env.environment.ambient_light_energy = 0.55
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 150, 0); sun.light_color = Color("#fff2d8"); sun.light_energy = 1.0; add_child(sun)
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = rows * 2.1; add_child(cam); var near := float(OS.get_environment("SPAN")) / 2.1 if OS.has_environment("SPAN") else 1.0
	cam.position = Vector3((cols - 1) * 1.15, -(rows - 1) * 1.05 + 1.6, 20); cam.look_at(Vector3((cols - 1) * 1.15, -(rows - 1) * 1.05 + 0.55, 0))
	if near < 1.0: cam.size *= near; var up := float(OS.get_environment("EYE")) if OS.has_environment("EYE") else 0.85; cam.position = Vector3((cols - 1) * 1.15 * near, up - 0.25 - (rows - 1) * 1.05 * near, 20); cam.rotation = Vector3.ZERO
	for i in ids.size():
		if ids[i].begins_with("warden") or ids[i].begins_with("npc_"):      # people: name@degrees, 0 = seen from behind
			var who := ids[i].split("@"); var h: Node3D = load("res://assets/props/%s.glb" % who[0]).instantiate(); add_child(h); h.position = Vector3((i % cols) * 2.3 * near, -(i / cols) * 2.1 * near - 0.25, 0); h.rotation_degrees.y = float(who[1]) if who.size() > 1 else 0.0; h.scale = Vector3.ONE * 1.04
			for mi in h.find_children("*", "MeshInstance3D", true, false): mi.material_override = Player.human_mat()
			if OS.has_environment("SHUT"):
				for sk: Skeleton3D in h.find_children("*", "Skeleton3D", true, false): sk.set_bone_pose_scale(sk.find_bone("eyes"), Vector3.ONE * 0.001)
			continue
		if ":" in ids[i]:      # a beast at rest: id:pose@degrees, on a green floor line
			var w := ids[i].split("@"); var q := w[0].split(":"); var b := BeastModel.new(); add_child(b); b.setup(q[0]); b.position = Vector3((i % cols) * 2.3, -(i / cols) * 2.1, 0); b.rotation_degrees.y = float(w[1]) if w.size() > 1 else 132.0; b.scale = Vector3.ONE * 0.95 / b.size; b.pose = q[1]
			for k in 80: b.animate(0.05)
			var f := MeshInstance3D.new(); f.mesh = BoxMesh.new(); f.mesh.size = Vector3(2.2, 0.02, 2.2); f.position = b.position + Vector3(0, -0.01, 0); f.material_override = StandardMaterial3D.new(); f.material_override.albedo_color = Color("#7f9e4a"); add_child(f)
			continue
		var n: Node3D = load("res://assets/beasts/%s.glb" % ids[i]).instantiate(); add_child(n)
		n.position = Vector3((i % cols) * 2.3, -(i / cols) * 2.1, 0); n.rotation_degrees.y = 180 + float(OS.get_environment("YAW") if OS.has_environment("YAW") else "48"); n.scale = Vector3.ONE * 0.95
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/beast.gdshader"); BeastModel.dress_skin(m, DB.beasts[ids[i]].visual.body, float(DB.beasts[ids[i]].visual.size)); var o := ShaderMaterial.new(); o.shader = load("res://shaders/outline.gdshader"); o.set_shader_parameter("width", 0.35); m.next_pass = o
		for mi in n.find_children("*", "MeshInstance3D", true, false): mi.material_override = m
		var l := Label3D.new(); l.text = ids[i]; l.position = n.position + Vector3(0, -0.15, 1); l.pixel_size = 0.005; add_child(l)
	for i in 6: await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()

func bad_arg(arg: String) -> String:
	var at := arg.split("@")
	if at.size() > 2 or (at.size() == 2 and not at[1].is_valid_float()): return "write degrees as @number"
	if arg.begins_with("warden") or arg.begins_with("npc_"):
		return "" if ResourceLoader.exists("res://assets/props/%s.glb" % at[0]) else "no person of that name in assets/props"
	var q := at[0].split(":")
	if not DB.beasts.has(q[0]) or not ResourceLoader.exists("res://assets/beasts/%s.glb" % q[0]): return "unknown beast id"
	if q.size() == 1: return "" if at.size() == 1 else "degrees need a pose: id:pose@degrees"
	return "" if q.size() == 2 and q[1] in POSES else "unknown pose, use one of " + " ".join(POSES)
