class_name Bench extends CanvasLayer
## The benchmark: thirteen short scenes, from a quiet meadow to three foes in a storm, measured on the device it runs on. After
## them the wood once more, each time with something left out: what then runs faster is what holds the device back.
## Started from the settings, or with `-- --bench` (also `--bench=meadow,city`). It plays in a borrowed journey; the real
## one is saved before and comes back after. The results stay in user://bench.json, the last ten runs of them.

const FILE := "user://bench.json"
const SCENES := [
	{"id": "meadow", "name": "Meadow in the morning", "kind": "Calm", "at": [40, 250], "yaw": 0.4, "clock": 0.36, "do": "walk"},
	{"id": "sea", "name": "Looking out to sea", "kind": "Calm", "at": [100, 1200], "yaw": 2.6, "clock": 0.45, "do": "turn"},
	{"id": "lake", "name": "By the lakes at night", "kind": "Calm", "at": [-440, 300], "yaw": 1.2, "clock": 0.92, "do": "turn"},
	{"id": "cave", "name": "Under the ground", "kind": "Calm", "cave": "cave_cistern", "clock": 0.40, "do": "turn"},
	{"id": "village", "name": "Hearthwall", "kind": "Normal", "at": [3, 380], "yaw": 0.0, "clock": 0.50, "do": "turn"},
	{"id": "wood", "name": "Deep in the wood", "kind": "Normal", "at": [600, 420], "yaw": 0.0, "clock": 0.42, "do": "walk"},
	{"id": "ride", "name": "At a gallop across the land", "kind": "Normal", "at": [60, 250], "yaw": -0.9, "clock": 0.44, "do": "ride", "mount": "flora_grazor"},
	{"id": "fly", "name": "On the wing", "kind": "Normal", "at": [-300, 120], "yaw": 0.3, "clock": 0.40, "do": "ride", "mount": "aerovane", "up": 34.0},
	{"id": "herd", "name": "A meadow full of beasts", "kind": "Busy", "at": [95, 260], "yaw": -0.7, "clock": 0.40, "do": "turn", "beasts": 14},
	{"id": "city", "name": "Amberquay at noon", "kind": "Busy", "at": [121, 1122], "yaw": 3.14, "clock": 0.50, "do": "turn"},
	{"id": "rain", "name": "Lanternford, night and rain", "kind": "Busy", "at": [628, 520], "yaw": 0.0, "clock": 0.90, "weather": "rain", "do": "turn"},
	{"id": "fight", "name": "Three foes at once", "kind": "Busy", "at": [95, 260], "yaw": -0.7, "clock": 0.40, "do": "fight", "foes": ["ignavarr", "flora_grazor", "amphorel"]},
	{"id": "storm", "name": "Three foes in a storm", "kind": "Busy", "at": [330, -420], "yaw": 0.6, "clock": 0.86, "weather": "storm", "do": "fight", "foes": ["vantorix", "fulmigor", "aerovane"]},
]
const LEFT_OUT := [      # id, what the page calls it
	["", "As it is"], ["scale", "Half the sharpness"], ["grass", "Without grass"], ["shadow", "Without shadows"], ["hud", "Without the interface"], ["beasts", "Without beasts"], ["order", "Land painted first"], ["cap", "Held at 30 a second"]]
static var wanted := false          # the next start of the game is a run
static var only: Array = []         # just these scenes
static var seconds := 8.0           # how long each one is measured
static var _before := {}            # the profile it stands in for
static var result := {}             # the run just ended, for the page to show

var main: Main
var _k := -1
var _t := 0.0
var _phase := "wait"                # wait, settle, run
var _runs: Array = []
var _list: Array = []
var _last := 0
var _frames := PackedFloat32Array()
var _script := 0.0
var _late := 0.0                    # what scripts have left for the end of the frame
var _wait := 0.0                    # handing the picture over: the graphics chip or the screen is not ready yet
var _chip := 0.0                    # between a finished frame and the start of the next: on a phone the picture is handed over there, so this is the chip still at work, or the screen's beat
var _slept := 0                     # when the last frame was finished
var _parts := [0.0, 0.0, 0.0, 0.0, 0.0]  # the same five of the frame that is running: scripts, late, drawing, waiting, chip
var _mark := 0
var _stops: Array = []              # frames that stood out, and what took them so long
var _nodes := 0
var _rode := true
var _saved := {}                    # what a trial has switched off
var _draw := 0.0
var _gpu := 0.0
var _tris := 0
var _tris_top := 0
var _draws := 0
var _draws_top := 0
var _arrive := 0.0                  # the longest frame while the place was coming in
var _begun := 0
var _face: Control
var _stop := Rect2()
var _foes: Array = []
var _dry := false                   # tools/bench.sh, on a machine without a graphics card: nothing is drawn while a scene comes in

# ---- before and after ----
static func ask(tree: SceneTree) -> void:
	if Net.online: Net.leave()
	if Game.world and Game.world.main and Game.world.main.player: Game.save()
	_before = Game.P.duplicate(true); wanted = true; tree.paused = false; tree.reload_current_scene()

## Called by the main scene as it starts: the borrowed journey.
static func borrow() -> void:
	Game.testing = true; var S: Dictionary = Game.P.settings.duplicate(true)
	if _before.is_empty(): _before = Game.P.duplicate(true)
	Game.new_profile("Warden", ""); Game.P.settings = S; Game.P.settings.hints = false; Game.P.level = 40; Game.P.inv["saddle"] = 1
	Game.P.party.append(_beast("ignirath")); Game.P.done = ["m01"]; seed(20260)

static func _beast(id: String) -> Dictionary:
	var b := Rules.new_beast(id, 40); b.bond = 80.0; return b

static func _hand_back() -> void:
	Game.testing = false; Game.sky_test = ""; Game.P = _before; _before = {}

func _ready() -> void:
	layer = 60; process_mode = Node.PROCESS_MODE_ALWAYS; process_priority = -1000
	if OS.has_environment("BENCH_SECONDS"): _dry = true; seconds = float(OS.get_environment("BENCH_SECONDS")); Land.it.sharp = 0.25
	var wood: Dictionary = scene("wood"); var out: Array = []
	for q in LEFT_OUT: out.append({"id": "wood_" + (q[0] if q[0] != "" else "all"), "name": q[1], "kind": "The wood", "at": wood.at, "yaw": wood.yaw, "clock": wood.clock, "do": "turn", "out": q[0]})
	_list = (SCENES + out).filter(func(s): return only.is_empty() or s.id in only or s.has("out") and "wood_" in only)
	var late := Late.new(); late.of = self; add_child(late); _warm = Warmup.begin(self, main.W.airs())      # else the scenes would show the building of shaders
	_face = Control.new(); _face.set_anchors_preset(Control.PRESET_FULL_RECT); _face.mouse_filter = Control.MOUSE_FILTER_STOP; _face.draw.connect(_paint); add_child(_face)
	if not _dry: Land.it.sharp = Game.SHARP[Game.quality] if Game.touch() else 1.0      # always the same, whatever the play before has turned it down to: or two runs could not be compared
	for v in _views(): RenderingServer.viewport_set_measure_render_time(v, true)
	RenderingServer.frame_pre_draw.connect(_before_draw); RenderingServer.frame_post_draw.connect(_after_draw); get_tree().physics_frame.connect(_woke); get_tree().process_frame.connect(_woke); Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)      # where the device lets us, past the pace of its screen
	DisplayServer.screen_set_keep_on(true); _begun = Time.get_ticks_msec()

var _warm: Warmup
## Runs after every other script of the frame, so that the time between is theirs.
class Late extends Node:
	var of: Bench
	func _ready() -> void: process_mode = Node.PROCESS_MODE_ALWAYS; process_priority = 100000
	func _process(_dt: float) -> void:
		of._mark = Time.get_ticks_usec(); of._parts[0] = (of._mark - of._last) / 1000.0

## The island and what lies over it are two pictures.
func _views() -> Array: return [Land.it.view.get_viewport_rid(), get_viewport().get_viewport_rid()]
func _before_draw() -> void:
	var now := Time.get_ticks_usec(); _parts[1] = (now - _mark) / 1000.0; _mark = now
func _after_draw() -> void:
	var all := (Time.get_ticks_usec() - _mark) / 1000.0; var ours := RenderingServer.get_frame_setup_time_cpu(); for v in _views(): ours += RenderingServer.viewport_get_measured_render_time_cpu(v)
	_parts[2] = minf(all, ours); _parts[3] = all - _parts[2]; _slept = Time.get_ticks_usec()
func _woke() -> void:
	if _slept > 0: _parts[4] = (Time.get_ticks_usec() - _slept) / 1000.0; _slept = 0

func _input(e: InputEvent) -> void:
	var press: bool = e is InputEventScreenTouch and e.pressed or e is InputEventMouseButton and e.pressed
	if press and _stop.has_point(_face.get_global_transform_with_canvas().affine_inverse() * e.position) or e.is_action_pressed("ui_cancel"): _end(false)
	get_viewport().set_input_as_handled()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST: _end(false)

# ---- the run ----
func _process(dt: float) -> void:
	if main == null or main.player == null: return
	var now := Time.get_ticks_usec(); var ms := (now - _last) / 1000.0; var first := _last == 0; _last = now; _t += dt
	if first: return
	match _phase:
		"wait": if _t > 0.6 and (not is_instance_valid(_warm) or _warm.done): _next()
		"settle":
			_hold(dt); _arrive = maxf(_arrive, ms)
			if _dry: RenderingServer.render_loop_enabled = _t > 1.7
			if _t > 1.8 and _t > 0.0: _phase = "run"; _t = 0.0; _clear()
		"run":
			var R := RenderingServer
			_frames.append(ms); _script += _parts[0]; _late += _parts[1]; _draw += _parts[2]; _wait += _parts[3]; _chip += _parts[4]; for v in _views(): _gpu += R.viewport_get_measured_render_time_gpu(v)
			var p := R.get_rendering_info(R.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME); var d := R.get_rendering_info(R.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
			_tris += p; _tris_top = maxi(_tris_top, p); _draws += d; _draws_top = maxi(_draws_top, d); _hold(dt)
			var nodes := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
			if ms > 50.0 and _frames.size() > 1: _stops.append([snappedf(_t, 0.1), roundi(ms), roundi(_parts[0]), roundi(_parts[1]), roundi(_parts[2]), roundi(_parts[3]), nodes - _nodes, roundi(_parts[4])])
			_nodes = nodes
			if _t >= (seconds if not _list[_k].has("out") else minf(seconds, 5.0)): _note(); _next()
	_face.queue_redraw()

func _clear() -> void:
	_frames.clear(); _stops = []; _rode = true; _late = 0.0; _wait = 0.0; _chip = 0.0; _nodes = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)); _script = 0.0; _draw = 0.0; _gpu = 0.0; _tris = 0; _tris_top = 0; _draws = 0; _draws_top = 0

## Sets the next scene up.
func _next() -> void:
	_put_back(); _k += 1; _phase = "settle"; _t = 0.0; _arrive = 0.0
	if _k >= _list.size(): _end(true); return
	var s: Dictionary = _list[_k]; var W: World = main.W; var pl := main.player
	if _dry: print("[bench] ", s.id)
	for f in _foes: if is_instance_valid(f): W.eco.beasts.erase(f); f.queue_free()
	_foes.clear(); pl.set_lock(null); pl.drive = Vector2.ZERO; pl.dismount(); pl.jump_held = false
	Game.P.clock = float(s.clock); Game.sky_test = str(s.get("weather", "clear")); Game.P.hp = 100.0; Game.P.stamina = 100.0
	Game.P.party[0] = _beast(str(s.get("mount", "ignirath")))
	var x: float; var z: float; var yaw: float
	if s.has("cave"):
		var c := Caves.by_id(s.cave); var q := Caves.place(c, c.heart[0], c.heart[1]); x = q.x; z = q.z; yaw = 0.0; main.caves._busy = 0.0
	else: x = float(s.at[0]); z = float(s.at[1]); yaw = float(s.yaw)
	pl.global_position = Vector3(x, W.height_at(x, z), z); pl.vel = Vector3.ZERO; pl.vy = 0.0; pl.cam_yaw = yaw; pl.yaw = yaw; pl.cam_pitch = -0.12; pl.cam.global_position = pl.global_position
	W.update_focus(pl.global_position); main.caves._follow(); main.summon()
	if s.has("out"): _leave_out(str(s.out))
	for i in int(s.get("beasts", 0)): W.eco.try_spawn(pl.global_position, true)
	var ahead := Vector3(-sin(yaw), 0, -cos(yaw)); var i := 0
	for id in s.get("foes", []):
		var f: Beast = W.eco.spawn(id, 36, pl.global_position + ahead * (8.0 + i) + ahead.cross(Vector3.UP) * (i - 1) * 5.0); _foes.append(f); i += 1

## The wood with one thing less.
func _leave_out(what: String) -> void:
	var W: World = main.W; var at := main.player.global_position
	# the same ten beasts each time, and no others, so that the runs can be held against each other
	_saved.beasts = W.eco.quiet; W.eco.quiet = true
	for b in W.eco.beasts: if is_instance_valid(b) and b.kind == Beast.WILD: b.queue_free()
	if what != "beasts": for i in 10: var way := Vector3.FORWARD.rotated(Vector3.UP, i * TAU / 10.0) * (14.0 + 3.0 * (i % 5)); W.eco.spawn(["bramlet", "jerrik", "sootick", "ignis", "flora_grazor"][i % 5], 12, at + way)
	match what:
		"scale": _saved.scale = Land.it.sharp; Land.it.sharp *= 0.5
		"grass": if W.meadow: _saved.grass = W.meadow.visible; W.meadow.visible = false
		"shadow": _saved.shadow = W.sun.shadow_enabled; W.sun.shadow_enabled = false
		"hud": _saved.hud = true; main.hud.visible = false; main.hud.process_mode = Node.PROCESS_MODE_DISABLED
		"order": _saved.order = 1; for m in W._soils.values(): m.render_priority = 0
		"cap": _saved.cap = true; Engine.max_fps = 30
func _put_back() -> void:
	var W: World = main.W
	if _saved.has("scale"): Land.it.sharp = _saved.scale
	if _saved.has("grass"): W.meadow.visible = _saved.grass
	if _saved.has("shadow"): W.sun.shadow_enabled = _saved.shadow
	if _saved.has("hud"): main.hud.visible = true; main.hud.process_mode = Node.PROCESS_MODE_INHERIT
	if _saved.has("beasts"): W.eco.quiet = _saved.beasts
	if _saved.has("order"): for m in W._soils.values(): m.render_priority = _saved.order
	if _saved.has("cap"): Engine.max_fps = 0
	_saved = {}

## Keeps the scene going whatever the frame rate: the lens turns, the Warden walks, nobody falls.
func _hold(dt: float) -> void:
	var s: Dictionary = _list[_k]; var pl := main.player; Game.P.hp = 100.0; Game.P.stamina = 100.0; Game.P.food = 100.0; Game.P.clock = float(s.clock)
	match str(s.do):
		"turn": if _phase == "run": pl.cam_yaw += dt * TAU / seconds
		"walk": pl.drive = Vector2(0, -1); pl.sprint = false
		"ride":
			# into the saddle on the ground, then up: nobody mounts in mid-air
			if not pl.riding and _t > 0.4:
				pl.grounded = true; pl.toggle_ride()
				if pl.riding and s.has("up"): pl.global_position.y += float(s.up); pl.vy = 0.0; pl.grounded = false
			if _phase == "run" and not pl.riding: _rode = false
			pl.drive = Vector2(0, -1); pl.sprint = true; pl.jump_held = s.has("up") and pl.global_position.y < main.W.height_at(pl.global_position.x, pl.global_position.z) + float(s.up)
		"fight":
			var c: Beast = pl.companion
			for f in _foes:
				if not is_instance_valid(f) or f.dead: continue
				f.data.hp = f.max_hp()
				if f.state != "fight": f._engage(c if c and is_instance_valid(c) and f != _foes[0] else pl)
			if c and is_instance_valid(c) and not c.dead:
				c.data.hp = c.max_hp()
				if c.order_target == null and is_instance_valid(_foes[0]): pl.set_lock(_foes[0]); c.order_target = _foes[0]; c.target = _foes[0]; c.state = "fight"
			if _phase == "run": pl.cam_yaw += dt * 0.12

func _note() -> void:
	var n := maxi(1, _frames.size()); var f := Array(_frames); f.sort(); var sum := 0.0
	for x in f: sum += x
	var few := maxi(1, int(n * 0.01)); var slow := 0.0
	for i in few: slow += f[n - 1 - i]
	var s: Dictionary = _list[_k]; var here := main.player.global_position; var near := func(q): return is_instance_valid(q) and q.global_position.distance_to(here) < 60.0
	_runs.append({"id": s.id, "fps": n * 1000.0 / sum, "low": few * 1000.0 / slow, "worst": f[-1], "hitch": f.filter(func(x): return x > 50.0 and x > sum / n * 2.5).size(),
		"script": _script / n, "late": _late / n, "wait": _wait / n, "chip": _chip / n, "why": _stops.filter(func(q): return q[1] > sum / n * 2.5).slice(0, 6), "rode": _rode, "alive": main.W.eco.beasts.filter(func(q): return is_instance_valid(q)).size(), "draw": _draw / n, "gpu": _gpu / n, "tris": _tris / n, "tris_top": _tris_top, "draws": _draws / n, "draws_top": _draws_top, "arrive": _arrive,
		"beasts": main.W.eco.beasts.filter(near).size(), "people": main.npcs.filter(func(e): return near.call(e.node)).size(),
		"mem": OS.get_static_memory_usage() / 1e6, "video": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6})

func _end(whole: bool) -> void:
	if _phase == "over": return
	_put_back(); RenderingServer.frame_pre_draw.disconnect(_before_draw); RenderingServer.frame_post_draw.disconnect(_after_draw); get_tree().physics_frame.disconnect(_woke); get_tree().process_frame.disconnect(_woke); Game.apply_fps()
	if _dry: print("[bench] over")
	_phase = "over"; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED); DisplayServer.screen_set_keep_on(false)
	for v in _views(): RenderingServer.viewport_set_measure_render_time(v, false)
	var px := get_window().size; var hz := DisplayServer.screen_get_refresh_rate()
	result = {} if _runs.is_empty() else {"when": Time.get_datetime_string_from_system(false, true).left(16), "whole": whole, "runs": _runs, "quality": Game.quality, "scale": Land.it.sharp,
		"device": device(), "chip": RenderingServer.get_video_adapter_name(), "screen": "%d×%d" % [int(px.x), int(px.y)], "hz": roundf(hz) if hz > 0.0 and hz < 1000.0 else 0.0, "build": ProjectSettings.get_setting("application/config/version", "")}
	Land.it.sharp = Game.render_scale
	if not result.is_empty(): _keep()
	_hand_back()
	if "--bench-print" in OS.get_cmdline_user_args(): print(words(result)); get_tree().quit(); return
	get_tree().reload_current_scene()

# ---- what is kept ----
static func device() -> String:
	var m := OS.get_model_name(); return (m if m != "GenericDevice" else OS.get_name()) + ", %d cores" % OS.get_processor_count()
static func kept() -> Array:
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
	return v if v is Array else []
static func _keep() -> void:
	var all := kept(); all.append(result); var f := FileAccess.open(FILE, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(all.slice(-10)))
static func scene(id: String) -> Dictionary:
	for s in SCENES: if s.id == id: return s
	for q in LEFT_OUT: if id == "wood_" + (q[0] if q[0] != "" else "all"): return {"id": id, "name": q[1], "kind": "The wood"}
	return {}
static func thousands(n: float) -> String: return "%dk" % roundi(n / 1000.0) if n < 1e6 else "%.1fM" % (n / 1e6)
static func num(ms: float) -> String: return "%.1f" % ms if ms > 0.0 else "–"

## The run as plain text, to paste into a message.
static func words(r: Dictionary) -> String:
	if r.is_empty(): return "no run"
	var o := "CaptureWorld benchmark %s, build %s\n%s · %s · screen %s at %d Hz · detail %s, sharpness %d%%\n" % [r.when, r.build, r.device, r.chip, r.screen, int(r.hz), ["low", "medium", "high"][int(r.quality)], roundi(r.scale * 100)]
	o += "%-28s %5s %5s %7s %5s %7s %6s %6s %6s %6s %7s %6s %6s %6s %4s\n" % ["scene", "fps", "1%low", "slowest", "stops", "script", "late", "draw", "wait", "chip", "tris", "calls", "arrive", "beasts", "ppl"]
	for q in r.runs:
		if str(q.id) == "wood_all": o += "the wood, turning, with something left out:\n"
		o += "%-28s %5d %5d %5dms %5d %5sms %4sms %4sms %4sms %4sms %7s %6d %4dms %6s %4d%s\n" % [scene(q.id).get("name", q.id), roundi(q.fps), roundi(q.low), roundi(q.worst), int(q.hitch), num(q.script), num(q.get("late", 0.0)), num(q.draw), num(q.get("wait", 0.0)), num(q.get("chip", 0.0)), thousands(q.tris), int(q.draws), roundi(q.arrive), "%d/%d" % [int(q.beasts), int(q.get("alive", q.beasts))], int(q.people), "" if q.get("rode", true) else "  did not ride: does not count"]
	for q in r.runs: for w in q.get("why", []): o += "stop: %s, %.1f s in, %d ms: script %d, late %d, draw %d, wait %d, chip %d, nodes %+d\n" % [scene(q.id).get("name", q.id), w[0], int(w[1]), int(w[2]), int(w[3]), int(w[4]), int(w[5]), int(w[7]) if w.size() > 7 else 0, int(w[6])]
	if r.runs.any(func(q): return float(q.gpu) > 0.0): o += "graphics chip, ms: " + ", ".join(r.runs.map(func(q): return num(q.gpu))) + "\n"
	return o + "memory %d MB, pictures and shapes %d MB" % [roundi(r.runs[-1].mem), roundi(r.runs[-1].video)]

# ---- while it runs ----
func _paint() -> void:
	if _k < 0 or _k >= _list.size(): return
	var s: Dictionary = _list[_k]; var w := _face.size.x; var pad := Game.safe_edges(); var r := Rect2(w * 0.5 - 250, 10 + pad.y, 500, 54)
	UI.plate(_face, r, Color(UI.INK, 0.9)); UI.text(_face, r.position + Vector2(18, 23), "Benchmark %d of %d" % [_k + 1, _list.size()], 15, UI.FADED); UI.text(_face, r.position + Vector2(18, 44), "%s · %s" % [s.kind, s.name], 18, UI.CREAM)
	if _phase == "run": UI.text(_face, r.position + Vector2(r.size.x - 104, 35), "%d fps" % Engine.get_frames_per_second(), 17, UI.BRASS, 2)
	var done := (_k + (_t / seconds if _phase == "run" else 0.0)) / _list.size(); _face.draw_rect(Rect2(r.position + Vector2(8, 50), Vector2((r.size.x - 16) * done, 2)), UI.BRASS)
	_stop = Rect2(r.end.x - 90, r.position.y + 8, 78, 38); UI.plate(_face, _stop, Color(UI.MOSS, 0.95)); UI.text(_face, _stop.get_center() + Vector2(0, 6), "Stop", 17, UI.CREAM, 1)

# ---- the page with the results ----
static func page(tree: SceneTree, r: Dictionary) -> void:
	var over := CanvasLayer.new(); over.layer = 70; over.process_mode = Node.PROCESS_MODE_ALWAYS; tree.root.add_child(over)
	var view := tree.root.get_visible_rect().size; var veil := ColorRect.new(); veil.theme = UI.theme(); veil.color = Color(UI.DEEP, 0.86); veil.set_anchors_preset(Control.PRESET_FULL_RECT); over.add_child(veil)
	var sheet := Kit.sheet(veil, 18); var wide := minf(1080.0, view.x - 40.0); sheet.position = Vector2((view.x - wide) * 0.5, 16); sheet.custom_minimum_size = Vector2(wide, view.y - 32.0); sheet.size = sheet.custom_minimum_size
	var v := Kit.vbox(sheet, 8); var top := Kit.hbox(v, 10); var t := Kit.vbox(top, -2); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	Kit.label(t, "Benchmark", 24, UI.CREAM, UI.display()); Kit.label(t, "%s · %s · %s at %d Hz · detail %s, sharpness %d%%" % [r.device, r.chip, r.screen, int(r.hz), ["low", "medium", "high"][int(r.quality)], roundi(r.scale * 100)], 13, UI.FADED, null, true)
	Kit.button(top, "Copy", func():
		DisplayServer.clipboard_set(words(r))
		Game.toast.emit("Copied", UI.CREAM), false, true, "check")
	Kit.button(top, "Run again", func():
		over.queue_free()
		ask(tree), false)
	Kit.button(top, "Close", over.queue_free, true)
	var older := kept().filter(func(q): return q.when != r.when and int(q.quality) == int(r.quality) and q.device == r.device); var past := {}
	if not older.is_empty(): for q in older[-1].runs: past[q.id] = q
	var table := GridContainer.new(); table.columns = 9; table.add_theme_constant_override("h_separation", 18); table.add_theme_constant_override("v_separation", 5); Kit.scroll(v).add_child(table)
	table.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for h in ["Scene", "Frames a second", "Slowest 1%", "Longest frame", "Scripts", "Drawing", "Waiting", "Triangles", "Draw calls"]: _cell(table, h, UI.FADED, 13, h == "Scene")
	for q in r.runs:
		var s := scene(q.id); var good := func(f: float) -> Color: return UI.GOOD if f >= 50.0 else (UI.CREAM if f >= 29.0 else UI.BAD)
		var was: Dictionary = past.get(q.id, {}); var d := roundi(q.fps) - roundi(was.fps) if not was.is_empty() else 0
		_cell(table, "%s · %s%s" % [s.get("kind", ""), s.get("name", q.id), "" if q.get("rode", true) else "  (did not ride, does not count)"], UI.PARCH, 16, true); _cell(table, "%d%s" % [roundi(q.fps), "  (%+d)" % d if d != 0 else ""], good.call(q.fps), 17); _cell(table, "%d" % roundi(q.low), good.call(q.low), 16)
		_cell(table, "%d ms" % roundi(q.worst), UI.PARCH if q.worst < 60.0 else UI.BAD); _cell(table, num(q.script) + " ms", UI.PARCH); _cell(table, num(q.draw) + " ms", UI.PARCH); _cell(table, num(q.get("wait", 0.0) + q.get("chip", 0.0)) + " ms", UI.PARCH); _cell(table, thousands(q.tris), UI.PARCH); _cell(table, "%d" % int(q.draws), UI.PARCH)
	Kit.label(v, "Memory %d MB, of it pictures and shapes %d MB.%s" % [roundi(r.runs[-1].mem + r.runs[-1].video), roundi(r.runs[-1].video), " In brackets: against the run of %s." % older[-1].when if not older.is_empty() else ""], 13, UI.FADED, null, true)

static func _cell(p: Node, t: String, c: Color, sz := 15, left := false) -> void:
	var l := Kit.label(p, t, sz, c); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if left else HORIZONTAL_ALIGNMENT_RIGHT; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL if left else Control.SIZE_SHRINK_END
