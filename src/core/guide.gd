class_name Guide
## First-run guidance: which single hint to show. A hint is offered while it is needed, goes when the
## thing has been done, and what was done is kept in the save so it never returns.

# id, icon, words, key, pad
const LIST := [
	["dodge", "dodge", "Dodge the blow", "Ctrl", "B"],
	["bond", "bondstone", "Throw a bondstone now", "F", "RB"],
	["skill", "paw", "Use a move", "1", "D-pad"],
	["chase", "sprint", "Keep up, it will tire", "Shift", "Left stick"],
	["command", "lock", "Aim, and {beast} attacks", "Q", "LB"],
	["rest", "campfire", "Rest at the fire", "E", "X"],
	["weary", "campfire", "Find a fire for {beast}", "", ""],
	["look", "lock", "Drag to look around", "Right drag", "Right stick"],
	["move", "sprint", "Drag here to walk", "WASD", "Left stick"],
	["call", "paw", "Call {beast} out", "X", "Y"],
	["talk", "talk", "Talk with Maren", "E", "X"],
	["berry", "gather", "Pick the berries", "E", "X"],
	["camp", "campfire", "Build your campfire", "Tab", "Start"],
	["craft", "hammer", "Craft at the bench", "E", "X"],
	["crouch", "crouch", "Crouch to creep closer", "C", "R3"],
	["bait", "gather", "Offer it a berry", "B", "L3"],
	["run", "sprint", "Push further to run", "Shift", "Left stick"],
	["map", "pin", "See the island map", "M", "Back"],
]
const TABS := {"camp": "Build", "map": "Map"}      # where the journal opens while its hint is up

static func on() -> bool: return bool(Game.P.settings.get("hints", true))
static func done(id: String) -> bool: return Game.P.get("hints", {}).has(id)
static func did(id: String) -> void:
	if not Game.P.has("hints"): Game.P["hints"] = {}
	if not Game.P.hints.has(id): Game.P.hints[id] = true
static func did_all() -> void:
	for h in LIST: did(h[0])
## The first hint in order that is needed now and not yet learned.
static func pick(need: Dictionary) -> String:
	if not on(): return ""
	for h in LIST:
		if need.get(h[0], false) and not done(h[0]): return h[0]
	return ""
static func row(id: String) -> Array:
	for h in LIST:
		if h[0] == id: return h
	return []
static func words(id: String, beast: String) -> String:
	var h := row(id)
	return "" if h.is_empty() else String(h[2]).replace("{beast}", beast)
