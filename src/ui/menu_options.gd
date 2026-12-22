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
	Kit.heading(col, "Feel")
	for q in [["ride", "Camera speed", "sens", 0.3, 2.5], ["talk", "Volume", "vol", 0.0, 1.0], ["el:gale", "Music", "music", 0.0, 1.0]]:
		var r := _row(col, q[0], q[1])
		var sl := HSlider.new()
		sl.min_value = q[3]
		sl.max_value = q[4]
		sl.step = 0.05
		sl.value = S.get(q[2], 0.7)
		sl.custom_minimum_size = Vector2(320, 44)
		sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		sl.add_theme_icon_override("grabber", UI.icon_texture_sized("diamond", 30))
		sl.add_theme_icon_override("grabber_highlight", UI.icon_texture_sized("diamond", 34))
		sl.value_changed.connect(func(v): S[q[2]] = v)
		r.add_child(sl)
	_switch(_row(col, "heart", "Gentle fighting", "Your beast holds back the last blow once the bond is 25."), Game.P.get("gentle", true), func(v): Game.P["gentle"] = v)
	_switch(_row(col, "el:stone", "Camera shake", "A jolt when heavy blows land."), Game.P.get("shake", true), func(v): Game.P["shake"] = v)
	_switch(_row(col, "talk", "Guidance", "Short hints beside the controls while you learn."), S.get("hints", true), func(v): S["hints"] = v)
	Kit.heading(col, "Picture")
	var q := _row(col, "wx:clear", "Detail", "Takes effect the next time you start.")
	for i in 3:
		_choice(q, ["Low", "Medium", "High"][i], int(S.get("quality", Game.quality)) == i, func():
			S["quality"] = i
			again.call())
	var u := _row(col, "satchel", "Text and button size")
	for z in [["Small", 1.0], ["Normal", 1.15], ["Large", 1.3], ["Largest", 1.45]]:
		_choice(u, z[0], absf(Game.ui_scale() - z[1]) <= 0.01, func():
			S["ui"] = z[1]
			Game.apply_ui()
			again.call())
	if journey:
		Kit.heading(col, "Journey")
		Kit.button(col, "Save now", func():
			Game.save()
			Game.toast.emit("Saved", UI.CREAM), true, true, "check").size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	if not Game.touch():
		var keys := Kit.flow(col, 6)
		for k in ["WASD move", "Shift run", "Space jump and glide", "C crouch", "Ctrl dodge", "Q lock on", "X send beast", "1–4 moves", "F bondstone", "B bait", "E use", "R ride", "Tab journal"]:
			Kit.chip(keys, k, "", UI.BRASS_DIM, 14)

static func coop(m: GameMenu) -> void:
	var sheet := Kit.sheet(m.body, 26)
	sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sheet.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	sheet.custom_minimum_size.x = 620
	var col := Kit.scroll(sheet)
	var a := Kit.art(col, Vector2(0, 84), func(c: Control):
		var at := Vector2(c.size.x * 0.5, 42)
		UI.glow(c, at, 90, 60, Color(0.7, 0.9, 0.8, 0.3))
		UI.diamond(c, at, 40.0, Color(UI.DEEP, 0.85), UI.BRASS, 1.6)
		UI.icon(c, "coop", at, 42, UI.CREAM, false))
	a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	Kit.label(col, "Up to six Wardens share the host's island. Everyone keeps their own beasts, satchel and tasks.", 16, UI.PARCH, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var n := _row(col, "paw", "Your name")
	var ne := LineEdit.new()
	ne.text = Game.P.name
	ne.max_length = 16
	ne.custom_minimum_size = Vector2(280, 46)
	ne.text_changed.connect(func(t): Game.P.name = t)
	n.add_child(ne)
	if OS.has_feature("web"):
		Kit.label(col, "Browsers cannot open this kind of connection. Playing together works in the Android and computer versions.", 17, UI.BAD, null, true)
		return
	if Net.online:
		var who := "Hosting on " + ", ".join(Net.addresses()) if m.multiplayer.is_server() else "Visiting"
		Kit.label(col, "%s. %d other Warden(s) here." % [who, m.multiplayer.get_peers().size()], 18, UI.GOOD, null, true)
		Kit.button(col, "Leave", func():
			Net.leave()
			m.again(), false, true, "cross")
	else:
		Kit.heading(col, "Open your island")
		Kit.button(col, "Host my world", func():
			Net.host()
			m.again(), true, true, "campfire")
		Kit.label(col, "Friends on the same network join by your address. Over the internet, port %d must be open." % Net.PORT, 14, UI.FADED, null, true)
		Kit.heading(col, "Or visit a friend")
		var r := Kit.hbox(col, 10)
		var e := LineEdit.new()
		e.text = m._ip
		e.custom_minimum_size = Vector2(280, 46)
		e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		e.text_changed.connect(func(t): m._ip = t)
		r.add_child(e)
		Kit.button(r, "Join", func():
			Net.join(m._ip.strip_edges())
			m.again(), true, true, "next")
