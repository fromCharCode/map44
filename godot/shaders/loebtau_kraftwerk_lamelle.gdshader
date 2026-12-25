shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Wetterschutzlamellen an Lüftungsfeldern: eine ebene Fläche, die Tiefe entsteht je Bildpunkt aus dem Blickwinkel. Die Hauptfelder sind bis
// 57 m lang, einzeln modellierte Lamellen flimmerten schon aus hundert Metern.
//   UV in Metern, COLOR.r Verdeckung

global uniform float wetness;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.030, 0.029, 0.028);
uniform vec3 grund = vec3(0.004);                     // Schwärze zwischen den Lamellen
uniform float teilung = 0.165;                        // Abstand der Lamellen
uniform float tiefe = 0.15;
uniform float neigung = 0.85;                         // Anstieg nach innen: Regen läuft nach außen ab
uniform float kante = 0.022;                          // sichtbare Stirnseite
uniform vec2 pfosten = vec2(2.36, 0.05);              // Abstand und Breite der Halter dahinter
uniform float rau = 0.55;

varying vec3 v_w;
varying vec3 v_n;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 rd = normalize(v_w - CAMERA_POSITION_WORLD);
	vec3 n = normalize(v_n);
	float hin = max(-dot(rd, n), 0.04);
	float steig = rd.y / hin;                          // Höhengewinn des Blicks je Meter Tiefe
	float fw = max(fwidth(UV.y), 0.0005);
	float v = fract(UV.y / teilung) * teilung;
	// Blick trifft entweder die Oberseite der Lamelle darunter oder die Unterseite der darüber
	float rel = neigung - steig;
	float t = rel > 0.0 ? v / max(rel, 0.001) : (teilung - v) / max(-rel, 0.001);
	float tr = 1.0 - smoothstep(tiefe * 0.96, tiefe, t);
	float innen = clamp(t / tiefe, 0.0, 1.0);
	float hell = rel > 0.0 ? mix(1.05, 0.28, innen) : mix(0.42, 0.08, innen);
	vec3 c = mix(grund, farbe * hell, tr);
	float stirn = clamp((kante + 0.5 * fw - v) / fw, 0.0, 1.0);
	c = mix(c, farbe * 1.25, stirn);
	// Aus der Ferne der Mittelwert über eine Teilung, sonst flimmert das Feld
	float weit = smoothstep(0.30, 0.75, fw / teilung);
	c = mix(c, mix(farbe * 0.62, farbe * 0.30, smoothstep(0.0, 1.2, steig)), weit);
	if (pfosten.x > 0.0) {
		float fx = max(fwidth(UV.x), 0.0005);
		float q = abs(fract(UV.x / pfosten.x) - 0.5) * pfosten.x;
		c *= 1.0 - 0.30 * clamp((pfosten.y * 0.5 + 0.5 * fx - q) / fx, 0.0, min(1.0, pfosten.y / fx));
	}
	float gr = texture(noise_tex, UV * vec2(0.05, 0.02) + 0.13).r;
	c *= 0.86 + 0.28 * gr;
	ALBEDO = c;
	// Die Oberseiten blicken zum Himmel, die Fläche soll deshalb nicht wie eine glatte Tafel spiegeln
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz * mix(0.45 * (rel > 0.0 ? 1.0 : -0.4), 0.25, weit));
	ROUGHNESS = mix(rau, rau * 0.7, wetness * 0.6);
	SPECULAR = 0.35;
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.5;
}
