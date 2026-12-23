class_name SoloPause extends Node
## Playing alone, the world holds its breath while the journal or a conversation is open. With a friend
## in it, it never does. Music, menus and the talk itself go on.

var main: Node
var _talking := false

func _init() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS

static func company() -> bool:
	return Net.online and (not Net.multiplayer.is_server() or not Net.multiplayer.get_peers().is_empty())

var _wired := false

# at once when a page opens or shuts, and every frame for a friend coming or going
func _process(_dt: float) -> void:
	if main.menu == null or main.dialog == null: return
	if not _wired:
		_wired = true
		for page: Control in [main.menu, main.dialog]: page.visibility_changed.connect(_look)
	_look()

func _look() -> void:
	if not is_inside_tree(): return
	var want: bool = (main.menu.visible or main.dialog.visible) and main.player != null and not company()
	# in a conversation the Warden, the lens and the villagers stay awake: it is a scene, not a stop
	var talk: bool = want and main.dialog.visible
	if talk != _talking:
		_talking = talk
		var mode := Node.PROCESS_MODE_ALWAYS if talk else Node.PROCESS_MODE_INHERIT
		if main.player: main.player.process_mode = mode
		if main.life: main.life.process_mode = mode
	if get_tree().paused != want: get_tree().paused = want

func _exit_tree() -> void:
	get_tree().paused = false
