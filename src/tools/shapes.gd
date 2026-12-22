extends Node
## Measures every beast once and stores the result, so that meeting a new kind never costs a frame: tools/shapes.sh
func _ready() -> void:
	var out := {}; BeastModel._geos = {}; BeastModel._baked = {"": 0}
	for id in DB.beasts:
		var m := BeastModel.new(); add_child(m); m.setup(id); out[id] = [m._print(), m.geo]; if OS.has_environment("GIRTH"): print("shapes of ", id, " ", _loco(id), " ", m.body, " %.2f %.2f %.2f" % [m.geo.girth, (m.radius() - 0.15) / m.size, m.size])
		m.queue_free()
	var f := FileAccess.open("res://assets/world/shapes.bin", FileAccess.WRITE); f.store_var(out); f.close(); print("shapes of %d beasts, %d KB" % [out.size(), FileAccess.get_file_as_bytes("res://assets/world/shapes.bin").size() / 1024]); get_tree().quit()
func _loco(id: String) -> String: return String(DB.beasts[id].ecology.get("locomotion", DB.beasts[id].get("locomotion", "?")))
