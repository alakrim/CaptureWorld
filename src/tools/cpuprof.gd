extends "res://src/tools/play.gd"
## CPU profiler (throwaway, review only). scenes/cpuprof.tscn -- scene,scene
## Every script _process is switched off in the engine and called by hand with a stop watch.
var mine := {}        # nodes whose processing this took over
var tot := {}         # script -> usec
var calls := {}
var frames := 0
var rec := false
var sc: Dictionary
var foes: Array = []
var scripted := 0.0
var wall: PackedFloat32Array = []
var mine_t: PackedFloat32Array = []
var skel_time := false
var skels: Array = []
var skip: Array = []

func _process(_dt: float) -> void: pass

func key_of(n: Node) -> String:
	var s: Script = n.get_script()
	var p := s.resource_path.get_file()
	if p == "": p = "inner:" + str(n.get_class()) + ":" + str(s.get_base_script().resource_path.get_file() if s.get_base_script() else "main/title")
	return p

var all_nodes: Array = []
func collect() -> void:
	all_nodes.clear()
	var st: Array = [get_tree().root]
	var i := 0
	while not st.is_empty():
		var n: Node = st.pop_back()
		var ch := n.get_children()
		for k in range(ch.size() - 1, -1, -1): st.append(ch[k])
		if n == self or n.get_script() == null or not n.has_method("_process"): continue
		if n.is_processing(): n.set_process(false); mine[n.get_instance_id()] = true
		if mine.has(n.get_instance_id()): all_nodes.append(n)
	all_nodes.sort_custom(func(a, b): return a.process_priority < b.process_priority)

func add(k: String, us: int, c := 1) -> void:
	tot[k] = tot.get(k, 0) + us; calls[k] = calls.get(k, 0) + c

var overhead: PackedFloat32Array = []
func step(dt: float) -> void:
	var o0 := Time.get_ticks_usec(); collect(); if rec: overhead.append((Time.get_ticks_usec() - o0) / 1000.0)
	hold(dt)
	var pl := M.player
	var sum := 0
	for n in all_nodes:
		if not is_instance_valid(n) or n.is_queued_for_deletion() or not n.can_process(): continue
		if pl.riding and n == pl.companion: continue
		var k := key_of(n)
		if k in skip: continue
		if OS.has_environment("TRACE") and str(sc.id) == OS.get_environment("TRACE"): printerr("call ", k, " ", n.get_path())
		var t0 := Time.get_ticks_usec()
		n._process(dt)
		var us := Time.get_ticks_usec() - t0
		sum += us
		if rec: add(k, us)
	var W: World = Game.world
	for p in [["meadow._choose", W.meadow], ["packs._choose(ground)", W.ground]]:
		if p[1] == null: continue
		var t0 := Time.get_ticks_usec(); p[1]._choose(); var us := Time.get_ticks_usec() - t0; sum += us
		if rec: add(p[0], us)
	if rec: mine_t.append(sum / 1000.0)
	if skel_time:
		var st: Array = skels
		var t0 := Time.get_ticks_usec()
		for k in st: if is_instance_valid(k): k.notification(Skeleton3D.NOTIFICATION_UPDATE_SKELETON)
		if rec: add("~skeleton update(engine)", Time.get_ticks_usec() - t0, st.size())

func hold(dt: float) -> void:
	var pl := M.player; Game.P.hp = 100.0; Game.P.stamina = 100.0; Game.P.food = 100.0; Game.P.clock = float(sc.clock)
	match str(sc.do):
		"turn": pl.cam_yaw += dt * TAU / 8.0
		"walk": pl.drive = Vector2(0, -1); pl.sprint = false
		"ride":
			if not pl.riding: pl.grounded = true; pl.toggle_ride()
			pl.drive = Vector2(0, -1); pl.sprint = true; pl.jump_held = sc.has("up") and pl.global_position.y < Game.world.height_at(pl.global_position.x, pl.global_position.z) + float(sc.up)
		"fight":
			var c: Beast = pl.companion
			for f in foes:
				if not is_instance_valid(f) or f.dead: continue
				f.data.hp = f.max_hp()
				if f.state != "fight": f._engage(c if c and is_instance_valid(c) and f != foes[0] else pl)
			if c and is_instance_valid(c) and not c.dead:
				c.data.hp = c.max_hp()
				if c.order_target == null and is_instance_valid(foes[0]): pl.set_lock(foes[0]); c.order_target = foes[0]; c.target = foes[0]; c.state = "fight"
			pl.cam_yaw += dt * 0.12

func setup() -> void:
	var W: World = Game.world; var pl := M.player
	for f in foes: if is_instance_valid(f): W.eco.beasts.erase(f); f.queue_free()
	foes.clear(); pl.set_lock(null); pl.drive = Vector2.ZERO; pl.dismount(); pl.jump_held = false
	Game.P.clock = float(sc.clock); Game.sky_test = str(sc.get("weather", "clear")); Game.P.party[0] = Bench._beast(str(sc.get("mount", "ignirath")))
	var x: float; var z: float; var yaw: float
	if sc.has("cave"):
		var c := Caves.by_id(sc.cave); var q := Caves.place(c, c.heart[0], c.heart[1]); x = q.x; z = q.z; yaw = 0.0; M.caves._busy = 0.0
	else: x = float(sc.at[0]); z = float(sc.at[1]); yaw = float(sc.yaw)
	pl.global_position = Vector3(x, W.height_at(x, z), z); pl.vel = Vector3.ZERO; pl.vy = 0.0; pl.cam_yaw = yaw; pl.yaw = yaw; pl.cam_pitch = -0.12; pl.cam.global_position = pl.global_position
	W.update_focus(pl.global_position); M.caves._follow(); M.summon()
	if sc.has("up"): pl.global_position.y += float(sc.up)
	for i in int(sc.get("beasts", 0)): W.eco.try_spawn(pl.global_position, true)
	var ahead := Vector3(-sin(yaw), 0, -cos(yaw)); var i := 0
	for id in sc.get("foes", []):
		var f: Beast = W.eco.spawn(id, 36, pl.global_position + ahead * (8.0 + i) + ahead.cross(Vector3.UP) * (i - 1) * 5.0); foes.append(f); i += 1

func census() -> String:
	var by := {}; var bones := 0; var sk := 0; var n_all := 0; var vis_geo := 0; var canvas := 0
	var st: Array = [get_tree().root]
	while not st.is_empty():
		var n: Node = st.pop_back(); n_all += 1
		st.append_array(n.get_children())
		by[n.get_class()] = by.get(n.get_class(), 0) + 1
		if n is Skeleton3D and n.is_visible_in_tree(): sk += 1; bones += n.get_bone_count()
		if n is GeometryInstance3D and n.is_visible_in_tree(): vis_geo += 1
		if n is CanvasItem and n.is_visible_in_tree(): canvas += 1
	var keys := by.keys(); keys.sort_custom(func(a, b): return by[a] > by[b])
	var top := ""
	for k in keys.slice(0, 7): top += " %s %d" % [k, by[k]]
	var W: World = Game.world; var near_p := M.player.global_position
	return "nodes %d, visible geometry %d, visible canvas %d, visible skeletons %d (%d bones), beasts %d (<30m %d, <70m %d), people %d, tweens %d, mem %.0f MB, video %.0f MB | %s" % [n_all, vis_geo, canvas, sk, bones, W.eco.beasts.size(), W.eco.near(near_p, 30).size(), W.eco.near(near_p, 70).size(), M.npcs.size(), get_tree().get_processed_tweens().size(), OS.get_static_memory_usage() / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6, top]

func _ready() -> void:
	Game.quality = int(OS.get_environment("QUALITY")) if OS.has_environment("QUALITY") else 1
	seed(20260)
	M = load("res://scenes/main.tscn").instantiate(); Game.testing = true; Game.new_profile("Warden", ""); Game.P.settings.hints = false; Game.P.level = 40; Game.P.inv["saddle"] = 1
	Game.P.party.append(Bench._beast("ignirath")); Game.P.done = ["m01"]; add_child(M); M.start()
	RenderingServer.render_loop_enabled = false
	for i in 3: await get_tree().process_frame
	var only := OS.get_cmdline_user_args()[0].split(",")
	var dt := 1.0 / 60.0
	for s in Bench.SCENES:
		if not s.id in only: continue
		sc = s; setup(); tot.clear(); calls.clear(); wall.clear(); mine_t.clear(); rec = false
		var warm := 240
		for i in warm: await get_tree().process_frame; step(dt)
		rec = true
		skels = M.find_children("*", "Skeleton3D", true, false) + Game.world.find_children("*", "Skeleton3D", true, false)
		skel_time = true
		var N := 300
		var last := Time.get_ticks_usec()
		for i in N:
			await get_tree().process_frame
			var now := Time.get_ticks_usec(); if i > 0: wall.append((now - last) / 1000.0); last = now
			step(dt)
		if OS.has_environment("SUB"): await parts(dt)
		rec = false; skel_time = false; print("PROF end: riding=", M.player.riding, " pos=", M.player.global_position)
		print("PROF %s: scripts mean %.2f med %.2f max %.1f ms; frame(no drawing) mean %.2f med %.2f ms" % [s.id, avg(mine_t), med(mine_t), Array(mine_t).max(), avg(wall), med(wall)])
		var keys := tot.keys(); keys.sort_custom(func(a, b): return tot[a] > tot[b])
		for k in keys.slice(0, 14): print("PROF   %-26s %6.3f ms/frame  n=%.1f  %6.1f us/call" % [k, tot[k] / 1000.0 / N, float(calls[k]) / N, float(tot[k]) / calls[k]])
		print("PROF   census: ", census())
		for v in (OS.get_environment("ABL").split(";") if OS.has_environment("ABL") else PackedStringArray()):
			skip = Array(v.split("+"))
			var w: PackedFloat32Array = []; mine_t.clear(); overhead.clear(); var l2 := Time.get_ticks_usec()
			for i in 240:
				await get_tree().process_frame
				var n2 := Time.get_ticks_usec(); if i > 0: w.append((n2 - l2) / 1000.0); l2 = n2
				rec = true; step(dt); rec = false
			print("PROF   without %-22s frame med %.2f, scripts med %.2f, harness walk %.2f, engine rest %.2f" % [v, med(w), med(mine_t), med(overhead), med(w) - med(mine_t) - med(overhead)])
		skip = []
		# the same frames with no script at all: what the engine does by itself
		wall.clear(); collect(); last = Time.get_ticks_usec()
		for i in 120:
			await get_tree().process_frame
			collect_off()
			var now := Time.get_ticks_usec(); if i > 0: wall.append((now - last) / 1000.0); last = now
		print("PROF   engine alone (scripts stopped): med %.2f ms" % med(wall))
	get_tree().quit()
func collect_off() -> void:
	for id in mine:
		var n = instance_from_id(id)
		if n and n.is_processing(): n.set_process(false)
static func avg(a: PackedFloat32Array) -> float:
	var x := 0.0
	for v in a: x += v
	return x / maxf(1.0, a.size())
static func med(a: PackedFloat32Array) -> float:
	var b := Array(a); b.sort(); return b[b.size() / 2]

## SUB=1: what the parts of the Warden's and the interface's frame take, each called once more by hand
func parts(dt: float) -> void:
	var pl := M.player; var h: HUD = M.hud; var t := {}
	var L := {"pl._camera": pl._camera.bind(dt), "pl.pose": pl.pose.bind(dt), "hud._layout": h._layout, "hud._sense": h._sense, "hud._feed_buttons": h._feed_buttons.bind(0.0), "hud._make_way": h._make_way.bind(0.0),
		"hud._status": h._status.refresh.bind(M, pl, h._war, 0.0), "hud._quest": h._quest.refresh.bind(M, h._war, 0.0), "hud._compass": h._compass.refresh.bind(M, pl, dt), "hud._sky": h._sky.refresh.bind(true), "hud._chart": h._chart.refresh.bind(M, pl, dt),
		"hud._plate": h._plate.refresh.bind(pl, h.size, 0.0), "hud._touchp": h._touchp.refresh.bind(0.0), "hud.hints": h.hints.refresh.bind(0.0), "hud._strip": h._strip.refresh.bind(pl, h.stone, h.size, 900.0, 230.0, false), "hud._watch": h._watch_banners.bind(0.0), "main.markers": M.markers, "W.height_at x100": func(): for i in 100: Game.world.height_at(30.0 + i, 250.0)}
	for i in 100:
		await get_tree().process_frame; step(dt)
		for k in L: var t0 := Time.get_ticks_usec(); (L[k] as Callable).call(); t[k] = t.get(k, 0) + Time.get_ticks_usec() - t0
	for k in t: print("PROF   part %-20s %6.1f us" % [k, t[k] / 100.0])
