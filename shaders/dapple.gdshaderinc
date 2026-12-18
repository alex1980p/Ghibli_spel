// Solkatter: solljus som silar genom lövverket och rör sig när kronan gungar i vinden.
// Kräver wind.gdshaderinc och cloud_shadow.gdshaderinc (cs_noise).

// 0 = lövskugga, 1 = solkatt. p i världspixlar; tree_x = kronans mitt (samma by som kronan).
float dapple_spots(vec2 p, float tree_x) {
	float g = wind_gust(tree_x);
	float fl = wind_flutter(tree_x, 0.8);
	// Kronan böjs ~18 px i byarna; ljusfläckarna förskjuts lika mycket och fladdrar.
	vec2 q = (p + vec2(-g * 18.0 - fl * 4.0, 0.0)) / 24.0;
	float n = 0.62 * cs_noise(q) + 0.38 * cs_noise(q * 2.3 + vec2(5.1, 1.7) + vec2(fl * 0.25, 0.0));
	return smoothstep(0.60, 0.68, n);
}

// Hur mycket direkt sol som når fram (molnskugga släcker solkatterna).
float dapple_sun(float world_x, float ground_y) {
	return 1.0 - clamp(cloud_shadow(vec2(world_x, ground_y), 70.0) * 1.3, 0.0, 1.0);
}

const vec3 DAPPLE_SHADE = vec3(0.36, 0.44, 0.64);   // sval lövskugga (himlens ljus)
const vec3 DAPPLE_SPOT = vec3(1.10, 1.04, 0.92);    // varm solkatt

// Lövskugga med solkatter. mask = 0..1 hur långt in under kronan.
vec3 apply_dapple(vec3 c, float mask, float spots, float sun) {
	vec3 shade = mix(vec3(1.0), DAPPLE_SHADE, mask * mix(0.45, 1.0, sun));
	return c * mix(shade, DAPPLE_SPOT, spots * mask * sun);
}
