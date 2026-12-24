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

## What a beast likes and shuns: [icon, short word]. Foods and goods carry their own picture and name.
const TASTES := {"silence": ["st:sleep", "Quiet"], "shiny_things": ["star5", "Shiny things"], "warm_stones": ["el:stone", "Warm stones"], "music": ["talk", "Music"],
	"darkness": ["wx:night", "The dark"], "high_places": ["jump", "Heights"], "sunlight": ["wx:clear", "Sun"], "wind": ["el:gale", "Wind"], "rain": ["wx:rain", "Rain"],
	"shallow_water": ["el:tide", "Shallows"], "mud": ["el:stone", "Mud"], "moonlight": ["wx:night", "Moonlight"], "strong_smells": ["wx:fog", "Strong smells"],
	"flowers": ["el:flora", "Flowers"], "fire": ["campfire", "Fire"], "snow": ["wx:snow", "Snow"], "thunder": ["wx:storm", "Thunder"], "fog": ["wx:fog", "Fog"],
	"tall_grass": ["el:flora", "Tall grass"], "cold": ["el:frost", "Cold"], "smoke": ["wx:ashfall", "Smoke"], "crowds": ["coop", "Crowds"],
	"loud_noise": ["kind:area", "Loud noise"], "sudden_movement": ["kind:dash", "Sudden moves"], "heat": ["st:burn", "Heat"]}

static func taste(key: String) -> Array:
	if TASTES.has(key): return TASTES[key]
	if DB.items.has(key): return ["item:" + key, DB.item_name(key)]
	return ["star5", key.replace("_", " ").capitalize()]

# A row of small pictures with their words; what is not yet learned stays a dark shape.
static func _tastes(col: Node, keys: Array, good: bool, known: bool, lit: Array = []) -> void:
	var row := Kit.flow(col, 4)
	for key: String in keys:
		var t := taste(key)
		var words := UI.wrap(t[1], 96.0, 16) if known else PackedStringArray(["?"])
		var on: bool = key in lit
		Kit.art(row, Vector2(100, 84 if known else 52), func(c: Control):
			var at := Vector2(c.size.x * 0.5, 24)
			var tc := Color("#7fe0a0") if good else Color("#ff9079")
			if on:
				UI.glow(c, at, 40, 36, Color(tc, 0.6))
				UI.diamond(c, at, 29.0, Color(0, 0, 0, 0), UI.CREAM, 2.0)
			UI.diamond(c, at, 24.0, Color(tc.darkened(0.75), 0.95) if known else Color("#0b1714"), Color(tc, 0.85) if known else Color(UI.CREAM, 0.18), 1.4)
			if known: UI.icon(c, t[0], at, 28, Color.WHITE if (t[0] as String).begins_with("item:") else tc.lightened(0.45), false)
			else: UI.icon(c, t[0], at, 28, Color(0, 0.02, 0.02, 0.0), false)
			if not known: UI.text(c, at + Vector2(0, 8), "?", 22, Color(UI.PARCH, 0.45), 1, UI.display(), false)
			else: for i in mini(2, words.size()): UI.text(c, Vector2(at.x, 66 + i * 16.0), words[i], 16, UI.PARCH, 1, null, false))

const SKIES := {"clear": "Clear skies", "rain": "Rain", "storm": "Storm", "fog": "Fog", "snow": "Snow", "ashfall": "Falling ash", "sandstorm": "Sandstorm", "aurora": "Aurora"}
const DIETS := {"carnivore": "Eats flesh", "herbivore": "Eats plants", "omnivore": "Eats anything", "mineral": "Feeds on stone", "energy": "Feeds on light and heat"}
const LIVES := {"solitary": "lives alone", "pair": "lives in pairs", "pack": "hunts in packs", "herd": "keeps to herds", "flock": "flies in flocks", "swarm": "moves in swarms"}
const RIDES := {"ground": "Carries you overland", "water": "Carries you on water", "flying": "Carries you through the air"}

# Other beasts by name, or as a dark shape where none has been met.
static func _kin(col: Node, lead: String, ids: Array) -> void:
	if ids.is_empty(): return
	var row := Kit.flow(col, 6)
	var l := Kit.label(row, lead, 16, UI.FADED)
	l.custom_minimum_size = Vector2(86, 30)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	for i: String in ids:
		var seen: bool = Game.P.seen.has(i)
		Kit.chip(row, DB.beasts[i].name if seen else "Not yet met", "paw", Color("#c8b088") if seen else Color("#7a8a84"))

## Which of its likes (or dislikes) hold where the beast, or else the Warden, stands now.
static func holding(m: GameMenu, id: String, bad: bool, b: Dictionary = {}) -> Array:
	var c := Traits.beside()
	if c != null and c.data.uid == b.get("uid", ""): return Nature.liked(id, c.global_position, bad, c)
	return Nature.liked(id, m.main.player.global_position, bad)

## The beasts that can be leafed through from here, in the order of the list left behind.
static func leaves(land: String) -> Array:
	return DB.order.filter(func(i): return Game.P.seen.has(i) and (land == "" or DB.beasts[i].habitat.biomes[0] == land))

static func leaf(m: GameMenu, step: int) -> void:
	var all := leaves(m._land)
	if all.is_empty(): return
	m._sel = all[posmod(all.find(m._sel) + step, all.size())]
	Sfx.play("click")
	m.again()

static func _entry(m: GameMenu, id: String) -> void:
	var d: Dictionary = DB.beasts[id]
	var P: Dictionary = Game.P
	var got: bool = P.caught.has(id)
	var fam := int(P.fam.get(id, 0)) + (5 if got else 0)
	var known := fam >= 2
	var all := leaves(m._land)
	m.note("No. %03d   ·   %d of %d" % [d.num, all.find(id) + 1, all.size()])
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	# ---- the plate: the beast in its own land, its name upon it ----
	m.stage.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	m.stage.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_child(m.stage)
	m.stage.plate = true
	m.stage.turned = func(step: int): leaf(m, step)
	m.stage.show_beast(id)
	var over := Kit.art(m.stage.deco, Vector2.ZERO, func(c: Control):
		var rare: Color = (Rules.RARITY_COLOR[d.rarity] as Color).lerp(UI.CREAM, 0.65)
		UI.glow(c, Vector2(150, 44), 260, 66, Color(0, 0.05, 0.03, 0.7))
		UI.text(c, Vector2(20, 46), d.name, 38, rare, 0, UI.display())
		UI.text(c, Vector2(22, 72), "%s  ·  %s%s" % [d.title, d.rarity.capitalize(), "  ·  Bonded" if got else ""], 17, UI.CREAM)
		var x := 22.0
		for e: String in d.elements:
			var col := DB.el_color(e)
			var w := UI.width(DB.elements.names[e], 17, UI.bold()) + 40.0
			UI.plate(c, Rect2(x, 84, w, 30), Color(UI.DEEP, 0.85), Color(col, 0.85), 8.0)
			UI.icon(c, "el:" + e, Vector2(x + 16, 99), 18, col.lightened(0.35), false)
			UI.text(c, Vector2(x + 30, 105), DB.elements.names[e], 17, col.lightened(0.55), 0, UI.bold(), false)
			x += w + 8.0)
	over.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in [-1, 1]:
		var t := Kit.tile(m.stage.deco, Vector2(64, 76), func(c: Kit.Tile):
			UI.diamond(c, c.size * 0.5, 26.0, Color(UI.INK, 0.78), Color(UI.BRASS, 0.85), 1.4)
			UI.icon(c, "back" if side < 0 else "next", c.size * 0.5, 22, UI.CREAM, false),
			func(): leaf(m, side))
		t.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT if side < 0 else Control.PRESET_CENTER_RIGHT)
		t.offset_left = 6.0 if side < 0 else -70.0
		t.offset_right = 70.0 if side < 0 else -6.0
		t.offset_top = -38
		t.offset_bottom = 38
	# ---- what is known of it, and what is not yet ----
	var sheet := Kit.sheet(split, 12)
	sheet.custom_minimum_size.x = 340
	var col := Kit.scroll(sheet)
	col.add_theme_constant_override("separation", 6)
	Kit.thumb(Kit.button(col, "All beasts", func():
		m._sel = ""
		m.again(), false, true, "back"))
	if d.has("ability"):
		if got: Kit.trait_card(col, d.ability)
		else: Kit.label(col, "Bond one to learn its own way.", 16, UI.FADED, null, true)
	var likes := holding(m, id, false) if known else []
	var shuns := holding(m, id, true) if known else []
	Kit.heading(col, "Likes")
	_tastes(col, d.likes, true, known, likes)
	Kit.heading(col, "Shuns")
	_tastes(col, d.dislikes, false, known, shuns)
	if not likes.is_empty() or not shuns.is_empty(): Kit.label(col, "Ringed and bright: true where you stand now.", 16, UI.FADED, null, true)
	Kit.heading(col, "Habits")
	if known:
		var h := Kit.flow(col, 6)
		Kit.chip(h, d.ecology.temperament.capitalize(), "paw", Color("#c8b088"))
		Kit.chip(h, DB.item_name(d.capture.preferred_bait), "item:" + d.capture.preferred_bait, Color("#e89ab0"))
		Kit.label(col, d.capture.condition, 17, UI.GOOD, null, true)
		Kit.label(col, "A %s. Offer %s first; a weakened, calm beast says yes more often." % [d.ecology.temperament + " one", DB.item_name(d.capture.preferred_bait)], 16, UI.PARCH, null, true)
		var weak := Kit.flow(col, 6)
		var lead := Kit.label(weak, "Weak to", 16, UI.FADED)
		lead.custom_minimum_size = Vector2(68, 30)
		lead.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		for e in DB.weak_to(id): Kit.element_chip(weak, e)
	else: Kit.label(col, "Watch it, throw and try. It will show itself.", 16, UI.FADED, null, true)
	Kit.heading(col, "Where it lives")
	var lands := Kit.flow(col, 6)
	for b in d.habitat.biomes: Kit.chip(lands, DB.biomes[b].name, "pin", Color("#8fc8a8"))
	var hour: String = d.habitat.active
	Kit.chip(lands, {"day": "By day", "night": "By night", "dawn_dusk": "Dawn and dusk"}.get(hour, "Any hour"), "wx:night" if hour == "night" else "wx:clear", Color("#e8c878"))
	Kit.label(col, ", ".join(d.habitat.spots).capitalize(), 16, UI.FADED, null, true)
	var skies := Kit.flow(col, 6)
	for w: String in d.habitat.weather: Kit.chip(skies, SKIES.get(w, w.capitalize()), HudSky.icon_of(w, hour == "night"), Color("#b8d4ee"))
	if known:
		Kit.heading(col, "Food and foes")
		Kit.label(col, "%s  ·  %s" % [DIETS.get(d.ecology.diet, d.ecology.diet.capitalize()), LIVES.get(d.ecology.social, "")], 16, UI.PARCH, null, true)
		_kin(col, "Hunts", d.ecology.prey)
		_kin(col, "Hunted by", DB.order.filter(func(i): return id in DB.beasts[i].ecology.prey))
		Kit.heading(col, "Strengths")
		for s in [["Health", "hp", UI.HP], ["Attack", "atk", Color("#f09a54")], ["Defence", "def", Color("#8fb4e0")], ["Speed", "spd", Color("#9fe0b0")], ["Focus", "focus", Color("#c8a0ee")]]:
			Kit.stat(col, s[0], str(int(d.stats[s[1]])), minf(1.0, float(d.stats[s[1]]) / 140.0), s[2])
		Kit.heading(col, "What it gives")
		var gives := Kit.flow(col, 6)
		for q in d.drops: Kit.chip(gives, DB.item_name(q.item), "item:" + q.item, Color("#e8c878"))
		var works := Kit.flow(col, 6)
		for j: String in d.work: Kit.chip(works, "%s %s" % [j.capitalize(), "I".repeat(int(d.work[j]))], "item:" + Game.JOB_YIELD[j], Color("#8fc8a8"))
		Kit.chip(works, RIDES.get(str(d.ride), "Not ridden"), "ride" if d.ride else "cross", Color("#8fc8e8") if d.ride else Color("#8a9a90"))
	if d.evolution:
		var to: String = d.evolution.to
		Kit.heading(col, "Grows into")
		var seen: bool = P.seen.has(to)
		var next := Kit.art(col, Vector2(0, 64), func(c: Control):
			Kit.medal(c, Vector2(34, 32), 29, c.tex, DB.el_color(DB.beasts[to].elements[0]), Color(UI.BRASS, 0.7), seen, 1.6)
			UI.text(c, Vector2(74, 30), DB.beasts[to].name if seen else "?", 20, UI.CREAM if seen else UI.FADED, 0, UI.display(), false))
		next.tex = UI.head(to)
		next.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if known:
			var need := "Level %d, bond %d" % [d.evolution.level, d.evolution.bond]
			if d.evolution.item: need += ", " + DB.item_name(d.evolution.item)
			Kit.label(col, need + ("." if not d.evolution.condition else ". " + d.evolution.condition), 16, UI.PARCH, null, true)
	Kit.heading(col, "Field notes")
	Kit.label(col, d.lore, 17, UI.CREAM, null, true)
	Kit.label(col, "Written down by %s" % d.lore_by, 14, UI.FADED, null, true)
	m.keep_scroll("entry" + id, col)

# ---- tasks ----
## Where the step in hand is done: a country, the camp, the Hearthwall, or "" for anywhere.
static func where(q: Dictionary, i: int) -> String:
	if i < 0: return "Hearthwall"
	var s: Dictionary = q.steps[i]
	if s.type in ["build", "assign"]: return "Your camp"
	var t: String = s.target
	if t.begins_with("biome:"): t = t.substr(6)
	if DB.biomes.has(t): return DB.biomes[t].name
	if DB.beasts.has(t): return DB.biomes[DB.beasts[t].habitat.biomes[0]].name
	if s.type == "offer":      # given at the altar the task leads to
		for o: Dictionary in q.steps:
			if o.type in ["reach", "echo"] and DB.biomes.has(o.target): return DB.biomes[o.target].name
	return ""

## The first step still open, or -1 when only the telling is left.
static func open_step(q: Dictionary) -> int:
	for i in q.steps.size():
		if int(Game.P.quests[q.id].prog[i]) < int(q.steps[i].count): return i
	return -1

## Tasks in hand: ready ones first, then the story, then favours.
static func in_hand() -> Array:
	var rank := func(id: String) -> int: return 0 if Game.quest_complete(id) else (1 if DB.quest_by_id[id].main else 2)
	var out: Array = Game.P.quests.keys()
	out.sort_custom(func(a, b): return [rank.call(a), DB.quest_by_id[a].level] < [rank.call(b), DB.quest_by_id[b].level])
	return out

static func tasks(m: GameMenu) -> void:
	var P: Dictionary = Game.P
	m.note("%d finished" % P.done.size())
	var sheet := Kit.sheet(m.body, 12)
	sheet.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var page := Kit.scroll(sheet)
	var active := in_hand()
	if active.is_empty():
		var who: String = m.main.next_giver()
		Kit.label(page, "Nothing in hand", 26, UI.CREAM, UI.display())
		Kit.label(page, "Speak with %s %s." % [Main.name_of(who), Main.home_of(who)] if who != "" else "The boards in the towns always have something.", 17, UI.PARCH, null, true)
	for n in active.size():
		_task_card(m, page, DB.quest_by_id[active[n]], n == 0)
	if not P.done.is_empty():
		Kit.heading(page, "Finished")
		var stamps := Kit.flow(page, 6)
		var done: Array = P.done.duplicate()
		done.reverse()
		for n in done.size(): _stamp(m, stamps, DB.quest_by_id[done[n]], n)
	m.keep_scroll("tasks", page)

# A task in two lines: its name and who asks; what is to be done. A tap opens the chart.
static func _task_card(m: GameMenu, at: Node, q: Dictionary, first: bool) -> void:
	var i := open_step(q)
	var tex := Faces.of(m, q.giver)
	var who: String = Main.name_of(q.giver)
	var t := Kit.tile(at, Vector2(0, 94), func(c: Kit.Tile):
		var back := i < 0
		UI.plate(c, Rect2(Vector2.ONE, c.size - Vector2(2, 2)), Color("#2f5144") if first else Color(UI.DEEP, 0.7), Color(UI.BRASS, 0.95 if first else 0.3), 14.0)
		Faces.draw(c, tex, q.giver, Vector2(48, c.size.y * 0.5), 34.0)
		if q.main:
			UI.diamond(c, Vector2(76, 20), 10.0, UI.INK, UI.BRASS, 1.2)
			UI.icon(c, "star5", Vector2(76, 20), 12, Color("#ffe08a"), false)
		var x := 98.0
		var w := UI.text(c, Vector2(x, 34), q.name, 21, UI.CREAM, 0, UI.display(), false)
		UI.text(c, Vector2(x + w + 12, 34), who, 16, UI.FADED, 0, null, false)
		if back: UI.text(c, Vector2(x, 62), "Hand it in at any task board" if q.has("job") else "Go back and tell " + who, 17, UI.GOOD, 0, UI.bold(), false)
		else:
			var s: Dictionary = q.steps[i]
			var said := UI.text(c, Vector2(x, 62), s.text, 17, UI.CREAM, 0, UI.bold(), false)
			if int(s.count) > 1: UI.text(c, Vector2(x + said + 12, 62), "%d / %d" % [Game.P.quests[q.id].prog[i], s.count], 17, UI.BRASS.lightened(0.35), 0, UI.bold(), false)
		# the road so far: a mark for each step
		for k in q.steps.size():
			var p := Vector2(x + 6 + k * 18.0, 79)
			var got: bool = int(Game.P.quests[q.id].prog[k]) >= int(q.steps[k].count)
			UI.diamond(c, p, 6.0 if k == i else 4.5, UI.GOOD if got else Color(UI.INK, 0.9), UI.GOOD if got else (UI.CREAM if k == i else Color(UI.BRASS, 0.6)), 1.6 if k == i else 1.0)
		# where, and what it earns
		var place := where(q, i)
		var right := c.size.x - 16.0
		if place != "":
			var pw := UI.width(place, 16, UI.bold())
			UI.text(c, Vector2(right, 34), place, 16, Color("#a8d8bc"), 2, UI.bold(), false)
			UI.icon(c, "pin", Vector2(right - pw - 13, 28), 17, Color("#a8d8bc"), false)
		var rx := right - 14.0
		var keys: Array = q.reward.items.keys()
		keys.reverse()
		for k: String in keys:
			UI.icon(c, "item:" + k, Vector2(rx, 66), 30, Color.WHITE, false)
			if int(q.reward.items[k]) > 1: UI.text(c, Vector2(rx + 15, 84), str(int(q.reward.items[k])), 16, UI.CREAM, 2, UI.bold())
			rx -= 40.0,
		func(): m.show_tab("Map"))
	t.tooltip_text = "%s asks. See the chart." % who
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if first: t.set_meta("first_focus", true)

# A finished task, pressed into the page like a stamp.
static func _stamp(m: GameMenu, at: Node, q: Dictionary, n: int) -> void:
	var tex := Faces.of(m, q.giver)
	var lean := [-0.09, 0.06, -0.03, 0.1, -0.06][n % 5] as float
	Kit.art(at, Vector2(116, 128), func(c: Control):
		var mid := Vector2(c.size.x * 0.5, 44)
		c.draw_set_transform(mid, lean, Vector2.ONE)
		var ink := Color(UI.BRASS if q.main else Color("#8fb4d8"), 0.9)
		c.draw_arc(Vector2.ZERO, 40, 0, TAU, 56, ink, 2.0, true)
		for k in 24: c.draw_circle(Vector2.from_angle(k * TAU / 24.0) * 35.0, 1.3, ink)
		Faces.draw(c, tex, q.giver, Vector2.ZERO, 28.0)
		UI.diamond(c, Vector2(27, 26), 11.0, Color("#2f6e48"), UI.CREAM, 1.2)
		UI.icon(c, "check", Vector2(27, 26), 13, UI.CREAM, false)
		c.draw_set_transform(Vector2.ZERO)
		var lines := UI.wrap(q.name, c.size.x, 16)
		for k in mini(2, lines.size()): UI.text(c, Vector2(mid.x, 103 + k * 17.0), lines[k], 16, UI.PARCH, 1, null, false))
