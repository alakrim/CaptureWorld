class_name Bonding extends Node3D
## Throwing a bondstone and the tether ritual that follows. Success is decided by preparation, sharpened by rhythm.

signal done
var beast: Beast
var stone := ""
var phase := ""               # fly, pulse, wait, end
var ring := 1.0               # 1 -> 0, tap when it meets the inner mark
var pulses := 0
var hits: Array = []
var chance := 0.0
var _spd := 1.0
var _m: MeshInstance3D
var _beam: MeshInstance3D
var _t := 0.0
const MARK := 0.32

static func context(b: Beast, stone_id: String) -> Dictionary:
	var pl: Player = Game.world.main.player
	return {"hp": b.hp_ratio(), "status": top_status(b), "bait": b.bait if b.bait_t > 0.0 else "", "condition": condition(b), "unseen": b.state in ["graze", "eat", "idle", "wander", "sleep"] and b.senses(pl, b.global_position.distance_to(pl.global_position)) < 0.65, "staggered": b.stagger > 0.0, "stone": stone_id, "warden": int(Game.P.level), "wary": b.wary, "familiarity": int(Game.P.fam.get(b.data.id, 0))}
static func top_status(b: Beast) -> String:
	if b.asleep(): return "sleep"
	for s in ["stun", "root", "chill", "daze", "poison", "burn", "soak", "bleed", "blind", "fear"]: if b.status.has(s): return s
	return ""
static func condition(b: Beast) -> bool:
	var W: World = Game.world; var pl: Player = W.main.player; var w := Game.weather_in(W.biome_at(b.global_position.x, b.global_position.z)); var c: Beast = pl.companion
	match b.def.capture.condition_id:
		"near_fire": return W.eco.near_fire(b.global_position) or (c != null and not c.dead and "ember" in c.def.elements and c.global_position.distance_to(b.global_position) < 8.0)
		"at_night": return Game.is_night()
		"at_dawn_dusk": return Game.is_dusk()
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
		"in_water": return W.height_at(b.global_position.x, b.global_position.z) < -0.1 or pl.swimming
	return true

func throw_at(b: Beast, id: String, from: Vector3) -> void:
	beast = b; stone = id; phase = "fly"; Game.P.stats.throws += 1; Sfx.play("throw"); if not Game.world.headless: _m = Game.world.place_static(id, from, 0.0, 1.3, self); _m.global_position = from
	else: _m = MeshInstance3D.new(); add_child(_m)
	chance = Rules.bond_chance(b.data.id, b.data.level, context(b, id))
	var T := maxf(0.25, from.distance_to(b.global_position) / 19.0); var tw := create_tween(); _m.visible = false; tw.tween_interval(0.17); tw.tween_callback(func(): _m.visible = true); tw.tween_method(func(k: float):
		if is_instance_valid(b): _m.global_position = from.lerp(b.mid(), k) + Vector3(0, sin(k * PI) * from.distance_to(b.global_position) * 0.16, 0); _m.rotation += Vector3(0.3, 0.2, 0), 0.0, 1.0, T); tw.tween_callback(_land)
func _land() -> void:
	if not is_instance_valid(beast) or beast.dead or beast.bonding: _finish(false, "The moment passed"); return
	if beast.echo: _finish(false, "An echo cannot be held"); return
	if beast.speed_dodge(): beast._provoked(Game.world.main.player); FX.one.number(beast.mid() + Vector3(0, .6, 0), "dodged", Color("#c0c8d0"), true); _finish(false, ""); return
	beast.bonding = true; beast.vel = Vector3.ZERO; phase = "wait"; _t = 0.45; var c := Color("#8ff6ff"); FX.one.ring(beast.global_position, c, beast.model.radius() + 2.0, 0.8); Sfx.play("pulse", 0.7); _spd = 0.75 + float(beast.def.capture.difficulty) / 95.0
	if not Game.world.headless: _beam = MeshInstance3D.new(); _beam.mesh = CylinderMesh.new(); _beam.mesh.top_radius = 0.03; _beam.mesh.bottom_radius = 0.03; _beam.mesh.height = 1.0; _beam.material_override = FX.one._glow(c, 0.8); add_child(_beam)
func _process(dt: float) -> void:
	if phase in ["pulse", "wait"] and not is_instance_valid(beast): _finish(false, "The moment passed"); return
	if phase in ["pulse", "wait"] and is_instance_valid(beast):
		_m.global_position = beast.mid() + Vector3(0, beast.model.height() * 0.7, 0); _m.rotation.y += dt * 4.0; beast.model.set_dissolve(0.0); beast.model.speed = 0.0; beast.model.pose = "alert"; beast.model.animate(dt)
		if _beam: var a: Vector3 = Game.world.main.player.global_position + Vector3(0, 1.2, 0); var d := _m.global_position - a; _beam.global_position = a + d * 0.5; _beam.scale = Vector3(1, d.length(), 1); _beam.quaternion = Quaternion(Vector3.UP, d.normalized()); 
	if phase == "wait":
		_t -= dt
		if _t <= 0.0: phase = "pulse"; ring = 1.0
	elif phase == "pulse":
		ring -= dt * _spd * (1.0 + 0.18 * pulses)
		if ring <= 0.0: tap()
func tap() -> void:
	if phase != "pulse": return
	var e := absf(ring - MARK); var q := 1.10 if e < 0.05 else (1.0 if e < 0.13 else 0.86); hits.append(q); Sfx.play("pulse", 1.5 if q > 1.05 else (1.0 if q > 0.9 else 0.6)); FX.one.number(_m.global_position, "perfect" if q > 1.05 else ("good" if q > 0.9 else "slipping"), Color("#aef7ff") if q > 0.9 else Color("#ffb090")); pulses += 1
	if pulses < 3: phase = "wait"; _t = 0.28
	else: _resolve()
func _resolve() -> void:
	phase = "end"; var k := 1.0; for h in hits: k *= h
	var c := clampf(chance * k, 0.0, 0.92)
	if beast.kind == Beast.PUPPET: Net.ask_bond(beast.nid, c, self); return
	settle(randf() < c, beast.data)
func settle(ok: bool, data: Dictionary) -> void:
	if not is_instance_valid(beast): _finish(false, "Lost"); return
	if ok:
		var b := beast; Sfx.play("evolve"); FX.one.burst(b.mid(), Color("#8ff6ff"), 26, 2.0, 1.0); FX.one.ring(b.global_position, Color("#ffe08a"), 4.0, 0.9); var d := data.duplicate(true); d.bond = 12.0 + (8.0 if b.bait == "preferred" else 0.0); d.hp = maxf(1.0, minf(d.hp, Rules.stat(d, "hp"))); if b.kind != Beast.PUPPET: Game.world.eco.shift_abundance(d.id, -0.06)
		Game.P.fam[d.id] = int(Game.P.fam.get(d.id, 0)) + 2; var tw := b.create_tween(); tw.tween_method(b.model.set_dissolve, 0.0, 1.0, 0.8); tw.tween_callback(b.queue_free); b.dead = true; Game.capture(d); _finish(true, "%s accepted the bond" % b.def.name)
	else:
		beast.bonding = false; beast.wary += 1; Game.P.fam[beast.data.id] = int(Game.P.fam.get(beast.data.id, 0)) + 1; Sfx.play("fail"); FX.one.burst(_m.global_position, Color("#c0b8a8"), 10, 1.2)
		if beast.kind == Beast.WILD: beast._provoked(Game.world.main.player); beast.enraged = 16.0; if beast.def.ecology.temperament == "docile" and beast.wary < 2: beast.state = "flee"; beast._st = 6.0
		_finish(false, "%s broke the tether" % beast.def.name)
func _finish(ok: bool, text: String) -> void:
	phase = "end"; if text != "": Game.toast.emit(text, Color("#a8f8d0") if ok else Color("#ffc0a8"))
	done.emit(); queue_free()
