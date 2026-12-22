extends Node
## Walks the whole first path by tapping the real buttons, and says where it breaks:
## title, new journey, starter, arrival, village, journal, then Continue from the save.
##     XDG_DATA_HOME=$(mktemp -d) xvfb-run -a godot --path . res://scenes/path.tscn [-- picture_folder]
var M: Main
var bad := 0

func w(n: int) -> void:
	RenderingServer.render_loop_enabled = false     # nothing is photographed here
	for i in n: await get_tree().process_frame

func check(ok: bool, what: String) -> void:
	print(("ok    " if ok else "FAIL  ") + what)
	if not ok: bad += 1

func tap_at(p: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = p
		e.global_position = p
		get_viewport().push_input(e, true)
		await w(1)
	await w(20)

## Taps the visible button that carries these words.
func tap(text: String, root: Node = null) -> void:
	var found := (root if root else M).find_children("*", "Button", true, false).filter(func(b): return b.text == text and b.is_visible_in_tree())
	check(not found.is_empty(), "button \"%s\"" % text)
	if not found.is_empty(): await tap_at(found[0].get_global_rect().get_center())

func boot() -> void:
	M = load("res://scenes/main.tscn").instantiate()
	add_child(M)
	for i in 600:
		await w(1)
		if M.title and M.title.ready_world: break
	await w(40)

func _ready() -> void:
	await boot()
	check(M.title != null and M.title.ready_world, "title up with the world behind it")
	check(not Game.has_save(), "the title writes no save")
	await tap("New journey")
	await w(30)
	check(M.title.page == "warden", "warden page")
	await tap("Field coat")
	check(M.title.look == "warden_b", "look chosen")
	await tap("Meet your companion")
	await w(30)
	check(M.title.page == "starter", "starter page")
	var tag: Control = M.title._tags.sowkin
	await tap_at(tag.get_global_rect().get_center())
	check(M.title.pick == "sowkin", "beast picked by tapping it")
	await tap("Walk with Sowkin")
	check(M.title == null and M.player != null, "journey started")
	check(Game.P.party.size() == 1 and Game.P.party[0].id == "sowkin" and Game.P.look == "warden_b", "chosen beast and look")
	check(Game.P.clock > 0.3 and Game.P.clock < 0.5, "morning, not the title's evening")
	check(M.ui.get_children().any(func(c): return c is Arrival), "arrival playing")
	await tap_at(get_viewport().get_visible_rect().size * 0.5)
	check(not M.ui.get_children().any(func(c): return c is Arrival), "tap skips the arrival")
	check(M.player.cam.current and not M.player.busy and M.hud.visible, "play camera and controls")
	await w(30)
	await tap_at(M.hud.get_global_transform() * M.hud.btns.menu.pos)
	check(M.menu.visible, "journal opens from the satchel button")
	await tap_at((M.menu._tabs["Bag"] as Control).get_global_rect().get_center())
	check(M.menu.tab == "Bag", "bag tab")
	await tap_at((M.menu._tabs["Beasts"] as Control).get_global_rect().get_center())
	await tap_at(Vector2(get_viewport().get_visible_rect().size.x - 38, 30))
	check(not M.menu.visible, "journal closes")
	Game.save()
	check(Game.has_save(), "saved")
	M.queue_free()
	await w(4)
	Game.world = null
	await boot()
	check(M.title.has_journey, "title offers Continue")
	var card: Control = M.title.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and b.text == "")[0]
	await tap_at(card.get_global_rect().get_center())
	check(M.title == null and Game.P.party.size() == 1 and Game.P.party[0].id == "sowkin", "Continue brings the journey back")
	print("path: %d failed" % bad)
	get_tree().quit(mini(bad, 1))
