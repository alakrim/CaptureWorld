extends "res://src/tools/play.gd"
## What feet do to each kind of ground: run, skid, land, six frames each. scenes/feet.tscn -- outdir place[,place]
const PLACES := {"path": [3.0, 420.0, 0.0, "clear"], "grass": [40.0, 330.0, 0.6, "clear"], "sand": [1080.0, 90.0, 0.6, "clear"], "snow": [-530.0, -955.0, 0.0, "clear"], "ash": [395.0, -990.0, 0.0, "clear"], "rain": [40.0, 330.0, 0.6, "rain"]}
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var dir: String = a[0]
	Game.quality = 1; Game.new_profile("Aren", "ignis")
	M = load("res://scenes/main.tscn").instantiate(); add_child(M); M.start()
	Game.world.eco.set_process(false); await w(5)
	for name in a[1].split(","):
		var v: Array = PLACES[name]
		Game.sky_test = v[3]
		tp(v[0], v[1], v[2]); for b in Game.world.eco.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: Game.world.eco.beasts.erase(b); b.queue_free()
		M.hud.visible = false; await w(40)
		if M.player.companion: M.player.companion.visible = false; M.player.companion.set_process(false)
		var P := M.player; var ims: Array = []
		# run toward the side of the view, then skid to a stop and drop from a jump
		P.stick_test = Vector2(0, -1); P.sprint = true; Game.P.stamina = 999.0
		for k in 30: await w(1); _lens(P)
		for k in 3: ims.append(await _shot(P)); await w(5)
		var ahead := Vector3(-sin(P.yaw), 0, -cos(P.yaw))
		P.stick_test = Vector2.ZERO; P.sprint = false; FX.one.skid(P.global_position, ahead, 1.0)
		for k in 6: await w(1)
		ims.append(await _shot(P)); await w(20)
		FX.one.land_puff(P.global_position, 10.0); await w(5); ims.append(await _shot(P)); await w(8); ims.append(await _shot(P))
		var cw: int = ims[0].get_width() / 2; var ch: int = ims[0].get_height() / 2; var out := Image.create(cw * 2, ch * 3, false, Image.FORMAT_RGB8)
		for k in 6: ims[k].resize(cw, ch); ims[k].convert(Image.FORMAT_RGB8); out.blit_rect(ims[k], Rect2i(0, 0, cw, ch), Vector2i((k % 2) * cw, (k / 2) * ch))
		out.save_jpg("%s/%s.jpg" % [dir, name], 0.92)
		print("beasts [0] ", name, " ground ", FX.one.ground_kind(P.global_position), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	get_tree().quit()
func _lens(P: Player) -> void:
	var side := Vector3(cos(P.yaw), 0, -sin(P.yaw)); var at := P.global_position
	P.cam.global_position = at + side * 5.0 + Vector3(0, 2.4, 0); P.cam.look_at(at + Vector3(0, 0.6, 0))
func _shot(P: Player) -> Image:
	_lens(P); return await grab()
