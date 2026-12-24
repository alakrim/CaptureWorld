shader_type canvas_item;
// The round chart in the corner: the painted island under a glass, turned so that ahead is up.
uniform sampler2D land : filter_linear_mipmap, repeat_disable;
uniform sampler2D worn : filter_linear_mipmap, repeat_disable;   // blue: how trodden the ground is
uniform vec2 at = vec2(0.5);
uniform sampler2D plan : filter_linear, repeat_disable;     // a cave: how far the walls are
uniform sampler2D seen : filter_linear, repeat_disable;     // and where somebody has been
uniform float cave = 0.0;
uniform vec2 breadth = vec2(1.0);  // what is shown, as a share of the plan
uniform float turn = 0.0;
uniform float reach = 0.04;      // half the breadth shown, as a share of the island
void fragment() {
	vec2 q = (UV - 0.5) * 2.0; float r = length(q);
	float s = sin(turn); float c = cos(turn);
	vec2 p = at + vec2(q.x * c - q.y * s, q.x * s + q.y * c) * reach;
	if (cave > 0.5) {
		vec2 k = at + vec2(q.x * c - q.y * s, q.x * s + q.y * c) * breadth; vec2 in_plan = step(vec2(0.0), k) * step(k, vec2(1.0));
		float d = (textureLod(plan, k, 0.0).r * 255.0 - 128.0) / 16.0; float known = smoothstep(0.15, 0.6, textureLod(seen, k, 0.0).r) * in_plan.x * in_plan.y;
		float open = smoothstep(-0.15, 0.25, d) * known; float line = smoothstep(1.1, 0.1, abs(d)) * known;
		vec3 deep = vec3(0.13, 0.12, 0.15); vec3 col2 = mix(deep, vec3(0.80, 0.71, 0.53), open); col2 = mix(col2, vec3(0.32, 0.24, 0.18), line * 0.8);
		col2 *= mix(1.0, 0.72, smoothstep(0.62, 1.0, r)); COLOR = vec4(col2, 0.94 * (1.0 - smoothstep(0.975, 1.0, r)));
	} else {
	vec3 map = textureLod(land, p, 0.0).rgb; float lum = dot(map, vec3(0.3, 0.6, 0.1));
	vec3 col = mix(vec3(lum), map, 0.86) * vec3(1.08, 1.02, 0.90);
	col = mix(col, vec3(0.90, 0.835, 0.66), 0.10);
	float road = smoothstep(0.22, 0.5, textureLod(worn, p, 0.0).b);
	col = mix(col, vec3(0.97, 0.90, 0.70), road * 0.85);
	col *= mix(1.0, 0.72, smoothstep(0.62, 1.0, r));
	COLOR = vec4(col, 0.94 * (1.0 - smoothstep(0.975, 1.0, r)));
	}
}
