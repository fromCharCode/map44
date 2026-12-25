shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;

// Schaumstrahl einer Fontäne: Innen steigt das Wasser mit Luft vermischt auf, außen fällt es in Tropfen zurück.
// UV.x Meter um den Strahl, UV.y Höhe über dem Wasserspiegel, COLOR.b = halbe Strahlhöhe in Metern
// COLOR.g = Takt, unter 0,5 der dichte Kern, darüber die Hülle aus Tropfen

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying float huelle;

void vertex() {
	// Der Kopf des Strahls pulst und schwankt, der Fuß steht fest an der Düse. Jeder Strahl hat seinen eigenen Takt
	huelle = step(0.5, COLOR.g);
	float hoch = clamp(UV.y / max(COLOR.b * 2.0, 0.1), 0.0, 1.0);
	float takt = fract(COLOR.g * 2.0) * 40.0;
	float puls = sin(TIME * 5.1 + takt) * 0.5 + sin(TIME * 8.7 + takt * 1.9) * 0.3 + sin(TIME * 13.0 + takt * 0.7) * 0.2;
	// Wasserballen, die mit dem Strahl steigen und ihn unregelmäßig machen. Gelesen wird über die Richtung, damit keine Naht aufreißt
	vec2 um = NORMAL.xz * 0.055 + vec2(takt * 0.137, 0.0);
	float ball = textureLod(noise_tex, um + vec2(0.0, UV.y * 0.42 - TIME * mix(0.75, -0.55, huelle)), 1.0).r - 0.5;
	float fein = textureLod(noise_tex, um * 2.3 + vec2(0.4, UV.y * 1.10 - TIME * mix(1.5, -1.1, huelle)), 0.0).r - 0.5;
	VERTEX.xz += normalize(NORMAL.xz) * (ball * 0.12 + fein * 0.075) * mix(0.55, 1.0, hoch) * smoothstep(0.0, 0.08, UV.y) * smoothstep(1.03, 0.93, hoch);
	VERTEX.y += UV.y * 0.075 * puls * hoch;
	VERTEX.x += 0.040 * hoch * hoch * sin(TIME * 2.3 + takt);
	VERTEX.z += 0.040 * hoch * hoch * cos(TIME * 1.9 + takt * 1.3);
}

void fragment() {
	float hoch = clamp(UV.y / max(COLOR.b * 2.0, 0.1), 0.0, 1.0);
	float bild = length(fwidth(UV));
	float fern = smoothstep(0.012, 0.06, bild);
	float auf = texture(noise_tex, vec2(UV.x * 2.2, UV.y * 0.45 - TIME * 1.15)).r;
	float ab = texture(noise_tex, vec2(UV.x * 3.6 + 0.3, UV.y * 0.70 + TIME * 0.95)).r;
	float perle = texture(noise_tex, vec2(UV.x * 6.0 + 0.6, UV.y * 1.7 + TIME * mix(-1.9, 1.5, huelle))).r;
	float blick = abs(dot(normalize(NORMAL), VIEW));
	// Kern: geschlossen, erst zur Spitze und am Umriss reißt er in Klumpen auf
	float k = auf * 0.40 + ab * 0.25 + perle * 0.35;
	float grenze = mix(0.16, 0.46, hoch * hoch) + 0.30 * (1.0 - smoothstep(0.0, 0.55, blick));
	float kern = mix(smoothstep(grenze - 0.03, grenze + 0.05, k), mix(0.95, 0.60, hoch) * smoothstep(0.05, 0.40, blick), fern);
	// Hülle: einzelne Tropfen und Fäden, dazwischen Luft. Aus der Ferne bleibt davon ein dünner Schleier
	float t = perle * 0.62 + ab * 0.38;
	float tropfen = mix(smoothstep(0.600, 0.660, t + 0.05 * (1.0 - hoch)), 0.13, fern) * smoothstep(0.02, 0.30, blick);
	ALPHA = clamp(mix(kern * 0.97, tropfen * 0.85, huelle), 0.0, 0.97);
	// Schaum ist fast weiß, in den Furchen zwischen den Ballen sieht man ins Wasser
	ALBEDO = mix(vec3(0.52, 0.60, 0.63), vec3(0.88, 0.90, 0.91), smoothstep(0.34, 0.58, mix(k, 0.52, fern * 0.7)));
	ROUGHNESS = 0.45;
	SPECULAR = 0.35;
	BACKLIGHT = vec3(0.50, 0.53, 0.54);
}
