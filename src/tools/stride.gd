extends Node3D
## The Warden on a plain floor with a mark every metre, filmed from the side while they follow a programme:
## stride.tscn -- out.png "<programme>" <every> [cols] [side|front|back|quarter] [who]
## r = run, w = walk, s = sprint, then the number of frames (60 a second); a second letter turns: rb = run back, rl, rr; g = let go.
class Walker extends Player:
	func _ready() -> void: model = make_human(get_meta("look", "warden"), self); afoot = true
	func _process(_dt: float) -> void: pass
	func go(want: Vector3, dt: float) -> void:
		_want = want; steer.prefer = motion.feet.landing(); vel = steer.go(vel, want, yaw, dt)
		if pivot > 0.0 or vel.length() > 0.12 or want != Vector3.ZERO: yaw = steer.face(yaw, steer.heading if vel.length() < 2.5 and want != Vector3.ZERO else Steering.angle(vel), dt)
		global_position += vel * dt; speed_now = vel.length(); model.rotation.y = yaw; pose(dt)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Game.new_profile("Aren", "ignis"); seed(3); RenderingServer.global_shader_parameter_set("foe_size", 0.0)
	var env := WorldEnvironment.new(); env.environment = Environment.new(); add_child(env); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color("#bcd6e4"); env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color("#a9c4e8"); env.environment.ambient_light_energy = 0.6
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, 60, 0); sun.light_color = Color("#fff2d8"); sun.light_energy = 0.6; add_child(sun)
	var tile := StandardMaterial3D.new(); tile.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; tile.albedo_color = Color("#8fa98a"); var line := tile.duplicate(); line.albedo_color = Color("#5f7a60")
	var floor_ := MeshInstance3D.new(); floor_.mesh = PlaneMesh.new(); floor_.mesh.size = Vector2(80, 80); floor_.material_override = tile; add_child(floor_)
	for i in range(-40, 41):
		for e in 2: var m := MeshInstance3D.new(); m.mesh = BoxMesh.new(); m.mesh.size = Vector3(80, 0.004, 0.03) if e == 0 else Vector3(0.03, 0.004, 80); m.position = Vector3(0, 0.0, i) if e == 0 else Vector3(i, 0.0, 0); m.material_override = line; add_child(m)
	var w := Walker.new(); w.set_meta("look", a[5] if a.size() > 5 else "warden"); add_child(w); w.motion.t = 1.0; w.motion._next = 99.0
	var cam := Camera3D.new(); cam.fov = 24; add_child(cam); cam.make_current(); var view: String = a[4] if a.size() > 4 else "side"; var off: Vector3 = {"side": Vector3(6.6, 1.1, 0), "front": Vector3(0.6, 1.3, -6.6), "back": Vector3(0.8, 1.6, 6.6), "quarter": Vector3(4.6, 1.5, -4.6)}[view]
	var every := int(a[2]); var cols := int(a[3]) if a.size() > 3 else 8; var pics: Array[Image] = []; var n := 0; var dt := 1.0 / 60.0
	for i in 40: w.go(Vector3.ZERO, dt)
	var slid := 0.0; var held := 0; var was := [Vector3.INF, Vector3.INF]; var log := ""; var sunk := 0.0; var jolt := 0.0; var hip := 0.0; var hip_v := 0.0; var top := 0.0
	for part in a[1].split(" ", false):
		var digits := part.lstrip("abcdefghijklmnopqrstuvwxyz"); var word := part.trim_suffix(digits); var sp: float = {"r": Steering.RUN, "w": Steering.WALK, "s": Steering.SPRINT, "g": 0.0, "c": 1.0}.get(word[0], 0.0); var way := {"b": Vector3(0, 0, 1), "l": Vector3(-1, 0, 0), "r": Vector3(1, 0, 0), "": Vector3(0, 0, -1)}
		for i in int(digits):
			w.go(way[word.substr(1)] * sp, dt); n += 1
			for f in 2:
				if w.motion.feet.down[f]:
					var ball: Vector3 = w.skel.global_transform * w.skel.get_bone_global_pose(w._b["toe%d" % f]).origin
					if was[f] != Vector3.INF: slid += Vector2(ball.x - was[f].x, ball.z - was[f].z).length(); held += 1
					was[f] = ball
				else: was[f] = Vector3.INF
			var hy: float = w.skel.get_bone_global_pose(w._b.root).origin.y; var hv := (hy - hip) / dt; if n > 3: jolt = maxf(jolt, absf(hv - hip_v)); sunk = maxf(sunk, w.motion._sink)
			hip = hy; hip_v = hv; top = maxf(top, w.speed_now)
			if n % 6 == 0: log += "%s v%.1f y%.0f sink%.0f %s%s| " % [part, w.speed_now, rad_to_deg(w.yaw), w.motion._sink * 100.0, "L" if w.motion.feet.down[0] else "-", "R" if w.motion.feet.down[1] else "-"]
			if every > 0 and n % every == 0:
				var at := w.global_position; cam.position = at + off; cam.look_at(at + Vector3(0, 0.88, 0)); await get_tree().process_frame; await get_tree().process_frame; pics.append(get_viewport().get_texture().get_image())
	print("stride: feet slid %.2f cm a held frame (%.2f m), hips gave way %.0f cm, sharpest jolt of the hips %.2f m/s" % [100.0 * slid / maxi(1, held), slid, sunk * 100.0, jolt]); print("stride: ", log)
	if a[0].ends_with(".avi"):
		for i in pics.size(): pics[i].save_jpg("%s_%04d.jpg" % [a[0].get_basename(), i], 0.92)
	elif pics.size() > 0:
		var s := pics[0].get_size(); var c := Vector2i(int(s.y * 0.86), s.y); var out := Image.create(c.x * cols, c.y * ceili(float(pics.size()) / cols), false, pics[0].get_format())
		for i in pics.size(): out.blit_rect(pics[i], Rect2i((s.x - c.x) / 2, 0, c.x, c.y), Vector2i((i % cols) * c.x, (i / cols) * c.y))
		out.save_png(a[0])
	get_tree().quit()
