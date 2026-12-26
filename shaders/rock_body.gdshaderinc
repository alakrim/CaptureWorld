// the body of rock.gdshader (boulders, with the dither that lets the lens see past stone) and cliff.gdshader (CLIFF), of the
// two without that dither (SOLID), and of the cliffs far off (FAR)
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
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform float near_limit = 0.0;
uniform float far_limit = 4000.0;
uniform float soft = 0.92;     // as in prop_body
uniform float moss = 0.0;      // wet rocks by the falls
#ifdef CLIFF
const float boulder = 0.0;
#else
const float boulder = 1.0;   // vertex colour is only light, turf creeps over the top by itself
#endif
#include "res://shaders/hash.gdshaderinc"
#include "res://shaders/rockpaint.gdshaderinc"
varying float ly; varying float above; varying vec3 wp; varying vec3 wn; varying vec3 stone; varying vec3 grass; varying vec4 vc; varying float cloud; varying float stony; varying vec3 gn; varying float soaked;
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
float ground(vec2 xz) {
	vec2 g = (xz + 1600.0) / 2.0; ivec2 i = ivec2(floor(g)); vec2 f = fract(g);
	return mix(mix(hgt(i), hgt(i + ivec2(1, 0)), f.x), mix(hgt(i + ivec2(0, 1)), hgt(i + ivec2(1, 1)), f.x), f.y);
}
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float d = distance(o.xz, player_pos.xz); VERTEX *= step(near_limit, d) * (soft > 0.99 ? step(d, far_limit) : smoothstep(far_limit, far_limit * soft, d));
	gn = normalize(mat3(MODELVIEW_MATRIX) * NORMAL); wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); vc = COLOR;
	vec2 uv = (wp.xz + 1600.0) / 3202.0 + 0.5 / 1601.0; grass = textureLod(ground_tex, uv, 0.0).rgb; stone = textureLod(rock_tex, uv, 0.0).rgb; soaked = textureLod(rock_tex, uv, 0.0).a;
	ly = wp.y - o.y;     // height above the stone's own foot
	above = max(wp.y - ground(wp.xz + wn.xz * 1.6), ly - 1.3);     // and above the ground before it
	cloud = mix(0.62, 1.0, smoothstep(0.40, 0.56, textureLod(noise_tex, wp.xz * 0.00115 - cloud_off, 0.0).r));
}
void fragment() {
	vec3 n = normalize(wn); vec3 q = wp - CAMERA_POSITION_WORLD; float d = length(q);
	vec3 ax = player_pos + vec3(0.0, 1.2, 0.0) - CAMERA_POSITION_WORLD; float t = dot(q, ax) / max(dot(ax, ax), 0.01);

#ifndef SOLID
	if (t < 0.86) { float off = length(q - ax * clamp(t, 0.0, 1.0)); float keep = max(smoothstep(0.55, 1.1, off), smoothstep(0.70, 0.86, t)); vec2 p = mod(floor(FRAGCOORD.xy), 4.0); if (keep < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard; }
#endif

	vec2 w2 = n.xz * n.xz; w2 /= w2.x + w2.y + 1e-5; bool side = w2.x > w2.y; vec2 uf = side ? vec2(wp.z, -wp.y) : vec2(wp.x, -wp.y);
	if (n.y > 0.75) uf = wp.xz;
	float near = 1.0 - smoothstep(25.0, 110.0, d); vec4 a = boulder > 0.5 || soaked > 0.0 ? texture(rockp_tex, uf * 0.048 + 0.13) : vec4(0.5); vec4 c = texture(rockp_tex, uf * 0.21 + 0.4);
	vec3 s; vec2 b;
	if (boulder < 0.5) { s = rock_paint(wp, n, stone, d, vc.r, b); s = rock_foot(s, wp, above, grass); }
	else {
		// a boulder is painted from three sides so that nothing is ever pulled long: planes a stride wide, smaller
		// ones a hand wide within reach, a lit rim where the block turns up to the sky, a dark mossy foot and cracks
		vec3 w3 = n * n; w3 *= w3; w3 /= w3.x + w3.y + w3.z; w3 = max(w3 - 0.03, vec3(0.0)); w3 /= w3.x + w3.y + w3.z;
		float hand = 1.0 - smoothstep(6.0, 22.0, d);
		vec4 A = rock_two(wp.zy * 0.19, wp.xz * 0.19 + 0.31, w3.xy, 0.0) + (w3.z > 0.0 ? texture(rockp_tex, wp.xy * 0.19 + 0.57) * w3.z : vec4(0.0));
		vec4 C = rock_two(wp.zy * 0.62 + 0.4, wp.xz * 0.62 + 0.13, w3.xy, 0.0) + (w3.z > 0.0 ? texture(rockp_tex, wp.xy * 0.62 + 0.71) * w3.z : vec4(0.0));
		float tone = (A.r - 0.55) * 0.70 + (C.r - 0.55) * 0.34 * hand;
		float rag = texture(noise_tex, (wp.xz + wp.y * 0.7) * 0.31).r;
		float warm = smoothstep(0.50, 0.58, texture(noise_tex, vec2(wp.x + wp.z, wp.y * 1.7) * 0.105 + 0.21).r + (A.r - 0.55) * 0.3);
		s = stone * mix(vec3(0.95, 0.96, 1.00), vec3(1.09, 1.01, 0.90), warm) * clamp(0.98 + tone, 0.74, 1.20) * mix(0.80, 1.08, vc.r);
		s *= mix(vec3(1.0), vec3(1.28, 1.22, 1.08), smoothstep(0.30, 0.46, n.y + (rag - 0.5) * 0.25) * (1.0 - smoothstep(0.62, 0.74, n.y)));     // the lit edge
		float joint = max(smoothstep(0.80, 0.35, A.g), smoothstep(0.75, 0.30, C.g) * hand * 0.6);
		float deep = smoothstep(0.70, 0.40, A.g) * smoothstep(0.62, 0.70, texture(noise_tex, (wp.xz - wp.y) * 0.11 + 0.8).r);     // one or two clear cracks
		float wander = abs(texture(noise_tex, vec2(wp.x + wp.y * 0.6, wp.z - wp.y * 0.4) * 0.085 + 0.44).r - 0.5);
		float crack = max(deep, (1.0 - smoothstep(0.006, 0.014 + 0.004 * smoothstep(8.0, 30.0, d), wander)) * smoothstep(0.56, 0.66, rag) );
		s *= mix(vec3(1.0), vec3(0.62, 0.58, 0.60), joint * 0.3); s = mix(s, s * vec3(0.58, 0.54, 0.54), crack * (1.0 - smoothstep(40.0, 90.0, d)));
		float foot = 1.0 - smoothstep(0.0, 0.60, ly + (rag - 0.5) * 0.9);
		s *= mix(vec3(1.0), vec3(0.70, 0.68, 0.70), foot);
		float green_ = smoothstep(0.0, 0.10, grass.g - max(grass.r, grass.b));
		s = mix(s, grass * vec3(0.55, 0.66, 0.50) * (0.8 + C.r * 0.5), green_ * (1.0 - smoothstep(0.15, 0.75, ly + (C.r - 0.55) * 1.1 + (rag - 0.5) * 0.8)));
		b = (A.ba - 0.5) * 0.55 + (C.ba - 0.5) * 0.35 * hand;
	}
	float tf = mix(vc.g, smoothstep(0.70, 0.98, n.y) * 0.50, boulder);
	float g = smoothstep(0.35, 0.62, tf + ((c.r - 0.5) * 0.7 + (a.r - 0.5) * 0.5) * boulder) * step(0.01, tf);
	float green0 = smoothstep(0.0, 0.10, grass.g - max(grass.r, grass.b));
	g = max(g, smoothstep(0.74, 0.90, n.y + (c.r - 0.5) * 0.2) * green0 * (1.0 - boulder));     // and every flat top of a ledge is grown over
	// turf on the cliffs is the meadow of that place: dark underneath, sunlit on top, as the blades are
	float green = smoothstep(0.0, 0.10, grass.g - max(grass.r, grass.b));
	vec3 turf = s; if (g > 0.0) turf = boulder > 0.5 ? grass * (0.90 + (c.r - 0.5) * 0.6) * mix(vec3(0.76, 0.86, 0.72), vec3(1.14, 1.12, 0.90), smoothstep(0.46, 0.54, texture(noise_tex, wp.xz * 0.37 + 0.11).r + (texture(rockp_tex, wp.xz * 0.62).r - 0.55) * 0.5)) : soft_bright(grass) * (0.94 + (c.r - 0.5) * 0.22) * mix(mix(vec3(0.56), vec3(0.42, 0.58, 0.50), green), mix(vec3(1.06), vec3(1.10, 1.12, 1.0), green), smoothstep(0.20, 1.0, vc.r));
	s = mix(s, vec3(0.42, 0.30, 0.19) * (0.65 + c.r * 0.65), (1.0 - smoothstep(0.12, 0.25, abs(vc.b - 0.5))) * (1.0 - boulder));   // soil and roots under the turf
	s *= 1.0 + 0.07 * smoothstep(0.75, 1.0, vc.b) * (1.0 - boulder) * (0.6 + c.r);                                                   // the worn rims catch the light
	if (boulder < 0.5 && g > 0.0) { vec2 along = vec2((wp.x + wp.z) * 0.85, wp.y * 0.22); turf *= 1.0 + (texture(noise_tex, along).r - 0.5) * 0.55 + (c.r - 0.55) * 0.35; }   // tufts hang in locks, lighter and darker
	turf *= 1.0 + (wind_gust(wp.xz) - 0.18) * min(wind, 1.6) * 0.16;
	ALBEDO = calm(soft_bright(mix(s, turf, g))); stony = (1.0 - g) * (1.0 - boulder);
	if (moss > 0.0) { float mk = smoothstep(0.40, 0.85, n.y * 0.62 + (texture(noise_tex, wp.xz * 0.31 + wp.y * 0.17).r - 0.5) * 1.9 + (c.r - 0.55) * 0.6) * moss; ALBEDO = mix(ALBEDO * vec3(0.74, 0.76, 0.78), vec3(0.19, 0.29, 0.10) * (0.7 + c.r * 0.6), mk * 0.85); }
	vec3 nn = normalize(n + (1.0 - g) * ((side ? vec3(0.0, 0.0, b.x) : vec3(b.x, 0.0, 0.0)) + vec3(0.0, -b.y * 0.7, 0.0)));
	nn = normalize(mix(nn, vec3(0.0, 1.0, 0.0), 0.55 * g * (1.0 - boulder)));
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz); ROUGHNESS = 1.0;
	float wk = soaked * (1.0 - g); float run = wk > 0.0 ? smoothstep(0.52, 0.72, texture(noise_tex, vec2((wp.x + wp.z) * 0.047, wp.y * 0.006)).r) : 0.0;
	ALBEDO *= 1.0 - wk * run * 0.28;     // rain: dark runs down the stone, and a cold sheen where it turns from the eye
	EMISSION = vec3(0.30, 0.40, 0.58) * wk * (pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0) * 0.30 + run * smoothstep(0.55, 0.80, a.r) * 0.10);
	EMISSION += ALBEDO * vec3(0.15, 0.14, 0.115) * stony * (1.0 - moonlit) * (1.0 - soaked);     // pale stone throws the day back into its own shade
	float ba = rock_basalt(stone) * (1.0 - g) * (1.0 - boulder);
	if (ba > 0.0 && n.y < 0.75) {     // the ground is still hot: embers sit in the seams near the foot, and breathe
		vec3 cl = basalt_column(side ? wp.z : wp.x, wp.y); float nz = texture(noise_tex, vec2(wp.x + wp.z, wp.y) * 0.045 + 0.3).r; float hot = 1.0 - smoothstep(0.4, 5.5, above + (nz - 0.5) * 14.0);
		float who = cl.y + step(0.5, cl.x);     // the seam belongs to the column on its right
		hot *= smoothstep(0.38, 0.62, hash12(vec2(who, 41.0))); float wide = mix(0.03, 0.08, hot); float seam = 1.0 - smoothstep(wide * 0.25, wide, cl.z); float halo = 1.0 - smoothstep(0.0, 0.34, cl.z); float breath = 0.75 + 0.25 * sin(TIME * 0.9 + who * 2.1);
		EMISSION += (vec3(1.0, 0.36, 0.06) * seam * 1.25 + vec3(0.42, 0.075, 0.015) * halo * 0.75) * hot * ba * breath;
	}
	if (wp.y < 1.4 && moss == 0.0) { float foam; ALBEDO = wet_line(ALBEDO, wp, texture(noise_tex, wp.xz * 0.23 + wp.y * 0.1).r, TIME, 1.0, foam); EMISSION += vec3(0.10, 0.11, 0.12) * foam; }
}
// stone that the sun only brushes counts as shade: the shadow map would cut steps into it
void light() { float att = LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, mix(1.0, ATTENUATION, 0.35), stony) : ATTENUATION;    // the map's coarse steps barely show on stone
	toon_light(NORMAL, LIGHT, VIEW, min(att, LIGHT_IS_DIRECTIONAL ? smoothstep(-0.16, 0.30, dot(mix(NORMAL, normalize(gn), 0.75 * stony), LIGHT)) : 1.0) * cloud, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.25 * (1.0 - stony), DIFFUSE_LIGHT, SPECULAR_LIGHT); if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT *= mix(vec3(1.0), rock_sun_tint(NORMAL, LIGHT, min(att, smoothstep(-0.16, 0.30, dot(mix(NORMAL, normalize(gn), 0.75 * stony), LIGHT)))), stony); }
