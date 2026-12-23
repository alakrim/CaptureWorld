class_name HudSky extends Pane
## The hour and the weather in small, for the calm: many beasts keep to both.

var st := []

func refresh(on: bool) -> void:
	visible = on
	if not on: return
	var mins := int(Game.P.clock * 1440.0) / 10 * 10
	st = [mins, Game.weather_in(Game.biome), Game.is_night()]
	show_state(st)

## The picture for a weather, by day or night.
static func icon_of(weather: String, night: bool) -> String:
	if weather == "clear": return "wx:night" if night else "wx:clear"
	return "wx:" + weather if UI.has_icon("wx:" + weather) else "wx:clear"

func _draw() -> void:
	if st.is_empty(): return
	UI.glow(self, Vector2(46, 11), 68, 17, Color(0, 0.06, 0.04, 0.4))
	var sky := icon_of(st[1], st[2])
	UI.icon(self, sky, Vector2(12, 11), 19, Color("#ffe6a0", 0.95) if sky == "wx:clear" else Color("#dbe9ff", 0.95))
	UI.text(self, Vector2(27, 17), "%02d:%02d" % [int(st[0]) / 60, int(st[0]) % 60], 17, Color(UI.CREAM, 0.95), 0, UI.bold())
