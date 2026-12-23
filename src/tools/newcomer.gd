extends Node
## Plays the first minutes the way a stranger would, with the stick and the buttons only: follows the markers, talks,
## gathers, builds, crafts, fights and throws. Writes a picture every few seconds and says when each step was done,
## where it got stuck and how long nothing happened: tools/newcomer.sh outdir [minutes] [seconds between pictures]
var M: Main
var dir := ""
var sec := 0.0
var shots := 0
var every := 12.0
var _next := 0.0
var _beat := 0
var _seen := {}
var _side := 0.0
var _side_t := 0.0
var _was := Vector3.ZERO
var _still := 0.0
var _press := 0.0
var _read := 0.0
var _stuck := 0
var _what := ""
var _here := Vector3.ZERO
var _since := 0.0
func _process(_dt: float) -> void:
	if _beat > 0 and Time.get_ticks_msec() - _beat > 40000: print("news ERROR: stalled"); get_tree().quit(1)
func tick() -> void:
	RenderingServer.render_loop_enabled = false; _beat = Time.get_ticks_msec(); await get_tree().process_frame; sec += 1.0 / 30.0; _press -= 1.0 / 30.0
	if sec >= _next: _next = sec + every; await snap()
func snap() -> void:
	RenderingServer.render_loop_enabled = true; for i in 2: await get_tree().process_frame
	await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.save_jpg("%s/%03d_%s.jpg" % [dir, int(sec), _what.replace(" ", "_").left(18)], 0.88); shots += 1
func say(s: String) -> void: print("news %3d:%02d  %s" % [int(sec) / 60, int(sec) % 60, s])
func once(id: String, s: String) -> void: if not _seen.has(id): _seen[id] = true; say(s)
func press(k: float) -> bool:
	if _press > 0.0: return false
	_press = k; return true

func _ready() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[0]; var last := (float(a[1]) if a.size() > 1 else 6.0) * 60.0; if a.size() > 2: every = float(a[2])
	Game.quality = 1; M = load("res://scenes/main.tscn").instantiate(); Game.new_profile("Aren", OS.get_environment("STARTER") if OS.has_environment("STARTER") else "ignis"); Game.P["tour"] = true; Game.P.settings["ui"] = 1.3; add_child(M); M.make_world(); var road: Vector3 = M.road_point(60.0); Game.P.pos = [road.x, road.y, road.z]; M.start(true); seed(7)
	Game.journal.connect(func(e: String, id: String, k: float, _i: Dictionary): if e in ["build", "craft", "capture", "defeat", "discover", "reach"]: say("%s %s %s" % [e, id, "" if k == 1.0 else str(int(k))]))
	Game.toast.connect(func(t: String, _c = null): say("  toast: " + t))
	while sec < last: await think()
	say("end: level %d, done %s, now %s, stuck %d times, %d pictures" % [Game.P.level, Game.P.done, Game.P.quests, _stuck, shots]); get_tree().quit()

func think() -> void:
	var pl := M.player; var P: Dictionary = Game.P
	if M.dialog.visible:
		_what = "talk"; pl.drive = Vector2.ZERO; _read += 1.0 / 30.0
		if _read > 2.5: _read = 0.0; var b: Button = M.dialog._c.get_child(0); say("answers \"%s\" to: %s" % [b.text, M.dialog._l.text.left(70)]); b.pressed.emit()
		await tick(); return
	if not M.menu.visible: _read = 0.0
	if pl.global_position.distance_to(_here) > 3.0: _here = pl.global_position; _since = sec
	if sec - _since > 45.0: say("ERROR: 45 seconds on one spot at %.0f, %.0f doing %s" % [pl.global_position.x, pl.global_position.z, _what]); _since = sec; _side = PI; _side_t = 3.0; await snap()
	if M.menu.visible:
		_what = "journal"; pl.drive = Vector2.ZERO; _read += 1.0 / 30.0
		if _read > 1.5: _read = 0.0; M.menu.close()
		await tick(); return
	if pl.busy: _what = "watch"; pl.drive = Vector2.ZERO; await tick(); return
	if pl.companion == null and M._waiting() and sec > 9.0: once("call", "calls the companion"); M._call_out(); await tick(); return
	if P.food < 40.0: for i in P.inv: if DB.items[i].kind == "food" and Game.count(i) > 0: Game.eat(i) if Game.has_method("eat") else null; break
	if M.hud.bonding and is_instance_valid(M.hud.bonding):
		_what = "bonding"; pl.drive = Vector2.ZERO; var r: Bonding = M.hud.bonding
		if r.phase == "pulse" and absf(r.ring - Bonding.MARK) < 0.05: r.tap()
		await tick(); return
	for id in P.quests: _progress(id)
	if M.worn_out(): _what = "to the fire"; once("worn%d" % int(sec / 60.0), "no beast left standing, off to a fire"); pl.set_lock(null); await go(M.nearest_fire(), 1.6, true); return
	if P.quests.has("m02") and int(P.quests.m02.prog[0]) >= 1 and int(P.quests.m02.prog[1]) >= 5: await hunt(); return
	if is_instance_valid(pl.lock) and pl.lock.state == "fight" and pl.lock.target == pl: await fight(pl.lock); return
	if P.quests.has("m01") and not Game.quest_complete("m01"):
		if range(3).all(func(i): return P.quests.m01.prog[i] >= DB.quest_by_id.m01.steps[i].count): await raise("campfire"); return
	if P.quests.has("m02") and not Game.quest_complete("m02"):
		if int(P.quests.m02.prog[0]) < 1: await need_for("workbench"); return
		await make_stones(); return
	var L := M.markers()
	if L.is_empty(): _what = "nothing to do"; once("idle", "no marker leads on"); pl.drive = Vector2.ZERO; await tick(); return
	await go(L[0][0], 2.0, true)

func _progress(id: String) -> void:
	var q: Dictionary = DB.quest_by_id[id]; once("q" + id, "task: " + q.name)
	for i in q.steps.size(): if Game.P.quests[id].prog[i] >= q.steps[i].count: once("%s%d" % [id, i], "  done: " + q.steps[i].text)

## One step on the way to `to`, as a thumb would steer; there, the button.
func go(to: Vector3, near: float, use: bool, sneak := false) -> void:
	var pl := M.player; var d := to - pl.global_position; d.y = 0.0; var far := d.length(); _what = "way" if far > 6.0 else "at work"; pl.crouching = sneak
	if use and M._use.get("k", "") != "" and far < 5.0:
		pl.drive = Vector2.ZERO
		if press(0.75): M.interact()
		await tick(); return
	if far < near: pl.drive = Vector2.ZERO; await tick(); return
	var want := atan2(-d.x, -d.z); var off := wrapf(want - pl.cam_yaw, -PI, PI)
	if absf(off) > 0.5: pl.cam_yaw += clampf(off, -1.0, 1.0) * 2.4 / 30.0; pl.looked = 0.0
	_side_t -= 1.0 / 30.0; var v := d.normalized().rotated(Vector3.UP, -pl.cam_yaw + (_side if _side_t > 0.0 else 0.0)); pl.drive = Vector2(v.x, v.z); pl.sprint = far > 14.0 and Game.P.stamina > 25.0
	if pl.global_position.distance_to(_was) > 0.8: _was = pl.global_position; _still = 0.0
	_still += 1.0 / 30.0
	if _still > 1.4: _still = 0.0; _stuck += 1; _side = 1.2 if randf() < 0.5 else -1.2; _side_t = 1.1; say("stuck at %.0f, %.0f on the way to %.0f, %.0f" % [pl.global_position.x, pl.global_position.z, to.x, to.z]); if _stuck % 3 == 0: pl.jump()
	await tick()

func nearest(gives: String) -> Vector3:
	var best := Vector3.INF; var low := 1e9
	for o in Game.world.props_around(M.player.global_position, 90.0):
		if not World.HARVEST.has(o.type) or World.HARVEST[o.type][0] != gives or String(World.HARVEST[o.type][3]).ends_with("!"): continue
		var d: float = o.pos.distance_to(M.player.global_position); if d < low: low = d; best = o.pos
	return best
func gather_until(cost: Dictionary) -> bool:
	for k in cost:
		if Game.count(k) < int(cost[k]):
			_what = "gathers " + k; var at := nearest(k); if at == Vector3.INF: once("none" + k, "finds no " + k); return false
			await go(at, 0.6, true); return false
	return true
func need_for(id: String) -> void: if await gather_until(DB.structures[id].cost): await raise(id)
func raise(id: String) -> void:
	var why: String = M.build_spot(id)[1]
	if why == "":
		M.player.drive = Vector2.ZERO
		if press(1.5): M.build(id); say("builds " + id)
	else:
		once("why" + id + why, "cannot build here: " + why); var c: Vector3 = Game.world.site_pos("hearthwall")
		var out := M.player.global_position - c; out.y = 0.0
		await go(c + out.normalized() * (60.0 if out.length() > 48.0 else 52.0) + Vector3(sin(sec * 0.2), 0, cos(sec * 0.2)) * 9.0, 1.0, false); return
	await tick()
func make_stones() -> void:
	if not await gather_until({"stone": 15, "fibre": 10} if Game.count("stone_rough") < 1 or true else {}): return
	var bench := Vector3.INF; for s in M.built: if s.data.id == "workbench": bench = Vector3(s.data.x, 0, s.data.z)
	var d := bench - M.player.global_position; d.y = 0.0
	if d.length() > 3.5: await go(bench, 3.0, false); return
	M.player.drive = Vector2.ZERO; if press(0.8): Game.craft("stone_rough")
	await tick()

## A wild beast: closer on soft feet, the companion in, a stone when it is weak.
func hunt() -> void:
	var pl := M.player; var f: Beast = pl.lock if is_instance_valid(pl.lock) and not pl.lock.dead else null
	if f == null:
		var low := 90.0
		for b in Game.world.eco.near(pl.global_position, 90.0):
			if b.kind != Beast.WILD or b.dead or b.loco in ["flying", "water"] or b.data.level > 6 or b.model.size > 1.3: continue
			var d: float = b.global_position.distance_to(pl.global_position); if d < low: low = d; f = b
		if f == null: _what = "looks for a beast"; await go(M.road_point(52.0, -9.0), 3.0, false); return
		pl.set_lock(f); say("picks %s, level %d, %.0f m away" % [f.data.id, f.data.level, low])
	await fight(f)
func fight(f: Beast) -> void:
	var pl := M.player; var c := pl.companion; var far := f.global_position.distance_to(pl.global_position); _what = "fight " + f.data.id if f.state == "fight" else ("chase " + f.data.id if f.state == "flee" else "stalk " + f.data.id)
	if f.state == "fight": once("f%d" % f.nid, "fight begins with " + f.data.id)
	if f.state == "flee": once("r%d" % f.nid, "it runs")
	if f.winded > 0.0: once("w%d" % f.nid, "it is out of breath, %.0f m away" % far)
	if c and c.order_target == null and far < 15.0 and f.hp_ratio() > 0.4 and press(0.6): M.order_toggle(); say("sends the companion")
	elif c and c.order_target and f.hp_ratio() > 0.4 and press(1.6): M.order_move(randi() % c.data.moves.size())
	if f.hp_ratio() <= 0.4 and far < 15.0 and Game.count("stone_rough") > 0 and press(2.0): say("throws at %s, health %d%%, odds %.0f%%" % [f.data.id, 100 * f.hp_ratio(), 100 * Rules.bond_chance(f.data.id, f.data.level, Bonding.context(f, "stone_rough"))]); M.throw_stone("stone_rough"); await tick(); return
	await go(f.global_position, 6.5, false, f.state in ["idle", "graze", "wander", "sleep"] and far < 18.0)
