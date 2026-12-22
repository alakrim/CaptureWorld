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
		float n = fract(sin(dot(floor(lp * 22.0), vec3(12.98, 78.23, 37.71))) * 43758.5);
		if (n < dissolve) discard;
		EMISSION += dissolve_color.rgb * smoothstep(0.18, 0.0, n - dissolve) * 1.6 + dissolve_color.rgb * dissolve * 0.6;
	}
}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 1.0, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
