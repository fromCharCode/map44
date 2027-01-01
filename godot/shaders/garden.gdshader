shader_type spatial;
// Lauben und Beete der Kleingärten: ein Material für alles Geschlossene. COLOR = Anstrich, UV in Metern entlang der Fläche,
// UV2.x = Bauteil (0 glatt, 1 Stülpschalung, 2 Schindel, 3 Fenster, 4 Beeterde, 5 Wellplatte, 7 Tür, 9 Gehwegplatten, 10 Dachbahn, 11 Rauputz,
// 12 Wasser, 13 senkrechte Bretter, 14 Weg). Lattenzaun (6) und Maschendraht (8) haben Löcher und stehen in garden_zaun.gdshader: Schon ein einziges
// discard zwingt Godot, auch im Tiefen- und Schattendurchgang für jede Laube und jedes Beet den ganzen Shader zu rechnen.

global uniform float wetness;
global uniform float night;
uniform sampler2D noise_tex : filter_linear_mipmap_anisotropic, repeat_enable;

varying flat float kind;

float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }

void vertex() {
	kind = floor(UV2.x + 0.5);
}

void fragment() {
	vec2 p = UV;
	float fw = max(fwidth(p.x), fwidth(p.y));
	float n1 = texture(noise_tex, p * vec2(0.21, 0.17) + UV2.y).r;
	float n2 = texture(noise_tex, p * vec2(0.9, 1.3) + 0.4).r;
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));      // Anstriche sind wie Farbmuster (sRGB) angegeben
	float ao = 1.0;
	float rough = 0.85;
	vec2 bump = vec2(0.0);           // Steigung der Fläche in u und v
	if (kind == 1.0) {
		// waagerechte Bretter, 14 cm sichtbar, unten vorstehend; Lasur blättert, Maserung längs
		float v = p.y / 0.14;
		float b = floor(v);
		float f = fract(v);
		float fade = clamp(1.0 - fw / 0.05, 0.0, 1.0);
		float seg = floor(p.x / 3.1 + h1(b) * 3.0);
		c *= mix(1.0, 0.82 + 0.34 * h1(b * 7.0 + seg * 3.0), 0.8);
		float grain = texture(noise_tex, vec2(p.x * 0.35 + h1(b), p.y * 9.0)).r;
		c *= 1.0 + (grain - 0.5) * 0.55 * fade;
		c = mix(c, vec3(0.20, 0.175, 0.15) * (0.7 + 0.6 * grain), smoothstep(0.62, 0.86, n1 * 0.6 + grain * 0.45) * 0.55);
		float groove = smoothstep(0.10, 0.0, f);
		c *= 1.0 - 0.75 * groove * fade;
		ao = 1.0 - 0.5 * groove * fade;
		bump.y = (-0.16 + groove * 0.8) * fade;
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.45, p.y + (n2 - 0.5) * 0.3));      // Spritzwasser am Sockel
	} else if (kind == 2.0) {
		float row = floor(p.y / 0.18);
		float x = p.x / 0.30 + mod(row, 2.0) * 0.5;
		float fade = clamp(1.0 - fw / 0.06, 0.0, 1.0);
		float e = max(smoothstep(0.08, 0.0, fract(p.y / 0.18)), smoothstep(0.03, 0.0, abs(fract(x) - 0.5) - 0.47) * 0.0 + smoothstep(0.04, 0.0, fract(x)));
		c *= (0.8 + 0.4 * h1(row * 13.0 + floor(x))) * (1.0 - 0.55 * e * fade);
		c *= 0.8 + 0.5 * n2;
		c = mix(c, vec3(0.075, 0.085, 0.030), smoothstep(0.55, 0.75, n1) * 0.7);         // Moos
		bump.y = (e - 0.15) * 0.35 * fade;
		rough = 0.95;
	} else if (kind == 3.0) {
		// Sprossenfenster mit Gardine
		vec2 q = UV;
		vec2 g = abs(fract(q * vec2(1.0, 1.0)) - 0.5);
		float frame = step(0.44, max(g.x, g.y)) + step(g.x, 0.025);
		float cur = smoothstep(0.42, 0.5, q.y + 0.10 * abs(q.x - 0.5)) * (0.75 + 0.25 * sin(q.x * 70.0));
		c = mix(mix(vec3(0.018, 0.020, 0.022), vec3(0.30, 0.29, 0.26), cur * 0.65), COLOR.rgb, clamp(frame, 0.0, 1.0));
		rough = mix(0.06, 0.6, clamp(frame, 0.0, 1.0));
		SPECULAR = 0.6;
	} else if (kind == 4.0) {
		float cl = texture(noise_tex, p * 3.1).r * 0.6 + texture(noise_tex, p * 7.7).r * 0.4;
		c = vec3(0.062, 0.043, 0.029) * (0.45 + 1.2 * cl) * (UV2.y > 1.5 ? 0.55 : 1.0);      // UV2.y = 2: Zierbeet, mit Kompost gemulcht und gegossen (Kleingärten: 0 bis 1)
		bump = vec2(dFdx(cl), dFdy(cl)) / max(fw, 1e-4) * 0.05;
		ao = 0.5 + 0.5 * cl;
		if (COLOR.a < 0.5) {
			// Gemüse steht nur bis gut 40 m als Pflanze da. Dahinter trägt die Erde drei grüne Reihen, sonst wirkten ferne Beete abgeerntet
			float fern = smoothstep(20.0, 42.0, length(VERTEX));
			float reihe = max(smoothstep(0.17, 0.07, abs(p.y - 0.24)), smoothstep(0.17, 0.07, abs(p.y - 0.60)));
			reihe *= smoothstep(0.22, 0.42, n2 * 0.6 + cl * 0.4);
			reihe = mix(reihe, 0.62, clamp(fw / 0.3, 0.0, 1.0));
			c = mix(c, pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * (0.55 + 0.9 * cl), reihe * fern);
		}
		rough = 1.0;
	} else if (kind == 5.0) {
		float w = sin(p.x / 0.13 * 6.2832);
		float fade = clamp(1.0 - fw / 0.05, 0.0, 1.0);
		c *= (0.9 + 0.12 * w * fade) * (0.75 + 0.5 * n1);
		c = mix(c, vec3(0.085, 0.080, 0.045), smoothstep(0.5, 0.72, n2 * 0.5 + n1 * 0.5) * 0.6);
		bump.x = cos(p.x / 0.13 * 6.2832) * 0.7 * fade;
	} else if (kind == 7.0) {
		float x = p.x / 0.12;
		float gr = smoothstep(0.08, 0.0, fract(x));
		float grain = texture(noise_tex, vec2(p.x * 9.0, p.y * 0.35 + h1(floor(x)))).r;
		c *= (0.85 + 0.3 * h1(floor(x))) * (0.75 + 0.5 * grain) * (1.0 - 0.6 * gr);
		bump.x = gr * 0.5;
	} else if (kind == 9.0) {
		// Betonplatten 50 x 50 im Sand, Moos in den Fugen
		vec2 q = p / 0.5;
		vec2 f = abs(fract(q) - 0.5);
		float fade = clamp(1.0 - fw / 0.08, 0.0, 1.0);
		float fuge = smoothstep(0.455, 0.485, max(f.x, f.y));
		c *= (0.82 + 0.3 * h1(floor(q.x) * 3.0 + floor(q.y) * 17.0)) * (0.7 + 0.6 * n2);
		c = mix(c, vec3(0.045, 0.055, 0.022), fuge * fade * 0.85);
		c = mix(c, vec3(0.06, 0.065, 0.035), smoothstep(0.58, 0.8, n1) * 0.4);
		ao = 1.0 - 0.4 * fuge * fade;
		rough = 0.92;
	} else if (kind == 10.0) {
		// Bitumenbahnen, 1 m breit, an den Stößen überlappt; helle Streifen, wo Wasser stand
		float x = fract(p.x / 1.0);
		float fade = clamp(1.0 - fw / 0.06, 0.0, 1.0);
		float stoss = smoothstep(0.035, 0.0, x);
		c *= (0.72 + 0.55 * n2) * (1.0 - 0.45 * stoss * fade) * (0.9 + 0.2 * h1(floor(p.x)));
		c = mix(c, vec3(0.060, 0.068, 0.032), smoothstep(0.52, 0.74, n1) * 0.55);
		bump.x = (stoss - 0.1) * 0.25 * fade;
		rough = 0.95;
	} else if (kind == 11.0) {
		float k = texture(noise_tex, p * 5.3).r * 0.5 + texture(noise_tex, p * 13.0).r * 0.5;
		float fade = clamp(1.0 - fw / 0.03, 0.0, 1.0);
		c *= (0.86 + 0.24 * n1) * (1.0 + (k - 0.5) * 0.35 * fade);
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.5, p.y + (n2 - 0.5) * 0.35));
		rough = 0.95;
	} else if (kind == 12.0) {
		c *= 0.85 + 0.3 * n2;
		rough = 0.05;
		SPECULAR = 0.6;
	} else if (kind == 13.0) {
		float v = p.x / 0.12;
		float b = floor(v);
		float fade = clamp(1.0 - fw / 0.05, 0.0, 1.0);
		float grain = texture(noise_tex, vec2(p.x * 9.0, p.y * 0.35 + h1(b))).r;
		float groove = smoothstep(0.10, 0.0, fract(v));
		c *= mix(1.0, 0.80 + 0.36 * h1(b * 5.0), 0.8) * (1.0 + (grain - 0.5) * 0.6 * fade) * (1.0 - 0.7 * groove * fade);
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.45, p.y + (n2 - 0.5) * 0.3));
		ao = 1.0 - 0.4 * groove * fade;
		bump.x = groove * 0.6 * fade;
	} else if (kind == 14.0) {
		// Gartenweg: Erde, Kies oder Asphalt je nach Farbe. UV = längs, quer in Metern, UV2.y = Breite
		float k = texture(noise_tex, p * 5.7).r * 0.5 + texture(noise_tex, p * 15.0).r * 0.5;
		float fade = clamp(1.0 - fw / 0.04, 0.0, 1.0);
		c *= (0.74 + 0.52 * n1) * (1.0 + (k - 0.5) * 0.8 * fade);
		if (COLOR.a < 0.5) {
			float rand = 1.0 - smoothstep(0.05, 0.55, min(p.y, UV2.y - p.y) + (n2 - 0.5) * 0.5);
			c = mix(c, vec3(0.045, 0.070, 0.022) * (0.6 + 0.8 * k), rand * 0.75);
		}
		rough = 0.95;
	} else {
		c *= 0.8 + 0.4 * n2;
	}
	ALBEDO = c * mix(1.0, kind == 3.0 ? 1.0 : 0.62, wetness);
	ROUGHNESS = mix(rough, rough * 0.45, wetness);
	AO = ao;
	// Tangenten aus den Ableitungen: die Netze haben keine
	vec3 dx = dFdx(VERTEX);
	vec3 dy = dFdy(VERTEX);
	vec2 ux = dFdx(UV);
	vec2 uy = dFdy(UV);
	float det = ux.x * uy.y - ux.y * uy.x;
	if (abs(det) > 1e-12 && dot(bump, bump) > 0.0) {
		vec3 tu = (dx * uy.y - dy * ux.y) / det;
		vec3 tv = (dy * ux.x - dx * uy.x) / det;
		NORMAL = normalize(NORMAL - normalize(tu) * bump.x - normalize(tv) * bump.y);
	}
}
