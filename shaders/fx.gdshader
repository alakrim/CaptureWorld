shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled, skip_vertex_transform;
// Every effect sprite in the world is one instance here. The instance matrix is not a transform:
// x = velocity, y = (start size, end size, birth time), z = (life, gravity, drag), origin = birthplace.
// Motion is worked out from the age, so a live particle costs the processor nothing.
uniform sampler2D atlas : filter_linear_mipmap;
uniform float now = 0.0;
varying flat vec2 cell;
varying flat vec4 tint;
varying flat float age;
varying flat float special;
void vertex() {
	vec3 v = MODEL_MATRIX[0].xyz; vec3 a = MODEL_MATRIX[1].xyz; vec3 b = MODEL_MATRIX[2].xyz; vec3 p = MODEL_MATRIX[3].xyz;
	float t = now - a.z; age = t / max(b.x, 0.001); tint = COLOR;
	float id = floor(INSTANCE_CUSTOM.x + 0.5); float mode = floor(id / 32.0); id -= mode * 32.0; cell = vec2(mod(id, 8.0), floor(id / 8.0)); special = id;
	if (t < 0.0 || age >= 1.0) { VERTEX = vec3(0.0, 0.0, 10.0); }
	else {
		float dr = b.z; float d = abs(dr) < 0.01 ? t : (1.0 - exp(-dr * t)) / dr;
		p += v * d; p.y += 0.5 * b.y * t * t;
		float s = mix(a.x, a.y, 1.0 - (1.0 - age) * (1.0 - age)); float w = s; float l = s * INSTANCE_CUSTOM.z;
		vec3 cam = INV_VIEW_MATRIX[3].xyz; vec3 look = normalize(cam - p); vec3 r = INV_VIEW_MATRIX[0].xyz; vec3 u = INV_VIEW_MATRIX[1].xyz; float pull = 0.0;
		if (mode < 0.5 || (mode > 0.5 && mode < 1.5)) {
			if (mode > 0.5) { r = vec3(1.0, 0.0, 0.0); u = vec3(0.0, 0.0, -1.0); pull = 0.22; }
			float g = INSTANCE_CUSTOM.w + INSTANCE_CUSTOM.y * t; vec3 r2 = r * cos(g) + u * sin(g); u = u * cos(g) - r * sin(g); r = r2;
		} else if (mode < 2.5) {
			u = normalize(v * exp(-dr * t) + vec3(0.0, b.y * t, 0.0) + vec3(0.0, 1e-5, 0.0)); r = normalize(cross(u, look) + vec3(1e-5, 0.0, 0.0));
		} else { u = vec3(0.0, 1.0, 0.0); r = normalize(cross(u, look)); p.y += l * 0.92; }
		p += r * VERTEX.x * w + u * VERTEX.y * l + look * pull;
		VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	}
	NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment() {
	vec3 t = texture(atlas, (cell + mix(vec2(0.02), vec2(0.98), UV)) * vec2(0.125, 0.25)).rgb;
	float burn = max(0.0, age - 0.3) / 0.7 * 1.12; float a = t.r * smoothstep(burn - 0.10, burn + 0.02, t.b + 0.02) * smoothstep(0.0, 0.05, age + 0.02);
	vec3 c = mix(tint.rgb, mix(tint.rgb, vec3(1.0), 0.78), t.g * (1.0 - age * 0.5));
	if (special > 30.5) { float rr = 1.0 - t.b; a = t.r * (0.55 + 0.75 * step(rr, age)) * step(rr, 0.995) * (0.85 + 0.15 * sin(now * 18.0)); c = tint.rgb; }
	c = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
	ALBEDO = c * a; ALPHA = a * (1.0 - tint.a);
}
