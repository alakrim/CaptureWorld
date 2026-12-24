extends Node
## Co-op for up to 6 Wardens over LAN or direct IP. The host runs the wild; every player keeps their own save.

const PORT := 27415
var port := int(OS.get_environment("NET_PORT")) if OS.has_environment("NET_PORT") else PORT   # test runs side by side take their own
signal status_changed(text: String)
var online := false
var names := {}
var _t := 0.0
var _pending: Bonding
var _own_time := []      # a guest's own hour and day: the host's rule while they visit, never in the guest's save
var _held := {}          # host: beast nid -> [guest, until when]: a guest's stone is on it and it stands still

func _ready() -> void:
	multiplayer.peer_connected.connect(_joined); multiplayer.peer_disconnected.connect(_left)
	multiplayer.connected_to_server.connect(func(): online = true; status_changed.emit("Connected"); _enter_as_guest())
	multiplayer.connection_failed.connect(func(): leave(); status_changed.emit("Could not connect")); multiplayer.server_disconnected.connect(func(): leave(); status_changed.emit("The host left"); Game.toast.emit("The host left. You are playing alone.", Color("#ffd0a0")))
func is_authority() -> bool: return not online or multiplayer.is_server()
func me() -> int: return multiplayer.get_unique_id() if online else 1
func host() -> bool:
	var p := ENetMultiplayerPeer.new(); if p.create_server(port, 5) != OK: status_changed.emit("Port %d is busy" % port); return false
	multiplayer.multiplayer_peer = p; online = true; status_changed.emit("Hosting on %s" % ", ".join(addresses())); return true
func join(ip: String) -> bool:
	var p := ENetMultiplayerPeer.new(); if p.create_client(ip, port) != OK: status_changed.emit("Bad address"); return false
	multiplayer.multiplayer_peer = p; status_changed.emit("Connecting..."); return true
## The hour and day that belong in this Warden's own save.
func own_time() -> Array: return _own_time if not _own_time.is_empty() else [Game.P.clock, Game.P.day]
func leave() -> void:
	if is_instance_valid(_pending): _pending.settle(false, {})      # an answer that will never come is a no
	_pending = null; _held.clear()
	if not _own_time.is_empty(): Game.P.clock = _own_time[0]; Game.P.day = _own_time[1]; _own_time = []
	if multiplayer.multiplayer_peer: multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new(); online = false
	if Game.world: var E: Ecosystem = Game.world.eco; for k in E.persons.keys(): if E.persons[k] is RemotePlayer: _drop(k)
	if Game.world: for b in Game.world.eco.beasts: if is_instance_valid(b) and b.kind == Beast.PUPPET: b.queue_free()
	if Game.world: Game.world.main.rekey_self()
func addresses() -> Array:
	return Array(IP.get_local_addresses()).filter(func(a): return a.count(".") == 3 and not a.begins_with("127.") and not a.begins_with("169."))
func _enter_as_guest() -> void:
	_own_time = [Game.P.clock, Game.P.day]
	var E: Ecosystem = Game.world.eco; for b in E.beasts: if is_instance_valid(b) and b.kind == Beast.WILD: b.queue_free()
	Game.world.main.rekey_self()
func _joined(id: int) -> void:
	hello.rpc_id(id, Game.P.name, str(Game.P.get("look", "warden")))
	if multiplayer.is_server(): clock.rpc_id(id, Game.P.clock, Game.P.day)
func _left(id: int) -> void: _drop(id)
func _drop(id: int) -> void:
	if Game.world == null: return
	var E: Ecosystem = Game.world.eco; if E.persons.has(id): E.persons[id].queue_free(); E.persons.erase(id)
	for b in E.beasts: if is_instance_valid(b) and b.owner_id == id and id != me(): b.queue_free()
@rpc("any_peer", "reliable") func hello(n: String, look := "warden") -> void:
	var id := multiplayer.get_remote_sender_id(); if Game.world == null or Game.world.eco.persons.has(id): return
	n = Game.clean_name(n); names[id] = n if n != "" else "Warden"; var r := RemotePlayer.new(); r.peer = id; r.look = look if look in ["warden", "warden_b"] else "warden"; r.nick = names[id]; Game.world.add_child(r); Game.world.eco.persons[id] = r; r.global_position = Game.world.main.player.global_position; r.net_p = r.global_position; Game.toast.emit("%s joined" % names[id], Color("#a8f0ff"))
@rpc("authority", "reliable") func clock(c: float, d: int) -> void: Game.P.clock = c; Game.P.day = d

func _process(dt: float) -> void:
	if not online or Game.world == null or Game.world.main.player == null or multiplayer.get_peers().is_empty(): return
	_t += dt; if _t < 0.1: return
	_t = 0.0; var p: Player = Game.world.main.player; var c := p.companion; var cb := [] if c == null or not is_instance_valid(c) else [c.data.id, c.global_position, c.yaw, c.hp_ratio(), int(c.data.level), c.model.pose, String(c.data.get("name", ""))]
	me_state.rpc(p.global_position, p.yaw, p.crouching, p.downed, cb)
	if multiplayer.is_server():
		clock.rpc(Game.P.clock, Game.P.day)
		for k in _held.keys():
			if Time.get_ticks_msec() < _held[k][1] and _held[k][0] in multiplayer.get_peers(): continue
			var h: Beast = Game.world.eco.by_nid(k); _held.erase(k); if h: h.bonding = false
		for id in multiplayer.get_peers():
			if not Game.world.eco.persons.has(id): continue
			var q: Vector3 = Game.world.eco.persons[id].global_position; var L := []
			for b in Game.world.eco.beasts: if is_instance_valid(b) and b.kind == Beast.WILD and b.global_position.distance_to(q) < 130.0: L.append([b.nid, b.def.num, b.global_position, b.yaw, b.state, b.hp_ratio(), int(b.data.level), b.dead, b.status.keys(), b.bait if b.bait_t > 0 else "", b.stagger > 0, b.bonding, b.echo, b.hunt_number()])
			for i in range(0, maxi(1, L.size()), 7): wild.rpc_id(id, L.slice(i, i + 7), i == 0, L.map(func(x): return x[0]) if i == 0 else [])
@rpc("any_peer", "unreliable_ordered") func me_state(pos: Vector3, yaw: float, cr: bool, dn: bool, cb: Array) -> void:
	var id := multiplayer.get_remote_sender_id(); if Game.world == null or not Game.world.eco.persons.has(id): return
	var r: RemotePlayer = Game.world.eco.persons[id]; r.net_p = pos; r.net_yaw = yaw; r.crouching = cr; r.downed = dn; var E: Ecosystem = Game.world.eco
	if cb.size() < 6 or not DB.beasts.has(cb[0]):
		if r.companion and is_instance_valid(r.companion): r.companion.queue_free()
		r.companion = null; return
	if r.companion == null or not is_instance_valid(r.companion) or r.companion.data.id != cb[0]:
		if r.companion and is_instance_valid(r.companion): r.companion.queue_free()
		var b := Beast.new(); b.owner_id = id; b.nid = -id; E.add_child(b); b.setup(Rules.new_beast(cb[0], cb[4]), Beast.PUPPET, cb[1]); E.beasts.append(b); r.companion = b
	if cb.size() > 6 and cb[6] is String: _tag(r.companion, Game.clean_name(cb[6]))
	r.companion.net_pos = cb[1]; r.companion.net_yaw = cb[2]; r.companion.data.hp = cb[3] * r.companion.max_hp(); r.companion.state = "fly" if cb[5] == "fly" else "idle"; r.companion.dead = cb[3] <= 0.0
# A friend's companion wears its name, if it has one.
func _tag(c: Beast, n: String) -> void:
	if c.data.get("name", "") == n: return
	c.data["name"] = n
	var l: Label3D = c.get_node_or_null("Name")
	if l == null:
		l = Label3D.new(); l.name = "Name"; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.font = UI.display(); l.font_size = 36; l.pixel_size = 0.0045; l.modulate = UI.CREAM; l.outline_modulate = Color(UI.INK, 0.95); l.outline_size = 12; c.add_child(l)
	l.text = n; l.position.y = c.model.crown() + 0.3
@rpc("authority", "unreliable_ordered") func wild(L: Array, first: bool, all: Array) -> void:
	if Game.world == null: return
	var E: Ecosystem = Game.world.eco
	if first: for b in E.beasts: if is_instance_valid(b) and b.kind == Beast.PUPPET and b.owner_id == 0 and not b.nid in all and not b.bonding: b.queue_free()
	for x in L:
		var b := E.by_nid(x[0]); if b == null:
			if x[7] or int(x[1]) < 1 or int(x[1]) > DB.order.size(): continue
			b = Beast.new(); b.nid = x[0]; b.echo = x[12]; E.add_child(b); b.setup(Rules.new_beast(DB.order[x[1] - 1], x[6]), Beast.PUPPET, x[2]); E.beasts.append(b)
		b.net_pos = x[2]; b.net_yaw = x[3]; b.state = x[4]; b.data.hp = x[5] * b.max_hp(); b.dead = x[7]; b.status.clear(); for s in x[8]: b.status[s] = 1.0
		b.bait = x[9]; b.bait_t = 1.0 if x[9] != "" else 0.0; b.stagger = 1.0 if x[10] else 0.0
		if x.size() > 13: b.hear_hunt(float(x[13]))
# a guest's companion hits a wild beast that lives on the host
func send_hit(nid: int, amt: float, st: String, eff: float, crit: bool) -> void: hit.rpc_id(1, nid, amt, st, eff, crit)
@rpc("any_peer", "reliable") func hit(nid: int, amt: float, st: String, eff: float, crit: bool) -> void:
	if not multiplayer.is_server(): return
	var id := multiplayer.get_remote_sender_id(); var b: Beast = Game.world.eco.by_nid(nid); var r: Variant = Game.world.eco.persons.get(id); if b == null or b.dead or b.bonding or b.kind != Beast.WILD or r == null or r.global_position.distance_to(b.global_position) > 60.0: return
	var by: Node3D = r.companion if r.companion and is_instance_valid(r.companion) else r; b.hit(clampf(amt, 0.0, b.max_hp()), by, eff, crit); if st in Beast.STATUS_COL and not b.dead: b.add_status(st, 5.0)
	if b.dead: spoils.rpc_id(id, b.def.num, int(b.data.level), b.echo)
@rpc("authority", "reliable") func spoils(num: int, level: int, echo: bool) -> void: Game.world.main.reward(DB.order[num - 1], level, echo)
func hurt_player(id: int, a: float, nid: int) -> void: if online and multiplayer.is_server(): hurt.rpc_id(id, a, nid)
@rpc("authority", "reliable") func hurt(a: float, nid: int) -> void: Game.world.main.player.take_hit(a, Game.world.eco.by_nid(nid))
# a wild beast of the host strikes a guest's companion: the blow is counted where the companion lives
func hurt_beast(id: int, amt: float, st: String, t: float, eff: float, crit: bool, nid: int) -> void: if online and multiplayer.is_server() and id in multiplayer.get_peers(): hurt_mine.rpc_id(id, amt, st, t, eff, crit, nid)
@rpc("authority", "reliable") func hurt_mine(amt: float, st: String, t: float, eff: float, crit: bool, nid: int) -> void:
	var c: Beast = Game.world.main.player.companion if Game.world else null
	if not is_instance_valid(c) or c.dead: return
	if amt > 0.0: c.hit(amt, Game.world.eco.by_nid(nid), eff, crit)
	if st in Beast.STATUS_COL and not c.dead: c.add_status(st, t)
## A guest's stone has landed: the host's beast stands still for it, for as long as a ritual can take.
func hold(nid: int, on: bool) -> void: if online and not multiplayer.is_server(): held.rpc_id(1, nid, on)
@rpc("any_peer", "reliable") func held(nid: int, on: bool) -> void:
	if not multiplayer.is_server() or Game.world == null: return
	var id := multiplayer.get_remote_sender_id(); var b: Beast = Game.world.eco.by_nid(nid)
	if on and b and b.kind == Beast.WILD and not b.dead and not b.bonding and not b.echo: b.bonding = true; b.vel = Vector3.ZERO; b.state = "alert"; b.target = null; _held[nid] = [id, Time.get_ticks_msec() + 14000]
	elif not on and _held.has(nid) and _held[nid][0] == id: _held.erase(nid); if b: b.bonding = false
func ask_bond(nid: int, c: float, who: Bonding) -> void: _pending = who; bond.rpc_id(1, nid, c)
@rpc("any_peer", "reliable") func bond(nid: int, c: float) -> void:
	if not multiplayer.is_server(): return
	var id := multiplayer.get_remote_sender_id(); var b: Beast = Game.world.eco.by_nid(nid)
	if b and _held.has(nid) and _held[nid][0] == id: _held.erase(nid); b.bonding = false
	if b == null or b.dead or b.bonding or b.echo or b.kind != Beast.WILD: bonded.rpc_id(id, false, {}); return
	var ok := randf() < clampf(c, 0.0, 0.92) and b.global_position.distance_to(Game.world.eco.persons[id].global_position if Game.world.eco.persons.has(id) else b.global_position) < 45.0
	if ok: var d: Dictionary = b.data.duplicate(true); b.dead = true; Game.world.eco.shift_abundance(d.id, -0.06); b.queue_free(); bonded.rpc_id(id, true, d)
	else: b.wary += 1; b.settled = 0.0; b._provoked(Game.world.eco.persons.get(id)); b.enraged = 16.0; bonded.rpc_id(id, false, {})
@rpc("authority", "reliable") func bonded(ok: bool, d: Dictionary) -> void: if is_instance_valid(_pending): var who := _pending; _pending = null; who.settle(ok and DB.beasts.has(d.get("id", "")), d)
func bait(item: String, p: Vector3) -> void:
	if is_authority(): Game.world.eco.drop_bait(item, p)
	else: drop.rpc_id(1, item, p)
@rpc("any_peer", "reliable") func drop(item: String, p: Vector3) -> void: if multiplayer.is_server() and DB.items.get(item, {}).get("kind", "") in ["bait", "lure"] and Game.world.eco.baits.size() < 40: Game.world.eco.drop_bait(item, p)
func show_move(id: String) -> void: if online: moved.rpc(id)
@rpc("any_peer", "unreliable") func moved(id: String) -> void:
	var r: Variant = Game.world.eco.persons.get(multiplayer.get_remote_sender_id()) if Game.world else null
	if r and r.companion and is_instance_valid(r.companion) and DB.moves.has(id): r.companion.model.strike(DB.moves[id].kind); if FX.one.on: FXElements.charge(FX.one, r.companion, DB.moves[id].element, DB.moves[id].kind, 0.2)
