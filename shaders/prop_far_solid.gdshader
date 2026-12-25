shader_type spatial;
render_mode specular_disabled;
// for things that stand further off than the near ones reach (see world.gd, prop_mat)
#define FAR
#define SOLID
#include "res://shaders/prop_body.gdshaderinc"
