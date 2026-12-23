class_name Traits
## Signature traits: `ability` in the beast data is {"id": one of the kinds below, "at": where it holds (haunt, shelter), "name", "text"}.
## Every number of every kind stands here, so a fight can be read from one page.

const KINDS := ["haunt", "shelter", "thorns", "patience", "last_stand", "fury", "ambush", "cruel", "lingering", "clean", "mend", "quick", "arc", "toll", "drain", "dive", "mirage",
	"kinship", "forager", "fleet", "hush", "charm", "keen", "diligent", "husk", "reflect"]

static func of(b: Beast) -> Dictionary: return b.def.get("ability", {})
static func id(b: Beast) -> String: return b.def.get("ability", {}).get("id", "")
static func has(b: Variant, k: String) -> bool: return b is Beast and is_instance_valid(b) and not b.dead and id(b) == k
## Is the place or the hour it is known for here now? Asked once a second and kept.
static func home(b: Beast) -> bool: return id(b) == "haunt" and b.at_home

## Harm dealt by `a` to `t`, as a factor.
static func dealt(a: Beast, t: Beast) -> float:
	match id(a):
		"haunt": return 1.22 if a.at_home else 1.0
		"last_stand": return 1.2 if a.hp_ratio() < 0.35 else 1.0
		"fury": return 1.0 + 0.45 * (1.0 - a.hp_ratio())
		"cruel": return 1.3 if not t.status.is_empty() or t.winded > 0.0 else 1.0
		"ambush": return 1.6 if not a.sprung.has(t.get_instance_id()) else 1.0
		"kinship": return 1.0 + 0.07 * minf(3.0, a.kin_near)
	return 1.0
## Harm that reaches `b`, as a factor.
static func taken(b: Beast, kind: String) -> float:
	match id(b):
		"haunt": return 0.9 if b.at_home else 1.0
		"patience": return 0.86
		"last_stand": return 0.62 if b.hp_ratio() < 0.35 else 1.0
		"husk": return 0.35 if b.husk_t <= 0.0 else 1.0
		"reflect": return 0.8 if kind in ["projectile", "area"] else 1.0
	return 1.0
static func crit(a: Beast) -> float: return 0.16 if id(a) == "keen" else 0.0
static func dodges(b: Beast) -> bool: return b.under > 0.0 or (id(b) == "mirage" and b.can_act() and randf() < 0.2)
static func ail_chance(a: Beast, b: Beast) -> float: return (1.5 if id(a) == "lingering" else 1.0) * (0.6 if id(b) == "clean" else 1.0)
static func ail_time(a: Beast, b: Beast) -> float: return (1.5 if id(a) == "lingering" else 1.0) * (0.5 if id(b) == "clean" else 1.0)

## After a blow of `a` has done `amt` to `b`.
static func struck(a: Beast, b: Beast, M: Dictionary, amt: float) -> void:
	if a.sprung.size() > 24: a.sprung.clear()
	a.sprung[b.get_instance_id()] = true
	if amt <= 0.0: return
	var F := FX.one
	match id(a):
		"quick": a.buffs["haste"] = maxf(a.buffs.get("haste", 0.0), 2.5)
		"drain": var h := minf(amt * 0.22, a.max_hp() * 0.06); a.data.hp = minf(a.max_hp(), a.data.hp + h)
		"arc", "toll":
			a.beats += 1
			if a.beats >= 3:
				a.beats = 0
				if id(a) == "toll":
					F.ring(b.global_position, FXElements.col(M.element, 1), b.model.radius() + 2.2, 0.5); Sfx.at("hit_stone", b.global_position, 0.6, -6.0)
					if b.kind != Beast.PUPPET: b.interrupt(); b.add_status("daze", 3.0)
				else:
					F.ring(b.global_position, FXElements.col(M.element, 1), 5.0, 0.5)
					for q in Combat.foes(a, 9.0): if q is Beast and q != b and q.kind != Beast.PUPPET and q.global_position.distance_to(b.global_position) < 6.5: q.hit(amt * 0.4, a, 1.0, false)
	match id(b):
		"thorns": if M.kind in ["melee", "dash"] and b.kind != Beast.PUPPET: _back(b, a, amt * 0.22)
		"reflect": if M.kind in ["projectile", "area"] and b.kind != Beast.PUPPET: _back(b, a, amt * 0.3)
		"husk": if b.husk_t <= 0.0: b.husk_t = 12.0
		"dive": if b.under <= 0.0 and b.dive_t <= 0.0 and b.hp_ratio() < 0.45 and not b.dead: b.dive(a)
# A blow given back never fells: it is a sting, not a victory.
static func _back(b: Beast, a: Beast, amt: float) -> void:
	amt = minf(amt, a.data.hp - 1.0)
	if amt < 1.0 or a.dead or a.bonding: return
	a.data.hp -= amt; FX.one.number(a.mid(), str(int(ceil(amt))), Color("#d8c8a0"))

## Once a second, on whoever owns the beast.
static func tick(b: Beast) -> void:
	var a := of(b)
	match a.get("id", ""):
		"haunt": b.at_home = Nature.holds(a.at, b.global_position, b)
		"mend":
			if b.kind == Beast.COMPANION:
				var pl: Node3D = Game.world.eco.person(b.owner_id)
				if pl is Player and not pl.downed and pl.global_position.distance_to(b.global_position) < 12.0 and Game.P.hp > 0.0: Game.P.hp = minf(Game.max_hp(), Game.P.hp + Game.max_hp() * 0.006)
			if b.data.hp > 0.0: b.data.hp = minf(b.max_hp(), b.data.hp + b.max_hp() * 0.006)
		"kinship":
			if b.kind == Beast.COMPANION: b.kin_near = Game.P.party.filter(func(q): return q.uid != b.data.uid and q.hp > 0 and DB.beasts[q.id].elements.any(func(e): return e in b.def.elements)).size()
			else: b.kin_near = Game.world.eco.near(b.global_position, 20.0).filter(func(q): return q != b and q.herd == b.herd and b.herd != 0 and not q.dead).size()

## What the beast at the Warden's side does for them.
static func beside() -> Beast:
	var M: Variant = Game.world.main if Game.world else null
	var c: Variant = M.player.companion if M and M.player else null
	return c if is_instance_valid(c) and not c.dead else null
static func shelters(from: String) -> bool: var c := beside(); return c != null and id(c) == "shelter" and of(c).at == from
static func bonding_help() -> float: return 1.12 if has(beside(), "charm") else 1.0
static func hush() -> float: return 0.75 if has(beside(), "hush") else 1.0
static func forage() -> int: return 1 if has(beside(), "forager") and randf() < 0.35 else 0
