// the body of beast.gdshader (near dither, veil, dissolve) and of beast_solid.gdshader
#define NIGHT_FADE 0.16
#include "res://shaders/toon.gdshaderinc"
#ifdef FOLK
#include "res://shaders/folk_dye.gdshaderinc"
#define SKIN dyed
#else
#define SKIN COLOR.rgb
#endif
uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 flash : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float glow_mul = 1.0;
uniform float near_fade = 1.0;   // 0 where the lens is meant to come close
uniform float veil = 0.0;      // thins out a beast that would fill or cut the frame
uniform float dissolve : hint_range(0.0, 1.0) = 0.0;
uniform vec4 dissolve_color : source_color = vec4(0.5, 0.95, 1.0, 1.0);
uniform sampler2D paint_tex : filter_linear_mipmap, repeat_enable;
uniform vec4 paint = vec4(1.1, 0.30, 0.0, 0.0);   // strokes per metre, strength, how much of it is hewn stone, tilt of the light by the strokes
uniform sampler2D stone_tex : filter_linear_mipmap, repeat_enable;
varying vec4 rest; varying vec3 rn;
varying float glow;
varying vec3 lp; varying float cd;
float h3(vec3 p) { return fract(sin(dot(p, vec3(12.98, 78.23, 37.71))) * 43758.5); }
float vnoise(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
#ifdef FOLK
	dyed = dye_of(COLOR, UV2);
#endif
	rest = CUSTOM0; rn = NORMAL;
	float f = UV.y;
	float t = TIME * 5.0;
	VERTEX += (vec3(sin(t + VERTEX.y * 9.0 + VERTEX.z * 5.0), 0.6 * sin(t * 1.3 + VERTEX.x * 11.0), cos(t * 0.9 + VERTEX.y * 7.0)) * 0.022 + NORMAL * sin(t * 1.7 + VERTEX.z * 8.0) * 0.008) * f;
	glow = UV.x; lp = VERTEX; cd = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
}
void fragment() {
	vec3 c = (OUTPUT_IS_SRGB ? SKIN : pow(SKIN, vec3(2.2))) * tint.rgb;
	vec3 n = NORMAL;
	if (paint.y > 0.0 && rest.w > 0.05) {
		vec3 w = abs(rn); w *= w; w *= w; w /= w.x + w.y + w.z + 1e-4; vec3 q = rest.xyz * paint.x; vec4 t;
		bool hewn = paint.z > 0.5 && rest.w > 1.0; float take = min(rest.w, 1.0) * (rest.w > 1.0 ? min(rest.w - 1.0, 1.0) : 1.0);
		if (!hewn && paint.z > 0.5) q *= 2.0;
		w = max(w - 0.03, vec3(0.0)); w /= w.x + w.y + w.z; t = vec4(0.0);     // a side that hardly counts is not looked up
		if (w.x > 0.0) t += (hewn ? texture(stone_tex, q.zy) : texture(paint_tex, q.zy)) * w.x;
		if (w.y > 0.0) t += (hewn ? texture(stone_tex, q.xz) : texture(paint_tex, q.zx)) * w.y;
		if (w.z > 0.0) t += (hewn ? texture(stone_tex, q.xy) : texture(paint_tex, q.xy)) * w.z;
		float v = hewn ? (t.r - 0.56) * 1.25 - (1.0 - t.g) * 0.55 : (t.r - 0.5) + (t.g - 0.5) * 0.45; float k = paint.y * take * (paint.z > 0.5 && !hewn ? 0.6 : 1.0);
		c *= 1.0 + v * k * 2.0; c = mix(c, c * vec3(1.10, 1.0, 0.86), clamp(v * 2.0, 0.0, 1.0) * k); c = mix(c, c * vec3(0.90, 0.96, 1.12), clamp(-v * 2.0, 0.0, 1.0) * k);
		n = normalize(n + vec3(v, v * 0.6, 0.0) * paint.w * take); NORMAL = n;
	}
	ALBEDO = mix(soft_bright(c), flash.rgb, flash.a);
	ROUGHNESS = 1.0;

#ifndef SOLID
	if (cd < 2.4 * near_fade) { vec2 p = mod(floor(FRAGCOORD.xy), 4.0); if (smoothstep(0.9, 2.4, cd / near_fade) < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard; }
	if (veil > 0.0 && veil > fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard;
#endif

	vec3 hot = c / max(max(c.r, max(c.g, c.b)), 1e-3);      // light from within deepens a colour, or fire in the sun turns pink
	EMISSION = c * mix(vec3(1.0), hot * hot, 0.85) * glow * glow_mul * 0.75 + flash.rgb * flash.a * 0.4;

#ifndef SOLID
	if (dissolve > 0.0) {
		// it burns along soft edges in the colour of its element, feet last
		float n = vnoise(lp * 5.0) * 0.45 + vnoise(lp * 13.0) * 0.20 + 0.35 * clamp(1.0 - lp.y * 0.62, 0.0, 1.0); float e = n - dissolve * 1.02; if (e < 0.0) discard;
		float rim = smoothstep(0.16, 0.0, e); ALBEDO *= 1.0 - rim * 0.8; EMISSION = mix(EMISSION, dissolve_color.rgb * 1.1, max(rim * 0.9, min(dissolve, 0.55))) + vec3(1.0, 0.97, 0.88) * smoothstep(0.035, 0.0, e) * 0.55;
	}
#endif

}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, clamp(1.0 - glow * 4.0, 0.0, 1.0), DIFFUSE_LIGHT, SPECULAR_LIGHT); }
