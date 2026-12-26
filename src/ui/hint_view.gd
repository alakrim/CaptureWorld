class_name HintView extends Control
## Watches what the new Warden does, rings the control that is wanted and sets a small tag beside it.

var hud: HUD
var main: Node
var device := "touch"          # touch, keys or pad: the tag shows the matching key
var looked := 0.0              # radians the view has been turned by hand
var current := ""
var at := Vector2.ZERO         # the control being rung
var _r := 30.0
var _walked := 0.0
var _ran := 0.0
var _pos := Vector3.INF
var _show := 0.0
var _t := 0.0
var _sig := ""
var _ask := 0.0
var _wanted := ""
var tag_box := Rect2()         # where the tag was last drawn
var _marks: Array = []         # [screen point, colour, metres] of where the first tasks are done

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	device = "touch" if Game.touch() else "keys"
	Game.journal.connect(_heard)

func _heard(ev: String, target: String, _n: float, _i: Dictionary) -> void:
	if ev == "gather" and target == "sweet_berry": Guide.did("berry")
	elif ev == "build" and target == "campfire": Guide.did("camp")
	elif ev == "craft": Guide.did("craft")
	elif ev == "capture": Guide.did("bond")

## What has been done is noted whether or not a hint was up: nobody is told what they already do.
func _watch(dt: float) -> void:
	var pl: Player = hud.pl
	if looked > 0.5: Guide.did("look")
	if _pos != Vector3.INF and pl.move_in != Vector2.ZERO:
		_walked += Vector2(pl.global_position.x - _pos.x, pl.global_position.z - _pos.z).length()
		if pl.sprint and pl.speed_now > 4.0: _ran += dt
	_pos = pl.global_position
	if _walked > 2.0: Guide.did("look")      # someone already on their way does not need the view explained over it
	if _walked > 4.0: Guide.did("move")
	if _ran > 0.7: Guide.did("run")
	if pl.roll > 0.0: Guide.did("dodge")
	if is_instance_valid(pl.lock) and pl.lock.winded > 0.0: Guide.did("chase")
	if pl.crouching and Game.world.eco.near(pl.global_position, 22.0).any(func(b): return b.kind == Beast.WILD): Guide.did("crouch")
	var c: Beast = pl.companion
	if c != null and is_instance_valid(c):
		if c.order_target != null: Guide.did("command")
		if c.order_move != "": Guide.did("skill")
	if main.menu.visible and main.menu.tab == "Map": Guide.did("map")

func _need() -> Dictionary:
	var pl: Player = hud.pl
	var c: Beast = pl.companion
	var out: bool = c != null and is_instance_valid(c)
	var near: Beast = null
	var reach := 16.0
	for b in Game.world.eco.near(pl.global_position, 22.0):
		if b.kind != Beast.WILD or b.dead: continue
		var d: float = b.global_position.distance_to(pl.global_position)
		if b.def.ecology.temperament in ["territorial", "apex"]: continue
		if d < reach: reach = d; near = b
	var locked: bool = pl.lock != null and is_instance_valid(pl.lock)
	var quests: Dictionary = Game.P.quests
	var village: Vector3 = Game.world.site_pos("hearthwall")
	var calm: bool = near != null and not hud._war and int(Game.P.stats.captures) == 0 and not (quests.is_empty() and Game.P.done.is_empty())      # the first friendship, once there is a task
	return {
		"look": true,
		"rest": main.worn_out() and hud.hint in ["Rest or cook", "Rest"],
		"weary": main.worn_out() and hud.hint != "Rest or cook" and pl.global_position.distance_to(main.nearest_fire()) > 6.0,      # beside it, the fire speaks for itself
		"move": Guide.done("look"),
		"call": Guide.done("move") and not out and not Game.active_beast().is_empty(),
		"talk": quests.is_empty() and Game.P.done.is_empty() and main._use.get("k", "") == "npc" and main._use.v.id == "npc_elder",
		"run": Guide.done("talk") and quests.has("m01") and not hud._war,
		"berry": hud.hint == "Pick berries",
		# only once the berries are in hand and the beast is where the player is looking
		"crouch": calm and not pl.crouching and reach > 5.0 and _ahead(near) and (Guide.done("berry") or not quests.has("m01")),
		"bait": calm and reach < 12.0 and Game.count(hud.bait_i) > 0,
		"command": hud._war and out and not locked and c.order_target == null,
		"skill": hud._war and out and c.order_target != null,
		"chase": locked and pl.lock.state == "flee" and pl.lock.hunted(),
		"dodge": CombatMarks.attackers(pl).any(func(b): return b.target == pl and b._cast > 0.0),
		"bond": locked and pl.lock.state != "flee" and pl.lock.global_position.distance_to(pl.global_position) < 19.0 and (pl.lock.hp_ratio() < 0.45 or pl.lock.asleep()) and Game.count(hud.stone) > 0,
		"camp": main.build_spot("campfire")[1] == "" and quests.has("m01") and quests.m01.prog[3] < 1 and Game.count("wood") >= int(DB.structures.campfire.cost.wood) and Game.count("stone") >= int(DB.structures.campfire.cost.get("stone", 0)),
		"craft": hud.hint == "Craft" and quests.has("m02"),
		"map": not quests.is_empty() and (not Game.P.done.is_empty() or not quests.has("m01") and pl.global_position.distance_to(village) > 130.0),      # not while someone waits to be spoken with
	}

func _ahead(b: Beast) -> bool:
	var cam := get_viewport().get_camera_3d()
	return b != null and cam != null and cam.is_position_in_frustum(b.global_position + Vector3(0, 0.6, 0))

## Where on the screen the hint belongs.
func _anchor(id: String) -> Array:
	var button := {"dodge": "dodge", "bond": "throw", "skill": "m0", "command": "lock", "call": "beast", "talk": "use", "crouch": "crouch",
		"bait": "bait", "berry": "use", "camp": "menu", "craft": "use", "map": "menu", "rest": "use", "weary": "beast"}
	if id == "look": return [Vector2(size.x * (0.34 if Game.lefty() else 0.66), size.y * 0.68), 24.0]      # low and small: the middle is for the land
	if id in ["move", "run", "chase"]: return [Vector2(size.x - 136 if Game.lefty() else 136.0, size.y - 122), 62.0]
	var k: String = button[id]
	if not hud.btns.has(k): return []
	if hud._b.has(k) and not hud._b[k].visible: return []
	var r: float = hud.btns[k].r
	return [hud.btns[k].pos, r + 4.0]

func refresh(dt: float) -> void:
	_watch(dt)
	_t += dt
	if not Guide.on() and Game.P.get("tour", false) and not Guide.done("call"): main._call_out()
	var had := not _marks.is_empty()
	_marks = _beacons()
	if had or not _marks.is_empty(): queue_redraw()
	var want := ""
	if not main.menu.visible and hud.is_visible_in_tree() and not hud.pl.busy and not hud.pl.downed:
		_ask -= dt
		if _ask <= 0.0 or _wanted != "" and Guide.done(_wanted): _ask = 0.15; _wanted = Guide.pick(_need()) if Guide.on() else ""
		want = _wanted
	else: _ask = 0.0; _wanted = ""
	if want != "":
		var a := _anchor(want)
		if a.is_empty(): want = ""
		else: at = a[0]; _r = a[1]
	if want != current:
		current = want
		_show = 0.0
		if want != "": Sfx.play("open", 1.4, -18.0)
	_show = move_toward(_show, 1.0 if current != "" else 0.0, dt * 5.5)
	if current != "" or _sig != "":
		queue_redraw()
		_sig = current

## Over the elder's head, or the bush to pick, until the first two tasks are done.
func _beacons() -> Array:
	var out := []
	if not Guide.on() or main.menu.visible or hud.pl.busy: return out
	if not main.worn_out() and (not Game.P.get("tour", false) or "m02" in Game.P.done or hud._war): return out
	var cam := get_viewport().get_camera_3d()
	if cam == null: return out
	for m in main.marks():
		var d: float = hud.pl.global_position.distance_to(m[0])
		var head: Vector3 = m[0] + Vector3(0, 2.6, 0)
		if d < 3.5 or d > 120.0 or cam.is_position_behind(head): continue
		var p := get_global_transform().affine_inverse() * cam.unproject_position(head)
		p = p.clamp(Vector2(40, 110), size - Vector2(40, 190))
		out.append([p, m[1], d])
	return out

func _draw() -> void:
	for m in _marks:
		var p: Vector2 = m[0] + Vector2(0, sin(_t * 2.6) * 4.0)
		UI.glow(self, p, 26, 26, Color(0, 0.04, 0.02, 0.5))
		UI.diamond(self, p, 11.0, m[1], UI.INK, 1.8)
		UI.diamond(self, p, 4.0, UI.INK)
		UI.text(self, p + Vector2(0, 28), "%d m" % int(m[2]), 13, UI.CREAM, 1, UI.bold())
	if current == "": return
	var row := Guide.row(current)
	var a := smoothstep(0.0, 1.0, _show)
	# a key or a stick is not a place on the screen: the tag stands alone, low in the middle
	var free: bool = device != "touch" and current in ["look", "move", "run", "chase"]
	var breath := 0.5 - 0.5 * cos(_t * 3.4)
	var ring := _r + 6.0 + breath * 6.0
	var wide: bool = current in ["talk", "berry", "craft", "rest"] and hud.btns.has("use")
	tag_box = Rect2()
	if wide:      # a long button is ringed along its own shape
		var around: Rect2 = (hud.btns.use.rect as Rect2).grow(breath * 4.0)
		var sb := StyleBoxFlat.new(); sb.draw_center = false; sb.set_corner_radius_all(int(around.size.y * 0.42)); sb.set_border_width_all(3); sb.border_color = Color(UI.BRASS.lightened(0.25), (0.95 - breath * 0.35) * a)
		draw_style_box(sb, around)
		ring = around.size.y * 0.5
	elif not free and current != "look":
		UI.glow(self, at, ring * 1.7, ring * 1.7, Color(UI.BRASS, 0.16 * a))
		UI.arc(self, at, ring, 0, TAU, Color(0, 0.05, 0.03, 0.55 * a), 5.0)
		UI.arc(self, at, ring, 0, TAU, Color(UI.BRASS.lightened(0.25), (0.95 - breath * 0.35) * a), 2.6)
	if wide:      # the button already says it: the ring is enough
		return
	var words := Guide.words(current, _beast())
	var key: String = "" if device == "touch" else row[3 if device == "keys" else 4]
	if key != "" and current == "look": words = "Look around"
	if key != "" and current in ["move", "run"]: words = "Walk" if current == "move" else "Hold to run"
	var f := UI.display()
	var kw := 0.0 if key == "" else UI.width(key, 14, UI.bold()) + 18.0
	var w := UI.width(words, 17, f) + 56.0 + kw
	var h := 36.0
	var p: Vector2                 # middle of the tag
	if free: p = Vector2(size.x * 0.5, size.y - 130.0)
	elif current in ["move", "run"]: p = at + Vector2((minf(w * 0.5, 160.0) - 20.0) * (-1.0 if Game.lefty() else 1.0), -128)
	elif current == "look": p = at + Vector2(0, -56)
	elif at.y < 110.0: p = Vector2(at.x - w * 0.5 - _r - 8.0, at.y + _r + 34.0)
	elif current in ["talk", "berry", "craft", "rest"]: p = at + Vector2(0, -68)
	else: p = Vector2(356.0 + w * 0.5 if Game.lefty() else size.x - 356.0 - w * 0.5, at.y)      # inward of the thumb's cluster, clear of its buttons
	p.x = clampf(p.x, w * 0.5 + 10.0, size.x - w * 0.5 - 10.0)
	p.y = clampf(p.y, h, size.y - h) + (1.0 - a) * 8.0
	var box := Rect2(p - Vector2(w, h) * 0.5, Vector2(w, h))
	# never over the Warden: the tag steps aside to the free side, and the finger's path goes with it
	var me := warden_box()
	if box.intersects(me):
		var right := me.end.x + 14.0
		var left := me.position.x - 14.0 - w
		var x := left if Game.lefty() else right
		if x < 10.0 or x + w > size.x - 10.0: x = right if Game.lefty() else left
		box.position.x = x
		p.x = box.get_center().x
		if current == "look": at.x = p.x
	# the view gesture has no button of its own, so its tag keeps off the others' too
	if current == "look":
		for k in hud._b:
			var other: Vector2 = hud.btns[k].pos
			var r: float = hud.btns[k].r
			if hud._b[k].visible and box.intersects(Rect2(other - Vector2(r, r), Vector2(r, r) * 2.0)):
				box.position.y = other.y - r - h - 8.0
				p.y = box.get_center().y
				at.y = p.y + 56.0
	tag_box = box
	# the reasons for a bonding are read at the same moment: the tag stands clear above them
	if hud._strip.visible and box.intersects(Rect2(hud._strip.position, hud._strip.size)): box.position.y = hud._strip.position.y - h - 8.0; p.y = box.get_center().y
	var from := Vector2(clampf(at.x, box.position.x, box.end.x), clampf(at.y, box.position.y, box.end.y))
	if not free and from.distance_to(at) > ring + 8.0:
		var to := at + (from - at).normalized() * (ring + 3.0)
		UI.line(self, from, to, Color(0, 0.05, 0.03, 0.5 * a), 4.0)
		UI.line(self, from, to, Color(UI.BRASS.lightened(0.2), 0.9 * a), 1.6)
	UI.glow(self, p + Vector2(0, 5), w * 0.66, 34.0, Color(0, 0.04, 0.02, 0.45 * a))
	UI.plate(self, box, Color(UI.PARCH, 0.96 * a), Color(UI.BRASS_DIM, a), 10.0)
	var ic := Vector2(box.position.x + 22.0, p.y)
	UI.diamond(self, ic, 14.0, Color(UI.INK, a), Color(UI.BRASS, a))
	UI.icon(self, row[1], ic, 18, Color(UI.CREAM, a), false)
	UI.text(self, Vector2(box.position.x + 42.0, p.y + 6.0), words, 17, Color(UI.INK, a), 0, f, false)
	if key != "":
		var chip := Rect2(box.end.x - kw - 6.0, p.y - 11.0, kw - 4.0, 22.0)
		UI.plate(self, chip, Color(UI.INK, 0.92 * a), Color(UI.BRASS, a), 4.0)
		UI.text(self, chip.get_center() + Vector2(0, 5), key, 14, Color(UI.CREAM, a), 1, UI.bold(), false)
	_finger(a, ring, breath)

## Where the Warden stands on the screen.
func warden_box() -> Rect2:
	var cam := get_viewport().get_camera_3d()
	var feet: Vector3 = hud.pl.global_position
	if cam == null or cam.is_position_behind(feet): return Rect2()
	var inv := get_global_transform().affine_inverse()
	var a := inv * cam.unproject_position(feet)
	var b := inv * cam.unproject_position(feet + Vector3(0, 1.9, 0))
	var tall := maxf(a.y - b.y, 40.0)
	return Rect2(b.x - tall * 0.3, b.y, tall * 0.6, tall)

## The ring, and the finger's path for the two gestures that have no button.
func _finger(a: float, ring: float, breath: float) -> void:
	if current == "look":
		UI.glow(self, at, ring * 1.7, ring * 1.7, Color(UI.BRASS, 0.16 * a))
		UI.arc(self, at, ring, 0, TAU, Color(0, 0.05, 0.03, 0.55 * a), 5.0)
		UI.arc(self, at, ring, 0, TAU, Color(UI.BRASS.lightened(0.25), (0.95 - breath * 0.35) * a), 2.6)
	if current == "look" and device == "touch":
		var x := sin(_t * 2.2) * 34.0
		UI.line(self, at + Vector2(-34, 0), at + Vector2(34, 0), Color(UI.CREAM, 0.3 * a), 2.0)
		UI.disc(self, at + Vector2(x, 0), 8.0, Color(UI.CREAM, 0.75 * a))
	elif current in ["move", "run"] and device == "touch":
		var up := fmod(_t * 0.9, 1.0) * (78.0 if current == "run" else 46.0)
		UI.disc(self, at - Vector2(0, up), 15.0, Color(UI.CREAM, 0.7 * a * (1.0 - fmod(_t * 0.9, 1.0) * 0.5)))

func _beast() -> String:
	var b := Game.active_beast()
	return "your beast" if b.is_empty() else Game.bname(b)
