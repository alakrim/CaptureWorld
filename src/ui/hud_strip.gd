class_name HudStrip extends Pane
## A slim line at the foot of the screen, only while a bondstone is ready to be thrown: how likely the
## beast is to accept it, and what is known of its habits. A long habit opens on the "i".

const H := 34.0
const LINE := 18.0
var st := {}
var open := false
var more := Vector2.INF       # where the "i" is, in strip space, when there is more to read
var _who := 0

func refresh(pl: Player, stone: String, view: Vector2, right: float, left: float, bonding: bool) -> void:
	var t: Beast = pl.lock if is_instance_valid(pl.lock) else null
	var near := 20.0 + (4.0 if pl.riding else 0.0)
	if t == null or t.echo or bonding or Game.count(stone) < 1 or t.global_position.distance_to(pl.global_position) > near or t.global_position.y - pl.global_position.y > 9.0:
		visible = false
		_who = 0
		more = Vector2.INF
		return
	if _who != t.get_instance_id():
		_who = t.get_instance_id()
		open = false
		modulate.a = 0.0
		create_tween().tween_property(self, "modulate:a", 1.0, 0.18)
	visible = true
	var ctx := Bonding.context(t, stone)
	var ch := Rules.bond_chance(t.data.id, t.data.level, ctx)
	var known: bool = int(Game.P.fam.get(t.data.id, 0)) >= 2 or Game.P.caught.has(t.data.id)
	var ready: bool = known and ctx.condition and t.def.capture.condition_id != "none"
	var tip: String = ("Ready. " if ready else "") + (String(t.def.capture.condition) if known else "Its habits are still unknown to you.")
	if t.winded > 0.0: tip = "Winded, easier to hold. " + tip
	elif t.stagger > 0.0: tip = "Off balance, easier to hold. " + tip
	if t.bait_t > 0: tip = ("Eating its favourite. " if t.bait == "preferred" else "Eating. ") + tip
	var word := Rules.chance_word(ch)
	var head := 116.0 + UI.width(word, 15, UI.bold())          # stone, five diamonds and the word
	var room := minf(470.0, right - 300.0)
	var w := minf(room, head + UI.width(tip, 14) + 22.0)
	var lines := PackedStringArray([tip])
	if head + UI.width(tip, 14) + 16.0 > room: lines = UI.wrap(tip, w - head - 48.0, 14)
	if lines.size() < 2: open = false
	var full := UI.wrap(tip, w - 40.0, 14)
	var h := H + (LINE * full.size() + 4.0 if open else 0.0)
	more = Vector2(w - 16.0, h - 17.0) if lines.size() > 1 else Vector2.INF
	position = Vector2(clampf((view.x - w) * 0.5, left, (view.x - 8.0 if left > 8.0 else right) - w), view.y - h - 12.0).round()
	size = Vector2(w, h)
	st = {"chance": snappedf(ch, 0.01), "word": word, "head": head, "line": lines[0] + ("…" if lines.size() > 1 else ""), "full": full, "ready": ready, "open": open, "w": w, "h": h}
	show_state([st])

func _draw() -> void:
	if st.is_empty(): return
	var w: float = st.w
	var h: float = st.h
	UI.glow(self, Vector2(w * 0.5, h * 0.5 + 3), w * 0.56, h, Color(0, 0.04, 0.02, 0.4))
	UI.plate(self, Rect2(0, 0, w, h), Color(UI.INK, 0.9 if st.open else 0.74), Color(UI.BRASS, 0.45), 9.0)
	var y := h - 17.0
	var ch: float = st.chance
	var col := Color("#ff8f78").lerp(Color("#f4d67a"), clampf(ch * 4.0, 0, 1)).lerp(Color("#98f4bc"), clampf((ch - 0.25) * 4.0, 0, 1))
	var lit := clampf(ch / 0.55, 0.0, 1.0) * 5.0
	UI.icon(self, "bondstone", Vector2(18, y), 15.0, UI.AIR.lightened(0.3))
	for i in 5:
		var p := Vector2(36 + i * 12, y)
		var k := clampf(lit - i, 0.0, 1.0)
		UI.diamond(self, p, 5.0, Color(UI.DEEP, 0.8), Color(col, 0.55), 1.0)
		if k > 0.05: UI.diamond(self, p, 5.0 * k, col)
	UI.text(self, Vector2(98, y + 5), st.word, 15, col.lightened(0.2), 0, UI.bold())
	draw_line(Vector2(st.head - 9.0, y - 9), Vector2(st.head - 9.0, y + 9), Color(UI.BRASS, 0.5), 1.0)
	var colour: Color = UI.GOOD if st.ready else UI.PARCH
	if st.open:
		for i in st.full.size(): UI.text(self, Vector2(16, 19 + i * LINE), st.full[i], 14, colour)
	else: UI.text(self, Vector2(st.head, y + 5), st.line, 14, colour)
	if more.is_finite():
		UI.diamond(self, more, 10.0, Color(UI.BRASS, 0.95) if st.open else Color(UI.DEEP, 0.95), UI.BRASS)
		UI.text(self, more + Vector2(0, 5), "i", 15, UI.DEEP if st.open else UI.CREAM, 1, UI.bold(), false)
