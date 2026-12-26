shader_type sky;
uniform vec4 top : source_color = vec4(0.16, 0.45, 0.86, 1.0);
uniform vec4 horizon : source_color = vec4(0.75, 0.89, 0.96, 1.0);
uniform vec4 cloud_lit : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform vec4 cloud_dark : source_color = vec4(0.62, 0.74, 0.90, 1.0);
uniform vec3 sun_dir = vec3(0.4, 0.7, 0.3);
uniform vec4 sun_col : source_color = vec4(1.0, 0.95, 0.8, 1.0);
uniform float grey = 0.0;            // how closed the sky is
uniform float stars = 0.0;
uniform float moon = 0.0;
uniform float aurora = 0.0;
uniform vec4 sea : source_color = vec4(0.5, 0.3, 0.2, 1.0);   // the colour the far sea fades to in the haze
uniform float ridges = 0.0;          // the green lands: blue ranges stand behind the far hills, mist lying between them
uniform float crags = 0.0;           // the high lands: sharp summits stand on the skyline
uniform float snowy = 0.0;           // 1: white peaks, rose on the side the sun takes
uniform float volcano = 0.0;         // the burnt country: one great cone, smoking
uniform float lava_haze = 0.0;       // the burnt country: the sea's edge melts into a haze lit from below
uniform sampler2D noise_tex : filter_linear, repeat_enable;
uniform sampler2D cloud_tex : filter_linear, repeat_enable;
float cl(vec2 p) { return texture(noise_tex, p).r * 0.62 + texture(noise_tex, p * 3.0 + 0.31).r * 0.26 + texture(noise_tex, p * 6.0).r * 0.12; }
// one range round the whole horizon: broad shoulders, a few summits, the teeth of pine woods along the top
float range_h(float a, float seed, float base, float rise) {
	float n = texture(noise_tex, vec2(a * 3.0 + seed, seed * 0.37)).r; float n2 = texture(noise_tex, vec2(a * 9.0 + seed * 2.1, 0.61)).r;
	float tooth = abs(fract(a * 360.0 + n2 * 7.0) - 0.5) * 0.007 * smoothstep(0.45, 0.60, n2);
	return base + rise * (smoothstep(0.25, 0.80, n) - 0.35) + (n2 - 0.5) * rise * 0.45 + tooth;
}
// a row of pointed summits round the horizon; returns the height and, in side, which flank of the summit a bearing is on
float crag_h(float a, float y, float seed, float n, float base, float rise, out float side) {
	float t = a * n; float h = base; side = 0.0; float best = -1.0; float jag = (texture(noise_tex, vec2(a * 23.0 + seed, 0.19)).r - 0.5) * rise * 0.22;
	if (y > base + rise * 1.12) return h;      // over the highest of them
	for (int k = -2; k <= 2; k++) {     // summits stand one in front of another: every edge between two follows a slope
		float i = mod(floor(t) + float(k), n); float r = fract(sin(i * 91.7 + seed * 13.1) * 4375.85); float r2 = fract(r * 17.31);
		float off = t - (floor(t) + float(k) + 0.25 + r2 * 0.5);
		float p = base + rise * (0.25 + 0.75 * r) * (1.0 - abs(off) / (0.75 + 0.5 * r2));
		h = max(h, p);
		if (p + jag > y && r > best) { best = r; side = off + (p - y) * 2.6; }
	}
	return h + jag;
}
void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0);
	vec3 mid = mix(horizon.rgb, top.rgb, 0.62) * vec3(0.98, 1.02, 1.04); vec3 c = mix(mix(horizon.rgb, mid, smoothstep(0.0, 0.26, y)), top.rgb, smoothstep(0.16, 0.85, y));
	float s = max(dot(d, sun_dir), 0.0); c += sun_col.rgb * (smoothstep(0.9988, 0.9993, s) * 1.2 * (1.0 - moon) + pow(s, 48.0) * 0.22 + pow(s, 6.0) * 0.07);
	if (moon > 0.5) { float md = smoothstep(0.99930, 0.99945, s); vec2 q = (d - sun_dir).xz * 9.0; float mare = smoothstep(0.42, 0.62, texture(noise_tex, q * 0.9 + 0.2).r); c = mix(c, mix(vec3(0.95, 0.96, 0.90), vec3(0.74, 0.79, 0.86), mare), md); }
	if (stars > 0.01 && y > 0.02) { // three sizes of star and a pale river of them across the vault
		float river = dot(d, normalize(vec3(0.55, 0.28, -0.78))); float rn = texture(noise_tex, d.xz * 0.55 + 0.1).r; float band = exp(-river * river * 26.0) * (0.35 + rn); float up = smoothstep(0.02, 0.25, y); float st = 0.0;
		for (int i = 0; i < 3; i++) { float sc = 95.0 + float(i) * 88.0; vec3 q = d * sc; vec3 id = floor(q); float r = fract(sin(dot(id, vec3(12.98, 78.23, 45.16)) + float(i)) * 43758.5); float at = length(fract(q) - 0.5); st += step(0.9935 - band * 0.016 * float(i), r) * smoothstep(0.42 - float(i) * 0.04, 0.08, at) * (1.15 - float(i) * 0.28) * (0.65 + 0.35 * sin(TIME * 1.6 + r * 900.0)); }
		c += (vec3(0.92, 0.96, 1.0) * st + mix(vec3(0.10, 0.16, 0.34), vec3(0.30, 0.22, 0.42), rn) * smoothstep(0.30, 1.05, band) * 0.95) * stars * up;
	}
	if (aurora > 0.01) { float a = atan(d.x, d.z); float w = texture(noise_tex, vec2(a * 0.31831 + TIME * 0.006, TIME * 0.004)).r; float b = smoothstep(0.13, 0.0, abs(y - 0.22 - w * 0.5)) ; c += mix(vec3(0.2, 1.0, 0.65), vec3(0.6, 0.35, 1.0), smoothstep(0.3, 0.7, y + w * 0.3)) * b * aurora * 0.6 * (0.6 + 0.4 * sin(a * 60.0 + w * 20.0)); }
	// baked cumulus stand around the horizon and drift past slowly; high wisps above them; bad weather closes the ceiling
	float a = atan(d.x, d.z) / 6.28318; float el = asin(clamp(d.y, -1.0, 1.0)); float haze = exp(-max(d.y, 0.0) * 9.0);
	if (d.y > 0.05 && grey < 0.999) { vec2 h = d.xz / (d.y + 0.30) * vec2(0.16, 0.07); float w = cl(h + TIME * 0.0009); c = mix(c, cloud_lit.rgb, smoothstep(0.56, 0.86, w) * 0.42 * smoothstep(0.05, 0.40, d.y) * (1.0 - grey)); }
	vec4 k = texture(cloud_tex, vec2(a * 3.0 + TIME * 0.0008, 1.0 - (el + 0.035) / 0.80)); float cov = k.r * step(-0.035, el) * smoothstep(0.765, 0.70, el) * (1.0 - grey * 0.75);
	cov *= mix(1.0, smoothstep(0.30, 0.95, k.r - el * 0.75 + 0.18), stars * (1.0 - grey));      // at night only the lower heaps stay, so that the stars show
	float lt = smoothstep(0.05, 0.62, k.g) * 0.50 + smoothstep(0.45, 1.0, k.g) * 0.50; float glow = pow(s, 5.0) * 0.25; vec3 cc = mix(cloud_dark.rgb, cloud_lit.rgb * vec3(0.955, 0.965, 0.97), lt) + sun_col.rgb * glow * lt * 0.35 + vec3(0.30, 0.38, 0.55) * smoothstep(0.62, 1.0, k.g) * stars * (0.45 + pow(s, 3.0));
	c = mix(c, mix(cc, horizon.rgb, haze * 0.62), cov);
	if (grey > 0.01) { vec2 h = d.xz / (max(d.y, 0.0) + 0.16) * 0.09; float w = cl(h + TIME * 0.002); vec3 lid = mix(cloud_dark.rgb, cloud_lit.rgb, smoothstep(0.32, 0.72, w)); c = mix(c, mix(lid, horizon.rgb, haze), grey * smoothstep(-0.25, 0.35, w + grey * 0.6)); }
	if (ridges > 0.01 && d.y < 0.3) {
		float a_ = atan(d.x, d.z) / 6.28318; vec3 air = horizon.rgb; vec3 deep = mix(top.rgb, horizon.rgb, 0.30) * vec3(0.62, 0.78, 0.90);
		for (int i = 0; i < 3; i++) {     // far and pale first, each nearer one darker
			float fi = float(i); if (d.y > 0.255 - fi * 0.0577) continue;      // none of its summits reaches so high
			float hh = range_h(a_, 0.13 + fi * 0.29, 0.165 - fi * 0.042, 0.095 - fi * 0.018); float foot = hh - (i == 2 ? 0.055 : 0.075);
			vec3 rc = mix(air, deep, 0.42 + fi * 0.24); rc = mix(rc, air * 1.04, smoothstep(hh - 0.012, foot, d.y) * (i == 2 ? 1.0 : 0.85));     // mist lies at its foot
			c = mix(c, rc, smoothstep(hh + 0.0015, hh - 0.0015, d.y) * ridges * (1.0 - grey * 0.8));
		}
	}
	if (crags > 0.01 && d.y < 0.4) {
		float a_ = atan(d.x, d.z) / 6.28318; float sun_side = sign(mod(atan(sun_dir.x, sun_dir.z) / 6.28318 - a_ + 1.5, 1.0) - 0.5);
		for (int i = 0; i < 2; i++) {     // the far summits pale, the near ones dark
			float fi = float(i); float side; float hh = crag_h(a_, d.y, 1.7 + fi * 3.3, 11.0 + fi * 6.0, 0.085 - fi * 0.04, 0.20 - fi * 0.08, side);
			float lit = smoothstep(-0.02, 0.02, (side + (hh - d.y) * 2.6) * sun_side + (texture(noise_tex, vec2(a_ * 31.0, d.y * 5.0)).r - 0.5) * 0.3);
			vec3 rc = mix(vec3(0.10, 0.13, 0.27), vec3(0.25, 0.25, 0.38), lit);
			// snow peaks are painted in two clean values: cream where the sun takes them, blue in shade, bare rock low down
			rc = mix(rc, mix(mix(vec3(0.42, 0.53, 0.80), vec3(1.0, 0.91, 0.84), lit), mix(vec3(0.24, 0.30, 0.50), vec3(0.45, 0.45, 0.62), lit), smoothstep(hh - 0.055, hh - 0.075 - (texture(noise_tex, vec2(a_ * 19.0, 0.7)).r - 0.5) * 0.05, d.y)), snowy);
			rc = mix(rc, horizon.rgb, 0.38 - fi * 0.28); rc = mix(rc, horizon.rgb, smoothstep(0.075 - fi * 0.03, 0.0, d.y));
			c = mix(c, rc * mix(0.25, 1.0, 1.0 - stars), smoothstep(hh + 0.0015, hh - 0.0015, d.y) * crags * (1.0 - grey * 0.7));
		}
	}
	if (volcano > 0.01 && d.y < 0.5) {     // one great cone stands north of the burnt country: fire in its throat, smoke down the wind
		float a_ = fract(atan(d.x, d.z) / 6.28318) - 0.5; float x = abs(a_);
		float jag = (texture(noise_tex, vec2(a_ * 9.0, 0.33)).r - 0.5) * 0.022;
		float hh = 0.265 * pow(max(1.0 - x / 0.20, 0.0), 1.55) + jag * step(x, 0.19) - 0.008 - smoothstep(0.016, 0.0, x) * 0.022;
		float up = d.y - 0.20; float drift = a_ - up * 0.55; float wide = 0.012 + max(up, 0.0) * 0.30;
		float smoke = smoothstep(wide, wide * 0.55, abs(drift + (texture(noise_tex, vec2(a_ * 7.0, d.y * 3.0 - TIME * 0.02)).r - 0.5) * 0.09)) * smoothstep(0.205, 0.235, d.y) * smoothstep(0.50, 0.36, d.y);
		vec3 sc = mix(vec3(0.20, 0.14, 0.18), vec3(0.46, 0.34, 0.36), step(0.52, texture(noise_tex, vec2(a_ * 11.0, d.y * 5.0 - TIME * 0.035)).r)); sc = mix(sc, vec3(0.95, 0.36, 0.12), smoothstep(0.27, 0.215, d.y));
		c = mix(c, sc, smoke * volcano * 0.92);
		if (d.y < hh) {
			vec3 rc = mix(vec3(0.115, 0.075, 0.11), vec3(0.22, 0.14, 0.17), step(0.0, a_ + (texture(noise_tex, vec2(a_ * 21.0, d.y * 4.0)).r - 0.5) * 0.07));
			float run = 0.0;
			for (int i = 0; i < 3; i++) { float fi = float(i); float at = (fi - 1.0) * (hh - d.y) * (0.34 + fi * 0.05) + (texture(noise_tex, vec2(d.y * 5.0 + fi * 0.37, fi * 0.21)).r - 0.5) * 0.022; run = max(run, smoothstep(0.0022, 0.0009, abs(a_ - at)) * smoothstep(0.03 + fi * 0.035, 0.12 + fi * 0.03, d.y)); }
			rc = mix(rc, vec3(1.0, 0.50, 0.10), run); rc = mix(rc, vec3(1.0, 0.72, 0.28), smoothstep(hh - 0.010, hh, d.y) * step(x, 0.018));
			c = mix(c, mix(rc, horizon.rgb, smoothstep(0.11, 0.0, d.y) * 0.7), volcano);
		}
	}
	if (lava_haze > 0.01) { c = mix(c, sea.rgb, smoothstep(0.09, 0.0, d.y) * lava_haze); c += vec3(0.20, 0.06, 0.0) * exp(-pow((d.y - 0.045) / 0.032, 2.0)) * lava_haze; }
	COLOR = d.y < 0.0 ? mix(mix(horizon.rgb, sea.rgb, lava_haze), c, smoothstep(-0.03, 0.0, d.y)) : c;
}
