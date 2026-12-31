shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back, specular_occlusion_disabled;

// Glasfassade der modernen Bauten aus der Ferne: eine einzige Fläche je Gebäudeseite. Pfosten, Riegel, Brüstungsbänder, Vorhänge und
// die beleuchteten Geschosse entstehen hier, flächengenau gemittelt, damit nichts flimmert und die Helligkeit zur Nahstufe passt.
//   UV in Metern, u = 0 auf einem Pfosten, v = 0 an der Unterkante; COLOR.g = Himmelsrichtung / 4 + 0,05

global uniform float night;
global uniform float lit_frac;

#include "res://shaders/moderne_spiegel.gdshaderinc"
#include "res://shaders/moderne_himmel.gdshaderinc"

uniform float glas_rau = 0.0;
uniform float toenung = 0.30;
uniform float teilung = 1.5;                          // Pfostenabstand, 0 = keine
uniform float pfosten = 0.14;
uniform vec3 rahmen : source_color = vec3(0.86);
uniform int riegel_n = 0;
uniform vec2 riegel[10];                              // Unter- und Oberkante
uniform int band_n = 0;
uniform vec2 band[6];                                 // farbig hinterlegte Brüstungen
uniform vec3 band_farbe = vec3(0.050, 0.024, 0.040);
uniform vec4 geschoss = vec4(0.0, 4.3, 0.0, 0.0);     // Fußboden, Decke des unteren und oberen Geschosses
uniform float tiefe = 11.5;
uniform vec2 vorhang = vec2(0.0);                     // Anteil zugezogener Felder unten, oben
uniform vec3 vorhang_farbe = vec3(0.34, 0.52, 0.46);
uniform vec3 wand = vec3(0.40, 0.33, 0.27);
uniform float raum_licht = 0.5;                       // setzt moderne.gd mit der Uhrzeit
uniform float tageskraft = 0.16;                      // Tageslicht hinter dem Glas; hell bei raumhoher Verglasung
uniform vec3 durch = vec3(1.0);                       // Eigenfarbe des Glases in der Durchsicht
uniform float sprosse = 0.0;                          // Abstand waagerechter Sprossen, 0 = keine
uniform float sprosse_b = 0.05;
uniform bool halle = false;                           // hinter dem Glas liegt eine Bahnsteighalle statt eines Geschosses
uniform vec3 tageslicht = vec3(0.5);                  // Helligkeit in der Halle, setzt moderne.gd wie raum_licht
uniform float lampen = 0.0;
uniform vec3 licht = vec3(1.0);                       // Farbe des Raumlichts
uniform vec3 druck = vec3(0.0);                       // aufgedrucktes Punktraster
uniform float druck_deckt = 0.0;
// gleich hohe Geschosse übereinander (Gläserne Manufaktur), ersetzt geschoss
uniform float stock = 0.0;                            // Geschosshöhe, 0 = aus
uniform float stock_ab = 0.0;                         // Höhe eines Fußbodens über BASE_HEIGHT
uniform float decke_d = 0.35;                         // Dicke der Geschossdecke
uniform vec3 decke_farbe = vec3(0.45, 0.45, 0.44);
uniform float wagen = 0.0;                            // Anteil der Stellplätze mit einem Neuwagen
uniform float platz_b = 4.3;                          // Breite eines Stellplatzes

varying vec3 v_w;
varying vec3 v_n;
varying float v_f0;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 rdw = normalize(v_w - CAMERA_POSITION_WORLD);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	vec2 f = fwidth(UV);
	float tag = 1.0 - night;
	float al = teilung > 0.0 ? gitter(UV.x, f.x, teilung, pfosten) : 0.0;
	float ri = 0.0;
	for (int i = 0; i < riegel_n; i++) {
		ri += streif(UV.y, f.y, riegel[i].x, riegel[i].y);
	}
	al = 1.0 - (1.0 - al) * (1.0 - min(ri, 1.0));
	if (sprosse > 0.0) {
		al = 1.0 - (1.0 - al) * (1.0 - gitter(UV.y, f.y, sprosse, sprosse_b));
	}
	float ba = 0.0;
	for (int i = 0; i < band_n; i++) {
		ba += streif(UV.y, f.y, band[i].x, band[i].y);
	}
	ba = min(ba, 1.0);

	// Raum: Strahl gegen Decke, Boden oder Rückwand des Geschosses
	vec3 rd = vec3(dot(rdw, t), rdw.y, max(-dot(rdw, n), 0.03));
	bool oben = geschoss.w > 0.0 && UV.y > 0.5 * (geschoss.y + geschoss.z);
	vec2 g = oben ? geschoss.zw : geschoss.xy;
	float vh = UV.y;
	float etage = oben ? 1.0 : 0.0;
	if (stock > 0.0) {
		vh = v_w.y - stock_ab;
		etage = floor(vh / stock);
		g = vec2(etage * stock, (etage + 1.0) * stock - decke_d);
	}
	float v = clamp(vh, g.x + 0.01, g.y - 0.01);
	float weg = tiefe / rd.z;
	float we = rd.y > 0.0 ? (g.y - v) / max(rd.y, 1e-4) : (g.x - v) / min(rd.y, -1e-4);
	vec3 farbe = wand;
	float hell = 0.62;
	if (we < weg) {
		weg = we;
		vec2 p = vec2(UV.x + rd.x * weg, rd.z * weg);
		if (rd.y > 0.0) {
			// Leuchtenraster 2,25 m, aus der Ferne nur noch sein Mittelwert
			vec2 q = abs(fract(p / 2.25) - 0.5) * 2.25;
			float fein = 1.0 - smoothstep(0.25, 1.0, max(f.x, f.y) * (1.0 + 0.2 * weg));
			float l = mix(0.075, step(max(q.x, q.y), 0.31) * 0.95, fein);
			farbe = vec3(0.66, 0.65, 0.62);
			hell = 0.42 + 7.0 * l;
		} else {
			farbe = vec3(0.34, 0.27, 0.23);
			hell = 0.85;
		}
	}
	float t_z = clamp(rd.z * weg / tiefe, 0.0, 1.0);
	vec3 innen = farbe * (hell * raum_licht * licht + tageskraft * tag * mix(1.0, 0.18, sqrt(t_z)));
	if (teilung > 0.0) {
		vec2 feld = vec2(floor(UV.x / teilung), etage);
		float zu = step(1.0 - (oben ? vorhang.y : vorhang.x), mh21(feld + float(int(COLOR.g * 4.0)) * 31.0));
		zu = mix(zu, oben ? vorhang.y : vorhang.x, smoothstep(0.3, 1.2, f.x / teilung));
		innen = mix(innen, vorhang_farbe * (0.55 * raum_licht * licht + 0.20 * tag), zu * 0.9);
	}
	if (stock > 0.0) {
		if (wagen > 0.0) {
			// Neuwagen stehen eine Armlänge hinter dem Glas, Front oder Heck nach außen
			vec2 p = vec2(UV.x, vh) + rd.xy / rd.z * 1.1;
			vec2 z = floor(p / vec2(platz_b, stock));
			vec2 q = p - (z + vec2(0.5, 0.0)) * vec2(platz_b, stock);
			float wu = mh21(z + 5.0);
			if (wu < wagen && floor(p.y / stock) == etage) {
				float fk = mh21(z + 19.0);
				vec3 lack = fk < 0.34 ? vec3(0.55) : (fk < 0.62 ? vec3(0.24, 0.245, 0.25) : (fk < 0.86 ? vec3(0.03) : (fk < 0.94 ? vec3(0.03, 0.09, 0.30) : vec3(0.28, 0.02, 0.02))));
				float fw = max(f.x, f.y) * 0.7 + 0.03;
				float rumpf = (1.0 - smoothstep(0.88 - fw, 0.88 + fw, abs(q.x))) * smoothstep(0.18 - fw, 0.18 + fw, q.y) * (1.0 - smoothstep(0.92 - fw, 0.92 + fw, q.y));
				float dach = (1.0 - smoothstep(0.62 - fw, 0.62 + fw, abs(q.x) + max(q.y - 1.0, 0.0) * 0.35)) * step(0.5, q.y) * (1.0 - smoothstep(1.42 - fw, 1.42 + fw, q.y));
				vec3 li = vec3(0.75 * raum_licht) * licht + vec3(0.42 * tag);
				innen = mix(innen, vec3(0.03) * li, dach);
				innen = mix(innen, lack * li, rumpf);
			}
		}
		// Stirn der Geschossdecke
		innen = mix(innen, decke_farbe * (0.5 * raum_licht * licht + 0.30 * tag), streif(vh, fwidth(v_w.y), g.y, g.y + decke_d));
	}
	if (halle) {
		// Dachhaut oben, Stahl und Bahnsteige darunter: aus der Ferne genügt der Verlauf
		vec3 dach = tageslicht + vec3(1.0, 0.93, 0.80) * (0.55 * lampen);
		innen = mix(vec3(0.16, 0.155, 0.145), vec3(0.50, 0.50, 0.485), smoothstep(-0.10, 0.45, rd.y)) * dach;
	}
	float c = clamp(rd.z, 0.0, 1.0);
	float durchlass = (1.0 - toenung) * (1.0 - 0.12 - 0.88 * pow(max(1.0 - c, 0.0), 5.0));
	float klar = (1.0 - al) * (1.0 - ba);
	ALBEDO = rahmen * al + band_farbe * ba * (1.0 - al) + (vec3(0.006) + druck) * klar;
	EMISSION = innen * durch * (durchlass * klar * (1.0 - druck_deckt));
	// Rahmenanteile dämpfen die Spiegelung, die Rauheit bleibt die des Glases (gemischt würde SDFGI den Himmel verdecken)
	ROUGHNESS = glas_rau;
	v_f0 = 0.121 * (1.0 - al);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	vec3 r = reflect(rdw, n);
	vec4 haus = gegenueber(v_w, n, t, r, int(clamp(COLOR.g * 4.0, 0.0, 3.0)), tag, lit_frac);
	if (himmel > 0.5) {
		SPECULAR = 0.0;
		EMISSION += mix(mhi_himmel(r), haus.rgb, haus.a) * ((0.121 + 0.879 * pow(max(1.0 - c, 0.0), 5.0)) * (1.0 - al));
	} else {
		SPECULAR = 0.87 * sqrt(max(1.0 - al, 0.02));
		RADIANCE = haus;
	}
}

void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * (ATTENUATION * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) / PI);
	SPECULAR_LIGHT += LIGHT_COLOR * (ATTENUATION * SPECULAR_AMOUNT * mhi_glanz(NORMAL, VIEW, LIGHT, v_f0));
}
