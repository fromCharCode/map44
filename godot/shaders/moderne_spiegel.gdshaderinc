// Gemeinsames der modernen Glasfassaden: was sich in den Scheiben spiegelt und kantenglatte Streifen.
// Der Himmel kommt aus der Umgebung, darunter steht ein vereinfachtes Gegenüber. Abstand und Traufhöhe je Himmelsrichtung setzt
// scripts/moderne.gd (Süd, West, Nord, Ost), denn der Altmarkt ist hundert Meter weit, die Schloßstraße keine zwanzig.
uniform vec4 gegen_weg = vec4(105.0, 19.0, 17.0, 15.0);
uniform vec4 gegen_hoch = vec4(24.0, 20.0, 18.0, 17.0);
uniform vec4 gegen_park = vec4(0.0);                  // 1: gegenüber stehen Parkbäume statt Häusern
uniform float gegen_boden = 0.0;                      // Pflasterhöhe vor dem Bauwerk über BASE_HEIGHT

float mh11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

float mh21(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// Anteil des Bildpunkts (Mitte x, Breite f), den der Streifen a..b bedeckt: schmaler als ein Bildpunkt wird er blasser, ohne zu flimmern
float streif(float x, float f, float a, float b) {
	f = max(f, 0.0005);
	return clamp((min(x + 0.5 * f, b) - max(x - 0.5 * f, a)) / f, 0.0, 1.0);
}

// dasselbe für Streifen der Breite b, die sich alle p Meter um die Null wiederholen
float gitter_summe(float x, float p, float b) {
	float q = x / p + 0.5;
	return floor(q) * b + clamp((fract(q) - 0.5) * p + 0.5 * b, 0.0, b);
}

float gitter(float x, float f, float p, float b) {
	f = max(f, 0.0005);
	float s = clamp((gitter_summe(x + 0.5 * f, p, b) - gitter_summe(x - 0.5 * f, p, b)) / f, 0.0, 1.0);
	// Unter zwei Bildpunkten je Teilung schwebt der Rest des Musters gegen das Pixelraster (Moiré), dort zählt nur noch der Mittelwert
	return mix(s, clamp(b / p, 0.0, 1.0), smoothstep(0.24, 0.50, f / p));
}

float mwelle(float x) {
	float i = floor(x);
	float q = fract(x);
	return mix(mh11(i + 0.5), mh11(i + 1.5), q * q * (3.0 - 2.0 * q));
}

float mfleck(vec2 p) {
	vec2 i = floor(p);
	vec2 q = fract(p);
	q = q * q * (3.0 - 2.0 * q);
	return mix(mix(mh21(i), mh21(i + vec2(1.0, 0.0)), q.x), mix(mh21(i + vec2(0.0, 1.0)), mh21(i + vec2(1.0)), q.x), q.y);
}

// Häuser gegenüber: rgb Leuchtdichte, a Deckung über dem Himmel
vec4 gegenueber(vec3 w, vec3 n, vec3 t, vec3 r, int seite, float tag, float belegt) {
	float weg = gegen_weg[seite];
	float rz = max(dot(r, n), 0.03);
	float l = weg / rz;
	vec2 p = vec2(dot(w, t) + dot(r, t) * l, w.y - gegen_boden + r.y * l);
	float f = max(l * 0.0016, 0.02);                    // ungefähre Größe eines Bildpunkts am Gegenüber
	if (gegen_park[seite] > 0.5) {
		// Baumsaum: Kronen verschiedener Höhe mit Lichtflecken, davor Rasen
		float krone = gegen_hoch[seite] * (0.62 + 0.34 * mwelle(p.x / 8.5 + 3.0) + 0.10 * mwelle(p.x / 2.1) + 0.05 * mwelle(p.x / 0.7));
		float dicht = 1.0 - smoothstep(krone - 0.6 - f, krone + 0.2 + f, p.y);
		dicht *= 1.0 - smoothstep(weg * 6.0, weg * 14.0, l);
		float fl = mix(mfleck(p / 1.9) * 0.6 + mfleck(p / 0.6) * 0.4, 0.5, smoothstep(0.2, 1.2, f));
		vec3 laub = mix(vec3(0.016, 0.026, 0.009), vec3(0.075, 0.115, 0.032), fl) * mix(0.55, 1.15, clamp(p.y / krone, 0.0, 1.0));
		laub = mix(vec3(0.055, 0.095, 0.022), laub, smoothstep(-f, 1.5 + f, p.y));
		return vec4(laub * 0.62 * tag + vec3(0.004, 0.005, 0.004) * (1.0 - tag), dicht);
	}
	float haus = floor(p.x / 21.0);
	float h = mh11(haus + float(seite) * 17.0 + 7.0);
	float dach = gegen_hoch[seite] * mix(0.84, 1.12, h);
	float da = 1.0 - smoothstep(dach - f, dach + f, p.y);
	da *= 1.0 - smoothstep(weg * 6.0, weg * 14.0, l);     // weit am Rand liegt nur noch Himmel über der Straße
	vec3 putz = mix(vec3(0.46, 0.40, 0.30), vec3(0.36, 0.34, 0.31), mh11(h * 31.0));
	putz *= mix(0.80, 1.05, mh11(h * 77.0));
	vec2 q = vec2(p.x, p.y - 1.2) / vec2(2.9, 3.4);
	vec2 e = vec2(gitter(p.x, f, 2.9, 1.25), gitter(p.y - 1.2 - 1.7, f, 3.4, 1.75));
	float fe = e.x * e.y * step(p.y, dach - 1.2);
	vec3 oc = mix(putz, vec3(0.045, 0.052, 0.058), fe * 0.85);
	oc = mix(oc, vec3(0.20, 0.085, 0.055), smoothstep(dach - 3.4 - f, dach - 3.4 + f, p.y));       // Ziegeldach
	oc = mix(vec3(0.20, 0.195, 0.185), oc, smoothstep(-f, f, p.y));
	float an = step(1.0 - belegt, mh21(floor(q + vec2(0.5, 0.0)) + haus * 3.0)) * fe * step(0.0, p.y);
	vec3 licht = vec3(1.0, 0.70, 0.42) * an * 0.34 + vec3(0.012, 0.010, 0.008);
	return vec4(oc * 0.42 * tag + licht * (1.0 - tag), da);
}
