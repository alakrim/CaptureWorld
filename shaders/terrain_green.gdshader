shader_type spatial;
render_mode specular_disabled;
// meadow, wood and lakeside without steep stone
#define NO_DRY
#define NO_LAVA
#define NO_HEATH
#define NO_TOWN
#define NO_FALL
#define NO_ROCK
#include "res://shaders/terrain_body.gdshaderinc"
