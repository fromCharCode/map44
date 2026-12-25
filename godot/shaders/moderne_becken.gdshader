shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Flaches Brunnenbecken mit hellem Boden (Vorplatz des Kulturpalasts). Der Wasserspiegel ist eine deckende Fläche: Den Boden 40 cm tiefer
// rechnet der Shader entlang des gebrochenen Blicks dazu, so braucht das Wasser keinen eigenen durchsichtigen Durchgang.
// UV: Meter ab der Mitte des Beckens, dort steht die Fontäne

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 grund = vec3(0.195, 0.335, 0.330);       // Boden unter Wasser
uniform vec3 schaum = vec3(0.720, 0.765, 0.775);
uniform float tief = 0.40;
uniform float kreis = 1.05;                           // Halbmesser, in dem die Strahlen zurückfallen

// Rauschen, das seitlich zieht und dabei zerfällt, statt als Muster vorbeizulaufen
float welle(vec2 p, float t) {
	return texture(noise_tex, p + vec2(t, t * 0.6)).r + texture(noise_tex, p * 1.31 + vec2(0.37 - t * 0.8, 0.11 + t * 0.5)).r - 1.0;
}

void fragment() {
	float d = length(UV);
	float bild = length(fwidth(UV));
	float nah = 1.0 - smoothstep(0.02, 0.16, bild);
	// Unruhe nimmt nach außen ab. Dazu laufen Ringe von der Fontäne zum Rand
	float kraft = mix(1.0, 0.30, smoothstep(kreis * 0.8, 3.0, d));
	const float e = 0.02;
	float t = TIME * 0.045;
	float h0 = welle(UV * 0.55, t);
	vec2 g = vec2(welle((UV + vec2(e, 0.0)) * 0.55, t) - h0, welle((UV + vec2(0.0, e)) * 0.55, t) - h0) / e * 0.085;
	g += normalize(UV + vec2(1e-4)) * sin(d * 17.0 - TIME * 7.5) * 0.10 * exp(-d * 0.55) * smoothstep(kreis * 0.6, kreis, d);
	g *= kraft * nah;
	vec3 wn = normalize(vec3(-g.x, 1.0, -g.y));
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	// Snellius: Der Blick knickt zum Lot, deshalb wirkt das Becken flacher, als es ist
	vec3 b = refract(-v, wn, 0.75);
	vec3 bl = b * (tief / max(-b.y, 0.25));
	// Drehung des Bauwerks herausrechnen, UV liegt in Hausachsen
	vec2 lok = (inverse(mat3(MODEL_MATRIX)) * bl).xz;
	vec2 p = UV + lok;
	// Lichtnetz der Wellen auf dem Boden: helle Linien, wo sich zwei Rauschfelder kreuzen
	float n1 = texture(noise_tex, p * 0.42 + vec2(TIME * 0.021, TIME * 0.013)).r;
	float n2 = texture(noise_tex, p * 0.47 - vec2(TIME * 0.017, TIME * 0.023)).r;
	float netz = 1.0 - smoothstep(0.0, 0.085, abs(n1 - n2));
	vec3 col = grund * (0.78 + 0.45 * texture(noise_tex, p * 0.13).r);
	col *= 0.86 + 0.95 * netz * netz * nah;
	// zur Beckenwand hin Schatten und Algen
	vec2 rand = vec2(2.89, 2.97) - abs(p);
	col *= mix(vec3(0.42, 0.50, 0.44), vec3(1.0), smoothstep(-0.10, 0.45, min(rand.x, rand.y)));
	// Gischt am Fuß der Strahlen
	float s = welle(UV * 1.7, TIME * 0.16);
	float gischt = (1.0 - smoothstep(kreis * 0.55, kreis * 1.35, d + s * 0.45));
	gischt = max(gischt * smoothstep(-0.35, 0.35, s + 0.2), 0.35 * smoothstep(0.30, 0.62, s) * (1.0 - smoothstep(1.0, 2.6, d)));
	ALBEDO = mix(col, schaum, clamp(gischt, 0.0, 0.92));
	ROUGHNESS = mix(0.07 + 0.16 * smoothstep(0.02, 0.2, bild), 0.70, clamp(gischt, 0.0, 1.0));
	SPECULAR = 0.35;                                   // Wasser: 2 % bei senkrechtem Blick
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.10;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(mat3(MODEL_MATRIX) * wn), 0.0)).xyz);
}
