class_name FX extends Node3D
## Pooled combat visuals: bolts, rings, bursts, numbers, tethers.

static var one: FX
var _orb: Mesh
var _nums: Array[Label3D] = []
func _init() -> void: one = self
func _ready() -> void:
	if not Game.world.headless: _orb = Game.world.prop_mesh("orb")
func _glow(c: Color, a := 1.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(c, a); m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if a < 1.0: m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m
func number(p: Vector3, text: String, c: Color, big := false) -> void:
	if Game.world.headless: return
	var l := Label3D.new(); l.text = text; l.modulate = c; l.outline_size = 10; l.font_size = 60 if big else 42; l.pixel_size = 0.0075; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.no_depth_test = true; add_child(l); l.global_position = p + Vector3(randf_range(-.4, .4), 0, randf_range(-.4, .4))
	var t := create_tween().set_parallel(); t.tween_property(l, "position:y", l.position.y + 1.3, 0.9).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD); t.tween_property(l, "modulate:a", 0.0, 0.9).set_ease(Tween.EASE_IN); t.chain().tween_callback(l.queue_free)
func burst(p: Vector3, c: Color, n := 10, r := 1.4, up := 0.6) -> void:
	if Game.world.headless: return
	var q := CPUParticles3D.new(); q.mesh = _orb; q.material_override = _glow(c.lightened(0.2)); q.amount = n; q.lifetime = 0.65; q.one_shot = true; q.explosiveness = 0.95; q.direction = Vector3.UP; q.spread = 100.0; q.initial_velocity_min = r * 1.6; q.initial_velocity_max = r * 3.6; q.gravity = Vector3(0, -7.0 * (1.0 - up), 0); q.scale_amount_min = 0.35; q.scale_amount_max = 1.0
	var cv := Curve.new(); cv.add_point(Vector2(0, 1)); cv.add_point(Vector2(1, 0)); q.scale_amount_curve = cv; add_child(q); q.global_position = p; q.emitting = true; get_tree().create_timer(1.0).timeout.connect(q.queue_free)
func ring(p: Vector3, c: Color, r: float, t := 0.55) -> void:
	if Game.world.headless: return
	var m := MeshInstance3D.new(); var k := TorusMesh.new(); k.inner_radius = 0.86; k.outer_radius = 1.0; k.rings = 32; k.ring_segments = 6; m.mesh = k; m.material_override = _glow(c, 0.85); add_child(m); m.global_position = p + Vector3(0, 0.25, 0); m.scale = Vector3.ONE * 0.2
	var tw := create_tween().set_parallel(); tw.tween_property(m, "scale", Vector3(r, 1.6, r), t).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); tw.tween_property(m.material_override, "albedo_color:a", 0.0, t).set_ease(Tween.EASE_IN); tw.chain().tween_callback(m.queue_free)
func bolt(from: Vector3, target: Node3D, to: Vector3, c: Color, sz: float, done: Callable, spd := 24.0) -> void:
	var m := MeshInstance3D.new(); m.mesh = _orb; m.material_override = null if Game.world.headless else _glow(c.lightened(0.25)); add_child(m); m.global_position = from; m.scale = Vector3.ONE * sz; var T := maxf(0.08, from.distance_to(to) / spd); var st := {"e": to}; var ti := Combat._id(target)   # the target may vanish while the shot is in the air
	var tw := create_tween(); tw.tween_method(func(k: float):
		var aim := Combat._node(ti)
		if aim: st.e = aim.global_position + Vector3(0, 0.7, 0)
		m.global_position = from.lerp(st.e, k) + Vector3(0, sin(k * PI) * from.distance_to(st.e) * 0.05, 0); m.rotation.y += 0.4, 0.0, 1.0, T)
	tw.tween_callback(func(): burst(st.e, c, 8, 1.0); m.queue_free(); done.call())
