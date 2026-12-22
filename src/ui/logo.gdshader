// A soft light that crosses the lettering every few seconds.
shader_type canvas_item;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float t = mod(TIME, 5.5) / 1.5;
	float d = UV.x + (UV.y - 0.5) * 0.12 - (t * 1.4 - 0.2);
	float face = smoothstep(0.45, 0.75, dot(c.rgb, vec3(0.299, 0.587, 0.114)));
	c.rgb += vec3(1.0, 0.98, 0.9) * exp(-d * d * 420.0) * 0.6 * face;
	COLOR = c * COLOR;
}
