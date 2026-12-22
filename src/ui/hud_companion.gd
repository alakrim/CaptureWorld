class_name HudCompanion extends HudButton
## The companion's portrait: health ring, bond ring and a ribbon with its name.

const R := 46.0
var tex: Texture2D           # held here, a texture dropped after drawing renders white

func _draw() -> void:
	var c := size * 0.5
	if not st.has("name"): return
	var el: Color = st.tint
	var hp: float = st.hp
	UI.glow(self, c + Vector2(0, 4), r * 1.5, r * 1.5, Color(0, 0.04, 0.02, 0.5))
	if st.on: UI.glow(self, c, r * 1.7, r * 1.7, Color(1.0, 0.82, 0.4, 0.55))
	if _glow > 0.0: UI.glow(self, c, r * 1.8, r * 1.8, Color(UI.CREAM, 0.6 * _glow))
	draw_circle(c, R - 3.0, Color(el.darkened(0.55), 0.95))
	UI.glow(self, c + Vector2(0, 4), R, R, Color(el.lightened(0.35), 0.6))
	if tex:
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for i in 40:
			var d := Vector2.from_angle(i * TAU / 40.0)
			pts.append(c + d * (R - 4.0))
			uvs.append(Vector2(0.5, 0.5) + d * 0.47)
		draw_colored_polygon(pts, Color.WHITE if hp > 0.0 else Color(0.35, 0.38, 0.36), uvs, tex)
	draw_arc(c, R - 3.5, 0, TAU, 56, Color(UI.DEEP, 0.55), 2.0, true)
	draw_arc(c, R + 0.5, 0, TAU, 64, Color(UI.DEEP, 0.75), 5.0, true)
	if hp > 0.0:
		var hc := UI.AIR if hp > 0.5 else (UI.STAMINA if hp > 0.22 else UI.HP)
		draw_arc(c, R + 0.5, -PI / 2, -PI / 2 + TAU * hp, 64, hc, 4.0, true)
	draw_arc(c, R + 4.0, 0, TAU, 64, UI.BRASS if st.on else Color(UI.BRASS, 0.6), 1.3, true)
	var next: float = st.get("next", -1.0)
	if next >= 0.0: draw_arc(c, R + 6.0 + next * 9.0, 0, TAU, 64, Color(1.0, 0.88, 0.5, 1.0 - next * 0.8), 3.0 - next * 1.5, true)
	# ribbon
	var w := maxf(72.0, UI.width(st.name, 17, UI.display()) + 14.0)
	var at := c + Vector2(0, R + 7.0)
	UI.ribbon(self, at, w, 23.0)
	UI.text(self, at + Vector2(0, 6), st.name, 17, UI.CREAM, 1, UI.display())
	# bond: a small rose thread under the name
	UI.icon(self, "heart", at + Vector2(-32, 18), 10.0, UI.BOND)
	UI.bar(self, Rect2(at.x - 23, at.y + 16, 56, 4), st.bond, UI.BOND)
	var lv := c + Vector2(R * 0.74, R * 0.56)
	UI.diamond(self, lv, 13.0, Color(UI.INK, 0.96), UI.BRASS)
	UI.text(self, lv + Vector2(0, 5), str(st.level), 13, UI.CREAM, 1, UI.bold(), false)
	if hp <= 0.0: UI.text(self, c + Vector2(0, 5), "resting", 15, UI.BAD, 1, UI.bold())
