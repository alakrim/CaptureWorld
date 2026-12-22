class_name HudToasts extends Control
## Short notes that slide up from the bottom, each with a picture that says what it is about.
## Lives beside the HUD so notes still show over the menu.

const LIFE := 3.4
var list: Array = []
var top := false             # stack from the top while a speaker owns the bottom
var single := false          # over the journal only the newest shows, low in the middle

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	z_index = 50
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)

class Note extends Control:
	var text := ""
	var color := Color.WHITE
	var icon := "diamond"
	var portrait: Texture2D
	var left := 3.4
	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		modulate.a = 0.0
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		UI.glow(self, r.get_center() + Vector2(0, 3), size.x * 0.62, size.y * 1.1, Color(0, 0.04, 0.02, 0.45))
		UI.plate(self, r, Color(UI.INK, 0.86), Color(UI.BRASS, 0.5), 10.0)
		var p := Vector2(20, size.y * 0.5)
		if portrait: draw_texture_rect(portrait, Rect2(p - Vector2(16, 17), Vector2(32, 32)), false)
		elif icon.begins_with("item:"): UI.icon(self, icon, p, 27, Color.WHITE, false)
		else: UI.icon(self, icon, p, 18, color.lerp(Color.WHITE, 0.2))
		UI.text(self, Vector2(40, size.y * 0.5 + 5), text, 16, color.lerp(Color.WHITE, 0.45), 0, null, false)

func add(t: String, c: Color) -> void:
	if t == "": return
	var n := Note.new()
	n.text = t
	n.color = c
	_dress(n)
	n.size = Vector2(minf(UI.width(t, 16) + 58.0, size.x - 40.0), 34)
	n.position = Vector2((size.x - n.size.x) * 0.5, size.y)
	add_child(n)
	list.append(n)
	if list.size() > 4: _drop(list[0])

func _dress(n: Note) -> void:
	var t := n.text
	if t.begins_with("+"):
		var name := t.substr(t.find(" ") + 1)
		for i in DB.items:
			if DB.items[i].name == name: n.icon = "item:" + i
	elif t.begins_with("New in the bestiary: "):
		var who := t.substr(21)
		for id in DB.beasts:
			if DB.beasts[id].name == who: n.portrait = DB.icon(id)
		n.icon = "book"
	elif t.begins_with("New task"): n.icon = "scroll"
	elif t.begins_with("Done:") or t == "Saved": n.icon = "check"
	elif t.contains("reached level") or t.contains("can now use") or t.contains(" became "): n.icon = "levelup"
	elif t.contains("bond"): n.icon = "bondstone"
	elif t.contains("loves it") or t.contains("eats it"): n.icon = "heart"
	elif t.contains("out") and t.begins_with("Left"): n.icon = "bait"
	elif t == "Go" or t == "Come back": n.icon = "paw"
	elif t.contains("altar") or t.contains("echo"): n.icon = "altar"
	elif t.contains("camp") or t.contains("fire"): n.icon = "campfire"

func _drop(n: Note) -> void:
	list.erase(n)
	var tw := n.create_tween()
	tw.tween_property(n, "modulate:a", 0.0, 0.18)
	tw.tween_callback(n.queue_free)

## `base` is the bottom edge of the stack; `cx` its middle.
func _process(dt: float) -> void:
	var y := 12.0 if top else size.y - (10.0 if single else 16.0)
	for i in range(list.size() - 1, -1, -1):
		var n: Note = list[i]
		n.left -= dt
		if not top: y -= n.size.y
		var k := minf(1.0, dt * 14.0)
		if top and n.position.y > 80.0: n.position.y = -n.size.y     # come down from above
		n.position = Vector2((size.x - n.size.x) * 0.5, lerpf(n.position.y, y, k))
		n.modulate.a = minf(n.modulate.a + dt * 7.0, 1.0)
		y += n.size.y + 6.0 if top else -6.0
		n.visible = not (top or single) or i == list.size() - 1
		if n.left <= 0.0: _drop(n)
