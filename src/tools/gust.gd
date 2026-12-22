extends "res://src/tools/play.gd"
## Motion proof: six frames over two seconds of the same view. scenes/gust.tscn -- outdir view[,view]
## Views are listed in VIEWS: x, z, yaw, lens height, distance, weather.
const VIEWS := {"dunes": [1080.0, 90.0, 0.6, 3.0, 9.0, "clear"], "frost": [-530.0, -955.0, 0.0, 3.0, 9.0, "snow"], "cinder": [395.0, -990.0, 0.0, 3.0, 9.0, "clear"], "ridge": [-160.0, -395.0, 0.0, 3.0, 9.0, "clear"], "meadow": [40.0, 330.0, 0.6, 3.2, 9.0, "clear"], "trees": [95.0, 260.0, -0.7, 3.0, 11.0, "clear"], "storm": [95.0, 260.0, -0.7, 3.0, 11.0, "storm"], "village": [3.0, 366.0, 0.2, 3.5, 10.0, "clear"]}
var dir := ""
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[0]
	Game.quality = int(OS.get_environment("QUALITY")) if OS.has_environment("QUALITY") else 1; Game.new_profile("Aren", "ignis")
	if OS.has_environment("PHONE"): Game.render_scale = [0.62, 0.8, 1.0][Game.quality]      # as a touch screen renders
	M = load("res://scenes/main.tscn").instantiate(); add_child(M); M.start()
	Game.world.eco.set_process(false); await w(5)
	for name in a[1].split(","):
		if name == "reeds": await reeds(); continue
		if name == "cloud": await clouds(); continue
		if name.begins_with("herd_"): await herd(name.substr(5)); continue
		if name.begins_with("run_"): await sprint(name.substr(4)); continue
		if name.begins_with("oak"): await oak(float(name.substr(3))); continue
		var v: Array = VIEWS[name] if VIEWS.has(name) else []
		if name == "lake": v = lake()
		if name == "wetpath": var r: Vector3 = M.road_point(30.0); var d: Vector3 = (M.road_point(40.0) - M.road_point(28.0)).slide(Vector3.UP).normalized(); v = [r.x, r.z, atan2(-d.x, -d.z), 2.6, 6.0, "rain"]
		if v.is_empty():
			var f := name.split_floats(":"); v = [f[0], f[1], f[2], f[3] if f.size() > 3 else 3.0, f[4] if f.size() > 4 else 9.0, "clear"]
		Game.sky_test = v[5]; Wind.strength = float(Wind.WEATHER.get(v[5], 1.0))
		tp(v[0], v[1], v[2]); for b in Game.world.eco.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: Game.world.eco.beasts.erase(b); b.queue_free()
		M.hud.visible = false; await w(40)
		if v[5] in ["rain", "storm"]: Game.world._wet = 1.0       # the ground takes ten seconds to soak; the film starts soaked
		M.player.set_process(false); M.player.model.visible = false
		if M.player.companion: M.player.companion.visible = false; M.player.companion.set_process(false)
		var at: Vector3 = M.player.global_position; var back := Vector3(sin(float(v[2])), 0, cos(float(v[2])))
		M.player.cam.global_position = at + back * float(v[4]) + Vector3(0, float(v[3]), 0); M.player.cam.look_at(at + Vector3(0, float(v[3]) * 0.55, 0) - back * 6.0)
		var ims: Array = []
		for k in 6:
			ims.append(await grab()); ims[-1].save_jpg("%s/%s_%d.jpg" % [dir, name.replace(":", "_"), k], 0.9); await run(8)
		var cw: int = ims[0].get_width() / 2; var ch: int = ims[0].get_height() / 2; var out := Image.create(cw * 2, ch * 3, false, Image.FORMAT_RGB8)
		for k in 6: ims[k].resize(cw, ch); ims[k].convert(Image.FORMAT_RGB8); out.blit_rect(ims[k], Rect2i(0, 0, cw, ch), Vector2i((k % 2) * cw, (k / 2) * ch))
		out.save_jpg("%s/%s.jpg" % [dir, name.replace(":", "_")], 0.92)
		print("beasts [0] ", name, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " wind ", Wind.strength)
		M.player.set_process(true); M.player.model.visible = true
	get_tree().quit()

## Frames that are really drawn: the shaders' clock only runs while something is rendered.
func run(n: int) -> void:
	RenderingServer.render_loop_enabled = true
	for i in n: _beat = Time.get_ticks_msec(); await get_tree().process_frame

## A shore looking out over the first broad water east of the lakes' heart.
func lake() -> Array:
	for r in range(20, 500, 6):
		for k in 24:
			var at := Vector2(-850, 250) + Vector2.from_angle(k * TAU / 24.0) * r
			if Game.world.height_at(at.x, at.y) < -1.5 and Game.world.height_at(at.x - 25.0, at.y) < -1.0 and Game.world.height_at(at.x - 12.0, at.y) < -1.0:
				return [at.x, at.y, PI * 0.5, 9.0, 10.0, "clear"]
	return [-850.0, 250.0, 0.0, 9.0, 10.0, "clear"]

## The nearest reeds, with water behind them.
func reeds() -> void:
	var list: Array = []
	for r in [Vector3(-690, 0, 330), Vector3(170, 0, 170), Vector3(-1090, 0, 100)]:
		for q in Game.world.props_around(r, 160.0): if q.type == "reeds": list.append(q.pos)
		if not list.is_empty(): break
	var at: Vector3 = list[0]; Game.sky_test = "clear"; tp(at.x + 6.0, at.z + 4.0, 0.0); M.hud.visible = false; await w(20)
	M.player.cam_yaw = atan2(6.0, 4.0); M.player.cam_pitch = -0.3; await w(90)
	if M.player.companion: M.player.companion.visible = false; M.player.companion.set_process(false)
	await run(30)
	var amb: Array = Game.world.get_children().filter(func(n): return n.get_script() and n.get_script().resource_path.ends_with("ambience.gd"))
	if amb: print("beasts [0] biome ", Game.biome, " weather ", Game.world.weather, " reeds ", amb[0]._reeds.size(), " visible ", amb[0]._mi.visible, " darts ", amb[0]._darts.map(func(f): return f.p - M.player.global_position))
	var ims: Array = []
	for k in 6:
		ims.append(await grab()); ims[-1].save_jpg("%s/reeds_%d.jpg" % [dir, k], 0.9); await run(10)
	var cw: int = ims[0].get_width() / 2; var ch: int = ims[0].get_height() / 2; var out := Image.create(cw * 2, ch * 3, false, Image.FORMAT_RGB8)
	for k in 6: ims[k].resize(cw, ch); ims[k].convert(Image.FORMAT_RGB8); out.blit_rect(ims[k], Rect2i(0, 0, cw, ch), Vector2i((k % 2) * cw, (k / 2) * ch))
	out.save_jpg("%s/reeds.jpg" % dir, 0.92)
	print("beasts [0] reeds at ", at)

## A sprint seen from the side, six frames a fifth of a second apart, on the named ground.
const GROUNDS := {"path": [40.0, 340.0, 0.6], "grass": [3.0, 430.0, 0.0], "sand": [1080.0, 90.0, 0.6], "ash": [395.0, -975.0, 0.0], "snow": [-530.0, -940.0, 0.0], "wood": [710.0, 540.0, 0.0]}
func sprint(name: String) -> void:
	var v: Array = GROUNDS[name.get_slice("_", 0)] if GROUNDS.has(name.get_slice("_", 0)) else land("hollow_deep"); Game.sky_test = "clear"
	var close := name.ends_with("_close"); Game.sky_test = "snow" if name.begins_with("snow") else "clear"
	tp(v[0], v[1], v[2]); for b in Game.world.eco.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: Game.world.eco.beasts.erase(b); b.queue_free()
	M.hud.visible = false; await w(40)
	var P := M.player
	if name.ends_with("_ride"):
		Game.P.party[0] = Rules.new_beast("ignirath", 30); Game.P.party[0].bond = 60.0; Game.P.inv["saddle"] = 1; M.summon(); await w(10); P.toggle_ride()
	elif P.companion: P.companion.visible = false; P.companion.set_process(false)
	P.stick_test = Vector2(0, -1); P.sprint = true; var ims: Array = []
	var lens := func(): var side := Vector3(cos(P.yaw), 0, -sin(P.yaw)); var back := Vector3(sin(P.yaw), 0, cos(P.yaw)); var at := P.global_position; P.cam.global_position = at + (side * 2.4 + back * 1.6 + Vector3(0, 1.3, 0) if close else side * 6.0 + back * 3.5 + Vector3(0, 3.0, 0)); P.cam.look_at(at + back * 1.2 + Vector3(0, 0.6, 0))
	for k in 36: Game.P.stamina = 999.0; lens.call(); await run(1)
	for k in 6:
		lens.call(); ims.append(await grab()); ims[-1].save_jpg("%s/run_%s_%d.jpg" % [dir, name, k], 0.9)
		for j in 4: Game.P.stamina = 999.0; lens.call(); await run(1)
	P.stick_test = Vector2.ZERO; P.sprint = false
	var rode := P.riding
	if rode: P.toggle_ride()
	var cw: int = ims[0].get_width() / 2; var ch: int = ims[0].get_height() / 2; var out := Image.create(cw * 2, ch * 3, false, Image.FORMAT_RGB8)
	for k in 6: ims[k].resize(cw, ch); ims[k].convert(Image.FORMAT_RGB8); out.blit_rect(ims[k], Rect2i(0, 0, cw, ch), Vector2i((k % 2) * cw, (k / 2) * ch))
	out.save_jpg("%s/run_%s.jpg" % [dir, name], 0.92)
	print("beasts [0] run ", name, " ground ", FX.one.ground_kind(P.global_position), " speed %.1f riding %s" % [P.speed_now, rode])

## The first ground of a country, looked for in rings from the middle of the island.
func land(biome: String) -> Array:
	for r in range(100, 1500, 20):
		for k in 48:
			var q := Vector2.from_angle(k * TAU / 48.0) * r
			if Game.world.biome_at(q.x, q.y) == biome and Game.world.height_at(q.x, q.y) > 1.0 and absf(Game.world.height_at(q.x + 12.0, q.y) - Game.world.height_at(q.x, q.y)) < 1.5: return [q.x, q.y, -PI * 0.5]
	return [0.0, 0.0, 0.0]

## Three wild beasts put to flight across the view, to see what their feet throw up and leave.
func herd(ground: String) -> void:
	var v: Array
	if ground == "road":      # the worn road out of the village, the herd running along it
		var r: Vector3 = M.road_point(34.0); var d: Vector3 = (M.road_point(40.0) - M.road_point(28.0)).slide(Vector3.UP).normalized(); v = [r.x, r.z, atan2(-d.z, d.x)]
	else: v = GROUNDS[ground]
	Game.sky_test = "snow" if ground == "snow" else "clear"; tp(v[0], v[1], v[2]); M.hud.visible = false; await w(20)
	var P := M.player; P.set_process(false)
	if P.companion: P.companion.visible = false; P.companion.set_process(false)
	var at: Vector3 = P.global_position; var back := Vector3(sin(float(v[2])), 0, cos(float(v[2]))); var side := Vector3(back.z, 0, -back.x)
	var all: Array = []
	for i in 3:
		var b: Beast = Game.world.eco.spawn(["sowkin", "ewerlin", "bramlet"][i], 8, at - back * (4.0 + i * 2.0) - side * (7.0 - i)); if b == null: continue
		b.state = "flee"; b.target = P; b._st = 99.0; b.hunger = 0.0; all.append(b)
	P.global_position = at - back * 6.0 - side * 14.0; P.model.visible = false
	P.cam.global_position = at + back * 5.0 + Vector3(0, 4.0, 0); P.cam.look_at(at - back * 7.0 + side * 2.0)
	var ims: Array = []
	for k in 6:
		await run(8); ims.append(await grab()); ims[-1].save_jpg("%s/herd_%s_%d.jpg" % [dir, ground, k], 0.9)
		for b in all: if is_instance_valid(b): print("beasts [0] herd ", k, " ", b.data.id, " on ", FX.one.ground_kind(b.global_position), " worn %.2f speed %.1f size %.2f" % [Game.world.trodden(b.global_position.x, b.global_position.z), b.model.speed, b.model.size])
	sheet(ims, "herd_" + ground)
	for b in all: Game.world.eco.beasts.erase(b); b.queue_free()
	P.model.visible = true; P.set_process(true)
	print("beasts [0] herd ", ground, " ", all.size())

## Cloud shadows: the same hills, the wind run on by twelve seconds between frames.
func clouds() -> void:
	Game.sky_test = "clear"; tp(40.0, 330.0, 0.6); M.hud.visible = false; await w(20)
	var P := M.player; P.set_process(false); P.model.visible = false
	if P.companion: P.companion.visible = false
	var at: Vector3 = P.global_position; P.cam.global_position = at + Vector3(0, 45.0, 0); P.cam.look_at(at + Vector3(-90, 0, -120))
	await w(10)
	var ims: Array = []
	for k in 6:
		ims.append(await grab()); ims[-1].save_jpg("%s/cloud_%d.jpg" % [dir, k], 0.9); Wind.advance(12.0, Game.P.clock, "clear", at); await run(1)
	sheet(ims, "cloud")
	P.model.visible = true; P.set_process(true)
	print("beasts [0] cloud ", Wind.clouds)

func sheet(ims: Array, name: String) -> void:
	var cw: int = ims[0].get_width() / 2; var ch: int = ims[0].get_height() / 2; var out := Image.create(cw * 2, ch * 3, false, Image.FORMAT_RGB8)
	for k in 6: var im: Image = ims[k].duplicate(); im.resize(cw, ch); im.convert(Image.FORMAT_RGB8); out.blit_rect(im, Rect2i(0, 0, cw, ch), Vector2i((k % 2) * cw, (k / 2) * ch))
	out.save_jpg("%s/%s.jpg" % [dir, name], 0.92)

## A player standing still before a tree, through the game's own lens: eight frames over four seconds.
func oak(dist: float) -> void:
	var from := Vector3(95.0, 0, 260.0); var tree := Vector3.ZERO; var best := 1e9
	for q in Game.world.props_around(from, 90.0):
		if q.type != "oak": continue
		# one with open ground on the side it is looked at from
		var near: int = Game.world.props_around(q.pos + Vector3(0, 0, minf(dist, 14.0) * 0.7), minf(dist, 14.0) * 0.45).filter(func(o): return o.i != q.i and Game.world.RADII.has(o.type) and o.type != "berrybush").size()
		var d: float = (q.pos as Vector3).distance_to(from) + near * 40.0
		if d < best: best = d; tree = q.pos
	tp(tree.x, tree.z + dist, 0.0); Game.sky_test = "clear"; Wind.strength = 1.0; M.player.cam_pitch = 0.04
	for b in Game.world.eco.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: Game.world.eco.beasts.erase(b); b.queue_free()
	M.hud.visible = false; await w(60)
	var ims: Array = []
	for k in 8:
		ims.append(await grab()); ims[-1].save_jpg("%s/oak%d_%d.jpg" % [dir, int(dist), k], 0.9); await run(13)
	var cw: int = ims[0].get_width() / 2; var ch: int = ims[0].get_height() / 2; var out := Image.create(cw * 2, ch * 4, false, Image.FORMAT_RGB8)
	for k in 8: ims[k].resize(cw, ch); ims[k].convert(Image.FORMAT_RGB8); out.blit_rect(ims[k], Rect2i(0, 0, cw, ch), Vector2i((k % 2) * cw, (k / 2) * ch))
	out.save_jpg("%s/oak%d.jpg" % [dir, int(dist)], 0.92)
	print("beasts [0] oak at ", tree, " ", dist, " m")
