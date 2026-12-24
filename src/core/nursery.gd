class_name Nursery
## Posy's nursery at Lanternford. Two grown beasts that trust their Warden and have something in common raise a young one
## of either line. It takes after its parents: most of its gifts are theirs, a few are its own.

const BOND := 50.0
const LEVEL := 12
const DAYS := 2
const FEED := {"honey_comb": 4, "sweet_berry": 8, "soft_fur": 2}

## Why these two will not do, or "".
static func why_not(a: Dictionary, b: Dictionary) -> String:
	if a.is_empty() or b.is_empty(): return "Choose two of your beasts"
	if a.uid == b.uid: return "Choose two of your beasts"
	for q in [a, b]:
		var who: String = Game.bname(q)
		if DB.beasts[q.id].rarity == "mythic": return "%s is the only one of its kind" % who
		if int(q.level) < LEVEL: return "%s is still too young (level %d)" % [who, LEVEL]
		if float(q.bond) < BOND: return "%s does not trust you enough yet" % who
	var A: Dictionary = DB.beasts[a.id]; var B: Dictionary = DB.beasts[b.id]
	if not A.elements.any(func(e): return e in B.elements) and not A.habitat.biomes.any(func(l): return l in B.habitat.biomes): return "They share neither a land nor an element"
	return ""
static func first_shape(id: String) -> String:
	while DB.evolves_from.has(id): id = DB.evolves_from[id]
	return id
static func young(a: Dictionary, b: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var c := Rules.new_beast(first_shape(a.id if rng.randf() < 0.5 else b.id), 1, rng)
	for s in c.gift:
		var roll := rng.randf()
		if roll < 0.42: c.gift[s] = a.gift[s]
		elif roll < 0.84: c.gift[s] = b.gift[s]
		if roll < 0.84 and rng.randf() < 0.25: c.gift[s] = mini(15, int(c.gift[s]) + 1)
	c.bond = 35.0; c.hp = float(Rules.stat(c, "hp")); c["met"] = "nursery"; return c
static func waiting() -> Dictionary: return Game.P.get("nursery", {})
static func days_left() -> int: return maxi(0, int(waiting().get("day", 0)) + DAYS - int(Game.P.day))
static func start(a: Dictionary, b: Dictionary) -> bool:
	if not waiting().is_empty() or why_not(a, b) != "" or not Game.pay(FEED): return false
	var rng := RandomNumberGenerator.new(); rng.randomize()
	Game.P["nursery"] = {"day": int(Game.P.day), "of": [Game.bname(a), Game.bname(b)], "ids": [a.id, b.id], "young": young(a, b, rng)}; Game.save(); return true
static func collect() -> Dictionary:
	if waiting().is_empty() or days_left() > 0: return {}
	var c: Dictionary = waiting().young; Game.P.erase("nursery"); Game.welcome(c); return c
