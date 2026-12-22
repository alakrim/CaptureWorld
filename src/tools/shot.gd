extends Node3D
## Screenshot of the bare world: -- out.png x z yaw_deg pitch clock height [biome weather]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Game.quality = 1; Game.P.clock = float(a[5]); var w := World.new(); add_child(w); Game.world = w; var p := Vector3(float(a[1]), 0, float(a[2])); p.y = w.height_at(p.x, p.z); Game.biome = w.biome_at(p.x, p.z)
	var cam := Camera3D.new(); cam.fov = 62; cam.far = 3000; add_child(cam); cam.position = p + Vector3(0, float(a[6]), 0); cam.rotation = Vector3(deg_to_rad(float(a[4])), deg_to_rad(float(a[3])), 0); cam.current = true; w.update_focus(p + Vector3(-sin(cam.rotation.y), 0, -cos(cam.rotation.y)) * 6)
	for i in 5: await get_tree().process_frame
	print("draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_viewport().get_texture().get_image().save_png(a[0]); get_tree().quit()
