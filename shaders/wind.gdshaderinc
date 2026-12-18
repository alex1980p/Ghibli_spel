// Gemensam vind för hela scenen. main.gd driver wind_time och wind_strength
// (globala shader-parametrar) och räknar ut samma byar i GDScript för pollen,
// så att allt som rör sig gör det i takt.
global uniform float wind_time;
global uniform float wind_strength;

// Vindbyar som sveper från vänster till höger (~550 px/s). 0 = stilla, ~1 = kraftig by.
float wind_gust(float world_x) {
	float t = wind_time - world_x / 550.0;
	float g = 0.55 * sin(t * 0.42) + 0.30 * sin(t * 1.07 + 1.7) + 0.15 * sin(t * 2.61 + 0.4);
	g = smoothstep(-0.35, 0.95, g);
	return wind_strength * (0.3 + 0.7 * g);
}

// Snabbt, oregelbundet fladder ovanpå byn (blad, strån).
float wind_flutter(float world_x, float speed) {
	return 0.6 * sin(world_x * 0.043 + wind_time * 2.7 * speed)
		+ 0.4 * sin(world_x * 0.117 - wind_time * 4.1 * speed + 1.3);
}
