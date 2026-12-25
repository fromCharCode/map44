shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Fensterscheiben der Wahrzeichen. Rahmen und Sprossen sind Geometrie, hier entstehen Spiegelbild, Vorhang und der Raum dahinter.
// Eine einfache dunkle Fläche spiegelt nur vier Prozent und stand als schwarzes Loch in der Wand. Zwei Scheiben mit je zwei
// Glasflächen werfen rund ein Siebtel zurück, das zeigen auch die Fotos: grau und blau vom Himmel, nicht schwarz.
// Eckpunktfarbe aus lmlib.py, glasflaeche: R Umgebungsverdeckung, G Höhe im Fenster 0..1, B Kennung des Fensters (0 = ältere Modelle
// ohne Kennung, untere Hälfte = Kirchen und Türme, beide ohne Vorhänge). UV in Metern.

global uniform float night;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 spiegel = vec3(0.135, 0.145, 0.150);     // Rückwurf bei senkrechtem Blick, leicht grünlich
uniform float vorhang = 0.34;                         // Anteil der Fenster mit weißem Vorhang oder Rollo
uniform float licht = 0.0;                            // > 0: Saal mit Abendlicht (Foyer der Oper)
uniform vec3 licht_farbe : source_color = vec3(1.0, 0.70, 0.36);
uniform float flut = 0.0;                             // Anstrahlung 0..1 (Landmarks.set_night)

varying vec3 wpos;
varying vec3 wnorm;

float zufall(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	return fract(p * (p + p));
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(wnorm);
	if (!FRONT_FACING) {
		n = -n;
	}
	vec3 blick = normalize(wpos - CAMERA_POSITION_WORLD);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	vec3 rd = vec3(dot(blick, t), blick.y, max(-dot(blick, n), 0.05));
	float kenn = floor(COLOR.b * 255.0 + 0.5);
	bool bekannt = kenn > 2.0;
	float id = bekannt ? zufall(kenn * 7.3 + 1.7) : 0.5;

	// Jedes Fenster sitzt minimal schief, altes Glas zieht Schlieren: Das Spiegelbild bricht von Fenster zu Fenster
	vec2 schief = bekannt ? (vec2(zufall(kenn * 3.1 + 5.0), zufall(kenn * 5.7 + 9.0)) - 0.5) * 0.05 : vec2(0.0);
	schief += (texture(noise_tex, UV * vec2(0.31, 0.23) + id).rg - 0.5) * 0.035;
	vec3 gn = normalize(n + t * schief.x + vec3(0.0, schief.y, 0.0));

	// Raum: Der Blick trifft drei Meter hinter der Scheibe auf Wände und Decke, oben fällt weniger Tageslicht hin
	float day = 1.0 - night;
	vec2 hinten = UV + rd.xy / rd.z * 3.0;
	float w = texture(noise_tex, hinten * 0.043 + id * 3.0).r;
	float tief = clamp(1.0 - 0.5 * COLOR.g + 0.35 * rd.y, 0.35, 1.25);
	vec3 raum = mix(vec3(0.007, 0.0075, 0.008), vec3(0.034, 0.030, 0.024), smoothstep(0.32, 0.72, w)) * tief * day;

	// weißer Stoff kurz hinter dem Glas: ganz zugezogen oder als Rollo verschieden weit herabgelassen
	float stoff = 0.0;
	if (kenn > 127.0 && id < vorhang) {
		float unten = id < vorhang * 0.45 ? 0.0 : mix(0.25, 0.80, zufall(kenn * 11.0 + 3.0));
		float px = max(fwidth(COLOR.g), 0.002);
		stoff = smoothstep(unten - px, unten + px, COLOR.g + rd.y / rd.z * 0.03);
	}
	float falte = 0.86 + 0.14 * sin(UV.x * 38.0 + 3.0 * sin(UV.x * 7.0 + id * 20.0)) * (1.0 - smoothstep(0.01, 0.06, fwidth(UV.x)));

	// Die Scheibe rechnet als Spiegel mit schwachem Rückwurf (metallisch, dunkel), der Stoff dahinter als matte Fläche mit Glanz
	ALBEDO = mix(spiegel, vec3(0.30, 0.31, 0.295) * falte, stoff);
	METALLIC = 1.0 - stoff;
	SPECULAR = 0.9;
	ROUGHNESS = 0.05;
	EMISSION = raum * (1.0 - stoff);
	AO = mix(1.0, COLOR.r, 0.55);
	NORMAL = normalize((VIEW_MATRIX * vec4(gn, 0.0)).xyz);

	// Flache Spiegelstrahlen treffen in den Höfen und Straßen auf die Häuser gegenüber, nicht auf den hellen Himmelsrand
	vec3 r = reflect(blick, gn);
	float haus = 1.0 - smoothstep(0.20, 0.40, r.y + 0.10 * (texture(noise_tex, vec2(atan(r.x, r.z) * 1.9, 0.3)).r - 0.5));
	vec3 wand = mix(vec3(0.17, 0.155, 0.135), vec3(0.30, 0.265, 0.21), smoothstep(-0.05, 0.20, r.y));
	RADIANCE = vec4(wand * (0.42 * day + 0.006), haus * 0.72);

	if (licht > 0.0) {
		EMISSION += licht_farbe * (licht * flut);
	}
}
