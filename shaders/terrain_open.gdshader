shader_type spatial;
render_mode specular_disabled;
// every land, without steep stone
#define NO_TOWN
#define NO_FALL
#define NO_ROCK
#include "res://shaders/terrain_body.gdshaderinc"
