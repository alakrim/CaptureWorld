shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A soft standing light over a far set piece: one quad that turns to the lens, gone when one comes near.
uniform vec4 tint : source_color = vec4(0.8, 0.9, 1.0, 1.0);
uniform vec2 size = vec2(8.0, 60.0);     // width at the foot, height
varying float far_;
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz; vec3 to = CAMERA_POSITION_WORLD - c; vec3 side = normalize(vec3(to.z, 0.0, -to.x));
	far_ = smoothstep(50.0, 120.0, length(to.xz));
	vec3 w = c + side * VERTEX.x * size.x * (1.0 + VERTEX.y * 0.6) + vec3(0.0, VERTEX.y * size.y, 0.0);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	float x = abs(UV.x - 0.5) * 2.0; float y = 1.0 - UV.y;
	float core = pow(max(1.0 - x, 0.0), 2.2); float rise = 0.5 + 0.5 * sin(y * 17.0 - TIME * 1.3 + x * 3.0);
	ALBEDO = mix(tint.rgb, vec3(1.0), core * 0.35);
	ALPHA = clamp(core * (1.0 - smoothstep(0.6, 1.0, y)) * (0.62 + 0.22 * rise) * far_, 0.0, 1.0);
}
