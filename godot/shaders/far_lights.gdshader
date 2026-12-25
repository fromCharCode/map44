shader_type spatial;
// Ferne Straßenlaternen als Lichtpunkte: ein Punkt je Leuchte, ein Zeichenaufruf je Kachel (scripts/far_lights.gd).
// Undurchsichtig gezeichnet, damit sich die Punkte im Wasser spiegeln (die Spiegelung liest das fertige Bild der festen Körper).
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
global uniform float night;
uniform float strength = 13.0;        // Leuchtdichte der Leuchte, wie LampEmit in dressing.gd
uniform float area = 0.35;           // scheinbare Leuchtfläche samt Blendhof in m²
uniform float begin = 140.0;         // näher übernimmt das Modell der Leuchte
uniform float haze = 0.00022;
varying flat vec3 glow;

void vertex() {
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	float d = max(length(v.xyz), 1.0);
	float px = 2.0 / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y);           // Bogenmaß je Bildpunkt in der Bildmitte
	float want = 1.13 * sqrt(area) / (d * px);                              // Durchmesser der Leuchtfläche in Bildpunkten
	float size = clamp(want, 2.2, 5.0);
	// Kleiner als zwei Bildpunkte wird der Punkt nicht, dafür entsprechend dunkler
	float k = min(want * want / (size * size), 1.0) * exp(-d * haze);
	glow = COLOR.rgb * strength * night * k;
	POINT_SIZE = size;
	v.xyz *= 1.0 - 0.6 / d;                                                 // vor das eigene Gehäuse holen
	POSITION = PROJECTION_MATRIX * v;
	// Tags, zu nah oder schwächer als der Nachthimmel: ganz weglassen
	if (night < 0.05 || d < begin || max(glow.r, glow.g) < 0.035) {
		POSITION = vec4(2.0, 2.0, 2.0, 1.0);
	}
}

void fragment() {
	if (length(POINT_COORD - 0.5) > 0.5) {
		discard;
	}
	ALBEDO = glow;
}
