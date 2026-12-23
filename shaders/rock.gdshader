shader_type spatial;
render_mode specular_disabled;
// Cliff faces and boulders: stone colour from the land around them, painted blocks projected from two sides,
// grass or snow resting on whatever is flat. COLOR.r is baked light and occlusion, COLOR.g where turf may lie.
#include "res://shaders/toon.gdshaderinc"
global uniform vec3 player_pos;
#include "res://shaders/wind.gdshaderinc"
uniform sampler2D ground_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D rock_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D rockp_tex : filter_linear_mipmap, repeat_enable;
#include "res://shaders/wetline.gdshaderinc"
uniform float near_limit = 0.0;
uniform float far_limit = 4000.0;
uniform float moss = 0.0;      // wet rocks by the falls
uniform float boulder = 0.0;   // 1: vertex colour is only light, turf creeps over the top by itself
#include "res://shaders/rockpaint.gdshaderinc"
varying vec3 wp; varying vec3 wn; varying vec3 stone; varying vec3 grass; varying vec4 vc; varying float cloud; varying float stony; varying vec3 gn; varying float soaked;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float d = distance(o.xz, player_pos.xz); VERTEX *= step(near_limit, d) * smoothstep(far_limit, far_limit * 0.92, d);
	gn = normalize(mat3(MODELVIEW_MATRIX) * NORMAL); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); vc = COLOR;
	vec2 uv = (wp.xz + 1600.0) / 3202.0 + 0.5 / 1601.0; grass = textureLod(ground_tex, uv, 0.0).rgb; stone = textureLod(rock_tex, uv, 0.0).rgb; soaked = textureLod(rock_tex, uv, 0.0).a;
	cloud = mix(0.62, 1.0, smoothstep(0.40, 0.56, textureLod(noise_tex, wp.xz * 0.00115 - cloud_off, 0.0).r));
}
void fragment() {
	vec3 n = normalize(wn); vec3 q = wp - CAMERA_POSITION_WORLD; float d = length(q);
	vec3 ax = player_pos + vec3(0.0, 1.2, 0.0) - CAMERA_POSITION_WORLD; float t = dot(q, ax) / max(dot(ax, ax), 0.01);
	if (t < 0.86) { float off = length(q - ax * clamp(t, 0.0, 1.0)); float keep = max(smoothstep(0.55, 1.1, off), smoothstep(0.70, 0.86, t)); vec2 p = mod(floor(FRAGCOORD.xy), 4.0); if (keep < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard; }
	vec2 w2 = n.xz * n.xz; w2 /= w2.x + w2.y + 1e-5; bool side = w2.x > w2.y; vec2 uf = side ? vec2(wp.z, -wp.y) : vec2(wp.x, -wp.y);
	if (n.y > 0.75) uf = wp.xz;
	float near = 1.0 - smoothstep(25.0, 110.0, d); vec4 a = texture(rockp_tex, uf * 0.048 + 0.13); vec4 c = texture(rockp_tex, uf * 0.21 + 0.4);
	vec3 s; vec2 b;
	if (boulder < 0.5) s = rock_paint(wp, n, stone, d, vc.r, b);
	else {
		float val = 0.55 + (a.r - 0.55) * 0.80 + (c.r - 0.55) * 0.45 * near; float crev = mix(1.0, a.g, 0.38) * mix(1.0, c.g, 0.18 * near);
		s = stone * mix(0.70, 1.30, clamp(val, 0.0, 1.0)); s = mix(s * vec3(0.56, 0.52, 0.55), s, crev * smoothstep(0.20, 0.80, vc.r)); s *= mix(0.70, 1.12, vc.r) * mix(vec3(0.97, 0.98, 1.02), vec3(1.10, 1.05, 0.95), smoothstep(0.0, 0.8, n.y));
		s = mix(s, s * mix(vec3(0.86, 0.90, 0.94), vec3(1.10, 1.02, 0.90), texture(noise_tex, uf * 0.017 + 0.2).r), 0.85);
		s = mix(s, s * vec3(0.80, 0.92, 0.66), smoothstep(0.52, 0.72, texture(noise_tex, uf * vec2(0.055, 0.021)).r) * 0.45 * step(grass.b, grass.g)); // moss
		b = (a.ba - 0.5) * 0.7 + (c.ba - 0.5) * 0.40 * near;
	}
	s = mix(s, vec3(0.36, 0.66, 0.95), smoothstep(0.82, 0.62, dot(s, vec3(0.3, 0.55, 0.15)) / max(dot(stone, vec3(0.3, 0.55, 0.15)), 0.05)) * smoothstep(0.50, 0.64, min(grass.r, grass.g)) * 0.65);     // old ice lies in the clefts of the frozen country
	float tf = mix(vc.g, smoothstep(0.70, 0.98, n.y) * 0.50, boulder);
	float g = smoothstep(0.35, 0.62, tf + ((c.r - 0.5) * 0.7 + (a.r - 0.5) * 0.5) * boulder) * step(0.01, tf);
	float green0 = smoothstep(0.0, 0.10, grass.g - max(grass.r, grass.b));
	g = max(g, smoothstep(0.74, 0.90, n.y + (c.r - 0.5) * 0.2) * green0 * (1.0 - boulder));     // and every flat top of a ledge is grown over
	// turf on the cliffs is the meadow of that place: dark underneath, sunlit on top, as the blades are
	float green = smoothstep(0.0, 0.10, grass.g - max(grass.r, grass.b));
	vec3 turf = boulder > 0.5 ? grass * (0.92 + (c.r - 0.5) * 0.5) : soft_bright(grass) * (0.94 + (c.r - 0.5) * 0.22) * mix(mix(vec3(0.56), vec3(0.42, 0.58, 0.50), green), mix(vec3(1.06), vec3(1.10, 1.12, 1.0), green), smoothstep(0.20, 1.0, vc.r));
	s = mix(s, vec3(0.42, 0.30, 0.19) * (0.65 + c.r * 0.65), (1.0 - smoothstep(0.12, 0.25, abs(vc.b - 0.5))) * (1.0 - boulder));   // soil and roots under the turf
	s *= 1.0 + 0.07 * smoothstep(0.75, 1.0, vc.b) * (1.0 - boulder) * (0.6 + c.r);                                                   // the worn rims catch the light
	if (boulder < 0.5) { vec2 along = vec2((wp.x + wp.z) * 0.85, wp.y * 0.22); turf *= 1.0 + (texture(noise_tex, along).r - 0.5) * 0.55 + (c.r - 0.55) * 0.35; }   // tufts hang in locks, lighter and darker
	turf *= 1.0 + (wind_gust(wp.xz) - 0.18) * min(wind, 1.6) * 0.16;
	ALBEDO = calm(soft_bright(mix(s, turf, g))); stony = (1.0 - g) * (1.0 - boulder);
	if (moss > 0.0) { float mk = smoothstep(0.40, 0.85, n.y * 0.62 + (texture(noise_tex, wp.xz * 0.31 + wp.y * 0.17).r - 0.5) * 1.9 + (c.r - 0.55) * 0.6) * moss; ALBEDO = mix(ALBEDO * vec3(0.74, 0.76, 0.78), vec3(0.19, 0.29, 0.10) * (0.7 + c.r * 0.6), mk * 0.85); }
	vec3 nn = normalize(n + (1.0 - g) * ((side ? vec3(0.0, 0.0, b.x) : vec3(b.x, 0.0, 0.0)) + vec3(0.0, -b.y * 0.7, 0.0)));
	nn = normalize(mix(nn, vec3(0.0, 1.0, 0.0), 0.55 * g * (1.0 - boulder)));
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz); ROUGHNESS = 1.0;
	float run = smoothstep(0.52, 0.72, texture(noise_tex, vec2((wp.x + wp.z) * 0.047, wp.y * 0.006)).r); float wk = soaked * (1.0 - g);
	ALBEDO *= 1.0 - wk * run * 0.28;     // rain: dark runs down the stone, and a cold sheen where it turns from the eye
	EMISSION = vec3(0.30, 0.40, 0.58) * wk * (pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0) * 0.30 + run * smoothstep(0.55, 0.80, a.r) * 0.10);
	EMISSION += ALBEDO * vec3(0.15, 0.14, 0.115) * stony * (1.0 - moonlit) * (1.0 - soaked);     // pale stone throws the day back into its own shade
	if (wp.y < 1.4 && moss == 0.0) { float foam; ALBEDO = wet_line(ALBEDO, wp, texture(noise_tex, wp.xz * 0.23 + wp.y * 0.1).r, TIME, 1.0, foam); EMISSION += vec3(0.10, 0.11, 0.12) * foam; }
}
// stone that the sun only brushes counts as shade: the shadow map would cut steps into it
void light() { float att = mix(ATTENUATION, mix(1.0, ATTENUATION, 0.35), stony);    // the map's coarse steps barely show on stone
	toon_light(NORMAL, LIGHT, VIEW, min(att, LIGHT_IS_DIRECTIONAL ? smoothstep(-0.16, 0.30, dot(mix(NORMAL, normalize(gn), 0.75 * stony), LIGHT)) : 1.0) * cloud, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.25 * (1.0 - stony), DIFFUSE_LIGHT, SPECULAR_LIGHT); if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT *= mix(vec3(1.0), rock_sun_tint(NORMAL, LIGHT, min(att, smoothstep(-0.16, 0.30, dot(mix(NORMAL, normalize(gn), 0.75 * stony), LIGHT)))), stony); }
