// The ground. All of its paint is one long recipe, and a phone pays for a long recipe even where little of it shows: with
// everything in it the chip keeps 4 groups of dots at work, with the meadow alone 10. So the recipe comes in several
// lengths, and every tile takes the shortest that can paint all that may ever be seen on it (World.ground_of; what lies
// where is written down by tools/art/bake_kinds.py). Left out by a switch:
//   NO_DRY sand, snow, ash    NO_LAVA melt and embers    NO_HEATH heather, wet stone    NO_TOWN laid stone, Hearthwall's square
//   NO_FALL banks under the falls    NO_ROCK steep stone    PALE the black and the snowy stone
//   FAR what is only drawn within 60 m (pebbles, leaves, joints in the stone)
// A switch must never change a tile that is allowed to have it: tools/same.sh against the version before.
#include "res://shaders/heather.gdshaderinc"
#include "res://shaders/toon.gdshaderinc"
uniform vec2 cinder = vec2(1e6);    // the middle of the Cinderlands: its pale ash is combed by the wind too
uniform vec3 cave;       // the underground water: no sand about it
uniform vec4 fall_pools[3];      // the pools under the falls: x, z, radius, level
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform sampler2D ground_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D normal_tex : filter_linear_mipmap, repeat_disable;
uniform vec4 paved[4];      // towns whose ways are laid with stone: x, z, reach, and the stone (0 pale flagstones, 1 warm sand-coloured slabs)
uniform sampler2D aux_tex : filter_linear_mipmap, repeat_disable;   // grass, lava, trodden path, how sandy the path is
uniform sampler2D rock_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D rockp_tex : filter_linear_mipmap, repeat_enable;   // painted blocks: value, crevice, normal
uniform sampler2D groundp_tex : filter_linear_mipmap, repeat_enable; // painted strokes: grass, earth, pebbles, patches
uniform float wet = 0.0;
uniform sampler2D shore_tex : filter_linear_mipmap, repeat_disable;   // metres to open water * 16
uniform vec3 sky_col : source_color = vec3(0.6, 0.68, 0.74);
varying vec3 wp; varying float cloud; varying float stony;
#include "res://shaders/hash.gdshaderinc"
#include "res://shaders/rockpaint.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/bank.gdshaderinc"
#include "res://shaders/wetline.gdshaderinc"
#include "res://shaders/wood.gdshaderinc"
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
float rnd(vec2 p) { return hash12(p); }
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w.y = hgt(ivec2(round((w.xz + 1600.0) / 2.0))) - UV.y;
	wp = w; VERTEX = vec3(VERTEX.x, w.y, VERTEX.z); NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment() {
	vec2 uv = (wp.xz + 1600.0) / 3202.0 + 0.5 / 1601.0;
	vec2 nf = texture(normal_tex, uv).rg * 2.0 - 1.0; vec3 n = normalize(vec3(nf.x, sqrt(max(1.0 - dot(nf, nf), 0.0)), nf.y));
	float d = distance(wp, CAMERA_POSITION_WORLD); float near = 1.0 - smoothstep(30.0, 170.0, d);
	vec4 s1 = texture(groundp_tex, wp.xz * 0.27); vec4 s2 = texture(groundp_tex, wp.zx * 0.059 + 0.37); vec3 aux = vec3(0.0); vec4 ax = texture(aux_tex, uv); aux = ax.rgb;
	// meadow: strokes near by, warm and cool patches further out
	float st = (s1.r - 0.5) * 0.55 * near + (s2.r - 0.5) * 0.62;
	vec3 g = texture(ground_tex, uv).rgb; vec3 g0 = g; float off = 1.0 - smoothstep(0.30, 0.55, aux.b);
#ifndef NO_DRY
	float sand = smoothstep(0.14, 0.30, g0.r - g0.b) * smoothstep(0.26, 0.42, g0.r) * smoothstep(0.0, 0.10, g0.r - g0.g) * off * (1.0 - smoothstep(0.05, 0.22, aux.g)); float snow = smoothstep(0.38, 0.55, min(g0.r, g0.b)) * smoothstep(-0.04, 0.04, g0.b - g0.r) * off;
	float ash = smoothstep(620.0, 500.0, distance(wp.xz, cinder)) * smoothstep(0.012, 0.035, g0.r - g0.g) * smoothstep(0.34, 0.50, g0.r) * off * (1.0 - smoothstep(0.05, 0.22, aux.g)) * (1.0 - snow);
#else
	const float sand = 0.0; const float snow = 0.0; const float ash = 0.0;
#endif
	g *= 1.0 + st * 0.62 * (1.0 - sand * 0.45) * (1.0 - snow * 0.72);
	vec2 rip = vec2(0.0);
#ifndef NO_DRY
	if (sand + snow + ash > 0.02) { // the wind combs sand into ripples and snow into long soft drifts
		vec2 wd = normalize(vec2(0.86, 0.50)); float wn = texture(noise_tex, wp.xz * 0.011).r; float wm = texture(noise_tex, wp.xz * 0.043 + 0.4).r;
		float ph = dot(wp.xz, wd) * 7.6 + wn * 58.0 + wm * 15.0; float pb = dot(wp.xz, wd) * 0.62 + wn * 17.0; float rn = 1.0 - smoothstep(14.0, 42.0, d); float rm = 1.0 - smoothstep(110.0, 260.0, d); float calm = smoothstep(0.30, 0.62, texture(noise_tex, wp.xz * 0.021 + 0.7).r);
		float small = sin(ph + 0.55 * sin(ph)); float big = sin(pb + 0.6 * sin(pb));
		// ripple bands: a thin pale crest and a broader shaded trough, plain to see underfoot
		float band = (smoothstep(0.45, 0.95, small) * 0.75 - smoothstep(0.2, -0.9, small)) * mix(0.55, 1.0, calm) * (1.0 - smoothstep(22.0, 70.0, d));
		g = mix(g, g * mix(vec3(0.84, 0.76, 0.68), vec3(1.10, 1.08, 1.04), step(0.0, band)), sand * abs(band) * 0.85);
#ifndef FAR
		if (sand > 0.3 && d < 34.0) { vec2 pc = wp.xz * 3.1; vec2 pi = floor(pc); float ph1 = hash12(pi); vec2 pp = fract(pc) - 0.5 - (vec2(fract(ph1 * 57.0), fract(ph1 * 131.0)) - 0.5) * 0.6; float pr = 0.10 + 0.17 * fract(ph1 * 19.0); float dense = smoothstep(0.42, 0.70, texture(noise_tex, wp.xz * 0.06 + 0.2).r);
			float pk = step(1.0 - 0.45 * dense, ph1) * smoothstep(pr, pr * 0.6, length(pp * vec2(1.0, 1.4))) * (1.0 - smoothstep(18.0, 34.0, d)) * sand; g = mix(g, mix(vec3(0.46, 0.27, 0.16), vec3(0.90, 0.70, 0.46), smoothstep(0.05, -0.06, pp.y)), pk); }
#endif
		g = mix(g, g * mix(vec3(0.70, 0.66, 0.71), vec3(1.13, 1.09, 1.06), step(0.0, band)), ash * abs(band));     // ripples in the ash, and black cinders lying in them
#ifndef FAR
		if (ash > 0.3 && d < 34.0) { vec2 ac = wp.xz * 2.3; vec2 ai = floor(ac); float ah = hash12(ai); vec2 ap = fract(ac) - 0.5 - (vec2(fract(ah * 57.0), fract(ah * 131.0)) - 0.5) * 0.6; float ar = 0.08 + 0.19 * fract(ah * 19.0);
			vec2 aq = vec2(ap.x * cos(ah * 40.0) - ap.y * sin(ah * 40.0), ap.x * sin(ah * 40.0) + ap.y * cos(ah * 40.0)); float al = max(abs(aq.x) * 1.5 + aq.y * 0.6, -aq.y * 1.3);     // sharp three-cornered chips, each lit on one face
			float ak = step(1.0 - 0.24 * smoothstep(0.30, 0.62, wm), ah) * smoothstep(ar, ar * 0.85, al) * (1.0 - smoothstep(18.0, 34.0, d)) * ash; g = mix(g, mix(vec3(0.24, 0.18, 0.23), vec3(0.66, 0.54, 0.54), step(0.02, aq.x)), ak); }
#endif
		g *= 1.0 + ash * (big * 0.07 * rm);
		g *= 1.0 + sand * (big * 0.085 * rm) + snow * (big * 0.045 * rm + small * 0.038 * rn * calm);
		float pale = smoothstep(0.17, 0.25, g0.b / max(g0.r, 0.01) * 0.62); g = mix(g, mix(vec3(0.80, 0.56, 0.27), vec3(0.95, 0.83, 0.60), pale), sand * mix(0.42, 0.62, pale)); g = mix(g, g * mix(vec3(1.10, 0.93, 0.76), vec3(1.02, 0.95, 0.86), pale), sand * smoothstep(0.1, -0.9, big) * 0.5 * rm);
		g = mix(g, vec3(1.06, 1.02, 0.95), snow * 0.6); g = mix(g, g * vec3(0.80, 0.90, 1.02), snow * smoothstep(0.0, -1.0, big) * 0.6 * rm);
		rip = wd * (cos(ph + 0.55 * sin(ph)) * (0.20 * sand + 0.04 * snow + 0.14 * ash) * rn * calm + cos(pb + 0.6 * sin(pb)) * (0.16 * sand + 0.13 * snow) * rm);
	}
#endif
	float lush = smoothstep(0.02, 0.14, g0.g - max(g0.b, g0.r * 0.96)); g = mix(g, g * vec3(1.17, 1.08, 0.72), smoothstep(0.48, 0.80, s2.a) * 0.55 * lush); g = mix(g, g * mix(vec3(0.90, 0.94, 0.98), vec3(0.76, 0.93, 0.90), lush), smoothstep(0.50, 0.18, s2.a) * 0.55);
	// far drifts of flowers, too small to be plants
	if (d < 170.0 && ax.r > 0.002 && g0.g >= 0.55 * max(g0.r + g0.b, 0.01)) { float bloom = smoothstep(0.56, 0.70, texture(noise_tex, wp.xz * 0.0085 + 0.3).r) * ax.r; g = mix(g, mix(vec3(0.95, 0.95, 0.88), mix(vec3(0.98, 0.85, 0.35), vec3(0.93, 0.70, 0.84), step(0.52, s2.a)), step(0.44, s2.a)), step(0.02, texture(groundp_tex, wp.xz * 0.40 + 0.17).b) * bloom * 0.85 * smoothstep(170.0, 90.0, d)); }
#ifndef FAR
	if (d < 26.0 && ax.r * lush > 0.0) g *= mix(vec3(1.0), mix(vec3(0.90, 0.93, 0.84), vec3(0.72, 0.80, 0.74), smoothstep(0.50, 0.66, texture(noise_tex, wp.xz * 0.021).r)), ax.r * lush * (1.0 - smoothstep(6.0, 26.0, d)));   // shade between the blades
#endif
	// a gust is seen crossing the meadow: the grass it bends shows its pale side
	float front = wind_front(wind_gust(wp.xz + (s2.rg - 0.5) * 6.0)) * (1.0 - smoothstep(140.0, 340.0, d));
	g *= mix(vec3(1.0), vec3(1.27, 1.23, 1.02), front * ax.r * lush) * (1.0 + front * sand * 0.10);
	// trodden earth with a ragged grassy edge
	float city = 0.0; float warm = 0.0;      // here the ways are laid with stone (asked only where there is a way at all)
#ifndef NO_TOWN
	if (aux.b > 0.02) { for (int i = 0; i < 4; i++) { if (paved[i].z <= 0.0) break; float in_ = smoothstep(0.0, -4.0, distance(wp.xz, paved[i].xy) - paved[i].z); if (in_ > city) { city = in_; warm = paved[i].w; } } }
#endif
	float m = aux.b + ((s1.r - 0.5) * 0.42 * near + (s2.g - 0.5) * 0.30) * (1.0 - city * 0.75); float path = smoothstep(0.44, 0.56, m);
	vec3 e = mix(g0 * 0.80 + vec3(0.07, 0.06, 0.05), vec3(0.93, 0.82, 0.60), ax.a) * (1.0 + (s1.g - 0.5) * 0.42 * near + (s2.g - 0.5) * 0.46); 
	float verge = smoothstep(0.12, 0.44, m) * (1.0 - path) * ax.a;     // beside the way the turf is worn down to the sand, with broken blades lying in it
	g = mix(g, e * vec3(0.90, 0.93, 0.82), verge * clamp(0.35 + (s2.g - 0.5) * 1.4 + (s1.r - 0.5) * 0.9, 0.0, 0.9));
	// on the snow a road is packed snow with two sled runs pressed into it, not grey gravel
#ifndef NO_DRY
	float frost = smoothstep(0.50, 0.64, min(g0.r, g0.g)) * smoothstep(-0.02, 0.01, g0.b - g0.r);
	float run = (1.0 - smoothstep(0.018, 0.050, abs(aux.b + (s2.g - 0.5) * 0.04 - 0.80))) * frost;
	e = mix(e, mix(vec3(0.80, 0.84, 0.93), vec3(0.95, 0.93, 0.90), smoothstep(0.35, 0.65, s2.g + (s1.r - 0.5) * 0.5 * near)), frost);
#else
	const float frost = 0.0; const float run = 0.0;
#endif
#ifndef NO_TOWN
	if (city > 0.0 && path > 0.0) {
		vec2 q = wp.xz + (s1.rg - 0.5) * 0.10; float row = floor(q.y / 0.86); float fy = q.y - row * 0.86; float wide = 0.95 + 0.75 * fract(row * 0.377 + 0.13); float qx = q.x + fract(row * 0.618) * 7.0; float col = floor(qx / wide); float fx = qx - col * wide;
		float joint = min(min(fy, 0.86 - fy), min(fx, wide - fx)); float one = fract(fract(row * 0.271 + 0.37) * 7.13 + fract(col * 0.437 + 0.11) * 5.71);
		vec3 slab = mix(mix(mix(vec3(0.80, 0.70, 0.55), vec3(0.89, 0.69, 0.45), warm), mix(vec3(0.90, 0.80, 0.63), vec3(0.96, 0.79, 0.53), warm), smoothstep(0.2, 0.7, one)), mix(vec3(0.70, 0.65, 0.57), vec3(0.80, 0.59, 0.40), warm), step(0.82, one)) * (1.0 + (s1.g - 0.5) * 0.20 * near + (s2.g - 0.5) * 0.24);
		slab *= 1.0 - 0.36 * smoothstep(0.050, 0.018, joint) * (1.0 - smoothstep(14.0, 46.0, d)); slab *= 1.0 + 0.07 * smoothstep(0.10, 0.05, joint) * smoothstep(0.03, 0.05, joint) * (1.0 - smoothstep(8.0, 22.0, d)); e = mix(e, slab, city);
	}
#endif
	g = mix(g, e, path); g *= 1.0 - 0.10 * smoothstep(0.30, 0.46, m) * smoothstep(0.62, 0.50, m);
#ifndef NO_DRY
	g = mix(g, vec3(0.58, 0.69, 0.90), run * (1.0 - smoothstep(60.0, 160.0, d)) * 0.85); g = mix(g, vec3(1.0, 0.98, 0.95), (1.0 - smoothstep(0.015, 0.035, abs(aux.b + (s2.g - 0.5) * 0.04 - 0.735))) * frost * 0.7);
#endif
#ifndef FAR
	float walk = (1.0 - smoothstep(22.0, 40.0, d)) * (1.0 - frost) * (1.0 - city);
	if (walk > 0.0 && m > 0.12) {
		float edge = smoothstep(0.95, 0.70, m) * smoothstep(0.24, 0.46, m);     // pebbles are kicked to the sides
		for (int k = 0; k < 2; k++) {
			float sc = k == 0 ? 2.3 : 5.5; vec2 pc = wp.xz * sc + float(k) * 17.3; vec2 id = floor(pc); float h1 = rnd(id); float h2 = rnd(id + 7.7); float h3 = rnd(id + 13.1);
			if (h1 > 0.010 + edge * (k == 0 ? 0.50 : 0.55)) continue;
			float a_ = h2 * 6.28; vec2 q = fract(pc) - 0.5 - (vec2(h2, h3) - 0.5) * 0.4; q = vec2(q.x * cos(a_) + q.y * sin(a_), q.y * cos(a_) - q.x * sin(a_));
			float rr = 0.12 + h3 * h3 * 0.28; float dd = length(q * vec2(1.0, 1.0 + h2 * 0.9)) + (s1.r - 0.5) * 0.10;
			g *= 1.0 - 0.22 * walk * smoothstep(rr * 1.6, rr * 0.9, length(q - vec2(0.05, 0.08))) * (1.0 - step(dd, rr));
			g = mix(g, mix(vec3(0.50, 0.46, 0.41), vec3(0.82, 0.78, 0.68), h3) * (1.05 - (q.y + q.x * 0.4) * 1.1), walk * smoothstep(rr, rr * 0.75, dd));
		}
		vec2 bc = wp.xz * 3.6; vec2 bi = floor(bc); float b1 = rnd(bi + 3.3); float a2 = rnd(bi + 9.9) * 6.28; vec2 bq = fract(bc) - 0.5; vec2 bd = vec2(cos(a2), sin(a2));
		float blade = step(0.55, b1) * smoothstep(0.075, 0.025, abs(dot(bq, vec2(-bd.y, bd.x)))) * smoothstep(0.46, 0.20, abs(dot(bq, bd)));
		g = mix(g, mix(vec3(0.83, 0.74, 0.40), vec3(0.50, 0.56, 0.22), step(0.8, b1)), blade * verge * walk * 0.85);
	}
#endif
	// Hearthwall's square: cart ruts round the fire and out to the gates, worn slabs about the fire and the well
#ifndef NO_TOWN
	vec2 hw = wp.xz - vec2(0.0, 360.0); float hr = length(hw);
	if (hr < 38.0) {
		// one centre line for the ring and the two gate roads, joined with a curve; the wheels run 0.72 either side of it
		float wob = (s2.g - 0.5) * 0.7; float c_ = abs(length(hw + vec2(0.0, 3.0)) - 13.0 + wob);     // the carts turn just north of the middle
		for (int k = 0; k < 2; k++) {
			vec2 go = k == 0 ? normalize(vec2(170.0, -190.0)) : normalize(vec2(0.13, 1.0));
			float t_ = length(hw - go * max(dot(hw, go), k == 0 ? 13.5 : 10.5)) + wob * 0.5;   // and fork into it
			float h_ = max(3.0 - abs(c_ - t_), 0.0); c_ = min(c_, t_) - h_ * h_ / 12.0;
		}
		float ru = abs(c_ - 0.62 + (s1.r - 0.5) * 0.16);
		float rut = smoothstep(0.32, 0.10, ru) * path * smoothstep(0.16, 0.40, texture(noise_tex, wp.xz * 0.07).r + (s1.r - 0.5) * 0.2) * smoothstep(37.0, 27.0, hr);     // they peter out before the wall
		g = mix(g, g * vec3(0.62, 0.53, 0.45) * (1.0 + (s1.g - 0.5) * 0.45), rut); g *= 1.0 + 0.18 * smoothstep(0.18, 0.0, abs(ru - 0.40)) * path;     // pressed earth between two low pale ridges
		float lay = max(smoothstep(4.4, 3.2, hr + wob * 1.5) * smoothstep(1.0, 1.2, hr), smoothstep(3.6, 2.6, length(wp.xz - vec2(9.5, 350.0)) + wob * 1.5));
		if (lay > 0.0) {
			vec2 sc2 = wp.xz * 1.55 + (texture(noise_tex, wp.xz * 0.23).rg - 0.5) * 0.5; vec2 ci = floor(sc2); vec2 cf = fract(sc2); float f1 = 8.0; float f2 = 8.0; vec2 who = ci;
			for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 o = vec2(float(i), float(j)); vec2 c_ = o + vec2(rnd(ci + o), rnd(ci + o + 5.1)) * 0.8 + 0.1 - cf; float dd = dot(c_, c_); if (dd < f1) { f2 = f1; f1 = dd; who = ci + o; } else f2 = min(f2, dd); }
			float e_ = sqrt(f2) - sqrt(f1) + (s1.r - 0.5) * 0.09; float gap = smoothstep(0.05, 0.11, e_); float stone = step(1.0 - lay * 0.92, rnd(who + 2.2)) * step(0.14, rnd(who + 4.4));
			// warm, foot-worn faces with rounded pale rims; moss and soil fill the joints
			vec3 slab = mix(vec3(0.62, 0.54, 0.43), vec3(0.76, 0.69, 0.55), rnd(who)) * (1.0 + (s1.g - 0.5) * 0.55 + (s2.g - 0.5) * 0.25);
			slab *= 1.0 + 0.16 * smoothstep(0.24, 0.12, e_) - 0.10 * smoothstep(0.30, 0.0, sqrt(f1)) + 0.0;
			vec3 joint = mix(vec3(0.34, 0.29, 0.20), vec3(0.34, 0.45, 0.16), smoothstep(0.40, 0.62, texture(noise_tex, wp.xz * 0.31).r + (s1.b - 0.1) * 0.6));
			slab = mix(slab, joint * 1.25, smoothstep(0.55, 0.75, texture(noise_tex, wp.xz * 0.53 + 0.4).r) * smoothstep(0.34, 0.14, e_));
			g = mix(g, mix(joint, slab, gap), stone);
		}
	}
#endif
	// about open water the bank is painted like the meadow: lush turf, drifts of dry and of dark, bare earth, each with its own edge
	float wd_ = shore_dist(shore_tex, uv);
	if (wd_ < 15.9 && wp.y > 0.2) {      // further off than the map knows there is no bank
		float bank = bank_at(g0.rgb, wp.y, wd_, s2.g - 0.5 + (s1.r - 0.5) * 0.35 * near) * (1.0 - path) * (1.0 - smoothstep(3.5, 5.0, wp.y));
		float p1 = texture(noise_tex, wp.xz * 0.043 + 0.2).r + (s1.r - 0.5) * 0.06 * near; float p2 = texture(noise_tex, wp.xz * 0.107 + 0.6).r + (s1.g - 0.5) * 0.07 * near;
		vec3 turf = bank_green(g0.rgb) * (1.0 + (s1.g - 0.5) * 0.34 * near + (s2.r - 0.5) * 0.22);
		turf = mix(turf, turf * vec3(0.81, 0.90, 0.78), smoothstep(0.535, 0.56, p1)); turf = mix(turf, turf * vec3(1.22, 1.10, 0.78), smoothstep(0.445, 0.42, p1));
		turf = mix(turf, turf * vec3(1.16, 1.18, 0.86), smoothstep(0.56, 0.58, p2)); turf = mix(turf, vec3(0.66, 0.57, 0.37) * (1.0 + (s1.b - 0.2) * 0.4), smoothstep(0.395, 0.37, p2) * 0.8);
		g = mix(g, turf, bank);
	}
	// a strand of pale sand at the water's edge, and on the bed under the shallows (dull where the land itself is dark)
	float strand = smoothstep(0.85, 0.30, wp.y + (s2.r - 0.5) * 0.45 + (s1.r - 0.5) * 0.12 * near) * smoothstep(-6.0, -1.0, wp.y) * (1.0 - snow) * (1.0 - smoothstep(0.05, 0.22, aux.g));
	strand *= smoothstep(11.0, 6.0, wd_ + (s2.r - 0.5) * 4.0);     // a strand only where water is near
	strand *= step(cave.z, distance(wp.xz, cave.xy));
	g = mix(g, vec3(0.90, 0.81, 0.60) * clamp(dot(g0, vec3(0.3, 0.55, 0.15)) * 1.9 - 0.12, 0.22, 1.05) * (1.0 + (s1.g - 0.5) * 0.3 * near) * mix(1.0, 0.88, smoothstep(0.55, 0.05, wp.y)), strand * 0.85);
	// cliffs: hewn blocks from two sides, larger ones for the distance
	vec2 ux = vec2(wp.z, -wp.y); vec2 uz = vec2(wp.x, -wp.y);
	vec3 fn = normalize(cross(dFdx(wp), dFdy(wp))); float ny = n.y; vec3 normal_tex_n = abs(n); n.y = mix(n.y, min(n.y, abs(fn.y)), (1.0 - smoothstep(300.0, 500.0, d)) * smoothstep(0.64, 0.52, abs(fn.y))); // a steep facet is stone, whatever its corners say
	float slope = 1.0 - smoothstep(0.60, 0.82, n.y);
	vec3 tn = normalize(mix(normal_tex_n, abs(fn), 0.75 * (1.0 - smoothstep(120.0, 260.0, d)))); vec3 w3 = tn * tn; w3 *= w3; w3.y *= 1.6; w3 /= w3.x + w3.y + w3.z + 1e-5; vec2 w2 = w3.xz;
	vec4 rt = texture(rock_tex, uv); vec3 rock = rt.rgb; vec3 nn = n; float ledge = 0.0;
#ifndef NO_ROCK
	if (slope > 0.001 && n.y + (s2.r - 0.5) * 0.10 < 0.84) { // (above that none of it could show) the same stone as the cliff pieces, turned in the same broad facets
		vec3 face = fn * (dot(fn, n) < 0.0 ? -1.0 : 1.0); face = normalize(mix(normalize(vec3(n.x, n.y, n.z)), face, 0.75 * (1.0 - smoothstep(140.0, 320.0, d))));
		vec2 bump; vec3 plain = rock; rock = rock_paint(wp, face, plain, d, 0.88, bump);
#ifndef FAR
		if (d < 60.0) { vec2 out_ = wp.xz + face.xz * 1.6; rock = rock_foot(rock, wp, wp.y - hgt(ivec2(round((out_ + 1600.0) / 2.0))), g); }
#endif
		nn = normalize(face + (w2.x > w2.y ? vec3(0.0, 0.0, bump.x) : vec3(bump.x, 0.0, 0.0)) + vec3(0.0, -bump.y * 0.7, 0.0));
		float cleft = smoothstep(0.82, 0.62, dot(rock, vec3(0.3, 0.55, 0.15)) / max(dot(plain, vec3(0.3, 0.55, 0.15)), 0.05)) * smoothstep(0.50, 0.64, min(g0.r, g0.g)) * smoothstep(0.0, 0.02, g0.b - g0.r); rock = mix(rock, vec3(0.50, 0.68, 0.88), cleft * 0.40);      // blue ice in the clefts of the snow lands only
		ledge = (dot(rock, vec3(0.3, 0.55, 0.15)) / max(dot(plain, vec3(0.3, 0.55, 0.15)), 0.05) - 0.9) * 0.14;
	}
#endif
	float r = 1.0 - smoothstep(0.69, 0.75, n.y + ledge * 0.7 + (s2.r - 0.5) * 0.10);
	rock = mix(rock, g0 * 0.86, smoothstep(0.52, 0.74, n.y + ledge) * 0.55);
	g *= 1.0 - 0.30 * smoothstep(0.90, 0.76, ny) * (1.0 - r);
	float wood = textureLod(wood_tex, uv, 0.0).r;
	if (wood > 0.02) {
		g = wood_floor(g, wp.xz, noise_tex, wood * (1.0 - path * 0.55), TIME);
		// last year's leaves lie in drifts: ochre, rust and pale gold
#ifndef FAR
		if (d < 34.0) {
			vec2 lc = wp.xz * 3.6; vec2 id = floor(lc); float h1 = rnd(id + 3.1); float h2 = rnd(id + 9.4);
			float heap = smoothstep(0.46, 0.66, texture(noise_tex, wp.xz * 0.083 + 0.9).r);
			if (h1 < heap * 0.55 * wood) {
				float an = h2 * 6.28; vec2 q = fract(lc) - 0.5 - (vec2(fract(h2 * 57.0), fract(h2 * 131.0)) - 0.5) * 0.4; q = vec2(q.x * cos(an) + q.y * sin(an), q.y * cos(an) - q.x * sin(an));
				float leaf = smoothstep(0.30, 0.25, length(q * vec2(1.0, 2.1)) + abs(q.x) * 0.25) * (1.0 - smoothstep(20.0, 34.0, d)) * (1.0 - r);
				vec3 lcol = h2 < 0.45 ? vec3(0.80, 0.56, 0.16) : (h2 < 0.75 ? vec3(0.62, 0.29, 0.13) : vec3(0.88, 0.76, 0.34));
				g = mix(g, lcol * (1.0 - step(0.0, q.y) * 0.18), leaf);
			}
		}
#endif
	}
	// the storm heights (where rock_tex says the stone is wet) carry drifts of heather, mauve with a broken edge
#ifndef NO_HEATH
	float high = rt.a * (1.0 - r) * (1.0 - path);
	if (high > 0.02) { float hm = heather_at(wp.xz, noise_tex) * high; float fleck = texture(noise_tex, wp.xz * 0.9).r;
		g = mix(g, mix(vec3(0.30, 0.17, 0.27), vec3(0.55, 0.30, 0.46), smoothstep(0.42, 0.60, fleck)), hm * smoothstep(0.30, 0.52, texture(noise_tex, wp.xz * 0.23).r) * 0.75); }
#endif
	// about the foot of a fall the bank is wet dark rock, with moss in cushions on it
#ifndef NO_FALL
	for (int i = 0; i < 3; i++) {
		vec4 f = fall_pools[i]; float far_ = length(wp.xz - f.xy) / max(f.z, 0.01) + (s2.r - 0.5) * 0.9;
		float k = (1.0 - smoothstep(1.6, 2.3, far_)) * (1.0 - smoothstep(f.w + 1.2, f.w + 2.6, wp.y + (s2.g - 0.5) * 2.0));
		if (k <= 0.0) continue;
		vec2 pb; vec3 wetrock = rock_planes(wp.xz * 1.7 + wp.y, vec3(0.34, 0.38, 0.38), pb);
		float moss_ = smoothstep(0.50, 0.57, texture(noise_tex, wp.xz * 0.17 + wp.y * 0.05).r + (s1.r - 0.5) * 0.18);
		wetrock = mix(wetrock, vec3(0.27, 0.43, 0.12) * (1.0 + (s1.g - 0.5) * 0.8), moss_ * smoothstep(f.w - 0.3, f.w + 0.2, wp.y));
		g = mix(g, wetrock, k); rock = mix(rock, mix(rock * vec3(0.66, 0.71, 0.73), wetrock, 0.35), k); path *= 1.0 - k;
	}
#endif
	stony = r;
	ALBEDO = soft_bright(calm(mix(g, rock, r))) * mix(1.0, 0.72, wet * (1.0 - r * 0.5));
	NORMAL = normalize((VIEW_MATRIX * vec4(mix(normalize(mix(n, vec3(0.0, 1.0, 0.0), 0.25) - vec3(rip.x, 0.0, rip.y)), nn, r), 0.0)).xyz);
#ifndef NO_LAVA
	float lava = smoothstep(0.35, 0.7, aux.g + (s2.r - 0.5) * 0.4);
#else
	const float lava = 0.0;
#endif
	EMISSION = vec3(0.0);
#ifndef NO_LAVA
	if (lava > 0.01) { // slow plates of dark crust ride on the melt; the seams and the banks glow
		vec2 fl = wp.xz + (texture(noise_tex, wp.xz * 0.02 + TIME * 0.004).rg - 0.5) * 5.0 + vec2(TIME * 0.22, TIME * 0.13);
		vec4 pl = texture(rockp_tex, fl * 0.052); vec4 ps = texture(rockp_tex, fl.yx * 0.17 + 0.3); float crust = smoothstep(0.42, 0.86, pl.g * mix(1.0, ps.g, 0.5) + (texture(noise_tex, wp.xz * 0.035 - TIME * 0.006).r - 0.5) * 0.9);
		float bank = smoothstep(0.75, 0.40, aux.g); crust *= 1.0 - bank * 0.8; float heat = 0.5 + 0.5 * sin(TIME * 0.9 + pl.r * 9.0 + ps.r * 4.0);
		vec3 melt = mix(vec3(1.0, 0.24, 0.02), vec3(1.0, 0.74, 0.22), smoothstep(0.30, 0.85, 1.0 - pl.g * 0.7 + heat * 0.22 + bank * 0.25)); vec3 skin = mix(vec3(0.20, 0.035, 0.02), vec3(0.62, 0.10, 0.015), smoothstep(0.55, 0.15, pl.r * 0.6 + ps.r * 0.4) + heat * 0.12);
		EMISSION = mix(melt * 1.25, skin, crust * 0.88) * lava;
	}
#endif
	EMISSION += ALBEDO * vec3(0.15, 0.14, 0.115) * r * (1.0 - moonlit) * (1.0 - rt.a);
	// frost and quartz catch the light, one grain at a time
#ifndef NO_DRY
#ifndef FAR
	if (snow + sand > 0.02 && d < 38.0) { vec2 gc = wp.xz * 9.0; vec2 gi = floor(gc); float gh = hash12(gi); vec2 gp = fract(gc) - 0.5 - (vec2(fract(gh * 57.0), fract(gh * 131.0)) - 0.5) * 0.6; float gl = step(0.90, gh) * smoothstep(0.16, 0.02, length(gp)) * pow(0.5 + 0.5 * sin(gh * 400.0 + dot(CAMERA_POSITION_WORLD.xz, vec2(2.1, 1.7)) + TIME * 0.9), 6.0); EMISSION += vec3(0.95, 1.0, 1.0) * gl * (snow * 0.9 + sand * 0.35) * (1.0 - r) * (1.0 - smoothstep(16.0, 38.0, d)); }
#endif
#endif
#ifndef NO_DRY
	EMISSION += vec3(0.030, 0.048, 0.080) * snow * (1.0 - r);
#endif
#ifndef NO_LAVA
	float cr = smoothstep(0.05, 0.22, aux.g) * (1.0 - r) * (1.0 - lava); // cooling crust: embers show in the cracks
	if (cr > 0.01) { float gap = 1.0 - mix(texture(rockp_tex, wp.xz * 0.075).g, texture(rockp_tex, wp.zx * 0.021 + 0.4).g, 0.35); gap += (s1.r - 0.5) * 0.22 * near + (texture(rockp_tex, wp.xz * 0.31).r - 0.55) * 0.30 * near; float ember = smoothstep(0.24, 0.40, gap) * cr * (0.55 + 0.45 * sin(TIME * 0.7 + s2.r * 14.0)); EMISSION += mix(vec3(1.0, 0.26, 0.03), vec3(1.0, 0.72, 0.25), smoothstep(0.40, 0.85, gap)) * ember * 1.25; ALBEDO *= 1.0 - 0.35 * cr * smoothstep(0.15, 0.45, gap); }
#endif
#ifndef NO_HEATH
	float wk = rt.a * r; if (wk > 0.01) { float run = smoothstep(0.52, 0.72, texture(noise_tex, vec2((wp.x + wp.z) * 0.047, wp.y * 0.006)).r); ALBEDO *= 1.0 - wk * run * 0.28; EMISSION += vec3(0.30, 0.40, 0.58) * wk * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0) * 0.30; }     // wet stone, as on the cliff pieces
#endif
	// rain lies on level ground as a film: in the hollows it takes the sky, and each drop rings it
	if (wet > 0.01 && d < 90.0) {
		float low = texture(noise_tex, wp.xz * 0.055).r + path * 0.12 + (s1.r - 0.5) * 0.10;
		float film = wet * smoothstep(0.54, 0.63, low) * smoothstep(0.93, 0.98, ny) * (1.0 - r) * (1.0 - snow) * (1.0 - sand * 0.6) * (1.0 - smoothstep(60.0, 90.0, d));
		if (film > 0.01) {
			float up = clamp(normalize(CAMERA_POSITION_WORLD - wp).y, 0.0, 1.0);
			float mirror = 0.12 + 0.34 * pow(1.0 - up, 3.0);
			vec2 cq = wp.xz * 2.4; vec2 ci = floor(cq); float h = hash12(ci); float beat = TIME * 1.4 + h * 7.0; float age = fract(beat); float falls = step(fract(h * 13.0 + floor(beat) * 0.618), 0.42);   // not every cell, every time
			vec2 cp = fract(cq) - 0.5 - (vec2(fract(h * 57.0), fract(h * 131.0)) - 0.5) * 0.3;
			float ring = smoothstep(0.055, 0.0, abs(length(cp) - age * 0.34)) * (1.0 - age) * (1.0 - smoothstep(10.0, 24.0, d)) * falls;
			ALBEDO *= 1.0 - film * mix(0.45, 0.25, path);
			EMISSION += sky_col * (mirror + ring * 0.6) * film * mix(0.55, 1.0, path);
		}
	}
	if (wp.y < 1.4) { float foam; ALBEDO = wet_line(ALBEDO, wp, texture(noise_tex, wp.xz * 0.23).r, TIME, (1.0 - smoothstep(0.72, 0.90, n.y)) * (1.0 - lava), foam); EMISSION += vec3(0.10, 0.11, 0.12) * foam; }
	ALBEDO *= 1.0 - lava; ROUGHNESS = 1.0;
	cloud = mix(0.60, 1.0, smoothstep(0.40, 0.56, texture(noise_tex, wp.xz * 0.00115 - cloud_off).r));
}
// stone that the sun only brushes counts as shade: the shadow map would cut steps into it
void light() { float att = LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, mix(1.0, ATTENUATION, 0.35), stony) : ATTENUATION;
	toon_light(NORMAL, LIGHT, VIEW, min(att, LIGHT_IS_DIRECTIONAL ? smoothstep(0.0, mix(0.12, 0.26, stony), dot(NORMAL, LIGHT)) : 1.0) * cloud, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.0, DIFFUSE_LIGHT, SPECULAR_LIGHT); if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT *= mix(vec3(1.0), rock_sun_tint(NORMAL, LIGHT, att), stony); }
