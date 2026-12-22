class_name HudQuest extends Pane
## A small card with the tasks in hand, fading to the right so it never walls off the view.

const W := 256.0
var rows := []               # [kind, text, count]  kind: title, step, done, hint

func refresh(main: Node) -> void:
	var P: Dictionary = Game.P
	var out := []
	if P.quests.is_empty():
		var who: String = main.next_giver()
		if who != "": out.append(["hint", "Speak with %s" % main.NPC_NAMES[who], ""])
	for id in P.quests.keys().slice(0, 2):
		var q: Dictionary = DB.quest_by_id[id]
		out.append(["title", q.name, "main" if q.main else ""])
		if Game.quest_complete(id):
			out.append(["ready", "Return to %s" % main.NPC_NAMES[q.giver], ""])
			continue
		for i in q.steps.size():
			var s: Dictionary = q.steps[i]
			var v: float = P.quests[id].prog[i]
			if v < s.count: out.append(["step", s.text, "%d/%d" % [v, s.count] if s.count > 1 else ""])
	if out != rows:
		var grew := rows.is_empty() or out.size() != rows.size()
		rows = out
		queue_redraw()
		if grew and is_inside_tree():
			modulate.a = 0.0
			create_tween().tween_property(self, "modulate:a", 1.0, 0.2)

func _draw() -> void:
	if rows.is_empty(): return
	var y := 4.0
	var lines := []
	for r in rows:
		var parts := UI.wrap(r[1], W - (64.0 if r[2] != "" and r[0] == "step" else 30.0), 15)
		for i in parts.size():
			var h := 21.0 if r[0] == "title" else 18.0
			if r[0] == "title" and y > 8.0 and i == 0: y += 7.0
			lines.append([r[0], parts[i], r[2] if i == 0 else "", y, i == 0])
			y += h
	y += 6.0
	var a := Color(UI.INK, 0.86)
	var z := Color(UI.INK, 0.3)
	UI.glow(self, Vector2(W * 0.42, y * 0.5), W * 0.74, y * 0.5 + 22.0, Color(0, 0.05, 0.04, 0.45))
	draw_polygon(PackedVector2Array([Vector2(0, 0), Vector2(W * 0.72, 0), Vector2(W * 0.72, y), Vector2(0, y)]), PackedColorArray([a, Color(UI.INK, 0.74), Color(UI.INK, 0.74), a]))
	draw_polygon(PackedVector2Array([Vector2(W * 0.72, 0), Vector2(W, 0), Vector2(W, y), Vector2(W * 0.72, y)]), PackedColorArray([Color(UI.INK, 0.74), z * Color(1, 1, 1, 0), z * Color(1, 1, 1, 0), Color(UI.INK, 0.74)]))
	draw_line(Vector2(0, 0), Vector2(0, y), Color(UI.BRASS, 0.9), 2.0)
	UI.diamond(self, Vector2(0, 0), 4.0, UI.BRASS)
	for l in lines:
		var p := Vector2(12, l[3] + 14.0)
		match l[0]:
			"title": UI.text(self, p, l[1], 16, UI.BRASS.lightened(0.3), 0, UI.display())
			"step":
				if l[4]: UI.diamond(self, p + Vector2(4, -5), 3.6, Color(0, 0, 0, 0), UI.PARCH, 1.2)
				UI.text(self, p + Vector2(14, 0), l[1], 15, UI.PARCH)
				if l[2] != "": UI.text(self, Vector2(W - 14.0, p.y), l[2], 14, UI.FADED, 2, UI.bold())
			"ready":
				if l[4]: UI.icon(self, "check", p + Vector2(4, -5), 13, UI.GOOD)
				UI.text(self, p + Vector2(14, 0), l[1], 15, UI.GOOD)
			"hint":
				if l[4]: UI.icon(self, "talk", p + Vector2(4, -5), 15, UI.BRASS.lightened(0.3))
				UI.text(self, p + Vector2(18, 0), l[1], 15, UI.CREAM)
