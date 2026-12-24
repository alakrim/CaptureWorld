class_name HudMate extends HudButton
## One of the Warden's other beasts, waiting its turn: its face, how well it is, its level. A tap calls it out.

var tex: Texture2D

func _draw() -> void:
	var c := size * 0.5
	if not st.has("level"): return
	var el: Color = st.tint
	var hp: float = st.hp
	var out: bool = st.get("dim", false)
	UI.glow(self, c + Vector2(0, 3), r * 1.4, r * 1.4, Color(0, 0.04, 0.02, 0.5))
	if _glow > 0.0: UI.glow(self, c, r * 1.8, r * 1.8, Color(UI.CREAM, 0.7 * _glow))
	UI.disc(self, c, r - 1.0, Color(el.darkened(0.5), 0.95))
	UI.glow(self, c + Vector2(0, 2), r, r, Color(el.lightened(0.35), 0.55))
	if tex:
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for i in 28:
			var d := Vector2.from_angle(i * TAU / 28.0)
			pts.append(c + d * (r - 2.0))
			uvs.append(Vector2(0.5, 0.5) + d * 0.47)
		draw_colored_polygon(pts, Color(0.30, 0.35, 0.40) if out else Color.WHITE, uvs, tex)
	var cd: float = st.get("cd", 0.0)
	if cd > 0.02:
		var q := PackedVector2Array([c])
		for i in 33: q.append(c + Vector2.from_angle(-PI / 2 - TAU * minf(cd, 0.995) * i / 32.0) * (r - 1.5))
		draw_colored_polygon(q, Color(0, 0.02, 0.02, 0.6))
	UI.ring(self, c, r, Color(UI.DEEP, 0.75), true)
	if hp > 0.0: draw_arc(c, r, -PI / 2, -PI / 2 + TAU * hp, 36, UI.AIR if hp > 0.5 else (UI.STAMINA if hp > 0.22 else UI.HP), 2.6, true)
	var lv := c + Vector2(-r * 0.74, r * 0.62)
	UI.disc(self, lv, 9.5, Color(UI.INK, 0.96))
	UI.text(self, lv + Vector2(0, 4.5), str(st.level), 12, UI.CREAM, 1, UI.bold(), false)
	var cap: String = st.get("cap", "")
	if cap != "":
		var k := c + Vector2(-r * 0.74, -r * 0.66)
		UI.disc(self, k, 8.5, Color(UI.CREAM, 0.96))
		UI.text(self, k + Vector2(0, 4.5), cap, 12, UI.DEEP, 1, UI.bold(), false)
	if _flash > 0.0: draw_arc(c, r + (1.0 - _flash) * 10.0, 0, TAU, 40, Color(1, 0.95, 0.75, _flash), 2.5 * _flash + 0.5, true)
