// Träd och buskar som vajar i den gemensamma vinden.
// Basen står still, toppen böjs mest (kurvan bend_curve), och bladverket
// fladdrar lätt ovanpå. Spriten görs lite större (margin_px) så att de böjda
// delarna inte klipps vid bildkanten. Fungerar även med flip_h.
shader_type canvas_item;
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/cloud_shadow.gdshaderinc"

uniform float bend_px = 12.0;     // böjning i toppen vid full by (texturpixlar)
uniform float flutter_px = 3.0;   // bladfladder (texturpixlar)
uniform float flutter_speed = 1.0;
uniform float bend_curve = 1.8;   // >1: stammen står stadigt, kronan rör sig
uniform float margin_px = 24.0;
uniform float shadow_amount = 1.0;
uniform float shadow_drift = 70.0;
uniform float ground_y = 800.0;  // skuggan följer marken där växten står
// Sätts av player_fx.gd (per växt) när spelaren knuffar till eller landar i den.
uniform float push_px = 0.0;     // extra böjning i sidled (texturpixlar i toppen)
uniform float squash_px = 0.0;   // toppen trycks ner (texturpixlar)

varying float world_x;
varying float flip_sign;

void vertex() {
	vec2 size = 1.0 / TEXTURE_PIXEL_SIZE;
	bool right = VERTEX.x > size.x * 0.5;
	// Speglad sprite: UV.x går åt andra hållet.
	flip_sign = (right == (UV.x > 0.5)) ? 1.0 : -1.0;
	VERTEX.x += (right ? 1.0 : -1.0) * margin_px;
	UV.x += (UV.x - 0.5) * 2.0 * margin_px / size.x;
	VERTEX.y -= (1.0 - UV.y) * margin_px;
	UV.y -= (1.0 - UV.y) * margin_px / size.y;
	world_x = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).x;
}

void fragment() {
	float h = pow(clamp(1.0 - UV.y, 0.0, 1.0), bend_curve);
	float g = wind_gust(world_x);
	float fl = wind_flutter(world_x + UV.y * 300.0, flutter_speed);
	float d = (g * bend_px + g * fl * flutter_px + push_px) * h;
	vec2 uv = UV;
	uv.x -= d * TEXTURE_PIXEL_SIZE.x * flip_sign;
	uv.y -= squash_px * h * TEXTURE_PIXEL_SIZE.y;
	// Små lokala bladrörelser: olika för olika höjd i kronan.
	uv.y += sin(UV.x * 40.0 + wind_time * 3.3 * flutter_speed) * flutter_px * 0.3 * g * h * TEXTURE_PIXEL_SIZE.y;
	if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
		COLOR = vec4(0.0);
	} else {
		vec4 c = texture(TEXTURE, uv);
		c.rgb = apply_cloud_shadow(c.rgb, cloud_shadow(vec2(world_x, ground_y), shadow_drift) * shadow_amount);
		COLOR = c;
	}
}
