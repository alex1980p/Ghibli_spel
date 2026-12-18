// Djupkänsla för målade parallaxlager.
// - Luftperspektiv: tonar lagret mot himlens dis (starkare upptill i lagret).
// - Närzon: en nedre del av lagret kan röra sig snabbare än resten, med mjuk
//   övergång, så att t.ex. risfältets närmaste rader följer vägen bättre och
//   lagret inte glider som en stel skiva. main.gd sätter near_shift varje bild.
shader_type canvas_item;
#include "res://shaders/wind.gdshaderinc"
#include "res://shaders/cloud_shadow.gdshaderinc"

uniform vec3 haze_color : source_color = vec3(0.80, 0.88, 0.97);
uniform float haze_top : hint_range(0.0, 1.0) = 0.0;     // dis vid lagrets översta motivrad
uniform float haze_bottom : hint_range(0.0, 1.0) = 0.0;  // dis vid lagrets nedersta rad
uniform float haze_y0 = 0.0;   // UV.y där motivet börjar (för disgradienten)
uniform float haze_y1 = 1.0;   // UV.y där disgradienten slutar
uniform float desaturate : hint_range(0.0, 1.0) = 0.0;

uniform float near_y0 = 2.0;   // UV.y där närzonen börjar tona in (2 = av)
uniform float near_y1 = 2.0;   // UV.y där närzonen är helt aktiv
uniform float near_shift = 0.0; // extra förskjutning i UV-x för närzonen

// Mjuk undersida (för moln): alfa tonas ut från fade_y0 till fade_y1 (UV.y),
// med lite variation i sidled så att kanten blir luftig i stället för rak.
uniform float fade_y0 = 2.0;   // 2 = av
uniform float fade_y1 = 2.0;
uniform float fade_wobble = 0.06;

// Vind: gräs/plantor i lagret böjs (sway_px vid sway_top, 0 vid sway_base, i UV.y)
// och ett ljust skimmer sveper över när byarna vänder bladen (sheen).
uniform float sway_px = 0.0;
uniform float sway_base = 1.0;
uniform float sway_top = 0.0;
uniform float sheen = 0.0;

// Molnskuggor på lagret (0 = av) och hur fort de glider i lagrets koordinater.
uniform float shadow_amount = 0.0;
uniform float shadow_drift = 60.0;

varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

float wobble(float x) {
	return 0.5 * sin(x * 23.0) + 0.3 * sin(x * 57.0 + 1.7) + 0.2 * sin(x * 131.0 + 4.1);
}

void fragment() {
	// Fragmentets x i världen (varyingen interpoleras per pixel), så att byarna sveper över lagret.
	float wx = world.x;
	float g = (sway_px > 0.0 || sheen > 0.0) ? wind_gust(wx) : 0.0;
	vec2 uv = UV;
	if (sway_px > 0.0) {
		float hh = clamp((sway_base - UV.y) / max(sway_base - sway_top, 1e-4), 0.0, 1.0);
		float fl = wind_flutter(wx, 1.0);
		uv.x = fract(uv.x - g * (0.7 + 0.5 * fl) * sway_px * hh * hh * TEXTURE_PIXEL_SIZE.x);
	}
	vec4 c = texture(TEXTURE, uv);
	if (near_y0 < 1.5) {
		float w = smoothstep(near_y0, near_y1, UV.y);
		if (w > 0.0) {
			vec4 n = texture(TEXTURE, vec2(fract(uv.x + near_shift), uv.y));
			c = mix(c, n, w);
		}
	}
	float t = clamp((UV.y - haze_y0) / max(haze_y1 - haze_y0, 1e-4), 0.0, 1.0);
	float h = mix(haze_top, haze_bottom, t);
	if (shadow_amount > 0.0) {
		c.rgb = apply_cloud_shadow(c.rgb, cloud_shadow(world, shadow_drift) * shadow_amount);
	}
	float l = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	c.rgb = mix(c.rgb, vec3(l), desaturate);
	c.rgb = mix(c.rgb, haze_color, h);
	if (sheen > 0.0) {
		// Långa ljusa vågor som rör sig med vinden (bladen vänds och glänser).
		float wave = 0.5 + 0.5 * sin(wx * 0.0055 - wind_time * 1.5 + sin(wx * 0.0019) * 2.0);
		c.rgb *= 1.0 + sheen * g * wave * wave * wave;
	}
	if (fade_y0 < 1.5) {
		float y = UV.y + wobble(UV.x) * fade_wobble;
		float f = smoothstep(fade_y0, fade_y1, y);
		c.a *= 1.0 - f * f * (3.0 - 2.0 * f) * 0.98;
		// Den upplösta delen tar mer av diset, som en ångande molnbas.
		c.rgb = mix(c.rgb, haze_color, f * 0.35);
	}
	COLOR = c;
}
