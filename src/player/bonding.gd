class_name Bonding extends Node3D
## Throwing a bondstone and the tether ritual that follows. Success is decided by preparation, sharpened by rhythm.

signal done
var beast: Beast
var stone := ""
var phase := ""               # fly, pulse, wait, hush, end
var _heart := 0.0
var ring := 1.0               # 1 -> 0, tap when it meets the inner mark
var pulses := 0
var hits: Array = []
var chance := 0.0
var _ctx := {}                # how things stood when the stone was thrown
var why: Array = []           # the reasons for it, weightiest first (Rules.bond_reasons)
var _spd := 1.0
var _m: MeshInstance3D
var _tint := Color.WHITE
var _emit := 0.0
var _rune := 0.0
var _turn := 0.0
var _t := 0.0
const MARK := 0.32

static func context(b: Beast, stone_id: String) -> Dictionary:
	var pl: Player = Game.world.main.player
	var at := b.global_position; var good := Nature.liked(b.data.id, at, false, b); var bad := Nature.liked(b.data.id, at, true, b)
	return {"good": good, "bad": bad, "charm": Traits.bonding_help(), "hp": b.hp_ratio(), "status": top_status(b), "bait": b.bait if b.bait_t > 0.0 else "", "condition": condition(b), "unseen": b.state in ["graze", "eat", "idle", "wander", "sleep"] and b.senses(pl, b.global_position.distance_to(pl.global_position)) < 0.65, "staggered": b.stagger > 0.0 or b.winded > 0.0, "stone": stone_id, "warden": int(Game.P.level) + Trials.rank(), "wary": b.wary, "familiarity": int(Game.P.fam.get(b.data.id, 0)), "winded": b.winded > 0.0, "running": b.state == "flee" and b.winded <= 0.0, "known": int(Game.P.fam.get(b.data.id, 0)) >= 2 or Game.P.caught.has(b.data.id), "best": best_stone(stone_id)}
## The strongest stone to hand, counting the one in question.
static func best_stone(held: String) -> float:
	var p: float = DB.items[held].power
	for s in ["stone_firstborn", "stone_runed", "stone_carved", "stone_rough"]: if Game.count(s) > 0: p = maxf(p, float(DB.items[s].power))
	return p
static func top_status(b: Beast) -> String:
	if b.asleep(): return "sleep"
	for s in ["stun", "root", "chill", "daze", "poison", "burn", "soak", "bleed", "blind", "fear"]: if b.status.has(s): return s
	return ""
static func condition(b: Beast) -> bool:
	var W: World = Game.world; var pl: Player = W.main.player; var w := Game.weather_in(W.biome_at(b.global_position.x, b.global_position.z)); var c: Beast = pl.companion
	match b.def.capture.condition_id:
		"near_fire": return W.eco.near_fire(b.global_position) or (c != null and not c.dead and "ember" in c.def.elements and c.global_position.distance_to(b.global_position) < 8.0)
		"at_night": return Game.is_night()
		"at_dawn_dusk": return Game.active_now("dawn_dusk")
		"in_rain": return w in ["rain", "storm"]
		"in_storm": return w in ["storm", "sandstorm"]
		"in_fog": return w == "fog"
		"in_snow": return w == "snow"
		"while_asleep": return b.asleep()
		"while_eating": return b.state in ["graze", "eat"]
		"unseen": return b.state in ["graze", "eat", "idle", "wander", "sleep"] and (pl.crouching or b.senses(pl, b.global_position.distance_to(pl.global_position)) < 0.5)
		"staggered": return b.stagger > 0.0
		"statused": return not b.status.is_empty()
		"low_hp": return b.hp_ratio() < 0.25
		"companion_same_element": return c != null and not c.dead and c.def.elements.any(func(e): return e in b.def.elements)
		"companion_resting": return c == null or c.dead or (c.order_target == null and c.vel.length() < 0.5)
		"high_ground": return pl.global_position.y > b.global_position.y + 2.5
		"in_water": return W.height_at(b.global_position.x, b.global_position.z) < W.pool_level(b.global_position.x, b.global_position.z) - 0.05 or pl.swimming
	return true

func throw_at(b: Beast, id: String, from: Vector3) -> void:
	beast = b; stone = id; phase = "fly"; Game.P.stats.throws += 1; Sfx.play("throw"); if not Game.world.headless: _m = Game.world.place_static(id, from, 0.0, 1.3, self); _m.global_position = from
	else: _m = MeshInstance3D.new(); add_child(_m)
	_ctx = context(b, id); chance = Rules.bond_chance(b.data.id, b.data.level, _ctx); why = Rules.bond_reasons(b.data.id, b.data.level, _ctx)
	var T := maxf(0.25, from.distance_to(b.global_position) / 19.0); var tw := create_tween(); _m.visible = false; tw.tween_interval(0.17); tw.tween_callback(func(): _m.visible = true); tw.tween_method(func(k: float):
		if is_instance_valid(b): _m.global_position = from.lerp(b.mid(), k) + Vector3(0, sin(k * PI) * from.distance_to(b.global_position) * 0.16, 0); _m.rotation += Vector3(0.3, 0.2, 0); FX.one.put(FX.GLOW, _m.global_position, FX.any_dir() * 0.3, 0.4, 0.22, 0.03, Color("#8ff6ff"), 0.75), 0.0, 1.0, T); tw.tween_callback(_land)
func _land() -> void:
	if not is_instance_valid(beast) or beast.dead or beast.bonding: _finish(false, "The moment passed"); return
	if beast.echo: _finish(false, "An echo cannot be held"); return
	if beast.under > 0.0: _finish(false, "It had gone to ground"); return
	if beast.speed_dodge(): beast._provoked(Game.world.main.player); FX.one.number(beast.mid() + Vector3(0, .6, 0), "dodged", Color("#c0c8d0"), true); _finish(false, ""); return
	Net.hold(beast.nid, true); beast.bonding = true; beast.vel = Vector3.ZERO; beast.state = "alert"; beast.target = null; phase = "wait"; _t = 0.45; var c := Color("#8ff6ff"); FX.one.ring(beast.global_position, c, beast.model.radius() + 2.0, 0.8); Sfx.play("pulse", 0.7); _spd = 0.75 + float(beast.def.capture.difficulty) / 95.0
	_tint = FXElements.COL[beast.def.elements[0]][0] if FXElements.COL.has(beast.def.elements[0]) else c; _tint = Color(_tint); var r := beast.model.radius()
	FX.one.quake(beast.global_position, 0.22); FX.one.light(beast.mid(), c, 3.0); FX.one.put(FX.STAR, beast.mid(), Vector3.ZERO, 0.4, r * 1.4, r * 2.6, c, 0.6, 0, 0, 2.0)
# A stream of light runs from the Warden's hand to the stone, and a slow rune turns under the beast.
func _tether(dt: float) -> void:
	var F := FX.one; if not F.on: return
	var c := Color("#8ff6ff"); var a: Vector3 = Game.world.main.player.global_position + Vector3(0, 1.25, 0); var b := _m.global_position; var r := beast.model.radius(); _emit += dt * 34.0
	while _emit > 1.0:
		_emit -= 1.0; var side := FX.any_dir() * 0.55; var T := 0.42
		F.put(FX.GLOW, a + side * 0.12, (b - a) / T + side, T, 0.13, 0.05, c.lerp(_tint, randf()), 0.75, -side.y * 2.0 / T); if randf() < 0.3: F.put(FX.STAR, a.lerp(b, randf()) + side * 0.2, side * 0.5, 0.45, 0.10, 0.02, Color.WHITE, 0.6, 0, 1, 3)
		var g := randf() * TAU; if randf() < 0.35: F.put(FX.DOT, beast.global_position + Vector3(cos(g) * r * 1.3, 0.1, sin(g) * r * 1.3), Vector3(-sin(g) * 1.2, randf_range(0.8, 1.9), cos(g) * 1.2), 0.9, 0.09, 0.02, _tint.lightened(0.35), 0.5)
	_rune -= dt
	if _rune <= 0.0: _rune = 0.8; F.put(FX.FLAT + FX.RUNE, beast.global_position + Vector3(0, 0.14, 0), Vector3.ZERO, 1.15, r * 1.75, r * 1.85, c.lerp(_tint, 0.35), 0.35, 0, 0, 0.7, 1.0, _turn); _turn += 0.56
func _process(dt: float) -> void:
	if phase in ["pulse", "wait", "hush"] and not is_instance_valid(beast): _finish(false, "The moment passed"); return
	if phase in ["pulse", "wait", "hush"] and is_instance_valid(beast):
		_m.global_position = beast.mid() + Vector3(0, beast.model.height() * 0.7, 0); _m.rotation.y += dt * 4.0; beast.model.set_dissolve(0.0)
		_tether(dt)
		# the heart quickens with every try; before the last one the land goes quiet, and before the answer everything does
		if phase == "hush": Sfx.still(true)
		else:
			if pulses >= 2: Sfx.still()
			_heart -= dt
			if _heart <= 0.0: _heart = [0.92, 0.66, 0.46][mini(pulses, 2)]; Sfx.play("heart", 1.0 + pulses * 0.07, -7.0 + pulses * 2.0)
	if phase == "hush":
		_t -= dt
		if _t <= 0.0: _resolve()
	elif phase == "wait":
		_t -= dt
		if _t <= 0.0: phase = "pulse"; ring = 1.0; Sfx.rise(_spd * (1.0 + 0.18 * pulses))
	elif phase == "pulse":
		ring -= dt * _spd * (1.0 + 0.18 * pulses)
		if ring <= 0.0: tap()
func tap() -> void:
	if phase != "pulse": return
	var e := absf(ring - MARK); var q := 1.10 if e < 0.05 else (1.0 if e < 0.13 else 0.86); hits.append(q); pulses += 1
	Sfx.rise_stop(); Sfx.play("snap" if q > 0.9 else "dud", 1.0 + (pulses - 1) * 0.09, -5.0)
	if q > 1.05: Sfx.play("good", 1.0 + (pulses - 1) * 0.122, -9.0)
	beast.model.hurt(Vector3.ZERO, 0.6 if q <= 0.9 else 0.15)      # it strains against the tether
	var F := FX.one; var r := beast.model.radius(); var c := Color("#ffe08a") if q > 1.05 else (Color("#8ff6ff") if q > 0.9 else Color("#ff8a70")); F.put(FX.FLAT + FX.SHOCK, beast.global_position + Vector3(0, 0.2, 0), Vector3.ZERO, 0.55, r * 0.8, r * (3.2 if q > 1.05 else 2.4), c, 0.4); F.burst(_m.global_position, c, 16 if q > 1.05 else 8, 1.3, 0.4)
	if q > 1.05: F.light(beast.mid(), c, 3.0); F.quake(beast.global_position, 0.12)
	if pulses < 3: phase = "wait"; _t = 0.28
	else: phase = "hush"; _t = 0.85
func _resolve() -> void:
	phase = "end"; var k := 1.0; for h in hits: k *= h
	_ctx["rhythm"] = k; var c := Rules.bond_chance(beast.data.id, beast.data.level, _ctx)      # the taps count like all the rest: towards the ceiling, never past it
	if beast.kind == Beast.PUPPET: Net.ask_bond(beast.nid, c, self); return
	settle(randf() < c, beast.data)
func settle(ok: bool, data: Dictionary) -> void:
	if not is_instance_valid(beast): _finish(false, "Lost"); return
	if ok:
		var b := beast; Sfx.play("bond_won", 1.0, -4); Game.world.eco.hunted(b.global_position); Game.world.caves.lost(b); FXElements.ascend(FX.one, b.global_position, _tint.lightened(0.2), b.model.radius(), b.model.height(), 1.3); _homecoming(b); var d := data.duplicate(true); d.bond = 12.0 + (8.0 if b.bait == "preferred" else 0.0); d.hp = maxf(1.0, minf(d.hp, Rules.stat(d, "hp"))); if b.kind != Beast.PUPPET: Game.world.eco.shift_abundance(d.id, -0.06)
		Game.P.fam[d.id] = int(Game.P.fam.get(d.id, 0)) + 2; var tw := b.create_tween(); tw.tween_method(b.model.set_dissolve, 0.0, 1.0, 0.8); tw.tween_callback(b.queue_free); b.dead = true; Game.capture(d); _tell_swap(); _finish(true, "%s accepted the bond" % b.def.name)
	else:
		beast.bonding = false; beast.wary += 1; beast.settled = 0.0; Game.P.fam[beast.data.id] = int(Game.P.fam.get(beast.data.id, 0)) + 1; Sfx.play("bond_broke", 1.0, -4); FX.one.put(FX.BURST, _m.global_position, Vector3.ZERO, 0.3, 0.4, 1.5, Color("#ffb090"), 0.3); FX.one.quake(beast.global_position, 0.3)
		for i in FX.one.count(16): FX.one.put(FX.SHARD, _m.global_position, (FX.any_dir() + Vector3.UP * 0.4) * randf_range(3.0, 6.5), randf_range(0.5, 0.9), randf_range(0.10, 0.22), 0.05, Color("#8ff6ff").lerp(Color("#ff9a80"), randf()), 0.2, -13.0, 0.5, randf_range(-12, 12), 1.0, randf() * TAU)
		if beast.kind == Beast.WILD: beast._provoked(Game.world.main.player); beast.enraged = 16.0; if beast.def.ecology.temperament == "docile" and beast.wary < 2: beast.state = "flee"; beast._st = 6.0
		var k := 1.0
		for h in hits: k *= h
		_finish(false, "Broke free. " + Rules.bond_advice(why, beast.wary, k))      # what would have helped, as things stood at the throw
# the beast comes apart into light and flies home into the Warden's hand
func _homecoming(b: Beast) -> void:
	var F := FX.one; if not F.on: return
	var from := b.mid(); var r := b.model.radius(); var pl: Player = Game.world.main.player; var c := _tint
	for i in F.count(46):
		var o := from + FX.any_dir() * Vector3(r, b.model.height() * 0.5, r) * randf(); var T := randf_range(0.55, 0.95); var to := pl.global_position + Vector3(0, 1.2, 0); var arc := randf_range(3.0, 7.0)
		F.put(FX.GLOW if i % 3 else FX.STAR, o, (to - o) / T + Vector3(0, arc, 0), T, randf_range(0.12, 0.26), 0.05, c.lightened(randf() * 0.5), 0.65, -2.0 * arc / T, 0, randf_range(-5, 5), 1.0, 0.0, 0.55 + randf() * 0.65)
	F.after(1.75, func(): if is_instance_valid(pl): F.put(FX.STAR, pl.global_position + Vector3(0, 1.2, 0), Vector3.ZERO, 0.5, 0.3, 1.3, Color("#fff0b0"), 0.6, 0, 0, 2); F.burst(pl.global_position + Vector3(0, 1.2, 0), c, 14, 1.0, 0.5))
func _finish(ok: bool, text: String) -> void:
	phase = "end"; if text != "": Game.toast.emit(text, Color("#a8f8d0") if ok else Color("#ffc0a8"))
	done.emit(); queue_free()

## The first time there is a choice of beasts, say how to change them.
func _tell_swap() -> void:
	if Game.P.party.size() < 2 or Game.P.hints.has("swap_told"): return
	Game.P.hints["swap_told"] = true; var tell := func(): Game.toast.emit("Tap a small face on the right to change beasts, in a fight too", Color("#ffe6b0"))
	Game.get_tree().create_timer(4.0).timeout.connect(tell)
