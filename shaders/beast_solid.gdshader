shader_type spatial;
render_mode diffuse_burley, specular_disabled, shadows_disabled;
// the same without discard, so that a phone can throw away hidden pixels before painting them (see world.gd, watch)
#define SOLID
#include "res://shaders/beast_body.gdshaderinc"
