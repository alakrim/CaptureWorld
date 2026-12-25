class_name HudMap extends Control
## The small round chart: the land about the Warden with ahead at the top, roads, places to go, beasts near by,
## and under it the name of the ground and how strong the beasts on it are.

const R := 66.0
const REACH := 105.0         # metres from the middle to the rim
var _sheet: ColorRect
var _mat: ShaderMaterial
var _over: Pane
var _dots: Array = []        # [where on the chart, colour, size, icon]
var _t := 0.0
var _here := ["", 1, 1, 0]   # name, levels, how it compares with our beast: 0 fair, 1 hard, 2 far too strong
var _turn := 0.0
var _me := 0.0
var _reach := REACH          # under the ground the chart shows less, but closer

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	size = Vector2(R * 2.0, R * 2.0 + 44.0)
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://src/ui/hud_map.gdshader")
	_mat.set_shader_parameter("land", load("res://assets/world/map.png"))
	if Game.world and Game.world._tex.has("aux"): _mat.set_shader_parameter("worn", Game.world._tex.aux)
	_mat.set_shader_parameter("reach", REACH / 3200.0)
	_sheet = ColorRect.new()
	_sheet.material = _mat
	_sheet.size = Vector2(R, R) * 2.0
	_sheet.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_sheet)
	_over = Pane.new()
	_over.size = size
	_over.draw.connect(_paint)
	add_child(_over)

func _to(v: Vector3, pl: Player) -> Vector2:
	return Vector2(v.x - pl.global_position.x, v.z - pl.global_position.z).rotated(-_turn) / _reach * R

func refresh(main: Node, pl: Player, dt: float) -> void:
	_turn = -pl.cam_yaw
	_me = snappedf(wrapf(-pl.yaw - _turn, -PI, PI), 0.04)
	var p := Rooms.on_map(pl.global_position)
	var cave: bool = Game.indoors and Rooms.here.is_empty() and Game.world.caves.plan_tex != null
	_reach = 42.0 if cave else REACH; _mat.set_shader_parameter("cave", 1.0 if cave else 0.0)
	if cave:
		var o: Dictionary = Game.world.caves.plan(); _mat.set_shader_parameter("plan", Game.world.caves.plan_tex); _mat.set_shader_parameter("seen", Game.world.caves.seen_tex)
		_mat.set_shader_parameter("at", Vector2((p.x - o.x) / o.w, (p.z - o.z) / o.h)); _mat.set_shader_parameter("breadth", Vector2(_reach / o.w, _reach / o.h))
	else: _mat.set_shader_parameter("at", Vector2((p.x + 1600.0) / 3200.0, (p.z + 1600.0) / 3200.0))
	_mat.set_shader_parameter("turn", _turn)
	_t -= dt
	if _t <= 0.0:
		_t = 0.5
		var z := Atlas.at(p.x, p.z)
		var mine := int(Game.active_beast().get("level", 1))
		_here = [z.name, int(z.levels[0]), int(z.levels[1]), 2 if int(z.levels[0]) > mine + 7 else (1 if int(z.levels[1]) > mine + 4 else 0)]
	_dots = []
	for b in Game.world.eco.near(p, _reach):
		if b.kind == Beast.COMPANION: continue
		var at := _to(b.global_position, pl)
		if at.length() > R - 5.0: continue
		_dots.append([at.snapped(Vector2.ONE), UI.HP if b.state == "fight" else Color("#fff3d6"), 3.4 if b.state == "fight" else 2.6, ""])
	for m in main.markers():
		var at := _to(m[0], pl)
		_dots.append([at.limit_length(R - 3.0).snapped(Vector2.ONE), m[1], 9.0, "talk" if m[1].is_equal_approx(Color("#c8f0a0")) else ("campfire" if m[1].is_equal_approx(Color("#ffd070")) or m[1].is_equal_approx(Color("#ffb070")) else "pin")])
	_over.show_state([_dots, _here, _me, snappedf(_turn, 0.02)])

func _paint() -> void:
	var c := Vector2(R, R)
	UI.ring(_over, c, R, Color(UI.DEEP, 0.7), true)
	UI.hair_ring(_over, c, R + 2.5, Color(UI.BRASS, 0.8))
	for d in _dots:
		if d[3] != "": continue
		UI.disc(_over, c + d[0], d[2] + 1.2, Color(UI.DEEP, 0.7))
		UI.disc(_over, c + d[0], d[2], d[1])
	for d in _dots:
		if d[3] == "": continue
		UI.gem(_over, c + d[0], d[2] + 1.0, Color(UI.INK, 0.9), d[1])
		UI.icon(_over, d[3], c + d[0], 11.0, d[1], false)
	# north on the rim, the Warden in the middle
	var n := c + Vector2(0, -R).rotated(-_turn)
	UI.disc(_over, n, 8.5, Color(UI.INK, 0.95))
	UI.text(_over, n + Vector2(0, 4.5), "N", 12, UI.BRASS.lightened(0.45), 1, UI.bold(), false)
	var tip := PackedVector2Array()
	for q in [Vector2(0, -9), Vector2(6.5, 7), Vector2(0, 3.5), Vector2(-6.5, 7)]: tip.append(c + q.rotated(_me))
	var rim := tip.duplicate()
	rim.append(tip[0])
	_over.draw_colored_polygon(tip, UI.CREAM)
	_over.draw_polyline(rim, UI.DEEP, 1.6, true)
	var lv: String = "Lv %d-%d" % [_here[1], _here[2]] if int(_here[2]) > 0 else "Safe"
	var tint: Color = [UI.GOOD, Color("#ffd27a"), Color("#ff8f78")][_here[3]] if int(_here[2]) > 0 else UI.AIR
	UI.text(_over, Vector2(R, R * 2.0 + 17), _here[0], 14, UI.CREAM, 1, UI.display())
	UI.text(_over, Vector2(R, R * 2.0 + 34), lv, 14, tint, 1, UI.bold())
