// The island's picture, stretched over the screen. Nothing lies beneath it, so nothing is mixed in.
shader_type canvas_item;
render_mode unshaded, blend_disabled;
void fragment() { COLOR = vec4(texture(TEXTURE, UV).rgb, 1.0); }
