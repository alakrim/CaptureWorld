class_name HUD extends Control
## Everything on screen while playing, drawn in one pass. Handles multi-touch itself.

var main: Node
var pl: Player
var stick_id := -1
var look_id := -1
var stick_o := Vector2.ZERO
var stick_p := Vector2.ZERO
var btns := {}                 # name -> {pos, r}
var held := {}                 # touch id -> button
var toasts: Array = []
var hint := ""
var bonding: Bonding
var font: Font
var stone := "stone_rough"
var bait_i := "sweet_berry"
var _flash_t := 0.0
var banner := ""
var banner_t := 0.0
const INK := Color(0.06, 0.09, 0.12, 0.62)
const LINE := Color(1, 1, 1, 0.85)

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; font = ThemeDB.fallback_font; Game.toast.connect(func(t, c): toasts.append([t, c, 3.4]); if toasts.size() > 5: toasts.pop_front())
func _layout() -> void:
	var R := size - Vector2(24, 18); var B := func(x: float, y: float, r: float): return {"pos": R + Vector2(x, y), "r": r}
	btns = {"beast": B.call(-88, -92, 52), "m0": B.call(-192, -44, 33), "m1": B.call(-196, -124, 33), "m2": B.call(-150, -194, 33), "m3": B.call(-68, -208, 33), "throw": B.call(-284, -52, 37), "bait": B.call(-292, -140, 27), "lock": B.call(-252, -208, 27), "jump": B.call(-44, -300, 35), "dodge": B.call(-128, -278, 28), "crouch": B.call(-204, -278, 24), "ride": B.call(-44, -384, 25), "menu": {"pos": Vector2(size.x - 46, 44), "r": 26.0}}
	if hint != "": btns["use"] = {"pos": Vector2(size.x * 0.5 + 170, size.y * 0.62), "r": 36.0}
func _process(dt: float) -> void:
	var pad := Game.safe_pad(); offset_left = pad.x; offset_right = -pad.y
	for t in toasts: t[2] -= dt
	toasts = toasts.filter(func(t): return t[2] > 0.0); banner_t = maxf(0.0, banner_t - dt); _flash_t += dt; _layout(); queue_redraw()

# ---- input ----
func _unhandled_input(e: InputEvent) -> void:
	if pl == null or not visible: return
	e = make_input_local(e)
	if bonding and is_instance_valid(bonding) and bonding.phase in ["pulse", "wait"]:
		if (e is InputEventScreenTouch and e.pressed) or (e is InputEventMouseButton and e.pressed and not DisplayServer.is_touchscreen_available()) or (e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_SPACE, KEY_F, KEY_E]): bonding.tap()
		return
	if e is InputEventScreenTouch: _touch(e.index, e.position, e.pressed)
	elif e is InputEventScreenDrag:
		if e.index == stick_id: _stick(e.position)
		elif e.index == look_id: _look(e.relative)
	elif e is InputEventMouseMotion and (e.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_MIDDLE) or look_id == -2): _look(e.relative)
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: pl.cam_dist = maxf(2.5, pl.cam_dist - 0.4)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: pl.cam_dist = minf(9.0, pl.cam_dist + 0.4)
		elif e.button_index == MOUSE_BUTTON_LEFT and e.device != InputEvent.DEVICE_ID_EMULATION:
			if e.pressed: 
				if not _press_at(e.position, -2): look_id = -2
			else: _release(-2); if look_id == -2: look_id = -1
	elif e is InputEventKey and not e.echo:
		var k: String = {KEY_SPACE: "jump", KEY_1: "m0", KEY_2: "m1", KEY_3: "m2", KEY_4: "m3", KEY_F: "throw", KEY_E: "use", KEY_Q: "lock", KEY_C: "crouch", KEY_R: "ride", KEY_TAB: "menu", KEY_M: "menu", KEY_ESCAPE: "menu", KEY_X: "beast", KEY_B: "bait", KEY_CTRL: "dodge", KEY_ALT: "dodge"}.get(e.physical_keycode, "")
		if k == "jump": pl.jump_held = e.pressed
		if k != "" and e.pressed: act(k)
func _touch(i: int, p: Vector2, down: bool) -> void:
	if down:
		if _press_at(p, i): return
		if p.x < size.x * 0.42 and stick_id == -1: stick_id = i; stick_o = p; stick_p = p
		elif look_id == -1: look_id = i
	else:
		if i == stick_id: stick_id = -1; pl.move_in = Vector2.ZERO; pl.sprint = false
		if i == look_id: look_id = -1
		_release(i)
func _press_at(p: Vector2, i: int) -> bool:
	for b in btns:
		if p.distance_to(btns[b].pos) >= btns[b].r * 1.15: continue
		held[i] = b
		if b == "jump": pl.jump_held = true
		act(b); return true
	return false
func _release(i: int) -> void:
	if held.get(i, "") == "jump": pl.jump_held = false
	held.erase(i)
func _stick(p: Vector2) -> void:
	stick_p = p; var d := p - stick_o; var R := 62.0; if d.length() > R * 1.9: stick_o = p - d.normalized() * R * 1.9
	pl.move_in = (d / R).limit_length(1.0); pl.sprint = d.length() > R * 1.35
func _look(r: Vector2) -> void:
	var s: float = 0.0042 * float(Game.P.settings.sens); pl.cam_yaw -= r.x * s; pl.cam_pitch = clampf(pl.cam_pitch - r.y * s, -1.2, 0.55)
func act(k: String) -> void:
	if pl.busy and k != "menu" or pl.downed: return
	match k:
		"jump": pl.jump()
		"dodge": pl.dodge()
		"crouch": pl.crouching = not pl.crouching
		"ride": pl.toggle_ride()
		"lock": pl.cycle_lock()
		"menu": main.menu.toggle()
		"use": main.interact()
		"throw": main.throw_stone(stone)
		"bait": main.throw_bait(bait_i)
		"beast": main.order_toggle()
		"m0", "m1", "m2", "m3": main.order_move(int(k[1]))

# ---- drawing ----
func _text(p: Vector2, t: String, sz: int, c := Color.WHITE, al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	var o := p; if al == HORIZONTAL_ALIGNMENT_CENTER: o.x -= (w if w > 0 else font.get_string_size(t, 0, -1, sz).x) * 0.5
	draw_string_outline(font, o, t, al if w > 0 else HORIZONTAL_ALIGNMENT_LEFT, w, sz, 5, Color(0, 0.03, 0.06, 0.55 * c.a)); draw_string(font, o, t, al if w > 0 else HORIZONTAL_ALIGNMENT_LEFT, w, sz, c)
func _bar(p: Vector2, w: float, h: float, v: float, c: Color) -> void: draw_rect(Rect2(p, Vector2(w, h)), Color(0, 0, 0, 0.5)); draw_rect(Rect2(p, Vector2(w * clampf(v, 0, 1), h)), c)
func _ico(k: String, p: Vector2, r: float, c := LINE) -> void:
	var L := func(a: Array, w := 2.6): draw_polyline(PackedVector2Array(a.map(func(v): return p + Vector2(v[0], v[1]) * r)), c, w, true)
	match k:
		"throw", "stone": draw_colored_polygon(PackedVector2Array(range(8).map(func(i): return p + Vector2.from_angle(i * PI / 4) * r * (0.62 if i % 2 == 0 else 0.22))), c)
		"jump": L.call([[-.4, .1], [0, -.35], [.4, .1]]); L.call([[-.4, .45], [0, 0], [.4, .45]])
		"dodge": L.call([[-.45, -.3], [0, 0], [-.45, .3]]); L.call([[0, -.3], [.45, 0], [0, .3]])
		"crouch": L.call([[-.4, -.15], [0, .25], [.4, -.15]]); L.call([[-.4, .42], [.4, .42]])
		"lock": draw_arc(p, r * .42, 0, TAU, 24, c, 2.4, true); for a in 4: var d := Vector2.from_angle(a * PI / 2); draw_line(p + d * r * .3, p + d * r * .62, c, 2.4, true)
		"ride": L.call([[-.45, .35], [-.3, -.1], [.25, -.1], [.45, -.45]]); L.call([[.25, -.1], [.3, .35]]); 
		"menu": for y in [-.3, 0.0, .3]: draw_line(p + Vector2(-.42, y) * r, p + Vector2(.42, y) * r, c, 3.0, true)
		"bait": draw_circle(p + Vector2(-.18, .12) * r, r * .24, c); draw_circle(p + Vector2(.2, .18) * r, r * .24, c); L.call([[-.15, -.1], [.1, -.5], [.22, -.05]], 2.0)
		"use": L.call([[-.2, .45], [-.35, 0], [-.2, -.1], [-.12, .1], [-.12, -.5], [.05, -.5], [.05, 0], [.3, .02], [.35, .45], [-.2, .45]], 2.4)
func _btn(k: String, col := INK, on := false, cd := 0.0) -> Vector2:
	var b: Dictionary = btns[k]; var press: bool = k in held.values(); var r: float = b.r * (0.93 if press else 1.0); draw_circle(b.pos, r, Color(col, col.a * (1.25 if press else 1.0))); draw_arc(b.pos, r, 0, TAU, 40, Color(1, 0.86, 0.5, 0.95) if on else Color(1, 1, 1, 0.35), 2.4 if on else 1.6, true)
	if cd > 0.02:
		var q := PackedVector2Array([b.pos]); var top := minf(cd, 0.995)
		for i in 25: q.append(b.pos + Vector2.from_angle(-PI / 2 - TAU * top * i / 24.0) * r)
		draw_colored_polygon(q, Color(0, 0, 0, 0.5))
	return b.pos
func _draw() -> void:
	if pl == null or btns.is_empty(): return
	var P: Dictionary = Game.P; var W := size.x; var H := size.y; var C := HORIZONTAL_ALIGNMENT_CENTER
	# compass
	var cx := W * 0.5; draw_line(Vector2(cx - 200, 36), Vector2(cx + 200, 36), Color(1, 1, 1, 0.5), 1.5, true); draw_colored_polygon(PackedVector2Array([Vector2(cx - 5, 36), Vector2(cx, 31), Vector2(cx + 5, 36), Vector2(cx, 41)]), Color.WHITE)
	var head := wrapf(-pl.cam_yaw, -PI, PI)
	for q in [["N", 0.0], ["E", PI / 2], ["S", PI], ["W", -PI / 2]]: var d := wrapf(q[1] - head, -PI, PI); if absf(d) < 1.15: _text(Vector2(cx + d * 170, 28), q[0], 16, Color(1, 1, 1, 1.0 - absf(d) / 1.3), C)
	for m in main.markers(): var v: Vector3 = m[0] - pl.global_position; var d2 := wrapf(atan2(v.x, -v.z) - head, -PI, PI); if absf(d2) < 1.15: var mp := Vector2(cx + d2 * 170, 50); draw_circle(mp, 4.5, m[1]); _text(mp + Vector2(0, 19), "%dm" % v.length(), 14, Color(m[1], 0.9), C)
	# warden
	_text(Vector2(24, 34), "%s  Lv %d" % [P.name, P.level], 17); _bar(Vector2(24, 44), 190, 8, P.hp / Game.max_hp(), Color("#e8604a")); _bar(Vector2(24, 56), 150, 5, P.stamina / 100.0, Color("#f0d060")); _bar(Vector2(24, 65), 110, 4, P.food / 100.0, Color("#90c860")); _bar(Vector2(24, 73), 190, 2, float(P.xp) / Rules.warden_xp_for(P.level), Color("#80d8ff"))
	var hh := int(P.clock * 24.0); _text(Vector2(24, 96), "%s   Day %d  %02d:%02d   %s" % [DB.biomes[Game.biome].name, P.day, hh, int(fmod(P.clock * 1440.0, 60.0)), Game.weather_in(Game.biome).capitalize()], 13, Color(1, 1, 1, 0.85))
	if pl.exposure > 0.02: _bar(Vector2(24, 104), 120, 5, pl.exposure, Color("#ff9a50")); _text(Vector2(150, 111), main.hazard(), 14, Color("#ffc090"))
	# tracked task
	var ty := 134.0
	if P.quests.is_empty() and main.next_giver() != "": _text(Vector2(24, ty), "Speak with %s" % main.NPC_NAMES[main.next_giver()], 15, Color("#ffe3a0")); ty += 20
	for id in P.quests.keys().slice(0, 2):
		var q: Dictionary = DB.quest_by_id[id]; _text(Vector2(24, ty), q.name, 14, Color("#ffe3a0")); ty += 17
		if Game.quest_complete(id): _text(Vector2(32, ty), "Return to %s" % main.NPC_NAMES[q.giver], 14, Color("#c8f0a0")); ty += 16
		else: for i in q.steps.size(): var s: Dictionary = q.steps[i]; var v: float = P.quests[id].prog[i]; if v < s.count: _text(Vector2(32, ty), s.text + ("  %d/%d" % [v, s.count] if s.count > 1 else ""), 14, Color(1, 1, 1, 0.85)); ty += 15
		ty += 6
	_plate(C)
	# buttons
	var c := pl.companion; var b := P.party[P.active] as Dictionary if P.party.size() > 0 else {}
	if not b.is_empty():
		var bp: Vector2 = btns.beast.pos; var attacking := c != null and is_instance_valid(c) and c.order_target != null; draw_circle(bp, 52, Color(DB.el_color(DB.beasts[b.id].elements[0]).darkened(0.45), 0.85)); var ic := DB.icon(b.id); if ic: draw_texture_rect(ic, Rect2(bp - Vector2(46, 48), Vector2(92, 92)), false, Color.WHITE if b.hp > 0 else Color(0.4, 0.4, 0.4))
		draw_arc(bp, 52, 0, TAU, 48, Color("#ffcf70") if attacking else Color(1, 1, 1, 0.75), 3.0, true); var nw := maxf(92, font.get_string_size(Game.bname(b), 0, -1, 15).x + 24); draw_colored_polygon(PackedVector2Array([bp + Vector2(-nw / 2 - 8, 56), bp + Vector2(-nw / 2, 44), bp + Vector2(nw / 2, 44), bp + Vector2(nw / 2 + 8, 56), bp + Vector2(nw / 2, 68), bp + Vector2(-nw / 2, 68)]), Color(0.1, 0.14, 0.2, 0.9)); _text(bp + Vector2(0, 61), Game.bname(b), 15, Color.WHITE, C); _bar(bp + Vector2(-46, 71), 92, 6, b.hp / float(Rules.stat(b, "hp")), Color("#5ac8f0")); _text(bp + Vector2(0, -56), "Lv %d" % b.level, 14, LINE, C)
		for i in 4:
			if i >= b.moves.size(): _btn("m%d" % i, Color(INK, 0.3)); continue
			var m: Dictionary = DB.moves[b.moves[i]]; var cd: float = (c.cds.get(b.moves[i], 0.0) / float(m.cooldown)) if c != null and is_instance_valid(c) else 0.0; var q := _btn("m%d" % i, Color(DB.el_color(m.element).darkened(0.35), 0.85), c != null and is_instance_valid(c) and c.order_move == b.moves[i], cd); var nm: PackedStringArray = m.name.split(" "); for j in nm.size(): _text(q + Vector2(0, 4 + (j - (nm.size() - 1) * 0.5) * 12), nm[j], 14, Color.WHITE, C)
	_ico("throw", _btn("throw"), 34, Color("#a8f4ff") if Game.count(stone) > 0 else Color(1, 1, 1, 0.3)); _text(btns.throw.pos + Vector2(0, 32), "x%d" % Game.count(stone), 13, Color.WHITE, C)
	_ico("bait", _btn("bait"), 26, Color("#ffb0b8") if Game.count(bait_i) > 0 else Color(1, 1, 1, 0.3)); _text(btns.bait.pos + Vector2(0, 26), "x%d" % Game.count(bait_i), 14, Color.WHITE, C)
	_ico("lock", _btn("lock", INK, pl.lock != null), 27); _ico("jump", _btn("jump"), 32); _ico("dodge", _btn("dodge"), 26); _ico("crouch", _btn("crouch", INK, pl.crouching), 24); _ico("menu", _btn("menu"), 26)
	if c != null and is_instance_valid(c) and c.def.ride: _ico("ride", _btn("ride", INK, pl.riding), 25)
	if hint != "" and btns.has("use"): _ico("use", _btn("use", Color(0.2, 0.32, 0.2, 0.8)), 34); _text(btns.use.pos + Vector2(0, 58), hint, 16, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER)
	if stick_id != -1: draw_circle(stick_o, 62, Color(1, 1, 1, 0.10)); draw_arc(stick_o, 62, 0, TAU, 40, Color(1, 1, 1, 0.4), 2.0, true); draw_circle(stick_o + (stick_p - stick_o).limit_length(62), 26, Color(1, 1, 1, 0.45 if not pl.sprint else 0.75))
	elif DisplayServer.is_touchscreen_available(): draw_arc(Vector2(140, H - 130), 62, 0, TAU, 40, Color(1, 1, 1, 0.22), 2.0, true)
	var y := H - 30.0
	for i in range(toasts.size() - 1, -1, -1): var t: Array = toasts[i]; _text(Vector2(cx, y), t[0], 16, Color(t[1], minf(1.0, t[2])), C); y -= 22
	if banner_t > 0.0 and pl.lock == null and (bonding == null or not is_instance_valid(bonding)): _text(Vector2(cx, H * 0.27), banner, 34, Color(1, 0.96, 0.86, minf(1.0, banner_t)), C)
	if P.hp < Game.max_hp() * 0.3: draw_rect(Rect2(Vector2.ZERO, size), Color(0.8, 0.1, 0.05, 0.10 + 0.06 * sin(_flash_t * 5.0)))
	_ritual(C)
func _plate(C: int) -> void:
	var t := pl.lock; if t == null or not is_instance_valid(t): return
	var top := t.global_position + Vector3(0, t.model.height() + 0.5, 0); if pl.cam.is_position_behind(top): return
	var s := pl.cam.unproject_position(top); s.x = clampf(s.x, 130, size.x - 330); s.y = clampf(s.y, 130, size.y - 260); var col := Color("#4a9a3a") if t.data.level <= Game.P.level + 3 else (Color("#c89030") if t.data.level <= Game.P.level + 10 else Color("#b83a30")); var o := s - Vector2(70, 40)
	draw_colored_polygon(PackedVector2Array([o + Vector2(-20, 0), o + Vector2(0, -20), o + Vector2(20, 0), o + Vector2(0, 20)]), Color(col, 0.95)); draw_polyline(PackedVector2Array([o + Vector2(-20, 0), o + Vector2(0, -20), o + Vector2(20, 0), o + Vector2(0, 20), o + Vector2(-20, 0)]), Color.WHITE, 1.6, true); _text(o + Vector2(0, 6), str(int(t.data.level)), 16, Color.WHITE, C)
	_text(o + Vector2(27, -12), "Level %d" % t.data.level + ("   Echo" if t.echo else ""), 14, Color(1, 1, 1, 0.9)); _text(o + Vector2(27, 8), t.def.name, 19, Rules.RARITY_COLOR[t.def.rarity].lerp(Color.WHITE, 0.45)); _bar(o + Vector2(27, 14), 136, 6, t.hp_ratio(), Color("#ee5a40")); var x := 27.0
	for e in t.def.elements: draw_circle(o + Vector2(x + 5, 30), 5, DB.el_color(e)); _text(o + Vector2(x + 14, 35), DB.elements.names[e], 14, DB.el_color(e).lightened(0.35)); x += 22 + font.get_string_size(DB.elements.names[e], 0, -1, 14).x
	for k in t.status: _text(o + Vector2(x, 35), k, 14, Color(Beast.STATUS_COL[k])); x += 8 + font.get_string_size(k, 0, -1, 14).x
	if t.echo: return
	var ctx := Bonding.context(t, stone); var ch := Rules.bond_chance(t.data.id, t.data.level, ctx); var known: bool = int(Game.P.fam.get(t.data.id, 0)) >= 2 or Game.P.caught.has(t.data.id); _text(o + Vector2(27, 53), "Bond: " + Rules.chance_word(ch), 13, Color("#ff9080").lerp(Color("#90f8c0"), clampf(ch * 2.2, 0, 1)))
	var tip: String = t.def.capture.condition if known else "Its habits are still unknown to you."; var ok: bool = ctx.condition and t.def.capture.condition_id != "none"; _text(o + Vector2(27, 69), (("Ready: " if ok else "") + tip).left(74), 14, Color("#a8f8c8") if ok and known else Color(1, 1, 1, 0.75))
	if t.bait_t > 0: _text(o + Vector2(27, 84), "Eating" + (" its favourite" if t.bait == "preferred" else ""), 14, Color("#ffc0d8"))
func _ritual(C: int) -> void:
	if bonding == null or not is_instance_valid(bonding) or not is_instance_valid(bonding.beast) or not bonding.phase in ["pulse", "wait"]: return
	var c := Vector2(size.x * 0.5, size.y * 0.45); draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0.04, 0.08, 0.28)); draw_arc(c, 150 * Bonding.MARK, 0, TAU, 48, Color("#ffe08a"), 5.0, true); draw_circle(c, 150 * Bonding.MARK - 6, Color(0.5, 0.95, 1.0, 0.18)); if bonding.phase == "pulse": draw_arc(c, 150 * maxf(0.02, bonding.ring), 0, TAU, 64, Color("#8ff6ff"), 4.0, true)
	for i in 3: draw_circle(c + Vector2((i - 1) * 26, 190), 7, Color(1, 1, 1, 0.25) if i >= bonding.hits.size() else (Color("#8ff6ff") if bonding.hits[i] > 0.9 else Color("#ff9a7a")))
	_text(c + Vector2(0, 226), "Tap when the ring meets the mark", 17, Color.WHITE, C); _text(c + Vector2(0, -172), "Holding %s" % bonding.beast.def.name, 22, Color.WHITE, C)
