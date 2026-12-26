class_name FX extends Node3D
## All combat and world effects. Sprites live in one instanced mesh and animate on the graphics chip,
## so hundreds of them cost a single draw call. Recipes for the twelve elements are in fx_elements.gd.

enum {GLOW, FLAME, STAR, PUFF, DROP, SPLASH, LEAF, PETAL, BOLT, SHARD, CHUNK, BUBBLE, SHOCK, SLASH, JAWS, SWIRL, RUNE, SPIRAL, BEAM, WIND, BURST, CLAWS, CRACKS, HEART, PLUS, FLAKE, DOT, LINES, UP, SNORE, BUTTERFLY, DANGER}
const FACE := 0      # faces the camera
const FLAT := 32     # lies on the ground
const ALONG := 64    # stretched along its path
const RISE := 96     # stands on its birthplace
static var one: FX
var clock := 1.0
var on := false                # false on servers and in tests: nothing is drawn, but shots still land
var shake := 0.0               # 0..1, read by the camera
var _mm: MultiMesh
var _mat: ShaderMaterial
var _gmat: ShaderMaterial
var _gm: MultiMesh             # ground marks: small grids that drape over the terrain
var _gi := 0
const GROUND := 48
const PRINTS := 72
var _pm: MultiMesh            # footprints: their own ring, so they never push a warning off the ground
var _pmat: ShaderMaterial
var _pi := 0
var _foot := 1.0
var _cap := 0
var _i := 0
var _rich := 1.0               # share of particles kept on simpler settings
var _shots: Array = []
var _later: Array = []         # [time, callable]
var _flash: OmniLight3D
var _flash_e := 0.0
var _has_ground := false
var _rings: Array[MultiMeshInstance3D] = []      # the sprites, the ground marks and the footprints
var _till: Array[float] = [0.0, 0.0, 0.0]        # when the last sprite of each ring is over: an empty ring is not drawn

func _init() -> void: one = self
func _ready() -> void:
	on = not Game.world.headless
	if not on: return
	_cap = [420, 800, 1300][Game.quality]; _rich = [0.5, 0.8, 1.0][Game.quality]; _mat = ShaderMaterial.new(); _mat.shader = load("res://shaders/fx.gdshader"); _mat.set_shader_parameter("atlas", load("res://assets/fx/atlas.png")); _mat.render_priority = 2
	var q := QuadMesh.new(); q.size = Vector2(2, 2); _mm = MultiMesh.new(); _mm.transform_format = MultiMesh.TRANSFORM_3D; _mm.use_colors = true; _mm.use_custom_data = true; _mm.mesh = q; _mm.instance_count = _cap
	var m := MultiMeshInstance3D.new(); m.multimesh = _mm; m.material_override = _mat; m.custom_aabb = AABB(Vector3(-4000, -4000, -4000), Vector3(8000, 8000, 8000)); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
	for i in _cap: _clear(_mm, i)
	var pm := PlaneMesh.new(); pm.size = Vector2(2, 2); pm.subdivide_width = 9; pm.subdivide_depth = 9; _gm = MultiMesh.new(); _gm.transform_format = MultiMesh.TRANSFORM_3D; _gm.use_colors = true; _gm.use_custom_data = true; _gm.mesh = pm; _gm.instance_count = GROUND
	var gm := _mat.duplicate() as ShaderMaterial; gm.set_shader_parameter("drape", 1.0); gm.render_priority = 1; _gmat = gm
	var g := MultiMeshInstance3D.new(); g.multimesh = _gm; g.material_override = gm; g.custom_aabb = m.custom_aabb; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g)
	for i in GROUND: _clear(_gm, i)
	_pm = MultiMesh.new(); _pm.transform_format = MultiMesh.TRANSFORM_3D; _pm.use_colors = true; _pm.use_custom_data = true; var flat := PlaneMesh.new(); flat.size = Vector2(2, 2); flat.subdivide_width = 1; flat.subdivide_depth = 1; _pm.mesh = flat; _pm.instance_count = PRINTS
	_pmat = gm.duplicate() as ShaderMaterial; _pmat.set_shader_parameter("strength", 0.7); _pmat.render_priority = 0
	var fp := MultiMeshInstance3D.new(); fp.multimesh = _pm; fp.material_override = _pmat; fp.custom_aabb = m.custom_aabb; fp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(fp)
	for i in PRINTS: _clear(_pm, i)
	_rings = [m, g, fp]; _till = [clock + 0.05, clock + 0.05, clock + 0.05]      # drawn once at the start, so that the shaders are ready before the first fight
	if Game.quality > 0: _flash = OmniLight3D.new(); _flash.omni_range = 9.0; _flash.light_energy = 0.0; _flash.visible = false; add_child(_flash)

func _clear(m: MultiMesh, i: int) -> void: m.set_instance_transform(i, Transform3D(Basis(Vector3.ZERO, Vector3(0, 0, -99), Vector3(0.01, 0, 0)), Vector3.ZERO)); m.set_instance_color(i, Color.BLACK); m.set_instance_custom_data(i, Color.BLACK)
## One sprite. `add` 0 covers what is behind it, 1 only adds light. Negative drag speeds it up.
func put(sprite: int, p: Vector3, v: Vector3, life: float, s0: float, s1: float, c: Color, add := 0.0, grav := 0.0, drag := 0.0, spin := 0.0, stretch := 1.0, angle := 0.0, delay := 0.0) -> void:
	if not on: return
	var drape := sprite >= FLAT and sprite < ALONG and maxf(s0, s1) > 0.5 and p.y - maxf(Game.world.height_at(p.x, p.z), 0.0) < 0.45; var m := _gm if drape else _mm; var i := _gi if drape else _i
	m.set_instance_transform(i, Transform3D(Basis(v, Vector3(s0, s1, clock + delay), Vector3(life, grav, drag)), p)); m.set_instance_color(i, Color(c.r, c.g, c.b, add)); m.set_instance_custom_data(i, Color(sprite, spin, stretch, angle))
	_hold(1 if drape else 0, clock + delay + life)
	if drape: _gi = (_gi + 1) % GROUND
	else: _i = (_i + 1) % _cap
## Keeps a ring drawn until `until` at least.
func _hold(k: int, until: float) -> void:
	_till[k] = maxf(_till[k], until); _rings[k].visible = true
func count(n: float) -> int: return maxi(1, int(ceil(n * _rich)))
func seen(p: Vector3, far := 95.0) -> bool:
	if not on: return false
	var c := get_viewport().get_camera_3d(); return c != null and c.global_position.distance_squared_to(p) < far * far
static func any_dir() -> Vector3: return Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)).normalized()
func after(secs: float, f: Callable) -> void: _later.append([clock + secs, f])

func _process(dt: float) -> void:
	clock += dt; shake = maxf(0.0, shake - dt * 1.9)
	if on:
		_mat.set_shader_parameter("now", clock); _gmat.set_shader_parameter("now", clock); _pmat.set_shader_parameter("now", clock)
		if not _has_ground and Game.world._tex.has("height"): _has_ground = true; _gmat.set_shader_parameter("height_tex", Game.world._tex.height); _pmat.set_shader_parameter("height_tex", Game.world._tex.height)
		for k in 3: if _rings[k].visible and clock >= _till[k]: _rings[k].visible = false
		if _flash and _flash.visible: _flash_e = maxf(0.0, _flash_e - dt * 9.0); _flash.light_energy = _flash_e; _flash.visible = _flash_e > 0.0
	if not _later.is_empty():
		for q in _later.duplicate(): if clock >= q[0]: _later.erase(q); if q[1].is_valid(): q[1].call()
	for s in _shots.duplicate(): _fly(s, dt)
	if on: _sprint_trail(dt)
	if clock > 3000.0 and _shots.is_empty() and _later.is_empty(): _rewind()
# Large clock values lose precision in the shader, so it starts over now and then.
func _rewind() -> void:
	clock = 1.0; if not on: return
	_till = [0.0, 0.0, 0.0]
	for i in _cap: _clear(_mm, i)
	for i in GROUND: _clear(_gm, i)
	for i in PRINTS: _clear(_pm, i)

## Camera trembles less the further away it happens.
func quake(p: Vector3, power: float) -> void:
	if not on or not Game.P.get("shake", true): return
	var c := get_viewport().get_camera_3d(); if c: shake = clampf(maxf(shake, power * clampf(1.25 - c.global_position.distance_to(p) / 34.0, 0.0, 1.0)), 0.0, 1.0)
func light(p: Vector3, c: Color, e := 2.5) -> void:
	if _flash == null: return
	_flash.global_position = p + Vector3(0, 0.6, 0); _flash.light_color = c; _flash_e = e * (1.6 if Game.is_night() else 0.8); _flash.visible = true

# ---- numbers ----
# Numbers never pile up: each takes the next free place around its beast, and ticks of the same kind
# add up in the one already showing.
var _nums: Array = []        # {l, p, t, slot, sum, col, tw}
## A word in the air over somebody, always turned to the lens.
static func word(text: String, c: Color, size: int, k: float) -> Label3D:
	var l := Label3D.new(); l.text = text; l.modulate = c; l.outline_modulate = Color(c.r * 0.16, c.g * 0.12, c.b * 0.20, 1.0); l.outline_size = 22; l.font_size = size; l.pixel_size = k
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.render_priority = 5; l.outline_render_priority = 4; return l
func number(p: Vector3, text: String, c: Color, big := false) -> void:
	if not seen(p, 70.0): return
	var now := Time.get_ticks_msec()
	_nums = _nums.filter(func(q): return is_instance_valid(q.l) and now - q.t < 1100)
	var cam := get_viewport().get_camera_3d(); var k := clampf(cam.global_position.distance_to(p) / 7.0, 0.9, 4.0) * Game.ui_scale()
	var tick := text.is_valid_int()
	var taken := {}
	for q in _nums:
		if q.p.distance_to(p) > 2.2: continue
		if tick and q.sum > 0 and q.col == c and now - q.t < 450:
			q.sum += int(text); q.l.text = str(q.sum); q.l.scale = Vector3.ONE * 1.3
			q.l.create_tween().tween_property(q.l, "scale", Vector3.ONE, 0.14)
			return
		if now - q.t < 800: taken[q.slot] = true
	var slot := 0
	while taken.has(slot): slot += 1
	var l := word(text, c, (88 if big else 60) if text.length() < 6 else 52, 0.0042 * k); add_child(l)
	# middle first, then right, left, and a row higher
	var side: Vector3 = cam.global_basis.x * [0.0, 0.8, -0.8][slot % 3] * minf(k, 2.0)
	var lift := Vector3(0, ((slot / 3) % 3) * 0.55 * minf(k, 2.0), 0)
	l.global_position = p + side * 0.6 + lift; l.scale = Vector3.ONE * 0.3
	_nums.append({"l": l, "p": p, "t": now, "slot": slot, "sum": int(text) if tick else 0, "col": c})
	var t := l.create_tween(); t.tween_property(l, "scale", Vector3.ONE * (1.45 if big else 1.2), 0.09).set_ease(Tween.EASE_OUT); t.tween_property(l, "scale", Vector3.ONE, 0.13)
	var m := l.create_tween().set_parallel(); m.tween_property(l, "global_position", l.global_position + Vector3(0, 0.95 * minf(k, 2.2), 0), 0.95).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); m.tween_property(l, "modulate:a", 0.0, 0.3).set_delay(0.62); m.tween_property(l, "outline_modulate:a", 0.0, 0.3).set_delay(0.62); m.chain().tween_callback(l.queue_free)

# ---- simple building blocks ----
func burst(p: Vector3, c: Color, n := 10, r := 1.4, up := 0.6) -> void:
	if not seen(p): return
	put(GLOW, p, Vector3.ZERO, 0.28, r * 0.5, r * 0.9, c, 0.7)
	for i in count(n): var d := any_dir(); put(STAR if i % 3 == 0 else DOT, p, (d + Vector3.UP * up * 0.6) * r * randf_range(1.6, 3.4), randf_range(0.4, 0.75), randf_range(0.10, 0.20) * sqrt(r), 0.02, c.lightened(randf() * 0.5), 0.35, -6.0 * (1.0 - up), 3.0, randf_range(-4, 4), 1.0, randf() * TAU)
func ring(p: Vector3, c: Color, r: float, t := 0.55) -> void:
	if not seen(p, 140.0): return
	put(FLAT + SHOCK, p + Vector3(0, 0.12, 0), Vector3.ZERO, t, r * 0.15, r * 1.12, c, 0.25, 0, 0, 0.6, 1.0, randf() * TAU); put(FLAT + SHOCK, p + Vector3(0, 0.10, 0), Vector3.ZERO, t * 1.25, r * 0.08, r * 0.8, c.lightened(0.4), 0.5, 0, 0, -0.8, 1.0, randf() * TAU, 0.05)
func dust(p: Vector3, c: Color, n := 3, sz := 0.3, out := 1.0) -> void:
	if not seen(p, 55.0): return
	for i in count(n): var a := randf() * TAU; put(PUFF, p + Vector3(cos(a), 0.15, sin(a)) * sz * 0.5, Vector3(cos(a) * out, randf_range(0.3, 0.9), sin(a) * out), randf_range(0.45, 0.8), sz * 0.5, sz * randf_range(1.0, 1.6), c, 0.0, -0.4, 3.0, randf_range(-1, 1), 1.0, randf() * TAU)
# ---- feet and ground ----
# What a foot throws up depends on what it lands on; wet ground gives drops and rings, never dust.
const SOILS := {"path": Color("#eeddb4"), "sand": Color("#e6c27c"), "snow": Color("#e8f1ff"), "ash": Color("#7a4e44"), "stone": Color("#aeaa9e"), "grass": Color("#c9d27a")}
## water, wet, path, sand, snow, ash, stone or grass
func ground_kind(p: Vector3) -> String:
	var W: World = Game.world
	if W.height_at(p.x, p.z) < W.pool_level(p.x, p.z) - 0.05: return "water"
	var b := W.biome_at(p.x, p.z)
	if W.weather in ["rain", "storm"] or W._wet > 0.35 or b == "gloomfen": return "wet"
	if b == "frostveil": return "snow"
	if b == "sunscar_dunes" or (b == "sunken_coast" and p.y < 2.6): return "sand"
	if b == "cinderlands": return "ash"
	if W.normal_at(p.x, p.z).y < 0.76: return "stone"
	return "path" if W.trodden(p.x, p.z) > 0.4 else "grass"

## A heel strikes. `dir` is the way the walker goes, `run` 0 (a stroll) to 1, `size` 1 for the Warden,
## `pace` the ground speed in metres a second: a sprint leaves a fuller trail.
func step_puff(p: Vector3, dir: Vector3, run: float, size := 1.0, pace := 0.0) -> void:
	if not seen(p, 40.0): return
	var kind := ground_kind(p); var d := Vector3(dir.x, 0, dir.z).normalized()
	if kind == "water": splash(p, 0.3 * size); return
	if kind in ["sand", "snow"]: _print(p, d, size, kind)
	if run < 0.35: return
	if kind == "wet": _wet_step(p, size, 3); return
	var k := clampf((run - 0.35) / 0.65, 0.0, 1.0); var at := p - d * 0.16 * size; var spr := clampf((pace - 5.5) / 3.0, 0.0, 1.0)
	if kind == "grass": _blades(at, -d, count(2.0 + k + 3.0 * spr), size * (1.0 + 0.25 * spr), 1.0 + 0.35 * spr); return
	_puffs(at, d * (pace * 0.2 - 0.2), SOILS[kind], 1, (0.14 + 0.08 * k + 0.05 * spr) * size, 0.55)

## The trail of a sprint: one lingering puff to every stride of ground covered, for the Warden or a mount,
## so three or four hang behind at once, drifting off down the wind.
var _stride := 0.0
func _sprint_trail(dt: float) -> void:
	var W: World = Game.world
	if W.main == null or W.main.player == null: return
	var pl: Player = W.main.player
	if pl.speed_now < 5.7 or not pl.grounded or pl.swimming: _stride = 0.0; return
	_stride += pl.speed_now * dt
	var gap := 1.6 if pl.riding else 1.2
	if _stride < gap: return
	_stride = fmod(_stride, gap)
	var d := Vector3(pl.vel.x, 0, pl.vel.z).normalized(); var big := 1.9 if pl.riding else 1.0
	var p: Vector3 = pl.global_position - d * 0.4 * big + Vector3(-d.z, 0, d.x) * randf_range(-0.22, 0.22) * big
	var kind := ground_kind(p)
	_touch(p, d, kind)
	if kind == "water": splash(p, 0.3 * big)
	elif kind == "wet": _wet_step(p, big, 3)
	elif kind == "grass": _blades(p + Vector3(0, 0.25, 0), d * 5.0, count(5.0), 1.35 * big, 1.3)
	else: _puffs(p + Vector3(0, 0.08, 0), d * pl.speed_now * 0.8 + Vector3(0, 0.5, 0), SOILS[kind], 1, (0.22 if kind == "ash" else 0.3) * big, 0.68)

## The small signature of each land, stirred up by someone running through it.
var _near_tree := false
var _strides := 0
func _touch(p: Vector3, d: Vector3, kind: String) -> void:
	if kind in ["water", "wet"]: return
	var W: World = Game.world; var b := W.biome_at(p.x, p.z); _strides += 1
	if _strides % 3 == 1: _near_tree = W.props_around(p, 7.0).any(func(q): return q.type in ["oak", "birch", "willow", "giant", "pine", "stormpine", "snowpine", "mushtree"])
	var c := Color.WHITE
	match b:
		"verdant_vale", "mirror_lakes", "stormcrest": c = Color("#9cc24e").lerp(Color("#e8c65a"), randf())
		"whisperwood": c = Color("#8fae4a").lerp(Color("#d8913f"), randf())
		"frostveil":
			for i in count(5.0): put(DOT, p + any_dir() * 0.4 + Vector3(0, 0.3, 0), _whirl(d), randf_range(0.8, 1.5), 0.045, 0.025, Color.WHITE, 0.4, -1.6, 1.6)
			return
		"cinderlands":
			for i in count(2.0): put(GLOW, p + any_dir() * 0.3 + Vector3(0, 0.2, 0), _whirl(d), randf_range(0.8, 1.6), 0.09, 0.02, Color("#ff8a3a"), 0.9, 0.3, 1.2)
			return
		"hollow_deep":
			for i in count(2.0): put(GLOW, p + any_dir() * 0.4 + Vector3(0, 0.3, 0), _whirl(d) * 0.5, randf_range(1.4, 2.4), 0.11, 0.03, Color("#8a9dff") if randf() < 0.6 else Color("#ff8af0"), 0.95, 0.2, 1.0)
			return
		_: return
	# leaves lie under trees: a runner lifts them into a little whirl
	if _near_tree:
		for i in count(3.0): put(LEAF, p + Vector3(randf_range(-0.5, 0.5), 0.15, randf_range(-0.5, 0.5)), _whirl(d), randf_range(1.1, 1.9), 0.13, 0.10, c, 0.0, -1.4, 1.3, randf_range(-9, 9), 1.0, randf() * TAU, randf() * 0.1)
	# and stands of seed heads in the meadow let their seeds go
	elif kind == "grass" and b != "stormcrest" and posmod(hash(Vector2i(floori(p.x / 7.0), floori(p.z / 7.0))), 3) == 0:
		for i in count(5.0): put(DOT, p + Vector3(randf_range(-0.6, 0.6), randf_range(0.4, 0.8), randf_range(-0.6, 0.6)), Vector3(randfn(0, 0.3), randf_range(0.7, 1.5), randfn(0, 0.3)) + Wind.at(p) * 0.45, randf_range(2.4, 3.6), 0.04, 0.03, Color("#fffdf0"), 0.25, -0.22, 0.6)
## Up and round in the runner's wake, then off with the wind.
func _whirl(d: Vector3) -> Vector3:
	var side := Vector3(-d.z, 0, d.x) * (1.0 if randf() < 0.5 else -1.0)
	return d * randf_range(1.0, 3.0) + side * randf_range(0.6, 2.0) + Vector3(0, randf_range(1.6, 3.2), 0)

## Feet come down after a fall or a jump; `speed` is how fast, in metres a second.
func land_puff(p: Vector3, speed: float) -> void:
	if not seen(p, 55.0): return
	var kind := ground_kind(p); var s := clampf(absf(speed) / 9.0, 0.35, 1.6)
	if kind == "water": splash(p, 0.6 * s); return
	if kind == "wet": _wet_step(p, 1.0 + s, int(6 + s * 4)); return
	if kind in ["sand", "snow"]: for side in [-0.16, 0.16]: _print(p + Vector3(side, 0, 0), Vector3(0, 0, -1), 1.1, kind)
	if kind == "grass": _blades(p, Vector3.ZERO, count(5.0 + 6.0 * s), 1.15); return
	var n := count(5.0 + s * 4.0)
	for i in n:
		var a := (i + randf() * 0.6) * TAU / n; var out := Vector3(cos(a), 0, sin(a))
		_puffs(p + out * 0.22, out * (1.2 + s), SOILS[kind], 1, 0.11 + 0.07 * s, 0.55)

## Feet bite into the ground: setting off, stopping hard, turning sharply, diving aside. `dir` is the way
## the spray flies, `strength` 0..1.
func skid(p: Vector3, dir: Vector3, strength: float) -> void:
	if not seen(p, 55.0): return
	var kind := ground_kind(p); var d := Vector3(dir.x, 0, dir.z).normalized(); var s := clampf(strength, 0.2, 1.0)
	if kind == "water": splash(p, 0.4 + 0.4 * s); return
	if kind == "wet": _wet_step(p, 1.0 + s, int(5 + s * 5)); return
	if kind == "grass": _blades(p, d, count(4.0 + 7.0 * s), 1.1); return
	for i in count(3.0 + 5.0 * s):
		var fan := d.rotated(Vector3.UP, randf_range(-0.6, 0.6))
		_puffs(p + fan * randf_range(0.05, 0.45), fan * randf_range(1.0, 3.0) * (0.5 + s), SOILS[kind], 1, 0.10 + 0.10 * s * randf(), 0.55)
	if kind in ["path", "stone", "ash"]: for i in count(3.0 + 3.0 * s): put(CHUNK, p + Vector3(0, 0.06, 0), d * randf_range(1.0, 3.0) + Vector3(randfn(0, 0.5), randf_range(1.2, 2.6), randfn(0, 0.5)), 0.5, 0.035, 0.03, (SOILS[kind] as Color) * 0.7, 0.0, -12.0, 0.5, randf_range(-10, 10), 1.0, randf() * TAU)

func _puffs(p: Vector3, v: Vector3, c: Color, n: int, sz: float, life: float, delay := 0.0) -> void:
	var lit := c * clampf(Game.world.sun.light_energy * 1.25 + 0.12, 0.35, 1.05) if Game.world.sun else c
	for i in n:
		put(PUFF, p + Vector3(randf_range(-0.07, 0.07), sz * 0.45, randf_range(-0.07, 0.07)), v * randf_range(0.6, 1.2) + Vector3(0, randf_range(0.2, 0.6), 0) + Wind.at(p) * 0.45, life * randf_range(0.9, 1.15), sz * 0.7, sz * randf_range(1.5, 2.0), lit, 0.0, -0.25, 3.0, randf_range(-0.3, 0.3), 0.7, randf_range(-0.2, 0.2), delay + randf() * 0.04)
## Meadow gives no dust: a few blades jump, now and then a petal.
func _blades(p: Vector3, d: Vector3, n: int, size: float, hang := 1.0) -> void:
	var deep: bool = Game.world.biome_at(p.x, p.z) == "hollow_deep"      # its grass is blue-green and has no petals
	for i in n:
		var petal := not deep and randf() < 0.2
		var c: Color = [Color("#ffffff"), Color("#ffd9e6"), Color("#ffe27a")][randi() % 3] if petal else (Color("#2f7f92").lerp(Color("#66b4bc"), randf()) if deep else Color("#8fbf3e").lerp(Color("#e2dc7c"), randf()))
		put(PETAL if petal else LEAF, p + Vector3(randf_range(-0.15, 0.15), 0.12, randf_range(-0.15, 0.15)), d * randf_range(0.4, 1.6) + Vector3(randfn(0, 0.4), randf_range(1.0, 2.2), randfn(0, 0.4)), randf_range(0.5, 0.85) * hang, 0.085 * size, 0.055 * size, c, 0.0, -5.0, 1.6, randf_range(-8, 8), 1.0 if petal else 0.55, randf() * TAU)
func _wet_step(p: Vector3, size: float, drops: int) -> void:
	var c := Color("#d4ecfa"); put(FLAT + SHOCK, p + Vector3(0, 0.07, 0), Vector3.ZERO, 0.45, 0.06 * size, 0.17 * minf(size, 1.5), Color(0.085, 0.105, 0.125), 1.0)
	for i in count(drops): var a := randf() * TAU; put(ALONG + DROP, p + Vector3(0, 0.08, 0), Vector3(cos(a) * size * 0.9, randf_range(1.4, 2.6) * sqrt(size), sin(a) * size * 0.9), 0.38, 0.035 * size, 0.02, c, 0.15, -11.0, 0.3, 0, 1.7)
## A print that fades from the sand or the snow, left and right in turn.
func _print(p: Vector3, d: Vector3, size: float, kind: String) -> void:
	if not on or d == Vector3.ZERO: return
	_foot = -_foot; var at := p + Vector3(-d.z, 0, d.x) * 0.11 * size * _foot; at.y = Game.world.height_at(at.x, at.z) + 0.02
	var c := Color("#8ba2c8") if kind == "snow" else Color("#a8763f")
	var sz := 0.10 * size
	_pm.set_instance_transform(_pi, Transform3D(Basis(Vector3.ZERO, Vector3(sz, sz, clock), Vector3(16.0, 0, 0)), at)); _pm.set_instance_color(_pi, Color(c.r, c.g, c.b, 0.0)); _pm.set_instance_custom_data(_pi, Color(FLAT + DOT, 0.0, 1.7, atan2(-d.x, -d.z))); _hold(2, clock + 16.0); _pi = (_pi + 1) % PRINTS

## Rings that spread from whoever swims there.
func ripple(p: Vector3, sz: float) -> void:
	if not seen(p, 60.0): return
	var c := Color(0.062, 0.078, 0.085) * clampf(Game.world.env.ambient_light_color.v * 1.2, 0.35, 1.0); p.y = Game.world.pool_level(p.x, p.z) + 0.03
	put(FLAT + SHOCK, p, Vector3.ZERO, 1.3, sz * 0.5, sz * 1.9, c, 1.0, 0, 0, 0.2, 1.0, randf() * TAU); put(FLAT + SHOCK, p, Vector3.ZERO, 1.6, sz * 0.3, sz * 1.3, c * 0.8, 1.0, 0, 0, -0.2, 1.0, randf() * TAU, 0.2)
func splash(p: Vector3, sz := 0.6) -> void:
	if not seen(p, 70.0): return
	var c := Color("#d8f2ff"); p.y = Game.world.pool_level(p.x, p.z) + 0.02; put(FLAT + SHOCK, p, Vector3.ZERO, 0.9, sz * 0.4, sz * 2.2, c, 0.3, 0, 0, 0.3); put(FLAT + SHOCK, p, Vector3.ZERO, 1.2, sz * 0.2, sz * 1.5, c, 0.3, 0, 0, -0.3, 1.0, 1.0, 0.12)
	for i in count(8): var a := randf() * TAU; put(ALONG + DROP, p, Vector3(cos(a) * sz * 1.8, sz * randf_range(3.0, 5.5), sin(a) * sz * 1.8), 0.6, 0.07 * sqrt(sz), 0.03, c, 0.1, -11.0, 0.3, 0, 1.6)
## A swimmer's hand going in ahead, and the feet beating behind.
func stroke(p: Vector3, way: Vector3, side: float) -> void:
	if not seen(p, 50.0): return
	var c := Color("#e4f7ff"); p.y = Game.world.pool_level(p.x, p.z) + 0.03; var out := Vector3(way.z, 0, -way.x) * -side; var h := p + way * 0.95 + out * 0.24; var f := p - way * 0.95
	put(FLAT + SHOCK, h, Vector3.ZERO, 0.6, 0.06, 0.34, c * 0.9, 0.25, 0, 0, 0.3, 0.6, randf() * TAU)
	for i in count(5): put(ALONG + DROP, h, way * randf_range(0.4, 1.4) + out * randf_range(-0.5, 1.0) + Vector3(0, randf_range(0.9, 2.0), 0), 0.45, 0.035, 0.015, c, 0.1, -9.0, 0.3, 0, 1.6)
	for i in count(2): put(FLAT + PUFF, f + Vector3(randf_range(-0.2, 0.2), 0.0, randf_range(-0.2, 0.2)), Vector3.ZERO, randf_range(0.9, 1.4), 0.16, 0.42, Color(0.80, 0.93, 0.98), 0.0, 0, 0, randf_range(-0.3, 0.3), 0.55, randf() * TAU)
	for i in count(4): put(ALONG + DROP, f + out * randf_range(-0.2, 0.2), Vector3(randf_range(-0.6, 0.6), randf_range(1.0, 2.2), randf_range(-0.6, 0.6)) - way * 0.4, 0.5, 0.035, 0.015, c, 0.1, -9.0, 0.3, 0, 1.6)
## Chips and leaves when something is chopped, mined or picked.
func chips(p: Vector3, kind: String, away: Vector3) -> void:
	if not seen(p, 50.0): return
	var wood := kind == "wood"; var c := Color("#c8965a") if wood else Color("#b8b2a8")
	if kind == "leaf": for i in count(9): put(LEAF, p + any_dir() * 0.3, any_dir() * 1.6 + Vector3(0, 1.4, 0), randf_range(0.7, 1.3), 0.12, 0.09, Color("#7fb64a").lerp(Color("#c8dc70"), randf()), 0.0, -2.6, 2.2, randf_range(-6, 6), 1.0, randf() * TAU); return
	if not wood: put(STAR, p, Vector3.ZERO, 0.14, 0.45, 0.15, Color("#fff0b0"), 0.6, 0, 0, 0, 1, randf()); for i in count(5): put(ALONG + DOT, p, (away + any_dir() * 0.8).normalized() * randf_range(3, 6), 0.35, 0.03, 0.01, Color("#ffd870"), 0.6, -9.0, 1.0, 0, 3.0)
	for i in count(8): put(CHUNK, p, (away * 1.2 + any_dir() + Vector3.UP).normalized() * randf_range(1.8, 4.2), randf_range(0.5, 0.8), randf_range(0.05, 0.12), 0.04, c * randf_range(0.8, 1.1), 0.0, -12.0, 0.6, randf_range(-14, 14), 1.0, randf() * TAU)
	dust(p, c.lightened(0.4), 2, 0.3)
	if wood: for i in count(3): put(LEAF, p + Vector3(randf_range(-1.2, 1.2), randf_range(1.8, 3.0), randf_range(-1.2, 1.2)), Vector3(randf_range(-0.4, 0.4), -0.5, randf_range(-0.4, 0.4)), 2.0, 0.13, 0.10, Color("#86b84e"), 0.0, -0.5, 1.0, randf_range(-3, 3), 1.0, randf() * TAU, randf() * 0.2)

# ---- shots in flight ----
func bolt(from: Vector3, target: Node3D, to: Vector3, element: String, sz: float, done: Callable) -> void:
	var d := from.distance_to(to); var E: Dictionary = FXElements.SHOT[element]
	_shots.append({"a": from, "p": from, "b": to, "ti": Combat._id(target), "el": element, "sz": sz, "done": done, "k": 0.0, "T": maxf(0.10, d / float(E.speed)) if E.speed > 0.0 else 0.14, "arc": d * float(E.arc), "side": randf_range(-1, 1), "out": 0.0})
	if on: FXElements.muzzle(self, from, (to - from).normalized(), element, sz); if E.speed <= 0.0: FXElements.beam(self, from, to, element, sz)
func _fly(s: Dictionary, dt: float) -> void:
	var aim := Combat._node(s.ti); if aim: s.b = aim.mid() if aim is Beast else aim.global_position + Vector3(0, 1.1, 0)
	s.k = minf(1.0, s.k + dt / s.T); var was: Vector3 = s.p; s.p = (s.a as Vector3).lerp(s.b, s.k) + Vector3(0, sin(s.k * PI) * s.arc, 0)
	if on: FXElements.trail(self, s, was, dt)
	if s.k >= 1.0: _shots.erase(s); if (s.done as Callable).is_valid(): s.done.call()
