shader_type canvas_item;
// Takes the picture on the screen down to a soft little one, once, as the journal opens (menu.gd).
uniform sampler2D screen : filter_linear, repeat_disable;
void fragment() {
	vec3 c = vec3(0.0); float all_ = 0.0;
	for (int y = -3; y <= 3; y++) for (int x = -3; x <= 3; x++) {
		vec2 o = vec2(float(x), float(y)); float w = exp(-dot(o, o) * 0.14);
		c += texture(screen, UV + o * SCREEN_PIXEL_SIZE * 0.62).rgb * w; all_ += w;
	}
	COLOR = vec4(c / all_, 1.0);
}
