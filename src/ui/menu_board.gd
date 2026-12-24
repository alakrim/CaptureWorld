class_name MenuBoard
## A town's task board: the papers of the day and the ones already in the Warden's pocket, the chosen one large beside them.

static func build(m: GameMenu) -> void:
	var town: String = m.main.board_of
	m.note("%s  ·  new papers every morning" % Towns.by_id(town).get("name", ""))
	var s := MenuItems._split(m); var shelf: VBoxContainer = s[0]; var card: VBoxContainer = s[1]
	var mine := Jobs.taken(); var list := Jobs.today(town)
	mine.sort_custom(func(a, b): return int(Game.quest_complete(a)) > int(Game.quest_complete(b)))
	var ids: Array = mine + list.map(func(q): return q.id)
	if ids.is_empty(): Kit.label(shelf, "Nothing hangs here today that would suit you. Come back tomorrow.", 18, UI.PARCH, null, true); return
	if not m._item in ids: m._item = ids[0]
	if not mine.is_empty(): Kit.heading(shelf, "In your pocket")
	for id in mine: _paper(m, shelf, DB.quest_by_id[id])
	if not list.is_empty(): Kit.heading(shelf, "On the board")
	for q in list: _paper(m, shelf, q)
	m.keep_scroll("board", shelf)
	var q: Dictionary = DB.quest_by_id[m._item]; var step: Dictionary = q.steps[0]; var have: bool = Game.P.quests.has(q.id)
	Kit.label(card, q.name, 25, UI.CREAM, UI.display(), true)
	Kit.label(card, "“%s”" % q.intro, 17, UI.PARCH, null, true)
	var row := Kit.flow(card, 8)
	Kit.chip(row, "Level %d" % int(q.level), "paw", Color("#8fc0a0") if int(q.level) <= int(Game.P.level) + 2 else Color("#e8a070"))
	if step.ground != "" and Atlas.by_id.has(step.ground): Kit.chip(row, Atlas.by_id[step.ground].name, "pin", Color("#e8c878"))
	Kit.label(card, "%s  ·  %s" % [step.text, "%d of %d" % [int(Game.P.quests[q.id].prog[0]), int(step.count)] if have else "%d" % int(step.count)], 18, UI.CREAM, UI.bold(), true)
	var gifts := Kit.flow(card, 8)
	Kit.chip(gifts, "+%d experience" % int(q.reward.xp), "levelup", Color("#ffe08a"), 17)
	for k: String in q.reward.items: Kit.chip(gifts, "%d × %s" % [int(q.reward.items[k]), DB.item_name(k)], "item:" + k, Color("#e8c878"), 17)
	var room := Control.new(); room.size_flags_vertical = Control.SIZE_EXPAND_FILL; card.add_child(room)
	if not have: Kit.button(card, "Take the paper" if mine.size() < 3 else "Your pocket is full", func(): Game.quest_start(q.id); m.again(), true, mine.size() < 3, "scroll")
	elif Game.quest_complete(q.id): Kit.button(card, "Hand it in", func(): Jobs.hand_in(q.id); m._item = ""; m.again(), true, true, "check")
	else: Kit.button(card, "Pin it back up", func(): Jobs.drop(q.id); m.again(), false, true)

# One paper: cream, a little crooked in its colour, a pin at the top.
static func _paper(m: GameMenu, shelf: Node, q: Dictionary) -> void:
	var step: Dictionary = q.steps[0]; var have: bool = Game.P.quests.has(q.id); var ready: bool = have and Game.quest_complete(q.id)
	var t := Kit.tile(shelf, Vector2(0, 74), func(c: Kit.Tile):
		var on: bool = m._item == q.id; var tint := Color("#efe2c0") if hash(q.id) % 3 else Color("#e6d3a4")
		UI.plate(c, Rect2(Vector2(3, 5), c.size - Vector2(6, 8)), tint if on else tint.darkened(0.12), UI.BRASS if on else Color(UI.INK, 0.35), 5.0)
		UI.disc(c, Vector2(c.size.x * 0.5, 9), 5.0, Color("#a8402c")); UI.disc(c, Vector2(c.size.x * 0.5 - 1.5, 7.5), 1.8, Color("#e8a090"))
		UI.text(c, Vector2(20, 34), q.name, 19, UI.INK, 0, UI.display(), false)
		var under: String = "Done: hand it in" if ready else (step.text if not have else "%s  ·  %d of %d" % [step.text, int(Game.P.quests[q.id].prog[0]), int(step.count)])
		UI.text(c, Vector2(20, 56), under, 15, Color("#2f6a3a") if ready else Color(UI.INK, 0.8), 0, UI.body(), false)
		UI.text(c, Vector2(c.size.x - 20, 34), "Lv %d" % int(q.level), 15, Color(UI.INK, 0.75), 2, UI.bold(), false),
		func(): m._item = q.id; m.again())
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
