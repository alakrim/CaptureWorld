extends SceneTree
func _initialize() -> void:
	await process_frame
	var S := OS.get_environment("TRIAL") + "/"; var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file(S + "folk.glb", st); var n := d.generate_scene(st); root.add_child(n)
	var sh := Shader.new(); sh.code = "shader_type spatial; render_mode unshaded, cull_disabled; varying vec3 wn; void vertex(){ wn = normalize((MODEL_MATRIX * vec4(NORMAL,0.)).xyz);} void fragment(){ vec3 c = COLOR.rgb; float l = dot(normalize(wn), normalize(vec3(-0.45,0.62,0.65))); float k = smoothstep(0.02,0.16,l); vec3 shade = c * vec3(0.62,0.55,0.66); float rim = pow(1.0 - clamp(dot(NORMAL, VIEW),0.,1.), 3.0) * 0.18 * k; ALBEDO = mix(shade, c * 1.04, k) + c * rim; }"
	var ol := Shader.new(); ol.code = "shader_type spatial; render_mode unshaded, cull_front; void vertex(){ VERTEX += NORMAL * 0.0032; } void fragment(){ ALBEDO = COLOR.rgb * 0.22; }"
	var m := ShaderMaterial.new(); m.shader = sh; var o := ShaderMaterial.new(); o.shader = ol; m.next_pass = o
	for q in n.find_children("*", "MeshInstance3D", true, false): q.material_override = m
	var env := WorldEnvironment.new(); env.environment = Environment.new(); root.add_child(env); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color("#a9cfe0")
	var cam := Camera3D.new(); cam.fov = 14; root.add_child(cam); cam.make_current(); var heads := float(OS.get_cmdline_user_args()[0]) if OS.get_cmdline_user_args().size() > 0 else 1.55
	var W := root.get_window()
	cam.position = Vector3(4.72, 1.0, 26); cam.fov = 6.2; cam.look_at(Vector3(4.72, 0.95, 0)); for i in 5: await process_frame
	root.get_viewport().get_texture().get_image().save_png(S + "folk_full.png")
	cam.fov = 7.2; var pics: Array = []
	for i in 8:
		var y: float = [1.62, 1.40, 1.67, 1.62, 1.38, 1.44, 1.36, 1.66][i]; cam.position = Vector3(i * 1.35 + 1.35, y + 0.10, 4.2); cam.look_at(Vector3(i * 1.35, y, 0)); for k in 3: await process_frame
		root.get_viewport().get_texture().get_image().save_png(S + "face_%d.png" % i)
	quit()
