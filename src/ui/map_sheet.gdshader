shader_type canvas_item;
// The island as a painted chart: calmer colours, parchment over lands not yet entered, roads in ink.
uniform sampler2D land : filter_linear_mipmap, repeat_disable;
uniform sampler2D fog : filter_linear, repeat_disable;
uniform sampler2D worn : filter_linear_mipmap, repeat_disable;   // blue: how trodden the ground is

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec3 paper = vec3(0.90, 0.835, 0.66);
	float grain = noise(UV * 90.0) * 0.6 + noise(UV * 330.0) * 0.4;
	vec3 map = texture(land, UV).rgb;
	float lum = dot(map, vec3(0.3, 0.6, 0.1));
	vec3 col = mix(vec3(lum), map, 0.8) * vec3(1.06, 1.0, 0.86);
	col = mix(col, paper, 0.13);
	// ragged edge to what is unknown
	vec2 wob = vec2(noise(UV * 46.0), noise(UV * 46.0 + 17.0)) - 0.5;
	float veil = smoothstep(0.15, 0.85, texture(fog, UV + wob * 0.04).a);
	vec3 blank = paper * (0.84 + 0.28 * lum) * (0.95 + 0.1 * grain);
	col = mix(col, blank, veil * 0.94);
	float road = smoothstep(0.14, 0.5, texture(worn, UV, -1.0).b);
	col = mix(col, vec3(0.44, 0.27, 0.13), road * mix(0.85, 0.4, veil));
	float r = length(UV - 0.5);
	col = mix(col, paper * 0.9, smoothstep(0.02, 0.15, map.b - map.r) * smoothstep(0.34, 0.47, r) * 0.8);   // the far sea pales into the sheet
	col *= 0.965 + 0.07 * grain;
	float a = 1.0 - smoothstep(0.458 + wob.x * 0.008, 0.498, r);
	COLOR = vec4(col, a);
}
