class_name HudBanner extends Control
## The big moments, one at a time: a title between two opening hairlines.

const TIME := 3.2
var queue: Array = []        # {title, over, icon, color, portrait}
var cur := {}
var tex: Texture2D
var _t := 0.0

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func push(title: String, over := "", icon := "", color := UI.BRASS, portrait := "") -> Dictionary:
	var b := {"title": title, "over": over, "icon": icon, "color": color, "portrait": portrait}
	if queue.size() < 6: queue.append(b)
	return b

## `hold` keeps new banners waiting while something else owns the centre of the screen.
func refresh(dt: float, hold: bool) -> void:
	if cur.is_empty():
		if hold or queue.is_empty(): return
		visible = true
		cur = queue.pop_front()
		tex = DB.icon(cur.portrait) if cur.portrait != "" else null
		_t = 0.0
	_t += dt * (1.6 if not queue.is_empty() else 1.0)
	if _t >= TIME:
		cur = {}
		visible = false
		queue_redraw()
		return
	visible = not hold
	if _t < 0.7 or _t > TIME - 0.6: queue_redraw()

func _draw() -> void:
	if cur.is_empty(): return
	var inn := 1.0 - pow(1.0 - clampf(_t / 0.45, 0.0, 1.0), 3.0)
	var out := clampf((TIME - _t) / 0.45, 0.0, 1.0)
	var a := minf(inn, out)
	var c := Vector2(size.x * 0.5, size.y * 0.24).round()
	var col: Color = cur.color
	# on a phone it is smaller and higher, so the place it names can still be seen under it
	if size.y < 640.0:
		c.y = roundf(size.y * 0.2)
		draw_set_transform(c * 0.25, 0.0, Vector2(0.75, 0.75))
	var w := maxf(UI.width(cur.title, 40, UI.display()), 200.0)
	UI.glow(self, c + Vector2(0, -4), w * 0.95 + 80.0, 86.0, Color(0, 0.05, 0.04, 0.62 * a))
	var half := (w * 0.5 + 90.0) * inn
	UI.rule(self, c + Vector2(0, 17), half, Color(col.lightened(0.25), a), 5.0)
	var rise := (1.0 - inn) * 10.0
	UI.text(self, c + Vector2(0, 4 + rise), cur.title, 40, Color(UI.CREAM, a), 1, UI.display())
	if cur.over != "": UI.text(self, c + Vector2(0, 40 - rise), cur.over.to_upper(), 15, Color(col.lightened(0.35), a), 1, UI.bold())
	var m := c + Vector2(0, -62)
	if tex:
		UI.glow(self, m, 56, 56, Color(col, 0.7 * a))
		UI.diamond(self, m, 38.0 * inn, Color(UI.INK, 0.92 * a), Color(col.lightened(0.3), a), 1.6)
		draw_texture_rect(tex, Rect2(m - Vector2(34, 36), Vector2(68, 68)), false, Color(1, 1, 1, a))
	elif cur.icon != "":
		UI.glow(self, m + Vector2(0, 8), 40, 40, Color(col, 0.6 * a))
		UI.diamond(self, m + Vector2(0, 8), 21.0 * inn, Color(UI.INK, 0.9 * a), Color(col.lightened(0.3), a), 1.4)
		UI.icon(self, cur.icon, m + Vector2(0, 8), 22.0 * inn, Color(col.lightened(0.5), a), false)
