extends "res://src/tools/play.gd"
## What a frame costs at the three places that matter on a phone: draws and triangles (the world alone,
## then with beasts) and the time each script takes. QUALITY=0|1 in the environment; scenes/phone_cost.tscn.
func _ready() -> void:
	Game.quality = int(OS.get_environment("QUALITY")) if OS.has_environment("QUALITY") else 1; seed(12345)
	M = load("res://scenes/main.tscn").instantiate(); Game.new_profile("Aren", "ignis"); add_child(M); M.start(); await w(3)
	Game.P.clock = 0.40; Game.P.weather = "clear"; var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
	var eco = Game.world.eco; eco.set_process(false); eco.rng.seed = 12345
	for place in (OS.get_environment("PLACES").split(",") if OS.has_environment("PLACES") else PackedStringArray(["village", "poster", "fight"])):
		for b in eco.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: eco.beasts.erase(b); b.queue_free()
		match place:
			"village": tp(3.0, 392.0, 0.0)
			"poster": tp(95.0, 262.0, -0.7)
			"fight": tp(95.0, 260.0, -0.7)
			"amber": tp(121.0, 1122.0, PI)
			"quay": tp(100.0, 1200.0, 2.6)
			"lantern": tp(628.0, 520.0, 0.0)
			"reed": tp(-520.0, 335.0, 1.2)
			"wood": tp(600.0, 420.0, 0.0)
			"border": tp(-144.0, -128.0, 0.0)
		M.player.cam_pitch = -0.12; M.summon(); await w(4)
		if place == "fight":
			var f := foe("flora_grazor", 14, 9.0, 1.0); f.yaw = M.player.cam_yaw + PI * 0.8; await w(3); M.player.set_lock(f); M.order_toggle(); await w(75)
		else: await w(40)
		M.hud.visible = true
		var line := "budget q%d %s:" % [Game.quality, place]
		var seen: Array = eco.beasts.filter(func(b): return is_instance_valid(b)); if M.player.companion and not M.player.companion in seen: seen.append(M.player.companion)
		M.process_mode = Node.PROCESS_MODE_DISABLED
		for step in ["world", "+beasts", "+hud"]:
			for b in seen: if is_instance_valid(b): b.visible = step != "world"
			M.hud.visible = step == "+hud"; await grab(); await grab()
			line += " | %s(%d) draws %d prims %d" % [step, seen.size(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]
		print(line)
		if OS.has_environment("HUDPARTS"):
			M.process_mode = Node.PROCESS_MODE_DISABLED; await grab(); var h0 := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME); var hp: Array = []
			for n in M.hud.get_children() + M.hud._world.get_children():
				if not (n is CanvasItem) or not n.visible: continue
				n.visible = false; await grab(); var d: int = h0 - RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME); n.visible = true
				if d > 0: hp.append([d, "%s %s x%.0f" % [n.get_script().resource_path.get_file() if n.get_script() else n.get_class(), n.name, n.get_child_count()]])
			hp.sort_custom(func(a, b): return a[0] > b[0])
			for r in hp.slice(0, 14): print("budget q%d %s hud %d draws %s" % [Game.quality, place, r[0], r[1]])
			M.process_mode = Node.PROCESS_MODE_INHERIT
		# the time of every script that runs each frame, grouped by file
		var groups := {}
		for n in M.find_children("*", "Node", true, false) + [M] + FX.one.get_parent().get_children():
			if n.get_script() == null or not n.has_method("_process"): continue
			var key: String = n.get_script().resource_path.get_file(); if not groups.has(key): groups[key] = []
			if not n in groups[key]: groups[key].append(n)
		var rows: Array = []; var total := 0.0
		for key in groups:
			var t0 := Time.get_ticks_usec()
			for k in 90:
				for n in groups[key]: if is_instance_valid(n): n._process(1.0 / 30.0)
			var ms := (Time.get_ticks_usec() - t0) / 90000.0; rows.append([ms, key, groups[key].size()]); total += ms
		rows.sort_custom(func(a, b): return a[0] > b[0])
		var top := ""
		for r in rows.slice(0, 8): top += " %s(x%d) %.2f" % [r[1], r[2], r[0]]
		print("budget q%d %s scripts %.2f ms:%s" % [Game.quality, place, total, top])
		M.process_mode = Node.PROCESS_MODE_INHERIT
		for k in 8: await grab()
		print("budget q%d %s renderer cpu %.1f ms (software)" % [Game.quality, place, RenderingServer.viewport_get_measured_render_time_cpu(vp)])
		if place != "fight" and OS.has_environment("PARTS"):
			M.process_mode = Node.PROCESS_MODE_DISABLED; var kinds := {}
			for n in M.find_children("*", "GeometryInstance3D", true, false):
				if not n.is_visible_in_tree(): continue
				var mesh: Mesh = n.multimesh.mesh if n is MultiMeshInstance3D else (n.mesh if n is MeshInstance3D else null)
				var k: String = "beast or person" if n is MeshInstance3D and n.skeleton != NodePath("") else (str(n.material_override.shader.resource_path.get_file()) if n.material_override is ShaderMaterial else (mesh.get_class() if mesh else n.get_class()))
				if not kinds.has(k): kinds[k] = []
				kinds[k].append(n)
			await grab(); var p0 := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME); var d0 := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
			var parts: Array = []
			for k in kinds:
				for n in kinds[k]: n.visible = false
				await grab(); parts.append([p0 - RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), d0 - RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), k])
				for n in kinds[k]: n.visible = true
			parts.sort_custom(func(a, b): return a[0] > b[0])
			for r in parts.slice(0, 7): print("budget q%d %s part %s prims %d draws %d" % [Game.quality, place, r[2], r[0], r[1]])
			M.process_mode = Node.PROCESS_MODE_INHERIT
	get_tree().quit()
