shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Painted water: a falling ribbon with foam streaks (UV.y = metres run), the frozen version of it, and the
// pool below (UV = angle, radius) with its foam ring.
#include "res://shaders/toon.gdshaderinc"
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float frozen = 0.0;
uniform float pool = 0.0;
void fragment() {
	vec3 c; float glow = 0.12;
	if (pool > 0.5) {
		float r = UV.y;
		float n = texture(noise_tex, vec2(UV.x * 4.0, r * 1.3 - TIME * 0.22)).r;
		c = mix(vec3(0.20, 0.50, 0.55), vec3(0.45, 0.76, 0.76), smoothstep(0.35, 0.95, r + n * 0.2));
		float churn = smoothstep(0.55, 0.05, r + (n - 0.5) * 0.7);
		float ripple = smoothstep(0.80, 0.92, sin((r * 6.0 - TIME * 0.9 + n * 1.5) * 6.283) * 0.5 + 0.5) * smoothstep(1.0, 0.4, r);
		float rim = smoothstep(0.90, 0.99, r + (n - 0.5) * 0.12);
		c = mix(c, vec3(0.95, 0.99, 1.0), clamp(churn + ripple * 0.5 + rim * 0.8, 0.0, 1.0));
	} else {
		float speed = 1.0 - frozen;
		float a = texture(noise_tex, vec2(UV.x * 2.2, UV.y * 0.045 - TIME * 0.55 * speed)).r;
		float b = texture(noise_tex, vec2(UV.x * 5.0 + 0.37, UV.y * 0.09 - TIME * 0.85 * speed)).r;
		float streak = smoothstep(0.52, 0.68, a * 0.6 + b * 0.55);
		float edge = smoothstep(0.34, 0.50, abs(UV.x - 0.5) + (b - 0.5) * 0.18);
		c = mix(mix(vec3(0.26, 0.60, 0.74), vec3(0.62, 0.86, 0.92), a), vec3(0.97, 0.99, 1.0), clamp(streak + edge * 0.7, 0.0, 1.0));
		if (frozen > 0.5) { c = mix(vec3(0.55, 0.78, 0.94), vec3(0.94, 0.98, 1.0), smoothstep(0.38, 0.66, a + (b - 0.5) * 0.6)); glow = 0.06; }
		if (abs(UV.x - 0.5) + (b - 0.5) * 0.14 > 0.49) discard;
	}
	c = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
	ALBEDO = c; EMISSION = c * glow; ROUGHNESS = 1.0;
}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.5, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
