// One stone for the whole island: the cliff pieces (rock.gdshader) and the steep ground between them
// (terrain.gdshader) are painted by these, so that no seam shows between the two. Wants rockp_tex and noise_tex.
vec3 rock_paint(vec3 at, vec3 nm, vec3 base, float dist, float lit, out vec2 bump) {
	vec2 w = nm.xz * nm.xz; w = w * w + 1e-4; w /= w.x + w.y;     // never nothing: a level face was painted black
	float top = step(0.80, abs(nm.y));     // the flat of a ledge is painted from above: seen from the side it smears into stripes
	vec2 ux = mix(vec2(at.z, -at.y * 1.15), at.xz, top); vec2 uz = mix(vec2(at.x, -at.y * 1.15), at.xz, top);     // blocks a little taller than the tile's own
	float quiet = 1.0 - 0.6 * smoothstep(90.0, 400.0, dist); float near = 1.0 - smoothstep(25.0, 110.0, dist);
	// big quiet planes, a few softer strokes inside them, hardly any grain
	vec4 big = texture(rockp_tex, ux * 0.030 + 0.21) * w.x + texture(rockp_tex, uz * 0.030 + 0.21) * w.y;
	vec4 mid = texture(rockp_tex, ux * 0.064 + 0.63, 0.8) * w.x + texture(rockp_tex, uz * 0.064 + 0.63, 0.8) * w.y;
	float val = (big.r - 0.55) * 0.80 * (0.5 + 0.5 * quiet) + (mid.r - 0.55) * 0.34 * quiet;
	// within reach of a climber: chunks a hand or two across, painted over the large planes, never replacing them
	float hand = 1.0 - smoothstep(7.0, 28.0, dist);
	vec4 fine = texture(rockp_tex, ux * 0.21 + 0.4) * w.x + texture(rockp_tex, uz * 0.21 + 0.4) * w.y;
	val = val * (1.0 - 0.25 * hand) + (fine.r - 0.55) * 0.30 * hand;
	// at arm's length: small painted planes and hairline breaks, so that the wall holds with the nose against it
	float touch = 1.0 - smoothstep(3.0, 11.0, dist);
	vec4 small = vec4(0.55, 1.0, 0.5, 0.5);
	if (touch > 0.0) { small = texture(rockp_tex, ux * 0.71 + 0.17) * w.x + texture(rockp_tex, uz * 0.71 + 0.17) * w.y; val += (small.r - 0.55) * 0.34 * touch; }
	// the pale stone of the green lands is a quiet grey, warm only where light and washes make it so
	float chroma = max(base.r, max(base.g, base.b)) - min(base.r, min(base.g, base.b));
	base = mix(base, vec3(dot(base, vec3(0.3, 0.55, 0.15))) * vec3(1.02, 1.0, 0.96), 0.65 * (1.0 - smoothstep(0.14, 0.28, chroma)));
	vec3 s = base * (0.93 + val);
	// broad upright facets, each its own tone, with a shaded cleft down one side of it
	float along = (w.x > w.y ? at.z : at.x) + (texture(noise_tex, vec2((at.x + at.z) * 0.02, at.y * 0.011)).r - 0.5) * 5.0;
	float col_ = along / 3.4; float ch = fract(sin(floor(col_) * 127.1) * 4375.85); float cf = fract(col_);
	s *= 1.0 + (1.0 - top) * ((ch - 0.5) * 0.22 + (cf - 0.5) * 0.10 - smoothstep(0.10, 0.0, cf) * 0.22 * step(0.35, ch) * (1.0 - smoothstep(60.0, 260.0, dist)));
	// the blocks are parted by ledges: a lit lip above, a shadowed underside below, never running straight
	// (bent along the face only: bent by height as well, the line folds over and over into stripes)
	float course = fract((at.y + (texture(noise_tex, vec2((at.x + at.z) * 0.009, 0.61)).r - 0.5) * 16.0) / 5.3);
	float on = smoothstep(0.42, 0.58, texture(noise_tex, vec2(at.x - at.z, at.y * 3.0) * 0.012 + 0.13).r) * quiet * (1.0 - top);
	s *= 1.0 + (smoothstep(0.90, 0.98, course) * 0.09 - smoothstep(0.14, 0.02, course) * 0.18) * on;
	float wash = mix(texture(noise_tex, vec2(at.x + at.z, at.y * 2.0) * 0.0065).r, 0.5, 0.5 * hand);
	s *= mix(vec3(0.97, 0.96, 0.95), vec3(1.07, 1.02, 0.92), smoothstep(0.30, 0.70, wash));
	// near by, the stone breaks into blocks a step wide: each its own tone, a light worn rim above, a joint below
	float blk = (1.0 - smoothstep(11.0, 46.0, dist)) * (1.0 - top);
	if (blk > 0.0) {
		vec2 p = vec2(w.x > w.y ? at.z : at.x, at.y);
		p += (vec2(texture(noise_tex, p * 0.12).r, texture(noise_tex, p * 0.14 + 0.37).r) - 0.5) * vec2(1.1, 0.8) + (vec2(texture(noise_tex, p * 0.027 + 0.7).r) - 0.5) * vec2(0.5, 1.7);
		p.x += sin(p.y * 2.3 + p.x * 0.7) * 0.16; p.y += sin(p.x * 1.9) * 0.07;      // blocks of unlike widths and heights
		float row = floor(p.y / 0.92); p.x += fract(sin(row * 91.7) * 437.5) * 1.5;
		vec2 id = vec2(floor(p.x / 1.45), row); vec2 f = fract(vec2(p.x / 1.45, p.y / 0.92));
		float h = fract(sin(dot(id, vec2(12.9898, 78.233))) * 4375.85); float open = 0.35 + 0.65 * step(0.3, fract(h * 7.31));
		float under = 1.0 - smoothstep(0.015, 0.13, f.y); float rim = smoothstep(0.74, 0.90, f.y) * (1.0 - smoothstep(0.95, 1.0, f.y)); float seam = 1.0 - smoothstep(0.008, 0.05, f.x);
		float near_joint = mix(1.0, 0.45, smoothstep(8.0, 13.0, dist)); open *= near_joint;    // further off the joints would read as scales
		s *= 1.0 + blk * ((h - 0.5) * 0.24 + (f.y - 0.5) * 0.09 + open * (rim * 0.17 - under * 0.30 - seam * 0.20));
	}
	// a thin dark crack now and then
	float where = smoothstep(0.46, 0.62, texture(noise_tex, vec2(at.x - at.z, at.y) * 0.011 + 0.37).r);
	float crack = (1.0 - (texture(rockp_tex, ux * 0.037).g * w.x + texture(rockp_tex, uz * 0.037).g * w.y)) * where * (1.0 - 0.6 * (1.0 - near));
	s = mix(s, s * vec3(0.53, 0.50, 0.48), clamp(crack * 1.1, 0.0, 1.0));
	// the chunks are parted by short dark joints
	float split = smoothstep(0.38, 0.62, texture(noise_tex, vec2(at.x + at.z, at.y) * 0.05 + 0.71).r);
	s = mix(s, s * vec3(0.60, 0.56, 0.52), clamp((1.0 - fine.g) * 1.1, 0.0, 1.0) * hand * split * 0.8 * mix(1.0, 0.45, smoothstep(8.0, 13.0, dist)));
	s *= mix(vec3(1.0), vec3(0.64, 0.60, 0.58), smoothstep(0.75, 0.30, small.g) * touch * 0.75);
	s *= mix(vec3(0.84, 0.83, 0.81), vec3(1.05), smoothstep(0.15, 0.85, lit));      // hollows and feet fall cool
	bump = (big.ba - 0.5) * 1.0 * (0.5 + 0.5 * quiet) + (mid.ba - 0.5) * 0.4 * quiet;
	bump.y += (smoothstep(0.90, 0.98, course) * 0.35 - smoothstep(0.14, 0.02, course) * 0.55) * on;
	bump *= 1.0 - 0.65 * hand;       // close by, the strokes are painted rather than lit, or the sun breaks them into blotches
	bump += (fine.ba - 0.5) * 0.22 * hand + (small.ba - 0.5) * 0.35 * touch;
	return s;
}
// warm where the sun strikes, blue-violet where it does not: multiply the diffuse light of stone with this
vec3 rock_sun_tint(vec3 n, vec3 l, float att) {
	float sun = smoothstep(0.42, 0.66, dot(n, l) * 0.5 + 0.5) * att;
	return mix(vec3(1.04, 1.01, 0.96), vec3(1.04, 1.01, 0.95), sun);
}
