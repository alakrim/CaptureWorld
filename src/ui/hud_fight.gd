class_name HudFight extends Control
## The words and pointers of a fight: the name of each blow as it winds up, and an arrow at the edge of
## the screen for any attacker out of sight.

var pl: Player
var plate: Control
var _t := 0.0
var _taken: Array = []      # what already stands on screen: the foe's plate and the tags drawn

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)

func _process(dt: float) -> void:
	_t += dt
	queue_redraw()

func _draw() -> void:
	if pl == null or not is_instance_valid(pl): return
	var cam := pl.cam
	_taken = [Rect2(plate.position, plate.size)] if plate.visible else []
	var foes := CombatMarks.attackers(pl)
	var seen := Rect2(Vector2(24, 40), size - Vector2(48, 80))
	for b in foes:
		var p := _on_screen(b.mid())
		if cam.is_position_behind(b.mid()) or not seen.has_point(p): _arrow(b)
		else: _cast(b, Color("#8c2a1e"), Color("#ff9a80"))
	var c: Beast = pl.companion
	if c != null and is_instance_valid(c) and not c.dead and (pl.lock != null or not foes.is_empty()):
		if not cam.is_position_behind(c.mid()): _cast(c, UI.INK, Color("#b8f4e4"))

## A place in the world, in this picture's own measure (the HUD stands clear of the notch).
func _on_screen(at: Vector3) -> Vector2: return get_global_transform().affine_inverse() * pl.cam.unproject_position(at)

func _cast(b: Beast, fill: Color, rim: Color) -> void:
	if b._cast <= 0.0 or b.cast_move == "": return
	var m: Dictionary = DB.moves[b.cast_move]
	var at := _on_screen(b.global_position + Vector3(0, b.model.crown() + 0.25, 0))
	at.y -= 18.0
	if plate.visible and b == pl.lock: at = Vector2(plate.position.x + plate.size.x * 0.5, plate.position.y - 17.0)
	var px := 19 if b.kind == Beast.WILD else 16; var w := UI.width(m.name, px, UI.display()) + 44.0
	at = at.clamp(Vector2(w * 0.5 + 8.0, 76), size - Vector2(w * 0.5 + 8.0, 250))
	var r := Rect2(at - Vector2(w * 0.5, 13), Vector2(w, 26))
	for other in _taken:      # never one tag across another, or across the foe's name
		if r.intersects(other): r.position.y = other.position.y - r.size.y - 7.0; at.y = r.position.y + 13.0
	_taken.append(r)
	UI.plate(self, r, Color(fill, 0.93), Color(rim, 0.9), 9.0)
	UI.icon(self, "el:" + m.element, Vector2(r.position.x + 15, at.y), 15.0, rim, false)
	UI.text(self, Vector2(at.x + 9, at.y + 5), m.name, px, UI.CREAM, 1, UI.display())
	var k := 1.0 - clampf(b._cast / maxf(0.05, float(m.windup)), 0.0, 1.0)
	draw_rect(Rect2(r.position.x + 9, r.end.y + 2, (w - 18) * k, 3), rim)

func _arrow(b: Beast) -> void:
	var v := pl.cam.global_transform.affine_inverse() * b.mid()
	var d := Vector2(v.x, v.z)
	if d.length() < 0.01: d = Vector2.DOWN
	d = d.normalized()
	var half := size * 0.5 - Vector2(54, 92)
	var k := minf(half.x / maxf(absf(d.x), 0.001), half.y / maxf(absf(d.y), 0.001))
	var at := size * 0.5 + d * k
	# clear of the buttons in the lower right corner and of the Warden's bars
	var lefty := Game.lefty()
	if (at.x < 330.0 if lefty else at.x > size.x - 330.0) and at.y > size.y - 320.0:
		if d.y > 0.7: at.x = 330.0 if lefty else size.x - 330.0
		else: at.y = size.y - 320.0
	var casting: bool = b._cast > 0.0
	var pulse := 1.0 + (0.14 * sin(_t * 14.0) if casting else 0.0)
	var col := Color("#ff5a40")
	UI.glow(self, at, 44 * pulse, 44 * pulse, Color(col, 0.4 if casting else 0.22))
	var side := Vector2(-d.y, d.x)
	draw_colored_polygon(PackedVector2Array([at + d * 36 * pulse, at + d * 18 * pulse + side * 11, at + d * 18 * pulse - side * 11]), col)
	UI.diamond(self, at, 17.0 * pulse, Color(UI.DEEP, 0.92), col, 2.0)
	if casting: UI.text(self, at + Vector2(0, 7), "!", 20, Color("#ffd0c0"), 1, UI.bold())
	else: UI.icon(self, "paw", at, 17.0, Color("#ffc0b0"), false)
