class_name BeastStage extends Control
## A beast before a painted view of its home country: it idles, turns its head after your finger,
## hops when tapped and turns when you drag it.

var id := ""
var land := "verdant_vale"
var shadow := false              # unknown beasts are a silhouette
var framed := true
var plate := false:              # the Bestiary's painted plate: a flick leafs through, a drag turns, the size is shown
	set(v):
		plate = v
		if _size: _size.visible = v
		# what was laid on the plate goes with it: the page lays it afresh
		if deco:
			remove_child(deco)
			deco.queue_free()
			deco = null
		if v:
			deco = Control.new()
			deco.mouse_filter = MOUSE_FILTER_IGNORE
			deco.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
			add_child(deco)
var deco: Control                 # the page's own lettering and arrows over the picture
var turned := Callable()         # turned(step): leaf to the beast before (-1) or after (1)
var _size: SizeChip
var _sun: DirectionalLight3D
var _env: Environment
var _vp: SubViewport
var _pivot: Node3D
var _cam: Camera3D
var _m: BeastModel
var _spin := 0.55
var _drag := -1.0
var _idle := 0.0
var _from := 0.0
var _when := 0
const FLICK := 250             # ms: quicker than this is a flick, slower turns the beast round
var _moved := 0.0                # how far this press has travelled: little means a tap

func _init() -> void:
	clip_contents = true
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func show_beast(beast_id: String, silhouette := false, biome := "") -> void:
	if biome == "": biome = DB.beasts[beast_id].habitat.biomes[0]
	if beast_id == id and silhouette == shadow and biome == land: return
	id = beast_id
	shadow = silhouette
	land = biome
	queue_redraw()
	if DisplayServer.get_name() == "headless": return
	_setup()
	if _m:
		_pivot.remove_child(_m)
		_m.queue_free()
	_m = BeastModel.new()
	_pivot.add_child(_m)
	_m.setup(id)
	var loco: String = DB.beasts[id].ecology.locomotion
	if loco in ["flying", "hover"]: _m.pose = "fly"
	for k in 12: _m.animate(0.05)
	# scale every creature to the same stage, far enough off that its shader stays solid
	var box := Studio.bounds(_m)
	var tall := maxf(box.size.y, 0.1)
	var wide := maxf(Vector2(box.size.x, box.size.z).length() * 0.86, 0.1)
	var k := 2.7 / maxf(tall * 1.12, wide)
	_m.scale = Vector3.ONE * k
	_m.position = -Vector3(box.get_center().x, box.position.y, box.get_center().z) * k
	if shadow:
		var black := StandardMaterial3D.new()
		black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		black.albedo_color = Color("#10201c")
		for q: MeshInstance3D in _m.find_children("*", "MeshInstance3D", true, false): q.material_override = black
	if plate: _light_of(land, box)
	elif _sun:
		_sun.light_color = Color("#fff0d4")
		_env.ambient_light_color = Color("#b8cdea")
	_cam.position = Vector3(0, 1.55, 6.6)
	_cam.look_at(Vector3(0, tall * k * 0.47, 0))
	_spin = 0.55
	_m.scale *= 0.92
	create_tween().tween_property(_m, "scale", Vector3.ONE * k, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

func _setup() -> void:
	if _vp: return
	_vp = SubViewport.new()
	_vp.transparent_bg = true
	_vp.own_world_3d = true
	_vp.msaa_3d = Viewport.MSAA_4X
	add_child(_vp)
	Studio.light(_vp)
	for c in _vp.get_children():
		if c is DirectionalLight3D: _sun = c
		elif c is WorldEnvironment: _env = c.environment
	_pivot = Node3D.new()
	_vp.add_child(_pivot)
	_cam = Camera3D.new()
	_cam.fov = 26
	_vp.add_child(_cam)
	_cam.make_current()

func _process(dt: float) -> void:
	if _vp == null or _m == null: return
	var on := is_visible_in_tree()
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if not on: return
	var px := get_screen_transform().get_scale()
	var want := Vector2i(maxi(64, int(size.x * px.x)), maxi(64, int(size.y * px.y)))
	if _vp.size != want:
		_vp.size = want
		queue_redraw()
	# left alone it comes back to show its face, and its eyes follow the finger (or the pointer)
	_idle -= dt
	if _idle <= 0.0: _spin = lerp_angle(_spin, 0.55, minf(1.0, dt * 2.0))
	_pivot.rotation.y = PI + _spin
	var to := (get_local_mouse_position() - size * Vector2(0.5, 0.45)) / maxf(size.x, 1.0)
	_m.look_yaw = lerpf(_m.look_yaw, 0.0 if shadow else clampf(to.x * 2.2 - wrapf(_spin, -PI, PI) * 0.7, -1.1, 1.1), minf(1.0, dt * 6.0))
	_m.animate(minf(dt, 0.05))

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_moved = 0.0
			_from = e.position.x
			_when = Time.get_ticks_msec()
		elif _drag >= 0.0 and _moved < 8.0 and _m and not shadow and _m.pose != "fly": _m.habit(["hop", "wag", "shake"].pick_random())
		elif _drag >= 0.0 and plate and absf(e.position.x - _from) > 90.0 and Time.get_ticks_msec() - _when < FLICK and turned.is_valid(): turned.call(-1 if e.position.x > _from else 1)      # a quick flick turns the leaf
		_drag = e.position.x if e.pressed else -1.0
		accept_event()
	elif e is InputEventMouseMotion and _drag >= 0.0:
		_spin += (e.position.x - _drag) * 0.012
		_moved += absf(e.position.x - _drag)
		_drag = e.position.x
		_idle = 5.0
		accept_event()

# The land's own light on it, and how it stands beside the Warden.
func _light_of(biome: String, box: AABB) -> void:
	var B: Dictionary = DB.biomes[biome]
	_sun.light_color = Color("#fff0d4").lerp(Color(B.sky), 0.25 if B.get("dark", 0) > 0 else 0.1)
	_env.ambient_light_color = Color("#b8cdea").lerp(Color(B.fog), 0.6)
	if _size == null:
		_size = SizeChip.new()
		add_child(_size)
	_size.visible = true
	_size.show_beast(id, box)

# ---- the painted view ----
func _hills(y: float, rise: float, col: Color, seed_at: float) -> void:
	var W := size.x
	var q := PackedVector2Array([Vector2(0, size.y)])
	for i in 25:
		var x := W * i / 24.0
		q.append(Vector2(x, y - rise * (0.6 * sin(i * 0.37 + seed_at) + 0.4 * sin(i * 0.91 + seed_at * 2.3))))
	q.append(Vector2(W, size.y))
	draw_colored_polygon(q, col)

func _draw() -> void:
	var B: Dictionary = DB.biomes[land]
	var sky := Color(B.sky)
	var fog := Color(B.fog)
	var W := size.x
	var H := size.y
	var dark: bool = B.get("dark", 0) > 0
	var hz := H * 0.6
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(W, 0), Vector2(W, hz), Vector2(0, hz)]),
		PackedColorArray([sky.darkened(0.12), sky.darkened(0.12), fog.lightened(0.18), fog.lightened(0.18)]))
	UI.glow(self, Vector2(W * 0.76, H * 0.18), W * 0.34, W * 0.34, Color(1, 0.96, 0.8, 0.55 if not dark else 0.22))
	for c in [[0.2, 0.2, 1.0], [0.66, 0.34, 0.7], [0.92, 0.12, 0.55]]:
		for k in 3: UI.glow(self, Vector2(W * c[0] + (k - 1) * 34.0 * c[2], H * c[1] + absf(k - 1) * 8.0), 62 * c[2], 30 * c[2], Color(1, 1, 1, 0.55 if not dark else 0.12))
	var ground := {"sunscar_dunes": Color("#d9b56e"), "frostveil": Color("#dfeaf2"), "cinderlands": Color("#6e5450"), "gloomfen": Color("#6f7a50"),
		"hollow_deep": Color("#413a66"), "sunken_coast": Color("#d8c890"), "stormcrest": Color("#8b95a8"), "whisperwood": Color("#4f8a58")}.get(land, Color("#7fb254")) as Color
	_hills(hz - H * 0.07, H * 0.075, fog.lerp(sky, 0.35).darkened(0.1), 1.3)
	_hills(hz - H * 0.02, H * 0.05, ground.lerp(fog, 0.55), 4.1)
	_hills(hz + H * 0.04, H * 0.03, ground.lerp(fog, 0.2), 2.2)
	draw_polygon(PackedVector2Array([Vector2(0, hz + H * 0.09), Vector2(W, hz + H * 0.09), Vector2(W, H), Vector2(0, H)]),
		PackedColorArray([ground, ground, ground.darkened(0.42), ground.darkened(0.42)]))
	# where it stands
	UI.glow(self, Vector2(W * 0.5, H * 0.815), W * 0.36, H * 0.075, Color(0, 0.05, 0.02, 0.62))
	if plate: _dress_ground(ground, hz)
	if _vp and _m: draw_texture_rect(_vp.get_texture(), Rect2(Vector2.ZERO, size), false)
	draw_texture_rect(UI.VIGNETTE, Rect2(Vector2.ZERO, size), false, Color(0, 0.05, 0.04, 0.55))
	if framed:
		var q := Rect2(Vector2(5, 5), size - Vector2(10, 10))
		draw_rect(q, Color(UI.CREAM, 0.55), false, 1.0)
		draw_rect(Rect2(Vector2(1, 1), size - Vector2(2, 2)), Color(UI.BRASS, 0.95), false, 2.0)
		for p in [q.position, Vector2(q.end.x, q.position.y), q.end, Vector2(q.position.x, q.end.y)]:
			UI.diamond(self, p, 6.0, UI.BRASS, UI.CREAM, 1.0)

# Small things of its land scattered round the feet: blades where things grow, pebbles and drifts elsewhere.
func _dress_ground(ground: Color, hz: float) -> void:
	var r := RandomNumberGenerator.new()
	r.seed = hash(land)
	var grows := not land in ["sunscar_dunes", "frostveil", "cinderlands"]
	for i in 90:
		var at := Vector2(r.randf() * size.x, lerpf(hz + size.y * 0.1, size.y - 6.0, r.randf()))
		var near := (at.y - hz) / (size.y - hz)
		var shade := r.randf_range(-0.22, 0.2)
		var col := ground.lightened(shade) if shade > 0.0 else ground.darkened(-shade)
		if grows:
			for k in 4: draw_line(at + Vector2(k * 3.0 - 5.0, 0), at + Vector2(k * 5.0 - 9.0 + r.randf() * 4.0, -(8.0 + 20.0 * near) * r.randf_range(0.6, 1.2)), col, 1.6 + near, true)
		else:
			draw_set_transform(at, 0.0, Vector2(1.0, 0.45))
			draw_circle(Vector2.ZERO, (3.0 + 9.0 * near) * r.randf_range(0.4, 1.2), col)
			draw_set_transform(Vector2.ZERO)

## The beast and the Warden side by side as flat shapes, both to the same measure.
class SizeChip extends Control:
	var _vp: SubViewport
	var _cam: Camera3D
	var _flat: StandardMaterial3D
	var _man: Node3D
	var _beast: BeastModel

	func _ready() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT)
		offset_left = 12
		offset_right = 222
		offset_top = -134
		offset_bottom = -12

	func show_beast(id: String, box: AABB) -> void:
		if _vp == null:
			_vp = SubViewport.new()
			_vp.transparent_bg = true
			_vp.own_world_3d = true
			_vp.msaa_3d = Viewport.MSAA_4X
			_vp.size = Vector2i(400, 200)
			add_child(_vp)
			_cam = Camera3D.new()
			_cam.projection = Camera3D.PROJECTION_ORTHOGONAL
			_vp.add_child(_cam)
			_flat = StandardMaterial3D.new()
			_flat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			_flat.albedo_color = Color("#fff2cc")
			_man = load("res://assets/props/warden.glb").instantiate()
			_vp.add_child(_man)
			for q: MeshInstance3D in _man.find_children("*", "MeshInstance3D", true, false): q.material_override = _flat
		if _beast:
			_vp.remove_child(_beast)
			_beast.queue_free()
		_beast = BeastModel.new()
		_vp.add_child(_beast)
		_beast.setup(id)
		for k in 6: _beast.animate(0.05)
		for q: MeshInstance3D in _beast.find_children("*", "MeshInstance3D", true, false): q.material_override = _flat
		# side on: the beast's length runs across the picture, the Warden stands clear of its tail
		var long := box.size.z
		var man := 0.7
		var wide := long + man + 0.25
		var tall := maxf(box.end.y, 1.8)
		var high := maxf(tall * 1.08, wide * 0.5)
		_beast.rotation.y = 0.0
		_beast.position = Vector3(0, 0, 0)
		_man.rotation.y = -PI * 0.5
		_man.position = Vector3(0, 0, box.end.z + 0.25 + man * 0.5)
		_cam.size = high
		_cam.position = Vector3(-20, high * 0.5 - 0.02, box.position.z + wide * 0.5)
		_cam.rotation.y = -PI * 0.5
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		queue_redraw()

	func _draw() -> void:
		UI.plate(self, Rect2(Vector2.ZERO, size), Color(UI.INK, 0.72), Color(UI.BRASS, 0.6), 10.0)
		if _vp: draw_texture_rect(_vp.get_texture(), Rect2(5, 3, size.x - 10, (size.x - 10) * 0.5), false)
		draw_line(Vector2(8, 103), Vector2(size.x - 8, 103), Color(UI.BRASS, 0.7), 1.0)
		UI.text(self, Vector2(size.x * 0.5, 119), "Beside you", 16, UI.PARCH, 1, null, false)
