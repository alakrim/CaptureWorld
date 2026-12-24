// the body of outline.gdshader and outline_solid.gdshader
#ifdef FOLK
#include "res://shaders/folk_dye.gdshaderinc"
#endif
uniform float width = 1.0;
uniform float scale_comp = 1.0;
uniform float fade = 1.0;
uniform float near_fade = 1.0;
varying vec3 vc; varying float cd; varying float inked;
void vertex() {
	float t = TIME * 5.0;
	VERTEX += (vec3(sin(t + VERTEX.y * 9.0 + VERTEX.z * 5.0), 0.6 * sin(t * 1.3 + VERTEX.x * 11.0), cos(t * 0.9 + VERTEX.y * 7.0)) * 0.022 + NORMAL * sin(t * 1.7 + VERTEX.z * 8.0) * 0.008) * UV.y;
	float dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	float ink = clamp(0.40 + 0.60 * scale_comp, 0.5, 1.0) * mix(1.0, 0.55, smoothstep(9.0, 32.0, dist)); // small and far ones would drown in it
	VERTEX += NORMAL * width * ink * clamp(dist * 0.0016, 0.004, 0.035) / max(scale_comp, 0.01) * (1.0 - UV.x * 0.55) * COLOR.a; // alpha: baked outline weight, thin where shapes overlap or are small
#ifdef SOLID
	if (COLOR.a < 0.03) VERTEX -= NORMAL * 0.006 / max(scale_comp, 0.3);
	if (fade < 0.5) VERTEX = vec3(0.0);
#endif
	inked = COLOR.a; cd = dist; vec3 own = COLOR.rgb;
#ifdef FOLK
	own = dye_of(COLOR, UV2);
#endif
	vc = (OUTPUT_IS_SRGB ? own : pow(own, vec3(2.2))) * mix(0.22, 0.60, UV.x);
}
void fragment() {
#ifndef SOLID
	if (fade < 0.5 || cd < 2.2 * near_fade || inked < 0.03) discard;     // no line weight: no hull at all, or it would fight with the surface it lies on
#endif
	ALBEDO = vc;
}
