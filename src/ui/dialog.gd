class_name Dialog extends Control
## Bottom speech panel with choices.
var _l: Label
var _n: Label
var _c: HBoxContainer
var on_close: Callable
func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); theme = GameMenu.theme_make(); visible = false; var p := PanelContainer.new(); p.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE); p.offset_left = 130; p.offset_right = -130; p.offset_top = -230; p.offset_bottom = -24; add_child(p); var v := VBoxContainer.new(); p.add_child(v); _n = Label.new(); _n.add_theme_color_override("font_color", Color("#ffd070")); _n.add_theme_font_size_override("font_size", 20); v.add_child(_n); _l = Label.new(); _l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _l.size_flags_vertical = SIZE_EXPAND_FILL; v.add_child(_l); _c = HBoxContainer.new(); _c.alignment = BoxContainer.ALIGNMENT_END; v.add_child(_c)
func say(who: String, text: String, choices: Array) -> void:
	visible = true; _n.text = who; _l.text = text; for c in _c.get_children(): c.queue_free()
	for q in choices: var b := Button.new(); b.text = q[0]; b.custom_minimum_size = Vector2(130, 46); b.pressed.connect(func(): Sfx.play("click"); close(); if q.size() > 1: q[1].call()); _c.add_child(b)
func close() -> void: visible = false; if on_close.is_valid(): on_close.call()
