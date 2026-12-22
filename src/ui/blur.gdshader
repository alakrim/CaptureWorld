// The world behind the menu, soft and sunk into ink so the pages read clearly.
shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
uniform vec4 ink : source_color = vec4(0.055, 0.11, 0.095, 0.84);
void fragment() {
	vec2 p = SCREEN_PIXEL_SIZE * 7.0;
	vec3 c = textureLod(screen, SCREEN_UV, 3.5).rgb * 0.4;
	c += textureLod(screen, SCREEN_UV + vec2(p.x, p.y), 3.5).rgb * 0.15;
	c += textureLod(screen, SCREEN_UV + vec2(-p.x, p.y), 3.5).rgb * 0.15;
	c += textureLod(screen, SCREEN_UV + vec2(p.x, -p.y), 3.5).rgb * 0.15;
	c += textureLod(screen, SCREEN_UV + vec2(-p.x, -p.y), 3.5).rgb * 0.15;
	float edge = smoothstep(0.35, 0.95, distance(UV, vec2(0.5, 0.45)));
	COLOR = vec4(mix(c, ink.rgb, ink.a + edge * 0.1), 1.0);
}
