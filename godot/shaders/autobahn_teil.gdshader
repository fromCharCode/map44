shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Schutzplanken, Pfosten, Leitpfosten, Lärmschutz, Notrufsäulen (scripts/autobahn.gd). Die Art steht je Netz in "art":
// 0 verzinkter Holm (UV = längs ab Zuganfang, Höhe 0..1), 1 verzinkter Pfosten, 2 Leitpfosten (INSTANCE_CUSTOM: Seite, Pfeil),
// 3 Lärmschutzwand (UV = längs im Feld, Höhe über Grund, UV2 = Wandhöhe, Art), 4 Farbe aus COLOR, Rückstrahler bei COLOR.a < 0,5

global uniform float wetness;
global uniform float night;
uniform int art = 0;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 wpos;
varying flat vec4 inst;
varying vec3 lokal;
varying float retro;

void vertex() {
	inst = INSTANCE_CUSTOM;
	if (art == 2 && VERTEX.y > 0.9) {
		VERTEX.y += VERTEX.x * 0.55 * INSTANCE_CUSTOM.x;      // Kopf fällt zur Fahrbahn hin ab
	}
	lokal = VERTEX;
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float fuge(float d, float b, float px) {
	float w = max(b, px);
	return (1.0 - smoothstep(w * 0.5 - px * 0.3, w * 0.5 + px * 0.5, abs(d))) * min(1.0, b / w);
}

void zink(out vec3 c, out float r, out float m, vec2 q) {
	// feuerverzinkt und einige Winter alt: matt, wolkig, unten mit Salz- und Staubschleier
	float a = texture(noise_tex, q * vec2(0.21, 0.6)).r;
	float b = texture(noise_tex, q * vec2(1.7, 3.1) + 0.37).r;
	c = vec3(0.43, 0.445, 0.455) * mix(0.82, 1.08, a) * mix(0.93, 1.05, b);
	r = mix(0.46, 0.60, b);
	m = 0.5;
}

void fragment() {
	vec3 c = vec3(0.4);
	float r = 0.6;
	float m = 0.0;
	float glanz = 0.0;
	float gelb = 0.0;
	if (art == 0) {
		zink(c, r, m, vec2(UV.x, wpos.y));
		float px = fwidth(UV.x);
		float x = fract(UV.x / 4.0) * 4.0;                       // Holme zu 4 m, Stoß über dem Pfosten
		float d = x > 2.0 ? x - 4.0 : x;
		float nah = 1.0 - smoothstep(0.012, 0.05, px);
		float stoss = fuge(d - 0.16, 0.006, px);
		c *= 1.0 - 0.6 * stoss * nah;
		c *= 1.0 + 0.05 * step(abs(d), 0.16) * nah;
		if (nah > 0.0) {
			// Schraubköpfe am Stoß: zwei Reihen in den Wulsten und die Schraube zum Pfosten
			float y = UV.y;
			for (int i = 0; i < 4; i++) {
				vec2 k = vec2(i < 2 ? -0.10 : 0.10, (i & 1) == 0 ? 0.20 : 0.80);
				vec2 e = vec2(d - k.x, (y - k.y) * 0.31);
				float l = length(e);
				c = mix(c, vec3(0.34, 0.33, 0.31) * (1.0 - 0.5 * smoothstep(0.009, 0.012, l)), (1.0 - smoothstep(0.013, 0.015 + px, l)) * nah);
			}
			float l = length(vec2(d, (y - 0.5) * 0.31));
			c = mix(c, vec3(0.30, 0.29, 0.27), (1.0 - smoothstep(0.014, 0.017 + px, l)) * nah);
		}
		c *= mix(0.80, 1.0, smoothstep(0.0, 0.5, UV.y));
	} else if (art == 1) {
		zink(c, r, m, wpos.xz * 3.0 + wpos.y);
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.35, lokal.y));
	} else if (art == 2) {
		// Zeichen 620: weißer Kunststoff, schwarzes schräges Band, darin rechts ein stehender Rückstrahler, links zwei runde
		c = vec3(0.66, 0.665, 0.65) * mix(0.90, 1.02, texture(noise_tex, wpos.xz * 2.0 + wpos.y).r);
		c *= mix(0.72, 1.0, smoothstep(0.0, 0.30, lokal.y));
		r = 0.55;
		float sd = inst.x;
		float y = lokal.y - 0.83 - lokal.x * 0.55 * sd;          // 25 cm breites Band, wie der Kopf zur Fahrbahn geneigt
		float band = 1.0 - smoothstep(0.122, 0.125 + fwidth(y), abs(y));
		c = mix(c, vec3(0.022), band);
		bool vorn = lokal.z > 0.035;
		vec2 q = vec2(lokal.x, lokal.y - 0.83);
		float f = 0.0;
		if (sd > 0.0) { f = step(abs(q.x), 0.024) * step(abs(q.y), 0.090); }
		else { f = max(step(length(q - vec2(0.0, 0.055)), 0.030), step(length(q + vec2(0.0, 0.055)), 0.030)); }
		if (vorn && f > 0.5) {
			vec2 z = fract(q * 90.0) - 0.5;                      // Prismen
			// an Ein- und Ausfahrten gelb, sonst weiß
			c = mix(vec3(0.50, 0.51, 0.52), vec3(0.62, 0.30, 0.01), inst.z) * (0.8 + 0.4 * step(0.0, z.x * z.y));
			gelb = inst.z;
			glanz = 1.0;
			r = 0.25;
		}
		if (inst.y > 0.5 && lokal.z > 0.035) {
			// Pfeil zur nächsten Notrufsäule auf dem Kopf des Pfostens
			float ri = inst.y > 1.5 ? -1.0 : 1.0;
			vec2 v = vec2(lokal.x * ri, lokal.y - 0.60);
			float pf = max(step(abs(v.y), 0.007) * step(abs(v.x), 0.035), step(abs(v.y), 0.022 - (v.x - 0.012) * 0.9) * step(0.012, v.x) * step(v.x, 0.036));
			c = mix(c, vec3(0.02), clamp(pf, 0.0, 1.0));
		}
	} else if (art == 3) {
		float hoch = UV2.x;
		float px = fwidth(UV.y);
		float sockel = step(UV.y, 0.75);
		float n = texture(noise_tex, wpos.xz * 0.13 + wpos.y * 0.31).r;
		float laeng = texture(noise_tex, vec2((wpos.x + wpos.z) * 0.9, wpos.y * 0.05)).r;
		if (sockel > 0.5) {
			c = vec3(0.30, 0.295, 0.28) * mix(0.75, 1.0, n) * mix(0.7, 1.0, smoothstep(0.0, 0.3, UV.y));
			r = 0.9;
		} else if (UV2.y > 0.5) {
			// Alukassetten 0,50 m hoch, gelocht, mit Sicke
			float y = fract((UV.y - 0.75) / 0.5);
			float k = fuge((y - 0.5) * 0.5 + 0.25 * sign(0.5 - y), 0.016, px);
			c = mix(vec3(0.235, 0.275, 0.245), vec3(0.27, 0.30, 0.27), n) * (0.94 + 0.06 * sin(y * 6.2832));
			vec2 l = fract(vec2(UV.x, UV.y) / 0.022) - 0.5;
			float lochung = 1.0 - smoothstep(0.25, 0.33, length(l));
			c *= 1.0 - mix(0.28, 0.55 * lochung, 1.0 - smoothstep(0.004, 0.012, px)) * step(abs(y - 0.5), 0.40);
			c = mix(c, vec3(0.05), k * 0.8);
			r = 0.62;
			m = 0.15;
		} else {
			// Holzbeton mit senkrechten Rippen auf Betontafeln, 2 m hoch
			float w = fract(UV.x / 0.20);
			float pw = fwidth(UV.x) / 0.20;
			float rippe = mix(smoothstep(0.08, 0.30, w) * (1.0 - smoothstep(0.70, 0.92, w)), 0.62, clamp(pw * 1.6, 0.0, 1.0));
			c = mix(vec3(0.20, 0.175, 0.135), vec3(0.33, 0.30, 0.245), n) * mix(0.42, 1.0, rippe);
			c = mix(c, vec3(0.06), fuge(fract((UV.y - 0.75) / 2.0) * 2.0 - 1.99, 0.02, px) * 0.8);
			r = 0.95;
		}
		c *= mix(0.80, 1.04, laeng);
		c *= mix(1.0, 0.82, smoothstep(hoch - 0.6, hoch, UV.y) * n);
	} else {
		c = COLOR.rgb;
		r = 0.5;
		glanz = step(COLOR.a, 0.5);
	}
	float film = smoothstep(0.1, 0.8, wetness);
	c *= 1.0 - 0.18 * film * (1.0 - m);
	ALBEDO = c;
	ROUGHNESS = mix(r, 0.25, film * 0.6);
	METALLIC = m;
	SPECULAR = 0.45;
	// Fernwirkung der Rückstrahler im eigenen Licht: nur nachts und nur, wer sie von vorn sieht
	float vorne = pow(abs(clamp(dot(NORMAL, VIEW), 0.0, 1.0)), 2.0);
	EMISSION = mix(vec3(0.95, 0.97, 1.0), vec3(1.0, 0.55, 0.05), gelb) * glanz * night * vorne * 0.9 * (1.0 - smoothstep(220.0, 420.0, -VERTEX.z));
	retro = glanz;
}

void light() {
	float nl = max(dot(NORMAL, LIGHT), 0.0);
	vec3 h = normalize(LIGHT + VIEW);
	float nh = max(dot(NORMAL, h), 0.0);
	float a = max(ROUGHNESS * ROUGHNESS, 0.02);
	float d = nh * nh * (a * a - 1.0) + 1.0;
	float ggx = a * a / (PI * d * d);
	float vis = 0.25 / max(mix(max(dot(NORMAL, VIEW), 0.05) * max(nl, 0.05), 1.0, a * 0.5), 0.05);
	vec3 f0 = mix(vec3(0.04), ALBEDO, METALLIC);
	DIFFUSE_LIGHT += nl * ATTENUATION * LIGHT_COLOR / PI * (1.0 - METALLIC);
	SPECULAR_LIGHT += min(ggx * vis, 6.0) * f0 * nl * ATTENUATION * LIGHT_COLOR / PI;
	if (!LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += retro * smoothstep(0.90, 0.998, dot(LIGHT, VIEW)) * 6.0 * ATTENUATION * LIGHT_COLOR / PI;
	}
}
