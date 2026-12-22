extends "res://src/tools/play.gd"
## A fight at phone size, a picture every four frames: scenes/fightfilm.tscn -- outdir [capture]
var dir := ""
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); dir = a[0]; seed(7)
	Game.quality = 1; Game.render_scale = 0.8
	M = load("res://scenes/main.tscn").instantiate(); Game.new_profile("Aren", "ignis"); add_child(M); M.start(); await w(3)
	Game.P.settings["ui"] = float(OS.get_environment("UI")) if OS.has_environment("UI") else 1.3; Game.apply_ui()
	Game.P.settings["hints"] = false; Game.P.clock = 0.40; Game.P.weather = "clear"; Game.sky_test = "clear"
	var E = Game.world.eco; E.set_process(false); E.rng.seed = 7
	Game.P.party[0] = Rules.new_beast("ignis", 14); Game.P.party[0].bond = 60.0
	if a.size() > 1 and a[1] == "cover": await cover(); get_tree().quit(); return
	tp(95.0, 260.0, -0.7); for b in E.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: E.beasts.erase(b); b.queue_free()
	for id in DB.order: Game.P.seen[id] = true
	M.summon(); await w(30)
	var f := foe("flora_grazor", 14, 8.0, 1.0); f.yaw = M.player.cam_yaw + PI * 0.8; await w(3); M.player.set_lock(f); M.order_toggle()
	var c: Beast = M.player.companion
	if a.size() > 1 and a[1] == "mock": await mock(f, c)
	elif a.size() > 1:
		# the capture: a tired foe, the throw, and the ritual as it runs
		f.data.hp = f.max_hp() * 0.2; f.stagger = 30.0; Game.P.inv["stone_rough"] = 5; await w(20)
		M.throw_stone("stone_rough")
		for k in 24:
			await w(6); await snap(k)
			if M.hud.bonding and M.hud.bonding.phase == "pulse" and M.hud.bonding.ring <= Bonding.MARK + 0.06: M.hud.bonding.tap(); await w(2); await snap(100 + k)
			if not is_instance_valid(M.hud.bonding): break
	else:
		await w(40)
		for k in 36:
			if not is_instance_valid(f) or f.dead: break
			c.data.hp = c.max_hp(); f.data.hp = maxf(f.data.hp, f.max_hp() * 0.6)
			await w(4); await snap(k)
			print("beasts [0] %02d foe cast %.2f %s | ours cast %.2f %s | hp %.0f %.0f" % [k, f._cast, f.cast_move if f._cast > 0.0 else "-", c._cast, c.cast_move if c._cast > 0.0 else "-", f.data.hp, c.data.hp])
	get_tree().quit()
## The same moment through the game's lens and through proposed ones (nothing in player.gd is changed).
func mock(f: Beast, c: Beast) -> void:
	await w(50); c.data.hp = c.max_hp()
	var P := M.player; var cam := P.cam
	tall("now", f, c); await snap(0)
	P.set_process(false)
	var n := 1
	for v in [[50.0, 40.0, 18.0, 0.0], [20.0, 40.0, 18.0, 1.0]]:     # degrees off the line, field of view, dip, 1 = across the pair
		var wp := P.global_position; var mid := (c.global_position + f.global_position) * 0.5
		var axis := Vector3(f.global_position.x - wp.x, 0, f.global_position.z - wp.z).normalized()
		var span := Vector2(f.global_position.x - c.global_position.x, f.global_position.z - c.global_position.z).length() + f.model.radius() + c.model.radius()
		var look := wp.lerp(mid, 0.66) + Vector3(0, 1.0, 0)
		var back := (-axis).rotated(Vector3.UP, deg_to_rad(v[0]))
		if v[3] > 0.0:      # square to the two fighters, on the Warden's side, leaning v[0] degrees toward them
			var line := Vector3(f.global_position.x - c.global_position.x, 0, f.global_position.z - c.global_position.z).normalized(); var sq := line.cross(Vector3.UP)
			if sq.dot(wp - mid) < 0.0: sq = -sq
			var lean := sq.signed_angle_to((wp - mid).slide(Vector3.UP).normalized(), Vector3.UP); back = sq.rotated(Vector3.UP, clampf(lean, -deg_to_rad(v[0]), deg_to_rad(v[0]))); look = mid.lerp(wp, 0.3) + Vector3(0, 1.0, 0)
		var d := clampf(3.0 + 0.8 * span + f.model.crown() * 0.8, 5.0, 10.0)
		cam.fov = v[1]; cam.global_position = look + back * d * cos(deg_to_rad(v[2])) + Vector3(0, d * sin(deg_to_rad(v[2])), 0); cam.look_at(look)
		print("beasts [0] mock ", n, " dist %.1f span %.1f" % [d, span])
		tall("mock%d" % n, f, c); await w(1); cam.global_position = look + back * d * cos(deg_to_rad(v[2])) + Vector3(0, d * sin(deg_to_rad(v[2])), 0); cam.look_at(look); await snap(n); n += 1
func tall(name: String, f: Beast, c: Beast) -> void:
	var cam := M.player.cam; var out := ""
	for q in [[f.global_position, f.model.crown()], [c.global_position, c.model.crown()], [M.player.global_position, 1.75]]:
		out += " %.0f" % absf(cam.unproject_position(q[0]).y - cam.unproject_position(q[0] + Vector3(0, q[1], 0)).y) 
	print("beasts [0] ", name, " heights (foe, ours, warden) in ui units:", out, " of ", get_viewport().get_visible_rect().size.y)

func snap(k: int) -> void:
	var im := await grab(); im.save_jpg("%s/f%03d.jpg" % [dir, k], 0.92)

## What stands in front of the beasts: `outdir cover [place ...]`. Each place is fought through the game's
## own lens; every picture is measured (share of each beast's box under each piece of the HUD and under two
## thumbs of 90 screen pixels) and saved with the thumbs drawn in.
const PLACES := ["flat", "slope", "cliff", "backed", "gravemaul", "delvin"]
func cover() -> void:
	var a := OS.get_cmdline_user_args(); var E = Game.world.eco
	var places: Array = a.slice(2) if a.size() > 2 else PLACES
	for place in places:
		M.player.set_lock(null); for b in E.beasts.duplicate(): if is_instance_valid(b) and b.kind == Beast.WILD: E.beasts.erase(b); b.queue_free()
		var at: Array = [95.0, 260.0, -0.7]
		if place in ["slope", "cliff", "backed"]: at = find(place)
		tp(at[0], at[1], at[2]); for id in DB.order: Game.P.seen[id] = true
		M.summon(); await w(40)
		var id: String = place if DB.beasts.has(place) else "flora_grazor"
		var f := foe(id, 14, 8.0, 1.0); f.yaw = M.player.cam_yaw + PI * 0.8; await w(3); M.player.set_lock(f); M.order_toggle()
		if id == "delvin": f.add_status("root", 999.0)      # it would bolt, and then there is no duel to measure
		var c: Beast = M.player.companion; var worst := {}; var mean := {}; var tall_f := 0.0; var tall_c := 0.0; var off := 0; var walled := 0; var n := 0
		await w(100)
		for k in 8:
			if not is_instance_valid(f) or f.dead: break
			c.data.hp = c.max_hp(); f.data.hp = maxf(f.data.hp, f.max_hp() * 0.6); Game.P.hp = Game.max_hp()
			await w(8); var im := await grab(); n += 1
			var view := get_viewport().get_visible_rect().size; var px := view.y / float(im.get_height())
			var thumbs := [[Vector2(136, view.y - 122), 45.0 * px], [view - Vector2(20, 16) + Vector2(-150, -112), 45.0 * px]]
			var shapes := pieces(thumbs)
			for who in [["foe", f], ["ours", c]]:
				var box := screen_box(who[1]); if who[0] == "foe": tall_f += box.size.y / view.y
				else: tall_c += box.size.y / view.y
				if not Rect2(Vector2.ZERO, view).encloses(box): off += 1
				var mid: Vector3 = who[1].mid(); var eye := M.player.cam.global_position
				for j in range(2, 9): if Game.world.in_stone(eye.lerp(mid, j / 9.0), 0.1): walled += 1; break
				var under := {}
				for gx in 16:
					for gy in 16:
						var p := box.position + box.size * Vector2((gx + 0.5) / 16.0, (gy + 0.5) / 16.0)
						for s in shapes:
							if (s[1] is Rect2 and (s[1] as Rect2).has_point(p)) or (s[1] is Array and p.distance_to(s[1][0]) <= s[1][1]): under[s[0]] = under.get(s[0], {}); under[s[0]][Vector2i(gx, gy)] = true
				for key in under:
					var share: float = under[key].size() / 256.0; var label: String = who[0] + " under " + key
					worst[label] = maxf(worst.get(label, 0.0), share); mean[label] = mean.get(label, 0.0) + share
			var scale := 1.0 / px
			for t in thumbs:
				for i in 720: var q: Vector2 = (t[0] + Vector2.from_angle(i * TAU / 720.0) * t[1]) * scale; if q.x >= 1 and q.y >= 1 and q.x < im.get_width() - 1 and q.y < im.get_height() - 1: im.fill_rect(Rect2i(Vector2i(q), Vector2i(2, 2)), Color.WHITE)
			im.save_jpg("%s/%s_%d.jpg" % [dir, place, k], 0.9)
		var line := "beasts [0] %s: foe %.0f%% ours %.0f%% of screen height, off screen %d, behind stone %d, of %d" % [place, 100.0 * tall_f / maxi(n, 1), 100.0 * tall_c / maxi(n, 1), off, walled, n]
		line += " | place %d swing %.2f pull %.2f far %.1f, lens really %.1f" % [M.player._place, M.player.swing, M.player.pull, M.player._duel_far, M.player.cam.global_position.distance_to(M.player._duel_at)]
		var keys := worst.keys(); keys.sort_custom(func(x, y): return worst[x] > worst[y])
		for key in keys: if worst[key] >= 0.04: line += " | %s worst %.0f%% mean %.0f%%" % [key, 100.0 * worst[key], 100.0 * mean[key] / maxi(n, 1)]
		print(line)

func screen_box(b: Beast) -> Rect2:
	var cam := M.player.cam; var r: float = b.model.radius() * 0.85; var box := Rect2(cam.unproject_position(b.global_position), Vector2.ZERO)
	for p in [b.global_position + cam.global_basis.x * r, b.global_position - cam.global_basis.x * r, b.global_position + Vector3(0, b.model.crown(), 0), b.mid() + cam.global_basis.x * r, b.mid() - cam.global_basis.x * r]:
		box = box.expand(cam.unproject_position(p))
	return box

## [name, Rect2 or [centre, radius]] for everything the HUD has on screen.
func pieces(thumbs: Array) -> Array:
	var H: HUD = M.hud; var out: Array = []
	if H._plate.visible: out.append(["plate", Rect2(H._plate.position, H._plate.size)])
	if H._strip.visible: out.append(["strip", Rect2(H._strip.position, H._strip.size)])
	for r in H._fighting._taken.slice(1 if H._plate.visible else 0): out.append(["tag", r])
	for k in H._b:
		var b: HudButton = H._b[k]
		if b.visible and not b.st.get("off", false): out.append(["buttons", [b.position + b.size * 0.5, b.r]])
	out.append(["status", Rect2(14, 6, 260, 100)]); out.append(["compass", Rect2(H.size.x * 0.5 - 230, 6, 460, 50)])
	if H._toasts and H._toasts.visible:
		for t in H._toasts.get_children(): if t is Control: out.append(["toast", Rect2(t.position, t.size)])
	out.append(["left thumb", thumbs[0]]); out.append(["right thumb", thumbs[1]])
	return out

## A hillside, or open ground with a wall of stone at the Warden's back, looked for outward from the village.
func find(kind: String) -> Array:
	var W: World = Game.world
	for r in range(90, 900, 12):
		for k in 64:
			var q := Vector2.from_angle(k * TAU / 64.0) * r + Vector2(0, 360)
			var h := W.height_at(q.x, q.y)
			if h < 1.5 or W.biome_at(q.x, q.y) != "verdant_vale": continue
			for j in 8:
				var yaw := j * TAU / 8.0; var fwd := Vector2(-sin(yaw), -cos(yaw)); var ahead := q + fwd * 8.0
				var rise := W.height_at(ahead.x, ahead.y) - h; var side := Vector2(-fwd.y, fwd.x)
				var behind := q - fwd * 4.0
				if kind == "backed" and W.height_at(behind.x, behind.y) - h > 5.0 and absf(rise) < 0.8 and W.normal_at(q.x, q.y).y > 0.9 and absf(W.height_at(ahead.x, ahead.y) - h) < 0.8: print("beasts [0] backed at ", q, " yaw ", yaw); return [q.x, q.y, yaw]
				if kind == "slope" and rise > 2.2 and rise < 3.4 and W.normal_at(ahead.x, ahead.y).y > 0.82 and W.normal_at(q.x, q.y).y > 0.82: return [q.x, q.y, yaw]
				if kind == "cliff" and absf(rise) < 0.8 and W.normal_at(q.x, q.y).y > 0.9:
					# a face of stone a few paces to one side of the fight
					var stone := func(p: Vector2) -> bool: return W.in_stone(Vector3(p.x, h + 1.6, p.y), 0.1)
					if (stone.call(q + side * 5.0 + fwd * 3.0) or stone.call(q - side * 5.0 + fwd * 3.0)) and not stone.call(q) and not stone.call(q + fwd * 4.0) and not stone.call(q + fwd * 8.0) and not stone.call(q + fwd * 6.0 + side * 2.0) and not stone.call(q + fwd * 6.0 - side * 2.0): print("beasts [0] cliff at ", q, " yaw ", yaw); return [q.x, q.y, yaw]
	return [95.0, 260.0, -0.7]
