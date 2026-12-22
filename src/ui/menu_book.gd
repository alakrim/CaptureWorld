class_name MenuBook
## The bestiary and the tasks: what you have learned and what you have promised.

static func bestiary(m: GameMenu) -> void:
	if DB.beasts.has(m._sel):
		_entry(m, m._sel)
		return
	var P: Dictionary = Game.P
	m.note("%d seen   ·   %d bonded   ·   %d in all" % [P.seen.size(), P.caught.size(), DB.order.size()])
	var row := Kit.strip(m.body, 46, 6)
	var lands := [""] + DB.biomes.keys()
	for l in lands:
		var ids: Array = DB.order if l == "" else DB.order.filter(func(i): return DB.beasts[i].habitat.biomes[0] == l)
		var seen := ids.filter(func(i): return P.seen.has(i)).size()
		var name: String = "All" if l == "" else DB.biomes[l].name
		var w := UI.width(name, 17, UI.display()) + 34.0
		var t := Kit.tile(row, Vector2(w, 44), func(c: Kit.Tile):
			var on: bool = c.selected
			UI.plate(c, Rect2(Vector2.ZERO, c.size), Color("#33584a") if on else Color(UI.DEEP, 0.7), UI.BRASS if on else Color(UI.BRASS, 0.25), 12.0)
			UI.text(c, Vector2(c.size.x * 0.5, 24), name, 17, UI.CREAM if on else UI.PARCH, 1, UI.display(), false)
			UI.bar(c, Rect2(14, 33, c.size.x - 28, 4), float(seen) / maxi(1, ids.size()), UI.BRASS),
			func():
				m._land = l
				m.again())
		t.selected = m._land == l
	m.keep_scroll("lands", row)
	var sheet := Kit.sheet(m.body)
	sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var col := Kit.scroll(sheet)
	var g := Kit.flow(col, 6)
	for id in DB.order:
		var d: Dictionary = DB.beasts[id]
		if m._land != "" and d.habitat.biomes[0] != m._land: continue
		var seen: bool = P.seen.has(id)
		var t := Kit.tile(g, Vector2(92, 108), func(c: Kit.Tile):
			var at := Vector2(46, 44)
			var caught: bool = P.caught.has(id)
			Kit.medal(c, at, 38, c.tex, DB.el_color(d.elements[0]), UI.BRASS.lightened(0.25) if caught else Color(UI.BRASS, 0.35 if not seen else 0.6), seen, 2.4 if caught else 1.2)
			if not seen: UI.text(c, at + Vector2(0, 10), "?", 28, Color(UI.PARCH, 0.5), 1, UI.display(), false)
			if caught:
				UI.diamond(c, at + Vector2(30, -26), 11.0, UI.BRASS, UI.CREAM, 1.0)
				UI.icon(c, "bondstone", at + Vector2(30, -26), 13, UI.DEEP, false)
			UI.text(c, Vector2(46, 101), d.name if seen else "No. %03d" % d.num, 14, UI.CREAM if seen else UI.FADED, 1, null, false),
			(func():
				m._sel = id
				m.again()) if seen else Callable())
		t.tex = UI.head(id)
	m.keep_scroll("dex" + m._land, col)

static func _entry(m: GameMenu, id: String) -> void:
	var d: Dictionary = DB.beasts[id]
	var P: Dictionary = Game.P
	var got: bool = P.caught.has(id)
	var fam := int(P.fam.get(id, 0)) + (5 if got else 0)
	m.note("No. %03d" % d.num)
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	m.stage.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.stage.size_flags_stretch_ratio = 0.82
	split.add_child(m.stage)
	m.stage.show_beast(id)
	var sheet := Kit.sheet(split)
	sheet.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v := Kit.vbox(sheet, 8)
	var top := Kit.hbox(v, 10)
	var names := Kit.vbox(top, -2)
	names.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	Kit.label(names, d.name, 30, (Rules.RARITY_COLOR[d.rarity] as Color).lerp(UI.CREAM, 0.6), UI.display())
	Kit.label(names, "%s  ·  %s%s" % [d.title, d.rarity.capitalize(), "  ·  Bonded" if got else ""], 15, UI.FADED)
	Kit.button(top, "All", func():
		m._sel = ""
		m.again(), false, true, "back").custom_minimum_size.x = 100
	var col := Kit.scroll(v)
	var chips := Kit.flow(col, 6)
	for e in d.elements: Kit.element_chip(chips, e)
	Kit.label(col, d.lore, 16, UI.CREAM, null, true)
	Kit.heading(col, "Where it lives")
	var lands := Kit.flow(col, 6)
	for b in d.habitat.biomes: Kit.chip(lands, DB.biomes[b].name, "pin", Color("#8fc8a8"))
	var hour: String = d.habitat.active
	Kit.chip(lands, {"day": "By day", "night": "By night", "dawn_dusk": "Dawn and dusk"}.get(hour, "Any hour"), "wx:night" if hour == "night" else "wx:clear", Color("#e8c878"))
	Kit.label(col, ", ".join(d.habitat.spots).capitalize(), 15, UI.FADED, null, true)
	Kit.heading(col, "Habits")
	if fam >= 2:
		var h := Kit.flow(col, 6)
		Kit.chip(h, d.ecology.temperament.capitalize(), "paw", Color("#c8b088"))
		Kit.chip(h, DB.item_name(d.capture.preferred_bait), "item:" + d.capture.preferred_bait, Color("#e89ab0"))
		Kit.label(col, d.capture.condition, 16, UI.GOOD, null, true)
		var weak := Kit.flow(col, 6)
		var lead := Kit.label(weak, "Weak to", 15, UI.FADED)
		lead.custom_minimum_size = Vector2(62, 28)
		lead.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		for e in DB.weak_to(id): Kit.element_chip(weak, e)
	else:
		Kit.label(col, "Keep watching, throwing and failing. Its habits will become clear.", 15, UI.FADED, null, true)
	if got and d.evolution:
		Kit.heading(col, "Growth")
		var g := Kit.flow(col, 6)
		Kit.chip(g, "Level %d" % d.evolution.level, "levelup", Color("#8fc8e8"))
		Kit.chip(g, "Bond %d" % d.evolution.bond, "heart", Color("#e89ab0"))
		if d.evolution.item: Kit.chip(g, DB.item_name(d.evolution.item), "item:" + d.evolution.item, Color("#e8c878"))
		if d.evolution.condition: Kit.label(col, d.evolution.condition, 15, UI.PARCH, null, true)
	m.keep_scroll("entry" + id, col)

# ---- tasks ----
static func tasks(m: GameMenu) -> void:
	var P: Dictionary = Game.P
	m.note("%d finished" % P.done.size())
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var left := Kit.sheet(split, 10)
	left.custom_minimum_size.x = 290
	var list := Kit.scroll(left)
	var right := Kit.sheet(split, 20)
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var page := Kit.scroll(right)
	var active: Array = P.quests.keys()
	var done: Array = P.done.duplicate()
	done.reverse()
	if not (m._item in active or m._item in done): m._item = active[0] if not active.is_empty() else (done[0] if not done.is_empty() else "")
	for part in [["In hand", active], ["Finished", done]]:
		if part[1].is_empty(): continue
		Kit.heading(list, part[0])
		for id in part[1]:
			var q: Dictionary = DB.quest_by_id[id]
			var fin: bool = id in done
			var t := Kit.tile(list, Vector2(0, 52), func(c: Kit.Tile):
				var on: bool = c.selected
				if on: UI.plate(c, Rect2(Vector2.ZERO, c.size), Color("#33584a"), Color(UI.BRASS, 0.9), 12.0)
				var at := Vector2(24, 26)
				UI.diamond(c, at, 15.0, Color(UI.DEEP, 0.85), UI.BRASS if q.main else Color("#8fb4d8"), 1.4)
				UI.icon(c, "check" if fin else ("star5" if q.main else "scroll"), at, 14, UI.GOOD if fin else UI.CREAM, false)
				UI.text(c, Vector2(48, 32), q.name, 18, UI.CREAM if not fin else UI.FADED, 0, UI.display(), false),
				func():
					m._item = id
					m.again())
			t.selected = id == m._item
	m.keep_scroll("tasks", list)
	if m._item == "":
		var who: String = m.main.next_giver()
		Kit.label(page, "Nothing in hand", 26, UI.CREAM, UI.display())
		Kit.label(page, "Speak with %s at the Hearthwall." % m.main.NPC_NAMES[who] if who != "" else "People at the Hearthwall always need something.", 17, UI.PARCH, null, true)
		return
	var q: Dictionary = DB.quest_by_id[m._item]
	var fin: bool = m._item in done
	Kit.label(page, "MAIN STORY" if q.main else "A FAVOUR", 14, UI.BRASS.lightened(0.2), UI.bold())
	Kit.label(page, q.name, 30, UI.CREAM, UI.display(), true)
	Kit.label(page, "“%s”  %s" % [q.intro, "— " + m.main.NPC_NAMES[q.giver]], 16, UI.FADED, null, true)
	Kit.heading(page, "Steps")
	var next_found := false
	for i in q.steps.size():
		var s: Dictionary = q.steps[i]
		var v: float = s.count if fin else P.quests[m._item].prog[i]
		var full: bool = v >= s.count
		var next := not full and not next_found
		if next: next_found = true
		var a := Kit.art(page, Vector2(0, 46 if next else 34), func(c: Control):
			if next: UI.plate(c, Rect2(Vector2.ZERO, c.size), Color("#2f5144"), Color(UI.BRASS, 0.9), 12.0)
			var mid := c.size.y * 0.5
			UI.diamond(c, Vector2(18, mid), 9.0, UI.GOOD if full else Color(UI.DEEP, 0.9), UI.GOOD if full else UI.BRASS, 1.4)
			if full: UI.icon(c, "check", Vector2(18, mid), 11, UI.DEEP, false)
			UI.text(c, Vector2(36, mid + 6), s.text, 17, UI.CREAM if not full else UI.FADED, 0, UI.bold() if next else null, false)
			UI.text(c, Vector2(c.size.x - 12, mid + 6), "%d / %d" % [v, s.count], 16, UI.GOOD if full else UI.PARCH, 2, UI.bold(), false)
			if s.count > 1 and not full: UI.bar(c, Rect2(c.size.x - 150, mid - 3, 80, 6), v / float(s.count), UI.BRASS))
		a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if not fin and Game.quest_complete(m._item):
		Kit.label(page, "Return to %s." % m.main.NPC_NAMES[q.giver], 18, UI.GOOD, UI.display(), true)
	Kit.heading(page, "Reward")
	var r := Kit.flow(page, 8)
	Kit.chip(r, "%d experience" % q.reward.xp, "levelup", Color("#8fc8e8"))
	for k in q.reward.items: Kit.chip(r, "%d %s" % [q.reward.items[k], DB.item_name(k)], "item:" + k, Color("#e8c878"))
