class_name HudStatus extends Pane
## Top left: the Warden's level, health, stamina and food, then where and when you are.
## While all is well it draws in to a small diamond and three threads, and steps back when nothing changes.

const REST := 5.0             # seconds without change before it steps back
var st := []
var calm := false
var _seen := []
var _still := 0.0

func refresh(main: Node, pl: Player, war: bool, dt: float) -> void:
	var P: Dictionary = Game.P
	var weather := Game.weather_in(Game.biome)
	var mins := int(P.clock * 1440.0)
	var hazard := ""
	if pl.exposure > 0.02: hazard = main.hazard()
	st = [String(P.name), int(P.level), snappedf(P.hp / Game.max_hp(), 0.005), snappedf(P.stamina / 100.0, 0.01), snappedf(P.food / 100.0, 0.01),
		snappedf(float(P.xp) / Rules.warden_xp_for(P.level), 0.01), _place(pl), int(P.day), mins, weather, snappedf(pl.exposure, 0.02), hazard, Game.is_night()]
	calm = not war and P.hp > Game.max_hp() - 0.5 and pl.exposure <= 0.02
	var now := [st[1], snappedf(st[2], 0.02), snappedf(st[3], 0.05), snappedf(st[4], 0.1), st[5], calm]
	_still = 0.0 if now != _seen else _still + dt
	_seen = now
	var want := 0.35 if calm and _still > REST else 1.0
	modulate.a = move_toward(modulate.a, want, dt * (8.0 if want > modulate.a else 1.1))
	show_state([calm, st[1], st[2], st[3], st[4], st[5]] if calm else st)

func _diamond(c: Vector2, r: float, font: int) -> void:
	UI.diamond(self, c, r, Color(UI.INK, 0.92), Color(UI.BRASS, 0.6), 1.4)
	var xp: float = st[5]
	var k := r - 4.5
	var corners := [Vector2(0, -k), Vector2(k, 0), Vector2(0, k), Vector2(-k, 0), Vector2(0, -k)]
	var left := xp * 4.0
	for i in 4:
		if left <= 0.0: break
		draw_line(c + corners[i], c + corners[i].lerp(corners[i + 1], minf(1.0, left)), UI.AIR, 2.4, true)
		left -= 1.0
	UI.text(self, c + Vector2(0, font * 0.36), str(st[1]), font, UI.CREAM, 1, UI.display(), false)

func _draw() -> void:
	if st.is_empty(): return
	if calm:
		UI.glow(self, Vector2(70, 30), 116, 36, Color(0, 0.06, 0.04, 0.42))
		_diamond(Vector2(26, 30), 22.0, 19)
		UI.bar(self, Rect2(54, 20, 96, 6), st[2], UI.HP)
		UI.bar(self, Rect2(54, 30, 76, 4), st[3], UI.STAMINA)
		UI.bar(self, Rect2(54, 38, 58, 4), st[4], UI.FOOD)
		return
	UI.glow(self, Vector2(90, 40), 240, 104, Color(0, 0.06, 0.04, 0.46))
	UI.glow(self, Vector2(104, 88), 186, 26, Color(0, 0.05, 0.04, 0.5))
	# level badge; experience runs round its edge
	_diamond(Vector2(31, 41), 31.0, 25)
	UI.text(self, Vector2(70, 25), st[0], 22, UI.CREAM, 0, UI.display())
	UI.icon(self, "heart", Vector2(74, 39), 14, UI.HP.lightened(0.15))
	UI.bar(self, Rect2(85, 34.5, 170, 9), st[2], UI.HP)
	UI.icon(self, "stamina", Vector2(74, 52.5), 14, UI.STAMINA)
	UI.bar(self, Rect2(85, 50, 134, 5), st[3], UI.STAMINA)
	UI.icon(self, "food", Vector2(74, 64), 14, UI.FOOD)
	UI.bar(self, Rect2(85, 61.5, 104, 5), st[4], UI.FOOD)
	# place, time and sky
	var weather: String = st[9]
	var night: bool = st[12]
	var sky := "wx:clear"
	if weather == "clear": sky = "wx:night" if night else "wx:clear"
	elif UI.has_icon("wx:" + weather): sky = "wx:" + weather
	UI.icon(self, sky, Vector2(14, 88), 20, Color("#ffe6a0") if sky == "wx:clear" else Color("#dbe9ff"))
	var mins: int = st[8]
	var place := "%s  ·  Day %d  ·  %02d:%02d" % [st[6], st[7], mins / 60, mins % 60]
	UI.text(self, Vector2(29, 93), place, 15, UI.CREAM)
	if st[10] > 0.02:
		UI.bar(self, Rect2(6, 104, 96, 5), st[10], Color("#ff9a50"))
		UI.text(self, Vector2(110, 111), st[11], 14, Color("#ffc89a"), 0, UI.bold())

func _place(pl: Player) -> String:
	if not Rooms.here.is_empty(): return str(Rooms.here.name)
	if Game.indoors: return str(Caves.at(pl.global_position.x, pl.global_position.z).get("name", ""))
	return str(DB.biomes[Game.biome].name)
