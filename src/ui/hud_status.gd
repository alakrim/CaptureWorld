class_name HudStatus extends Pane
## Top left: the Warden's level, health, stamina and food, then where and when you are.

var st := []

func refresh(main: Node, pl: Player) -> void:
	var P: Dictionary = Game.P
	var weather := Game.weather_in(Game.biome)
	var mins := int(P.clock * 1440.0)
	var hazard := ""
	if pl.exposure > 0.02: hazard = main.hazard()
	st = [String(P.name), int(P.level), snappedf(P.hp / Game.max_hp(), 0.005), snappedf(P.stamina / 100.0, 0.01), snappedf(P.food / 100.0, 0.01),
		snappedf(float(P.xp) / Rules.warden_xp_for(P.level), 0.01), String(Game.biome), int(P.day), mins, weather, snappedf(pl.exposure, 0.02), hazard, Game.is_night()]
	show_state(st)

func _draw() -> void:
	if st.is_empty(): return
	UI.glow(self, Vector2(90, 40), 240, 104, Color(0, 0.06, 0.04, 0.46))
	UI.glow(self, Vector2(104, 88), 186, 26, Color(0, 0.05, 0.04, 0.5))
	# level badge; experience runs round its edge
	var c := Vector2(31, 41)
	UI.diamond(self, c, 31.0, Color(UI.INK, 0.92), Color(UI.BRASS, 0.6), 1.4)
	var xp: float = st[5]
	var corners := [Vector2(0, -26.5), Vector2(26.5, 0), Vector2(0, 26.5), Vector2(-26.5, 0), Vector2(0, -26.5)]
	var left := xp * 4.0
	for i in 4:
		if left <= 0.0: break
		draw_line(c + corners[i], c + corners[i].lerp(corners[i + 1], minf(1.0, left)), UI.AIR, 2.6, true)
		left -= 1.0
	UI.text(self, c + Vector2(0, 9), str(st[1]), 25, UI.CREAM, 1, UI.display(), false)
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
	var place := "%s  ·  Day %d  ·  %02d:%02d" % [DB.biomes[st[6]].name, st[7], mins / 60, mins % 60]
	UI.text(self, Vector2(29, 93), place, 15, UI.CREAM)
	if st[10] > 0.02:
		UI.bar(self, Rect2(6, 104, 96, 5), st[10], Color("#ff9a50"))
		UI.text(self, Vector2(110, 111), st[11], 14, Color("#ffc89a"), 0, UI.bold())
