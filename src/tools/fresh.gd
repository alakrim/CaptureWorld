extends "res://src/tools/play.gd"
## A stranger's first ten minutes, from "New journey", driven by touches: scenes/fresh.tscn -- outdir
## Every hint is photographed when it first shows.
var dir := ""
var n := 0
var shown := {}

func snap(name: String) -> void:
	n += 1
	var im := await grab()
	im.save_jpg("%s/%02d_%s.jpg" % [dir, n, name], 0.92)
	print("beasts [0] ", n, " ", name, "  hint=", M.hud.hints.current if M.hud else "")

func _touch(i: int, p: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new(); e.index = i; e.position = p; e.pressed = down
	get_viewport().push_input(e, true)
func _drag(i: int, p: Vector2, by: Vector2) -> void:
	var e := InputEventScreenDrag.new(); e.index = i; e.position = p; e.relative = by
	get_viewport().push_input(e, true)
func tap(p: Vector2) -> void:
	_touch(5, p, true); await w(3); _touch(5, p, false); await w(3)
func tap_btn(k: String) -> bool:
	await w(2)
	if not M.hud.btns.has(k): print("beasts [0] no button ", k); return false
	await tap(M.hud.btns[k].pos + M.hud.position)
	return true

## Waits for a hint, then photographs it once.
func hint(id: String, frames := 40) -> bool:
	for i in frames / 2:
		if M.hud.hints.current == id: break
		await w(2)
	if M.hud.hints.current != id: print("beasts [0] no hint ", id, " (", M.hud.hints.current, ") done=", Guide.done(id)); return false
	if not shown.has(id):
		shown[id] = true
		await w(12)
		await snap("hint_" + id)
	return true

func face(to: Vector3) -> void:
	var d: Vector3 = to - M.player.global_position
	M.player.cam_yaw = atan2(-d.x, -d.z)

## Walks with a finger on the stick until within `stop` of the point.
func walk_to(to: Vector3, stop: float, run := false, limit := 900, until := Callable()) -> void:
	var o := Vector2(136, M.hud.size.y - 122)
	_touch(1, o, true)
	var t := 0
	while t < limit:
		var at: Vector3 = M.player.global_position
		if Vector2(to.x - at.x, to.z - at.z).length() < stop or (until.is_valid() and until.call()): break
		face(to)
		_drag(1, o + Vector2(0, -110 if run else -62), Vector2.ZERO)
		await w(3); t += 3
	_touch(1, o, false)
	await w(4)

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	dir = a[0]
	Game.quality = 1
	if OS.has_environment("UI"): Game.P.settings["ui"] = float(OS.get_environment("UI")); Game.apply_ui()      # the title too, as on a phone
	M = load("res://scenes/main.tscn").instantiate()
	add_child(M)
	await w(60)
	var T: Title = M.title
	await snap("title")
	T.go("warden", false); await w(20)
	await snap("choose_warden")
	T.go("starter", false); await w(20)
	await snap("choose_beast")
	T.pick = "ignis"
	T._begin()
	await w(60)
	# a phone draws the interface larger than a desktop window of the same size does
	if get_window().size.y < 500: Game.P.settings["ui"] = float(OS.get_environment("UI")) if OS.has_environment("UI") else 1.3; Game.apply_ui(); await w(5)
	await snap("arrival")
	await tap(M.hud.size * 0.5)
	await w(40)
	var c: Vector3 = Game.world.site_pos("hearthwall")
	await snap("first_sight")
	if await hint("look"):
		var p := Vector2(M.hud.size.x * 0.7, M.hud.size.y * 0.45)
		_touch(2, p, true)
		for i in 30: p.x += 6.0 * (1 if i < 20 else -1); _drag(2, p, Vector2(6.0 if i < 20 else -6.0, 0)); await w(1)
		_touch(2, p, false)
	face(c); await w(10)
	if await hint("move"): await walk_to(M.road_point(52.0), 2.0)
	if await hint("call"):
		await tap_btn("beast")
		await w(50)
		await snap("ignis_hello")
	var elder: Villager = M.life.people.npc_elder
	await walk_to(c + Vector3(0, 0, 9), 3.0)
	await snap("village")
	await walk_to(elder.global_position, 2.4)
	if await hint("talk"):
		await tap_btn("use")
		await w(90)
		await snap("elder_offer")
		var b: Array = M.dialog.find_children("*", "Button", true, false)
		b[0].pressed.emit()
		await w(30)
	await snap("after_accept")
	# to the berries, running
	var spot: Vector3 = M.task_spot()
	print("beasts [0] berry spot at ", spot.distance_to(M.player.global_position) if spot != Vector3.INF else -1.0)
	if spot != Vector3.INF:
		# the marker leads through the gate
		var gate: Vector3 = M.via(spot)
		await walk_to(gate, 2.0, false, 600)
		await snap("through_the_gate")
		await walk_to(spot, 14.0, false, 900)
		await hint("run")
		await walk_to(spot, 1.6, true, 900, func(): return M.hud.hint == "Pick berries")
		if await hint("berry"):
			await tap_btn("use"); await w(30)      # one tap empties the bush
		await snap("gathered")
		print("beasts [0] bush %.1f m, prompt '%s'" % [Vector2(spot.x - M.player.global_position.x, spot.z - M.player.global_position.z).length(), M.hud.hint])
	# the mild beast by the road
	var road: Vector3 = M.road_point(72.0, -5.0)
	tp(road.x, road.z, 0.0); await w(20)
	await walk_to(M.road_point(50.0, -9.0), 17.0, true, 300)
	if M._friend != null and is_instance_valid(M._friend): face(M._friend.global_position); await w(8)
	await snap("beast_seen")
	if await hint("crouch"):
		await tap_btn("crouch"); await w(10)
	if M._friend != null and is_instance_valid(M._friend):
		await walk_to(M._friend.global_position, 9.0)
		face(M._friend.global_position)
		print("beasts [0] friend at ", M._friend.global_position.distance_to(M.player.global_position), " war=", M.hud._war, " berries ", Game.count(M.hud.bait_i))
		if await hint("bait"):
			await tap_btn("bait"); await w(60)
			await snap("baited")
		face(M._friend.global_position); await w(5)
		await tap_btn("lock"); await w(10)
		await snap("locked")
		if await hint("bond", 10): pass
		else:
			await hint("command")
			await tap_btn("beast"); await w(30)
			if await hint("skill"): await tap_btn("m0"); await w(30)
		if is_instance_valid(M._friend):
			M._friend.data.hp = minf(M._friend.data.hp, M._friend.max_hp() * 0.3)
		if await hint("bond", 90):
			await tap_btn("throw"); await w(45)
			await snap("throwing")
			print("beasts [0] ritual ", M.hud.bonding != null)
			if M.hud.bonding: M.hud.bonding.settle(true, M._friend.data); M.hud.bonding.phase = "end"
			await w(120)
	await snap("after_bond")
	# camp: the materials a few minutes of chopping would bring
	Game.give("wood", 12); Game.give("stone", 8)
	M.player.set_lock(null)
	var meadow: Vector3 = M.road_point(84.0, 9.0)
	tp(meadow.x, meadow.z, PI); await w(30)
	# step about until the ground will take a fire
	for i in 12:
		if M.build_spot("campfire")[1] == "": break
		tp(meadow.x + i * 3.0, meadow.z + i * 2.0, PI); await w(20)
	await w(40)
	if await hint("camp", 200):
		await tap_btn("menu"); await w(30)
		await snap("build_page")
		M.menu.toggle()
		M.build("campfire"); await w(60)
		await snap("campfire_built")
	# back to the elder with the first task done: the thanks, then the second task
	if Game.P.quests.has("m01"):
		for i in DB.quest_by_id.m01.steps.size(): Game.P.quests.m01.prog[i] = DB.quest_by_id.m01.steps[i].count
		Game.quest_changed.emit()
		var at: Vector3 = M.life.people.npc_elder.global_position
		tp(at.x, at.z + 2.0, 0.0); await w(30); await snap("return_to_elder")
		if M.hud.hint != "": await tap_btn("use"); await w(120); await snap("thanks")
		if M.dialog.visible: (M.dialog.find_children("*", "Button", true, false)[0] as Button).pressed.emit(); await w(40); await snap("after_thanks")
		if not M.dialog.visible and M.hud.hint != "": await tap_btn("use"); await w(120)
		if M.dialog.visible:
			await snap("second_offer"); (M.dialog.find_children("*", "Button", true, false)[0] as Button).pressed.emit(); await w(60)
		await snap("second_task")
		M.menu.open("Tasks"); await w(30); await snap("journal_tasks"); M.menu.toggle(); await w(10)
	# craft at the village bench, with the second task in hand
	if not Game.P.quests.has("m02"): Game.quest_start("m02")
	Game.give("fibre", 6)
	tp(c.x + 4.0, c.z + 3.0, -0.6); await w(30)
	await walk_to(c + Vector3(7, 0, -2.2), 1.2, false, 900, func(): return M.hud.hint == "Craft")
	if await hint("craft"):
		await tap_btn("use"); await w(30)
		await snap("craft_page")
		Game.craft("stone_rough")
		M.menu.toggle(); await w(20)
	# the dodge: something bolder than the first friend comes at them
	var open_ground: Vector3 = M.road_point(58.0, 4.0)
	tp(open_ground.x, open_ground.z, 0.0); await w(30)
	var bold := foe("vaultail", 4, 7.0)
	bold.state = "fight"; bold.target = M.player
	await w(20)
	bold.start_cast(bold.known()[0], func(): pass)
	bold.set_process(false)
	bold.state = "fight"; bold.target = M.player
	await w(10)
	print("beasts [0] attackers ", CombatMarks.attackers(M.player).size(), " cast ", bold._cast, " busy ", M.player.busy)
	if await hint("dodge", 500): await tap_btn("dodge"); await w(30)
	bold.queue_free(); Game.world.eco.beasts.erase(bold); M.player.set_lock(null); Game.P.hp = Game.max_hp()
	await w(60)
	var far: Vector3 = M.road_point(150.0)
	tp(far.x, far.z, 0.0); await w(40)
	if await hint("map", 100):
		await tap_btn("menu"); await w(30)
		await snap("map_page")
		M.menu.toggle()
	await w(20)
	await snap("end")
	print("beasts [0] learned: ", ", ".join(Game.P.hints.keys()))
	print("beasts [0] hinted: ", ", ".join(shown.keys()))
	get_tree().quit()
