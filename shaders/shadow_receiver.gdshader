// För objekt som står på marken (busskur, automat, spelaren): tar emot samma
// molnskuggor som marken under dem. Skuggan bestäms av markpunkten (ground_y),
// så hela objektet hamnar i skugga samtidigt som marken där det står.
shader_type canvas_item;
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/cloud_shadow.gdshaderinc"
#include "res://shaders/dapple.gdshaderinc"

uniform float shadow_amount = 1.0;
uniform float shadow_drift = 70.0;
uniform float ground_y = 905.0;
// COLOR innehåller redan texturen, så texture * COLOR ger en mörkare, mättad bild.
// Kapitel 1 är inställt efter det (deepen = 1); byns bilder visas som de är målade (0).
uniform float deepen : hint_range(0.0, 1.0) = 1.0;
// Lövskugga från närmaste träd (0 i half_w = inget träd). Sätts av player_fx.gd.
uniform float dapple_x = 0.0;
uniform float dapple_half_w = 0.0;
// Markis som bågnar (awning.gd): området dip_y0–dip_y1 (UV.y) trycks ner runt dip_x (UV.x).
uniform float dip_px = 0.0;
uniform float dip_x = 0.5;
uniform float dip_y0 = 0.0;
uniform float dip_y1 = 0.0;

varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	vec2 uv = UV;
	if (abs(dip_px) > 0.05) {
		float k = (UV.x - dip_x) / 0.13;
		uv.y -= dip_px * TEXTURE_PIXEL_SIZE.y * exp(-k * k) * smoothstep(dip_y0, dip_y0 + 0.05, UV.y) * (1.0 - smoothstep(dip_y1, dip_y1 + 0.05, UV.y));
	}
	vec4 c = texture(TEXTURE, uv);
	c = mix(c, c * COLOR, deepen);
	c.rgb = apply_cloud_shadow(c.rgb, cloud_shadow(vec2(world.x, ground_y), shadow_drift) * shadow_amount);
	if (dapple_half_w > 0.0) {
		float mask = 1.0 - smoothstep(0.55, 1.0, abs(world.x - dapple_x) / dapple_half_w);
		c.rgb = apply_dapple(c.rgb, mask, dapple_spots(world, dapple_x), dapple_sun(world.x, ground_y));
	}
	COLOR = c;
}
