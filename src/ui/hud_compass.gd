class_name HudCompass extends Pane
## A hairline at the top of the screen with letters, ticks and places to go, after the style picture.

const HALF := 230.0          # line reaches this far either side
const SPAN := 1.25           # radians of the world shown on each side
var head := 0.0
var marks := []              # [bearing, metres, colour, icon]
var locked := false          # distances step aside for the target plate
var _first := true

func refresh(main: Node, pl: Player, dt: float) -> void:
	var want := wrapf(-pl.cam_yaw, -PI, PI)
	head = want if _first else lerp_angle(head, want, minf(1.0, dt * 16.0))
	_first = false
	marks = []
	locked = is_instance_valid(pl.lock)
	for m in main.markers():
		var v: Vector3 = m[0] - pl.global_position
		var c: Color = m[1]
		var ic := "pin" if c.is_equal_approx(MenuMap.WAY) else "talk" if c.is_equal_approx(Color("#c8f0a0")) else ("campfire" if c.is_equal_approx(Color("#ffd070")) else "altar")
		marks.append([atan2(v.x, -v.z), int(v.length()), c, ic])
	if locked:
		var v2: Vector3 = pl.lock.global_position - pl.global_position
		marks.append([atan2(v2.x, -v2.z), -1, UI.HP, "paw"])
	var shown := marks.map(func(m): return [snappedf(wrapf(m[0] - head, -PI, PI), 0.006), m[1], m[3]])
	show_state([snappedf(head, 0.004), shown, locked])

func _x(a: float) -> float:
	return wrapf(a - head, -PI, PI) / SPAN * HALF

func _fade(x: float) -> float:
	return clampf((HALF - absf(x)) / (HALF * 0.35), 0.0, 1.0)

# Shapes first (all from the one sheet), then the pictures, then the writing: three runs for the renderer.
func _draw() -> void:
	var c := Vector2(size.x * 0.5, 34)
	var line := Color(1, 0.98, 0.92, 0.85)
	var text: Array = []
	var icons: Array = []
	UI.glow(self, c + Vector2(0, -4), HALF * 1.25, 34, Color(0, 0.08, 0.1, 0.4))
	for side in [-1.0, 1.0]:
		UI.block(self, Rect2(c.x + minf(0.0, side * HALF * 0.55), c.y - 0.65, HALF * 0.55, 1.3), line)
		UI.fade_line(self, c + Vector2(side * HALF * 0.55, 0), side * HALF * 0.45, line)
	for i in 24:
		var x := _x(i * TAU / 24.0)
		var a := _fade(x)
		if a <= 0.0: continue
		if i % 3 != 0: UI.block(self, Rect2(c.x + x - 0.6, c.y - 3, 1.2, 6), Color(1, 0.98, 0.92, 0.55 * a))
	var names := ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
	for i in 8:
		var x := _x(i * PI / 4.0)
		var a := _fade(x)
		if a <= 0.0: continue
		if i % 2 == 0: text.append([c + Vector2(x, -8), names[i], 18, Color(UI.BRASS.lightened(0.45) if i == 0 else UI.CREAM, a), UI.display()])
		else: text.append([c + Vector2(x, -8), names[i], 13, Color(UI.PARCH, 0.8 * a), UI.body()])
	UI.gem(self, c, 5.5, Color(1, 0.98, 0.92), Color(UI.DEEP, 0.5))
	for m in marks:
		var x := _x(m[0])
		var edge := absf(x) > HALF * 0.92
		if edge and m[1] < 0: continue
		x = clampf(x, -HALF * 0.92, HALF * 0.92)
		var a := 0.55 if edge else 1.0
		var at := c + Vector2(x, 15)
		UI.gem(self, at, 11.0, Color(UI.INK, 0.85 * a), Color(m[2], a))
		icons.append([m[3], at, Color(m[2], a)])
		if m[1] >= 0 and not locked: text.append([at + Vector2(0, 24), "%d m" % m[1], 13, Color(UI.CREAM, a), UI.bold()])
	for p in icons: UI.icon(self, p[0], p[1], 12.0, p[2], false)
	UI.labels(self, text)
