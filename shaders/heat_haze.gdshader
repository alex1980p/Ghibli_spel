// Värmedallring: varm luft som stiger från asfalten får det bakom att darra.
// Ett skärmfast band strax ovanför vägbanan; svagare när ett moln skuggar vägen.
shader_type canvas_item;
render_mode unshaded;
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/cloud_shadow.gdshaderinc"

global uniform float camera_left;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float y0 = 770.0;       // bandets överkant (skärm-y)
uniform float y_peak = 838.0;   // starkast precis vid vägkanten
uniform float y1 = 900.0;
uniform float amplitude_px = 2.4;
uniform float rise_speed = 1.6;

void fragment() {
	vec2 px = SCREEN_UV / SCREEN_PIXEL_SIZE;
	float wx = px.x + camera_left;
	float w = smoothstep(y0, y_peak, px.y) * (1.0 - smoothstep(y_peak, y1, px.y));
	float sun = 1.0 - clamp(cloud_shadow(vec2(wx, 905.0), 70.0) * 1.2, 0.0, 1.0);
	// Smala, stigande slingor (högre frekvens i x än i y).
	float t = TIME * rise_speed;
	vec2 q = vec2(wx / 14.0, px.y / 7.0 + t);
	float n = cs_noise(q) - 0.5 + 0.5 * (cs_noise(q * 2.1 + vec2(3.3, t * 0.7)) - 0.5);
	float m = cs_noise(vec2(wx / 9.0 + 7.0, px.y / 5.0 + t * 1.3)) - 0.5;
	vec2 off = vec2(n, m * 0.6) * amplitude_px * w * mix(0.25, 1.0, sun);
	COLOR = vec4(texture(screen_tex, SCREEN_UV + off * SCREEN_PIXEL_SIZE).rgb, 1.0);
}
