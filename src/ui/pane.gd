class_name Pane extends Control
## A piece of the HUD that repaints only when what it shows has changed.

var _sig := 0

func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

## Call with everything the picture depends on.
func show_state(state: Array) -> void:
	var h := hash(state)
	if h != _sig:
		_sig = h
		queue_redraw()
