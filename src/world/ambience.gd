class_name Ambience extends Node3D
## The small life of the air around the Warden: pollen, falling leaves, fireflies, embers, spores, butterflies.

# region: [sprite, per second, height from, height to, drift, life, size, colour, light, spin, when]   when: "" always, "day", "night", "calm" clear days
static var AIR := {
	"verdant_vale": [[FX.DOT, 5.0, 0.3, 3.0, Vector3(0.35, 0.10, 0.15), 5.0, 0.035, Color("#fff3b8"), 0.5, 0.0, "day"], [FX.PETAL, 0.9, 1.5, 5.0, Vector3(1.1, -0.45, 0.4), 6.0, 0.07, Color("#ffd9e6"), 0.0, 2.0, "day"], [FX.GLOW, 11.0, 0.3, 2.4, Vector3(0.12, 0.10, 0.1), 4.2, 0.13, Color("#e8f77a"), 0.95, 0.0, "night"]],
	"whisperwood": [[FX.LEAF, 2.2, 3.0, 8.0, Vector3(0.6, -0.75, 0.3), 7.5, 0.11, Color("#8fae4a"), 0.0, 1.6, ""], [FX.DOT, 6.0, 0.3, 4.0, Vector3(0.1, 0.12, 0.08), 6.0, 0.04, Color("#d8ffb0"), 0.7, 0.0, ""], [FX.GLOW, 13.0, 0.3, 3.2, Vector3(0.1, 0.14, 0.1), 3.4, 0.11, Color("#9dffb0"), 0.95, 0.0, "night"]],
	"mirror_lakes": [[FX.DOT, 4.0, 0.3, 2.5, Vector3(0.3, 0.08, 0.1), 5.0, 0.035, Color("#f4ffd8"), 0.5, 0.0, "day"], [FX.STAR, 2.0, 0.1, 0.6, Vector3(0.0, 0.05, 0.0), 1.0, 0.09, Color("#ffffff"), 0.8, 1.0, "day"], [FX.GLOW, 10.0, 0.2, 1.8, Vector3(0.1, 0.1, 0.1), 3.0, 0.10, Color("#b8f0ff"), 0.95, 0.0, "night"]],
	"sunscar_dunes": [[FX.DOT, 9.0, 0.05, 1.2, Vector3(3.2, 0.15, 0.8), 2.2, 0.03, Color("#e8c888"), 0.1, 0.0, ""]],
	"gloomfen": [[FX.PUFF, 1.6, 0.1, 0.5, Vector3(0.3, 0.04, 0.1), 7.0, 1.7, Color("#a9b790"), 0.0, 0.12, ""], [FX.BUBBLE, 1.6, 0.0, 0.2, Vector3(0.0, 0.35, 0.0), 1.8, 0.09, Color("#b8d870"), 0.2, 0.0, ""], [FX.GLOW, 3.5, 0.5, 2.4, Vector3(0.2, 0.05, 0.2), 4.0, 0.20, Color("#9dffc8"), 0.95, 0.0, "night"]],
	"stormcrest": [[FX.LEAF, 0.9, 0.5, 3.0, Vector3(5.0, 0.4, 1.8), 2.4, 0.08, Color("#8f9f5a"), 0.0, 5.0, ""]],
	"frostveil": [[FX.FLAKE, 7.0, 1.5, 6.0, Vector3(0.6, -0.6, 0.2), 6.0, 0.05, Color("#ffffff"), 0.3, 0.8, ""], [FX.STAR, 5.0, 0.05, 2.0, Vector3(0.1, 0.0, 0.0), 0.9, 0.07, Color("#dff6ff"), 0.9, 1.0, ""]],
	"cinderlands": [[FX.GLOW, 8.0, 0.1, 2.5, Vector3(0.5, 0.9, 0.2), 3.0, 0.07, Color("#ff8a3a"), 0.9, 0.0, ""], [FX.DOT, 8.0, 1.0, 6.0, Vector3(0.5, -0.4, 0.2), 5.0, 0.04, Color("#5a4c4c"), 0.0, 0.0, ""]],
	"sunken_coast": [[FX.STAR, 3.0, 0.1, 0.8, Vector3(0.0, 0.04, 0.0), 1.0, 0.09, Color("#ffffff"), 0.8, 1.0, "day"], [FX.DOT, 4.0, 0.3, 2.5, Vector3(1.2, 0.05, 0.4), 3.6, 0.03, Color("#ffffff"), 0.4, 0.0, ""], [FX.GLOW, 4.0, 0.1, 1.2, Vector3(0.1, 0.1, 0.1), 3.0, 0.10, Color("#7ae8ff"), 0.95, 0.0, "night"]],
	"hollow_deep": [[FX.GLOW, 9.0, 0.1, 4.0, Vector3(0.06, 0.22, 0.05), 5.0, 0.09, Color("#8a9dff"), 0.95, 0.0, ""], [FX.GLOW, 5.0, 0.1, 3.0, Vector3(0.05, 0.16, 0.08), 5.0, 0.07, Color("#ff8af0"), 0.95, 0.0, ""], [FX.PUFF, 0.8, 0.1, 0.6, Vector3(0.2, 0.03, 0.1), 7.0, 1.8, Color("#4a4478"), 0.0, 0.1, ""]]}
const WINGS := {"verdant_vale": ["#ffffff", "#ffe27a", "#9ad0ff", "#ffb0c8"], "whisperwood": ["#b8a0ff", "#8ff0d0"], "mirror_lakes": ["#8fd0ff", "#ffffff", "#ffd98a"], "sunken_coast": ["#ffb070", "#ffffff"], "stormcrest": ["#ffffff"]}
var _due := {}
var _mm: MultiMesh
var _mi: MultiMeshInstance3D
var _fly: Array = []           # position, heading, target height, speed
const DRAGON := 4              # dragonflies share the butterflies' draw: the same wings, long and narrow
var _darts: Array = []         # position, where it hovers next, seconds until it moves on
var _reeds: Array = []
var _reed_t := 0.0
var _burst_t := 0.0
var _t := 0.0
var _mist: MultiMesh           # banks of mist in the low ground
var _mist_mat: ShaderMaterial
var _mist_t := 0.0
func _build_mist() -> void:
	if Game.quality == 0: return
	var q := QuadMesh.new(); q.size = Vector2(2, 2); _mist = MultiMesh.new(); _mist.transform_format = MultiMesh.TRANSFORM_3D; _mist.use_custom_data = true; _mist.mesh = q; _mist.instance_count = 127; _mist.visible_instance_count = 0
	_mist_mat = ShaderMaterial.new(); _mist_mat.shader = load("res://shaders/mist.gdshader"); _mist_mat.set_shader_parameter("noise_tex", Game.world._tex.noise); var m := MultiMeshInstance3D.new(); m.multimesh = _mist; m.material_override = _mist_mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 900, 8000)); add_child(m)
func _lay_mist(at: Vector3) -> void:
	var W: World = Game.world; var n := 0; var g := 84.0; var ci := int(floor(at.x / g)); var cj := int(floor(at.z / g))
	for j in range(cj - 5, cj + 6):
		for i in range(ci - 5, ci + 6):
			if n >= _mist.instance_count: break
			var h := hash(Vector2i(i, j)); var x := (i + 0.2 + (h % 97) / 160.0) * g; var z := (j + 0.2 + (h / 97 % 97) / 160.0) * g; var y := W.height_at(x, z); if y < -2.0: continue
			var round_ := (W.height_at(x - 70, z) + W.height_at(x + 70, z) + W.height_at(x, z - 70) + W.height_at(x, z + 70)) * 0.25; var low := clampf((round_ - y + 1.5) / 8.0, 0.0, 1.0); if low <= 0.05: continue
			var hi := 5.0 + low * 7.0; _mist.set_instance_transform(n, Transform3D(Basis(), Vector3(x, maxf(y, 0.0) + hi * 0.62, z))); _mist.set_instance_custom_data(n, Color(34.0 + h % 23, hi, 0.45 + low * 0.55, 0)); n += 1
	for d in [262.0, 385.0]:      # two standing banks lie between the swells of the valley the first meadow looks into
		for u in [-55.0, 0.0, 55.0]:
			if n >= _mist.instance_count: break
			var x: float = 95.0 + 0.644 * d + 0.765 * u; var z: float = 262.0 - 0.765 * d + 0.644 * u
			_mist.set_instance_transform(n, Transform3D(Basis(), Vector3(x, W.height_at(x, z) + 7.0, z))); _mist.set_instance_custom_data(n, Color(52.0, 12.0, 1.5, 0)); n += 1
	_mist.visible_instance_count = n
## When the wind gusts, loose snow lifts off the ridges about the Warden and trails away down it.
func _spindrift(dt: float, at: Vector3) -> void:
	_due[-1] = _due.get(-1, 0.0) + dt * 14.0
	while _due[-1] >= 1.0:
		_due[-1] -= 1.0; var W: World = Game.world; var p := at + Vector3(randf_range(-45, 45), 0, randf_range(-45, 45)); var air := Wind.at(p); if air.length() < 0.1: continue
		var d := air.normalized() * 7.0; p.y = W.height_at(p.x, p.z)
		if p.y - (W.height_at(p.x - d.x, p.z - d.z) + W.height_at(p.x + d.x, p.z + d.z)) * 0.5 < 0.9: continue      # only off a crest
		for k in 3: FX.one.put(FX.PUFF, p + Vector3(randf_range(-1, 1), 0.2 + k * 0.15, randf_range(-1, 1)), air * randf_range(0.9, 1.4) + Vector3(0, randf_range(0.3, 1.0), 0), randf_range(1.0, 1.8), 0.25, randf_range(1.2, 2.4), Color(1.0, 0.98, 0.96, 0.55), 0.35, 0.0, 0.0, randf_range(-0.3, 0.3), 1.0, randf() * TAU)
func _ready() -> void:
	_build_mist()
	var n: int = [6, 10, 16][Game.quality]; var pm := PlaneMesh.new(); pm.size = Vector2(0.26, 0.26); pm.subdivide_width = 1; _mm = MultiMesh.new(); _mm.transform_format = MultiMesh.TRANSFORM_3D; _mm.use_colors = true; _mm.use_custom_data = true; _mm.mesh = pm; _mm.instance_count = n + DRAGON
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/flutter.gdshader"); m.set_shader_parameter("atlas", load("res://assets/fx/atlas.png")); _mi = MultiMeshInstance3D.new(); _mi.multimesh = _mm; _mi.material_override = m; _mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _mi.custom_aabb = AABB(Vector3(-4000, -400, -4000), Vector3(8000, 900, 8000)); add_child(_mi)
	for i in DRAGON:
		_darts.append({"p": Vector3(0, -900, 0), "to": Vector3(0, -900, 0), "t": 0.0}); _mm.set_instance_transform(n + i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(0, -900, 0))); _mm.set_instance_color(n + i, Color("#2fd6c0") if i % 2 == 0 else Color("#4a86ff")); _mm.set_instance_custom_data(n + i, Color(1.0, randf(), 1.0, 0))
	for i in n: _fly.append({"p": Vector3(0, -900, 0), "a": randf() * TAU, "h": 1.0, "s": randf_range(1.0, 1.9), "w": randf()}); _mm.set_instance_color(i, Color.WHITE); _mm.set_instance_custom_data(i, Color(randf(), randf(), 0, 0))
func _process(dt: float) -> void:
	var F := FX.one; var W: World = Game.world; if not F.on or W.main == null or W.main.player == null: return
	if _mist:
		_mist_t -= dt; if _mist_t <= 0.0: _mist_t = 1.5; _lay_mist(W.main.player.global_position)
		var fc: Color = W.env.fog_light_color.lerp(Color.WHITE, 0.42 if not Game.is_night() else 0.06); _mist_mat.set_shader_parameter("tint", Vector3(fc.r, fc.g, fc.b)); var c: float = Game.P.clock; var dawn := clampf(1.0 - absf(c - 0.29) / 0.12, 0.0, 1.0); _mist_mat.set_shader_parameter("strength", {"fog": 0.85, "rain": 0.55, "sandstorm": 0.0}.get(W.weather, 0.40 + dawn * 0.35) as float)
	_smoke(dt)
	_t += dt; var pl: Player = W.main.player; var at := pl.global_position; var night: bool = Game.is_night(); var calm := W.weather in ["clear", "fog", "aurora"]; var rich: float = [0.35, 0.7, 1.0][Game.quality]
	if at.y > -0.8:
		for q in AIR.get(Game.biome, []):
			if q[10] == "day" and (night or not calm) or q[10] == "night" and not night: continue
			var k: int = q[0] * 100 + int(q[2] * 10); _due[k] = _due.get(k, 0.0) + dt * float(q[1]) * rich
			while _due[k] >= 1.0:
				_due[k] -= 1.0; var a := randf() * TAU; var r := sqrt(randf()) * 13.0 + 1.0; var p := at + Vector3(cos(a) * r, 0, sin(a) * r) - pl.cam.global_basis.z * 5.0; p.y = maxf(W.height_at(p.x, p.z), 0.0) + randf_range(q[2], q[3])
				# whatever floats rides the one wind: a gust carries it on, a lull lets it hang
				var v: Vector3 = q[4]
				if q[0] in [FX.PETAL, FX.LEAF, FX.FLAKE, FX.DOT, FX.PUFF]:
					var air := Wind.at(p); v = Vector3(0, v.y, 0) + air * {FX.PETAL: 0.55, FX.LEAF: 0.6, FX.FLAKE: 0.3, FX.DOT: 0.16, FX.PUFF: 0.08}[q[0]]
				var sz: float = q[6] * randf_range(0.7, 1.3); F.put(q[0], p, v + Vector3(randf_range(-0.2, 0.2), randf_range(-0.08, 0.08), randf_range(-0.2, 0.2)), q[5] * randf_range(0.8, 1.2), sz * (0.3 if q[0] == FX.PUFF else 1.0), sz, q[7], q[8], 0.0, 0.0, q[9] * randf_range(-1, 1), 1.0, randf() * TAU)
	if Game.biome == "frostveil": _spindrift(dt, at)
	# butterflies wander from flower to flower and scatter when someone runs through them
	var wings: Array = WINGS.get(Game.biome, []) if calm and not night else []; _mi.visible = calm and not night
	if _mi.visible:
		# someone running through the flowers puts up the butterflies that sat in them
		_burst_t -= dt
		if wings.is_empty(): for i in _fly.size(): _fly[i].p = Vector3(0, -900, 0); _mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), _fly[i].p))
		if not wings.is_empty() and _burst_t <= 0.0 and pl.speed_now > 5.3 and pl.grounded:
			_burst_t = randf_range(1.6, 3.0); var way := Vector3(pl.vel.x, 0, pl.vel.z).normalized()
			for j in mini(3, _fly.size()):
				var i := randi() % _fly.size(); var p: Vector3 = at + way * randf_range(1.5, 3.5) + Vector3(-way.z, 0, way.x) * randf_range(-1.4, 1.4); p.y = maxf(0.2, W.height_at(p.x, p.z)) + 0.35
				_fly[i].p = p; _fly[i].h = randf_range(1.8, 2.8); _fly[i].a = atan2(p.x - at.x, p.z - at.z) + randf_range(-0.6, 0.6); _mm.set_instance_color(i, Color(wings[randi() % wings.size()]))
		_dragonflies(dt, at, W)
		for i in (0 if wings.is_empty() else _fly.size()):
			var f: Dictionary = _fly[i]; var p: Vector3 = f.p; var d := Vector2(p.x - at.x, p.z - at.z).length()
			if d > 26.0 or p.y < -100.0: var a := randf() * TAU; var r := randf_range(6.0, 20.0); p = at + Vector3(cos(a) * r, 0, sin(a) * r); p.y = maxf(0.2, W.height_at(p.x, p.z)) + 1.0; _mm.set_instance_color(i, Color(wings[i % wings.size()]))
			f.a += (sin(_t * 1.7 + i * 2.1) + sin(_t * 3.1 + i)) * dt * 1.6; if randf() < dt * 0.25: f.h = randf_range(0.35, 1.9)
			var s: float = f.s; if d < 2.4 and pl.vel.length() > 2.0: s *= 2.6; f.h = 2.4; f.a = atan2(p.x - at.x, p.z - at.z)
			p += Vector3(sin(f.a), 0, cos(f.a)) * s * dt; var gy := maxf(0.1, W.height_at(p.x, p.z)); p.y += (gy + f.h + sin(_t * 5.0 + i) * 0.14 - p.y) * minf(1.0, dt * 1.6); f.p = p
			_mm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(-0.35, f.a + PI, 0)) * (0.75 + f.w * 0.5), p))

# Dragonflies stand in the air over the reeds, then flick to another spot.
func _dragonflies(dt: float, at: Vector3, W: World) -> void:
	_reed_t -= dt
	if _reed_t <= 0.0:
		_reed_t = 1.0; _reeds = W.props_around(at, 22.0).filter(func(q): return q.type == "reeds").map(func(q): return q.pos)
		_reeds.sort_custom(func(a, b): return a.distance_squared_to(at) < b.distance_squared_to(at))
	var base := _fly.size()
	for i in DRAGON:
		var f: Dictionary = _darts[i]; var p: Vector3 = f.p
		if _reeds.is_empty():
			if p.y > -800.0: f.p = Vector3(0, -900, 0); _mm.set_instance_transform(base + i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), f.p))
			continue
		f.t -= dt
		if f.t <= 0.0:      # stand in the air a while, then flick somewhere else
			f.t = randf_range(0.5, 1.6); var reed: Vector3 = _reeds[(i + randi() % 2) % mini(_reeds.size(), 4)]
			f.to = reed + Vector3(randf_range(-1.6, 1.6), 0, randf_range(-1.6, 1.6)); f.to.y = maxf(W.pool_level(reed.x, reed.z), reed.y) + randf_range(1.1, 2.0)
		if p.y < -800.0 or p.distance_to(f.to) > 30.0: p = f.to
		var go: Vector3 = f.to - p; p += go * minf(1.0, dt * 9.0); f.p = p
		if Vector2(go.x, go.z).length() > 0.25: f.head = Vector3(go.x, 0, go.z).normalized()
		# the flat of the wings is turned to whoever looks, or at this size only a line would be seen
		var up: Vector3 = ((W.main.player.cam.global_position - p).normalized() + Vector3(0, 0.6, 0)).normalized()
		var fwd: Vector3 = f.get("head", Vector3(cos(i * 1.7), 0, sin(i * 1.7))); fwd = (fwd - up * fwd.dot(up)).normalized()
		_mm.set_instance_transform(base + i, Transform3D(Basis(fwd.cross(up) * 2.5, up, -fwd * 2.7), p + Vector3(0, sin(_t * 9.0 + i) * 0.04, 0)))

# Chimneys and camp fires: a thin rope of smoke that leans with the wind, denser when supper is on.
var _sm := 0.0
func _smoke(dt: float) -> void:
	_sm += dt; if _sm < 0.34: return
	_sm = 0.0; var F := FX.one; var W: World = Game.world; var c: float = Game.P.clock; var meal := 1.0 if (c > 0.27 and c < 0.36) or (c > 0.70 and c < 0.90) else 0.45; var lit: Color = W.env.fog_light_color.lerp(Color("#f2f0ec"), 0.75 if not Game.is_night() else 0.18)
	for q in W.smoke: if randf() < meal and F.seen(q[0], 110.0): F.put(FX.PUFF, q[0] + Vector3(randf_range(-0.05, 0.05), 0, randf_range(-0.05, 0.05)), Wind.at(q[0]) * 0.34 + Vector3(randf() * 0.15, randf_range(0.75, 1.05), 0.0), randf_range(5.0, 7.0), 0.16, randf_range(0.75, 1.15), lit, 0.0, 0.03, 0.10, randf_range(-0.25, 0.25), 1.0, randf() * TAU)
	for p in W.eco.fires:
		if not F.seen(p, 60.0): continue
		if randf() < 0.55: F.put(FX.PUFF, p + Vector3(0, 1.75, 0), Wind.at(p) * 0.25 + Vector3(randf() * 0.15, randf_range(0.8, 1.1), 0.0), randf_range(3.0, 4.2), 0.10, randf_range(0.40, 0.60), lit, 0.0, 0.03, 0.12, randf_range(-0.3, 0.3), 1.0, randf() * TAU)
		if randf() < 0.8: F.put(FX.GLOW, p + Vector3(randf_range(-0.25, 0.25), 0.7, randf_range(-0.25, 0.25)), Vector3(randf_range(-0.25, 0.35), randf_range(1.0, 2.0), randf_range(-0.25, 0.25)), randf_range(0.9, 1.7), 0.06, 0.01, Color("#ffb050"), 0.95, 0.1, 0.4)
