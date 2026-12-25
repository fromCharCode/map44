shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Gemalte Chinoiserien der Pillnitzer Palais. Der Bilderbogen (tools/blender/pillnitz/malerei.py) trägt nur Masken: R Figur, G helle
// Binnenzeichnung, B Boden und Wolken. Die vier Farben kommen vom Werkstoff, so zeigt ein Bild Friese auf Rot, auf Ocker und helle Felder.
// Eckpunktfarbe und Anstrahlung wie in landmark_stone.

global uniform float wetness;

uniform sampler2D bogen_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 c_grund = vec3(0.30, 0.035, 0.022);
uniform vec3 c_figur = vec3(0.13, 0.16, 0.22);
uniform vec3 c_licht = vec3(0.32, 0.36, 0.42);
uniform vec3 c_boden = vec3(0.50, 0.30, 0.10);
uniform float rau = 0.86;
uniform float flut = 0.0;
uniform vec3 flut_farbe : source_color = vec3(1.0, 0.69, 0.39);
uniform float flut_kraft = 0.013;
uniform float vom_boden = 0.15;                 // Anteil des Sonnenlichts, den Pflaster und Rasen gegen Untersichten zurückwerfen

varying vec3 wpos;
varying float unten;                            // 0 an der Wand, 1 an waagerechten Untersichten

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	unten = clamp(-(MODEL_MATRIX * vec4(NORMAL, 0.0)).y, 0.0, 1.0);
}

void fragment() {
	vec3 m = texture(bogen_tex, UV).rgb;
	vec2 p = vec2(wpos.x + wpos.z, wpos.y);
	float g1 = texture(noise_tex, p * 0.06).r;
	float g2 = texture(noise_tex, p * vec2(0.55, 0.35) + 0.3).r;
	float g3 = texture(noise_tex, p * 2.3).r;
	// Kalkfarbe liegt ungleich dick: Figuren sind stellenweise durchscheinend, der Grund ist wolkig
	float deck = mix(0.72, 1.0, smoothstep(0.30, 0.62, g2));
	vec3 col = mix(c_grund, c_boden, m.b * deck);
	col = mix(col, c_figur, m.r * deck);
	col = mix(col, c_licht, m.g * 0.85 * deck);
	col *= 0.80 + 0.26 * g1 + 0.18 * g3;
	col *= mix(0.80, 1.0, smoothstep(0.05, 0.75, COLOR.r));
	ALBEDO = col * mix(1.0, 0.78, wetness * 0.5);
	ROUGHNESS = rau;
	// Die Hohlkehlen schauen nach unten, das Umgebungslicht kommt dort aus der dunklen unteren Halbkugel des Himmels und die Bilder
	// verschwinden. In Wirklichkeit hellt sie das Pflaster auf. Deshalb zählt für das Licht eine fast senkrechte Fläche
	vec3 n = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	if (n.y < 0.0) {
		n.y = -min(-n.y, 0.10 + 0.20 * length(n.xz));
		NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	}
	SPECULAR = 0.3;
	AO = mix(1.0, COLOR.r, 0.35);
	AO_LIGHT_AFFECT = 0.12;
	if (flut > 0.001) {
		float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
		EMISSION = col * flut_farbe * (e * flut * flut_kraft * 14.0);
	}
}

// Matte Kalkfarbe ohne Glanz. Das vom Boden zurückgeworfene Licht hängt an der Sonne selbst (Tageszeit, Wolken) und nicht am Schatten:
// Die Kehle liegt immer im Schatten des eigenen Dachs, der Platz davor nicht. Auf Fotos ist ihr Rot vier- bis fünfmal heller als ohne diesen Anteil
void light() {
	float d = clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION;
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 oben = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		d += vom_boden * unten * clamp(dot(LIGHT, oben) * 1.4, 0.0, 1.0);
	}
	DIFFUSE_LIGHT += d * LIGHT_COLOR / PI;
}
