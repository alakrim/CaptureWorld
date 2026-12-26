class_name Title extends Control
## The front of the game: the living Vale behind the lettering, and the first steps of a journey.
## While it is up the game runs on a blank stand-in profile, so nothing here touches the save.

const LOGO := preload("res://assets/ui/logo.png")
const HOUR := 0.705                       # golden hour
const MEADOW := Vector2(2.0, 428.0)       # near here new journeys begin
const LOOKS := [["warden", "Trail coat"], ["warden_b", "Field coat"]]
## id: [one line of character, two things it is good at as [icon, word]]
const COMPANIONS := {
	"ignis": ["Proud. It judges, then stays.", [["kind:melee", "Hits hard"], ["st:burn", "Burns"]]],
	"ewerlin": ["Gentle. It pours a drink for friends.", [["kind:buff", "Shields"], ["kind:heal", "Heals"]]],
	"sowkin": ["Busy. It plants wherever it goes.", [["kind:dash", "Quick"], ["kind:heal", "Mends"]]]}
const THUMB := 64.0                       # tall enough for a thumb on a small phone
const CARD_H := 118.0

## Someone standing in the meadow to be looked at.
class Figure extends Player:
	var look := ""
	func _ready() -> void: model = make_human(look, self)
	func _process(dt: float) -> void:
		_t += dt
		pose(dt)

var main: Node
var stage_at := MEADOW                    # a clear patch found once the island is up
var page := ""
var flight: Flight
var cam: Camera3D                         # the camera for the meadow pages
var saved: Dictionary                     # the real profile, set aside while the title is up
var stand: Dictionary                     # the blank one in its place
var has_journey := false
var warden_name := "Warden"
var look := "warden"
var pick := "ignis"
var ready_world := false
var _ui: Control
var _shade: Art
var _veil: Art
var _figure: Figure
var _spin := 0.0
var _drag := -1.0
var _beasts := {}                         # id -> {m, home, low, forward}
var _tags := {}
var _stage: Node3D
var _warm: Warmup
var _waked := 0.0                         # how much of that is done, for the line under the logo
var _fade := 1.0                          # the calm gradient before the world is ready
var _ip := "192.168.1."

class Art extends Control:
	var paint: Callable
	func _draw() -> void:
		if paint.is_valid(): paint.call(self)

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = UI.theme()
	mouse_filter = MOUSE_FILTER_PASS
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	saved = Game.P
	has_journey = Game.has_save() and not saved.get("party", []).is_empty()
	if has_journey: warden_name = saved.name
	Game.new_profile("", "")
	stand = Game.P
	_carry(saved, Game.P)
	Game.P.clock = HOUR
	Game.biome = "verdant_vale"
	Game.apply_ui()
	_shade = _layer(_draw_shade)
	_ui = Control.new()
	_ui.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_ui.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_ui)
	_veil = _layer(_draw_veil)
	_inset()
	go("home", false)
	_wake.call_deferred()
	# a turned phone, a resized window, another text size: the page is laid again
	resized.connect(func():
		_inset()
		_ui_show.call_deferred())

## Settings travel with the player, whichever profile is in hand.
func _carry(from: Dictionary, to: Dictionary) -> void:
	if from.has("settings"): to.settings = from.settings
	for k in ["gentle", "shake"]:
		if from.has(k): to[k] = from[k]

func _layer(paint: Callable) -> Art:
	var a := Art.new()
	a.paint = paint
	a.mouse_filter = MOUSE_FILTER_IGNORE
	a.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(a)
	return a

# The words are already on screen; now the island is raised behind them.
func _wake() -> void:
	for i in 3: await get_tree().process_frame
	if not is_inside_tree() or is_queued_for_deletion(): return
	main.make_world()
	var W: World = Game.world
	W.eco.set_process(false)
	flight = Flight.new()
	add_child(flight)
	W.update_focus(Flight.ground_ahead(flight.cam))
	cam = Camera3D.new()
	cam.near = 0.2
	cam.far = 2600.0
	add_child(cam)
	_find_stage()
	_wildlife()
	# while the veil is up every shader is made ready; a phone does this once, later starts pass through it in a moment
	_warm = Warmup.begin(self, W.airs()); var since := Time.get_ticks_msec()
	while is_instance_valid(_warm) and not _warm.done and Time.get_ticks_msec() - since < 20000:
		_waked = maxf(_waked, _warm.share); _veil.queue_redraw()
		await get_tree().process_frame
		if not is_inside_tree() or is_queued_for_deletion(): return
	_waked = 1.0
	ready_world = true
	_ui_show()

# A patch with no bush or trunk in it, nor between it and either camera, wherever the island was rebuilt to.
func _find_stage() -> void:
	var W: World = Game.world
	var best := 1e9
	for j in range(-6, 7):
		for i in range(-8, 9):
			var at := MEADOW + Vector2(i * 3.0, j * 3.0)
			var cost := at.distance_to(MEADOW) * 0.05 + absf(W.height_at(at.x - 3, at.y) - W.height_at(at.x + 3, at.y)) + absf(W.height_at(at.x, at.y + 5) - W.height_at(at.x, at.y - 3))
			for q in W.props_around(Vector3(at.x, 0, at.y), 14.0):
				var d := Vector2(q.pos.x, q.pos.z) - at
				# the stage itself and the sight line to it, and a little way behind
				if d.y > -9.0 and d.y < 8.0 and absf(d.x) < 4.5 + q.scale: cost += 3.0 if q.type != "flowerpatch" else 0.1
			if cost < best:
				best = cost
				stage_at = at

func _wildlife() -> void:
	var E: Ecosystem = Game.world.eco
	flight.wildlife(E)
	for h in [["flora_grazor", 34.0, 410.0, 3], ["daisel", -28.0, 412.0, 4], ["sowkin", 58.0, 404.0, 2], ["flora_grazor", -56.0, 398.0, 2], ["bramlet", 8.0, 405.0, 2]]:
		if not DB.beasts.has(h[0]): continue
		for i in h[3]:
			var b := E.spawn(h[0], 4, Vector3(h[1] + i * 2.6 - 3.0, 0, h[2] + (i % 2) * 3.0))
			b.model.pose = "graze"
	for i in 7:
		var b := E.spawn("piffinch", 4, Vector3(-60.0 + i * 19.0, 0, 372.0 + (i % 3) * 9.0))
		b.alt = 13.0 + (i % 3) * 3.0
		b.alt_goal = b.alt
		b.state = "wander"
		b.goal = b.global_position + Vector3(90, 0, -20)
		b._st = 60.0

# ---- pages ----
func go(to: String, fade := true) -> void:
	if to == page: return
	var move := (to in ["warden", "starter"]) or (page in ["warden", "starter"])
	page = to
	if fade and move:
		var tw := create_tween()
		tw.tween_method(_set_veil, 0.0, 1.0, 0.18)
		tw.tween_callback(_ui_show)
		tw.tween_method(_set_veil, 1.0, 0.0, 0.3)
	else: _ui_show()

var _dim := 0.0
func _set_veil(v: float) -> void:
	_dim = v
	_veil.queue_redraw()

func _ui_show() -> void:
	for c in _ui.get_children():
		_ui.remove_child(c)
		c.queue_free()
	_tags.clear()
	var meadow := page in ["warden", "starter"]
	if ready_world:
		flight.active = not meadow
		if meadow:
			_set_stage()
			cam.make_current()
		else: flight.cam.make_current()
		if _figure: _figure.visible = page == "warden"
		if _stage: _stage.visible = page == "starter"
		_frame()
	match page:
		"home": _home()
		"warden": _warden()
		"starter": _starter()
		"join": _join()
		"options": _options()
	_shade.queue_redraw()
	_ui.modulate.a = 0.0
	create_tween().tween_property(_ui, "modulate:a", 1.0, 0.2)

func _column(x: float, y: float, w: float) -> VBoxContainer:
	var v := Kit.vbox(_ui, 10)
	v.position = Vector2(x, y)
	v.size.x = w
	v.custom_minimum_size.x = w
	return v

func _logo(y: float, w: float, centred := false) -> void:
	var t := TextureRect.new()
	t.texture = LOGO
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.size = Vector2(w, w * LOGO.get_height() / LOGO.get_width())
	t.position = Vector2((_view().x - w) * 0.5 if centred else 18.0, y)
	var m := ShaderMaterial.new()
	m.shader = load("res://src/ui/logo.gdshader")
	t.material = m
	t.mouse_filter = MOUSE_FILTER_IGNORE
	_ui.add_child(t)

## The words keep clear of notches; the same on both sides, so the cards stay under the three.
func _inset() -> void:
	var e := Game.safe_edges()
	var side := maxf(e.x, e.z)
	_ui.offset_left = side
	_ui.offset_right = -side
	_ui.offset_top = e.y
	_ui.offset_bottom = -e.w

func _view() -> Vector2:
	var e := Game.safe_edges()
	return get_viewport_rect().size - Vector2(maxf(e.x, e.z) * 2.0, e.y + e.w)

func _home() -> void:
	var view := _view()
	# on a short screen the lettering gives way to the buttons, and then the last two share a line
	var tall := 22.0 + (104.0 + 10.0 if has_journey else 0.0) + 3.0 * (THUMB + 10.0)
	var w := clampf((view.y - tall - 52.0) / 0.236, 300.0, minf(560.0, view.x * 0.52))
	_logo(14.0, w)
	var x := 48.0
	var top := 14.0 + w * 0.236
	var tight := top + 26.0 + tall + 12.0 > view.y
	var v := _column(x, top + (8.0 if tight else 26.0), 340)
	var line := Art.new()
	line.custom_minimum_size = Vector2(340, 22)
	line.paint = func(c: Control): UI.text(c, Vector2(2, 16), "The beasts of Verdance belong to no one.", 19, UI.CREAM)
	v.add_child(line)
	if not ready_world: return
	if has_journey: _continue_card(v)
	_big(Kit.button(v, "New journey", func(): go("warden"), not has_journey))
	var last: Node = v
	if tight: last = Kit.hbox(v, 10)
	for b in [_big(Kit.button(last, "Join a friend", func(): go("join"))), _big(Kit.button(last, "Options", func(): go("options")))]:
		if tight: b.size_flags_horizontal = SIZE_EXPAND_FILL
	var ver := Art.new()
	ver.size = Vector2(120, 22)
	ver.position = view - Vector2(130, 28)
	ver.paint = func(c: Control): UI.text(c, Vector2(120, 16), "v" + str(ProjectSettings.get_setting("application/config/version")), 13, Color(UI.CREAM, 0.75), 2)
	_ui.add_child(ver)

func _big(b: Button) -> Button:
	b.custom_minimum_size.y = THUMB
	b.add_theme_font_size_override("font_size", 21)
	return b

func _continue_card(v: Node) -> void:
	var P := saved
	var where: String = DB.biomes[_region()].name
	var heads: Array = P.party.slice(0, 3).map(func(b): return UI.head(b.id))
	var t := Kit.tile(v, Vector2(340, 104), func(c: Kit.Tile):
		var r := Rect2(Vector2.ONE, c.size - Vector2(2, 2))
		UI.plate(c, r, Color("#d9b266"), UI.CREAM, 14.0)
		UI.text(c, Vector2(18, 36), "Continue", 28, UI.DEEP, 0, UI.display(), false)
		UI.text(c, Vector2(18, 64), "%s  ·  Day %d" % [P.name, int(P.day)], 18, UI.DEEP, 0, UI.bold(), false)
		UI.text(c, Vector2(18, 88), where, 17, Color("#3c3018"), 0, null, false)
		for i in heads.size():
			var at := Vector2(c.size.x - 34 - (heads.size() - 1 - i) * 42, 52)
			Kit.medal(c, at, 24, heads[i], DB.el_color(DB.beasts[P.party[i].id].elements[0]), UI.DEEP, true, 2.0),
		func(): _continue())
	t.tex = heads[0]

## Puts the real profile back if the blank one is still in hand (tests start the game directly).
func hand_back() -> void:
	if is_same(Game.P, stand):
		_carry(stand, saved)
		Game.P = saved

func _region() -> String:
	var p: Array = saved.pos
	return Game.world.biome_at(p[0], p[2])

func _continue() -> void:
	set_process(false)     # or this frame would still stamp the evening hour on the journey
	hand_back()
	main.start()

func _begin() -> void:
	set_process(false)
	var stand := Game.P
	Game.new_profile(warden_name.strip_edges() if warden_name.strip_edges() != "" else "Warden", pick)
	Game.P.look = look
	Game.P.party[0]["met"] = "hearthwall"
	# the first steps start on the road below the south gate, the village in view
	Game.P["tour"] = true
	var road: Vector3 = main.road_point(60.0)
	Game.P.pos = [road.x, road.y, road.z]
	_carry(stand, Game.P)
	main.start(true)

func _back(to: String) -> void:
	var b := _big(Kit.button(_ui, "Back", func(): go(to), false, true, "back"))
	b.position = Vector2(20, 12)
	b.size = Vector2(130, THUMB)

func _head_line(t: String) -> void:
	var a := Art.new()
	a.size = Vector2(_view().x, 70)
	a.position = Vector2(0, 14)
	a.paint = func(c: Control):
		UI.glow(c, Vector2(c.size.x * 0.5, 28), 330, 44, Color(0, 0.05, 0.03, 0.55))
		UI.text(c, Vector2(c.size.x * 0.5, 36), t, 28, UI.CREAM, 1, UI.display())
		UI.rule(c, Vector2(c.size.x * 0.5, 50), 170.0, UI.BRASS)
	a.mouse_filter = MOUSE_FILTER_IGNORE
	_ui.add_child(a)

func _warden() -> void:
	var view := _view()
	_back("home")
	var sheet := Kit.sheet(_ui, 18)
	sheet.position = Vector2(36, 84)
	sheet.custom_minimum_size = Vector2(390, 0)
	var whole := Kit.vbox(sheet, 8)
	# what does not fit scrolls; the way on is always in reach below it
	var v := Kit.scroll(whole)
	var window := v.get_parent() as ScrollContainer
	var room := view.y - 84.0 - 12.0 - 36.0 - THUMB - 8.0
	v.minimum_size_changed.connect(func(): window.custom_minimum_size = Vector2(350, minf(room, v.get_combined_minimum_size().y)))
	Kit.label(v, "Who walks out today?", 30, UI.CREAM, UI.display())
	Kit.heading(v, "Name")
	var e := LineEdit.new()
	e.text = warden_name
	e.max_length = 16
	e.custom_minimum_size = Vector2(340, 56)
	e.add_theme_font_size_override("font_size", 20)
	e.text_changed.connect(func(t: String): warden_name = t)
	v.add_child(e)
	Kit.typed(e, _ui)
	Kit.heading(v, "Look")
	var row := Kit.hbox(v, 10)
	for l in LOOKS:
		var b := Kit.button(row, l[1], func():
			look = l[0]
			_dress()
			_ui_show(), look == l[0])
		b.custom_minimum_size.y = THUMB
		b.size_flags_horizontal = SIZE_EXPAND_FILL
	Kit.label(v, "Drag to turn around.", 16, UI.FADED)
	if has_journey: Kit.label(v, "A new journey replaces the one you have.", 15, UI.BAD, null, true)
	_big(Kit.button(whole, "Meet your companion", func(): go("starter"), true, true, "next")).set_meta("first_focus", true)

## Width of one card, and where the row of cards begins.
func _card_w() -> float: return minf(360.0, (_view().x - 40.0 - 28.0) / 3.0)
func _cards_top() -> float: return _view().y - 12.0 - THUMB - 10.0 - CARD_H

func _starter() -> void:
	var view := _view()
	_back("warden")
	_head_line("Who walks with you?")
	var cw := _card_w()
	for i in DB.starters.size():
		var id: String = DB.starters[i]
		var t := Kit.tile(_ui, Vector2(cw, CARD_H), _draw_card.bind(id), _choose.bind(id))
		t.mouse_filter = MOUSE_FILTER_STOP
		t.selected = pick == id
		t.position = Vector2(view.x * 0.5 + (i - 1) * (cw + 14.0) - cw * 0.5, _cards_top())
		t.size = Vector2(cw, CARD_H)
		_tags[id] = t
	var b := _big(Kit.button(_ui, "Walk with %s" % DB.beasts[pick].name, _begin, true, true, "bondstone"))
	b.size = Vector2(360, THUMB)
	b.position = Vector2((view.x - 360.0) * 0.5, view.y - 12.0 - THUMB)

func _choose(id: String) -> void:
	if pick == id: return
	pick = id
	if _beasts.has(id): _beasts[id].m.habit("hop")
	_ui_show.call_deferred()

# Name and element, one line of character, what it is good at.
func _draw_card(c: Kit.Tile, id: String) -> void:
	var d: Dictionary = DB.beasts[id]
	var on: bool = pick == id
	var el: String = d.elements[0]
	var col: Color = DB.el_color(el)
	var r := Rect2(Vector2.ONE, c.size - Vector2(2, 2))
	UI.plate(c, r, Color("#2f5142", 0.96) if on else Color(UI.INK, 0.86), UI.BRASS.lightened(0.25) if on else Color(UI.BRASS, 0.45), 14.0)
	if on: UI.plate(c, r.grow(-4), Color(0, 0, 0, 0), Color(UI.BRASS.lightened(0.25), 0.7), 11.0)
	UI.text(c, Vector2(18, 36), d.name, 27, UI.CREAM, 0, UI.display(), false)
	var ew := UI.width(DB.elements.names[el], 17, UI.bold())
	var at := Vector2(c.size.x - 18.0 - ew, 30)
	UI.text(c, at, DB.elements.names[el], 17, col.lightened(0.5), 0, UI.bold(), false)
	UI.icon(c, "el:" + el, at + Vector2(-15, -6), 22, col.lightened(0.3), false)
	UI.text(c, Vector2(18, 66), COMPANIONS[id][0], 18, UI.PARCH, 0, null, false)
	var x := 18.0
	for g in COMPANIONS[id][1]:
		UI.icon(c, g[0], Vector2(x + 11, 94), 22, UI.BRASS.lightened(0.3), false)
		x += 28.0 + UI.text(c, Vector2(x + 27, 100), g[1], 18, UI.CREAM, 0, UI.bold(), false) + 18.0

func _join() -> void:
	var view := _view()
	_back("home")
	var sheet := Kit.sheet(_ui, 24)
	sheet.custom_minimum_size = Vector2(520, 0)
	sheet.position = Vector2((view.x - 520) * 0.5, 92)
	var v := Kit.vbox(sheet, 12)
	Kit.label(v, "Join a friend", 30, UI.CREAM, UI.display())
	if OS.has_feature("web"):
		Kit.label(v, "Browsers cannot open this kind of connection. Playing together works in the Android and computer versions.", 17, UI.PARCH, null, true)
	elif not has_journey:
		Kit.label(v, "Begin a journey of your own first. You bring your own beasts and satchel with you when you visit.", 17, UI.PARCH, null, true)
		Kit.button(v, "New journey", func(): go("warden"), true)
	else:
		Kit.label(v, "Your friend chooses \"Host my world\" in the journal and tells you the address shown there.", 16, UI.PARCH, null, true)
		var e := LineEdit.new()
		e.text = _ip
		e.custom_minimum_size = Vector2(0, 48)
		e.add_theme_font_size_override("font_size", 20)
		e.text_changed.connect(func(t: String): _ip = t)
		e.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_URL
		v.add_child(e)
		Kit.typed(e, _ui)
		Kit.button(v, "Join", func():
			var to := _ip.strip_edges()
			_continue()
			Net.join(to), true, true, "coop")

func _options() -> void:
	var view := _view()
	_back("home")
	var sheet := Kit.sheet(_ui, 20)
	var wide := minf(820.0, view.x - 60.0)
	sheet.position = Vector2((view.x - wide) * 0.5, 88)
	sheet.custom_minimum_size = Vector2(wide, view.y - 100.0)
	sheet.size = sheet.custom_minimum_size
	var col := Kit.scroll(sheet)
	MenuOptions.settings(col, func():
		_ui_show.call_deferred())

# ---- the meadow ----
func _ground(x: float, z: float) -> Vector3: return Vector3(x, Game.world.height_at(x, z), z)

func _dress() -> void:
	if _figure:
		_figure.queue_free()
		_figure = null
	if ready_world: _set_stage()

func _set_stage() -> void:
	var W: World = Game.world
	if _figure == null:
		_figure = Figure.new()
		_figure.look = look
		W.add_child(_figure)
		_figure.global_position = _ground(stage_at.x + 0.5, stage_at.y + 2.0)
		_figure.visible = page == "warden"
	if _stage: return
	_stage = Node3D.new()
	W.add_child(_stage)
	for i in DB.starters.size():
		var id: String = DB.starters[i]
		var m := BeastModel.new()
		_stage.add_child(m)
		m.setup(id)
		for k in 10: m.animate(0.05)
		var b := Studio.bounds(m)
		# as large as the card is wide, judged by what the lens sees: a tail that points away from it takes little room
		var seen := b.size.x * cos(TURN[i]) + b.size.z * absf(sin(TURN[i])) * 0.8
		var k := minf(1.24 / maxf(b.size.y, 0.1), 1.6 / maxf(seen, 0.1))
		m.scale = Vector3.ONE * k
		m.near_fade = 0.3
		_beasts[id] = {"m": m, "k": k, "tall": b.size.y * k, "home": Vector3.ZERO, "low": b.position.y, "forward": 1.0 if id == pick else 0.0}
	_place_beasts(1.0)

const TURN := [-0.85, 0.1, 0.45]
## The lens of the choosing: how far off, so that the three stand over their cards at any screen shape.
func _near() -> float: return get_viewport_rect().size.y / ((_card_w() + 14.0) / 1.85 * 2.0 * tan(deg_to_rad(20.0)))

func _place_beasts(dt: float) -> void:
	# on a low wide screen the tallest would reach into the heading: all three shrink by what is missing. Their heads
	# stand nearer the lens than their middle and look a sixth taller than measured
	var full := get_viewport_rect().size.y
	var room := (_cards_top() + Game.safe_edges().y - full * 0.065 - 62.0) / (full * 0.5 / (_near() * tan(deg_to_rad(20.0)))); var most := 0.1
	for q in _beasts.values(): most = maxf(most, q.tall)
	var fit := clampf(room / (most * 1.17), 0.6, 1.0)
	for i in DB.starters.size():
		var id: String = DB.starters[i]
		if not _beasts.has(id): continue
		var q: Dictionary = _beasts[id]
		q.forward = move_toward(q.forward, 1.0 if id == pick else 0.0, dt * 3.5)
		var f := smoothstep(0.0, 1.0, q.forward)
		q.home = _ground(stage_at.x + (i - 1) * 1.85, stage_at.y - 3.0 + absf(i - 1) * 0.12)
		var m: BeastModel = q.m
		m.scale = Vector3.ONE * q.k * fit
		m.position = q.home + Vector3(0, -q.low * q.k * fit, 0.3 * f)
		# facing the camera, a little turned so the shape reads
		m.rotation.y = PI - TURN[i] * (1.0 - f * 0.35)

## Where the meadow camera stands, by page.
func _frame() -> void:
	if Game.world.meadow: Game.world.meadow.mow(_lawn() if page == "starter" else PackedVector4Array())
	if not page in ["warden", "starter"]: return
	var view := _view()
	if page == "warden":
		var at := _figure.global_position
		cam.fov = 40
		cam.global_position = at + Vector3(-0.95, 1.55, 4.1)
		cam.look_at(at + Vector3(-1.0, 0.98, 0))
		Game.world.update_focus(at)
	else:
		# feet just above the cards, the lens near the height of their faces, tipped a little down
		var at := _ground(stage_at.x, stage_at.y - 3.0)
		var far := _near()
		var full := get_viewport_rect().size.y
		var f := full * 0.5 / tan(deg_to_rad(20.0))
		var tip := deg_to_rad(6.0)
		var h := far * tan(tip + atan((_cards_top() + Game.safe_edges().y - full * 0.065 - full * 0.5) / f))
		cam.fov = 40
		cam.global_position = at + Vector3(0, h, far)
		cam.rotation = Vector3(-tip, 0, 0)
		Game.world.update_focus(at)

# The grass lies low where the three stand and before them, so none is lost in it.
func _lawn() -> PackedVector4Array:
	var out := PackedVector4Array()
	for q in [[-1.85, 0.3], [0.0, 0.3], [1.85, 0.3]]: out.append(Vector4(stage_at.x + q[0], 0, stage_at.y - 3.0 + q[1], 1.9))
	out.append(Vector4(stage_at.x, 0, stage_at.y - 1.2, 2.6))
	return out

func _process(dt: float) -> void:
	if _fade > 0.0 and ready_world:
		_fade = maxf(0.0, _fade - dt / 1.1)
		_veil.queue_redraw()
		_ui.modulate.a = clampf(1.0 - _fade * 2.0, 0.0, 1.0)      # the words come once the great logo has gone
	if not ready_world: return
	Game.P.clock = HOUR
	if page == "warden" and _figure:
		_figure.model.rotation.y = PI + _spin
	if page == "starter":
		_place_beasts(dt)
		for id in _beasts:
			var m: BeastModel = _beasts[id].m
			m.pose = "idle"
			m.animate(minf(dt, 0.05))

func _unhandled_input(e: InputEvent) -> void:
	# a tap on the beast itself chooses it too
	if page == "starter" and e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		for id in _beasts:
			var mid: Vector3 = _beasts[id].m.position + Vector3(0, 0.6, 0)
			if cam.unproject_position(mid).distance_to(e.position) < _card_w() * 0.4: _choose(id)
		return
	if page != "warden": return
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_drag = e.position.x if e.pressed else -1.0
	elif e is InputEventMouseMotion and _drag >= 0.0:
		_spin += (e.position.x - _drag) * 0.012
		_drag = e.position.x

func _exit_tree() -> void:
	if not is_instance_valid(Game.world): return
	if Game.world.meadow: Game.world.meadow.mow(PackedVector4Array())
	if is_instance_valid(_figure): _figure.queue_free()
	if is_instance_valid(_stage): _stage.queue_free()

# ---- painted layers ----
func _draw_shade(c: Control) -> void:
	if page in ["warden", "starter"]: return
	var W := c.size.x
	var H := c.size.y
	var ink := Color(0.02, 0.09, 0.08)
	var a := 0.62 if page == "home" else 0.45
	var reach := W * (0.55 if page == "home" else 1.0)
	c.draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(reach, 0), Vector2(reach, H), Vector2(0, H)]),
		PackedColorArray([Color(ink, a), Color(ink, 0.0 if page == "home" else a), Color(ink, 0.0 if page == "home" else a), Color(ink, a)]))

func _draw_veil(c: Control) -> void:
	# before the island is ready: a calm evening sky under the logo
	if _fade > 0.0:
		var a := _fade
		var H := c.size.y
		var W := c.size.x
		c.draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(W, 0), Vector2(W, H * 0.62), Vector2(0, H * 0.62)]),
			PackedColorArray([Color(0.06, 0.13, 0.17, a), Color(0.06, 0.13, 0.17, a), Color(0.22, 0.34, 0.33, a), Color(0.22, 0.34, 0.33, a)]))
		c.draw_polygon(PackedVector2Array([Vector2(0, H * 0.62), Vector2(W, H * 0.62), Vector2(W, H), Vector2(0, H)]),
			PackedColorArray([Color(0.22, 0.34, 0.33, a), Color(0.22, 0.34, 0.33, a), Color(0.04, 0.09, 0.08, a), Color(0.04, 0.09, 0.08, a)]))
		var w := minf(640.0, W * 0.7)
		c.draw_texture_rect(LOGO, Rect2(Vector2((W - w) * 0.5, H * 0.36), Vector2(w, w * 0.236)), false, Color(1, 1, 1, a))
		UI.text(c, Vector2(W * 0.5, H * 0.36 + w * 0.236 + 34), "Waking the island…", 16, Color(UI.PARCH, a * 0.8), 1, null, false)
		var bar := Vector2(W * 0.5 - 90.0, H * 0.36 + w * 0.236 + 48.0)
		c.draw_rect(Rect2(bar, Vector2(180, 2)), Color(UI.PARCH, a * 0.18)); c.draw_rect(Rect2(bar, Vector2(180.0 * _waked, 2)), Color(UI.PARCH, a * 0.8))
	if _dim > 0.0: c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(0.03, 0.08, 0.07, _dim))
