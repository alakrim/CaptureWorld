shader_type spatial;
render_mode depth_draw_never, unshaded, cull_front, shadows_disabled;     // writes no depth, so the engine leaves it out of the shadow map; its material goes before water and light (render_priority -1)
#define SOLID
#include "res://shaders/outline_body.gdshaderinc"
