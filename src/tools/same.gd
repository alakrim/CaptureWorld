extends "res://src/tools/play.gd"
## Fixed views with the clock and the wind stopped, so that two states of the game can be laid over each other: six places by
## day, three at night, two caves and one fight. run by tools/same.sh; args: folder. VIEWS=name,name picks some.
const VIEWS := [
	["village", 3.0, 392.0, 0.0, 0.40], ["lantern", 628.0, 520.0, 0.0, 0.40], ["wood", 600.0, 420.0, 0.0, 0.40], ["border", -144.0, -128.0, 0.0, 0.40], ["amber", 121.0, 1122.0, 3.14, 0.40], ["frost", -480.0, -900.0, 0.6, 0.40],
	["village_night", 3.0, 392.0, 0.0, 0.93], ["lantern_night", 628.0, 520.0, 0.0, 0.93], ["amber_night", 121.0, 1122.0, 3.14, 0.93],
	["cellar", "cave_millcellar", 0.4, 0.0, 0.40], ["deepwell", "cave_deepwell", 0.4, 0.0, 0.40], ["fight", 95.0, 260.0, -0.7, 0.40], ["herd", 95.0, 260.0, -0.7, 0.40]]
func _ready() -> void:
	var out: String = OS.get_cmdline_user_args()[0]; var only: PackedStringArray = OS.get_environment("VIEWS").split(",", false)
	Game.quality = int(OS.get_environment("QUALITY")) if OS.has_environment("QUALITY") else 1
	if OS.get_environment("TOUCH") != "0": Input.emulate_touch_from_mouse = true      # the phone's buttons are part of the picture
	for v in VIEWS:
		if not only.is_empty() and not v[0] in only: continue
		await view(v, out)
	get_tree().quit()
## Every view starts from a fresh game, so that none depends on the ones before it.
func view(v: Array, out: String) -> void:
	_beat = 0; Engine.time_scale = 1.0; seed(12345)
	# nothing may hang on how busy the machine is: no sounds (they draw random numbers by what still plays), no easing of the sharpness
	Sfx._on = false; Sfx.process_mode = Node.PROCESS_MODE_DISABLED; Game._fps_t = -1e9; Game.render_scale = 1.0; get_viewport().scaling_3d_scale = 1.0; Game.sky_test = "clear"
	M = load("res://scenes/main.tscn").instantiate(); Game.new_profile("Aren", "ignis"); add_child(M); M.start(); await w(2)
	Game.P.hints = {"move": true, "look": true, "jump": true, "run": true}; M.hud.hints.visible = false; M.hud._still = -1000.0      # the buttons stay lit
	var eco: Ecosystem = Game.world.eco; eco.set_process(false); eco.rng.seed = 12345
	for b in eco.beasts.duplicate(): if b.kind == Beast.WILD: eco.beasts.erase(b); b.queue_free()
	Game.P.clock = v[4]; Game.P.weather = "clear"; Game.P.inv.merge({"warm_cloak": 1, "cool_wrap": 1, "fen_mask": 1})
	var x: float; var z: float; var yaw := float(v[3])
	if v[1] is String:
		var c: Dictionary = Caves.by_id(v[1]); var p := Caves.place(c, v[2], 5.0); x = p.x; z = p.z
	else: x = v[1]; z = v[2]
	seed(12345); tp(x, z, yaw); M.player.cam_pitch = -0.12      # the title and the first spawns have drawn their own numbers: start them over
	if v[0] == "fight":
		await w(30); seed(99)
		for q in [["flora_grazor", 9.0, 1.0], ["flora_grazor", 6.0, -3.0]]:
			var f := foe(q[0], 14, q[1], q[2]); f.yaw = M.player.cam_yaw + PI * 0.8; f.set_process(false); f.state = "fight"; f.target = M.player
			if M.player.lock == null: M.player.set_lock(f)
			else: f.cast_move = f.data.moves[0]; f._cast = float(DB.moves[f.cast_move].windup) * 0.5
	if v[0] == "herd":      # the same kind at several distances: the far shapes and what goes with them
		seed(99)
		for q in [[11.0, -3.0], [16.0, 2.0], [24.0, -2.0], [35.0, 5.0], [46.0, -4.0]]:
			var f := foe("flora_grazor", 14, q[0], q[1]); f.yaw = M.player.cam_yaw + PI * 0.7; f.set_process(false)
	for k in 150:      # the numbers are dealt afresh each frame, so that one extra draw somewhere does not shift all that follow
		seed(1000 + k); await w(1); Game.P.clock = v[4]
	Game.world.meadow.visible = Game.world.meadow.visible and OS.get_environment("GRASS") != "0"
	# hold everything still: no time for the shaders, one wind, nothing drifting about
	for n in Game.world.get_children(): if n is Ambience or n is WindLines: n.visible = false
	for n in M.find_children("*", "CPUParticles3D", true, false) + Game.world.find_children("*", "CPUParticles3D", true, false): n.visible = false
	M.process_mode = Node.PROCESS_MODE_DISABLED; Engine.time_scale = 0.0
	RenderingServer.global_shader_parameter_set("wind", 1.0); RenderingServer.global_shader_parameter_set("wind_dir", Vector2(0.88, 0.48))
	RenderingServer.global_shader_parameter_set("wind_off", Vector2.ZERO); RenderingServer.global_shader_parameter_set("cloud_off", Vector2.ZERO)
	await grab(); await grab(); var im: Image = await grab()
	RenderingServer.render_loop_enabled = false; _beat = 0
	im.save_png("%s/%s.png" % [out, v[0]])
	print("beasts %s draws %d tris %d touch %s" % [v[0], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), Game.touch()])
	M.queue_free(); M = null; Game.world = null
	for i in 3: await get_tree().process_frame
