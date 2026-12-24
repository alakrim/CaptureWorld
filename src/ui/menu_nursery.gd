class_name MenuNursery
## Posy's nursery: two of the Warden's beasts side by side, what stands in the way, what it takes, and the young one when
## its days are up.

static var pair := ["", ""]

static func build(m: GameMenu) -> void:
	m.note("Two that trust you, and share a land or an element")
	var s := MenuItems._split(m); var shelf: VBoxContainer = s[0]; var card: VBoxContainer = s[1]
	var now := Nursery.waiting()
	if not now.is_empty(): _waiting(m, shelf, card, now); return
	var list: Array = (Game.P.party + Game.P.box).filter(func(b): return DB.beasts[b.id].rarity != "mythic")
	list.sort_custom(func(a, b): return float(a.bond) > float(b.bond))
	Kit.heading(shelf, "Your beasts")
	var grid := Kit.flow(shelf, 8)
	for b in list.slice(0, 60): _beast(m, grid, b)
	m.keep_scroll("nursery", shelf)
	var a := MenuBeasts.find(pair[0]); var b := MenuBeasts.find(pair[1])
	var row := Kit.hbox(card, 8); row.alignment = BoxContainer.ALIGNMENT_CENTER
	for q in [a, b]: _medal(m, row, q)
	var why := Nursery.why_not(a, b)
	if why != "": Kit.label(card, why, 18, Color("#ffc8a0"), null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	else:
		var names := []
		for q in [a, b]:
			var n: String = DB.beasts[Nursery.first_shape(q.id)].name
			if not n in names: names.append(n)
		Kit.label(card, "A young " + " or ".join(names), 21, UI.CREAM, UI.display(), true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		Kit.label(card, "It takes after both, and now and then does a little better. Ready in %d days." % Nursery.DAYS, 16, UI.PARCH, null, true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	MenuItems._costs(card, Nursery.FEED)
	Kit.button(card, "Leave it to Posy", func():
		if Nursery.start(a, b):
			pair = ["", ""]
			Sfx.play("good", 1.1, -7.0)
		m.again(), true, why == "" and Game.can_pay(Nursery.FEED), "pen")

static func _waiting(m: GameMenu, shelf: Node, card: Node, now: Dictionary) -> void:
	var left := Nursery.days_left()
	Kit.heading(shelf, "In the straw")
	Kit.label(shelf, "%s and %s are taking turns. Posy will not let anybody shout in here." % now.of if left > 0 else "Something small is awake, and wants to see you.", 18, UI.CREAM, null, true)
	var tex: Texture2D = DB.icon(now.young.id)
	Kit.art(card, Vector2(0, 150), func(c: Control):
		UI.glow(c, c.size * 0.5, 90, 70, Color(1.0, 0.85, 0.5, 0.35)); Kit.medal(c, c.size * 0.5, 62.0, tex, Color.WHITE if left == 0 else Color(0.05, 0.1, 0.08, 0.95), UI.BRASS, left == 0)).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	Kit.label(card, "Ready to come with you" if left == 0 else ("One more day" if left == 1 else "%d more days" % left), 21, UI.CREAM, UI.display(), true).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if left == 0:
		Kit.button(card, "Welcome it", func():
			var c := Nursery.collect(); var gifts := Rules.gifted(c); Sfx.play("quest")
			Game.toast.emit("%s joins you%s" % [Game.bname(c), "  ·  gifted: " + ", ".join(gifts) if not gifts.is_empty() else ""], Color("#ffe0b0")); m.again(), true, true, "paw")

static func _medal(m: GameMenu, row: Node, b: Dictionary) -> void:
	var tex: Texture2D = null if b.is_empty() else DB.icon(b.id)
	Kit.tile(row, Vector2(132, 150), func(c: Kit.Tile):
		if tex: Kit.medal(c, Vector2(66, 62), 52.0, tex, Color.WHITE, UI.BRASS, true)
		else: UI.disc(c, Vector2(66, 62), 52.0, Color(UI.DEEP, 0.7)); UI.icon(c, "paw", Vector2(66, 62), 36, Color(UI.BRASS, 0.5), false)
		UI.text(c, Vector2(66, 136), "" if b.is_empty() else Game.bname(b), 16, UI.CREAM, 1, UI.bold(), false),
		func(): if not b.is_empty(): pair[pair.find(b.uid)] = ""; m.again())

static func _beast(m: GameMenu, at: Node, b: Dictionary) -> void:
	var tex: Texture2D = DB.icon(b.id); var good: bool = int(b.level) >= Nursery.LEVEL and float(b.bond) >= Nursery.BOND
	Kit.tile(at, Vector2(92, 112), func(c: Kit.Tile):
		var on: bool = b.uid in pair
		UI.plate(c, Rect2(Vector2.ONE, c.size - Vector2(2, 2)), Color("#2b4b40") if on else Color(UI.DEEP, 0.6), UI.BRASS if on else Color(UI.BRASS, 0.2), 12.0)
		Kit.medal(c, Vector2(46, 42), 32.0, tex, Color.WHITE if good else Color(0.6, 0.6, 0.6), UI.BRASS if good else Color(UI.BRASS, 0.3), true)
		UI.text(c, Vector2(46, 90), Game.bname(b), 13, UI.CREAM if good else UI.FADED, 1, UI.bold(), false)
		UI.text(c, Vector2(46, 105), "Lv %d · ♥ %d" % [int(b.level), int(b.bond)], 12, UI.FADED, 1, null, false),
		func():
			if b.uid in pair: pair[pair.find(b.uid)] = ""
			elif pair[0] == "": pair[0] = b.uid
			else: pair[1] = b.uid
			m.again())
