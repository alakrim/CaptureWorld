extends Node
## Tiny procedural sound set: every effect is synthesised once at start, so the game ships no audio files.

const RATE := 22050
var _s := {}
var _pool: Array[AudioStreamPlayer] = []
var _amb: AudioStreamPlayer
var _amb_kind := ""
var _bird_t := 3.0
var _queue: Array = ["hit", "throw", "craft", "heal", "level", "evolve", "quest", "click", "thunder", "fail", "pulse", "roar", "chirp", "chop", "step", "wind", "rain", "night"]

func _ready() -> void:
	if DisplayServer.get_name() == "headless": _queue.clear(); return
	for i in 10: var p := AudioStreamPlayer.new(); add_child(p); _pool.append(p)
	_amb = AudioStreamPlayer.new(); _amb.volume_db = -20; add_child(_amb)
func _process(dt: float) -> void:
	if not _queue.is_empty(): var n: String = _queue.pop_front(); _s[n] = _make(n); return   # one per frame, no start-up stall
	if _amb == null or Game.world == null: return
	var w: String = Game.weather_in(Game.biome); var k := "rain" if w in ["rain", "storm"] else ("night" if Game.is_night() else "wind")
	if k != _amb_kind: _amb_kind = k; _amb.stream = _s[k]; _amb.play()
	_bird_t -= dt
	if _bird_t < 0: _bird_t = randf_range(3.0, 11.0); if k == "wind" and Game.biome in ["verdant_vale", "whisperwood", "mirror_lakes", "sunken_coast"]: play("chirp", randf_range(0.8, 1.5), -17)
func play(n: String, pitch := 1.0, db := -7.0) -> void:
	if not _s.has(n): return
	for p in _pool:
		if not p.playing: p.stream = _s[n]; p.pitch_scale = pitch * randf_range(0.95, 1.05); p.volume_db = db + linear_to_db(clampf(float(Game.P.get("settings", {}).get("vol", 0.8)), 0.001, 1.0)); p.play(); return
func _make(n: String) -> AudioStreamWAV:
	var d: float = {"thunder": 1.8, "wind": 4.0, "rain": 3.0, "night": 4.0, "evolve": 1.6, "level": 0.8, "quest": 0.9, "roar": 0.6, "chirp": 0.45, "heal": 0.6, "craft": 0.35, "pulse": 0.18}.get(n, 0.22); var N := int(d * RATE); var b := PackedByteArray(); b.resize(N * 2); var lp := 0.0; var ph := 0.0; var loop := n in ["wind", "rain", "night"]; var rng := RandomNumberGenerator.new(); rng.seed = hash(n)
	for i in N:
		var t := float(i) / RATE; var u := t / d; var ns := rng.randf_range(-1, 1); var v := 0.0; var env := pow(1.0 - u, 2.0)
		match n:
			"hit": lp += (ns - lp) * 0.35; v = (lp * 0.9 + sin(TAU * (150 - 90 * u) * t) * 0.8) * env
			"throw": lp += (ns - lp) * (0.1 + 0.35 * u); v = lp * sin(PI * u) * 1.1
			"chop": lp += (ns - lp) * 0.5; v = (lp * 0.7 + sin(TAU * 210 * t) * 0.5) * pow(1 - u, 5)
			"step": lp += (ns - lp) * 0.12; v = lp * pow(1 - u, 6) * 1.5
			"click": v = sin(TAU * 900 * t) * pow(1 - u, 8) * 0.5
			"pulse": v = sin(TAU * 520 * t) * env * 0.6
			"fail": v = sin(TAU * (240 - 120 * u) * t) * env * 0.6
			"thunder": lp += (ns - lp) * 0.025; v = lp * 4.5 * env * (0.6 + 0.4 * sin(t * 23))
			"roar": ph += TAU * (95 + 60 * sin(PI * u) + 14 * sin(t * 90)) / RATE; lp += (ns - lp) * 0.2; v = (fmod(ph / TAU, 1.0) * 1.2 - 0.6 + lp * 0.6) * sin(PI * u)
			"chirp": ph += TAU * (2300 + 700 * sin(t * 60) + 500 * u) / RATE; v = sin(ph) * absf(sin(PI * u * 3)) * 0.35
			"wind": lp += (ns - lp) * 0.03; v = lp * 2.2 * (0.65 + 0.35 * sin(TAU * u))
			"rain": lp += (ns - lp) * 0.45; v = lp * 0.55
			"night": v = sin(TAU * 4200 * t) * (0.12 if fmod(t, 0.5) < 0.18 and fmod(t, 0.04) < 0.02 else 0.0)
			_:
				var seq: Array = {"level": [523, 659, 784, 1046], "evolve": [392, 523, 659, 784, 988, 1175], "quest": [440, 554, 659], "heal": [660, 880], "craft": [330, 440]}[n]; var k := mini(int(u * seq.size()), seq.size() - 1); var lt := fmod(u * seq.size(), 1.0); v = (sin(TAU * seq[k] * t) + 0.35 * sin(TAU * seq[k] * 2 * t)) * (1 - lt * 0.7) * 0.4 * (1 - u * 0.4) * minf(1.0, lt * 20)
		b.encode_s16(i * 2, int(clampf(v, -1, 1) * 26000))
	var s := AudioStreamWAV.new(); s.format = AudioStreamWAV.FORMAT_16_BITS; s.mix_rate = RATE; s.data = b
	if loop: s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_end = N
	return s
