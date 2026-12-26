class_name HudStrip extends Pane
## A small plate at the foot of the screen, only while a bondstone is ready to be thrown: how likely the
## beast is to accept it and, why: one thing in words, the rest as small marks. Its habit opens on the "i".

const H := 64.0
const LINE := 20.0
const MARK := 32.0            # room for one small mark
var st := {}
var open := false
var more := Vector2.INF       # where the "i" is, in strip space, when there is more to read
var _who := 0
var _next := 0.0
var _was := []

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
	var fresh := not visible; visible = true
	# the odds and the reasons for them ten times a second; at once when something about the plate itself is new
	var now := [_who, stone, open, view, right, left]; _next -= get_process_delta_time()
	if not fresh and _next > 0.0 and now == _was: return
	_next = 0.1; _was = now
	var ctx := Bonding.context(t, stone)
	var ch := Rules.bond_chance(t.data.id, t.data.level, ctx)
	var known: bool = ctx.known
	var ready: bool = known and ctx.condition and t.def.capture.condition_id != "none"
	var habit: String = String(t.def.capture.condition) if known else "Its habits are still unknown to you."
	var word := Rules.chance_word(ch)
	var head := 110.0 + UI.width(word, 17, UI.bold())          # stone, five diamonds and the word
	var room := minf(520.0, right - left)      # between the walking thumb and the buttons
	# one thing in words, the next thing to do about it; the other reasons stay small marks
	var reasons := Rules.bond_reasons(t.data.id, t.data.level, ctx)
	var first: Array = reasons.filter(func(r): return not r.good and r.help != "")
	if first.is_empty(): first = reasons
	var tags := []
	var marks := []
	var tags_w := 0.0
	if not first.is_empty():
		var r: Dictionary = first[0]
		var said: String = r.text if r.good else (String(r.help).trim_suffix(".") if r.help != "" else r.text)
		var tw := UI.width(said, 16, UI.bold()) + 36.0
		tags.append([r.good, r.icon, said, tw])
		tags_w = tw + 6.0
		for q in reasons:
			if q != r and marks.size() < 3 and tags_w + MARK < room - 16.0:
				marks.append([q.good, q.icon])
				tags_w += MARK
	var w := maxf(head + 40.0, tags_w + 14.0)
	var full := UI.wrap(habit, w - 40.0, 16)
	var h := H + (LINE * full.size() + 4.0 if open else 0.0)
	more = Vector2(w - 18.0, h - 17.0)
	position = Vector2(clampf((view.x - w) * 0.5, left, right - w), view.y - h - 12.0).round()
	size = Vector2(w, h)
	st = {"chance": snappedf(ch, 0.01), "word": word, "tags": tags, "marks": marks, "full": full, "ready": ready, "open": open, "w": w, "h": h}
	show_state([st])

# The habit sentence (when opened), the reasons in the middle, the odds at the foot.
func _draw() -> void:
	if st.is_empty(): return
	var w: float = st.w
	var h: float = st.h
	UI.glow(self, Vector2(w * 0.5, h * 0.5 + 3), w * 0.56, h, Color(0, 0.04, 0.02, 0.4))
	UI.plate(self, Rect2(0, 0, w, h), Color(UI.INK, 0.9 if st.open else 0.78), Color(UI.BRASS, 0.45), 9.0)
	var y := h - 17.0
	var ch: float = st.chance
	var col := Color("#ff8f78").lerp(Color("#f4d67a"), clampf(ch * 4.0, 0, 1)).lerp(Color("#98f4bc"), clampf((ch - 0.25) * 4.0, 0, 1))
	var lit := clampf(ch / 0.55, 0.0, 1.0) * 5.0
	UI.icon(self, "bondstone", Vector2(18, y), 16.0, UI.AIR.lightened(0.3))
	for i in 5:
		var p := Vector2(36 + i * 12, y)
		var k := clampf(lit - i, 0.0, 1.0)
		UI.diamond(self, p, 5.0, Color(UI.DEEP, 0.8), Color(col, 0.55), 1.0)
		if k > 0.05: UI.diamond(self, p, 5.0 * k, col)
	UI.text(self, Vector2(98, y + 6), st.word, 17, col.lightened(0.2), 0, UI.bold())
	var x := 8.0
	var row := h - H + 19.0
	for t in st.tags:
		var good: bool = t[0]
		var tc: Color = Color("#7fe0a0") if good else Color("#ff9079")
		UI.plate(self, Rect2(x, row - 14.0, t[3], 27.0), Color(tc.darkened(0.72), 0.95), Color(tc, 0.8), 8.0)
		UI.icon(self, t[1], Vector2(x + 15.0, row - 0.5), 17.0, tc.lightened(0.25), false)
		UI.text(self, Vector2(x + 27.0, row + 5.0), t[2], 16, tc.lightened(0.55), 0, UI.bold(), false)
		x += t[3] + 6.0
	for m in st.marks:
		# a shape as well as a colour: the good ones sit in a disc, the ones against in a diamond
		var mc: Color = Color("#7fe0a0") if m[0] else Color("#ff9079")
		var at := Vector2(x + 13.0, row - 0.5)
		if m[0]:
			UI.disc(self, at, 12.0, Color(mc.darkened(0.72), 0.95))
			UI.ring(self, at, 12.0, Color(mc, 0.85), true)
		else: UI.diamond(self, at, 14.0, Color(mc.darkened(0.72), 0.95), Color(mc, 0.85), 1.4)
		UI.icon(self, m[1], at, 14.0, mc.lightened(0.3), false)
		x += MARK
	if st.open:
		var colour: Color = UI.GOOD if st.ready else UI.PARCH
		for i in st.full.size(): UI.text(self, Vector2(16, 20 + i * LINE), st.full[i], 16, colour)
	UI.diamond(self, more, 10.0, Color(UI.BRASS, 0.95) if st.open else Color(UI.DEEP, 0.95), UI.BRASS)
	UI.text(self, more + Vector2(0, 5), "i", 15, UI.DEEP if st.open else UI.CREAM, 1, UI.bold(), false)
