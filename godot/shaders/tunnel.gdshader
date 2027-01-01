shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx;
// Innenflächen der Straßentunnel (scripts/tunnels.gd). Die Leuchten der Röhre sind hier eingerechnet: Jede Fläche kennt ihre Lage im
// Querschnitt und summiert die nächsten Leuchten beider Reihen. Echte Lichtquellen braucht der Tunnel damit nur noch für Fahrzeuge.
// UV = (Strecke, Abwicklung), UV2 = (Lage quer, Höhe) in Metern, COLOR = (Normale quer, Normale hoch, Licht aus der Vorberechnung, Tiefe ab Portal / 64)
// CUSTOM0 = Farbe und Glanz der Einbauten (teil 4)

global uniform float night;
global uniform float wetness;

uniform sampler2D tex_farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_normale : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int teil = 0;                       // 0 Wand und Decke, 1 Fahrbahn, 2 Kappe und Bord, 3 Verkleidung der Rampen, 4 Einbauten
uniform bool gebacken = false;              // Halle: Licht steht im Netz (COLOR.b), weil dort mehrere Reihen zusammenlaufen
uniform vec4 reihe = vec4(1.6, 4.6, 6.0, 0.0);   // Lage quer, Höhe, Abstand der Leuchten, Mitte der Röhre
uniform vec3 lampe : source_color = vec3(1.0, 0.94, 0.84);
uniform float kraft = 1.0;
uniform vec3 anstrich = vec3(0.50, 0.49, 0.45);  // Wandbeschichtung bis hoehe
uniform float hoehe = 3.0;
uniform vec3 vorn = vec3(0.078, 0.077, 0.070);   // Ton der Straße vor dem Portal
uniform vec3 beton = vec3(0.33, 0.33, 0.322);
uniform vec3 platten_farbe = vec3(0.405, 0.352, 0.268);
uniform vec2 platten_mass = vec2(5.0, 0.62);
uniform bool mauerkarte = false;      // Netz aus walls.gd: UV.x Abstand zur Oberkante, UV.y > 0.5 Abdeckung, UV2.x Strecke
uniform float fuge = 10.0;                  // Länge der Tunnelblöcke

varying float v_tiefe;
varying float v_sonne;
varying float v_himmel;
varying vec4 v_eigen;

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float rausch(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x), mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Linie der Breite b um null, auf Entfernung verblassend statt flimmernd
float strich(float d, float b, float px) {
	return (1.0 - smoothstep(b, b + max(px, 0.002), abs(d))) * clamp(b * 2.0 / px, 0.0, 1.0);
}

float leuchten(float s, vec2 p, vec2 n) {
	float k0 = floor(s / reihe.z + 0.5);
	float sum = 0.0;
	int zahl = reihe.x > 0.05 ? 2 : 1;
	for (int i = -2; i <= 2; i++) {
		float ds = (k0 + float(i)) * reihe.z - s;
		for (int r = 0; r < zahl; r++) {
			vec2 l = vec2(reihe.w + (r == 0 ? -reihe.x : reihe.x), reihe.y) - p;
			float d2 = ds * ds + dot(l, l) + 0.10;
			float inv = inversesqrt(d2);
			sum += max(dot(l, n) * inv, 0.0) * (0.22 + 0.78 * max(l.y * inv, 0.0)) / d2;
		}
	}
	return sum;
}

void vertex() {
	v_eigen = CUSTOM0;
}

void fragment() {
	float tiefe = COLOR.a * 64.0;
	vec2 n2 = COLOR.rg * 2.0 - 1.0;
	float s = UV.x;
	float px = max(max(length(dFdx(UV)), length(dFdy(UV))), 1e-4);
	bool aussen = teil == 3 || (!gebacken && COLOR.b > 0.5);              // liegt im Freien
	float offen = aussen ? 1.0 : 1.0 / (1.0 + tiefe * tiefe * 0.05);      // Himmelslicht reicht nur wenige Meter hinein
	v_himmel = offen;
	v_sonne = aussen ? 1.0 : 1.0 - smoothstep(20.0, 40.0, tiefe);         // dahinter wirft die Sonne nie Licht, auch wenn der Schatten zu grob ist

	vec3 col;
	vec3 nt = vec3(0.0, 0.0, 1.0);
	float rauh = 0.85;
	float metall = 0.0;
	float glanz = 0.35;
	if (teil == 0) {
		vec2 tuv = UV * 0.42;
		vec3 t = texture(tex_farbe, tuv).rgb;
		nt = texture(tex_normale, tuv).rgb * 2.0 - 1.0;
		float hell = dot(t, vec3(0.333)) / 0.30;
		float h = UV2.y;
		bool wand = abs(n2.x) > 0.45;
		float block = floor(s / fuge);
		float df = (fract(s / fuge + 0.5) - 0.5) * fuge;
		float gross = rausch(UV * vec2(0.12, 0.35)) * 0.6 + rausch(UV * vec2(0.9, 0.5) + 7.0) * 0.4;
		float gestrichen = wand ? 1.0 - smoothstep(hoehe - 0.012, hoehe + 0.012 + px, h) : 0.0;
		// Beton über dem Anstrich: Ruß, zur Decke hin dunkler
		vec3 roh = beton * hell * mix(0.78, 1.12, gross) * mix(0.93, 1.07, hash21(vec2(block, 3.0)));
		roh *= mix(1.0, 0.86, smoothstep(hoehe, reihe.y + 0.4, h));
		// Anstrich: hell, unten Spritzwasser, Wischspuren entlang der Fahrtrichtung
		float wisch = rausch(vec2(s * 0.06, h * 5.0)) * 0.5 + rausch(vec2(s * 0.35 + 9.0, h * 1.7)) * 0.5;
		vec3 weiss = anstrich * mix(0.92, 1.05, hell * 0.5) * mix(0.86, 1.05, wisch) * mix(0.96, 1.04, hash21(vec2(block, 11.0)));
		weiss = mix(weiss, vec3(0.115, 0.113, 0.108), (1.0 - smoothstep(0.10, 0.95, h + wisch * 0.35)) * 0.50);
		float lauf = smoothstep(0.70, 0.95, rausch(vec2(s * 2.1, h * 0.10 + 3.0)));
		weiss = mix(weiss, vec3(0.20, 0.198, 0.19), lauf * 0.24);
		col = mix(roh, weiss, gestrichen);
		rauh = mix(0.92, 0.48, gestrichen);
		glanz = mix(0.25, 0.5, gestrichen);
		nt.xy *= mix(0.9, 0.25, gestrichen);
		// Blockfugen, Schaltafeln an der Decke
		col *= 1.0 - 0.72 * strich(df, 0.012, px);
		col *= 1.0 - 0.10 * strich(abs(df) - 0.05, 0.02, px);
		if (gestrichen < 0.5) {
			float q = abs((fract(s / 2.5) - 0.5) * 2.5);
			col *= 1.0 - 0.22 * strich(1.25 - q, 0.006, px);
		}
	} else if (teil == 1) {
		vec2 tuv = UV * 0.36;
		vec3 t = texture(tex_farbe, tuv).rgb;
		nt = texture(tex_normale, tuv).rgb * 2.0 - 1.0;
		float korn = dot(t, vec3(0.333)) / 0.16;
		float gross = rausch(UV * vec2(0.05, 0.4)) * 0.5 + rausch(UV * vec2(0.4, 0.8) + 3.0) * 0.5;
		// Aufgehellter Asphalt (ZTV-ING verlangt in Tunneln helle Decken), am Portal in den Ton der Straße davor übergehend
		col = mix(vorn, vec3(0.165, 0.165, 0.163), smoothstep(0.0, 45.0, tiefe)) * mix(0.72, 1.28, clamp(korn, 0.0, 1.6) * 0.5) * mix(0.86, 1.12, gross);
		float oel = smoothstep(0.55, 0.9, rausch(vec2(s * 0.5, UV2.x * 2.2)));
		col *= 1.0 - 0.18 * oel;
		// Nässe ziehen die Reifen noch rund 60 m weit hinein
		float nass = aussen ? wetness : wetness * (1.0 - smoothstep(4.0, 60.0, tiefe + 12.0 * gross));
		rauh = mix(0.86, 0.32, nass * 0.8);
		col *= 1.0 - (aussen ? 0.62 : mix(0.45, 0.62, gebacken ? 0.0 : clamp(COLOR.b * 2.8, 0.0, 1.0))) * nass;      // im Freien so dunkel wie die Straße daneben (terrain.gdshader)
		glanz = mix(0.4, 0.5, nass);
	} else if (teil == 2) {
		vec2 tuv = UV * 0.5;
		vec3 t = texture(tex_farbe, tuv).rgb;
		nt = texture(tex_normale, tuv).rgb * 2.0 - 1.0;
		float hell = dot(t, vec3(0.333)) / 0.30;
		col = vec3(0.34, 0.338, 0.328) * hell * mix(0.75, 1.1, rausch(UV * vec2(0.5, 2.0)));
		col = mix(col, vec3(0.07, 0.065, 0.058), 0.22 * rausch(vec2(s * 1.4, UV2.y * 6.0)));
		float df = (fract(s / 1.0 + 0.5) - 0.5);
		col *= 1.0 - 0.55 * strich(df, 0.005, px);
		nt.xy *= 0.5;
	} else if (teil == 3) {
		// Rampenwände am Waldschlößchen: gelbliche Betonfertigteile mit waagerechten Scheinfugen (Foto vom 7. Oktober 2022), UV.y = Abstand zur Oberkante
		vec2 w = UV;
		bool deckel = false;
		if (mauerkarte) {
			w = vec2(UV2.x, UV.x);
			deckel = UV.y > 0.5;
			s = w.x;
		}
		vec2 tuv = w * 0.42;
		vec3 t = texture(tex_farbe, tuv).rgb;
		nt = texture(tex_normale, tuv).rgb * 2.0 - 1.0;
		float hell = dot(t, vec3(0.333)) / 0.30;
		float lage = floor(w.y / platten_mass.y);
		float feld = floor(s / platten_mass.x);
		float fy = (fract(w.y / platten_mass.y) - 0.5) * platten_mass.y;
		float fx = (fract(s / platten_mass.x) - 0.5) * platten_mass.x;
		float gross = rausch(w * vec2(0.25, 0.8));
		col = platten_farbe * mix(0.75, 1.15, hell * 0.5) * mix(0.90, 1.10, hash21(vec2(feld, lage))) * mix(0.86, 1.08, gross);
		float lauf = smoothstep(0.55, 0.92, rausch(vec2(s * 1.7, w.y * 0.12))) * exp(-w.y * 0.45);
		col = mix(col, vec3(0.075, 0.066, 0.052), lauf * 0.65);
		col *= 1.0 - 0.62 * strich(platten_mass.y * 0.5 - abs(fy), 0.011, px);
		col *= 1.0 - 0.70 * strich(platten_mass.x * 0.5 - abs(fx), 0.010, px);
		if (deckel) {
			col = vec3(0.34, 0.33, 0.30) * mix(0.8, 1.1, hell * 0.5) * mix(0.8, 1.05, gross);
		}
		col *= 1.0 - 0.30 * wetness;
		rauh = mix(0.88, 0.55, wetness);
		nt.xy *= 0.6;
	} else {
		col = v_eigen.rgb * mix(0.85, 1.05, rausch(UV * 1.7 + UV2));
		rauh = mix(0.85, 0.35, v_eigen.a);
		metall = v_eigen.a > 0.8 ? 0.7 : 0.0;
		glanz = 0.5;
	}

	// Fläche aus den Ableitungen aufspannen, die Netze tragen keine Tangenten
	if (teil != 4) {
		vec3 dp1 = dFdx(VERTEX);
		vec3 dp2 = dFdy(VERTEX);
		vec2 d1 = dFdx(UV);
		vec2 d2 = dFdy(UV);
		vec3 a = cross(dp2, NORMAL);
		vec3 b = cross(NORMAL, dp1);
		vec3 T = a * d1.x + b * d2.x;
		vec3 B = a * d1.y + b * d2.y;
		float m = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
		float weit = clamp(0.03 / px, 0.0, 1.0);
		NORMAL = normalize(NORMAL + (T * m * nt.x + B * m * nt.y) * 0.7 * weit);
	}
	ALBEDO = col;
	ROUGHNESS = rauh;
	METALLIC = metall;
	SPECULAR = glanz;
	AO = offen;
	AO_LIGHT_AFFECT = 0.0;
	if (!aussen) {
		// Am Anfang einer schräg angeschnittenen Röhre fehlen vorn die Leuchten: COLOR.b bis 0,5 nimmt ihr Licht zurück (tunnel_bramsch.gd)
		float e = gebacken ? COLOR.b * 4.0 : leuchten(s, UV2, n2);
		float vorne = gebacken ? 1.0 : 1.0 - 2.0 * clamp(COLOR.b, 0.0, 0.5) * mix(1.0, 0.15, night);      // nachts erhellen echte Lichtquellen auch die Straße davor
		// Streulicht von Wänden und Fahrbahn, Einsichtstrecke am Tag heller
		e = e * 0.75 + (n2.y < -0.5 ? 0.24 : (n2.y > 0.5 ? 0.26 : 0.16));           // Decke und Boden bekommen viel Rückwurf
		float einsicht = 1.0 + 2.6 * exp(-tiefe / 38.0) * (1.0 - night);
		vec3 licht = lampe * e * kraft * einsicht * mix(1.0, 0.55, night) * vorne;
		EMISSION = col * (1.0 - metall * 0.5) * licht;
		RADIANCE = vec4(lampe * kraft * 0.045 * einsicht, 1.0 - offen);
		IRRADIANCE = vec4(vec3(0.0), 1.0 - offen);
	}
}

void light() {
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float att = ATTENUATION;
	if (LIGHT_IS_DIRECTIONAL) {
		// Das Licht von unten (Ersatz für Bodenrückwurf) hat keinen Schatten und gehört nicht in die Röhre
		att *= (INV_VIEW_MATRIX * vec4(LIGHT, 0.0)).y > 0.0 ? v_sonne : v_himmel;
	}
	DIFFUSE_LIGHT += nl * att * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float a = ROUGHNESS * ROUGHNESS;
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float nv = clamp(dot(NORMAL, VIEW), 0.02, 1.0);
	float d = nh * nh * (a * a - 1.0) + 1.0;
	float ggx = a * a / (PI * d * d);
	float vis = 0.25 / mix(nl * nv, 0.5 * (nl + nv), a * 0.5 + 0.4);
	SPECULAR_LIGHT += ggx * min(vis, 4.0) * 0.04 * nl * att * LIGHT_COLOR / PI * SPECULAR_AMOUNT;
}
