shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;

// Dünne Teile der Schiffe: Geländerrohre, Pfosten, Wanten und das Drahtnetz. Rohre schmaler als ein Bildpunkt werden auf
// Bildpunktbreite gezogen und dafür durchscheinend (Deckung = wahre / gezeichnete Breite). So steht das Geländer auch auf
// 300 m ruhig, statt zu flimmern oder zu verschwinden. COLOR.a = Halbmesser / 0,2 m.

global uniform float wetness;
uniform vec3 weiss : source_color = vec3(0.86, 0.86, 0.84);

varying flat int stoff;
varying flat float band;
varying float deckung;

const float WEITE = 0.042;          // Maschenweite des Netzes
const float DRAHT = 0.0032;
uniform vec3 gruen : source_color = vec3(0.08, 0.40, 0.26);
uniform bool anleger = false;       // Geländer am Ufer: verzinkt, in Blasewitz blaugrau

void vertex() {
	stoff = int(COLOR.r * 255.0 / 8.0 + 0.5);
	deckung = 1.0;
	band = COLOR.b;
	if (stoff != 31) {
		float d = max(-(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z, 0.05);
		float punkt = 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);      // die Matrix enthält die Spiegelung der Bildachse
		float r = COLOR.a * 0.2;
		float mindest = punkt * 0.55;
		VERTEX += NORMAL * max(mindest - r, 0.0);
		deckung = clamp(r / mindest, 0.0, 1.0);
	}
}

float leisten(float x, float px, float k) {
	// Deckung einer Lattenschar mit Teilung 1 und Lattenbreite k, über den Bildpunkt gemittelt
	float a = x - px * 0.5;
	float b = x + px * 0.5;
	return clamp(((floor(b) * k + min(fract(b), k)) - (floor(a) * k + min(fract(a), k))) / max(b - a, 1e-5), 0.0, 1.0);
}

float linien(float x, float px) {
	// Anteil der Drahtbreite je Bildpunkt über die Maschenfolge gemittelt
	float a = (x - px * 0.5) / WEITE;
	float b = (x + px * 0.5) / WEITE;
	float k = DRAHT / WEITE;
	return clamp(((floor(b) * k + min(fract(b), k)) - (floor(a) * k + min(fract(a), k))) / max(b - a, 1e-5), 0.0, 1.0);
}

void fragment() {
	vec3 col = weiss * 0.9;
	float al = deckung;
	float rough = 0.34;
	if (stoff == 31) {
		vec2 q = vec2(UV.x + UV.y, UV.x - UV.y) * 0.7071;
		vec2 px = max(fwidth(q), vec2(1e-4));
		float a = linien(q.x, px.x);
		float b = linien(q.y, px.y);
		al = a + b - a * b;
		// flach gesehen decken die Drähte mehr zu
		al = min(al / max(abs(dot(NORMAL, VIEW)), 0.22), 0.8);
		col = vec3(0.50, 0.50, 0.49);
		rough = 0.5;
		if (band > 0.9) {
			// Fernstufe: Pfosten, Rohre und Netz zusammengefasst
			al = clamp(0.21 / max(abs(dot(NORMAL, VIEW)), 0.3), 0.0, 0.6);
			col = vec3(0.62);
		} else if (band > 0.5) {
			// Fernstufe der Reling mit Scherengitter: Latten hell, Handlauf und Mittelholz braun
			float h = smoothstep(0.90, 0.98, UV.y) + smoothstep(0.52, 0.56, UV.y) * (1.0 - smoothstep(0.64, 0.68, UV.y));
			al = clamp(mix(0.36, 0.95, h) / max(abs(dot(NORMAL, VIEW)), 0.5), 0.0, 0.95);
			col = mix(vec3(0.36, 0.33, 0.27), vec3(0.10, 0.035, 0.014), h);
		} else if (band > 0.2) {
			// Scherengitter: gekreuzte Holzlatten, steile Rauten von 12 cm Breite und 28 cm Höhe
			vec2 r = vec2(UV.x / 0.12 + UV.y / 0.28, UV.x / 0.12 - UV.y / 0.28);
			vec2 p = max(fwidth(r), vec2(1e-3));
			float c = leisten(r.x, p.x, 0.17);
			float d = leisten(r.y, p.y, 0.17);
			al = c + d - c * d;
			// Latten sind 6 mm dick: schräg gesehen decken sie mehr
			al = min(al * mix(1.0, 1.7, 1.0 - abs(dot(NORMAL, VIEW))), 1.0);
			col = mix(vec3(0.50, 0.46, 0.38), vec3(0.40, 0.36, 0.29), step(c, 0.5)) * mix(0.85, 1.05, fract(sin(floor(r.x) * 12.9) * 437.0));
			rough = 0.55;
		}
	} else if (stoff == 10) {
		col = vec3(0.02);
	} else if (stoff == 2 || stoff == 3) {
		col = gruen;
	} else if (stoff == 17) {
		col = vec3(0.45, 0.42, 0.36);
		rough = 0.8;
	} else if (anleger && stoff == 6) {
		col = vec3(0.115, 0.034, 0.012);
	} else if (anleger && stoff == 22) {
		col = band > 0.65 && band < 0.82 ? vec3(0.17, 0.23, 0.29) : vec3(0.36, 0.37, 0.38);
		rough = 0.42;
	}
	if (!FRONT_FACING) {
		// Rohre sind geschlossen. Ohne Tiefenschreiben übermalte ihre Rückwand sonst stellenweise die Vorderseite (schwarze Stücke)
		if (stoff != 31) {
			discard;
		}
		NORMAL = -NORMAL;
	}
	ALBEDO = col;
	ROUGHNESS = mix(rough, 0.16, wetness * 0.7);
	SPECULAR = 0.5;
	ALPHA = al;
}
