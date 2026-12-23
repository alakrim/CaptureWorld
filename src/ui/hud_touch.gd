class_name HudTouch extends Control
## Things drawn under the fingers: the walking stick and the context action.

var stick_on := false
var stick_o := Vector2.ZERO
var stick_p := Vector2.ZERO
var run := false
var hint_stick := false
var lefty := false
var verb := ""
var icon := "hand"
var at := Vector2.ZERO       # middle of the action pill
var pressed := false
var _a := 0.0                # stick fade
var _u := 0.0                # action fade
var _verb := ""
var _icon := "hand"
var _sig := 0

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func pill_width() -> float:
	return maxf(128.0, UI.width(_verb, 18, UI.display()) + 78.0)

func refresh(dt: float) -> void:
	_a = move_toward(_a, 1.0 if stick_on else 0.0, dt * 7.0)
	_u = move_toward(_u, 1.0 if verb != "" else 0.0, dt * 6.0)
	if verb != "":
		_verb = verb
		_icon = icon
	var h := hash([lefty, stick_on, stick_o, stick_p, run, hint_stick, _verb, _icon, at, pressed, _a, _u, size])
	if h != _sig:
		_sig = h
		queue_redraw()

func _draw() -> void:
	if _a > 0.0:
		var o := stick_o
		var k := 0.85 + 0.15 * _a
		UI.glow(self, o, 96 * k, 96 * k, Color(0, 0.06, 0.05, 0.38 * _a))
		draw_arc(o, 62 * k, 0, TAU, 64, Color(UI.CREAM, 0.42 * _a), 1.4, true)
		draw_arc(o, 68 * k, 0, TAU, 64, Color(UI.BRASS, 0.28 * _a), 1.0, true)
		for i in 4:
			var d := Vector2.from_angle(i * PI / 2)
			UI.diamond(self, o + d * 62 * k, 3.6, Color(UI.CREAM, 0.8 * _a))
		var n := o + (stick_p - stick_o).limit_length(62)
		UI.glow(self, n + Vector2(0, 3), 40, 40, Color(0, 0.04, 0.02, 0.45 * _a))
		draw_circle(n, 26, Color(UI.BRASS if run else UI.CREAM, (0.78 if run else 0.5) * _a))
		draw_arc(n, 26, 0, TAU, 40, Color(1, 1, 1, 0.9 * _a), 1.5, true)
		if run: UI.icon(self, "sprint", n, 30, Color(UI.DEEP, _a), false)
		else: UI.diamond(self, n, 7.0, Color(UI.INK, 0.35 * _a))
	elif hint_stick:
		var o := Vector2(size.x - 136 if lefty else 136.0, size.y - 122)
		draw_arc(o, 54, 0, TAU, 56, Color(UI.CREAM, 0.16), 1.2, true)
		UI.diamond(self, o, 6.0, Color(UI.CREAM, 0.16))
		for i in 4:
			UI.diamond(self, o + Vector2.from_angle(i * PI / 2) * 54, 3.0, Color(UI.CREAM, 0.3))
	if _u > 0.0:
		var w := pill_width()
		var k := (0.92 + 0.08 * _u) * (0.95 if pressed else 1.0)
		draw_set_transform(at, 0.0, Vector2(k, k))
		var r := Rect2(-w * 0.5, -25, w, 50)
		UI.glow(self, Vector2(0, 5), w * 0.72, 48, Color(0, 0.04, 0.02, 0.5 * _u))
		UI.plate(self, r, Color(UI.MOSS if pressed else UI.INK, 0.9 * _u), Color(UI.BRASS, 0.9 * _u), 16.0)
		var c := Vector2(-w * 0.5 + 27, 0)
		UI.diamond(self, c, 20.0, Color(UI.BRASS, _u), Color(UI.CREAM, _u))
		UI.icon(self, _icon, c, 22, Color(UI.DEEP, _u), false)
		UI.text(self, Vector2(c.x + 30, 6), _verb, 18, Color(UI.CREAM, _u), 0, UI.display(), false)
		draw_set_transform(Vector2.ZERO)
