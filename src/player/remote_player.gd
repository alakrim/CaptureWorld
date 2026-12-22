class_name RemotePlayer extends Player
## Another Warden seen over the network.
var net_p := Vector3.ZERO
var net_yaw := 0.0
var nick := ""
func _ready() -> void:
	model = make_human("warden_b" if peer % 2 == 0 else "warden", self); var l := Label3D.new(); l.text = nick; l.position.y = 2.15; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.font = UI.display(); l.font_size = 44; l.pixel_size = 0.0045; l.modulate = UI.CREAM; l.outline_modulate = Color(UI.INK, 0.95); l.outline_size = 14; l.name = "Tag"; add_child(l)
func _process(dt: float) -> void:
	_t += dt; var d := net_p - global_position
	if d.length() > 15.0: global_position = net_p
	else: global_position += d * minf(1.0, dt * 9.0)
	speed_now = lerpf(speed_now, d.length() * 9.0, 0.2); yaw = lerp_angle(yaw, net_yaw, minf(1.0, dt * 9.0)); model.rotation.y = yaw; pose(dt)
func take_hit(a: float, by: Beast, _env := false) -> void: Net.hurt_player(peer, a, by.nid if by else 0)
