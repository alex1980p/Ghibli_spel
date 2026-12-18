// Ett dammigt ljusschakt (t.ex. sol som faller in i busskuren).
// Används på en Polygon2D vars UV går 0..1 tvärs över (x) och längs (y) schaktet.
shader_type canvas_item;
render_mode blend_add, unshaded;

uniform vec4 shaft_color : source_color = vec4(1.0, 0.86, 0.6, 1.0);
uniform float intensity : hint_range(0.0, 1.0) = 0.42;
uniform float speed = 0.15;

float hash(float n) { return fract(sin(n) * 43758.5453); }
float noise1(float x) {
	float i = floor(x);
	float f = fract(x);
	return mix(hash(i), hash(i + 1.0), f * f * (3.0 - 2.0 * f));
}

void fragment() {
	float across = smoothstep(0.0, 0.25, UV.x) * smoothstep(1.0, 0.75, UV.x);
	float along = smoothstep(0.0, 0.15, UV.y) * smoothstep(1.0, 0.55, UV.y);
	// Stråk i längdriktningen som sakta glider (damm som virvlar i ljuset).
	float streaks = 0.6 + 0.4 * noise1(UV.x * 14.0 + TIME * speed)
		* (0.7 + 0.3 * noise1(UV.x * 31.0 - TIME * speed * 1.7));
	float flicker = 0.9 + 0.1 * sin(TIME * 0.8);
	COLOR = vec4(shaft_color.rgb * across * along * streaks * intensity * flicker, 1.0);
}
