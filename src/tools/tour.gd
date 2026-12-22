extends "res://src/tools/play.gd"
## The first hour, moment by moment, as a player meets it: scenes/tour.tscn -- outdir [step,step,...]
## Every step is photographed in order, so what looks unfinished can be seen and fixed.
var dir := ""
var want: PackedStringArray = []
var n := 0

func snap(name: String) -> void:
	n += 1
	var im := await grab()
	im.save_jpg("%s/%02d_%s.jpg" % [dir, n, name], 0.92)
	print("beasts [0] ", n, " ", name)

func quiet() -> void:
	M.hud._banner.queue.clear()
	M.hud._banner.cur = {}
	M.hud._banner.visible = false
	M.hud.banner_t = 0.0

func calm(at: Vector2, yaw: float) -> void:
	if M.menu.visible: M.menu.toggle()
	M.dialog.close()
	M.player.busy = false
	M.hud.visible = true
	var E: Ecosystem = Game.world.eco
	for i in range(E.beasts.size() - 1, -1, -1):
		var b = E.beasts[i]
		if not is_instance_valid(b): E.beasts.remove_at(i)
		elif b.kind == Beast.WILD: E.beasts.remove_at(i); b.queue_free()
	M.player.set_lock(null)
	quiet()
	tp(at.x, at.y, yaw)
	await w(20)

# the nearest thing of a kind to gather
func find(types: Array, from: Vector2) -> Dictionary:
	var best := {}
	var bd := 1e9
	for q in Game.world.props_around(Vector3(from.x, 0, from.y), 120.0):
		if not q.type in types: continue
		var d: float = Vector2(q.pos.x - from.x, q.pos.z - from.y).length()
		if d < bd: bd = d; best = q
	return best

func walk_up(q: Dictionary, gap := 1.0) -> void:
	var r: float = float(World.RADII.get(q.type, 0.4)) * q.scale + gap
	var yaw := 0.7
	await calm(Vector2(q.pos.x + sin(yaw) * r, q.pos.z + cos(yaw) * r), yaw)

# Twelve pictures over three seconds of one villager from the side, to catch sliding feet and loose tools.
func strip(who: Villager, name: String, side: float) -> void:
	var cam := Camera3D.new(); cam.fov = 17.0; add_child(cam); cam.make_current()
	var sheet: Image
	for i in 12:
		var at := who.global_position
		var across := Basis(Vector3.UP, who.yaw + side) * Vector3(0, 0, -9.4)
		cam.global_position = at + across + Vector3(0, 2.2, 0)
		cam.look_at(at + Vector3(0, 0.95, 0))
		var im := await grab()
		var cell := im.get_region(Rect2i(im.get_width() / 2 - 180, im.get_height() / 2 - 250, 360, 500))
		if sheet == null: sheet = Image.create_empty(360 * 6, 500 * 2, false, cell.get_format())
		sheet.blit_rect(cell, Rect2i(0, 0, 360, 500), Vector2i((i % 6) * 360, (i / 6) * 500))
		await w(5)
	sheet.save_jpg("%s/%s.jpg" % [dir, name], 0.92)
	cam.queue_free()
	M.player.cam.make_current()

func film() -> void:
	var c: Vector3 = Game.world.site_pos("hearthwall")
	Game.P.day = 2
	Game.P.clock = 0.36
	await calm(Vector2(c.x, c.z + 30.0), 0.0)
	M.hud.visible = false
	await w(10)
	var L: VillageLife = M.life
	var spots := {"npc_elder": Vector2(4.6, 9.4), "npc_smith": Vector2(-7.2, 3.6), "npc_scout": VillageLife.ring(96, 34.5), "npc_healer": Vector2(-12.0, -7.9)}
	for id in spots:
		var v: Villager = L.people[id]
		var back: Vector3 = v.global_position
		v.work = L.plan(id, "forenoon").work
		await w(20)
		await strip(v, id.trim_prefix("npc_") + "_work", 1.2)
		v.route = [L.ground(spots[id] + Vector2(7.0, 1.0))]
		await w(25)
		await strip(v, id.trim_prefix("npc_") + "_walk", PI * 0.5)
		v.route = [back]
		await w(10)
		await strip(v, id.trim_prefix("npc_") + "_turn", 0.4)
	Game.P.clock = 0.0
	await w(2)
	Game.P.clock = 0.2705
	await w(200)
	var n: Villager = L._carter.node
	await strip(n, "carter_walk", PI * 0.5)

# The work spots themselves, and the carter on the road.
func film_work() -> void:
	var c: Vector3 = Game.world.site_pos("hearthwall")
	Game.P.day = 2
	for v in [["npc_smith", 0.36, "smith_anvil", -1.3], ["npc_healer", 0.36, "healer_herbs", 1.5], ["npc_healer", 0.63, "healer_bench", 1.5], ["npc_elder", 0.27, "elder_feed", 1.2]]:
		Game.P.clock = 0.0
		await w(2)
		Game.P.clock = v[1]
		await calm(Vector2(c.x, c.z + 30.0), 0.0)
		M.hud.visible = false
		await w(40)
		await strip(M.life.people[v[0]], v[2], v[3])
	Game.P.clock = 0.0
	await w(2)
	Game.P.clock = 0.2705
	await w(240)
	await strip(M.life._carter.node, "carter_walk", PI * 0.5)

func wants(k: String) -> bool:
	return want.is_empty() or k in want

# A fight begun with a tree between lens and foe.
func trunk(from: Vector2) -> void:
	var q := find(["oak", "birch", "pine"], from)
	if q.is_empty(): return
	await calm(Vector2(q.pos.x + 1.0, q.pos.z + 4.0), 0.0)
	M.player.cam_yaw = atan2(M.player.global_position.x - q.pos.x, M.player.global_position.z - q.pos.z)
	var p: Vector3 = M.player.global_position
	var away: Vector3 = Vector3(q.pos.x - p.x, 0, q.pos.z - p.z).normalized()
	var f: Beast = Game.world.eco.spawn("flora_grazor", 8, q.pos + away * 4.0, 0)
	f.set_process(false)
	M.player.swing = 0.0
	await w(6)
	await snap("trunk_before")
	M.player.set_lock(f)
	await w(20)
	await snap("trunk_locked")
	await w(40)
	await snap("trunk_later")
	print("beasts [0] swing ", M.player.swing, " pull ", M.player.pull)
	M.player.set_lock(null)
	f.queue_free(); Game.world.eco.beasts.erase(f)

# Companion and a land beast out of their depth.
func afloat(id: String, lv: int) -> void:
	var W: World = Game.world
	Game.P.party[0] = Rules.new_beast(id, lv)
	var sp := Vector2.ZERO
	for r in range(0, 400, 4):
		for k in 16:
			var q2 := Vector2(-690 + cos(k * 0.39) * r, 330 + sin(k * 0.39) * r)
			if sp == Vector2.ZERO and W.height_at(q2.x, q2.y) < -3.0: sp = q2
	await calm(sp, 0.4)
	M.player.global_position.y = -0.9
	var f: Beast = W.eco.spawn("flora_grazor", 8, M.player.global_position + foe_at(8.0, 2.5), 0)
	f.set_process(true)
	M.player.companion.global_position = M.player.global_position + foe_at(5.0, -2.5)
	await w(40)
	await snap("afloat_" + id)
	f.queue_free(); W.eco.beasts.erase(f)

# Thirty fights begun among trees: how often is the foe (or the Warden) out of the middle 70 % of the
# width, or behind a trunk or rock, for more than half a second at a stretch?
func lens_check() -> void:
	var W: World = Game.world
	var r := RandomNumberGenerator.new()
	r.seed = 7
	var out := 0
	var covered := 0
	var total := 0
	var shots := 0
	while total < 30:
		var from := Vector2(r.randf_range(-250, 330), r.randf_range(-100, 420))
		var trees := W.props_around(Vector3(from.x, 0, from.y), 25.0).filter(func(q): return q.type in ["oak", "birch", "pine", "giant"])
		if trees.is_empty(): continue
		var t: Dictionary = trees[r.randi() % trees.size()]
		var a := r.randf() * TAU
		var me := Vector2(t.pos.x, t.pos.z) + Vector2(cos(a), sin(a)) * r.randf_range(2.0, 6.0)
		var there := me + Vector2.from_angle(r.randf() * TAU) * r.randf_range(5.0, 11.0)
		if W.height_at(me.x, me.y) < 0.3 or W.height_at(there.x, there.y) < 0.3: continue
		total += 1
		await calm(me, r.randf() * TAU)
		var f: Beast = W.eco.spawn("flora_grazor", 8, Vector3(there.x, W.height_at(there.x, there.y), there.y), 0)
		f.set_process(false)
		M.player.set_lock(f)
		var away := 0
		var behind := 0
		var worst_away := 0
		var worst_behind := 0
		for k in 90:
			await w(1)
			if k < 12: continue                      # the turn towards a new foe
			var cam: Camera3D = M.player.cam
			var width := get_viewport().get_visible_rect().size.x
			var ok := true
			for p in [f.mid(), M.player.global_position + Vector3(0, 1.2, 0)]:
				var x := cam.unproject_position(p).x / width
				if cam.is_position_behind(p) or x < 0.15 or x > 0.85: ok = false
			away = 0 if ok else away + 1
			var things := Lens.blockers(M.player.global_position, 24.0)
			behind = behind + 1 if Lens.hidden(cam.global_position, f.mid(), things) else 0
			worst_away = maxi(worst_away, away)
			worst_behind = maxi(worst_behind, behind)
		if worst_away > 15: out += 1
		if worst_behind > 15: covered += 1
		if (worst_away > 15 or worst_behind > 15 or total % 6 == 0) and shots < 9:
			shots += 1
			await snap("lens_%02d%s%s" % [total, "_out" if worst_away > 15 else "", "_behind" if worst_behind > 15 else ""])
		M.player.set_lock(null)
		f.queue_free()
		W.eco.beasts.erase(f)
	print("beasts [0] of ", total, " fights: out of the middle ", out, " (", out * 100 / total, " %), behind trunk or rock ", covered, " (", covered * 100 / total, " %, thinned by the shader)")

# One fight, photographed as it unfolds.
func duel(name: String, at: Vector2, who: Array, echo := false) -> void:
	await calm(at, -0.7)
	Game.P.hp = Game.max_hp()
	if name == "swim": M.player.global_position.y = -0.9
	Game.P.party[0].hp = Rules.stat(Game.P.party[0], "hp")
	M.summon()
	await w(20)
	var foes := []
	for q in who:
		var f: Beast = Game.world.eco.spawn(q[0], q[1], M.player.global_position + (foe_at(q[2], q[3])), 0, echo)
		foes.append(f)
	await w(10)
	M.player.set_lock(foes[0])
	M.order_toggle()
	for f in foes:
		f.target = M.player.companion if f == foes[0] else M.player
		f.state = "fight"
		f.enraged = 60.0
	var at_frame := 0
	for t in [8, 26, 44, 66, 100]:
		await w(t - at_frame)
		at_frame = t
		Game.P.hp = Game.max_hp()
		if M.player.companion: M.player.companion.data.hp = M.player.companion.max_hp()
		await snap("%s_%03d" % [name, t])
	foes[0].data.hp = 1.0
	foes[0].hit(5.0, M.player.companion)
	await w(30)
	await snap(name + "_won")
	for f in foes:
		if is_instance_valid(f) and not f.dead: f.queue_free(); Game.world.eco.beasts.erase(f)

func foe_at(d: float, side: float) -> Vector3:
	var f := Vector3(-sin(M.player.cam_yaw), 0, -cos(M.player.cam_yaw))
	return f * d + f.cross(Vector3.UP) * side

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	dir = a[0]
	if a.size() > 1: want = a[1].replace("\\", "").split(",")
	Game.quality = 1
	M = load("res://scenes/main.tscn").instantiate()
	Game.new_profile("Aren", "ignis")
	if OS.has_environment("UI"): Game.P.settings["ui"] = float(OS.get_environment("UI"))
	M.set_script(load("res://src/main.gd"))
	add_child(M)
	M.start()
	Game.P.clock = 0.40
	Game.P.weather = "clear"
	Game.world.eco.set_process(false)
	await w(30)
	var c: Vector3 = Game.world.site_pos("hearthwall")
	var elder: Vector3 = M.npcs[0].pos
	if wants("talk"):
		await calm(Vector2(c.x, c.z + 14.0), 0.0)
		await w(60)
		await snap("first_view")
		await calm(Vector2(elder.x + 0.6, elder.z + 2.2), 0.1)
		await snap("elder_prompt")
		M.interact()
		await w(50)
		await snap("elder_offer")
		var b: Array = M.dialog.find_children("*", "Button", true, false)
		if not b.is_empty(): b[0].pressed.emit()
		await w(8)
		await snap("accepted")
		await w(70)
		await snap("tracking")
	if wants("walk"):
		if Game.P.quests.is_empty(): Game.quest_start("m01")
		await calm(Vector2(c.x + 8.0, c.z - 46.0), 0.4)
		await snap("to_marker")
	if wants("gather"):
		var q := find(["bush", "fern", "reeds"], Vector2(c.x + 30.0, c.z - 70.0))
		await walk_up(q, 0.9)
		await snap("plant_prompt")
		M.interact()
		await w(5)
		await snap("plant_swing")
		await w(8)
		await snap("plant_after")
		q = find(["rock", "rock_s", "rock_b", "boulder", "rocks"], Vector2(c.x - 30.0, c.z - 70.0))
		if q.is_empty(): q = find(World.HARVEST.keys().filter(func(k): return k.begins_with("rock")), Vector2(c.x, c.z - 60.0))
		await walk_up(q, 0.9)
		M.interact()
		await w(9)
		await snap("stone_swing")
		for i in 3: await w(30); M.interact()
		await w(10)
		await snap("stone_after")
	if wants("wild"):
		await calm(Vector2(95, 260), -0.7)
		var f := foe("flora_grazor", 4, 13.0, 2.0)
		f.set_process(false)
		f.model.pose = "graze"
		f.yaw = M.player.cam_yaw + 1.9
		f.model.rotation.y = f.yaw
		for k in 30: f.model.animate(0.05)
		await w(20)
		await snap("wild_seen")
		M.player.set_lock(f)
		await w(30)
		await snap("wild_locked")
		Game.P.inv["sweet_berry"] = 3
		M.throw_bait("sweet_berry")
		await w(30)
		await snap("lure")
		f.data.hp *= 0.25
		Game.P.inv["stone_rough"] = 5
		quiet()
		M.throw_stone("stone_rough")
		await w(14)
		await snap("throw")
		await w(40)
		await snap("ritual")
		await tap_ring()
		await snap("ritual_tap")
		var bd: Bonding = M.hud.bonding
		bd.phase = "end"
		bd.settle(false, bd.beast.data)
		await w(14)
		await snap("broke_free")
		await w(100)
		f.dead = false
		f.bonding = false
		M.player.set_lock(f)
		quiet()
		M.throw_stone("stone_rough")
		await w(60)
		bd = M.hud.bonding
		bd.phase = "end"
		bd.settle(true, bd.beast.data)
		await w(20)
		await snap("bond_won")
		await w(60)
		await snap("bond_after")
		await w(110)
		await snap("bond_settled")
		M.menu.open("Beasts")
		M.menu._sel = Game.P.party[-1].uid
		M.menu.show_tab("Beasts")
		await w(20)
		await snap("new_companion")
	if wants("level"):
		await calm(Vector2(95, 260), -0.7)
		await w(60)
		Game.gain_xp(200)
		await w(30)
		await snap("level_up")
		await w(150)
		var me: Dictionary = Game.active_beast()
		me.level = 24
		me.bond = 80.0
		Game.gain_beast_xp(me, 100000)
		await w(30)
		await snap("beast_grew")
		await w(200)
		M.menu.open("Beasts")
		M.menu._sel = me.uid
		M.menu.show_tab("Beasts")
		await w(20)
		await snap("evolution_offer")
	if wants("craft"):
		for k in ["wood", "stone", "fiber", "sweet_berry", "soft_fur", "cloth", "ingot"]:
			if DB.items.has(k): Game.P.inv[k] = 40
		await calm(Vector2(c.x + 7.0, c.z - 1.8), 0.0)
		await snap("bench_prompt")
		M.interact()
		await w(20)
		await snap("craft_menu")
		Game.P.inv["wood"] = 40
		M.menu._item = "warm_cloak"
		M.menu.show_tab("Craft")
		await w(4)
		var made := Game.craft("warm_cloak")
		print("beasts [0] crafted ", made)
		M.menu.again()
		await w(6)
		await snap("crafted")
		if M.menu.visible: M.menu.toggle()
		await w(12)
		await snap("craft_blow")
		await w(22)
		await snap("craft_blow2")
	if wants("camp"):
		for k in ["wood", "stone", "fiber", "cloth", "ingot"]:
			if DB.items.has(k): Game.P.inv[k] = 60
		await calm(Vector2(95, 262), -0.7)
		quiet()
		M.build("campfire")
		await w(6)
		await snap("placed_fire")
		await w(40)
		M.player.yaw += 1.4
		M.build("tent")
		await w(30)
		await snap("placed_tent")
		await w(200)
		await snap("camp_quiet")
		var s: Dictionary = M.built.filter(func(x): return x.data.id == "campfire" and x.node != null)[-1]
		tp(s.data.x + sin(-0.7) * 2.2, s.data.z + cos(-0.7) * 2.2, -0.7)
		await w(30)
		await snap("camp_prompt")
		M.interact()
		await w(40)
		await snap("camp_dialog")
		Game.P.clock = 0.90
		M.dialog.close()
		M.player.busy = false
		M.hud.visible = true
		await w(30)
		await snap("night_camp")
		M._rest(s.data)
		await w(20)
		await snap("rested")
	if wants("night"):
		Game.P.clock = 0.92
		await calm(Vector2(c.x + 4.0, c.z + 16.0), 0.2)
		await w(30)
		await snap("night_village")
		await calm(Vector2(95, 260), -0.7)
		var f2 := foe("flora_grazor", 6, 10.0, 1.0)
		f2.set_process(false)
		M.player.set_lock(f2)
		await w(30)
		await snap("night_fight")
		Game.P.clock = 0.40
	if wants("ride"):
		await calm(Vector2(40, 250), 0.4)
		Game.P.party[0] = Rules.new_beast("ignirath", 40)
		Game.P.party[0].bond = 80.0
		Game.P.active = 0
		Game.P.inv["saddle"] = 1
		M.summon()
		await w(10)
		await snap("ride_ready")
		M.player.toggle_ride()
		M.player.stick_test = Vector2(0, -1)
		await w(40)
		await snap("riding")
		M.player.stick_test = Vector2.ZERO
		M.player.toggle_ride()
	if wants("fly"):
		Game.P.inv["glider"] = 1
		await calm(Vector2(40, 330), 0.6)
		M.player.global_position.y += 30.0
		M.player.grounded = false
		M.player.gliding = true
		M.player.jump_held = true
		M.player.cam.global_position = M.player.global_position
		M.player.stick_test = Vector2(0, -1)
		await w(30)
		await snap("gliding")
		M.player.stick_test = Vector2.ZERO
		M.player.gliding = false
		M.player.jump_held = false
	if wants("swim"):
		var W: World = Game.world
		var sp := Vector2.ZERO
		for r in range(0, 400, 6):
			for k in 16:
				var q2 := Vector2(-690 + cos(k * 0.39) * r, 330 + sin(k * 0.39) * r)
				if sp == Vector2.ZERO and W.height_at(q2.x, q2.y) < -2.2: sp = q2
		await calm(sp, 0.4)
		M.player.global_position.y = -0.9
		M.player.stick_test = Vector2(0, -1)
		await w(40)
		await snap("swimming")
		M.player.stick_test = Vector2.ZERO
	if wants("storm"):
		await calm(Vector2(95, 260), -0.7)
		for t in range(0, 400):
			Game.P.day = t / 10
			Game.P.clock = 0.30 + 0.04 * (t % 10)
			if Game.weather_in("verdant_vale") in ["storm", "rain"]: break
		await w(90)
		await snap("storm")
		Game.P.clock = 0.40
	if wants("faint"):
		await calm(Vector2(95, 260), -0.7)
		M.player.take_hit(9999.0, null, true)
		await w(20)
		await snap("fallen")
		await w(75)
		await snap("waking")
		await w(60)
		await snap("woke")
	if wants("map"):
		await calm(Vector2(c.x, c.z + 14.0), 0.0)
		M.menu.open("Map")
		await w(20)
		await snap("map")
		if M.menu.visible: M.menu.toggle()
	if wants("friend"):
		await calm(Vector2(c.x + 1.0, c.z + 14.0), 0.0)
		var rp := RemotePlayer.new()
		rp.nick = "Brisa"
		rp.peer = 2
		Game.world.add_child(rp)
		var at: Vector3 = M.player.global_position + Vector3(0.9, 0, -3.0)
		rp.global_position = at
		rp.net_p = at
		rp.net_yaw = PI
		await w(20)
		await snap("friend")
	if wants("hud"):
		await calm(Vector2(95, 260), -0.7)
		Game.P.hp = Game.max_hp()
		await w(10)
		await snap("calm")
		await w(200)
		await snap("calm_rested")
		var f := foe("flora_grazor", 14, 11.0, 1.5)
		f.set_process(false)
		await w(10)
		await snap("wild_near")
		M.player.set_lock(f)
		await w(8)
		await snap("locked_quarter_second")
		await w(30)
		await snap("locked")
		tp(f.global_position.x + 3.4, f.global_position.z + 3.0, 0.85)
		M.player.set_lock(f)
		await w(30)
		await snap("close_big")
		M.hud._strip.open = true
		await w(4)
		await snap("strip_open")
		Game.P.hp = Game.max_hp() * 0.55
		M.player.set_lock(null)
		await w(20)
		await snap("hurt_no_lock")
		Game.P.hp = Game.max_hp()
	if wants("fight"):
		Game.P.party[0] = Rules.new_beast("ignis", 24)
		Game.P.active = 0
		for who in [["ignis", 12], ["ignirath", 40]]:
			await afloat(who[0], who[1])
		await duel("large", Vector2(95, 260), [["gravemaul", 20, 9.0, 1.0]])
		await duel("flyer", Vector2(95, 260), [["skirlamar", 20, 10.0, 2.0]])
		var W: World = Game.world
		var sp := Vector2.ZERO
		for r in range(0, 400, 4):
			for k in 16:
				var q2 := Vector2(-690 + cos(k * 0.39) * r, 330 + sin(k * 0.39) * r)
				if sp == Vector2.ZERO and W.height_at(q2.x, q2.y) < -2.6: sp = q2
		await duel("swim", sp, [["grimharn", 20, 8.0, 1.0]])
		await duel("echo", Vector2(95, 260), [["forgrun", 24, 10.0, 1.0]], true)
		await duel("two", Vector2(95, 260), [["flora_grazor", 18, 8.0, 3.0], ["flora_grazor", 18, 8.0, -3.0]])
		await trunk(Vector2(95, 260))
		await duel("behind", Vector2(95, 260), [["flora_grazor", 18, 8.0, 0.0], ["marauk", 18, -9.0, 2.0]])
	if wants("lens"):
		await lens_check()
	if wants("carter"):
		Game.P.day = 2
		Game.P.clock = 0.40
		Game.P.biomes["whisperwood"] = true
		for k in ["wood", "stone", "fibre", "sweet_berry", "raw_meat"]: Game.P.inv[k] = 20
		await calm(Vector2(c.x - 3.0, c.z + 15.5), 0.55)
		await w(30)
		await snap("carter_arrives")
		tp(c.x - 5.0, c.z + 12.6, 0.3)
		await w(20)
		await snap("carter_prompt")
		M.interact()
		await w(60)
		await snap("carter_talk")
		var b: Array = M.dialog.find_children("*", "Button", true, false)
		b[0].pressed.emit()
		await w(20)
		await snap("barter")
		Trade.take(Trade.offers(2)[0])
		M.menu.again()
		await w(20)
		await snap("barter_done")
		if M.menu.visible: M.menu.toggle()
		Game.P.clock = 0.80
		await w(20)
		await snap("carter_gone")
		Game.P.clock = 0.40
	if wants("keyhints"):
		await calm(Vector2(0, 58.0), 0.0)
		var h: HintView = M.hud.hints
		for dev in ["keys", "pad"]:
			h.device = dev; h.looked = 0.0; Game.P.hints = {}
			await w(20); await snap(dev + "_look")
			Guide.did("look"); await w(20); await snap(dev + "_move")
			Guide.did("move"); M.player.companion.queue_free(); M.player.companion = null
			await w(20); await snap(dev + "_call")
			M._call_out(); await w(20)
	if wants("day"):
		Game.P.day = 2
		var look := func(from: Vector2, to: Vector2, frames: int, shot: String) -> void:
			await calm(Vector2(c.x, c.z) + from, atan2(from.x - to.x, from.y - to.y))
			await w(frames)
			M.hud.visible = false
			await w(2)
			await snap(shot)
			M.hud.visible = true
		var views := [["hens", 0.27, Vector2(8.6, 13.6), Vector2(5.4, 9.8)], ["forge", 0.36, Vector2(-4.6, 8.2), Vector2(-8.2, 3.6)], ["herbs", 0.36, Vector2(-8.0, -3.6), Vector2(-12.5, -8.5)], ["midday", 0.50, Vector2(1.0, 7.0), Vector2(0.0, 0.0)], ["snail", 0.64, Vector2(-2.0, -7.0), Vector2(-5.0, -2.8)], ["dusk", 0.775, Vector2(-5.0, 4.5), Vector2(0.5, -0.5)]]
		for v in views:
			Game.P.clock = 0.0
			await w(2)
			Game.P.clock = v[1]
			await look.call(v[2], v[3], 50, "day_" + v[0])
		Game.P.clock = 0.90
		var door := VillageLife.door("npc_elder", -0.1)
		var out := VillageLife.house_dir(VillageLife.HOMES["npc_elder"])
		tp(c.x + door.x - out.x * 0.6, c.z + door.y - out.y * 0.6, atan2(-out.x, -out.y))
		await w(30)
		await snap("night_door")
		M.interact()
		await w(60)
		await snap("night_knock")
		if M.dialog.visible:
			var b: Array = M.dialog.find_children("*", "Button", true, false)
			b[0].pressed.emit()
		var g: float = M.life._gate()
		var road := Vector2.from_angle(g)
		var side := Vector2(-road.y, road.x)
		Game.P.clock = 0.0
		await w(2)
		Game.P.clock = 0.2705
		await look.call(road * 27.0 + side * 3.5, road * 37.0, 150, "cart_coming")
		await look.call(road * 14.0 + side * 6.0, road * 22.0, 150, "cart_near")
		Game.P.clock = 0.775
		await look.call(road * 12.0 + side * 5.0, road * 19.0, 200, "cart_leaving")
		Game.P.clock = 0.36
		Game.sky_test = "rain"
		await calm(Vector2(c.x - 4.0, c.z + 9.0), 0.7)
		await w(90)
		await snap("day_rain")
		Game.sky_test = ""
	if "film" in want:
		await film()
	if "film2" in want:
		await film_work()
	if wants("rename"):
		M.menu.open("Beasts")
		M.menu._sel = Game.P.party[0].uid
		M.menu.show_tab("Beasts")
		await w(20)
		await snap("beast_page")
		M.menu._renaming = M.menu._sel
		M.menu._draft = "Cinder"
		M.menu.again()
		await w(10)
		await snap("renaming")
		Game.rename(Game.P.party[0], "Cinder")
		M.menu._renaming = ""
		M.menu.again()
		await w(10)
		await snap("renamed")
		M.menu.toggle()
		await w(20)
		await snap("renamed_hud")
	get_tree().quit()
