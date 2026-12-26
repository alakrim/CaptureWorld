class_name Caves extends Node3D
## The hollow places under the island. Each lies on ground of its own east of the coast, so people, beasts and friends walk
## there as they do anywhere: World asks this for the height of the floor and for the walls. data/caves.json says what is in
## them, tools/art/bake_caves.py gives them their shape and light.

const EAST := 1650.0           # beyond this the land is over and only caves are left
const WIDE := 190.0
const CHEST_DAYS := 3
const ELITE_DAYS := 2
const LAIR_MIN := 8.0          # minutes until the dwellers of a room are back

static var _list: Array = []
static var _open := {}         # id -> the unpacked file
static var _last := {}
static func all() -> Array:
	if _list.is_empty(): _list = JSON.parse_string(FileAccess.get_file_as_string("res://data/caves.json")).caves
	return _list
static func by_id(id: String) -> Dictionary:
	for c in all(): if c.id == id: return c
	return {}
## The cave a spot of the far east lies in.
static func at(x: float, z: float) -> Dictionary:
	if x < EAST: return {}
	if not _last.is_empty() and absf(z - float(_last.at[2])) < WIDE and absf(x - float(_last.at[0])) < WIDE: return _last
	for c in all(): if absf(z - float(c.at[2])) < WIDE and absf(x - float(c.at[0])) < WIDE: _last = c; return c
	return {}
## Where something under the ground is on the map of the island: at its cave's mouth.
static func on_map(p: Vector3) -> Vector3:
	if p.x > Rooms.EAST: return Rooms.on_map(p)
	var c := at(p.x, p.z); return p if c.is_empty() else Vector3(c.door.x, 0, c.door.z)
static func inside(p: Vector3) -> bool: return p.x > EAST
static func _bin(c: Dictionary) -> Dictionary:
	if _open.has(c.id): return _open[c.id]
	var b := FileAccess.get_file_as_bytes("res://assets/world/caves/%s.bin" % c.id); var all_ := b.slice(4).decompress(b.decode_u32(0), FileAccess.COMPRESSION_DEFLATE); var n := all_.decode_u32(0)
	var h: Dictionary = JSON.parse_string(all_.slice(4, 4 + n).get_string_from_utf8()); var cut := func(r: Array) -> PackedByteArray: return all_.slice(4 + n + int(r[0]), 4 + n + int(r[0]) + int(r[1]))
	var o := {"nx": int(h.nx), "nz": int(h.nz), "x": float(c.at[0]) + float(h.lo[0]), "z": float(c.at[2]) + float(h.lo[2]), "y": float(c.at[1]), "k": 1.0 / float(h.cell), "floor": cut.call(h.floor), "walk": cut.call(h.walk), "air": cut.call(h.get("air", h.walk)), "roof": cut.call(h.roof), "bright": cut.call(h.bright), "secs": h.secs, "pools": h.pools, "raw": all_, "from": 4 + n}
	_open[c.id] = o; _forget(_open, c.id); return o
## Four megabytes for every cave one has been in would add up: the last three stay at hand.
static func _forget(d: Dictionary, but: String) -> void:
	while d.size() > 3: for k in d.keys(): if k != but and k != _last.get("id", ""): d.erase(k); break
static func _cell(o: Dictionary, x: float, z: float) -> Array:
	var u := clampf((x - float(o.x)) * float(o.k), 0.0, float(o.nx) - 1.001); var v := clampf((z - float(o.z)) * float(o.k), 0.0, float(o.nz) - 1.001); var i := int(u); var j := int(v)
	return [j * int(o.nx) + i, u - i, v - j]
static func _byte(b: PackedByteArray, o: Dictionary, x: float, z: float) -> float:
	var q := _cell(o, x, z); var i: int = q[0]; var n: int = o.nx
	return lerpf(lerpf(b[i], b[i + 1], q[1]), lerpf(b[i + n], b[i + n + 1], q[1]), q[2])
static func floor_at(x: float, z: float) -> float:
	if x > Rooms.EAST: return Rooms.FLOOR
	var c := at(x, z); if c.is_empty(): return 60.0
	var o := _bin(c); var f: PackedByteArray = o.floor; var q := _cell(o, x, z); var i: int = q[0]; var n: int = o.nx
	return lerpf(lerpf(f.decode_u16(i * 2), f.decode_u16(i * 2 + 2), q[1]), lerpf(f.decode_u16((i + n) * 2), f.decode_u16((i + n) * 2 + 2), q[1]), q[2]) / 200.0 - 100.0 + float(o.y)
## How far the nearest wall is; less than nothing inside the stone.
static func room(x: float, z: float) -> float:
	if x > Rooms.EAST: return Rooms.gap(x, z)
	var c := at(x, z); if c.is_empty(): return -8.0
	var o := _bin(c); return (_byte(o.walk, o, x, z) - 128.0) / 16.0
## The same, but only rock counts: not the drop of a ledge or the bank of a liquid. For what flies, as the lens does.
static func space(x: float, z: float) -> float:
	if x > Rooms.EAST: return Rooms.gap(x, z)
	var c := at(x, z); if c.is_empty(): return -8.0
	var o := _bin(c); return (_byte(o.air, o, x, z) - 128.0) / 16.0
## How high the roof hangs over the floor.
static func roof_at(x: float, z: float) -> float:
	if x > Rooms.EAST: return 6.0
	var c := at(x, z); if c.is_empty(): return 0.0
	var o := _bin(c); var q := _cell(o, x, z); var i: int = q[0]; var n: int = o.nx; var b: PackedByteArray = o.roof
	return minf(minf(b[i], b[i + 1]), minf(b[i + n], b[i + n + 1])) / 8.0
## [colour of the lamplight here, how much daylight comes this far]
static func bright_at(x: float, z: float) -> Array:
	var c := at(x, z); if c.is_empty(): return [Color.BLACK, 0.0]
	var o := _bin(c); var q := _cell(o, x, z); var b: PackedByteArray = o.bright; var i: int = q[0] * 4; var v := []
	for k in 4: var s: float = b[i + k] / 255.0; v.append(s * s * 2.0)
	return [Color(v[0], v[1], v[2]), v[3]]
## Pushes a circle out of the stone, the shortest way.
static func hold(p: Vector3, r: float) -> Vector3:
	if p.x > Rooms.EAST: return Rooms.hold(p, r)
	for i in 4:
		var d := room(p.x, p.z)
		if d >= r: break
		var g := Vector2(room(p.x + 0.5, p.z) - room(p.x - 0.5, p.z), room(p.x, p.z + 0.5) - room(p.x, p.z - 0.5))
		if g.length() < 0.001: break
		g = g.normalized() * (r - d + 0.01); p.x += g.x; p.z += g.y
	return p
## Is there air here, with r to spare?
static func clear(p: Vector3, r: float) -> bool:
	var up := p.y - floor_at(p.x, p.z); return space(p.x, p.z) > r and up > r * 0.3 and up < roof_at(p.x, p.z) - r
static func water_at(x: float, z: float) -> float:
	var c := at(x, z); if c.is_empty(): return -1000.0
	for q in _bin(c).pools: if Vector2((x - float(c.at[0]) - q[0]) / q[2], (z - float(c.at[2]) - q[1]) / q[3]).length() < 1.2: return float(q[5]) + float(c.at[1])
	return -1000.0
## The cave as a hunting ground, for the chart and for the levels.
static func ground(x: float, z: float) -> Dictionary:
	var c := at(x, z); if c.is_empty(): return {"id": "", "name": "", "land": "verdant_vale", "levels": [1, 5], "beasts": [], "rare": []}
	var ids := []
	for l in c.lairs: if not l[0] in ids: ids.append(l[0])
	return {"id": c.id, "name": c.name, "land": c.land, "levels": c.levels, "beasts": ids, "rare": [], "respawn_min": LAIR_MIN}
static func place(c: Dictionary, x: float, z: float) -> Vector3:
	var p := Vector3(float(c.at[0]) + x, 0, float(c.at[2]) + z); p.y = floor_at(p.x, p.z); return p
## Nothing grows where a mouth stands.
static func covers(x: float, z: float) -> bool:
	for c in all(): if absf(x - c.door.x) < 9.0 and absf(z - c.door.z) < 9.0: return Vector2(x - c.door.x, z - c.door.z).length() < 6.5 or _before(c, x, z)
	return false
static func _before(c: Dictionary, x: float, z: float) -> bool:
	var l := Towns.turn(Vector2(x - c.door.x, z - c.door.z), -deg_to_rad(c.door.yaw)); return l.y < 0.0 and absf(l.x) < 3.2
static func door(c: Dictionary, x: float, z: float) -> Vector3:
	var v := Towns.turn(Vector2(x, z), deg_to_rad(c.door.yaw)); var p := Vector3(c.door.x + v.x, 0, c.door.z + v.y); p.y = Game.world.height_at(p.x, p.z); return p

var main: Main
var world: World
var here := {}                 # the cave the Warden is in
var view: Node3D               # its walls and all that stands in it
var _mat: ShaderMaterial
var _fall: ShaderMaterial      # rain and light falling through a hole in a roof
var _ores: Array = []          # what can be mined or picked: like World's own props, with ids of their own
var _nodes := {}               # ore id -> node
var _lairs := {}               # "cave:n" -> when it was last found empty, in seconds
var _kin := {}                 # "cave:n" -> the beasts of it
var _busy := 0.0
var _t := 0.0
var _seen_img: Image
var seen_tex: ImageTexture
var plan_tex: ImageTexture
var _guest: Node3D             # whoever or whatever is to be found at the heart, while a task asks for it
var _box := {}
var _was_far := 2600.0

func build(m: Main) -> void:
	main = m; world = Game.world; _mat = null
	for c in all():
		var f := Transform3D(Basis(Vector3.UP, deg_to_rad(c.door.yaw)), door(c, 0, 0)); f.origin.y = minf(f.origin.y, minf(door(c, -2.6, 0).y, door(c, 2.6, 0).y)) - 0.05
		for s in Towns.data().kinds.cave_mouth.solids: var q := f * Vector3(s[0], 0, s[1]); q.y = world.height_at(q.x, q.z); world.solids.append([q, s[2]])
		var w := door(c, 3.9, -4.6); world.solids.append([w, 0.45])
		if world.headless: continue
		world.place_building(c.get("mouth", "cave_mouth"), f.origin, f.basis.get_euler().y, 1.0, self)   # every dress keeps the same opening, foot and lamp
		world.place_halos({"cave_mouth": [f]}, self)
		var stone := Transform3D(Basis(Vector3.UP, deg_to_rad(c.door.yaw) - 0.35), w); world.place_static("waystone", w, stone.basis.get_euler().y, 1.0, self).visibility_range_end = 220.0
		var l := Label3D.new(); l.text = "%d" % int(c.levels[0]); l.font_size = 96; l.pixel_size = 0.0042; l.modulate = Color("#5a1f18"); l.outline_modulate = Color("#f0d8b0", 0.5); l.outline_size = 10; l.shaded = false; l.font = UI.display(); l.transform = stone * Transform3D(Basis(Vector3.UP, PI), Vector3(0, 0.85, -0.115)); l.visibility_range_end = 60.0; add_child(l)

# ---- in and out ----
func enter(c: Dictionary) -> void:
	_busy = 3.0; _pass(place(c, 0.4, 5.0), 0.0)
	if not c.id in Game.P.get("caves", []): Game.P["caves"] = Game.P.get("caves", []) + [c.id]; Game.gain_xp(60 + int(c.levels[0]) * 12)
func leave() -> void:
	if here.is_empty(): return
	_busy = 3.0; _pass(door(here, 0, -7.0), deg_to_rad(here.door.yaw))
func _pass(to: Vector3, yaw: float) -> void:
	var p := main.player; if p.riding: p.dismount()
	Sfx.play("glide", 0.6, -14.0)
	main.dip(func():
		p.global_position = to; p.vel = Vector3.ZERO; p.yaw = yaw; p.cam_yaw = yaw; p.set_lock(null); world.update_focus(to); _follow(); main.summon(); Game.save(), 0.25)

func _process(dt: float) -> void:
	if main == null or main.player == null: return
	_busy -= dt; _t -= dt; var p := main.player.global_position; _follow()
	if _busy <= 0.0 and not main.player.busy and not main.player.downed:
		if here.is_empty():
			for c in all():
				if absf(p.x - c.door.x) > 6.0 or absf(p.z - c.door.z) > 6.0: continue
				var l := Towns.turn(Vector2(p.x - c.door.x, p.z - c.door.z), -deg_to_rad(c.door.yaw))
				if absf(l.x) < 1.7 and l.y > -2.4 and l.y < 2.6: enter(c); return
		elif p.z - float(here.at[2]) > 8.6: leave(); return
	if _t > 0.0: return
	_t = 0.4
	if Net.is_authority():      # friends may be in another cave than the one who keeps the world
		var seen := []
		for q in world.eco.people(): var c := at(q.global_position.x, q.global_position.z); if not c.is_empty() and not c in seen: seen.append(c); _people_the_rooms(c)
	if not here.is_empty(): _reveal(p); _hearts(p); _meet(p)

## Builds the walls when the Warden comes in, and puts them away afterwards.
func _follow() -> void:
	var c := at(main.player.global_position.x, main.player.global_position.z)
	if c.get("id", "") == here.get("id", ""): return
	if view: view.queue_free(); view = null
	_ores = []; _nodes = {}; _guest = null; _named = ""; here = c; Game.indoors = not c.is_empty(); _indoors(not c.is_empty())
	if c.is_empty(): return
	view = Node3D.new(); add_child(view); view.global_position = Vector3(c.at[0], c.at[1], c.at[2])
	for i in c.ore.size():
		var q: Array = c.ore[i]; _ores.append({"i": "%s:%d" % [c.id, i], "type": q[0], "pos": place(c, q[1], q[2]), "scale": float(q[4]), "rot": deg_to_rad(q[3]), "cave": true})
	if world.headless: return
	var o := _bin(c); var raw: PackedByteArray = o.raw; var from: int = o.from
	if _mat == null: _mat = ShaderMaterial.new(); _mat.shader = load("res://shaders/cave.gdshader"); _mat.set_shader_parameter("rockp_tex", world._tex.rockp); _mat.set_shader_parameter("noise_tex", world._tex.noise)
	if _fall == null: _fall = ShaderMaterial.new(); _fall.shader = load("res://shaders/shaft.gdshader")
	for s in o.secs:
		var cut := func(r: Array) -> PackedByteArray: return raw.slice(from + int(r[0]), from + int(r[0]) + int(r[1]))
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = cut.call(s.v).to_vector3_array(); a[Mesh.ARRAY_NORMAL] = cut.call(s.nr).to_vector3_array(); a[Mesh.ARRAY_CUSTOM0] = cut.call(s.own).to_float32_array(); a[Mesh.ARRAY_INDEX] = cut.call(s.f).to_int32_array()
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		var mi := MeshInstance3D.new(); mi.mesh = m; mi.material_override = _fall if s.has("fx") else _mat; mi.visibility_range_end = float(c.look.sight) + 16.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; view.add_child(mi)
	for q in _ores: var n := world.place_static(q.type, q.pos, q.rot, q.scale, null); n.reparent(view); _nodes[q.i] = n; n.visible = not Game.P.harvest.has(q.i)
	_halos(c); _boxes(c); _chart(c)

func _halos(c: Dictionary) -> void:
	var size := {"lamp": 2.6, "ember": 2.2, "fungus": 2.4, "crystal": 3.0}; var at_ := []
	for l in c.lamps: if size.has(l[0]): at_.append([place(c, l[1], l[2]) + Vector3(0, l[3], 0) - view.global_position, float(size[l[0]]) * (0.7 + 0.25 * float(l[5])), Color(l[4])])
	var q := QuadMesh.new(); q.size = Vector2.ONE; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = at_.size()
	for i in at_.size(): mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * float(at_[i][1])), at_[i][0])); mm.set_instance_color(i, at_[i][2]); mm.set_instance_custom_data(i, Color(0.55, 0, 0))
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/halo.gdshader"); m.set_shader_parameter("tinted", 1.0); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; view.add_child(mi)

## Everything that belongs under the open sky goes, and comes back.
func _indoors(on: bool) -> void:
	if world.headless: return
	for n in world.get_children(): if n is Meadow or n is Ambience or n is WindLines or n is Landmarks: n.visible = not on; n.process_mode = Node.PROCESS_MODE_DISABLED if on else Node.PROCESS_MODE_INHERIT
	world._water.visible = not on; main.player.cam.far = 150.0 if on else 2600.0
	world.env.background_mode = Environment.BG_COLOR if on else Environment.BG_SKY
	# the fog stays on everywhere, and a sky of some kind: without either every material would be linked anew at the first door.
	# With them on a sky is painted whatever the background says, so under a roof it is one flat colour
	world.env.sky = world.roof if on else world.sky
	world.sun.light_angular_distance = 0.0
	if not on: _lamp = Color.BLACK; world.sun.shadow_opacity = 1.0; if main.city and not City.here.is_empty(): main.city._let_go(true)      # out of a door in a city: its bare ground stays bare
var _lamp := Color.BLACK
var _lean := Vector2.ZERO
## The light on people and beasts is the light of the stones about them; called when the World has done its own sky.
func air(dt: float) -> void:
	if here.is_empty(): return
	var p := world.focus; var b := bright_at(p.x, p.z); var day := Color(0.86, 0.94, 1.0) * clampf(world.sun.light_energy * 1.35, 0.12, 1.0) if not Game.is_night() else Color(0.20, 0.28, 0.46)
	var to: Color = (b[0] as Color) + day * float(b[1]); var k := 1.0 if _lamp == Color.BLACK else 1.0 - exp(-dt * 3.0); _lamp = _lamp.lerp(to, k); var amb := Color(here.look.amb)
	var gx: float = bright_at(p.x + 2.5, p.z)[0].v - bright_at(p.x - 2.5, p.z)[0].v; var gz: float = bright_at(p.x, p.z + 2.5)[0].v - bright_at(p.x, p.z - 2.5)[0].v; _lean = _lean.lerp((Vector2(gx, gz) * 2.5).limit_length(0.9), k)
	var up := _lamp * 0.62 + amb * 0.42; RenderingServer.global_shader_parameter_set("sky_fill", Vector3(up.r, up.g, up.b)); var dn := _lamp * 0.34 + amb * 0.30; RenderingServer.global_shader_parameter_set("ground_fill", Vector3(dn.r, dn.g, dn.b))
	RenderingServer.global_shader_parameter_set("moonlit", 0.0); RenderingServer.global_shader_parameter_set("glow_far", 1.0)
	world.sun.look_at_from_position(Vector3(_lean.x, 1.15, _lean.y).normalized() * 10.0, Vector3.ZERO, Vector3.RIGHT); var top := maxf(0.05, _lamp.v); world.sun.light_color = _lamp / top; world.sun.light_energy = clampf(top * 0.85, 0.06, 0.95); world.sun.shadow_opacity = 0.8
	var fog := Color(here.look.fog); world.backdrop(fog); world.env.fog_light_color = fog; world.env.fog_density = 1.0; world.env.fog_depth_begin = 7.0; world.env.fog_depth_end = float(here.look.sight); world.env.ambient_light_color = amb
	_mat.set_shader_parameter("day_col", Vector3(day.r, day.g, day.b)); if _fall: _fall.set_shader_parameter("day_col", Vector3(day.r, day.g, day.b))

# ---- finding the way ----
static var _grids := {}
## Nothing but air between two spots, for something that walks.
static func open(a: Vector3, b: Vector3) -> bool:
	var n := int(Vector2(a.x - b.x, a.z - b.z).length() / 0.8)
	for i in range(1, n): var q := a.lerp(b, float(i) / n); if room(q.x, q.z) < 0.3: return false
	return true
static func _grid(c: Dictionary) -> AStarGrid2D:
	if _grids.has(c.id): return _grids[c.id]
	var o := _bin(c); var g := AStarGrid2D.new(); g.region = Rect2i(0, 0, int(o.nx) / 2, int(o.nz) / 2); g.cell_size = Vector2.ONE; g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; g.update(); var w: PackedByteArray = o.walk; var n: int = o.nx
	for j in g.region.size.y:
		for i in g.region.size.x:
			var v := w[j * 2 * n + i * 2]
			if v < 137: g.set_point_solid(Vector2i(i, j))                      # half a metre from the wall
			elif v < 150: g.set_point_weight_scale(Vector2i(i, j), 2.5)
	_grids[c.id] = g; _forget(_grids, c.id); return g
## The next spot to head for on the way from a to b along the passages.
static func way(a: Vector3, b: Vector3) -> Vector3:
	var c := at(a.x, a.z); if c.is_empty(): return b
	var o := _bin(c); var g := _grid(c); var top := g.region.size - Vector2i.ONE; var cell := func(p: Vector3) -> Vector2i: var h := hold(p, 1.0); return Vector2i(int((h.x - float(o.x)) + 0.5), int((h.z - float(o.z)) + 0.5)).clamp(Vector2i.ZERO, top)
	var path := g.get_id_path(cell.call(a), cell.call(b), true); if path.size() < 2: return b
	var best := b
	for i in range(1, mini(path.size(), 14)):      # the furthest one that can be seen from here
		var q := Vector3(float(o.x) + path[i].x, a.y, float(o.z) + path[i].y); if i > 1 and not open(a, q): break
		best = q
	best.y = floor_at(best.x, best.z); return best
## Where to head for something: its cave's mouth from outside, the way out for what lies elsewhere, the next bend within.
func via(to: Vector3) -> Vector3:
	var p := main.player.global_position; var mine := at(p.x, p.z); var its := at(to.x, to.z)
	if p.x > Rooms.EAST: return main.rooms.via(to)
	if mine.is_empty(): return to if its.is_empty() else door(its, 0, -3.5)
	if its.get("id", "") != mine.id: to = place(mine, 0, 7.5)
	return to if open(p, to) else way(p, to)
func lead(id: String) -> Vector3: var c := by_id(id); return place(c, c.heart[0], c.heart[1])
func plan() -> Dictionary: var o := _bin(here); return {"x": float(o.x), "z": float(o.z), "w": float(o.nx) / float(o.k), "h": float(o.nz) / float(o.k)}

# ---- what grows and lies in there ----
func ores_near(p: Vector3, r: float) -> Array: return _ores.filter(func(q): return Vector2(q.pos.x - p.x, q.pos.z - p.z).length_squared() < r * r and not Game.P.harvest.has(q.i))
func take_ore(id: String) -> void: if _nodes.has(id): _nodes[id].visible = false
func shake(q: Dictionary) -> void:
	var n: Node3D = _nodes.get(q.i); if n == null: return
	var tw := n.create_tween(); tw.tween_method(func(a: float): n.rotation.z = sin(a * 30.0) * 0.05 * (1.0 - a), 0.0, 1.0, 0.35)

func _boxes(c: Dictionary) -> void:
	_box = {}
	for k in ["chest", "cache"]:
		var q: Array = c[k]; var p := place(c, q[0], q[1])
		if not world.solids.any(func(s): return s[0] == p): world.solids.append([p, 0.45])
		if not world.headless: _box[k] = _show_box(k, p, deg_to_rad(q[2]), _open_now(c, k))
func _show_box(_k: String, p: Vector3, yaw: float, opened: bool) -> Node3D:
	var n := world.place_static("strongbox_open" if opened else "strongbox", p, yaw, 1.25, null); n.reparent(view); return n
## A box stays open until its days are over; the hidden one is for one time only.
func _open_now(c: Dictionary, k: String) -> bool:
	var d: Dictionary = Game.P.get("boxes", {}); var id: String = c.id + "/" + k
	return d.has(id) and (k == "cache" or int(Game.P.day) - int(d[id]) < CHEST_DAYS)
func near(p: Vector3) -> Dictionary:
	if here.is_empty(): return {}
	for k in ["chest", "cache"]:
		var q := place(here, here[k][0], here[k][1])
		if Vector2(q.x - p.x, q.z - p.z).length() < 2.1 and not _open_now(here, k): return {"k": "cave_box", "v": {"k": k, "pos": q}, "hint": "Open"}
	return {}
func use(v: Dictionary) -> void:
	var c := here; var boss := _elite(c)
	if v.k == "chest" and boss != null and boss.global_position.distance_to(v.pos) < 26.0: Game.toast.emit("%s will not let you near it" % c.elite.name, Color("#ffc0a0")); Sfx.play("p_chase", 0.8, -14); return
	var d: Dictionary = Game.P.get("boxes", {}); var id: String = c.id + "/" + str(v.k); var first := not d.has(id); d[id] = int(Game.P.day); Game.P["boxes"] = d
	main.player.gesture("pick"); Sfx.play("quest"); FX.one.burst(v.pos + Vector3(0, 0.6, 0), Color("#ffd98a"), 18, 1.6, 1.0)
	if _box.has(v.k): var old: Node3D = _box[v.k]; var yaw := old.rotation.y; old.queue_free(); _box[v.k] = _show_box(v.k, v.pos, yaw, true)
	var loot := haul(c, v.k, first); var said := []
	for i: String in loot: Game.give(i, loot[i], true); said.append("%d %s" % [loot[i], DB.item_name(i)])
	Game.gain_xp(int(c.levels[1]) * (22 if first else 9)); Game.toast.emit(", ".join(said), Color("#ffe0a0"))
	if v.k == "cache" and first: Game.journal.emit("secret", id, 1, {}); Game.toast.emit("A hidden place found", Color("#f4e4c0"))
	Game.save()
## What a box holds goes by how deep in the levels its cave lies.
static func haul(c: Dictionary, k: String, first: bool) -> Dictionary:
	var lv := int(c.levels[1]); var o := {}
	if k == "cache": o = {"stone_carved": 3 + lv / 6, "deep_salve": 2, "crystal_sugar": 2} if lv > 14 else {"stone_carved": 3, "salve": 4, "honey_comb": 3}
	else: o = {"ingot": 2 + lv / 6, "stone_carved": 2 + lv / 8, "crystal": 2 + lv / 5}
	if k == "chest" and first: o.merge(c.get("first", {}), true)
	return o

# ---- who lives there ----
func _spot(c: Dictionary, l: Array) -> Vector3: return hold(place(c, l[1], l[2]), 1.0)
## Every room has its own dwellers, stronger the deeper it lies. Felled or befriended, they are back after some minutes,
## but never under the Warden's eyes.
## Who rules a cave is named when the Warden comes before them.
var _named := ""
func _meet(p: Vector3) -> void:
	var b := _elite(here)
	if b == null or world.headless or _named == here.id or b.global_position.distance_to(p) > 17.0 or not open(p, b.global_position): return
	_named = here.id; main.hud.name_ground(b.title, "%s of level %d" % [b.def.name, int(b.data.level)], int(b.data.level) > int(Game.active_beast().get("level", 1)) + 5); Sfx.voice(b, -4.0)
func _people_the_rooms(c: Dictionary) -> void:
	var now := Time.get_ticks_msec() * 0.001
	for i in c.lairs.size():
		var l: Array = c.lairs[i]; var id: String = "%s:%d" % [c.id, i]; var kin: Array = _kin.get(id, []).filter(_lives); _kin[id] = kin
		if not kin.is_empty(): continue
		if now - float(_lairs.get(id, -9999.0)) < LAIR_MIN * 60.0: continue
		var p := _spot(c, l); var d := 999.0; for q in world.eco.people(): d = minf(d, q.global_position.distance_to(p))
		if d < 14.0 or d > 75.0: continue
		if l.size() > 5 and randf() > float(l[5]): _lairs[id] = now; continue      # a rare guest is not always at home
		world.eco._herd += 1
		for n in int(l[3]):
			var lv := int(lerpf(float(c.levels[0]), float(c.levels[1]), clampf(float(l[4]) + randf_range(-0.15, 0.15), 0.0, 1.0))); var q := hold(p + Vector3(randf_range(-2.2, 2.2), 0, randf_range(-2.2, 2.2)), 0.8); var b := world.eco.spawn(l[0], lv, q, world.eco._herd if int(l[3]) > 1 else 0); b.alt = minf(b.alt, 2.0); b.alt_goal = b.alt; kin.append(b)
		_kin[id] = kin
	var e: Dictionary = c.elite; var gone: Dictionary = Game.P.get("elites", {})
	if _elite(c) == null and int(Game.P.day) - int(gone.get(c.id, -99)) >= ELITE_DAYS:
		var p := hold(place(c, e.x, e.z), 2.0); if world.eco.people().any(func(q): return q.global_position.distance_to(p) < 12.0): return
		var b := world.eco.spawn(e.id, int(e.level), p, 0); b.name_elite(e.name); _kin[c.id + "/elite"] = [b]
func _elite(c: Dictionary) -> Beast:
	for b in _kin.get(c.get("id", "") + "/elite", []): if is_instance_valid(b) and not b.dead and b.kind == Beast.WILD: return b
	return null
static func _lives(b: Variant) -> bool: return is_instance_valid(b) and not b.is_queued_for_deletion() and not b.dead and b.kind == Beast.WILD
## Felled or won over: when the last of a room is gone it stays empty for a while, and a named one for some days.
func lost(b: Beast) -> void:
	for id: String in _kin:
		if not b in _kin[id]: continue
		_kin[id].erase(b)
		if id.ends_with("/elite"): var g: Dictionary = Game.P.get("elites", {}); g[id.trim_suffix("/elite")] = int(Game.P.day); Game.P["elites"] = g
		elif _kin[id].filter(_lives).is_empty(): _lairs[id] = Time.get_ticks_msec() * 0.001
		return

# ---- the heart of a cave: where a task sends one ----
func _asked(c: Dictionary) -> bool:
	for id in Game.P.quests:
		var q: Dictionary = DB.quest_by_id[id]
		for i in q.steps.size(): if q.steps[i].type == "place" and q.steps[i].target == c.id and Game.P.quests[id].prog[i] < q.steps[i].count: return true
	return false
func _hearts(p: Vector3) -> void:
	var at_ := place(here, here.heart[0], here.heart[1]); var asked := _asked(here)
	if asked and _guest == null and not world.headless: _guest = _make_guest(at_)
	if asked and p.distance_to(at_) < 5.0:
		if here.found.has("bubble") and VillageTalk.one and _guest is Villager: _guest.home_yaw = atan2(at_.x - p.x, at_.z - p.z); VillageTalk.one.say(_guest, here.found.bubble, 0.0, true)
		else: Game.toast.emit(here.found.text, Color("#f4e4c0"))
		if _guest and not _guest is Villager: var g := _guest; FX.one.after(2.2, _vanish.bind(g))
		Game.journal.emit("place", here.id, 1, {}); Sfx.play("good", 1.0, -8.0)
func _vanish(g: Node3D) -> void:
	if is_instance_valid(g): FX.one.burst(g.global_position + Vector3(0, 0.4, 0), Color("#fff0c0"), 14, 1.0, 0.8); g.queue_free()
func _make_guest(at_: Vector3) -> Node3D:
	var f: Dictionary = here.found; var yaw := deg_to_rad(here.heart[2]); var n: Node3D
	if f.has("person"):
		var v := Villager.new(); v.look = f.person; view.add_child(v); v.place(at_, yaw); v.work = "gaze"; return v
	if f.has("beast"): var m := BeastModel.new(); n = m; view.add_child(m); m.setup(f.beast); m.scale = Vector3.ONE * 0.62
	else: n = world.place_static(f.prop if ResourceLoader.exists("res://assets/props/%s.glb" % f.prop) else "crates", at_, yaw, float(f.get("scale", 1.0)), null); n.reparent(view)
	n.global_position = at_; n.rotation.y = yaw; return n

# ---- the chart: only what has been walked is drawn ----
func _chart(c: Dictionary) -> void:
	var o := _bin(c); plan_tex = ImageTexture.create_from_image(Image.create_from_data(o.nx, o.nz, false, Image.FORMAT_R8, o.walk))
	_seen_img = Image.create(int(o.nx) / 4 + 1, int(o.nz) / 4 + 1, false, Image.FORMAT_R8); var known: Dictionary = Game.P.get("cave_seen", {})
	if known.has(c.id): for i in known[c.id]: _seen_img.set_pixel(int(i) % _seen_img.get_width(), int(i) / _seen_img.get_width(), Color.WHITE)
	seen_tex = ImageTexture.create_from_image(_seen_img)
func _reveal(p: Vector3) -> void:
	if _seen_img == null or here.is_empty() or world.headless: return
	var o := _bin(here); var u := int((p.x - float(o.x)) * float(o.k) / 4.0); var v := int((p.z - float(o.z)) * float(o.k) / 4.0); var w := _seen_img.get_width(); var fresh := false; var known: Dictionary = Game.P.get("cave_seen", {}); if not known.has(here.id): known[here.id] = []
	for j in range(-5, 6):
		for i in range(-5, 6):
			var x := u + i; var y := v + j
			if i * i + j * j > 26 or x < 0 or y < 0 or x >= w or y >= _seen_img.get_height() or _seen_img.get_pixel(x, y).r > 0.5: continue
			_seen_img.set_pixel(x, y, Color.WHITE); known[here.id].append(y * w + x); fresh = true
	if fresh: Game.P["cave_seen"] = known; seen_tex.update(_seen_img)
