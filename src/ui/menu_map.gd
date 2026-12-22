class_name MenuMap
## The island drawn as an old chart, with a key beside it.

const LEGEND := [["pin", Color("#ffffff"), "You"], ["coop", Color("#9fc4ff"), "Other Wardens"], ["talk", Color("#b8e890"), "Someone to see"],
	["campfire", Color("#ffcc6a"), "Hearthwall"], ["altar", Color("#7af0e0"), "Altar"], ["build", Color("#ff9a50"), "Your camp"], ["pin", Color("#e8c060"), "Place found"]]

static func build(m: GameMenu) -> void:
	m.note("%d of %d countries walked" % [Game.P.biomes.size(), DB.biomes.size()])
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var chart := Chart.new()
	chart.main = m.main
	chart.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(chart)
	var side := Kit.sheet(split, 16)
	side.custom_minimum_size.x = 190
	var v := Kit.vbox(side, 6)
	Kit.heading(v, "Key")
	for l in LEGEND:
		var a := Kit.art(v, Vector2(0, 34), func(c: Control):
			UI.diamond(c, Vector2(15, 17), 13.0, Color(UI.DEEP, 0.9), l[1], 1.4)
			UI.icon(c, l[0], Vector2(15, 17), 14, l[1], false)
			UI.text(c, Vector2(38, 23), l[2], 16, UI.PARCH, 0, null, false))
		a.size_flags_horizontal = Control.SIZE_EXPAND_FILL

class Chart extends Control:
	var main: Node
	var tex: Texture2D = load("res://assets/world/map.png")   # held here: a texture dropped after _draw renders white
	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		clip_contents = true

	func _draw() -> void:
		var paper := Color("#e6d5a8")
		var ink := Color("#4a3a24")
		# parchment with a double ruled border
		var all := Rect2(Vector2.ZERO, size)
		draw_rect(all, paper)
		draw_texture_rect(UI.VIGNETTE, all, false, Color(0.45, 0.3, 0.1, 0.75))
		draw_rect(all.grow(-5), Color(ink, 0.8), false, 2.5)
		draw_rect(all.grow(-11), Color(ink, 0.6), false, 1.0)
		var s := minf(size.x - 30.0, size.y - 30.0)
		var o := ((size - Vector2(s, s)) * 0.5).round()
		var area := Rect2(o, Vector2(s, s))
		# the island sits on the paper, its shallows fading out into it
		var mid := o + Vector2(s, s) * 0.5
		var tint := Color(0.96, 0.9, 0.74)
		var seg := 64
		var rings := [[0.0, 1.0], [0.452, 1.0], [0.5, 0.0]]
		for k in 2:
			for i in seg:
				var d0 := Vector2.from_angle(i * TAU / seg)
				var d1 := Vector2.from_angle((i + 1) * TAU / seg)
				var q := PackedVector2Array([mid + d0 * s * rings[k + 1][0], mid + d1 * s * rings[k + 1][0]])
				var u := PackedVector2Array([Vector2(0.5, 0.5) + d0 * rings[k + 1][0], Vector2(0.5, 0.5) + d1 * rings[k + 1][0]])
				var cols := PackedColorArray([Color(tint, rings[k + 1][1]), Color(tint, rings[k + 1][1])])
				if k == 0:
					q.append(mid)
					u.append(Vector2(0.5, 0.5))
					cols.append(tint)
				else:
					q.append_array([mid + d1 * s * rings[k][0], mid + d0 * s * rings[k][0]])
					u.append_array([Vector2(0.5, 0.5) + d1 * rings[k][0], Vector2(0.5, 0.5) + d0 * rings[k][0]])
					cols.append_array([tint, tint])
				draw_polygon(q, cols, u, tex)
		draw_arc(mid, s * 0.5, 0, TAU, 96, Color(ink, 0.45), 1.0, true)
		# old chart lines running out from the rose
		var rose := Vector2(maxf(46.0, o.x * 0.5), size.y - 54.0)
		for i in 12:
			var d := Vector2.from_angle(i * TAU / 12.0)
			draw_line(rose + d * 36, rose + d * 1400, Color(ink, 0.1), 1.0)
		var to := func(p: Vector3) -> Vector2: return o + Vector2(p.x + 1600, p.z + 1600) / 3200.0 * s
		# compass rose and rhumb lines in the margin
		for i in 8:
			var d := Vector2.from_angle(i * PI / 4)
			draw_line(rose, rose + d * (30 if i % 2 == 0 else 18), Color(ink, 0.9), 1.4, true)
		draw_arc(rose, 13, 0, TAU, 32, ink, 1.2, true)
		UI.diamond(self, rose, 6.0, Color("#a8442c"))
		draw_string(UI.display(), rose + Vector2(-6, -34), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, ink)
		for b in Game.world.meta.centers:
			var c: Array = Game.world.meta.centers[b]
			var p: Vector2 = to.call(Vector3(c[0], 0, c[1])) + Vector2(0, -20)
			var known: bool = Game.P.biomes.has(b)
			var t: String = DB.biomes[b].name if known else "Unwalked"
			var f := UI.display()
			var sz := 16 if known else 14
			var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
			# a name gives way to the marks that crowd the village
			var home: Vector2 = to.call(Game.world.site_pos("hearthwall"))
			if absf(p.x - home.x) < w * 0.5 + 18.0 and p.y > home.y - 46.0 and p.y < home.y + 16.0: p.y = home.y - 48.0
			UI.ribbon(self, p, w + 6, 20, Color(paper, 0.9 if known else 0.6), Color(ink, 0.7))
			draw_string(f, p + Vector2(-w * 0.5, 5), t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, Color(ink, 1.0 if known else 0.65))
		var mark := func(p: Vector2, icon: String, col: Color, r := 9.0):
			UI.diamond(self, p, r + 2.0, Color(UI.INK, 0.92), col, 1.4)
			UI.icon(self, icon, p, r * 1.2, col, false)
		for k in Game.world.meta.sites:
			var p2: Vector2 = to.call(Game.world.site_pos(k))
			if k == "hearthwall": mark.call(p2, "campfire", Color("#ffcc6a"), 11.0)
			else: mark.call(p2 + Vector2(0, 16), "altar", Color("#7af0e0"), 8.0)
		for id in Game.P.get("found", []):
			var l := Landmarks.by_id(id); if not l.is_empty(): mark.call(to.call(Vector3(l.x, 0, l.z)), "pin", Color("#e8c060"), 6.0)
		for q in Game.P.built:
			if q.id in ["tent", "campfire"]: mark.call(to.call(Vector3(q.x, 0, q.z)), "build", Color("#ff9a50"), 7.0)
		for mk in main.markers():
			if (mk[1] as Color).is_equal_approx(Color("#c8f0a0")): mark.call(to.call(mk[0]) + Vector2(0, -18), "talk", Color("#b8e890"), 8.0)
		for r in Game.world.eco.persons.values():
			if r != main.player: mark.call(to.call(r.global_position), "coop", Color("#9fc4ff"), 8.0)
		var me: Vector2 = to.call(main.player.global_position)
		var d := Vector2(-sin(main.player.yaw), -cos(main.player.yaw))
		UI.glow(self, me, 26, 26, Color(1, 1, 1, 0.8))
		var tri := PackedVector2Array([me + d * 14, me + d.rotated(2.5) * 10, me - d * 3, me + d.rotated(-2.5) * 10])
		draw_colored_polygon(tri, Color("#d8442c"))
		tri.append(tri[0])
		draw_polyline(tri, Color.WHITE, 1.6, true)
