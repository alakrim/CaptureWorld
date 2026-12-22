class_name Rules
## Pure game rules. No nodes, no state, so everything here can be tested headless.

const RARITY_COLOR := {"common": Color("#c9d3cf"), "uncommon": Color("#7fd08a"), "rare": Color("#6fb4f2"), "epic": Color("#c98af0"), "mythic": Color("#ffc65a")}
const RARITY_WEIGHT := {"common": 100.0, "uncommon": 38.0, "rare": 11.0, "epic": 2.6, "mythic": 0.0}
const BOND_CEILING := {"common": 0.94, "uncommon": 0.84, "rare": 0.64, "epic": 0.42, "mythic": 0.28}
const MAX_LEVEL := 70

static func new_beast(id: String, level: int, rng: RandomNumberGenerator = null) -> Dictionary:
	if rng == null: rng = RandomNumberGenerator.new(); rng.randomize()
	var gift := {}
	for s in ["hp", "atk", "def", "spd", "focus"]: gift[s] = rng.randi_range(0, 15)
	var b := {"uid": "%x%x" % [rng.randi(), rng.randi()], "id": id, "level": level, "xp": 0, "bond": 10.0, "gift": gift, "moves": learnset(id, level).slice(-4),
		"wins": 0, "fed": 0, "walked": 0.0, "name": "", "job": "", "hp": 1.0}
	b.hp = float(stat(b, "hp"))
	return b

static func learnset(id: String, level: int) -> Array:
	var out := []
	for m in DB.beasts[id].moves:
		if int(m.level) <= level: out.append(m.id)
	return out

static func stat(b: Dictionary, s: String) -> int:
	var base: float = DB.beasts[b.id].stats[s]
	var k := (0.30 + 0.70 * float(b.level) / 50.0) * (1.0 + float(b.gift.get(s, 0)) * 0.01) * (1.0 + float(b.get("bond", 0.0)) * 0.001)
	return int(round((base * 1.7 + 45.0) * k)) if s == "hp" else int(round((base + 12.0) * k))

static func xp_for(level: int) -> int: return int(18.0 * pow(level, 1.75)) + 20
static func warden_xp_for(level: int) -> int: return int(55.0 * pow(level, 1.6)) + 40

static func xp_yield(id: String, level: int) -> int:
	var t := 0.0
	for v in DB.beasts[id].stats.values(): t += v
	return int(t * 0.045 * pow(level, 0.95) * {"common": 1.0, "uncommon": 1.15, "rare": 1.4, "epic": 1.9, "mythic": 3.0}[DB.beasts[id].rarity])

static func damage(att: Dictionary, def: Dictionary, move_id: String, rnd: float, atk_mul := 1.0, def_mul := 1.0) -> Dictionary:
	var m: Dictionary = DB.moves[move_id]
	var ad: Dictionary = DB.beasts[att.id]
	var special: bool = m.kind in ["projectile", "area"]
	var a := float(stat(att, "atk")) * (0.6 if special else 1.0) + float(stat(att, "focus")) * (0.4 if special else 0.0)
	var e := DB.effect(m.element, DB.beasts[def.id].elements)
	var own := 1.2 if m.element in ad.elements else 1.0
	var crit := rnd > 0.94
	var d := float(m.power) * 0.24 * pow(a * atk_mul / maxf(1.0, stat(def, "def") * def_mul), 0.75) * (0.45 + float(att.level) / 42.0) * e * own * (1.5 if crit else 1.0) * (0.92 + 0.16 * rnd)
	return {"amount": maxf(1.0, d), "effect": e, "crit": crit}

## ---- bonding ----------------------------------------------------------------
## ctx: hp (0..1), status, bait ("preferred"/"liked"/""), condition (bool), unseen, staggered, stone (item id),
##      warden (level), wary (failed tries on this one), familiarity (0..30), rhythm (0.7..1.3)
static func bond_chance(id: String, level: int, ctx: Dictionary) -> float:
	var d: Dictionary = DB.beasts[id]
	var c := 0.31 * exp(-float(d.capture.difficulty) / 22.0) * float(DB.items[ctx.get("stone", "stone_rough")].power)
	c *= 1.0 + 1.6 * (1.0 - clampf(ctx.get("hp", 1.0), 0.0, 1.0))
	var st: String = ctx.get("status", "")
	c *= {"sleep": 1.6, "stun": 1.35, "root": 1.35, "": 1.0}.get(st, 1.15)
	c *= {"preferred": 1.5, "liked": 1.2}.get(ctx.get("bait", ""), 1.0)
	if d.capture.condition_id != "none": c *= 2.2 if ctx.get("condition", false) else 0.7
	if ctx.get("unseen", false): c *= 1.25
	if ctx.get("staggered", false): c *= 1.3
	c *= clampf(1.0 - float(level - int(ctx.get("warden", 1))) * 0.03, 0.35, 1.1)
	c *= 1.0 + minf(0.9, float(ctx.get("familiarity", 0)) * 0.025)
	c *= pow(0.85, float(ctx.get("wary", 0))) * float(ctx.get("rhythm", 1.0))
	# every rarity has a ceiling that preparation can approach but never pass
	var cap: float = BOND_CEILING[d.rarity]
	return clampf(cap * (1.0 - exp(-c / cap)), 0.0, 0.92)

static func chance_word(c: float) -> String:
	for q in [[0.02, "Hopeless"], [0.06, "Faint"], [0.14, "Slim"], [0.28, "Uncertain"], [0.5, "Promising"], [0.75, "Strong"]]:
		if c < q[0]: return q[1]
	return "Almost willing"

## ---- evolution --------------------------------------------------------------
static func evolution_checks(b: Dictionary, world: Dictionary, inv: Dictionary) -> Array:
	var ev: Variant = DB.beasts[b.id].evolution
	if not ev: return []
	var out := [["Level %d" % ev.level, int(b.level) >= int(ev.level)], ["Bond %d" % ev.bond, float(b.bond) >= float(ev.bond)]]
	if ev.item: out.append([DB.item_name(ev.item), int(inv.get(ev.item, 0)) > 0])
	if ev.condition_id: out.append([ev.condition, evo_condition(ev.condition_id, b, world)])
	return out

static func evo_condition(id: String, b: Dictionary, w: Dictionary) -> bool:
	if id.begins_with("weather_"): return w.get("weather", "") == id.trim_prefix("weather_")
	if id.begins_with("in_biome_"): return w.get("biome", "") == id.trim_prefix("in_biome_")
	match id:
		"at_night": return w.get("night", false)
		"at_day": return not w.get("night", false)
		"at_dawn_dusk": return w.get("dusk", false)
		"battles_won_25": return int(b.wins) >= 25
		"battles_won_60": return int(b.wins) >= 60
		"captures_witnessed_10": return int(b.get("witnessed", 0)) >= 10
		"distance_travelled_20km": return float(b.walked) >= 20000.0
		"fed_favourite_15": return int(b.get("fed_fav", 0)) >= 15
		"at_altar": return w.get("altar", "") != ""
	return true
