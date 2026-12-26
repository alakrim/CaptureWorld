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

const SHEET := "res://assets/ui/sheet.png"      # icons, shapes and letters in one picture (tools/art/bake_sheet.py)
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
	var set_: Array = _spell(t, sz, f) if lettered and ci is Pane else NONE
	if not set_.is_empty():
		if halo: _write(ci, o + Vector2(0, 1), set_, sz, Color(DEEP, c.a), true)
		_write(ci, o, set_, sz, c, false)
		return w
	if halo:
		ci.draw_string_outline(f, o + Vector2(0, 1), t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 7, Color(DEEP, 0.22 * c.a))
		ci.draw_string_outline(f, o + Vector2(0, 1), t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 3, Color(DEEP, 0.55 * c.a))
	ci.draw_string(f, o, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, c)
	return w
## Only the dark about the letters, for writing over a restless ground.
static func shade(ci: CanvasItem, p: Vector2, t: String, sz: int, c: Color, f: Font) -> void:
	var set_: Array = _spell(t, sz, f) if lettered and ci is Pane else NONE
	if set_.is_empty(): ci.draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, sz, 5, c)
	else: _write(ci, p.round(), set_, sz, c, true)

# On a phone's fine screen the HUD writes with letters from the sheet: they join the run of shapes and icons, where the
# font would need three calls for every face and size. On a coarse screen the font's own, sharper letters are worth that.
static var lettered := false
const NONE := []
static var _spelled := {}      # "size text" by face -> [the letters' places in the sheet, how far along each one stands]
static func _spell(t: String, sz: int, f: Font) -> Array:
	var face := "display" if f == _display else ("bold" if f == _bold else "body")
	var key := "%s%d %s" % [face, sz, t]; var got = _spelled.get(key)
	if got != null: return got
	if _spelled.size() > 400: _spelled.clear()
	var T: Dictionary = SheetIndex.FACES[face]; var at := []; var xs := PackedFloat32Array(); var x := 0.0
	var l := TextLine.new(); l.add_string(t, f, sz)
	for g in TextServerManager.get_primary_interface().shaped_text_get_glyphs(l.get_rid()):
		var y := x
		for i in range(g.start, maxi(g.end, g.start + 1)):      # two letters may be joined in one
			var code := t.unicode_at(i)
			if T.has(code): at.append(T[code]); xs.append(y)
			elif code != 32: _spelled[key] = NONE; return NONE
			if g.end - g.start > 1: y += f.get_char_size(code, sz).x
		x += g.advance
	_spelled[key] = [at, xs]; return _spelled[key]
static func _write(ci: CanvasItem, o: Vector2, set_: Array, sz: int, c: Color, halo: bool) -> void:
	var id := _id(ci); var tex := atlas().get_rid(); var k := sz / SheetIndex.EM; var xs: PackedFloat32Array = set_[1]; var down := SheetIndex.HALOS if halo else SheetIndex.LETTERS
	for i in xs.size():
		var q: Array = set_[0][i]
		RenderingServer.canvas_item_add_texture_rect_region(id, Rect2(o.x + xs[i] + q[4] * k, o.y + q[5] * k, q[2] * k, q[3] * k), tex, Rect2(q[0], q[1] + down, q[2], q[3]), c, false, true)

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
static var into := RID()      # a canvas item to draw on in place of the caller's own (Pane.under)
static func _id(ci: CanvasItem) -> RID: return into if into.is_valid() else ci.get_canvas_item()
static func has_icon(name: String) -> bool: return IconIndex.AT.has(name)

## One picture from the atlas, `s` units across, centred on `p`.
static func icon(ci: CanvasItem, name: String, p: Vector2, s: float, c := CREAM, shadow := true) -> void:
	var i: int = IconIndex.AT.get(name, IconIndex.AT["diamond"])
	var src := Rect2((i % IconIndex.COLS) * IconIndex.CELL, (i / IconIndex.COLS) * IconIndex.CELL, IconIndex.CELL, IconIndex.CELL)
	var r := Rect2(p - Vector2(s, s) * 0.5, Vector2(s, s))
	var id := _id(ci); var tex := atlas().get_rid()
	if shadow: RenderingServer.canvas_item_add_texture_rect_region(id, Rect2(r.position + Vector2(0, maxf(1.0, s * 0.06)), r.size), tex, src, Color(0, 0.03, 0.02, 0.45 * c.a), false, true)
	RenderingServer.canvas_item_add_texture_rect_region(id, r, tex, src, c, false, true)

## The camera has no picture in the atlas; it is a box, a hump and a round glass.
static func camera(ci: CanvasItem, p: Vector2, s: float, c: Color) -> void:
	var w := s * 0.5
	frame(ci, Rect2(p + Vector2(-w, -w * 0.55), Vector2(w * 2.0, w * 1.35)), c, maxf(1.6, s * 0.09))
	block(ci, Rect2(p + Vector2(-w * 0.45, -w * 0.9), Vector2(w * 0.9, w * 0.35)), c)
	arc(ci, p + Vector2(0, w * 0.12), w * 0.4, 0, TAU, c, maxf(1.6, s * 0.09))

## A picture as a texture of its own, for buttons and rich layouts.
static func icon_texture(name: String) -> AtlasTexture:
	var i: int = IconIndex.AT.get(name, IconIndex.AT["diamond"])
	var a := AtlasTexture.new()
	a.atlas = atlas()
	a.region = Rect2((i % IconIndex.COLS) * IconIndex.CELL, (i / IconIndex.COLS) * IconIndex.CELL, IconIndex.CELL, IconIndex.CELL)
	return a

## The knob of a slider: a diamond `s` pixels across.
static func knob(s: int) -> ImageTexture:
	var im := Image.create(s, s, false, Image.FORMAT_RGBA8); var h := s * 0.5
	for y in s: for x in s: im.set_pixel(x, y, Color(CREAM, clampf(h * 0.86 - absf(x + 0.5 - h) - absf(y + 0.5 - h) + 0.5, 0.0, 1.0)))
	return ImageTexture.create_from_image(im)

# The faces of the party, side by side in a picture of their own, so that all the portraits are one call as well.
const FACE := 160
static var _faces: ImageTexture
static var _faced: Array = []      # whose face lies in which of the eight places
static var _face_im: Image
static var _hole: Image
static func face(ci: CanvasItem, id: String, c: Vector2, r: float, tint: Color) -> void:
	var at := _faced.find(id); if at < 0: at = _add_face(id)
	if at < 0: return
	r *= 80.0 / 75.0
	RenderingServer.canvas_item_add_texture_rect_region(_id(ci), Rect2(c.x - r, c.y - r, r * 2.0, r * 2.0), _faces.get_rid(), Rect2(at % 4 * FACE, at / 4 * FACE, FACE, FACE), tint, false, true)
static func _add_face(id: String) -> int:
	var t := head(id); var im := t.get_image() if t else null; if im == null or im.is_empty(): return -1
	if _face_im == null:
		_face_im = Image.create(FACE * 4, FACE * 2, true, Image.FORMAT_RGBA8); _hole = Image.create(FACE, FACE, false, Image.FORMAT_RGBA8)
		for y in FACE: var half := sqrt(maxf(0.0, 75.0 * 75.0 - (y + 0.5 - 80.0) * (y + 0.5 - 80.0))); _hole.fill_rect(Rect2i(int(80.0 - half), y, int(half * 2.0), 1), Color.WHITE)
	im = im.duplicate(); if im.is_compressed(): im.decompress()
	im.clear_mipmaps(); im.convert(Image.FORMAT_RGBA8); if im.get_width() != FACE or im.get_height() != FACE: im.resize(FACE, FACE, Image.INTERPOLATE_BILINEAR)
	var at := _faced.size()
	if at >= 8:      # nine kinds in one party's life: the oldest makes room, unless it is about
		at = 0
		var about: Array = Game.P.party.map(func(b): return b.id)
		while at < 7 and _faced[at] in about: at += 1
		_faced[at] = id
	else: _faced.append(id)
	var to := Vector2i(at % 4, at / 4) * FACE; _face_im.fill_rect(Rect2i(to, Vector2i(FACE, FACE)), Color(0, 0, 0, 0)); _face_im.blit_rect_mask(im, _hole, Rect2i(0, 0, FACE, FACE), to); _face_im.generate_mipmaps()
	if _faces == null: _faces = ImageTexture.create_from_image(_face_im)
	else: _faces.update(_face_im)
	return at

static func item_icon(ci: CanvasItem, id: String, p: Vector2, s: float, a := 1.0) -> void:
	var n := "item:" + id
	if not has_icon(n): n = "build:" + id
	icon(ci, n, p, s, Color(1, 1, 1, a), false)

# ---- shapes ----
# All of them are rectangles from the sheet, so that a whole run of them, icons and letters between, is one call.
static var _all: Texture2D
static func atlas() -> Texture2D:
	if _all == null: _all = load(SHEET)
	return _all
enum {GLOW, DISC, RING, BOLD, GEM, EDGE, HAIR, WHITE, LINE, FADE, ARROW, FALL}
## `n` is the shape, `part` what is cut from its cell: the shape itself fills 16..144 of 160.
static func _cut(ci: CanvasItem, to: Rect2, n: int, c: Color, part := Rect2(16, 16, 128, 128)) -> void:
	RenderingServer.canvas_item_add_texture_rect_region(_id(ci), to, atlas().get_rid(), Rect2(part.position + Vector2(n % 6 * 160, SheetIndex.SHAPES + n / 6 * 160), part.size), c, false, true)
static func _round(ci: CanvasItem, p: Vector2, r: float, n: int, c: Color, of := 60.0) -> void: r *= 64.0 / of; _cut(ci, Rect2(p.x - r, p.y - r, r * 2.0, r * 2.0), n, c)

static func glow(ci: CanvasItem, p: Vector2, rx: float, ry: float, c: Color) -> void: _cut(ci, Rect2(p - Vector2(rx, ry), Vector2(rx, ry) * 2.0), GLOW, c)
static func disc(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void: _round(ci, p, r, DISC, c, 61.0)
## `bold` picks the heavier of the two weights.
static func ring(ci: CanvasItem, p: Vector2, r: float, c: Color, bold := false) -> void: _round(ci, p, r, BOLD if bold else RING, c)
static func hair_ring(ci: CanvasItem, p: Vector2, r: float, c: Color) -> void: _round(ci, p, r, HAIR, c)
## A filled diamond, with an edge that grows with it.
static func gem(ci: CanvasItem, c: Vector2, r: float, fill: Color, edge := Color(0, 0, 0, 0)) -> void:
	if fill.a > 0.0: _round(ci, c, r, GEM, fill)
	if edge.a > 0.0: _round(ci, c, r, EDGE, edge)
static func block(ci: CanvasItem, r: Rect2, c: Color) -> void: _cut(ci, r, WHITE, c, Rect2(48, 48, 64, 64))
static func frame(ci: CanvasItem, r: Rect2, c: Color, w: float) -> void:
	for q in [Rect2(r.position.x - w * 0.5, r.position.y - w * 0.5, r.size.x + w, w), Rect2(r.position.x - w * 0.5, r.end.y - w * 0.5, r.size.x + w, w),
		Rect2(r.position.x - w * 0.5, r.position.y + w * 0.5, w, r.size.y - w), Rect2(r.end.x - w * 0.5, r.position.y + w * 0.5, w, r.size.y - w)]: block(ci, q, c)
## A hairline from `from`, `len` long (leftward if negative), that fades away at its far end.
static func fade_line(ci: CanvasItem, from: Vector2, len: float, c: Color, w := 1.3) -> void: _cut(ci, Rect2(from + Vector2(0, -w * 0.5), Vector2(len, w)), FADE, c, Rect2(8, 60, 136, 40))
static var base := Transform2D.IDENTITY      # what a piece draws under, when it has set a transform of its own
static func _tilted(ci: CanvasItem, t: Transform2D, to: Rect2, n: int, c: Color, part: Rect2) -> void:
	var id := _id(ci)
	RenderingServer.canvas_item_add_set_transform(id, base * t); _cut(ci, to, n, c, part); RenderingServer.canvas_item_add_set_transform(id, base)
## As much of the stroke in the sheet as keeps its proportions, or a short one would be drawn from the blurred small copies.
static func _stroke(ratio: float) -> Rect2: return Rect2(40, 76, clampf(8.0 * ratio, 1.0, 80.0), 8)
const SOFT := 1.1      # an outline fades out a little to either side; that much is added to the breadth asked for
static func line(ci: CanvasItem, a: Vector2, b: Vector2, c: Color, w := 1.4) -> void:
	var d := b - a; w *= 8.0 / 7.0
	if absf(d.x) > 0.01 or absf(d.y) > 0.01: _tilted(ci, Transform2D(d.angle(), a), Rect2(0, -w * 0.5, d.length(), w), LINE, c, _stroke(d.length() / w))
static func path(ci: CanvasItem, pts: PackedVector2Array, c: Color, w := 1.4) -> void: for i in pts.size() - 1: line(ci, pts[i], pts[i + 1], c, w)
## Part of a ring, from one angle to another.
static func arc(ci: CanvasItem, p: Vector2, r: float, from: float, to: float, c: Color, w: float) -> void:
	var n := maxi(1, ceili(absf(to - from) / TAU * 52.0)); var step := (to - from) / n; var half := (r + w * 0.3) * tan(absf(step) * 0.5) + 0.05; w *= 8.0 / 7.0
	for i in n: _tilted(ci, Transform2D(from + step * (i + 0.5) + PI / 2, p), Rect2(-half, -r - w * 0.5, half * 2.0, w), LINE, c, _stroke(half * 2.0 / w))
## A pointed head, `long` from its foot at p, `half` wide to either side.
static func point(ci: CanvasItem, p: Vector2, dir: Vector2, long: float, half: float, c: Color) -> void:
	var m := 64.0 / 60.0; _tilted(ci, Transform2D(dir.angle(), p), Rect2(0, -half * m, long * m, half * 2.0 * m), GEM, c, Rect2(80, 16, 64, 128))
## What is left of a wait, 0..1, as a slice of a disc that shrinks towards the top.
static func wedge(ci: CanvasItem, p: Vector2, r: float, left: float, c: Color) -> void:
	var k := clampi(ceili(left * 40.0) - 1, 0, 39); r *= 48.0 / 44.0
	RenderingServer.canvas_item_add_texture_rect_region(_id(ci), Rect2(p.x - r, p.y - r, r * 2.0, r * 2.0), atlas().get_rid(), Rect2(k % 10 * 96, SheetIndex.WEDGES + k / 10 * 96, 96, 96), c, false, true)
## The Warden on a chart, 16 high, its tip towards `turn`.
static func arrow(ci: CanvasItem, p: Vector2, turn: float, fill: Color, rim: Color) -> void:
	for q in [[1.22, rim], [1.0, fill]]: _tilted(ci, Transform2D(turn, p), Rect2(Vector2(-13.33, -14.0) * q[0], Vector2(26.67, 26.67) * q[0]), ARROW, q[1], Rect2(0, 0, 160, 160))
## Several labels at once, [p, text, size, colour, font] each, centred.
static func labels(ci: CanvasItem, items: Array) -> void: for t in items: text(ci, t[0], t[1], t[2], t[3], 1, t[4])

## A long shape with pointed ends, `tip` of its breadth at either side.
static func _spindle(ci: CanvasItem, r: Rect2, tip: float, c: Color) -> void:
	var m := 64.0 / 60.0; var y := r.position.y + r.size.y * 0.5 * (1.0 - m)
	_cut(ci, Rect2(r.position.x + tip * (1.0 - m), y, tip * m, r.size.y * m), GEM, c, Rect2(16, 16, 64, 128))
	_cut(ci, Rect2(r.end.x - tip, y, tip * m, r.size.y * m), GEM, c, Rect2(80, 16, 64, 128))
	if r.size.x > tip * 2.0: block(ci, Rect2(r.position.x + tip, r.position.y, r.size.x - tip * 2.0, r.size.y), c)

## The kit's plate: a rectangle with trimmed corners and a fine brass edge.
static func plate(ci: CanvasItem, r: Rect2, fill := Color(INK, 0.82), edge := Color(BRASS, 0.55), cut := 7.0) -> void:
	var a := r.position; var b := r.end; var m := cut * 64.0 / 60.0; var o := m - cut
	block(ci, Rect2(a.x + cut, a.y, r.size.x - cut * 2.0, cut), fill); block(ci, Rect2(a.x, a.y + cut, r.size.x, r.size.y - cut * 2.0), fill); block(ci, Rect2(a.x + cut, b.y - cut, r.size.x - cut * 2.0, cut), fill)
	_cut(ci, Rect2(a.x - o, a.y - o, m, m), GEM, fill, Rect2(16, 16, 64, 64)); _cut(ci, Rect2(b.x - cut, a.y - o, m, m), GEM, fill, Rect2(80, 16, 64, 64))
	_cut(ci, Rect2(a.x - o, b.y - cut, m, m), GEM, fill, Rect2(16, 80, 64, 64)); _cut(ci, Rect2(b.x - cut, b.y - cut, m, m), GEM, fill, Rect2(80, 80, 64, 64))
	if edge.a <= 0.0: return
	var w := 1.2 + SOFT
	for y in [a.y, b.y]: line(ci, Vector2(a.x + cut, y), Vector2(b.x - cut, y), edge, w)
	for x in [a.x, b.x]: line(ci, Vector2(x, a.y + cut), Vector2(x, b.y - cut), edge, w)
	line(ci, Vector2(a.x, a.y + cut), Vector2(a.x + cut, a.y), edge, w); line(ci, Vector2(b.x - cut, a.y), Vector2(b.x, a.y + cut), edge, w)
	line(ci, Vector2(b.x, b.y - cut), Vector2(b.x - cut, b.y), edge, w); line(ci, Vector2(a.x + cut, b.y), Vector2(a.x, b.y - cut), edge, w)

## A name ribbon with pointed ends.
static func ribbon(ci: CanvasItem, c: Vector2, w: float, h: float, fill := Color(INK, 0.9), edge := Color(BRASS, 0.6)) -> void:
	var tip := h * 0.45; _spindle(ci, Rect2(c.x - w * 0.5 - tip, c.y - h * 0.5, w + tip * 2.0, h), tip, fill)
	for s in [-1.0, 1.0]:
		line(ci, c + Vector2(-w * 0.5, s * h * 0.5), c + Vector2(w * 0.5, s * h * 0.5), edge, 1.2 + SOFT)
		for q in [-1.0, 1.0]: line(ci, c + Vector2(s * (w * 0.5 + tip), 0), c + Vector2(s * w * 0.5, q * h * 0.5), edge, 1.2 + SOFT)

## A diamond with an edge of a given breadth, however large it is.
static func diamond(ci: CanvasItem, c: Vector2, r: float, fill: Color, edge := Color(0, 0, 0, 0), lw := 1.4) -> void:
	if fill.a > 0.0: _round(ci, c, r, GEM, fill)
	if edge.a <= 0.0: return
	for i in 4: line(ci, c + Vector2.from_angle(i * PI / 2) * r, c + Vector2.from_angle((i + 1) * PI / 2) * r, edge, lw + SOFT)

## A hairline that fades out at both ends, with a diamond in the middle.
static func rule(ci: CanvasItem, c: Vector2, half: float, col := Color(CREAM, 0.8), gem_ := 4.0) -> void:
	var from := gem_ + 3.0 if gem_ > 0.0 else 0.0
	for s in [-1.0, 1.0]:
		block(ci, Rect2(c.x + (from if s > 0.0 else -half * 0.55), c.y - 0.65, half * 0.55 - from, 1.3), col)
		fade_line(ci, c + Vector2(s * half * 0.55, 0), s * half * 0.45, col)
	if gem_ > 0.0: gem(ci, c, gem_, col)

## A slim bar with pointed ends; `trail` shows recently lost health in white.
static func bar(ci: CanvasItem, r: Rect2, v: float, c: Color, trail := 0.0) -> void:
	var tip := r.size.y * 0.5; var g := r.grow(1.5)
	_spindle(ci, g, tip, Color(DEEP, 0.72))
	v = clampf(v, 0.0, 1.0)
	if trail > v + 0.004: _spindle(ci, Rect2(r.position, Vector2(maxf(tip * 2.0, r.size.x * clampf(trail, 0.0, 1.0)), r.size.y)), tip, Color(1, 0.97, 0.9, 0.85))
	if v <= 0.001: return
	var w := maxf(tip * 2.0, r.size.x * v); _spindle(ci, Rect2(r.position, Vector2(w, r.size.y)), tip, c)
	if w > tip * 2.0:      # lit from above
		_cut(ci, Rect2(r.position.x + tip * 0.6, r.position.y, w - tip * 1.2, tip), FALL, Color(1, 1, 1, 0.26), Rect2(48, 16, 64, 128))
		_cut(ci, Rect2(r.position.x + tip * 0.6, r.end.y - tip, w - tip * 1.2, -tip), FALL, Color(0, 0, 0, 0.18), Rect2(48, 16, 64, 128))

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
