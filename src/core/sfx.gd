extends Node
## Everything one hears. The files are baked by tools/audio; this chooses, places and mixes them.
## play() for things that happen to the player, at() for things that happen somewhere, voice() for beasts.

const TRACK := {"verdant_vale": "vale", "mirror_lakes": "vale", "sunken_coast": "vale", "whisperwood": "wood", "sunscar_dunes": "dunes", "gloomfen": "deep", "hollow_deep": "deep", "stormcrest": "heights", "frostveil": "heights", "cinderlands": "ember"}
const AIR := {"verdant_vale": "birds", "whisperwood": "birds", "mirror_lakes": "birds", "sunken_coast": "sea", "sunscar_dunes": "wind", "gloomfen": "marsh", "hollow_deep": "cave", "stormcrest": "wind", "frostveil": "snow", "cinderlands": "ember"}
const GROUND := {"verdant_vale": "grass", "whisperwood": "grass", "mirror_lakes": "grass", "sunken_coast": "sand", "sunscar_dunes": "sand", "gloomfen": "grass", "hollow_deep": "stone", "stormcrest": "grass", "frostveil": "snow", "cinderlands": "dirt"}
const BPM := {"title": 74.0, "vale": 80.0, "wood": 66.0, "dunes": 84.0, "deep": 56.0, "heights": 68.0, "ember": 76.0, "night": 58.0, "battle": 132.0}
const VOICE := {"canine": "hound", "feline": "hound", "ursine": "big", "cervine": "deer", "bovine": "big", "elephant": "big", "sauropod": "whale", "avian": "bird", "raptor": "raptor", "bat": "bird", "moth": "insect", "beetle": "insect", "mantis": "insect", "dragonfly": "insect", "spider": "insect", "scorpion": "insect", "centipede": "insect", "crab": "insect", "strider": "bird",
	"frog": "frog", "worm": "worm", "snail": "worm", "blob": "worm", "serpent": "worm", "octopus": "worm", "jelly": "wisp", "wisp": "wisp", "eyeling": "wisp", "cluster": "wisp", "ray": "whale", "fish": "whale", "seal": "whale", "seahorse": "whale", "golem": "stone", "treant": "stone", "turtle": "stone", "ape": "big", "lizard": "raptor", "biped": "deer", "hopper": "deer", "rodent": "small", "hedgehog": "small"}
const CAST := {"ember": "ember", "tide": "tide", "stone": "stone", "gale": "gale", "volt": "volt", "mind": "mind", "flora": "gale", "frost": "gale", "venom": "tide", "shade": "mind", "lumen": "mind", "brawn": "stone"}
var _s := {}
var _pool: Array[AudioStreamPlayer] = []
var _around: Array[AudioStreamPlayer3D] = []      # for what happens somewhere: from the left, the right or behind
var _mus: Array[AudioStreamPlayer] = []
var _amb: Array[AudioStreamPlayer] = []
var _mi := 0
var _ai := 0
var _track := ""
var _air := ""
var _mood_t := 0.0          # seconds this piece has played, then seconds of rest
var _rest := 0.0
var _heat := 0.0            # how long ago the last blow fell on our side
var _tick := 0.0
var _heard := {}            # the same for sounds with a place: name -> [time, loudness]
var _last := {}             # name -> time, so that a swarm does not become a wall of noise
var _on := false
var _quiet := 0.0           # while above zero the land holds its breath
var _mute := 0.0            # and the music with it
var _rise: AudioStreamPlayer
var _drums: AudioStreamPlayer   # the small drums of a chase, over the piece and in its time
var _chase := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS      # the music plays on while the world is held
	if DisplayServer.get_name() == "headless": return
	_on = true
	var lim := AudioEffectHardLimiter.new(); lim.pre_gain_db = 6.5; lim.ceiling_db = -0.8; AudioServer.add_bus_effect(0, lim)   # loud enough for a phone, never harsh
	for i in 8: _pool.append(_new(-7.0))
	for i in 10: var q := AudioStreamPlayer3D.new(); q.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED; q.panning_strength = 0.7; q.max_db = 6.0; q.attenuation_filter_cutoff_hz = 20500.0; q.top_level = true; add_child(q); _around.append(q)
	for i in 2: _mus.append(_new(-80.0)); _amb.append(_new(-80.0))
	_rise = _new(-12.0)
	_drums = _new(-80.0)
func _new(db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new(); p.volume_db = db; add_child(p); return p
func _get_stream(n: String) -> AudioStream:
	if not _s.has(n):
		var f := "res://assets/audio/%s.ogg" % n; var st: AudioStream = load(f) if ResourceLoader.exists(f) else null
		if st and n.left(2) in ["m_", "a_", "p_"]: (st as AudioStreamOggVorbis).loop = true
		_s[n] = st
	return _s[n]
func _vol(k: String, d: float) -> float: return linear_to_db(clampf(float(Game.P.get("settings", {}).get(k, d)), 0.0001, 1.0))
func fight() -> void: _heat = 7.0
## Asked again every frame it should last: wind and birds fall silent, and with `all` the music too.
func still(all := false) -> void:
	_quiet = 0.15
	if all: _mute = 0.15
## The tone that climbs while the bonding ring closes; it stops the moment the Warden taps.
func rise(pitch: float, db := -11.0) -> void:
	if not _on: return
	var st := _get_stream("rise"); if st: _rise.stream = st; _rise.pitch_scale = pitch; _rise.volume_db = db + _vol("vol", 0.8); _rise.play()
func rise_stop() -> void:
	if _on: _rise.stop()

func _process(dt: float) -> void:
	if not _on: return
	_heat = maxf(0.0, _heat - dt); _tick -= dt
	_drum(dt)
	_quiet = maxf(0.0, _quiet - dt); _mute = maxf(0.0, _mute - dt)
	if _tick <= 0.0: _tick = 0.4; _choose()
	_mood_t += dt; _rest = maxf(0.0, _rest - dt)
	var mv := _vol("vol", 0.8) + _vol("music", 0.7); var av := _vol("vol", 0.8)
	for i in 2:
		var want := (-9.0 if _track == "battle" else -11.0) + mv if i == _mi and _track != "" and _rest <= 0.0 and _mute <= 0.0 else -70.0; var m := _mus[i]
		m.volume_db = move_toward(m.volume_db, want, dt * (26.0 if want > m.volume_db else (90.0 if _mute > 0.0 else (22.0 if _track == "battle" or _heat > 0.0 else 9.0))))
		if m.playing and m.volume_db < -66.0 and want < -60.0 and _mute <= 0.0: m.stop()
		var a := _amb[i]; var wa := -15.0 + av if i == _ai and _air != "" and _quiet <= 0.0 else -70.0; a.volume_db = move_toward(a.volume_db, wa, dt * (24.0 if wa > a.volume_db else (90.0 if _quiet > 0.0 else 14.0)))
		if a.playing and a.volume_db < -66.0 and wa < -60.0 and _quiet <= 0.0: a.stop()
## While something is being run down the drums come in; they stop when it stands or gets away.
func _drum(dt: float) -> void:
	var want := -17.0 + _vol("vol", 0.8) + _vol("music", 0.7) if _chase and _mute <= 0.0 else -60.0
	if want > -60.0 and not _drums.playing:
		var st := _get_stream("p_chase"); if st == null: return
		# the bar is written at 120: slow pieces are taken in double time, so that it always drives
		var bpm: float = BPM.get(_track, 90.0); var twice := 2.0 if bpm < 100.0 else 1.0; var m := _mus[_mi]
		_drums.stream = st; _drums.pitch_scale = bpm * twice / 120.0; _drums.volume_db = -34.0
		_drums.play(fmod(m.get_playback_position() * bpm / 60.0 * twice * 0.5, 2.0) if m.playing else 0.0)
	_drums.volume_db = move_toward(_drums.volume_db, want, dt * (30.0 if want > _drums.volume_db else 22.0))
	if _drums.playing and _drums.volume_db < -55.0 and want <= -60.0: _drums.stop()
## The piece follows the place, the hour and the danger. A quiet piece is heard two or three times, then the land speaks alone for a while.
func _choose() -> void:
	if _vol("vol", 0.8) + _vol("music", 0.7) < -60.0: for m in _mus: m.stop()      # turned off means off: nothing is started only to fade away again
	var home: Node = Game.world.get_parent() if Game.world else null; var at_title: bool = home != null and is_instance_valid(home.get("title")); var want := ""
	if at_title or Game.world == null: want = "title"
	elif _heat > 0.0: want = "battle"
	elif Game.indoors and Rooms.here.is_empty(): want = TRACK["hollow_deep"]
	elif Game.is_night(): want = "night" if TRACK.get(Game.biome, "vale") not in ["deep", "ember"] else TRACK[Game.biome]
	else: want = TRACK.get(Game.biome, "vale")
	if want != _track:
		var st := _get_stream("m_" + want)
		if st: _track = want; _mi = 1 - _mi; _mus[_mi].stream = st; _mus[_mi].volume_db = -40.0; _mus[_mi].play(); _mood_t = 0.0; _rest = 0.0
	elif want not in ["title", "battle"] and _rest <= 0.0 and _mus[_mi].stream and _mood_t > _mus[_mi].stream.get_length() * 2.0 - 5.0: _rest = randf_range(45.0, 90.0); _mood_t = -_rest
	elif _rest <= 0.0 and not _mus[_mi].playing and _mus[_mi].stream and _vol("vol", 0.8) + _vol("music", 0.7) >= -60.0: _mus[_mi].volume_db = -40.0; _mus[_mi].play(); _mood_t = 0.0
	if Game.world == null: return
	var p: Variant = home.get("player") if home else null
	_chase = p is Player and is_instance_valid(p) and Game.world.eco.near((p as Player).global_position, 32.0).any(func(b): return is_instance_valid(b) and not b.dead and b.state == "flee" and (b.hunted() if b.kind == Beast.WILD else b.kind == Beast.PUPPET and b.owner_id == 0))
	var w: String = Game.weather_in(Game.biome); var air := "rain" if w in ["rain", "storm"] else ("snow" if w == "snow" else ("wind" if w in ["sandstorm", "ashfall"] else String(AIR.get("hollow_deep" if Game.indoors else Game.biome, "wind"))))
	if air == "birds" and Game.is_night(): air = "night"
	if air != _air: var sa := _get_stream("a_" + air); if sa: _air = air; _ai = 1 - _ai; _amb[_ai].stream = sa; _amb[_ai].volume_db = -40.0; _amb[_ai].play(randf() * 8.0)

func play(n: String, pitch := 1.0, db := -7.0) -> void:
	if not _on: return
	if n == "craft": n = "hammer"
	elif n == "hit": n = "hit_brawn"
	var st := _get_stream(n); if st == null: return
	var now := Time.get_ticks_msec(); if now - int(_last.get(n, -999)) < 45: return
	_last[n] = now
	for p in _pool:
		if not p.playing: p.stream = st; p.pitch_scale = maxf(0.05, pitch * randf_range(0.96, 1.04)); p.volume_db = db + _vol("vol", 0.8); p.play(); return
## Something sounds at a place: quieter with distance, silent beyond `far`.
func at(n: String, p: Vector3, pitch := 1.0, db := -7.0, far := 60.0) -> void:
	if not _on: return
	var c := get_viewport().get_camera_3d(); if c == null: return
	var d := c.global_position.distance_to(p); if d >= far: return
	db -= 20.0 * log(1.0 + maxf(0.0, d - 5.0) / 11.0) / log(10.0); var st := _get_stream("hit_brawn" if n == "hit" else n); if st == null: return
	# of the same sound twice within a blink only the louder is wanted
	var now := Time.get_ticks_msec(); var was: Array = _heard.get(n, [-999, -99.0]); if now - int(was[0]) < 45 and db <= float(was[1]) + 1.0: return
	_heard[n] = [now, db]
	for q in _around:
		if not q.playing: q.global_position = p; q.stream = st; q.pitch_scale = maxf(0.05, pitch * randf_range(0.96, 1.04)); q.volume_db = db + _vol("vol", 0.8); q.play(); return
func voice(b: Beast, db := -11.0, pitch := 1.0) -> void:
	if _on: at("v_" + String(VOICE.get(b.model.body, "small")), b.global_position, pitch * clampf(1.15 / pow(maxf(b.model.size, 0.2), 0.38), 0.55, 1.7), db, 45.0)
func step(p: Vector3, db := -21.0, pitch := 1.0) -> void:
	if not _on or Game.world == null: return
	var W: World = Game.world; var g: String = "water" if W.height_at(p.x, p.z) < W.pool_level(p.x, p.z) + 0.05 else ("dirt" if W.trodden(p.x, p.z) > 0.45 else String(GROUND.get(W.biome_at(p.x, p.z), "grass"))); at("step_%s%d" % [g, randi() % 2], p, pitch, db, 26.0)
