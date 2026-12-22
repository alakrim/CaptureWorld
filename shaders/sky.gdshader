shader_type sky;
uniform vec4 top : source_color = vec4(0.16, 0.45, 0.86, 1.0);
uniform vec4 horizon : source_color = vec4(0.75, 0.89, 0.96, 1.0);
uniform vec4 cloud_lit : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform vec4 cloud_dark : source_color = vec4(0.62, 0.74, 0.90, 1.0);
uniform vec3 sun_dir = vec3(0.4, 0.7, 0.3);
uniform vec4 sun_col : source_color = vec4(1.0, 0.95, 0.8, 1.0);
uniform float cover = 0.5;
uniform float stars = 0.0;
uniform float aurora = 0.0;
uniform sampler2D noise_tex : filter_linear, repeat_enable;
float cl(vec2 p) { return texture(noise_tex, p).r * 0.62 + texture(noise_tex, p * 3.0 + 0.31).r * 0.26 + texture(noise_tex, p * 6.0).r * 0.12; }
void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0);
	vec3 c = mix(horizon.rgb, top.rgb, pow(smoothstep(0.0, 0.62, y), 0.75));
	float s = max(dot(d, sun_dir), 0.0); c += sun_col.rgb * (smoothstep(0.9988, 0.9993, s) * 1.2 + pow(s, 48.0) * 0.22 + pow(s, 6.0) * 0.07);
	if (stars > 0.01) { vec3 q = floor(d * 170.0); float r = fract(sin(dot(q, vec3(12.98, 78.23, 45.16))) * 43758.5); c += vec3(0.9, 0.95, 1.0) * step(0.9972, r) * stars * smoothstep(0.02, 0.25, y) * (0.6 + 0.4 * sin(TIME * 2.0 + r * 900.0)); }
	if (aurora > 0.01) { float a = atan(d.x, d.z); float w = texture(noise_tex, vec2(a * 0.31831 + TIME * 0.006, TIME * 0.004)).r; float b = smoothstep(0.13, 0.0, abs(y - 0.22 - w * 0.5)) ; c += mix(vec3(0.2, 1.0, 0.65), vec3(0.6, 0.35, 1.0), smoothstep(0.3, 0.7, y + w * 0.3)) * b * aurora * 0.6 * (0.6 + 0.4 * sin(a * 60.0 + w * 20.0)); }
	// towering cumulus near the horizon, wisps above
	float a = atan(d.x, d.z) / 6.28318; vec2 uv = vec2(a * 3.0 + TIME * 0.0009, d.y * 1.15);
	float base = texture(noise_tex, vec2(a * 2.0 + TIME * 0.0009 + 0.13, 0.37)).r; float n = cl(uv); float n2 = cl(uv + vec2(sun_dir.x * 0.02, 0.028));
	float tower = smoothstep(0.0, 0.05, d.y + 0.02) * smoothstep(0.02 + base * (0.62 + cover * 0.7), -0.04 + base * 0.32, d.y);
	float m = smoothstep(0.50 - cover * 0.22, 0.56 - cover * 0.22, n * (0.55 + 0.6 * tower) + tower * 0.10 - 0.05); m *= tower > 0.01 ? 1.0 : 0.0;
	float lit = smoothstep(-0.05, 0.09, n - n2 + 0.03 + d.y * 0.05); c = mix(c, mix(cloud_dark.rgb, cloud_lit.rgb, lit), m * smoothstep(-0.01, 0.06, d.y));
	if (d.y > 0.05) { vec2 h = d.xz / (d.y + 0.22) * 0.11; float w = cl(h * vec2(1.0, 0.55) + TIME * 0.0012); c = mix(c, cloud_lit.rgb, smoothstep(0.60 - cover * 0.28, 0.80 - cover * 0.22, w) * 0.75 * smoothstep(0.08, 0.35, d.y)); }
	COLOR = d.y < 0.0 ? horizon.rgb : c;
}
