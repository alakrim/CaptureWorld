class_name MenuItems
## Satchel, crafting and camp building: a grid of pictures and one card about the one you picked.

const KINDS := [["Bondstones", ["bondstone"]], ["Bait and food", ["bait", "food"]], ["Remedies", ["heal", "revive", "cure"]],
	["Treasures", ["evolution"]], ["Tools and wear", ["tool", "gear"]], ["Materials", ["resource", "material"]]]
const USE := {"bondstone": "Lock on to a calm beast and throw one.", "bait": "Set it out to draw a beast near, or offer it to a companion.",
	"lure": "Set it down out in the wild, step back and wait.", "food": "Eat it to keep your strength up.", "heal": "Restores health, to you or a beast.", "revive": "Wakes a beast that cannot go on.",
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
static func _hero(card: Node, icon: String, name: String, under: String, desc: String, big := false) -> void:
	if big and (card as Control).get_viewport_rect().size.y < 560.0:
		var row := Kit.hbox(card, 10)
		Kit.art(row, Vector2(92, 92), func(c: Control):
			UI.glow(c, c.size * 0.5, 60, 56, Color(0.85, 0.95, 0.75, 0.32))
			UI.diamond(c, c.size * 0.5, 45.0, Color(UI.DEEP, 0.7), Color(UI.BRASS, 0.75), 1.6)
			UI.icon(c, icon, c.size * 0.5, 74, Color.WHITE, false))
		var words := Kit.vbox(row, 2)
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.alignment = BoxContainer.ALIGNMENT_CENTER
		Kit.label(words, name, 22, UI.CREAM, UI.display(), true)
		if under != "": Kit.label(words, under, 16, UI.BRASS.lightened(0.25), UI.bold(), true)
		if desc != "": Kit.label(card, desc, 17, UI.PARCH, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		return
	var a := Kit.art(card, Vector2(0, 58 if big else 108), func(c: Control):
		var at := Vector2(c.size.x * 0.5, 54)
		if big:
			at = c.size * 0.5
			var half := minf(c.size.x, c.size.y) * 0.5 - 2.0
			UI.glow(c, at, half * 1.5, half * 1.3, Color(0.85, 0.95, 0.75, 0.32))
			UI.diamond(c, at, half, Color(UI.DEEP, 0.7), Color(UI.BRASS, 0.75), 1.8)
			UI.diamond(c, at, half - 9.0, Color(0, 0, 0, 0), Color(UI.BRASS, 0.3), 1.0)
			UI.icon(c, icon, at, minf(half * 1.45, 176.0), Color.WHITE, false)
			return
		UI.glow(c, at, 80, 66, Color(0.85, 0.95, 0.75, 0.3))
		UI.diamond(c, at, 53.0, Color(UI.DEEP, 0.8), Color(UI.BRASS, 0.75), 1.6)
		UI.diamond(c, at, 45.0, Color(0, 0, 0, 0), Color(UI.BRASS, 0.3), 1.0)
		UI.icon(c, icon, at, 72, Color.WHITE, false))
	a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if big: a.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var n := Kit.label(card, name, 24, UI.CREAM, UI.display(), true)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if under != "": Kit.label(card, under, 17, UI.BRASS.lightened(0.25), UI.bold(), true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if desc != "": Kit.label(card, desc, 17, UI.PARCH, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER

static func _spring(card: Node) -> void:
	var s := Control.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(s)

const SHELF := ["Stones", "Food", "Cures", "Rare", "Gear", "Stuff"]     # short names for KINDS, in the grid
const CARD := 330.0
const GAP := 6

## How the satchel's one grid is laid out in a space: {cols, cell, named, rows_fit}. Names go under the
## tiles when everything still fits; rows are always whole.
static func shelf_layout(space: Vector2, groups: Array) -> Dictionary:
	var out := {}
	for cell in [Vector2(96, 124), Vector2(86, 86)]:
		var cols := maxi(1, int((space.x + GAP) / (cell.x + GAP)))      # even a sliver holds one
		var at := 0
		for n in groups:
			if cols > 1 and at % cols == cols - 1: at += 1      # a label never ends a row
			at += n + 1
		var rows := ceili(at / float(cols))
		out = {"cols": cols, "cell": cell, "named": cell.y > cell.x, "fits": rows * (cell.y + GAP) - GAP <= space.y, "rows": rows}
		if out.fits: return out
	var seen := maxi(1, int((space.y + GAP) / (out.cell.y + GAP)))
	out.cell.y = floorf((space.y + GAP) / seen) - GAP
	return out

static func bag(m: GameMenu) -> void:
	var inv: Dictionary = Game.P.inv
	var hud: HUD = m.main.hud
	m.note("%d kinds of thing" % inv.size())
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var left := Kit.sheet(split, 12)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var shelf := Kit.scroll(left)
	var right := Kit.sheet(split, 16)
	right.custom_minimum_size.x = CARD
	var card := Kit.vbox(right, 6)
	var held := []
	for k in KINDS.size():
		var ids: Array = inv.keys().filter(func(i): return DB.items[i].kind in KINDS[k][1])
		ids.sort()
		if not ids.is_empty(): held.append([SHELF[k], ids])
	if not held.is_empty() and not inv.has(m._item): m._item = held[0][1][0]
	var edge := Game.safe_edges()
	var view := m.get_viewport_rect().size - Vector2(edge.x + edge.z, edge.y + edge.w)
	var space := Vector2(view.x - GameMenu.RAIL - 24.0 - 12.0 - CARD - 34.0, view.y - 72.0 - 24.0)
	var lay := shelf_layout(space, held.map(func(g): return g[1].size()))
	var grid := GridContainer.new()
	grid.columns = lay.cols
	grid.add_theme_constant_override("h_separation", GAP)
	grid.add_theme_constant_override("v_separation", GAP)
	shelf.add_child(grid)
	for g in held:
		_word_cell(grid, lay, g[0])
		for i: String in g[1]:
			_thing(m, grid, i, lay)
	_rest_on_rows(shelf, lay.cell.y)
	m.keep_scroll("bag", shelf)
	var id: String = m._item
	if not inv.has(id):
		Kit.label(card, "Your satchel is empty.", 17, UI.FADED, null, true)
		return
	var it: Dictionary = DB.items[id]
	_hero(card, "item:" + id, it.name, "%s  ·  you carry %d" % [it.kind.capitalize(), Game.count(id)], it.desc, true)
	if USE.has(it.kind): Kit.label(card, USE[it.kind], 16, UI.FADED, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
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
	elif it.kind == "lure": Kit.thumb(Kit.button(card, "Set it down here", func(): m.toggle(); Game.world.main.lay_lure(id), true, true, "bait"))
	if it.kind in ["heal", "food"] or id == "sweet_berry":
		var eat := Kit.thumb(Kit.button(card, "Use on yourself", func():
			Game.use_self(id)
			m.again(), it.kind != "bait", true, "heart"))
		eat.disabled = not Game.can_use_self(id)

# A group's name takes a place in the grid, never the last of a row.
static func _word_cell(grid: GridContainer, lay: Dictionary, word: String, mark := false) -> void:
	if lay.cols > 1 and grid.get_child_count() % int(lay.cols) == int(lay.cols) - 1: Kit.art(grid, lay.cell, Callable())
	Kit.art(grid, lay.cell, func(c: Control):
		var mid := Vector2(c.size.x * 0.5, minf(c.size.y, 86.0) * 0.5)
		if mark: UI.icon(c, "check", mid + Vector2(0, -18), 16, Color("#9be0a8"), false)      # beside you
		else: UI.diamond(c, mid + Vector2(0, -16), 5.0, UI.BRASS)
		UI.text(c, mid + Vector2(0, 8), word, 19, UI.BRASS.lightened(0.3), 1, UI.display(), false)
		c.draw_line(mid + Vector2(-26, 20), mid + Vector2(26, 20), Color(UI.BRASS, 0.55), 1.0))

# The shelf always comes to rest on a whole row.
static func _rest_on_rows(shelf: VBoxContainer, tall: float) -> void:
	var box := shelf.get_parent() as ScrollContainer
	box.scroll_ended.connect(func():
		var step := tall + GAP
		box.create_tween().tween_property(box, "scroll_vertical", int(roundf(box.scroll_vertical / step) * step), 0.15))

# A thing in the satchel: its picture, how many, and its name underneath when there is room.
static func _thing(m: GameMenu, grid: Node, i: String, lay: Dictionary) -> void:
	var t := Kit.tile(grid, lay.cell, func(c: Kit.Tile):
		var side := minf(c.size.x, 86.0 if lay.named else c.size.y)
		var r := Rect2(Vector2((c.size.x - side) * 0.5, 0), Vector2(side, side)).grow(-1)
		UI.plate(c, r, Color("#35574a") if c.selected else Color(UI.DEEP, 0.72), UI.BRASS.lightened(0.2) if c.selected else Color(UI.BRASS, 0.3), 10.0)
		UI.glow(c, r.get_center(), side * 0.44, side * 0.44, Color(0.8, 0.95, 0.85, 0.13))
		UI.icon(c, "item:" + i, r.get_center() + Vector2(0, -3), side * 0.72, Color.WHITE, false)
		UI.text(c, r.end - Vector2(7, 7), str(Game.count(i)), 18, UI.CREAM, 2, UI.bold())
		if lay.named:
			var lines := UI.wrap(DB.item_name(i), c.size.x, 16)
			for k in mini(2, lines.size()): UI.text(c, Vector2(c.size.x * 0.5, side + 17.0 + k * 17.0), lines[k], 16, UI.CREAM if c.selected else UI.PARCH, 1, null, false),
		func():
			m._item = i
			m.again())
	t.selected = i == m._item

const TILE := Vector2(96, 124)     # a picture to read at a glance, its name beneath

## A thing that can be made or raised: drawn large; dim while something is missing, ticked when it can be done now.
static func _make_tile(m: GameMenu, at: Node, id: String, picture: String, name: String, cost: Dictionary, now: bool) -> Kit.Tile:
	var lacks: Array = cost.keys().filter(func(k): return Game.count(k) < int(cost[k]))
	var short := not lacks.is_empty()
	var t := Kit.tile(at, TILE, func(c: Kit.Tile):
		var r := Rect2(Vector2(5, 0), Vector2(86, 86)).grow(-1)
		UI.plate(c, r, Color("#35574a") if c.selected else Color(UI.DEEP, 0.72), UI.BRASS.lightened(0.2) if c.selected else Color(UI.BRASS, 0.55 if now else 0.3), 10.0)
		UI.glow(c, r.get_center(), 38, 38, Color(0.8, 0.95, 0.85, 0.13))
		UI.icon(c, picture, r.get_center(), 66, Color(1, 1, 1, 0.42 if short else 1.0), false)
		if now:
			UI.diamond(c, Vector2(18, 13), 10.0, Color("#2f6e48"), UI.CREAM, 1.2)
			UI.icon(c, "check", Vector2(18, 13), 12, UI.CREAM, false)
		for k in mini(3, lacks.size()):
			var spot := Vector2(78.0 - k * 27.0, 72.0)
			UI.disc(c, spot, 14.0, Color(UI.DEEP, 0.95))
			UI.ring(c, spot, 14.0, Color("#ff9079"), true)
			UI.icon(c, "item:" + lacks[k], spot, 21, Color.WHITE, false)
		var lines := UI.wrap(name, c.size.x, 16)
		for k in mini(2, lines.size()): UI.text(c, Vector2(c.size.x * 0.5, 103 + k * 17.0), lines[k], 16, UI.CREAM if c.selected else (UI.FADED if short else UI.PARCH), 1, null, false),
		func():
			m._item = id
			m.again())
	t.selected = id == m._item
	t.tooltip_text = name if not short else "%s: needs %s" % [name, ", ".join(lacks.map(func(k): return DB.item_name(k)))]
	return t

# The small gold diamond that means a task, in a tile's corner.
static func _task_mark(t: Control) -> void:
	var a := Kit.art(t, Vector2(16, 16), func(c: Control): UI.diamond(c, Vector2(8, 8), 7.0, Color("#ffe08a"), UI.DEEP, 1.4))
	a.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	a.offset_left = -18
	a.offset_top = 2
	a.offset_right = -2
	a.offset_bottom = 18

## Ingredients as tiles side by side: the thing, what you have against what is needed, and its name.
static func _costs(card: Node, cost: Dictionary) -> void:
	Kit.heading(card, "Needs")
	var row := Kit.hbox(card, 6)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	var w := minf(96.0, floorf((CARD - 34.0 - 6.0 * (cost.size() - 1)) / cost.size()))
	for k: String in cost:
		var have := Game.count(k)
		var need := int(cost[k])
		var name := DB.item_name(k)
		var a := Kit.art(row, Vector2(w, 100), func(c: Control):
			var ok := have >= need
			var tc := Color("#6cc87a") if ok else Color("#ff9d86")
			UI.plate(c, Rect2(1, 0, c.size.x - 2, 66), Color(UI.DEEP, 0.75), Color(tc, 0.8), 9.0)
			UI.icon(c, "item:" + k, Vector2(c.size.x * 0.5, 25), 38, Color(1, 1, 1, 1.0 if ok else 0.6), false)
			var n := "%d/%d" % [mini(have, 999), need]
			var x := (c.size.x - UI.width(n, 17, UI.bold()) - 15.0) * 0.5
			UI.icon(c, "check" if ok else "cross", Vector2(x + 6, 53), 12, tc, false)      # a shape as well as a colour
			UI.text(c, Vector2(x + 15, 59), n, 17, tc.lightened(0.2), 0, UI.bold(), false)
			var lines := UI.wrap(name, c.size.x, 16)
			for i in mini(2, lines.size()): UI.text(c, Vector2(c.size.x * 0.5, 81 + i * 16.0), lines[i], 16, UI.PARCH, 1, null, false))
		a.tooltip_text = "%s: %d of %d" % [name, have, need]

## The thing to be made, large, what it takes, and one button that stays put.
static func _bench(card: VBoxContainer, icon: String, name: String, under: String, desc: String, cost: Dictionary) -> void:
	_hero(card, icon, name, under, desc, true)
	_costs(card, cost)

## Tiles by station: the task's first, then what can be made now, then the rest.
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
	var groups := [["Task", [asked] if asked != "" else [], false], ["Ready", ready, false]]
	for w in STATION:
		var head: String = {"campfire": "Fire", "workbench": "Bench", "forge": "Forge"}[w]
		groups.append([head, all.filter(func(i): return DB.items[i].station == w and i != asked and not i in ready and Game.can_pay(DB.items[i].recipe)) + all.filter(func(i): return DB.items[i].station == w and i != asked and not Game.can_pay(DB.items[i].recipe)), st.has(w)])
	groups = groups.filter(func(g): return not g[1].is_empty())
	if not m._item in all: m._item = groups[0][1][0]      # the task's, else the first that can be made
	# one grid, group names in it, so that nothing is spent on headings and every row is whole
	var edge := Game.safe_edges()
	var view := m.get_viewport_rect().size - Vector2(edge.x + edge.z, edge.y + edge.w)
	var tall := view.y - 72.0 - 24.0
	var cell := Vector2(TILE.x, floorf((tall + GAP) / maxi(1, int((tall + GAP) / (TILE.y + GAP)))) - GAP)
	var cols := maxi(1, int((view.x - GameMenu.RAIL - 24.0 - 12.0 - 320.0 - 34.0 + GAP) / (cell.x + GAP)))
	var lay := {"cols": cols, "cell": cell}
	var grid := GridContainer.new()
	grid.columns = cols
	grid.add_theme_constant_override("h_separation", GAP)
	grid.add_theme_constant_override("v_separation", GAP)
	shelf.add_child(grid)
	for group in groups:
		_word_cell(grid, lay, group[0], group[2])
		for i: String in group[1]:
			var it: Dictionary = DB.items[i]
			var t := _make_tile(m, grid, i, "item:" + i, it.name, it.recipe, st.has(it.station) and Game.can_pay(it.recipe))
			t.custom_minimum_size = cell
			if i == asked: _task_mark(t)
	_rest_on_rows(shelf, cell.y)
	m.keep_scroll("craft", shelf)
	var id: String = m._item
	var it: Dictionary = DB.items[id]
	_bench(card, "item:" + id, it.name, "you carry %d" % Game.count(id), it.desc, it.recipe)
	var near: bool = st.has(it.station)
	var paid := Game.can_pay(it.recipe)
	Kit.thumb(Kit.button(card, ("Craft" if paid else "Something is missing") if near else "Stand by a %s" % it.station, func():
		Game.craft(id)
		m.again(), true, near and paid, STATION.get(it.station, "hammer")))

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
	var f := Kit.flow(shelf, GAP)
	for i: String in order:
		var paid := Game.can_pay(DB.structures[i].cost)
		var t := _make_tile(m, f, i, "build:" + i, DB.structures[i].name, DB.structures[i].cost, paid)
		if i == asked: _task_mark(t)
	Kit.thumb(Kit.button(shelf, "Pack up the nearest (returns half)", func():
		m.main.pack_up()
		m.again(), false, Game.P.built.size() > 0, "chest")).size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	m.keep_scroll("build", shelf)
	var id: String = m._item
	var d: Dictionary = DB.structures[id]
	# say beforehand why it cannot go up here
	var why: String = m.main.build_spot(id)[1]
	_bench(card, "build:" + id, d.name, "", why if why != "" else d.desc, d.cost)
	var paid := Game.can_pay(d.cost)
	Kit.thumb(Kit.button(card, "Something is missing" if not paid else ("No room here" if why != "" else "Build here"), func():
		m.main.build(id)
		m.again(), true, paid and why == "", "build"))
