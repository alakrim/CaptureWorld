class_name Warmup extends SubViewport
## Every way a thing can be drawn is a small program of its own for the graphics chip: one by one or in crowds, by a lamp or
## away from any. The engine builds each the first time it is needed, and the picture stands still until it is done; that used
## to happen at the first blow, the first cave, the first rain. So all of them are asked for once while the title wakes:
## little cards far off in the sky, drawn into a picture of sixteen dots nobody sees. Phones keep what was built, so later
## starts are quick. tools/programs.sh tells what is still built during play.

const AT := Vector3(-9000, 3000, -9000)
## shader -> drawn one by one (o), in crowds (m)
const KINDS := {
	"terrain": "m", "grass": "m", "prop": "om", "prop_solid": "om", "prop_far": "m", "prop_far_solid": "m", "rock": "om", "rock_solid": "om",
	"beast": "o", "beast_solid": "o", "outline": "o", "outline_solid": "o", "folk": "o", "folk_solid": "o", "folk_outline": "o", "folk_outline_solid": "o",
	"water": "o", "fall": "o", "spray": "m", "rainbow": "o", "beacon": "o", "halo": "m", "flame": "m", "fx": "m", "flutter": "m", "mist": "m", "wind_line": "m",
	"cave": "o", "shaft": "o", "room": "o"}

var done := false
var share := 0.0                  # how far it has come, 0 to 1
static var _kept: Array = []      # what is let go of would have to be built again
static var _drawn: Array = []     # shaders of the menus, held for the same reason
var _todo: Array = []             # [material or whoever makes the thing, in a crowd, by the lamp]
var _all := 0
var _shown: Array[Node] = []
var _take := 1
var _last := 0
var _card: QuadMesh
var _crowd: MultiMesh

## `extra`: materials the world has made for itself (the weather's), each with whether it is drawn in crowds.
static func begin(into: Node, extra: Array = []) -> Warmup:
	var w := Warmup.new(); w._list(extra); into.add_child(w); return w

func _list(extra: Array) -> void:
	if DisplayServer.get_name() == "headless": done = true; share = 1.0; return
	var mats: Array = []
	if _kept.is_empty():
		for k in KINDS: var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % k); _kept.append([m, KINDS[k]])
		var plain := StandardMaterial3D.new(); _kept.append([plain, "o"]); _kept.append([Finds.paint(), "o"]); _kept.append([Finds.paint(true), "o"])
		for m in CombatMarks.paints(): _kept.append([m, "o"])
	for e in _kept + extra: for how in e[1]: for lamp in [false, true]: mats.append([e[0], how == "m", lamp])
	for how in [_blow.bind(88), _blow.bind(60), _blow.bind(52), _sign, _tag]: for lamp in [false, true]: mats.append([how, false, lamp])
	for s in ["blur", "blur_shot", "map_sheet", "hud_map"]: mats.append([load("res://src/ui/%s.gdshader" % s), false, false])
	_todo = mats; _all = mats.size()

func _ready() -> void:
	if done: return
	process_mode = Node.PROCESS_MODE_ALWAYS; size = Vector2i(16, 16); render_target_update_mode = SubViewport.UPDATE_ALWAYS; handle_input_locally = false
	msaa_3d = get_tree().root.msaa_3d; positional_shadow_atlas_size = 0
	var cam := Camera3D.new(); cam.far = 20.0; cam.fov = 60.0; add_child(cam); cam.global_position = AT; cam.make_current()
	var lamp := OmniLight3D.new(); lamp.omni_range = 0.6; lamp.light_energy = 0.1; add_child(lamp); lamp.global_position = AT + Vector3(1.0, 0, -4)
	get_tree().root.disable_3d = true      # the island behind the veil need not be drawn meanwhile
	_card = QuadMesh.new(); _card.size = Vector2(0.2, 0.2)
	_crowd = MultiMesh.new(); _crowd.transform_format = MultiMesh.TRANSFORM_3D; _crowd.use_colors = true; _crowd.use_custom_data = true; _crowd.mesh = _card; _crowd.instance_count = 1
	_crowd.set_instance_transform(0, Transform3D.IDENTITY); _crowd.set_instance_color(0, Color.WHITE)

func _exit_tree() -> void:
	if not done or _all > 0: get_tree().root.disable_3d = false

func _process(_dt: float) -> void:
	if done: return
	# the programs differ between a picture drawn at full size and one drawn smaller: the same as the game's own
	scaling_3d_scale = 1.0 if get_tree().root.scaling_3d_scale == 1.0 else 0.5
	var now := Time.get_ticks_msec(); var ms := now - _last if _last > 0 else 100; _last = now
	_take = clampi(_take * 2, 1, 16) if ms < 34 else maxi(1, _take / 2 if ms > 90 else _take)
	for n in _shown: n.queue_free()
	_shown.clear(); share = 1.0 - float(_todo.size()) / _all
	if _todo.is_empty(): done = true; queue_free(); return
	# the flat colour under roofs is a program too
	var W: World = Game.world; if W and W.env: W.env.sky = W.roof if _todo.size() == _all else W.sky
	for i in mini(_take, _todo.size()): _show(_todo.pop_front())

# the words of the world: numbers over a blow (their figures are painted now too), the figure on a waystone, a friend's name
func _blow(size: int) -> Label3D: return FX.word("0123456789 !" if size > 52 else "Dodged Resisted Blocked", Color.WHITE, size, 0.0042)
func _sign() -> Label3D: var l := Label3D.new(); l.text = "0123456789"; l.font_size = 96; l.outline_size = 10; l.shaded = false; l.font = UI.display(); return l
func _tag() -> Label3D: var l := Label3D.new(); l.text = "Aa"; l.font_size = 36; l.outline_size = 12; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.font = UI.display(); return l

func _show(what: Array) -> void:
	if what[0] is Shader: var r := ColorRect.new(); r.size = Vector2(16, 16); r.material = ShaderMaterial.new(); r.material.shader = what[0]; add_child(r); _shown.append(r); _drawn.append(what[0]); return
	var g: GeometryInstance3D
	if what[0] is Callable: g = what[0].call()
	elif what[1]: g = MultiMeshInstance3D.new(); g.multimesh = _crowd
	else: g = MeshInstance3D.new(); g.mesh = _card
	if not what[0] is Callable: g.material_override = what[0]
	g.custom_aabb = AABB(Vector3(-0.1, -0.1, -0.1), Vector3.ONE * 0.2)
	add_child(g); g.global_position = AT + Vector3(1.0 if what[2] else -1.0, 0, -4); _shown.append(g)
