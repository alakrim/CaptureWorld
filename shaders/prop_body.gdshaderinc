// the body of prop.gdshader (leaf cut-outs and the dithers that clear the view), of prop_solid.gdshader, and of the two
// for things that only stand far off (FAR): nothing there can hide the Warden, and nobody sees a single leaf tremble
#include "res://shaders/toon.gdshaderinc"
#include "res://shaders/hash.gdshaderinc"
#include "res://shaders/wind.gdshaderinc"
global uniform vec3 player_pos;
global uniform vec3 foe_pos;     // the beast held in a fight, and how wide it is
global uniform float foe_size;
uniform float near_limit = 0.0;
uniform float far_limit = 1000.0;
uniform float soft = 0.92;       // full size from here on, as a share of far_limit; 1 = handed over by a far shape that stays until it is all there
uniform float sway = 1.0;
uniform float height_sway = 1.0;   // 0 for buildings: only what is marked in UV.y moves
uniform vec4 tint : source_color = vec4(1.0);
uniform float glow_mul = 1.0;
global uniform float glow_far;   // how much of its own light a thing keeps far away: all of it by night or in the dark country, little by day
#ifdef ROOM
uniform vec2 room_half = vec2(3.0, 2.5);   // half the room inside, x and z
uniform float night = 0.0;                    // the panes (glow 0.32 and 0.34) go dark with the sky outside
#endif
uniform sampler2D leaf_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D paint_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D noise_tex : filter_linear, repeat_enable, hint_default_white;   // the clouds that also cross the ground
uniform sampler2D ground_tex : filter_linear, repeat_disable, hint_default_transparent;
// UV2 (see tools/art/prop_kit.py): x > 0 cut-out card from the leaf atlas, x < 0 painted grain,
// x = 0 and y > 0 flower petals, coloured per patch; x = 0 and y < 0 "ground cover" (moss, tufts at a rock's foot): takes the colour of the land it stands on
varying float glow; varying vec3 wv; varying flat vec3 origin; varying vec3 op; varying vec3 on; varying float card; varying float cloud; varying float front; varying float fresh;
void vertex() {
#ifdef ROOM
	vec3 eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; float wall = floor(UV.y * 4.0 + 0.5);
	if ((wall == 1.0 && eye.z < -room_half.y) || (wall == 2.0 && eye.z > room_half.y) || (wall == 3.0 && eye.x < -room_half.x) || (wall == 4.0 && eye.x > room_half.x)) VERTEX = vec3(0.0, -0.2, 0.0);
#endif
	op = VERTEX; on = NORMAL; card = step(0.0001, UV2.x); front = 0.0;
	vec3 o = MODEL_MATRIX[3].xyz; origin = o; float d = distance(o.xz, player_pos.xz);
	bool handed = soft > 0.99; fresh = handed ? smoothstep(far_limit, far_limit * 0.9, d) : 1.0;
	float k = step(near_limit, d) * (handed ? step(d, far_limit) : smoothstep(far_limit, far_limit * soft, d));
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	cloud = mix(0.66, 1.0, smoothstep(0.40, 0.56, textureLod(noise_tex, w.xz * 0.00115 - cloud_off, 0.0).r));
#ifndef ROOM
	// the trunk leans with the gust where it stands; boughs follow a little later, each clump in its own time;
	// the tips of the leaves flutter. Far off the whole crown only nods.
	if (height_sway > 0.0 || UV.y > 0.0 || card > 0.5) {     // walls and crates stand still
	float tall = max(w.y - o.y, 0.0); float dist = length(o - CAMERA_POSITION_WORLD);
	// a small crown far off needs a wider swing to be seen at all
	float still = (1.0 + 0.55 * smoothstep(18.0, 40.0, dist) - 0.8 * smoothstep(70.0, 220.0, dist)) * sway;
	float g0 = wind_gust(o.xz); vec3 along = vec3(wind_dir.x, 0.0, wind_dir.y); vec3 across = vec3(-wind_dir.y, 0.0, wind_dir.x);
	// the whole tree rocks in a slow three seconds, harder and further over while a gust is on it
	float lean = min(tall * tall * 0.016, 1.3) * height_sway; float own = o.x * 0.37 + o.z * 0.23;
	float rock = sin(TIME * 2.1 + own);
	vec3 push = (along * (0.10 + 0.36 * g0 + rock * (0.17 + 0.22 * g0)) + across * sin(TIME * 1.37 + own * 2.0) * 0.06) * lean * wind;
	front = wind_front(g0) * card;
	if (UV.y > 0.0) {
		float ph = dot(op, vec3(0.9, 0.7, 1.1)) + own;
#ifdef FAR
		float g1 = g0;
#else
		float g1 = wind_gust(w.xz - wind_dir * 3.5);
#endif
		float t = TIME * (2.1 + wind * 0.4);
		// bend by the weight the mesh carries (0 where it is held, 1 at the outermost leaf); cloth carries its own measure
		float bend = UV.y * mix(0.85, 0.45, step(0.5, height_sway));
		push += (along * (g1 * 0.9 + 0.3 * sin(t + ph)) + across * 0.3 * sin(t * 0.73 + ph * 1.3) + vec3(0.0, 0.25 * sin(t * 1.31 + ph * 0.7) - g1 * 0.2, 0.0)) * bend * wind * mix(0.55, 1.0, g1);
		// every clump of leaves nods for itself
		float clump = smoothstep(0.0, 0.14, UV.y) * card * step(0.5, height_sway);
		push += (vec3(0.0, sin(TIME * 3.3 + ph * 2.1), 0.0) + across * sin(TIME * 2.6 + ph * 1.7) * 0.7) * clump * (0.035 + 0.055 * g1) * wind;
#ifndef FAR
		if (!IN_SHADOW_PASS && dist < 55.0) push += vec3(sin(TIME * 11.0 + dot(op, vec3(9.0, 5.0, 7.0))), sin(TIME * 13.0 + dot(op, vec3(6.0, 11.0, 4.0))), 0.0) * min(UV.y * 4.0, 1.0) * 0.022 * wind * (0.2 + g1);
#endif
	}
	push *= still;
	// into the model's own space (turned and evenly scaled)
	VERTEX += vec3(dot(MODEL_MATRIX[0].xyz, push), dot(MODEL_MATRIX[1].xyz, push), dot(MODEL_MATRIX[2].xyz, push)) / max(dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz), 0.0001);
	}
#endif
	VERTEX *= k; glow = UV.x; wv = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	// never let a trunk or canopy hide the Warden: dither away what stands between camera and player
#ifndef FAR
	vec3 ax = player_pos + vec3(0.0, 1.2, 0.0) - CAMERA_POSITION_WORLD; vec3 q = wv - CAMERA_POSITION_WORLD; float t = dot(q, ax) / max(dot(ax, ax), 0.01);
#endif
	// inside a tree crown: clear everything close to the lens, more so for a camera pulled back behind a big mount
	vec3 c = COLOR.rgb;
	if (card > 0.5) {
		vec4 tx = texture(leaf_tex, UV2);
		vec2 dx = dFdx(UV2 * 1024.0); vec2 dy = dFdy(UV2 * 1024.0);
		// mipmaps thin out a cut-out; give distant leaves their coverage back
		float lod = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy))));
		// cards seen edge-on read as paper slivers: they wear away to their densest leaves and are gone (no dots, so a
		// crown at rest has clean edges)
		vec3 gn = normalize(cross(dFdx(VERTEX), dFdy(VERTEX))); float flat_on = IN_SHADOW_PASS ? 1.0 : smoothstep(0.08, 0.30, abs(dot(gn, VIEW)));

#ifndef SOLID
		if (tx.a * (1.0 + lod * 0.28) < mix(1.3, 0.5, flat_on)) discard;
#endif

		c *= tx.rgb * 1.25 * mix(vec3(1.0), vec3(1.24, 1.21, 1.02), front);
	} else if (UV2.x < 0.0) {
		vec3 p = op * vec3(1.0, max(UV2.y, 0.05), 1.0) * 0.42; vec3 w = on * on; w /= (w.x + w.y + w.z + 0.001); w = max(w - 0.03, vec3(0.0)); w /= (w.x + w.y + w.z + 0.001);
		vec3 g = vec3(0.0);     // most walls face one way only: one look instead of three
		if (w.x > 0.0) g += texture(paint_tex, p.zy).rgb * w.x; if (w.y > 0.0) g += texture(paint_tex, p.xz).rgb * w.y; if (w.z > 0.0) g += texture(paint_tex, p.xy + 0.37).rgb * w.z;
		c *= 1.0 + (g - 0.5) * (-UV2.x) * 2.0;
	} else if (UV2.y > 0.5) {
		// flower petals: every patch takes one colour, white most often
		float h = hash12(floor(origin.xz * 7.0));
		c *= h < 0.55 ? vec3(1.0) : (h < 0.8 ? vec3(1.0, 0.82, 0.18) : (h < 0.9 ? vec3(1.0, 0.62, 0.74) : vec3(0.74, 0.62, 1.0)));
	} else if (UV2.y < -0.5) {
		// sand drifts on desert rocks, snow caps on northern ones, green moss in the vale
		vec4 g = texture(ground_tex, (wv.xz + 1600.0) / 3202.0 + 0.5 / 1601.0);
		if (g.a > 0.5) { g.rgb *= mix(1.0, 0.84, smoothstep(0.50, 0.88, max(g.r, max(g.g, g.b)))); c = g.rgb * clamp(dot(c, vec3(0.3, 0.55, 0.15)) / 0.44, 0.55, 1.3); }
	}

#if !defined(SOLID) && !defined(FAR)
	if (fresh < 0.999 && fresh <= fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard;
	float near = smoothstep(0.0, 1.0, (length(q) - clamp(length(ax) * 0.42, 1.6, 6.5)) / 2.2);
	// what lies below the lens hides nothing: leave bushes and flowers whole
	near = max(near, smoothstep(0.2, 1.4, CAMERA_POSITION_WORLD.y - wv.y));
	if (near < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard;
	if (t < 0.86) { float off = length(q - ax * clamp(t, 0.0, 1.0)); float keep = max(smoothstep(0.45, 1.65, off), smoothstep(0.62, 0.86, t)); keep = max(keep, (1.0 - smoothstep(0.60, 0.85, wv.y - origin.y)) * (1.0 - smoothstep(1.2, 1.6, wv.y - player_pos.y)));     // nothing below the knee hides anyone: no dots in the low grass
	vec2 p = mod(floor(FRAGCOORD.xy), 4.0); if (keep < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard; }
	if (foe_size > 0.0) {
		vec3 ay = foe_pos - CAMERA_POSITION_WORLD; float u = dot(q, ay) / max(dot(ay, ay), 0.01);
		if (u < 0.9) {
			// the dots thicken over a good metre towards the line of sight, and over as much in height: no edge to see
			float off = length(q - ay * clamp(u, 0.0, 1.0));
			float thin = (1.0 - smoothstep(foe_size * 0.5, foe_size * 1.1 + 1.4, off)) * (1.0 - smoothstep(0.70, 0.9, u)) * smoothstep(-1.8, -0.4, wv.y - CAMERA_POSITION_WORLD.y);
			if (1.0 - thin * 0.82 < fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))))) discard;
		}
	}
#endif
#ifdef ROOM
	if (glow > 0.31 && glow < 0.345) c *= mix(vec3(1.0), vec3(0.13, 0.20, 0.42), night);
#endif
	c = calm(c); c = (OUTPUT_IS_SRGB ? c : pow(c, vec3(2.2))) * tint.rgb; ALBEDO = c; EMISSION = c * glow * glow_mul * mix(1.0, glow_far, smoothstep(50.0, 190.0, length(wv - CAMERA_POSITION_WORLD))); ROUGHNESS = 1.0;
}
// leaves let some sun through their neighbours, or crowns turn into noise (the sun only: a lamp must keep
// its falloff, or one campfire paints every card of a tile orange and far crowns glow lime)
void light() { toon_light(NORMAL, LIGHT, VIEW, LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, 1.0, card * 0.5) * cloud : ATTENUATION, LIGHT_COLOR, ALBEDO, LIGHT_IS_DIRECTIONAL, 0.5, DIFFUSE_LIGHT, SPECULAR_LIGHT); }
