// One stone for the whole island: the cliff pieces (rock.gdshader) and the steep ground between them
// (terrain.gdshader) are painted by these, so that no seam shows between the two. Wants rockp_tex and noise_tex.
vec3 rock_paint(vec3 at, vec3 nm, vec3 base, float dist, float lit, out vec2 bump) {
	vec2 w = nm.xz * nm.xz; w = w * w; w /= w.x + w.y + 1e-5;
	vec2 ux = vec2(at.z, -at.y * 1.15); vec2 uz = vec2(at.x, -at.y * 1.15);     // blocks a little taller than the tile's own
	float quiet = 1.0 - 0.6 * smoothstep(90.0, 400.0, dist); float near = 1.0 - smoothstep(25.0, 110.0, dist);
	// big quiet planes, a few softer strokes inside them, hardly any grain
	vec4 big = texture(rockp_tex, ux * 0.030 + 0.21) * w.x + texture(rockp_tex, uz * 0.030 + 0.21) * w.y;
	vec4 mid = texture(rockp_tex, ux * 0.064 + 0.63, 0.8) * w.x + texture(rockp_tex, uz * 0.064 + 0.63, 0.8) * w.y;
	float val = (big.r - 0.55) * 0.80 * (0.5 + 0.5 * quiet) + (mid.r - 0.55) * 0.34 * quiet;
	// the pale stone of the green lands is a quiet grey, warm only where light and washes make it so
	float chroma = max(base.r, max(base.g, base.b)) - min(base.r, min(base.g, base.b));
	base = mix(base, vec3(dot(base, vec3(0.3, 0.55, 0.15))) * vec3(0.97, 1.0, 1.02), 0.65 * (1.0 - smoothstep(0.14, 0.28, chroma)));
	vec3 s = base * (0.93 + val);
	// the blocks are parted by ledges: a lit lip above, a shadowed underside below, never running straight
	float course = fract((at.y + (texture(noise_tex, vec2(at.x + at.z, at.y) * 0.009 + 0.61).r - 0.5) * 16.0) / 5.3);
	float on = smoothstep(0.42, 0.58, texture(noise_tex, vec2(at.x - at.z, at.y * 3.0) * 0.012 + 0.13).r) * quiet;
	s *= 1.0 + (smoothstep(0.90, 0.98, course) * 0.16 - smoothstep(0.14, 0.02, course) * 0.30) * on;
	float wash = texture(noise_tex, vec2(at.x + at.z, at.y * 2.0) * 0.0065).r;
	s *= mix(vec3(0.92, 0.95, 1.02), vec3(1.07, 1.02, 0.93), smoothstep(0.30, 0.70, wash));
	// a thin dark crack now and then
	float where = smoothstep(0.46, 0.62, texture(noise_tex, vec2(at.x - at.z, at.y) * 0.011 + 0.37).r);
	float crack = (1.0 - (texture(rockp_tex, ux * 0.037).g * w.x + texture(rockp_tex, uz * 0.037).g * w.y)) * where * (1.0 - 0.6 * (1.0 - near));
	s = mix(s, s * vec3(0.50, 0.50, 0.55), clamp(crack * 1.1, 0.0, 1.0));
	s *= mix(vec3(0.72, 0.74, 0.82), vec3(1.04), smoothstep(0.15, 0.85, lit));      // hollows and feet fall cool
	bump = (big.ba - 0.5) * 1.0 * (0.5 + 0.5 * quiet) + (mid.ba - 0.5) * 0.4 * quiet;
	bump.y += (smoothstep(0.90, 0.98, course) * 0.35 - smoothstep(0.14, 0.02, course) * 0.55) * on;
	return s;
}
// warm where the sun strikes, blue-violet where it does not: multiply the diffuse light of stone with this
vec3 rock_sun_tint(vec3 n, vec3 l, float att) {
	float sun = smoothstep(0.42, 0.66, dot(n, l) * 0.5 + 0.5) * att;
	return mix(vec3(0.91, 0.94, 1.07), vec3(1.08, 1.01, 0.92), sun);
}
