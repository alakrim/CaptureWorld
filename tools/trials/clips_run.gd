extends SceneTree
func _initialize() -> void:
	await process_frame; var n: Node3D = load(ProjectSettings.globalize_path("res://tools/trials/clips.gd")).new(); root.add_child(n); root.add_child(load("res://scenes/play.tscn").instantiate())
