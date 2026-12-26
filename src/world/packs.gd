class_name Packs extends Node3D
## One hand-over for each kind of thing: copies of a mesh that stand on many tiles are put together into one draw.
## A pack is a mesh, a material and a set of cells (squares of the map with the transforms that stand on them). Before a
## picture is drawn, the cells the lens can see are put into the pack's MultiMesh, nearest first; the same choice as last
## time is not sent again. Hiding this node takes all of it away.

var widen := 6.0          # degrees added on either side of the view
var slack := 1.0          # metres the lens may move before the choice is made anew
var turn_ := 2.0          # degrees it may turn
var share := 1000         # packs handed over in one frame; more than are waiting only if the view leaves what was chosen behind
var _queue: Array = []

class Pack:
	var node: MultiMeshInstance3D
	var mm: MultiMesh
	var cells := {}           # id -> [middle on the map, radius, lowest, highest, transforms as 12 numbers each]
	var sent: Array = []      # the ids in the buffer, in its order
	var next: Array = []      # those of the choice being made
	var stale := true         # a cell is new, gone or changed
	var far := INF            # cells wholly beyond this are left out
	var near := 0.0           # and those whose middle is nearer than this

var _packs := {}
var _blocks := {}             # square of 256 m -> {middle of a cell: [middle, radius, [[pack, id], ...], lowest, highest]}: many packs have cells on the same spot
var _widest := 0.0            # radius of the largest cell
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
	for p: Pack in _packs.values(): p.cells.clear(); p.stale = true
	_blocks.clear(); _widest = 0.0; _dirty = true

func put(p: Pack, id: int, middle: Vector2, radius: float, low: float, high: float, transforms: PackedFloat32Array) -> void:
	if p.cells.has(id) and p.cells[id][0] != middle: drop(p, id)
	if not p.cells.has(id):
		var b := Vector2i((middle / 256.0).floor())
		if not _blocks.has(b): _blocks[b] = {}
		if not _blocks[b].has(middle): _blocks[b][middle] = [middle, 0.0, [], low, high]
		_blocks[b][middle][2].append([p, id])
	var g: Array = _blocks[Vector2i((middle / 256.0).floor())][middle]; g[1] = maxf(g[1], radius); g[3] = minf(g[3], low); g[4] = maxf(g[4], high); _widest = maxf(_widest, radius)
	p.cells[id] = [middle, radius, low, high, transforms]
	p.stale = true; _dirty = true
func drop(p: Pack, id: int) -> void:
	if not p.cells.has(id): return
	var middle: Vector2 = p.cells[id][0]; var b := Vector2i((middle / 256.0).floor()); var g: Array = _blocks[b][middle]
	p.cells.erase(id); g[2] = g[2].filter(func(e): return e[0] != p or e[1] != id)
	if g[2].is_empty(): _blocks[b].erase(middle)
	if id in p.sent: p.stale = true; _dirty = true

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
	lo -= deg_to_rad(widen); hi += deg_to_rad(widen)
	if hi - lo > PI * 0.95: all_round = true
	var view := PackedFloat32Array([eye.x, eye.z, fwd.angle(), lo, hi, 1.0 if all_round else 0.0])
	var moved := INF; var turned := INF
	if _view.size() == view.size(): moved = Vector2(eye.x, eye.z).distance_to(Vector2(_view[0], _view[1])); turned = maxf(absf(angle_difference(view[2], _view[2])), 2.0 * maxf(absf(lo - _view[3]), absf(hi - _view[4])))
	if not _dirty and moved < slack and turned < deg_to_rad(turn_) and view[5] == _view[5]:
		if not _queue.is_empty(): _hand_over(share)
		return
	_view = view; _dirty = false
	var e := Vector2(eye.x, eye.z); var left := fwd.rotated(lo).rotated(PI * 0.5); var right := fwd.rotated(hi).rotated(-PI * 0.5)      # both point into the wedge
	var rings: Array = []      # what stands in view by distance, so that the near is drawn first and hides the far
	var wide := 181.0 + _widest + slack; var from := Vector3(INF, INF, INF); var till := -from
	for b in _blocks:
		var to := (Vector2(b) + Vector2(0.5, 0.5)) * 256.0 - e
		if not all_round and (to.dot(left) < -wide or to.dot(right) < -wide): continue
		for g: Array in _blocks[b].values():
			to = g[0] - e; var r: float = g[1] + slack
			if not all_round and (to.dot(left) < -r or to.dot(right) < -r): continue
			var d := to.length(); var k := int(d / 64.0)
			while rings.size() <= k: rings.append([])
			rings[k].append([d, r, g[2]]); from = from.min(Vector3(g[0].x - r, g[3], g[0].y - r)); till = till.max(Vector3(g[0].x + r, g[4], g[0].y + r))
	for p: Pack in _packs.values(): p.next = []
	for ring in rings: for g in ring: for q in g[2]:
		var p: Pack = q[0]
		if g[0] <= p.far + g[1] and g[0] >= p.near: p.next.append(q[1])
	_about = AABB(from, till - from); _queue = _packs.values().filter(func(p): return p.stale or p.next != p.sent)
	_hand_over(share if moved < slack * 1.6 and turned < deg_to_rad(widen * 0.75) else 1000)

var _about := AABB()          # all that is chosen lies in here
func _hand_over(n: int) -> void:
	for i in mini(n, _queue.size()): _send(_queue.pop_back())

func _send(p: Pack) -> void:
	p.sent = p.next; p.stale = false; p.node.visible = not p.sent.is_empty()
	if p.sent.is_empty(): return
	var buf := PackedFloat32Array(); var cells := p.cells
	for id in p.sent: buf.append_array(cells[id][4])
	var n := buf.size() / 12
	if p.mm.instance_count < n: p.mm.instance_count = n + maxi(16, n / 4)      # room to grow, or every few steps the buffer is made anew
	buf.resize(p.mm.instance_count * 12)
	p.mm.custom_aabb = _about      # known already: the engine need not go through them all to find it
	p.mm.buffer = buf; p.mm.visible_instance_count = n
