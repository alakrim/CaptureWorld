shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Painted falling water: ragged ribbons with foam streaks (UV.y = metres run, COLOR = speed, seed, thin), the
// frozen version of them, and the patch of foam at the foot (pool).
#include "res://shaders/toon.gdshaderinc"
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float frozen = 0.0;
uniform float pool = 0.0;
void fragment() {
	vec3 c; float glow = 0.12;
	if (pool > 0.5) {   // foam lying on the water (UV = angle, radius): solid where the water lands, breaking up outwards
		float r = UV.y;
		float n = texture(noise_tex, vec2(UV.x * 4.0, r * 0.9 - TIME * 0.20)).r;
		float n2 = texture(noise_tex, vec2(UV.x * 7.0 + 0.3, r * 1.7 - TIME * 0.34)).r;
		if (r + (n - 0.5) * 1.3 + (n2 - 0.5) * 0.7 > 0.72) discard;
		c = mix(vec3(0.97, 0.99, 1.0), vec3(0.70, 0.88, 0.92), smoothstep(0.25, 0.75, r + (n2 - 0.5)));
	} else {
		float speed = (1.0 - frozen) * COLOR.r * 2.0; float t = TIME * speed;
		float x = UV.x + COLOR.g; float drop = UV.y;
		float a = texture(noise_tex, vec2(x * 1.7, drop * 0.040 - t * 0.50)).r;
		float b = texture(noise_tex, vec2(x * 4.0 + 0.37, drop * 0.085 - t * 0.85)).r;
		float tear = texture(noise_tex, vec2(x * 2.6 + 0.11, drop * 0.16 - t * 1.3)).r;
		float d = abs(UV.x - 0.5) * 2.0;
		// torn edges, holes in the thin side streams, and a ragged start where it spills over the rock
		if (d > 0.80 + (tear - 0.5) * 1.3 + (b - 0.5) * 0.5) discard;
		if (frozen < 0.5 && COLOR.b > 0.5 && tear < 0.40 && drop > 4.0) discard;
		if (drop < 2.4 + (texture(noise_tex, vec2(x * 3.0, 0.5)).r - 0.5) * 4.0) discard;
		float streak = smoothstep(0.54, 0.68, a * 0.62 + b * 0.53);
		c = mix(vec3(0.24, 0.52, 0.68), vec3(0.55, 0.80, 0.88), smoothstep(0.30, 0.70, a));
		c = mix(c, vec3(0.97, 0.99, 1.0), clamp(streak + smoothstep(0.55, 0.95, d + (tear - 0.5) * 0.6) * 0.8 + smoothstep(6.0, 2.0, drop) * 0.5, 0.0, 1.0));
		if (frozen > 0.5) { c = mix(vec3(0.55, 0.78, 0.94), vec3(0.94, 0.98, 1.0), smoothstep(0.38, 0.66, a + (b - 0.5) * 0.6)); glow = 0.06; }
	}
	c = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
	ALBEDO = c; EMISSION = c * glow; ROUGHNESS = 1.0;
}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.5, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
