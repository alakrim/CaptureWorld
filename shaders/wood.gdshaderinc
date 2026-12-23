// Whisperwood's floor: the sun breaks through the crowns in pools, and the green is three greens. The ground
// (terrain.gdshader) and the blades on it (grass.gdshader) must read them the same way.
uniform sampler2D wood_tex : filter_linear, repeat_disable, hint_default_black;   // how much the wood rules here
vec3 wood_floor(vec3 g, vec2 p, sampler2D nz, float k, float t) {
	float a = textureLod(nz, p * 0.029 + 0.7, 0.0).r + (textureLod(nz, p * 0.11 + 0.2, 0.0).r - 0.5) * 0.35;
	vec3 c = mix(g, g * vec3(0.72, 0.98, 1.20), smoothstep(0.535, 0.56, a));
	c = mix(c, c * vec3(1.12, 1.04, 0.78), smoothstep(0.465, 0.44, a));
	float n = textureLod(nz, p * 0.047 + vec2(sin(t * 0.13), cos(t * 0.11)) * 0.004, 0.0).r + (textureLod(nz, p * 0.19 + 0.5, 0.0).r - 0.5) * 0.42;   // the pools shift as the boughs sway
	c *= mix(vec3(0.85, 0.89, 0.95), vec3(1.32, 1.30, 1.04), smoothstep(0.535, 0.565, n));
	return mix(g, c, k);
}
