shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
// The soft bloom of warm air round a lamp or a lit window: one camera-facing quad, seen only after dusk.
// INSTANCE transform gives place and size; INSTANCE_CUSTOM.r its strength.
global uniform vec3 sky_fill;
uniform float tinted = 0.0;      // under the ground: lit at any hour, each in its own colour
// A colour given to an instance is the colour of its lamp; without one it is firelight.
varying float power; varying vec3 tint;
void vertex() {
	float night = 1.0 - smoothstep(0.21, 0.31, sky_fill.g);   // the sky's fill light falls with the sun
	night = max(night, tinted); tint = COLOR.r + COLOR.g + COLOR.b < 2.99 ? COLOR.rgb : vec3(1.0, 0.62, 0.25);
	vec4 centre = VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0);
	centre.xyz += normalize(-centre.xyz) * 0.45;   // stand a little in front of the wall it lights
	float s = length(MODEL_MATRIX[0].xyz) * step(0.01, night);
	POSITION = PROJECTION_MATRIX * (centre + vec4(VERTEX.xy * s, 0.0, 0.0));
	power = night * INSTANCE_CUSTOM.r * (0.93 + 0.07 * sin(TIME * 3.1 + MODEL_MATRIX[3].x * 2.3));
}
void fragment() {
	float d = length(UV - 0.5) * 2.0; float a = pow(max(0.0, 1.0 - d), 2.2);
	vec3 c = tint * a * power;
	ALBEDO = OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2));
}
