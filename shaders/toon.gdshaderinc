// shared painterly lighting: two soft bands, warm light, cool shade
void toon_light(vec3 n, vec3 l, vec3 v, float att, vec3 lc, vec3 alb, bool dir, float gloss, inout vec3 diff, inout vec3 spec) {
	float d = dot(n, l) * 0.5 + 0.5;
	float band = smoothstep(0.44, 0.56, d * mix(0.35, 1.0, att)) * 0.78 + smoothstep(0.80, 0.90, d * att) * 0.22;
	if (dir) { diff += lc * band * 0.95; }
	else { diff += lc * band * att; }
	float rim = pow(1.0 - max(dot(n, v), 0.0), 3.5) * smoothstep(0.35, 0.7, d) * (dir ? att : att * 0.5);
	spec += lc * rim * 0.16 * gloss;
}
