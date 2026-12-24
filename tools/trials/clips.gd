extends Node3D
## Trial only: our own Warden moved by our sines and by a library clip, in one picture.
const MAP := {"root": "DEF-hips", "chest": "DEF-spine.003", "neck": "DEF-neck", "head": "DEF-head", "leg0u": "DEF-thigh.L", "leg0l": "DEF-shin.L", "foot0": "DEF-foot.L", "leg1u": "DEF-thigh.R", "leg1l": "DEF-shin.R", "foot1": "DEF-foot.R",
	"arm0": "DEF-upper_arm.L", "arm0b": "DEF-forearm.L", "arm1": "DEF-upper_arm.R", "arm1b": "DEF-forearm.R", "hand1": "DEF-hand.R"}
const NEXT := {"leg0u": "leg0l", "leg0l": "foot0", "leg1u": "leg1l", "leg1l": "foot1", "arm0": "arm0b", "arm1": "arm1b"}
const SNEXT := {"DEF-forearm.L": "DEF-hand.L", "DEF-forearm.R": "DEF-hand.R"}
var src: Node3D; var ss: Skeleton3D; var ap: AnimationPlayer
const TURN := Basis(Vector3(-1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, -1))
var glb := ""; var out := ""; var film := false
func lib() -> void:
	var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file(glb, st); src = d.generate_scene(st); add_child(src); ss = src.find_children("*", "Skeleton3D", true, false)[0]; ap = src.find_children("*", "AnimationPlayer", true, false)[0]
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
func warden(p: Vector3, yaw: float) -> Player:
	seed(4); var q := Player.new(); q.set_process(false); q.set_script(load("res://src/tools/dummy.gd")); add_child(q); q.position = p; q.model.rotation.y = yaw; return q
func srest(b: String) -> Transform3D: return ss.get_bone_global_rest(ss.find_bone(b))
func wear(q: Player) -> void:      # the library's pose on our bones
	var sk: Skeleton3D = q.skel; var G := {}; var scale := 0.90 / srest("DEF-hips").origin.y
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i); var par := sk.get_bone_parent(i); var pg: Basis = G[par] if par >= 0 else Basis(); var rest := sk.get_bone_global_rest(i).basis
		if not MAP.has(n): G[i] = pg * sk.get_bone_rest(i).basis; sk.set_bone_pose_rotation(i, sk.get_bone_rest(i).basis.get_rotation_quaternion()); continue
		var s: String = MAP[n]; var si := ss.find_bone(s); var rs := srest(s).basis.orthonormalized(); var an := ss.get_bone_global_pose(si).basis.orthonormalized()
		var delta := TURN * (an * rs.inverse()) * TURN.inverse(); var al := Basis()
		if NEXT.has(n) or n in ["arm0b", "arm1b"]:
			var mine: Vector3 = (sk.get_bone_global_rest(sk.find_bone(NEXT[n])).origin - sk.get_bone_global_rest(i).origin).normalized() if NEXT.has(n) else Vector3(0, -1, 0)
			if n in ["arm0b", "arm1b"]: var u := "arm0" if n == "arm0b" else "arm1"; mine = (sk.get_bone_global_rest(i).origin - sk.get_bone_global_rest(sk.find_bone(u)).origin).normalized()
			var to: String = MAP[NEXT[n]] if NEXT.has(n) else SNEXT[s]; var theirs := (TURN * (srest(to).origin - srest(s).origin)).normalized()
			al = Basis(Quaternion(mine, theirs))
		G[i] = delta * al * rest; sk.set_bone_pose_rotation(i, (pg.inverse() * G[i]).get_rotation_quaternion())
		if n == "root": var o: Vector3 = TURN * (ss.get_bone_global_pose(si).origin - srest(s).origin); sk.set_bone_pose_position(i, sk.get_bone_rest(i).origin + Vector3(o.x, o.y, 0) * scale)
func take(anim: String, k: float) -> void: ap.play(anim); ap.seek(k * ap.get_animation(anim).length, true)

var pace := {}; var was := {}; var ph := 0.0; var pl: Player; var blend := 0.0
func _ready() -> void:
	glb = OS.get_environment("LIBGLB"); process_priority = 5000; lib(); src.visible = false; top_level = true
	for n in ["Walk_Loop", "Jog_Fwd_Loop", "Sprint_Loop"]:      # how fast each clip travels: the way a foot on the ground goes back
		var L: float = ap.get_animation(n).length; var sum := 0.0; var cnt := 0; var prev := {}
		for k in 61:
			take(n, minf(k / 60.0, 0.9999))
			for b in ["DEF-foot.L", "DEF-foot.R"]:
				var o := ss.get_bone_global_pose(ss.find_bone(b)).origin
				if prev.has(b): var low := minf(o.y, prev[b].y); var d: float = (o.z - prev[b].z) / (L / 60.0); if low < srest(b).origin.y + 0.035 and d < -0.3: sum += -d; cnt += 1
				prev[b] = o
		pace[n] = sum / maxf(1.0, cnt) * 0.90 / srest("DEF-hips").origin.y
	print("at: clip speeds ", pace)
func _process(dt: float) -> void:
	if pl == null:
		if Game.world == null or Game.world.main == null or Game.world.main.player == null: return
		pl = Game.world.main.player
	var v := pl.speed_now; if v < 0.3 or OS.has_environment("NOW"): return
	var n := "Walk_Loop" if v < 2.6 else ("Jog_Fwd_Loop" if v < 7.0 else "Sprint_Loop"); var L: float = ap.get_animation(n).length
	ph = fposmod(ph + dt * v / (float(pace[n]) * L), 1.0); take(n, ph); wear(pl)
