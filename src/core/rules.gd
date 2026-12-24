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

## What a beast was born good at: the gifts near the top of what there is.
static func gifted(b: Dictionary) -> Array:
	var out := []
	for s in [["hp", "Health"], ["atk", "Attack"], ["def", "Defence"], ["spd", "Speed"], ["focus", "Focus"]]: if int(b.gift.get(s[0], 0)) >= 12: out.append(s[1])
	return out
static func learnset(id: String, level: int) -> Array:
	var out := []
	for m in DB.beasts[id].moves:
		if int(m.level) <= level: out.append(m.id)
	return out

## After a change of shape: what the new shape cannot do is let go, and its own newest moves take the empty places.
static func settle_moves(b: Dictionary, fill := true) -> void:
	var can := learnset(b.id, int(b.level)); var had: int = b.get("moves", []).size()
	b.moves = b.get("moves", []).filter(func(m): return m in can)
	if not fill and b.moves.size() == had and had > 0: return
	var strikes := func(m): return int(DB.moves[m].power) > 0
	if not b.moves.any(strikes): for m in can: if strikes.call(m): b.moves.append(m); break
	can.reverse()
	for m in can: if b.moves.size() < 4 and not m in b.moves: b.moves.append(m)

static func stat(b: Dictionary, s: String) -> int:
	var base: float = DB.beasts[b.id].stats[s]
	var k := (0.30 + 0.70 * float(b.level) / 50.0) * (1.0 + float(b.gift.get(s, 0)) * 0.01) * (1.0 + float(b.get("bond", 0.0)) * 0.001)
	return int(round((base * 1.7 + 45.0) * k)) if s == "hp" else int(round((base + 12.0) * k))

## A beast that does the fighting keeps pace with its Warden: about eight fights a level in the middle of the road.
static func xp_for(level: int) -> int: return int(18.0 * pow(level, 1.48)) + 20
## About 45 bonds and fights lie between one chapter of the story and the next, all the way (docs/DESIGN.md has the sums).
static func warden_xp_for(level: int) -> int: return int(30.0 * pow(level, 1.18)) + 50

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
	# what it likes and dislikes about the place and the moment, and a companion that puts it at ease
	c *= pow(1.15, mini(2, ctx.get("good", []).size())) * pow(0.88, mini(2, ctx.get("bad", []).size())) * float(ctx.get("charm", 1.0))
	c *= clampf(1.0 - float(level - int(ctx.get("warden", 1))) * 0.03, 0.35, 1.1)
	c *= 1.0 + minf(0.9, float(ctx.get("familiarity", 0)) * 0.025)
	c *= pow(0.85, float(ctx.get("wary", 0))) * float(ctx.get("rhythm", 1.0))
	# every rarity has a ceiling that preparation can approach but never pass
	var cap: float = BOND_CEILING[d.rarity]
	return clampf(cap * (1.0 - exp(-c / cap)), 0.0, 0.92)

## what a beast's habit asks for: [when it holds, when it does not, what to do about it]
const HABIT_WORDS := {"near_fire": ["By a fire", "No fire", "Light a fire near it."], "at_night": ["Night", "Wants night", "Come back at night."], "at_dawn_dusk": ["Its hour", "Wants dusk", "Come at dawn or dusk."],
	"in_rain": ["Rain", "Wants rain", "Come back in rain."], "in_storm": ["Storm", "Wants a storm", "Come back in a storm."], "in_fog": ["Fog", "Wants fog", "Come back in fog."], "in_snow": ["Snow", "Wants snow", "Come back in snow."],
	"while_asleep": ["Asleep", "Wants sleep", "Catch it asleep."], "while_eating": ["Eating", "Not eating", "Catch it while it eats."], "unseen": ["Unseen", "It sees you", "Crouch and stay unseen."],
	"staggered": ["Off balance", "Steady", "Knock it off balance first."], "statused": ["Ailing", "Hale", "Give it an ailment first."], "low_hp": ["Nearly spent", "Too hale", "Wear it down much more."],
	"companion_same_element": ["Likes your beast", "Wants its kin", "Bring a beast of its element."], "companion_resting": ["Calm company", "Your beast stirs", "Call your beast off."], "high_ground": ["From above", "You stand low", "Throw from higher ground."], "in_water": ["In water", "On dry land", "Throw while in water."]}

const LIKE_WORDS := {"silence": "quiet", "shiny_things": "bright things", "warm_stones": "warm stone", "music": "music", "darkness": "darkness", "high_places": "heights", "sunlight": "sunlight", "wind": "wind", "rain": "rain",
	"shallow_water": "water", "moonlight": "moonlight", "mud": "mud", "fire": "fire", "strong_smells": "strong smells", "flowers": "flowers", "snow": "snow", "thunder": "thunder", "fog": "fog", "tall_grass": "tall grass",
	"smoke": "smoke", "cold": "cold", "heat": "heat", "crowds": "crowds", "loud_noise": "noise", "sudden_movement": "sudden moves"}
const LIKE_HELP := {"loud_noise": "Be quieter: no running, no fights near by.", "sudden_movement": "Walk, do not run or roll.", "crowds": "Find one that stands alone.", "fire": "Lead it away from the fire.", "smoke": "Lead it out of the smoke.",
	"rain": "Wait for the rain to pass.", "thunder": "Wait for the storm to pass.", "fog": "Wait for the fog to lift.", "wind": "Wait for the wind to drop.", "sunlight": "Come back when the sun is down.", "darkness": "Come back by day.", "shallow_water": "Draw it away from the water."}

## Why the odds stand as they do, the weightiest first: {good, icon, text, help (what to do, only when bad), w}.
static func bond_reasons(id: String, level: int, ctx: Dictionary) -> Array:
	var d: Dictionary = DB.beasts[id]
	var out := []
	var say := func(good: bool, icon: String, text: String, w: float, help := ""): out.append({"good": good, "icon": icon, "text": text, "w": w, "help": help})
	var cond: String = d.capture.condition_id
	var known: bool = ctx.get("known", true)
	var hp: float = clampf(ctx.get("hp", 1.0), 0.0, 1.0)
	if not (known and cond == "low_hp"):
		if hp <= 0.55: say.call(true, "heart", "Worn down", log(1.0 + 1.6 * (1.0 - hp)))
		else: say.call(false, "heart", "Still strong", log(2.6 / (1.0 + 1.6 * (1.0 - hp))), "Wear it down first.")
	var st: String = ctx.get("status", "")
	if st == "sleep" and cond != "while_asleep": say.call(true, "st:sleep", "Asleep", log(1.6))
	elif st in ["stun", "root"]: say.call(true, "st:" + st, "Held fast", log(1.35))
	elif st != "" and st != "sleep" and cond != "statused": say.call(true, "st:" + st, "Ailing", log(1.15))
	if ctx.get("winded", false): say.call(true, "stamina", "Out of breath", log(1.3) + 0.2)
	elif ctx.get("staggered", false) and cond != "staggered": say.call(true, "stamina", "Off balance", log(1.3))
	elif ctx.get("running", false): say.call(false, "stamina", "Has its breath", log(1.3) + 0.2, "Chase it until it tires.")
	var wary := int(ctx.get("wary", 0))
	if wary > 0: say.call(false, "dodge", "Wary", -log(0.85) * wary + (0.6 if wary >= 2 else 0.0), "It is wary now. Let it rest." if wary >= 2 else "Give it a moment to settle.")
	var bait: String = ctx.get("bait", "")
	if bait == "preferred": say.call(true, "bait", "Loves this food", log(1.5))
	elif bait == "liked": say.call(true, "bait", "Likes this food", log(1.2))
	else: say.call(false, "bait", "Not fed", 0.3, "Set out food it likes.")
	if cond != "none":
		if not known: say.call(false, "book", "Habits unknown", 0.45, "Watch its kind to learn its habits.")
		else:
			var h: Array = HABIT_WORDS[cond]
			var icon: String = {"near_fire": "campfire", "at_night": "wx:night", "in_rain": "wx:rain", "in_storm": "wx:storm", "in_fog": "wx:fog", "in_snow": "wx:snow", "unseen": "crouch"}.get(cond, "star5")
			if ctx.get("condition", false): say.call(true, icon, h[0], log(2.2))
			else: say.call(false, icon, h[1], log(2.2 / 0.7), h[2])
	if ctx.get("unseen", false) and cond != "unseen": say.call(true, "crouch", "Unaware", log(1.25))
	# its page has to be known before the likes can be read off the land
	if known:
		var ways := {"near_fire": ["fire"], "at_night": ["moonlight", "darkness"], "in_rain": ["rain"], "in_storm": ["thunder", "rain", "wind"], "in_fog": ["fog"], "in_snow": ["snow", "cold"], "high_ground": ["high_places"], "in_water": ["shallow_water"], "unseen": ["silence"]}
		for t in ctx.get("good", []): if not t in ways.get(cond, []): say.call(true, "heart", "Likes " + LIKE_WORDS[t], log(1.15) + 0.02); break
		for t in ctx.get("bad", []): say.call(false, "dodge", "Hates " + LIKE_WORDS[t], -log(0.88), LIKE_HELP.get(t, "Lead it somewhere else.")); break
	if float(ctx.get("charm", 1.0)) > 1.0: say.call(true, "heart", "At ease", log(1.12))
	var mine: float = DB.items[ctx.get("stone", "stone_rough")].power
	var best: float = ctx.get("best", mine)
	if best > mine + 0.01: say.call(false, "bondstone", "Weak stone", log(best / mine), "Throw your better stone.")
	elif mine > 1.01: say.call(true, "bondstone", "Fine stone", log(mine))
	elif d.rarity != "common": say.call(false, "bondstone", "Plain stone", 0.35, "Craft a finer bondstone.")
	var outrank := clampf(1.0 - float(level - int(ctx.get("warden", 1))) * 0.03, 0.35, 1.1)
	if outrank < 0.9: say.call(false, "levelup", "Outranks you", -log(outrank), "Grow as a Warden first.")
	out.sort_custom(func(a, b): return a.w > b.w)
	return out

## The one line after a stone breaks. rhythm: the product of the three taps.
static func bond_advice(reasons: Array, wary: int, rhythm: float) -> String:
	if wary >= 2: return "It is wary now. Let it rest."
	for r in reasons:
		if r.good: continue
		if rhythm < 0.8 and r.w < 0.5: break
		return r.help
	return "Tap as the ring meets the gold." if rhythm < 1.0 else "So close. Try again."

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
