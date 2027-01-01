shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Fensterbänder des Hauses der Presse: je Achse ein festes Feld und ein schmaler Flügel in rotem Rahmen, außen Raffstores aus Aluminium.
// Eine Fläche je Geschoss und Seite. UV in Metern: x ab dem linken Rand des Bands, y ab der Fensterbank.
//   COLOR.r Verdeckung, COLOR.g Geschoss / 32, COLOR.b Startwert der Seite, COLOR.a Höhe des Bands / 4 m

global uniform float night;
global uniform float lit_frac;

uniform float achse = 1.3167;
uniform vec3 rahmen = vec3(0.210, 0.036, 0.026);
uniform vec3 pfosten = vec3(0.280, 0.292, 0.295);
uniform float zu = 0.46;                               // Anteil der Achsen mit herabgelassenen Raffstores

float h21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float strich(float x, float mitte, float breit, float px) {
	float b = max(breit, px);
	return (1.0 - smoothstep(b * 0.5 - px * 0.5, b * 0.5 + px * 0.5, abs(x - mitte))) * (breit / b);
}

void fragment() {
	float hoch = COLOR.a * 4.0;
	float stock = floor(COLOR.g * 32.0 + 0.5);
	float start = floor(COLOR.b * 255.0 + 0.5);
	float i = floor(UV.x / achse + 0.0001);
	float x = UV.x - i * achse;
	float y = UV.y;
	vec2 fw = max(fwidth(UV), vec2(0.0005));
	float px = max(fw.x, fw.y);
	// Zwei bis vier Achsen gehören zu einem Büro und schalten gemeinsam
	float haupt = floor((i + floor(h21(vec2(stock, start)) * 3.0)) / 3.0);
	float hr = h21(vec2(haupt + start * 3.0, stock * 5.0 + 1.0));
	float hf = h21(vec2(i + start * 11.0, stock * 3.0 + 7.0));

	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 rechts = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(1e-5));
	vec3 blick = -normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	float cz = max(-dot(blick, n), 0.04);
	vec2 d = vec2(dot(blick, rechts), blick.y) / cz;

	// Büro dahinter: Decke mit Leuchtenbändern, Rückwand, Brüstungskanal
	float decke = hoch + 0.25;
	float tief = 5.2;
	float zy = d.y > 1e-4 ? (decke - y) / d.y : (d.y < -1e-4 ? (-0.85 - y) / d.y : 1e3);
	float z = clamp(zy, 0.0, tief);
	vec2 q = vec2(UV.x, y) + d * z;
	vec3 raum = vec3(0.56, 0.54, 0.49);
	float leucht = 0.0;
	if (z < tief && d.y > 0.0) {
		raum = vec3(0.62, 0.61, 0.57);
		leucht = step(abs(fract(z / 1.9) - 0.5), 0.07) * step(abs(fract(q.x / (achse * 1.5)) - 0.5), 0.38);
	} else if (z < tief) {
		raum = vec3(0.16, 0.15, 0.14);
	} else {
		raum = mix(raum, vec3(0.20, 0.13, 0.08), step(0.55, h21(vec2(floor(q.x / 1.1), stock + start))) * step(q.y, 1.25));
	}
	float an = step(hr, lit_frac * 0.62);
	vec3 lampe = mix(vec3(1.0, 0.80, 0.56), vec3(0.93, 0.97, 1.0), step(0.55, hf * 0.3 + hr * 0.7));
	float tag = 1.0 - night;
	float fres = 0.10 + 0.90 * pow(max(1.0 - clamp(cz, 0.0, 1.0), 0.0), 5.0);
	float durch = 0.80 * (1.0 - fres);
	vec3 innen = raum * mix(0.12, 0.028, z / tief) * tag + raum * lampe * an * night * 0.55 * (1.0 - 0.3 * z / tief);
	innen += lampe * leucht * an * (0.9 * night + 0.25 * tag);
	vec3 alb = vec3(0.010);
	vec3 em = innen * durch;
	float rau = 0.02;
	float spie = 0.7;

	// Rote Rahmen: umlaufend und am schmalen Lüftungsflügel, der die Seite wechselt
	float seite = mod(i, 2.0) < 0.5 ? achse * 0.30 : achse * 0.70;
	float r = max(max(strich(x, 0.075, 0.07, px), strich(x, achse - 0.075, 0.07, px)), strich(x, seite, 0.10, px));
	r = max(r, max(strich(y, 0.05, 0.10, px), strich(y, hoch - 0.05, 0.10, px)));
	alb = mix(alb, rahmen, r);
	em *= 1.0 - r;
	rau = mix(rau, 0.45, r);
	spie = mix(spie, 0.4, r);

	// Raffstores liegen außen davor, zimmerweise verschieden weit herabgelassen
	float grund = h21(vec2(floor((i + start) / 9.0), floor(stock / 2.0) + start));
	float zugezogen = step(mix(hr, hf, 0.18), clamp(zu + (grund - 0.5) * 0.9, 0.0, 1.0));
	float bis = hr < 0.12 ? hoch * (0.35 + hf * 0.4) : 0.03;        // unterer Rand
	float lam = zugezogen * smoothstep(bis - px, bis + px, y);
	float s = fract(y / 0.08);
	float scharf = 1.0 - smoothstep(0.015, 0.045, px);
	float hell = mix(0.72, 0.42 + 0.60 * s, scharf);
	vec3 store = vec3(0.250, 0.268, 0.285) * hell * (0.90 + 0.16 * hf);
	store *= 1.0 - 0.35 * max(strich(x, achse * 0.22, 0.012, px), strich(x, achse * 0.78, 0.012, px));
	alb = mix(alb, store, lam);
	em = mix(em, lampe * an * night * 0.10 * (1.0 - 0.6 * s * scharf), lam);
	rau = mix(rau, 0.42, lam);
	spie = mix(spie, 0.5, lam);

	// Pfosten der Vorhangfassade
	float p = max(strich(x, 0.0, 0.07, px), strich(x, achse, 0.07, px));
	alb = mix(alb, pfosten, p);
	em *= 1.0 - p;
	rau = mix(rau, 0.35, p);

	vec3 nn = normalize(n + rechts * (hf - 0.5) * 0.012 * (1.0 - lam) + vec3(0.0, (hr - 0.5) * 0.010 * (1.0 - lam) + 0.35 * (s - 0.5) * lam * scharf, 0.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz);
	ALBEDO = alb * COLOR.r;
	EMISSION = em;
	ROUGHNESS = rau;
	SPECULAR = spie;
	METALLIC = 0.0;
	AO = COLOR.r;
}
