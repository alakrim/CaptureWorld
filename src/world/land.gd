class_name Land extends CanvasLayer
## The island is drawn into a picture of its own size, which is then stretched under the interface. The engine can do that by
## itself (`scaling_3d_scale`), but on Android, with smoothed edges, 4.6 makes a new frame buffer for every single frame then and
## never lets go of one: after some minutes the driver has none left and the island shrinks into a corner of a grey screen.
## This way no such buffer is needed, one copy less is made, and every shader is wanted in one form only, however sharp it is.
const PX := [2.5, 2.0, 1.0]      # by quality: a lighter shape is taken once it is this many dots off, on a screen HIGH dots high
const HIGH := 720.0              # the same on every screen and at every sharpness, so that nothing changes shape as that is turned down
const LENS := 1.0411             # twice the tangent of half the lens' angle

static var it: Land              # none without a screen
var view := SubViewport.new()
var _pane := TextureRect.new()
var _rid := RID()
var sharp := 1.0:
	set(v): sharp = v; _fit()
var px := 2.0:
	set(v): px = v; _fit()

static func open(under: Node) -> void:
	if DisplayServer.get_name() != "headless" and it == null: it = Land.new(); under.add_child(it)
## Where the island is drawn: here, or without a screen the window itself.
static func of(n: Node) -> Viewport: return it.view if it else n.get_viewport()
static func resting() -> bool: return it != null and it.view.render_target_update_mode == SubViewport.UPDATE_DISABLED
## Behind a closed page the island need not be drawn.
static func rest(on: bool) -> void:
	if it: it.view.render_target_update_mode = SubViewport.UPDATE_DISABLED if on else SubViewport.UPDATE_ALWAYS; it._pane.visible = not on
## The bias with which a mesh takes the shape that is `edge` metres off from `metres` on.
static func bias(metres: float, edge: float) -> float: return metres / edge * PX[Game.quality] * LENS / HIGH

func _ready() -> void:
	layer = -100; process_mode = Node.PROCESS_MODE_ALWAYS; var root := get_tree().root
	view.gui_disable_input = true; view.handle_input_locally = false; view.positional_shadow_atlas_size = 0; view.msaa_3d = root.msaa_3d
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(view)
	_pane.texture = view.get_texture(); _pane.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; _pane.mouse_filter = Control.MOUSE_FILTER_IGNORE; _pane.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_pane.set_anchors_preset(Control.PRESET_FULL_RECT); _pane.material = ShaderMaterial.new(); _pane.material.shader = load("res://src/ui/land.gdshader"); add_child(_pane)
	root.disable_3d = true; root.size_changed.connect(_fit); RenderingServer.frame_pre_draw.connect(_look); _fit()

func _fit() -> void:
	if not is_inside_tree(): return
	var s := Vector2(get_tree().root.size) * clampf(sharp, 0.1, 1.0); var to := Vector2i(maxi(16, roundi(s.x)), maxi(16, roundi(s.y)))
	if view.size != to: view.size = to
	view.mesh_lod_threshold = px * to.y / HIGH
## Through whichever lens is the window's own just now.
func _look() -> void:
	var c := get_tree().root.get_camera_3d(); var r := c.get_camera_rid() if c else RID()
	if r != _rid: _rid = r; RenderingServer.viewport_attach_camera(view.get_viewport_rid(), r)
