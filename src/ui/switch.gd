class_name Switch extends Button
## A real on/off switch with a diamond knob.

var on := false
var _k := 0.0

func _init(value := false) -> void:
	on = value
	_k = 1.0 if value else 0.0
	custom_minimum_size = Vector2(76, 46)
	mouse_filter = MOUSE_FILTER_PASS
	var none := StyleBoxEmpty.new()
	for s in ["normal", "hover", "pressed", "hover_pressed", "focus"]: add_theme_stylebox_override(s, none)

func flip(value: bool) -> void:
	on = value
	create_tween().tween_method(func(v: float):
		_k = v
		queue_redraw(), _k, 1.0 if on else 0.0, 0.18)

func _draw() -> void:
	var r := Rect2(6, 10, 64, 26)
	var track := Color("#1a2b26").lerp(Color("#4f8a68"), _k)
	UI.plate(self, r, track, UI.BRASS, 12.0)
	var at := Vector2(lerpf(19, 57, _k), 23)
	UI.glow(self, at, 24, 24, Color(1, 0.9, 0.6, 0.45 * _k))
	UI.diamond(self, at, 16.0, UI.CREAM.lerp(Color("#ffe2a0"), _k), UI.BRASS, 1.6)
	UI.diamond(self, at, 6.0, Color(UI.INK, 0.55))
