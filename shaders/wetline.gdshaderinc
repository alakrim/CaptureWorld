// Where stone or a steep bank stands in the lakes and the sea: a dark wet band above the water and a thin line of
// foam that rides the same swell as water.gdshader, so a steep shore does not simply stop.
vec3 wet_line(vec3 c, vec3 p, float rag, float t, float k, out float foam) {
	float h = p.y - (sin(t * 0.9 + p.x * 0.12) + cos(t * 0.7 + p.z * 0.1)) * 0.05;
	float here = k * step(-4.0, p.y);
	c *= mix(vec3(1.0), vec3(0.50, 0.52, 0.56), smoothstep(0.85, 0.55, h + (rag - 0.5) * 0.7) * here);
	float lip = 0.09 + (rag - 0.5) * 0.10 + sin(t * 1.6 + (p.x + p.z) * 0.9) * 0.025;
	foam = (1.0 - smoothstep(0.035, 0.075, abs(h - lip))) * here;
	return mix(c, vec3(0.90, 0.95, 0.96), foam * 0.9);
}
