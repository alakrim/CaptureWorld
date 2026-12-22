class_name Combat
## Turns a move into motion, visuals and consequences.

static func use(a: Beast, id: String, t: Node3D) -> void:
	if not a.can_act() or a._cast > 0.0 or a.cds.has(id): return
	var M: Dictionary = DB.moves[id]; if is_instance_valid(t) and t != a: a._face(t.global_position - a.global_position, 1.0)
	var ti := _id(t); a.start_cast(id, func(): _go(a, id, M, _node(ti)))
	if a.kind == Beast.COMPANION: Net.show_move(id)
# Delayed blows keep ids, not nodes: either side may be gone when the blow lands.
static func _id(n: Variant) -> int: return n.get_instance_id() if is_instance_valid(n) else 0
static func _node(i: int) -> Node3D: return instance_from_id(i) as Node3D if is_instance_id_valid(i) else null
static func _late(ai: int, ti: int, id: String) -> void:
	var a := _node(ai); var t := _node(ti)
	if a and t: strike(a, id, t)
static func _go(a: Beast, id: String, M: Dictionary, t: Node3D) -> void:
	var c := DB.el_color(M.element)
	match M.kind:
		"buff": a.buffs[{"power": "power", "guard": "guard", "haste": "haste"}.get(M.status, "power")] = 9.0; FX.one.ring(a.global_position, c, a.model.radius() + 1.2); FX.one.burst(a.mid(), c, 12, 1.0, 1.0); Sfx.play("heal", 0.8)
		"heal": var h := a.max_hp() * float(M.power) * 0.006; a.data.hp = minf(a.max_hp(), a.data.hp + h); FX.one.number(a.mid(), "+%d" % h, Color("#8af0a0")); FX.one.burst(a.mid(), Color("#8af0a0"), 12, 1.0, 1.0); Sfx.play("heal")
		"area":
			var r := float(M.range) + a.model.radius() * 0.5; FX.one.ring(a.global_position, c, r); FX.one.burst(a.global_position + Vector3(0, 0.5, 0), c, 18, r * 0.5); Sfx.play("thunder" if M.element in ["volt", "stone"] else "hit", 1.4)
			for q in foes(a, r): strike(a, id, q)
		"projectile", "status":
			if not is_instance_valid(t): return
			Sfx.play("throw", 1.2); var from := a.mid() + a.facing() * a.model.radius(); FX.one.bolt(from, t, t.global_position, c, 1.0 + float(M.power) / 70.0, _late.bind(_id(a), _id(t), id))
		"dash":
			if not is_instance_valid(t): return
			var to := t.global_position - a.global_position; var stop: float = a.model.radius() + (t.model.radius() if t is Beast else 0.4); var end := a.global_position + to.normalized() * maxf(0.0, to.length() - stop); FX.one.burst(a.global_position, c, 8, 1.0); a.vel = Vector3.ZERO
			var tw := a.create_tween(); tw.tween_property(a, "global_position", Vector3(end.x, t.global_position.y, end.z), 0.16); tw.tween_callback(func(): FX.one.burst(a.mid(), c, 10)); tw.tween_callback(_late.bind(_id(a), _id(t), id))
		_:
			if is_instance_valid(t) and a.global_position.distance_to(t.global_position) < float(M.range) + a.model.radius() + (t.model.radius() if t is Beast else 0.5) + 1.2: FX.one.burst((t.mid() if t is Beast else t.global_position + Vector3.UP), c, 7, 1.0); strike(a, id, t)
static func foes(a: Beast, r: float) -> Array:
	var out := []; var E: Ecosystem = Game.world.eco
	if a.kind == Beast.COMPANION: for b in E.near(a.global_position, r + 2.0): if b.kind != Beast.COMPANION and not b.dead and not (b.kind == Beast.PUPPET and b.owner_id != 0) and b.global_position.distance_to(a.global_position) < r + b.model.radius() and (b == a.order_target or b.state == "fight"): out.append(b)
	if a.kind == Beast.WILD:
		for p in E.people():
			if p.global_position.distance_to(a.global_position) < r + 0.4: out.append(p)
			var c: Beast = p.companion
			if c and is_instance_valid(c) and not c.dead and c.global_position.distance_to(a.global_position) < r + c.model.radius(): out.append(c)
	return out
static func strike(a: Beast, id: String, t: Node3D) -> void:
	var M: Dictionary = DB.moves[id]
	if (a.status.has("blind") or a.status.has("daze")) and randf() < 0.4: FX.one.number(t.global_position + Vector3(0, 1.6, 0), "miss", Color("#a0a8b0")); return
	if not t is Beast: t.call("take_hit", float(M.power) * 0.36 * (float(Rules.stat(a.data, "atk")) + 14.0) / (34.0 + float(Game.P.level) * 1.4) * 0.9, a); return
	var b: Beast = t; if b.dead or b.bonding: return
	var r := Rules.damage(a.data, b.data, id, randf(), (1.3 if a.buffs.has("power") else 1.0) * (1.45 if a.kind == Beast.WILD else 1.0) * (1.0 + clampf((a.fight_t - 20.0) / 30.0, 0.0, 1.0)), (1.4 if b.buffs.has("guard") else 1.0)); var amt: float = r.amount if M.power > 0 else 0.0
	if b.status.has("soak") and M.element == "volt": amt *= 1.25
	if a.echo: amt *= 1.25
	# a bonded companion learns to stop short of a kill when told to be gentle
	if a.kind == Beast.COMPANION and b.kind != Beast.COMPANION and Game.P.get("gentle", true) and b.hp_ratio() * b.max_hp() - amt < b.max_hp() * 0.08 and not b.echo and float(a.data.bond) >= 25.0: amt = maxf(0.0, b.data.hp - b.max_hp() * 0.08)
	var st := ""; if M.status and not M.status in ["power", "guard", "haste"] and randf() < float(M.chance): st = M.status
	if b.kind == Beast.PUPPET: Net.send_hit(b.nid, amt, st, r.effect, r.crit); return
	if amt > 0.0: b.hit(amt, a, r.effect, r.crit)
	elif b.kind == Beast.WILD: b._provoked(a)
	if st != "" and not b.dead: b.add_status(st, {"sleep": 6.0, "stun": 1.6, "root": 4.0, "fear": 4.0}.get(st, 6.0))
