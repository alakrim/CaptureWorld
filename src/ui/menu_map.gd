class_name MenuMap
## The island drawn as a chart: near you or whole, parchment over lands not yet entered, the places
## you know, and a mark of your own that the compass then points to. A key beside it.

const WAY := Color("#ee7a68")        # your own mark, here and on the compass
const NEAR := 900.0                  # metres from top to bottom of the near view
const WHOLE := 2980.0
const LEGEND := [["pin", Color("#ffffff"), "You"], ["coop", Color("#9fc4ff"), "Other Wardens"], ["talk", Color("#b8e890"), "Someone to see"],
	["altar", Color("#ffe08a"), "Your task"], ["campfire", Color("#ffcc6a"), "Hearthwall"], ["altar", Color("#7af0e0"), "Altar"], ["build", Color("#ff9a50"), "Your camp"], ["pin", Color("#e8c060"), "Place found"]]

static var whole := false            # kept while the game runs

static func build(m: GameMenu) -> void:
	m.note("%d of %d countries walked" % [Game.P.biomes.size(), DB.biomes.size()])
	var split := Kit.hbox(m.body, 12)
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var chart := Chart.new()
	chart.main = m.main
	chart.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(chart)
	var side := Kit.sheet(split, 14)
	side.custom_minimum_size.x = 204
	var v := Kit.vbox(side, 5)
	Kit.heading(v, "Key")
	var key := GridContainer.new()
	key.columns = 1
	key.add_theme_constant_override("v_separation", 0)
	v.add_child(key)
	for l in LEGEND:
		var a := Kit.art(key, Vector2(0, 25), func(c: Control):
			UI.diamond(c, Vector2(12, 12), 10.0, Color(UI.DEEP, 0.9), l[1], 1.3)
			UI.icon(c, l[0], Vector2(12, 12), 11, l[1], false)
			UI.text(c, Vector2(30, 17), l[2], 14, UI.PARCH, 0, null, false))
		a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(gap)
	var said := Kit.art(v, Vector2(0, 40), func(c: Control):
		if not Game.P.has("way"):
			UI.text(c, Vector2(c.size.x * 0.5, 16), "Tap the chart to set", 14, UI.PARCH, 1, null, false)
			UI.text(c, Vector2(c.size.x * 0.5, 33), "a mark for the compass", 14, UI.PARCH, 1, null, false)
			return
		var at: Array = Game.P.way
		var far := Vector2(at[0] - Caves.on_map(chart.main.player.global_position).x, at[1] - Caves.on_map(chart.main.player.global_position).z).length()
		UI.text(c, Vector2(c.size.x * 0.5, 16), str(Game.P.get("way_name", "Your mark")), 16, WAY.lightened(0.3), 1, UI.display(), false)
		UI.text(c, Vector2(c.size.x * 0.5, 34), "%d m away" % int(far), 15, UI.CREAM, 1, null, false))
	said.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var clear := Kit.button(v, "Remove mark", func(): chart.mark(Vector2.INF))
	clear.visible = Game.P.has("way")
	chart.changed = func():
		said.queue_redraw()
		clear.visible = Game.P.has("way")
	var view := Kit.button(v, "Near me" if whole else "Whole island", func():
		whole = not whole
		chart.centre_home())
	view.set_meta("first_focus", true)
	view.pressed.connect(func(): view.text = "Near me" if whole else "Whole island")

## Fill over the lands a Warden has not walked (sea and known country stay clear).
static func fog(w: World, known: Dictionary) -> Image:
	var n := 128
	var im := Image.create(n, n, false, Image.FORMAT_RGBA8)
	for j in n:
		var z := (j + 0.5) / n * 3200.0 - 1600.0
		for i in n:
			var x := (i + 0.5) / n * 3200.0 - 1600.0
			if not known.has(w.biome_at(x, z)) and w.height_at(x, z) > -0.5: im.set_pixel(i, j, Color(1, 1, 1, 1))
			else: im.set_pixel(i, j, Color(1, 1, 1, 0))
	im.resize(56, 56, Image.INTERPOLATE_BILINEAR)
	return im

class Chart extends Control:
	var main: Node
	var changed := Callable()
	var places := []                 # [world xz, name, rank]: where a mark snaps to
	var centre := Vector2.ZERO       # world xz in the middle of the chart
	var _sheet: ColorRect
	var _marks: Control
	var _buttons := []
	var _down := Vector2.INF
	var _from := Vector2.ZERO
	var _dragged := false

	func _ready() -> void:
		clip_contents = true
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		var mat := ShaderMaterial.new()
		mat.shader = load("res://src/ui/map_sheet.gdshader")
		var w: World = Game.world
		mat.set_shader_parameter("land", load("res://assets/world/map.png"))
		mat.set_shader_parameter("fog", ImageTexture.create_from_image(MenuMap.fog(w, Game.P.biomes)))
		if w._aux != null:
			var worn: Image = w._aux.duplicate()
			if worn.is_compressed(): worn.decompress()
			worn.resize(800, 800, Image.INTERPOLATE_BILINEAR)
			worn.generate_mipmaps()
			mat.set_shader_parameter("worn", ImageTexture.create_from_image(worn))
		_sheet = ColorRect.new()
		_sheet.material = mat
		_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_sheet)
		_marks = Control.new()
		_marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_marks.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_marks.draw.connect(_paint)
		add_child(_marks)
		_gather()
		for p in places:
			var b := Button.new()
			b.flat = true
			for k in ["normal", "hover", "pressed", "focus", "hover_pressed"]: b.add_theme_stylebox_override(k, StyleBoxEmpty.new())
			b.size = Vector2(40, 40)
			b.tooltip_text = p[1]
			b.pressed.connect(func(): mark(p[0], p[1]))
			add_child(b)
			_buttons.append(b)
		resized.connect(centre_home)
		centre_home()

	func scale_px() -> float: return size.y / NEAR if not MenuMap.whole else minf(size.x, size.y) / WHOLE
	func to(w: Vector2) -> Vector2: return size * 0.5 + (w - centre) * scale_px()
	func from(p: Vector2) -> Vector2: return centre + (p - size * 0.5) / scale_px()
	func _xz(v: Vector3) -> Vector2: return Vector2(v.x, v.z)

	func centre_home() -> void:
		centre = Vector2.ZERO if MenuMap.whole or main == null else _xz(Caves.on_map(main.player.global_position)).limit_length(1200.0)
		_moved()

	# Everything known, the most pressing first: a mark tapped close to one lands on it.
	func _gather() -> void:
		places = []
		for mk in main.markers():
			var c: Color = mk[1]
			if c.is_equal_approx(MenuMap.WAY) or c.is_equal_approx(Color("#ffd070")): continue
			if c.is_equal_approx(Color("#c8f0a0")):
				var ng: String = main.next_giver()
				for n in main.npcs:
					if n.id == ng: places.append([_xz(n.pos), "Someone to see", "talk"])
		var spot: Vector3 = main.task_spot()
		if spot != Vector3.INF: places.append([_xz(spot), "Your task", "task"])
		for id in Game.P.quests:
			var q: Dictionary = DB.quest_by_id[id]
			for i in q.steps.size():
				if q.steps[i].type in ["reach", "echo"] and Game.P.quests[id].prog[i] < 1:
					places.append([_xz(Game.world.site_pos(q.steps[i].target)), "Your task", "task"])
					break
			for st in q.steps:      # a place to walk to
				if st.type != "place" or int(Game.P.quests[id].prog[q.steps.find(st)]) >= int(st.count): continue
				var to_: Vector3 = main.place_of(st)
				if to_ != Vector3.INF: places.append([_xz(Caves.on_map(to_)), "Your task", "task"])
		places.append([_xz(Game.world.site_pos("hearthwall")), "Hearthwall", "home"])
		for m in Finds.marks(): places.append([m[0], m[1], "found"])
		for id in Game.P.get("towns", []):
			var t := Towns.by_id(id)
			if not t.is_empty(): places.append([Vector2(t.x, t.z), t.name, "town"])
		for id in Game.P.get("caves", []):
			var c := Caves.by_id(id)
			if not c.is_empty(): places.append([Vector2(c.door.x, c.door.z), "%s  %d-%d" % [c.name, int(c.levels[0]), int(c.levels[1])], "cave"])
		for q in Game.P.built:
			if q.id in ["tent", "campfire"]: places.append([Vector2(q.x, q.z), "Your tent" if q.id == "tent" else "Your fire", "camp"])
		for id in Game.P.get("found", []):
			var l := Landmarks.by_id(id)
			if not l.is_empty(): places.append([Vector2(l.x, l.z), l.name, "found"])
		for k in Game.world.meta.sites:
			if k != "hearthwall" and (Game.P.biomes.has(k) or k in Game.P.get("altars", [])):
				places.append([_xz(Game.world.site_pos(k)), DB.biomes[k].name + " altar", "altar"])

	func mark(at: Vector2, called := "Your mark") -> void:
		if at == Vector2.INF:
			Game.P.erase("way"); Game.P.erase("way_name")
		else:
			Game.P["way"] = [at.x, at.y]; Game.P["way_name"] = called
			Sfx.play("open", 1.5, -12.0)
		_marks.queue_redraw()
		if changed.is_valid(): changed.call()

	## A tap on open paper sets the mark there, on a known place if one is close, or lifts it again.
	func tap(p: Vector2) -> void:
		if Game.P.has("way") and to(Vector2(Game.P.way[0], Game.P.way[1])).distance_to(p) < 20.0: mark(Vector2.INF); return
		for q in places:
			if to(q[0]).distance_to(p) < 24.0: mark(q[0], q[1]); return
		var w := from(p)
		if w.length() < 1560.0: mark(w)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_down = e.position; _from = centre; _dragged = false
			elif _down != Vector2.INF:
				if not _dragged: tap(e.position)
				_down = Vector2.INF
		elif e is InputEventMouseMotion and _down != Vector2.INF:
			if e.position.distance_to(_down) > 10.0: _dragged = true
			if _dragged and not MenuMap.whole:
				centre = (_from - (e.position - _down) / scale_px()).limit_length(1400.0)
				_moved()

	func _moved() -> void:
		if _sheet == null or size.x < 100.0 or size.y < 100.0: return
		var k := scale_px()
		_sheet.position = to(Vector2(-1600, -1600))
		_sheet.size = Vector2(3200, 3200) * k
		var taken := []
		for i in _buttons.size():
			var p := to(places[i][0])
			var b: Button = _buttons[i]
			b.position = p - b.size * 0.5
			b.visible = Rect2(Vector2.ZERO, size).grow(-14).has_point(p) and taken.all(func(t): return t.distance_to(p) > 22.0)
			if b.visible: taken.append(p)
		queue_redraw()
		_marks.queue_redraw()

	func _draw() -> void:
		var all := Rect2(Vector2.ZERO, size)
		draw_rect(all, Color("#e6d5a8"))

	func _diamond(p: Vector2, icon: String, col: Color, r: float) -> void:
		UI.diamond(_marks, p, r + 2.0, Color(UI.INK, 0.92), col, 1.4)
		UI.icon(_marks, icon, p, r * 1.2, col, false)

	# a word on the chart: ink with a paper edge
	func _word(p: Vector2, t: String, sz: int, col: Color, f: Font) -> void:
		var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
		var o := Vector2(clampf(p.x - w * 0.5, 14.0, maxf(14.0, size.x - w - 14.0)), p.y).round()
		_marks.draw_string_outline(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 6, Color(0.93, 0.87, 0.7, 0.85 * col.a))
		_marks.draw_string(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, col)

	func _paint() -> void:
		if size.x < 100.0 or size.y < 100.0: return
		var ink := Color("#43321c")
		var all := Rect2(Vector2.ZERO, size)
		_marks.draw_texture_rect(UI.VIGNETTE, all, false, Color(0.45, 0.3, 0.1, 0.55))
		var me := to(_xz(Caves.on_map(main.player.global_position)))
		var taken: Array[Vector2] = []
		var said: Array[Rect2] = [Rect2(me - Vector2(14, 14), Vector2(28, 28))]
		var words := []
		if Game.P.has("way"): said.append(Rect2(to(Vector2(Game.P.way[0], Game.P.way[1])) - Vector2(4, 27), Vector2(25, 30)))
		for q in places:
			var p := to(q[0])
			var kind: String = q[2]
			var inside := all.grow(-16).has_point(p)
			# what you are after never leaves the chart: it waits at the edge
			if not inside:
				if not kind in ["task", "talk"]: continue
				p = p.clamp(Vector2(24, 24), size - Vector2(24, 44))
			if taken.any(func(t): return t.distance_to(p) < 15.0): continue
			taken.append(p)
			match kind:
				"task": _diamond(p, "altar", Color("#ffe08a"), 10.0)
				"talk": _diamond(p, "talk", Color("#b8e890"), 9.0)
				"home": _diamond(p, "campfire", Color("#ffcc6a"), 11.0)
				"camp": _diamond(p, "build", Color("#ff9a50"), 8.0)
				"found": _diamond(p, "pin", Color("#e8c060"), 8.0)
				"town": _diamond(p, "campfire", Color("#ffdf9a"), 9.0)
				"cave": _diamond(p, "pin", Color("#c0a8e8"), 8.0)
				"altar": _diamond(p, "altar", Color("#7af0e0"), 8.0)
			said.append(Rect2(p - Vector2(12, 12), Vector2(24, 24)))
			if kind == "task": words.append([p, "%d m" % int(q[0].distance_to(_xz(Caves.on_map(main.player.global_position)))), 14, UI.bold()])
			elif kind == "home" and not MenuMap.whole: words.append([p, "Hearthwall", 15, UI.display()])
			elif kind in ["found", "town", "cave"] and not MenuMap.whole: words.append([p, q[1], 14, UI.display()])
		# the hunting grounds: how strong the beasts on each are, green, amber or red against the Warden's best, and its name close up
		var best := 1
		for b in Game.P.party: best = maxi(best, int(b.level))
		for z in Atlas.all():
			var gp := to(Vector2(z.x, z.z))
			if not all.grow(-24).has_point(gp): continue
			var lv := "%d-%d" % [int(z.levels[0]), int(z.levels[1])]
			var col := Color("#2f6b2c") if int(z.levels[1]) <= best + 4 else (Color("#8a5a10") if int(z.levels[0]) <= best + 6 else Color("#9c2f22"))
			var near: bool = not MenuMap.whole and Game.P.biomes.has(z.land)
			var lsz := 17 if near else 13
			var lw := UI.bold().get_string_size(lv, HORIZONTAL_ALIGNMENT_LEFT, -1, lsz).x
			var nw: float = UI.body().get_string_size(z.name, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x if near else 0.0
			var r := Rect2(gp - Vector2(maxf(lw, nw) * 0.5, 14), Vector2(maxf(lw, nw), 32 if near else 15))
			if said.any(func(o): return o.intersects(r)): continue
			said.append(r)
			_word(gp, lv, lsz, col, UI.bold())
			if near: _word(gp + Vector2(0, 15), z.name, 13, ink, UI.body())
		# land names, spread out like a hand-lettered chart, stepping aside for the marks
		var spaced := FontVariation.new()
		spaced.base_font = UI.display()
		spaced.spacing_glyph = 3
		for b in Game.world.meta.centers:
			var c: Array = Game.world.meta.centers[b]
			var p := to(Vector2(c[0], c[1])) + Vector2(0, -26)
			if not all.grow(-20).has_point(p): continue
			var known: bool = Game.P.biomes.has(b)
			var t: String = str(DB.biomes[b].name).to_upper() if known else "unwalked"
			var f: Font = spaced if known else UI.display()
			var sz := (15 if MenuMap.whole else 22) if known else (13 if MenuMap.whole else 17)
			var box := Vector2(f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x, sz)
			for off in [Vector2.ZERO, Vector2(0, -26), Vector2(0, 40), Vector2(box.x * 0.4, -20), Vector2(-box.x * 0.4, -20), Vector2(box.x * 0.55, 30), Vector2(-box.x * 0.55, 30), Vector2(0, -60), Vector2(0, 74), Vector2(-box.x * 0.75, -40), Vector2(box.x * 0.75, -40)]:
				var r := Rect2(p + off - Vector2(box.x * 0.5, box.y), box)
				if said.any(func(o): return o.intersects(r)): continue
				said.append(r)
				_word(p + off, t, sz, ink if known else Color(ink, 0.6), f)
				break
		# a label sits under its mark, or over or beside it, wherever nothing else is written
		for l in words:
			var f: Font = l[3]
			var box := Vector2(f.get_string_size(l[1], HORIZONTAL_ALIGNMENT_LEFT, -1, l[2]).x, l[2])
			for off in [Vector2(0, 30), Vector2(0, -18), Vector2(box.x * 0.5 + 18, 5), Vector2(-box.x * 0.5 - 18, 5)]:
				var r := Rect2(l[0] + off - Vector2(box.x * 0.5, box.y), box)
				if said.any(func(o): return o.intersects(r)): continue
				said.append(r)
				_word(l[0] + off, l[1], l[2], ink, f)
				break
		for r in Game.world.eco.persons.values():
			if r != main.player: _diamond(to(_xz(r.global_position)), "coop", Color("#9fc4ff"), 8.0)
		var d := Vector2(-sin(main.player.yaw), -cos(main.player.yaw))
		UI.glow(_marks, me, 26, 26, Color(1, 1, 1, 0.8))
		var tri := PackedVector2Array([me + d * 14, me + d.rotated(2.5) * 10, me - d * 3, me + d.rotated(-2.5) * 10])
		_marks.draw_colored_polygon(tri, Color("#d8442c"))
		tri.append(tri[0])
		_marks.draw_polyline(tri, Color.WHITE, 1.6, true)
		if Game.P.has("way"):
			var w := to(Vector2(Game.P.way[0], Game.P.way[1])).clamp(Vector2(20, 34), size - Vector2(30, 20))
			UI.glow(_marks, w, 24, 24, Color(1, 0.9, 0.8, 0.7))
			_marks.draw_line(w, w + Vector2(0, -24), ink, 2.4, true)
			var flag := PackedVector2Array([w + Vector2(1, -25), w + Vector2(19, -19), w + Vector2(1, -12)])
			_marks.draw_colored_polygon(flag, MenuMap.WAY)
			flag.append(flag[0])
			_marks.draw_polyline(flag, ink, 1.2, true)
			_marks.draw_circle(w, 3.0, ink)
		# rose and ruled border
		var rose := Vector2(44, size.y - 46)
		for i in 8:
			var dr := Vector2.from_angle(i * PI / 4)
			_marks.draw_line(rose, rose + dr * (24 if i % 2 == 0 else 14), Color(ink, 0.9), 1.4, true)
		_marks.draw_arc(rose, 10, 0, TAU, 32, ink, 1.2, true)
		UI.diamond(_marks, rose, 5.0, Color("#a8442c"))
		_word(rose + Vector2(0, -28), "N", 15, ink, UI.display())
		_marks.draw_rect(all.grow(-5), Color(ink, 0.8), false, 2.5)
		_marks.draw_rect(all.grow(-11), Color(ink, 0.55), false, 1.0)
