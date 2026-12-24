extends Node
## Read-only game data. Everything here comes from data/*.json.

var beasts := {}            # id -> definition
var order: Array[String] = []   # ids sorted by number
var moves := {}
var elements := {}
var items := {}
var structures := {}
var biomes := {}
var quests := []
var quest_by_id := {}
var by_biome := {}          # biome -> [ids] that can live there
var mythic_of := {}         # biome -> id
var starters: Array = ["ignis", "ewerlin", "sowkin"]
var evolves_from := {}
var _models := {}
var _icons := {}

func _ready() -> void:
	moves = _json("res://data/moves.json"); elements = _json("res://data/elements.json"); items = _json("res://data/items.json")
	structures = _json("res://data/structures.json"); biomes = _json("res://data/biomes.json"); quests = _json("res://data/quests.json")
	var towns: Dictionary = _json("res://data/town_people.json"); quests.append_array(towns.quests)
	for q in quests: quest_by_id[q.id] = q
	for town in towns.tasks: for t in towns.tasks[town]: quest_by_id["job:" + t.id] = Jobs.quest(town, t)
	for b in biomes:
		by_biome[b] = []
	for b in biomes:
		for d in _json("res://data/beasts/%s.json" % b):
			beasts[d.id] = d; order.append(d.id)
			if d.rarity == "mythic": mythic_of[b] = d.id
			for h in d.habitat.biomes: by_biome[h].append(d.id)
			if d.evolution: evolves_from[d.evolution.to] = d.id
	order.sort_custom(func(a, b): return beasts[a].num < beasts[b].num)

func _json(p: String) -> Variant:
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(p))
	if v == null: push_error("bad data file " + p)
	return v

func effect(atk_el: String, def_els: Array) -> float:
	var m := 1.0
	for d in def_els: m *= float(elements.chart[atk_el].get(d, 1.0))
	return m

func weak_to(id: String) -> Array:
	return elements.names.keys().filter(func(e): return effect(e, beasts[id].elements) > 1.05)

func el_color(e: String) -> Color: return Color(elements.colors[e])

func model(id: String) -> PackedScene:
	if not _models.has(id):
		var p := "res://assets/beasts/%s.glb" % id
		_models[id] = load(p if ResourceLoader.exists(p) else "res://assets/beasts/ignis.glb")
	return _models[id]

func icon(id: String) -> Texture2D:
	if not _icons.has(id):
		var p := "res://assets/icons/%s.png" % id
		_icons[id] = load(p) if ResourceLoader.exists(p) else null
	return _icons[id]

func item_name(id: String) -> String: return items[id].name if items.has(id) else id.capitalize()
