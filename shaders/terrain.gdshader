shader_type spatial;
render_mode specular_disabled;
#include "res://shaders/toon.gdshaderinc"
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform sampler2D ground_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D normal_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D aux_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D rock_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float wet = 0.0;
varying vec3 wp;
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w.y = hgt(ivec2(round((w.xz + 1600.0) / 2.0))) - UV.y;
	wp = w; VERTEX = vec3(VERTEX.x, w.y, VERTEX.z); NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment() {
	vec2 uv = (wp.xz + 1600.0) / 3202.0 + 0.5 / 1601.0;
	vec3 n = normalize(texture(normal_tex, uv).rgb * 2.0 - 1.0);
	float d = distance(wp, CAMERA_POSITION_WORLD);
	float n1 = texture(noise_tex, wp.xz * 0.043).r; float n2 = texture(noise_tex, wp.xz * 0.19).r;
	vec3 g = texture(ground_tex, uv).rgb * mix(0.86, 1.13, smoothstep(0.35, 0.65, mix(n1, n2, 0.5)));
	vec3 fn = normalize(cross(dFdy(wp), dFdx(wp)));
	vec2 ruv = abs(n.x) > abs(n.z) ? wp.zy : wp.xy;
	float strata = texture(noise_tex, ruv * vec2(0.022, 0.060)).r; float crack = texture(noise_tex, ruv * vec2(0.085, 0.022)).r;
	vec3 rock = texture(rock_tex, uv).rgb * mix(1.0, mix(0.80, 1.12, smoothstep(0.30, 0.70, strata)) * mix(0.72, 1.0, smoothstep(0.36, 0.46, crack)), smoothstep(520.0, 60.0, d) * 0.85 + 0.1);
	float slope = n.y + (n2 - 0.5) * 0.12;
	float r = 1.0 - smoothstep(0.70, 0.78, slope);
	vec3 aux = texture(aux_tex, uv).rgb;
	ALBEDO = soft_bright(mix(g, rock, r)) * mix(1.0, 0.72, wet * (1.0 - r * 0.5));
	vec3 nn = normalize(mix(n, normalize(mix(n, fn, 0.55)), r * smoothstep(160.0, 40.0, d)));
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz);
	float lava = smoothstep(0.35, 0.7, aux.g + (n2 - 0.5) * 0.3);
	EMISSION = mix(vec3(0.0), mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.72, 0.2), smoothstep(0.4, 0.7, texture(noise_tex, wp.xz * 0.05 + TIME * 0.008).r)), lava) * 1.3;
	ALBEDO *= 1.0 - lava; ROUGHNESS = 1.0;
}
void light() { toon_light(NORMAL, LIGHT, VIEW, ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.0, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
