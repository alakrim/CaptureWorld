class_name Trials extends Node
## The rank trials of Amberquay. Registrar Ode signs a Warden in, the bell is struck in the ring outside the gates, and
## eight ranks each ask something different. While one is on nobody is fed or healed, nobody rides and nobody leaves.

static var _d := {}
static func data() -> Dictionary:
	if _d.is_empty(): _d = JSON.parse_string(FileAccess.get_file_as_string("res://data/trials.json"))
	return _d
static func ranks() -> Array: return data().ranks
## How many ranks the Warden holds, and what the last of them is called.
static func rank() -> int: return clampi(int(Game.P.get("rank", 0)), 0, ranks().size())
static func title() -> String: return "" if rank() == 0 else str(ranks()[rank() - 1].name)

const CLERK := "ode"
var main: Main
var now := {}                 # the trial under way: {r, n, wave, foes, wait, left, out, clock}

func on() -> bool: return not now.is_empty()
static func centre() -> Vector3: var c: Array = data().ring; return Vector3(c[0], Game.world.height_at(c[0], c[1]), c[1])
static func reach() -> float: return float(data().ring[2])

# ---- at the window ----
## What Ode offers. The next rank is described, then asked for, and only then does anything happen.
func ask(n: Dictionary) -> void:
	var w: Dictionary = Towns.person(n.id).trials; var who := Main.name_of(n.id); var k := rank(); _open(n)
	if k >= ranks().size(): main.dialog.say(who, "There is no form above this one. I have looked. I shall have to draw one up. I have never drawn one up.", [["Take your time"]]); return
	var r: Dictionary = ranks()[k]
	main.dialog.say(who, w.no_rank if k == 0 else w.next, [["Which rank is next?", func(): _open(n); main.dialog.say(who, r.asks, [["Put me down for it", _sign.bind(n, r)], ["Not today"]])], ["Another day"]])
func _open(n: Dictionary) -> void: main.player.busy = true; main.hud.visible = false; main.talking_to = n.id
func _sign(n: Dictionary, r: Dictionary) -> void:
	var who := Main.name_of(n.id); var no := refusal(r); _open(n)
	if no != "": main.dialog.say(who, no, [["I see"]]); return
	main.dialog.say(who, Towns.person(n.id).trials.before, [["I am ready", start.bind(rank())], ["One moment"]])
## Why a Warden cannot stand for this rank now, or "".
func refusal(r: Dictionary) -> String:
	if not Net.is_authority(): return "You are a guest on this coast. A rank is entered at one's own harbour. Rule two."
	if Game.active_beast().is_empty(): return "The form has a space for the beast. It is a required space."
	if int(Game.P.level) < int(r.level): return "The form asks for a Warden of level %d. Yours says %d. I cannot round up. I have asked." % [int(r.level), int(Game.P.level)]
	return ""

# ---- in the ring ----
func start(k: int) -> void:
	if on(): return
	var r: Dictionary = ranks()[k]
	main.dip(func():
		var P: Dictionary = Game.P; var pl := main.player; P.hp = Game.max_hp(); P.stamina = 100.0
		for b in P.party: b.hp = float(Rules.stat(b, "hp"))
		now = {"k": k, "r": r, "wave": -1, "foes": [], "wait": 3.4, "left": float(r.get("time", 0)), "out": 0.0, "clock": P.clock, "day": P.day}
		Game.sworn = true; main.W.eco.quiet = true
		for b in main.W.eco.near(centre(), 60.0): if b.kind == Beast.WILD and not b.bonding: b.queue_free()
		var c := centre(); if pl.riding: pl.dismount()
		pl.global_position = c + Vector3(-7.0, 0.1, 0); pl.vel = Vector3.ZERO; pl.yaw = -PI / 2.0; pl.cam_yaw = -PI / 2.0; pl.set_lock(null); pl.busy = false; main.hud.visible = true
		if r.get("night", false): P.clock = 0.94
		main.W.update_focus(pl.global_position); main.summon(); Sfx.play("bell", 1.0, -4.0)
		main.hud.name_ground(r.name, "Rank trial  ·  " + r.rule, false), 0.5)

func _physics_process(dt: float) -> void:
	if not on(): return
	var pl := main.player; var c := centre()
	now.foes = now.foes.filter(func(b): return is_instance_valid(b) and not b.dead)
	# nobody climbs over the wall, and the sand glass runs only while there is something to fight
	for b: Beast in now.foes:
		var o := b.global_position - c; o.y = 0.0; var room := reach() - b.model.radius() * 0.5
		if o.length() > room: o = o.normalized() * room; b.global_position = Vector3(c.x + o.x, b.global_position.y, c.z + o.z)
	if Vector2(pl.global_position.x - c.x, pl.global_position.z - c.z).length() > reach() + 2.4:
		if now.out == 0.0: Game.toast.emit("Back into the ring!", Color("#ffb0a0")); Sfx.play("bell", 1.4, -10.0)
		now.out += dt
		if now.out > 4.0: finish(false); return
	else: now.out = 0.0
	if now.left > 0.0 and now.wave >= 0:
		now.left = maxf(0.0, now.left - dt)
		if now.left <= 0.0: finish(false); return
	if not now.foes.is_empty(): return
	now.wait -= dt
	if now.wait > 0.0: return
	if now.wave + 1 >= now.r.waves.size(): finish(true); return
	_wave()
func _wave() -> void:
	now.wave += 1; var w: Array = now.r.waves[now.wave]; var c := centre(); now.wait = 2.2; now.foes = []
	if now.wave == 0: Game.toast.emit("Big Nan: \"%s\"" % now.r.shout, Color("#ffe0b0"))
	var ps := main.player.global_position - c; ps.y = 0.0; var far := -ps.normalized() if ps.length() > 1.0 else Vector3.RIGHT
	for i in w.size():
		var p := c + far.rotated(Vector3.UP, (i - (w.size() - 1) * 0.5) * 0.75) * (reach() - 4.4); p.y = main.W.height_at(p.x, p.z)
		var b := main.W.eco.spawn(w[i][0], int(w[i][1]), p, 0); b.trial = true; b.alt = minf(b.alt, 2.0); b.alt_goal = b.alt; b.state = "idle"; b._st = 1.0; b.yaw = atan2(p.x - main.player.global_position.x, p.z - main.player.global_position.z)
		if w[i].size() > 2: b.name_elite(w[i][2])
		now.foes.append(b); if FX.one and FX.one.on: main._arrive(b)
	main.player.set_lock(now.foes[0]); Sfx.voice(now.foes[0], -4.0)
## One of them is down. It is only out of breath, and the harbour's healer sees to it: nothing is left behind, but something is learnt.
func fell(b: Beast) -> void:
	if not on(): return
	var a := Game.active_beast(); var x := int(Rules.xp_yield(b.data.id, b.data.level) * 0.6)
	if not a.is_empty(): a.wins += 1; Game.gain_beast_xp(a, x)
	if main.player.lock == b: main.player.set_lock(null)
	for q in now.foes: if q != b and is_instance_valid(q) and not q.dead: main.player.set_lock(q); break
func finish(won: bool) -> void:
	if not on(): return
	var t := now; now = {}; var k: int = t.k; var first: bool = won and k == rank()
	Game.sworn = false; Game.journal.emit("trial", t.r.name, 1, {"won": won}); Sfx.play("quest" if won else "fail"); main.player.set_lock(null)
	for b in t.foes: if is_instance_valid(b) and not b.dead: b.trial = false; b.queue_free()
	if first:
		Game.P["rank"] = k + 1; Game.gain_xp(int(t.r.xp)); for i in t.r.items: Game.give(i, int(t.r.items[i]))
	main.banner("Rank of %s" % t.r.name if won else "Not this time")
	if main.W.headless: _after(t, won)
	else: await get_tree().create_timer(2.6).timeout; main.dip(_after.bind(t, won), 0.5)
func _after(t: Dictionary, won: bool) -> void:
	var P: Dictionary = Game.P; var pl := main.player; main.W.eco.quiet = false; P.hp = Game.max_hp(); pl.downed = false; pl.exposure = 0.0
	if t.r.get("night", false): P.clock = t.clock; P.day = t.day
	for b in P.party: b.hp = float(Rules.stat(b, "hp"))
	var q := Towns.by_id("amberquay"); var at: Array = q.folk[CLERK].day;
	pl.global_position = Vector3(q.x + at[0] + 2.4, 0, q.z + at[1]); pl.global_position.y = main.W.height_at(pl.global_position.x, pl.global_position.z) + 0.1
	pl.vel = Vector3.ZERO; pl.yaw = PI / 2.0; pl.cam_yaw = PI / 2.0; main.W.update_focus(pl.global_position); main.summon(); Game.party_changed.emit(); Game.save()
	var w: Dictionary = Towns.person(CLERK).trials; _open({"id": CLERK}); main.dialog.say(Main.name_of(CLERK), w.won if won else w.lost, [["Thank you"]])

## What stands at the side of the screen meanwhile.
func rows() -> Array:
	var r: Dictionary = now.r; var all := 0; var gone := 0
	for i in r.waves.size(): all += r.waves[i].size(); gone += r.waves[i].size() if i < now.wave else (r.waves[i].size() - now.foes.size() if i == now.wave else 0)
	var out := [["title", "Rank of " + str(r.name), "main"], ["step", r.rule, ""], ["step", "Beasts beaten", "%d/%d" % [gone, all]]]
	if r.has("time"): out.append(["step", "The sand glass", "%d:%02d" % [int(ceil(now.left)) / 60, int(ceil(now.left)) % 60]])
	return out
