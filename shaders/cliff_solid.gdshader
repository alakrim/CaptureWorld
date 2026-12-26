shader_type spatial;
render_mode specular_disabled;
// the same without discard, so that a phone can throw away hidden pixels before painting them (see world.gd, watch)
#define SOLID
#define CLIFF
#include "res://shaders/rock_body.gdshaderinc"
