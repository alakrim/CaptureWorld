shader_type spatial;
render_mode cull_disabled, specular_disabled, shadows_disabled;
global uniform vec3 player_pos;
global uniform float wind;
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform sampler2D ground_tex : source_color, filter_linear, repeat_disable;
uniform sampler2D aux_tex : filter_linear, repeat_disable;
uniform sampler2D noise_tex : filter_linear, repeat_enable;
uniform float area = 72.0;
varying vec3 col; varying float tipv;
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
float ground(vec2 xz) {
	vec2 g = (xz + 1600.0) / 2.0; ivec2 i = ivec2(floor(g)); vec2 f = fract(g);
	float a = hgt(i), b = hgt(i + ivec2(1, 0)), c = hgt(i + ivec2(0, 1)), d = hgt(i + ivec2(1, 1));
	return f.x + f.y < 1.0 ? a + (b - a) * f.x + (c - a) * f.y : d + (c - d) * (1.0 - f.x) + (b - d) * (1.0 - f.y);
}
void vertex() {
	vec2 o = MODEL_MATRIX[3].xz; vec2 fwd = -normalize(INV_VIEW_MATRIX[2].xz + vec2(1e-4)); vec2 ctr = player_pos.xz + fwd * area * 0.30;
	o += floor((ctr - o) / area + 0.5) * area;
	vec2 uv = (o + 1600.0) / 3202.0 + 0.5 / 1601.0;
	float dens = textureLod(aux_tex, uv, 0.0).r; float r = fract(sin(dot(floor(o * 3.0), vec2(12.9898, 78.233))) * 43758.5453);
	float edge = smoothstep(area * 0.5, area * 0.36, distance(o, ctr));
	float k = step(r * 0.85 + 0.08, dens) * edge * mix(0.55, 1.35, textureLod(noise_tex, o * 0.021, 0.0).r);
	vec3 v = mat3(MODEL_MATRIX) * VERTEX * k * vec3(0.8, 0.82, 0.8);
	float t = TIME * 1.9; float gust = textureLod(noise_tex, o * 0.012 + vec2(TIME * 0.035, TIME * 0.02), 0.0).r;
	float h = clamp(VERTEX.y / 0.72, 0.0, 1.0);
	v.xz += (vec2(0.32, 0.18) * (gust - 0.35) * 1.5 + 0.05 * vec2(sin(t + o.x), cos(t * 1.2 + o.y))) * h * h * wind * k;
	vec2 away = o - player_pos.xz; float pd = length(away); v.xz += normalize(away + 1e-4) * smoothstep(1.3, 0.2, pd) * 0.45 * h; v.y *= mix(1.0, 0.5, smoothstep(1.2, 0.2, pd));
	vec3 wpos = vec3(o.x, ground(o) - 0.04, o.y) + v;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(wpos, 1.0)).xyz; NORMAL = inverse(mat3(MODEL_MATRIX)) * vec3(0.0, 1.0, 0.0);
	vec3 g = textureLod(ground_tex, uv, 0.0).rgb; g *= mix(1.0, 0.80, smoothstep(0.50, 0.88, max(g.r, max(g.g, g.b)))); vec3 tone = mix(vec3(0.84, 0.92, 0.84), vec3(1.16, 1.07, 0.92), fract(r * 7.31)); col = g * tone * mix(0.66, mix(1.18, 1.62, smoothstep(0.35, 0.7, gust)), h * h * 0.6 + h * 0.4); tipv = h;
}
void fragment() { ALBEDO = col; ROUGHNESS = 1.0; NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); }
void light() { float d = clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * 0.5 + 0.5; if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += 0.31831 * LIGHT_COLOR * (0.20 * d + smoothstep(0.42, 0.6, d) * mix(0.12, 1.0, ATTENUATION) * 0.7); } else { DIFFUSE_LIGHT += 0.31831 * LIGHT_COLOR * ATTENUATION * 0.8; } }
