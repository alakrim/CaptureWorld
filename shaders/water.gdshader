shader_type spatial;
render_mode specular_disabled, shadows_disabled, cull_disabled;
#include "res://shaders/wind.gdshaderinc"
uniform sampler2D height_tex : filter_nearest, repeat_disable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec4 shallow : source_color = vec4(0.42, 0.85, 0.85, 1.0);
uniform vec4 deep : source_color = vec4(0.10, 0.42, 0.68, 1.0);
uniform vec4 sky_col : source_color = vec4(0.75, 0.9, 1.0, 1.0);
uniform vec4 sky_top : source_color = vec4(0.2, 0.5, 0.9, 1.0);
uniform vec4 cloud_lit : source_color = vec4(1.0);
uniform vec4 cloud_dark : source_color = vec4(0.62, 0.74, 0.90, 1.0);
uniform vec4 sun_col : source_color = vec4(1.0, 0.95, 0.8, 1.0);
uniform vec3 sun_dir = vec3(0.4, 0.7, 0.3);
uniform float grey = 0.0;
uniform sampler2D cloud_tex : filter_linear_mipmap, repeat_enable;
uniform float murk = 0.0;
uniform float tint_depth = 5.5;   // the pools under the falls are the same water, shallower and stiller
uniform float shore = 0.42;
uniform float wave = 1.0;
uniform float soft = 0.0;   // pool banks: fade out instead of a ruled edge along the ground's facets
uniform vec3 cave;                // middle and reach of the Hollow Deep's water; 0 reach: none
uniform vec4 lamps[16];           // the lit things on its banks: x, z, size, colour
varying float level;
varying vec3 wp;
float hgt(ivec2 p) { vec2 c = texelFetch(height_tex, clamp(p, ivec2(0), ivec2(1600)), 0).rg; return (c.r * 255.0 + c.g * 65280.0) / 200.0 - 30.0; }
float ground(vec2 xz) { vec2 g = (xz + 1600.0) / 2.0; ivec2 i = ivec2(floor(g)); vec2 f = fract(g); return mix(mix(hgt(i), hgt(i + ivec2(1, 0)), f.x), mix(hgt(i + ivec2(0, 1)), hgt(i + ivec2(1, 1)), f.x), f.y); }
// The sea's mesh has a corner only every 43 m, far too few to carry this swell: the mesh lies still and the
// waterline alone rises and falls, pixel by pixel.
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; level = wp.y; }
// under the earth the water stands dead still and black, and carries the light of what grows beside it
vec3 deep_water(vec3 at, float depth, vec3 eye) {
	vec2 slow = vec2(texture(noise_tex, at.xz * 0.06 + TIME * 0.004).r, texture(noise_tex, at.zx * 0.055 - TIME * 0.003).r) - 0.5;
	vec3 c = mix(vec3(0.045, 0.13, 0.19), vec3(0.008, 0.012, 0.035), smoothstep(0.05, 1.7, depth));
	float graze = pow(1.0 - clamp(normalize(eye - at).y, 0.0, 1.0), 3.0); c = mix(c, vec3(0.09, 0.11, 0.24), graze * 0.7);
	vec2 away = normalize(at.xz - eye.xz);
	for (int i = 0; i < 16; i++) {
		vec4 l = lamps[i]; vec2 d = at.xz - l.xy; if (l.z <= 0.0 || dot(d, d) > 900.0) continue;
		// a light's likeness is a long wavering stroke that runs from its foot towards the eye
		float along = dot(d, away) + l.z * 1.6, across = dot(d, vec2(-away.y, away.x)) + slow.x * 1.4 + sin(along * 2.3 + TIME * 0.6) * 0.12;
		float q = length(vec2(along / (l.z * 2.8), across / (l.z * 0.30))); float broken = 0.65 + 0.35 * step(0.0, sin(along * 3.1 + slow.y * 9.0));
		vec3 hue = l.w < 0.5 ? vec3(0.28, 0.72, 1.0) : l.w < 1.5 ? vec3(0.68, 0.32, 0.98) : vec3(0.22, 0.82, 0.72);
		c += hue * ((1.0 - smoothstep(0.45, 1.0, q)) * 0.75 * broken + max(0.0, 1.0 - length(d) / (l.z * 2.6)) * 0.22);
	}
	// a thread of cold light where it laps the stone, and a few specks adrift
	c += vec3(0.10, 0.42, 0.46) * smoothstep(0.16, 0.02, depth + slow.y * 0.12) * 0.8;
	float speck = texture(noise_tex, at.xz * 0.71 + vec2(TIME * 0.006, 0.0)).r * texture(noise_tex, at.zx * 0.53 - vec2(TIME * 0.005, 0.0)).r;
	c += vec3(0.35, 0.8, 0.85) * smoothstep(0.55, 0.60, speck) * 0.6;
	return c;
}
void fragment() {
	float swell = (sin(TIME * 0.9 + wp.x * 0.12) + cos(TIME * 0.7 + wp.z * 0.1)) * 0.05 * wave * step(cave.z, distance(wp.xz, cave.xy)) - 0.04 * wave * step(cave.z, distance(wp.xz, cave.xy));
	float depth = level + swell - ground(wp.xz); if (depth < -0.12) discard;
	if (distance(wp.xz, cave.xy) < cave.z) { ALBEDO = vec3(0.0); EMISSION = deep_water(wp, depth, CAMERA_POSITION_WORLD); ALPHA = smoothstep(-0.10, 0.06, depth); ROUGHNESS = 1.0; }
	else {
	float n = texture(noise_tex, wp.xz * 0.03 + TIME * 0.012).r; float n2 = texture(noise_tex, wp.xz * 0.055 - TIME * 0.016).r;
	vec3 v = normalize(wp - CAMERA_POSITION_WORLD); float dist = distance(wp, CAMERA_POSITION_WORLD); float calm = smoothstep(4.0, 60.0, dist);
	vec3 wn = normalize(vec3((n - 0.5) * mix(0.42, 0.10, calm), 1.0, (n2 - 0.5) * mix(0.42, 0.10, calm))); vec3 r = reflect(v, wn); r.y = abs(r.y);
	// a gust strokes the water: a darker, finely broken patch that travels, sparking where the sun catches it
	float paw = wind_front(wind_gust(wp.xz + (vec2(n, n2) - 0.5) * 9.0)) * (1.0 - murk * 0.7) * (1.0 - smoothstep(150.0, 420.0, dist));
	float fine = texture(noise_tex, wp.xz * 0.21 - wind_dir * TIME * 0.11).r; float fine2 = texture(noise_tex, wp.zx * 0.19 + wind_dir * TIME * 0.09 + 0.4).r;
	wn = normalize(wn + vec3(fine - 0.5, 0.0, fine2 - 0.5) * paw * mix(0.75, 0.15, calm));
	float fres = 0.04 + 0.96 * pow(1.0 - clamp(-dot(v, wn), 0.0, 1.0), 4.0);
	// the same sky as above, mirrored: gradient, standing clouds and the path of the sun
	vec3 ref = mix(sky_col.rgb, sky_top.rgb, smoothstep(0.0, 0.55, r.y)); float az = atan(r.x, r.z) / 6.28318; float el = asin(clamp(r.y, 0.0, 1.0)); vec4 k = textureLod(cloud_tex, vec2(az * 3.0 + TIME * 0.0008, 1.0 - (el + 0.035) / 0.80), 1.0);     // a fixed level: the bearing jumps behind -z and would draw a seam
	ref = mix(ref, mix(cloud_dark.rgb, cloud_lit.rgb, smoothstep(0.10, 0.80, k.g)), k.r * (1.0 - grey * 0.75) * 0.85 * smoothstep(0.75, 0.65, el)); float sd = max(dot(r, sun_dir), 0.0);
	float glint = pow(sd, 24.0) * 0.30 + smoothstep(0.988, 0.9995, sd + (n - n2) * 0.012) * 0.75; glint *= 1.0 - grey;
	vec3 c = mix(shallow.rgb, deep.rgb, smoothstep(0.0, tint_depth, depth + (n - 0.5) * tint_depth * 0.3)); c = mix(c, vec3(0.22, 0.26, 0.12), murk * 0.75);
	float caust = smoothstep(0.045, 0.0, abs(n - n2)) * 0.5; c += caust * (1.0 - murk) * mix(0.28, 0.12, smoothstep(0.0, 5.0, depth));
	// clear over the sand at the very edge, then a band of bright turquoise before the blue
	float shal = smoothstep(tint_depth * 0.14, 0.0, depth + (n - 0.5) * 0.12) * (1.0 - murk); c = mix(c, vec3(0.62, 0.95, 0.84), shal * 0.7);
	float turq = smoothstep(0.02, 0.07 * tint_depth, depth + (n - 0.5) * 0.3) * smoothstep(0.62 * tint_depth, 0.20 * tint_depth, depth + (n2 - 0.5) * tint_depth * 0.25) * (1.0 - murk) * (1.0 - soft * 0.35); c = mix(c, vec3(0.12, 0.76, 0.74), turq * 0.66);
	// the reflected sky laid on in long level strokes, as a painter would: pale by day, gold when the sun is low
	vec2 sq = vec2(wp.x * 0.010 + wp.z * 0.004 + TIME * 0.0015, wp.z * 0.085 - wp.x * 0.030);
	float streak = smoothstep(0.53, 0.62, texture(noise_tex, sq).r + (fine - 0.5) * 0.10) * smoothstep(3.0, 18.0, dist) * (1.0 - murk * 0.4) * (1.0 - grey * 0.6) * smoothstep(0.1, 0.8, depth) * (0.35 + 0.65 * smoothstep(0.30, 0.55, fine2));
	vec3 stroke = mix(cloud_lit.rgb, sun_col.rgb, smoothstep(0.55, 0.25, sun_dir.y)); ref = mix(ref, stroke, streak * 0.5);
	// foam: a crisp white lip where water meets land, and behind it a broken line that rolls in
	float slope = fwidth(depth) / max(length(fwidth(wp.xz)), 0.002);     // on a flat strand the foam is a thin lip, not a sheet
	float reach = shore / 0.42 * clamp(slope / 0.22, 0.22, 1.4); float edge = depth + ((n2 - 0.5) * 0.30 + sin(TIME * 1.1 + n * 9.0) * 0.05) * reach;
	float roll = fract(TIME * 0.10 + n * 0.35); float line = smoothstep(0.12, 0.04, abs(edge / reach - mix(1.10, 0.20, roll))) * smoothstep(0.30, 0.48, fine) * sin(roll * 3.14159);
	float foam = max(smoothstep(0.16, 0.07, edge / reach), line * 0.85 * (1.0 - soft * 0.5)); c = mix(c, vec3(1.0), foam * 0.92 * (1.0 - murk * 0.75));
	// the fen wears a skin of duckweed along its margins
	float weed = murk * smoothstep(1.4, 0.1, depth) * smoothstep(0.52, 0.60, n + (fine - 0.5) * 0.35); c = mix(c, mix(vec3(0.30, 0.42, 0.10), vec3(0.50, 0.62, 0.18), step(0.55, fine2)), weed * step(0.42, fine + fine2 * 0.4));
	c *= mix(vec3(1.0), vec3(0.72, 0.82, 0.92), paw);
	glint += paw * (1.0 - grey) * smoothstep(0.72, 0.80, fine) * smoothstep(0.69, 0.77, fine2) * 0.6 * (1.0 - smoothstep(30.0, 90.0, dist));
	float m = clamp(fres * 0.92, 0.0, 0.9) * (1.0 - paw * 0.35) * (1.0 - foam * 0.8) * (1.0 - murk * 0.4) * (1.0 - shal * 0.7) * (1.0 - turq * 0.45) * (1.0 - weed * 0.8); ALBEDO = c * (1.0 - m); EMISSION = ref * m + sun_col.rgb * glint * (1.0 - foam) + stroke * streak * 0.12 * (1.0 - foam) + vec3(0.01, 0.10, 0.09) * turq * (1.0 - grey) * smoothstep(0.0, 0.5, sun_dir.y); ALPHA = clamp(mix(0.30, 0.94, smoothstep(0.0, 3.0, depth)) + turq * 0.32 + streak * 0.3 + foam * 0.7 + weed * 0.6 + m * 0.5 + glint, 0.0, 1.0) * mix(1.0, smoothstep(-0.02, 0.16, depth + (n - 0.5) * 0.3), soft); ROUGHNESS = 1.0;
	}
}
void light() { if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += 0.31831 * LIGHT_COLOR * 0.78; } else { DIFFUSE_LIGHT += 0.31831 * LIGHT_COLOR * ATTENUATION * 0.6; } }
