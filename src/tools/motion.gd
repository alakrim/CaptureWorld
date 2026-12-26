extends Node3D
## Animation review: every row is one action, every column a moment of it. motion.tscn -- out.png <beast id|warden> [size]
const ROWS := ["walk", "run", "melee", "cast", "stomp", "hurt", "sleep", "down", "stretch"]
const WROWS := ["walk", "run", "throw", "chop", "jump", "land", "glide", "swim", "roll"]
const COLS := 9
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var id := a[1]; var human := id == "warden"; Game.new_profile("Aren", "ignis")
	var env := WorldEnvironment.new(); env.environment = Environment.new(); add_child(env); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color("#a9cfe0")
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color = Color("#a9c4e8"); env.environment.ambient_light_energy = 0.6
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-45, 20, 0); sun.light_color = Color("#fff2d8"); sun.light_energy = 0.54; add_child(sun)
	if id == "people":
		# everybody at ease, whole and close up: motion.tscn -- out.png people [seconds]
		var who := ["warden", "warden_b", "npc_elder", "npc_smith", "npc_scout", "npc_carter", "npc_healer"]; var pc := Camera3D.new(); pc.projection = Camera3D.PROJECTION_ORTHOGONAL; pc.size = 5.6; add_child(pc); pc.position = Vector3(3.3, -0.55, 20)
		for i in who.size():
			for big in 2:
				seed(4 + i); var q := Player.new(); q.set_process(false); q.set_script(load("res://src/tools/dummy.gd")); q.set_meta("look", who[i]); add_child(q); q.position = Vector3(i * 1.1, 0.05 if big == 0 else -5.9, 0); q.scale = Vector3.ONE * (1.0 if big == 0 else 2.6); q.model.rotation.y = PI + (0.45 if big == 0 else -0.35); q.grounded = true; q.motion.t = float(a[2]) if a.size() > 2 else 1.0; q.motion._next = 99.0
				for k in 90: q.pose(0.033)
		for i in 6: await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit(); return
	var rows: Array = WROWS if human else ROWS; var sz: float = 1.0 if human else float(DB.beasts[id].visual.size); var w := (1.7 if human else 2.3) * sz; var h := (2.1 if human else 1.75) * sz
	var cam := Camera3D.new(); cam.projection = Camera3D.PROJECTION_ORTHOGONAL; cam.size = rows.size() * h; add_child(cam); cam.position = Vector3((COLS - 1) * w * 0.5, -(rows.size() - 1) * h * 0.5 + h * 0.42, 40)
	for r in rows.size():
		for c in COLS:
			var p := Vector3(c * w, -r * h, 0.0)
			if human: _human(rows[r], c, p)
			else: _beast(id, rows[r], c, p, sz)
		var l := Label3D.new(); l.text = rows[r]; l.position = Vector3(-w * 0.62, -r * h + h * 0.3, 1); l.pixel_size = 0.004 * sz; add_child(l)
	for i in 6: await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
func _beast(id: String, act: String, c: int, p: Vector3, sz: float) -> void:
	seed(4); var m := BeastModel.new(); add_child(m); m.setup(id); m.position = p; m.rotation.y = -PI * 0.5 - 0.35; m.motion.t = 1.0; m.motion.blink = 3.0; m.motion._next = 99.0
	var sp: float = {"walk": 1.6, "run": 5.0}.get(act, 0.0) * maxf(sz, 0.5); var flies: bool = DB.beasts[id].ecology.locomotion in ["flying", "hover"]
	m.pose = {"graze": "graze", "sleep": "sleep", "down": "down", "melee": "alert", "cast": "alert"}.get(act, "fly" if flies and act != "idle" else "idle"); m.speed = sp
	for k in (60 if act != "down" else 0): m.animate(1.0 / 30.0)
	if act in ["melee", "cast", "stomp", "roar"]:
		var kd: String = {"cast": "projectile", "stomp": "area", "roar": "buff"}.get(act, "melee"); m.windup(kd, 0.40); for k in c * 4: m.animate(0.027); if m.motion._wind >= 1.0 and m.motion._rel < 0.0: m.strike()
		return
	if act in BeastMotion.HABITS: m.habit(act); for k in c * 4: m.animate(BeastMotion.HABIT_LEN[act] / 36.0)
	if act in BeastMotion.HABITS: return
	if act == "hurt": m.hurt()
	var step: float = {"idle": 0.25, "walk": 0.09, "run": 0.045, "melee": 0.06, "cast": 0.06, "hurt": 0.05, "down": 0.08}.get(act, 0.12)
	for k in c * 4: m.animate(step / 4.0)
func _human(act: String, c: int, p: Vector3) -> void:
	seed(4); var q := Player.new(); q.set_process(false); q.set_script(load("res://src/tools/dummy.gd")); add_child(q); q.position = p; q.model.rotation.y = -PI * 0.5 - 0.35
	q.speed_now = {"walk": Steering.WALK, "run": Steering.RUN, "swim": 2.5, "glide": 8.0}.get(act, 0.0); q.grounded = not act in ["jump", "glide"]; q.gliding = act == "glide"; q.swimming = act == "swim"; q.sprint = act == "run"
	q.motion.t = 1.0; q.motion._next = 99.0; for k in (60 if not act in ["roll", "jump"] else 1): _on(q, 0.0166)
	if act in WardenMotion.LEN: q.gesture(act)
	if act == "land": q.motion.land(8.0)
	if act == "jump": q.motion._vy = 7.0
	for k in c * 4:
		if act == "roll": q.roll = maxf(0.0, 1.0 - k / 34.0)
		if act == "jump": q.motion._vy = 7.0 - k * 0.42; q.motion._y = INF
		_on(q, {"walk": 0.028, "run": 0.017, "swim": 0.05, "glide": 0.05}.get(act, 0.018))
	q.position = p
## the feet stand on the ground they step on, so the body has to travel for them
func _on(q: Player, dt: float) -> void: q.position += Vector3(-sin(q.model.rotation.y), 0, -cos(q.model.rotation.y)) * q.speed_now * dt; q.pose(dt)
