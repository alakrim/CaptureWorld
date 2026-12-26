extends Node
## Plays scripted moments of the real game and saves screenshots: scenes/play.tscn -- out.png scenario [arg]
var M: Main
# Time passes without drawing: only the frames that are photographed cost anything.
func w(n: int) -> void:
	RenderingServer.render_loop_enabled = false
	for i in n: _beat = Time.get_ticks_msec(); await get_tree().process_frame
# a scenario that broke half-way should not keep the machine busy until the timeout
var _beat := 0
func _process(_dt: float) -> void: if _beat > 0 and Time.get_ticks_msec() - _beat > 25000: print("ERROR: stalled"); get_tree().quit(1)
func grab() -> Image:
	RenderingServer.render_loop_enabled = true; _beat = Time.get_ticks_msec(); for i in 2: await get_tree().process_frame
	if M and M.menu and M.menu.visible: for i in 24: if M.menu.modulate.a < 1.0 or not get_tree().root.disable_3d: await get_tree().process_frame      # the journal takes its picture of the land, then fades in
	await RenderingServer.frame_post_draw; return get_viewport().get_texture().get_image()
func tp(x: float, z: float, yaw := 0.0) -> void: M.player.global_position = Vector3(x, Game.world.height_at(x, z), z); M.player.cam_yaw = yaw; M.player.yaw = yaw; M.player.cam.global_position = M.player.global_position; Game.world.update_focus(M.player.global_position); M.summon()
func foe(id: String, lv: int, d: float, side := 0.0) -> Beast: var f := Vector3(-sin(M.player.cam_yaw), 0, -cos(M.player.cam_yaw)); return Game.world.eco.spawn(id, lv, M.player.global_position + f * d + f.cross(Vector3.UP) * side)
# waits for the ring to reach the mark and taps, to show the feedback
func tap_ring() -> void:
	while M.hud.bonding and not (M.hud.bonding.phase == "pulse" and M.hud.bonding.ring <= Bonding.MARK + 0.03): await w(1)
	if M.hud.bonding: M.hud.bonding.tap()
	await w(4)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Game.quality = int(OS.get_environment("QUALITY")) if OS.has_environment("QUALITY") else 1; M = load("res://scenes/main.tscn").instantiate(); Game.new_profile("Aren", "ignis"); var arg: String = a[2].replace("\\", "") if a.size() > 2 else ""; Game.sky_test = OS.get_environment("SKY")
	if a[1] == "title":
		# title [home|warden|starter|join|options] [seconds into the flight] [starter]
		if OS.has_environment("UI"): Game.P.settings["ui"] = float(OS.get_environment("UI"))
		if arg == "continue": Game.P.party.append(Rules.new_beast("sowkin", 6)); Game.P.party.append(Rules.new_beast("ewerlin", 7)); Game.save()
		add_child(M); await w(14); var T: Title = M.title; T.go(arg if arg not in ["", "continue", "flight"] else "home", false); if a.size() > 4: T.pick = a[4]; T._ui_show()
		if arg == "flight":
			# title flight : the whole loop, a frame every two seconds, with the clearance under the lens
			var pics: Array = []; var low := 99.0; T._ui.visible = false; T._shade.visible = false; T.flight.active = false; T._fade = 0.0; T._veil.queue_redraw()
			for k in 19: var sec := k * 2.0; T.flight.place(sec); var e: Vector3 = T.flight.eye(sec); low = minf(low, e.y - T.flight.top_at(Vector2(e.x, e.z))); await w(6); pics.append(await grab())
			var fw: int = pics[0].get_width() / 4; var fh: int = pics[0].get_height() / 4; var sheet := Image.create(fw * 4, fh * 5, false, Image.FORMAT_RGB8)
			for k in pics.size(): pics[k].resize(fw, fh); pics[k].convert(Image.FORMAT_RGB8); sheet.blit_rect(pics[k], Rect2i(0, 0, fw, fh), Vector2i((k % 4) * fw, (k / 4) * fh))
			sheet.save_jpg(a[0], 0.9); print("beasts [0] least clearance ", low); get_tree().quit(); return
		if arg == "all":
			# title all : every page of the title, a picture each into the folder a[0]
			T.flight.t = 4.0
			for page in ["home", "warden", "starter", "join", "options"]: T.go(page, false); await w(24); (await grab()).save_png(a[0] + "/title_" + page + ".png")
			get_tree().quit(); return
		T.flight.t = float(a[3]) if a.size() > 3 else 4.0; await w(24); shot(a[0]); return
	if a[1] == "bench":
		# bench : the page with a benchmark's results, filled with numbers made up for the picture
		add_child(M); await w(6); var runs := []; var k := 0
		for q in Bench.SCENES: var f: float = [60, 60, 58, 60, 55, 41, 38, 52, 36, 29, 27, 33, 26][k] * 1.0; runs.append({"id": q.id, "fps": f, "low": f * 0.7, "worst": 1000.0 / f * 2.3, "hitch": 0, "script": 3.1 + k * 0.4, "draw": 5.0 + k * 0.6, "wait": 4.0 + k * 0.3, "gpu": 0.0, "tris": 180000.0 + k * 21000.0, "draws": 300 + k * 22, "mem": 210.0, "video": 140.0}); k += 1
		for q in Bench.LEFT_OUT: runs.append(runs[5].merged({"id": "wood_" + (q[0] if q[0] != "" else "all"), "fps": 41.0 + k}, true)); k += 1
		Bench.page(get_tree(), {"when": "2026-01-01 12:00", "whole": true, "runs": runs, "quality": 1, "scale": 0.8, "device": "A phone, 8 cores", "chip": "Its picture chip", "screen": "2340×1080", "hz": 60.0, "build": "0.1.0"}); await w(3); shot(a[0]); return
	if OS.has_environment("LEFTY"): Game.P.settings["lefty"] = true
	if OS.has_environment("UI"): Game.P.settings["ui"] = float(OS.get_environment("UI"))
	M.set_script(load("res://src/main.gd")); add_child(M); M.start(a[1] == "arrival"); await w(2); Game.P.clock = 0.40
	match a[1]:
		"arrival":
			# arrival <seconds> : a moment of the first sight of the village
			Game.P.clock = 0.40; var A: Arrival = M.ui.get_children().filter(func(c): return c is Arrival)[0]; await w(30); A.t = float(arg); await w(3)
		"village":
			M.player.cam_yaw = PI * 0.0; await w(20)
			# village banner | toast: the big moments and the notes, caught mid-way
			if arg == "banner": M.hud._banner.queue.clear(); M.hud._banner.cur = {}; Game.gain_xp(150); await w(35)
			elif arg == "use":
				# the context action, a full team of moves, low health and a hurt, ailing target
				tp(2.6, 364.0, 0.0); Game.P.party[0] = Rules.new_beast("ignis", 40); Game.P.party[0].bond = 70.0; M.summon(); Game.P.hp = 24.0; var g := foe("flora_grazor", 4, 6.0, 4.0); g.set_process(false); g.data.hp *= 0.4; g.add_status("burn", 30.0); g.add_status("sleep", 30.0); Game.P.fam["flora_grazor"] = 3; M.player.set_lock(g); await w(30)
			elif arg == "toast": Game.give("wood", 4); Game.give("sweet_berry", 2); Game.quest_start("m01"); await w(20)
		"sound":
			# sound <seconds> : no picture; walks, picks a fight and writes what the speakers would play to a[0] (needs real time: run without --fixed-fps)
			var rec := AudioEffectRecord.new(); AudioServer.add_bus_effect(0, rec); rec.set_recording_active(true); var t0 := Time.get_ticks_msec(); var log_t := 0; var end := float(arg) * 1000.0; var fought := false; tp(95, 260, -0.7)
			while Time.get_ticks_msec() - t0 < end:
				await w(1); var el := Time.get_ticks_msec() - t0
				if el < 8000: M.player.stick_test = Vector2(0, -1)
				else: M.player.stick_test = Vector2.ZERO
				if el > 9000 and not fought: fought = true; var q := foe("flora_grazor", 14, 7.0, 1.0); M.player.set_lock(q); M.order_toggle()
				if el - log_t > 2000: log_t = el; print("beasts [%d] music=%s air=%s heat=%.1f voices=%d" % [el / 1000, Sfx._track, Sfx._air, Sfx._heat, Sfx._pool.filter(func(p): return p.playing).size()])
			rec.set_recording_active(false); rec.get_recording().save_to_wav(a[0]); get_tree().quit(); return
		"wild", "photo": Game.world.eco.set_process(false); for b in Game.world.eco.beasts: if b.kind == Beast.WILD: b.queue_free()
		"menu", "pages": for id in DB.order.slice(0, 60): Game.see(id)
	if OS.has_environment("PARTY"):      # PARTY=sowkin,ewerlin : more beasts at the Warden's side; SWAP=1 calls the second out once the fight is on
		for id in OS.get_environment("PARTY").split(","): Game.P.party.append(Rules.new_beast(id, 6))
	match a[1]:
		"wild", "fight", "bond":
			tp(95, 260, -0.7); var f := foe("flora_grazor", 14, 9.0, 1.0); f.yaw = M.player.cam_yaw + PI * 0.8; await w(3); M.player.set_lock(f)
			if a[1] == "fight":
				M.order_toggle(); await w(75)
				if OS.has_environment("SWAP"): M.hud.act("p0"); await w(40); print("swapped to %s, its foe %s" % [Game.active_beast().id, is_instance_valid(M.player.companion.order_target)])
			elif a[1] == "bond": f.data.hp *= 0.2; f.add_status("sleep", 30.0); M.throw_stone("stone_rough"); await w(50); if arg == "tap": await tap_ring()
			if a[1] == "bond" and arg in ["win", "lose"]: M.hud.visible = false; var bd: Bonding = M.find_children("*", "Bonding", true, false)[0] if not M.find_children("*", "Bonding", true, false).is_empty() else Game.world.find_children("*", "Bonding", true, false)[0]; bd.phase = "end"; bd.settle(arg == "win", bd.beast.data); await w(int(a[3]) if a.size() > 3 else 16)
			else: f.set_process(false); f.model.pose = "alert"; for k in 14: f.model.animate(0.05); await w(1)
		"duel":
			# duel <foe> <x,z,yaw> [frames] : a fight with any foe at any place, after so many frames
			var dp := Array(a[3].split(",")).map(func(x): return float(x)); tp(dp[0], dp[1], dp[2]); Game.P.party[0] = Rules.new_beast("ignis", 14); for id in DB.order: Game.P.seen[id] = true
			M.summon(); await w(20); var df := foe(arg, 14, 8.0, 1.0); df.yaw = M.player.cam_yaw + PI * 0.8; await w(3); M.player.set_lock(df); M.order_toggle(); await w(int(a[4]) if a.size() > 4 else 90)
		"dig":
			# dig : those that lie buried, then what they do when somebody comes, then a digger that goes under when chased; eight pictures in a strip
			M.hud.visible = false; var c0: Array = Game.world.meta.sites.shrine_cinderlands if Game.world.meta.sites.has("shrine_cinderlands") else [60, 0, 300]; if arg != "": var dv2 := Array(arg.split(",")).map(func(x): return float(x)); tp(dv2[0], dv2[1], dv2[2])
			else: tp(c0[0] + 30.0, c0[2] + 30.0, 0.6)
			await w(10); print("all at ", M.player.global_position); var ids := ["ashmaw", "lurrik", "quagclaw", "warrenok"]; var mine: Array[Beast] = []
			for i in 4: var q := foe(ids[i], 12, 8.5 + i % 2 * 1.5, -4.5 + i * 3.0); q.yaw = 2.6; mine.append(q)
			var strip: Array[Image] = []; var ps: Dictionary = Game.world.eco.persons.duplicate(); Game.world.eco.persons.clear(); Game.world.eco.set_process(false)
			for q in mine: q.state = "idle"; q._st = 99.0
			await w(75); strip.append(await grab()); Game.world.eco.persons.merge(ps); M.player.stick_test = Vector2(0, -1)
			for i in 3: await w(14); strip.append(await grab()); print("all ", mine.map(func(q): return "%s %s sunk %.1f %.1fm y%.2f" % [q.data.id, q.state, q.sunk, q.global_position.distance_to(M.player.global_position), q.model.position.y] if is_instance_valid(q) else "gone"))
			M.player.stick_test = Vector2.ZERO; for q in mine: if is_instance_valid(q): q.queue_free()
			var nb := foe("nubbin", 12, 6.0); await w(2); nb.data.hp = nb.max_hp() * 0.7; nb.state = "flee"; nb.target = M.player; nb._st = 9.0
			for i in 4: await w(16); strip.append(await grab())
			var bw := strip[0].get_width(); var bh := strip[0].get_height(); var film2 := Image.create(bw * 4, bh * 2, false, Image.FORMAT_RGB8)
			for i in strip.size(): strip[i].convert(Image.FORMAT_RGB8); film2.blit_rect(strip[i], Rect2i(0, 0, bw, bh), Vector2i((i % 4) * bw, (i / 4) * bh))
			film2.save_jpg(a[0], 0.9); print("all under %.1f dive_t %.1f" % [nb.under, nb.dive_t]); get_tree().quit(); return
		"chase":
			# chase <foe> <x,z,yaw> [seconds] : a foe that runs, the Warden and the companion after it; prints who is where every second
			var cp := Array(a[3].split(",")).map(func(x): return float(x)); tp(cp[0], cp[1], cp[2]); Game.P.party[0] = Rules.new_beast("ignis", 14); for id in DB.order: Game.P.seen[id] = true
			M.summon(); await w(20); var cf := foe(arg, 14, 7.0, 1.0); await w(3); M.player.set_lock(cf); M.order_toggle(); cf.data.hp = cf.max_hp() * 0.34; cf._provoked(M.player.companion); var film: Array[Image] = []
			for sec in int(a[4]) if a.size() > 4 else 14:
				if not is_instance_valid(cf) or cf.dead or not is_instance_valid(M.player.companion): print("all gone at %d: foe %s, companion %s, its health %d" % [sec, is_instance_valid(cf) and not cf.dead, is_instance_valid(M.player.companion), int(Game.P.party[0].hp)]); break
				var cd := cf.global_position.distance_to(M.player.global_position); print("all %02d %s breath %.2f winded %.1f | warden %.1f companion %.1f | hp %d, ours %d" % [sec, cf.state, cf.breath, maxf(0.0, cf.winded), cd, cf.global_position.distance_to(M.player.companion.global_position), int(cf.data.hp), int(M.player.companion.data.hp)])
				if sec % 2 == 0: film.append(await grab())
				for i in 30:
					var to := cf.global_position - M.player.global_position if is_instance_valid(cf) else Vector3.ZERO; M.player.sprint = to.length() > 7.0; M.player.drive = Vector2(0, -1) if to.length() > 6.0 else Vector2.ZERO; Game.P.stamina = 100.0; await w(1)
			M.player.drive = Vector2.ZERO; var fw := film[0].get_width(); var fh := film[0].get_height(); var all := Image.create(fw * 4, fh * ceili(film.size() / 4.0), false, Image.FORMAT_RGB8)
			for i in film.size(): film[i].convert(Image.FORMAT_RGB8); all.blit_rect(film[i], Rect2i(0, 0, fw, fh), Vector2i((i % 4) * fw, (i / 4) * fh))
			all.save_jpg(a[0].replace(".jpg", "_film.jpg"), 0.9)
		"menu", "pages":
			for i in ["sowkin", "ewerlin", "orrowen"]: var b := Rules.new_beast(i, 22); Game.P.party.append(b)
			Game.P.party[0].level = 17; Game.P.party[0].bond = 60.0; for i in ["wood", "stone", "fiber", "sweet_berry", "ember_heart"]: if DB.items.has(i): Game.P.inv[i] = 40
			for q in DB.quests.slice(0, 2): Game.quest_start(q.id)
			for i in ["stone_rough", "stone_carved", "salve", "wake_draught", "raw_meat", "ember_pepper", "honey_comb", "ingot", "cloth", "ember_tuft", "soft_fur", "cinder_core", "pick", "warm_cloak", "berry_mash", "resin", "beast_bone"]: Game.P.inv[i] = 3 + i.length() % 7
			Game.P.box.append(Rules.new_beast("daisel", 9)); Game.P.done.append(DB.quests[5].id); Game.P.fam["flora_grazor"] = 3; Game.P.caught["sowkin"] = 1
			if a[1] == "pages":
				# pages : every journal page and the talk panel, a picture each into the folder a[0]
				await w(150)
				var one := func(n: String): await w(6); (await grab()).save_png(a[0] + "/" + n + ".png")
				for t in GameMenu.TABS + ["Trade"]: M.menu._sel = ""; M.menu._item = ""; M.menu.open(t); await one.call(t.to_lower())
				M.menu.open("Beasts"); for i in [1, 2, 3]: M.menu._part = i; M.menu.show_tab("Beasts"); await one.call("beasts_" + MenuBeasts.PARTS[i].to_lower())
				M.menu._sel = "sowkin"; M.menu.show_tab("Bestiary"); await one.call("entry"); M.menu.toggle()
				tp(2.6, 364.0, 0.0); await w(8); M.interact(); await w(80); await one.call("talk")
				get_tree().quit(); return
			if arg == "Map" and a.size() > 3:
				# menu Map <near|whole> : a few weeks in: two more lands, places found, a camp, a mark of your own
				for b in ["whisperwood", "sunscar_dunes"]: Game.P.biomes[b] = true
				var found := []; for l in Landmarks.list().slice(0, 3): found.append(l.id)
				Game.P["found"] = found; Game.P.built.append({"id": "tent", "x": 120.0, "z": 300.0, "r": 0.0}); Game.P["way"] = [-160.0, 180.0]; Game.P["way_name"] = "Your mark"; MenuMap.whole = a[3] == "whole"
			M.menu.open(arg); if a.size() > 3 and a[3] != "-": M.menu._sel = Game.P.party[0].uid if arg == "Beasts" else a[3]; M.menu._item = a[3]
			if a.size() > 4: M.menu._part = int(a[4])
			M.menu.show_tab(arg)
			await w(4)
			if OS.has_environment("SHUT"): await grab(); M.menu.toggle(); await w(4)      # opened and shut again: the land has to be back
		"photo":
			# photo <beast pose> <warden pose> <frame> [hour] [bare] : picture mode in the meadow
			tp(95, 260, -0.7); for i in ["jump", "look", "move", "run"]: Game.P.hints[i] = true
			await w(60); M.photo.open(); await w(4)
			if a[2] != M.photo.beast_pose: M.photo.set_beast(a[2])
			M.photo.set_warden(a[3]); for i in int(a[4]): M.photo.next_frame()
			if a.size() > 5 and a[5] != "-": M.photo.set_hour(float(a[5]))
			await w(50)
			if a.size() > 6 and a[6] == "take": RenderingServer.render_loop_enabled = true; _beat = Time.get_ticks_msec(); await M.photo.take(); print("tris kept: ", M.photo.saved); var kept := Image.load_from_file(M.photo.saved.substr(7)); kept.save_jpg(a[0].replace(".jpg", "_kept.jpg"), 0.9)
			elif a.size() > 6: M.photo._panel.visible = false
			await w(2)
		"at":
			var s: Array = Game.world.meta.centers[arg]; Game.P.inv.merge({"warm_cloak": 1, "cool_wrap": 1, "fen_mask": 1}); if a.size() > 5: Game.P.clock = float(a[5])
			tp(s[0] + float(a[4] if a.size() > 4 else 40), s[1] + 40, float(a[3]) if a.size() > 3 else 0.6)
			for i in 9: Game.world.eco.try_spawn(M.player.global_position, true)
			await w(16)
		"cast":
			# cast [companion] [ride] : what the Warden and the companion cost in triangles: body, outline and shadow apart
			tp(95, 260, -0.7); await w(10); if arg != "": Game.P.party[0] = Rules.new_beast(arg, 40); Game.P.party[0].bond = 80.0; Game.P.inv["saddle"] = 1
			M.summon(); await w(40); if a.size() > 3: M.player.toggle_ride(); await w(16)
			var eco2 = Game.world.eco; eco2.set_process(false); for b in eco2.beasts: if is_instance_valid(b) and b != M.player.companion: b.visible = false
			var tris := func() -> int: await grab(); await grab(); return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
			M.process_mode = Node.PROCESS_MODE_DISABLED; print("budget whole picture ", await tris.call())
			if OS.has_environment("SIDE"):      # the Warden from here with the finest mesh and with the next one, beside each other
				M.hud.visible = false; var wb: MeshInstance3D = M.player.skel.get_node("Body"); var two: Array[Image] = []
				for k in [50.0, 0.35]: wb.lod_bias = k; await grab(); var im := await grab(); im.convert(Image.FORMAT_RGB8); two.append(im)
				var both := Image.create(two[0].get_width() * 2, two[0].get_height(), false, Image.FORMAT_RGB8); for k in 2: both.blit_rect(two[k], Rect2i(Vector2i.ZERO, two[k].get_size()), Vector2i(k * two[k].get_width(), 0))
				both.save_png(a[0]); get_tree().quit(); return
			for q: MeshInstance3D in [M.player.skel.get_node("Body")] + M.player.companion.model.find_children("*", "MeshInstance3D", true, false):
				var mt: Material = q.material_override if q.material_override else q.get_active_material(0); var nx: Material = mt.next_pass if mt else null
				var m0: int = await tris.call(); if mt: mt.next_pass = null
				var m1: int = await tris.call(); var cs := q.cast_shadow; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				var m2: int = await tris.call(); q.visible = false; var m3: int = await tris.call(); q.visible = true; q.cast_shadow = cs; if mt: mt.next_pass = nx
				print("budget %-24s outline %6d shadow %6d body %6d of %6d, lod_bias %.2f, %.1f m" % [str(q.get_path()).right(24), (m0 - m1) / 2, m1 - m2, m2 - m3, q.mesh.surface_get_array_index_len(0) / 3, q.lod_bias, q.global_position.distance_to(M.player.cam.global_position)])      # the engine counts an outline twice, once for a shadow it does not cast
		"budget":
			# budget [x,z,yaw ...] : triangles and draws at fixed places, the world alone and then with beasts; same seed every time
			var places: Array = a.slice(2) if a.size() > 2 else ["-10.3,452.4,0", "1000,140,0.8", "40,1090,-2.96", "480,-270,2.94"]
			var eco = Game.world.eco; M.hud.visible = false; Game.P.inv.merge({"warm_cloak": 1, "cool_wrap": 1, "fen_mask": 1}); Game.P.weather = "clear"
			for p in places:
				var v: Array = Array(str(p).replace("\\", "").split(",")).map(func(x): return float(x))
				eco.set_process(false); for b in eco.beasts: if is_instance_valid(b): b.queue_free()
				eco.beasts.clear(); seed(12345); eco.rng.seed = 12345; tp(v[0], v[1], v[2]); M.player.cam_pitch = -0.12; M.player.cam_dist = 3.6
				for i in 7: eco.try_spawn(M.player.global_position, true)
				await w(int(OS.get_environment("WAIT")) if OS.has_environment("WAIT") else 14); var seen: Array = eco.beasts.filter(func(b): return is_instance_valid(b)); if M.player.companion: seen.append(M.player.companion)
				var line := "budget %s: " % p
				for alone in [true, false]:
					for b in seen: if is_instance_valid(b): b.visible = not alone
					await grab(); line += "%s prims %d draws %d" % ["world only" if alone else " | with beasts(%d)" % seen.size(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)]
				print(line)
				if OS.has_environment("HERD"):     # what each beast costs, and how far off it stands
					for b in seen: b.visible = false
					await grab(); var none := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME); var cam := get_viewport().get_camera_3d().global_position
					for b in seen:
						b.visible = true; await grab(); print("budget   %-12s %5.1f m  size %.1f  %d" % [b.data.id, b.global_position.distance_to(cam), b.model.size, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) - none]); b.visible = false
					for b in seen: b.visible = true
				if OS.has_environment("KINDS"):     # people, town and land, each hidden once
					var prims := func() -> int: return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
					for b in seen: b.visible = false
					await grab(); var all_of: int = prims.call(); var folk: Array = get_tree().root.find_children("Bones", "Skeleton3D", true, false); var kinds := {"people(%d)" % folk.size(): folk}
					for mi in M.towns.get_children() + Game.world.find_children("*", "GeometryInstance3D", true, false):
						if mi is GeometryInstance3D and mi.is_visible_in_tree():
							var from: String = "chunk" if mi.get_parent() != Game.world and mi.get_parent() != M.towns else "world"
							var mesh: Mesh = mi.multimesh.mesh if mi is MultiMeshInstance3D else (mi.mesh if mi is MeshInstance3D else null)
							var nm: String = (mesh.resource_path.get_file().get_slice(".", 0) if mesh.resource_path != "" else mesh.resource_name) if mesh else ""
							if nm in Towns.BIG or nm in ["hall", "stall", "stall_b"]: from = "houses"
							elif mi.material_override is ShaderMaterial: from = str(mi.material_override.shader.resource_path.get_file().get_slice(".", 0))
							if not kinds.has(from): kinds[from] = []
							kinds[from].append(mi)
					for g in kinds:
						for n in kinds[g]: n.visible = false
						await grab(); print("budget   %-14s %d nodes  %d" % [g, kinds[g].size(), all_of - prims.call()])
						for n in kinds[g]: n.visible = true
				if OS.has_environment("PARTS"):
					var groups := {}
					for mi in Game.world.find_children("*", "GeometryInstance3D", true, false):
						if not mi.is_visible_in_tree(): continue
						var mesh: Mesh = mi.multimesh.mesh if mi is MultiMeshInstance3D else (mi.mesh if mi is MeshInstance3D else null)
						if mesh == null: continue
						var key: String = (mesh.resource_name if mesh.resource_name != "" else mesh.get_class()) + " " + (str(mi.material_override.shader.resource_path.get_file()) if mi.material_override is ShaderMaterial else "")
						if not groups.has(key): groups[key] = []
						groups[key].append(mi)
					var tri := {}; await grab(); var all := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
					for key in groups:
						for mi in groups[key]: mi.visible = false
						await grab(); tri[key] = all - RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
						for mi in groups[key]: mi.visible = true
					var ks: Array = tri.keys(); ks.sort_custom(func(x, y): return tri[x] > tri[y])
					for k in ks.slice(0, 16): print("budget part ", k, " ", tri[k])
			get_tree().quit(); return
		"spot":
			# spot <x,z,yaw[,clock[,pitch[,dist]]]> : a clean view from anywhere at any hour
			var v: Array = Array(arg.split(",")).map(func(x): return float(x)); tp(v[0], v[1], v[2]); M.hud.visible = false; Game.P.inv.merge({"warm_cloak": 1, "cool_wrap": 1, "fen_mask": 1}); Game.P.weather = "clear"
			if v.size() > 3: Game.P.clock = v[3]
			if OS.has_environment("LANTERN"): Game.P.inv["lantern"] = 1
			for i in 7: Game.world.eco.try_spawn(M.player.global_position, true)
			M.player.cam_pitch = v[4] if v.size() > 4 else -0.12; M.player.cam_dist = v[5] if v.size() > 5 else 3.6; await w(int(OS.get_environment("WAIT")) if OS.has_environment("WAIT") else 14)
		"cave":
			# cave <id> <walk|heart|elite|chest|fight|cache> : the Warden under the ground with everything on the screen
			var c := Caves.by_id(arg); var C: Caves = M.caves; Game.P.level = 22; Game.P.party[0] = Rules.new_beast("ignirath", 22); Game.P.party[0].bond = 60.0; var what: String = a[3] if a.size() > 3 else "walk"
			C._busy = 0.0; var f := Caves.door(c, 0, -1.0); tp(f.x, f.z, deg_to_rad(c.door.yaw + 180.0)); await w(60)
			for q in DB.quests: if q.steps.any(func(x): return x.type == "place" and x.target == c.id): Game.quest_start(q.id)
			if what != "walk":
				var q := Vector2(c.heart[0], c.heart[1]); if what in ["elite", "fight"]: q = Vector2(c.elite.x, c.elite.z)
				if what in ["chest", "cache"]: q = Vector2(c[what][0], c[what][1])
				var goal := Caves.place(c, q.x, q.y); var from := Caves.way(goal, Caves.place(c, 0, 0)); from = goal + (from - goal).limit_length(9.0 if what == "elite" else 4.5); from = Caves.hold(from, 1.2); tp(from.x, from.z, atan2(from.x - goal.x, from.z - goal.z)); M.summon(); await w(40)
				if what == "fight": var e: Beast = C._elite(c); if e: M.player.set_lock(e); e._engage(M.player); M.player.companion.order_target = e; M.player.companion.state = "fight"; M.player.companion.target = e
				if what in ["chest", "cache"]: var e: Beast = C._elite(c); if e: e._fall(M.player.companion); await w(20); M._find_use(M.player.global_position); M.interact()
			else:
				M.player.move_in = Vector2(0, -1); await w(70); M.player.move_in = Vector2.ZERO
			await w(int(OS.get_environment("WAIT")) if OS.has_environment("WAIT") else 40)
		"room":
			# room <id> [clock] [x,z,yaw in degrees[,pitch]] [near] : through the real door of a house, then to a spot in it
			var r := Rooms.by_id(arg); if a.size() > 3: Game.P.clock = float(a[3])
			Game.P.weather = "clear"; var d := Rooms.door_of(r); var f := Towns.dir_of(d[1]); tp(d[0].x + f.x * 14.0, d[0].z + f.y * 14.0, d[1] + PI); await w(20)
			tp(d[0].x + f.x * 0.6, d[0].z + f.y * 0.6, d[1] + PI); M.summon(); await w(int(OS.get_environment("STAND")) if OS.has_environment("STAND") else 30); M._find_use(M.player.global_position); print("[0] at the door: ", M.hud.hint)
			if a.size() > 5 and a[5] == "door": return
			M.interact(); await w(70); print("[0] in: ", Rooms.here.get("name", "nowhere"), " with ", M.rooms._folk.map(func(q): return q[1]), M.rooms._guests.size())
			if a.size() > 4: var v: Array = Array(a[4].split(",")).map(func(x): return float(x)); var o := Rooms.origin(r); tp(o.x + v[0], o.z + v[1], deg_to_rad(v[2])); M.player.cam_pitch = v[3] if v.size() > 3 else -0.78; M.rooms.fit()
			await w(30); M._find_use(M.player.global_position); print("[0] hint: ", M.hud.hint, " ", Game.world.env.background_mode, Game.world.env.background_color)
			if OS.has_environment("WHAT"): for n in M.find_children("*", "GeometryInstance3D", true, false): if n.is_visible_in_tree() and not M.rooms.is_ancestor_of(n) and (n.global_transform * (n.get_aabb() as AABB)).grow(1.0).intersects(AABB(Rooms.origin(r) - Vector3.ONE * 60.0, Vector3.ONE * 120.0)): print("[0] ", n.get_path(), " ", n.global_transform * (n.get_aabb() as AABB))
			if OS.has_environment("EVAL"): for q in OS.get_environment("EVAL").split(";"): var x := Expression.new(); x.parse(q); print("[0] ", q, " -> ", x.execute([], M))
			if a.size() > 5 and a[5] == "clean": M.hud.visible = false
		"arrive":
			tp(95, 260, -0.7); await w(20)
			M.summon(); M.hud.visible = false; await w(int(a[3]) if a.size() > 3 else 6)
		"moment":
			# moment <evolve|friend|level> [beast] : one of the big moments as a strip of pictures
			tp(95, 260, -0.7) if OS.get_environment("AT") == "" else tp(float(OS.get_environment("AT").split(",")[0]), float(OS.get_environment("AT").split(",")[1]), 0.0)
			var who: String = a[3] if a.size() > 3 else ""
			Game.P.party[0] = Rules.new_beast(who if who != "" and arg != "friend" else "ignis", 17); M.summon(); M.moments._note_forms(); await w(40)
			var b: Dictionary = Game.P.party[0]
			if arg == "evolve": var to: String = DB.beasts[b.id].evolution.to; b.id = to; M.summon(); Game.journal.emit("evolve", to, 1, {})
			elif arg == "friend": Game.capture(Rules.new_beast(who if who != "" else "nubbin", 6))
			else: Game.gain_beast_xp(b, Rules.xp_for(b.level))
			var waited := 0
			while M.moments.scene == null and waited < 300: waited += 1; await w(1)
			var pics: Array = []
			while M.moments.scene != null and pics.size() < 12: pics.append(await grab()); await w(8)
			pics.append(await grab())
			var fw: int = pics[0].get_width() / 2; var fh: int = pics[0].get_height() / 2; var sheet := Image.create(fw * 3, fh * ceili(pics.size() / 3.0), false, Image.FORMAT_RGB8)
			for k in pics.size(): pics[k].resize(fw, fh); pics[k].convert(Image.FORMAT_RGB8); sheet.blit_rect(pics[k], Rect2i(0, 0, fw, fh), Vector2i((k % 3) * fw, (k / 3) * fh))
			sheet.save_jpg(a[0], 0.9); print("beasts moment [%d] pictures" % pics.size()); get_tree().quit(); return
		"worn":
			# worn <near|far> : every beast fainted, beside the village fire or out in the meadow
			M.player.global_position = Vector3(0, Game.world.height_at(0, 360), 360)
			if arg == "near": var f := M.nearest_fire(); tp(f.x + 0.3, f.z + 2.0, 0.0)
			else: tp(95, 260, -0.7)
			for q in Game.P.party: q.hp = 0.0
			if M.player.companion: M.player.companion.queue_free(); M.player.companion = null
			await w(60)
		"ride":
			# ride <id> [turn] : in the saddle, seen from behind or turned by some radians
			tp(40, 250, 0.4); Game.P.party[0] = Rules.new_beast(arg, 40); Game.P.party[0].bond = 80.0; Game.P.inv["saddle"] = 1; M.summon(); await w(3); M.player.toggle_ride(); M.player.stick_test = Vector2(0, -1); await w(16)
			if a.size() > 3: M.hud.visible = false; M.player.stick_test = Vector2.ZERO; M.player.cam_yaw += float(a[3]); await w(6)
		"saddles":
			# saddles <id,id,...> [turn] : the Warden on each of these backs, from the side or turned from behind by some radians
			M.hud.visible = false; tp(40, 250, 0.4); Game.P.inv["saddle"] = 1; var nr := 0
			for id: String in arg.split(","):
				if M.player.riding: M.player.toggle_ride()
				Game.P.party[0] = Rules.new_beast(id, 40); Game.P.party[0].bond = 80.0; M.summon(); await w(3); M.player.toggle_ride(); await w(12); M.player.cam_yaw = M.player.yaw + (float(a[3]) if a.size() > 3 else 1.9); M.player.cam_pitch = -0.1; await w(14)
				var im := await grab(); im.save_jpg(a[0].replace(".jpg", "_%s.jpg" % id), 0.9); print("seat ", id, " ", M.player.riding, " ", M.player.companion.model.seat()); nr += 1
		"climb":
			# climb <x,z> <frames> : up the nearest cliff, caught after so many frames
			var cv := FileAccess.get_file_as_bytes("res://assets/world/cliffs.bin").to_float32_array(); var c2 := arg.split(","); var bi := 0; var bd := 1e9
			for i in range(0, cv.size(), 7): var dd := Vector2(cv[i] - float(c2[0]), cv[i + 2] - float(c2[1])).length(); if dd < bd: bd = dd; bi = i
			var co := Vector2(sin(cv[bi + 3]), cos(cv[bi + 3])); tp(cv[bi] + co.x * (cv[bi + 4] * 1.2 + 2.5), cv[bi + 2] + co.y * (cv[bi + 4] * 1.2 + 2.5), cv[bi + 3]); M.hud.visible = false; await w(4); M.player.stick_test = Vector2(0, -1)
			# climb <x,z> <frames> <every> <side|back> <program> : a film strip; u d l r = where to, h = hold still, j = leap
			if a.size() > 5:
				var pc := Camera3D.new(); add_child(pc); pc.fov = 34; pc.top_level = true; pc.make_current(); var nn := 0; var sh := 0; var pp := M.player; await w(int(a[3])); if pp.companion: pp.companion.visible = false
				for part in a[6].split(" ", false) if a.size() > 6 else ["u40"]:
					var dv2: Vector2 = {"u": Vector2(0, -1), "d": Vector2(0, 1), "l": Vector2(-1, 0), "r": Vector2(1, 0)}.get(part[0], Vector2.ZERO)
					if part[0] == "j": pp.jump(); dv2 = Vector2(0, -1)
					for i in int(part.substr(1)):
						pp.stick_test = Vector2.ZERO; pp.drive = dv2; Game.P.stamina = 100.0; pp.cam_yaw = cv[bi + 3]; await w(1); nn += 1
						var s3 := Vector3(co.y, 0, -co.x); pc.global_position = pp.global_position + (s3 * 5.0 + Vector3(co.x, 0, co.y) * 1.6 if a[5] == "side" else Vector3(co.x, 0, co.y) * 5.0 + s3 * 1.0) + Vector3(0, 1.2, 0); pc.look_at(pp.global_position + Vector3(0, 0.95, 0))
						if nn % int(a[4]) == 0: (await grab()).save_jpg(a[0].replace(".jpg", "_%03d.jpg" % sh), 0.9); sh += 1
			else: await w(int(a[3]))
		"drive":
			# drive <x,z,yaw> <program> [every] [side] : plays stick moves and films them. f b l r = where to, g = let go, capital = sprint,
			# w = half stick, j = jump, d = dodge, h = forward with the jump held (a glide); RIDE=<beast> in the saddle, UP=<metres> starts in the air; the number is how many frames (30 a second). Prints speed, turning and foot slide.
			var dv := Array(arg.split(",")).map(func(x): return float(x)); tp(dv[0], dv[1], dv[2]); M.hud.visible = false; Game.P.stamina = 100.0; for id in DB.order: Game.P.seen[id] = true
			var every := int(a[4]) if a.size() > 4 else 4; var side := a.size() > 5; await w(20); var pl := M.player; var n := 0; var shots := 0; var foot := [Vector3.INF, Vector3.INF]; var sink := 0.0; var gap := 0.0; var slid := 0.0; var held := 0; var path := 0.0; var was := pl.global_position; var line := ""
			var sc: Camera3D = null
			if side: sc = Camera3D.new(); add_child(sc); sc.fov = 30; sc.top_level = true; sc.make_current()
			var wake := pl.companion; if side and wake: wake.visible = false
			if OS.has_environment("RIDE"): Game.P.party[0] = Rules.new_beast(OS.get_environment("RIDE"), 40); Game.P.party[0].bond = 80.0; Game.P.inv["saddle"] = 1; M.summon(); await w(3); pl.toggle_ride(); await w(20)
			if OS.has_environment("WET"): pl.global_position.y = -0.9
			if OS.has_environment("UP"): Game.P.inv["glider"] = 1; pl.global_position.y += float(OS.get_environment("UP")); pl.grounded = false
			for part in a[3].split(" ", false):
				var k: String = part[0]; var cnt := int(part.substr(1)); var way: Vector2 = {"f": Vector2(0, -1), "b": Vector2(0, 1), "l": Vector2(-1, 0), "r": Vector2(1, 0), "w": Vector2(0, -0.45), "h": Vector2(0, -1), "g": Vector2.ZERO}.get(k.to_lower(), Vector2.ZERO)
				if k == "j": pl.jump(); way = Vector2(0, -1)
				if k == "d": pl.dodge(); way = Vector2(0, -1)
				pl.sprint = k != k.to_lower(); pl.jump_held = k == "h"
				for i in cnt:
					pl.stick_test = Vector2.ZERO; pl.move_in = Vector2.ZERO; pl.drive = way; Game.P.stamina = 100.0; await w(1); n += 1; path += pl.global_position.distance_to(was); was = pl.global_position
					if side: sc.global_position = pl.global_position + Vector3(cos(dv[2]), 0, -sin(dv[2])) * 8.0 + Vector3(0, 1.0, 0); sc.look_at(pl.global_position + Vector3(0, 0.9, 0))
					for f in 2:
						# the ball of a boot that stands: it must not move
						var ball: Vector3 = (pl.skel.global_transform * pl.skel.get_bone_global_pose(pl._b["toe%d" % f])).origin; var hgt: float = ball.y - 0.03 - Game.world.height_at(ball.x, ball.z)
						if pl.motion.feet.down[f] and pl.grounded and pl.roll <= 0.0:
							if foot[f] != Vector3.INF: slid += Vector2(ball.x - foot[f].x, ball.z - foot[f].z).length(); held += 1
							foot[f] = ball
						else: foot[f] = Vector3.INF
						sink = minf(sink, hgt); gap = maxf(gap, pl.motion._sink)
					line += "%s%d v%.1f y%.0f | " % [k, i, pl.speed_now, rad_to_deg(pl.yaw)] if n % 3 == 0 else ""
					if every > 0 and n % every == 0: var im := await grab(); im.save_jpg(a[0].replace(".jpg", "_%03d.jpg" % shots), 0.9); shots += 1
			print("all path %.1f m, feet slid %.2f m in %d held frames = %.1f cm a frame; boots at most %.0f cm in the ground, hips gave way %.0f cm" % [path, slid, held, 100.0 * slid / maxi(1, held), -100.0 * sink, 100.0 * gap]); print("all ", line)
		"poster":
			for id in DB.order: Game.P.seen[id] = true      # no messages in a poster
			var W: World = Game.world; W.eco.set_process(false); for b in W.eco.beasts: if b.kind == Beast.WILD: b.queue_free()
			var P2: Array = Array(arg.split(",")).map(func(x): return float(x)); tp(P2[0], P2[1], P2[2]); M.hud.visible = a.size() > 3; var c := M.player.companion; var fb := Basis(Vector3.UP, P2[2]); await w(2); M.player.model.rotation.y = P2[2] - 0.42; M.player.yaw = P2[2] - 0.42
			c.set_process(false); c.global_position = M.player.global_position - fb.x * 1.7 + fb.z * 0.2; c.global_position.y = W.height_at(c.global_position.x, c.global_position.z); c.model.rotation.y = P2[2] - 0.9; c.yaw = P2[2] - 0.9; c._slope(W, c.global_position); c.model.pose = "sit"; var f := foe("flora_grazor", 14, 5.6, 3.2); f.set_process(false); f.model.pose = "graze"; f.model.rotation.y = P2[2] + 1.25; for k in 60: c.model.animate(0.05); f.model.animate(0.05)
			M.player.cam_dist = 4.4; M.player.cam_pitch = -0.13; M.player.set_lock(null); if a.size() > 3: M.hud.set_process(true)
			for i in 3: W.eco.spawn("piffinch", 5, M.player.global_position - fb.z * 34 + fb.x * (i * 6 - 4)).alt = 9.0 + i * 2.0
			await w(18)
		"casters":
			# casters <x,z> <r> : what throws a shadow near a point
			var cp := arg.split(","); var cx := float(cp[0]); var cz := float(cp[1]); tp(cx, cz, 0.9); await w(8); var c0 := Vector3(cx, Game.world.height_at(cx, cz), cz)
			for g in M.find_children("*", "GeometryInstance3D", true, false):
				if not g.is_visible_in_tree() or g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF: continue
				var bb: AABB = g.global_transform * g.get_aabb()
				if bb.grow(float(a[3])).has_point(c0): 
					print("all ", g.get_path(), " ", bb.position.round(), " ", bb.size.round(), " ", (g.multimesh.mesh.resource_name + " x" + str(g.multimesh.visible_instance_count) + "/" + str(g.multimesh.instance_count)) if g is MultiMeshInstance3D else "")
					if a.size() > 4: g.visible = false; await w(2); (await grab()).save_jpg(a[4] + "_" + str(g.get_instance_id() % 100000) + ".jpg"); print("all   hidden in ", g.get_instance_id() % 100000); g.visible = true
		"cost":
			# cost <x,z,yaw> : how many triangles and draw calls each kind of thing takes in this view
			var v := arg.split_floats(","); tp(v[0], v[1], v[2]); M.player.cam_pitch = -0.12; M.hud.visible = false; await w(14); await grab(); M.process_mode = Node.PROCESS_MODE_DISABLED; var kinds := {}
			for n in M.find_children("*", "GeometryInstance3D", true, false):
				if not n.is_visible_in_tree(): continue
				var mesh: Mesh = n.multimesh.mesh if n is MultiMeshInstance3D else (n.mesh if n is MeshInstance3D else null); var k: String = mesh.resource_path.get_file() if mesh else n.get_class(); if k.contains("::") or k == "": k = (mesh.resource_name if mesh.resource_name != "" else ("terrain" if n.material_override == Game.world._terrain_mat else ("beast or person" if n is MeshInstance3D and n.skeleton != NodePath("") else mesh.get_class()))) if mesh is ArrayMesh else (mesh.get_class() if mesh else n.get_class())
				if not kinds.has(k): kinds[k] = []
				kinds[k].append(n)
			var info := func(t: int) -> int: return RenderingServer.get_rendering_info(t)
			await grab(); var p0: int = info.call(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME); var d0: int = info.call(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME); var rows := []; print("all ", p0, " in ", d0)
			for k in kinds:
				for n in kinds[k]: n.visible = false
				await grab(); rows.append([p0 - int(info.call(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)), d0 - int(info.call(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)), k])
				for n in kinds[k]: n.visible = true
			rows.sort_custom(func(a1, b1): return a1[0] > b1[0]); for r in rows.slice(0, 24): print("  %7d tris %4d draws  %s" % r)
			get_tree().quit(); return
		"perf":
			tp(95, 260, -0.7); await w(20); M.player.stick_test = Vector2(0, -1); M.player.sprint = true; var s1 := 0.0; var top := 0.0; Game.P.stamina = 999.0
			await w(30); M.player.stick_test = Vector2.ZERO; var E: Ecosystem = Game.world.eco; while E.beasts.size() < 40: E.try_spawn(M.player.global_position, true)
			await w(3)
			for part in ["beasts", "ecosystem", "world", "player", "interface"]:
				var t0 := Time.get_ticks_usec()
				for k in 60:
					match part:
						"beasts": for b in E.beasts: if is_instance_valid(b): b._process(0.033)
						"ecosystem": E._process(0.033)
						"world": Game.world._process(0.033)
						"player": M.player._process(0.033)
						"interface": M.hud._process(0.033); M._process(0.033)
				print("  %s: [0] %.2f ms per frame" % [part, (Time.get_ticks_usec() - t0) / 60000.0])
			print("beasts ", E.beasts.size())
		"swim":
			tp(-560, 330, 0.9); var W3: World = Game.world; for r in range(0, 400, 6): for k in 16: var q := Vector3(-690 + cos(k * 0.39) * r, 0, 330 + sin(k * 0.39) * r); if W3.height_at(q.x, q.z) < -2.2 and M.player.stick_test == Vector2.ZERO: tp(q.x, q.z, 0.4); M.player.global_position.y = -0.9; M.player.stick_test = Vector2(0, -1)
			print("all water at ", M.player.global_position); await w(40)
		"echo": var P3: Vector3 = Game.world.site_pos(arg); tp(P3.x, P3.z + 9.0, 0.0); await w(4); Game.altar = arg; M._wake(DB.mythic_of[arg], true); await w(50)
		"act":
			# act <glide|chop|throw|ride id> : the Warden up close, eight moments
			var ims2: Array = []; tp(40, 330, 0.6); Game.world.eco.set_process(false); await w(3); var pl := M.player; M.hud.visible = false; pl.set_process(false); var cp := pl.global_position
			if arg == "glide": Game.P.inv["glider"] = 1; pl.gliding = true; pl.grounded = false; pl.global_position.y += 7.0; pl.speed_now = 8.0; cp = pl.global_position
			elif arg in WardenMotion.LEN: pl.tool_in_hand = "stone_carved" if arg == "throw" else "tool_axe"; pl.gesture(arg)
			for k in 8:
				for z in 4: pl.motion.step(0.02) if arg != "glide" else pl.pose(0.03); pl._gear(); await w(1)
				pl.cam.global_position = cp + Vector3(2.4, 1.6, -2.6).rotated(Vector3.UP, pl.yaw); pl.cam.look_at(cp + Vector3(0, 1.15, 0)); await w(1); ims2.append(await grab())
			var w3: int = ims2[0].get_width() / 2; var h3: int = ims2[0].get_height() / 2; var o3 := Image.create(w3 * 4, h3 * 2, false, Image.FORMAT_RGB8)
			for k in 8: ims2[k].resize(w3, h3); ims2[k].convert(Image.FORMAT_RGB8); o3.blit_rect(ims2[k], Rect2i(0, 0, w3, h3), Vector2i((k % 4) * w3, (k / 4) * h3))
			o3.save_jpg(a[0], 0.9); get_tree().quit(); return
		"elements":
			# elements <melee|projectile|area|buff> : every element's move, four moments each
			Game.world.eco.set_process(false); for b in Game.world.eco.beasts: if b.kind == Beast.WILD: b.queue_free()
			Game.P.party[0] = Rules.new_beast("ignirath", 30); tp(230, 336, 0.9); await w(2); M.hud.visible = false; var c5 := M.player.companion; var f5 := foe("bramlet", 20, 8.0, 2.0); f5.set_process(false); c5.set_process(false); var fw5 := Basis(Vector3.UP, 0.9); M.player.set_process(false); M.player.model.visible = false
			var gap: float = {"melee": 1.9, "area": 3.0}.get(arg, 6.0); c5.global_position = f5.global_position - fw5.x * gap; c5.global_position.y = Game.world.height_at(c5.global_position.x, c5.global_position.z); c5._face(f5.global_position - c5.global_position, 1.0); c5.model.rotation.y = c5.yaw; f5.yaw = c5.yaw + PI * 0.85; f5.model.rotation.y = f5.yaw; var mid5 := (c5.global_position + f5.global_position) * 0.5; M.player.cam.global_position = mid5 + fw5.z * (5.2 if arg != "area" else 8.0) + Vector3(0, 2.0 if arg != "area" else 4.0, 0); M.player.cam.look_at(mid5 + Vector3(0, 0.8, 0))
			Game.world.set_process(false); for q in Game.world.find_children("*", "MultiMeshInstance3D", true, false): if not q.get_parent() is FX: q.visible = false
			var pics: Array = []; var at5: Array = {"projectile": [0.04, 0.20, 0.30, 0.44], "melee": [0.04, 0.10, 0.18, 0.32], "area": [0.08, 0.20, 0.36, 0.60]}.get(arg, [0.1, 0.3, 0.6, 0.9])
			var half := int(a[3]) if a.size() > 3 else 0
			for el in FXElements.COL.keys().slice(half * 6, half * 6 + 6):
				FX.one._rewind(); FX.one._later.clear(); FX.one._shots.clear()
				var id5 := ""; for k in DB.moves: if DB.moves[k].element == el and DB.moves[k].kind == arg: id5 = k
				if id5 == "": id5 = "tackle"
				var M5: Dictionary = DB.moves[id5].duplicate(); f5.data.hp = 9999.0; f5.dead = false; f5.status.clear(); c5.model.windup(arg, 0.3); if arg != "melee": FXElements.charge(FX.one, c5, el, arg, 0.3)
				for z in 9: c5.model.animate(0.033); f5.model.animate(0.033); if z % 3 == 2: await w(1)
				c5.model.strike(); c5.model.animate(0.033); f5.bonding = false; Combat._go(c5, id5, M5, f5); var tt := 0.0; var n5 := 0
				while n5 < 4:
					tt += 0.0333; c5.model.animate(0.033); f5.model.animate(0.033); await w(1)
					if tt >= at5[n5]: pics.append(await grab()); n5 += 1
			var w5: int = pics[0].get_width() / 2; var h5: int = pics[0].get_height() / 2; var o5 := Image.create(w5 * 4, h5 * 6, false, Image.FORMAT_RGB8)
			for k in pics.size(): pics[k].resize(w5, h5); pics[k].convert(Image.FORMAT_RGB8); o5.blit_rect(pics[k], Rect2i(0, 0, w5, h5), Vector2i((k % 4) * w5, (k / 4) * h5))
			o5.save_jpg(a[0], 0.9); get_tree().quit(); return
		"film":
			# film <move id> [attacker] : eight moments of one attack, side by side
			var mv: String = arg; var who: String = a[3] if a.size() > 3 else "ignis"; Game.world.eco.set_process(false)
			for b in Game.world.eco.beasts: if b.kind == Beast.WILD: b.queue_free()
			Game.P.party[0] = Rules.new_beast(who, 30); tp(230, 336, 0.9); await w(2); M.hud.visible = false; var c2 := M.player.companion; var f2 := foe("flora_grazor", 20, 9.0, 2.5); f2.set_process(false); var fw := Basis(Vector3.UP, 0.9)
			c2.global_position = f2.global_position - fw.x * 5.2; c2.global_position.y = Game.world.height_at(c2.global_position.x, c2.global_position.z); c2.yaw = atan2(-(f2.global_position.x - c2.global_position.x), -(f2.global_position.z - c2.global_position.z)); c2.order_target = f2; c2.hold_fire = true; M.player.model.visible = false; f2.yaw = c2.yaw + PI; f2.model.rotation.y = f2.yaw
			var reach: float = float(DB.moves[mv].range); if reach < 5.0: c2.global_position = f2.global_position - fw.x * (reach * 0.6 + f2.model.radius() + c2.model.radius())
			M.player.set_process(false); var mid := (c2.global_position + f2.global_position) * 0.5; M.player.cam.global_position = mid + fw.z * 8.5 + Vector3(0, 2.6, 0); M.player.cam.look_at(mid + Vector3(0, 0.9, 0)); await w(4); c2.set_process(false); f2.data.hp = 9999.0; Combat.use(c2, mv, f2); var ims: Array = []
			for k in 12:
				for z in 3:
					c2._process(1.0 / 30.0); f2.model.animate(1.0 / 30.0); await w(1)
				ims.append(await grab())
			var iw: int = ims[0].get_width() / 2; var ih: int = ims[0].get_height() / 2; var out := Image.create(iw * 4, ih * 3, false, Image.FORMAT_RGB8)
			for k in 12: ims[k].resize(iw, ih); ims[k].convert(Image.FORMAT_RGB8); out.blit_rect(ims[k], Rect2i(0, 0, iw, ih), Vector2i((k % 4) * iw, (k / 4) * ih))
			out.save_jpg(a[0], 0.9); get_tree().quit(); return
		"talk": tp(2.6, 364.0, 0.0); await w(8); M.interact(); await w(int(arg) if arg != "" else 4)
	shot(a[0])
func shot(p: String) -> void:
	# PAD=down,right walks the menu frame by controller before the picture
	if OS.has_environment("PAD"):
		for d in OS.get_environment("PAD").split(",", false):
			var e := InputEventJoypadButton.new(); e.button_index = {"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN}[d]; e.pressed = true; get_viewport().push_input(e)
			var up: InputEventJoypadButton = e.duplicate(); up.pressed = false; get_viewport().push_input(up); await w(2)
		await w(10)
	var im := await grab(); print("beasts ", Game.world.eco.beasts.size() if Game.world else 0, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	im.save_jpg(p, 0.92); get_tree().quit()
