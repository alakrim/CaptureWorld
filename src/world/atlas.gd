class_name Atlas extends RefCounted
## The hunting grounds: every spot of the island belongs to one, with its own beasts and its own span of levels, so that a
## Warden who has learnt a place knows what waits there. data/zones.json; the ground whose middle is nearest for its size wins.

static var zones: Array = []
static var by_id := {}
static var _cells := {}

static func _load() -> void:
	var f := FileAccess.get_file_as_string("res://data/zones.json")
	zones = JSON.parse_string(f).zones if f != "" else []
	for z in zones: by_id[z.id] = z
static func all() -> Array:
	if zones.is_empty(): _load()
	return zones
## The ground a spot belongs to: only grounds of the land it lies in count.
static func at(x: float, z: float) -> Dictionary:
	if x > Caves.EAST: return Caves.ground(x, z)
	var k := Vector2i(floori(x / 8.0), floori(z / 8.0))
	if _cells.has(k): return _cells[k]
	if zones.is_empty(): _load()
	var town := Towns.at(x, z)
	if not town.is_empty(): _cells[k] = {"id": "town:" + str(town.id), "name": town.name, "land": town.land, "levels": [0, 0], "beasts": [], "rare": []}; return _cells[k]
	var land: String = Game.world.biome_at(x, z); var best := {}; var bd := 1e9
	for q in zones:
		if q.land != land: continue
		var d: float = Vector2(x - q.x, z - q.z).length() / float(q.r)
		if d < bd: bd = d; best = q
	if best.is_empty(): best = {"id": "", "name": DB.biomes[land].name, "land": land, "levels": [1, 5], "beasts": [], "rare": []}
	if _cells.size() > 4000: _cells.clear()
	_cells[k] = best
	return best
