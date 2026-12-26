class_name Player extends Node3D
## The local Warden: movement, camera, survival, gathering, throwing, riding.

const SKINS := ["warden", "warden_b"]
var peer := 1
var companion: Beast
var skel: Skeleton3D
var mat: ShaderMaterial
var _b := {}
var _rest := {}
var cam: Camera3D
var cam_yaw := 0.0
var cam_pitch := -0.15
var cam_dist := 3.4
var _near := 0.0          # how much closer the lens has come for a run
var _battle := 0.0
var _duel := 0.0               # how far the lens has gone over to the duel: both beasts large in the middle, the Warden at the left
var _duel_at := Vector3.INF    # what it looks at then
var _duel_far := 7.0
var seat_back := 0.0
var move_in := Vector2.ZERO    # from HUD stick or keys
var sprint := false
var crouching := false
var speed_now := 0.0
var vy := 0.0
var grounded := true
var gliding := false
var swimming := false
var climbing := false
var _ripple := 0.0
var grade := 0.0               # how steeply the ground rises ahead: 1 is a slope of 45 degrees
var steer := Steering.new()    # how speed and facing change on foot
var afoot := false             # it is the legs that carry the Warden just now
var _want := Vector3.ZERO
var pivot: float:              # an about-turn on the planted foot, from 0 to 1
	get: return steer.pivot if afoot else 0.0
var looked := 9.0              # seconds since the player last turned the view by hand
var _focus := Vector3.INF      # the point the lens circles, a soft copy of where the Warden is
var _hill := 0.0               # how much the lens tips with the slope it looks along, so the feet stay in the picture
var _leap := 0.0               # a jump asked for a moment too early still counts
var _air_t := 0.0              # and so does one a moment too late
var _cut := false
var _was_held := false
var _room := 1.0             # how much of its distance the lens has before stone gets in the way
const CLIMB := 2.0
var _face := Vector2.ZERO      # the way out of the cliff the Warden hangs on
var _on_ledge := false         # stands on the turf of a cliff, not on the terrain below it
var _edge_v := 0.0              # how fast the Warden moves along the face
var _let := 0.0                # for a moment after letting go, hands do not catch the stone again
var riding := false
var downed := false
var yaw := 0.0
var vel := Vector3.ZERO
var lock: Beast
var roll := 0.0
var act := 0.0                 # arm swing
var exposure := 0.0
var _t := 0.0
var _hurt := 0.0
var motion: WardenMotion
var _regen := 0.0
var _step := 0.0
var _near_t := 0.0
var stick_test := Vector2.ZERO # scripted input for tests
var drive := Vector2.INF        # the same, but also able to say "let go"
var busy := false              # bonding ritual or menu
var model: Node3D

func _ready() -> void:
	model = make_human(Game.P.look, self); (skel.get_node("Body") as MeshInstance3D).lod_bias = World.lod_from(get_viewport(), 1.9 if Game.quality == 2 else 1.4, Folk.LODS[0]); cam = Camera3D.new(); cam.fov = 55; cam.near = 0.1; cam.far = 2600.0; cam.top_level = true; add_child(cam); cam.make_current(); yaw = 0.0; cam_yaw = -0.10; cam_dist = Game.zoom()
func make_human(n: Variant, into: Node3D) -> Node3D:
	var m := Folk.make(n); into.add_child(m); skel = m.get_node("Bones"); mat = (skel.get_node("Body") as MeshInstance3D).material_override
	for i in skel.get_bone_count(): _b[skel.get_bone_name(i)] = i; _rest[skel.get_bone_name(i)] = skel.get_bone_rest(i).origin
	motion = WardenMotion.new(self); motion.on_step = _stepped; motion.on_stroke = _stroked; return m
## for what people hold and fly: painted like them, in its own colours
static func human_mat() -> ShaderMaterial:
	var a := ShaderMaterial.new(); a.shader = load("res://shaders/beast.gdshader"); BeastModel.dress_skin(a, "human", 1.0 if Game.quality > 0 else 0.0); if Game.quality > 0: var o := ShaderMaterial.new(); o.shader = load("res://shaders/outline.gdshader"); o.render_priority = -1; o.set_shader_parameter("width", 0.7); a.next_pass = o
	return a

func _process(dt: float) -> void:
	if not is_instance_valid(lock) or lock.dead or lock.global_position.distance_to(global_position) > 48.0: if lock != null: set_lock(null)
	_t += dt; _keys(); if not downed: _survive(dt); _move(dt); _face_speaker(dt)
	_carry_light(dt)
	_camera(dt); _watch(); pose(dt); Game.world.update_focus(global_position); Game.P.pos = [global_position.x, global_position.y, global_position.z]
## A lantern in the pack lights itself when it grows dark: one small warm light at the hip, no shadows.
var _lantern: OmniLight3D
func _carry_light(dt: float) -> void:
	var dark := Game.count("lantern") > 0 and Rooms.here.is_empty() and (Game.indoors or Game.is_night() or int(DB.biomes[Game.biome].get("dark", 0)) > 0)
	if _lantern == null:
		if not dark or Game.world.headless: return
		_lantern = OmniLight3D.new(); _lantern.light_color = Color("#ffcf8a"); _lantern.omni_range = 11.0; _lantern.omni_attenuation = 1.3; _lantern.light_energy = 0.0; _lantern.light_specular = 0.0; add_child(_lantern)
	_lantern.light_energy = move_toward(_lantern.light_energy, (0.85 + 0.04 * sin(_t * 9.0) * sin(_t * 5.3)) if dark else 0.0, dt * 0.8); _lantern.visible = _lantern.light_energy > 0.01
	_lantern.position = Vector3(0.0, 1.5 + model.position.y, 0.0) + model.global_basis.orthonormalized() * Vector3(0.45, 0.0, -0.35)
func _keys() -> void:
	if busy: move_in = Vector2.ZERO; return
	var k := Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	var hud: HUD = Game.world.main.hud
	if drive != Vector2.INF: move_in = drive
	elif stick_test != Vector2.ZERO: move_in = stick_test
	elif k != Vector2.ZERO: move_in = k.normalized(); sprint = Input.is_physical_key_pressed(KEY_SHIFT)
	elif hud and hud.stick_id == -1:
		var j := Vector2(FocusNav.axis(JOY_AXIS_LEFT_X), FocusNav.axis(JOY_AXIS_LEFT_Y))
		move_in = j.limit_length(1.0) if j.length() > 0.22 else Vector2.ZERO
		if j.length() > 0.22: sprint = j.length() > 0.95; hud.hints.device = "pad"
# ---- conversation: over the Warden's shoulder at whoever is speaking ----
var talk_with: Node3D
var _talk_k := 0.0
var _talk_side := 1.0
var _talk_cam := Transform3D.IDENTITY

func talk_to(n: Node3D) -> void:
	talk_with = n
	var f := _toward(n)
	var r := f.cross(Vector3.UP)
	# stand the lens on the side away from the companion, unless something is in the way there
	_talk_side = 1.0
	if companion and is_instance_valid(companion) and (companion.global_position - global_position).dot(r) > 0.0: _talk_side = -1.0
	var back := global_position - f * 2.35
	if _crowded(back + r * _talk_side * 1.15) and not _crowded(back - r * _talk_side * 1.15): _talk_side = -_talk_side

func _toward(n: Node3D) -> Vector3:
	var d := n.global_position - global_position
	d.y = 0.0
	return d.normalized() if d.length() > 0.05 else Vector3(-sin(yaw), 0, -cos(yaw))

func _crowded(at: Vector3) -> bool:
	return Game.world.solids_near(at, 0.3).any(func(s): return Vector2(s[0].x - at.x, s[0].z - at.z).length() < s[1] + 0.3)

# turns to the speaker, and steps back if standing on their toes
func _face_speaker(dt: float) -> void:
	if talk_with == null or not is_instance_valid(talk_with): return
	var f := _toward(talk_with)
	var apart := Vector2(talk_with.global_position.x - global_position.x, talk_with.global_position.z - global_position.z).length()
	if apart < 1.7:
		global_position -= f * minf(dt * 2.5, 1.7 - apart)
		global_position.y = Game.world.height_at(global_position.x, global_position.z)
	yaw = lerp_angle(yaw, atan2(-f.x, -f.z), minf(1.0, dt * 8.0))
	model.rotation.y = yaw

func _talk_camera(dt: float) -> void:
	var on := talk_with != null and is_instance_valid(talk_with)
	_talk_k = move_toward(_talk_k, 1.0 if on else 0.0, dt * 4.0)
	if _talk_k <= 0.0: return
	if on:
		var f := _toward(talk_with)
		var eye := global_position - f * 2.35 + f.cross(Vector3.UP) * _talk_side * 1.15
		eye.y = maxf(global_position.y, Game.world.height_at(eye.x, eye.z)) + 1.95
		var at := talk_with.global_position.lerp(global_position, 0.1)
		at.y = talk_with.global_position.y + 0.8
		_talk_cam = Transform3D(Basis.looking_at(at - eye), eye)
	var k := smoothstep(0.0, 1.0, _talk_k)
	cam.global_transform = cam.global_transform.interpolate_with(_talk_cam, k)
	cam.fov = lerpf(cam.fov, 42.0, k)

# The head turns to the locked beast, or to the companion now and then while standing still.
func _watch() -> void:
	var at: Node3D = lock if lock else (companion if is_instance_valid(companion) and not riding and speed_now < 0.3 and sin(_t * 0.4) > 0.55 else null); if at == null: motion.look = Vector2.ZERO; return
	var d := at.global_position - global_position; var h: float = (at as Beast).model.height() * 0.6 - 1.5; motion.look = Vector2(clampf(wrapf(atan2(-d.x, -d.z) - yaw, -PI, PI), -1.2, 1.2), clampf((d.y + h) / maxf(d.length(), 1.0), -0.6, 0.6))
func set_lock(b: Beast) -> void: lock = b; if b: Game.see(b.data.id)
## The next beast to hold: the one most in view, those that fight first; with nothing ahead, whoever is attacking from behind.
## With no other about, the one held already stays.
func cycle_lock() -> void:
	var fw := -cam.global_basis.z; var best: Beast = null; var bs := -9.0
	for b in Game.world.eco.near(global_position, 40.0):
		if b.kind == Beast.COMPANION or b == lock or b.dead or (b.kind == Beast.PUPPET and b.owner_id != 0): continue
		var d: Vector3 = b.global_position - global_position; var s := fw.dot(d.normalized()) * 1.4 - d.length() / 40.0 + (0.5 if b.state == "fight" else 0.0)
		if s > bs and fw.dot(d.normalized()) > 0.1: bs = s; best = b
	if best == null:
		for b: Beast in CombatMarks.attackers(self): if b != lock and (best == null or b.global_position.distance_to(global_position) < best.global_position.distance_to(global_position)): best = b
	if best: set_lock(best)

func _move(dt: float) -> void:
	var W: World = Game.world; var P: Dictionary = Game.P; var p := global_position; var g := W.height_at(p.x, p.z); var n := W.normal_at(p.x, p.z) if not _on_ledge else Vector3.UP; _on_ledge = false
	var dir := Vector3(move_in.x, 0, move_in.y).rotated(Vector3.UP, cam_yaw); var mag := minf(1.0, move_in.length()); roll = maxf(0.0, roll - dt * 2.2)
	# half a push walks, more runs: in between there is no gait, so the legs are never caught half way
	var spd := (WALK * minf(1.0, mag / 0.5) if mag < 0.5 else lerpf(WALK, RUN, smoothstep(0.5, 0.68, mag))); if crouching: spd = minf(spd, SNEAK)
	var mount := riding and is_instance_valid(companion) and not companion.dead; var rk := ""
	var hurry: bool = sprint and mag > 0.5 and P.stamina > 1.0 and not crouching
	if hurry: spd = SPRINT; P.stamina = maxf(0.0, P.stamina - dt * ((2.4 if Traits.id(companion) == "fleet" else 4.0) if mount else 7.0))
	if P.food <= 0.0: spd *= 0.75
	if mount: rk = companion.def.ride if companion.def.ride else ""; spd = mag * companion.run_speed() * (1.55 if hurry else 1.1) * (1.12 if Traits.id(companion) == "fleet" else 1.0)
	elif riding: dismount()
	swimming = g < -1.1 and p.y < 0.1 and not mount
	if swimming: spd = mag * (3.7 if sprint else 2.6); P.stamina = maxf(0.0, P.stamina - dt * ((8.0 if sprint else 4.0) if mag > 0 else 1.5)); if P.stamina <= 0.0: take_hit(dt * 9.0, null, true)
	if roll > 0.0 and not mount: spd = lerpf(5.0, 12.5, roll); if dir == Vector3.ZERO: dir = Vector3(-sin(yaw), 0, -cos(yaw))
	if gliding: spd = maxf(spd, 6.0) * 1.35; if mag < 0.1: dir = Vector3(-sin(yaw), 0, -cos(yaw))
	var uphill := -(n.x * dir.x + n.z * dir.z) / maxf(0.2, n.y) / maxf(0.01, dir.length()) if grounded and not mount and not swimming else 0.0; grade = lerpf(grade, clampf(uphill, -1.0, 1.0), minf(1.0, dt * 6.0))
	if roll <= 0.0: spd *= clampf(1.0 - grade * 0.38, 0.62, 1.08)
	var want := dir.normalized() * spd if dir.length() > 0.01 else Vector3.ZERO
	afoot = roll <= 0.0 and not mount and not swimming and not gliding and grounded and vault <= 0.0; _want = want if afoot else Vector3.ZERO
	if not afoot: steer.pivot = 0.0
	if roll > 0.0 and not mount: vel = want
	elif mount: _steer(want, dt, 15.0, 20.0, lerpf(6.5, 2.9, clampf(vel.length() / 16.0, 0.0, 1.0)))
	elif swimming: _steer(want, dt, 7.0, 5.0, 5.0)
	elif gliding: _steer(want, dt, 7.0, 4.0, 2.4)
	elif not grounded: vel = vel.lerp(want, 1.0 - exp(-dt * (2.6 if mag > 0.05 else 0.7)))
	else:
		var was := vel.length(); var turned := steer.pivot; steer.prefer = motion.feet.landing(); vel = steer.go(vel, want, yaw, dt, not climbing)
		if turned <= 0.0 and steer.pivot > 0.0 and was > 4.0: _skid(vel.normalized(), was)
	# steep ground: climb with stamina, otherwise slide
	var hung := climbing and _face != Vector2.ZERO; climbing = false
	if grounded and not mount and n.y < 0.62 and not swimming:
		var into := vel.dot(Vector3(n.x, 0, n.z).normalized())
		if into < -0.3 and P.stamina > 0.5: climbing = true; vel *= 0.36; P.stamina -= dt * 10.0
		elif into < 0.2: vel += Vector3(n.x, 0, n.z).normalized() * dt * 26.0
	var np := p + vel * dt
	if p.x < Caves.EAST: np.x = clampf(np.x, -1590, 1590); np.z = clampf(np.z, -1590, 1590)
	var gh := W.height_at(np.x, np.z); if mount and rk != "flying" and gh < -0.6 and rk != "water" and gh < g: np.x = p.x; np.z = p.z; gh = g
	if vault > 0.0: _over(dt); return
	# a deck or a quay is a wall from below: whoever swims or stands beside it climbs out over its edge
	if Towns.deck_at(np.x, np.z) > p.y + 0.6:
		if mag > 0.5 and _climb_out(p, dir.normalized()): return
		if Towns.deck_at(p.x, np.z) <= p.y + 0.6: np.x = p.x
		elif Towns.deck_at(np.x, p.z) <= p.y + 0.6: np.z = p.z
		else: np.x = p.x; np.z = p.z
		gh = W.height_at(np.x, np.z)
	if hung: np -= Vector3(_face.x, 0, _face.y) * 0.08      # keeps hold of a face that leans back
	np = W.collide(np, 0.35 if not mount else companion.model.radius() * 0.6); gh = W.height_at(np.x, np.z)
	if not W.low.is_empty() and mag > 0.5 and roll <= 0.0 and not climbing and not swimming and not gliding and _vault_from(p, dir.normalized(), W.low): return
	if not mount and not swimming: var ledge := W.ledge_at(np); if ledge > gh + 0.02: gh = maxf(gh, minf(ledge, p.y + dt * 6.0)); _on_ledge = p.y < ledge + 0.3      # the turf and ledges of the cliffs carry the Warden, in short steps
	# a cliff face: press on and the Warden goes up it, hand over hand, and swings over the brow
	var face := W.stone_out; var press := -Vector2(want.x, want.z).dot(face) if face != Vector2.ZERO else 0.0; var cling := false; var rise := 0.0; _let = maxf(0.0, _let - dt)
	if not mount and not swimming and not gliding and roll <= 0.0 and act <= 0.0 and _let <= 0.0:
		var into := clampf(press / maxf(spd, 0.1), -1.0, 1.0)
		if face != Vector2.ZERO and P.stamina > 0.5 and (press > 0.6 or hung and p.y - gh > 0.45):
			# up with the stick, down with it, along the face, or just hanging there to catch a breath
			cling = true; climbing = true; _face = face; rise = CLIMB * clampf(into * 1.4, -1.0, 1.0) if absf(into) > 0.2 else 0.0
			var right := Vector2(-face.y, face.x); var along := Vector2(want.x, want.z).dot(right) / maxf(spd, 0.1); var aside := Vector3(right.x, 0, right.y) * signf(along)
			var go := CLIMB * 0.75 * along if absf(along) > 0.35 and W.stone_gap(p + aside * 0.7 + Vector3(0, 1.0, 0), face) < 1.0 else 0.0
			_edge_v = move_toward(_edge_v if hung else 0.0, go, dt * 9.0); vel = Vector3(right.x, 0, right.y) * _edge_v; P.stamina = maxf(0.0, P.stamina - dt * (7.0 if absf(rise) + absf(go) > 0.3 else 2.5))
		elif face == Vector2.ZERO and hung and grounded and press >= 0.0 and Vector2(want.x, want.z).dot(_face) <= 0.0: vy = 4.4; grounded = false; vel = Vector3(-_face.x, 0, -_face.y) * 4.2; p.y += 0.36; _face = Vector2.ZERO; Sfx.play("flap", 1.0, -16)
	if face == Vector2.ZERO and not climbing: _face = Vector2.ZERO
	var floor_y := maxf(gh, -0.80 if swimming else -0.95) if not mount else maxf(gh, 0.0 if rk == "flying" else -0.4)
	if mount and rk == "flying": var up := (1.0 if jump_held else 0.0) - (1.0 if crouching else 0.0); vy = lerpf(vy, up * 6.0 - (0.0 if mag > 0.2 or up != 0 else 2.0), dt * 3.0); np.y = maxf(floor_y, p.y + vy * dt); grounded = np.y <= floor_y + 0.1
	elif cling: vy = 0.0; gliding = false; grounded = true; np.y = maxf(p.y + dt * rise, floor_y)
	else:
		# up quickly, down more quickly, and a short press makes a short hop
		vy -= dt * (21.0 if vy > 0.0 else 27.0) * (2.1 if _cut and vy > 1.5 else 1.0)
		if _was_held and not jump_held: _cut = true
		_was_held = jump_held
		if face != Vector2.ZERO and vy < -5.0: vy = -5.0            # out of breath: down the stone on heels and hands
		gliding = jump_held and vy < 0.0 and not grounded and Game.count("glider") > 0 and P.stamina > 0.0 and not mount and p.y - floor_y > 1.0
		if gliding: vy = maxf(vy, -1.7); P.stamina -= dt * 3.0
		np.y = p.y + vy * dt
		if np.y <= floor_y + (0.35 + speed_now * dt * 0.8 if grounded and vy <= 0.0 else 0.0):
			if not grounded and vy < -17.5: take_hit((-vy - 17.5) * 6.0, null, true)
			if not grounded and vy < -4.0: FX.one.land_puff(np, -vy)
			np.y = floor_y; vy = 0.0; grounded = true
		else: grounded = false
	_air_t = 0.0 if grounded else _air_t + dt; _leap = maxf(0.0, _leap - dt)
	if _leap > 0.0 and grounded and not cling: _take_off(); np.y += 0.37
	if swimming or (mount and np.y < -0.05 and gh < -0.4):
		_ripple -= dt * (1.0 + minf(speed_now, 6.0) * 0.35)
		if _ripple <= 0.0: _ripple = 0.9; FX.one.ripple(np, 0.75 if not mount else companion.model.radius() * 1.3)
	speed_now = Vector2(vel.x, vel.z).length(); global_position = np; P.stats.walked = float(P.stats.walked) + speed_now * dt; _step += speed_now * dt
	if _step > 25.0: Game.journal.emit("travel", "any", _step, {}); _step = 0.0
	if afoot and not cling and (pivot > 0.0 or vel.length() > 0.12 or _want != Vector3.ZERO): yaw = steer.face(yaw, steer.heading if vel.length() < 2.5 and _want != Vector3.ZERO else Steering.angle(vel), dt)
	elif vel.length() > 0.3 and not cling and not afoot: yaw = lerp_angle(yaw, atan2(-want.x, -want.z) if want != Vector3.ZERO and vel.length() < 2.5 else atan2(-vel.x, -vel.z), 1.0 - exp(-dt * (15.0 if not mount else 9.0)))
	elif cling: yaw = lerp_angle(yaw, atan2(face.x, face.y), minf(1.0, dt * 10.0))
	elif lock and not swimming: var d := lock.global_position - np; yaw = lerp_angle(yaw, atan2(-d.x, -d.z), minf(1.0, dt * 10.0))
	model.rotation.y = yaw
	if mount: companion.global_position = np; companion.yaw = yaw; companion.model.rotation.y = yaw; companion.model.speed = speed_now; companion.alt = 0.0; companion.model.pose = "fly" if rk == "flying" and not grounded else ("swim" if rk == "water" and gh < 0 else "idle"); var st: Vector3 = companion.model.seat(); var bs := companion.model.motion.back_shift(); model.position.y = st.x - 0.72 + bs.y * 0.9; motion.ride_width = clampf(float(companion.model.geo.half) * companion.model.size * 1.1, 0.3, 1.0); model.position = Vector3(0, model.position.y, 0) + Basis(Vector3.UP, yaw) * Vector3(0, 0, st.z); seat_back = st.y - st.z; companion.carried(dt)
	else: model.position = Vector3.ZERO
const SNEAK := 1.75; const WALK := Steering.WALK; const RUN := Steering.RUN; const SPRINT := Steering.SPRINT
# what the feet ask about the next moments. Whoever is not steered here simply goes on as before.
func peek(t: float) -> Array:
	if afoot: return steer.peek(vel, _want, yaw, t)
	var on := Vector3(-sin(model.rotation.y), 0, -cos(model.rotation.y)) * speed_now; return [on * t, on, model.rotation.y]
func goal_now() -> float: return _want.length() if afoot else speed_now
func gain_now() -> float: return steer.gain if afoot else 0.0
func way_wanted() -> Vector3: return _want.normalized() if afoot else Vector3.ZERO
func way_angle() -> float: return steer.heading if afoot and _want != Vector3.ZERO else model.rotation.y
func turn_side() -> float: return steer.side
## Heading and pace are steered apart: the body swings round to the new way while it keeps its pace, brakes hard and
## turns on the spot when asked to go back, and gathers or loses speed by a steady push instead of trailing behind.
func _steer(want: Vector3, dt: float, push: float, brake: float, swing_rate: float) -> void:
	var v := vel.length(); var goal := want.length()
	if goal < 0.01: vel = vel.normalized() * move_toward(v, 0.0, brake * dt) if v > 0.01 else Vector3.ZERO; return
	var to := atan2(want.x, want.z); var at := atan2(vel.x, vel.z) if v > 0.4 else to; var off := wrapf(to - at, -PI, PI)
	if absf(off) > 2.0 and v > 2.2: vel = vel.normalized() * move_toward(v, 0.0, brake * 1.5 * dt); return
	if v < 1.2 or absf(off) > 2.0: at = to
	else: at += clampf(off, -swing_rate * dt, swing_rate * dt)
	goal *= 1.0 - 0.30 * clampf(absf(off) / 1.6, 0.0, 1.0); v = move_toward(v, goal, (push if goal > v else brake * 0.6) * dt); vel = Vector3(sin(at), 0, cos(at)) * v
func _skid(way: Vector3, v: float) -> void:
	if Game.world.headless: return
	FX.one.skid(global_position + way * 0.35, way, clampf(v / SPRINT, 0.3, 1.0)); Sfx.step(global_position, -17.0)
var jump_held := false
func jump() -> void:
	if busy or downed: return
	if swimming: vy = 6.0; grounded = false; global_position.y += 0.2
	elif climbing and _face != Vector2.ZERO:
		# off the wall: away from it when the stick says so or says nothing, else a leap to a higher hold
		var up := Vector2(-sin(cam_yaw), -cos(cam_yaw)) * -move_in.y + Vector2(cos(cam_yaw), -sin(cam_yaw)) * move_in.x; var away := up.dot(_face) > -0.3
		if Game.P.stamina <= 6.0: return
		Game.P.stamina -= 6.0; vy = 6.2 if away else 6.6; vel = Vector3(_face.x, 0, _face.y) * (5.0 if away else 0.0); _let = 0.5 if away else 0.22; climbing = false; grounded = false; _cut = false; _was_held = jump_held; global_position.y += 0.05; Sfx.play("flap", 1.0, -14)
	elif riding and companion.def.ride == "flying": return
	elif grounded or _air_t < 0.12 and vy <= 0.0: _take_off(); global_position.y += 0.37
	else: _leap = 0.13
func _take_off() -> void:
	_leap = 0.0
	if Game.P.stamina <= 4.0: return
	vy = 7.9; grounded = false; _cut = false; _was_held = jump_held; Game.P.stamina -= 4.0; Sfx.play("flap", 1.0, -14)
func dodge() -> void:
	if climbing and _face != Vector2.ZERO: _let = 0.5; climbing = false; grounded = false; vel = Vector3(_face.x, 0, _face.y) * 1.6; return      # lets go
	if roll <= 0.0 and Game.P.stamina > 14.0 and grounded and not riding: roll = 1.0; Game.P.stamina -= 14.0; FX.one.skid(global_position, Vector3(sin(yaw), 0, cos(yaw)), 0.7); Sfx.play("roll", 1.0, -10)
## Over a low wall or fence with one hand on it. `vault` runs from 0 to 1; the way is known before it begins.
var vault := 0.0
var _va := Vector3.ZERO; var _vb := Vector3.ZERO; var _vt := 0.5; var _vtop := 0.0
var vault_hand := Vector3.ZERO      # where the hand rests on the wall
func _vault_from(p: Vector3, dir: Vector3, over: Array) -> bool:
	var to := Vector3(over[0].x - p.x, 0, over[0].z - p.z).normalized()
	if dir.dot(to) < 0.45 or Game.P.stamina < 3.0: return false
	var end: Vector3 = Game.world.beyond(p, dir); if end == Vector3.INF: return false
	_va = p; _vb = end; _vtop = over[0].y + over[2]; vault = 0.001; vy = 0.0; grounded = false
	var pace := maxf(Vector2(vel.x, vel.z).length(), 4.6); _vt = clampf(p.distance_to(end) / pace, 0.46, 0.80); vel = dir * maxf(pace, RUN * 0.9); yaw = atan2(-dir.x, -dir.z)
	var mid := p.lerp(end, 0.46) + Vector3(-dir.z, 0, dir.x) * 0.30; vault_hand = Vector3(mid.x, _vtop, mid.z)
	if not riding: Game.P.stamina = maxf(0.0, Game.P.stamina - 4.0); motion.vault_side = 1.0
	if riding and is_instance_valid(companion): companion.model.motion.leap(_vt) if companion.model.motion.has_method("leap") else null
	Sfx.play("flap", 1.05, -14); return true
## Out of the water onto the planks.
func _climb_out(p: Vector3, dir: Vector3) -> bool:
	var end := p + dir * 1.5; var y := Towns.deck_at(end.x, end.z)
	if y < p.y + 0.4 or y > p.y + 2.8 or Game.P.stamina < 3.0 or Game.world.in_stone(Vector3(end.x, y + 0.6, end.z), 0.2): return false
	end.y = y; _va = p; _vb = end; _vtop = y + 0.35; vault = 0.001; vy = 0.0; grounded = false; _vt = 0.85; vel = dir * 1.8; yaw = atan2(-dir.x, -dir.z)
	vault_hand = p + dir * 0.7 + Vector3(-dir.z, 0, dir.x) * 0.28; vault_hand.y = y; motion.vault_side = 1.0; Game.P.stamina = maxf(0.0, Game.P.stamina - 3.0); Sfx.play("flap", 1.05, -14); return true
func _over(dt: float) -> void:
	vault += dt / _vt; var k := clampf(vault, 0.0, 1.0); var mount := riding and is_instance_valid(companion)
	var at := _va.lerp(_vb, k); at.y += 4.0 * k * (1.0 - k) * maxf(0.3, _vtop - lerpf(_va.y, _vb.y, 0.5) + (0.35 if mount else -0.46))
	global_position = at; speed_now = _va.distance_to(_vb) / _vt; model.rotation.y = yaw
	if mount: companion.global_position = at; companion.yaw = yaw; companion.model.rotation.y = yaw; companion.model.speed = speed_now; companion.carried(dt)
	if vault >= 1.0: vault = 0.0; grounded = true; vy = 0.0; _air_t = 0.0; FX.one.land_puff(at, 5.0); Sfx.step(at, -16.0)
## Off the saddle, for whatever reason: the companion takes over its own legs again.
func dismount() -> void:
	riding = false
	if is_instance_valid(companion): companion.state = "follow"; companion.kind = Beast.COMPANION; companion.set_process(true)
func toggle_ride() -> void:
	if riding: dismount(); return
	if companion == null or companion.dead: return
	if Game.indoors: Game.toast.emit("Too low and narrow to ride in here" if Rooms.here.is_empty() else "Not in the house", Color("#ffc0a0")); return
	if Game.sworn: Game.toast.emit("Nobody rides in the ring", Color("#ffc0a0")); return
	if companion.global_position.distance_to(global_position) > 14.0 + companion.model.radius(): Game.toast.emit("%s is too far away" % Game.bname(companion.data), Color("#ffc0a0")); return
	if not grounded or climbing or swimming and companion.def.ride == "ground": return
	if companion.def.ride == null: Game.toast.emit("%s cannot carry you" % Game.bname(companion.data), Color("#ffc0a0")); return
	if Game.count("saddle") < 1: Game.toast.emit("You need a Beast Saddle to ride", Color("#ffc0a0")); return
	if companion.data.bond < 30.0: Game.toast.emit("%s does not trust you enough yet (bond 30)" % Game.bname(companion.data), Color("#ffc0a0")); return
	riding = true; companion.set_process(false); companion.unveil(); companion.order_target = null; Sfx.voice(companion, -9.0); Sfx.play("roll", 0.9, -16)

func _survive(dt: float) -> void:
	var P: Dictionary = Game.P; P.food = maxf(0.0, P.food - dt * 0.055); _hurt = maxf(0.0, _hurt - dt * 3.0); mat.set_shader_parameter("flash", Color(1, 0.4, 0.3, _hurt * 0.6)); _regen += dt
	if not sprint and not climbing and not swimming and not gliding: P.stamina = minf(100.0, P.stamina + dt * (14.0 if P.food > 0 else 6.0))
	if _regen > 7.0 and P.food > 10.0: P.hp = minf(Game.max_hp(), P.hp + dt * 1.6)
	var need: String = Game.world.main.hazard(); exposure = clampf(exposure + dt * (0.05 if need != "" else -0.2), 0.0, 1.0)
	if exposure >= 1.0: take_hit(dt * 3.2, null, true)
	_near_t += dt
	if _near_t > 5.0:      # time spent together, on foot or in the saddle
		_near_t = 0.0; if is_instance_valid(companion) and not companion.dead: Game.add_bond(companion.data, 0.06)
func take_hit(a: float, by: Beast, env := false) -> void:
	if downed or (roll > 0.35 and not env): return
	Game.P.hp -= a; _regen = 0.0
	if not env: _hurt = 1.0; FX.one.quake(global_position, 0.35); motion.hurt(sign(model.global_basis.x.dot(by.global_position - global_position)) if by else 0.0); Sfx.play("hit_brawn", 1.1, -9); FX.one.number(global_position + Vector3(0, 1.8, 0), str(int(ceil(a))), Color("#ff8a7a")); if by and companion and not companion.dead and companion.order_target == null and not companion.hold_fire: companion.order_target = by; if lock == null: set_lock(by)
	if Game.P.hp <= 0.0: Game.P.hp = 0.0; downed = true; vault = 0.0; dismount(); Game.world.main.warden_down()
func nearest_prop() -> Dictionary:
	var best := {}; var bd := 9.0
	for q in Game.world.props_around(global_position, 5.0):
		if not World.HARVEST.has(q.type) or q.type == "flowerpatch": continue
		var d: float = Vector2(q.pos.x - global_position.x, q.pos.z - global_position.z).length() - float(World.RADII.get(q.type, 0.3)) * q.scale; if d < 1.5 and d < bd: bd = d; best = q
	return best

var swing := 0.0              # the lens steps aside from trunks and rocks; controls keep their own yaw
var pull := 1.0
var _aside := Vector2(0, 1)
var _look := 0.0
var _turn := 0.0              # extra turn of the view that keeps Warden and foe both in the picture
func _half_tan() -> float:
	var view := get_viewport().get_visible_rect().size
	return tan(deg_to_rad(cam.fov) * 0.5) * view.x / maxf(1.0, view.y)
# Looks for a clear view a few times a second and eases into it.
## Stone between the Warden and the one they hold: after a moment the lens stops straining towards it, and in the end the
## hold is let go, unless there is a fight.
var _unseen := 0.0
func _watch_lock() -> void:
	if not is_instance_valid(lock): _unseen = 0.0; return
	var from := global_position + Vector3(0, 1.4 + model.position.y, 0); var to := lock.mid() + Vector3(0, lock.model.height() * 0.3, 0); var shut := false
	for k in range(1, 12): var q := from.lerp(to, k / 12.0); if q.y < Game.world.height_at(q.x, q.z) - 0.1 or Game.world.in_stone(q, 0.05): shut = true; break
	_unseen = _unseen + 0.12 if shut else 0.0
	if _unseen > 7.0 and lock.state != "fight" and not (is_instance_valid(companion) and companion.order_target == lock): set_lock(null); _unseen = 0.0
func _clear_view(focus: Vector3, shift: float, dist: float, dt: float) -> void:
	_look -= dt
	if _look <= 0.0:
		_look = 0.12
		_watch_lock()
		_aside = Vector2(0, 1)
		if not (busy or gliding or climbing):
			var targets := [[global_position + Vector3(0, 1.25 + model.position.y, 0), 5.0]]
			var far := dist
			if lock and _unseen < 1.2:
				var wide := Vector3(cos(cam_yaw), 0, -sin(cam_yaw)) * lock.model.radius() * 0.8
				targets.append([lock.mid(), 3.0])          # trunks before the foe also thin out, so swinging matters less
				targets.append([lock.mid() + wide, 1.0])
				targets.append([lock.mid() - wide, 1.0])
				for b in CombatMarks.attackers(self):
					if b != lock: targets.append([b.mid(), 1.0])
				targets.append([lock.global_position + Vector3(0, lock.model.height() * 0.9, 0), 2.0])
				far += global_position.distance_to(lock.global_position)
			_aside = Lens.pick(focus, cam_yaw, cam_pitch + _hill, shift, dist, _half_tan(), targets, [] if Game.world.headless else Lens.blockers(focus, minf(far + 6.0, 32.0)), swing, pull, _duel, func(a: Vector3, b: Vector3) -> float: return _free(a, b, Vector3(cos(cam_yaw), 0, -sin(cam_yaw))))
	swing = lerpf(swing, _aside.x, minf(1.0, dt * 4.0))
	pull = lerpf(pull, _aside.y, minf(1.0, dt * (6.0 if _aside.y < pull else 2.5)))

## The lens turns with the thumb at once; only the point it circles follows softly: quick along the ground, slow over
## bumps and steps. Left alone it drifts round behind whoever is running, never when they run towards it.
func _follow(dt: float) -> Vector3:
	var at := global_position + (vel * 0.05 if not riding else Vector3.ZERO)
	if _focus == Vector3.INF or _focus.distance_to(at) > 7.0: _focus = at
	var k := 1.0 - exp(-dt * 15.0); _focus.x = lerpf(_focus.x, at.x, k); _focus.z = lerpf(_focus.z, at.z, k)
	_focus.y = lerpf(_focus.y, at.y, 1.0 - exp(-dt * (7.5 if grounded else (5.0 if vy > 0.0 else 13.0))))
	_focus.y = minf(_focus.y, at.y + 0.7)      # in a long fall the lens falls along
	looked += dt
	if lock == null and not busy and speed_now > 1.0 and looked > 1.1 and move_in != Vector2.ZERO and Rooms.here.is_empty():
		var off := wrapf(atan2(-vel.x, -vel.z) - cam_yaw, -PI, PI); var ease_in := clampf((looked - 1.1) * 1.5, 0.0, 1.0)
		cam_yaw += sin(off) * ease_in * dt * 0.60 * clampf(speed_now / RUN, 0.0, 1.4)
		cam_pitch = lerpf(cam_pitch, -0.14, ease_in * (1.0 - exp(-dt * 0.55)))
	return _focus
## In a room the lens hangs outside and above and looks down into it; no wall stops it, they fold away before it.
func _room_lens(dt: float) -> void:
	var h := Rooms.half(Rooms.here); var c := Rooms.origin(Rooms.here); var at := _follow(dt); cam_pitch = clampf(cam_pitch, -1.05, -0.56); var small := clampf(1.0 - (h.x - 3.0) / 4.0, 0.0, 1.0)
	var focus := at.lerp(Vector3(c.x, at.y, c.z), 0.15 + 0.35 * small) + Vector3(0, 0.95, 0); var q := Basis.from_euler(Vector3(cam_pitch, cam_yaw, 0)); var back := 6.6 + (cam_dist - 3.6) * 0.8
	cam.global_position = focus + q.z * back; cam.global_basis = q; cam.fov = lerpf(cam.fov, 50.0, 1.0 - exp(-dt * 6.0)); _room = 1.0; _talk_camera(dt)
func _camera(dt: float) -> void:
	if not Rooms.here.is_empty(): _room_lens(dt); return
	var r := model.position.y; var focus := _follow(dt) + Vector3(0, 1.42 + r * 0.8, 0); var dist := cam_dist + (clampf((companion.model.size - 1.2) * 0.5, 0.0, 1.6) if is_instance_valid(companion) and not riding else 0.0) + ((0.2 + seat_back * 0.8 + clampf(r - 1.5, 0.0, 6.0) * 0.7 + clampf(companion.model.radius() - 1.2, 0.0, 4.0) * 0.4) if riding and companion else 0.0)     # tall, broad mounts need room, or their back fills the view
	if riding and companion: dist = maxf(dist, 1.0 + cam_dist * 0.25 + minf(companion.model.radius(), 3.2) * 2.3)     # and never more than half its width
	# at a run the lens hangs back and widens: it comes up by as much, so the Warden keeps their size
	var quick := 0.0 if riding or gliding else 0.45 if swimming else clampf((speed_now - WALK) / (RUN - WALK), 0.0, 1.0) * 0.32 + clampf((speed_now - RUN) / 2.6, 0.0, 1.0) * 0.30
	_near = lerpf(_near, quick, 1.0 - exp(-dt * 2.4)); dist -= _near
	var duel := _duel_lens(dt); var solo := 1.0 - duel
	# on a cliff face the lens hangs behind the Warden's back, whatever is held
	if climbing and _face != Vector2.ZERO and looked > 0.5: cam_yaw = lerp_angle(cam_yaw, atan2(_face.x, _face.y), 1.0 - exp(-dt * 2.2))
	var facing_it: bool = lock and not busy and not climbing and _unseen < 1.2
	if facing_it and not _dueling(): var d := lock.global_position - global_position; if d.length() > 1.0: cam_yaw = lerp_angle(cam_yaw, atan2(-d.x, -d.z), minf(1.0, dt * 1.7)); dist += clampf(lock.model.size * 1.3 - 1.0, 0.4, 8.0)
	_battle = lerpf(_battle, 1.0 if facing_it and not riding else 0.0, minf(1.0, dt * 2.6)); dist += _battle * 0.7; focus.y += _battle * 0.40 # stand aside, so the Warden never hides the duel
	if duel > 0.001: focus = focus.lerp(_duel_at, duel); dist = lerpf(dist, _duel_far, duel)
	if grounded and not climbing and not swimming:
		var ahead := Vector3(-sin(cam_yaw), 0, -cos(cam_yaw)); var up: float = (Game.world.height_at(global_position.x - ahead.x * 2.6, global_position.z - ahead.z * 2.6) - global_position.y) / 2.6; var down: float = (global_position.y - Game.world.height_at(global_position.x + ahead.x * 1.6, global_position.z + ahead.z * 1.6)) / 1.6
		var lean: float = ((up if absf(up) < 0.95 else 0.0) + (down if absf(down) < 0.95 else 0.0)) * 0.5      # anything steeper is a wall or a ledge, not a hill
		_hill = lerpf(_hill, -clampf(lean, 0.0, 0.7) * 0.44 - clampf(lean, -0.7, 0.0) * 0.20, 1.0 - exp(-dt * 2.6))
	var shift := (0.52 + _battle * 1.05) * solo * (-1.0 if Game.lefty() else 1.0); _hill *= 1.0 - duel * minf(1.0, dt * 6.0); _clear_view(focus, shift, dist, dt)
	var q := Basis.from_euler(Vector3(maxf(cam_pitch + _hill, -1.25) - _battle * 0.05 * solo - (clampf(seat_back * 0.05, 0.05, 0.22) if riding else 0.0), cam_yaw + swing, 0)); focus = _step_aside(focus, q.x * shift); var want := focus + q.z * dist * pull; want.y += maxf(0.0, pull - 1.0) * dist * 0.3
	# hewn faces stand a little in front of the slope behind them, so the lens keeps a shoulder's width from both sides
	var room := minf(_free(focus, want, q.x), Lens.indoors(focus, want))
	_room = lerpf(_room, room, 1.0 - exp(-dt * 22.0)) if room < _room else move_toward(_room, room, dt * 0.9)          # in at once, out again without a jolt
	if _room < 1.0: want = focus.lerp(want, _room); want.y = maxf(want.y + (1.0 - _room) * 0.45, Game.world.height_at(want.x, want.z) + 0.4)
	if Game.world.height_at(want.x, want.z) < 0.0: want.y = maxf(want.y, 0.55)   # stay above the water line
	cam.global_position = want; var tr := FX.one.shake * FX.one.shake; cam.global_basis = q * Basis.from_euler(Vector3(sin(_t * 47.0) + sin(_t * 31.0), sin(_t * 41.0 + 1.0) + sin(_t * 27.0), sin(_t * 37.0 + 2.0)) * tr * 0.020); _keep_both(dt); cam.fov = lerpf(cam.fov, lerpf(lerpf(55.0, 61.5, clampf((speed_now - RUN) / 2.6, 0.0, 1.0)), DUEL_FOV, duel), 1.0 - exp(-dt * 3.5))
	_talk_camera(dt)
# ---- the duel: seen from fifty degrees beside the line from the Warden to the foe, so that the beasts do not stand one behind the other
const DUEL_FOV := 40.0; const DUEL_TURN := 0.87; const DUEL_AIM := 0.70
## where the lens may stand: turn from the line, pitch, how much that is disliked. With a cliff at the back it goes to a freer side, or up.
const DUEL_PLACES := [[0.87, -0.29, 0.0], [0.60, -0.30, 0.5], [1.20, -0.30, 0.6], [1.60, -0.30, 1.2], [0.25, -0.36, 1.4], [-0.60, -0.32, 2.0], [-1.10, -0.30, 2.2], [-1.60, -0.30, 2.6], [2.20, -0.36, 2.8], [0.87, -0.70, 2.4], [0.30, -0.85, 3.0]]
var _place := 0; var _trial := 0; var _trunks := []; var _dislike := PackedFloat32Array()
## tries one place a frame; after a round the lens goes to the one that sees most: room to stand, and no stone before the three it films
func _pick_place(line: float, back: float) -> void:
	var c: Array = DUEL_PLACES[_trial]; var q := Basis.from_euler(Vector3(c[1], line + (-c[0] if Game.lefty() else c[0]), 0)); var room := _free(_duel_at, _duel_at + q.z * back, q.x); var from := _duel_at + q.z * back * room; var cost: float = (1.0 - room) * 9.0 + c[2] + (0.0 if _trial == _place else 0.9)
	if _trial == 0: _trunks = [] if Game.world.headless else Lens.blockers(_duel_at, minf(back + 6.0, 24.0))
	for t in [lock.mid(), companion.mid(), global_position + Vector3(0, 1.2, 0)]:
		if Lens.hidden(from, t, _trunks): cost += 2.2
		for k in range(2, 9): if Game.world.in_stone(from.lerp(t, k / 9.0), 0.15): cost += 3.0; break
	for x: float in [-0.65, 0.65]:      # a wall of rock beside the lens takes a third of the picture
		for k in range(1, 5): if Game.world.in_stone(from + (-q.z + q.x * x * _half_tan()) * k * back * 0.2, 0.2): cost += 1.3; break
	if _dislike.size() < DUEL_PLACES.size(): _dislike.append(cost)
	else: _dislike[_trial] = cost
	_trial = (_trial + 1) % DUEL_PLACES.size()
	if _trial == 0: for i in _dislike.size(): if _dislike[i] < _dislike[_place] - 0.01: _place = i
func _dueling() -> bool:
	if lock == null or busy or riding or swimming or gliding or climbing or not is_instance_valid(lock) or lock.dead: return false
	if not is_instance_valid(companion) or companion.dead or not companion.visible: return false
	var gap := companion.global_position.distance_to(lock.global_position) - companion.model.radius() - lock.model.radius(); return gap < (9.0 if _duel > 0.3 else 6.0) and global_position.distance_to(lock.global_position) < 20.0
func _duel_lens(dt: float) -> float:
	var on := _dueling(); _duel = move_toward(_duel, 1.0 if on else 0.0, dt * (1.5 if on else 1.1))
	var m := -1.0 if Game.lefty() else 1.0      # for left-handed play the whole picture is mirrored
	if on:
		var a: Vector3 = lock.mid(); var b: Vector3 = companion.mid(); var ra: float = lock.model.radius(); var rb: float = companion.model.radius(); var here := global_position
		var mid := (a * (ra + 0.6) + b * (rb + 0.6)) / (ra + rb + 1.2); var line := Vector3(mid.x - here.x, 0, mid.z - here.z); var far := line.length()
		var aim := here.lerp(mid, DUEL_AIM); aim.y = lerpf(here.y + 1.0, mid.y + 0.2, 0.6)
		var span := Vector2(a.x - b.x, a.z - b.z).length() + ra + rb; var view := get_viewport().get_visible_rect().size; var high := tan(deg_to_rad(DUEL_FOV * 0.5)); var ht := high * view.x / maxf(1.0, view.y)
		# how far back, how far aside and up: the Warden whole at the left, both beasts clear of the buttons at the right, the tallest with air above
		var q := Basis.from_euler(Vector3(DUEL_PLACES[_place][1], atan2(-line.x, -line.z) + DUEL_PLACES[_place][0] * m, 0)) if far > 0.8 else Basis.from_euler(Vector3(cam_pitch, cam_yaw, 0)); var w := here - aim
		var left := [Vector3(w.dot(q.x) * m - 0.45, w.dot(q.z), 0.66 * ht)]; var right := []; var low := [Vector3(w.dot(q.y), w.dot(q.z), 0.86 * high)]; var top := []
		for e: Array in [[lock, ra], [companion, rb]]:
			var o: Vector3 = e[0].global_position - aim; var o2 := o + Vector3(0, e[0].model.crown(), 0); var r: float = e[1]
			right.append(Vector3(o.dot(q.x) * m + r * 0.9, o.dot(q.z), 0.42 * ht)); left.append(Vector3(o.dot(q.x) * m - r, o.dot(q.z), 0.9 * ht)); low.append(Vector3(o.dot(q.y), o.dot(q.z), 0.86 * high)); top.append(Vector3(o2.dot(q.y), o2.dot(q.z) + r * 0.5, 0.80 * high))
		var back := clampf(maxf(3.0 + 0.55 * span, maxf(Lens.fit(left, right), Lens.fit(low, top))), 5.0, 18.0)
		aim += q.x * m * Lens.shift(left, right, back) + q.y * Lens.shift(low, top, back)
		if _duel_at == Vector3.INF or _duel_at.distance_to(aim) > 12.0: _duel_at = aim; _duel_far = back; _place = 0; _trial = 0; _dislike.clear()
		_duel_at = _duel_at.lerp(aim, 1.0 - exp(-dt * 4.0)); _duel_far = lerpf(_duel_far, back, 1.0 - exp(-dt * 2.0))
		if far > 0.8:
			var to := atan2(-line.x, -line.z); _pick_place(to, _duel_far)
			if looked > 1.2: cam_yaw = lerp_angle(cam_yaw, to + DUEL_PLACES[_place][0] * m, 1.0 - exp(-dt * 1.9)); cam_pitch = lerpf(cam_pitch, DUEL_PLACES[_place][1], 1.0 - exp(-dt * 1.9))
	elif _duel <= 0.0: _duel_at = Vector3.INF; _place = 0; _trial = 0; _dislike.clear()
	return _duel * _duel * (3.0 - 2.0 * _duel)
# With a foe held, the view turns (and dips) from wherever the lens really is, so neither leaves the middle.
func _keep_both(dt: float) -> void:
	var turn := 0.0
	var held: bool = lock != null and not busy and not climbing and _unseen < 1.2
	if held: turn = Lens.frame(cam.global_position, cam_yaw + swing, global_position + Vector3(0, 1.2, 0), lock.mid(), _half_tan(), lerpf(Lens.MIDDLE, 0.86, _duel), 0.45 * (1.0 - _duel))[0]
	_turn = lerp_angle(_turn, turn, minf(1.0, dt * 9.0))
	var tip := -atan2(maxf(0.0, pull - 1.0) * cam_dist * 0.3, cam_dist * pull)
	if absf(_turn) > 0.001 or tip < 0.0: cam.global_basis = Basis(Vector3.UP, _turn) * cam.global_basis * Basis(Vector3.RIGHT, tip)
	# trunks and crowns in front of the foe thin out, as they do before the Warden
	RenderingServer.global_shader_parameter_set("foe_pos", lock.mid() if held else Vector3(0, -900, 0))
	RenderingServer.global_shader_parameter_set("foe_size", lock.model.radius() if held else 0.0)

## The point the lens circles stands beside the Warden, but never inside the rock they lean on.
func _step_aside(focus: Vector3, by: Vector3) -> Vector3:
	var free := 1.0
	for k in range(1, 7):
		var s := focus + by * (k / 6.0) + by.normalized() * 0.35
		if Game.world.in_stone(s, 0.30) or s.y < Game.world.height_at(s.x, s.z) + 0.3: free = (k - 1.0) / 6.0; break
	_beside = lerpf(_beside, free, 0.35) if free < _beside else move_toward(_beside, free, 0.02)
	return focus + by * minf(_beside, free + 0.15)
var _beside := 1.0

## how much of the way from the focus to the lens is free of hills and stone
func _free(from: Vector3, to: Vector3, side: Vector3) -> float:
	for k in range(1, 13): var s := from.lerp(to, k / 12.0); if s.y < _wall(s, side) + 0.35 or Game.world.in_stone(s, 0.45): return maxf(0.16, (k - 1.0) / 12.0)
	return 1.0
func _wall(p: Vector3, side: Vector3) -> float: var s := side * 0.9; return maxf(Game.world.height_at(p.x, p.z), maxf(Game.world.height_at(p.x + s.x, p.z + s.z), Game.world.height_at(p.x - s.x, p.z - s.z)) - 0.9)
func pose(dt: float) -> void: act = maxf(0.0, act - dt * 2.0); motion.step(dt); _gear(); _solid()
## People are drawn without discard as well, unless the lens is near enough to cut into them (see BeastModel._cut).
func _solid() -> void:
	var c := get_viewport().get_camera_3d(); if c == null or mat == null: return
	var cut := c.global_position.distance_squared_to(global_position + Vector3(0, 1.0, 0)) < 8.4; Folk.cut(mat, cut)
## Plays a gesture: throw, chop, pick, wave, point. `act` stays above zero while hands are busy.
func _stroked(side: float) -> void:
	if FX.one: FX.one.stroke(global_position, Vector3(-sin(yaw), 0, -cos(yaw)), side)
func _stepped(run: float) -> void:
	var W: World = Game.world; if W == null or W.headless: return
	Sfx.step(global_position, -23.0 + run * 5.0)
	FX.one.step_puff(global_position, Vector3(-sin(yaw), 0, -cos(yaw)), run, 1.0, speed_now)
func gesture(n: String) -> void: act = 1.0; motion.play(n)
# Tools appear in the hand only while they are used; the glider opens over the head.
func _gear() -> void:
	if Game.world == null or Game.world.headless: return
	var tool := ""
	if motion.act == "chop": tool = tool_in_hand
	elif motion.act == "throw" and motion.act_t < 0.17: tool = tool_in_hand
	elif motion.routine == "hammer": tool = "tool_hammer"
	if tool != _held:
		_held = tool; if _hand == null: _hand = BoneAttachment3D.new(); skel.add_child(_hand); _hand.bone_name = "hand1"
		for q in _hand.get_children(): q.queue_free()
		if tool != "": var g := MeshInstance3D.new(); g.mesh = Game.world.prop_mesh(tool); g.material_override = _things(); _hand.add_child(g); g.rotation_degrees = Vector3(-90, 0, 0) if tool.begins_with("tool") else Vector3.ZERO; g.scale = Vector3.ONE * (1.0 if tool.begins_with("tool") else 0.55); g.position = Vector3(0.004, -0.052, -0.012)
	if gliding and _wing == null: _wing = MeshInstance3D.new(); _wing.mesh = Game.world.prop_mesh("glider"); _wing.material_override = _things(); model.add_child(_wing); _wing.scale = Vector3(0.1, 0.4, 0.4)
	if _wing: _wing.scale = _wing.scale.lerp(Vector3.ONE if gliding else Vector3(0.05, 0.3, 0.3), 0.22); _wing.visible = gliding or _wing.scale.x > 0.12; _wing.position = Vector3(0, 1.92, -0.25); _wing.rotation = Vector3(-0.22, 0.0, motion._lean.y * 1.3)
static var _thing: ShaderMaterial
static func _things() -> ShaderMaterial:
	if _thing == null: _thing = human_mat()
	return _thing
var tool_in_hand := "tool_axe"
var _held := ""
var _hand: BoneAttachment3D
var _wing: MeshInstance3D
