class_name MenuBeasts
## Your companions: medallions across the top, the chosen one turning on its stage, its particulars beside it.

const PARTS := ["Nature", "Moves", "Growth", "Care"]
const NATURE := {"territorial": "Keeps an eye on its own ground, and on yours.", "curious": "Has to see what is behind every stone.",
	"docile": "Takes the day slowly and trusts the ground under it.", "skittish": "Startles at a snapped twig, then creeps back to look.",
	"aggressive": "Meets everything head first, and is loyal the same way.", "apex": "Carries itself as if nothing has ever chased it."}
const KIND_WORD := {"melee": "Close blow", "projectile": "Thrown", "area": "Around", "dash": "Rush", "buff": "Boost", "heal": "Mends", "status": "Hinders"}

static func find(uid: String) -> Dictionary:
	for b in Game.P.party + Game.P.box:
		if b.uid == uid: return b
	return {}

static func build(m: GameMenu) -> void:
	var P: Dictionary = Game.P
	if P.party.is_empty():
		Kit.label(m.body, "No beast walks with you yet.", 20, UI.PARCH)
		return
	if m._box and not P.box.is_empty():
		_camp(m)
		return
	var b := find(m._sel)
	if b.is_empty(): b = Game.active_beast() if not Game.active_beast().is_empty() else P.party[0]
	var d: Dictionary = DB.beasts[b.id]
	m.note("%d of 5 with you   ·   %d in camp" % [P.party.size(), P.box.size()])
	# ---- who, and the chosen one on its stage; its particulars get the whole height beside them ----
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var left := Kit.vbox(split, 6)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left.size_flags_stretch_ratio = 0.9
	var row := Kit.strip(left, 76, 6)
	for q in P.party: _medal(m, row, q, b, P.party.find(q) == int(P.active))
	if not P.box.is_empty():
		# the camp has its own page, however many wait there; the one being looked at stands beside its door
		var door := Kit.tile(row, Vector2(96, 76), func(c: Kit.Tile):
			UI.plate(c, Rect2(2, 4, c.size.x - 4, c.size.y - 8), Color(UI.DEEP, 0.75), Color(UI.BRASS, 0.7), 12.0)
			UI.icon(c, "campfire", Vector2(c.size.x * 0.5, 28), 28, UI.BRASS.lightened(0.2))
			UI.text(c, Vector2(c.size.x * 0.5, 60), "Camp  %d" % P.box.size(), 17, UI.CREAM, 1, UI.bold(), false),
			func():
				m._box = true
				m.again())
		door.tooltip_text = "Camp"
		if b in P.box: _medal(m, row, b, b, false)
	m.keep_scroll("party", row)
	m.stage.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.stage.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(m.stage)
	m.stage.plate = false
	m.stage.show_beast(b.id)
	var sheet := Kit.sheet(split)
	sheet.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v := Kit.vbox(sheet, 8)
	var top := Kit.hbox(v, 10)
	var rare: Color = Rules.RARITY_COLOR[d.rarity]
	Kit.art(top, Vector2(50, 50), func(c: Control):
		UI.diamond(c, c.size * 0.5, 25.0, Color(UI.DEEP, 0.9), UI.BRASS, 1.6)
		UI.text(c, c.size * 0.5 + Vector2(0, 8), str(int(b.level)), 22, UI.CREAM, 1, UI.display(), false))
	var names := Kit.vbox(top, -2)
	names.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if m._renaming == b.uid: _name_field(m, names, b)
	else:
		var line := Kit.hbox(names, 6)
		Kit.label(line, Game.bname(b), 28, rare.lerp(UI.CREAM, 0.6), UI.display())
		Kit.tile(line, Vector2(64, 56), func(c: Kit.Tile):
			UI.diamond(c, c.size * 0.5, 14.0, Color(UI.DEEP, 0.85), Color(UI.BRASS, 0.8), 1.2)
			var at := c.size * 0.5
			c.draw_line(at + Vector2(-4, 5), at + Vector2(5, -4), UI.CREAM, 3.0, true)
			c.draw_line(at + Vector2(-6, 7), at + Vector2(-4, 5), UI.BRASS.lightened(0.3), 2.0, true),
			func():
				m._renaming = b.uid
				m._draft = Game.bname(b)
				m.again()).tooltip_text = "Rename"
	Kit.label(names, "%s  ·  %s" % [d.title, d.rarity.capitalize()], 16, UI.FADED)
	var side := Kit.vbox(top, 4)
	side.alignment = BoxContainer.ALIGNMENT_CENTER
	Kit.hearts(side, b.bond).size_flags_horizontal = Control.SIZE_SHRINK_END
	var chips := Kit.hbox(side, 6)
	chips.alignment = BoxContainer.ALIGNMENT_END
	for e in d.elements: Kit.element_chip(chips, e)
	var xp := Kit.art(v, Vector2(0, 20), func(c: Control):
		var lw := UI.text(c, Vector2(2, 15), "Experience", 16, UI.FADED, 0, null, false) + 14.0
		var n := "%d / %d" % [b.xp, Rules.xp_for(b.level)]
		UI.text(c, Vector2(c.size.x, 15), n, 16, UI.FADED, 2, null, false)
		UI.bar(c, Rect2(lw, 8, c.size.x - lw - UI.width(n, 16) - 10.0, 5), float(b.xp) / Rules.xp_for(b.level), UI.AIR))
	xp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	# the one out ails: its remedy stands here, whichever part is open
	if Game.can_cure(b):
		var bottles := Game.count("clear_tonic")
		Kit.thumb(Kit.button(v, "Ailing  ·  give a Clear Tonic" if bottles > 0 else "Ailing  ·  you carry no Clear Tonic", func():
			if Game.use_on(b, "clear_tonic"): m.main.sync_companion()
			m.again(), true, bottles > 0, "item:clear_tonic"))
	# section switch
	var seg := Kit.hbox(v, 4)
	for i in PARTS.size():
		var t := Kit.tile(seg, Vector2(0, Kit.THUMB), func(c: Kit.Tile):
			var on := m._part == i
			if on: UI.plate(c, Rect2(Vector2(0, 2), c.size - Vector2(0, 4)), Color("#33584a"), Color(UI.BRASS, 0.9), 10.0)
			UI.text(c, c.size * 0.5 + Vector2(0, 6), PARTS[i], 18, UI.CREAM if on else UI.FADED, 1, UI.display(), false)
			if not on: c.draw_line(Vector2(10, c.size.y - 4), Vector2(c.size.x - 10, c.size.y - 4), Color(UI.BRASS, 0.3), 1.0),
			func():
				m._part = i
				m.again())
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var col := Kit.scroll(v)
	col.add_theme_constant_override("separation", 6)
	match m._part:
		0:
			_nature(m, col, b, d)
			_actions(m, v, b)     # pinned below, always in reach
		1: _moves(m, col, b)
		2: _growth(m, col, b, d)
		3: _care(m, col, b, d)
	m.keep_scroll("beast%d" % m._part, col)

# The name turns into a line to type in; the phone's keyboard opens by itself.
static func _name_field(m: GameMenu, at: Node, b: Dictionary) -> void:
	var row := Kit.hbox(at, 6)
	var f := LineEdit.new()
	f.text = m._draft
	f.max_length = Game.NAME_MAX
	f.placeholder_text = DB.beasts[b.id].name
	f.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	f.custom_minimum_size = Vector2(150, 44)
	f.add_theme_font_override("font", UI.display())
	f.add_theme_font_size_override("font_size", 22)
	row.add_child(f)
	Kit.typed(f, m)
	var done := func():
		m._renaming = ""
		Game.rename(b, m._draft)
		m.main.sync_companion()
		m.again()
	f.text_changed.connect(func(t): m._draft = t)
	f.text_submitted.connect(func(_t): done.call())
	Kit.button(row, "Keep", done, true, true, "check")
	(func():
		if is_instance_valid(f) and f.is_inside_tree():
			f.grab_focus()
			f.caret_column = f.text.length()).call_deferred()

static func _medal(m: GameMenu, row: Node, q: Dictionary, sel: Dictionary, lead: bool) -> void:
	var d: Dictionary = DB.beasts[q.id]
	var t := Kit.tile(row, Vector2(74, 76), func(c: Kit.Tile):
		var at := Vector2(c.size.x * 0.5, 33)
		var on: bool = c.selected
		if on: UI.glow(c, at, 50, 50, Color(1.0, 0.84, 0.45, 0.6))
		Kit.medal(c, at, 30 if on else 28, c.tex, DB.el_color(d.elements[0]), UI.BRASS.lightened(0.3) if on else Color(UI.BRASS, 0.55), true, 2.6 if on else 1.4)
		var hp: float = q.hp / float(Rules.stat(q, "hp"))
		UI.bar(c, Rect2(at.x - 22, 67, 44, 4), hp, UI.AIR if hp > 0.5 else (UI.STAMINA if hp > 0.22 else UI.HP))
		UI.diamond(c, at + Vector2(23, 20), 13.0, UI.INK, UI.BRASS)
		UI.text(c, at + Vector2(23, 26), str(int(q.level)), 16, UI.CREAM, 1, UI.bold(), false)
		if lead: UI.icon(c, "star5", at + Vector2(-23, -22), 17, UI.STAMINA)
		if q.job != "": UI.icon(c, "hammer", at + Vector2(-23, 20), 16, UI.PARCH),
		func():
			m._sel = q.uid
			m._confirm = ""
			m.again())
	t.tex = UI.head(q.id)
	t.selected = q == sel

# ---- the camp, all of it at once ----
const SORTS := ["Newest", "Level", "Name", "Element"]

## The camp's beasts that pass the filters, in the chosen order.
static func camp_list(find: Dictionary) -> Array:
	var out: Array = Game.P.box.filter(func(q):
		var d: Dictionary = DB.beasts[q.id]
		return (find.el == "" or find.el in d.elements) and (find.land == "" or find.land in d.habitat.biomes) \
			and (not find.ride or d.ride) and (find.name == "" or Game.bname(q).to_lower().contains(find.name.to_lower()) or String(d.name).to_lower().contains(find.name.to_lower())))
	out.reverse()
	match int(find.sort):
		1: out.sort_custom(func(a, b): return a.level > b.level)
		2: out.sort_custom(func(a, b): return Game.bname(a).naturalnocasecmp_to(Game.bname(b)) < 0)
		3: out.sort_custom(func(a, b): return [DB.beasts[a.id].elements[0], -a.level] < [DB.beasts[b.id].elements[0], -b.level])
	return out

static func _camp(m: GameMenu) -> void:
	var find := m._find
	var P: Dictionary = Game.P
	var head := Kit.hbox(m.body, 8)
	Kit.thumb(Kit.button(head, "With you", func():
		m._box = false
		m.again(), false, true, "back"))
	# only what is to be found in camp is offered
	var lands := [""]
	var els := [""]
	for q in P.box:
		for l in DB.beasts[q.id].habitat.biomes: if not l in lands: lands.append(l)
		for e in DB.beasts[q.id].elements: if not e in els: els.append(e)
	Kit.thumb(Kit.button(head, "Sort: " + SORTS[int(find.sort)], func():
		find.sort = (int(find.sort) + 1) % SORTS.size()
		m.again()))
	Kit.thumb(Kit.button(head, "Anywhere" if find.land == "" else DB.biomes[find.land].name, func():
		find.land = lands[(lands.find(find.land) + 1) % lands.size()]
		m.again(), find.land != "", true, "pin"))
	Kit.thumb(Kit.button(head, "Rideable", func():
		find.ride = not find.ride
		m.again(), find.ride, true, "ride"))
	var f := LineEdit.new()
	f.text = find.name
	f.placeholder_text = "Name"
	f.max_length = Game.NAME_MAX
	f.custom_minimum_size = Vector2(130, Kit.THUMB)
	f.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(f)
	Kit.typed(f, m)
	var strip := Kit.strip(m.body, 56, 6)
	for e: String in els:
		var word: String = "All" if e == "" else DB.elements.names[e]
		var col: Color = UI.BRASS if e == "" else DB.el_color(e)
		var t := Kit.tile(strip, Vector2(UI.width(word, 17, UI.bold()) + 46.0, 52), func(c: Kit.Tile):
			UI.plate(c, Rect2(1, 2, c.size.x - 2, c.size.y - 4), Color(col.darkened(0.6), 0.95) if c.selected else Color(UI.DEEP, 0.7), Color(col, 0.95 if c.selected else 0.4), 10.0)
			UI.icon(c, "paw" if e == "" else "el:" + e, Vector2(19, c.size.y * 0.5), 20, col.lightened(0.35), false)
			UI.text(c, Vector2(34, c.size.y * 0.5 + 6), word, 17, UI.CREAM, 0, UI.bold(), false),
			func():
				find.el = e
				m.again())
		t.selected = find.el == e
	m.keep_scroll("campels", strip)
	var sheet := Kit.sheet(m.body, 10)
	sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var col := Kit.scroll(sheet)
	var g := Kit.flow(col, 6)
	var fill := func():
		for c in g.get_children():
			g.remove_child(c)
			c.queue_free()
		var shown := camp_list(find)
		m.note("%d of %d in camp" % [shown.size(), P.box.size()])
		for q: Dictionary in shown:
			var d: Dictionary = DB.beasts[q.id]
			var t := Kit.tile(g, Vector2(100, 112), func(c: Kit.Tile):
				var at := Vector2(c.size.x * 0.5, 44)
				Kit.medal(c, at, 36, c.tex, DB.el_color(d.elements[0]), Color(UI.BRASS, 0.7), true, 1.6)
				UI.diamond(c, at + Vector2(30, 24), 13.0, UI.INK, UI.BRASS)
				UI.text(c, at + Vector2(30, 30), str(int(q.level)), 16, UI.CREAM, 1, UI.bold(), false)
				if d.ride: UI.icon(c, "ride", at + Vector2(-32, -26), 17, UI.PARCH)
				if q.job != "": UI.icon(c, "hammer", at + Vector2(-32, 24), 16, UI.PARCH)
				UI.text(c, Vector2(at.x, 104), Game.bname(q), 16, UI.CREAM, 1, null, false),
				func():
					m._sel = q.uid
					m._box = false
					m.again())
			t.tex = UI.head(q.id)
		if shown.is_empty(): Kit.label(g, "Nobody in camp fits that.", 17, UI.FADED)
	f.text_changed.connect(func(t: String):
		find.name = t
		fill.call())
	fill.call()
	m.keep_scroll("camp", col)

static func _nature(m: GameMenu, col: Node, b: Dictionary, d: Dictionary) -> void:
	if d.has("ability"): Kit.trait_card(col, d.ability)
	var mx := float(Rules.stat(b, "hp"))
	Kit.stat(col, "Health", "%d/%d" % [minf(b.hp, mx), mx], minf(1.0, b.hp / mx), UI.HP)
	for s in [["Attack", "atk", Color("#f09a54")], ["Defence", "def", Color("#8fb4e0")], ["Speed", "spd", Color("#9fe0b0")], ["Focus", "focus", Color("#c8a0ee")]]:
		var v := Rules.stat(b, s[1])
		# measured against a strong beast of the same level
		var top := Rules.stat({"id": b.id, "level": b.level, "gift": {}, "bond": 0.0}, s[1]) * 120.0 / maxf(1.0, float(d.stats[s[1]]))
		Kit.stat(col, s[0], str(v), v / maxf(1.0, top), s[2])
	Kit.label(col, "%d battles won   ·   %.1f km walked together" % [b.wins, float(b.walked) / 1000.0], 16, UI.FADED)
	Kit.heading(col, "Its story")
	Kit.label(col, NATURE.get(d.ecology.temperament, ""), 16, UI.CREAM, null, true)
	var facts := Kit.flow(col, 6)
	var food: String = d.capture.preferred_bait
	Kit.chip(facts, "Loves " + DB.item_name(food), "item:" + food, Color("#e89ab0"))
	var met: String = b.get("met", "")
	for g in Rules.gifted(b): Kit.chip(facts, "Gifted: " + g, "star5", Color("#ffe08a"))
	if met == "nursery": Kit.chip(facts, "Raised in Posy's nursery", "pen", Color("#e8c878"))
	if met == "hearthwall": Kit.chip(facts, "Chose you at the Hearthwall", "campfire", Color("#e8c878"))
	elif DB.biomes.has(met): Kit.chip(facts, "Bonded in " + DB.biomes[met].name, "pin", Color("#8fc8a8"))
	# camp beasts can be set to work
	if Game.P.party.find(b) < 0:
		Kit.heading(col, "Camp work")
		var w := Kit.flow(col)
		for j in d.work:
			var gives: String = Game.JOB_YIELD[j]
			Kit.thumb(Kit.button(w, "%s %s" % [j.capitalize(), "I".repeat(int(d.work[j]))], func():
				Game.assign(b, j)
				m.main.camp_beasts()
				m.again(), b.job == j, true, "item:" + gives))
		if b.job != "":
			Kit.thumb(Kit.button(w, "Rest", func():
				Game.assign(b, "")
				m.main.camp_beasts()
				m.again()))

static func _actions(m: GameMenu, v: Node, b: Dictionary) -> void:
	var r := Kit.hbox(v, 8)
	var P: Dictionary = Game.P
	var idx: int = P.party.find(b)
	if idx >= 0:
		Kit.thumb(Kit.button(r, "Lead", func():
			P.active = idx
			m.main.summon()
			m.again(), true, idx != int(P.active) and b.hp > 0, "star5")).size_flags_horizontal = Control.SIZE_EXPAND_FILL
		Kit.thumb(Kit.button(r, "Send to camp", func(): _to_camp(m, idx), false, P.party.size() > 1, "campfire")).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	else:
		Kit.thumb(Kit.button(r, "Take along", func():
			b.job = ""
			P.box.erase(b)
			P.party.append(b)
			Game.party_changed.emit(), true, P.party.size() < 5, "paw")).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var can: bool = P.party.size() + P.box.size() > 1 and not (idx >= 0 and P.party.size() == 1)
	var sure: bool = m._confirm == b.uid
	var go := Kit.thumb(Kit.button(r, "Tap again to release" if sure else "Let go", func(): _release(m, b), false, can))
	go.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if sure: go.add_theme_stylebox_override("normal", UI.box(Color("#7a2f26"), UI.BAD))

static func _to_camp(m: GameMenu, i: int) -> void:
	var b: Dictionary = Game.P.party[i]
	Game.P.party.remove_at(i)
	Game.P.box.append(b)
	Game.P.active = 0
	m._sel = b.uid
	m.main.summon()
	Game.party_changed.emit()

static func _release(m: GameMenu, b: Dictionary) -> void:
	if m._confirm != b.uid:
		m._confirm = b.uid
		m.again()
		return
	m._confirm = ""
	Game.P.party.erase(b)
	Game.P.box.erase(b)
	Game.P.active = 0
	m._sel = ""
	m.main.summon()
	m.main.camp_beasts()
	Game.save()
	m.again()

static func _moves(m: GameMenu, col: Node, b: Dictionary) -> void:
	Kit.label(col, "Up to four come into battle. Tap to choose.", 16, UI.FADED)
	var g := GridContainer.new()
	g.columns = 2
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_child(g)
	for id in Rules.learnset(b.id, b.level):
		var mv: Dictionary = DB.moves[id]
		var on: bool = id in b.moves
		var el := DB.el_color(mv.element)
		var t := Kit.tile(g, Vector2(0, 86), func(c: Kit.Tile):
			UI.plate(c, Rect2(Vector2.ONE, c.size - Vector2(2, 2)), Color("#2b4b40") if on else Color(UI.DEEP, 0.7), UI.BRASS.lightened(0.2) if on else Color(UI.BRASS, 0.22), 12.0)
			var at := Vector2(30, 30)
			c.draw_circle(at, 21, el.darkened(0.45))
			c.draw_arc(at, 21, 0, TAU, 32, el.lightened(0.3), 1.6, true)
			UI.icon(c, "kind:" + mv.kind, at, 27, UI.CREAM, false)
			UI.text(c, Vector2(58, 24), mv.name, 18, UI.CREAM if on else UI.PARCH, 0, UI.display(), false)
			UI.icon(c, "el:" + mv.element, Vector2(65, 42), 16, el.lightened(0.35), false)
			UI.text(c, Vector2(78, 48), "%s · %d · %ds" % [KIND_WORD[mv.kind], mv.power, ceili(mv.cooldown)] if mv.power > 0 else "%s · %ds" % [KIND_WORD[mv.kind], ceili(mv.cooldown)], 16, UI.FADED, 0, null, false)
			var lines := UI.wrap(mv.desc, c.size.x - 20.0, 16)
			UI.text(c, Vector2(12, 74), lines[0] + ("…" if lines.size() > 1 else "") if not lines.is_empty() else "", 16, Color(UI.PARCH, 0.75), 0, null, false)
			if on: UI.icon(c, "check", Vector2(c.size.x - 16, 16), 16, UI.GOOD),
			func():
				if on and b.moves.size() > 1: b.moves.erase(id)
				elif not on and b.moves.size() < 4: b.moves.append(id)
				else: Game.toast.emit("Four moves at most" if not on else "It needs at least one move", UI.BAD)
				m.again())
		t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for q in DB.beasts[b.id].moves:
		if int(q.level) > int(b.level):
			Kit.label(col, "Next: %s at level %d" % [DB.moves[q.id].name, q.level], 16, UI.BRASS.lightened(0.2))
			break

## The line of forms: earlier one, this one, what it can become.
static func _growth(m: GameMenu, col: Node, b: Dictionary, d: Dictionary) -> void:
	var line := [b.id]
	while DB.evolves_from.has(line[0]) and line.size() < 4: line.push_front(DB.evolves_from[line[0]])
	while DB.beasts[line[-1]].evolution and line.size() < 4: line.append(DB.beasts[line[-1]].evolution.to)
	if line.size() == 1:
		Kit.label(col, "%s does not change its form." % d.name, 17, UI.PARCH)
		return
	var path := Kit.art(col, Vector2(0, 104), func(c: Control):
		var n := line.size()
		var step := minf(150.0, (c.size.x - 90.0) / maxf(1.0, n - 1))
		var x0 := c.size.x * 0.5 - step * (n - 1) * 0.5
		for i in n:
			var id: String = line[i]
			var at := Vector2(x0 + i * step, 44)
			if i < n - 1:
				for k in 5: UI.diamond(c, at + Vector2(42 + (step - 84) * k / 4.0, 0), 2.4, Color(UI.BRASS, 0.8))
			var seen: bool = Game.P.seen.has(id)
			var here: bool = id == b.id
			if here: UI.glow(c, at, 58, 58, Color(1.0, 0.84, 0.45, 0.55))
			Kit.medal(c, at, 36 if here else 32, c.get_meta("tex")[i], DB.el_color(DB.beasts[id].elements[0]), UI.BRASS.lightened(0.3) if here else Color(UI.BRASS, 0.55), seen, 2.4 if here else 1.4)
			UI.text(c, at + Vector2(0, 56), DB.beasts[id].name if seen else "?", 17, UI.CREAM if here else UI.FADED, 1, UI.display(), false))
	path.set_meta("tex", line.map(func(i): return UI.head(i)))
	path.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if not d.evolution:
		Kit.label(col, "This is its grown form.", 16, UI.FADED)
		return
	var ok := true
	var need := Kit.flow(col)
	for q in Rules.evolution_checks(b, Game.world_state(), Game.P.inv):
		var words: String = String(q[0]).trim_suffix(".")
		if words.length() > 46: Kit.label(col, ("Done: " if q[1] else "Still to do: ") + q[0], 16, UI.GOOD if q[1] else UI.BAD, null, true)
		else: Kit.chip(need, words, "check" if q[1] else "cross", Color("#6cc87a") if q[1] else Color("#d8705c"))
		ok = ok and q[1]
	Kit.thumb(Kit.button(col, "Evolve", func():
		if Game.evolve(b):
			if b in Game.P.box: m.main.camp_beasts()
			else: m.main.summon()
			m.toggle(), true, ok, "levelup"))     # the journal closes and the change is watched

static func _care(m: GameMenu, col: Node, b: Dictionary, d: Dictionary) -> void:
	var any_lit := false
	for side in [["Likes", d.likes, Color("#6cc87a"), MenuBook.holding(m, b.id, false, b)], ["Dislikes", d.dislikes, Color("#d8705c"), MenuBook.holding(m, b.id, true, b)]]:
		var r := Kit.flow(col, 6)
		var lead := Kit.label(r, side[0], 16, UI.FADED)
		lead.custom_minimum_size = Vector2(70, 28)
		lead.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		for x: String in side[1]:
			var said := MenuBook.taste(x)
			Kit.taste_chip(r, said[1], said[0], side[2], x in side[3])
		any_lit = any_lit or not side[3].is_empty()
	Kit.label(col, "Lit ones are true here and now." if any_lit else "None of these holds here just now.", 16, UI.FADED, null, true)
	Kit.heading(col, "Offer from your satchel")
	var g := Kit.flow(col)
	var any := false
	for i in Game.P.inv:
		var it: Dictionary = DB.items[i]
		if not it.kind in ["bait", "heal", "revive", "cure"]: continue
		any = true
		var usable: bool = (it.kind == "bait" and Game.wants_food(b, i)) or (it.kind == "heal" and b.hp > 0 and b.hp < Rules.stat(b, "hp")) or (it.kind == "revive" and b.hp <= 0) or (it.kind == "cure" and Game.can_cure(b))
		var box := Kit.vbox(g, 2)
		var t := Kit.item_tile(box, i, str(Game.count(i)), i in d.likes, func():
			if it.kind == "bait": Game.feed(b, i)
			else: Game.use_on(b, i)
			m.main.sync_companion()
			m.again(), not usable)
		t.disabled = not usable
		var l := Kit.label(box, it.name, 16, UI.PARCH)
		l.custom_minimum_size.x = 88
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_constant_override("line_spacing", -3)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if not any: Kit.label(col, "Nothing to offer yet.", 16, UI.FADED)
