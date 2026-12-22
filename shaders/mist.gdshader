shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// banks of mist lying in the valleys: wide soft cards that turn to the camera and dissolve as one walks up to them
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(0.8, 0.88, 0.94);
uniform float strength = 0.4;
varying float fade; varying vec2 seed;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 to = CAMERA_POSITION_WORLD - o; to.y = 0.0; float d = length(to); vec3 f = to / max(d, 0.01); vec3 r = vec3(f.z, 0.0, -f.x);
	seed = o.xz; vec3 w = o + r * VERTEX.x * INSTANCE_CUSTOM.x + vec3(0.0, VERTEX.y * INSTANCE_CUSTOM.y, 0.0); fade = smoothstep(45.0, 130.0, d) * smoothstep(470.0, 330.0, d) * INSTANCE_CUSTOM.z;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float n = texture(noise_tex, UV * vec2(0.55, 0.20) + seed * 0.013 + vec2(TIME * 0.006, 0.0)).r; float n2 = texture(noise_tex, UV * vec2(1.3, 0.5) - seed * 0.017 - vec2(TIME * 0.009, 0.0)).r;
	float a = smoothstep(1.0, 0.25, length(p * vec2(1.0, 0.92))) * smoothstep(0.30, 0.72, n * 0.65 + n2 * 0.35); ALBEDO = OUTPUT_IS_SRGB ? tint : pow(tint, vec3(2.2)); ALPHA = a * fade * strength;
}
