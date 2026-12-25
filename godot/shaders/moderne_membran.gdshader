shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled, specular_occlusion_disabled;

// Dachhaut des Hauptbahnhofs: Glasfasergewebe, durch das rund ein Achtel des Tageslichts fällt. Außen weiß mit Schmutzfahnen, von
// innen leuchtet die Haut selbst, die Binder stehen dunkel davor. Der Durchgang des Lichts wird aus Sonnenstand und Himmel gerechnet:
// Die Unterseite liegt für die Schattenkarte immer im Schatten der eigenen Oberseite.
// Dieselbe Rechnung dient dem Folienkissen und den gläsernen Schlitzoberlichtern.
//   UV in Metern (u entlang der Halle, v am Querschnitt), COLOR.r Verdeckung, COLOR.a gebackenes Lampenlicht

global uniform float wetness;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.70, 0.695, 0.665);        // linear
uniform float rau = 0.55;
uniform float spiegel = 0.35;
uniform float durchlass = 0.13;
uniform float streut = 1.0;                           // klares Glas streut das Sonnenlicht nicht in den Raum
uniform float schmutz = 1.0;
uniform float naht = 2.35;                            // Bahnenbreite des Gewebes in Metern, 0 = keine Nähte
uniform bool innen = false;                           // eigene Lage für die Unterseite, ihre Normale zeigt in die Halle
// setzt moderne.gd mit der Uhrzeit
uniform vec3 sonne = vec3(0.0, 1.0, 0.0);
uniform vec3 sonne_licht = vec3(3.0);
uniform vec3 himmel = vec3(0.7, 0.8, 1.0);
uniform float lampen = 0.0;
uniform vec3 lampe = vec3(1.0, 0.93, 0.80);

varying vec3 v_w;
varying vec3 v_n;

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 na = normalize(v_n) * (innen ? -1.0 : 1.0);
	bool unten = innen || !FRONT_FACING;
	float ao = COLOR.r;
	// Schweißnähte quer zur Halle, auf Bildpunktbreite gemittelt
	float n = 0.0;
	if (naht > 0.0) {
		float f = max(fwidth(UV.x), 0.0005);
		float q = abs(fract(UV.x / naht + 0.5) - 0.5) * naht;
		n = clamp((0.03 + 0.5 * f - q) / f, 0.0, 1.0) * min(1.0, 0.06 / f);
	}
	float wolke = texture(noise_tex, UV * vec2(0.05, 0.035)).r;
	float fahne = texture(noise_tex, UV * vec2(0.33, 0.022) + 0.3).r;
	vec3 col = farbe;
	vec3 licht = vec3(0.0);
	float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
	if (unten) {
		vec3 durch = sonne_licht * (max(dot(na, sonne), 0.0) * streut) + himmel * (0.6 + 0.4 * na.y);
		licht = durch * durchlass * mix(1.0, 0.66, n) * mix(0.90, 1.08, wolke);
		col *= mix(1.0, 0.94, n);
		licht += col * lampe * (e * lampen);
	} else {
		// Regen spült die Buckel frei und lässt in den Mulden und an den Rändern Ruß zurück
		float s = schmutz * clamp(0.30 * smoothstep(0.42, 0.75, fahne) + 0.35 * smoothstep(0.45, 0.8, wolke) + 0.55 * (1.0 - ao), 0.0, 1.0);
		col *= mix(vec3(1.0), vec3(0.62, 0.60, 0.55), s) * mix(1.0, 0.90, n);
		licht = lampe * (lampen * durchlass * 0.30);
	}
	ALBEDO = col * (unten ? 1.0 : mix(1.0, 0.85, wetness));
	ROUGHNESS = unten ? max(rau, 0.5) : rau * mix(1.0, 0.45, wetness * step(0.2, rau));
	SPECULAR = spiegel;
	AO = ao;
	AO_LIGHT_AFFECT = 0.1;
	EMISSION = licht;
}
