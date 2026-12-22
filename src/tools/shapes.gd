extends Node
## Measures every beast once and stores the result, so that meeting a new kind never costs a frame: tools/shapes.sh
func _ready() -> void:
	var out := {}; BeastModel._geos = {}; BeastModel._baked = {"": 0}
	for id in DB.beasts:
		var m := BeastModel.new(); add_child(m); m.setup(id); out[id] = [m._print(), m.geo]; m.queue_free()
	var f := FileAccess.open("res://assets/world/shapes.bin", FileAccess.WRITE); f.store_var(out); f.close(); print("shapes of %d beasts, %d KB" % [out.size(), FileAccess.get_file_as_bytes("res://assets/world/shapes.bin").size() / 1024]); get_tree().quit()
