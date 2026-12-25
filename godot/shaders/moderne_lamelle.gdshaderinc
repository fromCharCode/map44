// Gelochte Metalllamellen vor offenem Raum, gebaut für den Keil des Militärhistorischen Museums. Eine ganze Fassadenfläche ist eine
// einzige Scheibe: Jeder Bildpunkt rechnet aus, welchen Anteil Lamelle, umgekantete Flanken, Sprossen und Verbinder bedecken. Streifen
// von 40 cm mit Sprossen alle 6 cm flimmerten als Geometrie schon aus fünfzig Metern, der Anteil bleibt dagegen auf jede Entfernung ruhig.
//   UV.x quer in Metern, Lamellenmitten bei Vielfachen der Teilung; UV.y längs aufwärts, eine Stoßreihe läuft durch den Nullpunkt
// Die Außenseite zeichnet moderne_lamelle, die Innenseite vorher moderne_lamelle_innen, denn hinter der offenen Spitze steht immer die Gegenseite.

global uniform float wetness;

#include "res://shaders/moderne_spiegel.gdshaderinc"

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.56, 0.57, 0.58);          // linear
uniform float rau = 0.48;
uniform float metall = 0.22;                          // beschichtet: Fotos zeigen die Sonnenseite so hell wie den Sandstein, die Schattenseite matt
uniform float teilung = 0.395;                        // Abstand, Breite und Tiefe der Lamellen
uniform float breit = 0.29;
uniform float tief = 0.05;
uniform vec2 reihe = vec2(-0.1522, 2.264);            // Stoßreihen: Anstieg je Meter quer, Abstand längs
uniform float offen = 1.0;                            // 0: Blech ohne Sprossen
uniform float verbinder = 1.0;
uniform float sprosse = 0.062;                        // Abstand der Schlitze, Höhe eines Schlitzes, geschlossener Rand
uniform float schlitz = 0.023;
uniform float rand = 0.034;
uniform vec3 quer = vec3(1.0, 0.0, 0.0);              // Achsen der Lamellen im Modell
uniform vec3 laengs = vec3(0.0, 1.0, 0.0);

varying vec3 v_w;
varying vec3 v_n;
varying vec3 v_q;
varying vec3 v_r;

void vertex() {
	mat3 m = mat3(MODEL_MATRIX);
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize(m * NORMAL);
	v_q = normalize(m * quer);
	v_r = normalize(m * laengs);
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
	float aussen = dot(rd, n) < 0.0 ? 1.0 : -1.0;
	float c = max(abs(dot(rd, n)), 0.06);
	float q = UV.x;
	float r = UV.y;
	vec2 f = max(fwidth(UV), vec2(0.0004));

	// Auf dem Weg durch die Tiefe der Lamelle wandert der Blick zur Seite; trifft er dabei eine Flanke, ist die Lücke dort zu
	float dq = dot(rd, v_q) / c * tief * aussen;
	float s = gitter(q, f.x, teilung, breit);
	float sf = max(gitter(q + 0.5 * dq, f.x, teilung, min(breit + abs(dq), teilung)), s);
	float lam = floor(q / teilung + 0.5);
	float luecke = (floor(q / teilung) + 0.5) * teilung;
	float rj = r - reihe.x * lam * teilung;             // Höhe über dem Stoß der eigenen Lamelle
	float v = verbinder * (1.0 - s) * gitter(r - reihe.x * luecke, f.y, reihe.y, 0.11);

	// Schlitze zwischen den Sprossen und die Reihe kleiner Löcher in jeder Sprosse
	float weg = max(abs(dq) - rand, 0.0);
	float feld = breit - 2.0 * rand;
	float zu = 1.0 - gitter(rj, f.y, reihe.y, 0.09);    // am Stoß bleibt das Blech geschlossen
	float sl = offen * zu * gitter(r, f.y, sprosse, max(schlitz - 0.003 * abs(dot(rd, v_r)) / c, 0.0));
	float voll = gitter(q, f.x, teilung, feld);
	float frei = gitter(q + 0.5 * sign(dq) * weg, f.x, teilung, max(feld - weg, 0.0));
	float loch = offen * zu * frei * gitter(q, f.x, 0.0365, 0.010) * gitter(r + 0.5 * sprosse, f.y, sprosse, 0.010);
	frei = min(frei, voll);

	float a_blech = max(s - sl * voll - loch, 0.0);
	float a_tief = sl * (voll - frei);                  // im Schlitz steht die eigene Flanke
	float a_flanke = (sf - s) * (1.0 - clamp(v / max(1.0 - s, 0.001), 0.0, 1.0));
	float deckt = a_blech + a_tief + a_flanke + v;
	float d = max(deckt, 0.001);

	// Jedes Blech sitzt ein wenig anders und hat einen eigenen Glanz
	float nah = 1.0 - smoothstep(0.15, 0.7, f.x / teilung);
	vec2 tafel = vec2(lam, floor(rj / reihe.y));
	float h1 = mh21(tafel + 3.0) - 0.5;
	float h2 = mh21(tafel + 71.0) - 0.5;
	float ton = 1.0 + 0.10 * h1 * nah;
	ton *= 1.0 - 0.5 * gitter(rj, f.y, reihe.y, 0.008);
	ton *= 0.90 + 0.20 * texture(noise_tex, vec2(q * 0.13, r * 0.021)).r;
	vec3 col = farbe * ton * (a_blech + v * 1.22 + a_flanke * 0.50 + a_tief * 0.30) / d;

	float seite = (a_flanke + a_tief) / d;
	vec3 vorn = n * aussen + (v_q * h1 + v_r * h2) * 0.045 * nah;
	vec3 wn = normalize(mix(vorn, -v_q * sign(dot(rd, v_q) + 0.0001), seite * 0.8));
	float innen = aussen < 0.0 ? 1.0 : 0.0;
	ALBEDO = col * mix(1.0, 0.70, innen);
	ALPHA = clamp(deckt, 0.0, 1.0);
	ROUGHNESS = clamp(rau + 0.10 * h2 * nah, 0.1, 1.0) * mix(1.0, 0.75, wetness * (1.0 - innen));
	METALLIC = metall * mix(1.0, 0.3, max(innen, seite));
	AO = mix(mix(1.0, 0.45, seite), 0.30, innen);       // innen kommt das Tageslicht nur durch die Schlitze
	AO_LIGHT_AFFECT = 0.25;
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
}
