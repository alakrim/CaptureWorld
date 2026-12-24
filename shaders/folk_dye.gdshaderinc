// people are dyed as they are drawn: every vertex names up to three dyes (UV2.x) and says how much it takes of each
uniform vec3 dye[16];
varying vec3 dyed;
vec3 dye_of(vec4 k, vec2 how) {
	int s = int(how.x + 0.5); vec3 c = (dye[s & 15] * k.r + dye[(s >> 4) & 15] * k.g + dye[(s >> 8) & 15] * k.b) * 2.0;
	float m = max(c.r, max(c.g, c.b)) + 1e-5; vec3 deep = pow(c / m, vec3(1.45)) * m * vec3(0.70, 0.60, 0.74);      // in the shade a colour grows richer, not grey
	c = mix(c, deep, clamp(how.y, 0.0, 1.0)); c += (1.0 - min(c, 1.0)) * clamp(-how.y * 2.86, 0.0, 1.0) * vec3(0.13, 0.11, 0.04);
	return clamp(c, 0.0, 1.0);
}
