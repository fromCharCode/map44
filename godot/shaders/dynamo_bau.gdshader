shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Alle festen Bauteile des Rudolf-Harbig-Stadions in einem Werkstoff (tools/blender/dynamo), damit jeder Abschnitt nur eine Zeichenfläche braucht.
// COLOR.rgb Farbe (sRGB), COLOR.a * 255 = Bauart * 16 + Anteil am Flutlicht (0 bis 15), UV in Metern.
//   0 Lack, 1 Dachbahn, 2 Beton, 3 Trapezblech, 4 gelbe Stufe, 5 Platten, 6 Leuchte, 7 Fenster, 8 Fassadentafel, 9 Asphalt, 10 Lamellen, 11 Tuch und Tafeln

global uniform float night;
global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D beton_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float flutlicht = 1.0;
const vec2 SOFFIT = vec2(-0.40, 0.5435);      // Untersicht der Ränge: Höhe bei innen = 0 und Anstieg je Meter (huelle.py)

varying vec3 v_m;            // Ort im Stadion, Nullpunkt Feldmitte
varying vec3 v_mn;

void vertex() {
	v_m = VERTEX;
	v_mn = NORMAL;
}

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

// Anteil dunkler Fuge der Breite b bei Teilung t, über den Bildpunkt gemittelt
float fuge(float x, float t, float b) {
	float f = max(fwidth(x), 1e-5);
	float e = abs(fract(x / t + 0.5) - 0.5) * t;
	return (1.0 - smoothstep(0.5 * b, 0.5 * b + f, e)) * clamp(b / f, 0.0, 1.0);
}

void fragment() {
	int w = int(COLOR.a * 255.0 + 0.5);
	int art = w / 16;
	float flut = float(w - art * 16) / 15.0;
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	float gross = texture(noise_tex, UV * 0.021).r;
	float mittel = texture(noise_tex, UV * 0.11 + 0.37).r;
	float rau = 0.5;
	float metall = 0.0;
	vec3 selbst = vec3(0.0);

	// Dach darüber: trocken und je tiefer darunter, desto weniger Himmel. Umrisse wie huelle.py
	vec2 a = abs(v_m.xz);
	float innen = length(max(a - vec2(51.2, 31.0), vec2(0.0))) - 8.6;       // Abstand hinter der Innenkante
	float aussen = 45.0 - length(max(a - vec2(53.5, 33.0), vec2(0.0)));      // Abstand vor der Außenkante
	float unter = step(0.0, innen) * step(0.0, aussen) * step(v_m.y, 29.7);
	float tief = min(max(innen, 0.0), max(aussen, 0.0) * 1.6);
	float frei = mix(1.0, mix(0.94, 0.56, smoothstep(0.0, 16.0, tief)), unter);
	if (v_mn.y < -0.3) { frei *= 0.75; }

	if (art == 0) {
		c *= 0.93 + 0.14 * mittel;
		metall = 0.12;
	} else if (art == 1) {
		// Dachbahnen mit Stehfalz quer zum Rand, Staub in Schlieren zur Traufe hin
		c *= mix(1.0, 0.72 + 0.5 * texture(noise_tex, UV * vec2(0.16, 0.012)).r, 0.55) * (0.92 + 0.16 * gross);
		c *= 1.0 - 0.38 * fuge(UV.x, 0.60, 0.035);
		rau = 0.58;
	} else if (art == 2) {
		float t = dot(texture(beton_tex, UV * 0.42).rgb, vec3(0.34));
		c *= mix(1.0, clamp(t / 0.27, 0.45, 1.5), 0.55) * (0.84 + 0.32 * gross);
		float steil = 1.0 - smoothstep(0.3, 0.7, abs(v_mn.y));
		c *= 1.0 - steil * 0.15 * smoothstep(0.50, 0.85, texture(noise_tex, UV * vec2(0.55, 0.045)).r);
		c *= 1.0 - 0.35 * fuge(UV.x, 4.1, 0.018);
		rau = 0.88;
	} else if (art == 3 || art == 10) {
		// Profilblech und Lamellen: waagerechte Sicken drehen die Normale, in der Ferne läuft das Muster aus
		float t = art == 3 ? 0.24 : 0.16;
		float x = fract(UV.y / t);
		float nah = 1.0 - smoothstep(0.25, 0.80, fwidth(UV.y) / t);
		float flanke = art == 3 ? smoothstep(0.05, 0.15, x) * (1.0 - smoothstep(0.25, 0.35, x)) - smoothstep(0.55, 0.65, x) * (1.0 - smoothstep(0.75, 0.85, x)) : 0.8 - 1.3 * x;
		vec3 px = dFdx(VERTEX), py = dFdy(VERTEX);
		float det = dFdx(UV.x) * dFdy(UV.y) - dFdy(UV.x) * dFdx(UV.y);
		vec3 h = (py * dFdx(UV.x) - px * dFdy(UV.x)) * (det < 0.0 ? -1.0 : 1.0);
		float l = length(h);
		if (l > 1e-7) { NORMAL = normalize(NORMAL + h / l * flanke * 0.7 * nah); }
		c *= 1.0 - nah * (art == 3 ? 0.34 * smoothstep(0.35, 0.5, x) * (1.0 - smoothstep(0.5, 0.62, x)) : 0.75 * smoothstep(0.72, 0.95, x));
		c *= mix(1.0, 0.80 + 0.4 * gross, art == 3 ? 0.25 : 0.5) * (1.0 - 0.30 * fuge(UV.x, 4.1, 0.02)) * (1.0 - (art == 3 ? 0.35 * fuge(UV.y, 1.2, 0.03) : 0.0));
		rau = 0.48;
		metall = 0.25;
	} else if (art == 4) {
		// Anstrich, in der Laufspur abgetreten
		float ab = smoothstep(0.52, 0.80, texture(noise_tex, UV * 0.9).r) * step(0.5, v_mn.y);
		c = mix(c * (0.86 + 0.22 * mittel), vec3(0.22, 0.20, 0.16), ab * 0.20);
		// In der Sonne sind Tritt und Setzstufe fast gleich hell, aus der Nähe verschwammen die Stufen zu einer Platte. Setzstufen tragen den
		// Anstrich dünner und verschmutzen; weit weg bleibt der Gang ein gelber Streifen wie auf den Fotos
		// Von oben sieht man nur Tritte: Ihre Vorderkante ist abgestoßen, hinten liegt der Schatten der nächsten Stufe (UV.y = 0 ist vorn)
		float nah = 1.0 - smoothstep(18.0, 60.0, length(VERTEX));
		float tritt = mix(0.48, 1.0, smoothstep(0.018, 0.018 + max(fwidth(UV.y), 0.006), UV.y)) * (1.0 - 0.30 * smoothstep(0.26, 0.40, UV.y));
		c *= mix(1.0, v_mn.y > 0.5 ? tritt : 0.58, nah);
		rau = 0.78;
	} else if (art == 5) {
		vec2 z = vec2(UV.x / 0.40, UV.y / 0.40);
		z.x += 0.5 * mod(floor(z.y), 2.0);
		c *= 0.88 + 0.20 * hash(floor(z));
		c *= 0.80 + 0.40 * gross;
		c *= 1.0 - 0.45 * max(fuge(z.x, 1.0, 0.02), fuge(z.y, 1.0, 0.02));
		rau = 0.86;
	} else if (art == 6) {
		selbst = c * (flut > 0.9 ? 26.0 * night * step(0.01, flutlicht) : 0.05 + 3.2 * night);
		flut = 0.0;
		rau = 0.25;
	} else if (art == 7) {
		// Räume hinter dunklem Glas: je Feld verschieden hell
		vec2 z = floor(vec2(UV.x / 2.78, v_m.y / 2.6));
		float an = step(0.35, hash(z + 7.0));
		float hoch = fract(v_m.y / 2.6);
		selbst = mix(vec3(0.016, 0.017, 0.018), vec3(0.95, 0.74, 0.48) * (0.18 + 0.50 * hoch) * (0.5 + 0.5 * hash(z)), night * an * 0.55);
		c *= 0.5;
		rau = 0.07;
		flut *= 0.15;
	} else if (art == 8) {
		vec2 z = UV / vec2(2.5, 1.25);
		c *= 0.90 + 0.20 * hash(floor(z + 0.001));
		c *= 1.0 - 0.6 * max(fuge(UV.x, 2.5, 0.012), fuge(UV.y, 1.25, 0.012));
		rau = 0.5;
	} else if (art == 9) {
		float t = dot(texture(asphalt_tex, UV * 0.35).rgb, vec3(0.34));
		c *= clamp(t / 0.10, 0.5, 1.6) * 0.45 + 0.55 * (0.84 + 0.32 * gross);
		rau = 0.9;
	} else {
		c *= 0.94 + 0.10 * mittel;
		rau = 0.62;
	}

	// Dicht unter den Rängen ist die Betonplatte dünner als der Abstand, den die Sonne zu ihrem Schatten hält (shadow_bias): Die Träger bekamen dort
	// einen gezackten hellen Rand. Der Schatten wird deshalb 0,8 m tiefer gesucht, weiter unten wieder am Ort selbst
	float platte = SOFFIT.x + SOFFIT.y * innen - v_m.y;
	if (innen > 18.0 && innen < 34.5 && aussen > 0.0 && platte > -0.6 && platte < 2.4 && abs(v_mn.y) < 0.85) {
		LIGHT_VERTEX = VERTEX - (VIEW_MATRIX * vec4(0.0, 0.8 * (1.0 - smoothstep(1.2, 2.4, platte)), 0.0, 0.0)).xyz;
	}

	float nass = wetness * (1.0 - unter) * smoothstep(-0.2, 0.3, v_mn.y + 0.15);
	float pfuetze = smoothstep(0.45, 0.70, gross) * step(0.9, v_mn.y);
	ALBEDO = c * (1.0 - 0.38 * nass * (art == 0 || art == 1 ? 0.3 : 1.0));
	ROUGHNESS = mix(rau, mix(0.42, 0.10, pfuetze), nass * 0.85);
	METALLIC = metall;
	SPECULAR = 0.45;
	AO = frei;
	// Flutlicht: kommt von oben aus der Feldmitte, deshalb zählt die Neigung dorthin. Ohne echte Lampen kostet es nichts
	vec3 hin = normalize(vec3(-v_m.x * 0.5, 26.0 - v_m.y, -v_m.z * 0.5));
	float zu = 0.35 + 0.65 * clamp(dot(v_mn, hin), 0.0, 1.0);
	EMISSION = selbst + c * vec3(0.94, 0.98, 1.0) * (flut * flutlicht * night * zu);
	// Umgang unter den Rängen: Schein der Leuchten dort, ohne Lampen zu setzen
	float halle = unter * step(17.3, innen) * step(v_m.y, 3.6 + 0.5 * (innen - 8.0));
	EMISSION += c * vec3(1.0, 0.95, 0.86) * (0.075 * night * halle * (0.65 + 0.35 * abs(v_mn.y)));
}
