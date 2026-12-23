class_name Dialog extends Control
## Bottom speech panel: who is speaking, their portrait, words that write themselves, and clear choices.

const SPEED := 55.0          # letters a second
const LOOKS := {"Elder Maren": "npc_elder", "Tovik the smith": "npc_smith", "Iselle the scout": "npc_scout", "Brother Anselm": "npc_healer", Trade.NAME: "npc_carter"}

var on_close: Callable
var _l: Label
var _c: HBoxContainer
var _gift: HFlowContainer
var _panel: PanelContainer
var _shade: TextureRect
var _face: Control
var _view: SubViewport
var _model: Node3D
var _who := ""
var _icon := "talk"
var _tw: Tween
var _type: Tween

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = UI.theme()
	visible = false
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var shade := TextureRect.new()
	shade.texture = UI.VIGNETTE
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.modulate = Color(0, 0.04, 0.03, 0.55)
	shade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	shade.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(shade)
	_shade = shade
	_panel = PanelContainer.new()
	var box := UI.box(Color(UI.INK, 0.94), Color(UI.BRASS, 0.7), 16, 18)
	box.content_margin_left = 176
	box.content_margin_right = 22
	box.content_margin_top = 30
	box.content_margin_bottom = 16
	box.shadow_color = Color(0, 0.02, 0.01, 0.45)
	box.shadow_size = 14
	_panel.add_theme_stylebox_override("panel", box)
	_panel.mouse_filter = MOUSE_FILTER_PASS
	add_child(_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	v.mouse_filter = MOUSE_FILTER_PASS
	_panel.add_child(v)
	_l = Label.new()
	_l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_l.size_flags_vertical = SIZE_EXPAND_FILL
	_l.add_theme_font_size_override("font_size", 20)
	_l.add_theme_constant_override("line_spacing", 3)
	_l.add_theme_color_override("font_color", UI.CREAM)
	v.add_child(_l)
	_gift = HFlowContainer.new()      # what a finished task gives, shown with the thanks
	_gift.add_theme_constant_override("h_separation", 8)
	_gift.add_theme_constant_override("v_separation", 6)
	_gift.mouse_filter = MOUSE_FILTER_IGNORE
	v.add_child(_gift)
	_c = HBoxContainer.new()
	_c.alignment = BoxContainer.ALIGNMENT_END
	_c.add_theme_constant_override("separation", 12)
	_c.mouse_filter = MOUSE_FILTER_PASS
	v.add_child(_c)
	# name plate and portrait sit over the panel's top edge
	_face = Control.new()
	_face.mouse_filter = MOUSE_FILTER_IGNORE
	_face.draw.connect(_draw_face)
	add_child(_face)
	resized.connect(_place)

func say(who: String, text: String, choices: Array, reward: Dictionary = {}) -> void:
	var fresh := not visible
	visible = true
	Kit.inset(self, _shade)
	_who = who
	_l.text = text
	_portrait(who)
	for c in _gift.get_children():
		_gift.remove_child(c)
		c.queue_free()
	_gift.visible = not reward.is_empty()
	if not reward.is_empty():
		Kit.chip(_gift, "+%d experience" % int(reward.xp), "levelup", Color("#ffe08a"), 17)
		for k: String in reward.items: Kit.chip(_gift, "%d × %s" % [int(reward.items[k]), DB.item_name(k)], "item:" + k, Color("#e8c878"), 17)
	for c in _c.get_children():
		_c.remove_child(c)
		c.queue_free()
	for n in choices.size():
		var q: Array = choices[n]
		var b := Button.new()
		b.text = q[0]
		b.custom_minimum_size = Vector2(160, 52)
		b.add_theme_font_override("font", UI.display())
		b.add_theme_font_size_override("font_size", 19)
		if n == 0 and choices.size() > 1:
			b.add_theme_stylebox_override("normal", UI.box(Color("#d9b266"), Color(UI.CREAM, 0.9)))
			b.add_theme_stylebox_override("hover", UI.box(Color("#e8c57c"), UI.CREAM))
			b.add_theme_color_override("font_color", UI.DEEP)
			b.add_theme_color_override("font_hover_color", UI.DEEP)
		b.button_down.connect(func(): _squash(b, 0.94))
		b.button_up.connect(func(): _squash(b, 1.0))
		b.pressed.connect(func():
			Sfx.play("click")
			close()
			if q.size() > 1: q[1].call())
		_c.add_child(b)
	_place()
	_place.call_deferred()
	_face.queue_redraw()
	if _type: _type.kill()
	_l.visible_ratio = 0.0
	_type = create_tween()
	_type.tween_property(_l, "visible_ratio", 1.0, text.length() / SPEED)
	if fresh:
		modulate.a = 0.0
		if _tw: _tw.kill()
		_tw = create_tween()
		_tw.tween_property(self, "modulate:a", 1.0, 0.18)

func close() -> void:
	visible = false
	if on_close.is_valid(): on_close.call()

func _squash(b: Button, k: float) -> void:
	b.pivot_offset = b.size * 0.5
	b.create_tween().tween_property(b, "scale", Vector2(k, k), 0.08)

## A tap anywhere else finishes the sentence.
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and _l.visible_ratio < 1.0:
		if _type: _type.kill()
		_l.visible_ratio = 1.0

func _place() -> void:
	if _panel == null: return
	var w := minf(size.x - 40.0, 880.0)
	var h := maxf(176.0, _panel.get_combined_minimum_size().y)
	_panel.size = Vector2(w, h)
	_panel.position = Vector2((size.x - w) * 0.5, size.y - h - 18.0)
	_face.position = _panel.position
	_face.size = Vector2(w, h)
	_face.queue_redraw()

func _portrait(who: String) -> void:
	_icon = "campfire" if who == "Camp" else ("altar" if who.begins_with("Altar") else "talk")
	if _model:
		_model.queue_free()
		_model = null
	if not LOOKS.has(who) or DisplayServer.get_name() == "headless": return
	if _view == null:
		_view = SubViewport.new()
		_view.size = Vector2i(256, 256)
		_view.transparent_bg = true
		_view.own_world_3d = true
		_view.msaa_3d = Viewport.MSAA_4X
		add_child(_view)
		var env := WorldEnvironment.new()
		env.environment = Environment.new()
		env.environment.background_mode = Environment.BG_CLEAR_COLOR
		env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.environment.ambient_light_color = Color("#b8c8d0")
		env.environment.ambient_light_energy = 0.75
		_view.add_child(env)
		var sun := DirectionalLight3D.new()
		sun.rotation = Vector3(-0.6, PI + 0.5, 0)
		sun.light_color = Color("#fff0d8")
		_view.add_child(sun)
		var cam := Camera3D.new()
		# the figures' shader thins them out close to a camera, so stand back and zoom in
		cam.fov = 13.5
		cam.position = Vector3(0.75, 1.68, -3.3)
		_view.add_child(cam)
		cam.look_at(Vector3(0, 1.46, 0))
		cam.make_current()
	_model = load("res://assets/props/%s.glb" % LOOKS[who]).instantiate()
	_view.add_child(_model)
	# a broad hat needs a little more room above and beside the face
	var hat := who == Trade.NAME
	var cam := _view.get_camera_3d()
	cam.fov = 14.8 if hat else 13.5
	cam.look_at_from_position(cam.position, Vector3(0, 1.53 if hat else 1.46, 0))
	var mat := Player.human_mat()
	for q: MeshInstance3D in _model.find_children("*", "MeshInstance3D", true, false):
		q.material_override = mat
	_view.render_target_update_mode = SubViewport.UPDATE_ONCE

func _draw_face() -> void:
	var c := Vector2(88, 66)
	UI.glow(_face, c + Vector2(0, 6), 110, 110, Color(0, 0.03, 0.02, 0.55))
	_face.draw_circle(c, 70, UI.DEEP)
	_face.draw_circle(c, 66, Color("#35594a"))
	UI.glow(_face, c + Vector2(0, 14), 66, 66, Color("#8fc0a0", 0.55))
	if _model and _view:
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for i in 48:
			var d := Vector2.from_angle(i * TAU / 48.0)
			pts.append(c + d * 66.0)
			uvs.append(Vector2(0.5, 0.5) + d * 0.5)
		_face.draw_colored_polygon(pts, Color.WHITE, uvs, _view.get_texture())
	else:
		UI.icon(_face, _icon, c, 70, UI.BRASS.lightened(0.35))
	_face.draw_arc(c, 68, 0, TAU, 72, UI.BRASS, 2.2, true)
	_face.draw_arc(c, 73, 0, TAU, 72, Color(UI.BRASS, 0.45), 1.0, true)
	for i in 4:
		UI.diamond(_face, c + Vector2.from_angle(i * PI / 2) * 70.0, 5.0, UI.BRASS.lightened(0.2))
	var w := UI.width(_who, 22, UI.display()) + 36.0
	var at := Vector2(176 + w * 0.5, 0)
	UI.ribbon(_face, at, w, 36, Color("#213b32"), UI.BRASS)
	UI.text(_face, at + Vector2(0, 8), _who, 22, UI.CREAM, 1, UI.display())
