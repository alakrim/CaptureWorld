shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// small butterflies: a sheet folded down the middle, beating its wings
uniform sampler2D atlas : filter_linear_mipmap;
varying vec3 tint;
void vertex() {
	float beat = sin(TIME * (15.0 + INSTANCE_CUSTOM.x * 8.0) + INSTANCE_CUSTOM.y * 6.28) * 0.95 + 0.25; float x = VERTEX.x;
	VERTEX = vec3(x * cos(beat), abs(x) * sin(beat), VERTEX.z); tint = COLOR.rgb;
}
void fragment() {
	vec4 t = texture(atlas, (vec2(6.0, 3.0) + mix(vec2(0.03), vec2(0.97), UV)) * vec2(0.125, 0.25)); if (t.r < 0.5) discard;
	vec3 c = mix(tint * 0.75, mix(tint, vec3(1.0), 0.5), t.g); ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
}
