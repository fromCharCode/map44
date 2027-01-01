shader_type spatial;
// Glatte Bauteile der Messehallen in einem Werkstoff: Blech- und Plattenwände, Dachbahnen, Profile, Tore, Lichtkuppeln. So braucht jede Halle nur eine
// Zeichenfläche dafür. COLOR.rgb Farbe (sRGB), COLOR.a Bauart/15, UV in Metern.
//   0 Lack und Metall, 1 Dachbahn, 2 Fassadenplatten 3,0 x 1,2 m, 3 Trapezblech senkrecht, 4 Kassetten 6,0 x 1,0 m, 5 Deckenplatten 0,6 x 0,6 m, 6 Lichtkuppel,
//   7 Sitzreihen aus der Ferne: helle, grüne und beige Schalen 0,5 x 0,85 m, 8 Kunststoffbelag der Laufbahn
global uniform float wetness;
global uniform float night;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

vec2 raster(int art) {
	if (art == 1) { return vec2(18.0, 1.55); }
	if (art == 2) { return vec2(3.0, 1.2); }
	if (art == 4) { return vec2(6.0, 1.0); }
	return vec2(0.6, 0.6);
}

void fragment() {
	int art = int(COLOR.a * 15.0 + 0.5);
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	vec2 fw = max(fwidth(UV), vec2(1e-5));
	float rau = art == 0 ? 0.5 : 0.62;
	float gross = texture(noise_tex, UV * 0.017).r;
	float fein = texture(noise_tex, UV * 0.13 + 0.37).r;
	if (art != 0 && art != 6) {
		// Verschmutzung: meterbreite Flecken, auf Dachbahnen kräftiger (stehendes Wasser)
		c *= mix(1.0, 0.72 + 0.56 * gross, art == 1 ? 0.75 : 0.28) * (0.94 + 0.12 * fein);
	}
	if (art == 1 || art == 2 || art == 4 || art == 5) {
		vec2 r = raster(art);
		vec2 zelle = floor(UV / r);
		vec2 e = (0.5 - abs(fract(UV / r) - 0.5)) * r;
		float w = art == 1 ? 0.03 : 0.012;
		vec2 li = (1.0 - smoothstep(vec2(w), vec2(w) + fw, e)) * clamp(2.0 * w / fw, vec2(0.0), vec2(1.0));
		c *= 1.0 - max(li.x, li.y) * (art == 1 ? 0.22 : 0.55);
		c *= 0.97 + 0.06 * fract(sin(dot(zelle, vec2(12.9898, 78.233))) * 43758.5453);
	}
	if (art == 3) {
		// Sicken 0,25 m: die Neigung der Flanken dreht die Normale, in der Ferne läuft das Muster aus
		vec3 px = dFdx(VERTEX), py = dFdy(VERTEX);
		vec3 t = px * dFdy(UV.y) - py * dFdx(UV.y);
		float det = dFdx(UV.x) * dFdy(UV.y) - dFdy(UV.x) * dFdx(UV.y);
		t *= det < 0.0 ? -1.0 : 1.0;
		float l = length(t);
		float x = fract(UV.x / 0.25);
		float nah = 1.0 - smoothstep(0.05, 0.16, fw.x);
		float flanke = smoothstep(0.10, 0.16, x) * (1.0 - smoothstep(0.24, 0.30, x)) - smoothstep(0.60, 0.66, x) * (1.0 - smoothstep(0.74, 0.80, x));
		if (l > 1e-7) { NORMAL = normalize(NORMAL + t / l * flanke * 0.75 * nah); }
		c *= 1.0 - 0.18 * nah * smoothstep(0.30, 0.36, x) * (1.0 - smoothstep(0.54, 0.60, x));
	}
	if (art == 7) {
		// Wird eine Schale kleiner als ein Bildpunkt, bleibt der Mittelwert stehen, sonst flimmert das Muster
		vec2 z = floor(UV / vec2(0.5, 0.85));
		float w = fract(sin(dot(z, vec2(12.9898, 78.233))) * 43758.5453);
		float nah = 1.0 - smoothstep(0.35, 1.1, max(fw.x / 0.5, fw.y / 0.85));
		c *= mix(1.0, w < 0.4 ? 1.75 : (w < 0.75 ? 0.75 : 0.28), nah * 0.85);
	}
	if (art == 8) {
		// Gummikorn, nah einzeln zu sehen, dazu ausgeblichene und abgelaufene Stellen
		float korn = textureLod(noise_tex, UV * 2.3, 0.0).r + textureLod(noise_tex, UV * 5.1 + 0.19, 0.0).r - 1.0;
		c *= 1.0 + 0.55 * korn * (1.0 - smoothstep(0.004, 0.03, max(fw.x, fw.y)));
		c = mix(c, vec3(dot(c, vec3(0.333))) * 1.35, 0.16 * smoothstep(0.45, 0.75, fein));
		rau = 0.88;
	}
	float nass = wetness * (art == 1 ? 0.9 : 0.5);
	ALBEDO = c * (1.0 - 0.30 * nass);
	ROUGHNESS = mix(rau, 0.16, nass * (art == 1 ? smoothstep(0.35, 0.65, gross) : 0.6));
	METALLIC = art == 0 ? 0.15 : 0.0;
	if (art == 6) { EMISSION = vec3(1.0, 0.86, 0.62) * 0.10 * night; ROUGHNESS = 0.3; }
}
