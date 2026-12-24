shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, fog_disabled;
// What falls through a hole in a cave roof (tools/art/bake_caves.py, fall()): streaks of rain and a pale beam of daylight.
uniform vec3 day_col = vec3(0.86, 0.94, 1.0);
varying vec3 at; varying vec3 nm; varying vec3 v; varying float beam;
void vertex() {
	float f = CUSTOM0.x; float r = floor(f / 65536.0); f -= r * 65536.0; float g = floor(f / 256.0);
	v = vec3(r, g, f - g * 256.0) / 255.0; beam = floor(CUSTOM0.z / 256.0); at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nm = NORMAL;
}
void fragment() {
	vec3 c; float a;
	float near = smoothstep(1.0, 4.0, length(VERTEX));
	if (beam < 0.5) {      // v.r: each streak's own beat
		float f = fract((at.y + TIME * 11.0) / 3.1 + v.r * 7.0); a = smoothstep(0.0, 0.2, f) * smoothstep(0.34, 0.2, f) * 0.55 * near; c = vec3(0.72, 0.84, 1.0);
	} else if (beam > 1.5) {      // the sky at the top of the hole
		a = v.r * 0.85; c = vec3(0.80, 0.90, 1.0);
	} else {      // v.r: how bright this skin is, v.g: from the floor up to the hole. Soft where it is seen edge on
		float face = abs(dot(normalize(NORMAL), normalize(VIEW))); float streak = 0.75 + 0.25 * sin(atan(nm.z, nm.x) * 9.0 + TIME * 0.35);
		a = v.r * 0.24 * face * face * (0.35 + 0.65 * v.g) * streak * near; c = vec3(0.82, 0.92, 1.0);
	}
	c *= day_col; if (!OUTPUT_IS_SRGB) c = pow(c, vec3(2.2));
	ALBEDO = c * a;
}
