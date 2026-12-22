shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
// a soft round puff of spray that keeps facing the camera
global uniform vec3 sky_fill;
uniform float strength = 0.42;
varying float fade;
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]) * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0, 0, 0), vec4(0, length(MODEL_MATRIX[0].xyz), 0, 0), vec4(0, 0, 1, 0), vec4(0, 0, 0, 1));
	fade = smoothstep(0.1, 0.35, sky_fill.g) * 0.6 + 0.4;
}
void fragment() {
	float d = length(UV - 0.5) * 2.0;
	vec3 c = vec3(0.93, 0.97, 1.0) * fade;
	ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
	ALPHA = max(0.0, 1.0 - d) * strength;
}
