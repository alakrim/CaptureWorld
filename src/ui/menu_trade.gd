class_name MenuTrade
## The carter's handcart, laid out like the workbench: his goods on the left, the bargain on the right.

static func build(m: GameMenu) -> void:
	var day := int(Game.P.day)
	var list := Trade.offers(day)
	var shop := Trade.shop()
	m.note(shop.get("note", "No money changes hands  ·  he leaves at dusk"))
	var s := MenuItems._split(m)
	var shelf: VBoxContainer = s[0]
	var card: VBoxContainer = s[1]
	var ids: Array = list.map(func(o): return o.id)
	if not m._item in ids:
		var ready: Array = list.filter(func(o): return Trade.can(o))
		m._item = (list[0] if ready.is_empty() else ready[0]).id
	Kit.heading(shelf, shop.get("title", "In the cart today"))
	var pick: Dictionary = {}
	for o in list:
		if o.id == m._item: pick = o
		_row(m, shelf, o)
	m.keep_scroll("trade", shelf)
	var col := card      # nothing here scrolls: the price and the button stay in sight
	var get_id: String = pick.get.keys()[0]
	var it: Dictionary = DB.items[get_id]
	MenuItems._hero(col, "item:" + get_id, "%d × %s" % [int(pick.get[get_id]), it.name], "you carry %d" % Game.count(get_id), "", true)
	Kit.label(col, "“%s”" % pick.line, 16, UI.CREAM, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	MenuItems._costs(col, pick.give)
	var why := Trade.locked(pick)
	var label := why if why != "" else (("Come back tomorrow" if not shop.is_empty() else "Sold out until next time") if Trade.stock(pick) <= 0 else "Swap")
	Kit.button(card, label, func():
		Trade.take(pick)
		m.again(), true, Trade.can(pick), "satchel")

# One offer as a wide row: what he wants, an arrow, what he gives.
static func _row(m: GameMenu, shelf: Node, o: Dictionary) -> void:
	var why := Trade.locked(o)
	var left := Trade.stock(o)
	var t := Kit.tile(shelf, Vector2(0, 68), func(c: Kit.Tile):
		var on: bool = m._item == o.id
		UI.plate(c, Rect2(Vector2.ONE, c.size - Vector2(2, 2)), Color("#2b4b40") if on else Color(UI.DEEP, 0.7), UI.BRASS.lightened(0.2) if on else Color(UI.BRASS, 0.22), 12.0)
		var dim := 1.0 if why == "" and left > 0 else 0.45
		var x := 34.0
		for k in o.give:
			UI.icon(c, "item:" + k, Vector2(x, 28), 38, Color(1, 1, 1, dim), false)
			var ok: bool = Game.count(k) >= int(o.give[k])
			UI.text(c, Vector2(x, 60), "%d" % int(o.give[k]), 15, UI.GOOD if ok else UI.BAD, 1, UI.bold(), false)
			x += 56.0
		x = 152.0
		for i in 3: UI.diamond(c, Vector2(x - 12 + i * 12, 28), 2.0 + i, Color(UI.BRASS, 0.9))
		x += 46.0
		for k in o.get:
			UI.icon(c, "item:" + k, Vector2(x, 28), 42, Color(1, 1, 1, dim), false)
			UI.text(c, Vector2(x, 60), "%d" % int(o.get[k]), 15, UI.CREAM, 1, UI.bold(), false)
		var label: String = DB.item_name(o.get.keys()[0])
		UI.text(c, Vector2(x + 34, 28), label, 18, UI.CREAM if dim == 1.0 else UI.FADED, 0, UI.display(), false)
		var under := why if why != "" else ("sold out" if left <= 0 else "%d left" % left)
		UI.text(c, Vector2(x + 34, 50), under, 14, UI.FADED, 0, null, false),
		func():
			m._item = o.id
			m.again())
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
