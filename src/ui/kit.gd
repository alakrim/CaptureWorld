class_name Kit
## Building blocks for the journal pages.

## A button that is only its own drawing: medallions, item squares, list rows, cards.
class Tile extends Button:
	var paint: Callable            # func(tile)
	var selected := false
	var tex: Texture2D             # held here so it survives until drawn
	func _init() -> void:
		var none := StyleBoxEmpty.new()
		for s in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]: add_theme_stylebox_override(s, none)
		mouse_filter = MOUSE_FILTER_PASS
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		button_down.connect(_squash.bind(0.94))
		button_up.connect(_squash.bind(1.0))
	func _squash(k: float) -> void:
		pivot_offset = size * 0.5
		if is_inside_tree(): create_tween().tween_property(self, "scale", Vector2(k, k), 0.1)
	func _draw() -> void:
		if paint.is_valid(): paint.call(self)
	func _notification(what: int) -> void:
		if what == NOTIFICATION_SCROLL_BEGIN: _squash(1.0)     # a drag, not a tap

## A drawing that takes no input.
class Art extends Control:
	var paint: Callable
	var tex: Texture2D
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	func _draw() -> void:
		if paint.is_valid(): paint.call(self)

static func tile(p: Node, size: Vector2, paint: Callable, on_press := Callable()) -> Tile:
	var t := Tile.new()
	t.custom_minimum_size = size
	t.paint = paint
	if on_press.is_valid():
		t.pressed.connect(func():
			Sfx.play("click")
			on_press.call())
	p.add_child(t)
	return t

static func art(p: Node, size: Vector2, paint: Callable) -> Art:
	var a := Art.new()
	a.custom_minimum_size = size
	a.paint = paint
	p.add_child(a)
	return a

static func label(p: Node, t: String, sz := 17, c := UI.PARCH, f: Font = null, wrap := false) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", sz)
	l.add_theme_color_override("font_color", c)
	if f: l.add_theme_font_override("font", f)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.custom_minimum_size.x = 40
	p.add_child(l)
	return l

static func button(p: Node, t: String, f: Callable, primary := false, on := true, icon := "") -> Button:
	var b := Button.new()
	b.text = t
	b.disabled = not on
	b.custom_minimum_size = Vector2(0, 46)
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.add_theme_font_override("font", UI.display())
	b.add_theme_font_size_override("font_size", 18)
	if icon != "":
		b.icon = UI.icon_texture(icon)
		b.expand_icon = true
		b.add_theme_constant_override("icon_max_width", 24)
		b.add_theme_constant_override("h_separation", 8)
	if primary and on:
		b.add_theme_stylebox_override("normal", UI.box(Color("#d9b266"), Color(UI.CREAM, 0.9)))
		b.add_theme_stylebox_override("hover", UI.box(Color("#e8c57c"), UI.CREAM))
		for k in ["font_color", "font_hover_color", "icon_normal_color", "icon_hover_color"]: b.add_theme_color_override(k, UI.DEEP)
	b.button_down.connect(func():
		b.pivot_offset = b.size * 0.5
		b.create_tween().tween_property(b, "scale", Vector2(0.95, 0.95), 0.08))
	b.button_up.connect(func(): b.create_tween().tween_property(b, "scale", Vector2.ONE, 0.14))
	b.mouse_exited.connect(func(): b.scale = Vector2.ONE)
	b.pressed.connect(func():
		Sfx.play("click")
		f.call())
	p.add_child(b)
	return b

static func hbox(p: Node, gap := 10) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", gap)
	h.mouse_filter = Control.MOUSE_FILTER_PASS
	p.add_child(h)
	return h

static func vbox(p: Node, gap := 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", gap)
	v.mouse_filter = Control.MOUSE_FILTER_PASS
	p.add_child(v)
	return v

static func flow(p: Node, gap := 8) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", gap)
	f.add_theme_constant_override("v_separation", gap)
	f.mouse_filter = Control.MOUSE_FILTER_PASS
	p.add_child(f)
	return f

## A page of the journal: a softly lit sheet of ink-green.
static func sheet(p: Node, pad := 14) -> PanelContainer:
	var c := PanelContainer.new()
	var s := UI.box(Color(0.07, 0.14, 0.12, 0.86), Color(UI.BRASS, 0.34), 16, pad)
	s.content_margin_left = pad
	s.content_margin_right = pad
	c.add_theme_stylebox_override("panel", s)
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	p.add_child(c)
	return c

## A scrolling column that fills what is left of `p`.
## A phone's keyboard covers the lower half of the screen: while a line is typed in, its page slides up so
## that the line sits at the very top. A tap anywhere else puts the page back.
static func typed(f: LineEdit, page: Control, lift := Game.touch()) -> void:
	if not lift: return
	var up := [0.0, null]      # how far the page has gone, and what listens for the tap elsewhere
	var down := func():
		if is_instance_valid(page): page.position.y += up[0]
		up[0] = 0.0
		if is_instance_valid(up[1]): up[1].queue_free()
		up[1] = null
	f.editing_toggled.connect(func(on: bool):
		if not on: down.call(); return
		if up[0] != 0.0 or not is_instance_valid(page): return
		up[0] = maxf(f.global_position.y - 10.0, 0.0)
		page.position.y -= up[0]
		up[1] = Elsewhere.new()
		up[1].field = f
		f.add_child(up[1]))
	f.tree_exiting.connect(down)

class Elsewhere extends Node:
	var field: LineEdit
	func _input(e: InputEvent) -> void:
		if e is InputEventScreenTouch and not e.pressed and not field.get_global_rect().has_point(e.position): field.release_focus.call_deferred()

static func scroll(p: Node) -> VBoxContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.scroll_deadzone = 8
	p.add_child(s)
	var v := vbox(s, 10)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return v

## A sideways strip for medallions and filters.
static func strip(p: Node, h: float, gap := 8) -> HBoxContainer:
	var s := ScrollContainer.new()
	s.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	s.custom_minimum_size.y = h
	s.scroll_deadzone = 8
	p.add_child(s)
	return hbox(s, gap)

const THUMB := 64.0     # tall enough for a thumb on a small phone
static func thumb(b: Button) -> Button:
	b.custom_minimum_size.y = THUMB
	return b

## Small brass heading with a hairline running on.
static func heading(p: Node, t: String) -> void:
	var a := art(p, Vector2(0, 22), func(c: Control):
		var w := UI.text(c, Vector2(2, 16), t.to_upper(), 16, UI.BRASS.lightened(0.2), 0, UI.bold(), false)
		UI.diamond(c, Vector2(w + 14, 11), 3.0, UI.BRASS)
		c.draw_polyline_colors(PackedVector2Array([Vector2(w + 20, 11), Vector2(c.size.x, 11)]), PackedColorArray([Color(UI.BRASS, 0.6), Color(UI.BRASS, 0.0)]), 1.0))
	a.size_flags_horizontal = Control.SIZE_EXPAND_FILL

## A named chip with an icon, for elements, habits and requirements.
## A mark for each kind of signature trait.
const TRAIT_ICON := {"haunt": "pin", "shelter": "build:tent", "thorns": "kind:area", "patience": "el:stone", "last_stand": "heart", "fury": "st:burn", "ambush": "crouch", "cruel": "kind:melee",
	"lingering": "st:poison", "clean": "check", "mend": "kind:heal", "quick": "sprint", "arc": "el:volt", "toll": "st:daze", "drain": "st:bleed", "dive": "down", "mirage": "st:blind",
	"kinship": "coop", "forager": "gather", "fleet": "ride", "hush": "crouch", "charm": "bondstone", "keen": "lock", "diligent": "hammer", "husk": "el:frost", "reflect": "back"}

## A beast's signature trait: its mark, its name and one line about it.
static func trait_card(p: Node, ab: Dictionary) -> Art:
	var a := art(p, Vector2(0, 62), func(c: Control):
		var lines := UI.wrap(ab.text, c.size.x - 62.0, 16)
		var h := maxf(58.0, 30.0 + lines.size() * 19.0 + 8.0)
		if c.custom_minimum_size.y < h: c.custom_minimum_size.y = h
		UI.plate(c, Rect2(0, 0, c.size.x, h - 2.0), Color(UI.DEEP, 0.6), Color(UI.BRASS, 0.5), 10.0)
		UI.diamond(c, Vector2(28, h * 0.5 - 1.0), 20.0, Color("#2b4b40"), UI.BRASS, 1.4)
		UI.icon(c, TRAIT_ICON.get(ab.id, "star5"), Vector2(28, h * 0.5 - 1.0), 22, UI.CREAM, false)
		UI.text(c, Vector2(54, 24), ab.name, 19, UI.BRASS.lightened(0.45), 0, UI.display(), false)
		for i in lines.size(): UI.text(c, Vector2(54, 45 + i * 19.0), lines[i], 16, UI.PARCH, 0, null, false))
	a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return a

## A like or a dislike; `lit` when it holds here and now: filled, ringed and marked, not by colour alone.
static func taste_chip(p: Node, t: String, icon: String, col: Color, lit: bool) -> Art:
	var w := UI.width(t, 16, UI.bold()) + (38.0 if icon != "" else 18.0) + (16.0 if lit else 0.0)
	var a := art(p, Vector2(w, 30), func(c: Control):
		if lit: UI.glow(c, c.size * 0.5, c.size.x * 0.6, 24, Color(col, 0.4))
		UI.plate(c, Rect2(Vector2.ZERO, c.size), Color(col.darkened(0.55), 0.98) if lit else Color(UI.DEEP, 0.7), col.lightened(0.4) if lit else Color(col, 0.4), 8.0)
		var shade: float = 1.0 if lit else 0.75
		if icon.begins_with("item:"): UI.icon(c, icon, Vector2(16, 15), 24, Color(1, 1, 1, shade), false)
		elif icon != "": UI.icon(c, icon, Vector2(16, 15), 17, Color(col.lightened(0.45), shade), false)
		UI.text(c, Vector2(29 if icon != "" else 9, 21), t, 16, UI.CREAM if lit else Color(col.lightened(0.5), 0.85), 0, UI.bold(), false)
		if lit: UI.diamond(c, Vector2(c.size.x - 10, 15), 4.5, UI.CREAM))
	a.set_meta("lit", lit)
	return a

static func chip(p: Node, t: String, icon: String, col: Color, sz := 16) -> Art:
	var w := UI.width(t, sz, UI.bold()) + (38.0 if icon != "" else 18.0)
	return art(p, Vector2(w, 30), func(c: Control):
		UI.plate(c, Rect2(Vector2.ZERO, c.size), Color(UI.DEEP, 0.75), Color(col, 0.75), 8.0)
		if icon.begins_with("item:"): UI.icon(c, icon, Vector2(16, 15), 24, Color.WHITE, false)
		elif icon != "": UI.icon(c, icon, Vector2(16, 15), 17, col.lightened(0.35), false)
		UI.text(c, Vector2(29 if icon != "" else 9, 21), t, sz, col.lightened(0.55), 0, UI.bold(), false))

static func element_chip(p: Node, e: String) -> void:
	chip(p, DB.elements.names[e], "el:" + e, DB.el_color(e))

## A square for an item, with its count.
static func item_tile(p: Node, id: String, count: String, on: bool, on_press: Callable, dim := false, side := 72.0) -> Tile:
	var t := tile(p, Vector2(side, side), func(c: Tile):
		var r := Rect2(Vector2.ONE, c.size - Vector2(2, 2))
		UI.plate(c, r, Color("#35574a") if c.selected else Color(UI.DEEP, 0.72), UI.BRASS.lightened(0.2) if c.selected else Color(UI.BRASS, 0.3), 10.0)
		UI.glow(c, c.size * 0.5, side * 0.44, side * 0.44, Color(0.8, 0.95, 0.85, 0.13))
		var name := "item:" + id if UI.has_icon("item:" + id) else "build:" + id
		UI.icon(c, name, c.size * 0.5 + Vector2(0, -3 if count != "" else 0), side * 0.7, Color(1, 1, 1, 0.58 if dim else 1.0), false)
		if count != "": UI.text(c, Vector2(c.size.x - 7, c.size.y - 7), count, 17, UI.CREAM, 2, UI.bold()), on_press)
	t.selected = on
	return t

## A round head portrait; unknown beasts are only shadows.
static func medal(c: CanvasItem, at: Vector2, r: float, tex: Texture2D, tint: Color, ring: Color, known := true, width := 2.0) -> void:
	c.draw_circle(at, r, tint.darkened(0.55) if known else Color("#0f1d19"))
	if known: UI.glow(c, at + Vector2(0, r * 0.15), r, r, Color(tint.lightened(0.35), 0.55))
	if tex:
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for i in 36:
			var d := Vector2.from_angle(i * TAU / 36.0)
			pts.append(at + d * r)
			uvs.append(Vector2(0.5, 0.5) + d * 0.49)
		c.draw_colored_polygon(pts, Color.WHITE if known else Color(0, 0.02, 0.02, 0.92), uvs, tex)
	c.draw_arc(at, r, 0, TAU, 48, ring, width, true)

## A row of five hearts showing the bond.
static func hearts(p: Node, bond: float) -> Art:
	return art(p, Vector2(120, 24), func(c: Control):
		for i in 5:
			var at := Vector2(11 + i * 23, 12)
			var k := clampf(bond / 20.0 - i, 0.0, 1.0)
			UI.icon(c, "heart", at, 20, Color(UI.DEEP, 0.9), false)
			if k > 0.05: UI.icon(c, "heart", at, 20 * (0.45 + 0.55 * k), UI.BOND, false))

## A labelled bar, `v` of `top`.
static func stat(p: Node, name: String, value: String, v: float, col: Color) -> void:
	var a := art(p, Vector2(160, 22), func(c: Control):
		UI.text(c, Vector2(0, 16), name, 16, UI.FADED, 0, null, false)
		UI.bar(c, Rect2(84, 7, c.size.x - 84 - 54, 8), v, col)
		UI.text(c, Vector2(c.size.x, 16), value, 16, UI.CREAM, 2, UI.bold(), false))
	a.size_flags_horizontal = Control.SIZE_EXPAND_FILL

## Keeps a full-screen page clear of notches, while what lies behind it still reaches the real edges.
static func inset(page: Control, behind: Control = null) -> void:
	var e := Game.safe_edges()
	page.offset_left = e.x
	page.offset_top = e.y
	page.offset_right = -e.z
	page.offset_bottom = -e.w
	if behind:
		behind.offset_left = -e.x
		behind.offset_top = -e.y
		behind.offset_right = e.z
		behind.offset_bottom = e.w
