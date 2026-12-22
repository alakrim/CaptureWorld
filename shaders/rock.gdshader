shader_type spatial;
render_mode specular_disabled;
// Cliff faces and boulders: stone colour from the land around them, painted blocks projected from two sides,
// grass or snow resting on whatever is flat. COLOR.r is baked light and occlusion, COLOR.g where turf may lie.
#include "res://shaders/toon.gdshaderinc"
global uniform vec3 player_pos;
uniform sampler2D ground_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D rock_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D rockp_tex : filter_linear_mipmap, repeat_enable;
uniform float near_limit = 0.0;
uniform float far_limit = 4000.0;
uniform float moss = 0.0;      // wet rocks by the falls
uniform float boulder = 0.0;   // 1: vertex colour is only light, turf creeps over the top by itself
varying vec3 wp; varying vec3 wn; varying vec3 stone; varying vec3 grass; varying vec4 vc; varying float cloud;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float d = distance(o.xz, player_pos.xz); VERTEX *= step(near_limit, d) * smoothstep(far_limit, far_limit * 0.92, d);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); vc = COLOR;
	vec2 uv = (wp.xz + 1600.0) / 3202.0 + 0.5 / 1601.0; grass = textureLod(ground_tex, uv, 0.0).rgb; stone = textureLod(rock_tex, uv, 0.0).rgb;
	cloud = mix(0.62, 1.0, smoothstep(0.40, 0.56, textureLod(noise_tex, wp.xz * 0.00115 + TIME * vec2(0.0016, 0.0009), 0.0).r));
}
void fragment() {
	vec3 n = normalize(wn); vec3 q = wp - CAMERA_POSITION_WORLD; float d = length(q);
	vec3 ax = player_pos + vec3(0.0, 1.2, 0.0) - CAMERA_POSITION_WORLD; float t = dot(q, ax) / max(dot(ax, ax), 0.01);
	if (t < 0.86) { float off = length(q - ax * clamp(t, 0.0, 1.0)); float keep = max(smoothstep(0.55, 1.1, off), smoothstep(0.70, 0.86, t)); vec2 p = mod(floor(FRAGCOORD.xy), 4.0); if (keep < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard; }
	vec2 w2 = n.xz * n.xz; w2 /= w2.x + w2.y + 1e-5; bool side = w2.x > w2.y; vec2 uf = side ? vec2(wp.z, -wp.y) : vec2(wp.x, -wp.y); uf.y *= mix(0.42, 1.0, boulder); // on cliffs the painted strokes run down, not across
	if (n.y > 0.75) uf = wp.xz;
	float calm = 1.0 - (1.0 - boulder) * 0.68 * smoothstep(90.0, 400.0, d); // afar the grain goes quiet and the big planes speak
	float near = 1.0 - smoothstep(25.0, 110.0, d); vec4 a = texture(rockp_tex, uf * 0.048 + 0.13); vec4 c = texture(rockp_tex, uf * 0.21 + 0.4);
	float val = 0.55 + ((a.r - 0.55) * 0.80 + (c.r - 0.55) * 0.45 * near) * calm; float crev = mix(1.0, a.g, mix(0.24, 0.38, boulder) * calm) * mix(1.0, c.g, mix(0.08, 0.18, boulder) * near);
	vec3 s = stone * mix(0.70, 1.30, clamp(val, 0.0, 1.0)); s = mix(s * vec3(0.56, 0.52, 0.55), s, crev * smoothstep(0.20, 0.80, vc.r)); s *= mix(0.70, 1.12, vc.r) * mix(vec3(0.97, 0.98, 1.02), vec3(1.10, 1.05, 0.95), smoothstep(0.0, 0.8, n.y));
	s = mix(s, s * mix(vec3(0.86, 0.90, 0.94), vec3(1.10, 1.02, 0.90), texture(noise_tex, uf * 0.017 + 0.2).r), 0.85 * calm); // broad warm and cool washes
	s = mix(s, s * vec3(0.80, 0.92, 0.66), smoothstep(0.52, 0.72, texture(noise_tex, uf * vec2(0.055, 0.021)).r) * 0.45 * step(grass.b, grass.g) * boulder); // moss only on loose stones // lichen runs down where rain does
	if (boulder < 0.5) s *= mix(vec3(0.86, 0.92, 1.07), vec3(1.03, 1.01, 0.97), smoothstep(0.45, 0.92, vc.r)); // warm where the light reaches, cool in the shade
	float tf = mix(vc.g, smoothstep(0.70, 0.98, n.y) * 0.50, boulder);
	float g = smoothstep(0.35, 0.62, tf + ((c.r - 0.5) * 0.7 + (a.r - 0.5) * 0.5) * mix(0.35, 1.0, boulder) * calm) * step(0.01, tf);
	ALBEDO = soft_bright(mix(s, grass * (0.92 + (c.r - 0.5) * 0.5), g));
	if (moss > 0.0) { float mk = smoothstep(0.40, 0.85, n.y * 0.62 + (texture(noise_tex, wp.xz * 0.31 + wp.y * 0.17).r - 0.5) * 1.9 + (c.r - 0.55) * 0.6) * moss; ALBEDO = mix(ALBEDO * vec3(0.74, 0.76, 0.78), vec3(0.19, 0.29, 0.10) * (0.7 + c.r * 0.6), mk * 0.85); }
	vec2 b = (a.ba - 0.5) * 0.7 * calm + (c.ba - 0.5) * 0.40 * near; vec3 nn = normalize(n + (1.0 - g) * ((side ? vec3(0.0, 0.0, b.x) : vec3(b.x, 0.0, 0.0)) + vec3(0.0, -b.y * 0.7, 0.0)));
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz); ROUGHNESS = 1.0;
}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION * cloud, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.25, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
