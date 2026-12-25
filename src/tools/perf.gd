extends "res://src/tools/play.gd"
## Where time and memory go: starting the game, walking (stutter while the land is streamed in), and what is held.
## MODE=load | walk | shadow, ROUTE="x,z;x,z"; run by tools/perf.sh
func _ready() -> void:
	var mode := OS.get_environment("MODE"); Game.quality = int(OS.get_environment("QUALITY")) if OS.has_environment("QUALITY") else 1; seed(12345)
	var t0 := Time.get_ticks_msec(); var scene: PackedScene = load("res://scenes/main.tscn"); var t1 := Time.get_ticks_msec()
	M = scene.instantiate(); Game.new_profile("Aren", "ignis"); var t2 := Time.get_ticks_msec(); add_child(M); var t3 := Time.get_ticks_msec(); M.start(); var t4 := Time.get_ticks_msec()
	print("perf start: load scene %d ms, instantiate %d, enter tree %d, start %d" % [t1 - t0, t2 - t1, t3 - t2, t4 - t3]); await w(3)
	Game.P.clock = 0.40; Game.P.weather = "clear"
	print("perf memory: static %.0f MB, video %.0f MB, textures %.0f MB, buffers %.0f MB, objects %d, nodes %d, resources %d" % [OS.get_static_memory_usage() / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1e6, Performance.get_monitor(Performance.OBJECT_COUNT), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)])
	if mode == "walk":
		var W = Game.world; var pts: Array = Array(OS.get_environment("ROUTE").split(";")).map(func(s): return Vector2(float(s.split(",")[0]), float(s.split(",")[1])))
		var all: Array = []; var at: Vector2 = pts[0]; W._last = Vector3(9e9, 0, 0); W.update_focus(Vector3(at.x, 0, at.y)); var worst: Array = []; var late := 0
		for k in range(1, pts.size()):
			while at.distance_to(pts[k]) > 1.0:
				at = at.move_toward(pts[k], 0.3); var p := Vector3(at.x, 0, at.y); var a := Time.get_ticks_usec(); W.update_focus(p); if W.has_method("stream_step"): W.stream_step(1.0 / 30.0)
				var ms := (Time.get_ticks_usec() - a) / 1000.0; all.append(ms); worst.append([ms, "%d,%d" % [at.x, at.y]])
				if W.has_method("late") and W.late() > 0: late += 1
		all.sort(); worst.sort_custom(func(a, b): return a[0] > b[0]); var n := all.size(); var over := all.filter(func(x): return x > 4.0).size()
		print("perf walk: %d steps, mean %.3f ms, 99%% %.1f, worst %.1f; steps over 4 ms: %d; worst at %s" % [n, all.reduce(func(a, b): return a + b, 0.0) / n, all[int(n * 0.99)], all[-1], over, str(worst.slice(0, 6))])
		if W.has_method("late"): print("perf walk: steps with a tile in sight still in the making: %d" % late)
		print("perf memory after: static %.0f MB, video %.0f MB" % [OS.get_static_memory_usage() / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6])
	if mode == "shadow":
		get_viewport().scaling_3d_scale = 0.25; Game.render_scale = 0.25      # what is drawn does not hang on the sharpness, only how long the picture takes
		for q in OS.get_environment("ROUTE").split(";"):
			var v := q.split(","); tp(float(v[0]), float(v[1]), float(v[2])); M.player.cam_pitch = -0.12; await w(2); M.process_mode = Node.PROCESS_MODE_DISABLED; await grab()
			var R := RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME; var D := RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME
			var p0 := RenderingServer.get_rendering_info(R); var d0 := RenderingServer.get_rendering_info(D); var sun = Game.world.sun
			sun.shadow_enabled = false; await grab(); await grab(); var p1 := RenderingServer.get_rendering_info(R); var d1 := RenderingServer.get_rendering_info(D); sun.shadow_enabled = true
			var parts: Array = []
			for n in Game.world.get_children() + [M.player]:
				if not (n is Node3D) or not n.visible or n is DirectionalLight3D: continue
				var k: String = str(n.get_script().resource_path.get_file()) if n.get_script() else n.get_class() + ("" if str(n.name).begins_with("@") else " " + str(n.name))
				if n is MeshInstance3D and n.material_override is ShaderMaterial: k = n.material_override.shader.resource_path.get_file()
				elif n is MultiMeshInstance3D and n.material_override is ShaderMaterial: k = "mm " + n.material_override.shader.resource_path.get_file()
				var r: Array = parts.filter(func(x): return x[0] == k); if r.is_empty(): parts.append([k, [n], 0, 0])
				else: r[0][1].append(n)
			for r in parts:
				for n in r[1]: n.visible = false
				await grab(); r[2] = p0 - RenderingServer.get_rendering_info(R); r[3] = d0 - RenderingServer.get_rendering_info(D)
				for n in r[1]: n.visible = true
			parts.sort_custom(func(a, b): return a[2] > b[2])
			print("perf view %s: prims %d draws %d, without shadow %d / %d" % [q, p0, d0, p1, d1]); for r in parts.slice(0, 9): print("perf   %s x%d prims %d draws %d" % [r[0], r[1].size(), r[2], r[3]])
			M.process_mode = Node.PROCESS_MODE_INHERIT
	if mode == "pixels":      # what each shader costs per picture: processor time of the software renderer with it and without it
		for q in OS.get_environment("ROUTE").split(";"):
			var v := q.split(","); tp(float(v[0]), float(v[1]), float(v[2])); M.player.cam_pitch = -0.12; await w(2); M.process_mode = Node.PROCESS_MODE_DISABLED; await grab()
			var sets := {}
			for n in M.find_children("*", "GeometryInstance3D", true, false) + Game.world.find_children("*", "GeometryInstance3D", true, false):
				if not n.is_visible_in_tree(): continue
				var mt = n.material_override if n.material_override else (n.mesh.surface_get_material(0) if n is MeshInstance3D and n.mesh and n.mesh.get_surface_count() > 0 else null)
				var k: String = mt.shader.resource_path.get_file() if mt is ShaderMaterial and mt.shader else ("std" if mt else n.get_class())
				if not sets.has(k): sets[k] = {}
				sets[k][n] = true
			var base: float = await _cpu(3); var rows: Array = []
			for k in sets:
				for n in sets[k]: n.visible = false
				rows.append([base - await _cpu(2), k, sets[k].size()])
				for n in sets[k]: n.visible = true
			Game.world.sun.shadow_enabled = false; rows.append([base - await _cpu(2), "shadow pass", 1]); Game.world.sun.shadow_enabled = true
			M.hud.visible = false; rows.append([base - await _cpu(2), "hud", 1]); M.hud.visible = true
			rows.sort_custom(func(a, b): return a[0] > b[0]); print("perf pixels %s: whole picture %.0f ms" % [q, base]); for r in rows.slice(0, 11): print("perf   %-28s x%d %4.0f ms %3.0f%%" % [r[1], r[2], r[0], 100.0 * r[0] / base])
			M.process_mode = Node.PROCESS_MODE_INHERIT
	get_tree().quit()
func _ticks() -> float:
	var f := FileAccess.open("/proc/self/stat", FileAccess.READ).get_line(); var a := f.substr(f.rfind(")") + 2).split(" "); return (float(a[11]) + float(a[12])) * 10.0
func _cpu(n: int) -> float:
	await grab(); var a := _ticks()
	for i in n: await grab()
	return (_ticks() - a) / n
