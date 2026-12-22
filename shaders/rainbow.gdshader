shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
// a faint bow standing in the spray (one quad, UV centre of the arc at the bottom middle)
global uniform vec3 sky_fill;
void fragment() {
	vec2 p = vec2((UV.x - 0.5) * 2.0, 1.0 - UV.y); float r = length(p);
	float band = smoothstep(0.70, 0.78, r) * smoothstep(0.98, 0.90, r);
	float h = clamp((r - 0.70) / 0.28, 0.0, 1.0);
	vec3 c = clamp(vec3(1.5 - abs(h * 4.0 - 3.0), 1.5 - abs(h * 4.0 - 2.0), 1.5 - abs(h * 4.0 - 1.0)), 0.0, 1.0);
	ALBEDO = c; ALPHA = band * smoothstep(0.02, 0.35, p.y) * smoothstep(0.15, 0.40, sky_fill.g) * 0.13;
}
