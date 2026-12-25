class_name UI
## The interface's one visual language, a field naturalist's kit: deep ink-green glass, warm parchment,
## brass lines and small diamonds. Colours, type, shapes and the theme all live here.

const INK := Color("#10201c")
const DEEP := Color("#0a1512")
const MOSS := Color("#2c4a3b")
const BRASS := Color("#d4ac62")
const BRASS_DIM := Color("#8f7747")
const CREAM := Color("#fff4da")
const PARCH := Color("#ece2c6")
const FADED := Color("#b9c3ae")
const HP := Color("#e86a52")
const STAMINA := Color("#edc85c")
const FOOD := Color("#9ecb6e")
const BOND := Color("#ee93b4")
const AIR := Color("#6fd0dc")
const GOOD := Color("#a9e6a0")
const BAD := Color("#ffb09a")

const ICONS := "res://assets/ui/icons.png"
const SHAPES := Vector2(0, 1664)      # where the shapes lie in the atlas, under the icons
const GLOW := preload("res://assets/ui/glow.png")
const VIGNETTE := preload("res://assets/ui/vignette.png")

static var _display: Font
static var _body: Font
static var _bold: Font
static var _theme: Theme
static var _heads := {}

## Head-and-shoulders portrait (baked by src/tools/heads.gd), or the full figure when there is none.
static func head(id: String) -> Texture2D:
	if not _heads.has(id):
		var p := "res://assets/icons/heads/%s.webp" % id
		_heads[id] = load(p) if ResourceLoader.exists(p) else DB.icon(id)
	return _heads[id]

static func _face(path: String) -> Font:
	var f: FontFile = load(path)
	if f.fallbacks.is_empty():
		f.fallbacks = [ThemeDB.fallback_font]
	return f

## Titles and names.
static func display() -> Font:
	if _display == null: _display = _face("res://assets/fonts/marcellus.woff")
	return _display

static func body() -> Font:
	if _body == null: _body = _face("res://assets/fonts/alegreya_sans.woff")
	return _body

static func bold() -> Font:
	if _bold == null: _bold = _face("res://assets/fonts/alegreya_sans_bold.woff")
	return _bold

# ---- text ----
static func width(t: String, sz: int, f: Font = null) -> float:
	return (f if f else body()).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x

## Text with a soft dark halo, readable over a bright sky. `al` is 0 left, 1 centre, 2 right of `p`.
static func text(ci: CanvasItem, p: Vector2, t: String, sz: int, c := CREAM, al := 0, f: Font = null, halo := true) -> float:
	if f == null: f = body()
	var w := width(t, sz, f)
	var o := (p - Vector2(w * (0.5 if al == 1 else (1.0 if al == 2 else 0.0)), 0)).round()
	if halo:
		ci.draw_string_outline(f, o + Vector2(0, 1), t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 7, Color(DEEP, 0.22 * c.a))
		ci.draw_string_outline(f, o + Vector2(0, 1), t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 3, Color(DEEP, 0.55 * c.a))
	ci.draw_string(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)
	return w

## Splits text into lines no wider than `w`.
static func wrap(t: String, w: float, sz: int, f: Font = null) -> PackedStringArray:
	var out := PackedStringArray()
	var line := ""
	for word in t.split(" ", false):
		var next := word if line == "" else line + " " + word
		if line != "" and width(next, sz, f) > w:
			out.append(line)
			line = word
		else:
			line = next
	if line != "": out.append(line)
	return out

# ---- pictures ----
static func has_icon(name: String) -> bool: return IconIndex.AT.has(name)

## One picture from the atlas, `s` units across, centred on `p`.
static func icon(ci: CanvasItem, name: String, p: Vector2, s: float, c := CREAM, shadow := true) -> void:
	var i: int = IconIndex.AT.get(name, IconIndex.AT["diamond"])
	var src := Rect2((i % IconIndex.COLS) * IconIndex.CELL, (i / IconIndex.COLS) * IconIndex.CELL, IconIndex.CELL, IconIndex.CELL)
	var r := Rect2(p - Vector2(s, s) * 0.5, Vector2(s, s))
	if shadow:
		ci.draw_texture_rect_region(atlas(), Rect2(r.position + Vector2(0, maxf(1.0, s * 0.06)), r.size), src, Color(0, 0.03, 0.02, 0.45 * c.a))
	ci.draw_texture_rect_region(atlas(), r, src, c)

## The camera has no picture in the atlas; it is a box, a hump and a round glass.
static func camera(ci: CanvasItem, p: Vector2, s: float, c: Color) -> void:
	var w := s * 0.5
	ci.draw_rect(Rect2(p + Vector2(-w, -w * 0.55), Vector2(w * 2.0, w * 1.35)), c, false, maxf(1.6, s * 0.09))
	ci.draw_rect(Rect2(p + Vector2(-w * 0.45, -w * 0.9), Vector2(w * 0.9, w * 0.35)), c)
	ci.draw_arc(p + Vector2(0, w * 0.12), w * 0.4, 0, TAU, 24, c, maxf(1.6, s * 0.09), true)

## A picture as a texture of its own, for buttons and rich layouts.
static func icon_texture(name: String) -> AtlasTexture:
	var i: int = IconIndex.AT.get(name, IconIndex.AT["diamond"])
	var a := AtlasTexture.new()
	a.atlas = atlas()
	a.region = Rect2((i % IconIndex.COLS) * IconIndex.CELL, (i / IconIndex.COLS) * IconIndex.CELL, IconIndex.CELL, IconIndex.CELL)
	return a

## A small standalone copy of a picture, for controls that draw a texture at its own size.
static func icon_texture_sized(name: String, s: int) -> ImageTexture:
	var i: int = IconIndex.AT.get(name, IconIndex.AT["diamond"])
	var im := atlas().get_image().get_region(Rect2i((i % IconIndex.COLS) * IconIndex.CELL, (i / IconIndex.COLS) * IconIndex.CELL, IconIndex.CELL, IconIndex.CELL))
	if im.is_compressed(): im.decompress()
	im.clear_mipmaps()
	im.resize(s, s, Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(im)

static func item_icon(ci: CanvasItem, id: String, p: Vector2, s: float, a := 1.0) -> void:
	var n := "item:" + id
	if not has_icon(n): n = "build:" + id
	icon(ci, n, p, s, Color(1, 1, 1, a), false)

# ---- shapes ----
static func glow(ci: CanvasItem, p: Vector2, rx: float, ry: float, c: Color) -> void:
	if not _shapes(): ci.draw_texture_rect(GLOW, Rect2(p - Vector2(rx, ry), Vector2(rx, ry) * 2.0), false, c)
	else: _cut(ci, Rect2(p - Vector2(rx, ry), Vector2(rx, ry) * 2.0), Rect2(1, 1, 126, 126), c)

## Filled circles and fine rings as pictures from one sheet with the glow: the renderer draws a run of
## them in one call, where each draw_circle or draw_arc is a call of its own.
static func disc(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void:
	if not _shapes(): ci.draw_circle(p, r, c)
	else: _cut(ci, Rect2(p - Vector2(r, r) * 64.0 / 61.0, Vector2(r, r) * 128.0 / 61.0), Rect2(128, 0, 128, 128), c)
## `bold` picks the heavier of the two weights.
static func ring(ci: CanvasItem, p: Vector2, r: float, c: Color, bold := false) -> void:
	if not _shapes(): ci.draw_arc(p, r, 0, TAU, 48, c, 2.4 if bold else 1.0, true)
	else: _cut(ci, Rect2(p - Vector2(r, r) * 64.0 / 60.0, Vector2(r, r) * 128.0 / 60.0), Rect2(384 if bold else 256, 0, 128, 128), c)

## A diamond and a filled rectangle from the same sheet, so they join the run of discs and rings.
static func gem(ci: CanvasItem, c: Vector2, r: float, fill: Color, edge := Color(0, 0, 0, 0)) -> void:
	if not _shapes(): diamond(ci, c, r, fill, edge); return
	var at := Rect2(c - Vector2(r, r) * 64.0 / 60.0, Vector2(r, r) * 128.0 / 60.0)
	if fill.a > 0.0: _cut(ci, at, Rect2(0, 128, 128, 128), fill)
	if edge.a > 0.0: _cut(ci, at, Rect2(128, 128, 128, 128), edge)
static func block(ci: CanvasItem, r: Rect2, c: Color) -> void:
	if not _shapes(): ci.draw_rect(r, c)
	else: _cut(ci, r, Rect2(288, 160, 64, 64), c)
## A hairline from `from`, `len` long (leftward if negative), that fades away at its far end.
static func fade_line(ci: CanvasItem, from: Vector2, len: float, c: Color, w := 1.3) -> void:
	if not _shapes(): ci.draw_line(from, from + Vector2(len, 0), c, w)
	else: _cut(ci, Rect2(from + Vector2(0, -w * 0.5), Vector2(len, w)), Rect2(385, 160, 126, 64), c)
static func hair_ring(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void:
	if not _shapes(): ci.draw_arc(p, r, 0, TAU, 48, c, 1.3, true)
	else: _cut(ci, Rect2(p - Vector2(r, r) * 64.0 / 60.0, Vector2(r, r) * 128.0 / 60.0), Rect2(512, 128, 128, 128), c)
## Several labels at once, [p, text, size, colour, font] each, centred: all the halos first, then all
## the letters, so that labels of one face and size are drawn together.
static func labels(ci: CanvasItem, items: Array) -> void:
	for pass_ in 2:
		for t in items:
			var f: Font = t[4]
			var c: Color = t[3]
			var o: Vector2 = (t[0] - Vector2(width(t[1], t[2], f) * 0.5, 0)).round()
			if pass_ == 0: ci.draw_string_outline(f, o + Vector2(0, 1), t[1], HORIZONTAL_ALIGNMENT_LEFT, -1, t[2], 4, Color(DEEP, 0.55 * c.a))
			else: ci.draw_string(f, o, t[1], HORIZONTAL_ALIGNMENT_LEFT, -1, t[2], c)

static var _all: Texture2D
static var _has := false
## One picture for icons and shapes alike: the renderer then draws a run of them in one call, whichever they are.
static func atlas() -> Texture2D:
	if _all != null: return _all
	var icons: Texture2D = load(ICONS)
	_all = icons
	var icons_im: Image = icons.get_image()
	var glow_im: Image = GLOW.get_image()
	if icons_im == null or icons_im.is_empty() or glow_im == null or glow_im.is_empty(): return _all
	if glow_im.is_compressed(): glow_im.decompress()
	glow_im.convert(Image.FORMAT_RGBA8); glow_im.resize(128, 128, Image.INTERPOLATE_BILINEAR)
	var im := Image.create(640, 256, false, Image.FORMAT_RGBA8); im.fill(Color(1, 1, 1, 0))
	im.blit_rect(glow_im, Rect2i(0, 0, 128, 128), Vector2i.ZERO)
	for y in 128:
		for x in 128:
			var d := Vector2(x + 0.5 - 64.0, y + 0.5 - 64.0).length()
			im.set_pixel(128 + x, y, Color(1, 1, 1, clampf((61.0 - d) / 1.6 + 0.5, 0.0, 1.0)))
			im.set_pixel(256 + x, y, Color(1, 1, 1, clampf((1.9 - absf(d - 60.0)) / 1.4 + 0.3, 0.0, 1.0)))
			im.set_pixel(384 + x, y, Color(1, 1, 1, clampf((3.6 - absf(d - 60.0)) / 1.4 + 0.3, 0.0, 1.0)))
	# the lower row: a diamond, its edge, plain white, a line that fades out, a hairline ring
	for y in 128:
		for x in 128:
			var q := Vector2(x + 0.5 - 64.0, y + 0.5 - 64.0)
			var m := (absf(q.x) + absf(q.y) - 60.0) * 0.707
			im.set_pixel(x, 128 + y, Color(1, 1, 1, clampf(0.5 - m, 0.0, 1.0)))
			im.set_pixel(128 + x, 128 + y, Color(1, 1, 1, clampf((3.4 - absf(m)) / 1.4 + 0.3, 0.0, 1.0)))
			im.set_pixel(256 + x, 128 + y, Color(1, 1, 1, 1))
			im.set_pixel(384 + x, 128 + y, Color(1, 1, 1, clampf((127.0 - x) / 100.0, 0.0, 1.0)))
			im.set_pixel(512 + x, 128 + y, Color(1, 1, 1, clampf((0.9 - absf(q.length() - 60.0)) / 1.4 + 0.3, 0.0, 1.0)))
	if icons_im.is_compressed(): icons_im.decompress()
	icons_im.clear_mipmaps(); icons_im.convert(Image.FORMAT_RGBA8)
	var both := Image.create(maxi(icons_im.get_width(), 640), int(SHAPES.y) + 256, false, Image.FORMAT_RGBA8); both.fill(Color(1, 1, 1, 0))
	both.blit_rect(icons_im, Rect2i(Vector2i.ZERO, icons_im.get_size()), Vector2i.ZERO)
	both.blit_rect(im, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i(SHAPES))
	both.generate_mipmaps()
	_all = ImageTexture.create_from_image(both); _has = true
	return _all

static func _shapes() -> bool:
	atlas()
	return _has

static func _cut(ci: CanvasItem, to: Rect2, from: Rect2, c: Color) -> void:
	ci.draw_texture_rect_region(_all, to, Rect2(from.position + SHAPES, from.size), c)

static func _cut_points(r: Rect2, cut: float) -> PackedVector2Array:
	var a := r.position
	var b := r.end
	return PackedVector2Array([Vector2(a.x + cut, a.y), Vector2(b.x - cut, a.y), Vector2(b.x, a.y + cut), Vector2(b.x, b.y - cut),
		Vector2(b.x - cut, b.y), Vector2(a.x + cut, b.y), Vector2(a.x, b.y - cut), Vector2(a.x, a.y + cut)])

## The kit's plate: a rectangle with trimmed corners and a fine brass edge.
static func plate(ci: CanvasItem, r: Rect2, fill := Color(INK, 0.82), edge := Color(BRASS, 0.55), cut := 7.0) -> void:
	var q := _cut_points(r, cut)
	ci.draw_colored_polygon(q, fill)
	if edge.a > 0.0:
		q.append(q[0])
		ci.draw_polyline(q, edge, 1.2, true)

## A name ribbon with pointed ends.
static func ribbon(ci: CanvasItem, c: Vector2, w: float, h: float, fill := Color(INK, 0.9), edge := Color(BRASS, 0.6)) -> void:
	var q := PackedVector2Array([c + Vector2(-w / 2 - h * 0.45, 0), c + Vector2(-w / 2, -h / 2), c + Vector2(w / 2, -h / 2),
		c + Vector2(w / 2 + h * 0.45, 0), c + Vector2(w / 2, h / 2), c + Vector2(-w / 2, h / 2)])
	ci.draw_colored_polygon(q, fill)
	q.append(q[0])
	ci.draw_polyline(q, edge, 1.2, true)

static func diamond(ci: CanvasItem, c: Vector2, r: float, fill: Color, edge := Color(0, 0, 0, 0), lw := 1.4) -> void:
	var q := PackedVector2Array([c + Vector2(-r, 0), c + Vector2(0, -r), c + Vector2(r, 0), c + Vector2(0, r)])
	if fill.a > 0.0: ci.draw_colored_polygon(q, fill)
	if edge.a > 0.0:
		q.append(q[0])
		ci.draw_polyline(q, edge, lw, true)

## A hairline that fades out at both ends, with a diamond in the middle.
static func rule(ci: CanvasItem, c: Vector2, half: float, col := Color(CREAM, 0.8), gem := 4.0) -> void:
	for s in [-1.0, 1.0]:
		var a := c + Vector2(s * (gem + 3.0 if gem > 0.0 else 0.0), 0)
		var m := c + Vector2(s * half * 0.55, 0)
		var e := c + Vector2(s * half, 0)
		ci.draw_line(a, m, col, 1.3)
		ci.draw_polyline_colors(PackedVector2Array([m, e]), PackedColorArray([col, Color(col, 0.0)]), 1.3)
	if gem > 0.0: diamond(ci, c, gem, col)

## A slim bar with pointed ends; `trail` shows recently lost health in white.
static func bar(ci: CanvasItem, r: Rect2, v: float, c: Color, trail := 0.0) -> void:
	var tip := r.size.y * 0.5
	var shape := func(k: float, grow: float) -> PackedVector2Array:
		var x := r.position.x - grow
		var e := r.position.x + maxf(tip * 2.0, r.size.x * k) + grow
		var y := r.position.y - grow
		var y2 := r.end.y + grow
		var m := (y + y2) * 0.5
		return PackedVector2Array([Vector2(x, m), Vector2(x + tip, y), Vector2(e - tip, y), Vector2(e, m), Vector2(e - tip, y2), Vector2(x + tip, y2)])
	ci.draw_colored_polygon(shape.call(1.0, 1.5), Color(DEEP, 0.72))
	v = clampf(v, 0.0, 1.0)
	if trail > v + 0.004: ci.draw_colored_polygon(shape.call(clampf(trail, 0.0, 1.0), 0.0), Color(1, 0.97, 0.9, 0.85))
	if v > 0.001:
		var q: PackedVector2Array = shape.call(v, 0.0)
		ci.draw_polygon(q, PackedColorArray([c, c.lightened(0.28), c.lightened(0.28), c, c.darkened(0.2), c.darkened(0.2)]))

# ---- theme for menus and dialogs ----
static func box(fill: Color, edge := Color(0, 0, 0, 0), r := 8, pad := 10, lw := 1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.set_corner_radius_all(r)
	s.corner_detail = 1
	s.set_content_margin_all(pad)
	s.content_margin_left = pad + 6
	s.content_margin_right = pad + 6
	s.border_color = edge
	s.set_border_width_all(lw if edge.a > 0 else 0)
	return s

static func theme() -> Theme:
	if _theme: return _theme
	var t := Theme.new()
	t.default_font = body()
	t.default_font_size = 18
	t.set_stylebox("normal", "Button", box(Color("#24423a"), Color(BRASS, 0.45)))
	t.set_stylebox("hover", "Button", box(Color("#2e5247"), Color(BRASS, 0.8)))
	t.set_stylebox("pressed", "Button", box(Color("#e2bd74"), Color(CREAM, 0.9)))
	t.set_stylebox("hover_pressed", "Button", box(Color("#eccb88"), Color(CREAM, 0.9)))
	t.set_stylebox("disabled", "Button", box(Color(0.1, 0.17, 0.15, 0.6), Color(BRASS, 0.14)))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_color("font_color", "Button", CREAM)
	t.set_color("font_hover_color", "Button", CREAM)
	t.set_color("font_pressed_color", "Button", Color("#1d2a1c"))
	t.set_color("font_hover_pressed_color", "Button", Color("#1d2a1c"))
	t.set_color("font_focus_color", "Button", CREAM)
	t.set_color("font_disabled_color", "Button", Color(PARCH, 0.62))
	t.set_color("icon_disabled_color", "Button", Color(1, 1, 1, 0.6))
	t.set_stylebox("panel", "PanelContainer", box(Color("#152a24"), Color(BRASS, 0.32), 10, 10))
	t.set_color("font_color", "Label", PARCH)
	t.set_stylebox("normal", "LineEdit", box(DEEP, Color(BRASS, 0.5), 6, 9))
	t.set_stylebox("focus", "LineEdit", box(Color(0, 0, 0, 0), BRASS, 6, 9))
	t.set_stylebox("background", "ProgressBar", box(DEEP, Color(0, 0, 0, 0), 3, 0))
	t.set_stylebox("fill", "ProgressBar", box(AIR, Color(0, 0, 0, 0), 3, 0))
	t.set_stylebox("slider", "HSlider", box(DEEP, Color(BRASS, 0.3), 3, 3))
	t.set_stylebox("grabber_area", "HSlider", box(BRASS_DIM, Color(0, 0, 0, 0), 3, 3))
	t.set_stylebox("grabber_area_highlight", "HSlider", box(BRASS, Color(0, 0, 0, 0), 3, 3))
	# a thread of brass down the side, not a slab
	var thin := func(c: Color) -> StyleBoxFlat:
		var bar := box(c, Color(0, 0, 0, 0), 2, 0)
		bar.content_margin_left = 3
		bar.content_margin_right = 3
		return bar
	t.set_stylebox("scroll", "VScrollBar", thin.call(Color(0, 0, 0, 0.18)))
	t.set_stylebox("grabber", "VScrollBar", thin.call(Color(BRASS, 0.55)))
	t.set_stylebox("grabber_highlight", "VScrollBar", thin.call(BRASS))
	t.set_stylebox("grabber_pressed", "VScrollBar", thin.call(BRASS))
	t.set_constant("separation", "VBoxContainer", 8)
	t.set_constant("separation", "HBoxContainer", 8)
	t.set_constant("h_separation", "GridContainer", 8)
	t.set_constant("v_separation", "GridContainer", 8)
	_theme = t
	return t
