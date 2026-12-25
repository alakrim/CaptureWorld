class_name Ecosystem extends Node3D
## Keeps the land alive around every Warden: who lives here now, herds, hunts, baits, population pressure.

const MAX := [18, 28, 40]
const SPAWN_MIN := 48.0
const SPAWN_MAX := 105.0
const DESPAWN := 155.0
var beasts: Array[Beast] = []
var baits: Array = []         # {pos, item, node, t}
var fires: Array = []         # positions of campfires
var persons := {}             # peer id -> Player or RemotePlayer
var _next := 1
var _t := 0.0
var _herd := 1
var rng := RandomNumberGenerator.new()

var quiet := false            # while a rank trial is held nothing comes and nothing goes
func _ready() -> void: rng.randomize()
func person(id: int) -> Node3D: return persons.get(id)
func people() -> Array: return persons.values().filter(func(p): return is_instance_valid(p) and not p.get("downed"))
func nearest_person(p: Vector3) -> Node3D:
	var b: Node3D = null; var bd := 1e9
	for q in people(): var d: float = q.global_position.distance_squared_to(p); if d < bd: bd = d; b = q
	return b
func near(p: Vector3, r: float) -> Array: return beasts.filter(func(b): return is_instance_valid(b) and not b.dead and b.global_position.distance_squared_to(p) < r * r)
func leader_of(b: Beast) -> Beast:
	if b.herd == 0: return b
	for q in beasts: if is_instance_valid(q) and q.herd == b.herd and not q.dead: return q
	return b
func hunter_near(b: Beast, r: float) -> Beast:
	for q in beasts: if is_instance_valid(q) and not q.dead and q.state == "hunt" and q.target == b and q.global_position.distance_to(b.global_position) < r: return q
	for q in beasts: if is_instance_valid(q) and not q.dead and q.kind == Beast.WILD and q.def.ecology.temperament == "apex" and q != b and q.global_position.distance_to(b.global_position) < r * 0.8 and (q.herd == 0 or q.herd != b.herd): return q
	return null
func prey_near(b: Beast, r: float) -> Beast:
	var o := beasts.filter(func(q): return is_instance_valid(q) and not q.dead and q.kind == Beast.WILD and q.data.id in b.def.ecology.prey and not q.bonding and q.global_position.distance_to(b.global_position) < r and (q.loco != "water" or b.loco in ["water", "flying"]) and q.alt < 3.0); return o[0] if o.size() else null
func by_nid(n: int) -> Beast:
	for b in beasts: if is_instance_valid(b) and b.nid == n: return b
	return null

func bait_near(b: Beast, r: float) -> Dictionary:
	for q in baits: if q.item in b.def.likes and q.pos.distance_to(b.global_position) < r * (0.75 + 0.25 * float(DB.items[q.item].power)): return q      # a rare bait is smelt from further off
	return {}
func drop_bait(item: String, p: Vector3) -> void:
	p.y = Game.world.height_at(p.x, p.z); 
	if DB.items[item].kind == "lure": baits.append({"item": item, "pos": p, "t": LURE_TIME, "left": int(DB.items[item].power), "next": LURE_FIRST, "node": Game.world.place_static("old_lantern" if item == "lantern_lure" else "basket", p, 0.0, 1.0)}); return
	baits.append({"item": item, "pos": p, "t": 90.0, "node": Game.world.place_static("pickup", p, 0.0, 0.9)})
## A lure calls the rare beasts of its ground, one after the other; the deep one the biggest of them.
const LURE_TIME := 180.0
const LURE_FIRST := 12.0
func _call_rare(q: Dictionary, dt: float) -> void:
	q.next -= dt
	if q.next > 0.0 or int(q.left) < 1: return
	q.next = 30.0; var b := visitor(q.pos, q.item == "deep_lure")
	if b == null: q.next = 3.0; return
	q.left = int(q.left) - 1; b.state = "wander"; b.goal = q.pos + (b.global_position - q.pos).normalized() * 6.0; Game.toast.emit("Something rare has come to look", Color("#d8c0ff"))
## One of the rare beasts of this ground turns up near `at`.
func visitor(at: Vector3, big := false) -> Beast:
	var W: World = Game.world; var z := Atlas.at(at.x, at.z); var kinds: Array = (z.rare if not z.rare.is_empty() else z.beasts).filter(func(i): return DB.beasts.has(i))
	if kinds.is_empty(): return null
	var id: String = kinds[rng.randi() % kinds.size()]; var wet: bool = DB.beasts[id].ecology.locomotion == "water"; var lo := int(z.levels[0]); var hi := maxi(lo, int(z.levels[1]))
	for i in 40:
		var a := rng.randf() * TAU; var q := at + Vector3(cos(a), 0, sin(a)) * rng.randf_range(18.0, 32.0); q.y = W.height_at(q.x, q.z)
		if wet and q.y > -0.8 or not wet and (q.y < 0.4 or W.normal_at(q.x, q.z).y < 0.8 or absf(q.y - at.y) > 14.0) or Towns.inside(q, 2.0): continue
		var b := spawn(id, hi + 1 if big else rng.randi_range(lo, hi), q); Sfx.voice(b, -4.0, 0.9); return b
	return null
func eat_bait(q: Dictionary) -> void: q.node.queue_free(); baits.erase(q)
func near_fire(p: Vector3) -> bool: return fires.any(func(f): return f.distance_to(p) < 13.0)

## population pressure: 1 = healthy. Over-hunting an area empties it, leaving it alone brings it back.
func abundance(id: String) -> float: return float(Game.P.abundance.get(id, 1.0))
func shift_abundance(id: String, d: float) -> void: Game.P.abundance[id] = clampf(abundance(id) + d, 0.12, 1.4)

## Hunted ground: every beast felled or befriended leaves its place empty until the ground's own time has passed (respawn_min
## in data/zones.json), so a hunt thins a ground out and a walk elsewhere finds it full again.
var _gone := {}               # ground -> when each of its beasts went, in seconds
func hunted(p: Vector3) -> void:
	var Z := Atlas.at(p.x, p.z); if not _gone.has(Z.id): _gone[Z.id] = []
	_gone[Z.id].append(Time.get_ticks_msec() * 0.001)
	if missing(p) == QUIET: Game.toast.emit("%s grows quiet. Its beasts return in about %d minutes" % [Z.name, int(Z.get("respawn_min", 4))], Color("#cfe0c8"))
const QUIET := 8
func missing(p: Vector3) -> int:
	var Z := Atlas.at(p.x, p.z); if not _gone.has(Z.id): return 0
	var since: float = Time.get_ticks_msec() * 0.001 - float(Z.get("respawn_min", 4)) * 60.0
	_gone[Z.id] = _gone[Z.id].filter(func(t): return t > since); return _gone[Z.id].size()
## A road runs here or within 20 m: nothing that attacks lies in wait on it, and only the weaker half of the ground.
func by_road(p: Vector3) -> bool:
	for o in [Vector2.ZERO, Vector2(20, 0), Vector2(-20, 0), Vector2(0, 20), Vector2(0, -20)]: if Game.world.trodden(p.x + o.x, p.z + o.y) > 0.4: return true
	return false

func weight(id: String, biome: String) -> float:
	var d: Dictionary = DB.beasts[id]; var w: float = Rules.RARITY_WEIGHT[d.rarity] * abundance(id) * (1.0 if d.habitat.biomes[0] == biome else 0.4) * [1.0, 0.45, 0.16][d.stage - 1]
	if not Game.active_now(d.habitat.active): w *= 0.22
	var wx: Array = d.habitat.weather
	if wx.size() > 0: w *= 1.6 if Game.weather_in(biome) in wx else 0.45
	return w
## Who comes to a spot: the beasts of that hunting ground, its rare ones seldom; in the water whoever swims there.
func pick_at(p: Vector3, biome: String, water: bool) -> String:
	var Z := Atlas.at(p.x, p.z); var c := {}; var tot := 0.0
	for id in Z.beasts + Z.rare:
		if DB.beasts.has(id) and (DB.beasts[id].ecology.locomotion == "water") == water: c[id] = weight(id, biome) * (1.0 if id in Z.beasts else 0.5); tot += c[id]
	if tot <= 0.0: return "" if not water and not Z.beasts.is_empty() else pick(biome, water)
	var r := rng.randf() * tot
	for id in c: r -= c[id]; if r <= 0.0: return id
	return c.keys()[0]
func pick(biome: String, water: bool) -> String:
	var tot := 0.0; var c := {}
	for id in DB.by_biome[biome]: if (DB.beasts[id].ecology.locomotion == "water") == water: c[id] = weight(id, biome); tot += c[id]
	if tot <= 0.0: return ""
	var r := rng.randf() * tot
	for id in c: r -= c[id]; if r <= 0.0: return id
	return c.keys()[0]
func level_for(id: String, biome: String, p: Vector3) -> int:
	var Z := Atlas.at(p.x, p.z)
	if not Z.beasts.is_empty(): return rng.randi_range(int(Z.levels[0]), int(Z.levels[1]))      # the ground decides, not the kind
	var L: Array = DB.beasts[id].habitat.level_range; var v := rng.randi_range(L[0], L[1])
	if biome != DB.beasts[id].habitat.biomes[0]:   # visitors match the danger of where they are found
		var lo := 99; var hi := 1
		for q in DB.by_biome[biome]: if DB.beasts[q].habitat.biomes[0] == biome and DB.beasts[q].rarity != "mythic": lo = mini(lo, DB.beasts[q].habitat.level_range[0]); hi = maxi(hi, DB.beasts[q].habitat.level_range[1])
		v = clampi(v, lo, hi)
	if biome == "verdant_vale": v = clampi(v, 1, 3 + int(p.distance_to(Vector3(0, p.y, 360)) / 26.0))   # gentle near the Hearthwall
	return maxi(1, v)
## The country about the Hearthwall is gentle for good: nothing within 140 m that attacks or has changed its shape, and
## further out in the Vale a grown form is met only where the beasts are as strong as it should be.
const GENTLE := 140.0
func fits(id: String, level: int, p: Vector3) -> bool:
	var d: Dictionary = DB.beasts[id]
	if int(d.stage) > 1 and level < int(d.habitat.level_range[0]) - 6: return false
	return p.distance_to(Game.world.site_pos("hearthwall")) > GENTLE or int(d.stage) == 1 and d.ecology.temperament in ["docile", "skittish", "curious"]
func spawn(id: String, level: int, p: Vector3, herd := 0, echo := false) -> Beast:
	var b := Beast.new(); b.echo = echo; b.nid = _next; _next += 1; b.herd = herd; add_child(b); p.y = Game.world.height_at(p.x, p.z); b.setup(Rules.new_beast(id, level, rng), Beast.WILD, p); if echo: b.data.hp = b.max_hp()
	b.fell.connect(_on_fell); beasts.append(b); if b.loco == "flying" and rng.randf() < 0.6: b.alt = rng.randf_range(8, 18); b.alt_goal = b.alt; b.state = "wander"; b.goal = p + Vector3(rng.randf_range(-40, 40), 0, rng.randf_range(-40, 40)); b._st = 8.0
	return b
## `later` puts the herd on the waiting list instead: one of them comes into the world each frame.
func try_spawn(around: Vector3, first := false, later := false) -> int:
	var W: World = Game.world; var a := rng.randf() * TAU; var dir := Vector3(cos(a), 0, sin(a)); var cam := W.get_viewport().get_camera_3d(); var unseen := cam != null and dir.dot(-cam.global_basis.z) < 0.2
	var r := rng.randf_range(26.0 if unseen or first else SPAWN_MIN, SPAWN_MAX if not first else 80.0); var p := around + dir * r
	if absf(p.x) > 1580 or absf(p.z) > 1580: return 0
	var h := W.height_at(p.x, p.z); var water := h < -1.0
	if not water and (h < 0.3 or W.normal_at(p.x, p.z).y < 0.8) or W.site_near(p, 30.0) == "hearthwall" or Towns.inside(p, 8.0): return 0
	var bio := W.biome_at(p.x, p.z); var id := pick_at(p, bio, water); if id == "": return 0
	var d: Dictionary = DB.beasts[id]
	var n := rng.randi_range(d.ecology.group_size[0], d.ecology.group_size[1]); n = mini(n, 6); _herd += 1
	# of a few spots about there, the one its page describes: ledges for the climbers, reeds for the waders
	var here := Nature.suits(id, p)
	for i in 4:
		if here >= 1.0: break
		var o: Vector3 = p + Vector3(rng.randf_range(-22, 22), 0, rng.randf_range(-22, 22)); var oh := W.height_at(o.x, o.z)
		if (oh < -1.0) != water or not water and (oh < 0.3 or W.normal_at(o.x, o.z).y < 0.72) or W.biome_at(o.x, o.z) != bio or Atlas.at(o.x, o.z).id != Atlas.at(p.x, p.z).id or not (first or unseen) and o.distance_to(around) < SPAWN_MIN: continue
		var s := Nature.suits(id, o); if s > here: here = s; p = o
	var lv := level_for(id, bio, p)
	if by_road(p):
		if d.ecology.temperament in ["aggressive", "apex"]: return 0
		var Z := Atlas.at(p.x, p.z); if not Z.beasts.is_empty(): lv = mini(lv, (int(Z.levels[0]) + int(Z.levels[1])) / 2)
	if not fits(id, lv, p): return 0
	for i in n:
		var q: Vector3 = p + Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * (1.5 + d.visual.size * 1.6) * (1.0 if i else 0.0); var hh := W.height_at(q.x, q.z)
		if (hh < -0.8) != water or W.site_near(q, 30.0) == "hearthwall" or Towns.inside(q, 4.0): continue
		var kin := [id, maxi(1, lv - (rng.randi_range(0, 2) if i else 0)), q, _herd if n > 1 else 0]
		if later: _born.append(kin)
		else: spawn(kin[0], kin[1], kin[2], kin[3])
	return n
## The check every 0.6 s, a little of it each frame: first who has strayed too far, then round one Warden after another.
var _born: Array = []         # herd members waiting to come into the world
var _round: Array = []        # Wardens this round has still to look after
var _strays := -1             # next beast to be looked at for leaving, -1 when that is done
const PER_FRAME := 8
func _process(dt: float) -> void:
	_t -= dt
	for q in baits.duplicate():
		q.t -= dt
		if q.t <= 0.0: eat_bait(q)
		elif q.has("left") and Net.is_authority(): _call_rare(q, dt)
	if _t <= 0.0:
		_t = 0.6; beasts = beasts.filter(func(b): return is_instance_valid(b))
		if not Net.is_authority() or quiet: _born.clear(); _round.clear(); _strays = -1; return
		_round = people(); _strays = 0
		if rng.randf() < 0.05: for id in Game.P.abundance.keys(): Game.P.abundance[id] = move_toward(float(Game.P.abundance[id]), 1.0, 0.01)
		return
	if not Net.is_authority(): _born.clear(); _round.clear(); _strays = -1; return      # a guest since the last check: what was still to be born is the host's business now
	if _strays >= 0:
		for i in range(_strays, mini(_strays + PER_FRAME, beasts.size())):
			var b := beasts[i]
			if not is_instance_valid(b) or b.kind != Beast.WILD or b.echo or b.bonding: continue
			var q := nearest_person(b.global_position); if q == null or q.global_position.distance_to(b.global_position) > DESPAWN: b.queue_free()
		_strays += PER_FRAME
		if _strays >= beasts.size(): _strays = -1
	elif not _born.is_empty():
		if quiet: _born.clear(); return
		var k: Array = _born.pop_front(); spawn(k[0], k[1], k[2], k[3])
	elif not _round.is_empty():
		var q: Node3D = _round.pop_back()
		if quiet or not is_instance_valid(q) or City.holds(q.global_position): return
		var c := near(q.global_position, 130.0).filter(func(b): return b.kind == Beast.WILD).size(); if c < maxi(4, MAX[Game.quality] - missing(q.global_position)): try_spawn(q.global_position, false, true)
func _on_fell(b: Beast, by: Beast) -> void:
	if b.kind == Beast.WILD and not b.echo and not b.trial: hunted(b.global_position)
	Game.world.main.beast_fell(b, by)
