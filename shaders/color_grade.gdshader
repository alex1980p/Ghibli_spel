// Efterbehandling för sen eftermiddag (Ghibli/anime-filmkänsla):
// - varma högdagrar, blågröna skuggor (split toning)
// - mjuk S-kurva och lite högre mättnad
// - varmt solsken från låg sol snett uppe till vänster
// - vinjett och lätt filmkorn
shader_type canvas_item;
render_mode unshaded;

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec3 shadow_tint : source_color = vec3(0.10, 0.26, 0.40);
uniform vec3 highlight_tint : source_color = vec3(1.0, 0.80, 0.52);
uniform float split_strength : hint_range(0.0, 1.0) = 0.12;
uniform float contrast : hint_range(0.0, 1.0) = 0.03;
uniform float saturation = 0.98;
uniform vec2 sun_pos = vec2(-0.05, 0.12);       // i skärm-UV
uniform vec3 sun_color : source_color = vec3(1.0, 0.78, 0.48);
uniform float sun_strength : hint_range(0.0, 1.0) = 0.12;
uniform float vignette : hint_range(0.0, 1.0) = 0.10;
uniform float grain : hint_range(0.0, 0.2) = 0.025;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void fragment() {
	vec3 c = texture(screen_tex, SCREEN_UV).rgb;
	float lum = dot(c, vec3(0.299, 0.587, 0.114));

	// Split toning: skuggor mot blågrönt, högdagrar mot varmt guld.
	// Tonerna normaliseras till luminans 1 så att bara kulören skiftar, inte ljusstyrkan.
	const vec3 LW = vec3(0.299, 0.587, 0.114);
	vec3 st = shadow_tint / max(dot(shadow_tint, LW), 1e-3);
	vec3 ht = highlight_tint / max(dot(highlight_tint, LW), 1e-3);
	c = mix(c, c * st, pow(1.0 - lum, 2.0) * split_strength);
	c = mix(c, c * ht, pow(lum, 1.5) * split_strength);

	// Kontrast och mättnad.
	c = mix(c, c * c * (3.0 - 2.0 * c), contrast);
	float l2 = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(l2), c, saturation);

	// Varmt solsken som sprids från låg sol (additivt, mjukt).
	vec2 d = (SCREEN_UV - sun_pos) * vec2(1.78, 1.0);
	float glow = exp(-dot(d, d) * 1.6);
	c += sun_color * glow * sun_strength;

	// Vinjett.
	vec2 v = (SCREEN_UV - 0.5) * vec2(1.15, 1.0);
	c *= mix(1.0, smoothstep(0.95, 0.25, length(v)), vignette);

	// Filmkorn.
	c += (hash(SCREEN_UV * 1000.0 + fract(TIME) * 37.0) - 0.5) * grain;

	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
