// One stone for the whole island: the cliff pieces (rock.gdshader) and the steep ground between them
// (terrain.gdshader) are painted by these, so that no seam shows between the two. Wants rockp_tex and noise_tex.
// near the lens the small cells would read as scales: there the wall is a few broad flat planes, hard in tone,
// lit along their upper edges, with a long crack now and then, and damp and moss where it meets the ground
vec2 rock_h2(vec2 i) { return hash22(i); }
vec3 rock_planes(vec2 p, vec3 base, out vec2 bump) {
	base *= vec3(1.015, 1.0, 0.955);       // the shade stays a warm grey under the blue sky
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
vec3 rock_paint(vec3 at, vec3 nm, vec3 base, float dist, float lit, out vec2 bump) {
	vec2 w = nm.xz * nm.xz; w = w * w + 1e-4; w /= w.x + w.y;     // never nothing: a level face was painted black
	float top = step(0.80, abs(nm.y));     // the flat of a ledge is painted from above: seen from the side it smears into stripes
	vec2 ux = mix(vec2(at.z, -at.y * 1.15), at.xz, top); vec2 uz = mix(vec2(at.x, -at.y * 1.15), at.xz, top);     // blocks a little taller than the tile's own
	// the pale stone of the green lands is a quiet grey, warm only where light and washes make it so
	float chroma = max(base.r, max(base.g, base.b)) - min(base.r, min(base.g, base.b));
	base = mix(base, vec3(dot(base, vec3(0.3, 0.55, 0.15))) * vec3(1.02, 1.0, 0.96), 0.65 * (1.0 - smoothstep(0.14, 0.28, chroma)));
	float close_ = (1.0 - smoothstep(15.0, 34.0, dist)) * (1.0 - top);
	// near the lens the far painting would be fetched only to be painted over, so each is done where it shows
	vec3 s = base; bump = vec2(0.0);
	if (close_ < 1.0) {
		float quiet = 1.0 - 0.6 * smoothstep(90.0, 400.0, dist); float near = 1.0 - smoothstep(25.0, 110.0, dist);
		// big quiet planes, a few softer strokes inside them, hardly any grain
		vec4 big = texture(rockp_tex, ux * 0.030 + 0.21) * w.x + texture(rockp_tex, uz * 0.030 + 0.21) * w.y;
		vec4 mid = texture(rockp_tex, ux * 0.064 + 0.63, 0.8) * w.x + texture(rockp_tex, uz * 0.064 + 0.63, 0.8) * w.y;
		float val = (big.r - 0.55) * 0.80 * (0.5 + 0.5 * quiet) + (mid.r - 0.55) * 0.34 * quiet;
		// within reach of a climber: chunks a hand or two across, painted over the large planes, never replacing them
		float hand = 1.0 - smoothstep(7.0, 28.0, dist);
		vec4 fine = texture(rockp_tex, ux * 0.21 + 0.4) * w.x + texture(rockp_tex, uz * 0.21 + 0.4) * w.y;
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
		// a thin dark crack now and then
		float where = smoothstep(0.46, 0.62, texture(noise_tex, vec2(at.x - at.z, at.y) * 0.011 + 0.37).r);
		float crack = (1.0 - (texture(rockp_tex, ux * 0.037).g * w.x + texture(rockp_tex, uz * 0.037).g * w.y)) * where * (1.0 - 0.6 * (1.0 - near));
		s = mix(s, s * vec3(0.53, 0.50, 0.48), clamp(crack * 1.1, 0.0, 1.0));
		// the chunks are parted by short dark joints
		float split = smoothstep(0.38, 0.62, texture(noise_tex, vec2(at.x + at.z, at.y) * 0.05 + 0.71).r);
		s = mix(s, s * vec3(0.60, 0.56, 0.52), clamp((1.0 - fine.g) * 1.1, 0.0, 1.0) * hand * split * 0.8 * mix(1.0, 0.45, smoothstep(8.0, 13.0, dist)));
		bump = (big.ba - 0.5) * 1.0 * (0.5 + 0.5 * quiet) + (mid.ba - 0.5) * 0.4 * quiet;
		bump.y += (smoothstep(0.90, 0.98, course) * 0.35 - smoothstep(0.14, 0.02, course) * 0.55) * on;
		bump *= 1.0 - 0.65 * hand;       // close by, the strokes are painted rather than lit, or the sun breaks them into blotches
		bump += (fine.ba - 0.5) * 0.22 * hand;
	}
	if (close_ > 0.0) {
		vec2 pb; float al = w.x > w.y ? at.z : at.x;
		vec3 ps = rock_planes(vec2(al, at.y), base, pb);
		ps = mix(ps, ps * vec3(0.66, 0.51, 0.38), rock_cracks(al, at.y));
		s = mix(s, ps, close_); bump = mix(bump, pb, close_);
	}
	s *= mix(vec3(0.84, 0.83, 0.81), vec3(1.05), smoothstep(0.15, 0.85, lit));      // hollows and feet fall cool
	return s;
}
// warm where the sun strikes, blue-violet where it does not: multiply the diffuse light of stone with this
vec3 rock_sun_tint(vec3 n, vec3 l, float att) {
	float sun = smoothstep(0.42, 0.66, dot(n, l) * 0.5 + 0.5) * att;
	return mix(vec3(0.91, 0.96, 1.07), vec3(1.07, 1.02, 0.93), sun);
}
