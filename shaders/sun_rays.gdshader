// Solstrålar från en låg sol snett uppe till vänster (sen eftermiddag).
// Strålarna faller diagonalt ned åt höger, bländas in additivt och rör sig
// mycket långsamt. De är starkast nära solen och tonas ut mot marken.
shader_type canvas_item;
render_mode blend_add, unshaded;

uniform vec4 ray_color : source_color = vec4(1.0, 0.84, 0.58, 1.0);
uniform float intensity : hint_range(0.0, 1.0) = 0.2;
uniform vec2 origin = vec2(-0.12, 0.05);   // solens position i UV
uniform float speed = 0.05;
uniform float ray_density = 26.0;

void fragment() {
	vec2 d = UV - origin;
	d.x *= 1.78;
	float a = atan(d.y, d.x);
	float r1 = sin(a * ray_density + TIME * speed * 5.0) * 0.5 + 0.5;
	float r2 = sin(a * ray_density * 0.57 - TIME * speed * 3.0 + 1.7) * 0.5 + 0.5;
	float r3 = sin(a * ray_density * 1.91 + TIME * speed * 2.0 + 4.1) * 0.5 + 0.5;
	float rays = pow(r1 * r2, 1.4) + 0.3 * pow(r3, 5.0);
	float dist = length(d);
	float dist_fade = smoothstep(2.2, 0.0, dist);
	float near_sun = exp(-dist * 2.5) * 0.6;    // mjukt sken runt solen
	float ground_fade = smoothstep(1.0, 0.35, UV.y);
	float pulse = 0.85 + 0.15 * sin(TIME * 0.35);
	vec3 col = ray_color.rgb * (rays * dist_fade + near_sun) * ground_fade * intensity * pulse;
	COLOR = vec4(col, 1.0);
}
