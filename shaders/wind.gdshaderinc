// One wind over the whole land: a direction that turns slowly through the day and gust fronts that travel along it.
// src/world/wind.gd holds the same formula for everything the processor moves; change both together.
global uniform float wind;        // strength: 1 on a fair day, up to 2.4 in a storm
global uniform vec2 wind_dir;
global uniform vec2 wind_off;     // how far the fronts have travelled, along and across the wind
global uniform vec2 cloud_off;    // how far the cloud shadows have sailed, in tiles of the noise they are cut from
// 0 between the gusts, up to 1 inside one
float wind_gust(vec2 xz) {
	float a = dot(xz, wind_dir) - wind_off.x; float c = dot(xz, vec2(-wind_dir.y, wind_dir.x)) - wind_off.y;
	float g = 0.5 + 0.5 * sin(a * 0.1099557 + sin(c * 0.0439823) * 2.2);
	float h = 0.5 + 0.5 * sin(a * 0.0471239 + c * 0.0219911 + 1.7);
	return g * g * (0.35 + 0.65 * h);
}
// the face of a gust, where grass and leaves turn their pale side up: a band one can watch crossing
float wind_front(float gust) { return smoothstep(0.22, 0.70, gust); }
