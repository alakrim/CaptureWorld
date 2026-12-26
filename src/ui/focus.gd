class_name FocusNav extends CanvasLayer
## The journal, the title and the talk panel by controller or arrow keys. A thin gold frame shows
## where you are; the nearest thing in the direction pressed is next. Touch and mouse put it away.

const DIRS := {JOY_BUTTON_DPAD_LEFT: Vector2.LEFT, JOY_BUTTON_DPAD_RIGHT: Vector2.RIGHT, JOY_BUTTON_DPAD_UP: Vector2.UP, JOY_BUTTON_DPAD_DOWN: Vector2.DOWN}
const ARROWS := {KEY_LEFT: Vector2.LEFT, KEY_RIGHT: Vector2.RIGHT, KEY_UP: Vector2.UP, KEY_DOWN: Vector2.DOWN}

static var joypad := 0         # the controller last touched, whichever number it was given

## An axis of the controller in hand.
static func axis(a: JoyAxis) -> float:
	var all := Input.get_connected_joypads()
	if not joypad in all and not all.is_empty(): joypad = all[0]
	return Input.get_joy_axis(joypad, a)

## Whether a stick or trigger is really being pushed: a trigger left alone may report -1.
static func pushed(e: InputEventJoypadMotion, far: float) -> bool:
	if e.axis in [JOY_AXIS_TRIGGER_LEFT, JOY_AXIS_TRIGGER_RIGHT]: return e.axis_value > far
	return absf(e.axis_value) > far

var main: Node
var on := false               # a pad or the keys were used last
var cur: Control              # what the frame is on; may have been freed by a page rebuild
var _key := ""                # which page it is on
var _mem := {}                # page -> where the frame was
var _wait := 0                # frames before a new page is laid out
var _held := Vector2.ZERO
var _again := 0.0
var _stick := Vector2.ZERO
var _art: Control
var _t := 0.0

class Frame extends Control:
	var nav: FocusNav
	func _draw() -> void: nav._paint(self)

func _ready() -> void:
	layer = 5
	_art = Frame.new()
	_art.nav = self
	_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_art)

# ---- what is in front ----
func surface() -> Control:
	if main.dialog and main.dialog.visible: return main.dialog
	if main.menu and main.menu.visible: return main.menu
	if is_instance_valid(main.title): return main.title
	for c in main.ui.get_children():
		if c is Arrival and not c.is_queued_for_deletion(): return c
	return null

func _page_key(s: Control) -> String:
	if s is Dialog: return "talk:" + s._who + s._l.text
	if s is GameMenu: return "menu:" + s.tab + (":entry" if s.tab == "Bestiary" and DB.beasts.has(s._sel) else "")
	if s is Title: return "title:" + s.page
	return ""

## Everything on the surface that can be pressed, slid or typed into.
func candidates() -> Array:
	var s := surface()
	var out := []
	if s: _gather(s, out)
	return out

func _gather(n: Node, out: Array) -> void:
	for c in n.get_children():
		if c is Control:
			if not c.visible: continue
			if c is BaseButton:
				if not c.disabled and not c.pressed.get_connections().is_empty(): out.append(c)
			elif c is Slider or c is LineEdit: out.append(c)
		if not c is SubViewport: _gather(c, out)

func _scroller(c: Node) -> ScrollContainer:
	var p := c.get_parent()
	while p:
		if p is ScrollContainer: return p
		p = p.get_parent()
	return null

# Something scrolled out of sight counts as lying at the edge of its list.
func _rect(c: Control, from: ScrollContainer) -> Rect2:
	var r := c.get_global_rect()
	var s := _scroller(c)
	if s == null or s == from: return r
	var v := s.get_global_rect()
	var a := r.position.clamp(v.position, v.end)
	return Rect2(a, r.end.clamp(v.position, v.end) - a)

func neighbour(c: Control, dir: Vector2) -> Control:
	var home := _scroller(c)
	var a := c.get_global_rect()
	var best: Control = null
	var score := INF
	var across := Vector2(absf(dir.y), absf(dir.x))
	var body: Node = surface().body if surface() is GameMenu else null
	var inner := body != null and body.is_ancestor_of(c)
	for q: Control in candidates():
		if q == c: continue
		var b := _rect(q, home)
		var ahead := (b.get_center() - a.get_center()).dot(dir)
		if ahead < 6.0: continue
		var gap := maxf(0.0, ahead - (a.size + b.size).dot(dir.abs()) * 0.5)
		var off := absf((b.get_center() - a.get_center()).dot(across))
		var miss := maxf(0.0, off - (a.size + b.size).dot(across) * 0.5)
		var s := gap + miss * 3.0 + off * 0.15 + ahead * 0.05
		# a list is walked to its end before the frame leaves it
		if home and _scroller(q) == home: s -= 400.0
		# the rail and the cross are for going to on purpose, never for falling into from a page
		if inner and not body.is_ancestor_of(q):
			if dir == Vector2.DOWN: continue
			s += 500.0 if dir == Vector2.LEFT else 1000.0
		if s < score:
			score = s
			best = q
	return best

func _default(s: Control) -> Control:
	var all := candidates()
	if all.is_empty(): return null
	var body: Node = s.body if s is GameMenu else s
	var mine := all.filter(func(c): return body.is_ancestor_of(c))
	if mine.is_empty(): return s._tabs[s.tab] if s is GameMenu and s._tabs.has(s.tab) else all[0]
	for c in mine:
		if c.has_meta("first_focus"): return c
	for c in mine:
		if c is Kit.Tile and c.selected: return c
	return mine[0]

func _nearest(at: Vector2) -> Control:
	var best: Control = null
	for c: Control in candidates():
		if best == null or c.get_global_rect().get_center().distance_squared_to(at) < best.get_global_rect().get_center().distance_squared_to(at): best = c
	return best

func _live() -> bool: return is_instance_valid(cur) and cur.is_inside_tree() and cur.is_visible_in_tree() and not (cur is BaseButton and cur.disabled)

func put(c: Control) -> void:
	cur = c
	if c == null: return
	var p := c.get_parent()
	while p:
		if p is ScrollContainer: p.ensure_control_visible(c)
		p = p.get_parent()
	_mem[_key] = c.get_global_rect().get_center()

## Keeps the frame on something: after a new page, a rebuild or a button going grey.
func _settle() -> void:
	var s := surface()
	if s == null or s is Arrival:
		cur = null
		_key = ""
		return
	var key := _page_key(s)
	if key != _key:
		_key = key
		if s is Dialog: _mem.erase(key)
		cur = null
		_wait = 2
	if _wait > 0:
		_wait -= 1
		return
	if _live(): return
	if typeof(cur) == TYPE_OBJECT and not is_same(cur, null):      # just rebuilt: let it lay out first
		cur = null
		_wait = 1
		return
	var c: Control = _nearest(_mem[key]) if _mem.has(key) else _default(s)
	put(c)

# ---- input ----
func _typing() -> LineEdit:
	return get_viewport().gui_get_focus_owner() as LineEdit

func _show() -> bool:      # true if the frame was already there: a first press only shows it
	var was := on
	on = true
	_art.queue_redraw()
	var s := surface()
	if not was and s:      # the page has been standing a while: no need to wait for it
		_key = _page_key(s)
		_wait = 0
		if not _live(): cur = null
		if cur == null: put(_nearest(_mem[_key]) if _mem.has(_key) else _default(s))
		else: put(cur)
	return was

func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch or (e is InputEventMouseButton and e.pressed) or (e is InputEventMouseMotion and e.relative.length() > 2.0):
		on = false
		_held = Vector2.ZERO
		_art.queue_redraw()
		return
	var s := surface()
	if e is InputEventJoypadButton or (e is InputEventJoypadMotion and pushed(e, 0.5)): joypad = e.device
	if e is InputEventJoypadMotion:
		if e.axis == JOY_AXIS_LEFT_X or e.axis == JOY_AXIS_LEFT_Y:
			if e.axis == JOY_AXIS_LEFT_X: _stick.x = e.axis_value
			else: _stick.y = e.axis_value
			var d := Vector2.ZERO
			if _stick.length() > 0.6: d = Vector2(signf(_stick.x), 0) if absf(_stick.x) > absf(_stick.y) else Vector2(0, signf(_stick.y))
			if d != _held:
				_held = d
				_again = 0.4
				if d != Vector2.ZERO and s and _show(): step(d)
		elif pushed(e, 0.5): on = true
		if s: get_viewport().set_input_as_handled()
		return
	if e is InputEventJoypadButton:
		if s == null:
			if e.pressed: on = true
			return
		get_viewport().set_input_as_handled()
		if not e.pressed:
			if DIRS.get(e.button_index, Vector2.INF) == _held: _held = Vector2.ZERO
			return
		if DIRS.has(e.button_index):
			_held = DIRS[e.button_index]
			_again = 0.4
			if _show(): step(_held)
			return
		match e.button_index:
			JOY_BUTTON_A:
				if _show() or s is Arrival: accept()
			JOY_BUTTON_B:
				on = true
				back()
			JOY_BUTTON_LEFT_SHOULDER: tab(-1)
			JOY_BUTTON_RIGHT_SHOULDER: tab(1)
			JOY_BUTTON_START, JOY_BUTTON_BACK:
				if s is GameMenu: s.toggle()
				elif s is Arrival: accept()
		return
	if not (e is InputEventKey and e.pressed): return
	var k: Key = e.physical_keycode if e.physical_keycode != KEY_NONE else e.keycode
	if s == null:
		if ARROWS.has(k): on = true
		return
	var line := _typing()
	if line:
		# typing: only the keys that leave the line
		if not k in [KEY_ESCAPE, KEY_UP, KEY_DOWN]: return
		line.release_focus()
		get_viewport().set_input_as_handled()
		if ARROWS.has(k) and on: step(ARROWS[k])
		return
	if ARROWS.has(k):
		if _show(): step(ARROWS[k])
	elif e.echo: return
	elif k in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]:
		if _show() or s is Arrival: accept()
	elif k in [KEY_ESCAPE, KEY_BACKSPACE]: back()
	elif k == KEY_TAB and s is GameMenu: s.toggle()
	elif k == KEY_M and s is GameMenu:
		if s.tab == "Map": s.toggle()
		else: s.show_tab("Map")
	elif k == KEY_PAGEUP: tab(-1)
	elif k == KEY_PAGEDOWN: tab(1)
	else: return
	get_viewport().set_input_as_handled()

func step(dir: Vector2) -> void:
	if _typing(): _typing().release_focus()
	if not _live():
		_settle()
		return
	if cur is Slider and dir.x != 0.0:
		cur.value += dir.x * maxf(cur.step, (cur.max_value - cur.min_value) / 20.0)
		return
	var n := neighbour(cur, dir)
	if n:
		put(n)
		Sfx.play("click", 1.5, -16)
	_art.queue_redraw()

func accept() -> void:
	var s := surface()
	if s is Arrival:
		s.finish()
		return
	if s is Dialog and s._l.visible_ratio < 1.0:
		if s._type: s._type.kill()
		s._l.visible_ratio = 1.0
		return
	if _typing():
		_typing().release_focus()
		return
	if not _live(): return
	if cur is LineEdit:
		cur.grab_focus()
		cur.edit()
		cur.caret_column = cur.text.length()
	elif cur is BaseButton:
		var b: BaseButton = cur
		b.button_down.emit()
		b.button_up.emit()
		b.pressed.emit()

func back() -> void:
	var s := surface()
	if _typing():
		_typing().release_focus()
		return
	if s is Arrival: s.finish()
	elif s is Dialog:
		# the last choice is always the way out
		var last: Button = s._c.get_child(s._c.get_child_count() - 1)
		last.pressed.emit()
	elif s is GameMenu: s.back()
	elif s is Title:
		if s.page == "starter": s.go("warden")
		elif s.page != "home": s.go("home")

## Shoulder buttons: the journal's tabs, or a turn of the Warden on the title.
func tab(by: int) -> void:
	var s := surface()
	if s is GameMenu and s.tab in GameMenu.TABS:
		s._sel = ""
		s._item = ""
		s.show_tab(GameMenu.TABS[posmod(GameMenu.TABS.find(s.tab) + by, GameMenu.TABS.size())])
		Sfx.play("click")
	elif s is Title and s.page == "warden": s._spin += by * 0.7

# The right stick scrolls what has no buttons to walk along, and turns the beast on its stage.
func _look(s: Control, dt: float) -> void:
	var v := Vector2(axis(JOY_AXIS_RIGHT_X), axis(JOY_AXIS_RIGHT_Y))
	if v.length() < 0.25: return
	if s is GameMenu and s.stage.is_inside_tree() and absf(v.x) > 0.25:
		s.stage._spin += v.x * dt * 3.0
		s.stage._idle = 2.5
	if s is Title and s.page == "warden": s._spin += v.x * dt * 3.0
	if absf(v.y) < 0.25: return
	var lists := s.find_children("*", "ScrollContainer", true, false).filter(func(c): return c.is_visible_in_tree() and c.vertical_scroll_mode != ScrollContainer.SCROLL_MODE_DISABLED)
	var held := _scroller(cur) if _live() else null
	var quiet := lists.filter(func(c): var inside := []; _gather(c, inside); return inside.is_empty())
	for l: ScrollContainer in (quiet if not quiet.is_empty() else ([held] if held in lists else lists)): l.scroll_vertical += int(v.y * dt * 900.0)

func _process(dt: float) -> void:
	if not on:
		if _art.visible: _art.visible = false
		return
	var s := surface()
	_settle()
	if s:
		if _held != Vector2.ZERO:
			_again -= dt
			if _again <= 0.0:
				_again = 0.13
				step(_held)
		_look(s, dt)
	_t += dt
	_art.visible = true
	_art.queue_redraw()

func _paint(c: Control) -> void:
	if not on or not _live(): return
	var r := cur.get_global_rect().grow(3.0)
	var v := _scroller(cur)
	if v: r = r.intersection(v.get_global_rect().grow(5.0))
	if not r.has_area(): return
	var breathe := 0.5 + 0.5 * sin(_t * 3.0)
	var cut := 9.0
	var ring := _trimmed(r, cut)
	ring.append(ring[0])
	var outer := _trimmed(r.grow(2.5), cut + 1.0)
	outer.append(outer[0])
	c.draw_polyline(outer, Color(0.02, 0.08, 0.06, 0.7), 2.0, true)
	c.draw_polyline(ring, Color("#ffe2a0").lerp(UI.BRASS, 0.5 * (1.0 - breathe)), 2.0, true)
	for x in [r.position.x, r.end.x]: UI.diamond(c, Vector2(x, r.get_center().y), 5.0 + breathe, UI.CREAM, Color(UI.DEEP, 0.9), 1.0)

func _trimmed(r: Rect2, cut: float) -> PackedVector2Array:
	var a := r.position; var b := r.end
	return PackedVector2Array([Vector2(a.x + cut, a.y), Vector2(b.x - cut, a.y), Vector2(b.x, a.y + cut), Vector2(b.x, b.y - cut), Vector2(b.x - cut, b.y), Vector2(a.x + cut, b.y), Vector2(a.x, b.y - cut), Vector2(a.x, a.y + cut)])
