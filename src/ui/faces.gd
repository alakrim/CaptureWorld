class_name Faces
## The Hearthwall folk as small portraits, rendered once from their own figures and kept.

const SIGN := {"npc_elder": "book", "npc_smith": "hammer", "npc_scout": "map", "npc_healer": "heart", "npc_carter": "satchel"}

## The portrait of `npc` kept on `host`, or null where nothing can be drawn (the tests).
static func of(host: Node, npc: String) -> Texture2D:
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists("res://assets/props/%s.glb" % npc): return null
	var key := "face_" + npc
	var view: SubViewport = host.get_node_or_null(key)
	if view == null:
		view = make(npc)
		view.name = key
		host.add_child(view)
		view.get_camera_3d().make_current()
		view.render_target_update_mode = SubViewport.UPDATE_ONCE
	return view.get_texture()

static func make(npc: String) -> SubViewport:
	var view := SubViewport.new()
	view.size = Vector2i(256, 256)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_CLEAR_COLOR
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("#b8c8d0")
	env.environment.ambient_light_energy = 0.75
	view.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.6, PI + 0.5, 0)
	sun.light_color = Color("#fff0d8")
	view.add_child(sun)
	var cam := Camera3D.new()
	# the figures' shader thins them out close to a camera, so stand back and zoom in;
	# a broad hat needs a little more room above and beside the face
	var hat := npc == "npc_carter"
	cam.fov = 14.8 if hat else 13.5
	cam.position = Vector3(0.75, 1.68, -3.3)
	view.add_child(cam)
	cam.look_at_from_position(cam.position, Vector3(0, 1.53 if hat else 1.46, 0))
	var model: Node3D = load("res://assets/props/%s.glb" % npc).instantiate()
	view.add_child(model)
	var mat := Player.human_mat()
	for q: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): q.material_override = mat
	return view

## A round portrait with a brass ring; the folk's sign where there is no picture.
static func draw(ci: CanvasItem, tex: Texture2D, npc: String, c: Vector2, r: float) -> void:
	ci.draw_circle(c, r + 2.0, UI.DEEP)
	ci.draw_circle(c, r, Color("#35594a"))
	UI.glow(ci, c + Vector2(0, r * 0.2), r, r, Color("#8fc0a0", 0.55))
	if tex:
		var pts := PackedVector2Array()
		var uvs := PackedVector2Array()
		for i in 40:
			var d := Vector2.from_angle(i * TAU / 40.0)
			pts.append(c + d * r)
			uvs.append(Vector2(0.5, 0.5) + d * 0.5)
		ci.draw_colored_polygon(pts, Color.WHITE, uvs, tex)
	else: UI.icon(ci, SIGN.get(npc, "talk"), c, r * 1.1, UI.BRASS.lightened(0.35))
	ci.draw_arc(c, r + 1.0, 0, TAU, 56, UI.BRASS, 1.8, true)
