class_name Moments extends Node
## The big moments of a journey: a beast takes a new shape, a new friend joins, a level is gained.
## Each waits for a quiet instant, then the lens goes to the beast for a few breaths. A tap skips it.
## Where it cannot be shown (a fight that goes on, no picture at all) the words still come, as a banner.

const PATIENCE := 25.0       # seconds it waits for quiet before settling for words
const SECS := {"evolve": 3.8, "friend": 2.9, "level": 2.2}
const DELAY := {"evolve": 0.25, "friend": 1.9, "level": 0.6}     # a new friend first flies home

var main: Node
var live := false            # false without a picture: banners only
var queue: Array = []        # {kind, id, name, over, from, age}
var scene: Scene             # the one on screen
var _was := {}               # beast uid -> its form, to know what it evolved from

func _ready() -> void:
	live = not Game.world.headless
	Game.journal.connect(_on_journal)
	Game.leveled.connect(_on_leveled)
	Game.party_changed.connect(_note_forms)
	_note_forms()

# Forms are remembered, so that a change of shape can begin with the old one.
var _forms := {}
var _levels := {}
func _note_forms() -> void:
	for b in Game.P.party + Game.P.box:
		if _forms.has(b.uid) and _forms[b.uid] != b.id: _was[b.id] = _forms[b.uid]
		_forms[b.uid] = b.id
		_levels[b.uid] = int(b.level)

func _on_journal(ev: String, id: String, _n: float, _info: Dictionary) -> void:
	if ev == "capture" and DB.beasts.has(id):
		var P: Dictionary = Game.P
		var away: bool = not P.box.is_empty() and P.box[-1].id == id and (P.party.is_empty() or P.party[-1].id != id)
		queue.push_front({"kind": "friend", "id": id, "name": DB.beasts[id].name, "over": "waits at your camp" if away else "walks with you", "from": "", "age": 0.0})
	elif ev == "evolve" and DB.beasts.has(id):
		# (the journal is told before the party is)
		var from := ""
		var who: String = DB.beasts[id].name
		for b in Game.P.party + Game.P.box:
			if b.id != id: continue
			if _forms.get(b.uid, id) != id:
				from = _forms[b.uid]
				who = Game.bname(b)
		queue.push_front({"kind": "evolve", "id": id, "name": who, "over": "%s became" % DB.beasts[from].name if from != "" else "A new shape", "from": from, "age": 0.0})

func _on_leveled(what: String) -> void:
	var b := Game.active_beast()
	if b.is_empty(): return
	if what == "beast":
		# whose level was it? one resting at your side or in camp is told in words (the toast), not on the stage
		var grown: Array = (Game.P.party + Game.P.box).filter(func(q): return _levels.has(q.uid) and int(q.level) > _levels[q.uid])
		for q in grown: _levels[q.uid] = int(q.level)
		if not grown.is_empty() and not grown.any(func(q): return q.uid == b.uid): return
	if what == "warden":
		# the Warden's own level is words only: the lens on a beast would say it was the beast's
		if main.hud: main.hud.announce("Warden level %d" % Game.P.level, "You have grown", "levelup")
		return
	var text := "Level %d" % b.level
	# several levels at once are one moment
	for q in queue:
		if q.kind == "level" and q.what == what:
			q.name = text
			return
	queue.append({"kind": "level", "what": what, "id": b.id, "name": text, "over": Game.bname(b) + " has grown", "from": "", "age": 0.0})

## Nothing else wants the screen or the Warden.
func calm() -> bool:
	var pl: Player = main.player
	if pl == null or main.hud == null or not is_instance_valid(pl): return false
	if pl.busy or pl.downed or pl.riding or pl.climbing or pl.swimming or not pl.grounded: return false
	return not (main.menu.visible or main.dialog.visible or main.hud._war or main.hud.bonding != null)

func _process(dt: float) -> void:
	if scene or queue.is_empty(): return
	var q: Dictionary = queue[0]
	if not live:
		_words(queue.pop_front())
		return
	if main.menu.visible or main.dialog.visible: return      # it will keep
	q.age += dt
	if q.age > PATIENCE: _words(queue.pop_front())
	elif q.age >= DELAY[q.kind] and calm(): play(queue.pop_front())

# What is left of a moment that could not be shown.
func _words(q: Dictionary) -> void:
	if main.hud == null: return
	match q.kind:
		"friend": main.hud.announce(q.name, "A bond is made", "bondstone", q.id)
		"evolve": main.hud.announce(q.name, "A new shape", "levelup", q.id)

func play(q: Dictionary) -> void:
	# one takeover is enough: a level that came with a bigger moment is only said
	if q.kind != "level":
		for other in queue.duplicate():
			if other.kind == "level":
				_words(other)
				queue.erase(other)
	scene = Scene.new()
	scene.main = main
	scene.q = q
	scene.secs = SECS[q.kind]
	scene.tree_exited.connect(func(): scene = null)
	main.ui.add_child(scene)

class Scene extends Control:
	var main: Node
	var q: Dictionary
	var secs := 2.5
	var t := 0.0
	var cam: Camera3D
	var at := Vector3.ZERO        # where the beast stands
	var m: BeastModel             # the beast as it is now
	var old: BeastModel           # as it was
	var _yaw := 0.0
	var _done := false
	var _lit := false

	func _ready() -> void:
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_STOP
		var pl: Player = main.player
		pl.busy = true
		pl.move_in = Vector2.ZERO
		pl.sprint = false
		pl.vel = Vector3.ZERO
		main.hud.visible = false
		var notes: HudToasts = main.hud._toasts
		notes.visible = false
		notes.process_mode = PROCESS_MODE_DISABLED
		var c := pl.companion
		if c and not is_instance_valid(c): c = null
		m = _beast(q.id)
		if q.from != "": old = _beast(q.from)
		var room := maxf(m.radius(), old.radius() if old else 0.0)
		# it stands where the companion stood, or a few steps ahead of the Warden
		if c and c.data.id == q.id and q.kind != "friend": at = c.global_position
		else: at = pl.global_position - pl.model.global_basis.z * (2.4 + room * 1.6)
		at.y = Game.world.height_at(at.x, at.z)
		if c: c.visible = false
		cam = Camera3D.new()
		cam.near = 0.15
		cam.far = 2600.0
		cam.fov = 40.0
		main.add_child(cam)
		_yaw = _best_yaw(maxf(_far(m), _far(old) if old else 0.0))
		for b in [m, old]:
			if b == null: continue
			b.global_position = at
			b.rotation.y = _yaw + PI - 0.45      # a beast's face is -z; turned a little so its shape reads
		if old: m.visible = false
		else: m.set_dissolve(1.0)
		_place()
		cam.make_current()
		var col := Color(FXElements.COL[m_def().elements[0]][0])
		var F := FX.one
		if F.on:
			if q.kind == "friend":
				F.put(FX.FLAT + FX.RUNE, at + Vector3(0, 0.12, 0), Vector3.ZERO, 1.6, m.radius() * 0.6, m.radius() * 1.7, col.lightened(0.25), 0.3, 0, 0, 1.6)
				F.burst(at + Vector3(0, m.height() * 0.5, 0), col, 20, 1.3, 1.0)
			elif q.kind == "level":
				FXElements.ascend(F, at, Color("#ffe08a") if q.what == "warden" else col.lightened(0.2), m.radius(), m.height(), 1.5)
			else:
				FXElements.ascend(F, at, col.lightened(0.15), maxf(m.radius(), old.radius() if old else 0.0) * 1.2, m.height(), 2.6)
				Sfx.play("evolve")

	func m_def() -> Dictionary: return DB.beasts[q.id]

	func _beast(id: String) -> BeastModel:
		var b := BeastModel.new()
		Game.world.add_child(b)
		b.setup(id)
		b.pose = "alert"
		# the lens comes closer here than it ever does in play
		for mt in [b.mat, b.outline]: if mt: mt.set_shader_parameter("near_fade", 0.0001)
		return b

	# far enough for all of it, wings, horns and tail
	## A small beast is met at its own eye height, close enough to fill nearly half the picture.
	func _low(b: BeastModel) -> bool: return b.crown() < 1.1

	func _far(b: BeastModel) -> float:
		if _low(b): return maxf(1.1, maxf(b.crown() * 3.0, b.radius() * 3.4))
		return maxf(1.9, maxf(b.crown() * 2.0, b.radius() * 3.4))

	func _eye(yaw: float, d: float) -> Vector3:
		var h := m.crown()
		var p := at + Vector3(sin(yaw) * d, h * 0.75 if _low(m) else maxf(h * 0.75, 0.9) + d * 0.09, cos(yaw) * d)
		p.y = maxf(p.y, Game.world.height_at(p.x, p.z) + (0.3 if _low(m) else 0.8))
		return p

	# The clearest of twelve sides: no rise, trunk, wall, Warden or beast between the lens and its subject.
	func _best_yaw(d: float) -> float:
		var W: World = Game.world
		var pl: Player = main.player
		var near := W.props_around(at, d + 3.0)
		var back := atan2(pl.global_position.x - at.x, pl.global_position.z - at.z)
		var best := 0.0
		var low := 1e9
		for i in 12:
			var yaw := back + i * TAU / 12.0
			var eye := _eye(yaw, d)
			var a := Vector2(eye.x, eye.z)
			var b := Vector2(at.x, at.z)
			var cost := absf(angle_difference(back + 0.9, yaw)) * 0.6     # over the Warden's shoulder, not through it
			for k in [0.3, 0.55, 0.8, 1.0]:
				var p := eye.lerp(at + Vector3(0, m.crown() * 0.4, 0), 1.0 - k)
				if W.height_at(p.x, p.z) > p.y - 0.15: cost += 4.0
			for r in near:
				if r.type == "flowerpatch": continue
				var o := Vector2(r.pos.x, r.pos.z)
				if o.distance_to(Geometry2D.get_closest_point_to_segment(o, a, b)) < 0.8 * r.scale + 0.4: cost += 3.0
			for s in W.solids_near(Vector3(eye.x, 0, eye.z), 14.0):
				var o := Vector2(s[0].x, s[0].z)
				if o.distance_to(Geometry2D.get_closest_point_to_segment(o, a, b)) < s[1] + 0.3: cost += 5.0
			var o := Vector2(pl.global_position.x, pl.global_position.z)
			if o.distance_to(Geometry2D.get_closest_point_to_segment(o, a, b)) < 0.9: cost += 6.0
			for x in W.eco.beasts:
				if not is_instance_valid(x) or not x.visible or x == pl.companion: continue
				var p := Vector2(x.global_position.x, x.global_position.z)
				if p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)) < x.model.radius() + 0.4: cost += 4.0
			if cost < low:
				low = cost
				best = yaw
		return best

	func _place() -> void:
		# a slow drift round and in, so it is alive without ever being a ride
		var u := clampf(t / secs, 0.0, 1.0)
		var grow := smoothstep(0.3, 0.65, u) if old else 1.0
		var d := lerpf(_far(old) if old else _far(m), _far(m), grow)
		var h := lerpf(old.crown() if old else m.crown(), m.crown(), grow)
		var yaw := _yaw + lerpf(-0.12, 0.12, u)
		cam.global_position = _eye(yaw, d * lerpf(1.08, 0.94, smoothstep(0.0, 1.0, u)))
		cam.look_at(at + Vector3(0, h * (0.5 if _low(m) else 0.4), 0))
		# the grass makes room for a small one as it does for the Warden
		if _low(m) and not Game.world.headless: RenderingServer.global_shader_parameter_set("player_pos", at); Game.world.shader_pos = at

	func _process(dt: float) -> void:
		if _done: return
		t += dt
		if main.hud._war:      # something has turned on us: the lens is needed back
			finish()
			return
		if old:
			# the old shape thins into light, the new one gathers out of it
			old.set_dissolve(smoothstep(0.9, 1.7, t))
			old.visible = t < 1.75
			m.visible = t >= 1.7
			m.set_dissolve(1.0 - smoothstep(1.7, 2.6, t))
			old.animate(minf(dt, 0.05))
			if t >= 1.7 and not _lit:
				_lit = true
				var F := FX.one
				if F.on:
					F.put(FX.GLOW, at + Vector3(0, m.height() * 0.55, 0), Vector3.ZERO, 0.5, m.height() * 0.5, m.height() * 1.6, Color("#fff4d0"), 0.75)
					F.burst(at + Vector3(0, m.height() * 0.55, 0), Color("#ffe8a0"), 24, 1.6, 0.8)
					F.quake(at, 0.25)
		else:
			m.set_dissolve(1.0 - smoothstep(0.0, 0.7, t) if q.kind == "friend" else 0.0)
		if t > (2.7 if old else 0.8) and not has_meta("called"):
			set_meta("called", true)
			Sfx.at("v_" + String(Sfx.VOICE.get(m.body, "small")), at, clampf(1.15 / pow(maxf(m.size, 0.2), 0.38), 0.55, 1.7), -8.0, 45.0)
			if q.kind == "friend" and FX.one.on: FX.one.put(FX.HEART, at + Vector3(0, m.crown() + _far(m) * 0.06, 0), Vector3(0, _far(m) * 0.08, 0), 1.4, _far(m) * 0.055, _far(m) * 0.045, Color("#ff9ab8"), 0.2)
		m.animate(minf(dt, 0.05))
		_place()
		queue_redraw()
		if t >= secs: finish()

	func _draw() -> void:
		var u := t / secs
		var fade := smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.9, 1.0, u))
		draw_texture_rect(UI.VIGNETTE, Rect2(Vector2.ZERO, size), false, Color(0, 0.04, 0.03, 0.55 * fade))
		var come := smoothstep(1.7, 2.3, t) if old else smoothstep(0.35, 0.85, t)
		var a := come * (1.0 - smoothstep(secs - 0.35, secs, t))
		if a <= 0.0: return
		var c := Vector2(size.x * 0.5, size.y * 0.84).round()
		var rise := (1.0 - come) * 8.0
		var w := maxf(UI.width(q.name, 40, UI.display()), 180.0)
		var col: Color = Color("#8fe8e0") if q.kind == "friend" else UI.STAMINA
		UI.glow(self, c + Vector2(0, -2), w * 0.8 + 90.0, 66.0, Color(0, 0.05, 0.04, 0.62 * a))
		UI.text(self, c + Vector2(0, rise), q.name, 40, Color(UI.CREAM, a), 1, UI.display())
		UI.rule(self, c + Vector2(0, 14), (w * 0.5 + 60.0) * come, Color(col.lightened(0.2), a), 4.0)
		UI.text(self, c + Vector2(0, 36 - rise), String(q.over).to_upper(), 15, Color(col.lightened(0.35), a), 1, UI.bold())

	func _input(e: InputEvent) -> void:
		var press := (e is InputEventScreenTouch or e is InputEventMouseButton or e is InputEventKey or e is InputEventJoypadButton) and e.is_pressed() and not e.is_echo()
		if not press: return
		get_viewport().set_input_as_handled()
		if t > 0.25: finish()       # not by a tap still beating the bond's time

	func finish() -> void:
		if _done: return
		_done = true
		var pl: Player = main.player
		pl.cam.make_current()
		pl.busy = false
		main.hud.visible = true
		var notes: HudToasts = main.hud._toasts
		notes.visible = true
		notes.process_mode = PROCESS_MODE_ALWAYS
		if pl.companion and is_instance_valid(pl.companion): pl.companion.visible = true
		m.queue_free()
		if old: old.queue_free()
		cam.queue_free()
		queue_free()
