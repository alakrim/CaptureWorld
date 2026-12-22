shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// A painted fire on one upright card that turns to whoever looks: a few pointed tongues in three flat bands, each
// growing and leaning on its own beat, and licks that tear off and rise. INSTANCE transform: foot and size (x wide,
// y tall); INSTANCE_CUSTOM.r a seed, .g how many tongues burn beside the tall one (0 to 1).
varying vec2 q;
varying float seed;
varying float broad;
void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz; vec3 to = CAMERA_POSITION_WORLD - foot; to.y = 0.0; to = normalize(to + vec3(0.0001, 0.0, 0.0));
	vec3 side = vec3(to.z, 0.0, -to.x); float w = length(MODEL_MATRIX[0].xyz); float h = length(MODEL_MATRIX[1].xyz);
	vec3 p = foot + side * VERTEX.x * w + vec3(0.0, (VERTEX.y + 0.5) * h, 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
	q = vec2(VERTEX.x * 2.0, VERTEX.y + 0.5); seed = INSTANCE_CUSTOM.r * 37.0; broad = INSTANCE_CUSTOM.g;
}
// one tongue: wide just above its foot, drawn out to a tip that hooks over; under 0 inside
float tongue(vec2 p, float x, float tall, float fat, float beat) {
	float u = p.y / tall; float t = TIME * beat + seed + x * 9.0;
	float bend = (sin(t) * 0.16 + sin(t * 1.9 + 1.0) * 0.06) * u * u + sin(u * 5.0 - t * 2.3) * 0.055 * u;
	float w = fat * sqrt(clamp(u * 3.2 + 0.35, 0.0, 1.0)) * pow(max(0.0, 1.0 - u), 0.85);
	return abs(p.x - x - bend) - w + (u > 1.0 ? 1.0 : 0.0);
}
float fire(vec2 p, float k) {   // k shrinks the whole for the inner bands
	float a = 0.80 + 0.10 * sin(TIME * 7.3 + seed) + 0.05 * sin(TIME * 12.1 + seed);
	float d = tongue(p, 0.02, a * k, 0.42 * k, 3.1);
	float b = 0.50 + 0.10 * sin(TIME * 8.9 + seed * 2.0); d = min(d, tongue(p, -0.34 * broad * mix(0.8, 1.0, k), b * k, 0.27 * k * broad, 3.9));
	float c = 0.56 + 0.10 * sin(TIME * 6.7 + seed * 3.0 + 2.0); d = min(d, tongue(p, 0.36 * broad * mix(0.8, 1.0, k), c * k, 0.26 * k * broad, 3.4));
	return d;
}
void fragment() {
	float d = fire(q, 1.0); vec3 c = vec3(0.98, 0.42, 0.10);
	for (int i = 0; i < 2; i++) {   // licks torn off the tips
		float t = fract(TIME * 0.85 + float(i) * 0.5 + seed); float n = floor(TIME * 0.85 + float(i) * 0.5 + seed);
		float x = (fract(sin(n * 12.9 + float(i) * 4.1) * 437.5) - 0.5) * 0.7; vec2 o = q - vec2(x + 0.10 * sin(t * 6.0), 0.55 + t * 0.42);
		float r = 0.085 * (1.0 - t); d = min(d, max(abs(o.x) - r * (1.0 - clamp(o.y / 0.10, 0.0, 1.0)) * step(-0.05, o.y), abs(o.y - 0.02) - 0.08 * (1.0 - t * 0.6)));
	}
	if (d > 0.0) discard;
	float mid = fire(q * vec2(1.0, 1.0) - vec2(0.0, 0.01), 0.76); float core = fire(q, 0.47);
	c = mix(vec3(0.93, 0.30, 0.08), c, smoothstep(0.95, 0.45, q.y));
	if (mid < 0.0) c = mix(vec3(1.0, 0.74, 0.22), vec3(1.0, 0.62, 0.16), smoothstep(0.1, 0.65, q.y));
	if (core < 0.0) c = mix(vec3(1.0, 0.95, 0.70), vec3(1.0, 0.86, 0.42), smoothstep(0.05, 0.40, q.y));
	ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
}
