shader_type canvas_item;
// The round chart in the corner: the painted island under a glass, turned so that ahead is up.
uniform sampler2D land : filter_linear_mipmap, repeat_disable;
uniform sampler2D worn : filter_linear_mipmap, repeat_disable;   // blue: how trodden the ground is
uniform vec2 at = vec2(0.5);
uniform float turn = 0.0;
uniform float reach = 0.04;      // half the breadth shown, as a share of the island
void fragment() {
	vec2 q = (UV - 0.5) * 2.0; float r = length(q);
	float s = sin(turn); float c = cos(turn);
	vec2 p = at + vec2(q.x * c - q.y * s, q.x * s + q.y * c) * reach;
	vec3 map = textureLod(land, p, 0.0).rgb; float lum = dot(map, vec3(0.3, 0.6, 0.1));
	vec3 col = mix(vec3(lum), map, 0.86) * vec3(1.08, 1.02, 0.90);
	col = mix(col, vec3(0.90, 0.835, 0.66), 0.10);
	float road = smoothstep(0.22, 0.5, textureLod(worn, p, 0.0).b);
	col = mix(col, vec3(0.97, 0.90, 0.70), road * 0.85);
	col *= mix(1.0, 0.72, smoothstep(0.62, 1.0, r));
	COLOR = vec4(col, 0.94 * (1.0 - smoothstep(0.975, 1.0, r)));
}
