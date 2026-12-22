// The meadow comes down to the water: how much of a lake's or river mouth's bank is turf, from the land's own colour
// there, its height above the water and the baked distance to it (shore_tex, metres * 16).
float shore_dist(sampler2D tex, vec2 uv) { return textureLod(tex, uv, 0.0).r * 15.94; }
float bank_at(vec3 g, float h, float dist, float rag) {
	float land = smoothstep(-0.025, 0.006, g.g - g.r) * smoothstep(0.0, 0.05, g.g - g.b) * (1.0 - smoothstep(0.55, 0.70, min(g.r, g.b)));   // turf lands only: not the coast's sand nor snow
	return land * smoothstep(0.55, 0.80, h + rag * 0.55) * smoothstep(14.0, 9.0, dist + rag * 3.0);
}
vec3 bank_green(vec3 g) { return vec3(0.40, 0.58, 0.27) * clamp(dot(g, vec3(0.3, 0.55, 0.15)) * 1.45, 0.45, 1.08); }
