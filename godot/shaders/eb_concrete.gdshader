shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Glatter Sichtbeton der neueren Elbbrücken: Tafelschalung, Gesimskappen mit Fugen, Gehweg mit Besenstrich.
// mode 0 Tafelschalung (Sockel, Widerlager, Plattenunterseite), 1 Gesims, 2 Gehweg, 3 Naturstein-Bord,
// 4 Matrizenbeton mit waagerechten Nuten alle 30 cm, 5 Brettschalung (Bretter längs UV.x),
// 6 Kappe mit senkrechten Rillen alle 13 cm.
// Koordinaten wie bridge_concrete; beim Gehweg ist UV.y der Abstand vom Geländer in Metern.

global uniform float wetness;
global uniform float night;

uniform sampler2D tex_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int mode = 0;
uniform vec3 tint : source_color = vec3(0.62, 0.60, 0.56);
uniform float age = 0.5;
uniform float stain = 0.0;                // Sockel am Ufer: geglättet statt geschalt, Glättspuren, Schmutzsaum am Fuß
uniform float joint_len = 5.0;
uniform vec2 panel = vec2(2.5, 1.25);     // Schaltafel: Länge entlang UV.x, Breite
uniform float glow = 0.0;                 // Licht der Handlaufleiste auf dem Gehweg
uniform vec3 glow_col : source_color = vec3(1.0, 0.86, 0.66);
uniform vec2 line_a = vec2(-1.0, 0.1);    // weiße Linien: Abstand vom Geländer, halbe Breite
uniform vec2 line_b = vec2(-1.0, 0.1);
uniform vec2 line_b_range = vec2(-9999.0, 9999.0);

varying vec3 wpos;
varying vec3 wnorm;

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x), mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

vec2 dir2(vec2 p) {
	float a = 6.2831853 * hash21(p);
	return vec2(cos(a), sin(a));
}

// Gradientenrauschen, etwa -0,7 bis 0,7: anders als vnoise ohne sichtbares Gitter
float gnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float a = dot(dir2(i), f);
	float b = dot(dir2(i + vec2(1.0, 0.0)), f - vec2(1.0, 0.0));
	float c = dot(dir2(i + vec2(0.0, 1.0)), f - vec2(0.0, 1.0));
	float d = dot(dir2(i + vec2(1.0, 1.0)), f - vec2(1.0, 1.0));
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// Flecken über mehrere Größenordnungen, jede Lage gedreht und doppelt so fein. pp ist die Bildpunktgröße im selben
// Maß wie p: Lagen unter zwei Bildpunkten blenden aus. Ergebnis um 0,5.
float spots(vec2 p, float pp, int n) {
	float s = 0.5;
	float a = 0.62;
	for (int i = 0; i < n; i++) {
		float w = 1.0 - smoothstep(0.25, 0.5, pp);
		if (w <= 0.0) {
			break;
		}
		s += a * w * gnoise(p);
		p = mat2(vec2(1.62, 1.18), vec2(-1.18, 1.62)) * p + 17.3;
		pp *= 2.0;
		a *= 0.58;
	}
	return s;
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 wn = normalize(wnorm);
	vec2 uv = UV;
	int kind = int(COLOR.g * 16.0 + 0.5);
	float below = max(UV2.x, 0.0);
	float above = UV2.y;
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	float wall = 1.0 - smoothstep(0.45, 0.8, abs(wn.y));
	float up = smoothstep(0.5, 0.9, wn.y);
	float down = smoothstep(-0.5, -0.9, wn.y);
	// zwei Lagen derselben Textur, zweite gedreht und größer: bricht die Kachelung auf langen Flächen
	vec2 tu = uv / 2.4;
	vec2 tv = mat2(vec2(0.83, 0.56), vec2(-0.56, 0.83)) * uv / 6.7 + 0.37;
	vec3 ta = texture(tex_albedo, tu).rgb;
	vec3 tb = texture(tex_albedo, tv).rgb;
	float la = dot(ta, vec3(0.333));
	float lb = dot(tb, vec3(0.333));
	float lm = max(dot(textureLod(tex_albedo, vec2(0.5), 12.0).rgb, vec3(0.333)), 0.02);
	vec3 nt = texture(tex_normal, tu).rgb * 2.0 - 1.0;
	float rt = texture(tex_rough, tu).r;
	float n1 = vnoise(uv * vec2(0.21, 0.33) + 2.0);
	float n2 = vnoise(uv * vec2(1.7, 2.3) + 9.0);
	float n3 = vnoise(uv * 14.0 + 31.0);
	float grain = clamp(mix(la / lm, lb / lm, 0.4), 0.45, 1.7);
	vec3 col = tint * mix(1.0, grain, 0.75) * mix(0.86, 1.12, n1 * 0.6 + n2 * 0.4);
	vec2 g = nt.xy * 0.55 * clamp(0.02 / px, 0.1, 1.0);
	float occ = 1.0;
	// Poren (Lunker) im geschalten Beton
	if (mode <= 1 || mode >= 4) {
		vec2 pc = floor(uv * 26.0);
		float ph = hash21(pc + 13.0);
		float pr = 0.05 + 0.20 * hash21(pc + 71.0);
		vec2 pd = fract(uv * 26.0) - 0.5 + (vec2(hash21(pc + 5.0), hash21(pc + 6.0)) - 0.5) * 0.5;
		float pore = step(0.72, ph) * (1.0 - smoothstep(pr * 0.7, pr, length(pd))) * clamp(0.006 / px, 0.0, 1.0) * (1.0 - 0.35 * stain);
		col *= 1.0 - 0.55 * pore;
		g += pd * pore * 1.6;
	}
	float seam = 0.0;
	if (mode == 0 && stain < 0.5) {
		// Schaltafeln (üblich 2,5 x 1,25 m) mit Grat und vier Ankerlöchern je Tafel
		vec2 pn = panel;
		vec2 q = kind == 1 ? uv.yx : uv;
		vec2 id = floor(q / pn);
		col *= mix(0.94, 1.05, hash21(id + 17.0));
		vec2 f = fract(q / pn) * pn;
		vec2 e = min(f, pn - f);
		seam = (1.0 - smoothstep(0.002, 0.003 + max(px, 0.003), min(e.x, e.y))) * clamp(0.005 / px, 0.0, 1.0);
		vec2 h = abs(f - pn * 0.5) - pn * vec2(0.32, 0.256);
		float d = length(h);
		float hole = (1.0 - smoothstep(0.013, 0.017 + px, d)) * clamp(0.03 / px, 0.0, 1.0) * (1.0 - down);
		col *= 1.0 - 0.72 * hole;
		g += h / 0.02 * hole * 0.7;
		occ *= 1.0 - 0.5 * hole;
	} else if (mode == 0) {
		// Geglättet: flache Bögen der Kelle, vorwiegend waagerecht
		float bow = uv.y + 0.05 * sin(uv.x * 1.3 + n1 * 5.0);
		float tr = spots(vec2(uv.x * 0.9, bow * 11.0) + 3.0, px * 11.0, 4) - 0.5;
		col *= 1.0 + tr * 0.08;
		g.y += tr * 0.06;
		// Zuschlag und Zementschleier in Millimetern: ohne diese Lage wirkte die Fläche aus zwei Metern verwaschen
		vec2 fu = mat2(vec2(0.62, 0.78), vec2(-0.78, 0.62)) * uv / 0.8 + 0.19;
		float lf = dot(texture(tex_albedo, fu).rgb, vec3(0.333)) / lm;
		vec2 nf = texture(tex_normal, fu).xy * 2.0 - 1.0;
		float near = clamp(0.012 / px, 0.0, 1.0);
		col *= mix(1.0, clamp(lf, 0.55, 1.5), 0.55 * near);
		g += nf * 0.45 * near;
		// Spritzer und kleine Ausbrüche
		float fl = smoothstep(0.80, 0.86, spots(uv * 8.0 + 63.0, px * 8.0, 4));
		col *= 1.0 - 0.30 * fl;
	} else if (mode == 1 || mode == 3) {
		float jl = mode == 3 ? 1.0 : joint_len;
		float x = (fract(uv.x / jl) - 0.5) * jl;
		seam = (1.0 - smoothstep(0.005, 0.008 + px, abs(x))) * clamp(0.014 / px, 0.0, 1.0);
		g.x += clamp(x / 0.012, -1.0, 1.0) * seam * 0.8;
		col *= mix(0.92, 1.06, hash21(vec2(floor(uv.x / jl + 0.5), 7.0)));
	} else if (mode == 4) {
		// Trapezleisten in der Schalung: 25 mm breite Nut, unten hell, oben im Schatten; jede Lage etwas anders getönt
		float c = floor(uv.y / 0.30);
		float y = (fract(uv.y / 0.30) - 0.5) * 0.30;
		seam = (1.0 - smoothstep(0.008, 0.013 + px, abs(y))) * clamp(0.022 / px, 0.0, 1.0);
		g.y -= clamp(y / 0.007, -1.0, 1.0) * seam * clamp(0.02 / px, 0.0, 1.0) * 0.9;
		col *= mix(0.955, 1.045, hash21(vec2(c, 3.0)));
		// Betonierabschnitte: weiche Wolken, einzelne Ankerstellen in den Nuten
		col *= mix(0.92, 1.05, vnoise(vec2(uv.x * 0.35, uv.y * 0.9 + 4.0)));
		vec2 h = vec2((fract(uv.x / 1.5) - 0.5) * 1.5, y);
		float hole = (1.0 - smoothstep(0.014, 0.018 + px, length(h))) * step(0.5, fract(c * 0.25 + 0.1)) * clamp(0.03 / px, 0.0, 1.0);
		col *= 1.0 - 0.6 * hole;
		occ *= 1.0 - 0.35 * seam;
		seam *= 0.75;
	} else if (mode == 5) {
		// Bretter 14 cm, versetzt gestoßen, mit Maserung und hochstehendem Grat
		float c = floor(uv.y / 0.14);
		float y = (fract(uv.y / 0.14) - 0.5) * 0.14;
		float l = uv.x / 4.0 + hash21(vec2(c, 11.0));
		float e = 0.07 - abs(y);
		float xe = min(fract(l), 1.0 - fract(l)) * 4.0;
		seam = (1.0 - smoothstep(0.002, 0.004 + px, min(e, xe))) * clamp(0.007 / px, 0.0, 1.0);
		float id = hash21(vec2(c, floor(l) + 2.0));
		col *= mix(0.86, 1.10, id);
		float gr = vnoise(vec2(uv.x * 1.6 + id * 40.0, uv.y * 120.0));
		float gf = clamp(0.006 / px, 0.0, 1.0);
		col *= 1.0 + (gr - 0.5) * 0.16 * gf;
		g.y += (gr - 0.5) * 0.35 * gf + (id - 0.5) * 0.05;
	} else if (mode == 6) {
		// Matrizenbeton: schmale Rippen mit runden Rillen dazwischen, in der Ferne nur noch gemittelt
		float f = fract(uv.x / 0.13);
		float d = abs(f - 0.5) * 2.0;                    // 0 Rippenmitte, 1 Rillengrund
		float gr = smoothstep(0.46, 0.92, d);
		float ff = clamp(0.045 / px, 0.0, 1.0);
		g.x += sign(f - 0.5) * smoothstep(0.42, 0.62, d) * (1.0 - smoothstep(0.82, 1.0, d)) * 1.5 * ff;
		occ *= 1.0 - 0.50 * mix(0.38, gr, ff);
		col *= mix(1.0, 0.62, mix(0.38, gr, ff));
		// jede Rippe altert anders, Stöße der Schalung alle 5 m
		col *= mix(0.86, 1.12, hash21(vec2(floor(uv.x / 0.13), 3.0)) * ff + 0.5 * (1.0 - ff));
		float x = (fract(uv.x / joint_len) - 0.5) * joint_len;
		seam = (1.0 - smoothstep(0.005, 0.008 + px, abs(x))) * clamp(0.014 / px, 0.0, 1.0);
	} else {
		// Gehweg: Besenstrich quer, Querfugen alle 5 m, dunkle Laufspur in der Mitte
		float br = vnoise(vec2(uv.x * 210.0, uv.y * 3.0));
		float fb = clamp(0.004 / px, 0.0, 1.0);
		g.x += (br - 0.5) * 0.30 * fb;
		col *= 1.0 + (br - 0.5) * 0.16 * fb;
		float x = (fract(uv.x / joint_len) - 0.5) * joint_len;
		seam = (1.0 - smoothstep(0.006, 0.010 + px, abs(x))) * clamp(0.018 / px, 0.0, 1.0);
		col *= 1.0 - 0.10 * smoothstep(1.4, 0.0, abs(uv.y - 1.6)) * n2;
		// Kaugummis, Ölflecken
		vec2 kc = floor(uv * 2.3);
		float kd = length(fract(uv * 2.3) - 0.5 - (vec2(hash21(kc + 1.0), hash21(kc + 2.0)) - 0.5) * 0.7);
		col *= 1.0 - 0.38 * step(0.68, hash21(kc + 40.0)) * (1.0 - smoothstep(0.03, 0.05 + px * 2.3, kd)) * clamp(0.03 / px, 0.0, 1.0);
	}
	col *= 1.0 - 0.55 * seam;
	// Ablaufspuren unter Kanten: dunkle Fahnen, dazwischen Kalk
	float hor = dot(wpos.xz, normalize(vec2(-wn.z, wn.x) + vec2(1e-4)));
	float r1 = vnoise(vec2(hor * 3.1, wpos.y * 0.15));
	float r2 = vnoise(vec2(hor * 11.0 + 5.0, wpos.y * 0.4));
	float run = smoothstep(0.50, 0.88, r1 * 0.55 + r2 * 0.45);
	float dirt = (run * exp(-below * 0.9) * 0.9 + exp(-below * 7.0) * 0.30 + run * 0.16) * wall;
	// Saum am Boden und Algen: Rauschen nur dort rechnen, wo es vorkommt
	bool foot = above < 2.6 && down < 1.0;
	float sp = foot ? spots(uv * 1.3 + 9.0, px * 1.3, 6) : 0.5;
	dirt += (1.0 - smoothstep(0.0, 0.7, above + (sp - 0.5) * 0.9)) * 0.45 * (1.0 - stain);
	col = mix(col, vec3(0.062, 0.058, 0.047), clamp(dirt * age, 0.0, 0.8));
	if (stain > 0.0) {
		// Verwitterung: weiche ockerfarbene und graue Wolken, dünne Laufspuren, schmaler dunkler Saum, einzelne Spritzer
		float s1 = spots(uv * vec2(0.42, 0.62) + 21.0, px * 0.62, 6);
		float s2 = spots(uv * vec2(0.9, 1.3) + 5.0, px * 1.3, 6);
		col *= mix(1.0, mix(0.90, 1.05, smoothstep(0.22, 0.78, s1)), stain);
		col = mix(col, col * vec3(1.03, 0.98, 0.87), stain * smoothstep(0.40, 0.80, s2) * 0.7);
		float dr = spots(vec2(uv.x * 7.0 + (s2 - 0.5) * 0.6, uv.y * 0.35) + 41.0, px * 7.0, 4);
		col *= 1.0 - stain * 0.20 * smoothstep(0.60, 0.78, dr) * smoothstep(0.35, 0.60, s1) * wall;
		if (foot) {
			float fine = spots(uv * 11.0 + 31.0, px * 11.0, 4);
			float low = above + (sp - 0.5) * 0.75 + (fine - 0.5) * 0.10;
			float film = exp(-max(low, 0.0) * 3.4);
			col = mix(col, vec3(0.105, 0.092, 0.066) * mix(0.8, 1.2, fine), stain * clamp(film, 0.0, 1.0) * 0.62);
			// Moosansatz nur in der untersten Handbreit und nur stellenweise
			float moss = (1.0 - smoothstep(0.04, 0.34, low)) * smoothstep(0.50, 0.85, spots(uv * 27.0 + 57.0, px * 27.0, 3)) * smoothstep(0.50, 0.75, s2);
			col = mix(col, vec3(0.055, 0.066, 0.026), stain * moss * 0.6);
		}
		g += vec2(gnoise(uv * 43.0), gnoise(uv * 43.0 + 77.0)) * 0.16 * stain * clamp(0.008 / px, 0.0, 1.0);
	}
	// Algen im Schatten nahe dem Boden, Flechten auf waagerechten Kappen
	float algae = (1.0 - smoothstep(0.1, 1.6, above + (n1 - 0.5) * 1.4)) * smoothstep(0.52, 0.66, sp) * (1.0 - down) * (1.0 - stain);
	col = mix(col, vec3(0.060, 0.072, 0.030), algae * age * 0.6);
	float lime = smoothstep(0.80, 0.96, vnoise(vec2(hor * 5.0 + 17.0, wpos.y * 0.3))) * exp(-below * 0.9) * wall;
	if (down > 0.5) {
		float cr = abs(vnoise(uv * vec2(0.35, 0.9) + 2.0) - 0.5);
		lime = (1.0 - smoothstep(0.0, 0.02 + px * 0.5, cr)) * smoothstep(0.55, 0.85, vnoise(uv * 0.4 + 8.0)) * 0.7;
		col *= 1.0 - 0.28 * smoothstep(0.55, 0.8, vnoise(uv * vec2(0.25, 0.5) + 14.0));
	}
	col = mix(col, vec3(0.50, 0.49, 0.46), lime * 0.45 * age);
	// Markierung des Radwegs, abgefahren
	float mark = 0.0;
	if (mode == 2) {
		float worn = smoothstep(0.30, 0.62, vnoise(uv * vec2(2.1, 6.0)) * 0.6 + n3 * 0.4);
		float a = (1.0 - smoothstep(line_a.y - px, line_a.y + px, abs(uv.y - line_a.x))) * step(0.0, line_a.x) * mix(0.35, 0.95, worn);
		float inr = step(line_b_range.x, abs(uv.x)) * step(abs(uv.x), line_b_range.y);
		float b = (1.0 - smoothstep(line_b.y - px, line_b.y + px, abs(uv.y - line_b.x))) * step(0.0, line_b.x) * inr * mix(0.6, 1.0, worn);
		mark = max(a, b);
		col = mix(col, vec3(0.60, 0.60, 0.57) * mix(0.85, 1.05, n3), mark);
	}
	float shelter = down > 0.5 ? 0.05 : mix(0.55, 1.0, up);
	float w = wetness * shelter * (0.65 + 0.7 * mix(n1, run, wall));
	w = clamp(w, 0.0, 1.0);
	ALBEDO = col * mix(1.0, 0.60, w);
	ROUGHNESS = clamp(mix(mix(0.74, 0.98, rt), 0.26, w * mix(0.6, 0.95, up)), 0.18, 1.0);
	SPECULAR = mix(0.35, 0.5, w);
	// Sockel: Die Verdeckung ist je Eckpunkt gebacken, tiefe Werte liefen als schwarze Schlieren über ganze Flächen
	AO = mix(COLOR.r, 0.30 + 0.70 * COLOR.r, stain) * occ;
	AO_LIGHT_AFFECT = 0.2;
	// Licht vom Boden: Untersichten ganz, senkrechte Flächen nur, wenn etwas über ihnen liegt
	float under = down + (1.0 - down) * (1.0 - smoothstep(0.3, 0.7, abs(wn.y))) * smoothstep(0.98, 0.62, AO) * 0.55;
	vec3 em = ALBEDO * vec3(1.0, 0.95, 0.85) * 0.18 * (1.0 - night) * under * AO;
	if (glow > 0.0) {
		// Lichtleiste in 1,2 m Höhe, 0,45 m innerhalb der Deckkante: Beleuchtungsstärke einer Linie
		float d = (uv.y - 0.5) / 1.15;
		float e = 1.0 / pow(max(1.0 + d * d, 0.0), 1.5) * (0.85 + 0.15 * cos(uv.x * 6.2832 / 2.5));
		em += ALBEDO * glow_col * glow * e * night;
	}
	EMISSION = em;
	NORMAL = normalize(NORMAL + TANGENT * g.x * (1.0 - 0.6 * w) + BINORMAL * g.y * (1.0 - 0.6 * w));
}
