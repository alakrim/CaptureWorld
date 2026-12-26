extends "res://src/tools/play.gd"
## How many calls the interface costs, piece by piece, and its picture on plain ground: tools/hud_draws.sh outdir
var out := ""
func _ready() -> void:
	out = OS.get_cmdline_user_args()[0]; Input.emulate_touch_from_mouse = true
	for n in OS.get_environment("SCENES").split(","): await scene(n)
	get_tree().quit()
func draws() -> int: return RenderingServer.viewport_get_render_info(get_viewport().get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
func scene(name: String) -> void:
	seed(7); M = load("res://scenes/main.tscn").instantiate(); Game.new_profile("Aren", "ignis"); Game.P.settings["ui"] = 1.3; add_child(M); M.start(); await w(2)
	Game.P.clock = 0.40; Game.P.hints = {"move": true, "look": true, "jump": true, "run": true}; Game.P.level = 12; Game.P.stamina = 60.0; Game.P.hp = 80.0
	for id in ["sowkin", "ewerlin", "warrenok"]: Game.P.party.append(Rules.new_beast(id, 6))
	Game.P.party[0] = Rules.new_beast("ignis", 14); Game.P.party[0].bond = 55.0; Game.P.party[2].hp = 0.0; Game.give("stone_rough", 4); M.summon()
	if name != "village": tp(95, 260, -0.7)
	if name == "fight":
		var f := foe("flora_grazor", 14, 9.0, 1.0); f.yaw = M.player.cam_yaw + PI * 0.8; await w(3); M.player.set_lock(f); M.order_toggle(); await w(75)
	else: await w(110)
	await grab(); M.process_mode = Node.PROCESS_MODE_DISABLED; Engine.time_scale = 0.0
	get_viewport().disable_3d = true; RenderingServer.set_default_clear_color(Color("#7f9a86")); M.hud.visible = true
	var im := await grab(); im.save_png("%s/%s.png" % [out, name]); var all := draws(); print("HUD %s: %d calls" % [name, all])
	var st: Array = [M.hud]; var list: Array = []
	while not st.is_empty():
		var n: Node = st.pop_back(); st.append_array(n.get_children())
		if n is CanvasItem and n != M.hud and n.is_visible_in_tree() and (n is Pane or n.get_child_count() == 0): list.append(n)
	list.append_array(M.ui.get_children().filter(func(c): return c is CanvasItem and c != M.hud and c.visible))
	for n in list:
		n.visible = false; await grab(); var d := all - draws(); n.visible = true
		if d > 0: print("HUD    %4d  %s" % [d, (n.get_script().get_global_name() if n.get_script() else n.get_class()) + (" " + n.key if n is HudButton else "")])
	Engine.time_scale = 1.0; get_viewport().disable_3d = false; _beat = 0; M.queue_free(); M = null; Game.world = null
	for i in 3: await get_tree().process_frame
