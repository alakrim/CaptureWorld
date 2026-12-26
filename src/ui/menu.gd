class_name GameMenu extends Control
## The field journal: beasts, bestiary, bag, crafting, building, tasks, map, co-op and options.
## This is the cover and its tabs; each page is drawn up by its own script.

const TABS := ["Beasts", "Bestiary", "Bag", "Craft", "Build", "Tasks", "Map", "Co-op", "Options"]
const ICONS := ["paw", "book", "satchel", "hammer", "build", "scroll", "map", "coop", "gear"]
const TITLES := {"Beasts": "Your beasts", "Bestiary": "Bestiary", "Bag": "Satchel", "Craft": "Craft", "Build": "Camp", "Tasks": "Tasks",
	"Trade": "Barter", "Board": "Task board", "Nursery": "The nursery", "Map": "The island", "Co-op": "Walk together", "Options": "Options"}
const RAIL := 76.0

var main: Node
var tab := "Beasts"
var body: VBoxContainer          # the current page
var stage: BeastStage
var _tabs := {}
var _sel := ""                   # beast uid or bestiary id
var _item := ""                  # picked item, recipe, structure or task
var _renaming := ""           # uid of the beast whose name is being typed
var _draft := ""
var _part := 0                   # section of the beast page
var _country := ""                  # bestiary filter
var _box := false                # the camp's beasts, all at once
var _find := {"el": "", "land": "", "ride": false, "name": "", "sort": 0}    # how the camp is being looked through
var _confirm := ""
var _ip := "192.168.1."
var _dirty := false
var _head: Kit.Art
var _note := ""
var _page: MarginContainer
var _bg: ColorRect
var _scrolls := {}

static func theme_make() -> Theme: return UI.theme()

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = UI.theme()
	visible = false
	resized.connect(func(): if visible: again())      # turned or resized: the page is laid again
	visibility_changed.connect(func(): if not visible: _draw_land(true))
	tree_exiting.connect(_draw_land.bind(true))
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var bg := ColorRect.new()
	bg.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	var m := ShaderMaterial.new()
	m.shader = load("res://src/ui/blur.gdshader")
	bg.material = m
	add_child(bg)
	_bg = bg
	var rail := VBoxContainer.new()
	rail.set_anchors_and_offsets_preset(PRESET_LEFT_WIDE)
	rail.offset_right = RAIL
	rail.offset_top = 0
	rail.offset_bottom = 0
	rail.add_theme_constant_override("separation", 0)
	add_child(rail)
	for i in TABS.size():
		var t: String = TABS[i]
		var b := Kit.tile(rail, Vector2(RAIL, 46), func(c: Kit.Tile): _draw_tab(c, ICONS[i], t), func():
			_sel = ""
			_item = ""
			_box = false
			show_tab(t))
		b.size_flags_vertical = SIZE_EXPAND_FILL
		_tabs[t] = b
	_head = Kit.art(self, Vector2.ZERO, _draw_head)
	_head.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	_head.offset_left = RAIL + 10
	_head.offset_bottom = 58
	var close := Kit.tile(self, Vector2(64, 62), func(c: Kit.Tile):
		UI.diamond(c, c.size * 0.5, 23.0, Color(UI.DEEP, 0.85), Color(UI.BRASS, 0.8))
		UI.icon(c, "cross", c.size * 0.5, 20, UI.CREAM, false), toggle)
	close.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	close.offset_left = -72
	close.offset_top = 0
	close.offset_right = -8
	close.offset_bottom = 62
	var picture := Kit.tile(self, Vector2(64, 62), func(c: Kit.Tile):
		UI.diamond(c, c.size * 0.5, 23.0, Color(UI.DEEP, 0.85), Color(UI.BRASS, 0.55))
		UI.camera(c, c.size * 0.5, 24, UI.CREAM), func():
		if not main.photo.open(): Game.toast.emit("No pictures just now: stand still, out of a fight.", Color("#ffc0a0")))
	picture.tooltip_text = "Picture"
	picture.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	picture.offset_left = -140
	picture.offset_top = 0
	picture.offset_right = -76
	picture.offset_bottom = 62
	_page = MarginContainer.new()
	_page.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_page.offset_left = RAIL + 10
	_page.offset_top = 60
	_page.offset_right = -14
	_page.offset_bottom = -12
	add_child(_page)
	stage = BeastStage.new()
	Game.party_changed.connect(_refresh)
	Game.inventory_changed.connect(_refresh)
	Game.quest_changed.connect(_refresh)
	Net.status_changed.connect(func(_t): _refresh())
	tree_exiting.connect(func(): if is_instance_valid(stage) and not stage.is_inside_tree(): stage.queue_free())

func _draw_tab(c: Kit.Tile, icon: String, t: String) -> void:
	var on := t == tab
	var mid := Vector2(c.size.x * 0.5 + 2, c.size.y * 0.5)
	if on:
		UI.glow(c, mid, 46, 34, Color(1.0, 0.85, 0.5, 0.28))
		UI.plate(c, Rect2(8, 2, c.size.x - 12, c.size.y - 4), Color("#d9b266"), UI.CREAM, 12.0)
		UI.icon(c, icon, mid + Vector2(0, -8), 24, UI.DEEP, false)
		UI.text(c, mid + Vector2(0, 19), t, 16, UI.DEEP, 1, UI.bold(), false)
	else:
		UI.icon(c, icon, mid, 27, Color(UI.PARCH, 0.66))

func _draw_head(c: Control) -> void:
	var w := UI.text(c, Vector2(6, 40), TITLES[tab], 32, UI.CREAM, 0, UI.display(), false)
	UI.diamond(c, Vector2(w + 24, 30), 4.0, UI.BRASS)
	c.draw_polyline_colors(PackedVector2Array([Vector2(w + 32, 30), Vector2(w + 250, 30)]), PackedColorArray([Color(UI.BRASS, 0.8), Color(UI.BRASS, 0.0)]), 1.2)
	if _note != "": UI.text(c, Vector2(c.size.x - 152, 37), _note, 16, UI.FADED, 2, null, false)

## The words at the top right of the page.
func note(t: String) -> void:
	_note = t
	_head.queue_redraw()

func _refresh() -> void:
	if visible and not _dirty:
		_dirty = true
		(func():
			_dirty = false
			if visible: show_tab(tab)).call_deferred()

var _shot: SubViewport
## The land behind the pages is a small still picture, taken as they open. To go on drawing the whole island under so much
## ink would show nothing and warm the phone: it rests until the journal is shut.
func _take_shot() -> void:
	if _shot == null:
		_shot = SubViewport.new(); _shot.disable_3d = true; _shot.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(_shot)
		var r := ColorRect.new(); r.material = ShaderMaterial.new(); r.material.shader = load("res://src/ui/blur_shot.gdshader")
		r.material.set_shader_parameter("screen", get_tree().root.get_texture()); r.set_anchors_and_offsets_preset(PRESET_FULL_RECT); _shot.add_child(r)
		(_bg.material as ShaderMaterial).set_shader_parameter("shot", _shot.get_texture())
	var s := get_viewport_rect().size; _shot.size = Vector2i(112, maxi(16, roundi(112.0 * s.y / maxf(s.x, 1.0))))
	await RenderingServer.frame_post_draw      # by now the buttons are gone from the screen and the pages not yet on it
	_shot.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
func _rise() -> void:
	if DisplayServer.get_name() != "headless": await _take_shot()
	if not visible: return
	var tw := create_tween(); tw.tween_property(self, "modulate:a", 1.0, 0.16); tw.tween_callback(func(): _draw_land(false))
func _draw_land(on: bool) -> void:
	if DisplayServer.get_name() != "headless": get_tree().root.disable_3d = not on and visible

func toggle() -> void:
	visible = not visible
	main.player.busy = visible
	main.hud.visible = not visible
	Sfx.play("open" if visible else "close", 1.0, -9)
	if visible:
		if tab in ["Craft", "Build"]: _item = ""      # these open afresh on what is wanted now
		show_tab(tab)
		modulate.a = 0.0
		_rise()
	else:
		_confirm = ""
		_renaming = ""
		if tab in ["Trade", "Board", "Nursery"]: tab = "Beasts"

## One step out: a half-typed name, a doubt, a page within a page, then the journal itself.
func back() -> void:
	if _renaming != "": _renaming = ""; again()
	elif _confirm != "": _confirm = ""; again()
	elif tab == "Bestiary" and DB.beasts.has(_sel): _sel = ""; again()
	elif tab == "Beasts" and _box: _box = false; again()
	else: toggle()

func open(t: String) -> void:
	_sel = ""
	_item = ""
	_box = false
	if visible: show_tab(t)
	else:
		tab = t
		toggle()

## Remembers where a column was scrolled, across rebuilds.
func keep_scroll(key: String, column: Control) -> void:
	var s := column.get_parent() as ScrollContainer
	var at: Vector2i = _scrolls.get(key, Vector2i.ZERO)
	s.set_deferred("scroll_vertical", at.y)
	s.set_deferred("scroll_horizontal", at.x)
	s.get_v_scroll_bar().value_changed.connect(func(v): if s.is_inside_tree(): _scrolls[key] = Vector2i(_scrolls.get(key, Vector2i.ZERO).x, int(v)))
	s.get_h_scroll_bar().value_changed.connect(func(v): if s.is_inside_tree(): _scrolls[key] = Vector2i(int(v), _scrolls.get(key, Vector2i.ZERO).y))

func show_tab(t: String) -> void:
	if t == "Map": Guide.did("map")
	var turned := t != tab or body == null
	tab = t
	if stage.get_parent(): stage.get_parent().remove_child(stage)
	for c in _page.get_children():
		_page.remove_child(c)
		c.queue_free()
	body = VBoxContainer.new()
	body.add_theme_constant_override("separation", 10)
	_page.add_child(body)
	note("")
	Kit.inset(self, _bg)
	for k in _tabs:
		_tabs[k].queue_redraw()
	match t:
		"Beasts": MenuBeasts.build(self)
		"Bestiary": MenuBook.bestiary(self)
		"Bag": MenuItems.bag(self)
		"Craft": MenuItems.craft(self)
		"Build": MenuItems.build(self)
		"Tasks": MenuBook.tasks(self)
		"Map": MenuMap.build(self)
		"Trade": MenuTrade.build(self)
		"Board": MenuBoard.build(self)
		"Nursery": MenuNursery.build(self)
		"Co-op": MenuOptions.coop(self)
		"Options": MenuOptions.options(self)
	if turned:
		body.modulate.a = 0.0
		create_tween().tween_property(body, "modulate:a", 1.0, 0.18)

## Rebuild the page after a choice that does not change the game.
func again() -> void: _refresh()
