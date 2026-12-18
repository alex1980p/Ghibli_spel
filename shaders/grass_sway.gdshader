// Låter förgrundsgräset vaja i den gemensamma vinden. Bilden är en hel skärm
// stor, så rörelsen görs genom att förskjuta texturuppslaget: stråtopparna
// rör sig mest, och den del som går ut i skärmens nederkant står still.
// - Vindbyarna (wind_gust) böjer allt gräs åt höger när de sveper förbi.
// - Grupper av strån svajar i lite olika fas och takt, så det inte rör sig
//   som en enda skiva.
// - Ett snabbare fladder ovanpå ger liv även när det är nästan vindstilla.
shader_type canvas_item;
#include "res://shaders/wind.gdshaderinc"

uniform float tip_px = 26.0;      // hur långt topparna böjs i en full by (texturpixlar)
uniform float top_v = 0.405;      // UV.y där de högsta stråtopparna börjar
uniform float root_v = 0.815;     // UV.y vid skärmens nederkant (lagret ligger 200 px ner)
uniform float droop_px = 5.0;     // topparna sjunker lite när de böjs

varying float world_x;

void vertex() {
	world_x = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).x;
}

void fragment() {
	// 0 vid skärmens nederkant, 1 vid de högsta topparna; böjen ökar mot toppen.
	float h = clamp((root_v - UV.y) / (root_v - top_v), 0.0, 1.0);
	h = pow(h, 1.6);

	float g = wind_gust(world_x);
	// Fasvariation per grupp av strån (hela perioder per bild -> ingen skarv).
	float ph = 1.3 * sin(UV.x * TAU * 5.0) + 0.7 * sin(UV.x * TAU * 13.0 + 1.0);
	float sway = 0.50 * sin(wind_time * 1.3 + UV.x * TAU * 6.0 + ph)
		+ 0.25 * sin(wind_time * 2.9 + UV.x * TAU * 17.0 + ph * 1.7)
		+ 0.12 * sin(wind_time * 5.3 + UV.x * TAU * 41.0 + ph * 2.3);
	float bend = (g * 1.1 + sway * (0.35 + 0.8 * g)) * h;

	vec2 uv = UV;
	uv.x -= bend * tip_px * TEXTURE_PIXEL_SIZE.x;
	uv.y -= bend * bend * droop_px * TEXTURE_PIXEL_SIZE.y;
	uv.x = fract(uv.x);  // wrappa bara i x-led (bilden är sömlös horisontellt)
	COLOR = texture(TEXTURE, uv);
}
