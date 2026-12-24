class_name PhotoMode extends Control
## A picture of you and your beast. The HUD goes, a lens of its own circles the two, each strikes a
## pose, the hour can be turned for the picture alone, and the result is saved where it can be found.
## Closing puts back everything it touched.

const WARDEN := [["wave", "Wave"], ["kneel", "Kneel"], ["folded", "Arms folded"], ["point", "Point"]]
const BEAST := [["look", "Look here"], ["sit", "Sit"], ["proud", "Proud"], ["sleep", "Asleep"]]
const FRAMES := ["No frame", "Painted", "Postcard"]

var main: Node
var lens: Camera3D
var warden_pose := ""
var beast_pose := "look"
var frame := 0
var yaw := 0.0
var pitch := -0.08
var dist := 4.5
var saved := ""                # where the last picture went

var _was := {}                 # everything to put back
var _beast: Beast
var _aim := Vector3.ZERO
var _panel: Control
var _art: Control              # the frame, which is part of the picture
var _word: Label
var _hour: HSlider
var _poses := {}               # pose -> button
var _frame_btn: Button
var _weight := 0.0
var _t := 0.0
var _fingers := {}
var _busy_saving := false

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	theme = UI.theme()
	visible = false
	process_priority = 100      # poses are laid over what the Warden is already doing
	_art = Control.new()
	_art.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_art.mouse_filter = MOUSE_FILTER_IGNORE
	_art.draw.connect(_draw_frame)
	add_child(_art)

## Only when nobody fights and the Warden stands on solid ground with nothing else going on.
func can_open() -> bool:
	var pl: Player = main.player
	if visible or pl == null or main.hud == null or main.dialog.visible: return false
	if pl.downed or pl.riding or pl.climbing or pl.swimming or not pl.grounded: return false
	if main.hud.bonding != null and is_instance_valid(main.hud.bonding): return false
	return not _fighting()

func _fighting() -> bool:
	var pl: Player = main.player
	if pl.lock != null: return true
	for b in Game.world.eco.near(pl.global_position, 30.0):
		if is_instance_valid(b) and not b.dead and b.kind != Beast.COMPANION and b.state == "fight" and (b.target == pl or b.target == pl.companion): return true
	return false

func open() -> bool:
	if main.menu.visible: main.menu.toggle()
	if not can_open(): return false
	var pl: Player = main.player
	var hud: HUD = main.hud
	_was = {"busy": pl.busy, "hud": hud.visible, "cam": get_viewport().get_camera_3d(), "scale": get_viewport().scaling_3d_scale, "lod": get_viewport().mesh_lod_threshold}
	get_viewport().mesh_lod_threshold = 0.4      # everything in its finest shape for the picture
	pl.busy = true
	pl.move_in = Vector2.ZERO
	pl.sprint = false
	hud.visible = false
	if is_instance_valid(hud._toasts):
		_was.toasts = hud._toasts.visible
		hud._toasts.visible = false
	if is_instance_valid(hud._marks):
		_was.marks = hud._marks.visible
		hud._marks.visible = false
	_beast = pl.companion if pl.companion != null and is_instance_valid(pl.companion) and not pl.companion.dead else null
	_place_beast()
	var warden := pl.global_position
	_aim = warden + Vector3(0, 0.95, 0)
	dist = 3.0
	if _beast:
		_aim = (warden + _beast.global_position) * 0.5 + Vector3(0, clampf(_beast.model.crown() * 0.55, 0.85, 2.4), 0)
		dist = clampf(2.0 + _beast.model.radius() * 1.8 + _beast.model.crown() * 0.7, 3.0, 13.0)
	yaw = pl.yaw + PI
	pitch = -0.08
	lens = Camera3D.new()
	lens.fov = 42.0
	lens.near = 0.1
	lens.far = 2600.0
	main.player.get_parent().add_child(lens)
	_aim_lens()
	lens.make_current()
	warden_pose = ""
	beast_pose = "look"
	frame = 0
	saved = ""
	_weight = 0.0
	_fingers.clear()
	_build()
	visible = true
	Sfx.play("open", 1.0, -9)
	return true

func close() -> void:
	if not visible: return
	visible = false
	var pl: Player = main.player
	var hud: HUD = main.hud
	Game.world.hour = -1.0
	if _beast and is_instance_valid(_beast):
		var w: Dictionary = _was.beast
		_beast.process_mode = w.mode
		_beast.global_position = w.pos
		_beast.yaw = w.yaw
		_beast.model.rotation.y = w.yaw
		_beast.model.pose = w.pose
		_beast.model.look_yaw = w.look
		_beast.model.tilt = w.tilt
	_beast = null
	get_viewport().mesh_lod_threshold = _was.lod
	pl.busy = _was.busy
	hud.visible = _was.hud
	if is_instance_valid(hud._toasts) and _was.has("toasts"): hud._toasts.visible = _was.toasts
	if is_instance_valid(hud._marks) and _was.has("marks"): hud._marks.visible = _was.marks
	if is_instance_valid(_was.cam): _was.cam.make_current()
	lens.queue_free()
	lens = null
	if _panel:
		_panel.queue_free()
		_panel = null
	Sfx.play("close", 1.0, -9)

# The companion comes to stand at the Warden's side for the picture.
func _place_beast() -> void:
	if _beast == null: return
	var pl: Player = main.player
	_was.beast = {"mode": _beast.process_mode, "pos": _beast.global_position, "yaw": _beast.yaw, "pose": _beast.model.pose,
		"look": _beast.model.look_yaw, "tilt": _beast.model.tilt}
	_beast.process_mode = Node.PROCESS_MODE_DISABLED
	var W: World = Game.world
	var facing := Vector3(-sin(pl.yaw), 0, -cos(pl.yaw))
	var right := Basis(Vector3.UP, pl.yaw + PI).x
	var away := 0.75 + _beast.model.radius()
	var at := pl.global_position + right * away
	if absf(W.height_at(at.x, at.z) - pl.global_position.y) > 0.8: at = pl.global_position - right * away
	at.y = W.height_at(at.x, at.z)
	_beast.global_position = at
	_beast.yaw = pl.yaw + (0.35 if (at - pl.global_position).dot(right) > 0.0 else -0.35)
	_beast.model.rotation.y = _beast.yaw
	_beast.model.speed = 0.0
	_beast.model.tilt = Vector2.ZERO

func _aim_lens() -> void:
	var q := Basis.from_euler(Vector3(pitch, yaw, 0))
	var at := _aim + q.z * dist
	at.y = maxf(at.y, Game.world.height_at(at.x, at.z) + 0.3)
	lens.global_position = at
	lens.look_at(_aim)

func turn(by: float) -> void: yaw = wrapf(yaw + by, -PI, PI)
func tip(by: float) -> void: pitch = clampf(pitch + by, -0.9, 0.3)
func zoom(to: float) -> void: dist = clampf(to, 2.0, 16.0)

func set_warden(p: String) -> void:
	warden_pose = "" if p == warden_pose else p
	_weight = 0.0
	_marks()

func set_beast(p: String) -> void:
	beast_pose = "" if p == beast_pose else p
	_marks()

## The hour of the picture, 0..1 as the clock counts it. The world's own clock is left alone.
func set_hour(h: float) -> void: Game.world.hour = h

func next_frame() -> void:
	frame = (frame + 1) % FRAMES.size()
	if _frame_btn: _frame_btn.text = FRAMES[frame]
	_art.queue_redraw()

func _process(dt: float) -> void:
	if not visible: return
	if _fighting() or main.player.downed:
		close()
		Game.toast.emit("A fight! The picture can wait.", Color("#ffc0a0"))
		return
	_t += dt
	var stick := Vector2(FocusNav.axis(JOY_AXIS_RIGHT_X), FocusNav.axis(JOY_AXIS_RIGHT_Y))
	if stick.length() > 0.2:
		turn(-stick.x * dt * 2.0)
		tip(-stick.y * dt * 1.2)
	var near := maxf(0.0, FocusNav.axis(JOY_AXIS_TRIGGER_RIGHT)) - maxf(0.0, FocusNav.axis(JOY_AXIS_TRIGGER_LEFT))
	if absf(near) > 0.2: zoom(dist * (1.0 - near * dt))
	_aim_lens()
	_weight = move_toward(_weight, 1.0, dt * 4.0)
	_pose_warden(smoothstep(0.0, 1.0, _weight))
	_pose_beast(dt)

func _pose_beast(dt: float) -> void:
	if _beast == null or not is_instance_valid(_beast): return
	var m := _beast.model
	var sits: bool = m.body in BeastModel.SITTERS or m.id == "grimharn"
	var to := lens.global_position - _beast.global_position
	var at := clampf(wrapf(atan2(-to.x, -to.z) - _beast.yaw, -PI, PI), -1.0, 1.0)
	m.pose = {"sit": "sit", "proud": "alert", "sleep": "sleep"}.get(beast_pose, "idle")
	m.look_yaw = lerpf(m.look_yaw, at if beast_pose in ["look", "sit", "proud"] else 0.0, minf(1.0, dt * 6.0))
	# chest out for pride; what cannot sit sinks its hindquarters instead
	var lean := 0.16 if beast_pose == "proud" else (0.24 if beast_pose == "sit" and not sits else 0.0)
	m.tilt = m.tilt.lerp(Vector2(lean, 0.0), minf(1.0, dt * 6.0))
	m.animate(dt)

# Laid over the Warden's own standing still, bone by bone.
func _pose_warden(k: float) -> void:
	if warden_pose == "": return
	var pl: Player = main.player
	var arm := func(i: int, x: float, y: float, z: float, elbow: float):
		_turn_bone(pl, "arm%d" % i, Vector3(x, y, z), k)
		_turn_bone(pl, "arm%db" % i, Vector3(elbow, 0, 0), k)
	match warden_pose:
		"wave": arm.call(1, 0.35, 0.0, 2.45 + sin(_t * 7.0) * 0.2, 0.4)
		"point":
			arm.call(1, 1.6, 0.0, 0.25, 0.02)
			arm.call(0, -0.15, 0.0, -0.18, 0.5)
		"folded":
			arm.call(0, 0.32, -1.05, -0.05, 1.75)
			arm.call(1, 0.42, 1.05, 0.05, 1.65)
		"kneel":
			var root: int = pl._b.root
			pl.skel.set_bone_pose_position(root, pl.skel.get_bone_pose_position(root).lerp(pl._rest.root + Vector3(0, -0.40, 0), k))
			_turn_bone(pl, "leg1u", Vector3(1.5, 0, 0), k)
			_turn_bone(pl, "leg1l", Vector3(-1.5, 0, 0), k)
			_turn_bone(pl, "foot1", Vector3.ZERO, k)
			_turn_bone(pl, "leg0u", Vector3(0.05, 0, 0), k)
			_turn_bone(pl, "leg0l", Vector3(-1.65, 0, 0), k)
			_turn_bone(pl, "foot0", Vector3(0.45, 0, 0), k)
			arm.call(1, 0.75, 0.0, 0.1, 0.75)
			arm.call(0, 0.2, 0.0, -0.15, 0.5)

func _turn_bone(pl: Player, bone: String, to: Vector3, k: float) -> void:
	var i: int = pl._b[bone]
	pl.skel.set_bone_pose_rotation(i, pl.skel.get_bone_pose_rotation(i).slerp(Quaternion.from_euler(to), k))

# ---- the panel ----
func _build() -> void:
	_panel = Control.new()
	_panel.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_panel.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_panel)
	_poses.clear()
	Kit.inset(_panel)
	var side := func(list: Array, head: String, right: bool, pick: Callable):
		var col := Kit.vbox(_panel, 6)
		col.set_anchors_and_offsets_preset(PRESET_CENTER_RIGHT if right else PRESET_CENTER_LEFT)
		col.offset_left = -158 if right else 12
		col.offset_right = -12 if right else 158
		col.offset_top = -168
		col.offset_bottom = 130
		var l := Kit.label(col, head, 20, UI.CREAM, UI.bold())
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_color_override("font_outline_color", UI.INK)
		l.add_theme_constant_override("outline_size", 6)
		for p in list:
			var id: String = p[0]
			_poses[id] = Kit.thumb(Kit.button(col, p[1], func(): pick.call(id)))
	side.call(WARDEN, "You", false, set_warden)
	if _beast: side.call(BEAST, Game.bname(Game.active_beast()), true, set_beast)
	var out := Kit.thumb(Kit.button(_panel, "Back", close, false, true, "back"))
	out.position = Vector2(12, 10)
	out.size = Vector2(130, 64)
	var foot := Kit.hbox(_panel, 12)
	foot.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	foot.offset_left = -300
	foot.offset_right = 300
	foot.offset_top = -76
	foot.offset_bottom = -12
	foot.alignment = BoxContainer.ALIGNMENT_CENTER
	var sun := Kit.art(foot, Vector2(40, 64), func(c: Control): UI.icon(c, "wx:clear", c.size * 0.5, 30, UI.CREAM))
	sun.tooltip_text = "Hour of the picture"
	_hour = HSlider.new()
	_hour.min_value = 0.0
	_hour.max_value = 0.999
	_hour.step = 0.005
	_hour.value = Game.P.clock
	_hour.custom_minimum_size = Vector2(220, 64)
	_hour.add_theme_icon_override("grabber", UI.icon_texture_sized("diamond", 30))
	_hour.add_theme_icon_override("grabber_highlight", UI.icon_texture_sized("diamond", 34))
	_hour.value_changed.connect(set_hour)
	foot.add_child(_hour)
	_frame_btn = Kit.thumb(Kit.button(foot, FRAMES[frame], next_frame))
	_frame_btn.custom_minimum_size.x = 140
	Kit.thumb(Kit.button(foot, "Take picture", take, true)).custom_minimum_size.x = 170
	_word = Kit.label(_panel, "", 17, UI.CREAM, UI.bold(), true)
	_word.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	_word.offset_left = 170
	_word.offset_right = -170
	_word.offset_top = 12
	_word.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_word.add_theme_color_override("font_outline_color", UI.INK)
	_word.add_theme_constant_override("outline_size", 8)
	_marks()

# The chosen poses wear the bright face.
func _marks() -> void:
	for id in _poses:
		var on: bool = id == warden_pose or id == beast_pose
		(_poses[id] as Button).modulate = Color(1.35, 1.2, 0.8) if on else Color.WHITE

# ---- the frame ----
func _draw_frame() -> void:
	var c := _art
	var s := c.size
	if frame == 1:
		for i in 14: c.draw_rect(Rect2(Vector2.ONE * (i * 3.0 + 1.5), s - Vector2.ONE * (i * 6.0 + 3.0)), Color(0.02, 0.07, 0.05, 0.34 * (1.0 - i / 14.0)), false, 3.0)
		c.draw_rect(Rect2(Vector2(14, 14), s - Vector2(28, 28)), Color(UI.BRASS, 0.95), false, 3.0)
		c.draw_rect(Rect2(Vector2(22, 22), s - Vector2(44, 44)), Color(UI.CREAM, 0.55), false, 1.0)
		for at in [Vector2(14, 14), Vector2(s.x - 14, 14), Vector2(14, s.y - 14), s - Vector2(14, 14)]: UI.diamond(c, at, 11.0, UI.DEEP, UI.BRASS.lightened(0.2), 2.0)
	elif frame == 2:
		var paper := Color("#f3ead2")
		var edge := 18.0
		var foot := 76.0
		c.draw_rect(Rect2(0, 0, s.x, edge), paper)
		c.draw_rect(Rect2(0, 0, edge, s.y), paper)
		c.draw_rect(Rect2(s.x - edge, 0, edge, s.y), paper)
		c.draw_rect(Rect2(0, s.y - foot, s.x, foot), paper)
		c.draw_rect(Rect2(edge, edge, s.x - edge * 2.0, s.y - edge - foot), Color(UI.BRASS, 0.9), false, 2.0)
		var ink := Color("#2b4436")
		UI.text(c, Vector2(edge + 8, s.y - 24), DB.biomes[Game.biome].name, 36, ink, 0, UI.display(), false)
		UI.text(c, Vector2(s.x - edge - 8, s.y - 28), "Day %d" % int(Game.P.day), 22, ink, 2, UI.bold(), false)

# ---- the picture ----
func take() -> void:
	if _busy_saving or not visible: return
	if DisplayServer.get_name() == "headless": return
	_busy_saving = true
	_panel.visible = false
	var vp := get_viewport()
	vp.scaling_3d_scale = 1.0
	for i in 3: await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	vp.scaling_3d_scale = _was.scale
	_busy_saving = false
	if not visible: return
	_panel.visible = true
	Sfx.play("open", 1.6, -6)
	saved = keep(img)
	_word.text = saved

## Puts the picture where the player will find it and says where that is.
static func keep(img: Image) -> String:
	var name := "captureworld-%s.png" % Time.get_datetime_string_from_system().replace(":", "").replace("T", "-")
	if OS.has_feature("web"):
		JavaScriptBridge.download_buffer(img.save_png_to_buffer(), name, "image/png")
		return "Saved to your downloads: %s" % name
	var places := ["user://pictures"]
	if OS.has_feature("android"): places.push_front(OS.get_system_dir(OS.SYSTEM_DIR_PICTURES).path_join("CaptureWorld"))
	for dir: String in places:
		DirAccess.make_dir_recursive_absolute(dir)
		if img.save_png(dir.path_join(name)) == OK:
			if dir.begins_with("user://"): return "Saved: %s" % ProjectSettings.globalize_path(dir.path_join(name))
			return "Saved to your pictures, in CaptureWorld"
	return "The picture could not be saved"

# ---- fingers, mouse, keys and pad ----
func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed: _fingers[e.index] = e.position
		else: _fingers.erase(e.index)
	elif e is InputEventScreenDrag and _fingers.has(e.index):
		if _fingers.size() == 1: turn(-e.relative.x * 0.008)
		else:
			var other: Vector2 = Vector2.ZERO
			for i in _fingers: if i != e.index: other = _fingers[i]
			var was: float = (_fingers[e.index] as Vector2).distance_to(other)
			var now: float = e.position.distance_to(other)
			if was > 20.0 and now > 20.0: zoom(dist * was / now)
			tip(-e.relative.y * 0.0025)
		_fingers[e.index] = e.position
	elif e is InputEventMouseMotion and e.device != InputEvent.DEVICE_ID_EMULATION:
		if e.button_mask & MOUSE_BUTTON_MASK_LEFT: turn(-e.relative.x * 0.008)
		if e.button_mask & (MOUSE_BUTTON_MASK_RIGHT | MOUSE_BUTTON_MASK_LEFT): tip(-e.relative.y * 0.004)
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: zoom(dist * 0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: zoom(dist * 1.1)

func _input(e: InputEvent) -> void:
	if not visible: return
	var out: bool = (e is InputEventKey and e.pressed and e.physical_keycode == KEY_ESCAPE) or (e is InputEventJoypadButton and e.pressed and e.button_index in [JOY_BUTTON_B, JOY_BUTTON_START])
	if out: close()
	elif e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_X: take()
	elif e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_Y: next_frame()
	elif e is InputEventJoypadButton and e.pressed and get_viewport().gui_get_focus_owner() == null and not _poses.is_empty():
		_poses.values()[0].grab_focus()
	else: return
	get_viewport().set_input_as_handled()
