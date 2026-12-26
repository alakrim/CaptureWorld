// The world behind the menu, soft and sunk into ink so the pages read clearly.
shader_type canvas_item;
uniform sampler2D shot : filter_linear, repeat_disable;
uniform vec4 ink : source_color = vec4(0.055, 0.11, 0.095, 0.84);
void fragment() {
	vec3 c = texture(shot, UV).rgb;
	float edge = smoothstep(0.35, 0.95, distance(UV, vec2(0.5, 0.45)));
	COLOR = vec4(mix(c, ink.rgb, ink.a + edge * 0.1), 1.0);
}
