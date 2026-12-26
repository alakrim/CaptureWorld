class_name Main extends Node3D
## Wires the systems together: title, village, camp, interaction, rewards, travel hazards.

const NPC_NAMES := {"npc_elder": "Elder Maren", "npc_smith": "Tovik the smith", "npc_scout": "Iselle the scout", "npc_healer": "Brother Anselm", "npc_trader": Trade.NAME}
static func name_of(id: String) -> String: return NPC_NAMES[id] if NPC_NAMES.has(id) else ("a task board" if id == "board" else str(Towns.person(id).get("name", id)))
static func home_of(id: String) -> String: return "at Hearthwall" if NPC_NAMES.has(id) else "at " + str(Towns.by_id(Towns.person(id).get("town", "")).get("name", "a town"))
const EVO_NODE := {"cinderlands": ["oreknob", "cinder_core"], "frostveil": ["crystal", "rime_crystal"], "hollow_deep": ["crystal", "night_ink"], "stormcrest": ["oreknob", "storm_shard"], "sunscar_dunes": ["oreknob", "geode_heart"], "sunken_coast": ["coral", "tide_pearl"], "whisperwood": ["giant", "elder_seed"], "mirror_lakes": ["reeds", "dream_shell"], "verdant_vale": ["berrybush", "dawn_glass"], "gloomfen": ["mushtree", "venom_gland"]}
var W: World
var player: Player
var hud: HUD
var menu: GameMenu
var photo: PhotoMode
var dialog: Dialog
var npcs := []                 # {node, id, pos}, in the towns also town and stranger
var boards := []               # task boards and signposts: {town, k, pos}
var towns: Towns
var finds: Finds
var caves: Caves
var rooms: Rooms
var trials: Trials
var built := []                # {node, data}
var camp_nodes := []
var pickups := []              # {node, item, pos}
var _use := {}
var _t := 0.0
var _now := 0.0
var _hits := {}
var ui: CanvasLayer
var nav: FocusNav
var moments: Moments
var title: Control
var _biome_seen := ""

func _ready() -> void:
	get_tree().auto_accept_quit = true; ui = CanvasLayer.new(); ui.process_mode = PROCESS_MODE_ALWAYS; add_child(ui); nav = FocusNav.new(); nav.main = self; nav.process_mode = PROCESS_MODE_ALWAYS; add_child(nav); var hold := SoloPause.new(); hold.main = self; add_child(hold)
	Game.load_save(); Prefs.read(Game.P); Game.set_quality(int(OS.get_environment("QUALITY")) if OS.get_environment("QUALITY") != "" else int(Game.P.settings.get("quality", Game.quality))); Game.apply_ui(); Game.apply_fps()
	if "--autoplay" in OS.get_cmdline_user_args(): Game.new_profile("Tester", "ignis"); start(); return
	for a in OS.get_cmdline_user_args(): if a.begins_with("--bench") and a != "--bench-print" and Bench.result.is_empty(): Bench.wanted = true; Bench.only = Array(a.get_slice("=", 1).split(",", false)) if "=" in a else []
	if Bench.wanted: Bench.wanted = false; Bench.borrow(); start(); var run := Bench.new(); run.main = self; add_child(run); return
	_title(); if not Bench.result.is_empty(): var r := Bench.result; Bench.result = {}; Bench.page.call_deferred(get_tree(), r)
func _title() -> void:
	title = Title.new(); title.main = self; ui.add_child(title)
# The island and its village; the title raises it early so it can be seen behind the menu.
func make_world() -> void:
	if W: return
	W = World.new(); W.main = self; Game.world = W; add_child(W); var fx := FX.new(); W.add_child(fx); W.eco = Ecosystem.new(); W.add_child(W.eco); _village()
func start(arrive := false) -> void:
	if title: title.hand_back(); title.queue_free(); title = null
	if W:
		# the title's strays make way for the game proper
		for b in W.eco.beasts: b.queue_free()
		W.eco.beasts.clear(); W.eco.set_process(true); W.refresh_props()
	make_world()
	Rooms.settle(Game.P); player = Player.new(); W.add_child(player); var p: Array = Game.P.pos; player.global_position = Vector3(p[0], W.height_at(p[0], p[2]), p[2]); W.eco.persons[1] = player; Game.biome = W.biome_at(p[0], p[2])
	if finds == null: finds = Finds.new(); finds.main = self; W.add_child(finds)
	Game.apply_ui(); hud = HUD.new(); hud.main = self; hud.pl = player; hud.process_mode = PROCESS_MODE_PAUSABLE; ui.add_child(hud); menu = GameMenu.new(); menu.main = self; ui.add_child(menu); photo = PhotoMode.new(); photo.main = self; ui.add_child(photo); dialog = Dialog.new(); ui.add_child(dialog); moments = Moments.new(); moments.main = self; add_child(moments); dialog.on_close = func(): player.busy = false; player.talk_with = null; talking_to = ""; hud.visible = true
	Game.leveled.connect(_on_leveled)
	Game.journal.connect(func(e: String, _id: String, _n: float, _i: Dictionary): _crafted = _crafted or e == "craft")
	for s in Game.P.built: _place_built(s)
	if not _waiting(): summon()
	camp_beasts(); W.update_focus(Rooms.on_map(player.global_position)); for i in 40: W.eco.try_spawn(player.global_position, true) if W.eco.beasts.size() < W.eco.MAX[Game.quality] else 0
	if arrive: var a := Arrival.new(); a.main = self; ui.add_child(a)
	elif Game.P.quests.is_empty() and Game.P.done.is_empty(): banner("Verdance")
func rekey_self() -> void:
	for k in W.eco.persons.keys():
		if W.eco.persons[k] == player: W.eco.persons.erase(k); break
	W.eco.persons[Net.me()] = player
	if player.companion and is_instance_valid(player.companion): player.companion.owner_id = Net.me()
	
func banner(t: String) -> void: hud.banner = t; hud.banner_t = 3.2
func _village() -> void:
	var c := W.site_pos("hearthwall"); var gates := []; for s in W.meta.sites: if s != "hearthwall": var q := W.site_pos(s) - c; gates.append(atan2(q.z, q.x))
	var many := {}
	var put := func(n: String, p: Vector3, yaw: float, solid := 0.0, sc := 1.0):
		p.y = W.height_at(p.x, p.z); if not many.has(n): many[n] = []
		many[n].append(Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3.ONE * sc), p)); if solid > 0.0: W.solids.append([p, solid])
	var open := func(i: int) -> bool: var a := i * TAU / 48.0; return gates.any(func(g): return absf(wrapf(a - g, -PI, PI)) < 0.13)
	for i in 48:
		if open.call(i): continue
		var a := i * TAU / 48.0; var p := c + Vector3(cos(a), 0, sin(a)) * 40.0; put.call("wall", p, -a + PI / 2)
		p.y = W.height_at(p.x, p.z); for k in [-2.0, -1.0, 0.0, 1.0, 2.0]: W.solids.append([p + Vector3(-sin(a), 0, cos(a)) * k, 0.72, 1.2])
		for e in [-1, 1]:   # lantern posts flank every opening
			if open.call(posmod(i + e, 48)): var b: float = a + e * TAU / 96.0; put.call("gatepost", c + Vector3(cos(b), 0, sin(b)) * 40.0, -b + PI / 2, 0.55)
	for i in 6:
		# a cottage and its yard; lx runs along the front, lz points away from the plaza
		var a := VillageLife.house_angle(i); var out := Vector3(cos(a), 0, sin(a)); var side := Vector3(sin(a), 0, -cos(a)); var h := c + out * 26.0; var yaw := PI / 2 - a
		var at := func(lx: float, lz: float) -> Vector3: return h + side * lx + out * lz
		var kind: String = ["house", "house_b", "house_c"][i % 3]; put.call(kind, h, yaw, 3.1)
		var top: Vector3 = {"house": Vector3(1.7, 5.95, 0.9), "house_b": Vector3(-1.55, 5.8, 0.75), "house_c": Vector3(1.75, 5.85, 0.7)}[kind]; W.smoke.append([Transform3D(Basis(Vector3.UP, yaw), Vector3(h.x, W.height_at(h.x, h.z), h.z)) * top, 1.0])
		if kind == "house_c": for z in [-0.8, 0.8]: var lean: Vector3 = at.call(3.15, z); lean.y = W.height_at(lean.x, lean.z); W.solids.append([lean, 0.75])   # the woodstore
		put.call("flowerpot", at.call(1.15 if i % 2 else -1.15, -2.5), yaw)
		for e in [-1, 1]:
			if i != 3 or e < 0: put.call("fence", at.call(e * 2.75, -3.9), yaw); for k in [-0.9, 0.0, 0.9]: var f: Vector3 = at.call(e * 2.75 + k, -3.9); f.y = W.height_at(f.x, f.z); W.solids.append([f, 0.3, 1.0])
			put.call("flowerpatch", at.call(e * 2.6, -3.3), e * 1.3 + i, 0.0, 0.75)
		put.call("barrels" if i % 2 == 0 else "crates", at.call(-3.05, -0.5), yaw + 0.3 * i, 0.5)
		if kind != "house_c": put.call("woodpile" if i % 2 == 0 else "barrels", at.call(3.05, 0.7), yaw + PI / 2, 0.5)
		if i % 3 == 1: put.call("laundry", at.call(0.6, 4.4), yaw, 0.0)
		put.call("bush", at.call(-3.0, 2.3), i * 2.1, 0.0, 1.0); put.call("bush", at.call(2.6, 2.9), i * 1.3, 0.0, 0.75)
		var l := a + PI / 6.0; put.call("lantern_post", c + Vector3(cos(l), 0, sin(l)) * 19.0, PI / 2 - l, 0.25)
		if i == 3: put.call("cart", at.call(4.3, -2.6), yaw + 0.5, 1.1)
		if i == 0 or i == 4: put.call("haybale", at.call(-4.4, 0.8), yaw + i, 0.9)
	put.call("well", c + Vector3(9.5, 0, -10.0), 0.6, 1.25); put.call("signpost", c + Vector3(-10.6, 0, -16.0), 0.45, 0.25)
	put.call("bench", c + Vector3(-3.3, 0, 2.3), atan2(-3.3, 2.3), 0.6); put.call("bench", c + Vector3(3.2, 0, -2.8), atan2(3.2, -2.8), 0.6)
	put.call("crates", c + Vector3(8.9, 0, -5.4), 0.9, 0.55); put.call("woodpile", c + Vector3(-11.6, 0, 7.4), 1.0, 0.6); put.call("barrels", c + Vector3(-11.4, 0, 3.0), 2.0, 0.6); put.call("flowerpot", c + Vector3(12.2, 0, 9.0), 0.4)
	for k in 18:   # flowers along the foot of the wall
		var a := k * TAU / 18.0 + 0.11; if gates.any(func(g): return absf(wrapf(a - g, -PI, PI)) < 0.16): continue
		put.call("flowerpatch" if k % 3 else "bush", c + Vector3(cos(a), 0, sin(a)) * (38.2 if k % 2 else 37.6), k * 1.7)
	var tr := RandomNumberGenerator.new(); tr.seed = 9      # long grass where nobody walks: along the wall, behind the houses, about the well and the posts
	var tuft := func(p: Vector3): put.call("grasstuft", p, tr.randf() * TAU, 0.0, tr.randf_range(0.6, 1.25))
	for i in 150:
		var a := i * TAU / 150.0 + tr.randf_range(-0.02, 0.02); if gates.any(func(g): return absf(wrapf(a - g, -PI, PI)) < 0.14): continue
		tuft.call(c + Vector3(cos(a), 0, sin(a)) * (39.2 if i % 3 else 40.9))
	for i in 6:
		var a := VillageLife.house_angle(i); var out := Vector3(cos(a), 0, sin(a)); var side := Vector3(sin(a), 0, -cos(a)); var h := c + out * 26.0
		for k in 12: tuft.call(h + side * tr.randf_range(-3.6, 3.6) + out * (3.0 + tr.randf_range(0.0, 0.7)) if k < 6 else h + side * (3.3 + tr.randf_range(0.0, 0.5)) * (1 if k % 2 else -1) + out * tr.randf_range(-2.2, 2.6))
		for e in [-1, 1]: for k in [-0.9, 0.3]: tuft.call(h + side * (e * 2.75 + k) + out * -3.9)
	for k in 9: var a := k * 0.7; tuft.call(c + Vector3(9.5, 0, -10.0) + Vector3(cos(a), 0, sin(a)) * tr.randf_range(1.7, 2.1))
	for n in many:
		if n.begins_with("house"): for f in many[n]: W.place_building(n, f.origin, f.basis.get_euler().y)
		else: W.place_many(n, many[n], not n in ["flowerpatch", "flowerpot", "fence", "bench", "signpost", "grasstuft"])
	for q in [["campfire", 0, 0], ["forge", -9, 5]]: var f := c + Vector3(q[1], 0, q[2]); f.y = W.height_at(f.x, f.z); many[q[0]] = [Transform3D(Basis(), f)]
	W.place_halos(many)
	for q in [["campfire", 0, 0, 1.0], ["workbench", 7, -4, 0.8], ["forge", -9, 5, 1.1], ["totem", 0, -12, 0.5], ["tent", 13, 7, 1.4], ["chest", -6, -6, 0.6], ["planter", -13, -9, 0.0]]: var p := c + Vector3(q[1], 0, q[2]); p.y = W.height_at(p.x, p.z); W.place_static(q[0], p, atan2(q[1], q[2])); if q[3] > 0: W.solids.append([p, q[3]]); if q[0] in ["campfire", "workbench", "forge"]: built.append({"node": null, "data": {"id": q[0], "x": p.x, "z": p.z, "fixed": true}}); if q[0] == "campfire": _fire(p, W)
	_gates = gates; life = VillageLife.new(); add_child(life); life.setup(self, c, gates)
	var sp := c + Vector3(-10.6, 0, -16.0); sp.y = W.height_at(sp.x, sp.z); boards.append({"town": "hearthwall", "k": "signpost", "pos": sp}); towns = Towns.new(); add_child(towns); towns.build(self)
	caves = Caves.new(); W.caves = caves; add_child(caves); caves.build(self); rooms = Rooms.new(); add_child(rooms); rooms.build(self)
	trials = Trials.new(); trials.main = self; add_child(trials)
	city = City.new(); add_child(city); city.build(self)
func _fire(p: Vector3, into: Node) -> void:
	W.eco.fires.append(p); var l := OmniLight3D.new(); l.light_color = Color("#ff9a4a"); l.light_energy = 0.5; l.omni_range = 9.0; l.position = p + Vector3(0, 1.0, 0); into.add_child(l); _hearths.append(l)
## Firelight breathes, and gives way to the sun by day.
var _hearths: Array = []
func _tend_fires() -> void:
	var c: float = Game.P.clock; var dusk := 1.0 - smoothstep(-0.10, 0.22, sin((c - 0.25) * TAU)); var t := Time.get_ticks_msec() * 0.001
	for l in _hearths.duplicate():
		if not is_instance_valid(l): _hearths.erase(l); continue
		l.light_energy = lerpf(0.42, 1.7, dusk) * (1.0 + 0.07 * sin(t * 9.0) + 0.05 * sin(t * 23.0 + 1.0))
var talking_to := ""           # villager in conversation
var city: City
# ---- companion ----
func summon() -> void:
	if player == null: return
	player.dismount()
	if player.companion and is_instance_valid(player.companion): player.companion.queue_free()
	player.companion = null; var b := Game.active_beast(); if b.is_empty() or b.hp <= 0.0: return
	var c := Beast.new(); c.owner_id = Net.me(); c.nid = -1000000; W.eco.add_child(c); var p := player.global_position + player.model.global_basis.x * (1.4 + float(DB.beasts[b.id].visual.size) * 0.62) - player.model.global_basis.z * (0.6 + maxf(0.0, float(DB.beasts[b.id].visual.size) - 1.6) * 1.1); p.y = W.height_at(p.x, p.z); c.setup(b, Beast.COMPANION, p); c.yaw = player.yaw; c.fell.connect(func(_a, _b): Game.toast.emit("%s cannot go on" % Game.bname(b), Color("#ffa090")); Game.add_bond(b, -2.0); _next_beast()); W.eco.beasts.append(c); player.companion = c; _arrive(c)
## Another beast of the party takes over, in the middle of a fight too: it goes for the same foe. False when it cannot.
func swap(i: int) -> bool:
	if i < 0 or i >= Game.P.party.size() or i == int(Game.P.active) or player.busy or player.downed: return false
	if trials.on() and trials.now.r.get("alone", false): Game.toast.emit("Rank of %s: your first beast fights alone" % trials.now.r.name, Color("#ffc0a0")); return false
	var b: Dictionary = Game.P.party[i]
	if b.hp <= 0.0: Game.toast.emit("%s must rest first" % Game.bname(b), Color("#ffc0a0")); return false
	if player.riding: player.dismount()
	var was := player.companion; var foe: Beast = was.order_target if was and is_instance_valid(was) and is_instance_valid(was.order_target) else null
	if was and is_instance_valid(was) and FX.one.on: FX.one.burst(was.mid(), Color(FXElements.COL[was.def.elements[0]][0]), 14, 1.2, 1.0)
	Game.P.active = i; summon(); Sfx.play("whistle", 1.0, -8); player.gesture("point")
	if foe and player.companion: _point(player.companion, foe)
	Game.party_changed.emit()
	return true
# A companion steps out of light.
func _arrive(c: Beast) -> void:
	if not FX.one.on: return
	var col := Color(FXElements.COL[c.def.elements[0]][0]); c.model.set_dissolve(1.0)
	while menu.visible: await get_tree().process_frame
	if not is_instance_valid(c): return
	var tw := c.create_tween(); tw.tween_method(c.model.set_dissolve, 1.0, 0.0, 0.45)
	FX.one.put(FX.FLAT + FX.RUNE, c.global_position + Vector3(0, 0.12, 0), Vector3.ZERO, 0.55, c.model.radius() * 0.5, c.model.radius() * 1.45, col.lightened(0.25), 0.3, 0, 0, 2.0); FX.one.burst(c.mid(), col, 16, 1.2, 1.0)
func _on_leveled(what: String) -> void:
	if moments.live and moments.calm(): return      # the moment itself shows it
	var who: Node3D = player.companion if what == "beast" and player.companion and is_instance_valid(player.companion) else player; if who == null or not FX.one.on: return
	var c := Color("#ffe08a") if what != "beast" else Color(FXElements.COL[player.companion.def.elements[0]][1]); var r: float = (who as Beast).model.radius() if who is Beast else 0.6; FXElements.ascend(FX.one, who.global_position, c, r, 1.6, 1.1)
func _next_beast() -> void:
	await get_tree().create_timer(1.8).timeout
	if trials.on() and (trials.now.r.get("alone", false) or Game.P.party.all(func(b): return b.hp <= 0)): trials.finish(false); return
	for i in Game.P.party.size(): if Game.P.party[i].hp > 0: Game.P.active = i; summon(); return
	if player.companion and is_instance_valid(player.companion): player.companion.queue_free()
	player.companion = null; Game.toast.emit("None of your beasts can fight. Heal them or rest at a fire.", Color("#ffb0a0"))
func sync_companion() -> void: if player.companion == null or not is_instance_valid(player.companion): summon()
func order_toggle() -> void:
	var c := player.companion; if c == null or not is_instance_valid(c): _call_out(); return
	if player.riding: return
	if c.order_target: c.order_target = null; c.order_move = ""; c.state = "follow"; Game.toast.emit("Come back", Color.WHITE); Sfx.voice(c, -10.0, 1.1); return
	if player.lock == null: player.cycle_lock()
	if player.lock: _point(c, player.lock)
## Aim: hold the next beast and send the companion at it, in one press.
func aim() -> void:
	player.cycle_lock()
	var c := player.companion; var t := player.lock
	if t == null: Game.toast.emit("Nothing in sight to aim at", Color.WHITE); return
	if c == null or not is_instance_valid(c) or c.dead or player.riding or c.order_target == t: return
	c.order_move = ""; _point(c, t)
## Let go: nobody is held any more, and the companion comes back.
func unaim() -> void:
	player.set_lock(null)
	var c := player.companion
	if c and is_instance_valid(c) and c.order_target: c.order_target = null; c.order_move = ""; c.state = "follow"; Sfx.voice(c, -10.0, 1.1)
func order_move(i: int) -> void:
	var c := player.companion; if c == null or not is_instance_valid(c) or i >= c.data.moves.size() or player.riding: return
	if not DB.moves[c.data.moves[i]].kind in ["buff", "heal"]:
		# far from the Warden the hold is lost; the companion still goes on with the one it is after
		if player.lock == null and not (is_instance_valid(c.order_target) and not c.order_target.dead):
			player.cycle_lock()
			if player.lock == null: return
		if player.lock and c.order_target != player.lock: _point(c, player.lock)
	c.order_move = c.data.moves[i]; c._think = 0.0
# The Warden points, the companion turns to the foe and answers; the chevrons on the ground follow.
func _point(c: Beast, t: Beast) -> void:
	c.order_target = t; player.gesture("point"); c._face(t.global_position - c.global_position, 0.8); Sfx.voice(c, -9.0, 1.15)
# A new Warden meets their beast by calling it; until then it stays in its stone.
func _waiting() -> bool: return bool(Game.P.get("tour", false)) and Guide.on() and not Guide.done("call")
func _call_out() -> void:
	var first := _waiting()
	Guide.did("call"); summon()
	var c := player.companion
	if not first or c == null: return
	# a quiet moment: it steps out, looks up and says hello
	FX.one.after(0.8, func():
		if not is_instance_valid(c): return
		c._face(player.global_position - c.global_position, 1.0)
		Sfx.voice(c, -8.0, 1.2)
		if FX.one.on: FX.one.put(FX.HEART, c.global_position + Vector3(0, c.model.height() + 0.4, 0), Vector3(0, 0.5, 0), 1.6, 0.34, 0.26, Color("#ff9ab8"), 0.2)
		Game.toast.emit("%s looks up at you" % Game.bname(c.data), Color("#ffd8c0")))
func camp_beasts() -> void:
	for n in camp_nodes: if is_instance_valid(n): n.queue_free()
	camp_nodes.clear(); var pens: Array = Game.P.built.filter(func(s): return s.id in ["pen", "tent", "campfire"]); if pens.is_empty(): return
	for b in Game.workers().slice(0, 8): var s: Dictionary = pens[camp_nodes.size() % pens.size()]; var n := CampBeast.new(); n.home = Vector3(s.x, W.height_at(s.x, s.z), s.z); W.add_child(n); n.setup(b.id); camp_nodes.append(n)
class CampBeast extends BeastModel:
	var home := Vector3.ZERO
	var goal := Vector3.ZERO
	var _w8 := 0.0
	func _ready() -> void: global_position = home + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)); goal = global_position
	func _process(dt: float) -> void:
		var pl: Player = Game.world.main.player; if pl == null or pl.global_position.distance_to(global_position) > 80.0: return
		_w8 -= dt; if _w8 <= 0.0: _w8 = randf_range(3, 9); goal = home + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6)); pose = ["graze", "idle", "idle"].pick_random()
		var d := goal - global_position; d.y = 0; if d.length() > 0.4: speed = 1.2; pose = "idle"; global_position += d.normalized() * dt * 1.2; rotation.y = lerp_angle(rotation.y, atan2(-d.x, -d.z), dt * 4)
		else: speed = 0.0
		global_position.y = Game.world.height_at(global_position.x, global_position.z); animate(dt)

# ---- interaction ----
func _process(dt: float) -> void:
	if player == null: return
	if FX.one.on: _tend_fires()
	if _crafted and not menu.visible: _crafted = false; _work()
	_now += dt; _t += dt; if _t < 0.2: return
	_t = 0.0; var p := player.global_position; var b := W.biome_at(p.x, p.z); Game.biome = b; Game.altar = W.site_near(p, 6.0); if Game.altar == "hearthwall": Game.altar = ""
	_tell_growth()
	if b != _biome_seen:
		# the first look has a greeting of its own, so the country is only named on a crossing
		if _biome_seen != "": banner(DB.biomes[b].name); Sfx.play("place_name", 1.0, -9)
		_biome_seen = b
		if not Game.P.biomes.has(b): Game.P.biomes[b] = true; Game.journal.emit("discover", b, 1, {}); Game.gain_xp(60)
	_enter_ground(p); _enter_town(p)
	if Game.altar != "" and not Game.altar in Game.P.get("altars", []): Game.P["altars"] = Game.P.get("altars", []) + [Game.altar]; Game.toast.emit("The altar notices you", Color("#a0fff0"))
	if Game.altar != "": Game.journal.emit("reach", Game.altar, 1, {})
	if Game.P.has("way") and Vector2(p.x - float(Game.P.way[0]), p.z - float(Game.P.way[1])).length() < 10.0:
		Game.P.erase("way"); Game.P.erase("way_name"); Game.toast.emit("You reached your mark", MenuMap.WAY.lightened(0.3))
	var mark := Landmarks.near(p); if mark != "" and Game.find_landmark(mark): Game.toast.emit(Landmarks.by_id(mark).lore, Color("#f4e4c0"))
	_find_use(p); _forage(p); _tutor()
	for q in W.eco.near(p, 24.0): if q.kind != Beast.COMPANION and not Game.P.seen.has(q.data.id): Game.see(q.data.id)
## A new hunting ground says its name and how strong its beasts are, once the Warden is well inside it.
var _ground := ""
var _ground_t := 0
var _told := {}               # ground -> when it was last named
func _enter_ground(p: Vector3) -> void:
	var z := Atlas.at(p.x, p.z)
	if z.id == _ground or z.id == "" or z.id.begins_with("town:"): _ground_t = 0; return
	_ground_t += 1; if _ground_t < 6: return
	var first := _ground == ""; _ground = z.id; _ground_t = 0
	if first or W.headless or Time.get_ticks_msec() - int(_told.get(z.id, -200000)) < 120000: return
	_told[z.id] = Time.get_ticks_msec(); var best := 1; for b in Game.P.party: best = maxi(best, int(b.level))
	var hard := int(z.levels[0]) > best + 6
	hud.name_ground(z.name, "Beasts of level %d to %d" % [int(z.levels[0]), int(z.levels[1])], hard)
	if hard: Game.toast.emit("The beasts here are far stronger than yours", Color("#ff9c84")); Sfx.play("p_chase", 0.8, -14)
## Walking into a town: it says its name, and from then on the signposts lead there.
var _town := "?"
func _enter_town(p: Vector3) -> void:
	var t := Towns.at(p.x, p.z, -4.0); var id: String = t.get("id", "")
	if id == "" and p.distance_to(W.site_pos("hearthwall")) < 40.0: id = "hearthwall"
	if id == _town: return
	var first := _town == "?"; _town = id
	if id == "": return
	var been: Array = Game.P.get("towns", ["hearthwall"]); Game.journal.emit("place", id, 1, {})
	if not id in been:
		Game.P["towns"] = been + [id]; Game.gain_xp(80); banner(t.name); Sfx.play("place_name", 1.0, -9); Game.toast.emit("Any signpost will bring you back here", Color("#f4e4c0")); Game.save()
	elif id != "hearthwall" and not first and Time.get_ticks_msec() - int(_told.get(id, -200000)) > 90000: hud.name_ground(t.name, "No beast hunts here", false)
	_told[id] = Time.get_ticks_msec()
## How little the Warden means something: far off, or not where they are facing.
func _aside(q: Vector3) -> float: var v := q - player.global_position; v.y = 0.0; return v.length() + 1.4 * (1.0 - v.normalized().dot(-player.model.global_basis.z.normalized()))
func _find_use(p: Vector3) -> void:
	_use = {}; hud.hint = ""; if player.busy or player.riding: return
	if worn_out():      # beside a fire with nobody standing, the fire comes before conversation
		for s in built: if s.data.id in ["campfire", "tent"] and Vector2(s.data.x - p.x, s.data.z - p.z).length() < 2.9: _use = {"k": "built", "v": s}; hud.hint = "Rest or cook" if s.data.id == "campfire" else "Rest"; return
	var best := {}
	for n in npcs:      # somebody with a name before a stranger, the nearer before the further
		if n.pos.distance_to(p) < 2.8 and not (n.get("stranger", false) and n.node.indoors) and (best.is_empty() or n.pos.distance_to(p) + (2.0 if n.get("stranger", false) else 0.0) < best.pos.distance_to(p) + (2.0 if best.get("stranger", false) else 0.0)): best = n
	var door := rooms.near(p)      # a door that opens, or a thing to use, before someone asleep behind it or less in the Warden's way
	if not door.is_empty() and (best.is_empty() or indoors(best.id) or _aside(best.pos) > _aside(door.at)): _use = door; hud.hint = door.hint; return
	if not best.is_empty(): _use = {"k": "npc", "v": best}; hud.hint = "Knock" if indoors(best.id) else ("Greet" if best.get("stranger", false) else "Talk"); return
	for s in boards:
		if Vector2(s.pos.x - p.x, s.pos.z - p.z).length() > 2.5 or s.k == "signpost" and Game.P.get("towns", []).size() < 2: continue
		_use = {"k": s.k, "v": s}; hud.hint = "Read the board" if s.k == "board" else "Follow a road"; return
	if Game.altar != "": _use = {"k": "altar"}; hud.hint = "Kneel at the altar"; return
	for q in pickups: if q.pos.distance_to(p) < 2.0: _use = {"k": "pick", "v": q}; hud.hint = "Take " + DB.item_name(q.item); return
	var secret: Dictionary = finds.near(p); if not secret.is_empty(): _use = secret; hud.hint = secret.hint; return
	for s in built: if Vector2(s.data.x - p.x, s.data.z - p.z).length() < 2.9 and s.data.id in ["campfire", "workbench", "forge", "tent", "chest", "pen", "planter"]: _use = {"k": "built", "v": s}; hud.hint = {"campfire": "Rest or cook", "workbench": "Craft", "forge": "Smelt", "tent": "Rest", "chest": "Collect camp goods", "planter": "Collect camp goods", "pen": "Look after beasts"}[s.data.id]; return
	var box := caves.near(p); if not box.is_empty(): _use = box; hud.hint = box.hint; return
	var q := player.nearest_prop(); if not q.is_empty(): _use = {"k": "prop", "v": q}; hud.hint = {"bush": "Pull fibre", "fern": "Pull fibre", "reeds": "Pull fibre", "berrybush": "Pick berries", "mushtree": "Pick mushrooms", "coral": "Pry clams", "crystal": "Mine crystal", "oreknob": "Mine ore", "cactus": "Cut cactus"}.get(q.type, "Break rock" if q.type.begins_with("rock") else "Chop")
func interact() -> void:
	match _use.get("k", ""):
		"npc": _talk(_use.v)
		"board": _board(_use.v.town)
		"signpost": _roads(_use.v.town)
		"altar": _altar()
		"pick":
			var q: Dictionary = _use.v; _use = {}
			if not q in pickups: return
			player.gesture("pick"); FX.one.after(0.3, _motes.bind(q.pos + Vector3(0, 0.2, 0), Color("#fff0b0"))); Game.give(q.item, 1 + Traits.forage()); q.node.queue_free(); pickups.erase(q); Sfx.play("pick", 1.0, -8)
		"built":
			match _use.v.data.id:
				"campfire", "tent": player.busy = true; hud.visible = false; dialog.say("Camp", "Resting heals everyone and passes the night.", [["Rest", _rest.bind(_use.v.data)], ["Cook", func(): menu.open("Craft")], ["Leave"]])
				"workbench", "forge": menu.open("Craft")
				"pen": menu.open("Beasts")
				_: var n := Game.collect_store(); Game.toast.emit("Collected %d goods from camp" % n if n else "Nothing has been brought in yet", Color("#e8f4d8"))
		"prop": _gather(_use.v)
		"find": finds.use(_use.v)
		"cave_box": caves.use(_use.v)
		"room": rooms.use(_use.v)
func _gather(q: Dictionary) -> void:
	if player.act > 0.25 or Game.P.stamina < 3.0: return
	var h: Array = World.HARVEST[q.type]; var tool: String = h[3].trim_suffix("!"); if h[3].ends_with("!") and Game.count(tool) < 1: Game.toast.emit("You need a %s" % DB.item_name(tool), Color("#ffc0a0")); return
	player.tool_in_hand = "tool_pick" if tool.contains("pick") else "tool_axe"; player.gesture("chop" if tool != "" else "pick"); Game.P.stamina = maxf(0.0, Game.P.stamina - 3.0); var d: Vector3 = q.pos - player.global_position; player.yaw = atan2(-d.x, -d.z); Sfx.play("throw", 1.3, -20); FX.one.after(0.27 if tool != "" else 0.12, _chip.bind(q, h[0], q.pos - d.normalized() * minf(0.45 * q.scale, 1.0) + Vector3(0, 0.95, 0), -d.normalized()))
	var better: bool = tool != "" and Game.count(tool) > 0; _hits[q.i] = int(_hits.get(q.i, 0)) + (2 if better else 1); if _hits[q.i] < h[4]: return
	_hits.erase(q.i); FX.one.after(0.5, _motes.bind(q.pos + Vector3(0, 0.6, 0), Color("#d8f4a0") if h[0] in ["wood", "fibre", "sweet_berry"] else Color("#cfe8ff"))); Game.give(h[0], int(randi_range(h[1], h[2]) * (2 if better and not h[3].ends_with("!") else 1)) + Traits.forage()); Game.gain_xp(3); W.hide_prop(q.i)
	if randf() < 0.12 and h[0] in ["wood", "stone"]: Game.give("resin" if h[0] == "wood" else "stone_chip", 1)
	var e: Array = EVO_NODE.get(Game.biome, ["", ""]); if q.type == e[0] and randf() < 0.05: Game.give(e[1], 1)
# The blow lands a moment after the swing starts.
func _chip(q: Dictionary, gives: String, at: Vector3, away: Vector3) -> void: Sfx.play("chop" if gives == "wood" else ("mine" if gives in ["stone", "ore", "crystal"] else "pick"), randf_range(0.9, 1.1), -7); W.shake_prop(q); FX.one.chips(at, "wood" if gives == "wood" else ("stone" if gives in ["stone", "ore", "crystal"] else "leaf"), away)
# What was gathered leaps into the pack.
func _motes(from: Vector3, c: Color) -> void:
	if not FX.one.on: return
	for i in FX.one.count(10):
		var o := from + FX.any_dir() * 0.45
		var time := randf_range(0.35, 0.65)
		var to := player.global_position + Vector3(0, 1.25, 0)
		FX.one.put(FX.GLOW if i % 3 else FX.STAR, o, (to - o) / time + Vector3(0, 3.0, 0), time, randf_range(0.10, 0.2), 0.05, c, 0.75, -6.0 / time)

var _crafted := false
# The work just done at a bench, seen once the journal is put away: two blows and a shower of sparks.
func _work() -> void:
	var at := Vector3.INF
	for s in built:
		var p := Vector3(s.data.x, 0, s.data.z)
		if s.data.id in ["workbench", "forge", "campfire"] and Vector2(p.x - player.global_position.x, p.z - player.global_position.z).length() < 5.5: at = p; at.y = W.height_at(p.x, p.z) + 0.95; break
	if at == Vector3.INF or player.riding: return
	var d := at - player.global_position
	player.yaw = atan2(-d.x, -d.z)
	player.tool_in_hand = "tool_hammer"
	for k in 2:
		FX.one.after(0.7 * k + 0.02, func(): if is_instance_valid(player): player.gesture("chop"))
		FX.one.after(0.7 * k + 0.3, func(): FX.one.burst(at, Color("#ffd070"), 14, 1.0, 0.5); FX.one.put(FX.STAR, at, Vector3.ZERO, 0.25, 0.25, 0.9, Color("#fff4c0"), 0.8); Sfx.play("craft", 1.0 + 0.2 * k))

# A companion that has met every condition for a new shape is announced once.
func _tell_growth() -> void:
	for b in Game.P.party:
		if not DB.beasts[b.id].evolution: continue
		var checks := Rules.evolution_checks(b, Game.world_state(), Game.P.inv)
		var key := "%s:%s" % [b.uid, b.id]
		var told: Array = Game.P.get("told", [])
		if key in told or not checks.all(func(c): return c[1]): continue
		Game.P["told"] = told + [key]
		hud.announce(Game.bname(b), "Ready to grow  ·  see your beasts", "levelup", b.id)

var _veil: ColorRect
## Dips to black while the world is rearranged, so that nothing jumps.
func dip(then: Callable, hold := 0.3, out := 0.35, back := 0.6, stops := true) -> void:
	if W.headless: then.call(); return
	if _veil == null:
		_veil = ColorRect.new(); _veil.color = Color("#07100c"); _veil.modulate.a = 0.0; _veil.z_index = 60
		_veil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); ui.add_child(_veil)
	_veil.mouse_filter = Control.MOUSE_FILTER_STOP if stops else Control.MOUSE_FILTER_IGNORE
	var tw := _veil.create_tween()
	tw.tween_property(_veil, "modulate:a", 1.0, out)
	tw.tween_callback(then)
	tw.tween_interval(hold)
	tw.tween_property(_veil, "modulate:a", 0.0, back)
	tw.tween_callback(func(): _veil.mouse_filter = Control.MOUSE_FILTER_IGNORE)
func _forage(p: Vector3) -> void:
	for q in pickups.duplicate(): if q.pos.distance_to(p) > 90.0: q.node.queue_free(); pickups.erase(q)
	if pickups.size() >= 9 or randf() > 0.25: return
	var a := randf() * TAU; var s := p + Vector3(cos(a), 0, sin(a)) * randf_range(20, 60); s.y = W.height_at(s.x, s.z); var item: String = DB.biomes[W.biome_at(s.x, s.z)].forage.pick_random(); if s.y < (-1.2 if item in ["pearl_clam", "river_minnow"] else 0.4) or W.normal_at(s.x, s.z).y < 0.8: return
	pickups.append({"item": item, "pos": s, "node": W.place_static("pickup", s, randf() * 6.0, 1.1)})
func _talk(n: Dictionary) -> void:
	if n.id == "npc_elder": Guide.did("talk")
	if n.get("stranger", false):
		var l: TownLife = towns.live.get(n.town); if l == null or VillageTalk.one == null: return
		n.node.home_yaw = atan2(n.pos.x - player.global_position.x, n.pos.z - player.global_position.z); VillageTalk.one.say(n.node, l.word(n.id), 0.0, true); player.gesture("wave"); return
	var knocked := indoors(n.id); var town: bool = n.has("town")
	if knocked: (towns.answer(n.id) if town else life.answer(n.id)); Sfx.play("chop", 0.6, -12.0)
	player.busy = true; hud.visible = false; talking_to = n.id; var who := name_of(n.id); player.talk_to(n.node); Trade.who = n.id
	if n.id == "npc_trader":
		var line: String = Trade.LATE if Game.P.clock > Trade.UNTIL - 0.04 else Trade.GREET[(int(Game.P.day) / Trade.EVERY) % Trade.GREET.size()]
		dialog.say(who, line, [["Barter", func(): menu.open("Trade")], ["Farewell"]]); return
	if town and not knocked and not n.id in Game.P.get("met", []):
		Game.P["met"] = Game.P.get("met", []) + [n.id]; dialog.say(who, Towns.person(n.id).hello, [["Hello", _talk.bind(n)], ["Farewell"]]); return
	for id in Game.P.quests: var q: Dictionary = DB.quest_by_id[id]; if q.giver == n.id and Game.quest_complete(id): dialog.say(who, q.done if q.done != "" else "Thank you!", [["Thank you", func(): Game.quest_turn_in(id)]], q.reward); return
	for q in DB.quests: if q.giver == n.id and Game.quest_available(q): dialog.say(who, q.intro, [["I will do it", func(): Game.quest_start(q.id)], ["Not now"]]); return
	for id in Game.P.quests: var q: Dictionary = DB.quest_by_id[id]; if q.giver == n.id: dialog.say(who, Voices.waiting(n.id) % q.name, [["On my way"]]); return
	if knocked: dialog.say(who, Voices.knock(n.id), [["Good night"]]); return
	dialog.say(who, Voices.small_talk(n.id), (_service(n) if town else []) + [["Farewell"]])
func indoors(id: String) -> bool: return life != null and life.indoors(id) or towns != null and towns.indoors(id)
## What somebody in a town does for a Warden, as choices under their words.
func _service(n: Dictionary) -> Array:
	var who := Towns.person(n.id); var out := []
	match who.service:
		"board": out = [["See the board", _board.bind(n.town)]]
		"bondstall": out = [["Look at the stones", func(): menu.open("Trade")]]
		"bait": out = [["Look at the lures", func(): menu.open("Trade")]]
		"saddler": out = [["Look at the saddles", func(): menu.open("Trade")]]
		"brewer": out = [["What is brewing?", func(): menu.open("Trade")]]
		"smith": out = [["Show me the stones", func(): menu.open("Trade")]]
		"trials": out = [["Stand for a rank", trials.ask.bind(n)]]
		"exchange": out = [["What is it worth?", func(): menu.open("Trade")]]
		"cook": out = [["Have some soup", _soup.bind(n)], ["Use the fire", func(): menu.open("Craft")]]
		"healer": out = [["Please have a look", _mend.bind(n)]]
		"lamps": out = [["Follow the lamps", _roads.bind(n.town)]]
		"breeder": out = [["About a young one", func(): menu.open("Nursery")]]
	if who.get("bed", false): out.append(["A bed, please", _rest.bind({"id": "inn", "town": n.town})])
	return out
## A lure goes down at the Warden's feet, if this is a place for it.
func lay_lure(id: String) -> void:
	var p := player.global_position + Vector3(-sin(player.yaw), 0, -cos(player.yaw)) * 1.2; var why := ""
	if W.eco.baits.any(func(q): return q.has("left") and q.pos.distance_to(p) < 120.0): why = "One lure at a time. Too many smells"
	elif p.x > Caves.EAST - 500.0: why = "Not in here"
	elif Towns.inside(p, 12.0) or W.site_near(p, 45.0) == "hearthwall": why = "Not this close to people"
	elif Atlas.at(p.x, p.z).beasts.is_empty(): why = "Nothing lives here that would come"
	elif id == "lantern_lure" and not Game.is_night(): why = "Nobody sees a light by day. Try it at night"
	elif id == "deep_lure" and not range(16).any(func(i): return W.height_at(p.x + cos(i * TAU / 16.0) * 14.0, p.z + sin(i * TAU / 16.0) * 14.0) < -0.3): why = "It belongs beside water"
	if why != "": Game.toast.emit(why, Color("#ffc0a0")); return
	if not Game.pay({id: 1}): return
	player.gesture("pick"); Sfx.play("good", 0.8, -9.0); Game.toast.emit("The lure is out. Step back and wait", Color("#cfe8ff")); Game.save()
	Net.bait(id, p)
func _again(n: Dictionary, line: String) -> void: player.busy = true; hud.visible = false; talking_to = n.id; dialog.say(name_of(n.id), line, [["Thank you"]])
## One bowl a day from each pot.
func _soup(n: Dictionary) -> void:
	var had: Dictionary = Game.P.get("soup", {})
	if int(had.get(n.id, -1)) == int(Game.P.day): _again(n, Towns.person(n.id).get("soup_done", "Come back tomorrow.")); return
	had[n.id] = int(Game.P.day); Game.P["soup"] = had; Game.P.food = minf(100.0, Game.P.food + 45.0); Game.P.hp = minf(Game.max_hp(), Game.P.hp + 40.0); player.gesture("pick"); Sfx.play("good", 0.9, -9.0); Game.toast.emit("Warm soup  ·  you feel much better", Color("#ffe0b0"))
func _mend(n: Dictionary) -> void:
	if Game.P.party.all(func(b): return b.hp >= Rules.stat(b, "hp")) and Game.P.hp >= Game.max_hp() - 1.0: _again(n, Towns.person(n.id).get("well", "Nothing wrong with any of you. Next.")); return
	dip(func(): Game.P.hp = Game.max_hp(); for b in Game.P.party: b.hp = float(Rules.stat(b, "hp"))
	, 0.4); FX.one.after(0.5, func(): summon(); Game.party_changed.emit(); Game.toast.emit("Everybody is patched up", Color("#c8f0a0")); Sfx.play("good", 1.0, -8.0); Game.save())
func _board(town: String) -> void: board_of = town; menu.open("Board")
var board_of := ""
## The signpost: every town the Warden has walked to once.
func _roads(from: String) -> void:
	if W.eco.beasts.any(func(b): return is_instance_valid(b) and b.kind == Beast.WILD and b.state == "fight" and b.global_position.distance_to(player.global_position) < 40.0): Game.toast.emit("Not with a fight going on", Color("#ffc0a0")); return
	var ch := []
	for id in Game.P.get("towns", ["hearthwall"]):
		if id != from and (id == "hearthwall" or not Towns.by_id(id).is_empty()): ch.append(["Hearthwall" if id == "hearthwall" else str(Towns.by_id(id).name), _travel.bind(id)])
	player.busy = true; hud.visible = false; dialog.say("Signpost", "A good road and the lamps all lit. Where to?" if not ch.is_empty() else "The arms point to places you have not walked to yet.", ch + [["Stay"]])
func _travel(id: String) -> void:
	var to := town_door(id); var hours := Vector2(to.x - player.global_position.x, to.z - player.global_position.z).length() / 3200.0
	dip(func():
		player.global_position = to; player.vel = Vector3.ZERO; if Net.is_authority(): Game.advance_clock(hours * 0.14)
		W.update_focus(to); summon(); Game.save(), 0.9)
func town_door(id: String) -> Vector3:
	var t := Towns.by_id(id); var p := Vector3(0.0, 0.0, 372.0) if t.is_empty() else Vector3(t.x + t.home[0], 0, t.z + t.home[1]); p.y = W.height_at(p.x, p.z); return p
func _altar() -> void:
	var s := Game.altar; if Game.offer_at_altar(s): return
	var boss := false; for id in Game.P.quests: var q: Dictionary = DB.quest_by_id[id]; for i in q.steps.size(): if q.steps[i].type == "echo" and q.steps[i].target == s and Game.P.quests[id].prog[i] < 1 and q.steps.slice(0, i).all(func(x): return Game.P.quests[id].prog[q.steps.find(x)] >= x.count): boss = true
	var id2: String = DB.mythic_of[s]; var nm: String = DB.beasts[id2].name; var ch := []
	if W.eco.beasts.any(func(b): return is_instance_valid(b) and not b.dead and b.data.id == id2): Game.toast.emit("It is already here", Color("#a0fff0")); return
	if not Net.is_authority(): Game.toast.emit("Only the host can wake an altar", Color("#ffc0a0")); return
	if boss: ch.append(["Wake the echo (level %d)" % Game.echo_level(s), func(): _wake(id2, true)])
	elif Game.echo_stirs(s): ch.append(["Wake the echo again (level %d)" % Game.echo_level(s), func(): _wake(id2, true)])
	if s in Game.P.get("calmed", []) or (s in ["verdant_vale", "whisperwood", "mirror_lakes"] and Game.P.level >= 18): ch.append(["Call %s (1 Firstborn Shard)" % nm, _call_mythic.bind(id2)])
	ch.append(["Leave"]); player.busy = true; hud.visible = false; dialog.say("Altar of the " + DB.biomes[s].name, "The stone is cool. What slept here is asleep again, and will be for a day or two." if Game.echo_calmed(s) and not Game.echo_stirs(s) else "The stone is warm. Something very large is remembering being alive.", ch)
func _call_mythic(id: String) -> void:
	if Game.take("firstborn_shard"): _wake(id, false)
	else: Game.toast.emit("The altar wants a Firstborn Shard", Color("#ffc0a0"))
func _rest(s: Dictionary) -> void:
	dip(func():
		Guide.did("rest"); Guide.did("weary"); Game.rest(); summon(); banner("Morning" if Game.P.clock < 0.4 else "Rested")
		if s.id == "tent": Game.P.home = [s.x, s.z]
		elif s.id == "inn": var d := town_door(s.town); Game.P.home = [d.x, d.z], 0.6)
func _wake(id: String, echo: bool) -> void:
	var p := player.global_position - player.model.global_basis.z * 9.0; var lv := Game.echo_level(DB.beasts[id].habitat.biomes[0]) if echo else clampi(DB.beasts[id].habitat.level_range[1], 12, 70); var b := W.eco.spawn(id, lv, p, 0, echo); FX.one.ring(p, Color("#a0fff0"), 10.0, 1.4); Sfx.play("thunder"); banner(("Echo of " if echo else "") + DB.beasts[id].name); player.set_lock(b); if echo: b.target = player; b.state = "fight"; b.enraged = 60.0

# ---- bonding, bait, rewards ----
func throw_stone(id: String) -> void:
	if hud.bonding and is_instance_valid(hud.bonding): return
	if Game.count(id) < 1:      # out of the chosen kind: the plainest one there is, never quietly the best
		for s in ["stone_rough", "stone_carved", "stone_runed", "stone_firstborn"]:
			if Game.count(s) > 0: id = s; hud.stone = s; break
	if Game.count(id) < 1: Game.toast.emit("No bondstones left. Craft some at a workbench.", Color("#ffc0a0")); return
	if player.lock == null: player.cycle_lock()
	var b := player.lock; if b == null: return
	if b.global_position.distance_to(player.global_position) > 20.0 + (4.0 if player.riding else 0.0): Game.toast.emit("Too far to throw", Color("#ffc0a0")); return
	if b.echo: Game.toast.emit("An echo cannot be held", Color("#ffc0a0")); return
	if b.trial: Game.toast.emit("It already has a home. It lives behind the customs house", Color("#ffc0a0")); return
	if b.global_position.y - player.global_position.y > 9.0: Game.toast.emit("It is too high up", Color("#ffc0a0")); return
	Guide.did("bond"); Game.take(id); player.tool_in_hand = id; player.gesture("throw"); var d := b.global_position - player.global_position; player.yaw = atan2(-d.x, -d.z); if player.companion and is_instance_valid(player.companion): player.companion.order_target = null
	var r := Bonding.new(); W.add_child(r); hud.bonding = r; r.throw_at(b, id, player.global_position + Vector3(0, 1.6, 0))
func throw_bait(i: String) -> void:
	if Game.forbidden(): return
	if Game.count(i) < 1: for k in Game.P.inv: if DB.items[k].kind == "bait": i = k; hud.bait_i = k; break
	if not Game.take(i): Game.toast.emit("No bait left", Color("#ffc0a0")); return
	player.tool_in_hand = "pickup"; player.gesture("throw"); Sfx.play("throw", 1.3); var to := player.global_position - (player.cam.global_basis.z * Vector3(1, 0, 1)).normalized() * 7.0; if player.lock: to = player.global_position.lerp(player.lock.global_position, 0.7) if player.lock.global_position.distance_to(player.global_position) < 16.0 else player.global_position + (player.lock.global_position - player.global_position).normalized() * 11.0
	Guide.did("bait"); Net.bait(i, to); Game.toast.emit("Left %s out" % DB.item_name(i), Color("#ffd0d8"))
func beast_fell(b: Beast, by: Beast) -> void:
	if b.kind != Beast.WILD: return
	if b.trial: trials.fell(b); return
	W.eco.shift_abundance(b.data.id, -0.05); caves.lost(b)
	if by and is_instance_valid(by) and by.kind == Beast.COMPANION: reward(b.data.id, b.data.level, b.echo); if b.title != "": spoils(b)
	if player.lock == b: player.set_lock(null)
func reward(id: String, level: int, echo: bool) -> void:
	var d: Dictionary = DB.beasts[id]; var a := Game.active_beast(); var x := Rules.xp_yield(id, level) * (3 if echo else 1); if not a.is_empty(): a.wins += 1; Game.add_bond(a, 0.6)
	for b in Game.P.party: Game.gain_beast_xp(b, x if b == a else int(x * 0.35))
	Game.gain_xp(int(x * 0.3)); Game.P.stats.wins += 1; Game.journal.emit("defeat", id, 1, {})
	var loot := {}
	for q in d.drops: if randf() < float(q.chance): loot[q.item] = loot.get(q.item, 0) + 1 + (randi() % 2)
	if not d.ecology.diet in ["mineral", "energy"] and randf() < 0.5: loot["raw_meat"] = loot.get("raw_meat", 0) + 1
	if d.ecology.locomotion == "flying" and d.stage + int(d.rarity in ["rare", "epic"]) >= 3 and randf() < 0.12: loot["sky_plume"] = 1
	if echo: loot["firstborn_shard"] = 1
	# one line for the whole victory: what was learnt and what was left behind
	var line := PackedStringArray(["%s yields" % d.name, "%d XP" % x])
	for i in loot: Game.give(i, loot[i], true); line.append("%d %s" % [loot[i], DB.item_name(i)])
	Game.toast.emit("  ·  ".join(line), Color("#ffe6a0")); Sfx.play("good", 1.0, -8.0)
	if echo: var s: String = d.habitat.biomes[0]; Game.echo_rests(s); Game.journal.emit("echo", s, 1, {}); banner("The echo rests")
## A named beast leaves more than its kind does.
func spoils(b: Beast) -> void:
	var lv := int(b.data.level); var loot := {"stone_carved" if lv < 30 else "stone_runed": 2 + lv / 10, "ingot": 1 + lv / 8}
	for q in b.def.drops: loot[q.item] = loot.get(q.item, 0) + 2
	var line := PackedStringArray(["%s is beaten" % b.title])
	for i in loot: Game.give(i, loot[i], true); line.append("%d %s" % [loot[i], DB.item_name(i)])
	Game.toast.emit("  ·  ".join(line), Color("#ffd27a")); Game.gain_xp(lv * 8); Sfx.play("quest"); Game.journal.emit("elite", b.title, 1, {})
func warden_down() -> void:
	if trials.on(): player.set_lock(null); trials.finish(false); return
	banner("You fall"); player.set_lock(null); Sfx.play("fail"); await get_tree().create_timer(2.2).timeout
	dip(_wake_at_home, 0.5)
func _wake_at_home() -> void:
	var lost := []; for k in Game.P.inv.keys(): if DB.items[k].kind in ["resource", "material"] and Game.count(k) > 3: var n := int(Game.count(k) * 0.2); if n > 0: Game.take(k, n); lost.append(k)
	for b in W.eco.beasts: if is_instance_valid(b) and b.kind == Beast.WILD and b.state == "fight": b.state = "idle"; b.target = null
	var h: Array = Game.P.home; player.global_position = Vector3(h[0], W.height_at(h[0], h[1]), h[1]); player.vel = Vector3.ZERO; player.downed = false; Game.P.hp = Game.max_hp() * 0.6; Game.P.food = maxf(Game.P.food, 30.0); player.exposure = 0.0; for b in Game.P.party: b.hp = maxf(b.hp, Rules.stat(b, "hp") * 0.3)
	summon(); banner("You wake by the fire"); if lost.size(): Game.toast.emit("A fifth of your materials were lost on the way", Color("#ffc0a0"))
func hazard() -> String:
	var B: Dictionary = DB.biomes[Game.biome]; if player.global_position.distance_to(W.site_pos("hearthwall")) < 45 or Towns.inside(player.global_position) or W.eco.near_fire(player.global_position): return ""
	if B.temp <= -2 and Game.count("warm_cloak") < 1 and not Traits.shelters("cold"): return "Freezing: craft a Warm Cloak"
	if B.temp >= 2 and Game.count("cool_wrap") < 1 and not Traits.shelters("heat") and not (Game.biome == "sunscar_dunes" and Game.is_night()): return "Burning heat: craft a Cool Wrap"
	if B.get("hazard", "") == "poison_fog" and Game.weather_in(Game.biome) == "fog" and Game.count("fen_mask") < 1: return "Poison fog: craft a Fen Mask"
	return ""
## Who to see next: someone waiting for a finished task, or, with nothing to do, the next person with one.
func next_giver() -> String:
	for id in Game.P.quests:
		if Game.quest_complete(id) and not DB.quest_by_id[id].has("job"): return DB.quest_by_id[id].giver
	if Game.P.quests.is_empty():
		for main_line in [true, false]:
			for q in DB.quests:
				if bool(q.main) == main_line and Game.quest_available(q): return q.giver
	return ""
## What the compass and the charts point at. Under the ground everything outside lies beyond the way out.
func markers() -> Array:
	var out := _markers()
	if Game.indoors:
		var way_out := Vector3.INF      # one way for all of it
		for m in out:
			if Caves.inside(m[0]): continue
			if way_out == Vector3.INF: way_out = caves.via(m[0])
			m[0] = way_out
	_marks = out; _marks_t = _now + 0.2; return out
## The same for the eye, looked up five times a second: compass, chart and beacons all ask in every frame.
func marks() -> Array: return _marks if _now < _marks_t and _now > _marks_t - 0.3 else markers()
var _marks: Array = []
var _marks_t := -1.0
func _markers() -> Array:
	var out := []; var ng := next_giver()
	for n in npcs:
		if n.id == ng: out.append([via(n.pos), Color("#c8f0a0")]); ng = "-"
	if ng != "" and not Towns.person(ng).is_empty(): out.append([via(Towns.whereabouts(ng)), Color("#c8f0a0")])
	for id in Game.P.quests:      # places to walk to and grounds a board sends one to
		var q: Dictionary = DB.quest_by_id[id]
		for i in q.steps.size():
			if Game.P.quests[id].prog[i] >= q.steps[i].count: continue
			var at := place_of(q.steps[i]); if at != Vector3.INF: out.append([via(at), Color("#ffe08a")]); break
	if Game.P.has("way"): var wx := float(Game.P.way[0]); var wz := float(Game.P.way[1]); out.append([via(Vector3(wx, W.height_at(wx, wz), wz)), MenuMap.WAY])
	if worn_out():
		var fire := nearest_fire()
		if fire != Vector3.INF: out.append([via(fire), Color("#ffb070")]); return out
	var spot := task_spot()
	if spot != Vector3.INF: out.append([via(spot), Color("#ffe08a")])
	if ng == "": if player.global_position.distance_to(W.site_pos("hearthwall")) > 60: out.append([W.site_pos("hearthwall"), Color("#ffd070")])
	for id in Game.P.quests: var q: Dictionary = DB.quest_by_id[id]; for i in q.steps.size(): if q.steps[i].type in ["reach", "echo"] and Game.P.quests[id].prog[i] < 1: out.append([W.site_pos(q.steps[i].target), Color("#7af0e0")]); break
	return out

## Where a step wants the Warden to go, when it is one place on the map.
func place_of(s: Dictionary) -> Vector3:
	if s.type == "place":
		if not Towns.by_id(s.target).is_empty(): return town_door(s.target)
		if not Caves.by_id(s.target).is_empty(): return caves.lead(s.target)
		if Ruins.data().has(s.target): return finds.ruins.centre(s.target)
	elif s.get("ground", "") != "" and Atlas.by_id.has(s.ground) and Atlas.at(player.global_position.x, player.global_position.z).id != s.ground: var z: Dictionary = Atlas.by_id[s.ground]; return Vector3(z.x, W.height_at(z.x, z.z), z.z)
	return Vector3.INF
## No beast is left that can stand: nothing else matters until they have rested.
func worn_out() -> bool: return not Game.P.party.is_empty() and Game.P.party.all(func(b): return float(b.hp) <= 0.0)
func nearest_fire() -> Vector3:
	var best := Vector3.INF; var here := player.global_position
	for s in built:
		if not s.data.id in ["campfire", "tent"]: continue
		var q := Vector3(s.data.x, W.height_at(s.data.x, s.data.z), s.data.z)
		if q.distance_to(here) < best.distance_to(here): best = q
	return best

# ---- the first steps ----
var _friend: Beast
var _gates: Array = []
## Where to head for `to`: the gate first, when the village wall stands between.
func via(to: Vector3) -> Vector3:
	if caves and (Caves.inside(player.global_position) or Caves.inside(to)): return caves.via(to)
	var c := W.site_pos("hearthwall")
	var a := Vector2(player.global_position.x - c.x, player.global_position.z - c.z); var b := Vector2(to.x - c.x, to.z - c.z)
	if (a.length() < 40.0) == (b.length() < 40.0) or _gates.is_empty(): return to
	var best := 0.0; var short := 1e9
	for g in _gates:
		var at := Vector2.from_angle(g) * 40.0
		var far: float = a.distance_to(at) + at.distance_to(b)
		if far < short: short = far; best = g
	# already lined up with the opening: head straight on
	var gate := Vector2.from_angle(best) * 40.0
	var line := Geometry2D.segment_intersects_circle(a, b, Vector2.ZERO, 40.0) if a.length() > 40.0 else 1.0 - Geometry2D.segment_intersects_circle(b, a, Vector2.ZERO, 40.0)
	if line >= 0.0 and a.lerp(b, line).distance_to(gate) < 3.5: return to
	var p := c + Vector3(gate.x, 0, gate.y); p.y = W.height_at(p.x, p.z); return p
func road_point(out: float, aside := 0.0) -> Vector3:
	var c := W.site_pos("hearthwall"); var best := PI * 0.5
	for s in W.meta.sites:
		if s == "hearthwall": continue
		var q := W.site_pos(s) - c; var a := atan2(q.z, q.x)
		if absf(wrapf(a - PI * 0.45, -PI, PI)) < 0.3: best = a
	var p := c + Vector3(cos(best), 0, sin(best)) * out + Vector3(-sin(best), 0, cos(best)) * aside
	p.y = W.height_at(p.x, p.z); return p
## One mild berry-lover grazes beside the road until the first bond is made.
func _tutor() -> void:
	if not Game.P.get("tour", false) or Game.P.stats.captures > 0 or not Net.is_authority(): return
	if is_instance_valid(_friend) and not _friend.dead: return
	var at := road_point(50.0, -9.0)
	if player.global_position.distance_to(at) > 80.0: return
	_friend = W.eco.spawn("bramlet", 2, at)
## Where the first two tasks can be done, for the marker: the nearest bush, tree or rock that is still missing, flat
## ground for a fire, the bench, the first beast to befriend.
var _spot := {}
func task_spot() -> Vector3:
	var P: Dictionary = Game.P
	for id in ["m01", "m02"]:
		if not P.quests.has(id): continue
		var steps: Array = DB.quest_by_id[id].steps
		for i in steps.size():
			var s: Dictionary = steps[i]; var left: int = int(s.count) - int(P.quests[id].prog[i])
			if left <= 0: continue
			match s.type:
				"gather": return _spot_of(s.target)
				"build":
					var short := _missing(DB.structures[s.target].cost, 1)
					return _spot_of(short) if short != "" else (Vector3.INF if build_spot(s.target)[1] == "" else _spot_of("flat"))
				"craft":
					var short := _missing(DB.items[s.target].recipe, left)
					return _spot_of(short) if short != "" else _spot_of("bench")
				"capture": return _friend.global_position if is_instance_valid(_friend) and not _friend.dead else Vector3.INF
			return Vector3.INF
	return Vector3.INF
func _missing(cost: Dictionary, times: int) -> String:
	for k in cost: if Game.count(k) < int(cost[k]) * times: return k
	return ""
func _spot_of(want: String) -> Vector3:
	var here := player.global_position
	if want == "bench":
		var best := Vector3.INF
		for s in built: var q := Vector3(s.data.x, here.y, s.data.z); if s.data.id == "workbench" and q.distance_to(here) < best.distance_to(here): best = q
		return best if best.distance_to(here) > 3.0 else Vector3.INF
	if _spot.get("want", "") == want and not Game.P.harvest.has(_spot.get("i", "")) and here.distance_to(_spot.at) <= 90.0 and _now < _spot.until: return _spot.at
	_spot = {"want": want, "at": Vector3.INF, "until": _now + 4.0}
	if want == "flat":
		for r in [6.0, 10.0, 15.0, 22.0, 30.0, 40.0]:
			for k in 12:
				var q: Vector3 = here + Vector3(cos(k * TAU / 12.0), 0, sin(k * TAU / 12.0)) * r; q.y = W.height_at(q.x, q.z)
				if q.y > 0.5 and absf(q.y - here.y) < r * 0.5 and W.normal_at(q.x, q.z).y > 0.93 and W.site_near(q, 28.0) == "" and not Towns.inside(q, 6.0): _spot.at = q; _spot.until = INF; return q
		return Vector3.INF
	var near := 1e9
	for o in W.props_around(here, 90.0):
		if not World.HARVEST.has(o.type) or World.HARVEST[o.type][0] != want or String(World.HARVEST[o.type][3]).ends_with("!"): continue
		var d: float = o.pos.distance_to(here)
		if d < near: near = d; _spot = {"want": want, "at": o.pos, "i": str(o.i), "until": INF}
	return _spot.at

# ---- the village day ----
var life: VillageLife
func note_carter(coming: bool) -> void:
	var who := Trade.NAME.get_slice(" ", 0)
	Game.toast.emit("%s is coming up the road with his cart" % who if coming else "%s has set down his cart at Hearthwall" % who, Color("#f4e4c0")); Sfx.play("toast", 0.9, -8.0)

# ---- camp ----
func stations() -> Dictionary:
	var o := {}; for s in rooms.stations(): o[s] = true
	for s in built: if Vector2(s.data.x - player.global_position.x, s.data.z - player.global_position.z).length() < 5.5: o[s.data.id] = true
	return {"campfire": true, "workbench": true, "forge": true}.keys().filter(func(k): return o.has(k)).reduce(func(a, k): a[k] = true; return a, {})
## Where a structure would go up, and why not there ("" when it can).
func build_spot(id: String) -> Array:
	var r: float = 4.6 if id == "pen" else 2.6; var p := player.global_position - player.model.global_basis.z * r; p.y = W.height_at(p.x, p.z)
	if Game.indoors: return [p, "Nothing can be built under the ground" if Rooms.here.is_empty() else "Not in somebody's house"]
	if W.site_near(p, 24.0) != "" or Towns.inside(p, 6.0): return [p, "Too close to a settlement: step further out"]
	if p.y < 0.4 or W.normal_at(p.x, p.z).y < 0.86: return [p, "The ground here is too rough: find flat ground"]
	return [p, ""]
func build(id: String) -> void:
	var spot := build_spot(id); var p: Vector3 = spot[0]
	if spot[1] != "": Game.toast.emit(spot[1], Color("#ffc0a0")); return
	if built.any(func(s): return Vector2(s.data.x - p.x, s.data.z - p.z).length() < (4.5 if "pen" in [id, s.data.id] else 1.8)): Game.toast.emit("Too close to something else", Color("#ffc0a0")); return
	if Game.P.built.size() >= 60 or not Game.pay(DB.structures[id].cost): return
	var s := {"id": id, "x": p.x, "z": p.z, "r": player.yaw}; Game.P.built.append(s); _place_built(s); Sfx.play("place", 1.0, -5); _raise(built[-1].node, p, 4.6 if id == "pen" else 2.6); if id == "tent": Game.P.home = [p.x, p.z]
	Game.journal.emit("build", id, 1, {}); Game.gain_xp(20); camp_beasts(); Game.save()
func _place_built(s: Dictionary) -> void:
	var p := Vector3(s.x, W.height_at(s.x, s.z), s.z); var n := W.place_static(s.id, p, s.r); W.place_halos({s.id: [Transform3D()]}, n); var sol := []
	if s.id == "wall": for k in [-2.0, -1.0, 0.0, 1.0, 2.0]: sol.append([p + Vector3(cos(s.r), 0, -sin(s.r)) * k, 0.72, 1.2])
	else: var wide: float = {"campfire": 0.7, "workbench": 0.9, "tent": 1.3, "chest": 0.6, "forge": 1.0, "totem": 0.4, "planter": 0.9}.get(s.id, 0.0); if wide > 0: sol.append([p, wide])
	W.solids.append_array(sol)
	if s.id == "campfire": _fire(Vector3.ZERO, n); W.eco.fires.pop_back(); W.eco.fires.append(p)
	built.append({"node": n, "data": s, "solid": sol})
# A new piece of camp goes up with a swing of the hammer, a ring of dust and a little bounce.
func _raise(n: Node3D, p: Vector3, reach: float) -> void:
	if W.headless or n == null: return
	player.tool_in_hand = "tool_hammer"; player.gesture("chop")
	var full := n.scale
	n.scale = full * 0.15
	n.create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(n, "scale", full, 0.45)
	for i in 12:
		var q := p + Vector3(cos(i * TAU / 12.0), 0, sin(i * TAU / 12.0)) * minf(reach * 0.55, 1.8)
		q.y = W.height_at(q.x, q.z) + 0.1
		FX.one.dust(q, W.dust_color(q), 2, 0.3, 1.2)
func pack_up() -> void:
	var b := {}; var bd := 7.0; for s in built: if s.node: var d := Vector2(s.data.x - player.global_position.x, s.data.z - player.global_position.z).length(); if d < bd: bd = d; b = s
	if b.is_empty(): Game.toast.emit("Nothing of yours nearby", Color("#ffc0a0")); return
	built.erase(b); Game.P.built.erase(b.data); for q in b.get("solid", []): W.solids.erase(q)
	W.solids_moved(); W.eco.fires = W.eco.fires.filter(func(f): return f.distance_to(b.node.position) > 0.5); b.node.queue_free(); var c: Dictionary = DB.structures[b.data.id].cost; for k in c: if int(c[k]) / 2 > 0: Game.give(k, int(c[k]) / 2, true)
	if b.data.id == "tent" and Vector2(Game.P.home[0] - b.data.x, Game.P.home[1] - b.data.z).length() < 1.0: Game.P.home = [0.0, 372.0]      # home is the village again
	for w in Game.workers().slice(Game.camp_slots()): Game.assign(w, "")
	camp_beasts(); Game.save()
