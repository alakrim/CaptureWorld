class_name HudButton extends Pane
## One round control. The HUD hit-tests it; this only looks good and answers the touch.

var key := ""
var r := 30.0
var st := {}                 # icon, tint, count, cd, on, off, el, ...
var down := false
var _flash := 0.0            # ready ring
var _glow := 0.0             # press light
var _tw: Tween

func setup(k: String, radius: float) -> void:
	key = k
	if not is_equal_approx(radius, r) or size.x == 0.0:
		r = radius
		size = Vector2(r, r) * 2.0
		pivot_offset = size * 0.5
		queue_redraw()

func place(c: Vector2) -> void:
	position = c - size * 0.5

func set_down(v: bool) -> void:
	if v == down: return
	down = v
	if _tw: _tw.kill()
	_tw = create_tween()
	if v:
		_glow = 1.0
		_tw.tween_property(self, "scale", Vector2(0.88, 0.88), 0.07).set_ease(Tween.EASE_OUT)
	else:
		_tw.tween_property(self, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	queue_redraw()

func refresh(state: Dictionary, dt: float) -> void:
	var was: float = st.get("cd", 0.0)
	var now: float = state.get("cd", 0.0)
	if was > 0.02 and now <= 0.02 and not state.get("off", false): _flash = 1.0
	st = state
	_flash = maxf(0.0, _flash - dt * 2.4)
	if not down: _glow = maxf(0.0, _glow - dt * 4.0)
	var shown := state.duplicate()
	shown["cd"] = ceili(now * 48.0)
	show_state([shown, int(_flash * 16.0), int(_glow * 12.0), down, key])

func _draw() -> void:
	var c := size * 0.5
	if st.get("off", false):        # an empty move slot
		draw_arc(c, r * 0.8, 0, TAU, 32, Color(UI.CREAM, 0.13), 1.0, true)
		UI.diamond(self, c, 3.0, Color(UI.CREAM, 0.16))
		return
	var tint: Color = st.get("tint", UI.INK)
	var on: bool = st.get("on", false)
	var dim: bool = st.get("dim", false)
	UI.glow(self, c + Vector2(0, 3), r * 1.42, r * 1.42, Color(0, 0.04, 0.02, 0.45))
	if _glow > 0.0: UI.glow(self, c, r * 1.8, r * 1.8, Color(tint.lightened(0.55) if st.has("el") else UI.CREAM, 0.75 * _glow))
	var fill := Color(tint.darkened(0.42), 0.9) if st.has("el") else Color(tint, 0.62)
	UI.disc(self, c, r - 1.0, fill)
	if st.has("el"): UI.glow(self, c + Vector2(0, -r * 0.2), r * 0.8, r * 0.7, Color(tint.lightened(0.25), 0.55))
	var rim: Color = tint.lightened(0.3) if st.has("el") else Color(UI.CREAM, 0.6)
	if on: rim = UI.BRASS.lightened(0.25)
	UI.ring(self, c, r - 1.0, rim, on)
	if on:
		for a in 4:
			UI.diamond(self, c + Vector2.from_angle(a * PI / 2) * (r - 0.5), 3.2, UI.BRASS.lightened(0.3))
	var ic: String = st.get("icon", "diamond")
	var a := 0.38 if dim else 1.0
	var s: float = r * st.get("zoom", 1.22)
	var lift := -r * 0.12 if st.has("count") else 0.0
	if ic == "camera": UI.camera(self, c, s, Color(UI.CREAM, a))
	elif ic.begins_with("item:"): UI.icon(self, ic, c + Vector2(0, lift), s, Color(1, 1, 1, a), false)
	else: UI.icon(self, ic, c + Vector2(0, lift), s, Color(UI.CREAM, a))
	if st.get("struck", false):      # the same sign, crossed out: let go
		var e := Vector2(1, 1).normalized() * r * 0.66
		draw_line(c - e, c + e, Color(tint, 0.95), 7.0, true)
		draw_line(c - e, c + e, Color("#ff9a80"), 3.2, true)
	if st.has("count"):
		UI.text(self, c + Vector2(0, r * 0.78), str(st.count), 14, Color(UI.CREAM, 0.95 if st.count > 0 else 0.5), 1, UI.bold())
	var cd: float = st.get("cd", 0.0)
	if cd > 0.02:
		var q := PackedVector2Array([c])
		var top := minf(cd, 0.995)
		for i in 33:
			q.append(c + Vector2.from_angle(-PI / 2 - TAU * top * i / 32.0) * (r - 1.5))
		draw_colored_polygon(q, Color(0, 0.02, 0.02, 0.62))
		draw_line(c, q[q.size() - 1], Color(UI.CREAM, 0.5), 1.2, true)
		var left: float = st.get("secs", 0.0)
		if left >= 0.95: UI.text(self, c + Vector2(0, 6), str(ceili(left)), 18, UI.CREAM, 1, UI.bold())
	if st.has("el"):                # which element the move carries
		var b := c + Vector2(r * 0.72, -r * 0.72)
		UI.disc(self, b, 9.0, Color(UI.DEEP, 0.92))
		UI.ring(self, b, 9.0, tint, true)
		UI.icon(self, "el:" + st.el, b, 13.0, tint.lightened(0.45), false)
	var next: float = st.get("next", -1.0)
	if next >= 0.0 and cd <= 0.02:      # this is the one to press
		var grow := r + 2.0 + next * 7.0
		draw_arc(c, grow, 0, TAU, 56, Color(1.0, 0.88, 0.5, 1.0 - next * 0.75), 3.0 - next * 1.5, true)
	var mark: int = st.get("mark", 0)
	if mark != 0:                       # strong or weak against the locked foe
		var m := c + Vector2(-r * 0.72, -r * 0.72)
		var mc := UI.GOOD if mark > 0 else Color("#ff9a80")
		UI.disc(self, m, 9.0, Color(UI.DEEP, 0.94))
		UI.ring(self, m, 9.0, mc, true)
		var dy := -1.0 if mark > 0 else 1.0
		draw_polyline(PackedVector2Array([m + Vector2(-4.5, -2 * dy), m + Vector2(0, 3 * dy), m + Vector2(4.5, -2 * dy)]), mc, 2.4, true)
	var cap: String = st.get("cap", "")
	if cap != "":        # the key that does the same, for hands on keys or a controller
		var k := c + Vector2(r * 0.72, -r * 0.72)
		UI.disc(self, k, 10.0, Color(UI.CREAM, 0.96))
		UI.ring(self, k, 10.0, UI.BRASS, true)
		UI.text(self, k + Vector2(0, 5), cap, 14, UI.DEEP, 1, UI.bold(), false)
	if _flash > 0.0:
		var k := 1.0 - _flash
		draw_arc(c, r + k * 12.0, 0, TAU, 48, Color(1, 0.95, 0.75, _flash), 3.0 * _flash + 0.5, true)
		UI.glow(self, c, r * 1.3, r * 1.3, Color(1, 0.95, 0.8, _flash * 0.6))
