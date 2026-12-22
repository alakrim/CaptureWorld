class_name GameMenu extends Control
## The pack: beasts, bestiary, bag, crafting, building, tasks, map, options.

var main: Node
var tab := "Beasts"
var body: VBoxContainer
var _tabs := {}
var _sel := ""
var _back: Control
const TABS := ["Beasts", "Bestiary", "Bag", "Craft", "Build", "Tasks", "Map", "Co-op", "Options"]

static func theme_make() -> Theme:
	var t := Theme.new(); t.default_font_size = 18
	var S := func(c: Color, r := 10, m := 10, b := Color(0, 0, 0, 0)): var s := StyleBoxFlat.new(); s.bg_color = c; s.set_corner_radius_all(r); s.set_content_margin_all(m); s.content_margin_left = m + 5; s.content_margin_right = m + 5; s.border_color = b; s.set_border_width_all(2 if b.a > 0 else 0); return s
	t.set_stylebox("normal", "Button", S.call(Color("#2c3f4d"))); t.set_stylebox("hover", "Button", S.call(Color("#38505f"))); t.set_stylebox("pressed", "Button", S.call(Color("#d99a3e"))); t.set_stylebox("disabled", "Button", S.call(Color("#22303a"))); t.set_stylebox("focus", "Button", StyleBoxEmpty.new()); t.set_color("font_disabled_color", "Button", Color(1, 1, 1, 0.35)); t.set_color("font_color", "Button", Color("#f4f0e4")); t.set_color("font_pressed_color", "Button", Color("#201810"))
	t.set_stylebox("panel", "PanelContainer", S.call(Color("#1b2a35"), 12, 10)); t.set_color("font_color", "Label", Color("#f0ece0")); t.set_stylebox("normal", "LineEdit", S.call(Color("#12202a"), 8, 9, Color("#3a5060"))); t.set_stylebox("background", "ProgressBar", S.call(Color("#0e1820"), 4, 0)); t.set_stylebox("fill", "ProgressBar", S.call(Color("#5ac8f0"), 4, 0)); t.set_constant("separation", "VBoxContainer", 8); t.set_constant("separation", "HBoxContainer", 8); t.set_constant("h_separation", "GridContainer", 8); t.set_constant("v_separation", "GridContainer", 8); return t
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); theme = theme_make(); visible = false; var bg := ColorRect.new(); bg.color = Color(0.05, 0.09, 0.13, 0.93); bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT); add_child(bg)
	var h := HBoxContainer.new(); h.set_anchors_and_offsets_preset(PRESET_FULL_RECT); h.offset_left = 26; h.offset_top = 18; h.offset_right = -26; h.offset_bottom = -18; h.add_theme_constant_override("separation", 20); add_child(h); var side := VBoxContainer.new(); side.custom_minimum_size.x = 150; side.add_theme_constant_override("separation", 5); h.add_child(side)
	for t in TABS: var b := Button.new(); b.text = t; b.toggle_mode = true; b.custom_minimum_size.y = 40; b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.size_flags_vertical = SIZE_EXPAND_FILL; b.pressed.connect(func(): Sfx.play("click"); _sel = ""; show_tab(t)); side.add_child(b); _tabs[t] = b
	var cl := Button.new(); cl.text = "Close"; cl.custom_minimum_size.y = 40; cl.pressed.connect(toggle); side.add_child(cl); var sc := ScrollContainer.new(); sc.size_flags_horizontal = SIZE_EXPAND_FILL; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; h.add_child(sc); body = VBoxContainer.new(); body.size_flags_horizontal = SIZE_EXPAND_FILL; sc.add_child(body)
	Game.party_changed.connect(_refresh); Game.inventory_changed.connect(_refresh); Game.quest_changed.connect(_refresh); Net.status_changed.connect(func(_t): _refresh())
var _dirty := false
func _refresh() -> void: if visible and not _dirty: _dirty = true; (func(): _dirty = false; if visible: show_tab(tab)).call_deferred()
func toggle() -> void:
	visible = not visible; main.player.busy = visible; main.hud.visible = not visible; Sfx.play("click"); if visible: show_tab(tab)
func open(t: String) -> void:
	tab = t; _sel = ""
	if visible: show_tab(t)
	else: toggle()
func L(t: String, sz := 17, c := Color("#f0ece0"), p: Node = null) -> Label: var l := Label.new(); l.text = t; l.add_theme_font_size_override("font_size", sz); l.add_theme_color_override("font_color", c); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = SIZE_EXPAND_FILL; (p if p else body).add_child(l); return l
func B(t: String, f: Callable, p: Node = null, on := true) -> Button: var b := Button.new(); b.text = t; b.disabled = not on; b.custom_minimum_size.y = 44; b.pressed.connect(func(): Sfx.play("click"); f.call(); _refresh()); (p if p else body).add_child(b); return b
func row(p: Node = null) -> HBoxContainer: var h := HBoxContainer.new(); (p if p else body).add_child(h); return h
func grid(n: int) -> GridContainer: var g := GridContainer.new(); g.columns = n; g.size_flags_horizontal = SIZE_EXPAND_FILL; body.add_child(g); return g
func card(p: Node) -> VBoxContainer: var c := PanelContainer.new(); c.size_flags_horizontal = SIZE_EXPAND_FILL; p.add_child(c); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 4); c.add_child(v); return v
func pic(id: String, s: float, p: Node, dark := false) -> void: var t := TextureRect.new(); t.texture = DB.icon(id); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t.custom_minimum_size = Vector2(s, s); t.modulate = Color(0, 0.02, 0.05, 0.85) if dark else Color.WHITE; p.add_child(t)
func els(d: Dictionary) -> String: return " / ".join(d.elements.map(func(e): return DB.elements.names[e]))
func show_tab(t: String) -> void:
	tab = t; for k in _tabs: _tabs[k].button_pressed = k == t
	for c in body.get_children(): body.remove_child(c); c.queue_free()
	match t:
		"Beasts": _beasts()
		"Bestiary": _dex()
		"Bag": _bag()
		"Craft": _craft()
		"Build": _build()
		"Tasks": _tasks()
		"Map": _map()
		"Co-op": _coop()
		"Options": _options()
func _find(uid: String) -> Dictionary:
	for b in Game.P.party + Game.P.box: if b.uid == uid: return b
	return {}
func _beasts() -> void:
	if _sel != "" and not _find(_sel).is_empty(): _beast(_find(_sel)); return
	L("With you  (%d / 5)" % Game.P.party.size(), 22, Color("#ffe3a0")); var g := grid(5)
	for i in Game.P.party.size(): _chip(Game.P.party[i], g, i == int(Game.P.active))
	L("In camp and resting  (%d, %d of %d camp places used)" % [Game.P.box.size(), Game.workers().size(), Game.camp_slots()], 19, Color("#ffe3a0")); var g2 := grid(5); for b in Game.P.box: _chip(b, g2, false)
func _chip(b: Dictionary, g: Node, on: bool) -> void:
	var c := card(g); pic(b.id, 104, c); L(Game.bname(b), 15, Color("#ffd070") if on else Rules.RARITY_COLOR[DB.beasts[b.id].rarity], c); L("Lv %d   Bond %d%s" % [b.level, b.bond, "   " + b.job.capitalize() if b.job != "" else ""], 12, Color(1, 1, 1, 0.7), c); var p := ProgressBar.new(); p.show_percentage = false; p.custom_minimum_size.y = 6; p.value = 100.0 * b.hp / Rules.stat(b, "hp"); c.add_child(p); B("Open", func(): _sel = b.uid, c)
func _beast(b: Dictionary) -> void:
	var d: Dictionary = DB.beasts[b.id]; B("< All beasts", func(): _sel = "").size_flags_horizontal = SIZE_SHRINK_BEGIN; var h := row(); pic(b.id, 220, h); var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(v); L("%s   Lv %d" % [Game.bname(b), b.level], 26, Rules.RARITY_COLOR[d.rarity], v); L("%s  |  %s  |  Bond %d" % [d.title, els(d), b.bond], 15, Color(1, 1, 1, 0.75), v); L("HP %d/%d    Attack %d    Defence %d    Speed %d    Focus %d" % [b.hp, Rules.stat(b, "hp"), Rules.stat(b, "atk"), Rules.stat(b, "def"), Rules.stat(b, "spd"), Rules.stat(b, "focus")], 15, Color("#d8e8f0"), v); L("Experience %d / %d    Won %d    Walked %.1f km" % [b.xp, Rules.xp_for(b.level), b.wins, float(b.walked) / 1000.0], 15, Color(1, 1, 1, 0.6), v); var r := row(v); var idx: int = Game.P.party.find(b)
	if idx >= 0: B("Lead", func(): Game.P.active = idx; main.summon(), r, idx != int(Game.P.active) and b.hp > 0); B("Send to camp", func(): _swap_out(idx), r, Game.P.party.size() > 1)
	else: B("Take along", func(): b.job = ""; Game.P.box.erase(b); Game.P.party.append(b); Game.party_changed.emit(), r, Game.P.party.size() < 5)
	B("Let go", func(): _release(b), r, Game.P.party.size() + Game.P.box.size() > 1 and not (idx >= 0 and Game.P.party.size() == 1))
	L("Moves (pick up to four)", 18, Color("#ffe3a0")); var g := grid(4)
	for m in Rules.learnset(b.id, b.level): var M: Dictionary = DB.moves[m]; var on: bool = m in b.moves; var c := card(g); L(("* " if on else "") + M.name, 15, DB.el_color(M.element).lightened(0.25), c); L("%s  |  Power %d  |  %.0fs" % [M.kind, M.power, M.cooldown], 12, Color(1, 1, 1, 0.65), c); L(M.desc, 12, Color(1, 1, 1, 0.55), c); B("Forget for now" if on else "Use", func(): _toggle_move(b, m), c, (on and b.moves.size() > 1) or (not on and b.moves.size() < 4))
	L("Care", 18, Color("#ffe3a0")); var g3 := grid(5); L("Likes: " + ", ".join(d.likes.map(func(x): return x.replace("_", " "))) + ".   Dislikes: " + ", ".join(d.dislikes.map(func(x): return x.replace("_", " "))) + ".", 15, Color(1, 1, 1, 0.75))
	for i in Game.P.inv:
		var it: Dictionary = DB.items[i];
		if it.kind == "bait": B("Feed %s (%d)" % [it.name, Game.count(i)], func(): Game.feed(b, i); main.sync_companion(), g3)
		elif it.kind in ["heal", "revive"]: B("%s (%d)" % [it.name, Game.count(i)], func(): Game.use_on(b, i); main.sync_companion(), g3, (it.kind == "heal" and b.hp > 0 and b.hp < Rules.stat(b, "hp")) or (it.kind == "revive" and b.hp <= 0))
	if d.evolution:
		L("Growth: becomes %s" % (DB.beasts[d.evolution.to].name if Game.P.seen.has(d.evolution.to) else "something not yet seen"), 18, Color("#ffe3a0")); var ok := true; for q in Rules.evolution_checks(b, Game.world_state(), Game.P.inv): L(("[done]  " if q[1] else "[needs]  ") + q[0], 15, Color("#a8f0b0") if q[1] else Color("#ffc0a0")); ok = ok and q[1]
		B("Evolve", func(): _grow(b), null, ok)
	if idx < 0:
		L("Camp work", 18, Color("#ffe3a0")); var w := row()
		for j in d.work: B("%s %s -> %s" % [j.capitalize(), "I".repeat(int(d.work[j])), DB.item_name(Game.JOB_YIELD[j])], func(): Game.assign(b, j); main.camp_beasts(), w, b.job != j)
		if b.job != "": B("Rest", func(): Game.assign(b, ""); main.camp_beasts(), w)
func _grow(b: Dictionary) -> void:
	if Game.evolve(b): main.summon()
func _toggle_move(b: Dictionary, m: String) -> void:
	if m in b.moves: b.moves.erase(m)
	else: b.moves.append(m)
func _swap_out(i: int) -> void: var b: Dictionary = Game.P.party[i]; Game.P.party.remove_at(i); Game.P.box.append(b); Game.P.active = 0; _sel = ""; main.summon(); Game.party_changed.emit()
var _confirm := ""
func _release(b: Dictionary) -> void:
	if _confirm != b.uid: _confirm = b.uid; Game.toast.emit("", Color.WHITE); L("Press Let go again to release %s for good." % Game.bname(b), 16, Color("#ff9a80")); _dirty = true; (func(): _dirty = false).call_deferred(); return
	Game.P.party.erase(b); Game.P.box.erase(b); Game.P.active = 0; _sel = ""; main.summon(); main.camp_beasts(); Game.save()
func _dex() -> void:
	if _sel != "": _entry(_sel); return
	L("Bestiary   seen %d   bonded %d   of %d" % [Game.P.seen.size(), Game.P.caught.size(), DB.order.size()], 22, Color("#ffe3a0")); var g := grid(8)
	for id in DB.order: var c := VBoxContainer.new(); g.add_child(c); var seen: bool = Game.P.seen.has(id); pic(id, 92, c, not seen); var b := B(("%03d " % DB.beasts[id].num) + (DB.beasts[id].name if seen else "?"), func(): _sel = id, c, seen); b.add_theme_font_size_override("font_size", 12); b.custom_minimum_size = Vector2(118, 34); if Game.P.caught.has(id): b.add_theme_color_override("font_color", Color("#ffd070"))
func _entry(id: String) -> void:
	var d: Dictionary = DB.beasts[id]; var got: bool = Game.P.caught.has(id); var fam := int(Game.P.fam.get(id, 0)) + (5 if got else 0); B("< Bestiary", func(): _sel = "").size_flags_horizontal = SIZE_SHRINK_BEGIN; var h := row(); pic(id, 260, h); var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(v)
	L("%03d  %s" % [d.num, d.name], 28, Rules.RARITY_COLOR[d.rarity], v); L("%s  |  %s  |  %s" % [d.title, els(d), d.rarity.capitalize()], 16, Color(1, 1, 1, 0.8), v); L(d.lore, 16, Color("#e8e0cc"), v); L("Lives in " + ", ".join(d.habitat.biomes.map(func(b): return DB.biomes[b].name)) + " (" + ", ".join(d.habitat.spots) + "). Active: " + d.habitat.active.replace("_", " and ") + ".", 15, Color(1, 1, 1, 0.75), v)
	if fam >= 2: L("Weak to " + ", ".join(DB.weak_to(id).map(func(e): return DB.elements.names[e])) + ".", 15, Color("#ffc0a0"), v); L("Bonding: " + d.capture.condition + " Favourite bait: " + DB.item_name(d.capture.preferred_bait) + ".", 15, Color("#a8f0d0"), v); L("Temper: %s. Eats as a %s. Lives %s." % [d.ecology.temperament, d.ecology.diet, {"solitary": "alone", "pair": "in pairs"}.get(d.ecology.social, "in a " + d.ecology.social)], 15, Color(1, 1, 1, 0.75), v)
	else: L("Keep watching, throwing and failing. Its habits will become clear.", 15, Color(1, 1, 1, 0.55), v)
	if got and d.evolution: L("Growth: level %d, bond %d%s. %s" % [d.evolution.level, d.evolution.bond, ", " + DB.item_name(d.evolution.item) if d.evolution.item else "", d.evolution.condition if d.evolution.condition else ""], 15, Color("#ffe3a0"), v)
func _bag() -> void:
	L("Bag", 22, Color("#ffe3a0")); var g := grid(4); var hud: HUD = main.hud; var keys: Array = Game.P.inv.keys(); keys.sort_custom(func(a, b): return DB.items[a].kind + a < DB.items[b].kind + b)
	for i in keys:
		var it: Dictionary = DB.items[i]; var c := card(g); L("%s  x%d" % [it.name, Game.count(i)], 16, Color("#ffd89a") if it.kind in ["evolution", "bondstone"] else Color("#f0ece0"), c); L(it.desc, 12, Color(1, 1, 1, 0.6), c)
		if it.kind == "bondstone": B("Ready to throw" if hud.stone == i else "Throw these", func(): hud.stone = i, c, hud.stone != i)
		elif it.kind == "bait": B("Ready bait" if hud.bait_i == i else "Use as bait", func(): hud.bait_i = i, c, hud.bait_i != i)
		if it.kind in ["heal", "food"] or i == "sweet_berry": B("Use on yourself", func(): Game.use_self(i), c)
func _craft() -> void:
	var st: Dictionary = main.stations(); L("Craft", 22, Color("#ffe3a0")); L("Near you: " + (", ".join(st.keys()) if st.size() else "nothing. Stand by a campfire, workbench or forge."), 15, Color(1, 1, 1, 0.65)); var g := grid(3)
	for i in DB.items:
		var it: Dictionary = DB.items[i];
		if it.recipe.is_empty(): continue
		var c := card(g); L(it.name, 16, Color("#f0ece0"), c); L(it.desc, 12, Color(1, 1, 1, 0.55), c); L(_cost(it.recipe), 15, Color("#b8e0a8") if Game.can_pay(it.recipe) else Color("#ffb8a0"), c); B("Craft" if st.has(it.station) else "Needs a " + it.station, func(): Game.craft(i), c, st.has(it.station) and Game.can_pay(it.recipe))
func _cost(r: Dictionary) -> String: return ", ".join(r.keys().map(func(k): return "%s %d/%d" % [DB.item_name(k), Game.count(k), r[k]]))
func _build() -> void:
	L("Build camp", 22, Color("#ffe3a0")); L("Structures go up right in front of you. Beasts from camp can live and work around a pen.", 15, Color(1, 1, 1, 0.65)); var g := grid(3)
	for i in DB.structures: var s: Dictionary = DB.structures[i]; var c := card(g); L(s.name, 17, Color("#f0ece0"), c); L(s.desc, 15, Color(1, 1, 1, 0.6), c); L(_cost(s.cost), 15, Color("#b8e0a8") if Game.can_pay(s.cost) else Color("#ffb8a0"), c); B("Build", func(): main.build(i), c, Game.can_pay(s.cost))
	B("Pack up the nearest structure (returns half)", main.pack_up, null, Game.P.built.size() > 0)
func _tasks() -> void:
	L("Tasks", 22, Color("#ffe3a0"))
	if Game.P.quests.is_empty(): L("Nothing in hand. People at the Hearthwall always need something.", 16, Color(1, 1, 1, 0.7))
	for id in Game.P.quests: var q: Dictionary = DB.quest_by_id[id]; var c := card(body); L(q.name, 19, Color("#ffd070") if q.main else Color("#c0e0ff"), c); L("\"%s\"" % q.intro, 15, Color(1, 1, 1, 0.7), c); for i in q.steps.size(): var v: float = Game.P.quests[id].prog[i]; L("%s %s   %d/%d" % ["[done]" if v >= q.steps[i].count else "[  ]", q.steps[i].text, v, q.steps[i].count], 15, Color("#a8f0b0") if v >= q.steps[i].count else Color("#f0ece0"), c)
	if Game.P.done.size(): L("Finished: " + ", ".join(Game.P.done.map(func(x): return DB.quest_by_id[x].name)), 15, Color(1, 1, 1, 0.5))
func _map() -> void:
	var m := MapView.new(); m.main = main; m.custom_minimum_size = Vector2(0, 640); body.add_child(m)
var _ip := "192.168.1."
func _coop() -> void:
	L("Co-op", 22, Color("#ffe3a0")); L("Up to six Wardens on the same network, or over the internet by address if port %d is open. Everyone keeps their own beasts, bag and tasks. The host's world is shared." % Net.PORT, 15, Color(1, 1, 1, 0.75)); var n := row(); L("Your name", 16, Color.WHITE, n); var ne := LineEdit.new(); ne.text = Game.P.name; ne.max_length = 16; ne.custom_minimum_size.x = 240; ne.text_changed.connect(func(t): Game.P.name = t); n.add_child(ne)
	if OS.has_feature("web"): L("Browsers cannot open this kind of connection. Co-op works in the Android and computer versions.", 17, Color("#ffc0a0")); return
	if Net.online: L("You are %s with %d other(s)." % ["hosting on " + ", ".join(Net.addresses()) if multiplayer.is_server() else "visiting", multiplayer.get_peers().size()], 17, Color("#a8f0d0")); B("Leave", Net.leave)
	else: B("Host my world", Net.host); var r := row(); var e := LineEdit.new(); e.text = _ip; e.custom_minimum_size.x = 300; e.text_changed.connect(func(t): _ip = t); r.add_child(e); B("Join this address", func(): Net.join(_ip.strip_edges()), r)
func _options() -> void:
	L("Options", 22, Color("#ffe3a0")); var S: Dictionary = Game.P.settings
	for q in [["Camera speed", "sens", 0.3, 2.5], ["Volume", "vol", 0.0, 1.0]]: var r := row(); L(q[0], 17, Color.WHITE, r); var s := HSlider.new(); s.min_value = q[2]; s.max_value = q[3]; s.step = 0.05; s.value = S[q[1]]; s.custom_minimum_size = Vector2(360, 40); s.value_changed.connect(func(v): S[q[1]] = v); r.add_child(s)
	var g := row(); L("Gentle fighting: your beast holds back the last blow (needs bond 25)", 16, Color.WHITE, g); B("On" if Game.P.get("gentle", true) else "Off", func(): Game.P["gentle"] = not Game.P.get("gentle", true), g); var gq := row(); L("Detail (applies next time you start)", 16, Color.WHITE, gq); for i in 3: B(["Low", "Medium", "High"][i], func(): S["quality"] = i, gq, int(S.get("quality", Game.quality)) != i)
	var gu := row(); L("Text and button size", 16, Color.WHITE, gu); for q in [["Small", 1.0], ["Normal", 1.15], ["Large", 1.3], ["Largest", 1.45]]: B(q[0], func(): S["ui"] = q[1]; Game.apply_ui(), gu, absf(Game.ui_scale() - q[1]) > 0.01)
	B("Save now", func(): Game.save(); Game.toast.emit("Saved", Color.WHITE)); L("Keys: WASD move, Shift run, Space jump and glide, C crouch, Ctrl dodge, Q lock on, X send beast, 1-4 moves, F bondstone, B bait, E use, R ride, Tab menu.", 15, Color(1, 1, 1, 0.55))
class MapView extends Control:
	var main: Node
	var tex: Texture2D = load("res://assets/world/map.png")   # held here: a texture dropped after _draw renders white
	func _draw() -> void:
		var s := minf(size.x, size.y); var o := Vector2((size.x - s) * 0.5, 0); draw_texture_rect(tex, Rect2(o, Vector2(s, s)), false); var f := ThemeDB.fallback_font; var X := func(p: Vector3) -> Vector2: return o + Vector2(p.x + 1600, p.z + 1600) / 3200.0 * s
		for b in Game.world.meta.centers: var c: Array = Game.world.meta.centers[b]; var p: Vector2 = X.call(Vector3(c[0], 0, c[1])); var t: String = DB.biomes[b].name if Game.P.biomes.has(b) else "???"; var w := f.get_string_size(t, 0, -1, 15).x; draw_string_outline(f, p - Vector2(w / 2, 22), t, 0, -1, 14, 5, Color(0, 0, 0, 0.6)); draw_string(f, p - Vector2(w / 2, 22), t, 0, -1, 15)
		for k in Game.world.meta.sites: var p2: Vector2 = X.call(Game.world.site_pos(k)); draw_circle(p2, 5, Color("#7af0e0") if k != "hearthwall" else Color("#ffd070"))
		for q in Game.P.built: if q.id in ["tent", "campfire"]: draw_rect(Rect2(X.call(Vector3(q.x, 0, q.z)) - Vector2(4, 4), Vector2(8, 8)), Color("#ff9a50"))
		for r in Game.world.eco.persons.values(): draw_circle(X.call(r.global_position), 5, Color("#a0c0ff"))
		var m: Vector2 = X.call(main.player.global_position); var d := Vector2(-sin(main.player.yaw), -cos(main.player.yaw)); draw_colored_polygon(PackedVector2Array([m + d * 12, m + d.rotated(2.5) * 9, m + d.rotated(-2.5) * 9]), Color.WHITE)
