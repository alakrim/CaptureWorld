class_name HudCompanion extends HudButton
## The companion's portrait: health ring, bond ring and a ribbon with its name.

const R := 46.0
var tex: Texture2D           # held here, a texture dropped after drawing renders white
var _was := 1.0              # health last seen
var _fill := -1.0            # a rested beast's ring fills up again; below zero when not filling
var _wait := 0.0

# A beast that cannot go on sleeps: dimmed, small marks drifting up. Rest brings the ring round again.
func refresh(state: Dictionary, dt: float) -> void:
	var hp: float = state.get("hp", _was)
	if _was <= 0.0 and hp > 0.0:
		_fill = 0.0
		_wait = 0.6      # the screen is still dark from the night by the fire
	_was = hp
	if _fill >= 0.0:
		if _wait > 0.0: _wait -= dt
		else: _fill += dt / 1.4
		if _fill >= hp: _fill = -1.0
		else: state["hp"] = snappedf(maxf(_fill, 0.01), 0.01)
	if hp <= 0.0: state["doze"] = int(Time.get_ticks_msec() / 90) % 32
	super(state, dt)

func _draw() -> void:
	var c := size * 0.5
	if not st.has("name"): return
	var el: Color = st.tint
	var hp: float = st.hp
	# in runs for the renderer: what lies under the face, the face, then every other shape from the
	# sheet, the health arc, and last the pictures and the writing
	UI.glow(self, c + Vector2(0, 4), r * 1.5, r * 1.5, Color(0, 0.04, 0.02, 0.5))
	if st.on: UI.glow(self, c, r * 1.7, r * 1.7, Color(1.0, 0.82, 0.4, 0.55))
	if _glow > 0.0: UI.glow(self, c, r * 1.8, r * 1.8, Color(UI.CREAM, 0.6 * _glow))
	UI.disc(self, c, R - 3.0, Color(el.darkened(0.55), 0.95))
	UI.glow(self, c + Vector2(0, 4), R, R, Color(el.lightened(0.35), 0.6))
	if tex:
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for i in 40:
			var d := Vector2.from_angle(i * TAU / 40.0)
			pts.append(c + d * (R - 4.0))
			uvs.append(Vector2(0.5, 0.5) + d * 0.47)
		draw_colored_polygon(pts, Color.WHITE if hp > 0.0 else Color(0.28, 0.33, 0.38), uvs, tex)
	UI.ring(self, c, R - 3.5, Color(UI.DEEP, 0.55))
	UI.ring(self, c, R + 0.5, Color(UI.DEEP, 0.75), true)
	# the ribbon under it: two half diamonds and a bar, edged above and below
	var w := maxf(72.0, UI.width(st.name, 17, UI.display()) + 14.0)
	var at := c + Vector2(0, R + 7.0)
	var lv := c + Vector2(R * 0.74, R * 0.56)
	if hp > 0.0:
		var hc := UI.AIR if hp > 0.5 else (UI.STAMINA if hp > 0.22 else UI.HP)
		draw_arc(c, R + 0.5, -PI / 2, -PI / 2 + TAU * hp, 48, hc, 4.0, true)
	UI.hair_ring(self, c, R + 4.0, UI.BRASS if st.on else Color(UI.BRASS, 0.6))
	for side in [-1.0, 1.0]:
		UI.gem(self, at + Vector2(side * w * 0.5, 0), 11.5, Color(UI.INK, 0.94), Color(UI.BRASS, 0.6))
	UI.block(self, Rect2(at.x - w * 0.5, at.y - 11.5, w, 23.0), Color(UI.INK, 0.94))
	for side in [-12.1, 10.9]: UI.block(self, Rect2(at.x - w * 0.5, at.y + side, w, 1.2), Color(UI.BRASS, 0.6))
	# bond: a small rose thread under the name
	UI.block(self, Rect2(at.x - 24.5, at.y + 14.5, 59, 7), Color(UI.DEEP, 0.72))
	var bond := clampf(st.bond, 0.0, 1.0)
	if bond > 0.001: UI.block(self, Rect2(at.x - 23, at.y + 16, 56.0 * bond, 4), UI.BOND.lightened(0.12))
	UI.gem(self, lv, 13.0, Color(UI.INK, 0.96), UI.BRASS)
	var at_best: String = st.get("trait", "")
	if at_best != "":        # one quiet mark while its trait is at work
		var spot := c + Vector2(-R * 0.74, -R * 0.62)
		UI.gem(self, spot, 11.0, Color(UI.INK, 0.94), Color(UI.BRASS, 0.75))
		UI.icon(self, at_best, spot, 14.0, UI.BRASS.lightened(0.45), false)
	var next: float = st.get("next", -1.0)
	if next >= 0.0: draw_arc(c, R + 6.0 + next * 9.0, 0, TAU, 64, Color(1.0, 0.88, 0.5, 1.0 - next * 0.8), 3.0 - next * 1.5, true)
	UI.icon(self, "heart", at + Vector2(-32, 18), 10.0, UI.BOND)
	UI.text(self, at + Vector2(0, 6), st.name, 17, UI.CREAM, 1, UI.display())
	UI.text(self, lv + Vector2(0, 5), str(st.level), 13, UI.CREAM, 1, UI.bold(), false)
	if hp <= 0.0:
		# three small z's, one after another, up and away from its head
		for i in 3:
			var u := fposmod(float(st.get("doze", 0)) / 32.0 + i / 3.0, 1.0)
			var at_z := c + Vector2(2.0 + u * 26.0 + sin(u * TAU) * 3.0, 4.0 - u * 46.0)
			var s := 4.0 + u * 5.0
			var q := PackedVector2Array([at_z + Vector2(-s, -s) * 0.6, at_z + Vector2(s, -s) * 0.6, at_z + Vector2(-s, s) * 0.6, at_z + Vector2(s, s) * 0.6])
			var fade := smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.7, 1.0, u))
			draw_polyline(q, Color(0, 0.03, 0.05, 0.7 * fade), 4.5, true)
			draw_polyline(q, Color(0.85, 0.94, 1.0, fade), 2.0, true)
