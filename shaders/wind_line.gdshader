shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform, blend_mix;
// The wind made visible: a thin painted stroke that draws itself along a gust and ends in a curl.
// One ribbon mesh, a handful of instances. VERTEX.x runs along the stroke (0..1), VERTEX.y is the side (-1, 1).
// Instance matrix: x = along the wind * length, y = up * curl radius, z = across * wander, origin = start.
// INSTANCE_CUSTOM: birth, life, seed, kind (0 one curl, 1 snow swirl, 2 ember tail).
uniform float now = 0.0;
varying flat vec4 tint; varying float t; varying float rim; varying flat float kind;
vec3 path(float u, float seed, float k, mat4 M) {
	float len = length(M[0].xyz); float r = length(M[1].xyz);
	const float m = 0.70;
	float s = min(u, m);
	float x = s / m * len; float y = sin(s * 7.0 + seed * 6.28) * r * 0.42; float z = sin(s * 5.0 + seed * 11.0);
	if (u > m) {
		float q = (u - m) / (1.0 - m); float a = q * 5.0; float rad = r * (1.0 - 0.68 * q);   // an open hook, not a ring
		x += sin(a) * rad + q * r * 0.5; y += (1.0 - cos(a)) * rad;
	}
	if (k > 0.5 && k < 1.5) {
		// snow turns on itself half way, too
		float q = clamp((u - 0.28) / 0.24, 0.0, 1.0); float a = q * 6.28318; x += sin(a) * r * 0.6; y += (1.0 - cos(a)) * r * 0.6;
	}
	return M[3].xyz + M[0].xyz / len * x + vec3(0.0, y, 0.0) + M[2].xyz * z;
}
void vertex() {
	float seed = INSTANCE_CUSTOM.z; kind = INSTANCE_CUSTOM.w; tint = COLOR;
	float age = (now - INSTANCE_CUSTOM.x) / max(INSTANCE_CUSTOM.y, 0.01);
	float u = VERTEX.x; float head = age * 1.75; float tail = head - 0.68;
	float v = clamp(u, max(tail, 0.0), min(head, 1.0));
	t = clamp((v - tail) / 0.68, 0.0, 1.0); rim = VERTEX.y;
	if (age < 0.0 || age >= 1.0 || head <= 0.0 || tail >= 1.0) { VERTEX = vec3(0.0, 0.0, 10.0); }
	else {
		vec3 drift = normalize(MODEL_MATRIX[0].xyz) * (now - INSTANCE_CUSTOM.x) * 1.8;
		vec3 p = path(v, seed, kind, MODEL_MATRIX) + drift; vec3 q = path(v + 0.006, seed, kind, MODEL_MATRIX) + drift;
		vec3 look = INV_VIEW_MATRIX[3].xyz - p; vec3 side = normalize(cross(q - p, look) + vec3(1e-5));
		float wide = pow(max(sin(3.14159 * t), 0.0), 0.8) * (1.0 - 0.35 * v);
		p += side * VERTEX.y * wide * (0.014 + 0.0034 * length(look));
		tint.a *= smoothstep(0.0, 0.10, age) * smoothstep(1.0, 0.78, age) * smoothstep(4.0, 7.5, length(look));
		VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	}
	NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment() {
	vec3 c = tint.rgb;
	if (kind > 1.5) c = mix(vec3(1.0, 0.36, 0.06), tint.rgb, smoothstep(0.25, 0.85, t));   // a tail that still glows
	ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
	ALPHA = tint.a * smoothstep(1.0, 0.55, abs(rim)) * mix(0.55, 1.0, t);
}
