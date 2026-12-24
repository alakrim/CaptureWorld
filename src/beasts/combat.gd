class_name Combat
## Turns a move into motion, visuals and consequences.

static func use(a: Beast, id: String, t: Node3D) -> void:
	if not a.can_act() or a._cast > 0.0 or a.cds.has(id): return
	var M: Dictionary = DB.moves[id]; if is_instance_valid(t) and t != a: a._face(t.global_position - a.global_position, 1.0)
	var ti := _id(t); a.start_cast(id, func(): _go(a, id, M, _node(ti)))
	if FX.one.on:
		if M.kind in ["buff", "heal", "status", "area", "projectile"]: Sfx.at("cast_" + String(Sfx.CAST.get(M.element, "gale")), a.global_position, clampf(1.2 / sqrt(maxf(a.model.size, 0.3)), 0.6, 1.4), -13.0)
		if randf() < 0.55: Sfx.voice(a, -12.0, 0.95)
		FXElements.charge(FX.one, a, M.element, M.kind, float(M.windup))
		if M.kind == "area" and a.kind != Beast.COMPANION: FXElements.danger(FX.one, a.global_position, float(M.range) + a.model.radius() * 0.5, float(M.windup) + 0.1)
	if a.kind == Beast.COMPANION: Net.show_move(id)
# Delayed blows keep ids, not nodes: either side may be gone when the blow lands.
static func _id(n: Variant) -> int: return n.get_instance_id() if is_instance_valid(n) else 0
static func _node(i: int) -> Node3D: return instance_from_id(i) as Node3D if is_instance_id_valid(i) else null
static func _late(ai: int, ti: int, id: String) -> void:
	var a := _node(ai); var t := _node(ti)
	if not a or not t or a.get("dead") or a.get("bonding"): return
	# whoever rolled or ran clear of a rush was not there when it arrived
	if DB.moves[id].kind == "dash" and not (t is Beast and t.kind == Beast.PUPPET) and Vector2(a.global_position.x - t.global_position.x, a.global_position.z - t.global_position.z).length() > (a as Beast).model.radius() + (t.model.radius() if t is Beast else 0.5) + 1.8: return
	strike(a, id, t)
static func _go(a: Beast, id: String, M: Dictionary, t: Node3D) -> void:
	var el: String = M.element; var F := FX.one; var strong := clampf(float(M.power) / 110.0, 0.2, 1.0)
	match M.kind:
		"buff":
			var b: String = {"power": "power", "guard": "guard", "haste": "haste"}.get(M.status, "power"); a.buffs[b] = 9.0; FXElements.boon(F, a, el, b); Sfx.at("heal", a.global_position, 0.8, -10.0)
		"heal":
			var h := a.max_hp() * float(M.power) * 0.006 * mind(a); a.data.hp = minf(a.max_hp(), a.data.hp + h); F.number(a.mid(), "+%d" % h, Color("#8af0a0")); FXElements.boon(F, a, el, "heal"); Sfx.at("heal", a.global_position, 1.0, -9.0)
		"area":
			var r := float(M.range) + a.model.radius() * 0.5; FXElements.area(F, a.global_position, el, r); F.quake(a.global_position, 0.30 + strong * 0.45); Sfx.at("hit_" + el, a.global_position, 0.74, -3.0, 90.0)
			# a last move may leave something with the one who used it
			if M.has("boon"): a.buffs[M.boon] = 9.0; FXElements.boon(F, a, el, M.boon)
			if M.has("mend"): var back := a.max_hp() * float(M.mend); a.data.hp = minf(a.max_hp(), a.data.hp + back); F.number(a.mid(), "+%d" % back, Color("#8af0a0")); FXElements.boon(F, a, el, "heal")
			for q in foes(a, r):
				strike(a, id, q)
				if M.has("pull") and q is Beast and q.kind != Beast.PUPPET and not q.dead:      # drawn in, as far as the two bodies allow
					var way: Vector3 = a.global_position - q.global_position; way.y = 0.0; var far := minf(float(M.pull), way.length() - a.model.radius() - q.model.radius())
					if far > 0.2: var tp: Vector3 = q.global_position + way.normalized() * far; q.create_tween().set_trans(Tween.TRANS_CUBIC).tween_property(q, "global_position", Vector3(tp.x, q.global_position.y, tp.z), 0.3)
		"projectile", "status":
			if not is_instance_valid(t): return
			Sfx.at("throw", a.global_position, 1.1, -14.0); var from := a.mid() + a.facing() * a.model.radius() + Vector3(0, a.model.height() * 0.12, 0); F.bolt(from, t, t.global_position + Vector3(0, 0.8, 0), el, clampf(0.75 + float(M.power) / 75.0 + a.model.size * 0.08, 0.8, 2.6), _late.bind(_id(a), _id(t), id))
		"dash":
			if not is_instance_valid(t): return
			var to := t.global_position - a.global_position; var stop: float = a.model.radius() + (t.model.radius() if t is Beast else 0.4); var end := a.global_position + to.normalized() * maxf(0.0, to.length() - stop); FXElements.dash(F, a.global_position, end, el, clampf(a.model.radius(), 0.4, 2.2)); a.vel = Vector3.ZERO
			var tw := a.create_tween(); tw.tween_property(a, "global_position", Vector3(end.x, t.global_position.y, end.z), 0.16); tw.tween_callback(_late.bind(_id(a), _id(t), id))
		_:
			if is_instance_valid(t) and a.global_position.distance_to(t.global_position) < float(M.range) + a.model.radius() + (t.model.radius() if t is Beast else 0.5) + 1.2: strike(a, id, t)
# Sparks, shake and a few frames of held breath, so a blow is felt and not only counted.
static func _feel(a: Beast, M: Dictionary, t: Node3D, heavy: float) -> void:
	var F := FX.one; if not F.on: return
	var b := t as Beast; var p := b.mid() if b else t.global_position + Vector3(0, 1.1, 0); var to := (p - a.mid()); to.y *= 0.3; to = to.normalized(); var r := clampf(b.model.radius() if b else 0.5, 0.4, 2.8)
	FXElements.impact(F, p - to * r * 0.6, M.element, r, a.model.motion.style("melee") if M.kind == "melee" else "", heavy, to)
	var ours := a.kind == Beast.COMPANION or (b != null and b.kind == Beast.COMPANION) or t is Player
	Sfx.at("hit_" + String(M.element), p, clampf(1.16 - r * 0.10 - heavy * 0.12, 0.7, 1.2), -9.0 + heavy * 5.0 - (0.0 if ours else 5.0))
	if ours: Sfx.fight(); F.quake(p, 0.10 + heavy * 0.42)
	# a streak from the striker to the struck: who did this to whom, in one look
	if M.kind in ["melee", "dash"]:
		var from := a.mid(); var go := p - to * r * 0.6 - from
		for i in 5: F.put(FX.ALONG + FX.DOT, from + go * (0.12 * i), go / 0.16, 0.12 + 0.012 * i, 0.09 + 0.012 * i, 0.04, FXElements.col(M.element, 1), 0.5, 0, 6.0, 0, 3.2)
	var hold := 0.07 + heavy * 0.06; if M.kind in ["melee", "dash"]: a.model.motion.freeze = hold
	if b: b.model.motion.freeze = hold
static func foes(a: Beast, r: float) -> Array:
	var out := []; var E: Ecosystem = Game.world.eco
	if a.kind == Beast.COMPANION: for b in E.near(a.global_position, r + 2.0): if b.kind != Beast.COMPANION and not b.dead and not (b.kind == Beast.PUPPET and b.owner_id != 0) and b.global_position.distance_to(a.global_position) < r + b.model.radius() and (b == a.order_target or b.state == "fight"): out.append(b)
	if a.kind == Beast.WILD:
		for p in E.people():
			if p.global_position.distance_to(a.global_position) < r + 0.4: out.append(p)
			var c: Beast = p.companion
			if c and is_instance_valid(c) and not c.dead and c.global_position.distance_to(a.global_position) < r + c.model.radius(): out.append(c)
	return out
## The wild hits harder than a companion of the same level: hardly at all in a Warden's first days, in full from level ten.
static func wild_edge(warden: int) -> float: return lerpf(0.90, 1.45, clampf((warden - 1) / 9.0, 0.0, 1.0))
static func strike(a: Beast, id: String, t: Node3D) -> void:
	var M: Dictionary = DB.moves[id]
	if (a.status.has("blind") or a.status.has("daze")) and randf() < 0.4: FX.one.number(t.global_position + Vector3(0, 1.6, 0), "miss", Color("#a0a8b0")); return
	if not t is Beast: _feel(a, M, t, clampf(float(M.power) / 100.0, 0.2, 1.0)); t.call("take_hit", float(M.power) * 0.36 * (float(Rules.stat(a.data, "atk")) + 14.0) / (34.0 + float(Game.P.level) * 1.4) * 0.9, a); return
	var b: Beast = t; if b.dead or b.bonding: return
	if Traits.dodges(b):
		FX.one.number(b.mid(), "miss", Color("#a0a8b0"))
		if b.kind == Beast.WILD: b._provoked(a)
		return
	var r := Rules.damage(a.data, b.data, id, randf(), (1.3 if a.buffs.has("power") else 1.0) * (wild_edge(int(Game.P.level)) if a.kind == Beast.WILD and not a.echo else (1.45 if a.kind == Beast.WILD else 1.0)) * (1.0 + clampf((a.fight_t - 20.0) / 30.0, 0.0, 1.0)), (1.4 if b.buffs.has("guard") else 1.0)); var amt: float = r.amount if M.power > 0 else 0.0
	if not r.crit and randf() < Traits.crit(a): r.crit = true; amt *= 1.5
	amt *= Traits.dealt(a, b) * Traits.taken(b, M.kind)
	if b.status.has("soak") and M.element == "volt": amt *= 1.25
	if a.echo: amt *= 1.25
	# a bonded companion learns to stop short of a kill when told to be gentle
	if a.kind == Beast.COMPANION and b.kind != Beast.COMPANION and Game.P.get("gentle", true) and b.hp_ratio() * b.max_hp() - amt < b.max_hp() * 0.08 and not b.echo and not b.trial and float(a.data.bond) >= 25.0: amt = maxf(0.0, b.data.hp - b.max_hp() * 0.08)
	var st := ""; if M.status and not M.status in ["power", "guard", "haste"] and randf() < float(M.chance) * Traits.ail_chance(a, b) * clampf(sqrt(mind(a) / mind(b)), 0.7, 1.4): st = M.status
	_feel(a, M, b, clampf(amt / b.max_hp() * 3.0 + (0.25 if r.effect > 1.1 else 0.0) + (0.2 if r.crit else 0.0), 0.1, 1.0))
	if b.kind == Beast.PUPPET and Net.is_authority():      # a guest's companion: struck here, hurt where it lives
		if b.owner_id > 1: Net.hurt_beast(b.owner_id, amt, st, {"sleep": 6.0, "stun": 1.6, "root": 4.0, "fear": 4.0}.get(st, 6.0), r.effect, r.crit, a.nid)
		return
	if b.kind == Beast.PUPPET: Net.send_hit(b.nid, amt, st, r.effect, r.crit); Traits.struck(a, b, M, amt); return
	if amt > 0.0: b.hit(amt, a, r.effect, r.crit)
	elif b.kind == Beast.WILD: b._provoked(a)
	if st != "" and not b.dead: b.add_status(st, {"sleep": 6.0, "stun": 1.6, "root": 4.0, "fear": 4.0}.get(st, 6.0) * Traits.ail_time(a, b))
	if not b.dead: Traits.struck(a, b, M, amt)
## How well a beast's focus carries what it does with the mind: healing, and making an ailment take hold.
static func mind(a: Beast) -> float: return clampf(0.62 + float(a.def.stats.focus) / 190.0, 0.7, 1.45)
