shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert, specular_schlick_ggx;

// Fallendes und springendes Wasser der Brunnen in der Neustadt. UV.x läuft quer (Meter), UV.y in Fließrichtung (Meter ab Düse oder Rand).
// Nach kurzem Weg zerreißt das Wasser: Aus dem geschlossenen Strahl (fall = 0) oder Schleier (fall = 1) werden Fäden und dann Tropfen,
// durch die man hindurchsieht. Der Weg zählt in Fallzeit, damit Tropfen im Schleier nach unten schneller und länger werden.

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float fall = 1.0;
uniform float dichte = 0.5;
uniform float flut = 0.0;

float zufall(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1130));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x);
}

// Je Rasterzelle höchstens ein Tropfen; anteil = Teil der besetzten Zellen, px = Bildpunkt in Zellen
float tropfen(vec2 p, float anteil, float px) {
	vec2 z = floor(p);
	vec2 o = 0.32 + 0.36 * vec2(zufall(z + 17.3), zufall(z + 41.7));
	float r = 0.13 + 0.17 * zufall(z + 5.1);
	float w = 0.05 + px;
	return step(zufall(z), anteil) * (1.0 - smoothstep(r - w, r + w, length(fract(p) - o))) * min(1.0, r / w);
}

void fragment() {
	float lauf = mix(UV.y - TIME * 4.6, (sqrt(max(UV.y, 0.0) * 0.204) - TIME) * 3.2, fall);
	float riss = mix(smoothstep(0.10, 2.1, UV.y), smoothstep(0.05, 1.6, UV.y), fall);
	vec2 fw = fwidth(UV);
	float px = max(fw.x, fw.y);
	// Fäden stehen fast fest und wandern nur langsam seitwärts
	float f1 = texture(noise_tex, vec2(UV.x * 2.7, lauf * 0.030)).r;
	float f2 = texture(noise_tex, vec2(UV.x * 7.9 + 0.3, lauf * 0.11)).r;
	float faden = smoothstep(0.50, 0.70, f1 * 0.55 + f2 * 0.45);
	float glatt = mix(0.75, 0.30 + 0.55 * faden, fall);
	float t = max(tropfen(vec2(UV.x * 34.0, lauf * 11.0), 0.62, px * 34.0), tropfen(vec2(UV.x * 61.0 + 7.7, lauf * 19.0 + 3.1), 0.50, px * 61.0));
	t *= mix(1.0, 0.35 + 0.85 * faden, fall);
	float dicht = mix(glatt, t, riss);
	// Je weiter der Weg, desto dünner der Regen
	float duenn = 1.0 - 0.72 * smoothstep(1.8, 6.5, UV.y) * fall;
	// Aus der Entfernung zählt nur noch die mittlere Deckung, sonst flimmert es
	float fern = smoothstep(0.012, 0.050, px);
	dicht = mix(dicht, mix(mix(0.62, 0.48, fall), mix(0.27, 0.22, fall), riss), fern) * duenn;
	ALPHA = clamp(dicht * dichte, 0.0, 0.9);
	ALBEDO = vec3(0.80, 0.84, 0.86);
	ROUGHNESS = 0.25;
	SPECULAR = 0.5;
	BACKLIGHT = vec3(0.40, 0.43, 0.45);
	EMISSION = vec3(1.0, 0.86, 0.62) * flut * 0.012 * dicht;
}
