class_name Arrival extends Control
## The first sight of the village: from high over the meadow down to the Warden's shoulder,
## ending exactly on the play camera. A tap skips it.

const SECS := 7.0
var main: Node
var t := 0.0
var cam: Camera3D
var _from := Vector3.ZERO
var _look := Vector3.ZERO
var _done := false

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_STOP
	var pl: Player = main.player
	pl.busy = true
	main.hud.visible = false
	cam = Camera3D.new()
	cam.near = 0.2
	cam.far = 2600.0
	main.add_child(cam)
	_from = Vector3(46, Game.world.height_at(46, 452) + 34.0, 452)
	_look = Vector3(-6, Game.world.height_at(0, 300) + 16.0, 250)
	cam.fov = 50
	cam.position = _from
	cam.look_at(_look)
	cam.make_current()
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.8)

func _process(dt: float) -> void:
	if _done: return
	t += dt
	var u := clampf(t / SECS, 0.0, 1.0)
	var k := u * u * u * (u * (u * 6.0 - 15.0) + 10.0)      # eases at both ends
	var end: Camera3D = main.player.cam
	var to := end.global_position
	var mid := Vector3(lerpf(_from.x, to.x, 0.5), _from.y * 0.72 + to.y * 0.28, to.z + 26.0)
	cam.global_position = _from.lerp(mid, k).lerp(mid.lerp(to, k), k)
	var ahead := to - end.global_basis.z * 60.0
	var look := _look.lerp(ahead, smoothstep(0.1, 0.92, u))
	var q := Basis.looking_at(look - cam.global_position).get_rotation_quaternion()
	cam.global_basis = Basis(q.slerp(end.global_basis.get_rotation_quaternion(), smoothstep(0.72, 1.0, u)))
	cam.fov = lerpf(50.0, end.fov, k)
	queue_redraw()
	if u >= 1.0: finish()

func _draw() -> void:
	var a := smoothstep(0.6, 1.6, t) * (1.0 - smoothstep(SECS - 1.8, SECS - 0.6, t))
	var at := Vector2(size.x * 0.5, size.y * 0.82)
	UI.glow(self, at, 300, 72, Color(0, 0.05, 0.03, 0.85 * a))
	UI.ribbon(self, at + Vector2(0, -6), 250, 70, Color(UI.INK, 0.72 * a), Color(UI.BRASS, 0.5 * a))
	UI.text(self, at + Vector2(0, -2), "Hearthwall", 40, Color(UI.CREAM, a), 1, UI.display())
	UI.rule(self, at + Vector2(0, 16), 110.0, Color(UI.BRASS, a))
	UI.glow(self, Vector2(size.x * 0.5, size.y - 25.0), 90, 22, Color(0, 0.05, 0.03, 0.6))
	UI.text(self, Vector2(size.x * 0.5, size.y - 20.0), "Tap to skip", 15, Color(UI.PARCH, 0.8 * (1.0 - smoothstep(SECS - 1.0, SECS, t))), 1, null)

func _gui_input(e: InputEvent) -> void:
	if (e is InputEventMouseButton or e is InputEventScreenTouch) and e.pressed:
		accept_event()
		finish()

func finish() -> void:
	if _done: return
	_done = true
	var pl: Player = main.player
	pl.cam.make_current()
	pl.busy = false
	main.hud.visible = true
	cam.queue_free()
	main.banner("Verdance")
	queue_free()
