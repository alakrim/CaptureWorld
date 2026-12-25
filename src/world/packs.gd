class_name Packs extends Node3D
## One hand-over for each kind of thing: copies of a mesh that stand on many tiles are put together into one draw.
## A pack is a mesh, a material and a set of cells (squares of the map with the transforms that stand on them). Before a
## picture is drawn, the cells the lens can see are put into the pack's MultiMesh, nearest first; the same choice as last
## time is not sent again. Hiding this node takes all of it away.

const WIDEN := 6.0          # degrees added on either side of the view
const SLACK := 1.0          # metres the lens may move before the choice is made anew
const TURN := 2.0           # degrees it may turn

class Pack:
	var node: MultiMeshInstance3D
	var mm: MultiMesh
	var cells := {}           # id -> [middle on the map, radius, lowest, highest, transforms as 12 numbers each]
	var sent: Array = []      # the ids in the buffer, in its order

var _packs := {}
var _dirty := true
var _view := PackedFloat32Array()

func _ready() -> void:
	RenderingServer.frame_pre_draw.connect(_choose)      # after everything that moves a lens, held game or not

## The pack of this name; made on first asking.
func pack(key: String, mesh: Mesh, material: Material) -> Pack:
	if not _packs.has(key):
		var p := Pack.new()
		p.mm = MultiMesh.new(); p.mm.transform_format = MultiMesh.TRANSFORM_3D; p.mm.mesh = mesh
		p.node = MultiMeshInstance3D.new(); p.node.multimesh = p.mm; p.node.material_override = material; p.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		p.node.visible = false; add_child(p.node); _packs[key] = p
	return _packs[key]

## Empties every pack, to be filled again with what stands now.
func clear() -> void:
	for p: Pack in _packs.values(): p.cells.clear()
	_dirty = true

func put(p: Pack, id: int, middle: Vector2, radius: float, low: float, high: float, transforms: PackedFloat32Array) -> void:
	p.cells[id] = [middle, radius, low, high, transforms]
	_dirty = true

func _choose() -> void:
	if not is_visible_in_tree(): return
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	# the wedge of the view laid flat: from the heading, how far the corner rays reach to either side
	var eye := cam.global_position; var z := cam.global_basis.z; var fwd := -Vector2(z.x + 1e-4, z.z + 1e-4).normalized()
	var lo := 0.0; var hi := 0.0; var all_round := false; var box := get_viewport().get_visible_rect().size
	for corner in [Vector2.ZERO, Vector2(box.x, 0), Vector2(0, box.y), box]:
		var ray := cam.project_ray_normal(corner)
		if absf(ray.y) > 0.966: all_round = true; break      # looking nearly straight up or down
		var turn := fwd.angle_to(Vector2(ray.x, ray.z)); lo = minf(lo, turn); hi = maxf(hi, turn)
	lo -= deg_to_rad(WIDEN); hi += deg_to_rad(WIDEN)
	if hi - lo > PI * 0.95: all_round = true
	var view := PackedFloat32Array([eye.x, eye.z, fwd.angle(), lo, hi, 1.0 if all_round else 0.0])
	if not _dirty and _view.size() == view.size() and Vector2(eye.x, eye.z).distance_to(Vector2(_view[0], _view[1])) < SLACK and absf(angle_difference(view[2], _view[2])) < deg_to_rad(TURN) \
		and absf(lo - _view[3]) < deg_to_rad(1.0) and absf(hi - _view[4]) < deg_to_rad(1.0) and view[5] == _view[5]: return
	var changed := _dirty
	_view = view; _dirty = false
	var e := Vector2(eye.x, eye.z); var left := fwd.rotated(lo).rotated(PI * 0.5); var right := fwd.rotated(hi).rotated(-PI * 0.5)      # both point into the wedge
	for p: Pack in _packs.values(): _fill(p, e, left, right, all_round, changed)

func _fill(p: Pack, eye: Vector2, left: Vector2, right: Vector2, all_round: bool, changed: bool) -> void:
	var rings: Array = []      # ids by distance, so that the near ones are drawn first and hide the far ones
	var ids: Array = []
	for id in p.cells:
		var c: Array = p.cells[id]
		var to: Vector2 = c[0] - eye; var r: float = c[1] + SLACK
		if not all_round and (to.dot(left) < -r or to.dot(right) < -r): continue
		var k := int(to.length() / 64.0)
		while rings.size() <= k: rings.append([])
		rings[k].append(id)
	for ring in rings: ids.append_array(ring)
	p.node.visible = not ids.is_empty()
	if ids == p.sent and not changed: return
	p.sent = ids
	if ids.is_empty(): return
	var buf := PackedFloat32Array(); var from := Vector3(INF, INF, INF); var till := -from
	for id in ids:
		var c: Array = p.cells[id]; buf.append_array(c[4])
		var at: Vector2 = c[0]; var r: float = c[1]
		from = from.min(Vector3(at.x - r, c[2], at.y - r)); till = till.max(Vector3(at.x + r, c[3], at.y + r))
	var n := buf.size() / 12
	if p.mm.instance_count < n: p.mm.instance_count = n + 16
	buf.resize(p.mm.instance_count * 12)
	p.mm.buffer = buf; p.mm.visible_instance_count = n
	p.node.custom_aabb = AABB(from, till - from)
