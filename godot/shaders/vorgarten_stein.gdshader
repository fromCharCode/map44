shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Sockel, Pfeiler und Mauern der Vorgärten (vorgarten.gd). COLOR = Steinton als Albedo, die Textur gibt nur Korn und Schichtung.
// Elbsandstein dunkelt nach: Kruste in Schlieren unter der Abdeckung und am Fuß, die waagerechten Flächen wäscht der Regen heller.
// VERTEX.y ist die Höhe über dem Boden, die Felder sind entlang des Hangs geschert.

global uniform float wetness;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 mittel = vec3(0.120, 0.109, 0.100);     // mittlere Albedo der Textur, linear
uniform vec3 eigen = vec3(-1.0);                  // fester Ton statt COLOR (Klinker, Putz, Ziegelabdeckung)
uniform vec2 kachel = vec2(0.5);                  // Wiederholungen je Meter, waagerecht und senkrecht
uniform float bunt = 0.40;                        // so viel Farbe der Textur bleibt
uniform float kruste = 1.0;
uniform float hub = 1.0;                          // Streuung der Textur gegen die Schwellen von Wolken und Schlieren
uniform float fugen = 1.0;                        // Stöße der Sockelsteine, Lagerfugen der Pfeiler

varying vec3 wo;
varying vec3 wn;
varying flat vec3 ton;
varying vec2 lage;                                // Meter entlang des Felds, Höhe
varying flat float lang;

void vertex() {
	wo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	ton = eigen.r < 0.0 ? COLOR.rgb : eigen * (0.85 + 0.15 * COLOR.r / max(COLOR.g, 0.01));
	lang = length(MODEL_MATRIX[0].xyz);
	lage = vec2(VERTEX.x * lang, VERTEX.y);
}

void fragment() {
	vec3 n = normalize(wn);
	vec3 g = pow(abs(n), vec3(6.0));
	g /= g.x + g.y + g.z;
	vec2 ux = wo.zy * kachel;
	vec2 uy = wo.xz * kachel;
	vec2 uz = wo.xy * kachel;
	vec3 t = texture(albedo_tex, ux).rgb * g.x + texture(albedo_tex, uy).rgb * g.y + texture(albedo_tex, uz).rgb * g.z;
	t /= mittel;
	float hell = dot(t, vec3(0.30, 0.55, 0.15));
	vec3 col = ton * mix(vec3(hell), t, bunt) * mix(1.0, hell, 0.6);
	// Wolken von 1 bis 3 m und senkrechte Schlieren aus derselben Textur, in groben Stufen gelesen
	float quer = wo.x + wo.z;
	float wolke = textureLod(albedo_tex, vec2(quer * 0.021, wo.y * 0.05 + 0.3), 4.0).g / mittel.g;
	wolke = 1.0 + (wolke - 1.0) * hub;
	float schliere = textureLod(albedo_tex, vec2(quer * 0.55, lage.y * 0.035 + 0.7), 3.0).g / mittel.g;
	schliere = 1.0 + (schliere - 1.0) * hub;
	float w = smoothstep(0.86, 1.16, wolke);
	float s = smoothstep(0.88, 1.14, schliere);
	float oben = smoothstep(0.45, 0.8, n.y);
	float fuss = 1.0 - smoothstep(0.02, 0.30, lage.y + (schliere - 1.0) * 0.5);
	float dunkel = clamp(0.16 + 0.34 * w + 0.42 * s * (0.55 + 0.45 * w), 0.0, 0.85) * kruste;
	dunkel = mix(dunkel, dunkel * 0.35, oben);
	float grau = dot(col, vec3(0.3, 0.55, 0.15));
	col = mix(col, vec3(0.044, 0.041, 0.037) * mix(0.8, 1.3, hell - 0.5), dunkel);
	col = mix(col, vec3(grau) * vec3(1.10, 1.07, 1.0) * 1.08, oben * 0.45);                       // abgewaschen
	col = mix(col, vec3(0.055, 0.060, 0.036), clamp(fuss * (0.45 + 0.35 * w) + oben * s * w * 0.35, 0.0, 0.8));      // Algen, Moos
	// Fugen: Sockel aus drei Steinen je Feld, darüber (Pfeiler, Mauern) Schichten von 42 cm, die Stöße der Mauern im Verband
	if (fugen > 0.5 && oben < 0.5) {
		vec2 px = fwidth(lage);
		float reihe = floor((lage.y - 0.50) / 0.42);
		float auf = step(0.0, reihe);
		float quader = lang > 1.3 ? 1.0 : 0.0;
		float fx = abs(fract(lage.x / lang * 3.0 + 0.5 + auf * 0.5 * mod(reihe + 1.0, 2.0)) - 0.5) * lang / 3.0;
		float fy = min(abs(lage.y - 0.50 - reihe * 0.42), abs(lage.y - 0.92 - reihe * 0.42));
		float fuge = quader * (1.0 - smoothstep(0.003, 0.008 + px.x, fx)) * (1.0 - smoothstep(0.01, 0.05, px.x));
		fuge = max(fuge, auf * (1.0 - smoothstep(0.003, 0.007 + px.y, fy)) * (1.0 - smoothstep(0.01, 0.05, px.y)));
		col *= 1.0 - 0.5 * fuge;
	}
	ALBEDO = col * mix(1.0, 0.58, wetness);
	ROUGHNESS = mix(0.92, 0.55, wetness);
	SPECULAR = 0.3;
	// Relief der Textur, auf die Achse der Fläche gelegt
	vec3 rx = texture(normal_tex, ux).xyz * 2.0 - 1.0;
	vec3 rz = texture(normal_tex, uz).xyz * 2.0 - 1.0;
	vec3 d = vec3(0.0, rx.y, rx.x) * g.x + vec3(rz.x, rz.y, 0.0) * g.z;
	float nah = 1.0 - smoothstep(12.0, 40.0, length(VERTEX));
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + d * 0.8 * nah), 0.0)).xyz);
}
