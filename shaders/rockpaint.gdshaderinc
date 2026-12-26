// One stone for the whole island: the cliff pieces (rock.gdshader) and the steep ground between them
// (terrain_body.gdshaderinc) are painted by these, so that no seam shows between the two. Wants rockp_tex and noise_tex.
// FAR leaves out what fades away within 60 m, PALE the black stone of the Cinderlands and the snow of the heights.
// near the lens the small cells would read as scales: there the wall is a few broad flat planes, hard in tone,
// lit along their upper edges, with a long crack now and then, and damp and moss where it meets the ground
vec2 rock_h2(vec2 i) { return hash22(i); }
// the paint seen from two sides, by weight: a side that hardly counts is not looked up at all
vec4 rock_two(vec2 a, vec2 b, vec2 w, float bias) {
	vec4 s = vec4(0.0); if (w.x > 0.0) s += texture(rockp_tex, a, bias) * w.x; if (w.y > 0.0) s += texture(rockp_tex, b, bias) * w.y;
	return s;
}
vec3 rock_planes(vec2 p, vec3 base, out vec2 bump) {
	base *= mix(vec3(1.015, 1.0, 0.955), vec3(0.985, 1.0, 1.02), smoothstep(0.03, 0.08, base.b - base.r));       // the shade stays a warm grey under the blue sky, but for the cold lands
	p += (vec2(texture(noise_tex, p * 0.047).r, texture(noise_tex, p * 0.053 + 0.41).r) - 0.5) * 1.3 + (texture(noise_tex, p * 0.6 + 0.13).r - 0.5) * 0.12;
	vec2 q = p / vec2(2.3, 4.0); q.x += q.y * 0.28 + (texture(noise_tex, p * 0.031 + 0.77).r - 0.5) * 2.2; q.y += (texture(noise_tex, p * 0.037 + 0.31).r - 0.5) * 1.8;       // the planes lean a little, as split stone does
	vec2 i = floor(q); vec2 f = q - i; float d1 = 9.0; float d2 = 9.0; vec2 id = i; vec2 r1 = vec2(0.0); vec2 r2 = vec2(0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		vec2 g = vec2(float(x), float(y)); vec2 r = g + 1.0 * rock_h2(i + g) - f; float dd = dot(r, r);
		if (dd < d1) { d2 = d1; r2 = r1; d1 = dd; r1 = r; id = i + g; } else if (dd < d2) { d2 = dd; r2 = r; }
	}
	float e = dot(0.5 * (r1 + r2), normalize(r2 - r1));       // distance to the edge of this plane
	vec2 h = rock_h2(id + 17.0);
	vec3 s = base * (h.x < 0.28 ? vec3(0.83, 0.82, 0.82) : (h.x < 0.66 ? vec3(0.96, 0.94, 0.90) : vec3(1.11, 1.05, 0.92)));
	s *= 1.0 + clamp(r1.y, -0.6, 0.6) * 0.16 + (texture(rockp_tex, p * 0.09 + 0.3).r - 0.55) * 0.16 + (texture(rockp_tex, p * 0.37).r - 0.55) * 0.17;      // a soft stroke down each, a finer one close by
	float up = smoothstep(-0.1, 0.35, normalize(r2 - r1).y);
	float seen = smoothstep(0.43, 0.57, texture(noise_tex, p * 0.21 + 0.55).r);     // a joint shows along part of its run
	float rim = (1.0 - smoothstep(0.03, 0.14, e)) * seen;
	s *= mix(vec3(1.0), mix(vec3(0.82, 0.80, 0.84), vec3(1.16, 1.12, 1.02), up), rim);
	s *= mix(mix(0.78, 1.0, step(0.4, h.y)), 1.0, max(smoothstep(0.003, 0.016, e), 1.0 - seen));      // some planes meet without a joint
	bump = (h - 0.5) * vec2(0.55, 0.40);
	return s;
}
// a few breaks only: each starts broad at its root (at the foot or under the brow) and thins away to nothing
float rock_cracks(float along, float y) {
	float c = floor(along / 6.5); vec2 h = rock_h2(vec2(c, 3.0));
	float yy = y + h.x * 11.0; float k = floor(yy / 11.0); vec2 h2 = rock_h2(vec2(c, k));
	float len = 3.0 + 4.0 * h2.x; float t = (yy - k * 11.0 - h2.y * (11.0 - len)) / len;
	if (t < 0.0 || t > 1.0 || h2.y > 0.82) return 0.0;
	if (h.y > 0.5) t = 1.0 - t;
	float cx = (c + 0.2 + 0.6 * h2.y) * 6.5 + (t - 0.5) * (h2.x - 0.5) * 2.8 + (texture(noise_tex, vec2(c * 0.31 + k * 0.17, y * 0.14)).r - 0.5) * 1.5;
	float wd = 0.11 * (1.0 - t) * (1.0 - t) + 0.012;
	return (1.0 - smoothstep(wd * 0.5, wd * 1.3, abs(along - cx))) * (1.0 - smoothstep(0.7, 1.0, t));
}
// the band where the wall stands in the ground: dark and damp, mossed along the very bottom in green country
vec3 rock_foot(vec3 s, vec3 at, float above, vec3 green_of_land) {
	float rag = (texture(noise_tex, vec2(at.x + at.z, at.y) * 0.13).r - 0.5) * 1.7 + (texture(noise_tex, vec2(at.x - at.z, at.y) * 0.51).r - 0.5) * 0.7;
	s *= mix(vec3(1.0), vec3(0.64, 0.60, 0.58), 1.0 - smoothstep(1.30, 1.45, above + rag));
	float green = smoothstep(0.0, 0.10, green_of_land.g - max(green_of_land.r, green_of_land.b));
	return mix(s, green_of_land * vec3(0.68, 0.82, 0.58) * (1.0 + rag * 0.5), green * (1.0 - smoothstep(0.55, 0.68, above + rag * 1.2)));
}
// the black stone of the Cinderlands stands in columns: known by its darkness, so its land needs no map of its own
float rock_basalt(vec3 base) { return 1.0 - smoothstep(0.175, 0.235, dot(base, vec3(0.3, 0.55, 0.15))); }
// across one column: where on it (0..1), which one it is, and how near the seam to its neighbour
vec3 basalt_column(float along, float y) {
	float u = (along + sin(y * 0.19 + along * 0.06) * 0.22 + sin(y * 0.071 + along * 0.021 + 1.7) * 0.55) / 1.25; float k = floor(u);
	float a = k + hash12(vec2(k, 5.0)) * 0.5; if (u < a) { k -= 1.0; a = k + hash12(vec2(k, 5.0)) * 0.5; }
	float b = k + 1.0 + hash12(vec2(k + 1.0, 5.0)) * 0.5; float f = (u - a) / (b - a);
	return vec3(f, k, min(f, 1.0 - f) * (b - a) * 1.25);
}
vec3 rock_columns(float along, float y, float dist, out vec2 bump) {
	vec3 c = basalt_column(along, y); float h = hash12(vec2(c.y, 11.0)); float fine = 1.0 - smoothstep(22.0, 75.0, dist); float far_ = 1.0 - smoothstep(120.0, 420.0, dist);
	// three faces of each column to the eye, one turned from the light, one to it
	float l = 0.26 + 0.12 * h; float r = 0.70 + 0.10 * h; float face = mix(mix(0.74, 1.04, smoothstep(l - 0.02, l + 0.02, c.x)), 1.24, smoothstep(r - 0.02, r + 0.02, c.x));
	vec3 s = mix(vec3(0.215, 0.180, 0.215), vec3(0.310, 0.258, 0.280), h) * mix(1.0, face, far_);
	// broken across at its own heights; the piece above sits a little back, so its foot is dark and the rim below is pale
	float len = 1.9 + 2.3 * hash12(vec2(c.y, 23.0)); float yy = y / len + h * 9.0; float row = floor(yy); float t = (yy - row) * len;
	s *= 1.0 + (hash12(vec2(c.y, row)) - 0.5) * 0.34 * far_;
	float rag = texture(noise_tex, vec2(along, y) * 0.37).r - 0.5;
	float rim = smoothstep(len - 0.17 + rag * 0.10, len - 0.11 + rag * 0.10, t); float foot = 1.0 - smoothstep(0.03, 0.16, t);
	float edge = max(1.0 - smoothstep(0.012, 0.034, abs(c.x - l)), 1.0 - smoothstep(0.012, 0.034, abs(c.x - r)) ) * smoothstep(-0.05, 0.03, texture(noise_tex, vec2(along * 0.9, y * 0.16) * 0.37).r - 0.5);
	s = mix(s, vec3(0.52, 0.44, 0.46), max(rim * 0.75, edge * 0.55) * fine); s *= 1.0 - 0.45 * foot * fine;
	s *= 1.0 - 0.72 * (1.0 - smoothstep(0.02, 0.10, c.z)) * mix(0.4, 1.0, fine) * far_;
	s *= 1.0 + (texture(rockp_tex, vec2(along, y * 0.5) * 0.23).r - 0.55) * 0.40;      // the grain runs down
	bump = vec2(mix(mix(-0.42, 0.0, step(l, c.x)), 0.42, step(r, c.x)) * far_, 0.0);
	return s;
}
vec3 rock_paint(vec3 at, vec3 nm, vec3 base, float dist, float lit, out vec2 bump) {
	vec2 w = nm.xz * nm.xz; w = w * w + 1e-4; w /= w.x + w.y;     // never nothing: a level face was painted black
	w = max(w - 0.04, vec2(0.0)); w /= w.x + w.y;
	float top = step(0.80, abs(nm.y));     // the flat of a ledge is painted from above: seen from the side it smears into stripes
	vec2 ux = mix(vec2(at.z, -at.y * 1.15), at.xz, top); vec2 uz = mix(vec2(at.x, -at.y * 1.15), at.xz, top);     // blocks a little taller than the tile's own
	// the pale stone of the green lands is a quiet grey, warm only where light and washes make it so
	float chroma = max(base.r, max(base.g, base.b)) - min(base.r, min(base.g, base.b));
	float cold = smoothstep(0.03, 0.12, base.b - base.r); float snowy = cold * smoothstep(0.58, 0.68, dot(base, vec3(0.3, 0.55, 0.15)));     // the blue stone of the heights stays cool; the palest of it is Frostveil's
	base = mix(base, vec3(dot(base, vec3(0.3, 0.55, 0.15))) * mix(vec3(1.02, 1.0, 0.96), vec3(0.96, 1.0, 1.05), cold), 0.65 * (1.0 - smoothstep(0.14, 0.28, chroma)));

#ifdef FAR
	const float close_ = 0.0;
#else
	float close_ = (1.0 - smoothstep(15.0, 34.0, dist)) * (1.0 - top);
#endif
	// near the lens the far painting would be fetched only to be painted over, so each is done where it shows
	vec3 s = base; bump = vec2(0.0); 
#ifdef PALE
	const float ba = 0.0; const float other = 1.0;
#else
	float ba = rock_basalt(base) * (1.0 - top); float other = step(ba, 0.999);
#endif
	if (close_ < 1.0 && other > 0.5) {
		float quiet = 1.0 - 0.6 * smoothstep(90.0, 400.0, dist); float near = 1.0 - smoothstep(25.0, 110.0, dist);
		// big quiet planes, a few softer strokes inside them, hardly any grain
		vec4 big = rock_two(ux * 0.030 + 0.21, uz * 0.030 + 0.21, w, 0.0);
		vec4 mid = rock_two(ux * 0.064 + 0.63, uz * 0.064 + 0.63, w, 0.8);
		float val = (big.r - 0.55) * 0.80 * (0.5 + 0.5 * quiet) + (mid.r - 0.55) * 0.34 * quiet;
		// within reach of a climber: chunks a hand or two across, painted over the large planes, never replacing them

#ifdef FAR
		const float hand = 0.0;
#else
		float hand = 1.0 - smoothstep(7.0, 28.0, dist);
#endif
		vec4 fine = hand > 0.0 ? rock_two(ux * 0.21 + 0.4, uz * 0.21 + 0.4, w, 0.0) : vec4(0.0);
		val = val * (1.0 - 0.25 * hand) + (fine.r - 0.55) * 0.30 * hand;
		s = base * (0.93 + val);
		// broad upright facets, each its own tone, with a shaded cleft down one side of it
		float along = (w.x > w.y ? at.z : at.x) + (texture(noise_tex, vec2((at.x + at.z) * 0.02, at.y * 0.011)).r - 0.5) * 5.0;
		float col_ = along / 3.4; float ch = hash12(vec2(floor(col_), 7.0)); float cf = fract(col_);
		s *= 1.0 + (1.0 - top) * ((ch - 0.5) * 0.22 + (cf - 0.5) * 0.10 - smoothstep(0.10, 0.0, cf) * 0.22 * step(0.35, ch) * (1.0 - smoothstep(60.0, 260.0, dist)));
		// the blocks are parted by ledges: a lit lip above, a shadowed underside below, never running straight
		// (bent along the face only: bent by height as well, the line folds over and over into stripes)
		float course = fract((at.y + (texture(noise_tex, vec2((at.x + at.z) * 0.009, 0.61)).r - 0.5) * 16.0) / 5.3);
		float on = smoothstep(0.42, 0.58, texture(noise_tex, vec2(at.x - at.z, at.y * 3.0) * 0.012 + 0.13).r) * quiet * (1.0 - top);
		s *= 1.0 + (smoothstep(0.90, 0.98, course) * 0.09 - smoothstep(0.14, 0.02, course) * 0.18) * on;
		float wash = mix(texture(noise_tex, vec2(at.x + at.z, at.y * 2.0) * 0.0065).r, 0.5, 0.5 * hand);
		s *= mix(vec3(0.97, 0.96, 0.95), vec3(1.07, 1.02, 0.92), smoothstep(0.30, 0.70, wash));
		// near by, the stone breaks into blocks a step wide: each its own tone, a light worn rim above, a joint below
#ifndef FAR
		float blk = (1.0 - smoothstep(11.0, 46.0, dist)) * (1.0 - top);
		if (blk > 0.0) {
			vec2 p = vec2(w.x > w.y ? at.z : at.x, at.y);
			p += (vec2(texture(noise_tex, p * 0.12).r, texture(noise_tex, p * 0.14 + 0.37).r) - 0.5) * vec2(1.1, 0.8) + (vec2(texture(noise_tex, p * 0.027 + 0.7).r) - 0.5) * vec2(0.5, 1.7);
			p.x += sin(p.y * 2.3 + p.x * 0.7) * 0.16; p.y += sin(p.x * 1.9) * 0.07;      // blocks of unlike widths and heights
			float row = floor(p.y / 0.92); p.x += hash12(vec2(row, 3.0)) * 1.5;
			vec2 id = vec2(floor(p.x / 1.45), row); vec2 f = fract(vec2(p.x / 1.45, p.y / 0.92));
			float h = hash12(id); float open = 0.35 + 0.65 * step(0.3, fract(h * 7.31));
			float under = 1.0 - smoothstep(0.015, 0.13, f.y); float rim = smoothstep(0.74, 0.90, f.y) * (1.0 - smoothstep(0.95, 1.0, f.y)); float seam = 1.0 - smoothstep(0.008, 0.05, f.x);
			float near_joint = mix(1.0, 0.45, smoothstep(8.0, 13.0, dist)); open *= near_joint;    // further off the joints would read as scales
			s *= 1.0 + blk * ((h - 0.5) * 0.24 + (f.y - 0.5) * 0.09 + open * (rim * 0.17 - under * 0.30 - seam * 0.20));
		}
#endif
		// a thin dark crack now and then
		float where = smoothstep(0.46, 0.62, texture(noise_tex, vec2(at.x - at.z, at.y) * 0.011 + 0.37).r);
		float crack = (1.0 - rock_two(ux * 0.037, uz * 0.037, w, 0.0).g) * where * (1.0 - 0.6 * (1.0 - near));
		s = mix(s, s * vec3(0.53, 0.50, 0.48), clamp(crack * 1.1, 0.0, 1.0));
		// the chunks are parted by short dark joints
#ifndef FAR
		if (hand > 0.0) { float split = smoothstep(0.38, 0.62, texture(noise_tex, vec2(at.x + at.z, at.y) * 0.05 + 0.71).r);
		s = mix(s, s * vec3(0.60, 0.56, 0.52), clamp((1.0 - fine.g) * 1.1, 0.0, 1.0) * hand * split * 0.8 * mix(1.0, 0.45, smoothstep(8.0, 13.0, dist))); }
#endif
		bump = (big.ba - 0.5) * 1.0 * (0.5 + 0.5 * quiet) + (mid.ba - 0.5) * 0.4 * quiet;
		bump.y += (smoothstep(0.90, 0.98, course) * 0.35 - smoothstep(0.14, 0.02, course) * 0.55) * on;
		bump *= 1.0 - 0.65 * hand;       // close by, the strokes are painted rather than lit, or the sun breaks them into blotches
		bump += (fine.ba - 0.5) * 0.22 * hand;
	}
#ifndef FAR
	if (close_ > 0.0 && other > 0.5) {
		vec2 pb; float al = w.x > w.y ? at.z : at.x;
		vec3 ps = rock_planes(vec2(al, at.y), base, pb);
		ps = mix(ps, ps * mix(vec3(0.66, 0.51, 0.38), vec3(0.50, 0.53, 0.62), cold), rock_cracks(al, at.y));
		s = mix(s, ps, close_); bump = mix(bump, pb, close_);
	}
#endif
#ifndef PALE
	if (snowy > 0.01) {     // snow lies on whatever leans back, and in a broken line along the ledges
		float drift = texture(noise_tex, vec2(at.x + at.z, at.y * 1.6) * 0.055 + 0.17).r + (texture(rockp_tex, ux * 0.16).r - 0.55) * 0.35;
		float lip = fract((at.y + (texture(noise_tex, vec2((at.x + at.z) * 0.009, 0.61)).r - 0.5) * 16.0) / 5.3); lip = smoothstep(0.74, 0.86, lip) * smoothstep(1.0, 0.965, lip);
		float lies = smoothstep(0.60, 0.66, max(nm.y * 1.25, lip * 0.62) + (drift - 0.5) * 0.9) * (1.0 - smoothstep(-0.05, -0.25, nm.y));
		s = mix(s, vec3(0.90, 0.94, 1.00) * (0.96 + (drift - 0.5) * 0.2), lies * snowy); bump *= 1.0 - lies * snowy;
	}
#endif
#ifndef PALE
	if (ba > 0.0) { vec2 cb; vec3 cs = rock_columns(w.x > w.y ? at.z : at.x, at.y, dist, cb); s = mix(s, cs, ba); bump = mix(bump, cb, ba); }
#endif
	s *= mix(vec3(0.84, 0.83, 0.81), vec3(1.05), smoothstep(0.15, 0.85, lit));      // hollows and feet fall cool
	return s;
}
// warm where the sun strikes, blue-violet where it does not: multiply the diffuse light of stone with this
vec3 rock_sun_tint(vec3 n, vec3 l, float att) {
	float sun = smoothstep(0.42, 0.66, dot(n, l) * 0.5 + 0.5) * att;
	return mix(vec3(0.91, 0.96, 1.07), vec3(1.07, 1.02, 0.93), sun);
}
