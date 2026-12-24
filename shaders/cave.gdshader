shader_type spatial;
render_mode cull_back, ambient_light_disabled, specular_disabled;
// Stone under the ground and what stands in it. Its light was worked out when the cave was baked (tools/art/bake_caves.py):
// here it is only laid over the paint, darker where somebody's shadow falls. Lanterns are added as they pass.
#include "res://shaders/toon.gdshaderinc"
#include "res://shaders/hash.gdshaderinc"
uniform sampler2D rockp_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 day_col = vec3(0.86, 0.94, 1.0);      // what comes in from outside: bright by day, blue and low by night
varying vec3 at; varying vec3 nm; varying vec4 own; varying vec3 lit;
vec3 three(float f) { float r = floor(f / 65536.0); f -= r * 65536.0; float g = floor(f / 256.0); return vec3(r, g, f - g * 256.0) / 255.0; }
void vertex() {
	own = vec4(three(CUSTOM0.x), floor(CUSTOM0.z / 256.0) / 255.0); vec4 q = vec4(three(CUSTOM0.y), mod(CUSTOM0.z, 256.0) / 255.0); q *= q * 2.0; lit = q.rgb + day_col * q.a; nm = NORMAL; at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (own.a > 0.98) VERTEX.y += (sin(TIME * 1.1 + at.x * 1.3) + sin(TIME * 0.8 + at.z * 1.7)) * 0.012;
}
void fragment() {
	vec3 c = own.rgb; float k = own.a; float glow = 0.0; float dist = length(VERTEX);
	if (k < 0.45) {
		vec3 w = nm * nm; w = w * w + 0.0004; w /= w.x + w.y + w.z; vec2 px = at.zy; vec2 py = at.xz; vec2 pz = at.xy;
		vec4 big = texture(rockp_tex, px * 0.085 + 0.2) * w.x + texture(rockp_tex, py * 0.085 + 0.45) * w.y + texture(rockp_tex, pz * 0.085 + 0.7) * w.z;
		vec2 u = w.x > w.z ? px : pz; vec4 fine = texture(rockp_tex, px * 0.31 + 0.1) * w.x + texture(rockp_tex, py * 0.31 + 0.1) * w.y + texture(rockp_tex, pz * 0.31 + 0.1) * w.z;
		float near = 1.0 - smoothstep(9.0, 26.0, dist); float wall = 1.0 - smoothstep(0.35, 0.75, w.y); float ground = smoothstep(0.55, 0.9, w.y) * step(0.0, nm.y);
		float salt = step(0.3, k); float built = smoothstep(0.03, 0.2, k) * wall * (1.0 - salt); float cloud = texture(noise_tex, px * 0.045).r * w.x + texture(noise_tex, py * 0.045).r * w.y + texture(noise_tex, pz * 0.045).r * w.z;
		vec3 s = c * (0.95 + (big.r - 0.55) * 1.0 + (fine.r - 0.55) * 0.45 * near);
		// broken courses: a worn bright lip, a dark joint under it
		float y = at.y / 1.55 + (cloud - 0.5) * 1.4; float f = fract(y); s *= 1.0 + wall * (1.0 - salt) * (1.0 - built) * (smoothstep(0.72, 0.88, f) * smoothstep(0.98, 0.90, f) * 0.20 - smoothstep(0.80, 1.0, abs(f - 0.5) * 2.0) * 0.26) * smoothstep(0.38, 0.6, cloud + 0.08);
		s = mix(s * vec3(0.60, 0.57, 0.62), s, clamp(big.g * 1.05 + 0.02, 0.0, 1.0));
		if (ground > 0.01) {      // trodden earth: soft patches, and pebbles where nobody walks
			float a = texture(noise_tex, py * 0.11).r; float b = texture(noise_tex, py * 0.37 + 0.4).r; vec3 e = c * (0.86 + a * 0.26 + (fine.r - 0.55) * 0.22 * near);
			vec2 g = py * 1.9; vec2 id = floor(g); float h = hash12(id); vec2 o = fract(g) - 0.5 - (vec2(hash12(id + 7.0), hash12(id + 13.0)) - 0.5) * 0.5; float r = length(o * vec2(1.0, 1.0 + h * 0.6)); float rr = 0.09 + h * 0.13;
			float peb = step(0.80, h * 0.42 + smoothstep(0.42, 0.72, a) * 0.62) * near; e = mix(e, c * 0.74, peb * smoothstep(rr + 0.06, rr, length(o + vec2(0.02, -0.04)))); e = mix(e, c * mix(vec3(0.98, 0.97, 1.0), vec3(1.26, 1.24, 1.22), smoothstep(0.08, -0.10, o.y)), peb * smoothstep(rr, rr - 0.03, r));
			s = mix(s, e, ground * 0.85);
		}
		if (salt > 0.5) {      // beds of salt in the rock, dipping and folded: white, rose and grey, with a glint here and there
			float b = at.y * 0.85 + (big.g - 0.5) * 1.6 + (cloud - 0.5) * 2.2 + sin(at.x * 0.13 + at.z * 0.09) * 1.4; b += sin(b * 2.3) * 0.28; float h = hash12(vec2(floor(b), 3.0)); float e = fract(b);
			vec3 bed = h < 0.45 ? vec3(1.07, 1.05, 1.02) : (h < 0.65 ? vec3(1.04, 0.90, 0.87) : (h < 0.82 ? vec3(0.83, 0.83, 0.88) : vec3(0.95, 0.91, 0.85)));
			float thin = smoothstep(0.10, 0.0, abs(e - 0.55)) * step(0.5, hash12(vec2(floor(b), 9.0)));
			s = mix(s, s * bed * (1.0 - 0.13 * smoothstep(0.82, 1.0, e) + 0.09 * smoothstep(0.16, 0.0, e) - 0.10 * thin), wall);
			s += vec3(step(0.84, fine.r) * near * 0.14 * wall);
		}
		if (built > 0.01) {      // laid stone in rows of unlike length
			vec2 b = vec2(u.x / 1.25, at.y / 0.62); float row = floor(b.y); b.x += hash12(vec2(row, 4.0)) * 3.0 + (cloud - 0.5) * 0.3; vec2 id = vec2(floor(b.x), row); vec2 g = fract(b); float h = hash12(id);
			float e = min(min(g.x, 1.0 - g.x) * 1.25, min(g.y, 1.0 - g.y) * 0.62); vec3 t = c * mix(vec3(0.82, 0.80, 0.80), vec3(1.16, 1.10, 1.0), h) * (0.95 + (fine.r - 0.55) * 0.6);
			t *= 1.0 + smoothstep(0.70, 0.88, g.y) * 0.16 - smoothstep(0.30, 0.06, g.y) * 0.14; t *= mix(0.42, 1.0, smoothstep(0.012, 0.055, e)); s = mix(s, t, built);
		}
		c = s;
	} else if (k > 0.75 && k < 0.98) {      // a flowing liquid: slow skins of crust on it, the hot seams showing between
		float heat = clamp((k - 0.753) / 0.19, 0.0, 1.0); vec2 p = at.xz;
		float a = texture(noise_tex, p * 0.11 + vec2(TIME * 0.006, TIME * 0.021)).r; float b = texture(noise_tex, p * 0.23 - vec2(TIME * 0.004, -TIME * 0.033)).r;
		float seam = smoothstep(0.16, 0.0, abs(a - b)); float crust = smoothstep(0.52, 0.68, a * 0.55 + b * 0.45);
		c *= mix(0.72 + 0.56 * b, 1.0, seam) * (1.0 - crust * 0.62);
		c = mix(c, c * vec3(1.25, 1.55, 1.5) + vec3(0.10, 0.06, 0.0), seam * heat);
		c += vec3(0.16, 0.18, 0.22) * smoothstep(0.03, 0.0, abs(a - b - 0.08)) * (1.0 - heat);      // tar: a dull sheen
		glow = heat * (1.0 - crust * 0.7);
	} else if (k > 0.98) {      // still water: dark, with the lamps lying on it in slow rings
		vec2 p = at.xz; float a = texture(noise_tex, p * 0.09 + vec2(TIME * 0.012, TIME * 0.007)).r; float b = texture(noise_tex, p * 0.16 - vec2(TIME * 0.010, -TIME * 0.013)).r;
		float r = smoothstep(0.035, 0.0, abs(a - b)); float edge = 1.0 - abs(dot(normalize(VIEW), NORMAL)); c = c * (0.75 + a * 0.4) + vec3(0.50, 0.62, 0.66) * (r * 0.13 + edge * edge * edge * 0.5);
	} else glow = clamp((k - 0.502) / 0.235, 0.0, 1.0);
	if (!OUTPUT_IS_SRGB) c = pow(c, vec3(2.2));
	ALBEDO = c * (1.0 - (k > 0.75 && k < 0.955 ? 0.7 * glow : 0.0)); ROUGHNESS = 1.0; EMISSION = c * glow * 0.85;
}
void light() {
	if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += lit * mix(0.50, 1.0, ATTENUATION);
	else DIFFUSE_LIGHT += LIGHT_COLOR * 0.31831 * ATTENUATION * (0.35 + 0.65 * smoothstep(0.35, 0.75, dot(NORMAL, LIGHT) * 0.5 + 0.5));
}
