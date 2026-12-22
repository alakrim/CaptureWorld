// Where the heather lies on the storm heights: soft patches with a broken edge. The ground is painted by it
// (terrain.gdshader) and the tufts stand on it (grass.gdshader), so both must read it the same way.
float heather_at(vec2 xz, sampler2D nz) {
	float n = textureLod(nz, xz * 0.043 + 0.6, 0.0).r + (textureLod(nz, xz * 0.21 + 0.3, 0.0).r - 0.5) * 0.34;
	return smoothstep(0.48, 0.64, n);
}
