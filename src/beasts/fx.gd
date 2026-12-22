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
var _cap := 0
var _i := 0
var _rich := 1.0               # share of particles kept on simpler settings
var _shots: Array = []
var _later: Array = []         # [time, callable]
var _flash: OmniLight3D
var _flash_e := 0.0
var _has_ground := false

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
	if Game.quality > 0: _flash = OmniLight3D.new(); _flash.omni_range = 9.0; _flash.light_energy = 0.0; _flash.visible = false; add_child(_flash)

func _clear(m: MultiMesh, i: int) -> void: m.set_instance_transform(i, Transform3D(Basis(Vector3.ZERO, Vector3(0, 0, -99), Vector3(0.01, 0, 0)), Vector3.ZERO)); m.set_instance_color(i, Color.BLACK); m.set_instance_custom_data(i, Color.BLACK)
## One sprite. `add` 0 covers what is behind it, 1 only adds light. Negative drag speeds it up.
func put(sprite: int, p: Vector3, v: Vector3, life: float, s0: float, s1: float, c: Color, add := 0.0, grav := 0.0, drag := 0.0, spin := 0.0, stretch := 1.0, angle := 0.0, delay := 0.0) -> void:
	if not on: return
	var drape := sprite >= FLAT and sprite < ALONG and maxf(s0, s1) > 0.5 and p.y - maxf(Game.world.height_at(p.x, p.z), 0.0) < 0.45; var m := _gm if drape else _mm; var i := _gi if drape else _i
	m.set_instance_transform(i, Transform3D(Basis(v, Vector3(s0, s1, clock + delay), Vector3(life, grav, drag)), p)); m.set_instance_color(i, Color(c.r, c.g, c.b, add)); m.set_instance_custom_data(i, Color(sprite, spin, stretch, angle))
	if drape: _gi = (_gi + 1) % GROUND
	else: _i = (_i + 1) % _cap
func count(n: float) -> int: return maxi(1, int(ceil(n * _rich)))
func seen(p: Vector3, far := 95.0) -> bool:
	if not on: return false
	var c := get_viewport().get_camera_3d(); return c != null and c.global_position.distance_squared_to(p) < far * far
static func any_dir() -> Vector3: return Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)).normalized()
func after(secs: float, f: Callable) -> void: _later.append([clock + secs, f])

func _process(dt: float) -> void:
	clock += dt; shake = maxf(0.0, shake - dt * 1.9)
	if on:
		_mat.set_shader_parameter("now", clock); _gmat.set_shader_parameter("now", clock)
		if not _has_ground and Game.world._tex.has("height"): _has_ground = true; _gmat.set_shader_parameter("height_tex", Game.world._tex.height)
		if _flash and _flash.visible: _flash_e = maxf(0.0, _flash_e - dt * 9.0); _flash.light_energy = _flash_e; _flash.visible = _flash_e > 0.0
	if not _later.is_empty():
		for q in _later.duplicate(): if clock >= q[0]: _later.erase(q); if q[1].is_valid(): q[1].call()
	for s in _shots.duplicate(): _fly(s, dt)
	if clock > 3000.0 and _shots.is_empty() and _later.is_empty(): _rewind()
# Large clock values lose precision in the shader, so it starts over now and then.
func _rewind() -> void:
	clock = 1.0; if not on: return
	for i in _cap: _clear(_mm, i)
	for i in GROUND: _clear(_gm, i)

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
	var l := Label3D.new(); l.text = text; l.modulate = c; l.outline_modulate = Color(c.r * 0.16, c.g * 0.12, c.b * 0.20, 1.0); l.outline_size = 22; l.font_size = (88 if big else 60) if text.length() < 6 else 52; l.pixel_size = 0.0042 * k; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; l.render_priority = 5; l.outline_render_priority = 4; add_child(l)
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
## Rings that spread from whoever swims there.
func ripple(p: Vector3, sz: float) -> void:
	if not seen(p, 60.0): return
	var c := Color(0.10, 0.125, 0.135) * clampf(Game.world.env.ambient_light_color.v * 1.2, 0.35, 1.0); p.y = Game.world.pool_level(p.x, p.z) + 0.03
	put(FLAT + SHOCK, p, Vector3.ZERO, 1.3, sz * 0.5, sz * 1.9, c, 1.0, 0, 0, 0.2, 1.0, randf() * TAU); put(FLAT + SHOCK, p, Vector3.ZERO, 1.6, sz * 0.3, sz * 1.3, c * 0.8, 1.0, 0, 0, -0.2, 1.0, randf() * TAU, 0.2)
func splash(p: Vector3, sz := 0.6) -> void:
	if not seen(p, 70.0): return
	var c := Color("#d8f2ff"); p.y = Game.world.pool_level(p.x, p.z) + 0.02; put(FLAT + SHOCK, p, Vector3.ZERO, 0.9, sz * 0.4, sz * 2.2, c, 0.3, 0, 0, 0.3); put(FLAT + SHOCK, p, Vector3.ZERO, 1.2, sz * 0.2, sz * 1.5, c, 0.3, 0, 0, -0.3, 1.0, 1.0, 0.12)
	for i in count(8): var a := randf() * TAU; put(ALONG + DROP, p, Vector3(cos(a) * sz * 1.8, sz * randf_range(3.0, 5.5), sin(a) * sz * 1.8), 0.6, 0.07 * sqrt(sz), 0.03, c, 0.1, -11.0, 0.3, 0, 1.6)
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
