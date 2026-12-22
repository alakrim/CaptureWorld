shader_type spatial;
render_mode specular_disabled, shadows_disabled, cull_disabled;
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec4 shallow : source_color = vec4(0.42, 0.85, 0.85, 1.0);
uniform vec4 deep : source_color = vec4(0.10, 0.42, 0.68, 1.0);
uniform vec4 sky_col : source_color = vec4(0.75, 0.9, 1.0, 1.0);
uniform float murk = 0.0;
varying vec3 wp;
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
float ground(vec2 xz) { vec2 g = (xz + 1600.0) / 2.0; ivec2 i = ivec2(floor(g)); vec2 f = fract(g); return mix(mix(hgt(i), hgt(i + ivec2(1, 0)), f.x), mix(hgt(i + ivec2(0, 1)), hgt(i + ivec2(1, 1)), f.x), f.y); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += sin(TIME * 0.9 + wp.x * 0.12) * 0.05 + cos(TIME * 0.7 + wp.z * 0.1) * 0.05; }
void fragment() {
	float depth = -ground(wp.xz); if (depth < -0.12) discard;
	float n = texture(noise_tex, wp.xz * 0.03 + TIME * 0.012).r; float n2 = texture(noise_tex, wp.xz * 0.055 - TIME * 0.016).r;
	float fres = pow(1.0 - clamp(abs(normalize(VIEW).y * 0.0 + dot(VIEW, NORMAL)), 0.0, 1.0), 3.0);
	vec3 c = mix(shallow.rgb, deep.rgb, smoothstep(0.0, 5.5, depth + (n - 0.5) * 1.6)); c = mix(c, vec3(0.22, 0.26, 0.12), murk * 0.75);
	c = mix(c, sky_col.rgb, fres * 0.55);
	float caust = smoothstep(0.045, 0.0, abs(n - n2)) * 0.5; c += caust * (1.0 - murk) * mix(0.28, 0.12, smoothstep(0.0, 5.0, depth));
	float foam = smoothstep(0.42, 0.0, depth + (n2 - 0.5) * 0.6 + sin(TIME * 1.1 + n * 9.0) * 0.08); c = mix(c, vec3(1.0), foam * 0.85 * (1.0 - murk * 0.6));
	ALBEDO = c; ALPHA = clamp(mix(0.55, 0.94, smoothstep(0.0, 3.5, depth)) + foam * 0.4 + fres * 0.3, 0.0, 1.0); ROUGHNESS = 1.0;
}
void light() { if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += 0.31831 * LIGHT_COLOR * 0.78; } else { DIFFUSE_LIGHT += 0.31831 * LIGHT_COLOR * ATTENUATION * 0.6; } }
