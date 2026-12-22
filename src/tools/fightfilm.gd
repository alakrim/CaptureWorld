extends "res://src/tools/play.gd"
## A fight at phone size, a picture every four frames: scenes/fightfilm.tscn -- outdir [capture]
var dir := ""
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[0]; seed(7)
	Game.quality = 1; Game.render_scale = 0.8
	M = load("res://scenes/main.tscn").instantiate(); Game.new_profile("Aren", "ignis"); add_child(M); M.start(); await w(3)
	Game.P.settings["ui"] = float(OS.get_environment("UI")) if OS.has_environment("UI") else 1.3; Game.apply_ui()
	Game.P.settings["hints"] = false; Game.P.clock = 0.40; Game.P.weather = "clear"; Game.sky_test = "clear"
	var E = Game.world.eco; E.set_process(false); E.rng.seed = 7
	Game.P.party[0] = Rules.new_beast("ignis", 14); Game.P.party[0].bond = 60.0
	tp(95.0, 260.0, -0.7); for b in E.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: E.beasts.erase(b); b.queue_free()
	for id in DB.order: Game.P.seen[id] = true
	M.summon(); await w(30)
	var f := foe("flora_grazor", 14, 8.0, 1.0); f.yaw = M.player.cam_yaw + PI * 0.8; await w(3); M.player.set_lock(f); M.order_toggle()
	var c: Beast = M.player.companion
	if a.size() > 1 and a[1] == "mock": await mock(f, c)
	elif a.size() > 1:
		# the capture: a tired foe, the throw, and the ritual as it runs
		f.data.hp = f.max_hp() * 0.2; f.stagger = 30.0; Game.P.inv["stone_rough"] = 5; await w(20)
		M.throw_stone("stone_rough")
		for k in 24:
			await w(6); await snap(k)
			if M.hud.bonding and M.hud.bonding.phase == "pulse" and M.hud.bonding.ring <= Bonding.MARK + 0.06: M.hud.bonding.tap(); await w(2); await snap(100 + k)
			if not is_instance_valid(M.hud.bonding): break
	else:
		await w(40)
		for k in 36:
			if not is_instance_valid(f) or f.dead: break
			c.data.hp = c.max_hp(); f.data.hp = maxf(f.data.hp, f.max_hp() * 0.6)
			await w(4); await snap(k)
			print("beasts [0] %02d foe cast %.2f %s | ours cast %.2f %s | hp %.0f %.0f" % [k, f._cast, f.cast_move if f._cast > 0.0 else "-", c._cast, c.cast_move if c._cast > 0.0 else "-", f.data.hp, c.data.hp])
	get_tree().quit()
## The same moment through the game's lens and through proposed ones (nothing in player.gd is changed).
func mock(f: Beast, c: Beast) -> void:
	await w(50); c.data.hp = c.max_hp()
	var P := M.player; var cam := P.cam
	tall("now", f, c); await snap(0)
	P.set_process(false)
	var n := 1
	for v in [[50.0, 40.0, 18.0, 0.0], [20.0, 40.0, 18.0, 1.0]]:     # degrees off the line, field of view, dip, 1 = across the pair
		var wp := P.global_position; var mid := (c.global_position + f.global_position) * 0.5
		var axis := Vector3(f.global_position.x - wp.x, 0, f.global_position.z - wp.z).normalized()
		var span := Vector2(f.global_position.x - c.global_position.x, f.global_position.z - c.global_position.z).length() + f.model.radius() + c.model.radius()
		var look := wp.lerp(mid, 0.66) + Vector3(0, 1.0, 0)
		var back := (-axis).rotated(Vector3.UP, deg_to_rad(v[0]))
		if v[3] > 0.0:      # square to the two fighters, on the Warden's side, leaning v[0] degrees toward them
			var line := Vector3(f.global_position.x - c.global_position.x, 0, f.global_position.z - c.global_position.z).normalized(); var sq := line.cross(Vector3.UP)
			if sq.dot(wp - mid) < 0.0: sq = -sq
			var lean := sq.signed_angle_to((wp - mid).slide(Vector3.UP).normalized(), Vector3.UP); back = sq.rotated(Vector3.UP, clampf(lean, -deg_to_rad(v[0]), deg_to_rad(v[0]))); look = mid.lerp(wp, 0.3) + Vector3(0, 1.0, 0)
		var d := clampf(3.0 + 0.8 * span + f.model.crown() * 0.8, 5.0, 10.0)
		cam.fov = v[1]; cam.global_position = look + back * d * cos(deg_to_rad(v[2])) + Vector3(0, d * sin(deg_to_rad(v[2])), 0); cam.look_at(look)
		print("beasts [0] mock ", n, " dist %.1f span %.1f" % [d, span])
		tall("mock%d" % n, f, c); await w(1); cam.global_position = look + back * d * cos(deg_to_rad(v[2])) + Vector3(0, d * sin(deg_to_rad(v[2])), 0); cam.look_at(look); await snap(n); n += 1
func tall(name: String, f: Beast, c: Beast) -> void:
	var cam := M.player.cam; var out := ""
	for q in [[f.global_position, f.model.crown()], [c.global_position, c.model.crown()], [M.player.global_position, 1.75]]:
		out += " %.0f" % absf(cam.unproject_position(q[0]).y - cam.unproject_position(q[0] + Vector3(0, q[1], 0)).y) 
	print("beasts [0] ", name, " heights (foe, ours, warden) in ui units:", out, " of ", get_viewport().get_visible_rect().size.y)

func snap(k: int) -> void:
	var im := await grab(); im.save_jpg("%s/f%03d.jpg" % [dir, k], 0.92)
