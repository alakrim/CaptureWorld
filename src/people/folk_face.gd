class_name FolkFace extends RefCounted
## Keeps a face alive: blinking, words on the lips, and a handful of moods. Everything is done by moving the joints
## the features sit on, so it works on every face the people maker makes.

# corners of the mouth up, brows up, brows tilted (above 0: the inner ends rise), eyes open, mouth open
const MOODS := {"calm": [0.0, 0.0, 0.0, 1.0, 0.0], "happy": [0.0042, 0.0026, 0.05, 0.94, 0.0], "worried": [-0.0026, 0.0020, 0.26, 1.02, 0.0], "angry": [-0.0024, -0.0040, -0.30, 0.90, 0.0],
	"surprised": [0.0, 0.0075, 0.08, 1.10, 0.42], "sad": [-0.0038, 0.0006, 0.30, 0.84, 0.0], "tired": [-0.0014, -0.0006, 0.10, 0.62, 0.0]}
var talk := false
var mood := "calm"
var t := randf() * 40.0
var _sk: Skeleton3D
var _b := {}
var _at := {}
var _now := [0.0, 0.0, 0.0, 1.0, 0.0]
var _next := randf_range(0.6, 4.0)
var _lid := 1.0
var _shut := 0.0
var _open := 0.0

func _init(sk: Skeleton3D) -> void:
	_sk = sk
	for n in ["eye0", "eye1", "gape", "mouth", "jaw", "smile0", "smile1", "brow0", "brow1"]: _b[n] = sk.find_bone(n); _at[n] = sk.get_bone_rest(_b[n]).origin

func step(dt: float, closed: bool) -> void:
	t += dt; _next -= dt
	if _next < 0.0: _next = randf_range(2.2, 6.5) if randf() > 0.16 else 0.24; _shut = 0.13      # now and then twice in a row
	_shut = maxf(0.0, _shut - dt)
	var m: Array = MOODS.get(mood, MOODS.calm); var f := 1.0 - exp(-dt * 9.0)
	for i in 5: _now[i] = lerpf(_now[i], m[i], f)
	_lid = move_toward(_lid, 0.0 if closed or _shut > 0.0 else 1.0, dt * 17.0)
	# words: syllables of uneven strength, with a breath between the phrases
	var say := 0.0
	if talk and sin(t * 1.9) + 0.35 * sin(t * 0.7 + 1.0) > -0.75: say = clampf(0.42 + 0.44 * sin(t * 13.0) + 0.32 * sin(t * 8.3 + 1.3), 0.0, 1.0)
	_open = lerpf(_open, maxf(say, _now[4]), 1.0 - exp(-dt * 26.0)); var o := _open if _open > 0.05 else 0.0
	_scale("gape", Vector3(0.62 + 0.38 * o - 0.16 * maxf(0.0, sin(t * 5.1)) * o, maxf(o, 0.001), 1.0 if o > 0.0 else 0.6)); _move("gape", Vector3(0, 0, 0.0 if o > 0.0 else 0.012))
	_move("jaw", Vector3(0, -0.0060 * o, 0.0012 * o)); _move("mouth", Vector3(0, 0.0006 * o, 0.0040 * smoothstep(0.02, 0.12, o)))
	for i in 2:
		var sd := -1.0 if i == 0 else 1.0; var wide: float = _now[0]
		_scale("eye%d" % i, Vector3(1.0, maxf(0.02, _lid * _now[3]), 1.0) if _lid > 0.02 else Vector3.ONE * 0.001)
		_move("smile%d" % i, Vector3(sd * (absf(wide) * 0.4 - 0.0016 * o), wide - 0.0012 * o, 0.0030 * smoothstep(0.02, 0.12, o)))
		_move("brow%d" % i, Vector3(0, _now[1] + 0.0016 * o * maxf(0.0, sin(t * 2.3)), -0.0008)); _sk.set_bone_pose_rotation(_b["brow%d" % i], Quaternion(Vector3(0, 0, 1), -sd * float(_now[2])))
func _move(n: String, by: Vector3) -> void: _sk.set_bone_pose_position(_b[n], (_at[n] as Vector3) + by)
func _scale(n: String, by: Vector3) -> void: _sk.set_bone_pose_scale(_b[n], by)
