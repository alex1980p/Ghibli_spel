// Lövskugga med solkatter på marken under ett träd. Ligger som en rektangel på
// marken (under träd, buskar och spelaren) och multipliceras på vägen/vägrenen.
shader_type canvas_item;
render_mode blend_mul, unshaded;
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/cloud_shadow.gdshaderinc"
#include "res://shaders/dapple.gdshaderinc"

uniform float tree_x = 0.0;        // kronans mitt i världen
uniform float ground_y = 860.0;

varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	// Mjuk ellips med en ojämn, lövig kant.
	vec2 d = (UV - 0.5) * 2.0;
	float edge = 0.18 * (cs_noise(world / vec2(46.0, 18.0)) - 0.5);
	float mask = 1.0 - smoothstep(0.45, 1.0, length(d) + edge);
	// Marken ses snett: solkatterna blir tillplattade ovaler.
	float spots = dapple_spots(vec2(world.x, world.y * 2.6), tree_x);
	float sun = dapple_sun(world.x, ground_y);
	COLOR = vec4(apply_dapple(vec3(1.0), mask, spots, sun), 1.0);
}
