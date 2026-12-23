class_name MenuItems
## Satchel, crafting and camp building: a grid of pictures and one card about the one you picked.

const KINDS := [["Bondstones", ["bondstone"]], ["Bait and food", ["bait", "food"]], ["Remedies", ["heal", "revive", "cure"]],
	["Treasures", ["evolution"]], ["Tools and wear", ["tool", "gear"]], ["Materials", ["resource", "material"]]]
const USE := {"bondstone": "Lock on to a calm beast and throw one.", "bait": "Set it out to draw a beast near, or offer it to a companion.",
	"food": "Eat it to keep your strength up.", "heal": "Restores health, to you or a beast.", "revive": "Wakes a beast that cannot go on.",
	"cure": "Clears an ailment.", "evolution": "Some beasts need it to take a new shape.", "tool": "Carried tools work by themselves when you gather.",
	"gear": "Carry it and it protects you.", "resource": "For crafting and building.", "material": "For crafting."}
const STATION := {"campfire": "campfire", "workbench": "hammer", "forge": "hammer"}

## Two columns: the shelf on the left, the card on the right.
static func _split(m: GameMenu) -> Array:
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var left := Kit.sheet(split)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var shelf := Kit.scroll(left)
	var right := Kit.sheet(split, 18)
	right.custom_minimum_size.x = 320
	var card := Kit.vbox(right, 10)
	return [shelf, card]

## Big picture, name and a line, at the top of a card.
static func _hero(card: Node, icon: String, name: String, under: String, desc: String) -> void:
	var a := Kit.art(card, Vector2(0, 108), func(c: Control):
		var at := Vector2(c.size.x * 0.5, 54)
		UI.glow(c, at, 80, 66, Color(0.85, 0.95, 0.75, 0.3))
		UI.diamond(c, at, 53.0, Color(UI.DEEP, 0.8), Color(UI.BRASS, 0.75), 1.6)
		UI.diamond(c, at, 45.0, Color(0, 0, 0, 0), Color(UI.BRASS, 0.3), 1.0)
		UI.icon(c, icon, at, 72, Color.WHITE, false))
	a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var n := Kit.label(card, name, 24, UI.CREAM, UI.display(), true)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if under != "": Kit.label(card, under, 17, UI.BRASS.lightened(0.25), UI.bold(), true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if desc != "": Kit.label(card, desc, 17, UI.PARCH, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER

static func _spring(card: Node) -> void:
	var s := Control.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(s)

static func bag(m: GameMenu) -> void:
	var inv: Dictionary = Game.P.inv
	var hud: HUD = m.main.hud
	m.note("%d kinds of thing" % inv.size())
	var s := _split(m)
	var shelf: VBoxContainer = s[0]
	var card: VBoxContainer = s[1]
	var first := ""
	for g in KINDS:
		var ids: Array = inv.keys().filter(func(i): return DB.items[i].kind in g[1])
		if ids.is_empty(): continue
		ids.sort()
		if first == "": first = ids[0]
		if not inv.has(m._item): m._item = first
		Kit.heading(shelf, g[0])
		var f := Kit.flow(shelf)
		for i in ids:
			Kit.item_tile(f, i, str(Game.count(i)), i == m._item, func():
				m._item = i
				m.again())
	m.keep_scroll("bag", shelf)
	var id: String = m._item
	if not inv.has(id):
		Kit.label(card, "Your satchel is empty.", 17, UI.FADED, null, true)
		return
	var it: Dictionary = DB.items[id]
	_hero(card, "item:" + id, it.name, "%s  ·  you carry %d" % [it.kind.capitalize(), Game.count(id)], it.desc)
	if USE.has(it.kind): Kit.label(card, USE[it.kind], 16, UI.FADED, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_spring(card)
	if it.kind == "bondstone":
		var on: bool = hud.stone == id
		Kit.thumb(Kit.button(card, "Ready to throw" if on else "Throw these", func():
			hud.stone = id
			m.again(), true, not on, "bondstone"))
	elif it.kind == "bait":
		var on: bool = hud.bait_i == id
		Kit.thumb(Kit.button(card, "Ready as bait" if on else "Use as bait", func():
			hud.bait_i = id
			m.again(), true, not on, "bait"))
	if it.kind in ["heal", "food"] or id == "sweet_berry":
		Kit.thumb(Kit.button(card, "Use on yourself", func():
			Game.use_self(id)
			m.again(), it.kind != "bait", true, "heart"))

static func _recipe(m: GameMenu, at: Node, i: String, near: bool) -> void:
	var it: Dictionary = DB.items[i]
	var short: Array = it.recipe.keys().filter(func(k): return Game.count(k) < int(it.recipe[k]))
	var t := Kit.tile(at, Vector2(0, 60), func(c: Kit.Tile):
		var on: bool = c.selected
		var ok := near and short.is_empty()
		UI.plate(c, Rect2(Vector2.ONE, c.size - Vector2(2, 2)), Color("#2b4b40") if on else Color(UI.DEEP, 0.7), UI.BRASS.lightened(0.2) if on else Color(UI.BRASS, 0.22), 12.0)
		UI.icon(c, "item:" + i, Vector2(29, 30), 40, Color(1, 1, 1, 1.0 if short.is_empty() else 0.55), false)
		var name: String = it.name
		var sz := 17 if UI.width(name, 17, UI.display()) <= c.size.x - 60.0 else 14
		UI.text(c, Vector2(56, 26), name, sz, UI.CREAM if short.is_empty() else UI.FADED, 0, UI.display(), false)
		var under := "Ready" if ok else ("You have the makings" if short.is_empty() else "Needs " + DB.item_name(short[0]) + (" +%d" % (short.size() - 1) if short.size() > 1 else ""))
		UI.text(c, Vector2(56, 48), under, 15, UI.GOOD if ok else (UI.PARCH if short.is_empty() else Color("#d8907c")), 0, null, false),
		func():
			m._item = i
			m.again())
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.selected = i == m._item
	if i == Game.wanted("craft"): _task_mark(t)

# The small gold diamond that means a task, in a tile's corner.
static func _task_mark(t: Control) -> void:
	var a := Kit.art(t, Vector2(16, 16), func(c: Control): UI.diamond(c, Vector2(8, 8), 7.0, Color("#ffe08a"), UI.DEEP, 1.4))
	a.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	a.offset_left = -18
	a.offset_top = 2
	a.offset_right = -2
	a.offset_bottom = 18

## Ingredients as pictures, each with what you have against what is needed.
static func _costs(card: Node, cost: Dictionary) -> void:
	Kit.heading(card, "Needs")
	for k in cost:
		var have := Game.count(k)
		var need := int(cost[k])
		var name := DB.item_name(k)
		var a := Kit.art(card, Vector2(0, 48), func(c: Control):
			var ok := have >= need
			UI.plate(c, Rect2(0, 0, c.size.x, 46), Color(UI.DEEP, 0.75), Color("#6cc87a", 0.7) if ok else Color("#d8705c", 0.85), 10.0)
			UI.icon(c, "item:" + k, Vector2(26, 23), 34, Color(1, 1, 1, 1.0 if ok else 0.6), false)
			var n := "%d / %d" % [have, need]
			var nw := UI.width(n, 19, UI.bold())
			var sz := 18 if UI.width(name, 18) <= c.size.x - 62.0 - nw else 15
			UI.text(c, Vector2(50, 29), name, sz, UI.CREAM, 0, null, false)
			UI.text(c, Vector2(c.size.x - 12, 30), n, 19, UI.GOOD if ok else Color("#ff9d86"), 2, UI.bold(), false))
		a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		a.tooltip_text = name

## Recipes as named rows: what can be made now first, then the rest by the station that makes them.
static func craft(m: GameMenu) -> void:
	var st: Dictionary = m.main.stations()
	m.note("Beside you: " + (", ".join(st.keys()) if st.size() else "no campfire, workbench or forge"))
	var s := _split(m)
	var shelf: VBoxContainer = s[0]
	var card: VBoxContainer = s[1]
	var all: Array = DB.items.keys().filter(func(i): return not DB.items[i].recipe.is_empty())
	all.sort_custom(func(a, b): return [DB.items[a].kind, DB.items[a].name] < [DB.items[b].kind, DB.items[b].name])
	var ready: Array = all.filter(func(i): return st.has(DB.items[i].station) and Game.can_pay(DB.items[i].recipe))
	var asked := Game.wanted("craft")
	if not asked in all: asked = ""
	ready.erase(asked)
	var groups := [["For your task", [asked] if asked != "" else []], ["Ready to make", ready]]
	for w in STATION:
		var head: String = {"campfire": "At a campfire", "workbench": "At a workbench", "forge": "At a forge"}[w]
		groups.append([head + ("  ·  beside you" if st.has(w) else ""), all.filter(func(i): return DB.items[i].station == w and i != asked and not i in ready and Game.can_pay(DB.items[i].recipe)) + all.filter(func(i): return DB.items[i].station == w and i != asked and not Game.can_pay(DB.items[i].recipe))])
	groups = groups.filter(func(g): return not g[1].is_empty())
	if not m._item in all: m._item = groups[0][1][0]      # the task's, else the first that can be made
	for group in groups:
		Kit.heading(shelf, group[0])
		var f := GridContainer.new()
		f.columns = 3
		f.add_theme_constant_override("h_separation", 8)
		f.add_theme_constant_override("v_separation", 8)
		f.mouse_filter = Control.MOUSE_FILTER_PASS
		shelf.add_child(f)
		for i in group[1]: _recipe(m, f, i, st.has(DB.items[i].station))
	m.keep_scroll("craft", shelf)
	var id: String = m._item
	var it: Dictionary = DB.items[id]
	var col := Kit.scroll(card)
	_hero(col, "item:" + id, it.name, "you carry %d" % Game.count(id), it.desc)
	_costs(col, it.recipe)
	var near: bool = st.has(it.station)
	Kit.button(card, "Craft" if near else "Stand by a %s" % it.station, func():
		Game.craft(id)
		m.again(), true, near and Game.can_pay(it.recipe), STATION.get(it.station, "hammer"))

static func build(m: GameMenu) -> void:
	m.note("%d of 60 standing" % Game.P.built.size())
	var s := _split(m)
	var shelf: VBoxContainer = s[0]
	var card: VBoxContainer = s[1]
	var asked := Game.wanted("build")
	var order: Array = DB.structures.keys().filter(func(i): return i == asked)
	order += DB.structures.keys().filter(func(i): return i != asked and Game.can_pay(DB.structures[i].cost))
	order += DB.structures.keys().filter(func(i): return not i in order)
	if not DB.structures.has(m._item): m._item = order[0]
	Kit.heading(shelf, "It goes up right in front of you")
	var f := Kit.flow(shelf, 10)
	for i in order:
		var box := Kit.vbox(f, 2)
		var ok := Game.can_pay(DB.structures[i].cost)
		var t := Kit.item_tile(box, i, "", i == m._item, func():
			m._item = i
			m.again(), not ok, 96.0)
		if i == asked: _task_mark(t)
		var l := Kit.label(box, DB.structures[i].name, 14, UI.PARCH if ok else UI.FADED)
		l.custom_minimum_size.x = 96
		l.clip_text = true
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	Kit.button(shelf, "Pack up the nearest (returns half)", func():
		m.main.pack_up()
		m.again(), false, Game.P.built.size() > 0, "chest").size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	m.keep_scroll("build", shelf)
	var id: String = m._item
	var d: Dictionary = DB.structures[id]
	var col := Kit.scroll(card)
	_hero(col, "build:" + id, d.name, "", d.desc)
	_costs(col, d.cost)
	Kit.button(card, "Build here", func():
		m.main.build(id)
		m.again(), true, Game.can_pay(d.cost), "build")
