class_name Trade
## The travelling carter: barter only. He stands at Hearthwall every third day from morning to dusk,
## and what he has in the handcart depends on the day alone, so every Warden sees the same.

const PATH := "res://data/trades.json"
const EVERY := 3                 # days between visits; the first is day 2
const FROM := 0.27               # clock: morning
const UNTIL := 0.77              # dusk
const STOCK := 2                 # times each offer can be taken in one visit
const NAME := "Osk the carter"
const GREET := ["My friend! My favourite customer! Look, look, everything must go. No coins, please, I only swap.",
	"You again! Wonderful! For you I have something special. I say that to everybody, but for you it's true.",
	"Come closer, come closer. Fresh today! Well, fresh this week. What have you got for me?",
	"Oh, that is a handsome bag. What's in the bag? Shall we swap? Let's swap."]
const DONE := ["A pleasure! Tell your friends!", "Sold! I mean, swapped!", "Beautiful. You've got an eye, you know that?"]
const LATE := "Quick, quick, friend, I'm packing up! Last chance until I'm back!"

static var _data := {}
static func data() -> Dictionary:
	if _data.is_empty(): _data = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _data

static var who := "npc_trader"     # whose counter is open
static func shop() -> Dictionary: return data().shops.get(who, {})
static func is_here(day: int, clock: float) -> bool:
	return day % EVERY == 2 and clock >= FROM and clock < UNTIL

## Three to five offers for the visit on `day`: two anyone can take, the rest from further afield.
static func offers(day: int) -> Array:
	var near := []
	var far := []
	if not shop().is_empty(): return shop().offers      # a stall in a town has the same goods every day
	for o in data().offers: (far if o.has("biome") or o.has("level") else near).append(o)
	var r := RandomNumberGenerator.new()
	r.seed = hash("carter/%d" % day)
	var n := r.randi_range(3, 5)
	var out := []
	for pool in [[near, 2], [far, n - 2]]:
		var left: Array = pool[0].duplicate()
		for i in pool[1]: out.append(left.pop_at(r.randi() % left.size()))
	return out

## Why this Warden cannot have it yet, or "".
static func locked(o: Dictionary) -> String:
	if o.has("biome") and not Game.P.biomes.has(o.biome): return "Walk %s first" % DB.biomes[o.biome].name
	if int(Game.P.level) < int(o.get("level", 1)): return "Warden level %d" % int(o.level)
	return ""

static func stock(o: Dictionary) -> int:
	var t: Dictionary = Game.P.get("traded", {})
	return STOCK - (int(t.n.get(o.id, 0)) if not t.is_empty() and int(t.day) == int(Game.P.day) else 0)

static func can(o: Dictionary) -> bool:
	return locked(o) == "" and stock(o) > 0 and Game.can_pay(o.give)

static func take(o: Dictionary) -> bool:
	if not can(o) or not Game.pay(o.give): return false
	var t: Dictionary = Game.P.get("traded", {})
	if t.is_empty() or int(t.day) != int(Game.P.day): t = {"day": int(Game.P.day), "n": {}}
	t.n[o.id] = int(t.n.get(o.id, 0)) + 1
	Game.P["traded"] = t
	var line := PackedStringArray()
	for i in o.get:
		Game.give(i, int(o.get[i]), true)
		line.append("+%d %s" % [int(o.get[i]), DB.item_name(i)])
	Game.toast.emit("  ·  ".join(line), Color("#e8f4d8"))
	Sfx.play("good", 1.1, -9.0)
	Game.save()
	return true

## What an item is worth in the island's plainest goods: listed if found, summed from its parts if made.
static func worth(id: String) -> float:
	var it: Dictionary = DB.items[id]
	if it.recipe.is_empty(): return float(data().worth.get(id, 0))
	var sum := 0.0
	for k in it.recipe: sum += worth(k) * float(it.recipe[k])
	return sum / (2.0 if id == "stone_rough" else 1.0)

static func value(goods: Dictionary) -> float:
	var sum := 0.0
	for k in goods: sum += worth(k) * float(goods[k])
	return sum
