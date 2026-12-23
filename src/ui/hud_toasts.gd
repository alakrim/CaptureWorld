class_name HudToasts extends Control
## Short notes that slide up from the bottom, each with a picture that says what it is about.
## Lives beside the HUD so notes still show over the menu.

const LIFE := 3.4
var list: Array = []         # the note on screen
var waiting: Array = []      # [text, colour] still to be said
var top := false             # stack from the top while a speaker owns the bottom
var lift := 0.0              # room taken at the foot of the screen by something else
var single := false          # over the journal only the newest shows
var main: Node
var kept: Array = []         # [text, colour] held until the page, talk or picture is closed
var cover := 0               # 0 the open world, 1 a journal page, 2 a talk, a picture or a bonding

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	z_index = 50
	process_mode = PROCESS_MODE_ALWAYS      # the journal stops the world, not its notes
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

## Words that tell of the world, as against the answer to a tap: these wait until the page is closed.
const NEWS := ["New in the bestiary", "New task", "Task complete", "Done: ", "reached level", "can now use", "Warden level", " yields  ·  ", " joined", "The host left", "cannot go on", "his cart", "notices you"]
static func is_news(t: String) -> bool: return NEWS.any(func(k): return k in t)

# Several of one kind, said in one line.
const KINDS := [["New in the bestiary: ", "%d new in the bestiary"], ["New task: ", "%d new tasks"], ["Task complete: ", "%d tasks complete"], ["Done: ", "%d steps done"]]

## What lies over the world just now.
func covered() -> int:
	if main == null: return 0
	if (main.dialog and main.dialog.visible) or (main.photo and main.photo.visible): return 2
	for c in main.ui.get_children(): if c is Arrival and not c.is_queued_for_deletion(): return 2      # nor over the first sight of the village
	return 1 if main.menu and main.menu.visible else 0

# Takes off the screen whatever must wait, and lets it out again in the open.
func _sort_out() -> void:
	var now := covered()
	if now == cover: return
	if now > 0:
		var back := []
		for n: Note in list.duplicate():
			back.append([n.text, n.color])
			list.erase(n)
			n.queue_free()
		for w in back + waiting: _keep(w[0], w[1])
		waiting.clear()
	else:
		waiting = kept + waiting
		kept = []
	cover = now

func _keep(t: String, c: Color) -> void:
	for w in kept:
		var joined := merge(w[0], t)
		if joined != "": w[0] = joined; return
	if kept.size() < 6: kept.append([t, c])

# One note at a time. News of the same kind is gathered into the note that is showing or waiting.
func add(t: String, c: Color) -> void:
	if t == "": return
	_sort_out()
	if cover == 2 or (cover == 1 and is_news(t)):
		_keep(t, c)
		return
	var now: Note = list[-1] if not list.is_empty() else null
	if now:
		var joined := merge(now.text, t)
		if joined != "":
			_say(now, joined)
			now.left = LIFE
			return
		for w in waiting:
			joined = merge(w[0], t)
			if joined != "": w[0] = joined; return
		if waiting.size() < 6: waiting.append([t, c])
		return
	_show(t, c)

## The one line that says both, or "" when they are different news.
static func merge(a: String, b: String) -> String:
	if a == b: return a
	for k in KINDS:
		if not b.begins_with(k[0]): continue
		if a.begins_with(k[0]): return k[1] % 2
		var tail: String = (k[1] as String).substr(2)
		if a.ends_with(tail) and a.substr(0, a.length() - tail.length()).is_valid_int(): return k[1] % (int(a) + 1)
	if " reached level " in b and (" reached level " in a or a.ends_with(" level-ups")):
		var who := a.substr(0, a.find(" reached level ") + 15) if " reached level " in a else ""
		if who == "" or not b.begins_with(who): return "%d level-ups" % (int(a) + 1 if who == "" else 2)
	if a.begins_with("+") and b.begins_with("+"):
		var parts := a.split("  ·  ")
		var name := b.substr(b.find(" ") + 1)
		for i in parts.size():
			if parts[i].substr(parts[i].find(" ") + 1) == name:
				parts[i] = "+%d %s" % [int(parts[i]) + int(b), name]
				return "  ·  ".join(parts)
		if parts.size() >= 3: return ""
		parts.append(b)
		return "  ·  ".join(parts)
	var at := a.find(" reached level ")
	if at > 0 and b.begins_with(a.substr(0, at + 15)): return b
	return ""

func _show(t: String, c: Color) -> void:
	var n := Note.new()
	n.color = c
	n.text = t
	_dress(n)
	_say(n, t)
	n.position = Vector2((size.x - n.size.x) * 0.5, -n.size.y if top else size.y)
	add_child(n)
	list.append(n)

func _say(n: Note, t: String) -> void:
	if t != n.text:
		n.text = t
		n.icon = "diamond"
		n.portrait = null
		_dress(n)
	n.size = Vector2(minf(UI.width(t, 16) + 58.0, size.x - 40.0), 34)
	n.queue_redraw()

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
	elif t.contains(" yields  ·  "): n.icon = "check"
	elif t.ends_with(" new in the bestiary"): n.icon = "book"
	elif t.begins_with("New task") or t.begins_with("Task complete") or t.ends_with(" new tasks") or t.ends_with(" tasks complete"): n.icon = "scroll"
	elif t.ends_with(" level-ups"): n.icon = "levelup"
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

func _process(dt: float) -> void:
	_sort_out()
	top = cover > 0 or (main != null and not main.hud.visible)      # the journal keeps its buttons at the foot, its header has room
	single = cover == 1
	if cover == 2: return
	if list.is_empty():
		if not waiting.is_empty(): var w: Array = waiting.pop_front(); _show(w[0], w[1])
		return
	var n: Note = list[-1]
	# others waiting their turn hurry this one along
	n.left -= dt * (2.2 if not waiting.is_empty() else 1.0)
	var y := 12.0 if top else size.y - (10.0 if single else 16.0 + lift) - n.size.y
	if top and n.position.y > 80.0: n.position.y = -n.size.y     # come down from above
	n.position = Vector2((size.x - n.size.x) * 0.5, lerpf(n.position.y, y, minf(1.0, dt * 14.0)))
	n.modulate.a = minf(n.modulate.a + dt * 7.0, 1.0)
	if n.left <= 0.0: _drop(n)
