class_name HudRitual extends Control
## The bonding moment: a closing ring of light, the band where it should be caught, and three gems.

var rit: Bonding
var pad := false             # a controller is in hand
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
	var on := b != null and is_instance_valid(b) and is_instance_valid(b.beast) and b.phase in ["pulse", "wait", "hush"]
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
	# the ring sits around the beast and never comes inside it, so its face stays clear
	var c := Vector2(W * 0.5, H * 0.47)
	var body := 40.0
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam and not cam.is_position_behind(rit.beast.mid()):
		var to_local := get_global_transform().affine_inverse()
		var mid := rit.beast.mid()
		c = to_local * cam.unproject_position(mid)
		var side: Vector2 = to_local * cam.unproject_position(mid + cam.global_basis.x * rit.beast.model.radius())
		var up: Vector2 = to_local * cam.unproject_position(mid + Vector3(0, rit.beast.model.height() * 0.55, 0))
		body = maxf(c.distance_to(side), c.distance_to(up))
	var mark := clampf(body * 1.2 + 26.0, 84.0, H * 0.33)
	var full := minf(mark + 104.0, H * 0.47)
	c = c.clamp(Vector2(mark + 30.0, mark + 30.0), Vector2(W - mark - 30.0, H - mark - 70.0))
	# each try draws it tighter, and the last one trembles
	if rit.phase == "pulse" and rit.pulses == 2: c += Vector2(sin(_t * 47.0), cos(_t * 39.0)) * 3.0 * (1.0 - rit.ring)
	c = c.round()
	var teal := Color("#8ff6ff")
	var gold := Color("#ffd877")
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.0, 0.05, 0.07, 0.08 + 0.08 * rit.pulses))
	draw_texture_rect(UI.VIGNETTE, Rect2(Vector2.ZERO, size), false, Color(0, 0.03, 0.05, 0.9))
	# how many pixels one step of the ritual's own ring is worth, outside the mark
	var px := (full - mark) / (1.0 - Bonding.MARK)
	var good := px * 0.13
	var e := 9.0
	if rit.phase == "pulse": e = absf(rit.ring - Bonding.MARK)
	var hot := e < 0.05
	var near := e < 0.13
	if rit.phase != "hush":
		# the band: a faint breadth where it is good, one gold thread where it is perfect
		draw_arc(c, mark, 0, TAU, 128, Color(teal, 0.16 if near else 0.06), good * 2.0, true)
		for d in [mark - good, mark + good]:
			draw_arc(c, d, 0, TAU, 128, Color(UI.CREAM, 0.34), 1.0, true)
		draw_arc(c, mark, 0, TAU, 128, Color(0, 0.04, 0.06, 0.5), 5.0, true)
		draw_arc(c, mark, 0, TAU, 128, Color(gold, 1.0 if hot else 0.7), 3.5 if hot else 2.0, true)
		for i in 4:
			var d := Vector2.from_angle(i * PI / 2)
			draw_line(c + d * (mark + good + 4), c + d * (mark + good + 12), Color(gold, 0.9), 2.0, true)
	if rit.phase == "pulse":
		var rr := mark + (rit.ring - Bonding.MARK) * px
		if rit.ring < Bonding.MARK: rr = lerpf(minf(mark - 4.0, body + 8.0), mark, maxf(0.0, rit.ring) / Bonding.MARK)
		var col := gold if hot else (Color("#d8fdff") if near else teal)
		draw_arc(c, rr, 0, TAU, 128, Color(0, 0.04, 0.06, 0.45), 6.0, true)
		draw_arc(c, rr, 0, TAU, 128, Color(col, 0.22), 9.0, true)
		draw_arc(c, rr, 0, TAU, 128, col, 2.5, true)
		for i in 4:
			var at := c + Vector2.from_angle(i * PI / 2 + PI / 4 + rit.ring * 3.0) * rr
			UI.glow(self, at, 11, 11, Color(col, 0.9))
			UI.diamond(self, at, 4.5, Color.WHITE)
	# title above
	UI.glow(self, Vector2(W * 0.5, 46), 230, 52, Color(0, 0.04, 0.06, 0.6))
	UI.text(self, Vector2(W * 0.5, 30), "HOLDING", 14, UI.BRASS.lightened(0.3), 1, UI.bold())
	UI.text(self, Vector2(W * 0.5, 60), rit.beast.def.name, 30, UI.CREAM, 1, UI.display())
	UI.rule(self, Vector2(W * 0.5, 70), 140.0, Color(UI.BRASS, 0.9))
	# why the odds stand so: the same tags as before the throw
	var tags := rit.why.slice(0, 3)
	var wide := 0.0
	var said := func(r: Dictionary) -> String: return ("+ " if r.good else "– ") + r.text
	for r in tags: wide += UI.width(said.call(r), 16, UI.bold()) + 40.0
	var x := W * 0.5 - (wide - 6.0) * 0.5
	for r in tags:
		var tw := UI.width(said.call(r), 16, UI.bold()) + 34.0
		var tc: Color = Color("#7fe0a0") if r.good else Color("#ff9079")
		UI.plate(self, Rect2(x, 80, tw, 27), Color(tc.darkened(0.72), 0.92), Color(tc, 0.8), 8.0)
		UI.icon(self, r.icon, Vector2(x + 15, 93.5), 17.0, tc.lightened(0.25), false)
		UI.text(self, Vector2(x + 27, 99), said.call(r), 16, tc.lightened(0.55), 0, UI.bold(), false)
		x += tw + 6.0
	# three gems
	var gy := H - 74.0
	for i in 3:
		var at := Vector2(W * 0.5 + (i - 1) * 46.0, gy)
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
			draw_arc(c, mark + grow * 110.0, 0, TAU, 128, Color(col, (1.0 - grow) * 0.9), 4.0 * (1.0 - grow) + 1.0, true)
		UI.glow(self, Vector2(W * 0.5, gy - 40), 110, 30, Color(0, 0.04, 0.06, 0.7 * a))
		UI.text(self, Vector2(W * 0.5, gy - 30 + rise), word, 32, Color(col.lightened(0.2), a), 1, UI.display())
	elif rit.phase != "hush":
		UI.glow(self, Vector2(W * 0.5, H - 32), 230, 26, Color(0, 0.04, 0.06, 0.55))
		UI.text(self, Vector2(W * 0.5, H - 25), ("Press A" if pad else "Tap") + " as the ring crosses the gold band", 21, UI.CREAM, 1)
