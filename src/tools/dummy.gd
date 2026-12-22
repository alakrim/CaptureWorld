extends Player
func _ready() -> void: model = make_human(get_meta("look", "warden"), self)
func _process(_dt: float) -> void: pass
