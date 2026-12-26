class_name HUD extends Control
## Everything on screen while playing. Each piece is its own canvas and repaints only when it changes.
## This script lays them out, feeds them and handles multi-touch itself.

var main: Node
var pl: Player
var stick_id := -1
var look_id := -1
var stick_o := Vector2.ZERO
var stick_p := Vector2.ZERO
var btns := {}                 # name -> {pos, r}
var held := {}                 # touch id -> button
var hint := ""
var bonding: Bonding
var stone := "stone_rough"
var bait_i := "sweet_berry"
var banner := ""
var banner_t := 0.0
var _flash_t := 0.0

var _world: Control            # fades out while the ritual holds the screen
var _rest: Control             # all of it but the compass and the task line: sinks back in quiet moments
var _still := 0.0              # seconds since a finger, a key or a fight
var _pulled := {}              # which triggers are squeezed
var _y_held := -1.0            # how long the pad's Y has been down: a tap commands the beast, a hold changes it
var _lb_held := -1.0
const Y_HOLD := 0.45
var _stood := 0.0              # seconds the Warden has stood still and at peace
var _near := false             # something wild is close enough to take a stone or food
const QUIET_AFTER := 4.0
const QUIET := 0.25
var _status: HudStatus
var _quest: HudQuest
var _sky: HudSky
var _compass: HudCompass
var _chart: HudMap
var _mates: Array = []        # which of the party the small faces show, by their place in it
var swap_t := 0.0              # seconds until the next change of beast, in a fight
var _plate: HudPlate
var _strip: HudStrip
var _marks: CombatMarks
var _fighting: HudFight
var _war := false             # a foe is locked or a wild beast has turned on us
var _wild := false            # something wild is close enough to stalk or lock
var _touchp: HudTouch
var _ritual: HudRitual
var _banner: HudBanner
var _toasts: HudToasts
var _hurt: TextureRect
var _move_tip: Pane
var hints: HintView
var _b := {}                   # name -> HudButton
var _last_banner := 0.0
var _new_land := ""
var _done_n := -1
var _moves_for := ""
var _intro := 0.0
var _tip := []
var _fight := 0.0              # seconds the controls stay bright after danger
var _last_hp := 0.0
var _edge := Vector4.ZERO
var _edge_t := 0.0
var _laid := []              # what the places of the buttons were last worked out for
var _odd := false            # buttons one frame, making way for the fighters the next
var _owed := Vector2.ZERO    # the time each of the two has not yet been told of
var _was_held := []
var _parted := false          # something of the HUD is sheer now

const BANNER_ICONS := {"Verdance": "pin", "Morning": "campfire", "Rested": "campfire", "You wake by the fire": "campfire", "You fall": "heart", "The echo rests": "altar"}
const MATES := ["p0", "p1", "p2", "p3"]
const SWAP_WAIT := 6.0
const VERBS := {"npc": "talk", "altar": "altar", "pick": "hand", "prop": "gather"}

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_hurt = TextureRect.new()
	_hurt.texture = UI.VIGNETTE
	_hurt.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_hurt.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_hurt.mouse_filter = MOUSE_FILTER_IGNORE
	_hurt.visible = false
	add_child(_hurt)
	_world = Control.new()
	_world.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_world.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_world)
	_rest = Control.new()
	_rest.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_rest.mouse_filter = MOUSE_FILTER_IGNORE
	_status = HudStatus.new()
	_status.position = Vector2(14, 6)
	_status.size = Vector2(340, 128)
	_rest.add_child(_status)
	_quest = HudQuest.new()
	_quest.position = Vector2(18, 132)
	_quest.size = Vector2(HudQuest.W, 10)
	_world.add_child(_quest)
	_sky = HudSky.new()
	_sky.position = Vector2(14, 58)
	_sky.size = Vector2(110, 22)
	_world.add_child(_sky)
	_compass = HudCompass.new()
	_compass.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	_compass.offset_bottom = 90
	_world.add_child(_compass)
	_chart = HudMap.new()
	_world.add_child(_chart)
	_world.add_child(_rest)
	_plate = HudPlate.new()
	_plate.visible = false
	_rest.add_child(_plate)
	_fighting = HudFight.new()
	_fighting.plate = _plate
	_rest.add_child(_fighting)
	tree_exiting.connect(func(): if is_instance_valid(_marks): _marks.queue_free())
	_strip = HudStrip.new()
	_strip.visible = false
	_rest.add_child(_strip)
	_touchp = HudTouch.new()
	_touchp.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_rest.add_child(_touchp)
	for k in ["beast", "m0", "m1", "m2", "m3", "throw", "bait", "lock", "unlock", "jump", "dodge", "crouch", "ride", "tonic", "menu", "photo", "p0", "p1", "p2", "p3"]:
		var b: HudButton = HudCompanion.new() if k == "beast" else (HudMate.new() if k in MATES else HudButton.new())
		b.visible = false
		_rest.add_child(b)
		_b[k] = b
	_move_tip = Pane.new()
	_move_tip.draw.connect(_draw_tip)
	_rest.add_child(_move_tip)
	hints = HintView.new()
	hints.hud = self
	hints.main = main
	_world.add_child(hints)
	_ritual = HudRitual.new()
	_ritual.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_ritual)
	_banner = HudBanner.new()
	_banner.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_banner)
	# notes live beside the HUD so that they also show over the menu
	_toasts = HudToasts.new()
	_toasts.main = main
	get_parent().add_child.call_deferred(_toasts)
	tree_exiting.connect(func(): if is_instance_valid(_toasts): _toasts.queue_free())
	Game.toast.connect(_on_toast)
	Game.journal.connect(_on_journal)
	_done_n = Game.P.done.size()

func _on_toast(t: String, c: Color) -> void:
	# these have a banner of their own
	if t.begins_with("Warden level ") or t.begins_with("Task complete: ") or t.ends_with(" accepted the bond"): return
	if is_instance_valid(_toasts) and _toasts.is_inside_tree(): _toasts.add(t, c)

## A big moment from outside the HUD.
func announce(title: String, over: String, icon: String, portrait := "") -> void:
	_banner.push(title, over, icon, UI.GOOD, portrait)

func name_ground(title: String, over: String, hard: bool) -> void:
	_banner.push(title, over, "paw", Color("#ff8f78") if hard else UI.BRASS)

func _on_journal(ev: String, target: String, _amount: float, _info: Dictionary) -> void:
	if ev == "discover" and DB.biomes.has(target): _new_land = DB.biomes[target].name
	elif ev == "landmark": _banner.push(Landmarks.by_id(target).name, "A place found", "pin", UI.BRASS)

## Main writes `banner` and `banner_t`; turn each new one into a moment on screen.
func _watch_banners(dt: float) -> void:
	if banner_t > _last_banner:
		var over := ""
		var icon := "diamond"
		for k in DB.biomes:
			if DB.biomes[k].name == banner:
				over = "New region discovered" if _new_land == banner else "Now entering"
				icon = "pin"
		_new_land = ""
		if banner.begins_with("Echo of"):
			over = "The altar wakes"
			icon = "altar"
		if icon == "diamond":
			icon = BANNER_ICONS.get(banner, "paw")
		_banner.push(banner, over, icon)
	banner_t = maxf(0.0, banner_t - dt)
	_last_banner = banner_t
	var n: int = Game.P.done.size()
	if n > _done_n and _done_n >= 0 and DB.quest_by_id.has(Game.P.done[n - 1]):
		_banner.push(DB.quest_by_id[Game.P.done[n - 1]].name, "Task complete", "scroll", UI.GOOD)
	_done_n = n

func _layout() -> void:
	var now := [size, Game.lefty(), _mates.size()]
	if now != _laid: _laid = now; _place_all()
	else: btns.erase("info"); btns.erase("use")
	if _strip != null and _strip.visible and _strip.more.is_finite():
		btns["info"] = {"pos": _strip.position + _strip.more, "r": 32.0}
	if hint != "":
		# high on the right, clear of whoever stands in the middle of the screen
		var at := size + Vector2(-20.0 - _touchp.pill_width() * 0.5 - 70.0, -350)
		if Game.lefty(): at.x = 300.0 + _touchp.pill_width() * 0.5      # past the cluster, clear of the task above it
		btns["use"] = {"pos": at, "r": 34.0, "rect": Rect2(at - Vector2(_touchp.pill_width() * 0.5, 30), Vector2(_touchp.pill_width(), 60))}

func _place_all() -> void:
	var R := size - Vector2(20, 16)
	var B := func(x: float, y: float, r: float): return {"pos": R + Vector2(x, y), "r": r}
	var P := Vector2(-76, -90)
	btns = {"beast": B.call(P.x, P.y, 52.0)}
	for i in 4:
		var a := PI + deg_to_rad(36.0 * i + 2.0)
		var at: Vector2 = P + Vector2.from_angle(a) * 106.0
		btns["m%d" % i] = B.call(at.x, at.y, 30.0)
	btns.merge({"throw": B.call(-258, -48, 40.0), "bait": B.call(-268, -140, 25.0), "lock": B.call(-220, -200, 27.0), "unlock": B.call(-286, -208, 23.0),
		"jump": B.call(-42, -268, 27.0), "dodge": B.call(-108, -266, 23.0), "crouch": B.call(-176, -262, 21.0),
		"ride": B.call(-42, -334, 22.0), "tonic": B.call(-252, -266, 25.0), "menu": {"pos": Vector2(size.x - 42, 38), "r": 24.0},
		"photo": {"pos": Vector2(size.x - 42, 94), "r": 21.0}})
	# the rest of the party, one under the other at the edge above the thumb
	# on a low, wide screen they would run into the thumb's buttons: there they stand side by side under the chart
	var tall := size.y - 372.0 > 152.0 + (_mates.size() - 1) * 51.0 + 21.0
	for i in 4: btns["p%d" % i] = {"pos": Vector2(size.x - 38, 152 + i * 51) if tall else Vector2(size.x - 102.0 - 2.0 * HudMap.R - i * 50.0, 138), "r": 21.0}
	# left-handed: the action cluster changes sides, the satchel stays in its corner
	if Game.lefty(): for k in btns: if not k in ["menu", "photo"]: btns[k].pos.x = size.x - btns[k].pos.x
	_plate.beside = Vector2.INF if tall or _mates.is_empty() or Game.lefty() else Vector2(size.x - 102.0 - 2.0 * HudMap.R - _mates.size() * 50.0, 114)

## Clear of the notch and the bars; asked of the system twice a second, for the answer is slow in coming and seldom new.
func _keep_clear(edge: Vector4) -> void:
	UI.lettered = get_window().size.x >= size.x * 1.2
	if edge == _edge: return
	_edge = edge
	offset_left = edge.x
	offset_top = edge.y
	offset_right = -edge.z
	offset_bottom = -edge.w
	_hurt.offset_left = -edge.x      # the red at the edges goes to the real edges
	_hurt.offset_top = -edge.y
	_hurt.offset_right = edge.z
	_hurt.offset_bottom = edge.w

func _process(dt: float) -> void:
	if _y_held >= 0.0:
		_y_held += dt
		if _y_held >= Y_HOLD: _y_held = -1.0; act("next")
	if _lb_held >= 0.0:
		_lb_held += dt
		if _lb_held >= Y_HOLD: _lb_held = -1.0; act("unlock")
	_edge_t -= dt
	if _edge_t <= 0.0 or not OS.has_feature("mobile"): _edge_t = 0.5; _keep_clear(Game.safe_edges())
	_flash_t += dt
	_watch_banners(dt)
	if pl == null: return
	_layout()
	if not is_visible_in_tree():
		_still = 0.0
		return
	var turn := Vector2(FocusNav.axis(JOY_AXIS_RIGHT_X), FocusNav.axis(JOY_AXIS_RIGHT_Y))
	if turn.length() > 0.2 and not pl.busy: hints.device = "pad"; _look(turn * dt * 620.0)
	_ritual.pad = hints.device == "pad"
	var ritual := _ritual.refresh(bonding if is_instance_valid(bonding) else null, dt)
	_world.modulate.a = move_toward(_world.modulate.a, 0.0 if ritual else 1.0, dt * 6.0)
	_world.visible = _world.modulate.a > 0.01
	if is_instance_valid(_toasts): _toasts.visible = not ritual
	_banner.refresh(dt, ritual or pl.lock != null or main.dialog.visible or main.menu.visible)
	var low: bool = Game.P.hp < Game.max_hp() * 0.3
	_hurt.visible = low
	if low: _hurt.modulate = Color(0.75, 0.05, 0.02, 0.42 + 0.14 * sin(_flash_t * 5.0))
	if _marks == null:
		_marks = CombatMarks.new()
		Game.world.add_child(_marks)
	_marks.pl = pl
	_fighting.pl = pl
	_sense()
	_status.refresh(main, pl, _war, dt)
	_quest.refresh(main, _war, dt)
	_quest.modulate.a = move_toward(_quest.modulate.a, 0.0 if _war and not main.trials.on() else 1.0, dt * 6.0)      # tasks wait while a fight is on
	# left-handed, the thumb's cluster rises up the left edge: the tasks cross over, under the satchel and camera
	_quest.position.x = size.x - HudQuest.W - 18.0 if Game.lefty() else 18.0
	_quest.position.y = move_toward(_quest.position.y, 132.0 if Game.lefty() or not _status.calm else 82.0, dt * 500.0)
	_compass.refresh(main, pl, dt)
	_sky.refresh(_status.calm and not _war)
	_chart.visible = Game.P.settings.get("chart", true)
	_chart.position = Vector2(size.x - 76.0 - HudMap.R * 2.0, 12)
	if _chart.visible: _chart.refresh(main, pl, dt)
	_plate.refresh(pl, size, dt)
	_strip.refresh(pl, stone, size, size.x - (230.0 if Game.lefty() else 318.0), 318.0 if Game.lefty() else 230.0, bonding != null and is_instance_valid(bonding))
	if is_instance_valid(_toasts): _toasts.lift = _strip.size.y + (48.0 if hints.current != "" and hints.tag_box.position.x < size.x * 0.5 + 170.0 and hints.tag_box.end.y > size.y - _strip.size.y - 60.0 else 4.0) if _strip.visible else 0.0      # a hint's tag stands in between
	_owed += Vector2(dt, dt); _odd = not _odd; var now := held.values()
	if _odd or now != _was_held: _was_held = now; _feed_buttons(_owed.x); _owed.x = 0.0
	if not _odd: _make_way(_owed.y); _owed.y = 0.0
	_hush(dt)
	_touchp.stick_on = stick_id != -1
	_touchp.stick_o = stick_o
	_touchp.stick_p = stick_p
	_touchp.run = pl.sprint
	_touchp.hint_stick = DisplayServer.is_touchscreen_available()
	_touchp.lefty = Game.lefty()
	if _war and main._use.get("k", "") in ["prop", "pick"]:           # no gathering prompt amid a fight
		_touchp.verb = ""
		btns.erase("use")
	else: _touchp.verb = hint
	if _touchp.verb != "": _touchp.icon = _verb_icon()
	if btns.has("use"): _touchp.at = btns.use.pos
	_touchp.pressed = "use" in held.values()
	_touchp.refresh(dt)
	hints.refresh(dt)

# Nobody fighting and nobody touching: the world gets the screen. The first touch brings it all back.
func _hush(dt: float) -> void:
	var busy := _war or _fight > 0.0 or stick_id != -1 or look_id != -1 or not held.is_empty() or Input.is_anything_pressed()
	_still = 0.0 if busy else _still + dt
	var quiet := _still >= QUIET_AFTER
	_rest.modulate.a = move_toward(_rest.modulate.a, QUIET if quiet else 1.0, dt * (1.2 if quiet else 8.0))

func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch or e is InputEventScreenDrag or e is InputEventKey or e is InputEventJoypadButton or (e is InputEventMouseButton) \
		or (e is InputEventJoypadMotion and FocusNav.pushed(e, 0.4)) or (e is InputEventMouseMotion and e.button_mask != 0):
		_still = 0.0

# Whatever of the HUD lies over a fighting beast turns sheer until it has moved out from under it.
func _make_way(dt: float) -> void:
	var boxes: Array = []
	if _war:
		var fighters: Array = CombatMarks.attackers(pl)
		for b in [pl.lock, pl.companion]:
			if b != null and is_instance_valid(b) and not b.dead and not b in fighters: fighters.append(b)
		var cam := pl.cam
		for b: Beast in fighters:
			if cam.is_position_behind(b.mid()): continue
			var side := cam.global_basis.x * b.model.radius() * 0.8
			var box := Rect2(cam.unproject_position(b.global_position) - position, Vector2.ZERO)
			for p in [b.mid() + side, b.mid() - side, b.global_position + Vector3(0, b.model.crown(), 0)]: box = box.expand(cam.unproject_position(p) - position)
			boxes.append(box)
	if boxes.is_empty() and not _parted: return
	_parted = not boxes.is_empty()
	var items: Array = [[_compass, Rect2(size.x * 0.5 - 230.0, 10, 460, 44)]]
	if _strip.visible: items.append([_strip, Rect2(_strip.position, _strip.size)])
	for k in _b:
		if _b[k].visible: items.append([_b[k], Rect2(_b[k].position, _b[k].size).grow(-_b[k].r * 0.25)])
	for it in items:
		var n: Control = it[0]
		var r: Rect2 = it[1]
		var covers := boxes.any(func(box: Rect2): var both := box.intersection(r).get_area(); return both > 0.2 * r.get_area() or both > 0.07 * box.get_area())
		var held_down: bool = n is HudButton and (n as HudButton).down
		n.sheer = move_toward(n.sheer, 0.4 if covers and not held_down else 1.0, dt * 4.0)
		if n.sheer < 1.0: _parted = true

# The slow beat of whatever asks to be pressed, 0..1.
func _beat() -> float: return snappedf(fmod(_flash_t, 0.9) / 0.9, 0.05)

func _matchup(m: Dictionary) -> int:
	if not is_instance_valid(pl.lock) or float(m.power) <= 0.0: return 0
	var k := DB.effect(m.element, pl.lock.def.elements)
	return 1 if k > 1.1 else (-1 if k < 0.9 else 0)

func _sense() -> void:
	_war = pl.lock != null
	_wild = false
	_near = false
	for b in Game.world.eco.near(pl.global_position, 30.0):
		if not is_instance_valid(b) or b.kind == Beast.COMPANION or b.dead: continue
		_wild = true
		if b.global_position.distance_to(pl.global_position) < 21.0: _near = true
		if b.state == "fight" and (b.target == pl or (pl.companion != null and b.target == pl.companion)): _war = true

func _verb_icon() -> String:
	var use: Dictionary = main._use
	var k: String = use.get("k", "")
	if k == "built":
		var id: String = use.v.data.id
		return {"campfire": "campfire", "tent": "campfire", "workbench": "hammer", "forge": "hammer", "pen": "paw"}.get(id, "chest")
	if k == "prop":
		var t: String = use.v.type
		if t.begins_with("rock") or t in ["crystal", "oreknob"]: return "pick"
		if t in ["bush", "fern", "reeds", "berrybush", "mushtree", "coral", "cactus"]: return "gather"
		return "axe"
	return VERBS.get(k, "hand")

func _put(k: String, state: Dictionary, dt: float, shown := true) -> void:
	var n: HudButton = _b[k]
	if shown and not n.visible: n.modulate.a = 0.0
	n.visible = shown
	if not shown: return
	n.setup(k, btns[k].r if k != "beast" else 62.0)
	n.place(btns[k].pos)
	n.set_down(k in held.values())
	n.refresh(state, dt)

## The companion's signature trait, when it is one that comes and goes and is here now.
static func _trait_mark(c: Beast) -> String:
	if c.dead: return ""
	match Traits.id(c):
		"haunt": return Kit.TRAIT_ICON.haunt if c.at_home else ""
		"husk": return Kit.TRAIT_ICON.husk if c.husk_t <= 0.0 else ""
	return ""

func _feed_buttons(dt: float) -> void:
	var P: Dictionary = Game.P
	var c := pl.companion
	var alive := c != null and is_instance_valid(c)
	var b: Dictionary = P.party[P.active] if P.party.size() > int(P.active) else {}
	_tip = []
	if b.is_empty():
		for k in ["beast", "m0", "m1", "m2", "m3"]: _b[k].visible = false
	else:
		if _moves_for != String(b.id):
			_moves_for = b.id
			_intro = 0.0
		_intro += dt
		var d: Dictionary = DB.beasts[b.id]
		var face := _b.beast as HudCompanion
		if face.who != b.id: face.who = b.id; face.queue_redraw()
		_put("beast", {"name": Game.bname(b), "level": int(b.level), "tint": DB.el_color(d.elements[0]), "hp": snappedf(b.hp / float(Rules.stat(b, "hp")), 0.01),
			"bond": snappedf(float(b.bond) / 100.0, 0.02), "on": alive and c.order_target != null and is_instance_valid(c.order_target),
			"trait": _trait_mark(c) if alive else "",
			"next": _beat() if alive and not c.dead and is_instance_valid(pl.lock) and c.order_target == null and not c.hold_fire else -1.0}, dt)
		for i in 4:
			var key := "m%d" % i
			if i >= b.moves.size() or not _war:
				_put(key, {"off": true}, dt, false)        # moves are for fighting, and only learned ones
				continue
			var m: Dictionary = DB.moves[b.moves[i]]
			var left: float = c.cds.get(b.moves[i], 0.0) if alive else 0.0
			var queued: bool = alive and c.order_move == b.moves[i]
			_put(key, {"icon": "kind:" + m.kind, "tint": DB.el_color(m.element), "el": m.element, "cd": left / float(m.cooldown), "secs": ceilf(left),
				"on": queued, "dim": b.hp <= 0.0, "mark": _matchup(m)}, dt)
			if key in held.values() or queued: _tip = [m.name, DB.el_color(m.element), btns[key].pos]
	var stones := Game.count(stone)
	_put("throw", {"icon": "item:" + stone, "tint": Color("#1d4a52"), "count": stones, "dim": stones == 0 or not (_near or pl.lock != null), "zoom": 1.3, "on": pl.lock != null and stones > 0,
		"next": _beat() if stones > 0 and is_instance_valid(pl.lock) and not pl.lock.echo and pl.lock.hp_ratio() < 0.3 else -1.0}, dt)
	var baits := Game.count(bait_i)
	_put("bait", {"icon": "item:" + bait_i, "tint": UI.INK, "count": baits, "dim": baits == 0 or not (_wild or _war), "zoom": 1.25}, dt)
	# a remedy at hand, only in a fight and only while the companion ails
	var ails := _war and not b.is_empty() and Game.count("clear_tonic") > 0 and Game.can_cure(b)
	_put("tonic", {"icon": "item:clear_tonic", "tint": UI.INK, "count": Game.count("clear_tonic"), "zoom": 1.25, "on": true,
		"cap": "T" if hints.device == "keys" else ("X" if hints.device == "pad" and not btns.has("use") else "")}, dt, ails)
	_put("lock", {"icon": "lock", "tint": UI.INK, "on": pl.lock != null, "next": _beat() if _war and pl.lock == null else -1.0}, dt, _wild or _war or pl.lock != null)
	_put("unlock", {"icon": "lock", "tint": UI.INK, "struck": true}, dt, pl.lock != null)
	_put("jump", {"icon": "jump", "tint": UI.INK}, dt)
	var danger := CombatMarks.attackers(pl).any(func(b): return b.target == pl and b._cast > 0.0)
	_put("dodge", {"icon": "dodge", "tint": UI.INK, "on": danger, "next": _beat() if danger else -1.0}, dt, _war)
	_put("crouch", {"icon": "crouch", "tint": UI.INK, "on": pl.crouching}, dt, _wild or pl.crouching)
	_put("menu", {"icon": "satchel", "tint": UI.INK}, dt)
	swap_t = maxf(0.0, swap_t - dt)
	_mates = range(P.party.size()).filter(func(i): return i != int(P.active)).slice(0, 4)
	for i in 4:
		if i >= _mates.size():
			_b[MATES[i]].visible = false
			continue
		var m: Dictionary = P.party[_mates[i]]
		var n: HudMate = _b[MATES[i]]
		if n.who != m.id: n.who = m.id; n.queue_redraw()
		_put(MATES[i], {"level": int(m.level), "tint": DB.el_color(DB.beasts[m.id].elements[0]), "hp": snappedf(m.hp / float(Rules.stat(m, "hp")), 0.02), "dim": m.hp <= 0.0,
			"cd": swap_t / SWAP_WAIT, "cap": str(i + 5) if hints.device == "keys" else ""}, dt)
	# a small camera once the Warden has stood still a moment, out of any fight
	_stood = _stood + dt if not _war and pl.grounded and not pl.riding and not pl.swimming and not pl.climbing and pl.speed_now < 0.1 else 0.0
	_put("photo", {"icon": "camera", "tint": UI.INK}, dt, _stood > 1.2)
	_put("ride", {"icon": "ride", "tint": UI.INK, "on": pl.riding}, dt, alive and c.def.ride)
	# out of a fight the controls stand back; a fight or a finger brings them forward
	_fight = 4.0 if pl.lock != null or P.hp < _last_hp - 0.5 else maxf(0.0, _fight - dt)
	_last_hp = P.hp
	for k in _b:
		var n: HudButton = _b[k]
		var full: bool = _fight > 0.0 or n.down or n.st.get("on", false)
		n.modulate.a = move_toward(n.modulate.a, 1.0 if full else 0.7, dt * (8.0 if full else 2.0))
	_move_tip.show_state([_tip])

func _draw_tip() -> void:
	if _tip.is_empty(): return
	var t: String = _tip[0]
	var col: Color = _tip[1]
	var at: Vector2 = _tip[2] + Vector2(0, -48)
	var w := UI.width(t, 16, UI.display())
	at.x = clampf(at.x, w * 0.5 + 22, size.x - w * 0.5 - 22)
	UI.ribbon(_move_tip, at, w + 8, 24, Color(UI.INK, 0.94), col)
	UI.text(_move_tip, at + Vector2(0, 5), t, 16, UI.CREAM, 1, UI.display(), false)

# ---- input ----
func _unhandled_input(e: InputEvent) -> void:
	if pl == null or not visible: return
	if e is InputEventScreenTouch or e is InputEventScreenDrag: hints.device = "touch"
	elif e is InputEventKey or (e is InputEventMouseButton and e.device != InputEvent.DEVICE_ID_EMULATION): hints.device = "keys"
	elif e is InputEventJoypadButton or (e is InputEventJoypadMotion and FocusNav.pushed(e, 0.4)): hints.device = "pad"
	e = make_input_local(e)
	if bonding and is_instance_valid(bonding) and bonding.phase in ["pulse", "wait", "hush"]:
		# a finger, a real click (not the one a finger pretends to make), a key, or A, X or the right shoulder
		if (e is InputEventScreenTouch and e.pressed) or (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and e.device != InputEvent.DEVICE_ID_EMULATION) \
			or (e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_SPACE, KEY_F, KEY_E]) \
			or (e is InputEventJoypadButton and e.pressed and e.button_index in [JOY_BUTTON_A, JOY_BUTTON_X, JOY_BUTTON_RIGHT_SHOULDER]): bonding.tap()
		return
	if e is InputEventScreenTouch: _touch(e.index, e.position, e.pressed)
	elif e is InputEventScreenDrag:
		if e.index == stick_id: _stick(e.position)
		elif pinch_id != -1 and e.index in [look_id, pinch_id]: _pinch(e.index, e.position)
		elif e.index == look_id: _looking = e.position; _look(e.relative)
	elif e is InputEventMouseMotion and (e.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE) or look_id == -2): _look(e.relative)
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: _zoom(pl.cam_dist - 0.4); Prefs.write(Game.P)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: _zoom(pl.cam_dist + 0.4); Prefs.write(Game.P)
		elif e.button_index == MOUSE_BUTTON_LEFT and e.device != InputEvent.DEVICE_ID_EMULATION:
			if e.pressed: 
				if not _press_at(e.position, -2): look_id = -2
			else: _release(-2); if look_id == -2: look_id = -1
	elif e is InputEventJoypadButton:
		var j: String = {JOY_BUTTON_A: "jump", JOY_BUTTON_B: "dodge", JOY_BUTTON_X: "use", JOY_BUTTON_Y: "beast", JOY_BUTTON_LEFT_SHOULDER: "lock", JOY_BUTTON_RIGHT_SHOULDER: "throw",
			JOY_BUTTON_LEFT_STICK: "bait", JOY_BUTTON_RIGHT_STICK: "crouch", JOY_BUTTON_DPAD_UP: "m0", JOY_BUTTON_DPAD_RIGHT: "m1", JOY_BUTTON_DPAD_DOWN: "m2", JOY_BUTTON_DPAD_LEFT: "m3",
			JOY_BUTTON_START: "menu", JOY_BUTTON_BACK: "map"}.get(e.button_index, "")
		if j == "jump": pl.jump_held = e.pressed
		if j == "beast":
			if e.pressed: _y_held = 0.0
			elif _y_held >= 0.0: _y_held = -1.0; act(j)
		elif j == "lock":      # held down it lets go
			if e.pressed: _lb_held = 0.0
			elif _lb_held >= 0.0: _lb_held = -1.0; act(j)
		elif j != "" and e.pressed: act(j)
	elif e is InputEventJoypadMotion and e.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]:
		# the triggers: left mounts and dismounts, right opens what is known of the foe
		var held_now: bool = e.axis_value > 0.5
		if held_now and not _pulled.get(e.axis, false): act("ride" if e.axis == JOY_AXIS_TRIGGER_LEFT else "info")
		_pulled[e.axis] = held_now
	elif e is InputEventKey and not e.echo:
		var k: String = {KEY_SPACE: "jump", KEY_1: "m0", KEY_2: "m1", KEY_3: "m2", KEY_4: "m3", KEY_5: "p0", KEY_6: "p1", KEY_7: "p2", KEY_8: "p3", KEY_F: "throw", KEY_E: "use", KEY_Q: "lock", KEY_Z: "unlock", KEY_C: "crouch", KEY_R: "ride", KEY_TAB: "menu", KEY_M: "map", KEY_ESCAPE: "menu", KEY_X: "beast", KEY_B: "bait", KEY_T: "tonic", KEY_CTRL: "dodge", KEY_ALT: "dodge"}.get(e.physical_keycode, "")
		if k == "jump": pl.jump_held = e.pressed
		if k != "" and e.pressed: act(k)
func _touch(i: int, p: Vector2, down: bool) -> void:
	if down:
		if _press_at(p, i): return
		# how far across from the walking side the finger came down
		var across := 1.0 - p.x / size.x if Game.lefty() else p.x / size.x
		if across < 0.42 and stick_id == -1: stick_id = i; stick_o = p; stick_p = p
		elif look_id == -1: look_id = i; _looking = p
		# a second finger on the looking half, with the first there too: the two pinch the lens
		elif pinch_id == -1 and across > 0.5 and (1.0 - _looking.x / size.x if Game.lefty() else _looking.x / size.x) > 0.5: pinch_id = i; _pinching = p
	else:
		if i == stick_id: stick_id = -1; pl.move_in = Vector2.ZERO; pl.sprint = false
		if i in [pinch_id, look_id] and pinch_id != -1: Prefs.write(Game.P)      # the pinch is over: keep the distance
		if i == pinch_id: pinch_id = -1
		elif i == look_id:
			look_id = pinch_id      # the finger that stays goes on looking
			_looking = _pinching
			pinch_id = -1
		_release(i)
var pinch_id := -1
var _looking := Vector2.ZERO
var _pinching := Vector2.ZERO
func _pinch(i: int, p: Vector2) -> void:
	var was := _looking.distance_to(_pinching)
	if i == look_id: _looking = p
	else: _pinching = p
	var now := _looking.distance_to(_pinching)
	if was > 20.0 and now > 20.0: _zoom(pl.cam_dist * was / now)      # fingers apart, lens nearer
func _zoom(d: float) -> void:
	pl.cam_dist = clampf(d, 2.6, 5.0)
	Game.P.settings["zoom"] = snappedf(pl.cam_dist, 0.01)
func _press_at(p: Vector2, i: int) -> bool:
	# the nearest control whose touch circle holds the finger
	var best := ""
	var near := 1.15
	for b in btns:
		if _b.has(b) and not _b[b].visible: continue
		var d: float = p.distance_to(btns[b].pos) / maxf(btns[b].r, 32.0)         # no target under 64 px
		if btns[b].has("rect") and btns[b].rect.has_point(p): d = 0.0
		if d < near:
			near = d
			best = b
	if best == "": return false
	held[i] = best
	if best == "jump": pl.jump_held = true
	act(best)
	return true
func _release(i: int) -> void:
	if held.get(i, "") == "jump": pl.jump_held = false
	held.erase(i)
func _stick(p: Vector2) -> void:
	stick_p = p; var d := p - stick_o; var R := 62.0; if d.length() > R * 1.9: stick_o = p - d.normalized() * R * 1.9
	pl.move_in = (d / R).limit_length(1.0); pl.sprint = d.length() > R * 1.35
func _look(r: Vector2) -> void:
	var s: float = 0.0042 * float(Game.P.settings.sens); if hints: hints.looked += r.length() * s
	pl.looked = 0.0; pl.cam_yaw -= r.x * s; pl.cam_pitch = clampf(pl.cam_pitch - r.y * s, -1.2, 0.55)
func act(k: String) -> void:
	if pl.busy and k != "menu" or pl.downed: return
	match k:
		"photo": main.photo.open()
		"info": _strip.open = not _strip.open
		"jump": pl.jump()
		"dodge": pl.dodge()
		"crouch": pl.crouching = not pl.crouching
		"ride": pl.toggle_ride()
		"lock": main.aim()
		"unlock": main.unaim()
		"menu":
			if not main.menu.visible and Guide.TABS.has(hints.current): main.menu.open(Guide.TABS[hints.current])
			else: main.menu.toggle()
		"map": main.menu.open("Map")
		"use":
			# amid a fight with nothing to use here, the same press gives the remedy (the pad has no button to spare)
			if _b.tonic.visible and not btns.has("use"): act("tonic")
			else: main.interact()
		"throw": main.throw_stone(stone)
		"bait": main.throw_bait(bait_i)
		"tonic":
			if _b.tonic.visible and Game.use_on(Game.active_beast(), "clear_tonic"): main.sync_companion()
		"beast": main.order_toggle()
		"next":      # the next of the party who can stand
			var n: int = Game.P.party.size()
			for o in range(1, n):
				var i := (int(Game.P.active) + o) % n
				if Game.P.party[i].hp > 0.0:
					if swap_t <= 0.0 and main.swap(i): swap_t = SWAP_WAIT if _war else 0.8
					break
		"p0", "p1", "p2", "p3":
			var i := int(k[1])
			if i < _mates.size() and swap_t <= 0.0 and main.swap(_mates[i]): swap_t = SWAP_WAIT if _war else 0.8
		"m0", "m1", "m2", "m3": main.order_move(int(k[1]))
