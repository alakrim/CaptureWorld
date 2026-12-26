class_name Pane extends Control
## A piece of the HUD that repaints only when what it shows has changed.

var _sig := 0
var sheer := 1.0:            # how much of it is left while it stands before a fighting beast; what lies under it goes too
	set(v):
		if v == sheer: return
		sheer = v; self_modulate.a = v
		for id in _low: RenderingServer.canvas_item_set_modulate(id, Color(1, 1, 1, v))
var _low: Array = []         # canvas items that lie under everything else of the HUD: [shapes, portraits]

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

## Draws what `then` draws under all the other pieces: 0 the ground of a portrait, 1 the portrait. All the grounds, then all
## the portraits, then the rest: three runs instead of three for every face.
func under(n: int, then: Callable) -> void:
	if _low.is_empty():
		for i in 2:
			var id := RenderingServer.canvas_item_create(); RenderingServer.canvas_item_set_parent(id, get_canvas_item()); RenderingServer.canvas_item_set_z_index(id, i - 2)
			RenderingServer.canvas_item_set_default_texture_filter(id, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_LINEAR_WITH_MIPMAPS); RenderingServer.canvas_item_set_modulate(id, Color(1, 1, 1, sheer)); _low.append(id)
	RenderingServer.canvas_item_clear(_low[n]); UI.into = _low[n]; then.call(); UI.into = RID()
func _notification(what: int) -> void: if what == NOTIFICATION_PREDELETE: for id in _low: RenderingServer.free_rid(id)

## Call with everything the picture depends on.
func show_state(state: Array) -> void:
	var h := hash(state)
	if h != _sig:
		_sig = h
		queue_redraw()
