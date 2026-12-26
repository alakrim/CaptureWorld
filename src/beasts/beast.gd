class_name Beast extends Node3D
## One living beast: wild, bonded companion, or a remote puppet. Moves on the baked terrain without physics bodies.

signal fell(b: Beast, by: Beast)
enum {WILD, COMPANION, PUPPET}
const STATUS_COL := {"burn": "#ff7a2a", "soak": "#5ab0ff", "root": "#6fbf4a", "stun": "#ffe05a", "chill": "#a8e8ff", "poison": "#b060e0", "fear": "#8a70c0", "daze": "#f0a0d0", "sleep": "#9ab0ff", "bleed": "#e04a4a", "blind": "#c0b090"}
var data := {}
var def := {}
var nid := 0
var kind := WILD
var owner_id := 0
var model: BeastModel
var state := "idle"
var target: Node3D            # Beast or Player we act on
var order_target: Beast       # companion orders
var order_move := ""
var hold_fire := false
var status := {}              # name -> seconds
var buffs := {}               # power/guard/haste -> seconds
var cds := {}
var wary := 0
var settled := 0.0             # quiet seconds since it grew wary: a rest takes one wariness away
var bait := ""                # "", liked, preferred
var bait_t := 0.0
var bonding := false
var enraged := 0.0
var stagger := 0.0
var breath := 1.0              # a hunted beast tires: at nothing left it stops, pants and turns to face whoever drove it
var winded := 0.0
var _runs := 0                # how often it has been run down of late: each flight is shorter than the one before
var _sore := 0.0              # seconds until a struck beast begins to mend
var _pant := 0.0
var stagger_pool := 0.0
var home := Vector3.ZERO
var herd := 0
var goal := Vector3.ZERO
var hunger := randf_range(0.2, 0.8)
var alt := 0.0
var alt_goal := 0.0
var yaw := randf() * TAU
var vel := Vector3.ZERO
var net_pos := Vector3.ZERO
var net_yaw := 0.0
var loco := "ground"
var dead := false
var echo := false             # altar boss
var trial := false            # lent for a rank trial: it fights to its last breath, and it cannot be won over
var title := ""               # one of a kind, with a name of its own: stronger, and it guards something
var _think := randf() * 0.4
var _st := 0.0
var _cast := 0.0
var cast_move := ""            # the blow being wound up
var _cast_cb := Callable()
var _swung := false
var _ail := 0.0
var _tick := 0.0
var _warned := false
var _still := 0.0
var _far := false
var _lag := 0.0
var _pause := randf() * 0.1   # seconds from one moment of its life to the next; 0 every frame
var _turns := randi() % 3
var _drift := Vector3.ZERO     # how it was going at the last of them
var _coasting := false
var _at := Vector3.INF         # where it stood then
var _coast := Vector3.INF      # where it was put since
var fight_t := 0.0           # long fights heat up, so none of them stalls
var _dt := 0.016
var _heel := INF              # which way the Warden was going, for the place beside them
var _resting := true         # a companion that has arrived stays put until it is really left behind

func setup(d: Dictionary, k: int, p: Vector3) -> void:
	_setup(d, k, p); model.on_step = _stepped
func _setup(d: Dictionary, k: int, p: Vector3) -> void:
	data = d; def = DB.beasts[d.id]; kind = k; loco = def.ecology.locomotion; model = BeastModel.new(); add_child(model); model.setup(d.id); model.mat.set_shader_parameter("dissolve_color", Color(FXElements.COL[def.elements[0]][0]).lightened(0.15)); home = p; goal = p; global_position = p; net_pos = p; if loco in ["flying", "hover"]: alt = rest_alt(); alt_goal = alt
	if echo: model.scale = Vector3.ONE * 1.25
func become(id: String) -> void: def = DB.beasts[id]; loco = def.ecology.locomotion; model.setup(id)
func rest_alt() -> float: return 0.0 if def.visual.body in ["avian", "raptor"] else (0.25 + model.size * 0.15 if loco in ["flying", "hover"] else 0.0)
func max_hp() -> float: return float(Rules.stat(data, "hp")) * (4.0 if echo else (2.4 if title != "" else 1.0))
## Gives a wild beast a name everyone round there knows. Whoever bonds with it keeps the name.
func name_elite(t: String) -> void: title = t; data["name"] = t; data.hp = max_hp(); model.scale = Vector3.ONE * 1.18
func hp_ratio() -> float: return clampf(data.hp / max_hp(), 0.0, 1.0)
func mid() -> Vector3: return global_position + Vector3(0, model.height() * 0.55, 0)
## Metres a second at a run. Only the quick by nature are quick: the others go an eighth slower.
static func pace_of(spd: float) -> float: return (4.2 + spd / 24.0) * lerpf(0.87, 1.0, smoothstep(75.0, 110.0, spd))
func run_speed() -> float: return pace_of(float(def.stats.spd)) * (1.35 if buffs.has("haste") else 1.0) * (0.55 if status.has("chill") else 1.0) * (0.8 if status.has("soak") else 1.0) * (0.5 if winded > 0.0 else 1.0)
func can_act() -> bool: return not dead and not bonding and under <= 0.0 and not status.has("stun") and not status.has("sleep") and stagger <= 0.0
func asleep() -> bool: return state == "sleep" or status.has("sleep")
func facing() -> Vector3: return Vector3(-sin(yaw), 0, -cos(yaw))
# ---- what its signature trait keeps count of (src/beasts/traits.gd)
var at_home := false         # where, or when, it is at its best
var kin_near := 0
var beats := 0                # blows landed towards the third
var sprung := {}              # whom it has already struck once
var husk_t := 0.0             # until the next blow is shrugged off again
var under := 0.0              # seconds left beneath the ground
var dive_t := 0.0             # until it can dive again
var ward := 0.0               # a tonic keeps ailments off this long
## Slips under the ground and comes up some metres off, away from whoever pressed it. A running heap of earth shows the way it goes.
func dive(from: Node3D, reach := 7.0) -> void:
	under = 1.5; dive_t = 24.0; vel = Vector3.ZERO; interrupt(); status.clear(); sunk = 0.0; var F := FX.one; F.dust(global_position, ground_tint(), 10, model.radius() * 1.3, 2.0); Sfx.at("mine", global_position, 0.6, -8.0)
	var away := (global_position - from.global_position) if is_instance_valid(from) else Vector3.FORWARD; away.y = 0.0; away = away.normalized().rotated(Vector3.UP, randf_range(-0.9, 0.9))
	var W: World = Game.world; var here := global_position; var to := here
	for far in [reach, reach * 0.7, reach * 0.4]: var q: Vector3 = here + away * far; if W.height_at(q.x, q.z) > 0.2 and W.normal_at(q.x, q.z).y > 0.8 and W.site_near(q, 0.0) == "": to = q; break
	var tw := create_tween(); tw.tween_property(model, "position:y", -model.height() * 1.15, 0.28).set_ease(Tween.EASE_IN); _heap = here
	tw.tween_method(func(k: float): _tunnel(here.lerp(to, k)), 0.0, 1.0, maxf(0.6, here.distance_to(to) / 7.0)).set_trans(Tween.TRANS_SINE); tw.tween_interval(0.25)
	tw.tween_callback(func(): FX.one.dust(global_position, ground_tint(), 12, model.radius() * 1.4, 2.4); Sfx.at("mine", global_position, 0.75, -10.0)); tw.tween_property(model, "position:y", 0.0, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func(): under = 0.0; buffs["haste"] = 3.0)
var _heap := Vector3.ZERO
func _tunnel(at: Vector3) -> void:
	at.y = Game.world.height_at(at.x, at.z); global_position = at
	if at.distance_to(_heap) > 0.7: _heap = at; if FX.one.seen(at, 45.0): FX.one.dust(at + Vector3(0, 0.08, 0), ground_tint(), 4, clampf(model.radius() * 0.8, 0.25, 0.9), 0.9)
## Those that dig wait for whoever comes along with only their back, their eyes or their sting above the ground.
var sunk := 0.0
func digs() -> bool: return def.ecology.locomotion == "burrow"
func _bury(dt: float) -> void:
	var low: bool = def.ecology.temperament in ["territorial", "aggressive"] and model.size < 2.0 and state in ["idle", "graze", "sleep"] and vel.length_squared() < 0.02 and bait_t <= 0.0 and not bonding and status.is_empty() and Game.world.height_at(global_position.x, global_position.z) > 0.15
	var was := sunk; sunk = minf(1.0, sunk + dt * 0.8) if low else maxf(0.0, sunk - dt * 6.0)
	if sunk == was: return
	model.position.y = -model.height() * 0.56 * smoothstep(0.0, 1.0, sunk)
	if not low and was > 0.8 and FX.one.seen(global_position, 45.0): FX.one.dust(global_position, ground_tint(), 12, model.radius() * 1.4, 2.2); Sfx.at("mine", global_position, 0.8, -9.0)
	elif low and int(sunk * 5.0) != int(was * 5.0) and FX.one.seen(global_position, 45.0): FX.one.dust(global_position, ground_tint(), 4, model.radius() * 1.1, 0.6)
## Whatever it was about to do, it does not.
func interrupt() -> void:
	if _cast <= 0.0: return
	_cast = 0.0; _cast_cb = Callable(); model.motion.tell = 0.0; model.motion.calm_down()
func add_status(s: String, t := 5.0) -> void:
	if ward > 0.0: return
	if echo and s in ["sleep", "stun", "fear"]: t *= 0.35
	status[s] = maxf(status.get(s, 0.0), t); FX.one.number(_beside(1.0) + Vector3(0, 0.5, 0), s.to_upper(), Color(STATUS_COL[s]))

# Where words about this beast go: clear of its body, to the right of it on screen (`way` 1) or the left,
# and high on a tall one, so that they never lie across its face.
func _beside(way: float) -> Vector3:
	var lens := get_viewport().get_camera_3d()
	var side := lens.global_basis.x * (model.radius() * 1.15 + 0.35) * way if lens else Vector3.ZERO
	var at := mid() + side
	at.y = maxf(at.y, global_position.y + model.crown() * 0.8)
	return at
func hit(amount: float, by: Node3D, eff := 1.0, crit := false) -> void:
	if dead or bonding: return
	if is_instance_valid(by): _struck_by = by
	_sore = 12.0
	if status.has("sleep"): status.erase("sleep")
	data.hp = maxf(0.0, data.hp - amount); model.hurt((global_position - by.global_position).normalized() if is_instance_valid(by) else Vector3.ZERO, clampf(amount / max_hp() * 6.0, 0.15, 1.0)); stagger_pool += amount * eff; if state == "sleep": state = "idle"
	var ours := kind == COMPANION; var lens := get_viewport().get_camera_3d(); var way := 1.0
	if lens and is_instance_valid(by) and lens.unproject_position(mid()).x < lens.unproject_position((by as Node3D).global_position).x: way = -1.0
	FX.one.number(_beside(way) + Vector3(0, 0.25, 0), str(int(ceil(amount))) + ("!" if crit else ""), Color("#ff8a7a") if ours else (Color("#ffd24a") if eff > 1.1 else (Color("#a8b0b8") if eff < 0.9 else Color.WHITE)), crit or eff > 1.1)
	if randf() < 0.35: Sfx.voice(self, -13.0, 1.12)
	if stagger_pool > max_hp() * 0.34 and Traits.id(self) == "patience": stagger_pool = 0.0
	if stagger_pool > max_hp() * 0.34: stagger_pool = 0.0; stagger = 2.2; FX.one.number(_beside(way) + Vector3(0, 0.9, 0), "STAGGERED", Color("#ffe08a"), true)
	if kind == WILD and by: _provoked(by)
	if data.hp <= 0.0: _fall(by)
func _provoked(by: Node3D) -> void:
	if trial: target = by; state = "fight"; return
	bait = ""; var t: String = def.ecology.temperament; target = by
	if winded <= 0.0 and (t == "skittish" and hp_ratio() < 0.9 or t == "docile" and hp_ratio() < 0.35): state = "flee"; _st = 9.0
	else: state = "fight"; enraged = maxf(enraged, 14.0)
	_kin(by)
## What the others of its herd do about it. Packs and bold swarms send as many helpers as the Warden is ready for: one at
## first, more with the years; the rest stand and watch. The mild and the shy scatter.
func _room() -> int:
	if herd == 0: return 1
	var busy := 0
	for b in Game.world.eco.near(global_position, 24.0): if b != self and b.kind == WILD and b.herd == herd and not b.dead and b.state == "fight": busy += 1
	return (1 if state == "fight" else 2) + int(Game.P.level) / 6 - busy
func _kin(by: Node3D) -> void:
	if herd == 0: return
	var e: Dictionary = def.ecology; var timid: bool = e.temperament in ["docile", "skittish"] or e.social == "flock"
	var brave: bool = not timid and (e.social in ["pack", "swarm"] or e.social == "pair" and e.temperament in ["aggressive", "territorial"])
	var kin: Array = Game.world.eco.near(global_position, 22.0).filter(func(b): return b != self and b.kind == WILD and b.herd == herd and not b.dead and not b.bonding and b.winded <= 0.0)
	var room := _room()
	for b in kin:
		if b.state == "fight": continue
		if brave and room > 0: room -= 1; b.target = by; b.state = "fight"; b.enraged = 10.0
		elif timid:
			if b.state != "flee": b.state = "flee"; b.target = by; b._st = randf_range(2.6, 4.4); b._startled = b._st
		else: b.state = "alert"; b.target = by; b._st = 2.5
var _startled := 0.0         # runs from a neighbour's trouble, not from a hunter
var _struck_by: Node3D        # whose blow, or whose poison, it was
func _fall(by: Node3D) -> void:
	if dead: return
	dead = true; status.clear(); model.pose = "down"; state = "down"; if sunk > 0.0: sunk = 0.0; model.position.y = 0.0
	alt_goal = 0.0; fell.emit(self, by as Beast); FX.one.quake(global_position, clampf(model.size * 0.12, 0.05, 0.6)); FX.one.dust(global_position, ground_tint(), 6, model.radius(), 1.5)
	if kind == WILD:
		var tw := create_tween(); tw.tween_interval(1.1); tw.tween_callback(func(): FXElements.depart(FX.one, self)); tw.tween_method(model.set_dissolve, 0.0, 1.0, 0.9); tw.tween_callback(queue_free)

func start_cast(id: String, cb: Callable) -> void: _cast = float(DB.moves[id].windup); cast_move = id; _cast_cb = cb; cds[id] = float(DB.moves[id].cooldown); model.pose = "alert"; model.windup(DB.moves[id].kind, _cast); _swung = false
func known() -> Array: return data.moves if kind == COMPANION else Rules.learnset(data.id, data.level).slice(-5)

func _process(dt: float) -> void:
	if wary > 0:
		settled += dt
		if settled > 45.0: wary -= 1; settled = 0.0
	# Far from the lens or behind it a wild beast lives a few times a second instead of in every frame, and between those
	# moments coasts on the way it was going. A fight, a blow or a stone in the air wakes it at once.
	if _pause > 0.0 and kind == WILD:
		_lag += dt
		if _lag < _pause and state != "fight" and stagger <= 0.0 and _cast <= 0.0 and not bonding:
			if _drift != Vector3.ZERO:
				if not _coasting: _at = global_position; _coasting = true
				_coast = global_position + _drift * dt; global_position = _coast
			return
		dt = minf(_lag, 0.2)
		if _coasting and global_position == _coast: global_position = _at      # unless something moved it
	_coasting = false; _lag = 0.0; _dt = dt
	if data.is_empty(): return
	_tick += dt
	if kind == PUPPET: _puppet(dt); return
	_run_down(dt)
	if kind == WILD and not dead:
		_breathe(dt)
		if digs() and under <= 0.0:
			if state == "flee" and dive_t <= 0.0 and breath > 0.3 and winded <= 0.0 and hunted() and can_act() and not status.has("root"): dive(target, 11.0)
			else: _bury(dt)
	stagger = maxf(0.0, stagger - dt); stagger_pool = maxf(0.0, stagger_pool - dt * max_hp() * 0.02); enraged = maxf(0.0, enraged - dt); bait_t = maxf(0.0, bait_t - dt)
	if _tick > 1.0 and not dead:
		_tick = 0.0; hunger = minf(1.0, hunger + 0.004); Traits.tick(self)
		_call_t -= 1.0
		if _call_t <= 0.0: _call_t = randf_range(14.0, 50.0); if state not in ["sleep", "down"]: Sfx.voice(self, -17.0)
		for s in ["burn", "poison", "bleed"]: if status.has(s) and not dead: _dot(max_hp() * {"burn": 0.018, "poison": 0.022, "bleed": 0.015}[s] * (0.4 if echo else 1.0), s)
		if kind == WILD and state in ["graze", "sleep", "idle"] and data.hp > 0 and _sore <= 0.0: data.hp = minf(max_hp(), data.hp + max_hp() * 0.006)
	if not status.is_empty() and not dead:
		_ail -= dt; if _ail < 0.0: _ail = 0.17; if FX.one.seen(global_position, 45.0): for s in status: FXElements.ailment(FX.one, self, s)
	fight_t = fight_t + dt if state == "fight" else maxf(0.0, fight_t - dt * 3.0)
	if _cast > 0.0:
		_cast -= dt
		if kind == WILD: model.motion.tell = clampf(1.0 - _cast / maxf(0.05, float(DB.moves[cast_move].windup)), 0.0, 1.0) if _cast > 0.0 else 0.0
		if _cast < 0.07 and not _swung: _swung = true; model.strike()
		if _cast <= 0.0 and can_act() and _cast_cb.is_valid(): _cast_cb.call()
	var want := Vector3.ZERO
	if can_act() and _cast <= 0.0:
		_think -= dt; _st -= dt
		if _think <= 0.0: _think = 0.25 + randf() * 0.2; _decide()
		want = _steer()
	if status.has("root"): want = Vector3.ZERO
	_move(want, dt)
func _run_down(dt: float) -> void:
	husk_t -= dt; dive_t -= dt; ward -= dt
	if not cds.is_empty(): for k in cds.keys(): cds[k] -= dt; if cds[k] <= 0.0: cds.erase(k)
	for d in [status, buffs]: if not d.is_empty(): for k in d.keys(): d[k] -= dt; if d[k] <= 0.0: d.erase(k)
## In the saddle the Warden steers and places it; the rest of its life goes on: legs, breath, hillside, cooldowns, the road behind it.
func carried(dt: float) -> void:
	_dt = dt; _run_down(dt); order_target = null; order_move = ""; winded = 0.0; stagger = 0.0
	data.walked = float(data.walked) + model.speed * dt; vel = facing() * model.speed
	var p := global_position; var W: World = Game.world
	if model.pose == "idle" and p.y < W.height_at(p.x, p.z) + 0.3: _slope(W, p)
	else: model.tilt = Vector2.ZERO
	model.look_yaw = lerpf(model.look_yaw, 0.0, minf(1.0, dt * 3.0)); model.motion.near = true; model.animate(dt)
	if FX.one.on: FXElements.aura(FX.one, self, dt, 1.0)
# Feet meet the ground: dust when running, rings in shallow water, a tremor under giants.
func _stepped(run: float) -> void:
	var F := FX.one; if not F.seen(global_position, 45.0): return
	if model.size > 0.55: Sfx.step(global_position, (-27.0 if kind == COMPANION else -25.0) + minf(model.size, 3.2) * 4.2, clampf(1.25 / sqrt(model.size), 0.55, 1.4))
	var wl: float = Game.world.pool_level(global_position.x, global_position.z)
	if global_position.y < wl + 0.06 and Game.world.height_at(global_position.x, global_position.z) < wl - 0.05: F.splash(global_position, clampf(model.radius(), 0.25, 1.6)); return
	var heft := clampf(model.radius() * 1.7, 0.55, 3.2)
	if model.size > 2.2: F.quake(global_position, clampf(model.size * 0.045, 0.08, 0.32)); F.step_puff(global_position + facing() * model.radius() * 0.6, facing(), maxf(run, 0.8), heft, model.speed)
	elif model.size > 0.45: F.step_puff(global_position - facing() * model.radius() * 0.5, facing(), run, heft, model.speed)
var _call_t := randf_range(4.0, 30.0)
var _way := randf() * TAU
func _shout() -> void:
	if model.size > 1.9: Sfx.at("roar", global_position, clampf(1.5 / sqrt(model.size), 0.5, 1.2), -7.0, 80.0)
	else: Sfx.voice(self, -8.0, 0.9)
func ground_tint() -> Color: return Game.world.dust_color(global_position)
func _dot(a: float, s: String) -> void:
	if bonding or dead: return
	# the slow hurts of a gentle Warden's companion stop short as well
	if kind == WILD and not echo and not trial and Game.P.get("gentle", true) and is_instance_valid(_struck_by) and _struck_by is Beast and _struck_by.kind == COMPANION: a = minf(a, maxf(0.0, data.hp - max_hp() * 0.08))
	if a < 0.5: return
	data.hp = maxf(0.0, data.hp - a); FX.one.number(mid(), str(int(ceil(a))), Color(STATUS_COL[s])); if data.hp <= 0.0: _fall(_struck_by if is_instance_valid(_struck_by) else null)
func _puppet(dt: float) -> void:
	var d := net_pos - global_position
	if d.length() > 12.0: global_position = net_pos
	else: global_position += d * minf(1.0, dt * 9.0)
	yaw = lerp_angle(yaw, net_yaw, minf(1.0, dt * 9.0)); model.rotation.y = yaw; model.speed = lerpf(model.speed, d.length() * 9.0, 0.2); model.pose = "down" if dead else {"sleep": "sleep", "graze": "graze", "eat": "graze", "fly": "fly"}.get(state, "idle"); model.animate(dt)
	if winded > 0.0:
		winded -= dt; _pants(dt)
		if winded <= 0.0: model.motion.pant = 0.0

# ---- the chase ----
## Is somebody close behind? The Warden or a companion; hunters of the wild have their own rules.
func hunted() -> bool:
	if state != "flee" or not is_instance_valid(target) or _startled > 0.0: return false
	if not (target is Player or (target is Beast and target.kind != WILD)): return false
	var pl: Node3D = Game.world.eco.nearest_person(global_position)
	if pl and _across(pl) < 17.0 or _trailed() < 30.0: return true
	for b in [target, pl.companion if pl is Player else null]: if is_instance_valid(b) and _across(b) < 15.0: return true
	return false
## How far behind the companion is that has been sent after it; 999 when none has.
func _trailed() -> float:
	for q in Game.world.eco.people():
		var c: Beast = q.companion if q is Player and is_instance_valid(q.companion) else null
		if c and not c.dead and c.order_target == self: return _across(c)
	return 999.0
## How far off over the ground: whoever flies is no safer for being high up.
func _across(n: Node3D) -> float: return Vector2(n.global_position.x - global_position.x, n.global_position.z - global_position.z).length()
## The quick have more breath than the slow, but every flight ends: five to seven seconds with a hunter behind.
func _breathe(dt: float) -> void:
	_startled -= dt; _sore -= dt
	if _runs > 0 and _sore < -20.0 and winded <= 0.0 and state != "flee": _runs = 0
	if under > 0.0: return      # it holds its breath down there
	if winded > 0.0:
		winded -= dt; _pants(dt)
		if winded <= 0.0: breath = maxf(0.2, 0.8 - 0.2 * _runs); model.motion.pant = 0.0
	elif hunted():
		breath -= dt / (4.0 + float(def.stats.spd) / 42.0)
		if breath <= 0.0: _spent()
	else: breath = minf(1.0, breath + dt / (11.0 if _trailed() > 45.0 else 40.0))      # with somebody on its trail it hardly gets its breath back
func _pants(dt: float) -> void:
	_pant -= dt
	if _pant <= 0.0 and not dead: _pant = 0.62; Sfx.at("pant", global_position, clampf(1.25 / pow(maxf(model.size, 0.2), 0.3), 0.7, 1.5), -9.0, 30.0); var F := FX.one; if F.seen(global_position, 40.0): F.dust(mid() + facing() * model.radius() * 0.95, Color("#f2f6f4"), 1, 0.16 + 0.10 * minf(model.radius(), 1.5), 0.3)
## For guests, one number per beast: the breath left in a flight, or below zero the seconds still winded.
func hunt_number() -> float: return -winded if winded > 0.0 else (snappedf(breath, 0.01) if state == "flee" else 1.0)
func hear_hunt(h: float) -> void:
	if h < 0.0 and winded <= 0.0: _sink()
	winded = maxf(0.0, -h); breath = maxf(0.0, h)
# It stops, pants and says so.
func _sink() -> void:
	_pant = 0.2; model.motion.pant = 1.0; Sfx.voice(self, -9.0, 0.85)
	var pl: Node3D = Game.world.eco.nearest_person(global_position)
	if not (pl is Player and pl.lock == self): FX.one.number(_beside(1.0) + Vector3(0, 0.5, 0), "winded", Color("#cfe9ff"))      # the locked one says it on its plate
func _spent() -> void:
	breath = 0.0; winded = 5.5; _runs += 1; _sore = maxf(_sore, 6.0); vel *= 0.4; _sink()
	if loco == "flying": alt_goal = minf(rest_alt() + 0.4, 1.6)      # and comes down
	var pl: Node3D = Game.world.eco.nearest_person(global_position)
	var c: Beast = pl.companion if pl is Player and is_instance_valid(pl.companion) else null
	target = c if c and not c.dead and c.global_position.distance_to(global_position) < 16.0 else pl; _think = 0.3
	# only the one they are after turns on its hunters; its neighbours stand and get their breath
	if pl is Player and pl.lock != self and not (c and c.order_target == self): state = "alert"; _st = 5.5
	else: state = "fight"; enraged = 5.5

## In the ring there is only the other side: its beast while that stands, else the Warden.
func _sparring() -> void:
	if state == "idle" and _st > 0.0: return
	var pl := Game.world.main.player as Player; var c: Beast = pl.companion if is_instance_valid(pl.companion) else null
	if status.has("fear") and randf() < 0.5: target = c if c else pl; state = "alert"; return
	target = c if c and not c.dead else pl
	if pl.global_position.distance_to(global_position) < 3.0 + model.radius() and randf() < 0.3: target = pl      # who stands too close is not spared
	state = "fight"; enraged = 9.0; _fight(target)
# ---- wild mind ----
func _decide() -> void:
	if kind == COMPANION: _companion(); return
	if trial: _sparring(); return
	var W: World = Game.world; var pl: Node3D = W.eco.nearest_person(global_position); var pd := global_position.distance_to(pl.global_position) if pl else 999.0; var T: String = def.ecology.temperament; var act := Game.active_now(def.habitat.active)
	if state == "fight":
		if target == null or not is_instance_valid(target) or (target is Beast and target.dead) or (target is Player and target.downed) or global_position.distance_to(home) > (70.0 if not echo else 30.0) or (enraged <= 0.0 and not T in ["aggressive", "apex"] and not echo): state = "idle"; target = null; _st = 2.0; return
		if T != "apex" and not echo and winded <= 0.0 and hp_ratio() < 0.16 and randf() < 0.05: state = "flee"; _st = 8.0; return
		# the companion standing in front matters more than the Warden
		if target is Player and target.companion and not target.companion.dead and global_position.distance_to(target.companion.global_position) < 7.0: target = target.companion
		_fight(target); return
	if state == "flee":
		if _st <= 0.0 and hunted(): _st = 1.0
		if loco == "flying" and _st <= 0.0: alt_goal = minf(alt_goal, 6.0)
		if _st <= 0.0: state = "idle"; home = global_position
		return
	if status.has("fear"): state = "flee"; _st = 3.0; target = pl; return
	if _pressed(pl): return
	if bait_t > 0.0 and state == "eat": return
	if state == "eat": bait = ""; state = "idle"
	var b := W.eco.bait_near(self, 16.0)
	if not b.is_empty() and not state in ["sleep"] and T != "apex" or (not b.is_empty() and T == "apex" and hunger > 0.6):
		goal = b.pos; state = "to_bait"
		if global_position.distance_to(b.pos) < 1.0 + model.radius(): state = "eat"; bait = "preferred" if b.item == def.capture.preferred_bait else "liked"; bait_t = 12.0; hunger = 0.0; W.eco.eat_bait(b); FX.one.number(mid() + Vector3(0, 0.7, 0), "curious" if bait == "liked" else "delighted", Color("#ffc0d8"))
		return
	if state == "to_bait": state = "idle"
	if pl:
		var seen := senses(pl, pd) * (0.45 if sunk > 0.6 else 1.0)      # the buried let one come close
		if seen > 0.0:
			if T == "skittish" and winded <= 0.0 and pd < 13.0 * seen: state = "flee"; target = pl; _st = 5.0; return
			if T in ["aggressive", "apex"] and pd < (17.0 if T == "aggressive" else 24.0) * seen and act: _engage(pl); return
			if T == "territorial" and act and pd < 13.0 * seen:
				if pd < 6.5 and _room() > 0: _engage(pl); return
				if not _warned: _warned = true; _shout(); FX.one.number(mid() + Vector3(0, 0.8, 0), "!", Color("#ff8a5a"), true)
				state = "alert"; target = pl; _st = 1.5; return
			if T == "curious" and act and pd < 15.0 and pd > 4.0 and randf() < 0.3: state = "approach"; target = pl; _st = 3.0; return
		if pd > 20.0: _warned = false
	# predators of this beast
	var threat := W.eco.hunter_near(self, 11.0)
	if threat and T != "apex": state = "flee"; target = threat; _st = 4.0; return
	if state in ["approach", "alert", "hunt"] and _st > 0.0:
		if state == "hunt": _hunt()
		return
	if not act:
		if state != "sleep" and _st <= 0.0: state = "sleep"; _st = 6.0; alt_goal = rest_alt()
		return
	if state == "sleep": state = "idle"; _st = randf_range(1, 3)
	if hunger > 0.62 and not def.ecology.prey.is_empty():
		var prey := W.eco.prey_near(self, 45.0)
		if prey: target = prey; state = "hunt"; _st = 14.0; return
	if _st > 0.0: return
	var r := randf()
	if hunger > 0.45 and def.ecology.diet in ["herbivore", "omnivore", "mineral"] and r < 0.6: state = "graze"; _st = randf_range(5, 11); hunger = maxf(0.0, hunger - 0.35); alt_goal = rest_alt()      # there is nothing to graze up there
	elif r < 0.35: state = "idle"; _st = randf_range(2, 5)
	else:
		state = "wander"; _st = randf_range(4, 9); var L := W.eco.leader_of(self); var c := L.global_position if L and L != self else home; var rad := 9.0 if L and L != self else (26.0 if loco != "flying" else 55.0); goal = _somewhere(c, rad); if L == self or L == null: home = home.lerp(goal, 0.35)
		if loco == "flying": alt_goal = randf_range(7.0, 20.0) if randf() < 0.7 else rest_alt()
## Where to wander next: of three places the one it likes best, by the fire, the water's edge or the high rock.
func _somewhere(c: Vector3, rad: float) -> Vector3:
	if c.x > Caves.EAST: return Caves.hold(c + Vector3(randf_range(-7, 7), 0, randf_range(-7, 7)), 0.9)
	var best := c + Vector3(randf_range(-rad, rad), 0, randf_range(-rad, rad))
	if not (def.likes + def.dislikes).any(func(x): return x in ["fire", "warm_stones", "shallow_water", "high_places"]): return best
	var bs := Nature.pull(def, best)
	for i in 2:
		var q := c + Vector3(randf_range(-rad, rad), 0, randf_range(-rad, rad)); var s := Nature.pull(def, q)
		if s > bs: bs = s; best = q
	return best
func senses(pl: Node3D, d: float) -> float:
	## 0 = unaware, 1 = normal. Crouching, night, rain, grass and coming from behind all help the Warden.
	if not pl is Player: return 1.0
	if global_position.x > Caves.EAST and not Caves.open(global_position, pl.global_position): return 0.0      # rock lies between
	var k := 1.0; if pl.crouching: k *= 0.45
	if pl.speed_now > 6.1: k *= 1.35
	if Game.is_night() and def.habitat.active == "day": k *= 0.7
	if asleep(): k *= 0.25
	if state in ["graze", "eat"]: k *= 0.7
	if facing().dot((pl.global_position - global_position).normalized()) < -0.2: k *= 0.6
	if pl.riding: k *= 1.2
	var w: String = Game.weather_in(Game.biome); if w in ["rain", "fog", "storm", "sandstorm"]: k *= 0.8
	k *= Traits.hush()
	if pl.speed_now > 6.1 and ("loud_noise" in def.dislikes or "sudden_movement" in def.dislikes): k *= 1.2
	if pl.crouching and "silence" in def.likes: k *= 0.85
	if Game.is_night() and def.habitat.active == "night" and def.ecology.temperament in ["aggressive", "territorial"] and Game.count("lantern") > 0: k *= 0.7      # night eyes keep off the light
	return k if d < 26.0 * k else 0.0
func _engage(t: Node3D) -> void: target = t; state = "fight"; enraged = 12.0; Sfx.play("roar", clampf(1.4 / sqrt(model.size), 0.5, 1.6))
## A flyer that has been struck, or that a companion has been sent after, does not sit it out overhead: it runs or it fights.
func _pressed(pl: Node3D) -> bool:
	if loco != "flying" or alt < 3.0 or winded > 0.0 or not pl is Player: return false
	var c: Beast = pl.companion if is_instance_valid(pl.companion) else null
	if c == null or c.dead or _across(c) > 11.0 or not (c.order_target == self or _sore > 0.0): return false
	_provoked(c); return true
func _hunt() -> void:
	if target == null or not is_instance_valid(target) or target.dead: state = "idle"; return
	if global_position.distance_to(target.global_position) < 1.2 + model.radius() + target.model.radius():
		model.strike("melee"); (target as Beast).hit((target as Beast).max_hp() * 0.4, self)
		if target.dead: hunger = 0.0; state = "graze"; _st = 8.0; Game.world.eco.shift_abundance(target.data.id, -0.03)
func _fight(t: Node3D) -> void:
	var d := global_position.distance_to(t.global_position); var best := ""; var bs := -1.0
	for m in known():
		if cds.has(m): continue
		var M: Dictionary = DB.moves[m]; var reach: float = float(M.range) + model.radius() + (t.model.radius() if t is Beast else 0.4); if M.kind in ["buff", "heal"]: reach = 99.0
		if d > reach: continue
		var s := float(M.power) * randf_range(0.6, 1.4) + (18.0 if M.kind == "status" else 0.0) + (30.0 if M.kind == "heal" and hp_ratio() < 0.5 else (-99.0 if M.kind == "heal" else 0.0)) + (16.0 if M.kind == "buff" and buffs.is_empty() else 0.0)
		if t is Beast: s *= DB.effect(M.element, t.def.elements)
		if s > bs: bs = s; best = m
	if best != "" and (kind == COMPANION or randf() < 0.62): Combat.use(self, best, t)

# ---- companion ----
func _companion() -> void:
	var W: World = Game.world; var pl := W.eco.person(owner_id)
	if not is_instance_valid(order_target) or order_target.dead or order_target.bonding: order_target = null
	if order_target == null and order_move != "" and not DB.moves[order_move].kind in ["buff", "heal"]: order_move = ""
	if order_move != "" and not cds.has(order_move):
		var M: Dictionary = DB.moves[order_move]
		if M.kind in ["buff", "heal"]: Combat.use(self, order_move, self); order_move = ""; return
		if order_target:
			if global_position.distance_to(order_target.global_position) <= float(M.range) + model.radius() + order_target.model.radius(): Combat.use(self, order_move, order_target); order_move = ""; return
			state = "fight"; target = order_target; return
	if order_target and not hold_fire:
		state = "fight"; target = order_target
		if order_target.hp_ratio() > 0.0:
			var basic := _basic(global_position.distance_to(order_target.global_position) - model.radius() - order_target.model.radius())
			if basic != "": Combat.use(self, basic, order_target)
		return
	state = "follow"; target = pl

## What it does unasked at this distance: the first of its quick blows that carries so far, or, if it knows none, the quickest
## of the others. (One that stands off for its long reach must not wait there for a bite to come within range.)
func _basic(d: float) -> String:
	var best := ""; var low := 99.0
	for m in data.moves:
		var M: Dictionary = DB.moves[m]
		if M.power <= 0: continue
		if float(M.cooldown) < 3.0 and not cds.has(m) and d <= float(M.range): return m
		if float(M.cooldown) < low: low = M.cooldown; best = m
	return "" if best == "" or low < 3.0 or cds.has(best) or d > float(DB.moves[best].range) else best
## How far off it stands in a fight. Those who fight with the mind keep their distance while something ready reaches that far,
## and come in close for a bite or when told to.
func _stand_off() -> float:
	if order_move != "": return clampf(float(DB.moves[order_move].range) * 0.75 - 1.0, 0.0, 4.5)
	if float(def.stats.focus) <= float(def.stats.atk): return 0.0
	# a companion uses only its quick blows unasked: a long charge it waits to be told to make is no reason to stand off
	var near_ready := false; var quick := kind == COMPANION and known().any(func(m): return DB.moves[m].power > 0 and float(DB.moves[m].cooldown) < 3.0)
	for m in known():
		if DB.moves[m].power <= 0 or cds.has(m) or quick and float(DB.moves[m].cooldown) >= 3.0: continue
		if float(DB.moves[m].range) >= 5.0: return 4.5
		near_ready = true
	return 0.0 if near_ready else 4.5

# ---- steering and movement ----
## Under the ground the straight way is seldom open: when rock lies ahead, the beast takes the passage that leads there.
var _path_t := 0.0
var _path_to := Vector3.INF
func _through_the_cave(want: Vector3, dt: float) -> Vector3:
	if Vector2(want.x, want.z).length() < 0.1: _path_to = Vector3.INF; return want
	_path_t -= dt
	if _path_t <= 0.0:
		_path_t = randf_range(0.25, 0.4); _path_to = Vector3.INF
		var to := goal
		if state in ["fight", "hunt", "approach", "follow"] and is_instance_valid(target): to = target.global_position
		elif state == "flee": to = global_position + want.normalized() * 3.0
		if not Caves.open(global_position, to): _path_to = Caves.way(global_position, to) if state != "flee" else Caves.hold(to, 1.0)
	if _path_to == Vector3.INF: return want
	var d := _path_to - global_position; d.y = 0.0
	if d.length() < 0.5: _path_t = 0.0; return want
	return d.normalized() * want.length()
func _steer() -> Vector3:
	var to := Vector3.ZERO; var sp := 0.0; var p := global_position; var rs := run_speed()
	match state:
		"wander": to = goal - p; sp = rs * 0.3 if loco != "flying" else rs * 0.75; if Vector2(to.x, to.z).length() < 1.2: _st = 0.0; return Vector3.ZERO
		"to_bait": to = goal - p; sp = rs * 0.35
		"flee":
			if is_instance_valid(target):
				to = (p - target.global_position); to.y = 0.0; to = to.normalized(); sp = rs * lerpf(0.86, 1.05, clampf(breath * 1.6, 0.0, 1.0))
				var pl: Node3D = Game.world.eco.nearest_person(p)
				if target != pl and pl and pl.global_position.distance_to(p) < 12.0: to += (p - pl.global_position).normalized() * 0.7
				to = to.rotated(Vector3.UP, sin(_way + breath * 11.0) * 0.55)      # it swerves, it does not run on a rail
				if loco == "flying": alt_goal = lerpf(2.0, 11.0, clampf(breath, 0.0, 1.0))      # lower and lower as it tires
		"approach": if is_instance_valid(target): to = target.global_position - p; sp = rs * 0.3; if to.length() < 4.0: return Vector3.ZERO
		"hunt": if is_instance_valid(target): to = target.global_position - p; sp = rs * (0.45 if to.length() > 14.0 else 1.12)
		"alert": if is_instance_valid(target): _face(target.global_position - p, 0.1); return Vector3.ZERO
		"fight":
			if not is_instance_valid(target): return Vector3.ZERO
			to = target.global_position - p; var keep: float = 1.0 + model.radius() + (target.model.radius() if target is Beast else 0.3); keep += _stand_off()
			if loco == "flying": alt_goal = 1.6
			var l := Vector2(to.x, to.z).length(); _face(to, 0.12)
			if l > keep + 0.6: sp = rs * 0.85 if kind != COMPANION else (_after(target, rs) if l > keep + 2.5 or _leaving(target) else rs * 0.85)      # a companion sets after what runs
			elif l < keep - 1.0: to = -to; sp = rs * 0.4
			else: to = to.cross(Vector3.UP) * (1.0 if nid % 2 else -1.0); sp = rs * 0.16
			if kind == COMPANION:
				var aside := _off_the_view(target.global_position)
				if aside != Vector3.ZERO: to = aside; sp = rs * 0.8
		"follow":
			if target == null: return Vector3.ZERO
			if target is Player and is_instance_valid(target.lock):
				var clear := _off_the_view(target.lock.global_position)
				if clear != Vector3.ZERO: return clear * rs * 0.8
			# the place beside them turns only while they walk, so looking around does not send the companion circling
			var way: float = target.model.global_basis.orthonormalized().get_euler().y
			var pace: float = target.speed_now if "speed_now" in target else 0.0      # just called out in a fight it may still look to its foe
			if _heel == INF: _heel = way
			elif pace > 0.7: _heel = lerp_angle(_heel, way, minf(1.0, _dt * 2.6))
			var fb := Basis(Vector3.UP, _heel); var tp: Vector3 = target.global_position + fb.x * (1.9 + model.radius() * 1.1) - fb.z * (0.6 + model.radius() * 0.8 + maxf(0.0, model.radius() - 1.1) * 1.6 + minf(pace, 8.0) * 0.16); var lens := get_viewport().get_camera_3d() if target is Player and owner_id == Net.me() else null
			if lens:
				# seen from the lens its place is beside the Warden or beyond, on the side away from the buttons
				var fwd := Vector3(-lens.global_basis.z.x, 0, -lens.global_basis.z.z).normalized(); var right := fwd.cross(Vector3.UP)
				var rel: Vector3 = tp - target.global_position; var mine: float = (p - target.global_position).dot(right)
				var across := rel.dot(right); var side := 1.0 if Game.lefty() else -1.0
				var deep := maxf(rel.dot(fwd), 0.2); if mine * side < 0.3: deep = maxf(deep, 1.8 + model.radius() * 1.4)     # changing sides it goes round ahead of the Warden
				tp = target.global_position + fwd * deep + right * side * maxf(absf(across), 1.3 + model.radius())
				# in front of the lens, or all but on it: out of the way at once, round and forwards
				var out := _off_the_view(target.global_position)
				if out != Vector3.ZERO or Vector2(p.x - lens.global_position.x, p.z - lens.global_position.z).length() < 2.5 + model.radius():
					_resting = false; if out == Vector3.ZERO: out = right * side
					return (out + fwd * 0.6).normalized() * maxf(rs * 0.95, 6.0)
				if (p - target.global_position).dot(fwd) < -1.2: _resting = false
			to = tp - p; var l2 := Vector2(to.x, to.z).length(); if loco == "flying": alt_goal = rest_alt() if pace < 1.0 and l2 < 3.0 else 2.2
			if l2 > 45.0: global_position = tp; return Vector3.ZERO
			if _resting and (l2 > 2.6 or (pace > 1.0 and l2 > 1.2)): _resting = false
			elif not _resting and l2 < 0.6 and pace < 0.6: _resting = true
			if _resting: return Vector3.ZERO
			# match the Warden's pace, then close the gap: runs beside, not behind, and eases in
			var go := Vector3(to.x, 0, to.z) * 1.6 + (Vector3(target.vel.x, 0, target.vel.z) if target is Player else Vector3.ZERO)
			if go.length() < 1.3: go = go.normalized() * 1.3
			return go.limit_length(maxf(rs, 13.0))
	to.y = 0.0; return to.normalized() * sp if to.length() > 0.05 else Vector3.ZERO
var _veiled := 0.0
var _ripple := randf()
func hp_shallow(g: float) -> bool: return g > -model.height() * 0.6      # a swimmer whose back breaks the surface
func unveil() -> void: _veiled = 0.0; model.veil = 0.0
## How much to thin out: a flyer about to fill the lens, or a companion cut by the edge of the picture.
func _veil(cam: Camera3D) -> float:
	var flyer := loco in ["flying", "hover"] and kind != COMPANION
	if not flyer and kind != COMPANION: return 0.0
	var pl: Player = Game.world.main.player if Game.world and Game.world.main else null
	if pl == null or pl.riding or pl.busy: return 0.0
	var at := mid()
	var d := cam.global_position.distance_to(at)
	if flyer:
		if d > cam.global_position.distance_to(pl.global_position) + 1.0: return 0.0
		return clampf((2.0 + model.radius() * 1.6 - d) / 1.6, 0.0, 0.82)
	if owner_id != Net.me() or model.size < 1.4 or cam.is_position_behind(at): return 0.0
	var view := cam.get_viewport().get_visible_rect().size
	var s := cam.unproject_position(at)
	var reach := absf(cam.unproject_position(at + cam.global_basis.x * model.radius()).x - s.x)
	var over := maxf(reach - s.x, s.x + reach - view.x)          # how far it hangs past a side
	return clampf(over / maxf(1.0, reach), 0.0, 0.75)
## Is what it is after getting away from it?
func _leaving(t: Node3D) -> bool: return t is Beast and not t.dead and t.vel.length() > 1.5 and t.vel.dot(t.global_position - global_position) > 0.0
## How fast a companion runs after its foe: a fresh runner may well leave it behind, a tiring one never.
func _after(t: Node3D, rs: float) -> float:
	var sp := maxf(rs * 1.15, 8.4)
	return maxf(sp, minf(t.vel.length() * 1.12, 12.5)) if t is Beast and t.breath < 0.6 else sp
## A companion that stands between the lens and its foe steps out of the way.
func _off_the_view(foe: Vector3) -> Vector3:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return Vector3.ZERO
	var line := Vector2(foe.x - cam.global_position.x, foe.z - cam.global_position.z)
	var me := Vector2(global_position.x - cam.global_position.x, global_position.z - cam.global_position.z)
	var t := me.dot(line) / maxf(0.01, line.length_squared())
	var off := me - line * t
	if t <= 0.1 or t >= 0.92 or off.length() > model.radius() * 0.8 + 0.5: return Vector3.ZERO
	var side := Vector2(-line.y, line.x).normalized()
	if side.dot(off) < 0.0: side = -side
	return Vector3(side.x, 0, side.y)
## Turns toward `d`, never faster than a body of this weight can step round.
func _face(d: Vector3, k: float) -> void:
	if Vector2(d.x, d.z).length() <= 0.05: return
	var rate := clampf(8.0 / sqrt(maxf(model.size, 0.4)), 2.4, 10.0) * _dt
	yaw = wrapf(yaw + clampf(wrapf(atan2(-d.x, -d.z) - yaw, -PI, PI) * minf(1.0, k), -rate, rate), -PI, PI)
func _move(want: Vector3, dt: float) -> void:
	if global_position.x > Caves.EAST: want = _through_the_cave(want, dt)
	var W: World = Game.world; var p := global_position; var flying := loco in ["flying", "hover"]; var h0 := W.height_at(p.x, p.z)
	# on the way somewhere a beast turns as it goes: it sets off along an arc, slowing while it has to come round
	if state != "fight" and Vector2(want.x, want.z).length() > 0.1:
		var aim := want.normalized(); _face(aim, dt * 8.0)
		var head := facing(); var along := head.dot(aim)
		var path := head * 0.6 + aim * 0.4
		want = (path.normalized() if path.length() > 0.2 else head) * want.length() * clampf(0.55 + 0.45 * along, 0.15, 1.0)
	# weight: speed builds and bleeds off, it does not jump
	vel += ((want - vel) * minf(1.0, dt * 7.0)).limit_length((24.0 if kind == COMPANION else 18.0) * dt / clampf(sqrt(model.size) * 0.75, 0.8, 1.7))
	if vel.length() > 0.08:
		var n := p + vel * dt; var probe := p + vel.normalized() * (1.0 + model.radius()); var hp := W.height_at(probe.x, probe.z); var ok := true
		if loco == "water": ok = hp < -0.55 - model.size * 0.25 or kind == COMPANION
		elif not flying and kind != COMPANION: ok = hp > -0.35 and hp - h0 < 2.6 * (1.0 + model.radius()) * 0.75
		if ok or kind == COMPANION: p.x = n.x; p.z = n.z
		else: vel = Vector3.ZERO; goal = home; _st = minf(_st, 0.4); if state == "flee": yaw += 1.4; vel = facing() * run_speed()
		if (not flying and loco != "water" or p.x > Caves.EAST) and (kind == COMPANION or not _far) and state != "down": var by_wall := W.collide(p, minf(model.radius() * 0.5, 1.4)); p.x = by_wall.x; p.z = by_wall.z
	var g := W.height_at(p.x, p.z); if loco == "water" and g < 0.0: g = clampf(-0.35 - model.size * 0.35, g + 0.1, -0.15) if kind != COMPANION else maxf(g, -0.3)
	var afloat: bool = not flying and loco != "water" and g < -model.draught()
	if afloat: g = -model.draught() + sin(Time.get_ticks_msec() * 0.0022 + nid) * 0.04 * minf(model.size, 2.0)
	if (afloat or (loco == "water" and hp_shallow(g))) and not _far:
		_ripple -= dt * (1.0 + minf(vel.length(), 6.0) * 0.35)
		if _ripple <= 0.0: _ripple = 0.9; FX.one.ripple(p, clampf(model.radius(), 0.3, 2.5))
	if flying: alt = move_toward(alt, alt_goal, dt * (3.5 if alt < alt_goal else 5.0)); g = maxf(g, 0.0)
	if flying and p.x > Caves.EAST: alt = minf(alt, maxf(0.35, Caves.roof_at(p.x, p.z) - model.height() - 0.5))
	p.y = lerpf(p.y, g + alt, minf(1.0, dt * 12.0)) if absf(p.y - g - alt) < 6.0 else g + alt
	_drift = (p - global_position) / maxf(dt, 0.001); if _drift.length_squared() < 0.0004 or _drift.length_squared() > 900.0: _drift = Vector3.ZERO
	global_position = p; if kind == COMPANION: data.walked = float(data.walked) + vel.length() * dt
	model.rotation.y = yaw
	if not flying and not afloat and loco != "water" and not _far:
		_turns = (_turns + 1) % 3; if _turns == 0: _slope(W, p)
	var cam := get_viewport().get_camera_3d(); var cd := cam.global_position.distance_squared_to(p) if cam else 0.0; _far = cd > 3600.0 and state != "fight"
	_pause = _rest_for(cam, p, cd) if kind == WILD and cam else 0.0
	model.speed = Vector2(vel.x, vel.z).length(); _still = _still + dt if model.speed < 0.2 and state == "follow" else 0.0
	if not dead: model.pose = "sleep" if asleep() else ("fly" if flying and alt > 1.0 else ("swim" if loco == "water" or afloat else ("graze" if state in ["graze", "eat"] else ("sit" if kind == COMPANION and _still > 5.0 else ("alert" if state in ["alert"] or _cast > 0.0 else "idle")))))
	if is_instance_valid(target) and state in ["alert", "fight", "approach", "follow"]: var a := wrapf(atan2(-(target.global_position.x - p.x), -(target.global_position.z - p.z)) - yaw, -PI, PI); model.look_yaw = lerpf(model.look_yaw, clampf(a, -1.0, 1.0), minf(1.0, dt * 5.0))
	else: model.look_yaw = lerpf(model.look_yaw, 0.0, minf(1.0, dt * 3.0))
	var veil := _veil(cam) if cam and not dead else 0.0
	if veil != _veiled:
		_veiled = move_toward(_veiled, veil, dt * 4.0)
		model.veil = _veiled; model._wait = 0
	if model.outline: model.mat.next_pass = model.outline if cd < 2500.0 and _veiled < 0.25 else null
	model.motion.near = cd < 1000.0
	if cd < 900.0 and not dead and FX.one.on: FXElements.aura(FX.one, self, dt, 1.0 if kind == COMPANION else 0.5)
	# the bones move with every frame up close, thirty times a second from 30 m on, twenty from 60 m, ten from 100 m
	_posed += dt
	if cd < 900.0 or cd < 22500.0 and _posed >= (0.030 if cd < 3600.0 else (0.045 if cd < 10000.0 else 0.09)): model.animate(minf(_posed, 0.25)); _posed = 0.0
var _posed := randf() * 0.03
## How long nobody can tell that it does not move. `cd` is the square of the way to the lens.
func _rest_for(cam: Camera3D, p: Vector3, cd: float) -> float:
	var pl: Player = Game.world.main.player if Game.world and Game.world.main else null
	if cd < 100.0 or state == "fight" or bonding or trial or pl and pl.lock == self: return 0.0
	var seen := (p - cam.global_position).dot(-cam.global_basis.z) > sqrt(cd) * 0.45
	if seen and cd < 484.0: return 0.0
	return (0.030 if cd < 3600.0 else 0.063 if cd < 10000.0 else 0.09) * SLOWER[Game.quality] if seen else (0.063 if cd < 2500.0 else 0.13)
const SLOWER := [1.7, 1.0, 0.8]
# Leans the body into the hillside, so all feet touch the ground. Upright bodies stay mostly upright.
func _slope(W: World, p: Vector3) -> void:
	var r := maxf(0.5, model.radius() * 0.9); var f := facing() * r; var sd := Vector3(-f.z, 0, f.x); var k := 0.25 if model.body in BeastMotion.UPRIGHT or model.legs.size() == 2 else 0.9
	model.tilt = Vector2(atan((W.height_at(p.x + f.x, p.z + f.z) - W.height_at(p.x - f.x, p.z - f.z)) / (2.0 * r)), atan((W.height_at(p.x + sd.x, p.z + sd.z) - W.height_at(p.x - sd.x, p.z - sd.z)) / (2.0 * r))).limit_length(0.6) * k
## alert, fast beasts slip thrown stones unless they are pinned, busy or asleep
func speed_dodge() -> bool:
	if asleep() or stagger > 0.0 or status.has("root") or status.has("stun") or state in ["eat", "graze"]: return false
	return randf() < clampf((float(def.stats.spd) - 50.0) / 260.0, 0.0, 0.4) * (1.0 if state in ["fight", "flee", "alert"] else 0.4)
