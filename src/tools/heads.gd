extends Node
## Bakes head portraits to assets/icons/heads/<id>.webp, framed on the head bone. Rerun whenever models change:
##   xvfb-run -a godot --path . res://scenes/heads.tscn [-- id ...]
## For review, larger and somewhere else: HEADS_DIR=/tmp/x HEADS_PX=480 HEADS_TURN=0.2 (radians away from the front) HEADS_SHUT=1 (eyes closed)
var OUT := int(OS.get_environment("HEADS_PX")) if OS.has_environment("HEADS_PX") else 160
var RENDER := OUT * 2
var DIR := OS.get_environment("HEADS_DIR") if OS.has_environment("HEADS_DIR") else "res://assets/icons/heads"
var TURN := float(OS.get_environment("HEADS_TURN")) if OS.has_environment("HEADS_TURN") else 0.62

var V: SubViewport
var cam: Camera3D

func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	V = SubViewport.new()
	V.size = Vector2i(RENDER, RENDER)
	V.transparent_bg = true
	V.own_world_3d = true
	V.msaa_3d = Viewport.MSAA_4X
	V.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(V)
	Studio.light(V)
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	V.add_child(cam)
	var ids: Array = OS.get_cmdline_user_args()
	if ids.is_empty(): ids = DB.order
	for id in ids:
		await bake(id)
	print("heads ", ids.size())
	get_tree().quit()

func bake(id: String) -> void:
	var m := BeastModel.new()
	V.add_child(m)
	m.setup(id)
	m.scale = Vector3.ONE / m.size
	m.rotation.y = PI - TURN
	m.motion.t = 0.4
	m.motion.blink = 3.0
	for k in 20: m.animate(0.05)
	if OS.has_environment("HEADS_SHUT"): m.motion.blink = -0.01; m.animate(0.001)
	# the box around the head, in the camera's plane
	var box := Studio.head_box(m)
	var mid := box.get_center()
	var span := maxf(box.size.x, box.size.y)
	cam.size = clampf(span * 1.22, 0.3, 4.2)
	cam.position = Vector3(mid.x, mid.y, 12)
	for k in 2: await RenderingServer.frame_post_draw
	var im := V.get_texture().get_image()
	im.resize(OUT, OUT, Image.INTERPOLATE_LANCZOS)
	im.save_webp("%s/%s.webp" % [DIR, id], true, 0.86)
	m.free()
