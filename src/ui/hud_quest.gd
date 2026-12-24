class_name HudQuest extends Pane
## The task in hand as plain lettering over the land: one line while exploring, the whole list for a
## moment whenever it changes.

const W := 256.0
var rows := []               # [kind, text, count]  kind: title, step, done, hint
var calm := false
var _open := 0.0             # seconds the whole list stays out

func refresh(main: Node, war: bool, dt: float) -> void:
	var was := calm
	_open = maxf(0.0, _open - dt)
	var P: Dictionary = Game.P
	var out := []; var ring: bool = main.trials != null and main.trials.on()
	if ring: out = main.trials.rows(); _open = 5.0
	elif P.quests.is_empty():
		var who: String = main.next_giver()
		if who != "": out.append(["hint", "Speak with %s" % Main.name_of(who), ""])
	for id in P.quests.keys().slice(0, 0 if ring else 2):
		var q: Dictionary = DB.quest_by_id[id]
		out.append(["title", q.name, "main" if q.main else ""])
		if Game.quest_complete(id):
			out.append(["ready", "Return to %s" % Main.name_of(q.giver), ""])
			continue
		for i in q.steps.size():
			var s: Dictionary = q.steps[i]
			var v: float = P.quests[id].prog[i]
			if v < s.count: out.append(["step", s.text, "%d/%d" % [v, s.count] if s.count > 1 else ""])
	if out != rows:
		var grew := rows.is_empty() or out.size() != rows.size()
		rows = out
		_open = 5.0
		queue_redraw()
		if grew and is_inside_tree():
			modulate.a = 0.0
			create_tween().tween_property(self, "modulate:a", 1.0, 0.2)
	calm = not war and _open <= 0.0
	if calm != was: queue_redraw()

# In calm, only the next thing to do.
func _shown() -> Array:
	if not calm: return rows
	for kind in ["ready", "step", "hint"]:
		for r in rows:
			if r[0] == kind: return [r]
	return rows.slice(0, 1)

func _draw() -> void:
	if rows.is_empty(): return
	var y := 4.0
	var lines := []
	for r in _shown():
		var parts := UI.wrap(r[1], W - (64.0 if r[2] != "" and r[0] == "step" else 30.0), 16)
		for i in parts.size():
			var h := 23.0 if r[0] == "title" else 21.0
			if r[0] == "title" and y > 8.0 and i == 0: y += 7.0
			lines.append([r[0], parts[i], r[2] if i == 0 else "", y, i == 0])
			y += h
	# bright sky and pale paths lie behind: a soft shade, and every letter edged in dark
	UI.glow(self, Vector2(W * 0.34, y * 0.5 + 2.0), W * 0.72, y * 0.5 + 20.0, Color(0, 0.05, 0.04, 0.62))
	for l in lines:
		var at := Vector2(2.0 if l[0] == "title" else (21.0 if l[0] == "hint" else 17.0), l[3] + 14.0)
		var f: Font = UI.display() if l[0] == "title" else UI.body()
		draw_string_outline(f, at, l[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 17 if l[0] == "title" else 16, 5, Color(0.01, 0.07, 0.05, 0.62))
	for l in lines:
		var p := Vector2(2, l[3] + 14.0)
		var text_w := UI.width(l[1], 16)
		match l[0]:
			"title": UI.text(self, p, l[1], 17, UI.BRASS.lightened(0.45), 0, UI.display())
			"step":
				if l[4]: UI.diamond(self, p + Vector2(5, -5), 4.0, Color(UI.DEEP, 0.7), UI.CREAM, 1.2)
				UI.text(self, p + Vector2(15, 0), l[1], 16, UI.CREAM)
				if l[2] != "": UI.text(self, p + Vector2(23.0 + text_w, 0), l[2], 16, UI.BRASS.lightened(0.4), 0, UI.bold())
			"ready":
				if l[4]: UI.icon(self, "check", p + Vector2(5, -5), 13, UI.GOOD)
				UI.text(self, p + Vector2(15, 0), l[1], 16, UI.GOOD)
			"hint":
				if l[4]: UI.icon(self, "talk", p + Vector2(6, -5), 15, UI.BRASS.lightened(0.35))
				UI.text(self, p + Vector2(19, 0), l[1], 16, UI.CREAM)
