extends Node
## Player profile, clock, weather, inventory, quests and saving. The single source of truth for one Warden.

signal toast(text: String, color: Color)
signal inventory_changed
signal party_changed
signal quest_changed
signal leveled(what: String)
signal journal(event: String, target: String, amount: float, info: Dictionary)

const SAVE := "user://warden.json"
const DAY_SECONDS := 1500.0
var P := {}                  # the profile, plain data, saved as is
var world: Node = null       # set by World
var biome := "verdant_vale"
var altar := ""
var quality := 1             # 0 low, 1 medium, 2 high
var dirty := false
var testing := false         # the benchmark plays a borrowed journey: nothing is saved, the sharpness stays put
var _save_t := 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if OS.has_feature("mobile"): quality = first_quality(RenderingServer.get_video_adapter_name(), float(OS.get_memory_info().get("physical", 0)) / 1e9)
	journal.connect(_quest_event); apply_ui.call_deferred()
	if touch(): render_scale = [0.62, 0.8, 1.0][quality]; sharpen()
	new_profile("Warden", "")

# ---- phones: interface size, screen cut-outs, adaptive resolution ----
var render_scale := 1.0
var _cap := 1.0
var _slow := 0
var _fast := 0
var _was_scale := 1.0
var _was_fps := 0.0           # what the last step down in sharpness started from; 0 when none is on trial
var _leave := 0.0             # seconds during which the sharpness is left alone
var _fps_t := 0.0
func zoom() -> float: return clampf(float(P.settings.get("zoom", 3.4)), 2.6, 5.0)      # how far the lens stands from the Warden
func lefty() -> bool: return bool(P.settings.get("lefty", false))
func touch() -> bool: return DisplayServer.is_touchscreen_available() and DisplayServer.get_name() != "headless"
func ui_scale() -> float: return float(P.settings.get("ui", 1.3 if touch() else 1.0))
func apply_ui() -> void: get_window().content_scale_factor = ui_scale()
var test_edges := Vector4.ZERO      # a notch for the tests to play with
## Margins, in interface units, that keep controls clear of notches and bars: left, top, right, bottom.
func safe_edges() -> Vector4:
	if not OS.has_feature("mobile"): return test_edges
	var s := DisplayServer.get_display_safe_area(); var full := DisplayServer.screen_get_size(); var k := get_window().get_visible_rect().size.x / maxf(1.0, full.x)
	return Vector4(maxf(0, s.position.x), maxf(0, s.position.y), maxf(0, full.x - s.end.x), maxf(0, full.y - s.end.y)) * k
## The left and right of the same.
func safe_pad() -> Vector2:
	var e := safe_edges()
	return Vector2(e.x, e.z)
## Which detail a phone starts with. The number of cores says nothing: cheap phones have had eight for years. What counts is
## the chip that draws, and memory. Whoever knows better chooses in the settings.
static func first_quality(chip: String, gigabytes: float) -> int:
	var c := chip.to_lower(); var n := 0; var digits := RegEx.create_from_string("[0-9]+")
	if gigabytes > 0.0 and gigabytes < 4.2: return 0
	var family := digits.search(c.substr(c.find("adreno")) if "adreno" in c else (c.substr(c.find("-g")) if "mali-g" in c else ""))
	if family: n = int(family.get_string())
	if "adreno" in c: return 1 if n >= 630 and n != 702 or n >= 30 and n < 100 else 0      # new ones may carry a letter and two figures
	if "mali" in c: return 1 if n in [68, 76, 77, 78] or n >= 600 else 0
	if "immortalis" in c or "xclipse" in c or "apple" in c: return 1
	if "powervr" in c: return 0
	return 1 if gigabytes >= 7.0 else 0

## How many frames a second are wanted: 60 on a phone unless the settings say otherwise, on a computer as many as its screen shows.
func goal_fps() -> int: return int(P.settings.get("fps", 60 if touch() else 0)) if not P.is_empty() else 0
func set_quality(q: int) -> void:
	if q != quality and touch(): render_scale = [0.62, 0.8, 1.0][q]; sharpen()
	quality = q
func apply_fps() -> void: Engine.max_fps = goal_fps()

## From the first picture on: a picture at full size and a smaller one want every shader linked in two ways.
func sharpen() -> void:
	var v := get_tree().root
	if not testing and absf(v.scaling_3d_scale - render_scale) > 0.01: v.scaling_3d_scale = render_scale

## Holds that rate on slower devices by lowering the sharpness of the land, a step at a time. A step that wins nothing is
## taken back: then it is not the number of pixels that holds things up, and the picture need not suffer for it.
func adapt(dt: float) -> void:
	_fps_t += dt
	if _fps_t < 1.0 or world == null or testing or not touch(): return
	_fps_t = 0.0; steady(Engine.get_frames_per_second())
	sharpen()
func steady(f: float) -> void:
	var goal := float(goal_fps()); goal = minf(goal, 60.0) if goal > 0.0 else 60.0
	_leave = maxf(0.0, _leave - 1.0); _slow = _slow + 1 if f < goal * 0.88 else 0; _fast = _fast + 1 if f > goal * 0.96 else 0
	if f >= goal * 0.88: _was_fps = 0.0
	var least := 0.5 if f < 33.0 else maxf(0.5, float([0.62, 0.8, 1.0][quality]) - 0.2)
	if _slow >= 3:
		_slow = 0
		if _was_fps > 0.0 and f < _was_fps * 1.04: render_scale = _was_scale; _cap = _was_scale; _leave = 90.0
		_was_fps = 0.0
		if _leave <= 0.0 and render_scale > least + 0.01: _was_fps = f; _was_scale = render_scale; _cap = render_scale - 0.05; render_scale = maxf(least, render_scale - 0.1)
		elif f < 33.0 and world and world.meadow: world.meadow.thin()
	elif _fast >= 12 and render_scale < _cap: _fast = 0; _was_fps = 0.0; render_scale = minf(_cap, render_scale + 0.05)

func new_profile(n: String, starter: String) -> void:
	P = {"v": 1, "name": n, "look": "warden", "level": 1, "xp": 0, "hp": 100.0, "stamina": 100.0, "food": 100.0, "pos": [0.0, 0.0, 372.0], "home": [0.0, 372.0], "inv": {"stone_rough": 5, "sweet_berry": 4, "salve": 3},
		"party": [], "box": [], "active": 0, "seen": {}, "caught": {}, "fam": {}, "quests": {}, "done": [], "built": [], "found": [], "harvest": {}, "clock": 0.36, "day": 1, "hints": {}, "abundance": {}, "biomes": {"verdant_vale": true}, "stats": {"captures": 0, "wins": 0, "throws": 0, "walked": 0.0}, "camp_t": Time.get_unix_time_from_system(), "settings": {"sens": 1.0, "vol": 0.8}}
	if starter != "":
		var b := Rules.new_beast(starter, 5); b.bond = 30.0; P.party.append(b); P.seen[starter] = true; P.caught[starter] = 1

func has_save() -> bool: return FileAccess.file_exists(SAVE)
func save() -> void:
	if P.party.is_empty() or testing: return
	var t := SAVE + ".tmp"; var f := FileAccess.open(t, FileAccess.WRITE)
	if f == null: push_warning("cannot write save"); return
	var t0 := [P.clock, P.day]; var own := Net.own_time(); P.clock = own[0]; P.day = own[1]
	f.store_string(JSON.stringify(P)); f.close(); P.clock = t0[0]; P.day = t0[1]
	DirAccess.rename_absolute(ProjectSettings.globalize_path(t), ProjectSettings.globalize_path(SAVE)); dirty = false
func load_save() -> bool:
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE)) if has_save() else null
	if not v is Dictionary or not v.has("party"): return false
	new_profile(str(v.get("name", "Warden")), ""); var fresh := P; P = v
	var old: bool = not P.has("hints") and (int(P.get("level", 1)) > 1 or not P.get("done", []).is_empty())
	for k in fresh:
		var number := func(x): return x is float or x is int
		if not P.has(k) or typeof(P[k]) != typeof(fresh[k]) and not (number.call(P[k]) and number.call(fresh[k])): P[k] = fresh[k]      # missing, or of a kind nothing here could read
		elif fresh[k] is Dictionary and k in ["stats", "settings"]: for q in fresh[k]: if not P[k].has(q): P[k][q] = fresh[k][q]
	for i in P.inv.keys(): if not DB.items.has(i): P.inv.erase(i)
	for q in P.quests.keys(): if not DB.quest_by_id.has(q): P.quests.erase(q)
	var keep := func(b): return b is Dictionary and DB.beasts.has(b.get("id", ""))
	P.party = P.party.filter(keep); P.box = P.box.filter(keep); P.active = clampi(int(P.active), 0, maxi(0, P.party.size() - 1))
	if P.party.is_empty():      # nobody walks alone: the box, or a young Nubbin that followed
		P.party.append(P.box.pop_front() if not P.box.is_empty() else Rules.new_beast("nubbin", 5))
	for b in P.party + P.box: b["name"] = clean_name(str(b.get("name", ""))); Rules.settle_moves(b, false)
	if old: Guide.did_all()      # someone well on their way needs no first steps
	_camp_catch_up(); return true

func _exit_tree() -> void: Folk.finish()
func _notification(w: int) -> void:
	if w in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_WM_CLOSE_REQUEST] and world: save()

func _process(dt: float) -> void:
	if world == null: return
	if Net.is_authority() and not get_tree().paused: advance_clock(dt / DAY_SECONDS)
	_save_t += dt
	if _save_t > 45.0: _save_t = 0.0; save()
	_camp(dt)

func advance_clock(d: float) -> void:
	P.clock += d
	if P.clock >= 1.0: P.clock -= 1.0; P.day = int(P.day) + 1; _regrow()

# ---- clock and weather ----
func is_night() -> bool: return P.clock < 0.23 or P.clock > 0.80
func is_dusk() -> bool: return absf(P.clock - 0.25) < 0.045 or absf(P.clock - 0.78) < 0.045
func active_now(a: String) -> bool:
	match a:
		"day": return not is_night()
		"night": return is_night()
		"dawn_dusk": return is_dusk() or absf(P.clock - 0.27) < 0.09 or absf(P.clock - 0.76) < 0.09
	return true
## Weather is a pure function of place and time, so every peer agrees without syncing it.
var sworn := false         # in a rank trial: nobody is fed, nobody is healed
func forbidden() -> bool:
	if sworn: toast.emit("Rule four: no feeding and no healing during a trial", Color("#ffc0a0"))
	return sworn
var indoors := false       # under the ground: no weather comes there
var sky_test := ""         # tools only: holds one weather
func weather_in(b: String) -> String:
	if indoors: return "clear"
	if sky_test != "": return sky_test
	var w: Dictionary = DB.biomes[b].weather; var tot := 0.0
	for v in w.values(): tot += v
	var r := float(hash("%s/%d/%d" % [b, int(P.day), int(P.clock * 6.0)]) % 10000) / 10000.0 * tot
	if int(P.day) == 1 and b == "verdant_vale": return "clear"
	for k in w:
		r -= w[k]
		if r <= 0.0: return "clear" if k == "aurora" and not is_night() else k
	return "clear"
func world_state() -> Dictionary: return {"weather": weather_in(biome), "biome": biome, "night": is_night(), "dusk": is_dusk(), "altar": altar}

# ---- inventory ----
func count(i: String) -> int: return int(P.inv.get(i, 0))
func give(i: String, n := 1, quiet := false) -> void:
	P.inv[i] = count(i) + n; inventory_changed.emit()
	if not quiet: toast.emit("+%d %s" % [n, DB.item_name(i)], Color("#e8f4d8"))
	journal.emit("gather", i, n, {})
func take(i: String, n := 1) -> bool:
	if count(i) < n: return false
	P.inv[i] = count(i) - n
	if P.inv[i] <= 0: P.inv.erase(i)
	inventory_changed.emit(); return true
func can_pay(c: Dictionary) -> bool:
	for k in c: if count(k) < int(c[k]): return false
	return true
func pay(c: Dictionary) -> bool:
	if not can_pay(c): return false
	for k in c: take(k, int(c[k]))
	return true
func craft(i: String) -> bool:
	var it: Dictionary = DB.items[i]
	if it.recipe.is_empty() or not pay(it.recipe): return false
	var n := 2 if it.kind == "bondstone" and i == "stone_rough" else 1
	if it.station == "forge" and i == "ingot" and workers().any(func(b): return b.job == "kindling") and randf() < 0.35: n += 1; toast.emit("The fire ran hot: one more", Color("#ffd27a"))
	give(i, n); journal.emit("craft", i, n, {}); gain_xp(4 + int(it.recipe.size()) * 3); Sfx.play("craft"); return true

# ---- warden and beasts ----
func active_beast() -> Dictionary: return P.party[P.active] if P.party.size() > int(P.active) else {}
## first visit to a set piece: true once, then never again
func find_landmark(id: String) -> bool:
	var found: Array = P.get("found", [])
	if id in found or Landmarks.by_id(id).is_empty(): return false
	found.append(id); P["found"] = found; gain_xp(40); journal.emit("landmark", id, 1, {}); save(); return true
func gain_xp(n: int) -> void:
	P.xp += n
	while P.xp >= Rules.warden_xp_for(P.level) and P.level < Rules.MAX_LEVEL: P.xp -= Rules.warden_xp_for(P.level); P.level += 1; toast.emit("Warden level %d" % P.level, Color("#ffd86a")); leveled.emit("warden"); Sfx.play("level")
func max_hp() -> float: return 100.0 + (float(P.level) - 1.0) * 4.0
func gain_beast_xp(b: Dictionary, n: int) -> void:
	if b.is_empty() or b.level >= Rules.MAX_LEVEL: return
	b.xp += n
	while b.xp >= Rules.xp_for(b.level) and b.level < Rules.MAX_LEVEL:
		var ratio: float = b.hp / float(Rules.stat(b, "hp")); b.xp -= Rules.xp_for(b.level); b.level += 1; b.hp = ratio * Rules.stat(b, "hp")
		toast.emit("%s reached level %d" % [bname(b), b.level], Color("#9fe8ff")); leveled.emit("beast"); Sfx.play("level")
		for m in DB.beasts[b.id].moves:
			if int(m.level) == int(b.level) and not m.id in b.moves:
				if b.moves.size() < 4: b.moves.append(m.id)
				toast.emit("%s can now use %s" % [bname(b), DB.moves[m.id].name], Color("#ffe9a3"))
	party_changed.emit()
func add_bond(b: Dictionary, n: float) -> void:
	if b.is_empty(): return
	b.bond = clampf(b.bond + n, 0.0, 100.0); journal.emit("bond", b.id, 0, {"bond": b.bond})
const NAME_MAX := 14
## A name as typed or as sent by a stranger: printable, no markup, one to fourteen characters, or "".
static func clean_name(s: String) -> String:
	var out := ""
	for ch in s.left(64):
		var u := ch.unicode_at(0)
		if u < 32 or (u >= 127 and u < 160) or (u >= 0x200B and u <= 0x206F) or u == 0xFEFF or ch in "[]<>{}\\|": continue
		if ch == " " and (out == "" or out.ends_with(" ")): continue
		out += ch
	return out.lstrip("+ ").left(NAME_MAX).strip_edges()
## Gives a companion its own name; an empty one, or its kind's name, takes it back off.
func rename(b: Dictionary, s: String) -> void:
	var n := clean_name(s)
	b["name"] = "" if n == DB.beasts[b.id].name else n
	party_changed.emit(); save()
func bname(b: Dictionary) -> String: return b.name if b.get("name", "") != "" else DB.beasts[b.id].name
func see(id: String) -> void:
	if not P.seen.has(id): P.seen[id] = true; journal.emit("seen", id, 1, {}); toast.emit("New in the bestiary: %s" % DB.beasts[id].name, Rules.RARITY_COLOR[DB.beasts[id].rarity])
## A beast that was not caught: raised for the Warden, or given.
func welcome(b: Dictionary) -> void:
	see(b.id); P.caught[b.id] = int(P.caught.get(b.id, 0)) + 1
	if P.party.size() < 5: P.party.append(b)
	else: P.box.append(b)
	gain_xp(60); party_changed.emit(); save()
func capture(b: Dictionary) -> void:
	P.caught[b.id] = int(P.caught.get(b.id, 0)) + 1; P.stats.captures += 1; see(b.id)
	if not b.has("met"): b["met"] = biome     # remembered for the journal
	for q in P.party: q["witnessed"] = int(q.get("witnessed", 0)) + 1
	if P.party.size() < 5: P.party.append(b)
	else: P.box.append(b)
	# the first of its kind teaches the most
	var d: Dictionary = DB.beasts[b.id]; gain_xp(int(20 + d.capture.difficulty * 1.6 + b.level * 3) * (2 if int(P.caught[b.id]) == 1 else 1)); journal.emit("capture", b.id, 1, {}); party_changed.emit(); save()
func feed(b: Dictionary, i: String) -> bool:
	if DB.items[i].kind != "bait" or forbidden() or not take(i): return false
	var d: Dictionary = DB.beasts[b.id]; var fav: bool = i in d.likes; b.fed += 1
	if fav: b["fed_fav"] = int(b.get("fed_fav", 0)) + 1
	add_bond(b, 4.0 if fav else (-2.0 if i in d.dislikes else 1.2)); b.hp = minf(b.hp + Rules.stat(b, "hp") * 0.08, Rules.stat(b, "hp")) if b.hp > 0 else b.hp
	toast.emit("%s %s" % [bname(b), "loves it" if fav else ("spits it out" if i in d.dislikes else "eats it politely")], Color("#ffc0d8")); Sfx.play("eat", 1.1, -9); journal.emit("feed", b.id, 1, {}); party_changed.emit(); return true
func use_on(b: Dictionary, i: String) -> bool:
	if forbidden(): return false
	var it: Dictionary = DB.items[i]; var mx := float(Rules.stat(b, "hp"))
	if it.kind == "heal" and b.hp > 0 and b.hp < mx and take(i): b.hp = minf(mx, b.hp + it.power)
	elif it.kind == "revive" and b.hp <= 0 and take(i): b.hp = mx * it.power / 100.0
	elif it.kind == "cure" and can_cure(b) and take(i): var c := Traits.beside(); c.status.clear(); c.ward = 45.0; FXElements.boon(FX.one, c, "lumen", "heal")
	else: return false
	Sfx.play("heal"); party_changed.emit(); return true
## Only the companion that is out can ail, and only while it does is a tonic worth its bottle.
func can_cure(b: Dictionary) -> bool: var c := Traits.beside(); return c != null and c.data.uid == b.uid and c.status.keys().any(func(s): return s != "power")
## A companion that is wholly bonded and unhurt has nothing to gain from food,
## unless it still counts its favourite meals towards growing.
func wants_food(b: Dictionary, i: String) -> bool:
	var ev: Variant = DB.beasts[b.id].evolution
	if ev and str(ev.get("condition_id", "")) == "fed_favourite_15" and i in DB.beasts[b.id].likes and int(b.get("fed_fav", 0)) < 15: return true
	return b.bond < 100.0 or (b.hp > 0 and b.hp < Rules.stat(b, "hp"))
func can_use_self(i: String) -> bool:
	var it: Dictionary = DB.items[i]
	if it.kind == "heal": return P.hp < max_hp()
	return (it.kind == "food" or i == "sweet_berry") and (P.food < 99.0 or P.hp < max_hp())
func use_self(i: String) -> bool:
	var it: Dictionary = DB.items[i]
	if not can_use_self(i) or forbidden() or not take(i): return false
	if it.kind == "heal": P.hp = minf(max_hp(), P.hp + it.power)
	else: P.food = minf(100.0, P.food + (it.power if it.kind == "food" else 8.0)); P.hp = minf(max_hp(), P.hp + it.power * 0.4)
	Sfx.play("heal" if it.kind == "heal" else "eat", 1.0, -8); return true
func evolve(b: Dictionary) -> bool:
	var ev: Variant = DB.beasts[b.id].evolution
	if not ev: return false
	for c in Rules.evolution_checks(b, world_state(), P.inv): if not c[1]: return false
	if ev.item: take(ev.item)
	var r: float = b.hp / float(Rules.stat(b, "hp")); var old := bname(b); b.id = ev.to; b.hp = maxf(0.3, r) * Rules.stat(b, "hp"); Rules.settle_moves(b); P.caught[b.id] = int(P.caught.get(b.id, 0)) + 1; see(b.id); gain_xp(80); toast.emit("%s became %s" % [old, DB.beasts[b.id].name], Color("#ffe08a"))
	journal.emit("evolve", b.id, 1, {}); party_changed.emit(); save(); return true
func rest() -> void:
	P.hp = max_hp(); P.stamina = 100.0
	for b in P.party + P.box: b.hp = float(Rules.stat(b, "hp"))
	if is_night() and Net.is_authority(): advance_clock(fposmod(0.27 - P.clock, 1.0))
	party_changed.emit(); save()

# ---- camp work ----
const JOB_YIELD := {"lumbering": "wood", "mining": "stone", "gathering": "fibre", "planting": "sweet_berry", "watering": "sweet_berry", "crafting": "cloth", "medicine": "salve", "kindling": "ember_tuft", "generating": "static_wool", "cooling": "ice_shard", "hauling": "resin", "guarding": "beast_bone"}
const JOB_SECONDS := {"lumbering": 30, "mining": 34, "gathering": 24, "planting": 40, "watering": 50, "crafting": 240, "medicine": 300, "kindling": 260, "generating": 260, "cooling": 260, "hauling": 200, "guarding": 280}
func camp_slots() -> int:
	var n := 0
	for s in P.built: n += {"pen": 4, "tent": 1, "campfire": 1}.get(s.id, 0)
	return mini(n, 14)
func workers() -> Array: return P.box.filter(func(b): return b.job != "")
func assign(b: Dictionary, job: String) -> bool:
	if job != "" and b.job == "" and workers().size() >= camp_slots(): toast.emit("No room in camp. Build a pen or tent.", Color("#ffb0a0")); return false
	b.job = job
	if job != "": journal.emit("assign", b.id, 1, {})
	return true
func _camp(dt: float) -> void:
	var bed := 1.8 if has_built("planter") else 0.7; var fire := 1.5 if has_built("forge") else 1.0; var bench := 1.5 if has_built("workbench") else 1.0      # what stands in camp helps those who work at it
	for b in workers():
		b["prog"] = float(b.get("prog", 0.0)) + dt * float(DB.beasts[b.id].work.get(b.job, 1)) * {"planting": bed, "watering": bed, "kindling": fire, "crafting": bench}.get(b.job, 1.0) * (1.5 if DB.beasts[b.id].get("ability", {}).get("id", "") == "diligent" else 1.0) / float(JOB_SECONDS[b.job])
		if b.prog >= 1.0: var n := int(b.prog); b.prog -= n; P["store"] = P.get("store", {}); P.store[JOB_YIELD[b.job]] = int(P.store.get(JOB_YIELD[b.job], 0)) + n; if has_built("totem"): add_bond(b, 0.05 * n)
	P.camp_t = Time.get_unix_time_from_system()
func _camp_catch_up() -> void: var away := clampf(Time.get_unix_time_from_system() - float(P.camp_t), 0.0, 8.0 * 3600.0); _camp(away)
func collect_store() -> int:
	var n := 0
	for k in P.get("store", {}): n += int(P.store[k]); give(k, int(P.store[k]), true)
	P["store"] = {}; return n
func has_built(id: String) -> bool: return P.built.any(func(s): return s.id == id)
func _regrow() -> void:
	for k in P.harvest.keys(): var gone := int(P.day) - int(P.harvest[k]); if gone >= 2 or gone < 0: P.harvest.erase(k)      # below zero: felled in a friend's world, on a friend's calendar
	if world: world.refresh_props()

# ---- quests ----
func quest_available(q: Dictionary) -> bool: return not P.quests.has(q.id) and not q.id in P.done and (q.after == null or q.after in P.done) and int(P.level) + 3 >= int(q.level)
## What a running task still asks to be made ("craft") or raised ("build"), or "".
func wanted(kind: String) -> String:
	for q in DB.quests:
		if not P.quests.has(q.id): continue
		for i in q.steps.size():
			var s: Dictionary = q.steps[i]
			if int(P.quests[q.id].prog[i]) >= int(s.count): continue
			if s.type == kind: return s.target
			# goods to be handed over that are made at a bench are asked for too
			if kind == "craft" and s.type in ["gather", "offer"] and not DB.items.get(s.target, {}).get("recipe", {}).is_empty(): return s.target
	return ""
func quest_start(id: String) -> void:
	var q: Dictionary = DB.quest_by_id[id]; var pr := []
	for s in q.steps: pr.append(_already(s))
	P.quests[id] = {"prog": pr}; toast.emit("New task: " + q.name, Color("#ffe08a")); Sfx.play("toast", 0.9, -5); quest_changed.emit()
func _already(s: Dictionary) -> float:
	match s.type:
		"build": return minf(s.count, P.built.filter(func(b): return b.id == s.target).size())
		"seen": return minf(s.count, P.seen.size())
		"discover": return minf(s.count, P.biomes.size())
		"landmark": return 1.0 if s.target in P.get("found", []) else 0.0
		"secret": return 1.0 if s.target != "any" and Finds.state().has(s.target) else 0.0
		"craft": return 1.0 if DB.items.get(s.target, {}).get("kind", "") in ["tool", "gear"] and count(s.target) > 0 else 0.0
		"capture": if s.count >= 30: return minf(s.count, P.stats.captures)
		"bond": 
			var m := 0.0
			for b in P.party + P.box: m = maxf(m, b.bond)
			return minf(m, s.count)
	return 0.0
func quest_complete(id: String) -> bool:
	if not P.quests.has(id): return false
	var q: Dictionary = DB.quest_by_id[id]
	for i in q.steps.size(): if P.quests[id].prog[i] < q.steps[i].count: return false
	return true
func quest_turn_in(id: String) -> void:
	var q: Dictionary = DB.quest_by_id[id]; P.quests.erase(id); P.done.append(id); gain_xp(int(q.reward.xp))
	for k in q.reward.items: give(k, int(q.reward.items[k]))
	toast.emit("Task complete: " + q.name, Color("#ffe08a")); Sfx.play("quest"); quest_changed.emit(); save()
func matches(target: String, id: String) -> bool:
	if target == "any" or target == id: return true
	if not DB.beasts.has(id): return false
	var d: Dictionary = DB.beasts[id]; var kv := target.split(":")
	if kv.size() < 2: return false
	match kv[0]:
		"biome": return kv[1] in d.habitat.biomes
		"element": return kv[1] in d.elements
		"temper": return d.ecology.temperament == kv[1]
		"loco": return d.ecology.locomotion == kv[1] or (kv[1] == "flying" and d.ecology.locomotion == "hover")
	return false
func _quest_event(ev: String, target: String, amount: float, info: Dictionary) -> void:
	var ch := false
	for id in P.quests:
		var q: Dictionary = DB.quest_by_id[id]; var pr: Array = P.quests[id].prog
		for i in q.steps.size():
			var s: Dictionary = q.steps[i]
			if s.type != ev or pr[i] >= s.count or not matches(s.target, target): continue
			pr[i] = minf(s.count, maxf(pr[i], info.get("bond", 0.0)) if ev == "bond" else pr[i] + amount); ch = true
			if pr[i] >= s.count: toast.emit("Done: " + s.text, Color("#c8f0a0"))
	if ch: quest_changed.emit()
# ---- echoes ----
const ECHO_REST := 3      # days before a calmed echo stirs again
func echo_calmed(site: String) -> bool: return site in P.get("calmed", [])
func echo_stirs(site: String) -> bool: return echo_calmed(site) and int(P.day) - int(P.get("echo_day", {}).get(site, -99)) >= ECHO_REST
## The first time it is met at the strength of its chapter; woken again it matches the strongest of the party.
func echo_level(site: String) -> int:
	var lv := 24
	for q in quests_of("echo", site): lv = int(q.level) + 4
	if echo_calmed(site): for b in P.party: lv = maxi(lv, int(b.level) + 3)
	return clampi(lv, 12, Rules.MAX_LEVEL)
func quests_of(kind: String, target: String) -> Array: return DB.quests.filter(func(q): return q.steps.any(func(s): return s.type == kind and s.target == target))
func echo_rests(site: String) -> void:
	if not echo_calmed(site): P["calmed"] = P.get("calmed", []) + [site]
	var d: Dictionary = P.get("echo_day", {}); d[site] = int(P.day); P["echo_day"] = d
func offer_at_altar(site: String) -> bool:
	for id in P.quests:
		var q: Dictionary = DB.quest_by_id[id]; var here: bool = q.steps.any(func(s): return s.type == "reach" and s.target == site)
		for i in q.steps.size():
			var s: Dictionary = q.steps[i]
			if here and s.type == "offer" and P.quests[id].prog[i] < s.count and count(s.target) > 0:
				var n := mini(count(s.target), int(s.count - P.quests[id].prog[i])); take(s.target, n); P.quests[id].prog[i] += n; toast.emit("Offered %d %s" % [n, DB.item_name(s.target)], Color("#a0fff0")); Sfx.play("toast"); quest_changed.emit(); return true
	return false
