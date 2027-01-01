shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Flächen des World Trade Centers: Sandsteinplatten, Putz, Bleche, Granit und Kies teilen sich diesen Shader, damit nur eine Bauart übersetzt wird.
// Das Modell (tools/blender/wtc) liefert je Eckpunkt
//   UV      Lage in Metern, u entlang der Wand, v nach oben
//   COLOR.r Umgebungsverdeckung, COLOR.g Fugen an/aus (0,25 = Innenraum, das Kunstlicht brennt auch am Tag), COLOR.b Zufallswert, COLOR.a Kunstlicht bei Nacht (Untersichten, Passage)

global uniform float night;
global uniform float wetness;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 farbe = vec3(0.5);               // linear
uniform vec3 farbe2 = vec3(0.5);              // zweiter Ton einzelner Platten
uniform vec2 platte = vec2(1.0, 0.56);        // Länge und Höhe der Platten in Metern
uniform float fuge = 0.0;                     // halbe Fugenbreite in Metern, 0 = keine
uniform float versatz = 0.0;                  // Versatz jeder zweiten Schicht in Plattenlängen
uniform float ton = 0.0;                      // Streuung von Platte zu Platte
uniform float fleck = 0.12;                   // meterbreite Flecken
uniform float korn = 0.05;                    // feine Struktur in der Nähe
uniform float rau = 0.85;
uniform float metall = 0.0;
uniform vec3 licht_farbe = vec3(1.0, 0.80, 0.56);
uniform float licht_kraft = 0.6;
uniform float naesse = 1.0;                    // 0 = liegt unter einem Dach und bleibt bei Regen trocken

varying vec3 v_w;

float h21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = UV;
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 col = farbe;
	float fw = max(fwidth(uv.x), fwidth(uv.y));
	if (fuge > 0.0 && COLOR.g > 0.5) {
		vec2 p = uv / platte;
		p.x += versatz * mod(floor(p.y), 2.0);
		vec2 z = floor(p);
		float h = h21(z + 0.5);
		float nah = 1.0 - smoothstep(0.25, 0.75, fw / platte.y);
		col = mix(farbe, farbe2, h * h * 0.85 * nah + 0.28 * (1.0 - nah));
		col *= 1.0 + (h21(z + 7.3) - 0.5) * ton * nah;
		vec2 d = (0.5 - abs(fract(p) - 0.5)) * platte;       // Abstand zur nächsten Fuge
		float m = min(d.x, d.y);
		float br = max(fuge, fw * 0.5);
		float f = (1.0 - smoothstep(br - fw * 0.5, br + fw * 0.5, m)) * min(fuge / br, 1.0);
		col *= 1.0 - 0.62 * f;
	}
	vec2 q = abs(n.y) > 0.7 ? v_w.xz : vec2(uv.x, uv.y);
	float w = texture(noise_tex, q * 0.045).r;
	float w2 = texture(noise_tex, vec2(q.x * 0.31, q.y * 0.035) + 0.37).r;      // senkrechte Ablaufspuren
	col *= 1.0 + (w - 0.5) * 2.0 * fleck + (w2 - 0.5) * fleck * (abs(n.y) > 0.7 ? 0.0 : 1.2);
	float k = texture(noise_tex, q * 2.7).r;
	col *= 1.0 + (k - 0.5) * 2.0 * korn;
	// Kunstlicht tragen nur Flächen unter einem Dach (Passage, Untersichten): Sie bleiben bei Regen trocken
	float nass = wetness * naesse * (n.y > 0.5 ? 1.0 : 0.35) * (1.0 - smoothstep(0.15, 0.30, COLOR.a));
	col *= mix(1.0, n.y > 0.5 ? 0.38 : 0.55, nass * (1.0 - metall));
	ALBEDO = clamp(col * mix(0.55, 1.0, COLOR.r), vec3(0.0), vec3(0.85));
	ROUGHNESS = mix(rau, 0.28, nass * (n.y > 0.5 ? 0.85 : 0.3));
	METALLIC = metall;
	SPECULAR = 0.45;
	AO = COLOR.r;
	float brennt = COLOR.g > 0.15 && COLOR.g < 0.40 ? max(night, 0.22) : night;
	EMISSION = col * licht_farbe * (COLOR.a * COLOR.a * licht_kraft * brennt);
}
