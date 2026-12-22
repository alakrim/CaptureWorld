// pale ground (snow, sand) would clip under full sun: roll its highlights off
vec3 soft_bright(vec3 c) { float m = max(c.r, max(c.g, c.b)); return c * mix(1.0, 0.80, smoothstep(0.50, 0.88, m)); }
// shared painterly lighting: soft bands, warm light, readable shade
void toon_light(vec3 n, vec3 l, vec3 v, float att, vec3 lc, vec3 alb, bool dir, float gloss, inout vec3 diff, inout vec3 spec) {
	lc *= 0.31831; // engine hands us colour * PI
	float d = dot(n, l) * 0.5 + 0.5;
	float lit = smoothstep(0.42, 0.60, d);
	if (dir) {
		float band = lit * mix(0.12, 1.0, att);
		diff += lc * (0.20 * d + band * 0.62 + smoothstep(0.80, 0.95, d) * att * 0.16);
	} else { diff += lc * lit * att; }
	float rim = pow(1.0 - max(dot(n, v), 0.0), 3.5) * smoothstep(0.35, 0.7, d) * (dir ? mix(0.3, 1.0, att) : att * 0.5);
	spec += lc * rim * 0.16 * gloss;
}
