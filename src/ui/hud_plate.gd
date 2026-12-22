class_name HudPlate extends Pane
## The locked beast: a diamond level badge, its name, a thin health bar and how ready it is to bond.

const W := 272.0
const H := 122.0
var st := {}
var trail := 1.0
var _wait := 0.0
var _who := 0

func refresh(pl: Player, stone: String, view: Vector2, dt: float) -> void:
	if not is_instance_valid(pl.lock):
		visible = false
		_who = 0
		return
	var t: Beast = pl.lock
	var top := t.global_position + Vector3(0, t.model.height() + 0.35, 0)
	if pl.cam.is_position_behind(top):
		visible = false
		return
	var hp := t.hp_ratio()
	if _who != t.get_instance_id():
		_who = t.get_instance_id()
		trail = hp
		visible = true
		modulate.a = 0.0
		scale = Vector2(0.9, 0.9)
		var tw := create_tween().set_parallel()
		tw.tween_property(self, "modulate:a", 1.0, 0.18)
		tw.tween_property(self, "scale", Vector2.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	visible = true
	# the white trail holds a moment, then drains
	if hp >= trail:
		trail = hp
		_wait = 0.45
	else:
		_wait -= dt
		if _wait <= 0.0: trail = maxf(hp, trail - dt * 0.6)
	var s := pl.cam.unproject_position(top)
	var x := clampf(s.x - 108.0, 270.0, view.x - 360.0)
	var y := clampf(s.y - H - 4.0, 68.0, view.y - 340.0)
	position = Vector2(x, y).round()
	pivot_offset = Vector2(W * 0.4, H)
	var lv: int = t.data.level
	var mine: int = Game.P.level
	var danger := Color("#4f9e45") if lv <= mine + 3 else (Color("#cf9430") if lv <= mine + 10 else Color("#bd4034"))
	var state := {"name": t.def.name, "lv": lv, "hp": snappedf(hp, 0.005), "trail": snappedf(trail, 0.005), "els": t.def.elements,
		"rar": Rules.RARITY_COLOR[t.def.rarity], "danger": danger, "status": t.status.keys(), "echo": t.echo}
	if not t.echo:
		var ctx := Bonding.context(t, stone)
		var ch := Rules.bond_chance(t.data.id, lv, ctx)
		var known: bool = int(Game.P.fam.get(t.data.id, 0)) >= 2 or Game.P.caught.has(t.data.id)
		var ready: bool = known and ctx.condition and t.def.capture.condition_id != "none"
		state["chance"] = snappedf(ch, 0.01)
		state["word"] = Rules.chance_word(ch)
		state["ready"] = ready
		state["tip"] = t.def.capture.condition if known else "Its habits are still unknown to you."
		if t.bait_t > 0: state["eat"] = "Eating its favourite" if t.bait == "preferred" else "Eating"
	st = state
	show_state([state])

func _draw() -> void:
	if st.is_empty(): return
	UI.glow(self, Vector2(W * 0.48, 54), W * 0.78, 88, Color(0, 0.06, 0.05, 0.66))
	var c := Vector2(20, 26)
	UI.diamond(self, c, 23.0, Color(UI.DEEP, 0.7))
	UI.diamond(self, c, 21.0, st.danger, Color(1, 0.98, 0.92), 1.6)
	UI.diamond(self, c, 16.0, Color(0, 0, 0, 0), Color(1, 0.98, 0.92, 0.35), 1.0)
	UI.text(self, c + Vector2(0, 6), str(st.lv), 17, Color.WHITE, 1, UI.bold())
	var rare: Color = st.rar
	UI.text(self, Vector2(48, 13), "Level %d%s" % [st.lv, "  ·  Echo" if st.echo else ""], 13, UI.PARCH)
	var w := UI.text(self, Vector2(48, 34), st.name, 22, rare.lerp(Color.WHITE, 0.72), 0, UI.display())
	var x := 48.0 + w + 14.0
	for e in st.els:
		var col := DB.el_color(e)
		draw_circle(Vector2(x, 27), 9.5, Color(UI.DEEP, 0.85))
		draw_arc(Vector2(x, 27), 9.5, 0, TAU, 24, col, 1.3, true)
		UI.icon(self, "el:" + e, Vector2(x, 27), 13.0, col.lightened(0.4), false)
		x += 22.0
	UI.bar(self, Rect2(48, 40, 180, 7), st.hp, UI.HP, st.trail)
	var y := 62.0
	x = 48.0
	for k in st.status:
		var sc := Color(Beast.STATUS_COL[k])
		var label: String = k.capitalize()
		var sw := UI.width(label, 13, UI.bold()) + 27.0
		UI.plate(self, Rect2(x, y - 10, sw, 18), Color(UI.DEEP, 0.85), Color(sc, 0.8), 5.0)
		UI.icon(self, "st:" + k, Vector2(x + 11, y - 1), 13.0, sc.lightened(0.2), false)
		UI.text(self, Vector2(x + 20, y + 4), label, 13, sc.lightened(0.4), 0, UI.bold(), false)
		x += sw + 4.0
	if not st.status.is_empty(): y += 20.0
	if st.has("word"):
		var ch: float = st.chance
		var col := Color("#ff8f78").lerp(Color("#f4d67a"), clampf(ch * 4.0, 0, 1)).lerp(Color("#98f4bc"), clampf((ch - 0.25) * 4.0, 0, 1))
		var lit := clampf(ch / 0.55, 0.0, 1.0) * 5.0
		UI.icon(self, "bondstone", Vector2(53, y - 1), 14.0, UI.AIR.lightened(0.3))
		for i in 5:
			var p := Vector2(67 + i * 11, y - 1)
			var k := clampf(lit - i, 0.0, 1.0)
			UI.diamond(self, p, 5.0, Color(UI.DEEP, 0.8), Color(col, 0.55), 1.0)
			if k > 0.05: UI.diamond(self, p, 5.0 * k, col)
		UI.text(self, Vector2(124, y + 4), st.word, 14, col.lightened(0.2), 0, UI.bold())
		y += 19.0
		var tip: String = ("Ready. " if st.ready else "") + String(st.tip)
		if st.has("eat"): tip = st.eat + ". " + tip
		var lines := UI.wrap(tip, 236.0, 14)
		for i in mini(3, lines.size()):
			UI.text(self, Vector2(48, y + 3 + i * 16), lines[i] + ("…" if i == 2 and lines.size() > 3 else ""), 14, UI.GOOD if st.ready else Color(UI.PARCH, 0.95))
