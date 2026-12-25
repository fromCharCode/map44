// Gemeinsame Bausteine der Fahrzeug-Shader: Rauschen, Straßenschmutz, Regentropfen auf glatten Flächen.
// Alle Muster liegen in Modellkoordinaten (Meter), damit sie am fahrenden Auto haften.

float cc_hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

vec3 cc_hash3(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

float cc_noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(cc_hash(i), cc_hash(i + vec3(1, 0, 0)), f.x), mix(cc_hash(i + vec3(0, 1, 0)), cc_hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(cc_hash(i + vec3(0, 0, 1)), cc_hash(i + vec3(1, 0, 1)), f.x), mix(cc_hash(i + vec3(0, 1, 1)), cc_hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Farbe der Lackschicht unter Klarlack (linear). An der Innenseite des Klarlacks wird rund 60 % des Streulichts wieder auf die
// Farbe zurückgeworfen und dort ein weiteres Mal geschluckt (Saunderson): Dunkle und satte Töne werden dadurch tiefer. Ohne
// das steht ein roter Wagen in der Sonne hell und stumpf da, und der gespiegelte Himmel geht darin unter. Weiß und helle
// Töne verlieren kaum etwas, graue Metallicfarben weniger, weil ihre Plättchen gerichtet zurückwerfen.
vec3 cc_coated(vec3 c) {
	float mx = max(c.r, max(c.g, c.b));
	float sat = (mx - min(c.r, min(c.g, c.b))) / max(mx, 0.01);
	float w = (1.0 - smoothstep(0.22, 0.60, dot(c, vec3(0.2126, 0.7152, 0.0722)))) * mix(0.45, 1.0, smoothstep(0.1, 0.6, sat));
	c = mix(c, 0.40 * c / (1.0 - 0.60 * min(c, vec3(1.0))), w);
	// Kein Lack wirft in der Rechnung mehr als gut die Hälfte des Lichts zurück, sonst überstrahlt er helle Fassaden
	return c * min(1.0, 0.56 / max(max(c.r, max(c.g, c.b)), 1e-3));
}

const vec3 CC_DUST = vec3(0.104, 0.099, 0.092);                    // Straßenstaub: Reifen- und Bremsabrieb, fast grau

// Schmutzsaum am Schweller: nur eine Handbreit hoch, der obere Rand läuft unregelmäßig. edge = Rauschen 0..1 für den Rand.
// Ein breiter, gleichmäßiger Verlauf bis zur halben Türhöhe wirkt wie aufgemalt.
float cc_sill(float y, float edge, float seed) {
	float low = 1.0 - smoothstep(0.14, 0.27 + 0.09 * fract(seed * 3.7) + 0.20 * (edge - 0.4), y);
	return low * low * 1.05;
}

// Die meisten Wagen sind recht sauber, wenige deutlich verschmutzt
float cc_dirty(float seed) {
	float f = fract(seed * 7.31);
	return 0.25 + 0.75 * f * f;
}

// Straßenschmutz 0..1: unten am Schweller und am Heck, von Auto zu Auto verschieden
float cc_grime(vec3 p, vec3 n, float seed) {
	float amount = cc_dirty(seed);
	float coarse = cc_noise(p * vec3(5.0, 9.0, 3.2) + seed * 40.0);
	float low = cc_sill(p.y, cc_noise(vec3(p.x * 2.0, 1.0, p.z * 2.6) + seed * 23.0) * 0.6 + coarse * 0.4, seed);
	float nz = coarse * 0.6 + cc_noise(p * vec3(19.0, 27.0, 15.0) + seed * 17.0) * 0.4;
	float tail = smoothstep(1.7, 2.5, p.z) * (1.0 - smoothstep(0.45, 0.95, p.y)) * 0.45;
	float film = 0.015 + 0.030 * smoothstep(0.2, 1.0, n.y);            // dünner Staubfilm auf waagerechten Flächen
	return clamp((low + tail) * (0.35 + 0.95 * nz) + film * nz, 0.0, 1.0) * amount;
}

// Regentropfen auf Lack und Glas. Rückgabe: xy = Neigung der Normalen in der Tangentenebene (a, b), z = Bedeckung.
// px = Größe eines Bildpunkts in Metern: kleine Tropfen verschwinden in der Ferne, statt zu flimmern
vec3 cc_drops(vec2 q, float px, float amount, float t) {
	vec3 r = vec3(0.0);
	for (int o = 0; o < 2; o++) {
		float s = o == 0 ? 0.017 : 0.0075;
		float vis = 1.0 - smoothstep(0.18, 0.55, px / s);
		if (vis <= 0.0) {
			continue;
		}
		vec2 g = q / s;
		vec2 c = floor(g);
		for (int i = 0; i < 4; i++) {
			vec2 b = c + vec2(float(i & 1), float(i >> 1)) - step(fract(g), vec2(0.5));
			vec3 h = cc_hash3(vec3(b, float(o) * 7.0 + 3.0));
			float rad = mix(0.12, 0.42, h.z * h.z) * step(h.x, amount * (o == 0 ? 0.75 : 0.95));
			vec2 d = g - (b + 0.25 + 0.5 * vec2(h.y, fract(h.x * 17.3)));
			float l = length(d);
			if (l < rad) {
				float e = l / rad;
				r.xy += d / max(l, 1e-4) * e * e * 0.75 * vis;
				r.z = max(r.z, vis * (1.0 - smoothstep(0.85, 1.0, e)));
			}
		}
	}
	return r;
}

// Ausstattung je Fahrzeugklasse, Nummern aus CABIN in tools/blender/cars_inner.py: 0 neutral (Lkw), 1 Oberklasse, 2 Taxi, 3 Kombi,
// 4 kleiner SUV, 5 großer SUV, 6 Kompaktwagen, 7 Kleinwagen, 8 Elektrolimousine, 9 Transporter.
// Anteil der Wagen mit beigem, cognacfarbenem und hellgrauem Innenraum, w = Sitzbahn aus Leder; der Rest ist schwarz
const vec4 CC_TRIM[10] = vec4[](
	vec4(0.20, 0.00, 0.00, 0.0), vec4(0.22, 0.14, 0.10, 1.0), vec4(0.00, 0.00, 0.00, 1.0), vec4(0.12, 0.12, 0.16, 1.0), vec4(0.00, 0.00, 0.14, 0.0),
	vec4(0.18, 0.20, 0.08, 1.0), vec4(0.00, 0.00, 0.10, 0.0), vec4(0.00, 0.00, 0.20, 0.0), vec4(0.00, 0.08, 0.32, 1.0), vec4(0.00, 0.00, 0.00, 0.0));
const vec3 CC_HIDE[4] = vec3[](vec3(0.015, 0.015, 0.016), vec3(0.300, 0.235, 0.160), vec3(0.160, 0.064, 0.027), vec3(0.290, 0.290, 0.280));

// Innenfarbe eines Wagens: 0 schwarz, 1 beige, 2 cognac, 3 hellgrau
int cc_hue(int cls, float seed) {
	vec4 share = CC_TRIM[cls];
	float pick = fract(seed * 3.33);
	return pick < share.x ? 1 : pick < share.x + share.y ? 2 : pick < share.x + share.y + share.z ? 3 : 0;
}
