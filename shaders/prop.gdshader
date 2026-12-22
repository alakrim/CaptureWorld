shader_type spatial;
render_mode specular_disabled;
#include "res://shaders/toon.gdshaderinc"
global uniform vec3 player_pos;
global uniform float wind;
uniform float near_limit = 0.0;
uniform float far_limit = 1000.0;
uniform float sway = 1.0;
uniform vec4 tint : source_color = vec4(1.0);
uniform float glow_mul = 1.0;
varying float glow;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float d = distance(o.xz, player_pos.xz);
	float k = step(near_limit, d) * smoothstep(far_limit, far_limit * 0.92, d);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float t = TIME * 1.6; float amp = (UV.y * 0.16 + max(VERTEX.y - 0.6, 0.0) * 0.006) * wind * sway;
	VERTEX += vec3(sin(t + w.x * 0.35 + w.z * 0.2), 0.25 * sin(t * 1.7 + w.x), cos(t * 0.8 + w.z * 0.4)) * amp;
	VERTEX *= k; glow = UV.x;
}
void fragment() { vec3 c = pow(COLOR.rgb, vec3(2.2)) * tint.rgb; ALBEDO = c; EMISSION = c * glow * glow_mul; ROUGHNESS = 1.0; }
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.5, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
