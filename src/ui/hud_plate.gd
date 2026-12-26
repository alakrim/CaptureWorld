class_name HudPlate extends Pane
## The tag over the locked beast: a diamond level badge, its name, a thin health bar and its elements.
## It hangs above the head and never over it; with no room above, it steps to the side.

const H := 40.0
var st := {}
var trail := 1.0
var beside := Vector2.INF      # where the row of small faces begins, on a low screen
var _wait := 0.0
var _who := 0

func refresh(pl: Player, view: Vector2, dt: float) -> void:
	if not is_instance_valid(pl.lock):
		visible = false
		_who = 0
		return
	var t: Beast = pl.lock
	var top := t.global_position + Vector3(0, t.model.crown() + 0.25, 0)
	if pl.cam.is_position_behind(top):
		visible = false
		return
	var hp := t.hp_ratio()
	if _who != t.get_instance_id():
		_who = t.get_instance_id()
		trail = hp
		modulate.a = 0.0
		create_tween().tween_property(self, "modulate:a", 1.0, 0.16)
	visible = true
	# the white trail holds a moment, then drains
	if hp >= trail:
		trail = hp
		_wait = 0.45
	else:
		_wait -= dt
		if _wait <= 0.0: trail = maxf(hp, trail - dt * 0.6)
	var lv: int = t.data.level
	var mine: int = Game.P.level
	var danger := danger_color(lv, mine)
	var called: String = t.title if t.title != "" else t.def.name
	var state := {"name": called, "lv": lv, "hp": snappedf(hp, 0.005), "trail": snappedf(trail, 0.005), "els": t.def.elements,
		"rar": Rules.RARITY_COLOR[t.def.rarity], "danger": danger, "status": t.status.keys(), "echo": t.echo,
		# breath: a second line while it runs; once it is spent, what is left of the chance
		"winded": t.winded > 0.0, "breath": snappedf(t.winded / 5.5 if t.winded > 0.0 else (t.breath if t.state == "flee" else -1.0), 0.01)}
	var name_w := UI.width(called, 19, UI.display())
	var w: float = 44.0 + maxf(name_w + 6.0 + 20.0 * t.def.elements.size(), 120.0)
	var h := H + (18.0 if not t.status.is_empty() or t.winded > 0.0 else 0.0)
	state["w"] = w
	var here := (get_parent() as Control).get_global_transform().affine_inverse()      # the HUD stands clear of the notch
	var s := here * pl.cam.unproject_position(top)
	var at := Vector2(s.x - w * 0.5, s.y - h - 6.0)
	if at.y < 62.0:
		# no room above: stand beside the beast, clear of its width on screen
		var edge := here * pl.cam.unproject_position(t.mid() + pl.cam.global_basis.x * t.model.radius() * 1.15)
		var reach := absf(edge.x - (here * pl.cam.unproject_position(t.mid())).x) + 12.0
		at = Vector2(s.x + reach if s.x + reach + w < view.x - 12.0 else s.x - reach - w, 62.0)
	at.x = clampf(at.x, 8.0, view.x - w - 8.0)
	at.y = clampf(at.y, 62.0, view.y - 230.0)
	if at.x < 290.0 and at.y < 130.0: at.x = 290.0              # not over the Warden's own bars
	if at.x + w > view.x - 214.0 and at.y < 196.0: at.x = view.x - 214.0 - w      # nor over the chart and the satchel
	if at.x + w > beside.x and at.y + h > beside.y and at.y < beside.y + 48.0: at.x = beside.x - w
	position = at.round()
	size = Vector2(w, h)
	st = state
	show_state([state])

static func danger_color(lv: int, mine: int) -> Color:
	return Color("#4f9e45") if lv <= mine + 3 else (Color("#cf9430") if lv <= mine + 10 else Color("#bd4034"))

func _draw() -> void:
	if st.is_empty(): return
	var w: float = st.w
	UI.glow(self, Vector2(w * 0.55, 18), w * 0.72, 34, Color(0, 0.05, 0.04, 0.62))
	var c := Vector2(20, 18)
	UI.diamond(self, c, 19.0, Color(UI.DEEP, 0.75))
	UI.diamond(self, c, 17.0, st.danger, Color(1, 0.98, 0.92), 1.5)
	UI.text(self, c + Vector2(0, 6), str(st.lv), 16, Color.WHITE, 1, UI.bold())
	var rare: Color = st.rar
	if st.echo: UI.text(self, Vector2(42, -3), "Echo", 13, UI.BRASS.lightened(0.3), 0, UI.bold())
	var x := 42.0 + UI.text(self, Vector2(42, 19), st.name, 19, rare.lerp(Color.WHITE, 0.72), 0, UI.display()) + 15.0
	for e in st.els:
		var col := DB.el_color(e)
		UI.disc(self, Vector2(x, 13), 8.5, Color(UI.DEEP, 0.85))
		UI.ring(self, Vector2(x, 13), 8.5, col, true)
		UI.icon(self, "el:" + e, Vector2(x, 13), 12.0, col.lightened(0.4), false)
		x += 20.0
	UI.bar(self, Rect2(42, 26, w - 46.0, 7), st.hp, UI.HP, st.trail)
	x = 42.0
	var air: float = st.breath
	if air >= 0.0:
		var pale := Color("#bfe6ff")
		UI.block(self, Rect2(44, 36, w - 50.0, 2), Color(UI.DEEP, 0.75))
		UI.block(self, Rect2(44, 36, (w - 50.0) * clampf(air, 0.0, 1.0), 2), pale)
	if st.winded:
		# three short breaths and the word
		for i in 3: UI.arc(self, Vector2(x + 1.0 + i * 4.5, 46), 3.5 + i * 1.2, -0.9, 0.9, Color("#bfe6ff", 1.0 - i * 0.22), 1.4)
		x += 24.0 + UI.text(self, Vector2(x + 20.0, 51), "winded", 14, Color("#d8f0ff"), 0, UI.bold())
	for k in st.status:
		var sc := Color(Beast.STATUS_COL[k])
		UI.disc(self, Vector2(x + 8, 46), 8.5, Color(UI.DEEP, 0.9))
		UI.ring(self, Vector2(x + 8, 46), 8.5, Color(sc, 0.9), true)
		UI.icon(self, "st:" + k, Vector2(x + 8, 46), 12.0, sc.lightened(0.2), false)
		x += 20.0
