shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Bausatz der Wertstoffhöfe (scripts/wertstoff.gd, tools/blender/wertstoff/satz.py). Ein Werkstoff für Mulden, Behälter, Fahrzeuge und Füllungen:
//   COLOR.rgb   Wurzel der linearen Farbe mal Verdeckung
//   COLOR.a     Art / 15: 0 Lack in Stückfarbe, 1 Lack fest, 2 matt, 3 blanke Innenseite, 4 Aufkleber, 5 Nummer des Stücks, 6 Tafel des Stücks, 7 Kunststoff, 8 Betonplatte, 9 Scheibe
//   UV          Lage im Schilderblatt (Arten 4 bis 6), bei Art 8 Meter längs und quer ab der Mittellinie der Platte
//   INSTANCE_CUSTOM  Stückfarbe (linear), a Feldnummer
// Mulden sind selten frisch lackiert: Rost sitzt an Kanten und am Boden, innen ist die Farbe abgescheuert, die Sonne bleicht sie aus.

global uniform float wetness;
global uniform float night;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D blatt_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

varying flat vec4 stueck;
varying flat vec2 los;
varying vec3 op;
varying vec3 on;

void vertex() {
	stueck = INSTANCE_CUSTOM;
	los = fract(MODEL_MATRIX[3].xz * vec2(0.371, 0.593));
	op = VERTEX;
	on = NORMAL;
}

void fragment() {
	int art = int(COLOR.a * 15.0 + 0.5);
	vec3 c = COLOR.rgb * COLOR.rgb;
	bool stahl = art == 0 || art == 1 || art >= 4 && art <= 6;
	if (art != 1 && art != 2 && art != 3 && art < 8) {
		c *= stueck.rgb;
	}
	// Muster in den Ebenen des Stücks, damit es beim Stapeln nicht mitwandert
	vec3 an = abs(on);
	vec2 p = an.x > an.y && an.x > an.z ? op.zy : (an.z > an.y ? op.xy : op.xz);
	vec2 q = p + los * 7.0;
	float gross = texture(noise_tex, q * 0.17).r;
	float mittel = texture(noise_tex, q * 0.63 + 0.37).r;
	float fein = texture(noise_tex, q * 2.9 + 0.71).r;
	float rauh = 0.46;
	float metall = 0.0;
	if (stahl) {
		// ausgebleicht, oben mehr als an den Flanken
		float fahl = clamp(0.20 + 0.5 * (gross - 0.5) + 0.20 * max(on.y, 0.0) + 0.25 * (los.x - 0.5), 0.0, 0.6);
		float grau = dot(c, vec3(0.3, 0.55, 0.15));
		c = mix(c, mix(vec3(grau), c, 0.62) * 1.08 + 0.012, fahl);
		// Läufer: senkrecht gezogene Streifen auf den Wänden
		float lauf = texture(noise_tex, vec2(q.x * 1.9, q.y * 0.09)).r;
		// Heller Lack ist gepflegt (Bürocontainer, Silos): dort nur ein Hauch
		float gepflegt = art == 1 ? 0.7 : smoothstep(0.10, 0.34, min(stueck.g, stueck.b));
		c *= mix(1.0, mix(0.66, 0.92, gepflegt), smoothstep(0.56, 0.78, lauf) * (1.0 - abs(on.y)));
		// Rost: wenige Stellen auf der Fläche, mehr am Boden. Heller Lack (Bürocontainer, Silos, Kleidercontainer) ist gepflegt, auf ihm wirkte
		// dasselbe Muster wie Tarnfarbe
		float rost = smoothstep(0.66, 0.84, mittel * 0.50 + fein * 0.34 + 0.20 * los.y + 0.20 * (1.0 - smoothstep(0.0, 0.5, op.y)));
		rost *= art == 1 ? 0.10 : (art == 6 ? 0.0 : 1.0 - 0.94 * smoothstep(0.10, 0.34, min(stueck.g, stueck.b)));
		c = mix(c, vec3(0.135, 0.052, 0.021) * (0.6 + 0.9 * fein), rost * 0.80);
		rauh = mix(0.40 + 0.22 * fahl, 0.90, rost);
	} else if (art == 2) {
		c *= 0.80 + 0.42 * fein;
		rauh = 0.92;
	} else if (art == 3) {
		// Innenseite: Lackreste oben, darunter blanker und rostiger Stahl
		float rest = smoothstep(0.50, 0.62, mittel * 0.6 + gross * 0.4 + 0.10 * (op.y - 0.9));
		vec3 blech = mix(vec3(0.085, 0.045, 0.028), vec3(0.12, 0.115, 0.11), smoothstep(0.42, 0.66, fein));
		c = mix(blech * (0.6 + 0.8 * mittel), stueck.rgb * 0.55, rest * 0.75) * c * 2.2;
		rauh = 0.78;
		metall = 0.25;
	} else if (art == 8) {
		// Ortbeton in Feldern von 3 m: Tonwert je Feld, dunkle Fugen, zwei Reifenspuren und Tropfstellen dazwischen
		vec2 pl = vec2(UV.x / 3.0, UV.y / 3.0 + 0.5);
		vec2 nr = floor(pl);
		vec2 fd = (0.5 - abs(fract(pl) - 0.5)) * 3.0;
		float weich = max(fwidth(UV.x), fwidth(UV.y));
		float fuge = (1.0 - smoothstep(0.008, 0.022 + weich, min(fd.x, fd.y))) * clamp(0.03 / (weich + 0.01), 0.0, 1.0);
		float spur = (1.0 - smoothstep(0.10, 0.34, abs(abs(UV.y) - 0.90 + 0.10 * (gross - 0.5)))) * (0.45 + 0.55 * smoothstep(0.35, 0.62, texture(noise_tex, UV * vec2(0.05, 0.6)).r));
		float tropf = smoothstep(0.60, 0.74, mittel * 0.6 + fein * 0.4) * (1.0 - smoothstep(0.15, 0.55, abs(UV.y)));
		c *= (0.88 + 0.24 * fract(sin(dot(nr, vec2(12.99, 78.23))) * 43758.5)) * (0.74 + 0.52 * gross) * (0.84 + 0.32 * fein);
		c *= mix(1.0, 0.60, max(spur * 0.75, tropf * 0.8)) * mix(1.0, 0.38, fuge);
		rauh = 0.90;
	} else if (art == 9) {
		rauh = 0.07;
	} else {
		float fahl = clamp(0.10 + 0.35 * (gross - 0.45), 0.0, 0.4);
		c = mix(c, vec3(dot(c, vec3(0.333))) * 1.2 + 0.01, fahl);
		rauh = 0.52 + 0.2 * fein;
	}
	if (art >= 4 && art <= 6) {
		vec2 uv = UV;
		int nr = int(stueck.a + 0.5);
		if (art == 5) {
			uv += vec2(float(nr % 8) * 0.125, float(nr / 8) * 80.0 / 1024.0);
		} else if (art == 6) {
			uv += vec2(float(nr % 8) * 0.125, float(nr / 8) * 320.0 / 1024.0);
		}
		vec4 b = texture(blatt_tex, uv);
		float ao = max(dot(COLOR.rgb, COLOR.rgb) / 3.0, 0.3);
		c = mix(c, b.rgb * ao * (0.80 + 0.25 * mittel), b.a);
		rauh = mix(rauh, 0.5, b.a);
	}
	// Straßenschmutz steigt vom Boden auf
	float dreck = art >= 8 ? 0.0 : (1.0 - smoothstep(0.05, 0.75 + 0.5 * gross, op.y)) * (0.35 + 0.5 * mittel);
	c = mix(c, vec3(0.105, 0.092, 0.072), clamp(dreck * (art == 2 || art == 3 ? 0.25 : 0.62), 0.0, 0.8));
	rauh = mix(rauh, 0.9, dreck * 0.5);
	float nass = wetness * (0.55 + 0.45 * max((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y, 0.0));
	ALBEDO = min(c, vec3(0.7)) * mix(1.0, art == 2 || art == 3 ? 0.55 : 0.78, nass);
	ROUGHNESS = clamp(mix(rauh, art == 2 ? 0.45 : 0.14, nass * 0.85), 0.08, 1.0);
	METALLIC = metall;
	SPECULAR = art == 2 ? 0.3 : 0.5;
}
