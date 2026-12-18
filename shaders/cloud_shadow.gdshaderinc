// Molnskuggor: mjuka fläckar som glider över landskapet åt samma håll som vinden.
// Kräver wind.gdshaderinc (wind_time). Styrkan sätts globalt (cloud_shadow_strength).
global uniform float cloud_shadow_strength;

float cs_hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float cs_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(cs_hash(i), cs_hash(i + vec2(1.0, 0.0)), u.x),
		mix(cs_hash(i + vec2(0.0, 1.0)), cs_hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

// 0 = sol, 1 = full skugga. pos i lagrets koordinater, drift = px/s åt höger.
float cloud_shadow(vec2 pos, float drift) {
	vec2 p = vec2((pos.x - wind_time * drift) / 1100.0, pos.y / 420.0);
	float n = 0.6 * cs_noise(p) + 0.3 * cs_noise(p * 2.1 + 3.7) + 0.1 * cs_noise(p * 4.3 + 9.1);
	return smoothstep(0.50, 0.70, n) * cloud_shadow_strength;
}

// Skuggan är sval och blåaktig (himlens ljus), inte grå.
vec3 apply_cloud_shadow(vec3 c, float s) {
	return mix(c, c * vec3(0.72, 0.79, 0.93), s);
}
