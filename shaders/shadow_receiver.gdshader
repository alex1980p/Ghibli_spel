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
// Lövskugga från närmaste träd (0 i half_w = inget träd). Sätts av player_fx.gd.
uniform float dapple_x = 0.0;
uniform float dapple_half_w = 0.0;

varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV) * COLOR;
	c.rgb = apply_cloud_shadow(c.rgb, cloud_shadow(vec2(world.x, ground_y), shadow_drift) * shadow_amount);
	if (dapple_half_w > 0.0) {
		float mask = 1.0 - smoothstep(0.55, 1.0, abs(world.x - dapple_x) / dapple_half_w);
		c.rgb = apply_dapple(c.rgb, mask, dapple_spots(world, dapple_x), dapple_sun(world.x, ground_y));
	}
	COLOR = c;
}
