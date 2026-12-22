shader_type spatial;
render_mode cull_disabled, specular_disabled, shadows_disabled;
#include "res://shaders/toon.gdshaderinc"
global uniform vec3 player_pos;
global uniform float wind;
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform sampler2D ground_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D aux_tex : filter_linear, repeat_disable;
uniform sampler2D noise_tex : filter_linear, repeat_enable;
uniform float area = 72.0;
varying vec3 col; varying float tipv;
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
float ground(vec2 xz) {
	vec2 g = (xz + 1600.0) / 2.0; ivec2 i = ivec2(floor(g)); vec2 f = fract(g);
	float a = hgt(i), b = hgt(i + ivec2(1, 0)), c = hgt(i + ivec2(0, 1)), d = hgt(i + ivec2(1, 1));
	return f.x + f.y < 1.0 ? a + (b - a) * f.x + (c - a) * f.y : d + (c - d) * (1.0 - f.x) + (b - d) * (1.0 - f.y);
}
void vertex() {
	vec2 o = MODEL_MATRIX[3].xz; vec2 fwd = -normalize(INV_VIEW_MATRIX[2].xz + vec2(1e-4)); vec2 ctr = player_pos.xz + fwd * area * 0.30;
	o += floor((ctr - o) / area + 0.5) * area;
	vec2 uv = (o + 1600.0) / 3202.0 + 0.5 / 1601.0;
	float dens = textureLod(aux_tex, uv, 0.0).r; float r = fract(sin(dot(floor(o * 3.0), vec2(12.9898, 78.233))) * 43758.5453);
	float edge = smoothstep(area * 0.5, area * 0.36, distance(o, ctr));
	float k = step(r * 0.85 + 0.08, dens) * edge * mix(0.72, 1.28, textureLod(noise_tex, o * 0.021, 0.0).r);
	k *= smoothstep(0.7, 2.6, distance(vec3(o.x, ground(o) + 0.3, o.y), CAMERA_POSITION_WORLD)); // no blade may stand before the lens
	vec3 v = mat3(MODEL_MATRIX) * VERTEX * k * vec3(0.82, 0.76, 0.82);
	float t = TIME * 1.9; float gust = textureLod(noise_tex, o * 0.012 + vec2(TIME * 0.035, TIME * 0.02), 0.0).r;
	float h = clamp(VERTEX.y / 0.72, 0.0, 1.0);
	v.xz += (vec2(0.32, 0.18) * (gust - 0.35) * 1.5 + 0.05 * vec2(sin(t + o.x), cos(t * 1.2 + o.y))) * h * h * wind * k;
	vec2 away = o - player_pos.xz; float pd = length(away); v.xz += normalize(away + 1e-4) * smoothstep(1.3, 0.2, pd) * 0.45 * h; v.y *= mix(1.0, 0.5, smoothstep(1.2, 0.2, pd));
	vec3 wpos = vec3(o.x, ground(o) - 0.04, o.y) + v;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(wpos, 1.0)).xyz; NORMAL = inverse(mat3(MODEL_MATRIX)) * vec3(0.0, 1.0, 0.0);
	vec3 g = textureLod(ground_tex, uv, 0.0).rgb; g *= mix(1.0, 0.80, smoothstep(0.50, 0.88, max(g.r, max(g.g, g.b))));
	// one soft continuous meadow: shaded foot, sun-caught tips, drifts of olive and of cool green, a few pale blades
	float patchy = textureLod(noise_tex, o * 0.047 + 0.37, 0.0).r;
	g = mix(vec3(dot(g, vec3(0.3, 0.55, 0.15))), g, 0.92);
	vec3 tone = mix(vec3(0.91, 0.96, 0.95), vec3(1.09, 1.03, 0.90), smoothstep(0.3, 0.7, patchy)) * mix(0.93, 1.07, COLOR.r);
	vec3 base = g * tone * 0.74; vec3 mid = g * tone * 1.0; vec3 tip = g * tone * vec3(1.26, 1.22, 1.14) * mix(0.96, 1.12, smoothstep(0.35, 0.7, gust));
	tip = mix(tip, mid, 0.5);
	tip = mix(tip, tip * vec3(1.16, 1.12, 1.05), step(0.9, COLOR.r));
	col = h < 0.5 ? mix(base, mid, h * 2.0) : mix(mid, tip, h * 2.0 - 1.0); tipv = h;
}
void fragment() { ALBEDO = col; ROUGHNESS = 1.0; NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); }
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.0, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
