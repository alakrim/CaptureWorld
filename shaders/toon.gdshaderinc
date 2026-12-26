// Shared painterly light. Shade is never flat: cool sky light comes from above, warm bounce from the ground.
#ifndef NIGHT_FADE
#define NIGHT_FADE 0.55
#endif
global uniform vec3 sky_fill;
global uniform vec3 ground_fill;
global uniform float moonlit;   // by night colours fade towards silver blue, lamps bring them back
// pale ground (snow, sand) would clip under full sun: roll its highlights off
vec3 soft_bright(vec3 c) { float m = max(c.r, max(c.g, c.b)); return c * mix(1.0, 0.80, smoothstep(0.50, 0.88, m)); }
// the greens of the land rest: closer to dry olive than to lime, so that beasts and people carry the strongest colours
vec3 calm(vec3 c) { float k = smoothstep(0.0, 0.10, c.g - max(c.r, c.b)); return mix(c, mix(vec3(dot(c, vec3(0.30, 0.55, 0.15))), c, 0.88) * vec3(1.05, 1.0, 1.08), k); }
vec3 sky_light(float up) { return mix(ground_fill, sky_fill, up * 0.5 + 0.5); }
void toon_lit(vec3 n, vec3 l, vec3 v, float att, vec3 lc, vec3 alb, bool dir, float gloss, float up, inout vec3 diff, inout vec3 spec) {
	lc *= 0.31831; // engine hands us colour * PI
	float d = dot(n, l) * 0.5 + 0.5;
	float lit = smoothstep(0.44, 0.62, d);
	if (dir) {
		float sun = lit * att;
		diff += sky_light(up) * mix(mix(0.74, 0.90, moonlit), 1.0, att) + lc * (0.10 * d * mix(0.5, 1.0, att) + sun * 0.72 + smoothstep(0.78, 0.96, d) * att * 0.18);
		diff += lc * vec3(0.30, 0.08, -0.04) * smoothstep(0.40, 0.50, d) * smoothstep(0.66, 0.54, d) * att * 0.55 * (1.0 - moonlit); // a warm seam where light turns to shade
		vec3 silver = dot(alb, vec3(0.30, 0.55, 0.15)) * vec3(0.72, 1.0, 1.42); diff *= mix(vec3(1.0), silver / max(alb, vec3(0.03)), moonlit * NIGHT_FADE);
	} else { diff += lc * lit * att; }
	if (gloss <= 0.0) return;      // ground and grass have no edge of light
	float nv = dot(n, v); float rim = pow(1.0 - max(nv, 0.0), 3.5) * smoothstep(-0.40, -0.05, nv) * smoothstep(0.35, 0.7, d)      // what faces away from the lens is no edge
		 * (dir ? mix(0.25, 1.0, att) : att * 0.5);
	spec += lc * rim * 0.20 * gloss;
}
#define toon_light(n, l, v, att, lc, alb, dir, gloss, diff, spec) toon_lit(n, l, v, att, lc, alb, dir, gloss, (INV_VIEW_MATRIX * vec4(n, 0.0)).y, diff, spec)
