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
varying float glow; varying vec3 wv;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float d = distance(o.xz, player_pos.xz);
	float k = step(near_limit, d) * smoothstep(far_limit, far_limit * 0.92, d);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float t = TIME * 1.6; float amp = (UV.y * 0.16 + max(VERTEX.y - 0.6, 0.0) * 0.006) * wind * sway;
	VERTEX += vec3(sin(t + w.x * 0.35 + w.z * 0.2), 0.25 * sin(t * 1.7 + w.x), cos(t * 0.8 + w.z * 0.4)) * amp;
	VERTEX *= k; glow = UV.x; wv = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	// never let a trunk or canopy hide the Warden: dither away what stands between camera and player
	vec3 ax = player_pos + vec3(0.0, 1.2, 0.0) - CAMERA_POSITION_WORLD; vec3 q = wv - CAMERA_POSITION_WORLD; float t = dot(q, ax) / max(dot(ax, ax), 0.01);
	// inside a tree crown: clear everything close to the lens, more so for a camera pulled back behind a big mount
	float near = smoothstep(0.0, 1.0, (length(q) - clamp(length(ax) * 0.42, 1.6, 6.5)) / 2.2);
	if (near < fract(dot(mod(floor(FRAGCOORD.xy), 4.0), vec2(0.25, 0.5625)) + 0.03)) discard;
	if (t < 0.86) { float off = length(q - ax * clamp(t, 0.0, 1.0)); float keep = max(smoothstep(0.9, 2.0, off), smoothstep(0.70, 0.86, t)); vec2 p = mod(floor(FRAGCOORD.xy), 4.0); if (keep < fract(dot(p, vec2(0.25, 0.5625)) + 0.03)) discard; }
	vec3 c = (OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2))) * tint.rgb; ALBEDO = c; EMISSION = c * glow * glow_mul; ROUGHNESS = 1.0;
}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.5, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
