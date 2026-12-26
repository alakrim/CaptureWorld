class_name MenuOptions
## Settings and playing together.

static func _row(p: Node, icon: String, name: String, hint := "") -> HBoxContainer:
	var r := Kit.hbox(p, 12)
	r.custom_minimum_size.y = 50
	var a := Kit.art(r, Vector2(34, 46), func(c: Control): UI.icon(c, icon, c.size * 0.5, 24, UI.BRASS.lightened(0.2), false))
	a.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var t := Kit.vbox(r, -3)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	Kit.label(t, name, 19, UI.CREAM, UI.display())
	if hint != "": Kit.label(t, hint, 13, UI.FADED, null, true)
	return r

static func _choice(p: Node, t: String, on: bool, f: Callable) -> void:
	var b := Kit.button(p, t, f, on, true)
	b.custom_minimum_size.x = 82
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER

static func _slider(p: Node, lo: float, hi: float, step: float, value: float, wide := 320) -> HSlider:
	var sl := HSlider.new()
	sl.min_value = lo
	sl.max_value = hi
	sl.step = step
	sl.value = value
	sl.custom_minimum_size = Vector2(wide, 44)
	sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sl.add_theme_icon_override("grabber", UI.icon_texture_sized("diamond", 30))
	sl.add_theme_icon_override("grabber_highlight", UI.icon_texture_sized("diamond", 34))
	p.add_child(sl)
	return sl

static func _switch(p: Node, value: bool, f: Callable) -> void:
	var s := Switch.new(value)
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	s.pressed.connect(func():
		Sfx.play("click")
		s.flip(not s.on)
		f.call(s.on))
	p.add_child(s)

static func options(m: GameMenu) -> void:
	var sheet := Kit.sheet(m.body, 22)
	sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var col := Kit.scroll(sheet)
	settings(col, m.again, true)
	m.keep_scroll("options", col)

## The switches themselves, shared with the title screen. `again` redraws after a choice.
static func settings(col: Node, again: Callable, journey := false) -> void:
	var S: Dictionary = Game.P.settings
	var keep := func(): Prefs.write(Game.P)      # every choice is kept the moment it is made
	Kit.heading(col, "Feel")
	for q in [["ride", "Camera speed", "sens", 0.3, 2.5], ["talk", "Volume", "vol", 0.0, 1.0], ["el:gale", "Music", "music", 0.0, 1.0]]:
		var r := _row(col, q[0], q[1])
		_slider(r, q[3], q[4], 0.05, S.get(q[2], 0.7)).value_changed.connect(func(v):
			S[q[2]] = v
			keep.call())
	var far := _row(col, "lock", "Camera", "Near or far. Two fingers pinch it too.")
	var near := Kit.label(far, "Near", 13, UI.FADED)
	near.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var zs := _slider(far, 2.6, 5.0, 0.1, Game.zoom(), 250)
	Kit.label(far, "Far", 13, UI.FADED).size_flags_vertical = Control.SIZE_SHRINK_CENTER
	zs.value_changed.connect(func(v):
		S["zoom"] = v
		keep.call()
		if Game.world and Game.world.main.player: Game.world.main.player.cam_dist = v)
	_switch(_row(col, "map", "Small chart", "The round map in the corner, with the levels of the beasts about you."), S.get("chart", true), func(v):
		S["chart"] = v
		keep.call())
	_switch(_row(col, "ride", "Left-handed", "Walk with the right thumb; the buttons move to the left."), Game.lefty(), func(v):
		S["lefty"] = v
		keep.call())
	_switch(_row(col, "heart", "Gentle fighting", "Your beast holds back the last blow once the bond is 25."), Game.P.get("gentle", true), func(v):
		Game.P["gentle"] = v
		keep.call())
	_switch(_row(col, "el:stone", "Camera shake", "A jolt when heavy blows land."), Game.P.get("shake", true), func(v):
		Game.P["shake"] = v
		keep.call())
	_switch(_row(col, "talk", "Guidance", "Short hints beside the controls while you learn."), S.get("hints", true), func(v):
		S["hints"] = v
		keep.call())
	Kit.heading(col, "Picture")
	var q := _row(col, "wx:clear", "Detail", "Takes effect the next time you start.")
	for i in 3:
		_choice(q, ["Low", "Medium", "High"][i], int(S.get("quality", Game.quality)) == i, func():
			S["quality"] = i
			keep.call()
			again.call())
	var pace := _row(col, "sprint", "Frames a second", "Fewer keep the device cool and the battery full.")
	for z in [["30", 30], ["60", 60], ["As many as it can", 0]]:
		_choice(pace, z[0], Game.goal_fps() == z[1], func():
			S["fps"] = z[1]
			keep.call()
			Game.apply_fps()
			again.call())
	var u := _row(col, "satchel", "Text and button size")
	for z in [["Small", 1.0], ["Normal", 1.15], ["Large", 1.3], ["Largest", 1.45]]:
		_choice(u, z[0], absf(Game.ui_scale() - z[1]) <= 0.01, func():
			S["ui"] = z[1]
			keep.call()
			Game.apply_ui()
			again.call())
	var bench := _row(col, "wx:storm", "Benchmark", "Thirteen short scenes, then the wood with things left out: about three minutes. Your journey is saved first.")
	var runs := Bench.kept()
	if not runs.is_empty(): _choice(bench, "Last result", false, func(): Bench.page(bench.get_tree(), runs[-1]))
	_choice(bench, "Start", true, func(): Bench.ask(bench.get_tree()))
	if journey:
		Kit.heading(col, "Journey")
		Kit.button(col, "Save now", func():
			Game.save()
			Game.toast.emit("Saved", UI.CREAM), true, true, "check").size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	if not Game.touch():
		var keys := Kit.flow(col, 6)
		for k in ["WASD move", "Shift run", "Space jump and glide", "C crouch", "Ctrl dodge", "Q aim and attack", "Z let go", "X send or call back", "1–4 moves", "F bondstone", "B bait", "E use", "R ride", "Tab journal"]:
			Kit.chip(keys, k, "", UI.BRASS_DIM, 14)

## Your name, then the two ways of walking together side by side: open your island, or visit.
static func coop(m: GameMenu) -> void:
	var col := Kit.scroll(m.body)
	col.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	var page := Kit.vbox(col, 12)
	page.custom_minimum_size.x = 780
	page.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	Kit.label(page, "Up to six Wardens share the host's island. Everyone keeps their own beasts, satchel and tasks.", 17, UI.PARCH, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var named := Kit.sheet(page, 12)
	named.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var n := _row(named, "paw", "Your name")
	n.custom_minimum_size.x = 460
	var ne := LineEdit.new()
	ne.text = Game.P.name
	ne.max_length = 16
	ne.custom_minimum_size = Vector2(260, 46)
	ne.text_changed.connect(func(t): Game.P.name = t)
	n.add_child(ne)
	Kit.typed(ne, m)
	if OS.has_feature("web"):
		Kit.label(page, "Browsers cannot open this kind of connection. Playing together works in the Android and computer versions.", 17, UI.BAD, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		return
	if Net.online:
		var here := _way(page, "coop", "Hosting" if m.multiplayer.is_server() else "Visiting")
		var who := "Friends join at " + ", ".join(Net.addresses()) if m.multiplayer.is_server() else "You are on a friend's island"
		Kit.label(here, "%s. %d other Warden(s) here." % [who, m.multiplayer.get_peers().size()], 18, UI.GOOD, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Kit.button(here, "Leave", func():
			Net.leave()
			m.again(), false, true, "cross")
		return
	var ways := Kit.hbox(page, 12)
	var open := _way(ways, "campfire", "Open your island")
	Kit.label(open, "Friends on the same network join by your address. Over the internet, port %d must be open." % Net.PORT, 15, UI.FADED, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_spring(open)
	Kit.button(open, "Host my world", func():
		Net.host()
		m.again(), true, true, "campfire")
	var visit := _way(ways, "pin", "Visit a friend")
	Kit.label(visit, "Ask your friend for the address their journal shows, and type it here.", 15, UI.FADED, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_spring(visit)
	var r := Kit.hbox(visit, 10)
	var e := LineEdit.new()
	e.text = m._ip
	e.custom_minimum_size = Vector2(200, 46)
	e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	e.text_changed.connect(func(t): m._ip = t)
	e.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_URL
	r.add_child(e)
	Kit.typed(e, m)
	Kit.button(r, "Join", func():
		Net.join(m._ip.strip_edges())
		m.again(), true, true, "next").custom_minimum_size.x = 110

static func _spring(p: Node) -> void:
	var s := Control.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.add_child(s)

# A card for one way of playing: its sign, its name, what it asks of you.
static func _way(p: Node, icon: String, title: String) -> VBoxContainer:
	var sheet := Kit.sheet(p, 18)
	sheet.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sheet.custom_minimum_size.y = 236
	var v := Kit.vbox(sheet, 8)
	var a := Kit.art(v, Vector2(0, 68), func(c: Control):
		var at := Vector2(c.size.x * 0.5, 34)
		UI.glow(c, at, 74, 46, Color(0.7, 0.9, 0.8, 0.26))
		UI.diamond(c, at, 32.0, Color(UI.DEEP, 0.85), UI.BRASS, 1.5)
		UI.icon(c, icon, at, 32, UI.CREAM, false))
	a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	Kit.label(v, title, 22, UI.CREAM, UI.display()).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return v
