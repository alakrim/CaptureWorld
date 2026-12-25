// A room seen from outside and above: every wall carries its number (UV.y: 0.25 front -Z, 0.5 back +Z, 0.75 left -X, 1.0 right +X)
// and folds away, with all that is fixed to it, while the lens stands behind it. The floor (0) always stays.
shader_type spatial;
render_mode specular_disabled;
#define SOLID
#define ROOM
#include "res://shaders/prop_body.gdshaderinc"
