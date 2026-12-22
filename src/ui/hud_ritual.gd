class_name HudRitual extends Control
## The bonding moment: a closing ring of light, the band where it should be caught, and three gems.

const R := 128.0             # the ring at full size
var rit: Bonding
var hud: Control
var _seen := 0
var _pop := 9.0              # seconds since the last tap
var _last := 1.0
var _t := 0.0

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	visible = false

## True while the ritual is on screen.
func refresh(b: Bonding, dt: float) -> bool:
	var on := b != null and is_instance_valid(b) and is_instance_valid(b.beast) and b.phase in ["pulse", "wait"]
	if on:
		if b != rit:
			rit = b
			_seen = 0
			_pop = 9.0
			modulate.a = 0.0
		visible = true
		_t += dt
		_pop += dt
		if b.hits.size() > _seen:
			_seen = b.hits.size()
			_last = b.hits[_seen - 1]
			_pop = 0.0
		modulate.a = minf(1.0, modulate.a + dt * 7.0)
		queue_redraw()
	elif visible:
		modulate.a -= dt * 4.0
		if modulate.a <= 0.0 or b == null or not is_instance_valid(b): visible = false
	return on

func _draw() -> void:
	if rit == null or not is_instance_valid(rit) or not is_instance_valid(rit.beast): return
	var W := size.x
	var H := size.y
	# the ring closes round the beast itself, as far as the screen lets it
	var c := Vector2(W * 0.5, H * 0.47)
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam and not cam.is_position_behind(rit.beast.mid()):
		c = get_global_transform().affine_inverse() * cam.unproject_position(rit.beast.mid())
		c = c.clamp(Vector2(R + 40.0, R + 64.0), Vector2(W - R - 40.0, H - R - 84.0))
	# each try draws it tighter, and the last one trembles
	if rit.phase == "pulse" and rit.pulses == 2: c += Vector2(sin(_t * 47.0), cos(_t * 39.0)) * 3.0 * (1.0 - rit.ring)
	c = c.round()
	var teal := Color("#8ff6ff")
	var gold := Color("#ffd877")
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.0, 0.05, 0.07, 0.10 + 0.07 * rit.pulses))
	draw_texture_rect(UI.VIGNETTE, Rect2(Vector2.ZERO, size), false, Color(0, 0.03, 0.05, 0.9))
	UI.glow(self, c, R * 1.5, R * 1.5, Color(0, 0.06, 0.1, 0.22))
	var mark := R * Bonding.MARK
	var good := R * 0.13
	var perfect := R * 0.05
	var e := 9.0
	if rit.phase == "pulse": e = absf(rit.ring - Bonding.MARK)
	var hot := e < 0.05
	var near := e < 0.13
	# the band: good, and inside it the gold of a perfect catch
	draw_arc(c, mark, 0, TAU, 96, Color(teal, 0.26 if near else 0.09), good * 2.0, true)
	draw_arc(c, mark, 0, TAU, 96, Color(gold, 0.95 if hot else 0.40), perfect * 2.0, true)
	for d in [mark - good, mark + good]:
		draw_arc(c, d, 0, TAU, 96, Color(UI.CREAM, 0.55), 1.0, true)
	if hot: UI.glow(self, c, mark * 2.4, mark * 2.4, Color(gold, 0.6))
	for i in 4:
		var d := Vector2.from_angle(i * PI / 2)
		draw_line(c + d * (mark + good + 6), c + d * (mark + good + 18), Color(gold, 0.9), 2.0, true)
		UI.diamond(self, c + d * (mark + good + 22), 4.0, gold)
	# outer guide
	draw_arc(c, R, 0, TAU, 96, Color(UI.CREAM, 0.2), 1.0, true)
	for i in 48:
		var d := Vector2.from_angle(i * TAU / 48.0 + _t * 0.15)
		draw_line(c + d * (R + 5), c + d * (R + (12 if i % 4 == 0 else 8)), Color(UI.CREAM, 0.28), 1.0, true)
	if rit.phase == "pulse":
		var rr := R * maxf(0.02, rit.ring)
		var col := gold if hot else (Color("#d8fdff") if near else teal)
		draw_arc(c, rr, 0, TAU, 96, Color(col, 0.14), 22.0, true)
		draw_arc(c, rr, 0, TAU, 96, Color(col, 0.34), 11.0, true)
		draw_arc(c, rr, 0, TAU, 96, col, 4.5, true)
		draw_arc(c, rr, 0, TAU, 96, Color(1, 1, 1, 0.85), 1.4, true)
		for i in 4:
			var at := c + Vector2.from_angle(i * PI / 2 + PI / 4 + rit.ring * 3.0) * rr
			UI.glow(self, at, 14, 14, Color(col, 0.9))
			UI.diamond(self, at, 5.5, Color.WHITE)
	# title above
	var top := c.y - R - 36.0
	UI.glow(self, Vector2(c.x, top - 4), 230, 52, Color(0, 0.04, 0.06, 0.6))
	UI.text(self, Vector2(c.x, top - 20), "HOLDING", 14, UI.BRASS.lightened(0.3), 1, UI.bold())
	UI.text(self, Vector2(c.x, top + 10), rit.beast.def.name, 30, UI.CREAM, 1, UI.display())
	UI.rule(self, Vector2(c.x, top + 20), 140.0, Color(UI.BRASS, 0.9))
	# three gems
	var gy := c.y + R + 30.0
	for i in 3:
		var at := Vector2(c.x + (i - 1) * 46.0, gy)
		var done: bool = i < rit.hits.size()
		var k := 1.0
		if done and i == rit.hits.size() - 1: k = 1.0 + 0.7 * maxf(0.0, 1.0 - _pop * 4.0)
		draw_circle(at, 17, Color(UI.DEEP, 0.8))
		UI.diamond(self, at, 15.0, Color(0, 0, 0, 0), UI.BRASS if i == rit.hits.size() else Color(UI.CREAM, 0.4), 1.6 if i == rit.hits.size() else 1.0)
		if done:
			var q: float = rit.hits[i]
			var col := gold if q > 1.05 else (teal if q > 0.9 else Color("#ff9a7a"))
			UI.glow(self, at, 26 * k, 26 * k, Color(col, 0.7))
			UI.diamond(self, at, 11.0 * k, col, Color.WHITE, 1.2)
	if _pop < 0.75:
		var word := "Perfect" if _last > 1.05 else ("Good" if _last > 0.9 else "Slipping")
		var col := gold if _last > 1.05 else (teal if _last > 0.9 else Color("#ff9a7a"))
		var a := clampf((0.75 - _pop) * 4.0, 0.0, 1.0)
		var rise := 10.0 * (1.0 - minf(1.0, _pop * 5.0))
		if _last > 0.9:
			var grow := minf(1.0, _pop * 2.6)
			draw_arc(c, mark + grow * R * 0.9, 0, TAU, 96, Color(col, (1.0 - grow) * 0.9), 6.0 * (1.0 - grow) + 1.0, true)
		UI.glow(self, Vector2(c.x, gy + 34), 110, 30, Color(0, 0.04, 0.06, 0.7 * a))
		UI.text(self, Vector2(c.x, gy + 44 + rise), word, 32, Color(col.lightened(0.2), a), 1, UI.display())
	else:
		UI.text(self, Vector2(c.x, gy + 42), "Tap as the ring crosses the gold band", 21, UI.CREAM, 1)
