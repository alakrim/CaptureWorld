shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://shaders/toon.gdshaderinc"
#include "res://shaders/hash.gdshaderinc"
// One blade is a bent centre line; its width always turns to the lens, so a meadow never thins out to wires.
// NORMAL: direction of growth. UV: signed half width, height along the blade. COLOR: tone, petal, which petal colour.
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/heather.gdshaderinc"
#include "res://shaders/bank.gdshaderinc"
#include "res://shaders/wood.gdshaderinc"
global uniform vec3 player_pos;
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform sampler2D ground_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D aux_tex : filter_linear, repeat_disable;
uniform sampler2D rock_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D noise_tex : filter_linear, repeat_enable;
uniform sampler2D shore_tex : filter_linear, repeat_disable;
uniform float area = 50.0;
uniform vec4 mown[4];          // fights flatten the grass: centre and radius, so marks and small beasts show
uniform vec4 wake[7];          // where a runner has just been: x, z, half width, how fresh
uniform vec4 shade[6];         // who stands in the grass: place and half width, for the dark pool underneath
uniform float bloom = 0.0;     // 1: a flower that only stands in the drifts painted on the far ground; 2: a heather tuft
varying vec3 col; varying float cloud; varying vec3 glow;
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
float ground(vec2 xz) {
	vec2 g = (xz + 1600.0) / 2.0; ivec2 i = ivec2(floor(g)); vec2 f = fract(g);
	float a = hgt(i), b = hgt(i + ivec2(1, 0)), c = hgt(i + ivec2(0, 1)), d = hgt(i + ivec2(1, 1));
	return f.x + f.y < 1.0 ? a + (b - a) * f.x + (c - a) * f.y : d + (c - d) * (1.0 - f.x) + (b - d) * (1.0 - f.y);
}
void vertex() {
	vec2 o = MODEL_MATRIX[3].xz; vec2 fwd = -normalize(INV_VIEW_MATRIX[2].xz + vec2(1e-4)); vec2 ctr = player_pos.xz + fwd * area * mix(0.17, 0.30, smoothstep(28.0, 36.0, area));
	o += floor((ctr - o) / area + 0.5) * area;
	vec2 uv = (o + 1600.0) / 3202.0 + 0.5 / 1601.0;
	float r = hash12(floor(o * 3.0)); float r2 = fract(r * 57.31);
	float edge = smoothstep(area * 0.5, area * mix(0.26, 0.36, smoothstep(28.0, 36.0, area)), distance(o, ctr) * mix(0.86, 1.14, r));
	// a blade that will not stand is found out as early as may be: a third of them are beyond the rim or on bare ground
	float k = 0.0; float dens = 0.0; float gy = 0.0; float bank = 0.0; float stand = 0.0; float wk = 1.0; float cd = 0.0; vec3 land = vec3(0.0); vec4 ax = vec4(0.0);
	if (edge > 0.0) { ax = textureLod(aux_tex, uv, 0.0); dens = ax.r; gy = ground(o); }
	if (edge > 0.0 && (bloom > 1.5 || gy < 5.0 || dens >= r * 0.85 + 0.08)) {
	float tall = textureLod(noise_tex, o * 0.021, 0.0).r; land = textureLod(ground_tex, uv, 0.0).rgb;
	if (gy < 5.0) {
		bank = bank_at(land, gy, shore_dist(shore_tex, uv), r - 0.5) * (1.0 - smoothstep(3.5, 5.0, gy));
		dens = max(dens, bank * 0.85 * smoothstep(0.38, 0.47, textureLod(noise_tex, o * 0.107 + 0.6, 0.0).r));     // bare earth stays bare
	}
	// short turf that shows the paws of beasts, with stands of tall grass in it
	stand = smoothstep(0.50, 0.66, tall + (r2 - 0.5) * 0.20); float hk = mix(mix(0.42, 0.60, r2), mix(1.0, 1.36, r2), stand);
	k = step(r * 0.85 + 0.08, dens) * edge * hk * mix(0.62, 1.0, smoothstep(0.1, 0.7, dens)); wk = bloom > 0.5 ? 1.0 : mix(0.86, 1.04, stand) / hk;
	if (bloom > 0.5) k = step(r * 0.85 + 0.08, dens) * edge * step(0.60 - r * 0.10, textureLod(noise_tex, o * 0.0085 + 0.3, 0.0).r) * mix(0.8, 1.2, r) * mix(0.72, 1.0, stand);
	float ling = textureLod(rock_tex, uv, 0.0).a; if (ling > 0.0) ling *= heather_at(o, noise_tex);
	if (bloom > 1.5) k = step(r * 0.8 + 0.15, ling) * step(0.3, dens + 0.25) * step(ax.b, 0.3) * edge * mix(0.75, 1.25, r2);
	else k *= 1.0 - 0.55 * ling;     // the grass is short among the heather
	cd = distance(vec3(o.x, gy + 0.3, o.y), CAMERA_POSITION_WORLD);
	if (bloom < 0.5) k *= mix(0.62, 1.0, smoothstep(36.0, 41.0, distance(o, vec2(0.0, 360.0))));     // short turf within Hearthwall's walls
	k *= smoothstep(0.7, 2.6, cd); // no blade may stand before the lens
	// nor hide the Warden above the shins, nor fill the picture where the ground rises towards the lens
	vec2 eye = CAMERA_POSITION_WORLD.xz; vec2 line = player_pos.xz - eye; float s_ = clamp(dot(o - eye, line) / max(dot(line, line), 0.01), 0.0, 1.0); float lane = smoothstep(1.5, 0.6, distance(o, eye + line * s_)) * step(s_, 0.97);
	float room = (mix(CAMERA_POSITION_WORLD.y, player_pos.y + 0.30, s_) - gy) / 0.80; k = mix(k, min(k, max(room, 0.16)), lane);
	k = mix(k, min(k, max((CAMERA_POSITION_WORLD.y - 0.32 * cd - gy) / 0.80, 0.22)), smoothstep(5.0, 3.0, cd));
	}
	if (k <= 0.001) { VERTEX = vec3(0.0); col = vec3(0.0); glow = vec3(0.0); cloud = 0.0; } else {     // a blade that is not there costs no more than that
	vec3 v = mat3(MODEL_MATRIX) * VERTEX * k; vec3 grow = normalize(mat3(MODEL_MATRIX) * NORMAL);
	float gust = wind_gust(o) * min(wind, 1.6); float t = TIME * (1.6 + wind * 0.4);
	float h = UV.y; float hh = clamp(VERTEX.y / 0.72, 0.0, 1.0); vec2 bend = (wind_dir * (0.08 * wind + gust * 0.62) + 0.05 * vec2(sin(t + o.x), cos(t * 1.2 + o.y)) * wind + wind_dir * sin(t * 2.6 - dot(o, wind_dir) * 1.4) * 0.07 * gust) * k;
	v.xz += bend * hh * hh; v.y -= dot(bend, bend) * hh * hh * 0.45;
	vec2 away = o - player_pos.xz; float pd = length(away); v.xz += normalize(away + 1e-4) * smoothstep(1.3, 0.2, pd) * 0.45 * hh; v.y *= mix(1.0, 0.5, smoothstep(1.2, 0.2, pd));
	float parted = 0.0; vec2 apart = vec2(0.0);
	for (int i = 0; i < 7; i++) {
		if (wake[i].w > 0.0) { vec2 off = o - wake[i].xy; float f = wake[i].w * smoothstep(wake[i].z, wake[i].z * 0.25, length(off)); if (f > parted) { parted = f; apart = off; } }
	}
	if (parted > 0.0) { v.xz += normalize(apart + 1e-4) * parted * 0.28 * hh * k; v.y *= 1.0 - 0.45 * parted; }
	for (int i = 0; i < 4; i++) {
		if (mown[i].w > 0.0) { float low = smoothstep(mown[i].w, mown[i].w * 0.7, distance(o, mown[i].xz)); v.y *= mix(1.0, 0.24, low); v.xz *= mix(1.0, 0.6, low); }
	}
	vec3 wpos = vec3(o.x, gy - 0.04, o.y) + v;
	vec3 look = normalize(CAMERA_POSITION_WORLD - wpos); vec3 side = cross(grow, look); side = normalize(side + vec3(1e-4, 0.0, 0.0));
	wpos += side * UV.x * k * wk * (1.0 + cd * 0.022);
	mat3 turn = mat3(MODEL_MATRIX); float sq = dot(turn[0], turn[0]);     // turned and evenly scaled: its inverse is its transpose
	VERTEX = transpose(turn) * (wpos - MODEL_MATRIX[3].xyz) / sq; NORMAL = vec3(0.0, 1.0, 0.0);
	vec3 g = soft_bright(land);
	g = mix(g, soft_bright(bank_green(land)), bank * (1.0 - smoothstep(0.02, 0.35, dens - bank * 0.85)));
	// a soft continuous meadow: dark at the foot, sun-caught tips, drifts of olive and of cool green
	float patchy = textureLod(noise_tex, o * 0.047 + 0.37, 0.0).r; float green = smoothstep(0.0, 0.10, g.g - max(g.r, g.b));
	vec3 tone = mix(vec3(0.86, 0.97, 0.92), vec3(1.10, 1.03, 0.88), smoothstep(0.3, 0.7, patchy)) * mix(0.90, 1.10, COLOR.r);
	vec3 foot = g * tone * mix(vec3(0.78), vec3(0.70, 0.80, 0.76), green); vec3 mid = g * tone * mix(vec3(0.96), vec3(0.90, 0.96, 0.90), green);
	vec3 tip = g * tone * mix(vec3(1.10), vec3(1.08, 1.08, 1.02), green) * 1.0;
	tip *= mix(vec3(0.95), vec3(1.36, 1.31, 1.05), wind_front(gust));
	tip = mix(tip, tip * vec3(1.09, 1.07, 1.02), step(0.86, COLOR.r));
	foot = mix(mix(foot, mid, 0.62), foot, stand);   // sun reaches the bottom of short turf
	col = h < 0.5 ? mix(foot, mid, h * 2.0) : mix(mid, tip, h * 2.0 - 1.0); col *= mix(vec3(1.10, 1.07, 0.98), vec3(1.0), stand);
	if (bloom > 1.5) col = h < 0.6 ? mix(g * 0.55, vec3(0.20, 0.24, 0.17), h) : mix(vec3(0.44, 0.22, 0.40), vec3(0.80, 0.48, 0.68), COLOR.r) * mix(0.9, 1.12, patchy);
	else if (COLOR.g > 0.25) {
		float which = textureLod(noise_tex, o * 0.031 + 0.8, 0.0).r + (r - 0.5) * 0.16;
		vec3 petal = which < 0.44 ? vec3(0.93, 0.93, 0.88) : (which < 0.54 ? vec3(0.96, 0.80, 0.26) : (which < 0.62 ? vec3(0.90, 0.62, 0.80) : vec3(0.62, 0.60, 0.92)));
		col = COLOR.g > 0.75 ? mix(petal * 0.82, petal, COLOR.b) : vec3(0.93, 0.66, 0.16);
	}
	col *= mix(vec3(1.0), vec3(1.13, 1.12, 1.02), parted * h);
	col = wood_floor(col, o, noise_tex, textureLod(wood_tex, uv, 0.0).r, TIME);
	float dim = mix(0.62, 1.0, smoothstep(0.10, 0.85, pd));
	for (int i = 0; i < 6; i++) { if (shade[i].w > 0.0) dim = min(dim, mix(0.50, 1.0, smoothstep(0.25, 1.0, distance(o, shade[i].xz) / shade[i].w))); }
	col *= mix(vec3(dim * 0.94, dim, mix(dim, 1.0, 0.12)), vec3(1.0), smoothstep(0.35, 1.0, h) * 0.45);
	// under the violet sky some blades and every flower hold their own light
	float deep = smoothstep(0.03, 0.12, g.b - g.r) * smoothstep(0.55, 0.35, g.b); float pulse = 0.72 + 0.28 * sin(TIME * 0.8 + o.x * 0.21 + o.y * 0.17);
	vec3 lamp = mix(vec3(0.10, 0.62, 0.70), vec3(0.46, 0.28, 0.86), smoothstep(0.42, 0.58, patchy)); glow = lamp * deep * pulse * (COLOR.g > 0.25 ? 0.75 : h * h * h * mix(0.22, 1.35, step(0.72, COLOR.r)));
	cloud = mix(0.60, 1.0, smoothstep(0.40, 0.56, textureLod(noise_tex, o * 0.00115 - cloud_off, 0.0).r));
	}
}
void fragment() { ALBEDO = calm(col); EMISSION = glow; ROUGHNESS = 1.0; NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); }
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION * cloud, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.0, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
