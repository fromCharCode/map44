shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Formsteine der Neuen Synagoge: sandfarbener Betonwerkstein, 1,23 x 0,60 m. landmark_stone.gdshader zeichnet Wolken und dunkle
// Ablauffahnen quer über alle Steine wie auf altem Sandstein, auf den Fotos ist die Fläche aber sauber und nur jeder Stein für sich
// getönt: zwischen rötlich und grünlich-grau, einzelne deutlich heller. Streuung an 1.400 Stellen eines Fotos gemessen:
// Helligkeit 7,5 %, Grün zu Rot 0,77 +/- 0,043, Blau zu Rot 0,55 +/- 0,050, beide laufen gemeinsam (Korrelation 0,9).
//   UV in Metern, COLOR.r Verdeckung, COLOR.b je Stein ein fester Wert (synlib.py, _ton), dazu Zuschlag für Feuchte, COLOR.a Anstrahlung

global uniform float wetness;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D fleck_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D korn_tex : filter_linear_mipmap_anisotropic, repeat_enable;      // Normalen (nur XY)
uniform vec3 c_hell = vec3(0.475, 0.368, 0.236);
uniform vec3 c_mittel = vec3(0.475, 0.368, 0.236);    // Mittelwert der Steine
uniform vec3 c_dunkel = vec3(0.110, 0.115, 0.070);    // feuchter Fuß der Nordseite
uniform float rau = 0.90;
uniform float flut = 0.0;                             // Anstrahlung 0..1, setzt moderne.gd
uniform vec3 flut_farbe : source_color = vec3(1.0, 0.86, 0.68);
uniform float flut_kraft = 0.013;

varying flat float v_stein;
varying vec3 v_w;
varying vec3 v_n;

float h21(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// Summe zweier Zufallszahlen: die meisten Steine liegen nah am Mittel, Ausreißer sind selten. Streuung 1
vec2 streuung(vec2 s) {
	return vec2(h21(s) + h21(s + 17.0) - 1.0, h21(s + 41.0) + h21(s + 73.0) - 1.0) * 2.45;
}

void vertex() {
	v_stein = COLOR.b;
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(v_n) * (FRONT_FACING ? 1.0 : -1.0);
	float dist = length(v_w - CAMERA_POSITION_WORLD);
	float zeile = floor(UV.y / 0.6 + 0.004);
	// Nah kennt jeder Stein seinen eigenen Wert. Die Weitstufe fasst sieben Meter zusammen, dort zählt das Raster der Textur
	vec2 z = streuung(vec2(floor(v_stein * 255.0 + 0.5), zeile));
	float weit = smoothstep(150.0, 210.0, dist);
	if (weit > 0.0) {
		z = mix(z, streuung(vec2(floor(UV.x / 1.23 + 0.5 * mod(zeile, 2.0)), zeile + 300.0)), weit);
	}
	z *= 1.0 - smoothstep(500.0, 1100.0, dist);
	vec3 col = c_mittel * (1.0 + 0.075 * z.x) * (vec3(1.0) + vec3(-0.012, 0.050, 0.085) * z.y);
	float ausreisser = 1.0 - smoothstep(0.03, 0.06, v_stein);
	col = mix(col, c_mittel * vec3(1.20, 1.24, 1.30), ausreisser * (1.0 - weit));
	// Feuchte: was über das Alter des ältesten Steins hinausgeht
	float g1 = textureLod(noise_tex, UV * 0.21, 0.0).r;
	col = mix(col, c_dunkel, 0.75 * smoothstep(0.64, 0.98, v_stein) * smoothstep(0.25, 0.65, g1));
	float fein = texture(fleck_tex, UV * 0.62).g;
	float nah = 1.0 - smoothstep(6.0, 28.0, dist);
	col *= 0.93 + 0.14 * g1;
	col *= mix(1.0, 0.80 + 1.25 * fein, 0.55);         // die Betonstruktur hat im Mittel 0,16
	float ao = COLOR.r;
	col *= mix(0.80, 1.0, smoothstep(0.05, 0.70, ao));
	ALBEDO = col * mix(1.0, 0.70, wetness);
	ROUGHNESS = mix(rau, rau * 0.62, wetness);
	SPECULAR = 0.35;
	METALLIC = 0.0;
	AO = mix(1.0, ao, 0.65);
	AO_LIGHT_AFFECT = 0.12;
	vec3 wn = n;
	if (nah > 0.0 && abs(n.y) < 0.8) {
		vec2 k = texture(korn_tex, UV * 0.9).rg * 2.0 - 1.0;
		wn = normalize(n + (normalize(vec3(n.z, 0.0001, -n.x)) * k.x + vec3(0.0, k.y, 0.0)) * 0.22 * nah);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	if (flut > 0.001) {
		// gebackener Verlauf der Strahler, Rechnung wie in landmark_stone.gdshader
		vec3 l = normalize(vec3(n.x, 0.0, n.z) * 0.55 + vec3(0.0, -0.85, 0.0) + n * 0.45);
		float rel = clamp(max(dot(wn, l), 0.0) / max(dot(n, l), 0.25), 0.25, 1.8);
		float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
		EMISSION = col * flut_farbe * (e * rel * flut * flut_kraft * 14.0);
	}
}
