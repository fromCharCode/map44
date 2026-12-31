shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Fahrbahndecke der Autobahn (scripts/autobahn.gd), Asphalt oder Beton. Sie liegt als eigenes Band auf dem abgesenkten Gelände,
// deshalb kennt jeder Punkt seinen Fahrstreifen: UV = (quer ab dem linken Rand des linken Streifens, längs) in m,
// UV2 = (Streifenbreite, Breite aller Streifen), COLOR.r = Beton, COLOR.g = Rampe.

global uniform float wetness;
uniform sampler2DArray albedo_arr : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rh_arr : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 wpos;
varying vec3 w_n;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_n = NORMAL;
	vec3 to = CAMERA_POSITION_WORLD - wpos;
	// Auf Brücken liegt die Platte des Modells darunter, sie lässt sich nicht absenken: dort etwas weiter zum Auge
	VERTEX += to * mix(clamp(0.0008 + 0.002 / max(length(to), 1.0), 0.0, 0.003), clamp(0.0025 + 0.012 / max(length(to), 1.0), 0.0, 0.018), COLOR.b);
}

float hash1(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Linie der Breite b um 0, in der Ferne auf einen Bildpunkt verteilt und entsprechend schwächer
float fuge(float d, float b, float px) {
	float w = max(b, px);
	return (1.0 - smoothstep(w * 0.5 - px * 0.3, w * 0.5 + px * 0.5, abs(d))) * min(1.0, b / w);
}

// Vorlage auf Mittelwert 1 gebracht: Den Ton gibt diese Datei vor, die Vorlage nur das Korn
vec3 korn(vec2 q, float schicht) {
	vec3 uvw = vec3(q, schicht);
	return texture(albedo_arr, uvw).rgb / max(textureLod(albedo_arr, uvw, 9.0).rgb, vec3(0.02));
}

void fragment() {
	float beton = step(0.5, COLOR.r);
	float rampe = COLOR.g;
	float u = UV.x;
	float s = UV.y;
	float lw = max(UV2.x, 2.5);
	float W = UV2.y;
	vec2 p = wpos.xz;
	float px = max(length(dFdx(p)), length(dFdy(p)));
	float pu = fwidth(u);
	float ps = fwidth(s);
	float lanes = max(floor(W / lw + 0.3), 1.0);
	float li = clamp(floor(u / lw), 0.0, lanes - 1.0);
	float x = u - (li + 0.5) * lw;                       // Abstand zur Streifenmitte
	float seite = smoothstep(W + 0.10, W + 0.36, u);     // Seiten- und Randstreifen
	float rand = max(seite, 1.0 - smoothstep(-0.36, -0.10, u));
	float n21 = texture(noise_tex, p * 0.047 + 0.3).r;
	float n4 = texture(noise_tex, p * 0.23 + 0.71).r;
	float lang = texture(noise_tex, vec2(s * 0.011, u * 0.23 + 0.17)).r;      // in Fahrtrichtung gezogen
	float fern = smoothstep(60.0, 260.0, -VERTEX.z);
	// Rollspuren: rechts am stärksten, dort fahren die Lkw
	float last = mix(0.55, 1.0, (li + 1.0) / lanes);
	float a = (abs(x) - 0.92) / 0.30;
	float roll = exp(-a * a) * last * (1.0 - rand) * mix(0.75, 1.15, lang);
	float o = x / 0.32;
	float oel = exp(-o * o) * (1.0 - rand) * smoothstep(0.35, 0.8, lang) * last;
	vec3 c;
	float r;
	vec2 n;
	vec2 rh;
	float fu = 0.0;
	if (beton > 0.5) {
		// Betondecke: Platten 5 m lang, Quer- und Längsfugen, feiner Besenstrich quer zur Fahrt
		float feld = floor(s / 5.0);
		float sp = u < 0.0 ? -1.0 : (u > W ? 9.0 : li);
		c = vec3(0.163, 0.166, 0.167) * mix(0.90, 1.06, hash1(vec2(feld, sp)));
		vec2 q = vec2(u, s) / 2.0;
		rh = texture(rh_arr, vec3(q, 10.0)).rg;
		c *= mix(vec3(1.0), korn(p / 2.3, 1.0), 0.35 * (1.0 - fern));
		n = (texture(normal_arr, vec3(p / 1.6, 1.0)).xy * 2.0 - 1.0) * 0.35;
		c *= 1.0 - 0.30 * roll - 0.14 * oel;
		c *= mix(1.0, 0.92, rand);
		fu = max(fuge(fract(s / 5.0) * 5.0 - 0.02, 0.010, ps), fuge(fract(s / 5.0) * 5.0 - 4.99, 0.010, ps));
		r = 0.86;
	} else {
		// Splittmastixasphalt: je Fahrstreifen und Tagesleistung eingebaut, der Seitenstreifen älter und ausgeblichen
		float los = hash1(vec2(floor(s / 310.0), li + 3.0 * rand));
		c = mix(vec3(0.083, 0.087, 0.088), vec3(0.106, 0.110, 0.111), rand * (1.0 - 0.5 * rampe)) * mix(0.95, 1.05, los);
		vec3 k = korn(p / 1.6, 1.0) * 0.6 + korn(vec2(p.y, -p.x) / 2.07, 0.0) * 0.4;
		c *= mix(vec3(1.0), k, 0.75 * (1.0 - 0.6 * fern));
		n = texture(normal_arr, vec3(p / 1.6, 1.0)).xy * 2.0 - 1.0;
		c *= 1.0 - 0.13 * roll - 0.16 * oel;
		c *= mix(0.98, 1.02, n21);
		r = 0.88 - 0.05 * roll;
		fu = fuge(fract(s / 310.0) * 310.0 - 1.0, 0.02, ps);
	}
	rh = texture(rh_arr, vec3(p / 1.6, 1.0)).rg;
	// Längsnähte an den Streifengrenzen und am Seitenstreifen, dicht neben der Markierung
	float naht = fuge(u - W - 0.36, 0.018, pu);
	float z = abs(u - round(u / lw) * lw - 0.10);
	if (u > lw * 0.5 && u < W - lw * 0.5) { naht = max(naht, fuge(z, 0.014, pu)); }
	fu = max(fu * (1.0 - 0.0 * rand), naht);
	c = mix(c, vec3(0.033, 0.034, 0.034), fu * mix(0.75, 0.55, beton));
	r = mix(r, 0.6, fu);
	// Staub und Splitt am äußeren Rand
	float aussen = max(smoothstep(W + 0.9, W + 2.7, u + (n4 - 0.5) * 0.8), 1.0 - smoothstep(-0.62, -0.38, u + (n4 - 0.5) * 0.2));
	c = mix(c, vec3(0.120, 0.114, 0.102), aussen * 0.28 * (1.0 - 0.6 * beton));
	// Nässe: dunkler, in den Rollspuren steht der Film
	float film = smoothstep(0.1, 0.8, wetness);
	float wf = film * clamp(0.62 + 0.5 * roll + (n21 - 0.5) * 0.7 - rh.y * 0.25, 0.0, 1.0);
	c *= mix(1.0, beton > 0.5 ? 0.46 : 0.48, film);
	r = mix(r, mix(0.44, 0.26, clamp(roll, 0.0, 1.0)), wf);      // wie die Stadtstraßen: glänzend, aber kein Spiegel, sonst wird der Belag bei Regen heller statt dunkler
	n *= 1.0 - 0.8 * wf;
	ALBEDO = c;
	ROUGHNESS = r;
	SPECULAR = mix(0.3, 0.4, film);
	vec3 nw = normalize(w_n + vec3(n.x, 0.0, -n.y) * 0.5 * (1.0 - fern));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
}
