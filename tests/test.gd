extends Node
## Headless checks. godot --headless --path . --fixed-fps 20 res://tests/test.tscn -- <rules|fights|eco|story|bond|host|join>
var M: Main
var fails := 0
var checks := 0
func ok(c: bool, what: String) -> void: checks += 1; if not c: fails += 1; print("  FAIL ", what)
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func boot(starter := "ignis") -> void: Game.new_profile("Tester", starter); M = load("res://scenes/main.tscn").instantiate(); add_child(M); M.start(); await frames(2)
func goto(x: float, z: float) -> void: M.player.global_position = Vector3(x, Game.world.height_at(x, z), z); await frames(1)
func calm() -> void: Game.world.eco.set_process(false); for b in Game.world.eco.beasts: if is_instance_valid(b) and b.kind == Beast.WILD: b.queue_free()
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); await call(a[0]); print(a[0], ": ", checks, " checks, ", fails, " failed"); get_tree().quit(1 if fails else 0)

func landmarks() -> void:
	var w := World.new(); var per := {}; var ids := {}
	for l in Landmarks.list():
		ids[l.id] = true; per[l.region] = int(per.get(l.region, 0)) + 1
		ok(l.name != "" and l.lore != "" and l.clear > 0.0, l.id + " is described")
		ok(w.biome_at(l.x, l.z) == l.region, l.id + " stands in its region")
		for s in w.meta.sites: var q: Array = w.meta.sites[s]; ok(Vector2(l.x - q[0], l.z - q[2]).length() >= 60.0, l.id + " is well away from " + s)
		for n in [l.mesh, l.mesh + "_far"] + l.get("parts", []).map(func(p): return p.mesh): ok(ResourceLoader.exists("res://assets/props/%s.glb" % n), l.id + " mesh " + n)
		for s2 in l.solids: ok(s2.size() == 3 and Vector2(s2[0], s2[1]).length() <= l.clear + 2.0, l.id + " solid inside its footprint")
	ok(ids.size() == 20 and Landmarks.list().size() == 20, "twenty landmarks with their own ids")
	for b in DB.biomes: ok(int(per.get(b, 0)) == 2, b + " has two landmarks")
	Game.new_profile("Tester", ""); var first: String = Landmarks.list()[0].id; var xp: int = Game.P.xp
	ok(Game.find_landmark(first), "a first visit is marked"); var after: int = Game.P.xp; ok(after > xp, "and teaches the warden something")
	ok(not Game.find_landmark(first) and Game.P.found.size() == 1 and Game.P.xp == after, "only once"); ok(not Game.find_landmark("nowhere"), "unknown places are not places")
	w.free()

## Weight in the movement: how speed is won and lost, that feet stay where they stand, that hips and shoulders go with the legs.
func steps() -> void:
	var s := Steering.new(); var fwd := Vector3(0, 0, -1); var dt := 1.0 / 60.0
	var reach := func(top: float, part: float) -> float:
		var st := Steering.new(); var v := Vector3.ZERO; var n := 0
		while v.length() < top * part and n < 300: v = st.go(v, fwd * top, 0.0, dt); n += 1
		return n * dt
	var run: float = reach.call(Steering.RUN, 0.9); var spr: float = reach.call(Steering.SPRINT, 0.95); ok(run > 0.25 and run < 0.5, "a run is won in a few steps: %.2f s" % run); ok(spr > run and spr < 1.1, "and a sprint a little later: %.2f s" % spr)
	for v0: float in [Steering.WALK, Steering.RUN, Steering.SPRINT]:
		var v := fwd * v0; var way := 0.0; var n := 0
		while v.length() > 0.02 and n < 300: var was := v.length(); v = s.go(v, Vector3.ZERO, 0.0, dt); way += v.length() * dt; n += 1; ok(v.length() <= was, "never faster while stopping")
		var told := Steering.halt(v0).x; ok(absf(way - told) < 0.15 and way < 3.0, "stops from %.1f where it says: %.2f m, said %.2f" % [v0, way, told])
	# every rate of frames gives the same movement
	var ends := []
	for hz: float in [20.0, 30.0, 60.0, 120.0]:
		var st := Steering.new(); var v := Vector3.ZERO; var at := Vector3.ZERO; var yaw := 0.0
		for i in int(hz * 1.0): v = st.go(v, fwd * Steering.RUN, yaw, 1.0 / hz); at += v / hz
		ends.append(at.length())
	ok(ends.max() - ends.min() < 0.35, "slow and fast phones get equally far: %s" % [ends])
	# turned by any angle: faces the new way soon, without swinging past it
	for deg in [30, 60, 90, 135, 180]:
		var st := Steering.new(); var v := fwd * Steering.RUN; var yaw := 0.0; var want := Steering.way(deg_to_rad(deg)) * Steering.RUN; var past := 0.0; var t := -1.0
		for i in 90:
			v = st.go(v, want, yaw, dt); yaw = st.face(yaw, st.heading if v.length() < 2.5 else Steering.angle(v), dt); var off := wrapf(deg_to_rad(deg) - yaw, -PI, PI)
			past = maxf(past, absf(yaw) - deg_to_rad(deg)); if t < 0.0 and absf(off) < 0.12 and v.angle_to(want) < 0.12: t = i * dt
		ok(t > 0.05 and t < 0.75, "round by %d degrees in %.2f s" % [deg, t]); ok(past < 0.10, "and not past it: %.2f" % past); ok(st.pivot == 0.0 and v.length() > 4.5, "running again afterwards")
	var mid := Steering.new(); var mv := mid.go(fwd * 5.0, Vector3(0, 0, 5.4), 0.0, dt); ok(mid.pivot > 0.0, "straight back plants a foot"); var keep := [mid.pivot, mid.side, mid.gain, mid.heading]; mid.peek(mv, Vector3(0, 0, 5.4), 0.0, 0.3); ok(keep == [mid.pivot, mid.side, mid.gain, mid.heading], "looking ahead changes nothing")
	for i in 4: mv = mid.go(mv, fwd * 5.4, 0.0, dt)
	ok(mid.pivot == 0.0 and mv.z < 0.0, "a change of mind breaks the turn off")
	# the whole body, every villager too, at a fast and a slow rate of frames
	Game.new_profile("Tester", "ignis"); var Walker = load("res://src/tools/stride.gd").Walker
	for look in ["warden", "warden_b", "npc_elder", "npc_smith", "npc_scout", "npc_carter", "npc_healer"]:
		for hz: float in [60.0, 25.0] if look == "warden" else [40.0]:
			var w = Walker.new(); w.set_meta("look", look); add_child(w); w.motion.t = 1.0; w.motion._next = 99.0; var h := 1.0 / hz; var was := [Vector3.INF, Vector3.INF]; var slid := 0.0; var held := 0; var hips := 0.0; var chest := 0.0; var sunk := 0.0; var low := 1.0; var knee := 0.0
			for part in [[Vector3.ZERO, 0.3], [fwd * 1.9, 1.2], [fwd * 5.4, 1.2], [fwd * 8.6, 1.0], [Vector3.ZERO, 1.0], [fwd * 5.4, 0.8], [Vector3(0, 0, 5.4), 1.0], [Vector3.ZERO, 1.6]]:
				for i in int(part[1] * hz):
					w.go(part[0], h); var pos := func(b: String) -> Vector3: return w.skel.get_bone_global_pose(w._b[b]).origin
					for k in 2:
						var ball: Vector3 = w.global_transform * (w.model.transform * pos.call("toe%d" % k)); low = minf(low, ball.y)
						if w.motion.feet.down[k]:
							if was[k] != Vector3.INF: slid += Vector2(ball.x - was[k].x, ball.z - was[k].z).length(); held += 1
							was[k] = ball
						else: was[k] = Vector3.INF
					sunk = maxf(sunk, w.motion._sink)
					if part[0].z < -1.0 and w.speed_now > 1.5: var gap: float = pos.call("foot0").z - pos.call("foot1").z; hips += gap * (pos.call("leg0u").z - pos.call("leg1u").z); chest += gap * (pos.call("arm0").z - pos.call("arm1").z)
			ok(100.0 * slid / held < 0.9, "%s at %d frames: standing feet stand (%.2f cm)" % [look, hz, 100.0 * slid / held]); ok(sunk < (0.12 if hz > 30.0 else 0.15), "%s: legs long enough for the steps (%.2f)" % [look, sunk]); ok(low > -0.03, "%s: no boot under the floor (%.3f)" % [look, low])
			ok(hips > 0.0, look + ": the hip goes forward with its leg"); ok(chest < 0.0, look + ": and the shoulder against it"); ok(w.speed_now < 0.05 and w.motion.feet.down == [true, true], look + " stands still on both feet at the end"); w.queue_free()

## Every shader of the land is made ready while the title wakes: one left out would stop the game when it is first seen.
func warmed() -> void:
	for f in DirAccess.get_files_at("res://shaders"):
		if not f.ends_with(".gdshader") or FileAccess.get_file_as_string("res://shaders/" + f).begins_with("shader_type sky"): continue
		ok(Warmup.KINDS.has(f.get_basename()), f + " is warmed up")
	for k in Warmup.KINDS: ok(ResourceLoader.exists("res://shaders/%s.gdshader" % k), k + " is there to be warmed up")
	for k in World.SOILS: ok(Warmup.KINDS.has(k), k + " is warmed up")
## The paint of each tile of the ground is chosen by a file made from the maps: it must be of the same day as they are.
func soils() -> void:
	var f := FileAccess.get_file_as_bytes("res://assets/world/kinds.bin"); var h := HashingContext.new(); h.start(HashingContext.HASH_MD5)
	for n in ["ground", "aux", "rock", "normal", "shore", "wood", "height"]: h.update(FileAccess.get_file_as_bytes("res://assets/world/%s.bin" % n))
	ok(f.size() == 4 * World.NC * World.NC + 16 and f.slice(-16) == h.finish(), "the tiles' kinds are of these maps (else: python3 tools/art/bake_kinds.py)")
	for k in 128:
		var has := {}
		for off in [false, true]:
			var n := World.ground_of(k, off); var code := FileAccess.get_file_as_string("res://shaders/%s.gdshader" % n)
			for q in [["DRY", World.DRY], ["LAVA", World.LAVA], ["HEATH", World.HEATH], ["ROCK", World.STEEP], ["TOWN", World.TOWN], ["FALL", World.FALL]]: if k & q[1]: has[q[0]] = has.get(q[0], true) and not code.contains("#define NO_" + q[0] + "\n")
			if k & World.DARK and k & World.STEEP: has["DARK"] = has.get("DARK", true) and not code.contains("#define PALE\n")
			if not off: has["near"] = not code.contains("#define FAR\n")
		ok(has.values().all(func(v): return v), "kind %d is painted with all it needs" % k)
func rules() -> void:
	warmed(); soils()
	landmarks()
	trade()
	names()
	village_day()
	wind()
	shapes()
	ok(DB.order.size() == 152, "152 beasts"); var names := {}; for id in DB.order: names[DB.beasts[id].name] = true
	ok(names.size() == 152, "names are unique")
	for id in DB.order:
		var d: Dictionary = DB.beasts[id]; ok(ResourceLoader.exists("res://assets/beasts/%s.glb" % id), id + " model"); ok(ResourceLoader.exists("res://assets/icons/%s.png" % id), id + " icon"); ok(Rules.learnset(id, 1).size() > 0, id + " knows a move at level 1"); ok(Rules.learnset(id, int(d.habitat.level_range[0])).any(func(m): return DB.moves[m].power > 0), id + " can attack when found")
		for q in d.drops: ok(DB.items.has(q.item), id + " drop " + q.item)
		var base := {"hp": 1.0, "stone": "stone_rough", "warden": d.habitat.level_range[0]}; var worst := Rules.bond_chance(id, d.habitat.level_range[0], base); var best := Rules.bond_chance(id, d.habitat.level_range[0], {"hp": 0.08, "status": "sleep", "bait": "preferred", "condition": true, "unseen": false, "staggered": true, "stone": "stone_runed", "warden": d.habitat.level_range[0], "rhythm": 1.2}); ok(best > worst * 3.0, id + " preparation matters")
		if d.evolution: ok(DB.beasts.has(d.evolution.to), id + " evolves into something real"); if d.evolution.item: ok(DB.items.has(d.evolution.item), id + " evolution item")
	var fresh := Rules.bond_reasons("nubbin", 5, {"hp": 1.0, "stone": "stone_rough", "best": 1.0, "warden": 5}); ok(fresh.any(func(r): return r.text == "Still strong" and not r.good), "a whole beast says it is still strong")
	ok(Rules.bond_advice(fresh, 0, 1.0) == fresh.filter(func(r): return not r.good)[0].help, "the advice is the weightiest thing against you")
	ok(Rules.bond_advice(fresh, 2, 1.0) == "It is wary now. Let it rest.", "thrown at again and again, it wants a rest")
	var worn := Rules.bond_reasons("nubbin", 5, {"hp": 0.1, "status": "sleep", "bait": "preferred", "condition": true, "stone": "stone_carved", "best": 1.0, "warden": 5}); ok(worn.slice(0, 3).all(func(r): return r.good), "a prepared throw shows green")
	ok(Rules.bond_advice(worn, 0, 0.7).begins_with("Tap"), "a fumbled ritual is named")
	for id in DB.order: for r in Rules.bond_reasons(id, 9, {"hp": 1.0, "warden": 1}): if not r.good: ok(r.help != "" and r.text.split(" ").size() <= 3, id + " short reason " + r.text)
	var room := Vector2(690, 458)
	for groups in [[2, 1, 1], [2, 5, 2, 1, 2, 5], [4, 12, 6, 4, 6, 18]]:
		var lay := MenuItems.shelf_layout(room, groups)
		var seen := floori((room.y + MenuItems.GAP) / (lay.cell.y + MenuItems.GAP))
		ok(lay.fits or absf(seen * (lay.cell.y + MenuItems.GAP) - MenuItems.GAP - room.y) < float(seen), "the satchel shows whole rows: %s" % str(groups))
	ok(MenuItems.shelf_layout(room, [2, 1]).named and MenuItems.shelf_layout(room, [2, 5, 2, 1, 2, 5]).fits, "names when there is room, one screen when there is not")
	print("  bonding odds at equal level (careless throw / well prepared with a fitting stone / everything right with a runed stone)")
	for r in ["common", "uncommon", "rare", "epic", "mythic"]:
		var s := [0.0, 0.0, 0.0]; var n := 0
		for id in DB.order:
			if DB.beasts[id].rarity != r: continue
			var l := int(DB.beasts[id].habitat.level_range[0]); n += 1; var st: String = {"common": "stone_rough", "uncommon": "stone_rough", "rare": "stone_carved", "epic": "stone_runed", "mythic": "stone_firstborn"}[r]
			s[0] += Rules.bond_chance(id, l, {"stone": "stone_rough", "warden": l}); s[1] += Rules.bond_chance(id, l, {"hp": 0.15, "status": "root", "bait": "liked", "condition": true, "stone": st, "warden": l}); s[2] += Rules.bond_chance(id, l, {"hp": 0.08, "status": "sleep", "bait": "preferred", "condition": true, "staggered": true, "stone": "stone_runed" if r != "mythic" else "stone_firstborn", "warden": l, "rhythm": 1.2, "familiarity": 10})
		print("   %-9s %5.1f%%  %5.1f%%  %5.1f%%" % [r, 100 * s[0] / n, 100 * s[1] / n, 100 * s[2] / n])
	for i in DB.items: var it: Dictionary = DB.items[i]; for k in it.recipe: ok(DB.items.has(k), i + " recipe " + k)

## What a device starts with, and how the sharpness follows the pace.
func pace() -> void:
	for q in [["Adreno (TM) 750", 11.5, 1], ["Adreno (TM) 660", 7.5, 1], ["Adreno (TM) 610", 5.6, 0], ["Adreno (TM) 619", 7.5, 0], ["Mali-G52 MC2", 5.7, 0], ["Mali-G57 MC2", 7.6, 0], ["Mali-G78 MP14", 7.6, 1], ["Mali-G715-Immortalis MC11", 11.5, 1], ["Mali-G615 MC2", 7.5, 1], ["PowerVR Rogue GE8320", 3.8, 0], ["Samsung Xclipse 940", 7.5, 1], ["Apple A15 GPU", 5.8, 1], ["Adreno (TM) 750", 3.7, 0], ["something new", 7.6, 1], ["something new", 5.6, 0]]:
		ok(Game.first_quality(q[0], q[1]) == q[2], "%s with %.1f GB starts on %d" % q)
	var keep := [Game.render_scale, Game.quality]; Game.quality = 1; Game.P.settings["fps"] = 60
	var again := func(): Game.render_scale = 0.8; Game._slow = 0; Game._fast = 0; Game._was_fps = 0.0; Game._leave = 0.0; Game._cap = 1.0
	again.call(); for i in 20: Game.steady(43.0)
	ok(is_equal_approx(Game.render_scale, 0.8), "where fewer pixels win nothing the picture stays sharp (%.2f)" % Game.render_scale)
	again.call(); for i in 30: Game.steady(43.0 + (0.8 - Game.render_scale) * 90.0)
	ok(Game.render_scale < 0.75 and Game.render_scale > 0.59, "where they help it gives way, but not far (%.2f)" % Game.render_scale); var low := Game.render_scale
	for i in 40: Game.steady(60.0)
	ok(Game.render_scale >= low, "and comes back (%.2f)" % Game.render_scale)
	again.call(); for i in 40: Game.steady(20.0 + (0.8 - Game.render_scale) * 30.0)
	ok(is_equal_approx(Game.render_scale, 0.5), "a slow device goes all the way down (%.2f)" % Game.render_scale)
	Game.render_scale = keep[0]; Game.quality = keep[1]; Game.P.settings.erase("fps")
	var last := 0.0
	for spd in range(20, 160, 2): var v := Beast.pace_of(spd); ok(v > last, "more speed is never slower"); last = v
	ok(Beast.pace_of(40.0) < 0.88 * (4.2 + 40.0 / 24.0) and is_equal_approx(Beast.pace_of(120.0), 4.2 + 5.0), "the quick keep their pace, the others lose an eighth")

## Whatever a companion knows, it strikes when sent: one that keeps its distance uses what carries that far. Every beast is
## sent, with the moves it has at level 5 and at 16, after a foe that stands still.
func willing_a() -> void: await willing(0)
func willing_b() -> void: await willing(1)
func willing_c() -> void: await willing(2)
func willing(part: int) -> void:
	await boot(); calm(); await goto(95, 260); var pl: Player = M.player; var idle: Array = []; var n := 0
	for i in range(part, DB.order.size(), 3):
		var id: String = DB.order[i]
		for lv in [5, 16]:
			var mine := Rules.new_beast(id, lv)
			if not mine.moves.any(func(m): return DB.moves[m].power > 0): continue
			Game.P.party = [mine]; Game.P.active = 0; Game.P.hp = 9999.0; M.summon(); await frames(1); var c: Beast = pl.companion
			var b: Beast = Game.world.eco.spawn("bramlet", 5, pl.global_position + Vector3(6, 0, -6)); b.set_process(false); c.order_target = b; n += 1; var k := 0; var full: float = b.data.hp
			while k < 160 and is_instance_valid(b) and not b.dead and b.data.hp >= full: k += 1; await frames(1)
			if is_instance_valid(b) and not b.dead and b.data.hp >= full: idle.append("%s %d" % [id, lv])
			if is_instance_valid(b): b.queue_free()
	print("   %d sent, idle after 8 s: %s" % [n, ", ".join(idle)]); ok(idle.is_empty(), "every companion strikes when sent: " + ", ".join(idle))

## Far beasts are posed less often, but live at the same pace as the near ones.
func afar() -> void:
	await boot(); calm(); await goto(95, 260); var pl: Player = M.player; var L := []
	for i in 12:
		var d: float = [20.0, 45.0, 80.0, 130.0][i % 4]; var q := pl.cam.global_position + Vector3(1, 0, 0).rotated(Vector3.UP, i * TAU / 12.0) * d
		var b: Beast = Game.world.eco.spawn("bramlet", 5, q); L.append([b, d, b.model.motion.t])
	var n := 20 * 6
	for i in n:
		for q in L: q[0]._st = 9.0; q[0]._think = 9.0
		await frames(1)
	for q in L: var ran: float = q[0].model.motion.t - q[2]; ok(absf(ran - n / 20.0) < 0.6, "a beast %d m off lived %.1f s in %.1f" % [q[1], ran, n / 20.0])

## One button holds a foe and sends the companion, another lets go.
func aiming() -> void:
	await boot(); calm(); await goto(95, 260); Game.P.level = 14; Game.P.party = [Rules.new_beast("ignis", 14)]; Game.P.active = 0; M.summon(); await frames(2); var pl: Player = M.player; var E: Ecosystem = Game.world.eco
	var fw := -pl.cam.global_basis.z; fw.y = 0.0; fw = fw.normalized(); var right := fw.cross(Vector3.UP)
	M.hud.act("lock"); ok(pl.lock == null, "nothing about, nothing held")
	var a: Beast = E.spawn("bramlet", 5, pl.global_position + fw * 9.0); var b: Beast = E.spawn("bramlet", 5, pl.global_position + fw * 14.0 + right * 3.0); for q in [a, b]: q.set_process(false)
	await frames(2); M.hud.act("lock"); var first: Beast = pl.lock; ok(first in [a, b], "aiming holds one"); ok(pl.companion.order_target == first, "and the companion goes for it")
	await frames(2); ok(M.hud._b.unlock.visible, "the button to let go is there")
	M.hud.act("lock"); ok(pl.lock != first and pl.lock in [a, b] and pl.companion.order_target == pl.lock, "again: the other one, and the companion follows")
	M.hud.act("unlock"); ok(pl.lock == null and pl.companion.order_target == null and pl.companion.state == "follow", "letting go calls it back"); await frames(2); ok(not M.hud._b.unlock.visible, "and the button is gone")
	M.hud.act("lock"); var held: Beast = pl.lock; pl.set_lock(null); M.order_move(0); ok(pl.companion.order_target == held, "a move goes to the one it is after, also when the hold is lost"); M.hud.act("unlock")
	b.queue_free(); await frames(2); M.hud.act("lock"); M.hud.act("lock"); ok(pl.lock == a and pl.companion.order_target == a, "the only one there stays held")
	M.hud.act("unlock"); a.set_process(true); a.global_position = pl.global_position - fw * 8.0; a._engage(pl); await frames(1); M.hud.act("lock"); ok(pl.lock == a, "whoever attacks from behind can be aimed at")

func shapes() -> void:
	var stale := []
	for id in DB.order:
		var m := BeastModel.new(); add_child(m); m.setup(id); if BeastModel._baked.get(id, [""])[0] != m._print(): stale.append(id)
		var st: Vector3 = m.seat(); if DB.beasts[id].ride != null: ok(st.x > 0.12 * m.size and st.x < m.crown() + 0.05 and absf(st.z) < (1.3 if m.body == "sauropod" else 0.8) * m.size, id + " has a seat on its back")      # long necks may carry the rider at their root
		m.queue_free()
	ok(stale.is_empty(), "stored shapes match the models, else run tools/shapes.sh: " + ", ".join(stale))
## Something that runs from a hunter tires, stands, and is easier to bond while it pants; left alone it gets its breath back.
func chase() -> void:
	await goto(95, 260); var pl: Player = M.player; Game.P.hp = 9999.0; Game.P.level = 14; Game.P.party = [Rules.new_beast("ignis", 14)]; Game.P.active = 0; M.summon(); await frames(2)
	for id in ["nubbin", "flora_grazor"]:
		var f: Beast = Game.world.eco.spawn(id, 14, pl.global_position + Vector3(5, 0, -5)); pl.set_lock(f); await frames(1); f.data.hp = f.max_hp() * 0.34; f._provoked(pl); var k := 0; var top := 0.0
		ok(f.state == "flee", id + " runs when it is hurt")
		while is_instance_valid(f) and f.winded <= 0.0 and k < 20 * 14:
			var to := f.global_position - pl.global_position; to.y = 0.0; pl.global_position += to.normalized() * minf(0.42, maxf(0.0, to.length() - 5.0)); pl.global_position.y = Game.world.height_at(pl.global_position.x, pl.global_position.z); top = maxf(top, f.vel.length()); k += 1; await frames(1)
		ok(f.winded > 0.0 and k > 20 * 3 and k < 20 * 12, "%s is out of breath after a chase (%.1f s, %.1f m/s)" % [id, k / 20.0, top])
		ok(Bonding.context(f, "stone_rough").staggered, "and easier to bond"); var at := f.global_position; var fled := false
		for q in 30: await frames(1); fled = fled or not is_instance_valid(f) or f.state == "flee"
		var way := at.distance_to(f.global_position) if is_instance_valid(f) else 99.0      # at bay it turns on its hunters, at half its speed
		ok(not fled and way < top * 0.5 * 1.5 + 0.6, "%s runs no more, it turns at bay (%.1f m on, top %.1f m/s)" % [id, way, top])
		if M.player.companion: M.player.companion.hold_fire = true
		pl.set_lock(null); f.state = "idle"; f.target = null; f.enraged = 0.0; f.data.hp = f.max_hp(); pl.global_position += Vector3(60, 0, 0); await frames(20 * 7); ok(is_instance_valid(f) and f.winded <= 0.0 and f.breath > 0.6, "left alone it gets its breath back"); if is_instance_valid(f): f.queue_free()

func fights() -> void:
	await boot(); calm(); await chase(); goto(40, 250); Game.P.level = 14; var R := {}; var W := {}; var N := {}
	# moves are picked at random. Gustle, Jerrakan and Tumbarok are stronger by birth and mostly win even three levels
	# below; the other four are its equals, and against those it wins about nine of ten (25 of 28 measured). After a
	# poor first round two more are fought and all are judged together
	const EQUALS := ["bramlet", "vaultail", "flora_grazor", "mudpin"]; var fair := [0, 0]
	var rounds := [-3, 0, 4]; var again := false
	while not rounds.is_empty():
		var gap: int = rounds.pop_front(); var won := 0; var n := 0; var t := 0.0; var left := 0.0
		for foe_id in ["bramlet", "vaultail", "flora_grazor", "jerrakan", "tumbarok", "mudpin", "gustle"]:
			var mine := Rules.new_beast("ignis", 14); mine.bond = 40.0; Game.P.party = [mine]; Game.P.active = 0; Game.P["gentle"] = false; Game.P.hp = 9999.0; M.player.downed = false; M.summon(); await frames(1)
			var f: Beast = Game.world.eco.spawn(foe_id, 14 + gap, M.player.global_position + Vector3(5, 0, -5)); M.player.set_lock(f); M.order_toggle(); if M.player.companion.order_target == null: M.player.companion.order_target = f
			var k := 0
			while k < 20 * 90 and is_instance_valid(f) and not f.dead and mine.hp > 0:
				k += 1; await frames(1)
				if k % 30 == 0: M.order_move(randi() % mine.moves.size())
			n += 1; t += k / 20.0; var beat: bool = mine.hp > 0 and (not is_instance_valid(f) or f.dead)
			if beat: won += 1; left += mine.hp / Rules.stat(mine, "hp")
			if gap == -3 and foe_id in EQUALS: fair[1] += 1; fair[0] += int(beat)
			print("      %s: %.0f s, me %d%%, foe %d%%" % [foe_id, k / 20.0, 100 * mine.hp / Rules.stat(mine, "hp"), 100 * f.hp_ratio() if is_instance_valid(f) else 0])
			if is_instance_valid(f): f.queue_free()
			await frames(1)
		if gap == -3 and fair[0] < 3 and not again: again = true; rounds.push_front(-3); rounds.push_front(-3)
		W[gap] = W.get(gap, 0) + won; N[gap] = N.get(gap, 0) + n; R[gap] = W[gap] / float(N[gap]); print("   foe %+d levels: won %d of %d, average %.0f s, %.0f%% health left when winning" % [gap, won, n, t / n, 100.0 * left / maxi(1, won)]); ok(t / n < 80.0, "fights end")
	ok(R[-3] >= R[4], "weaker foes are easier"); ok(fair[0] >= 0.66 * fair[1], "it wins against its equals when they are weaker (%d of %d)" % fair)

## A slow companion that only bites, sent after what runs: nothing it wounds may stay out of its reach for good. The Warden
## follows as a player would, running, and sprinting while the breath lasts.
const RUNNERS := ["knockell", "auroweft", "harrowell", "jerrik", "gustle", "zimmer", "nubbin", "piffinch", "flurra", "gauntle", "kettlit", "sootick", "flickit", "silgrit", "ravock", "umbrant"]
func hunt_a() -> void: await hunt(0)
func hunt_b() -> void: await hunt(1)
func hunt_c() -> void: await hunt(2)
func hunt_d() -> void: await hunt(3)
func hunt(part := -1) -> void:
	await boot(); calm(); var pl: Player = M.player; Game.P.level = 14; Game.P["gentle"] = false; var slow := []; var all := 0; var sum := 0.0
	for id in RUNNERS:
		if part >= 0 and RUNNERS.find(id) % 4 != part: continue
		for mate in ["slagor", "skulkrab"]:
			await goto(95, 260); Game.P.hp = 9999.0; Game.P.stamina = 100.0; pl.downed = false; var mine := Rules.new_beast(mate, 14); mine.moves = ["rock_ram", "ember_bite"]; mine.bond = 40.0; Game.P.party = [mine]; Game.P.active = 0; M.summon(); await frames(2)
			var f: Beast = Game.world.eco.spawn(id, 14, pl.global_position + Vector3(5, 0, -5)); pl.set_lock(f); await frames(1); var c: Beast = pl.companion; c.order_target = f; var k := 0; var near := 0; var far := 0.0; var fled := 0; var flights := 0; var was := ""; var from := f.global_position
			while k < 20 * 90 and is_instance_valid(f) and not f.dead:
				k += 1; mine.hp = c.max_hp(); Game.P.hp = 9999.0; Game.P.food = 100.0
				if pl.lock == null: pl.set_lock(f)
				if c.order_target == null and f.global_position.distance_to(pl.global_position) < 40.0: c.order_target = f
				var to := f.global_position - pl.global_position; to.y = 0.0; pl.cam_yaw = atan2(-to.x, -to.z); pl.drive = Vector2(0, -1) if to.length() > 7.0 else Vector2.ZERO; pl.sprint = to.length() > 9.0 and Game.P.stamina > (2.0 if pl.sprint else 30.0)
				await frames(1)
				if not is_instance_valid(f): break
				var gap := c.global_position.distance_to(f.global_position) - c.model.radius() - f.model.radius(); near += int(gap < 2.7); far = maxf(far, gap); fled += int(f.state == "flee"); flights += int(f.state == "flee" and was != "flee"); was = f.state
			pl.drive = Vector2.ZERO; pl.sprint = false; var over: bool = not is_instance_valid(f) or f.dead; var s := k / 20.0; all += 1; sum += s
			print("      %s after %s: %s in %.0f s, in reach %d%%, fled %.0f s in %d flights, farthest %.0f m, %.0f m on, foe %d%%" % [mate, id, "down" if over else "NOT DOWN", s, 100 * near / k, fled / 20.0, flights, far, from.distance_to(f.global_position) if is_instance_valid(f) else 0.0, 100 * f.hp_ratio() if is_instance_valid(f) else 0])
			if not over and near * 2 < k: slow.append("%s after %s" % [mate, id])
			if is_instance_valid(f): f.queue_free()
	print("   %d hunts, %.0f s each" % [all, sum / all]); ok(slow.is_empty(), "nothing outruns a slow beast for good: " + ", ".join(slow)); ok(sum / all < 45.0, "a hunt has an end (%.0f s)" % [sum / all])

## The Warden stands at the foot of cliffs and boulders, looking every way, with and without a foe behind the stone: the
## lens must not end up inside the rock, nor so close that nothing is seen but a back.
func lens() -> void:
	await boot(); calm(); var W: World = Game.world; var pl := M.player; var r := RandomNumberGenerator.new(); r.seed = 5; var spots := []; var tries := 0
	while spots.size() < 40 and tries < 40000:
		tries += 1; var q := Vector3(r.randf_range(-260, 330), 0, r.randf_range(60, 620)); q.y = W.height_at(q.x, q.z)
		if q.y < 0.5 or W.normal_at(q.x, q.z).y < 0.86 or W.in_stone(q + Vector3(0, 1, 0), 0.5): continue
		var a := r.randf() * TAU; var d := Vector3(cos(a), 0, sin(a))
		if W.in_stone(q + d * 1.3 + Vector3(0, 1.4, 0), 0.1) and W.in_stone(q + d * 1.8 + Vector3(0, 2.6, 0), 0.1): spots.append([q, a])
	var worst := []
	for held in [false, true]:
		var n := 0; var inside := 0; var close := 0
		for s in spots:
			for turn in 4:
				var yaw: float = s[1] + turn * PI * 0.5; pl.global_position = s[0]; pl.vel = Vector3.ZERO; pl.cam_yaw = yaw; pl.cam_pitch = -0.14; pl.set_lock(null); await goto(s[0].x, s[0].z)
				var f: Beast = null
				if held: f = W.eco.spawn("bramlet", 5, s[0] + Vector3(-sin(yaw), 0, -cos(yaw)) * 9.0); f.set_process(false); pl.set_lock(f)
				await frames(30); pl.global_position = s[0]
				var chest: Vector3 = pl.global_position + Vector3(0, 1.2, 0); var from: Vector3 = pl.cam.global_position; var shut := false
				for k in range(1, 20): var p := from.lerp(chest, k / 20.0); if p.y < W.height_at(p.x, p.z) - 0.05 or W.in_stone(p, 0.02): shut = true; break
				shut = shut or W.in_stone(from, 0.08) or from.y < W.height_at(from.x, from.z) + 0.1
				n += 1; inside += int(shut); var far := from.distance_to(chest); close += int(far < 1.25)
				if shut: worst.append("%s %.0f,%.0f,%.2f %s %.1f m, swing %.2f beside %.2f room %.2f, over ground %.1f" % ["held" if held else "free", s[0].x, s[0].z, yaw, "shut", far, pl.swing, pl._beside, pl._room, from.y - W.height_at(from.x, from.z)])
				if f: f.queue_free(); pl.set_lock(null); await frames(1)
		print("   %s: of %d looks %d through stone, %d too close" % ["foe held" if held else "no foe", n, inside, close])
		ok(inside <= n * (0.05 if held else 0.03), "the lens stays out of the rock (%d of %d)" % [inside, n]); ok(close <= n * 0.12, "and does not press against the Warden (%d of %d)" % [close, n])
	print("   ", spots.size(), " places; ", "; ".join(worst))

## The first fights near the village, with the beast one starts with: single foes should mostly be beaten, and the herd of
## a mild one must not fall on a beginner.
func first() -> void:
	await boot(); calm(); goto(40, 250); var all := 0; var won := 0; Game.P.level = 2
	for who in DB.starters:
		var line := ""
		for f in [["bramlet", 4], ["nubbin", 4], ["daisel", 5], ["piffinch", 4], ["sowkin", 4], ["gribble", 5]]:
			var mine := Rules.new_beast(who, 5); Game.P.party = [mine]; Game.P.active = 0; Game.P["gentle"] = false; Game.P.hp = 9999.0; M.player.downed = false; M.summon(); await frames(1)
			var at := M.player.global_position + Vector3(5, 0, -5); var foes := []; for i in 4: foes.append(Game.world.eco.spawn(f[0], f[1], at + Vector3(i * 1.6, 0, -i), 9000 + all))
			var b: Beast = foes[0]; M.player.companion.order_target = b; M.player.set_lock(b); var k := 0; var crowd := 0
			while k < 20 * 60 and is_instance_valid(b) and not b.dead and mine.hp > 0:
				k += 1; await frames(1); if k % 40 == 0: M.order_move(randi() % mine.moves.size())
				crowd = maxi(crowd, foes.filter(func(q): return is_instance_valid(q) and not q.dead and q.state == "fight" and q != b).size())
			var good: bool = mine.hp > 0 and (not is_instance_valid(b) or b.dead); var fled: bool = not good and mine.hp > 0
			if not fled: all += 1; won += int(good)
			line += "%s %s %.0f s %d%% +%d  " % [f[0], "won" if good else ("got away" if fled else "LOST"), k / 20.0, 100 * mine.hp / Rules.stat(mine, "hp"), crowd]
			ok(crowd <= 2, "%s: no crowd falls on a beginner (%d)" % [f[0], crowd])
			for q in foes: if is_instance_valid(q): q.queue_free()
			await frames(1)
		print("   ", who, ": ", line)
	ok(won >= all * 0.55, "most first fights are won (%d of %d)" % [won, all])

func eco() -> void:
	await boot(); var E: Ecosystem = Game.world.eco; Game.P.hp = 1e9; Game.P.party.clear(); M.summon(); var seen := {}; var hunts := 0; var fly := 0
	for b in DB.biomes:
		var c: Array = Game.world.meta.centers[b]; await goto(c[0], c[1]); M.player.downed = false; Game.P.clock = 0.42; var peak := 0; var st := {}
		await frames(16); peak = 0
		for i in 20 * 25:
			await frames(1); Game.P.hp = 1e9
			if i % 10 == 0:
				peak = maxi(peak, E.beasts.size())
				for q in E.beasts:
					if not is_instance_valid(q): continue
					st[q.state] = int(st.get(q.state, 0)) + 1; seen[q.data.id] = true; if q.state == "hunt": hunts += 1
					if q.alt > 5.0: fly += 1
					var g: float = Game.world.height_at(q.global_position.x, q.global_position.z); ok(is_finite(q.global_position.y) and q.global_position.y > g - 3.0, "%s above ground in %s" % [q.data.id, b])
					if q.loco == "water" and g > 1.0: ok(false, "%s stranded on land in %s" % [q.data.id, b])
		ok(peak > 3, b + " is inhabited"); ok(peak <= 100, b + " is not flooded (%d)" % peak); print("   %-14s peak %2d  %s" % [b, peak, st])
	# the Hollow Deep has water of its own, and what lives in water lives in it
	var cv: Dictionary = Game.world.meta.cave; calm(); await goto(505, -245); Game.biome = "hollow_deep"; await frames(4); calm(); await frames(2)
	var fish := 0; var tries := 0
	while tries < 600 and fish < 8:
		tries += 1; E.try_spawn(M.player.global_position, true)
		for q in E.beasts:
			if is_instance_valid(q) and q.data.id == "palefin" and not q.is_queued_for_deletion():
				fish += 1; var at: Vector3 = q.global_position; ok(Game.world.height_at(at.x, at.z) < -0.8 and Vector2(at.x - cv.x, at.z - cv.z).length() < cv.r, "a palefin in the cave water"); q.queue_free()
		await frames(1); calm()
	print("   palefin: %d out of %d tries at the pool" % [fish, tries]); ok(fish >= 8, "palefin live in the Hollow Deep")
	ok(Nature.near_water(Vector3(518, 1, -233), 5.0) and not Nature.near_water(Vector3(470, 7, -260), 5.0), "the pool is water to the beasts, the altar is dry")
	print("   species met %d, hunting samples %d, flying samples %d" % [seen.size(), hunts, fly]); ok(seen.size() > 30, "variety"); ok(fly > 50, "beasts fly")

func trade() -> void:
	var offers: Array = Trade.data().offers
	var ids := {}
	ok(offers.size() >= 16, "about sixteen offers (%d)" % offers.size())
	for o in offers:
		ids[o.id] = true
		ok(o.line != "", o.id + " has something to say")
		if o.has("biome"): ok(DB.biomes.has(o.biome), o.id + " country " + o.biome)
		for side in [o.give, o.get]:
			for k in side:
				ok(DB.items.has(k), o.id + " item " + k)
				if DB.items.has(k): ok(Trade.worth(k) > 0.0, o.id + " has a worth for " + k)
		# every swap loses at least a tenth, and no recipe gains, so no round of trades and crafting can pay
		ok(Trade.value(o.get) <= Trade.value(o.give) * 0.9, "%s cannot be cycled: gives %.0f for %.0f" % [o.id, Trade.value(o.get), Trade.value(o.give)])
	ok(ids.size() == offers.size(), "offer ids are unique")
	for i in DB.items:
		var r: Dictionary = DB.items[i].recipe
		if r.is_empty(): continue
		ok(Trade.worth(i) * (2.0 if i == "stone_rough" else 1.0) <= Trade.value(r) + 0.001, i + " is worth no more than its parts")
	var seen := {}
	var same := true
	for day in range(2, 302, Trade.EVERY):
		var a: Array = Trade.offers(day).map(func(o): return o.id)
		same = same and a == Trade.offers(day).map(func(o): return o.id)
		ok(a.size() >= 3 and a.size() <= 5, "three to five offers on day %d" % day)
		var uniq := {}
		for x in a: uniq[x] = true; seen[x] = true
		ok(uniq.size() == a.size(), "no offer twice on day %d" % day)
	ok(same, "a day's cart is always the same")
	ok(seen.size() == offers.size(), "every offer turns up in time (%d)" % seen.size())
	ok(Trade.is_here(2, 0.4) and not Trade.is_here(3, 0.4) and not Trade.is_here(2, 0.9) and Trade.is_here(5, 0.5), "every third day, morning to dusk")
	var was: Dictionary = Game.P.duplicate(true)
	var o: Dictionary = offers[0]
	Game.P.inv = o.give.duplicate()
	for k in o.give: Game.P.inv[k] = int(o.give[k]) * 3
	ok(Trade.take(o) and Trade.take(o) and not Trade.take(o), "two swaps a visit, then sold out")
	ok(Game.count(o.get.keys()[0]) == 2 * int(o.get.values()[0]), "the goods arrive")
	Game.P = was

func village_day() -> void:
	for id in VillageLife.NAMES:
		ok(VillageLife.phase(id, 0.05) == "night" and VillageLife.phase(id, 0.93) == "night", id + " sleeps at night")
		ok(VillageLife.phase(id, 0.39) == "forenoon" and VillageLife.phase(id, 0.51) == "midday" and VillageLife.phase(id, 0.76) == "evening", id + " keeps the day")
		ok(VillageLife.door(id).length() < 23.0, id + " has a door inside the houses")
	var seen := {}
	for id in VillageLife.NAMES: seen[VillageLife.HOMES[id]] = true
	ok(seen.size() == VillageLife.NAMES.size(), "each has their own house")

func names() -> void:
	ok(Game.clean_name("  Ember   Jack  ") == "Ember Jack", "names are trimmed")
	ok(Game.clean_name("[b]x[/b]<i>") == "bx/bi", "markup is stripped")
	ok(Game.clean_name("a\nb\tc") == "abc", "control characters are stripped")
	ok(Game.clean_name("abcdefghijklmnopqrstuvwxyz").length() == Game.NAME_MAX, "fourteen at most")
	ok(Game.clean_name("   ") == "" and Game.clean_name("+5 Wood") == "5 Wood", "blank is none, and no leading plus")
	var was: Dictionary = Game.P.duplicate(true)
	var b := Rules.new_beast("ignis", 5)
	Game.P.party = [b]
	Game.rename(b, "Cinder")
	ok(Game.bname(b) == "Cinder", "a companion answers to its new name")
	Game.rename(b, "")
	ok(Game.bname(b) == DB.beasts.ignis.name, "and to its kind's name again")
	Game.P = was

# Walks up to a dozen cliffs, holds on and expects to stand on top.
func climb() -> void:
	await boot(); calm(); var W: World = Game.world; var f := FileAccess.get_file_as_bytes("res://assets/world/cliffs.bin").to_float32_array(); var tried := 0; var up := 0; var stuck := []
	for i in range(0, f.size(), 7 * 283):
		var foot := Vector3(f[i], f[i + 1], f[i + 2]); var out := Vector2(sin(f[i + 3]), cos(f[i + 3])); var h: float = [4.0, 8.0, 13.0][int(f[i + 6]) / 2] * f[i + 5] * 0.84
		var at := foot + Vector3(out.x, 0, out.y) * (f[i + 4] * 1.2 + 3.0)
		if h > 18.0 or absf(W.height_at(at.x, at.z) - foot.y) > 2.0 or foot.y < 0.5: continue
		tried += 1; await goto(at.x, at.z); M.player.cam_yaw = atan2(out.x, out.y); M.player.vel = Vector3.ZERO; M.player.stick_test = Vector2(0, -1); Game.P.stamina = 100.0; var top := 0.0; var held := 0
		for k in 400:
			await frames(1); top = maxf(top, M.player.global_position.y - foot.y); held += int(M.player.climbing); Game.P.hp = 100.0
			if top > h - 0.6 and M.player.grounded and not M.player.climbing: break
		if top > h - 1.2 and M.player.global_position.y - foot.y > h * 0.5: up += 1
		else: stuck.append([Vector3i(foot), "wants %.1f got %.1f held %d now %.1f" % [h, top, held, M.player.global_position.y - foot.y]])
	M.player.stick_test = Vector2.ZERO; print("  climbed %d of %d cliffs" % [up, tried]); for q in stuck: print("   stuck ", q)
	ok(tried > 5 and up >= tried * 0.8, "cliffs can be climbed (%d of %d)" % [up, tried])
	# on the wall: hang without the stick, go down, go along, push off
	var bi := 0; var bd := 1e9
	for i in range(0, f.size(), 7): var dd := Vector2(f[i] - 93.0, f[i + 2] - 138.0).length(); if dd < bd: bd = dd; bi = i
	var o2 := Vector2(sin(f[bi + 3]), cos(f[bi + 3])); var pl := M.player; await goto(f[bi] + o2.x * (f[bi + 4] * 1.2 + 2.5), f[bi + 2] + o2.y * (f[bi + 4] * 1.2 + 2.5)); pl.cam_yaw = f[bi + 3]; pl.vel = Vector3.ZERO; Game.P.stamina = 100.0
	pl.stick_test = Vector2(0, -1); for k in 200: await frames(1); if pl.climbing and pl.global_position.y - f[bi + 1] > 4.6: break
	pl.stick_test = Vector2.ZERO; var y0 := pl.global_position.y; ok(pl.climbing and y0 - f[bi + 1] > 2.0, "the Warden is on the wall"); await frames(30); ok(pl.climbing and absf(pl.global_position.y - y0) < 0.25, "lets go of the stick and hangs (%.2f)" % (pl.global_position.y - y0))
	pl.stick_test = Vector2(0, 1); await frames(8); ok(pl.climbing and pl.global_position.y < y0 - 0.4, "climbs down (%.2f)" % (pl.global_position.y - y0))
	pl.stick_test = Vector2(0, -1); await frames(8); var p0 := pl.global_position; pl.stick_test = Vector2(1, 0); await frames(12); pl.stick_test = Vector2.ZERO; var went := pl.global_position - p0; ok(pl.climbing and Vector2(went.x, went.z).length() > 0.4 and Vector2(went.x, went.z).length() < 2.2 and absf(went.y) < 0.4, "goes along the face (%.2f)" % Vector2(went.x, went.z).length())
	pl.jump(); await frames(12); ok(not pl.climbing, "pushes off"); await frames(90); ok(pl.grounded and not pl.climbing and pl.global_position.y - f[bi + 1] < 2.0, "and lands on the ground")

## First-run guidance: every hint shows once, goes when the thing is done and never comes back.
func guide() -> void:
	await boot(); calm(); await frames(3)
	var h: HintView = M.hud.hints
	for row in Guide.LIST:
		var id: String = row[0]
		Game.P.hints = {}
		ok(Guide.pick({id: true}) == id, "hint offered " + id)
		Guide.did(id)
		ok(Guide.pick({id: true}) == "", "hint gone for good " + id)
		ok(row[2].split(" ").size() <= 6 and (id == "weary" or row[3] != "" and row[4] != ""), "short words with a key and a button " + id)
	Game.P.hints = {}; h.looked = 0.0
	await frames(3)
	ok(h.current == "look", "a new Warden is told to look, got '%s'" % h.current)
	h.looked = 1.0; await frames(3)
	ok(Guide.done("look") and h.current == "move", "looking done, walking next: '%s'" % h.current)
	Game.save(); Game.P.hints = {}; Game.load_save(); h.looked = 0.0; await frames(3)
	ok(Guide.done("look") and h.current != "look", "what was learned is in the save")
	Game.P.settings.hints = false; await frames(3)
	ok(h.current == "" and Guide.pick({"move": true}) == "", "switched off, no hint")
	Game.P.settings.hints = true; await frames(3)
	ok(h.current == "move", "switched on again: '%s'" % h.current)
	Game.journal.emit("gather", "sweet_berry", 1, {}); ok(Guide.done("berry"), "picking teaches berry")
	Game.journal.emit("build", "campfire", 1, {}); ok(Guide.done("camp"), "building teaches camp")
	Game.journal.emit("craft", "stone_rough", 1, {}); ok(Guide.done("craft"), "crafting teaches craft")
	Game.journal.emit("capture", "bramlet", 1, {}); ok(Guide.done("bond"), "bonding teaches bond")
	M.menu.open("Map"); await frames(2); ok(Guide.done("map"), "opening the map teaches map"); M.menu.toggle()
	M.player.roll = 0.3; await frames(1); ok(Guide.done("dodge"), "rolling teaches dodge")
	await openings()
	await worn()
	await handling()
	await big_moments()
	await chart()
	await leafing()
	await quiet()
	await picture()
	await pad_and_bubbles()
	await notch_and_prefs()
	await holding()
	await second_look()
	await camp_grid()
	await own_way()
	await benches()
	await journal()
	await held_news()
	typing()
	await pads()

## The big moments wait for quiet, take the lens, give it back on a tap; without a picture they are words.
func big_moments() -> void:
	var mo := M.moments; var P: Dictionary = Game.P; var pl := M.player; mo.queue.clear()
	Game.journal.emit("capture", "nubbin", 1, {}); await frames(3); ok(mo.queue.is_empty() and mo.scene == null, "without a picture a moment is only words")
	mo.live = true; pl.busy = true; Game.journal.emit("capture", "nubbin", 1, {}); await frames(60); ok(mo.scene == null and mo.queue.size() == 1, "it waits while the Warden is busy")
	pl.busy = false; pl.vel = Vector3.ZERO
	for i in 200:
		if mo.scene: break
		await frames(1)
	ok(mo.scene != null and pl.busy and not M.hud.visible and get_viewport().get_camera_3d() == mo.scene.cam, "then the lens goes to the new friend")
	await frames(12); var tap := InputEventScreenTouch.new(); tap.pressed = true; get_viewport().push_input(tap); await frames(3)
	ok(mo.scene == null and not pl.busy and M.hud.visible and get_viewport().get_camera_3d() == pl.cam, "a tap gives everything back")
	Game.gain_beast_xp(P.party[0], Rules.xp_for(P.party[0].level)); ok(mo.queue.size() == 1 and mo.queue[0].kind == "level", "a level is a moment")
	for i in 200:
		if mo.scene: break
		await frames(1)
	ok(mo.scene != null, "and it plays")
	for i in 200:
		if not mo.scene: break
		await frames(1)
	ok(mo.scene == null and not pl.busy, "and ends by itself")
	mo.live = false

## With nobody left standing the fire is offered before anyone who wants to talk, and the portrait's ring fills after.
func worn() -> void:
	var P: Dictionary = Game.P; var hps: Array = P.party.map(func(b): return b.hp); var f := M.nearest_fire()
	for b in P.party: b.hp = 0.0
	await goto(f.x + 0.5, f.z + 1.8); await frames(12); ok(M.worn_out() and M.hud.hint == "Rest or cook", "the fire is offered: " + M.hud.hint)
	var face := M.hud._b.beast as HudCompanion; face.refresh({"name": "x", "tint": Color.WHITE, "bond": 0.0, "level": 1, "on": false, "hp": 0.0}, 0.05); face.refresh({"name": "x", "tint": Color.WHITE, "bond": 0.0, "level": 1, "on": false, "hp": 1.0}, 0.05); face.refresh({"name": "x", "tint": Color.WHITE, "bond": 0.0, "level": 1, "on": false, "hp": 1.0}, 0.7); face.refresh({"name": "x", "tint": Color.WHITE, "bond": 0.0, "level": 1, "on": false, "hp": 1.0}, 0.7)
	ok(face.st.hp > 0.3 and face.st.hp < 0.8, "a rested beast's ring fills, not jumps: %.2f" % face.st.hp)
	for i in P.party.size(): P.party[i].hp = hps[i]

## The lens keeps the distance chosen, two fingers pinch it, and a left hand gets the controls mirrored.
func handling() -> void:
	var P: Dictionary = Game.P; var hud := M.hud; var pl := M.player; M.hud.visible = true
	await frames(3)
	var t := func(i: int, p: Vector2, down: bool): hud._touch(i, p, down)
	var w := hud.size.x; var h := hud.size.y; var yaw := pl.cam_yaw; var far := pl.cam_dist
	t.call(1, Vector2(w * 0.62, h * 0.4), true); t.call(2, Vector2(w * 0.72, h * 0.4), true); ok(hud.pinch_id == 2, "a second finger on the looking half pinches")
	hud._pinch(2, Vector2(w * 0.82, h * 0.4)); ok(pl.cam_dist < far and pl.cam_yaw == yaw and P.settings.zoom == snappedf(pl.cam_dist, 0.01), "apart draws the lens in without turning it: %.2f" % pl.cam_dist)
	t.call(1, Vector2(w * 0.62, h * 0.4), false); ok(hud.look_id == 2 and hud.pinch_id == -1, "the finger that stays goes on looking"); t.call(2, Vector2(w * 0.82, h * 0.4), false)
	for i in 30: hud._zoom(pl.cam_dist + 0.5)
	ok(is_equal_approx(pl.cam_dist, 5.0), "and no further than the settings allow")
	var right: Vector2 = hud.btns.throw.pos
	P.settings["lefty"] = true; await frames(3)
	ok(is_equal_approx(hud.btns.throw.pos.x, w - right.x) and hud.btns.menu.pos.x > w * 0.5, "left-handed: the buttons cross over, the satchel stays")
	t.call(1, Vector2(w * 0.8, h * 0.5), true); ok(hud.stick_id == 1, "and the right thumb walks"); t.call(1, Vector2(w * 0.8, h * 0.5), false)
	P.settings.erase("lefty"); P.settings.erase("zoom"); pl.cam_dist = far; await frames(2)

## The bench and the camp open on what is asked for, else on what can be made now.
func openings() -> void:
	var m := M.menu; var P: Dictionary = Game.P; var had: Dictionary = P.inv.duplicate(); var tasks: Dictionary = P.quests.duplicate(true)
	P.quests = {}; P.inv = {}; for k in DB.items["berry_mash"].recipe: P.inv[k] = 20
	m.open("Craft"); await frames(2); ok(Game.wanted("craft") == "" and DB.items[m._item].recipe.keys().all(func(k): return Game.count(k) >= int(DB.items[m._item].recipe[k])), "with no task the bench opens on what there is enough for: " + m._item); m.toggle()
	Game.quest_start("m02"); P.inv = {}
	m.open("Craft"); await frames(2); ok(m._item == "stone_rough", "the bench opens on the task's goods: " + m._item); m.toggle()
	m.open("Build"); await frames(2); ok(m._item == "workbench", "the camp opens on what the task asks to be raised: " + m._item)
	m._item = "tent"; m.again(); await frames(2); m.toggle(); m.toggle(); await frames(2); ok(m._item == "workbench", "and again when the journal is reopened"); m.toggle()
	P.quests = tasks; P.inv = had

## Every page by controller: the frame can be walked to each thing that can be pressed.
func pad(b: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = down; get_viewport().push_input(e)
	await frames(1)
func key(k: int) -> void:
	var e := InputEventKey.new(); e.physical_keycode = k; e.pressed = true; get_viewport().push_input(e); await frames(1)
func walk(what: String) -> void:
	var nav := M.nav
	await frames(4)
	var all := nav.candidates()
	ok(all.is_empty() or (nav.cur != null and nav.cur in all), what + ": the frame is on something")
	if all.is_empty(): return
	var seen := {nav.cur: true}; var todo := [nav.cur]
	while not todo.is_empty():
		var c: Control = todo.pop_back()
		for b in [JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN]:
			nav.put(c); var was: float = c.value if c is Slider else 0.0
			await pad(b)
			if c is Slider: c.value = was
			if nav.cur != null and not seen.has(nav.cur): seen[nav.cur] = true; todo.append(nav.cur)
	var lost := all.filter(func(c): return not seen.has(c))
	ok(lost.is_empty(), "%s: %d of %d not reached by pad, first %s" % [what, lost.size(), all.size(), "" if lost.is_empty() else str(lost[0].get_global_rect())])

func pads() -> void:
	var nav := M.nav; var P: Dictionary = Game.P; var m := M.menu
	P.party.append(Rules.new_beast("nubbin", 6)); P.box.append(Rules.new_beast("sowkin", 4)); P.seen["nubbin"] = true; P.caught["nubbin"] = true
	for i in ["sweet_berry", "stone_rough", "wood", "stone", "fiber"]:
		if DB.items.has(i): P.inv[i] = 9
	var touch := InputEventScreenTouch.new(); touch.pressed = true; get_viewport().push_input(touch); await frames(2)
	ok(not nav.on, "a finger never sees the frame")
	m.toggle(); await frames(3); ok(not nav.on, "nor on the journal")
	await pad(JOY_BUTTON_DPAD_DOWN); ok(nav.on and nav.cur != null, "the first press shows the frame")
	var tabs := [m.tab]
	for i in GameMenu.TABS.size():
		await walk("journal " + m.tab)
		await pad(JOY_BUTTON_RIGHT_SHOULDER); tabs.append(m.tab)
	ok(GameMenu.TABS.all(func(t): return t in tabs) and m.tab == tabs[0], "the shoulder buttons go round every tab")
	m.show_tab("Beasts")
	for i in MenuBeasts.PARTS.size(): m._part = i; m.again(); await walk("beast " + MenuBeasts.PARTS[i])
	m._sel = P.box[0].uid; m._part = 0; m.again(); await walk("camp beast")
	m._renaming = m._sel; m.again(); await walk("renaming"); await pad(JOY_BUTTON_B); ok(m.visible and m._renaming == "", "back leaves the name alone, not the journal")
	m.open("Bestiary"); m._sel = "nubbin"; m.again(); await walk("bestiary entry"); await pad(JOY_BUTTON_B); ok(m.visible and m._sel == "", "back returns to the list")
	m.open("Trade"); await walk("trade")
	await pad(JOY_BUTTON_B); ok(not m.visible and not M.player.busy, "back closes the journal")
	m.open("Options"); await frames(4); var sl: Array = nav.candidates().filter(func(c): return c is Slider); nav.put(sl[1]); var was: float = sl[1].value; await pad(JOY_BUTTON_DPAD_LEFT); ok(sl[1].value < was, "left turns a slider down"); sl[1].value = was
	await key(KEY_ESCAPE); ok(not m.visible, "escape closes it too")
	M.player.busy = true; M.hud.visible = false
	var chose := []; M.dialog.say("Camp", "Resting heals everyone and passes the night.", [["Rest", func(): chose.append("rest")], ["Cook", func(): chose.append("cook")], ["Leave"]])
	await walk("talk")
	await pad(JOY_BUTTON_B); ok(not M.dialog.visible and chose.is_empty(), "back takes the way out")
	M.dialog.say("Camp", "Resting.", [["Rest", func(): chose.append("rest")], ["Leave"]]); await frames(4); await key(KEY_ENTER); await key(KEY_ENTER)
	ok(chose == ["rest"] and not M.dialog.visible, "enter finishes the words, then takes the first choice")
	# the title, up to the choice of the first beast
	Game.save(); M.queue_free(); await frames(3); Game.world = null
	M = load("res://scenes/main.tscn").instantiate(); add_child(M); await frames(3); nav = M.nav
	var t: Title = M.title
	for i in 200:
		if t.ready_world: break
		await frames(1)
	await pad(JOY_BUTTON_DPAD_DOWN); await walk("title")
	for to in ["options", "join", "warden"]:
		t.go(to, false); await walk("title " + to); await pad(JOY_BUTTON_B); ok(t.page == "home", "back from " + to); await frames(15)
	t.go("starter", false); await walk("first beast")
	var other: String = DB.starters.filter(func(i): return i != t.pick)[0]; await frames(2); nav.put(t._tags[other]); await pad(JOY_BUTTON_A); ok(t.pick == other, "a beast is chosen by pad")
	await frames(3); ok(nav.cur == t._tags[other], "and the frame stays on it")
	await pad(JOY_BUTTON_B); ok(t.page == "warden", "back to the Warden"); await frames(15)

## The one wind: gusts stay within bounds, the field turns smoothly and a storm blows harder.
func wind() -> void:
	var at := Vector3(900, 0, -700); Wind.strength = 1.0; Wind.off = Vector2.ZERO; Wind.advance(0.0, 0.0, "clear", at)
	var lo := 1.0; var hi := 0.0; var jump := 0.0; var was := Wind.gust(at.x, at.z)
	for i in 3000:
		Wind.advance(0.05, i / 3000.0, "clear", at); var g := Wind.gust(at.x, at.z); lo = minf(lo, g); hi = maxf(hi, g); jump = maxf(jump, absf(g - was)); was = g
	ok(lo >= 0.0 and hi <= 1.0 and hi - lo > 0.5, "gusts come and go: %.2f to %.2f" % [lo, hi])
	ok(jump < 0.08, "no jolt as the wind turns: %.3f" % jump)
	for i in 200: Wind.advance(0.1, 0.4, "storm", at)
	ok(Wind.strength > 2.3 and Wind.at(at).length() > 1.0, "a storm blows harder")
	Wind.strength = 1.0

func story() -> void:
	await boot(); calm(); var P: Dictionary = Game.P; var guard := 0
	var walks := []
	while P.done.size() < DB.quests.size() and guard < 60:
		guard += 1
		for q in DB.quests:
			if not Game.quest_available(q): continue
			Game.quest_start(q.id)
			for s in q.steps:
				var id: String = s.target
				if s.type in ["capture", "defeat", "seen", "feed", "assign", "evolve", "bond"] and not DB.beasts.has(id):
					for k in DB.order: if Game.matches(s.target, k): id = k; break
					ok(DB.beasts.has(id), q.id + " target exists: " + s.target)
				if s.type == "offer": Game.P.inv[s.target] = int(s.count); var site: String = q.steps.filter(func(z): return z.type == "reach")[0].target; for z in 40: Game.offer_at_altar(site)
				elif s.type == "bond": Game.journal.emit("bond", id, 0, {"bond": float(s.count)})
				else: Game.journal.emit(s.type, id, float(s.count), {})
				if s.type in ["gather", "craft"] and s.target != "any": ok(DB.items.has(s.target), q.id + " item " + s.target)
				if s.type == "build": ok(DB.structures.has(s.target) or s.target == "any", q.id + " structure")
				if s.type in ["reach", "echo"]: ok(Game.world.meta.sites.has(s.target), q.id + " site")
			ok(Game.quest_complete(q.id), q.id + " can be completed"); if Game.quest_complete(q.id): Game.quest_turn_in(q.id)
		# between chapters a Warden earns the rest honestly: bonds and won fights against beasts of their own strength
		var met := 0
		while not DB.quests.any(Game.quest_available) and P.done.size() < DB.quests.size() and met < 400:
			met += 1; var lv: int = P.level; var about := DB.order.filter(func(k): var r: Array = DB.beasts[k].habitat.level_range; return lv + 2 >= int(r[0]) and lv <= int(r[1]) + 4 and DB.beasts[k].rarity != "mythic"); var id2: String = about.pick_random() if not about.is_empty() else "nubbin"
			Game.gain_xp(int(Rules.xp_yield(id2, lv) * 0.3) if met % 3 else int(20 + DB.beasts[id2].capture.difficulty * 1.6 + lv * 3))
		if met > 0: walks.append(met)
	print("   bonds and fights between chapters: ", walks); ok(walks.all(func(n): return n <= 75), "no chapter waits behind a wall of levels")
	ok(P.done.size() == DB.quests.size(), "all quests finish (%d of %d)" % [P.done.size(), DB.quests.size()]); print("   story ends at warden level ", P.level)
	# building, camp, saving
	for k in DB.items: P.inv[k] = 200
	await goto(60, 230); var before: int = P.built.size(); for s in DB.structures: M.build(s); await goto(M.player.global_position.x + 9, M.player.global_position.z)
	ok(P.built.size() >= before + 6, "structures go up (%d)" % P.built.size()); var b := Rules.new_beast("sowkin", 9); P.box.append(b); var job: String = DB.beasts.sowkin.work.keys()[0]; ok(Game.assign(b, job), "assign work"); M.camp_beasts(); Game._camp(1000.0); ok(Game.collect_store() > 0, "camp yields goods"); var nb: int = P.built.size(); M.build("campfire"); nb = P.built.size(); M.pack_up(); await frames(2); print("   built ", nb, " after packing ", P.built.size())
	for st in ["campfire", "workbench", "forge"]: ok(DB.items.values().any(func(i): return i.station == st), st + " has recipes")
	var made := 0; for i in DB.items: if not DB.items[i].recipe.is_empty(): ok(Game.craft(i), "craft " + i); made += 1
	print("   crafted ", made, " recipes"); var ev := 0
	for id in DB.order:
		var e: Variant = DB.beasts[id].evolution; if not e: continue
		var x := Rules.new_beast(id, int(e.level)); x.bond = 100.0; x.wins = 99; x.walked = 99999.0; x["fed_fav"] = 99; x["witnessed"] = 99; P.party = [x]; if e.item: P.inv[e.item] = 1
		var w := Game.world_state(); var cid: String = e.condition_id if e.condition_id else ""; if cid.begins_with("weather_"): w.weather = cid.trim_prefix("weather_")
		if cid.begins_with("in_biome_"): w.biome = cid.trim_prefix("in_biome_")
		w.night = cid == "at_night"; w.dusk = cid == "at_dawn_dusk"; w.altar = "x"; ok(Rules.evolution_checks(x, w, P.inv).all(func(c): return c[1]), id + " can evolve"); ev += 1
	print("   evolutions reachable ", ev); P.party = [Rules.new_beast("ignis", 12)]; P.active = 0; Game.save(); var copy := JSON.stringify(P); ok(Game.load_save(), "save loads"); ok(JSON.parse_string(copy).inv == Game.P.inv and Game.P.done.size() == DB.quests.size() and Game.P.built.size() == JSON.parse_string(copy).built.size(), "save round trip")
	for t in GameMenu.TABS: M.menu.open(t); await frames(2)
	M.menu._sel = P.party[0].uid; M.menu.open("Beasts"); await frames(2); M.menu._sel = "ignis"; M.menu.show_tab("Bestiary"); await frames(2); ok(true, "menus open")

## Every kind of signature trait does what its line says, and the places in the pages are places in the world.
func traits() -> void:
	await boot(); calm(); await goto(40, 250); var E: Ecosystem = Game.world.eco; Game.P["gentle"] = false; Game.sky_test = "clear"
	for id in DB.order: var a: Dictionary = DB.beasts[id].ability; ok(a.id in Traits.KINDS, id + " has a known trait")
	for k in Traits.KINDS: ok(DB.order.any(func(id): return DB.beasts[id].ability.id == k), "somebody has " + k)
	for id in DB.order: for t in DB.beasts[id].likes + DB.beasts[id].dislikes: ok(DB.items.has(t) or Nature.SAY.has(t) and Rules.LIKE_WORDS.has(t), id + " likes a thing the world knows: " + t)
	var at: Vector3 = M.player.global_position
	var one := func(id: String, off := Vector3(4, 0, 0)) -> Beast: var b: Beast = E.spawn(id, 20, at + off); b.set_process(false); return b
	var foe: Beast = one.call("prickwin", Vector3(6, 0, 0)); var dealt := func(b: Beast) -> float: return Traits.dealt(b, foe)
	var ign: Beast = one.call("ignavarr"); ok(is_equal_approx(dealt.call(ign), 1.0), "unhurt, fury adds nothing"); ign.data.hp = ign.max_hp() * 0.2; ok(dealt.call(ign) > 1.3, "badly hurt, it hits harder")
	var amb: Beast = one.call("raskjaw"); ok(dealt.call(amb) > 1.5, "the first blow of an ambusher"); Traits.struck(amb, foe, DB.moves.tackle, 5.0); ok(is_equal_approx(dealt.call(amb), 1.0), "is only the first")
	var cruel: Beast = one.call("carrog"); ok(is_equal_approx(dealt.call(cruel), 1.0), "cruel needs a wound"); foe.add_status("bleed", 5.0); ok(dealt.call(cruel) > 1.2, "and finds it"); foe.status.clear()
	var hk: Beast = one.call("gelipeep"); ok(Traits.taken(hk, "melee") < 0.5, "a husk shrugs off one blow"); Traits.struck(ign, hk, DB.moves.tackle, 5.0); ok(is_equal_approx(Traits.taken(hk, "melee"), 1.0), "and only one"); hk._run_down(13.0); ok(Traits.taken(hk, "melee") < 0.5, "until it has closed again")
	var th: Beast = one.call("warrenok"); var h0: float = ign.data.hp; Traits.struck(ign, th, DB.moves.tackle, 40.0); ok(ign.data.hp < h0, "thorns answer a bite"); h0 = ign.data.hp; Traits.struck(ign, th, DB.moves.gust_cut, 40.0); ok(ign.data.hp == h0, "but not a throw")
	var rf: Beast = one.call("oculmere"); h0 = ign.data.hp; Traits.struck(ign, rf, DB.moves.gust_cut, 40.0); ok(ign.data.hp < h0, "a mirror answers a throw"); ign.data.hp = 2.0; Traits.struck(ign, rf, DB.moves.gust_cut, 900.0); ok(ign.data.hp >= 1.0, "a blow given back never fells")
	var dr: Beast = one.call("sluve"); dr.data.hp = dr.max_hp() * 0.5; h0 = dr.data.hp; Traits.struck(dr, foe, DB.moves.acid_spit, 40.0); ok(dr.data.hp > h0, "a drinker heals by its bite")
	var qk: Beast = one.call("skirl"); Traits.struck(qk, foe, DB.moves.tackle, 5.0); ok(qk.buffs.has("haste"), "a landed blow quickens it")
	var tl: Beast = one.call("bellurk"); foe._cast = 1.0; foe.cast_move = "tackle"; for i in 3: Traits.struck(tl, foe, DB.moves.tackle, 5.0)
	ok(foe._cast <= 0.0 and foe.status.has("daze"), "the third blow breaks a wind-up"); foe.status.clear()
	var st: Beast = one.call("morrayne"); st.hit(st.max_hp() * 0.5, foe); ok(st.stagger <= 0.0, "the patient do not stagger"); foe.data.hp = foe.max_hp(); foe.hit(foe.max_hp() * 0.5, st); ok(foe.stagger > 0.0, "others do")
	var cl: Beast = one.call("salvine"); ok(Traits.ail_time(foe, cl) < 0.6 and Traits.ail_chance(one.call("thawbok"), foe) > 1.4, "some shed ailments and some spread them")
	var dv: Beast = one.call("nubbin"); dv.set_process(true); dv.data.hp = dv.max_hp() * 0.3; var p0 := dv.global_position; Traits.struck(ign, dv, DB.moves.tackle, 1.0); ok(dv.under > 0.0 and Traits.dodges(dv), "a digger goes under and cannot be struck"); await frames(60); ok(dv.under <= 0.0 and dv.global_position.distance_to(p0) > 1.5 and absf(dv.model.position.y) < 0.05, "and comes up elsewhere (%.1f m)" % dv.global_position.distance_to(p0))
	Game.P.clock = 0.5; var ha: Beast = one.call("harrowell"); Traits.tick(ha); ok(ha.at_home and dealt.call(ha) > 1.2, "sunlight is where it shines"); Game.P.clock = 0.95; Traits.tick(ha); ok(not ha.at_home, "and not at night")
	# at the Warden's side
	var side := func(id: String) -> void: Game.P.party = [Rules.new_beast(id, 20)]; Game.P.active = 0; M.summon(); await frames(1)
	await side.call("ignis"); ok(Traits.shelters("cold") and not Traits.shelters("heat"), "Ignis keeps the Warden warm"); await side.call("ewerlin"); ok(Traits.shelters("heat"), "Ewerlin keeps them cool")
	await side.call("sonnel"); ok(Traits.bonding_help() > 1.0, "a hummer puts others at ease"); await side.call("vashqar"); ok(Traits.hush() < 1.0, "a hush weaver is quiet")
	await side.call("orrowen"); Game.P.hp = 40.0; Traits.tick(M.player.companion); ok(Game.P.hp > 40.0, "a mender closes the Warden's wounds")
	# a tonic: cures, and keeps the next ailment off
	var c := M.player.companion; c.add_status("poison", 9.0); Game.P.inv["clear_tonic"] = 1; ok(Game.use_on(c.data, "clear_tonic") and c.status.is_empty(), "a tonic clears poison"); c.add_status("burn", 9.0); ok(c.status.is_empty(), "and wards for a while"); Game.P.inv["clear_tonic"] = 1; ok(not Game.use_on(c.data, "clear_tonic"), "none is wasted on the hale")
	# likes and dislikes
	Game.P.clock = 0.5; ok(Nature.holds("sunlight", at) and not Nature.holds("moonlight", at), "noon is noon"); Game.sky_test = "storm"; ok(Nature.holds("thunder", at) and Nature.holds("loud_noise", at) and not Nature.holds("sunlight", at), "a storm is a storm"); Game.sky_test = "clear"
	var base := {"hp": 0.4, "stone": "stone_rough", "warden": 20}; var plain := Rules.bond_chance("nubbin", 5, base); base["good"] = ["sunlight"]; var fond := Rules.bond_chance("nubbin", 5, base); base["good"] = []; base["bad"] = ["rain", "crowds"]; ok(fond > plain and Rules.bond_chance("nubbin", 5, base) < plain, "a liked place helps and a hated one hinders")
	# where the pages say
	var sum := {true: [0, 0.0], false: [0, 0.0]}; var r := RandomNumberGenerator.new(); r.seed = 3
	for i in 1500:
		var q := Vector3(r.randf_range(-700, 700), 0, r.randf_range(-700, 700)); if Game.world.height_at(q.x, q.z) < 0.3: continue
		var by: Array = sum[Nature.near_water(q, 7.0)]; by[0] += 1; by[1] += Nature.suits("dabble", q)
	var shore: float = sum[true][1] / maxf(1.0, sum[true][0]); var inland: float = sum[false][1] / maxf(1.0, sum[false][0]); ok(sum[true][0] > 5 and shore > inland + 0.5, "a mason of dams is at home by water (%.2f on %d shores, %.2f inland)" % [shore, sum[true][0], inland]); Game.sky_test = ""
	# growing up: nothing the new shape cannot do stays in its four
	for id in DB.order:
		var ev: Variant = DB.beasts[id].evolution; if not ev: continue
		var y := Rules.new_beast(id, int(ev.level)); y.id = ev.to; Rules.settle_moves(y); var can := Rules.learnset(ev.to, int(ev.level))
		ok(y.moves.size() == mini(4, can.size()) and y.moves.all(func(m): return m in can) and y.moves.any(func(m): return int(DB.moves[m].power) > 0), id + " grows into its new moves")
	# a capture is written down, pays double the first time and is on the disk
	Game.P.quests = {"m02": {"prog": [1, 5, 0]}}; Game.P.caught = {}; Game.P.xp = 0; Game.P.level = 60; Game.capture(Rules.new_beast("nubbin", 5)); var first: int = Game.P.xp; Game.capture(Rules.new_beast("nubbin", 5)); ok(first == 2 * (int(Game.P.xp) - first), "the first of a kind teaches double"); ok(Game.P.quests.m02.prog[2] >= 1, "a capture counts for the task")
	ok(JSON.parse_string(FileAccess.get_file_as_string(Game.SAVE)).caught.get("nubbin", 0) == 2, "and is saved at once")
	# echoes come back, stronger, for another shard
	Game.P.party = [Rules.new_beast("ignis", 40)]; Game.P["calmed"] = []; ok(Game.echo_level("sunken_coast") == 24, "the first echo is met at its chapter's strength (%d)" % Game.echo_level("sunken_coast")); Game.P.day = 10; Game.echo_rests("sunken_coast"); ok(not Game.echo_stirs("sunken_coast"), "a calmed echo rests"); Game.P.day = 13; ok(Game.echo_stirs("sunken_coast") and Game.echo_level("sunken_coast") == 43, "and stirs again after three days, to match the party")
	# every echo has a last move of its own
	for id in DB.order: if DB.beasts[id].rarity == "mythic": ok(DB.beasts[id].moves.any(func(m): return int(DB.moves[m.id].power) > 100 and not DB.order.any(func(o): return o != id and DB.beasts[o].moves.any(func(n): return n.id == m.id))), id + " ends on a move nobody else knows")
	# diggers: one waits buried, one that is hunted goes under and comes up further on
	Game.sky_test = "clear"; Game.P.clock = 0.5; await goto(40, 250); at = M.player.global_position; var bur: Beast = E.spawn("ashmaw", 12, at + Vector3(0, 0, 30)); bur.state = "idle"; bur._st = 60.0
	for i in 60: bur.vel = Vector3.ZERO; bur.state = "idle"; await frames(1)
	ok(bur.sunk > 0.95 and bur.model.position.y < -0.3, "a digger waits half buried (%.2f)" % bur.sunk); bur.hit(1.0, M.player); bur.state = "fight"; bur.target = M.player; await frames(15); ok(bur.sunk <= 0.0 and absf(bur.model.position.y) < 0.01, "and is out at once when it matters"); bur.queue_free()
	var run: Beast = E.spawn("nubbin", 12, at + Vector3(5, 0, 0)); run.state = "flee"; run.target = M.player; run._st = 9.0; run._startled = 0.0; var went := 0.0; var from := run.global_position; var deep := false
	for i in 60: await frames(1); deep = deep or run.under > 0.0; went = maxf(went, from.distance_to(run.global_position))
	ok(deep and went > 5.0 and run.under <= 0.0, "a hunted one runs under the ground (%.1f m)" % went); run.queue_free()
	# over the village wall, and in the saddle with moving legs
	Game.P.party = [Rules.new_beast("flora_grazor", 30)]; Game.P.party[0].bond = 80.0; Game.P.active = 0; Game.P.inv["saddle"] = 1; var pl := M.player; await goto(33.5, 387.6); pl.cam_yaw = 1.134; pl.stick_test = Vector2(0, -1); Game.P.stamina = 100.0; var jumped := 0.0; from = pl.global_position
	for i in 40: await frames(1); jumped = maxf(jumped, pl.vault)
	pl.stick_test = Vector2.ZERO; ok(jumped > 0.5 and pl.vault <= 0.0 and pl.global_position.distance_to(from) > 4.0, "a low wall is no obstacle (%.1f m)" % pl.global_position.distance_to(from))
	await goto(40, 250); M.summon(); await frames(4); pl.toggle_ride(); ok(pl.riding, "in the saddle"); var steps: float = pl.companion.data.walked; pl.stick_test = Vector2(0, -1); await frames(40); ok(pl.companion.model.speed > 2.0 and float(pl.companion.data.walked) > steps + 4.0, "the mount uses its own legs"); pl.stick_test = Vector2.ZERO; pl.dismount()
	# old or broken saves are mended, not refused
	var was: Dictionary = Game.P.duplicate(true); Game.P.stats.erase("throws"); Game.P.inv["no_such_thing"] = 3; Game.P.party = [{"id": "no_such_beast"}]; Game.P.box = []; Game.save(); ok(Game.load_save() and Game.P.stats.has("throws") and not Game.P.inv.has("no_such_thing") and Game.P.party.size() == 1, "a broken save is mended"); Game.P = was

func bond() -> void:
	await boot(); calm(); await goto(40, 250); var won := 0; var broke := 0; var pred := 0.0; Game.P.level = 12
	for i in 60:
		Game.P.inv["stone_rough"] = 5; Game.P.fam.clear(); var f: Beast = Game.world.eco.spawn("nubbin", 5, M.player.global_position + Vector3(0, 0, -7)); f.data.hp *= 0.15; f.add_status("sleep", 60.0); M.player.set_lock(f); var c := Rules.bond_chance("nubbin", 5, Bonding.context(f, "stone_rough")); pred += c; M.throw_stone("stone_rough"); var r: Bonding = M.hud.bonding; var k := 0
		while is_instance_valid(r) and k < 400:
			k += 1; await frames(1)
			if is_instance_valid(r) and r.phase == "pulse" and absf(r.ring - Bonding.MARK) < 0.12: r.tap()
		ok(k < 400, "ritual ends")
		if k >= 400: print("    stuck in ", r.phase, " at ", r.ring, " valid beast ", is_instance_valid(f))
		if is_instance_valid(f) and not f.dead: broke += 1; f.queue_free()
		else: won += 1
	print("   nubbin, prepared, good rhythm: predicted %.0f%%, bonded %d of 60" % [100 * pred / 60, won]); ok(absf(won / 60.0 - pred / 60.0) < 0.22, "outcomes follow the odds"); ok(Game.P.party.size() + Game.P.box.size() == won + 1, "every bond is kept")
	# bait, stealth and echo
	Game.world.eco.set_process(true); var g: Beast = Game.world.eco.spawn("flora_grazor", 8, M.player.global_position + Vector3(9, 0, -9)); Game.world.eco.drop_bait(DB.beasts.flora_grazor.capture.preferred_bait, g.global_position + Vector3(4, 0, 0)); for i in 200: await frames(1); if g.bait == "preferred": break
	ok(g.bait == "preferred", "favourite bait draws a beast"); M._wake("orrowen", true); await frames(40); var e: Array = Game.world.eco.beasts.filter(func(b): return is_instance_valid(b) and b.echo); ok(e.size() == 1 and e[0].max_hp() > 200, "altar echo appears"); ok(not M._use.has("x"), "ok")

func host() -> void:
	await boot(); M.player.global_position = Vector3(40, Game.world.height_at(40, 250), 250); ok(Net.host(), "hosting"); Game.P.hp = 1e9; var t0 := Time.get_ticks_msec(); var met := false; var dead := false; var id0 := 0
	var f: Beast = Game.world.eco.spawn("nubbin", 3, Vector3(46, 0, 244)); f.set_meta("t", 1); f.data.hp = 6.0; f.bait_t = 999.0; f.state = "eat"; id0 = f.nid
	while Time.get_ticks_msec() - t0 < 32000: await get_tree().create_timer(0.05).timeout; met = met or Game.world.eco.persons.size() == 2; dead = dead or not is_instance_valid(f) or f.dead; if is_instance_valid(f) and not f.dead: f.winded = 4.0
	ok(met, "guest arrived on the host"); ok(dead, "guest's hit reached the host's beast"); ok(Game.world.eco.persons.size() == 1, "guest left cleanly")
func join() -> void:
	await get_tree().create_timer(4.0).timeout; await boot("ewerlin"); M.player.global_position = Vector3(42, Game.world.height_at(42, 250), 250); ok(Net.join("127.0.0.1"), "join"); await get_tree().create_timer(5.0).timeout
	ok(Net.online and not Net.is_authority(), "connected as guest"); var E: Ecosystem = Game.world.eco; ok(E.persons.size() == 2, "sees the host"); var p := E.beasts.filter(func(b): return is_instance_valid(b) and b.kind == Beast.PUPPET and b.owner_id == 0); ok(p.size() > 0, "sees the host's wild beasts (%d)" % p.size()); ok(E.beasts.any(func(b): return is_instance_valid(b) and b.kind == Beast.PUPPET and b.owner_id != 0), "sees the host's companion"); ok(not E.beasts.any(func(b): return is_instance_valid(b) and b.kind == Beast.WILD), "does not simulate its own")
	var n := p.filter(func(b): return b.data.id == "nubbin" and b.data.level == 3); ok(n.size() > 0, "finds the marked nubbin")
	n.sort_custom(func(u, v): return u.net_pos.distance_squared_to(Vector3(46, 0, 244)) < v.net_pos.distance_squared_to(Vector3(46, 0, 244)))   # others of its kind may live nearby
	ok(n.size() > 0 and n[0].winded > 0.0 and n[0].breath == 0.0, "and sees that it is winded")
	if n.size(): for i in 6: Net.send_hit(n[0].nid, 50.0, "burn", 1.0, false)
	var x0: int = Game.P.stats.wins; await get_tree().create_timer(3.0).timeout; ok(Game.P.stats.wins > x0, "guest is rewarded for the win"); var q := E.beasts.filter(func(b): return is_instance_valid(b) and b.kind == Beast.PUPPET and b.owner_id == 0 and not b.dead)
	if q.size(): Net.ask_bond(q[0].nid, 0.92, null); await get_tree().create_timer(1.0).timeout
	Net.leave(); await get_tree().create_timer(0.5).timeout; ok(Net.is_authority(), "plays on alone after leaving")

# the chart: a mark set by a tap reaches the compass, snaps to known places, lifts again, and is reached
func chart() -> void:
	var m := M.menu; var P: Dictionary = Game.P; P.erase("way")
	m.open("Map"); await frames(4)
	var ch: MenuMap.Chart = m.find_children("*", "Control", true, false).filter(func(c): return c is MenuMap.Chart)[0]
	var home := ch.to(Vector2(0, 360))
	ch.tap(home + Vector2(6, 4)); ok(P.has("way") and P.get("way_name", "") != "", "a tap on a known place marks it")
	ch.tap(ch.to(Vector2(P.way[0], P.way[1]))); ok(not P.has("way"), "a tap on the mark lifts it")
	var at := ch.size * Vector2(0.8, 0.2); ch.tap(at)
	ok(P.has("way") and ch.to(Vector2(P.way[0], P.way[1])).distance_to(at) < 1.0, "a tap on open paper sets the mark there: %s %s of %s, %s" % [str(P.get("way")), str(at), str(ch.size), str(P.get("way_name"))])
	ok(M.markers().any(func(k): return (k[1] as Color).is_equal_approx(MenuMap.WAY)), "the compass is given the mark")
	await pad(JOY_BUTTON_DPAD_DOWN); await walk("chart with a mark")
	m.toggle(); await frames(2)
	goto(float(P.way[0]), float(P.way[1])); await frames(12)
	ok(not P.has("way"), "walking up to the mark takes it away")
	MenuMap.whole = false

# the Bestiary's plate: a swipe or an arrow leafs through what has been seen, in order and round again
func leafing() -> void:
	var m := M.menu; Game.P.seen = {"ignis": true, "sowkin": true, "nubbin": true}
	m._land = ""; m.open("Bestiary"); m._sel = "sowkin"; m.again(); await frames(4)
	var all := MenuBook.leaves("")
	var drag := func(dx: float):
		var down := InputEventMouseButton.new(); down.button_index = MOUSE_BUTTON_LEFT; down.pressed = true; down.position = Vector2(300, 200); m.stage._gui_input(down)
		var move := InputEventMouseMotion.new(); move.position = Vector2(300 + dx, 200); m.stage._gui_input(move)
		var up: InputEventMouseButton = down.duplicate(); up.pressed = false; up.position = move.position; m.stage._gui_input(up)
	drag.call(-140.0); await frames(3); ok(m._sel == all[posmod(all.find("sowkin") + 1, 3)], "a swipe to the left turns to the next: %s" % m._sel)
	drag.call(140.0); await frames(3); ok(m._sel == "sowkin", "and back to the right: %s" % m._sel)
	drag.call(-20.0); await frames(3); ok(m._sel == "sowkin", "a small wobble turns nothing")
	var spun: float = m.stage._spin
	var down := InputEventMouseButton.new(); down.button_index = MOUSE_BUTTON_LEFT; down.pressed = true; down.position = Vector2(300, 200); m.stage._gui_input(down)
	var move := InputEventMouseMotion.new(); move.position = Vector2(440, 200); m.stage._gui_input(move); m.stage._when -= 1000
	var up: InputEventMouseButton = down.duplicate(); up.pressed = false; up.position = move.position; m.stage._gui_input(up); await frames(2)
	ok(m._sel == "sowkin" and m.stage._spin != spun, "a slow drag turns the beast, not the leaf")
	for i in 3: MenuBook.leaf(m, 1)
	ok(m._sel == "sowkin", "round the whole shelf and home again")
	m.toggle(); await frames(2)

# in a quiet moment all but the compass and the task line sinks back, and a touch brings it back;
# what cannot be used just now is dimmed
func quiet() -> void:
	var hud := M.hud
	calm(); await frames(3)
	for i in 8: hud._process(1.0)
	ok(is_equal_approx(hud._rest.modulate.a, HUD.QUIET) and hud._compass.modulate.a == 1.0 and not hud._rest.is_ancestor_of(hud._quest), "a quiet moment: all but compass and task sinks back (%.2f)" % hud._rest.modulate.a)
	var tap := InputEventScreenTouch.new(); tap.pressed = false; hud._input(tap); hud._process(0.2)
	ok(is_equal_approx(hud._rest.modulate.a, 1.0), "the first touch brings it back (%.2f)" % hud._rest.modulate.a)
	Game.P.inv["stone_rough"] = 3; hud.stone = "stone_rough"; hud._process(0.05)
	var held_near: bool = Game.world.eco.near(M.player.global_position, 21.0).any(func(b): return b.kind != Beast.COMPANION and not b.dead)
	ok(hud._b.throw.st.dim == not held_near, "stones are dimmed with nothing to hold")
	var b: Dictionary = Game.P.party[0]; var bond: float = b.bond; var hp: float = b.hp
	b.bond = 100.0; b.hp = Rules.stat(b, "hp")
	ok(not Game.wants_food(b, "sweet_berry"), "a full companion takes no food")
	b.bond = 40.0; ok(Game.wants_food(b, "sweet_berry"), "one still bonding does"); b.bond = bond; b.hp = hp
	Game.P.hp = Game.max_hp(); Game.P.food = 100.0; Game.P.inv["sweet_berry"] = 2
	ok(not Game.use_self("sweet_berry") and Game.count("sweet_berry") == 2, "nobody eats when full, and nothing is spent")

# picture mode: opens at peace, poses both, and gives back the lens, the clock and the HUD as they were
func picture() -> void:
	var photo: PhotoMode = M.photo
	var pl: Player = M.player
	calm(); await frames(30)
	var cam := pl.get_viewport().get_camera_3d()
	var c := pl.companion
	var was := [pl.cam_yaw, pl.cam_pitch, pl.cam_dist, M.hud.visible, pl.busy, c.process_mode, c.model.pose]
	var clock: float = Game.P.clock
	for i in 4: M.hud._process(0.5)
	ok(M.hud._b.photo.visible or M.hud._war, "standing still at peace brings a small camera")
	pl.set_lock(c)
	ok(not photo.open(), "no pictures with a foe held")
	pl.set_lock(null)
	ok(photo.open() and not M.hud.visible and pl.get_viewport().get_camera_3d() == photo.lens, "a picture: the HUD gone, a lens of its own")
	var arm: int = pl._b.arm1
	await frames(20)
	var rest := pl.skel.get_bone_pose_rotation(arm)
	for p in PhotoMode.WARDEN:
		photo.set_warden(p[0]); await frames(12)
		ok(photo.warden_pose == p[0], "the Warden can %s" % p[1])
	photo.set_warden("wave"); await frames(30)
	ok(pl.skel.get_bone_pose_rotation(arm).angle_to(rest) > 1.0, "a raised arm in the wave")
	for p in PhotoMode.BEAST:
		if photo.beast_pose != p[0]: photo.set_beast(p[0])
		await frames(8)
		ok(c.model.pose == {"look": "idle", "sit": "sit", "proud": "alert", "sleep": "sleep"}[p[0]], "the companion: %s" % p[1])
	photo.set_hour(0.02)
	ok(Game.world.hour == 0.02 and absf(Game.P.clock - clock) < 0.01, "the hour turns in the picture, not in the world")
	for i in 3: photo.next_frame()
	ok(photo.frame == 0, "three frames and round again")
	photo.turn(1.0); photo.zoom(100.0); ok(photo.dist <= 16.0, "the zoom stays within bounds")
	photo.close(); await frames(3)
	ok(pl.get_viewport().get_camera_3d() == cam and [pl.cam_yaw, pl.cam_pitch, pl.cam_dist, M.hud.visible, pl.busy, c.process_mode] == was.slice(0, 6), "closing gives back lens, HUD and companion exactly")
	ok(Game.world.hour < 0.0 and absf(Game.P.clock - clock) < 0.01, "and the clock")
	var img := Image.create_empty(8, 8, false, Image.FORMAT_RGBA8)
	var said := PhotoMode.keep(img)
	ok(said.begins_with("Saved: ") and FileAccess.file_exists(said.substr(7)), "a picture is kept and its place told: %s" % said)

# the ritual by controller and by a real click; a resting trigger; M shuts the map again
func pad_and_bubbles() -> void:
	calm(); await frames(5)
	var hud := M.hud
	var r := Bonding.new(); Game.world.add_child(r); r.set_process(false); r.beast = Game.world.eco.spawn("flora_grazor", 3, M.player.global_position + Vector3(6, 0, 0)); r.beast.set_process(false); r._m = MeshInstance3D.new(); r.add_child(r._m); hud.bonding = r
	var press := func(e: InputEvent): r.phase = "pulse"; r.ring = 0.5; var was := r.hits.size(); hud._unhandled_input(e); return r.hits.size() > was
	for b in [JOY_BUTTON_A, JOY_BUTTON_X, JOY_BUTTON_RIGHT_SHOULDER]:
		var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = true; r.hits.clear(); r.pulses = 0
		ok(press.call(e), "the ritual answers controller button %d" % b)
	var click := InputEventMouseButton.new(); click.button_index = MOUSE_BUTTON_LEFT; click.pressed = true; r.hits.clear(); r.pulses = 0
	ok(press.call(click), "and a real click, touchscreen or not")
	var fake: InputEventMouseButton = click.duplicate(); fake.device = InputEvent.DEVICE_ID_EMULATION
	ok(not press.call(fake), "but not the click a finger pretends to make")
	hud.bonding = null; r.beast.queue_free(); r.queue_free()
	var rest := InputEventJoypadMotion.new(); rest.axis = JOY_AXIS_TRIGGER_LEFT; rest.axis_value = -1.0
	ok(not FocusNav.pushed(rest, 0.4), "a resting trigger pushes nothing")
	var key := InputEventKey.new(); key.physical_keycode = KEY_M; key.pressed = true
	M.menu.open("Map"); await frames(3); M.nav._input(key); await frames(2)
	ok(not M.menu.visible, "M shuts the map again")

# a notch is kept clear of, a narrow satchel still has a column, settings live in their own file
func notch_and_prefs() -> void:
	calm()
	Game.test_edges = Vector4(60, 20, 30, 10); await frames(4)
	ok(M.hud.position.is_equal_approx(Vector2(60, 20)), "the HUD stands clear of the notch: %s" % M.hud.position)
	M.menu.open("Bag"); await frames(3)
	ok(M.menu.position.is_equal_approx(Vector2(60, 20)), "and so does the journal")
	M.menu.toggle(); Game.test_edges = Vector4.ZERO; await frames(3)
	ok(MenuItems.shelf_layout(Vector2(10, 400), [3, 2]).cols == 1, "even a sliver of a shelf has a column")
	var was: bool = Game.lefty()
	Game.P.settings["lefty"] = true; Game.P["shake"] = false; Prefs.write(Game.P)
	var fresh := {"settings": {"vol": 0.8}}; Prefs.read(fresh)
	ok(fresh.settings.lefty == true and fresh.shake == false, "settings are kept without a journey")
	Game.P.settings["lefty"] = was; Game.P["shake"] = true; Prefs.write(Game.P)

# alone, the journal and a talk hold the world still; closing them lets it go
func holding() -> void:
	calm(); await frames(5)
	var tree := M.get_tree()
	ok(not tree.paused, "the world runs while you walk")
	M.menu.open("Bag"); await frames(3)
	var clock: float = Game.P.clock
	await frames(20)
	ok(tree.paused and Game.P.clock == clock and not Game.world.can_process() and M.menu.can_process() and Sfx.can_process(), "the journal holds the world, not itself or the music")
	M.menu.toggle(); await frames(3)
	ok(not tree.paused and Game.world.can_process(), "and lets go")
	M.dialog.say("Camp", "A word.", [["Close", func(): pass]]); await frames(3)
	ok(tree.paused and M.player.can_process() and M.dialog.can_process(), "a talk holds the world but not the Warden")
	M.dialog.visible = false; M.player.busy = false; M.hud.visible = true; await frames(3)
	ok(not tree.paused and M.player.process_mode == Node.PROCESS_MODE_INHERIT, "and all is as it was")

# left-handed things keep out of each other's way; a resting beast's level is not shown as the leader's;
# the hour stays readable in the calm; dim words stay legible
func second_look() -> void:
	calm(); await frames(5)
	var hud := M.hud
	ok(hud._sky.visible == (hud._status.calm and not hud._war) and not hud._rest.is_ancestor_of(hud._sky), "a small clock and sky stay through the calm")
	ok(UI.theme().get_color("font_disabled_color", "Button").a >= 0.58, "a button that cannot be pressed can still be read")
	while Game.P.party.size() < 2: Game.P.party.append(Rules.new_beast("sowkin", 5))
	Game.party_changed.emit(); M.moments.queue.clear()
	Game.gain_beast_xp(Game.P.party[1 - int(Game.P.active)], 100000)
	ok(M.moments.queue.filter(func(q): return q.kind == "level").is_empty(), "a resting beast's new level raises no scene")
	Game.gain_beast_xp(Game.active_beast(), 100000)
	ok(M.moments.queue.any(func(q): return q.kind == "level"), "the leader's does")
	M.moments.queue.clear()
	Game.P.settings["lefty"] = true; hud.hint = "Pick berries"; hud._layout()
	ok(hud.btns.use.rect.position.x > HudQuest.W + 18, "left-handed, the action pill keeps clear of the task")
	Game.P.settings["lefty"] = false; hud.hint = ""

# ninety in camp: a grid with filters, and the way back
func camp_grid() -> void:
	calm()
	var was: Array = Game.P.box.duplicate()
	Game.P.box.clear()
	for i in 90: Game.P.box.append(Rules.new_beast(DB.order[i % DB.order.size()], 1 + i % 30))
	var find := {"el": "", "land": "", "ride": false, "name": "", "sort": 1}
	var all := MenuBeasts.camp_list(find)
	ok(all.size() == 90 and all[0].level >= all[-1].level, "all ninety, highest first")
	find.ride = true; ok(MenuBeasts.camp_list(find).all(func(q): return DB.beasts[q.id].ride), "only those that carry you")
	find.ride = false; find.el = "ember"; ok(MenuBeasts.camp_list(find).all(func(q): return "ember" in DB.beasts[q.id].elements), "only embers")
	find.el = ""; find.name = "sowk"; ok(MenuBeasts.camp_list(find).all(func(q): return q.id == "sowkin") and not MenuBeasts.camp_list(find).is_empty(), "found by name")
	M.menu.open("Beasts"); M.menu._box = true; M.menu.again(); await frames(4)
	await walk("the camp")
	M.menu.back(); await frames(3)
	ok(M.menu.visible and not M.menu._box, "back leaves the camp, not the journal")
	M.menu.toggle()
	Game.P.box.assign(was)

# the beast's own way, what it likes here and now, its remedy, its quiet mark, and what a task gives
func own_way() -> void:
	calm(); await frames(10)
	var b: Dictionary = Game.active_beast()
	var c: Beast = M.player.companion
	ok(c != null and DB.beasts.values().all(func(d): return Kit.TRAIT_ICON.has(d.ability.id)), "every kind of trait has its mark")
	if c == null: return
	Game.P.caught[b.id] = 1; Game.P.seen[b.id] = true
	M.menu.open("Beasts"); M.menu._sel = b.uid; M.menu._part = 3; M.menu.again(); await frames(3)
	var chips := M.menu.body.find_children("*", "Control", true, false).filter(func(q): return q.has_meta("lit"))
	var d: Dictionary = DB.beasts[b.id]
	ok(chips.size() == d.likes.size() + d.dislikes.size(), "every like and dislike is a chip")
	ok(chips.filter(func(q): return q.get_meta("lit")).size() == Nature.liked(b.id, c.global_position, false, c).size() + Nature.liked(b.id, c.global_position, true, c).size(), "the ones that hold here are lit")
	Game.P.inv["clear_tonic"] = 1; c.status["poison"] = 8.0; M.menu.again(); await frames(3)
	var give := M.menu.body.find_children("*", "Button", true, false).filter(func(q): return (q as Button).text.begins_with("Ailing"))
	ok(give.size() == 1 and not give[0].disabled, "an ailing companion's remedy stands on its page")
	if not give.is_empty(): give[0].pressed.emit()
	await frames(3); ok(c.status.is_empty() and Game.count("clear_tonic") == 0, "and it clears the ailment")
	M.menu.toggle(); await frames(3)
	Game.P.inv["clear_tonic"] = 1; c.status["poison"] = 8.0; M.hud._war = true; M.hud._feed_buttons(0.016)
	ok(M.hud._b.tonic.visible, "in a fight the tonic is at hand")
	ok(M.hud._b.tonic.visible, "shown")
	# by keys and by controller: the press itself, through the HUD's own input
	for way in ["keys", "pad"]:
		Game.P.inv["clear_tonic"] = 1; c.status["poison"] = 8.0; M.hud._war = true; M.hud.hint = ""; M.hud.btns.erase("use"); M.player.busy = false
		var e: InputEvent
		if way == "keys": e = InputEventKey.new(); e.physical_keycode = KEY_T; e.pressed = true
		else: e = InputEventJoypadButton.new(); e.button_index = JOY_BUTTON_X; e.pressed = true
		M.hud._unhandled_input(e); M.hud._feed_buttons(0.016)
		ok(c.status.is_empty() and Game.count("clear_tonic") == 0, "a tonic by %s" % way)
		Game.P.inv["clear_tonic"] = 1; c.status["poison"] = 8.0; M.hud._war = true; M.hud.hints.device = way; M.hud._feed_buttons(0.016)
		ok(M.hud._b.tonic.st.get("cap", "") == ("T" if way == "keys" else "X"), "its key is on the button for %s" % way)
	c.status.clear(); M.hud._feed_buttons(0.016)
	ok(not M.hud._b.tonic.visible, "and gone when nothing ails")
	Game.P.inv.erase("clear_tonic")
	var was: Dictionary = c.def
	c.def = DB.beasts.gelipeep; c.husk_t = -1.0; M.hud._feed_buttons(0.016)
	ok(M.hud._b.beast.st.get("trait", "") != "", "a ready husk shows its quiet mark")
	c.husk_t = 9.0; M.hud._feed_buttons(0.016)
	ok(M.hud._b.beast.st.get("trait", "") == "", "and not while it grows back")
	c.def = was
	var q: Dictionary = DB.quest_by_id["m01"]
	M.dialog.say("Elder Maren", q.done, [["Thank you"]], q.reward); await frames(3)
	ok(M.dialog._gift.visible and M.dialog._gift.get_child_count() == 1 + q.reward.items.size(), "what the task gives is shown with the thanks")
	M.dialog.say("Altar of the " + DB.biomes.verdant_vale.name, "The stone is warm.", [["Wake the echo again (level 24)"], ["Call Orrowen (1 Firstborn Shard)"], ["Leave"]]); await frames(5)
	var r := M.dialog._panel.get_global_rect()
	ok(r.position.x >= 0.0 and r.end.x <= M.dialog.get_viewport_rect().size.x and r.end.y <= M.dialog.get_viewport_rect().size.y, "three long answers stay on the screen")
	M.dialog.close()

# craft and camp: large tiles, what is missing shown as have and need, one button in reach at the largest text
func benches() -> void:
	calm()
	var was: Dictionary = Game.P.inv.duplicate()
	Game.P.settings["ui"] = 1.45; Game.apply_ui(); await frames(3)
	for tab in ["Craft", "Build"]:
		M.menu.open(tab)
		for id in (DB.items.keys().filter(func(i): return not DB.items[i].recipe.is_empty()) if tab == "Craft" else DB.structures.keys()):
			M.menu._item = id; M.menu.again(); await frames(2)
			var big := M.menu.body.find_children("*", "Button", true, false).filter(func(q): return (q as Button).text != "" and not (q as Button).text.begins_with("Pack up"))
			var low := 0.0
			for q: Button in big: low = maxf(low, q.get_global_rect().end.y)
			if low > M.menu.get_viewport_rect().size.y - 12.0 or big.is_empty(): ok(false, "%s %s: the button is off the screen (%d)" % [tab, id, low])
	ok(true, "every recipe and structure keeps its button on screen")
	await walk("the benches")
	Game.P.inv.clear(); M.menu.open("Craft"); M.menu._item = "salve"; M.menu.again(); await frames(2)
	var tips := M.menu.body.find_children("*", "Control", true, false).filter(func(q): return (q as Control).tooltip_text.ends_with("of %d" % DB.items.salve.recipe.fibre))
	ok(not tips.is_empty(), "what is missing is a tile with have and need")
	M.menu.toggle()
	Game.P.inv.assign(was); Game.P.settings.erase("ui"); Game.apply_ui()

# tasks: who asks, where and what, the ready ones on top; finished ones as stamps
func journal() -> void:
	calm()
	var was: Dictionary = Game.P.quests.duplicate(true)
	var had: Array = Game.P.done.duplicate()
	Game.P.quests.clear(); Game.P.done.assign(["s01", "s03", "s05"])
	Game.quest_start("s02"); Game.quest_start("m06")
	ok(MenuBook.in_hand()[0] == "m06", "the story stands above a favour")
	for i in DB.quest_by_id.s02.steps.size(): Game.P.quests.s02.prog[i] = DB.quest_by_id.s02.steps[i].count
	ok(MenuBook.in_hand()[0] == "s02" and MenuBook.open_step(DB.quest_by_id.s02) == -1 and MenuBook.where(DB.quest_by_id.s02, -1) == "Hearthwall", "a finished errand waits on top, to be told at the Hearthwall")
	var q: Dictionary = DB.quest_by_id.m06
	ok(MenuBook.where(q, 2) == DB.biomes.sunken_coast.name, "an offering is made where the task leads")
	M.menu.open("Tasks"); await frames(3); await walk("the tasks")
	var cards := M.menu.body.find_children("*", "Control", true, false).filter(func(c): return c is Kit.Tile and c.custom_minimum_size.y > 80)
	ok(cards.size() == 2, "one card a task")
	cards[0].pressed.emit(); await frames(3)
	ok(M.menu.tab == "Map", "a card opens the chart")
	M.menu.toggle()
	Game.P.quests = was; Game.P.done.assign(had)

# news never lands on a page, a talk or a picture: it waits, and several of a kind become one line
func held_news() -> void:
	calm()
	var H: HudToasts = M.hud._toasts
	H.kept.clear(); H.waiting.clear()
	for n: Node in H.list: n.queue_free()
	H.list.clear(); H.cover = 0
	Game.toast.emit("New in the bestiary: Ignis", Color.WHITE)
	M.menu.open("Tasks"); await frames(3)
	ok(H.list.is_empty() and H.kept.size() == 1, "what was on screen waits while the journal is open")
	Game.toast.emit("New in the bestiary: Sowkin", Color.WHITE); Game.toast.emit("New in the bestiary: Nubbin", Color.WHITE)
	ok(H.list.is_empty() and H.kept[0][0] == "3 new in the bestiary", "three of a kind are one line: " + str(H.kept))
	Game.toast.emit("Four moves at most", Color.WHITE); await frames(2)
	ok(H.list.size() == 1 and H.top, "the answer to a tap still shows, up in the header")
	M.menu.toggle(); await frames(3)
	ok(H.kept.is_empty() and (H.list + H.waiting).size() >= 1, "and the news comes out after closing")
	M.dialog.say("Elder Maren", "Sit.", [["Yes"]]); await frames(2)
	Game.toast.emit("+2 Wood", Color.WHITE)
	ok(H.list.is_empty(), "nothing over a talk")
	M.dialog.close(); await frames(3)
	ok(not H.list.is_empty(), "then it is said")
	ok(HudToasts.merge("Ignis reached level 3", "Sowkin reached level 5") == "2 level-ups" and HudToasts.merge("2 new tasks", "New task: X") == "3 new tasks", "kinds gather")

## On a phone the line being typed in rises above the keyboard, and the page comes back after.
func typing() -> void:
	var page := Control.new()
	M.add_child(page)
	var f := LineEdit.new()
	f.position = Vector2(40, 400)
	page.add_child(f)
	Kit.typed(f, page, true)
	f.editing_toggled.emit(true)
	ok(f.global_position.y <= 12.0, "the line rises above the keyboard")
	f.editing_toggled.emit(false)
	ok(page.position.y == 0.0, "and the page comes back")
	page.queue_free()

## The towns: what the files promise is there, and everybody does what they are for.
func towns() -> void:
	await boot(); calm(); var P: Dictionary = Game.P; var T: Towns = M.towns; var W: World = Game.world
	Atlas.all()
	for t in Towns.all():
		for k: String in t.folk: ok(not Towns.person(k).is_empty(), t.id + " knows " + k); Folk.open(); ok(Folk.people.named.has(k), k + " has a face and clothes of their own")
		for q in t.get("parts", []): ok(ResourceLoader.exists("res://assets/props/%s.glb" % q[0]), t.id + " part " + str(q[0]))
		ok(Atlas.at(t.x, t.z).id == "town:" + t.id, t.id + " is a ground of its own"); ok(M.town_door(t.id).y > 0.5, t.id + " stands on dry land")
		for z in Towns.words().tasks.get(t.id, []):
			ok(DB.quest_by_id.has("job:" + z.id), "paper " + z.id); ok(DB.beasts.has(z.target) or DB.items.has(z.target) or z.target == "any" or String(z.target).begins_with("biome:"), z.id + " target " + z.target)
			if z.get("ground", "") != "": ok(Atlas.by_id.has(z.ground), z.id + " ground " + z.ground)
			for i in z.reward.get("items", {}): ok(DB.items.has(i), z.id + " reward " + i)
	for q in DB.quests:
		if not q.id.begins_with("t"): continue
		ok(not Towns.person(q.giver).is_empty(), q.id + " giver " + q.giver)
		for s in q.steps: if s.type == "place": ok(not Towns.by_id(s.target).is_empty() or not Caves.by_id(s.target).is_empty() or Ruins.data().has(s.target) or s.target == "hearthwall", q.id + " place " + s.target); await goto(0, 360); ok(M.place_of(s) != Vector3.INF or s.target == "hearthwall", q.id + " can be shown on the map")
	# nothing wild lives in a town, however long one stands there
	var l: Dictionary = Towns.by_id("lanternford"); await goto(l.x, l.z); W.eco.set_process(true); await frames(240)
	for b in W.eco.beasts: if is_instance_valid(b) and b.kind == Beast.WILD: ok(not Towns.inside(b.global_position, -6.0), b.data.id + " keeps out of Lanternford")
	calm(); ok("lanternford" in P.get("towns", []), "walking in puts a town on the signposts"); ok(T.live.has("lanternford"), "its people are about"); await frames(120); ok(T.live.lanternford.homes.has("posy") and M.npcs.any(func(n): return n.id == "posy"), "Posy is there")
	# papers: taken, done, handed in, and gone for some days
	P.level = 20; var day: Array = Jobs.today("lanternford"); ok(day.size() == Jobs.PAPERS, "four papers hang there (%d)" % day.size()); ok(day == Jobs.today("lanternford"), "and stay there all day")
	var j: Dictionary = day[0]; Game.quest_start(j.id); ok(j.id in Jobs.taken(), "a paper is taken"); ok(not Jobs.today("lanternford").any(func(x): return x.id == j.id), "and off the board")
	P.quests[j.id].prog[0] = int(j.steps[0].count); ok(Game.quest_complete(j.id), "it can be done"); Jobs.hand_in(j.id); ok(not P.quests.has(j.id) and not j.id in P.done, "handed in"); ok(not Jobs.today("lanternford").any(func(x): return x.id == j.id), "not again today"); P.day += Jobs.AGAIN + 1
	# soup once a day, the healer, the nursery
	P.food = 20.0; M._soup({"id": "grubb", "node": null, "town": "lanternford", "pos": Vector3.ZERO}); ok(P.food >= 60.0, "soup feeds"); var full: float = P.food; M._soup({"id": "grubb", "node": null, "town": "lanternford", "pos": Vector3.ZERO}); ok(P.food == full, "one bowl a day"); M.player.busy = false
	P.party = [Rules.new_beast("bramlet", 14), Rules.new_beast("bramlet", 15)]; P.party[0].hp = 1.0; M._mend({"id": "mirelle"}); ok(P.party[0].hp >= Rules.stat(P.party[0], "hp") - 0.01, "the healer mends"); M.player.busy = false
	ok(Nursery.why_not(P.party[0], P.party[1]) != "", "strangers have no young"); for b in P.party: b.bond = 80.0
	for i in Nursery.FEED: P.inv[i] = 50
	ok(Nursery.why_not(P.party[0], P.party[1]) == "" and Nursery.start(P.party[0], P.party[1]), "friends do"); ok(Nursery.collect().is_empty(), "it takes two days"); P.day += 2; var young := Nursery.collect(); ok(young.get("id", "") == "bramlet" and int(young.level) == 1, "a young one comes")
	# the merchant's counter: nothing there can be turned round for a gain
	Trade.who = "harl"; var goods: Array = Trade.offers(int(P.day)); ok(goods.size() >= 4, "Harl has goods (%d)" % goods.size())
	for o in goods: ok(Trade.value(o.get) <= Trade.value(o.give) * 0.9, "Harl keeps his tenth on " + o.id)
	Trade.who = "npc_trader"
	# signposts
	P["towns"] = ["hearthwall", "lanternford", "fork_camp"]; M._travel("fork_camp"); await frames(2); ok(Towns.at(M.player.global_position.x, M.player.global_position.z, 8.0).get("id", "") == "fork_camp", "a signpost leads to Fork Camp"); M._travel("hearthwall"); await frames(2); ok(M.player.global_position.distance_to(W.site_pos("hearthwall")) < 45.0, "and home")

## The rooms behind the doors: in, about, out again, and nothing lost on the way.
func rooms() -> void:
	await boot(); calm(); var P: Dictionary = Game.P; var W: World = Game.world; var R: Rooms = M.rooms; P.level = 20; P.party = [Rules.new_beast("sowkin", 20), Rules.new_beast("ignis", 40)]; P.active = 0; M.summon(); var doors := {}
	for r in Rooms.all():
		var o := Rooms.origin(r); var h := Rooms.half(r); var d := Rooms.door_of(r); var out := Towns.dir_of(d[1]); ok(Rooms.at(o.x, o.z).id == r.id and Caves.at(o.x, o.z).is_empty(), r.id + " lies on its own floor")
		var key := "%s/%d" % [r.town, r.door]; ok(not doors.has(key), r.id + " has a door to itself"); doors[key] = true
		var home: bool = r.town == "hearthwall"; ok(W.site_near(d[0], 40.0) == "hearthwall" if home else Towns.at(d[0].x, d[0].z, 4.0).get("id", "") == r.town, r.id + " is in its town")
		for id in r.get("folk", {}): ok(int(VillageLife.HOMES[id] if home else Towns.by_id(r.town).folk[id].get("house", -1)) == int(r.door), "%s is where %s lives" % [r.id, id])
		for k in r.get("texts", {}): ok(r.things.any(func(t): return t[0] == k) and r.texts[k].size() > 1, "%s: something to read in %s" % [r.id, k])
		for i in r.get("find", {}): ok(DB.items.has(i), "%s holds %s" % [r.id, i])
		if r.has("keeper"): ok(Trade.data().shops.has(r.keeper) and r.folk.has(r.keeper), r.id + " has a counter and somebody behind it")
		for night in [false, true]:
			# in by the door
			P.clock = 0.95 if night else 0.45; P["met"] = Towns.data().people.keys() if Towns.data().has("people") else []; await goto(d[0].x + out.x * 6.0, d[0].z + out.y * 6.0); await frames(6); var l: TownLife = M.towns.live.get(r.town); ok(l != null, r.town + " is awake"); if l == null: continue
			await frames(12); for id in l.people: if l.t.folk.has(id): l._phase[id] = l.phase(id); if night: l._hide(id, l.homes[id])
			await goto(d[0].x + out.x * 0.6, d[0].z + out.y * 0.6); M.player.yaw = d[1] + PI; M.player.model.rotation.y = M.player.yaw; await frames(3); M._find_use(M.player.global_position); ok(M.hud.hint == "Go in", "%s: the door says so (%s)" % [r.id, M.hud.hint])
			R.enter(r); for i in 90: await frames(1); if not Rooms.here.is_empty(): break
			ok(Rooms.here.get("id", "") == r.id and Game.indoors, "one goes into " + r.name); if Rooms.here.is_empty(): continue
			await frames(20); ok(P.get("room", "") == r.id and Rooms.inside(Vector3(P.pos[0], P.pos[1], P.pos[2])), "the journey is kept there"); ok(M.towns.live.has(r.town), "the town waits outside"); ok(is_instance_valid(M.player.companion) and Rooms.at(M.player.companion.global_position.x, M.player.companion.global_position.z).get("id", "") == r.id, "a small beast comes in too")
			ok(W.eco.beasts.filter(func(b): return is_instance_valid(b) and b.kind == Beast.WILD and Rooms.inside(b.global_position)).is_empty(), "nothing wild in the house"); ok(M.build_spot("campfire")[1] != "", "no camp in the parlour")
			if night: for id in r.get("folk", {}): var n: Villager = M.life.people[id] if home else l.people[id]; ok(n.visible and not n.indoors and Rooms.at(n.global_position.x, n.global_position.z).get("id", "") == r.id and M.npcs.any(func(e): return e.id == id and e.pos.distance_to(n.global_position) < 0.5), "%s is at home" % id)
			else: ok(R._guests.size() + R._folk.size() > 0 or r.get("guests", []).is_empty(), r.id + " has company by day")
			# nobody walks through the walls or the furniture
			for i in 80:
				var q := W.collide(o + Vector3(randf_range(-h.x - 1.0, h.x + 1.0), 0, randf_range(-h.y - 1.0, h.y + 1.0)), 0.35); var v := q - o
				ok(absf(v.x) <= h.x - 0.3 and v.z <= h.y - 0.3 and (v.z >= -h.y + 0.3 or absf(v.x) < Rooms.DOOR + 0.1), "%s holds at %.1f, %.1f" % [r.id, v.x, v.z])
			var hints := {}
			for t in r.things:
				var k: Dictionary = Rooms.data().kinds[t[0]]; if k.get("use", "") == "": continue
				for e in 24: var a := e * TAU / 24.0; var q := W.collide(o + Vector3(t[1], 0, t[2]) + Vector3(cos(a), 0, sin(a)) * 1.6, 0.35); q.y = Rooms.FLOOR; var u := R.near(q); if not u.is_empty(): hints[u.v.do] = u
			for u in ["sleep", "trade"]: if (u == "sleep" and r.get("inn", false)) or (u == "trade" and r.has("keeper") and night): ok(hints.has(u), "%s: one can %s" % [r.id, u])
			for u in hints:
				var v: Dictionary = hints[u].v; if u in ["enter"] or night and u == "open": continue
				R.use(v); await frames(2)
				if u == "read": ok(M.dialog.visible, r.id + ": a page"); _shut()
				elif u in ["cook", "craft", "records", "trade"]: ok(M.menu.visible, "%s: %s opens" % [r.id, u]); M.menu.toggle(); await frames(2)
				elif u == "open": ok(r.id in P.rooms_found and not R._can("open", v.thing), "found once"); _shut(); hints["read"] = {"v": {"do": "read", "thing": v.thing}}
				elif u == "sleep": await frames(60); ok(not Rooms.here.is_empty(), "one wakes where one lay down"); break
			if Rooms.here.is_empty(): continue
			if r.has("texts"): ok(hints.has("read") or r.id in P.get("rooms_found", []), r.id + ": one can read")
			# a journey picked up in here
			var kept: Dictionary = P.duplicate(true); kept.pos = [9000.0, 0.0, 0.0]; Rooms.settle(kept); ok(Rooms.at(kept.pos[0], kept.pos[2]).get("id", "") == r.id and Rooms.gap(kept.pos[0], kept.pos[2]) > 0.3, "it goes on in " + r.id)
			ok(R.via(W.site_pos("hearthwall")).z < o.z - h.y, "the marker leads out"); ok(Caves.on_map(M.player.global_position).distance_to(d[0]) < 0.1, "on the map one is at the door")
			# out on foot, into whatever is outside
			await goto(o.x, o.z - h.y + 0.8); R._busy = 0.0; M.player.yaw = 0.0; M.player.cam_yaw = 0.0; M.player.drive = Vector2(0, -1)
			for i in 160: await frames(1); if Rooms.here.is_empty(): break
			M.player.drive = Vector2.INF; await frames(4); ok(Rooms.here.is_empty() and not Game.indoors and P.room == "", "and out of " + r.id); ok(M.player.global_position.distance_to(d[0]) < 3.5, "before the door"); ok(not M.npcs.any(func(e): return e.has("room")) and R.view == null, "the room is put away")
			for id in M.life.people: ok(not M.life.people[id].within and not Rooms.inside(M.life.people[id].global_position), id + " is back in the village")
			for id in l.people: ok(not l.people[id].within and not Rooms.inside(l.people[id].global_position), "%s is back in %s" % [id, r.town])
	# a big one waits before the door; a new day behind it finds one's bed
	P.active = 1; var one: Dictionary = Rooms.all()[0]; var at := Rooms.door_of(one)[0] as Vector3; await goto(at.x, at.z); M.summon(); await frames(2); var big: float = M.player.companion.model.radius(); R.enter(one); for i in 90: await frames(1); if not Rooms.here.is_empty(): break
	ok((M.player.companion == null) == (big > Rooms.WIDE), "a beast of %.2f m %s" % [big, "waits outside" if big > Rooms.WIDE else "fits"]); R._busy = 0.0; R.leave(); for i in 90: await frames(1); if Rooms.here.is_empty(): break
	await frames(4); ok(is_instance_valid(M.player.companion), "and is there when one comes out"); calm()
	# a journey begun in a room: the town outside comes up, its people come home, and the door leads into it
	var inn: Dictionary = Rooms.all().filter(func(x): return x.get("inn", false) and x.has("folk"))[0]; M.queue_free(); await frames(3); P["room"] = inn.id; P.pos = [Rooms.origin(inn).x, Rooms.FLOOR, Rooms.origin(inn).z]; P.clock = 0.95; P.active = 0
	M = load("res://scenes/main.tscn").instantiate(); add_child(M); Game.P = P; M.start(); await frames(120); ok(Rooms.here.get("id", "") == inn.id and M.towns.live.has(inn.town), "a journey begins in " + inn.name)
	ok(M.rooms._folk.size() > 0, "with its people at home"); P.clock = 0.4; await frames(30); ok(M.rooms._folk.all(func(q): return not M.towns.live[inn.town].t.folk.has(q[1])), "who go out to work in the morning"); M.rooms._busy = 0.0; M.rooms.leave(); for i in 90: await frames(1); if Rooms.here.is_empty(): break
	await frames(4); ok(M.player.global_position.distance_to(Rooms.door_of(inn)[0]) < 3.5 and not Game.indoors, "and steps out into the town"); calm()
## The big cities as areas of their own: in and out every way there is, nothing lost, nothing in the way.
func cities() -> void:
	await boot(); calm(); var W: World = Game.world; var C: City = M.city; Game.P.level = 30
	var bare := func(what: String) -> void:      # everything let go is back
		ok(City.here.is_empty() and not Game.world.held.has_area() and not M.city._standing and not City.holds(M.player.global_position), what + ": the city is let go")
		for id in M.towns.nodes: ok(M.towns.nodes[id].all(func(n): return n.visible), what + ": " + id + " is drawn again")
		for id in M.towns.live: ok(M.towns.live[id]._extra.is_empty(), what + ": the crowd of " + id + " is gone")
	var walk := func(from: Vector3, to: Vector3) -> void:
		var n := int(from.distance_to(to) / 3.0) + 1
		for i in n + 1: var p := from.lerp(to, float(i) / n); M.player.global_position = Vector3(p.x, W.height_at(p.x, p.z), p.z); await frames(1)
	var spot := func(t: Dictionary, x: float, z: float) -> Vector3: return Vector3(t.x + x, W.height_at(t.x + x, t.z + z), t.z + z)
	var cities := Towns.all().filter(func(t): return t.has("ring"))
	ok(cities.size() >= 3, "three cities have a ring (%d)" % cities.size())
	for t in cities:
		var inside: Vector3 = spot.call(t, t.home[0], t.home[1]); var outside: Vector3 = spot.call(t, -float(t.r) - 45.0, -float(t.r) - 45.0); var solids := W.solids.size()
		ok(City.within(t, inside) and not City.within(t, outside, City.BEYOND), t.id + " has its home within the ring")
		await goto(outside.x, outside.z); await frames(3); bare.call(t.id + " before")
		# on foot
		await walk.call(outside, inside); await frames(30)
		ok(City.here.get("id", "") == t.id and W.held.has_area() and C._standing, t.id + ": one walks in"); ok(W.solids.size() > solids, t.id + ": its goods are in the way")
		W.eco.set_process(true); await frames(120); W.eco.set_process(false)
		ok(W.eco.beasts.filter(func(b): return is_instance_valid(b) and b.kind == Beast.WILD and City.within(t, b.global_position)).is_empty(), t.id + ": nothing wild inside")
		var life: TownLife = M.towns.live[t.id]; ok(life._extra.size() >= int(t.strangers * Towns.SHARE[Game.quality]), t.id + ": twice the strangers (%d)" % life._extra.size())
		for id in M.towns.nodes: if id != t.id: ok(M.towns.nodes[id].all(func(n): return not n.visible), t.id + ": " + id + " is let go")
		# nothing in a wall, streets and doors free
		var d := City.data(t.id); ok(d.parts.size() >= 60 and d.parts.size() <= 120, "%s has %d finer things" % [t.id, d.parts.size()])
		for q in d.parts: ok(ResourceLoader.exists("res://assets/props/%s.glb" % q[0]), t.id + " inside part " + str(q[0]))
		for s in d.spots:
			var p: Vector3 = spot.call(t, s[0], s[1]); ok(W.collide(p, 0.25).distance_to(p) < 0.15, "%s: the place at %s is free" % [t.id, s.slice(0, 2)])
		for s in C._solids:
			var at := Vector2(s[0].x - t.x, s[0].z - t.z); var near := 99.0
			for st in t.streets: for i in st.p.size() - 1: near = minf(near, Geometry2D.get_closest_point_to_segment(at, Vector2(st.p[i][0], st.p[i][1]), Vector2(st.p[i + 1][0], st.p[i + 1][1])).distance_to(at))
			ok(near - float(s[1]) >= 0.9, "%s: the street is free beside %s (%.2f)" % [t.id, at.snapped(Vector2(0.1, 0.1)), near - float(s[1])])
			for q in t.parts:
				var k: Dictionary = Towns.data().kinds.get(q[0], {})
				if k.has("door"): var door := Vector2(q[1], q[2]) + Towns.turn(Vector2(k.door[0], k.door[1]), deg_to_rad(q[3])); if door.distance_to(at) - float(s[1]) < 0.5: ok(false, "%s: the door of %s is free of %s" % [t.id, q[0], at.snapped(Vector2(0.1, 0.1))])
		# on foot again, out
		await walk.call(inside, outside); await frames(5); bare.call(t.id + " walked out"); ok(W.solids.size() == solids, "%s: its goods bar nothing from outside (%d, %d)" % [t.id, W.solids.size(), solids])
		# on the wing: high over it is outside
		M.player.global_position = inside + Vector3.UP * 30.0; await frames(1); ok(City.here.is_empty(), t.id + ": flying high over it one is not in it")
		M.player.global_position = inside + Vector3.UP * 9.0; await frames(1); ok(City.here.get("id", "") == t.id, t.id + ": flying low one is")
		M.player.global_position = inside + Vector3.UP * 25.0; await frames(1); ok(City.here.is_empty(), t.id + ": and up and away")
		# by a jump of place
		await goto(inside.x, inside.z); await frames(2); ok(City.here.get("id", "") == t.id and C._standing, t.id + ": a jump lands inside")
		await goto(0, 360); await frames(2); bare.call(t.id + " jumped out")
	# home by signpost from inside, then a journey taken up again inside
	var a: Dictionary = cities[0]; var home: Vector3 = spot.call(a, a.home[0], a.home[1])
	Game.P["towns"] = ["hearthwall", a.id]; M._travel(a.id); await frames(3); ok(City.here.get("id", "") == a.id, "a signpost leads inside " + a.id)
	M.queue_free(); await frames(2); Game.world = null
	M = load("res://scenes/main.tscn").instantiate(); add_child(M); (M.title.saved if M.title else Game.P).pos = [home.x, home.y, home.z]; M.start(); await frames(4); W = Game.world; C = M.city
	ok(City.here.get("id", "") == a.id and C._standing and W.held.has_area(), "a journey taken up inside " + a.id + " is inside")
	M._travel("hearthwall"); await frames(3); bare.call("home from " + a.id)

## The caves: whole, lived in, worth the walk, and one finds the way out.
func caves() -> void:
	await boot(); calm(); var P: Dictionary = Game.P; var W: World = Game.world; var C: Caves = M.caves; P.level = 30; P.party = [Rules.new_beast("ignis", 40)]; P.active = 0; M.summon()
	for c in Caves.all():
		var hall := Caves.place(c, 0, 0); ok(Caves.room(hall.x, hall.z) > 2.0, c.id + " has an open mouth"); var o := Caves._bin(c); var g := Caves._grid(c)
		var cell := func(p: Vector3) -> Vector2i: return Vector2i(int(p.x - float(o.x) + 0.5), int(p.z - float(o.z) + 0.5))
		var goals := {"heart": c.heart, "chest": c.chest, "cache": c.cache, "elite": [c.elite.x, c.elite.z]}
		for i in c.lairs.size(): goals["lair %d" % i] = [c.lairs[i][1], c.lairs[i][2]]; ok(DB.beasts.has(c.lairs[i][0]) and DB.beasts[c.lairs[i][0]].ecology.locomotion != "water", "%s: %s can live there" % [c.id, c.lairs[i][0]])
		for i in c.ore.size(): goals["find %d" % i] = [c.ore[i][1], c.ore[i][2]]; ok(World.HARVEST.has(c.ore[i][0]), c.id + " can be mined: " + c.ore[i][0])
		for k in goals:
			var to := Caves.hold(Caves.place(c, goals[k][0], goals[k][1]), 0.8); var path := g.get_id_path(cell.call(hall), cell.call(to), true); ok(path.size() > 1 and Vector2(path[-1] - cell.call(to)).length() < 2.5, "%s: one can walk to the %s" % [c.id, k])
			ok(Vector2(to.x - Caves.place(c, goals[k][0], 0).x, to.z - Caves.place(c, 0, goals[k][1]).z).length() < 2.0, "%s: the %s stands in the open" % [c.id, k])
		ok(W.height_at(c.door.x, c.door.z) > 0.8 and Towns.at(c.door.x, c.door.z, 6.0).is_empty(), c.id + " mouth on dry land, outside the towns"); var before := Caves.door(c, 0, -6.0); ok(absf(before.y - Caves.door(c, 0, 0).y) < 2.2, c.id + " can be walked into")
		# in: through the mouth on foot
		C._busy = 0.0; await goto(before.x, before.z); ok(C.here.is_empty(), "outside " + c.id); var foot := Caves.door(c, 0, -0.5); await goto(foot.x, foot.z); await frames(3)
		ok(C.here.get("id", "") == c.id and Caves.inside(M.player.global_position), "one walks into " + c.name); ok(Game.indoors and Game.weather_in("verdant_vale") == "clear", "no rain in there"); ok(c.id in P.get("caves", []), c.id + " is noted")
		if C.here.is_empty(): continue
		# nobody and nothing gets into the rock
		for i in 60: var q := M.player.global_position + Vector3(randf_range(-60, 60), 0, randf_range(-100, 5)); var out := W.collide(q, 0.35) if Caves.room(q.x, q.z) > -1.0 else Vector3.INF; if out != Vector3.INF: ok(Caves.room(out.x, out.z) > 0.15, "%s holds at %.1f,%.1f" % [c.id, q.x, q.z])
		await frames(30); var folk: Array = W.eco.beasts.filter(func(b): return is_instance_valid(b) and b.kind == Beast.WILD and Caves.at(b.global_position.x, b.global_position.z).get("id", "") == c.id); ok(folk.size() >= 6, "%s is lived in (%d)" % [c.id, folk.size()])
		for b in folk: ok(b.title != "" or int(b.data.level) >= int(c.levels[0]) and int(b.data.level) <= int(c.levels[1]), "%s level %d" % [b.data.id, b.data.level])
		# the named one guards the chest
		var elite := C._elite(c); await goto(Caves.place(c, c.elite.x, c.elite.z + 14.0).x, Caves.place(c, c.elite.x, c.elite.z + 14.0).z); await frames(12); elite = C._elite(c); ok(elite != null and elite.title == c.elite.name, c.elite.name + " is at home")
		var chest := Caves.place(c, c.chest[0], c.chest[1]); var had: int = Game.count("ingot"); await goto(chest.x, chest.z + 1.2); var u := C.near(M.player.global_position); ok(u.get("k", "") == "cave_box", c.id + " has a chest")
		if elite != null and not u.is_empty(): C.use(u.v); ok(Game.count("ingot") == had, "nobody opens it under its nose"); elite._fall(M.player.companion)
		await frames(3); ok(C._elite(c) == null, c.elite.name + " can be beaten"); u = C.near(M.player.global_position); if not u.is_empty(): C.use(u.v)
		ok(Game.count("ingot") > had, "then it is ours"); ok(C.near(M.player.global_position).is_empty(), "and empty"); await frames(30); ok(C._elite(c) == null, "it does not come straight back"); P.day += Caves.CHEST_DAYS; ok(not C._open_now(c, "chest"), "some days later it is full again")
		var cache := Caves.place(c, c.cache[0], c.cache[1]); await goto(cache.x, cache.z); u = C.near(Vector3(cache.x, cache.y, cache.z)); ok(not u.is_empty(), c.id + " hides something"); if not u.is_empty(): C.use(u.v)
		P.day += 20; ok(C._open_now(c, "cache"), "a hidden place gives once"); ok(C.haul(c, "chest", false).keys().all(func(i): return DB.items.has(i)) and C.haul(c, "cache", true).keys().all(func(i): return DB.items.has(i)), "real goods in both")
		# a companion left behind comes after along the passages
		var far := Caves.place(c, c.heart[0], c.heart[1]); await goto(far.x, far.z); calm(); await frames(2); var pal: Beast = M.player.companion; ok(is_instance_valid(pal), "the companion came along")
		if is_instance_valid(pal):
			pal.global_position = Caves.place(c, 0, -3); pal._path_t = 0.0; var closest := 999.0
			for i in 500: await frames(1); closest = minf(closest, pal.global_position.distance_to(M.player.global_position)); if closest < 6.0: break
			ok(closest < 6.0, "%s: the companion finds its Warden (%.1f m)" % [c.id, closest])
		# the heart ends a search
		for q in DB.quests: for i in q.steps.size(): if q.steps[i].type == "place" and q.steps[i].target == c.id:
			P.quests[q.id] = {"prog": []}; for s in q.steps: P.quests[q.id].prog.append(0)
			C._t = 0.0; await frames(12); ok(int(P.quests[q.id].prog[i]) >= 1, q.id + " is answered in " + c.name); P.quests.erase(q.id)
		ok(C.via(W.site_pos("hearthwall")).distance_to(M.player.global_position) > 0.5, "the marker leads out")
		C._busy = 0.0; var end := Caves.place(c, 0, 9.4); await goto(end.x, end.z); await frames(3); ok(C.here.is_empty() and not Game.indoors, "and out of " + c.name); ok(M.player.global_position.distance_to(Caves.door(c, 0, -7.0)) < 3.0, "before its mouth")
	calm()

var heard := []

## Forty hidden things and two ruins: each can be found, used and remembered; both puzzles forgive a wrong answer.
func finds() -> void:
	await boot(); calm(); var P: Dictionary = Game.P; var W: World = Game.world; var F: Finds = M.finds
	var secrets: Array = JSON.parse_string(FileAccess.get_file_as_string("res://docs/world/places.json")).secrets
	ok(Finds.list().size() == 40 and secrets.size() == 40, "forty hidden things")
	for s in secrets: ok(not Finds.by_id(s.id).is_empty(), s.id + " is in the game")
	for f in Finds.list():
		ok(W.biome_at(f.x, f.z) == f.land, f.id + " lies in its land"); ok(not Towns.inside(Vector3(f.x, 0, f.z), 8.0) and not Landmarks.covers(f.x, f.z, 8.0), f.id + " is off the beaten places")
		ok(f.kind == "eddy" or W.height_at(f.x, f.z) > 0.5, f.id + " is dry")
		for b in Finds.data().loot.get(f.kind, []): for i in b: ok(DB.items.has(i), f.id + " loot " + i)
	Game.journal.connect(func(e: String, id: String, _n: float, _i: Dictionary): heard.append([e, id]))
	var big := ""; for id in DB.order: if big == "" and float(DB.beasts[id].visual.size) >= 1.3: big = id
	var small := ""; for id in DB.order: if small == "" and float(DB.beasts[id].visual.size) < 1.0: small = id
	for f in Finds.list():
		var at: Vector3 = F.spot(f); var from: Vector3 = at + Finds.forward(f) * (2.0 if f.kind == "wall" else 1.2)
		if f.kind == "eddy": from = Vector3(f.shore[0], 0, f.shore[1])
		from.y = W.height_at(from.x, from.z) if f.kind != "eddy" else maxf(0.0, W.height_at(from.x, from.z))
		if f.has("y"): from.y = at.y
		M.player.global_position = from; P.clock = 0.0 if f.kind == "bloom" else 0.45; F.refresh(from); ok(F.live.has(f.id), f.id + " is built when near")
		if f.kind == "bloom": P.clock = 0.45; ok(F.near(from).is_empty(), f.id + " hides by day"); P.clock = 0.0
		var u: Dictionary = F.near(from); ok(not u.is_empty() and u.v.get("id", "") == f.id, f.id + " can be used from beside it (%s)" % [u.get("hint", "nothing")])
		if u.is_empty(): continue
		ok(u.hint == Finds.data().kinds[f.kind].word, f.id + " word " + u.hint)
		if f.kind == "wall":
			P.party = [Rules.new_beast(small, 20)]; P.active = 0; M.summon(); await frames(1); M.player.global_position = from; F.use(f); ok(not Finds.state().has(f.id), f.id + " will not move for a small one")
			P.party = [Rules.new_beast(big, 20)]; M.summon(); await frames(1); M.player.global_position = from; M.player.companion.global_position = from + Vector3(1, 0, 1)
		if f.kind == "ore": P.inv.erase("pick"); F.use(f); ok(not Finds.state().has(f.id), f.id + " needs a pick"); P.inv["pick"] = 1
		var xp: int = P.level * 100000 + P.xp; var before: Dictionary = P.inv.duplicate(); heard.clear(); var beasts: int = W.eco.beasts.size()
		F.use(f); await frames(1)
		ok(Finds.state().has(f.id), f.id + " is remembered"); ok(P.level * 100000 + P.xp > xp, f.id + " teaches something"); ok(heard.count(["secret", f.id]) == 1, f.id + " counts as a secret found")
		if f.kind in ["cache", "chest", "wall", "berry", "bloom", "eddy", "ore", "nest"]: ok(P.inv.hash() != before.hash(), f.id + " gives something")
		if f.kind == "nest": ok(W.eco.beasts.size() > beasts, f.id + " brings a rare one"); calm()
		if f.kind == "tablet":
			ok(M.dialog.visible, f.id + " opens a page"); M.dialog.visible = false; M.player.busy = false; var x2: int = P.xp; F.use(f); ok(P.xp == x2, f.id + " pays once"); ok(F.near(from).get("hint", "") == "Read", f.id + " can be read again"); M.dialog.visible = false; M.player.busy = false
		elif f.kind == "lamps": await frames(50); F.refresh(from); ok(F.near(from).get("hint", "") == "Rest", f.id + " is a resting place")
		else:
			ok(F.near(from).get("v", {}).get("id", "") != f.id, f.id + " is empty once taken")
			var days: int = Finds.repeat_days(f); P.day = int(P.day) + maxi(days, 1); M.player.global_position = from
			ok((F.near(from).get("v", {}).get("id", "") == f.id) == (days > 0), f.id + (" comes back" if days > 0 else " is once only"))
			if days > 0: heard.clear(); F.use(f); ok(heard.count(["secret", f.id]) == 0, f.id + " is a secret only the first time")
	ok(Finds.marks().size() == 40, "all found places are on the map")
	await finds_ruins()
	Game.save(); var copy: int = Finds.state().size(); ok(Game.load_save() and Finds.state().size() == copy and Ruins.state().has("toll"), "what was found is saved")

func finds_stand(at: Vector3) -> Dictionary: at.y = Game.world.height_at(at.x, at.z); M.player.global_position = at; M.finds.ruins.refresh(at); return M.finds.near(at)
func finds_ruins() -> void:
	var P: Dictionary = Game.P; var W: World = Game.world; var F: Finds = M.finds; var R: Ruins = F.ruins
	# the toll house
	heard.clear(); finds_stand(R.centre("ruin_toll") + Vector3(3, 0, 0)); ok(heard.has(["place", "ruin_toll"]), "coming to the toll house is said"); ok(Ruins.state().has("seen_ruin_toll"), "and remembered")
	finds_stand(R.centre("ruin_toll") + Vector3(60, 0, 0)); heard.clear(); finds_stand(R.centre("ruin_toll")); ok(heard.has(["place", "ruin_toll"]), "and said again on the next visit")
	var u := finds_stand(R.at("ruin_toll", Ruins.TOLL_DESK)); ok(u.get("hint", "") == "Read", "a notice on the counter"); F.use(u.v); ok(M.dialog.visible, "it opens"); M.dialog.visible = false; M.player.busy = false
	u = finds_stand(R.at("ruin_toll", Ruins.TOLL_BOX)); ok(u.get("hint", "") == "Open", "the chest can be tried"); F.use(u.v); ok(not Ruins.state().has("toll"), "but is locked")
	for order in [[0, 1, 2], [2, 1, 0]]:      # first every weight on the wrong end, then heaviest pays least
		var stones: Dictionary = P.inv.duplicate()
		for i in 3:
			var w: int = order[i]
			u = finds_stand(R.weight_spot(w)); ok(u.get("hint", "") == "Lift" and int(u.v.i) == w, "weight %d can be lifted (%s)" % [w, u.get("hint", "")]); F.use(u.v); ok(R.carried == w, "and is carried")
			u = finds_stand(R.plate_spot(i) + Vector3(0, 0, 0.1)); ok(u.get("hint", "") == "Set it on the plate", "plate %d takes it" % i); F.use(u.v)
		await frames(60)
		if order == [0, 1, 2]: ok(R.plates == [-1, -1, -1] and not Ruins.state().has("toll") and P.inv.hash() == stones.hash(), "wrong: the plates rise and nothing is lost")
		else: ok(Ruins.state().has("toll") and P.inv.hash() != stones.hash(), "right: the strong room opens")
	ok(finds_stand(R.at("ruin_toll", Ruins.TOLL_BOX)).is_empty(), "the chest pays once")
	# the lodge
	heard.clear(); finds_stand(R.centre("ruin_lodge") + Vector3(2, 0, 0)); ok(heard.has(["place", "ruin_lodge"]), "coming to the lodge is said")
	Wind.dir = Vector2(1, 0.3).normalized(); P.clock = 0.5
	var order := [0, 1, 2]; order.sort_custom(func(a, b): return R.reach_of(a) < R.reach_of(b))
	var fires: int = W.eco.fires.size()
	u = finds_stand(R.mouth(order[0])); ok(u.get("hint", "") == "Light", "a cold kiln can be lit"); F.use(u.v); ok(R.lit == [order[0]], "the first one catches")
	u = finds_stand(R.mouth(order[2])); F.use(u.v); ok(R.lit.is_empty() and W.eco.fires.size() == fires, "wrong order: the wind puts them out")
	var things: Dictionary = P.inv.duplicate(); var xp: int = P.level * 100000 + P.xp
	for i in order: u = finds_stand(R.mouth(i)); ok(u.get("hint", "") == "Light", "kiln %d offered" % i); F.use(u.v)
	ok(Ruins.burning() and W.eco.fires.size() == fires + 3 and W.smoke.size() > 0, "all three draw: warmth and smoke"); ok(W.eco.near_fire(R.centre("ruin_lodge")), "it counts as a fire")
	ok(P.inv.hash() != things.hash() and P.level * 100000 + P.xp > xp, "and the chest opens")
	P.clock = 0.99; await frames(3); ok(Ruins.burning(), "still warm at night"); Game.advance_clock(0.02); P.clock = 0.2; ok(Ruins.burning(), "and before dawn"); P.clock = 0.3; await frames(3); ok(not Ruins.burning() and W.eco.fires.size() == fires, "cold in the morning")
	ok(finds_stand(R.mouth(order[0])).is_empty(), "not again so soon"); P.day = int(P.day) + Ruins.RELIGHT_DAYS; u = finds_stand(R.mouth(order[0])); ok(u.get("hint", "") == "Light", "but after some days")
	for i in order: u = finds_stand(R.mouth(i)); F.use(u.v)
	ok(Ruins.burning(), "lit a second time")
	finds_stand(Vector3(0, 0, 360)); F.refresh(M.player.global_position); ok(R.live.is_empty(), "the ruins are put away when far")

## walks and climbs at each ledge chest from the low side
func finds_ledges() -> void:
	await boot(); calm(); var W: World = Game.world; var F: Finds = M.finds
	for f in Finds.list():
		if f.kind != "chest": continue
		var at: Vector3 = F.spot(f); var got := false; var best := 1e9
		for k in 24:
			var a := k * TAU / 24.0; var from := Vector3(at.x + cos(a) * 14.0, 0, at.z + sin(a) * 14.0); from.y = W.height_at(from.x, from.z)
			if from.y > at.y - 4.0: continue
			M.player.global_position = from; M.player.vel = Vector3.ZERO; Game.P.hp = 1e6
			var low := 1e9
			for i in 400:
				var d := at - M.player.global_position; M.player.cam_yaw = atan2(-d.x, -d.z); M.player.stick_test = Vector2(0, -1); Game.P.stamina = maxf(Game.P.stamina, 60.0); finds_hp()
				await frames(1)
				var dd := Vector2(d.x, d.z).length() + absf(d.y); low = minf(low, dd)
				if Vector2(d.x, d.z).length() < 1.9 and absf(d.y) < 2.0: got = true; break
			M.player.stick_test = Vector2.ZERO; best = minf(best, low)
			if got: print("   ", f.id, " reached from bearing ", int(rad_to_deg(a)), " climbing ", snappedf(at.y - from.y, 0.1), " m"); break
		ok(got, f.id + " can be got to (closest %.1f)" % best)
func finds_hp() -> void: Game.P.hp = Game.max_hp(); M.player.downed = false

## Decks and piers: one walks on them, nobody pops up through them, and whoever falls in climbs out again.
func decks() -> void:
	await boot(); calm(); var W: World = Game.world; var pl: Player = M.player; Game.P.stamina = 100.0
	for t in Towns.all():
		if not t.has("deck"): continue
		var home: Vector3 = M.town_door(t.id); ok(home.y > 0.5, t.id + " arrival is dry")
		for s in t.spots: var h := W.height_at(t.x + s[0], t.z + s[1]); ok(h > 0.5, "%s: spot %s is no swim (%.1f)" % [t.id, s, h]); ok(not W.in_stone(Vector3(t.x + s[0], h + 0.6, t.z + s[1]), 0.15), "%s: spot %s is free" % [t.id, s])
		for s in t.streets:
			for i in s.p.size() - 1:
				var a := Vector2(s.p[i][0], s.p[i][1]); var b := Vector2(s.p[i + 1][0], s.p[i + 1][1]); var last := W.height_at(t.x + a.x, t.z + a.y)
				for k in range(1, int(a.distance_to(b) * 2.0)): var q := a.lerp(b, k * 0.5 / a.distance_to(b)); var h := W.height_at(t.x + q.x, t.z + q.y); ok(h > 0.3 and absf(h - last) < 0.45, "%s: the street is even at %s (%.2f to %.2f)" % [t.id, q.round(), last, h]); last = h
		# the townsfolk get everywhere without wet feet
		await goto(home.x, home.z); await frames(80); var live: TownLife = M.towns.live[t.id]; var ends := []; for f in t.folk.values(): ends.append(Vector2(f.day[0], f.day[1])); ends.append(Vector2(f.eve[0], f.eve[1]))
		for h in live.homes.values(): ends.append(h)
		for i in ends.size():
			var j := (i * 5 + 3) % ends.size(); var at: Vector3 = live.ground(ends[i]); var wet := 0.0; var where := at
			for to: Vector3 in live.path(ends[i], ends[j]):
				for k in int(at.distance_to(to) * 2.0) + 1: var q := at.lerp(to, minf(1.0, k * 0.5 / maxf(at.distance_to(to), 0.1))); var h := W.height_at(q.x, q.z); if h < 0.35 and h < 0.35 - wet: wet = 0.35 - h; where = q
				at = to
			for to in [0]: ok(wet < 0.1, "%s: dry way from %s to %s (%.1f deep at %s)" % [t.id, ends[i], ends[j], wet, (where - Vector3(t.x, 0, t.z)).round()])
	# the length of the bridge on foot
	await goto(-528, 331.0); pl.cam_yaw = PI / 2.0; pl.stick_test = Vector2(0, -1); var low := 9.0
	for i in 700: await frames(1); low = minf(low, pl.global_position.y); if pl.global_position.x < -574.0: break
	ok(pl.global_position.x < -574.0 and low > 1.0, "over the lake dry-shod (x %.0f, lowest %.2f)" % [pl.global_position.x, low]); pl.stick_test = Vector2.ZERO
	# into the water beside the pier and out again
	await goto(-558.5, 325.3); ok(W.height_at(-558.5, 325.3) < -0.5, "the lake is wet"); for i in 20: await frames(1)
	ok(pl.global_position.y < 0.0, "swimming"); pl.cam_yaw = -PI / 2.0; pl.stick_test = Vector2(0, -1); var top := -9.0; var jump := 0.0; var was := pl.global_position.y
	for i in 300: await frames(1); jump = maxf(jump, pl.global_position.y - was); was = pl.global_position.y; top = maxf(top, was); if pl.global_position.y > 1.25 and pl.vault <= 0.0: break
	pl.stick_test = Vector2.ZERO; ok(absf(pl.global_position.y - 1.3) < 0.05, "climbs out onto the planks (%.2f at %s)" % [pl.global_position.y, pl.global_position.round()]); ok(jump < 0.75, "without a jerk (%.2f)" % jump)

## Lures: only where they belong, and the rare ones do come.
func lures() -> void:
	await boot(); calm(); var W: World = Game.world; var pl: Player = M.player; Game.P.level = 20; Game.P.party = [Rules.new_beast("ignis", 40)]; Game.P.active = 0; M.summon()
	for i in ["reed_lure", "deep_lure", "lantern_lure"]: Game.give(i, 5); ok(UI.has_icon("item:" + i), i + " has a picture")
	var r: Dictionary = Towns.by_id("reedholm"); await goto(r.x + 12, r.z + 11); M.lay_lure("reed_lure"); ok(Game.count("reed_lure") == 5 and W.eco.baits.is_empty(), "not in a town")
	var z: Dictionary = Atlas.by_id.ml_shallows if Atlas.by_id.has("ml_shallows") else Atlas.all().filter(func(q): return q.land == "mirror_lakes" and not q.rare.is_empty())[0]
	var at := Vector3.INF; for i in 400: var q := Vector3(z.x + randf_range(-1, 1) * z.r * 0.6, 0, z.z + randf_range(-1, 1) * z.r * 0.6); q.y = W.height_at(q.x, q.z); if q.y > 1.0 and W.normal_at(q.x, q.z).y > 0.95 and Atlas.at(q.x, q.z).id == z.id and not Towns.inside(q, 20.0): at = q; break
	ok(at != Vector3.INF, "a dry spot in " + z.name); await goto(at.x, at.z)
	Game.P.clock = 0.5; M.lay_lure("lantern_lure"); ok(Game.count("lantern_lure") == 5, "no lantern by day")
	for f in [["reed_lure", 1, 0.5], ["lantern_lure", 3, 0.95]]:
		calm(); Game.P.clock = f[2]; for q in W.eco.baits.duplicate(): W.eco.eat_bait(q)
		M.lay_lure(f[0]); ok(Game.count(f[0]) == 4 and W.eco.baits.size() == 1, f[0] + " is set down"); M.lay_lure("reed_lure"); ok(W.eco.baits.size() == 1, "one at a time"); if W.eco.baits.is_empty(): continue
		var bait: Dictionary = W.eco.baits[0]; var came := []
		for k in 400: W.eco._call_rare(bait, 0.5); await frames(1 if k % 10 == 0 else 0)
		for b in W.eco.beasts: if is_instance_valid(b) and b.kind == Beast.WILD: came.append(b.data.id); ok(b.data.id in z.rare or z.rare.is_empty(), "%s is one of the rare ones" % b.data.id); ok(int(b.data.level) <= int(z.levels[1]) + 1, "of this ground's level")
		ok(came.size() == int(f[1]), "%s brings %d (%s)" % [f[0], f[1], came])

## The rank trials: who may stand, what is forbidden meanwhile, how one is won and lost, and that each asks for a real team.
func trials() -> void:
	await boot(); calm(); var T: Trials = M.trials; var pl := M.player; var P: Dictionary = Game.P; var c := Trials.centre()
	ok(Trials.ranks().size() == 8, "eight ranks"); ok(Trials.rank() == 0 and Trials.title() == "", "a new Warden holds none"); ok(c.y > 0.6, "the ring is dry (%.1f)" % c.y)
	for k in 8: var a := TAU * k / 8.0; var h: float = Game.world.height_at(c.x + cos(a) * 11.0, c.z + sin(a) * 11.0); ok(absf(h - c.y) < 0.35, "and level (%.2f)" % (h - c.y))
	var shut := func(q: Vector3) -> bool: return Game.world.solids_near(q, 0.3).any(func(v): return Vector2(v[0].x - q.x, v[0].z - q.z).length() < v[1] + 0.3)
	ok(shut.call(c + Vector3(0, 0.5, 13.3)) and not shut.call(c + Vector3(-13.3, 0.5, 0)), "it has a wall and a gate towards the city")
	var last := 0
	for r in Trials.ranks():
		ok(int(r.level) > last, r.name + " asks more than the one before"); last = int(r.level); ok(r.asks != "" and r.shout != "" and r.rule != "", r.name + " has its words")
		for w in r.waves: for q in w: ok(DB.beasts.has(q[0]), "%s: %s" % [r.name, q[0]])
		for i in r.items: ok(DB.items.has(i), "%s gives %s" % [r.name, i])
	P.level = 5; P.party = [Rules.new_beast("ignirath", 18)]; P.active = 0; ok("level 18" in T.refusal(Trials.ranks()[0]), "too young is told so"); P.level = 18; ok(T.refusal(Trials.ranks()[0]) == "", "old enough may stand")
	# a trial that is lost by walking out of it
	Game.give("salve", 5); P.party.append(Rules.new_beast("harrowell", 18)); T.start(0); await frames(2); var salves := Game.count("salve")
	ok(T.on() and Vector2(pl.global_position.x - c.x, pl.global_position.z - c.z).length() < Trials.reach(), "in the ring"); ok(T.rows().size() == 3, "it stands at the side of the screen")
	P.hp = 20.0; ok(not Game.use_self("salve") and Game.count("salve") == salves, "nobody is healed"); P.party[1].hp = 5.0; ok(not Game.use_on(P.party[1], "salve"), "no beast either")
	for i in 90: await frames(1)
	ok(T.now.foes.size() == 1 and T.now.foes[0].trial, "the first one steps in"); var foe: Beast = T.now.foes[0]; M.throw_stone("stone_rough"); ok(M.hud.bonding == null or not is_instance_valid(M.hud.bonding), "it cannot be won over")
	ok(M.swap(1) , "another beast may take over"); await goto(c.x - 40.0, c.z); for i in 120: await frames(1)
	ok(not T.on() and Trials.rank() == 0 and not Game.sworn and not Game.world.eco.quiet, "walking out is losing"); ok(P.hp == Game.max_hp(), "and everybody is seen to"); _shut()
	# the anchor: no changing
	P.level = 40; T.start(4); await frames(2); ok(not M.swap(0 if int(P.active) else 1), "the anchor stays"); T.finish(false); await frames(2); _shut()
	# the glass runs out
	T.start(6); for i in 90: await frames(1)
	T.now.left = 0.1; for i in 4: await frames(1)
	ok(not T.on(), "when the glass is empty it is over"); _shut()
	# won: a rank, once
	var stones := Game.count("stone_carved"); var xp: int = P.xp + P.level * 100000; T.start(0)
	for i in 600:
		await frames(1)
		if not T.on(): break
		for b in T.now.foes: if is_instance_valid(b) and not b.dead: b.hit(9999.0, pl.companion)
	ok(Trials.rank() == 1 and Trials.title() == "Cork", "the rank of Cork"); ok(Game.count("stone_carved") > stones and P.xp + P.level * 100000 > xp, "and something in the hand"); _shut()

## How hard each rank is for a grown team that only its own wits lead. One fight is printed at a time, so that several
## processes can be run side by side and a cut-off run still tells something:
## WHO=0,1 picks ranks (from 0), GAP=0,4 how far the team stands above the level asked, ROUNDS how many fights of each.
func _shut() -> void: M.dialog.visible = false; M.player.busy = false; M.hud.visible = true
func trials_worth() -> void:
	await boot(); calm(); var T: Trials = M.trials; var pl := M.player; var P: Dictionary = Game.P; P["gentle"] = false
	Engine.physics_ticks_per_second = 20
	# only the fighting is wanted: what draws the world about it stands still, which makes a fight several times quicker
	for q in Game.world.get_children(): if q is Meadow or q is Ambience or q is WindLines or q is Landmarks: q.process_mode = Node.PROCESS_MODE_DISABLED
	Game.world.set_process(false); M.hud.set_process(false); M.towns.process_mode = Node.PROCESS_MODE_DISABLED
	var teams := [["ignirath", "harrowell", "amphorel"], ["ignavarr", "granavel", "cisternel"], ["ignavarr", "granavel", "cisternel", "fulmigor"], ["ignavarr", "glacimaw", "cisternel", "fulmigor", "gravemaul"]]
	var env := func(n: String, other: String) -> Array: return Array((OS.get_environment(n) if OS.has_environment(n) else other).split(",")).map(func(q): return int(q))
	var rounds: int = env.call("ROUNDS", "4")[0]
	for k: int in env.call("WHO", "0,1,2,3,4,5,6,7"):
		for gap: int in env.call("GAP", "0,4"):
			var won := 0; var times := []; var name_: String = Trials.ranks()[k].name
			for i in rounds:
				seed(1000 * k + 100 * gap + i + 7)
				P.level = 70; P.party = []; for id in teams[clampi(k / 2, 0, 3)]: var b := Rules.new_beast(id, int(Trials.ranks()[k].level) + gap); b.bond = 60.0; P.party.append(b)
				P.active = 0; P["rank"] = k; T.start(k); await frames(2); var n := 0; var party: Array = P.party; var down := 0
				while T.on() and n < 20 * 200:
					n += 1; await frames(1); P.hp = Game.max_hp(); var c := pl.companion; pl.global_position = Trials.centre() + Vector3(-10.5, 0.1, 0)
					if not is_instance_valid(c): continue
					if n % 10 == 0 and c.order_target == null and pl.lock: c.order_target = pl.lock
					if n % 40 == 0: M.order_move(randi() % c.data.moves.size())
					down = maxi(down, party.filter(func(b): return b.hp <= 0).size())
				var win: bool = int(P.rank) == k + 1; if T.on(): T.finish(false)
				_shut(); won += int(win); times.append(n / 20.0)
				print("   %s %+d  fight %d: %s after %.0f s, %d of %d fainted" % [name_, gap, i + 1, "won" if win else "lost", n / 20.0, down, party.size()]); await frames(45)
			print("   == %s, team %+d: %d of %d, %.0f to %.0f s" % [name_, gap, won, rounds, times.min(), times.max()])
	ok(true, "measured")

## The people maker: everybody builds, stands on the ground, is no heavier than allowed, wears nothing far from the
## body, and no layer underneath comes out through the one above it, at rest and moving.
func people() -> void:
	Folk.open(); var all := {}; all.merge(Folk.people.named)
	# sewn beside the game or on the spot, a body is the same; and only so many are kept
	for n: String in Folk.people.named.keys().slice(0, 4):
		var w := Folk.wear(Folk.recipe(n)); var there := false
		for i in 200:
			there = Folk.ready(n); if there: break
			OS.delay_msec(5)
		ok(there, n + " is sewn beside the game"); var q := Folk._sew(w); var b := Folk.dress(w).surface_get_arrays(0)
		ok(b[Mesh.ARRAY_INDEX] == q[0][Mesh.ARRAY_INDEX] and b[Mesh.ARRAY_VERTEX].size() == q[0][Mesh.ARRAY_VERTEX].size(), n + " is the same body either way")
	var lands: Array = Folk.people.lands.keys()
	for i in 60: var land: String = lands[i % lands.size()]; all["%s:%d" % [land, i]] = Strangers.make(land, i)
	var bones: Array = Folk._head.bones; var most := [18500, 8500, 3800, 1800]; var worst := 0.0; var who := ""; var poses := [{}, {"leg0u": 0.6, "leg1u": -0.5, "leg0l": -0.3, "leg1l": -0.8, "arm0": -0.5, "arm1": 0.5}, {"leg0u": 1.1, "leg1u": 1.1, "leg0l": -1.4, "leg1l": -1.4, "arm0": 1.2, "arm1": 1.2, "arm0b": 0.8, "arm1b": 0.8}]
	for name: String in all:
		var r: Dictionary = all[name]; var p := Folk.make(r); var sk: Skeleton3D = p.get_node("Bones"); var mi: MeshInstance3D = sk.get_node("Body"); var wear: Array = Folk.wear(r); var bare: Array = wear.map(func(x: String) -> String: return x.get_slice(" ", 0))
		ok(bare.all(func(x: String) -> bool: return Folk._head.pieces.has(x)) and mi.mesh.get_surface_count() == 1, name + " builds from pieces that exist")
		ok(sk.get_bone_count() == bones.size() and bones.all(func(b: Array) -> bool: return sk.find_bone(b[0]) >= 0), name + " has all the bones")
		ok(p.scale.y >= 0.6 and p.scale.y <= 1.25, "%s is of a height people have (%.2f)" % [name, p.scale.y])
		var tris := [0, 0, 0, 0]; var kept := {}
		for q: String in bare:
			var piece: Dictionary = Folk.piece(q)
			for l in 4:
				var own: bool = l > 0 and piece.lod.size() >= l; var f := PackedInt32Array(); Folk._shift(piece.lod[l - 1] if own else piece.f, 0, f, Folk._hidden(piece, bare, l if own else 0)); tris[l] += f.size() / 3
				if l == 0: kept[q] = f
		for l in 4: ok(tris[l] <= most[l], "%s: %d triangles at level %d" % [name, tris[l], l])
		var far := 0.0; var low := 9.0; var high := -9.0; var what := ""
		for q: String in bare:
			var piece: Dictionary = Folk.piece(q)
			if not q.get_slice("_", 0) in ["top", "over", "wrap", "legs", "shoes", "hat", "belt", "sash", "scarf", "gloves", "bracers", "hose", "wraps", "pouches"]: continue
			for i: int in piece.f:
				var d := _from_body(piece.v[i])
				if d > far: far = d; what = q
		ok(far <= 0.25, "%s: nothing worn stands further than a hand's span off (%s, %.2f)" % [name, what, far])
		# the joints as this person is built, at rest and in two poses
		for k in poses.size():
			sk.reset_bone_poses()
			for b: String in poses[k]: sk.set_bone_pose_rotation(sk.find_bone(b), Quaternion(Vector3.RIGHT, poses[k][b]))
			var xf := []
			for i in sk.get_bone_count(): xf.append(sk.get_bone_global_pose(i) * mi.skin.get_bind_pose(i))
			if k == 0:
				for q: String in bare:
					var piece: Dictionary = Folk.piece(q)
					for j in range(0, piece.f.size(), 7): var y := _skinned(piece, piece.f[j], xf).y; low = minf(low, y); high = maxf(high, y)
				ok(low > -0.04 and low < 0.05, "%s stands on the ground (%.3f)" % [name, low]); ok(high * p.scale.y > 1.0 and high * p.scale.y < 2.3, "%s is between a child and a tall man (%.2f m)" % [name, high * p.scale.y])
			var out := 0; var seen := 0
			for lower: String in kept:
				var piece: Dictionary = Folk.piece(lower); var f: PackedInt32Array = kept[lower]
				for upper: String in bare:
					if not piece.hid.has(upper) or upper.begins_with("hat_") or f.is_empty(): continue
					var up: Dictionary = Folk.piece(upper); var grid := {}; var tri := []
					for j in range(0, kept[upper].size(), 3):
						var a := _skinned(up, kept[upper][j], xf); var b := _skinned(up, kept[upper][j + 1], xf); var c := _skinned(up, kept[upper][j + 2], xf); var id := tri.size(); tri.append([a, b, c, (c - a).cross(b - a).normalized()])
						var from := (a.min(b).min(c) / 0.06).floor(); var to := (a.max(b).max(c) / 0.06).floor()
						for x in range(int(from.x), int(to.x) + 1): for y in range(int(from.y), int(to.y) + 1): for z in range(int(from.z), int(to.z) + 1):
							var key := Vector3i(x, y, z)
							if not grid.has(key): grid[key] = []
							grid[key].append(id)
					for j in range(0, f.size(), 3 * maxi(1, f.size() / 360)):      # about 120 faces of the lower one
						var a := _skinned(piece, f[j], xf); var b := _skinned(piece, f[j + 1], xf); var c := _skinned(piece, f[j + 2], xf); var at := (a + b + c) / 3.0; var n := (c - a).cross(b - a).normalized(); seen += 1
						for end: Vector3 in [at, at - n * 0.02]:
							var hit := false
							for id: int in grid.get(Vector3i((end / 0.06).floor()), []):
								var t: Array = tri[id]
								if n.dot(t[3]) > 0.5 and Geometry3D.segment_intersects_triangle(at - n * 0.003, at - n * 0.02, t[0], t[1], t[2]) != null: hit = true; break
							if hit: out += 1; break
			var part := out / maxf(seen, 1.0)
			if part > worst: worst = part; who = "%s, pose %d" % [name, k]
			ok(part <= (0.05 if k == 0 else 0.12), "%s, pose %d: %d of %d faces underneath come through" % [name, k, out, seen])
		p.free()
	print("  most through: %.1f %% (%s)" % [worst * 100.0, who])
func _skinned(piece: Dictionary, i: int, xf: Array) -> Vector3:
	var v: Vector3 = piece.v[i]; var o := Vector3.ZERO
	for k in 4:
		var w: float = piece.w[i * 4 + k]
		if w > 0.0: o += (xf[piece.b[i * 4 + k]] as Transform3D) * v * w
	return o
## How far a point of the standing figure lies from its skin: the bones as lines with flesh round them.
func _from_body(v: Vector3) -> float:
	var x := absf(v.x); var best := 9.0
	for s: Array in [[Vector3(0, 0.90, 0), Vector3(0, 1.36, 0), 0.13], [Vector3(0, 1.36, 0), Vector3(0, 1.64, 0), 0.12], [Vector3(0.03, 1.40, 0), Vector3(0.19, 1.345, 0), 0.06], [Vector3(0.19, 1.345, 0), Vector3(0.222, 1.10, 0.01), 0.048], [Vector3(0.222, 1.10, 0.01), Vector3(0.236, 0.80, -0.01), 0.04], [Vector3(0.09, 0.89, 0), Vector3(0.108, 0.49, -0.01), 0.085], [Vector3(0.108, 0.49, -0.01), Vector3(0.112, 0.10, 0.012), 0.06], [Vector3(0.112, 0.08, 0.012), Vector3(0.118, 0.03, -0.13), 0.04]]:
		var at := Geometry3D.get_closest_point_to_segment(Vector3(x, v.y, v.z), s[0], s[1]); best = minf(best, Vector3(x, v.y, v.z).distance_to(at) - float(s[2]))
	return best
