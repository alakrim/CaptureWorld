shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// small butterflies: a sheet folded down the middle, beating its wings. INSTANCE_CUSTOM.z marks a dragonfly:
// four narrow wings held flat and shivering, on a long body, drawn here
uniform sampler2D atlas : filter_linear_mipmap;
varying vec3 tint;
varying flat float dragon;
void vertex() {
	float beat = sin(TIME * (15.0 + INSTANCE_CUSTOM.x * 8.0) + INSTANCE_CUSTOM.y * 6.28) * 0.95 + 0.25; float x = VERTEX.x;
	dragon = INSTANCE_CUSTOM.z; if (dragon > 0.5) beat = sin(TIME * 61.0 + INSTANCE_CUSTOM.y * 6.28) * 0.28;
	VERTEX = vec3(x * cos(beat), abs(x) * sin(beat), VERTEX.z); tint = COLOR.rgb;
}
void fragment() {
	if (dragon > 0.5) { // UV.y 0 is the head
		vec2 q = vec2(abs(UV.x - 0.5), UV.y);
		float body = min(length(vec2(q.x, q.y - 0.17)) - 0.075, max(q.x - mix(0.05, 0.026, smoothstep(0.3, 0.9, q.y)), abs(q.y - 0.58) - 0.40));
		float fore = length((q - vec2(0.27, 0.28 + q.x * 0.10)) / vec2(0.23, 0.075)); float hind = length((q - vec2(0.24, 0.46 - q.x * 0.06)) / vec2(0.21, 0.085));
		float wing = min(fore, hind);
		if (body > 0.0 && wing > 1.0) discard;
		vec3 c = body <= 0.0 ? tint * mix(0.75, 0.30, step(0.5, fract(q.y * 7.0)) * step(0.4, q.y)) : mix(vec3(0.94, 0.98, 1.0), tint * 0.45, smoothstep(0.55, 1.0, wing));
		ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
	} else {
		vec4 t = texture(atlas, (vec2(6.0, 3.0) + mix(vec2(0.03), vec2(0.97), UV)) * vec2(0.125, 0.25)); if (t.r < 0.5) discard;
		vec3 c = mix(tint * 0.75, mix(tint, vec3(1.0), 0.5), t.g); ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
	}
}
