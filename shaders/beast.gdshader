shader_type spatial;
render_mode diffuse_burley, specular_disabled, shadows_disabled;
#include "res://shaders/toon.gdshaderinc"
uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 flash : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float glow_mul = 1.0;
uniform float dissolve : hint_range(0.0, 1.0) = 0.0;
uniform vec4 dissolve_color : source_color = vec4(0.5, 0.95, 1.0, 1.0);
varying float glow;
varying vec3 lp; varying float cd;
float h3(vec3 p) { return fract(sin(dot(p, vec3(12.98, 78.23, 37.71))) * 43758.5); }
float vnoise(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	float f = UV.y;
	float t = TIME * 5.0;
	VERTEX += (vec3(sin(t + VERTEX.y * 9.0 + VERTEX.z * 5.0), 0.6 * sin(t * 1.3 + VERTEX.x * 11.0), cos(t * 0.9 + VERTEX.y * 7.0)) * 0.022 + NORMAL * sin(t * 1.7 + VERTEX.z * 8.0) * 0.008) * f;
	glow = UV.x; lp = VERTEX; cd = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
}
void fragment() {
	vec3 c = (OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2))) * tint.rgb;
	ALBEDO = mix(soft_bright(c), flash.rgb, flash.a);
	ROUGHNESS = 1.0;
	if (cd < 2.4) { vec2 p = mod(floor(FRAGCOORD.xy), 4.0); if (smoothstep(0.9, 2.4, cd) < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard; }
	EMISSION = c * glow * glow_mul * 0.75 + flash.rgb * flash.a * 0.4;
	if (dissolve > 0.0) {
		// it burns along soft edges in the colour of its element, feet last
		float n = vnoise(lp * 5.0) * 0.45 + vnoise(lp * 13.0) * 0.20 + 0.35 * clamp(1.0 - lp.y * 0.62, 0.0, 1.0); float e = n - dissolve * 1.02; if (e < 0.0) discard;
		float rim = smoothstep(0.16, 0.0, e); ALBEDO *= 1.0 - rim * 0.8; EMISSION = mix(EMISSION, dissolve_color.rgb * 1.1, max(rim * 0.9, min(dissolve, 0.55))) + vec3(1.0, 0.97, 0.88) * smoothstep(0.035, 0.0, e) * 0.55;
	}
}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 1.0, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
