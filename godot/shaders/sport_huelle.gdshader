shader_type spatial;
// Außenhaut der Sporthallen in einem Werkstoff. COLOR.rgb Farbe (sRGB), COLOR.a Bauart/31, UV in Metern, UV2.x Lampenlicht bei Nacht
//   0 Lack und Metall, 1 Dachbahn, 2 waagerechte Lamellen, 3 Steinplatten, 4 Aluminiumtafeln, 5 Sichtbeton, 6 Stehfalzblech, 7 Lichtkuppel,
//   8 Betonplatten und Stufen, 9 Leuchte, 10 dunkles Glas, 11 Wandtafeln mit Lampenlicht, 12 Lüftungsgitter
global uniform float wetness;
global uniform float night;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

float h21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

float fuge(vec2 uv, vec2 r, float w, vec2 fw) {
	vec2 e = (0.5 - abs(fract(uv / r) - 0.5)) * r;
	vec2 l = clamp((vec2(w) - e) / fw + 0.5, vec2(0.0), vec2(1.0)) * min(vec2(1.0), 2.0 * w / fw);
	return max(l.x, l.y);
}

void fragment() {
	int art = int(COLOR.a * 31.0 + 0.5);
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	vec2 fw = max(fwidth(UV), vec2(1e-5));
	float gross = texture(noise_tex, UV * 0.017).r;
	float fein = texture(noise_tex, UV * 0.13 + 0.37).r;
	float rau = 0.6;
	float metall = 0.0;
	float nass = wetness * 0.5;
	vec3 licht = c * UV2.x * night * 0.55;
	vec3 hoch = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	if (art == 0) {
		rau = 0.5;
		metall = 0.15;
	} else if (art == 1) {
		c *= mix(1.0, 0.72 + 0.56 * gross, 0.7) * (0.94 + 0.12 * fein);
		c *= 1.0 - 0.22 * fuge(UV, vec2(18.0, 1.55), 0.03, fw);
		nass = wetness * 0.9;
		rau = 0.65;
	} else if (art == 2) {
		// Lamellen alle 12,5 cm: oben beschienene Kante, darunter Schattenfuge. In der Ferne bleibt der Mittelwert, Stöße alle 5 m
		float x = fract(UV.y / 0.125);
		float an = 1.0 - smoothstep(0.018, 0.07, fw.y);
		float schatten = 1.0 - smoothstep(0.0, 0.26, x);
		c *= mix(0.80, mix(1.0, 0.24, schatten), an);
		NORMAL = normalize(NORMAL + hoch * 0.45 * an * smoothstep(0.78, 0.98, x));
		vec2 z = floor(vec2(UV.x / 5.0 + 0.5 * floor(UV.y / 1.0), UV.y / 1.0));
		c *= 0.955 + 0.09 * h21(z);
		c *= 1.0 - 0.35 * fuge(vec2(UV.x + 2.5 * floor(UV.y / 1.0), 0.5), vec2(5.0, 1.0), 0.006, fw);
		c *= 0.92 + 0.16 * gross;
		rau = 0.42;
		metall = 0.35;
	} else if (art == 3) {
		vec2 r = vec2(1.20, 0.60);
		vec2 p = vec2(UV.x + 0.6 * mod(floor(UV.y / r.y), 2.0), UV.y);
		c *= 0.78 + 0.44 * h21(floor(p / r) + 3.0);
		c *= (0.88 + 0.24 * fein) * (1.0 - 0.45 * fuge(p, r, 0.005, fw));
		rau = 0.55;
	} else if (art == 4) {
		// Aluminiumtafeln 3,05 x 0,75 m im Verband, leicht verschieden glänzend
		vec2 r = vec2(3.05, 0.75);
		vec2 p = vec2(UV.x + 1.02 * mod(floor(UV.y / r.y), 3.0), UV.y);
		float h = h21(floor(p / r) + 11.0);
		c *= 0.95 + 0.09 * h;
		c *= 1.0 - 0.55 * fuge(p, r, 0.006, fw);
		c *= 0.96 + 0.08 * gross;
		rau = 0.33 + 0.10 * h;
		metall = 0.55;
	} else if (art == 5) {
		c *= (0.84 + 0.32 * gross) * (0.94 + 0.12 * fein);
		rau = 0.8;
	} else if (art == 6) {
		// Stehfalzbahnen 0,5 m quer zur Laufrichtung UV.x
		float e = (0.5 - abs(fract(UV.x / 0.5) - 0.5)) * 0.5;
		c *= 1.0 - 0.30 * clamp((0.018 - e) / fw.x + 0.5, 0.0, 1.0) * min(1.0, 0.036 / fw.x);
		c *= 0.94 + 0.10 * gross;
		rau = 0.36;
		metall = 0.55;
	} else if (art == 7) {
		licht = vec3(1.0, 0.86, 0.62) * 0.08 * night;
		rau = 0.25;
	} else if (art == 8) {
		c *= (0.82 + 0.36 * gross) * (0.94 + 0.12 * fein);
		c *= 1.0 - 0.35 * fuge(UV, vec2(1.0, 1.0), 0.004, fw);
		nass = wetness * 0.8;
		rau = 0.85;
	} else if (art == 9) {
		licht = c * UV2.x * 1.6 * night;
		rau = 0.4;
	} else if (art == 10) {
		rau = 0.06;
		licht = vec3(1.0, 0.86, 0.66) * 0.05 * night;
	} else if (art == 11) {
		vec2 r = vec2(2.31, 0.60);
		c *= 0.97 + 0.06 * h21(floor(UV / r) + 5.0);
		float f = 1.0 - 0.30 * fuge(UV, r, 0.006, fw);
		c *= f;
		licht *= f;
		rau = 0.45;
		nass = 0.0;
	} else if (art == 12) {
		float x = fract(UV.y / 0.10);
		float an = 1.0 - smoothstep(0.015, 0.06, fw.y);
		c *= mix(0.7, 0.35 + 0.9 * x, an);
	}
	ALBEDO = c * (1.0 - 0.30 * nass);
	ROUGHNESS = mix(rau, 0.16, nass * (art == 1 || art == 8 ? smoothstep(0.35, 0.65, gross) : 0.5));
	METALLIC = metall;
	EMISSION = licht;
}
