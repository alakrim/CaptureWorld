class_name Wind
## The land's one wind: the same field as shaders/wind.gdshaderinc (change both together), for smoke, petals,
## dust, wind lines and anything else the processor moves.

const WRAP := 2000.0          # every wave in the field repeats within this, so the travelled distance stays small
const WEATHER := {"storm": 2.4, "sandstorm": 2.4, "rain": 1.4, "snow": 1.3, "ashfall": 1.2, "fog": 0.55}
static var dir := Vector2(0.88, 0.48)
static var off := Vector2.ZERO
static var clouds := Vector2.ZERO      # in tiles of the cloud noise (870 m), which repeats
static var strength := 1.0

## Direction of the day: it swings round slowly and arrives where it began at midnight.
static func heading(clock: float) -> float: return 0.5 + 1.2 * sin(clock * TAU) + 0.45 * sin(clock * TAU * 2.0 + 1.0)

static func advance(dt: float, clock: float, weather: String, focus: Vector3) -> void:
	strength = move_toward(strength, float(WEATHER.get(weather, 1.0)), dt * 0.25)
	var was := dir; dir = Vector2.from_angle(heading(clock))
	# turning the field about the world's middle would drag far gusts along: turn it about the Warden instead
	var at := Vector2(focus.x, focus.z); var turn := dir - was
	off.x = fposmod(off.x + at.dot(turn) + dt * 7.0 * sqrt(strength), WRAP)
	off.y = fposmod(off.y + at.dot(Vector2(-turn.y, turn.x)), WRAP)
	clouds += dir * dt * 6.0 * sqrt(strength) * 0.00115
	clouds = Vector2(fposmod(clouds.x, 1.0), fposmod(clouds.y, 1.0))
	RenderingServer.global_shader_parameter_set("cloud_off", clouds)
	RenderingServer.global_shader_parameter_set("wind", strength)
	RenderingServer.global_shader_parameter_set("wind_dir", dir)
	RenderingServer.global_shader_parameter_set("wind_off", off)

static func gust(x: float, z: float) -> float:
	var a := x * dir.x + z * dir.y - off.x; var c := z * dir.x - x * dir.y - off.y
	var g := 0.5 + 0.5 * sin(a * 0.1099557 + sin(c * 0.0439823) * 2.2)
	var h := 0.5 + 0.5 * sin(a * 0.0471239 + c * 0.0219911 + 1.7)
	return g * g * (0.35 + 0.65 * h)

## Velocity of the air at a place, in metres a second.
static func at(p: Vector3) -> Vector3:
	var v := strength * (0.5 + 2.6 * gust(p.x, p.z))
	return Vector3(dir.x * v, 0.0, dir.y * v)
