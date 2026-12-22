extends "res://src/tools/play.gd"
## Motion proof: six frames over two seconds of the same view. scenes/gust.tscn -- outdir view[,view]
## Views are listed in VIEWS: x, z, yaw, lens height, distance, weather.
const VIEWS := {"dunes": [1080.0, 90.0, 0.6, 3.0, 9.0, "clear"], "frost": [-530.0, -955.0, 0.0, 3.0, 9.0, "snow"], "cinder": [395.0, -990.0, 0.0, 3.0, 9.0, "clear"], "ridge": [-160.0, -395.0, 0.0, 3.0, 9.0, "clear"], "meadow": [40.0, 330.0, 0.6, 3.2, 9.0, "clear"], "trees": [95.0, 260.0, -0.7, 3.0, 11.0, "clear"], "storm": [95.0, 260.0, -0.7, 3.0, 11.0, "storm"], "village": [3.0, 366.0, 0.2, 3.5, 10.0, "clear"]}
var dir := ""
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[0]
	Game.quality = 1; Game.new_profile("Aren", "ignis")
	M = load("res://scenes/main.tscn").instantiate(); add_child(M); M.start()
	Game.world.eco.set_process(false); await w(5)
	for name in a[1].split(","):
		var v: Array = VIEWS[name] if VIEWS.has(name) else []
		if v.is_empty():
			var f := name.split_floats(":"); v = [f[0], f[1], f[2], f[3] if f.size() > 3 else 3.0, f[4] if f.size() > 4 else 9.0, "clear"]
		Game.sky_test = v[5]; Wind.strength = float(Wind.WEATHER.get(v[5], 1.0))
		tp(v[0], v[1], v[2]); for b in Game.world.eco.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: Game.world.eco.beasts.erase(b); b.queue_free()
		M.hud.visible = false; await w(40)
		M.player.set_process(false); M.player.model.visible = false
		if M.player.companion: M.player.companion.visible = false; M.player.companion.set_process(false)
		var at: Vector3 = M.player.global_position; var back := Vector3(sin(float(v[2])), 0, cos(float(v[2])))
		M.player.cam.global_position = at + back * float(v[4]) + Vector3(0, float(v[3]), 0); M.player.cam.look_at(at + Vector3(0, float(v[3]) * 0.55, 0) - back * 6.0)
		var ims: Array = []
		for k in 6:
			ims.append(await grab()); ims[-1].save_jpg("%s/%s_%d.jpg" % [dir, name.replace(":", "_"), k], 0.9); await w(11)
		var cw: int = ims[0].get_width() / 2; var ch: int = ims[0].get_height() / 2; var out := Image.create(cw * 2, ch * 3, false, Image.FORMAT_RGB8)
		for k in 6: ims[k].resize(cw, ch); ims[k].convert(Image.FORMAT_RGB8); out.blit_rect(ims[k], Rect2i(0, 0, cw, ch), Vector2i((k % 2) * cw, (k / 2) * ch))
		out.save_jpg("%s/%s.jpg" % [dir, name.replace(":", "_")], 0.92)
		print("beasts [0] ", name, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " wind ", Wind.strength)
		M.player.set_process(true); M.player.model.visible = true
	get_tree().quit()
