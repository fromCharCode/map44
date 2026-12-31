#[compute]
#version 450
// Wolkenkarte: berechnet Haufen- und Schleierwolken für die obere Himmelshälfte in eine oktaedrische Karte, kachelweise über
// viele Bilder verteilt (scripts/cloud_map.gd). shaders/sky.gdshader liest daraus Himmel = Luft * a + rgb.
// Früher lief der Strahlenmarsch in jedem Bild für jeden Himmelspunkt: 8 bis 10 ms bei 1080p.
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(rgba16f, set = 0, binding = 0) uniform restrict writeonly image2DArray out_map;
layout(set = 0, binding = 1) uniform sampler2D cloud_noise;
layout(set = 0, binding = 2) uniform sampler3D shape_noise;
layout(set = 0, binding = 3) uniform sampler3D detail_noise;
layout(set = 0, binding = 4, std140) uniform Params {
	vec4 sun;        // Richtung zur Sonne, Bestrahlungsstärke
	vec4 moon;       // Richtung zum Mond, Trübung
	vec4 wx;         // Bedeckung, Dunkel, Dichte, Lichtglocke der Stadt
	vec4 misc;       // Wolkenzeit, Grobschritte, Kantenlänge der Karte, Versatz des Rauschens
} par;
layout(push_constant, std430) uniform Push {
	ivec4 tile;      // Ecke x, Ecke y, Ebene, frei
} pc;

#define sun_dir par.sun.xyz
#define sun_e0 par.sun.w
#define moon_dir par.moon.xyz
#define turbidity par.moon.w
#define cloud_cover par.wx.x
#define cloud_dark par.wx.y
#define cloud_density par.wx.z
#define night_glow par.wx.w
#define cloud_time par.misc.x

const float RG = 6371.0;
const float RT = 6451.0;
const vec3 BETA_R = vec3(5.802e-3, 13.558e-3, 33.1e-3);
const float BETA_M = 3.996e-3;
const vec3 BETA_O = vec3(0.650e-3, 1.881e-3, 0.085e-3);

float sphere_exit(float r, float mu, float R) {
	return -r * mu + sqrt(max(r * r * (mu * mu - 1.0) + R * R, 0.0));
}

// Teilchendichten: x Rayleigh, y Mie, z Ozon
vec3 dens(float h) {
	return vec3(exp(-h / 8.0), exp(-h / 1.2), max(0.0, 1.0 - abs(h - 25.0) / 15.0));
}

vec3 extinct(vec3 d) {
	return BETA_R * d.x + vec3(BETA_M * 1.11 * turbidity) * d.y + BETA_O * d.z;
}

// Durchlässigkeit von der Höhe h (km) in Richtung mu bis zum Rand der Atmosphäre
vec3 transmit(float h, float mu) {
	float r = RG + h;
	// unter dem Horizont: weicher Übergang in den Erdschatten
	float mh = -sqrt(max(1.0 - (RG * RG) / (r * r), 0.0));
	float shadow = smoothstep(mh - 0.02, mh + 0.012, mu);
	float L = sphere_exit(r, max(mu, mh), RT);
	vec3 od = vec3(0.0);
	float t0 = 0.0;
	for (int i = 0; i < 6; i++) {
		float t1 = L * pow(float(i + 1) / 6.0, 2.2);
		float tm = 0.5 * (t0 + t1);
		float hh = sqrt(r * r + tm * tm + 2.0 * r * tm * max(mu, mh)) - RG;
		od += dens(max(hh, 0.0)) * (t1 - t0);
		t0 = t1;
	}
	return exp(-extinct(od)) * shadow;
}

float hg(float c, float g) {
	float g2 = g * g;
	return (1.0 - g2) / (12.5664 * pow(max(1.0 + g2 - 2.0 * g * c, 0.0), 1.5));
}

vec3 atmosphere(vec3 dir, vec3 ldir, float e0, int steps, out vec3 trans) {
	float h0 = 0.12;
	float r = RG + h0;
	float mu = max(dir.y, 0.0015);
	float L = sphere_exit(r, mu, RT);
	float c = dot(dir, ldir);
	float pr = 0.0596831 * (1.0 + c * c);
	float pm = mix(hg(c, 0.76), hg(c, 0.35), 0.25);
	vec3 od = vec3(0.0);
	vec3 sum = vec3(0.0);
	float t0 = 0.0;
	for (int i = 0; i < steps; i++) {
		float t1 = L * pow(max(float(i + 1) / float(steps), 0.0), 2.6);
		float dt = t1 - t0;
		float tm = 0.5 * (t0 + t1);
		float rr = sqrt(r * r + tm * tm + 2.0 * r * tm * mu);
		float h = max(rr - RG, 0.0);
		float mus = (r * ldir.y + tm * dot(dir, ldir)) / rr;
		vec3 d = dens(h);
		vec3 ext = extinct(d);
		vec3 tv = exp(-extinct(od) - ext * dt * 0.5);
		od += d * dt;
		vec3 ts = transmit(h, mus);
		vec3 sr = BETA_R * d.x;
		vec3 sm = vec3(BETA_M * turbidity * d.y);
		// Mehrfachstreuung: ungerichteter Anteil, reicht auch in den Erdschatten hinein (Dämmerung)
		vec3 ms = (sr + sm) * 0.0796 * (0.34 * ts + vec3(0.016, 0.022, 0.034) * smoothstep(-0.24, 0.10, mus));
		sum += tv * (ts * (sr * pr + sm * pm) + ms) * dt;
		t0 = t1;
	}
	trans = exp(-extinct(od));
	return sum * e0;
}

// ---- Wolken ---------------------------------------------------------------------------------------------
const float CB = 1.2;       // Untergrenze (km)
const float CT = 2.9;       // Obergrenze (km)

// Das Rauschen streut nur um 0,13 um seine Mitte: aufspreizen, sonst verformt es die Ränder nicht
float weit(float n) {
	return smoothstep(0.20, 0.78, n);
}

float cloud_field(vec3 p, bool fine) {
	float hf = clamp((p.y - CB) / (CT - CB), 0.0, 1.0);
	// Wind mit der Höhe etwas stärker: Türme neigen sich statt als Säulen zu stehen
	vec2 wp = p.xz + vec2(0.0062, 0.0027) * cloud_time + vec2(0.9, 0.35) * hf * hf;
	vec3 q = vec3(wp.x, p.y, wp.y);
	float s = textureLod(shape_noise, q * vec3(0.27, 0.34, 0.27), 0.0).r;
	float s2 = textureLod(shape_noise, q * vec3(0.83, 0.92, 0.83) + 0.31, 0.0).r;
	float w1 = textureLod(cloud_noise, wp * 0.027, 0.0).r;
	float w2 = textureLod(cloud_noise, wp * 0.0083 + 0.37, 0.0).r;
	float cov = clamp(cloud_cover + (w2 - 0.5) * 0.5 * (1.0 - cloud_dark), 0.0, 1.0);
	// Bedeckung nimmt mit der Höhe ab: breite Basis, runde Kuppen
	float shrink = mix(0.30, 0.06, cloud_dark) * hf * hf + mix(0.10, 0.02, cloud_dark) * hf;
	float col = w1 * 0.52 + s * 0.48 - (1.0 - cov) * 0.98 + mix(0.185 - 0.085 * smoothstep(0.35, 0.60, cloud_cover), 0.20, smoothstep(0.16, 0.45, cloud_dark)) - shrink;
	if (col <= 0.0) {
		return 0.0;
	}
	float prof = smoothstep(0.0, 0.05, hf) * (1.0 - smoothstep(0.72, 1.0, hf));
	float d = smoothstep(0.0, 0.20, col) * prof - (1.0 - weit(s2)) * mix(0.42, 0.22, cloud_dark);
	if (d <= 0.0) {
		return 0.0;
	}
	if (fine) {
		// Kuppen quellen wie Blumenkohl, die Unterkante franst faserig aus
		float e = weit(textureLod(detail_noise, q * 1.55 + vec3(0.0, cloud_time * 0.0010, 0.0), 0.0).r);
		float e2 = weit(textureLod(detail_noise, q * 4.7 + e * 0.05, 0.0).r);
		float e3 = weit(textureLod(detail_noise, q.zxy * 13.1 + 0.43, 0.0).r);
		float quell = (1.0 - e) * 0.52 + (1.0 - e2) * 0.31 + (1.0 - e3) * 0.17;
		float faser = e * 0.40 + e2 * 0.36 + (1.0 - e3) * 0.24;
		float er = mix(faser, quell, smoothstep(0.02, 0.22, hf)) * mix(0.95, 0.42, cloud_dark);
		d = clamp((d - er * (1.0 - smoothstep(0.15, 0.95, d))) / (1.0 - er * 0.55), 0.0, 1.0);
	}
	return clamp(d * 1.7, 0.0, 1.0);
}

vec4 clouds(vec3 dir, vec3 ldir, vec3 lcol, vec3 amb_top, vec3 amb_bot, float jitter, int steps) {
	float r = RG + 0.12;
	float t0 = sphere_exit(r, dir.y, RG + CB);
	float t1 = sphere_exit(r, dir.y, RG + CT);
	float seg = min(t1 - t0, 22.0);
	// Leerraum mit großen Schritten, in der Wolke viermal feiner
	float big = min(seg / float(steps), 0.17);
	float small = clamp(t0 * 0.0032, 0.007, big * 0.25);
	float c = dot(dir, ldir);
	float phase = max(hg(c, 0.70) * 0.75, hg(c, -0.20)) + 0.06 * hg(c, 0.95);
	// Mondlicht: Gerechnet wie die Sonne, blieben nur die dünnen Säume hell und zeichneten jede Wolke als Linie nach. Das
	// Auge sieht nachts vor allem das in der Wolke zerstreute Licht: breiter Schein um den Mond, Wolkenkörper schwach aufgehellt
	float mond = step(sun_dir.y, -0.09);
	phase = mix(phase, 0.55 * hg(c, 0.50) + 0.35 * hg(c, 0.15) + 0.10 * hg(c, 0.80), mond);
	float T = 1.0;
	vec3 acc = vec3(0.0);
	float t = t0 + small * jitter;
	const float SIG = 17.0;         // Auslöschung je km bei Dichte 1, für das Licht in der Wolke
	// In Blickrichtung dichter: Haufenwolken haben scharfe Ränder. Die Regendecke bleibt weich
	float sicht = SIG * mix(1.7, 1.0, max(smoothstep(0.10, 0.45, cloud_dark), 1.0 - smoothstep(-0.02, 0.16, sun_dir.y)));
	float dicht = SIG * mix(2.1, 0.38, max(mond, smoothstep(0.10, 0.45, cloud_dark)));
	float relief_l = smoothstep(0.10, 0.45, cloud_dark);
	bool in_cloud = false;
	float fertig = t0;
	int empty = 0;
	vec3 lstep = normalize(vec3(ldir.x, max(ldir.y, 0.06), ldir.z));
	for (int i = 0; i < steps * 5; i++) {
		if (t > t0 + seg) {
			break;
		}
		vec3 p = dir * t;
		p.y = sqrt(r * r + t * t + 2.0 * r * t * dir.y) - RG;       // Erdkrümmung
		if (!in_cloud) {
			if (cloud_field(p, false) > 0.0) {
				in_cloud = true;
				empty = 0;
				t = max(t - big, fertig) + small * jitter;
				continue;
			}
			t += big;
			continue;
		}
		float d = cloud_field(p, true) * cloud_density;
		if (d > 0.002) {
			empty = 0;
			float ld = 0.0;
			// Der erste Schritt zum Licht ist kurz: So werfen die Kuppen Schatten aufeinander und die Wolke bekommt Körper
			float ls = 0.022;
			vec3 lp = p;
			for (int k = 0; k < 6; k++) {
				lp += lstep * ls;
				ld += cloud_field(lp, k < 3) * ls;
				ls *= 1.95;
			}
			float od = ld * dicht * cloud_density;
			// Beer-Lambert mit angenäherter Mehrfachstreuung (drei Anteile; der dritte ist das Durchlicht dicker Wolken)
			float beer = exp(-od) * phase + 0.50 * exp(-od * 0.30) * mix(phase, 0.0796, 0.55) + 0.0796 * mix(0.34 / (1.0 + 0.16 * od), 0.30 * exp(-od * 0.10), relief_l);
			float powder = 1.0 - 0.55 * exp(-(d + ld * 14.0) * 3.2);
			float hf = clamp((p.y - CB) / (CT - CB), 0.0, 1.0);
			vec3 amb = mix(amb_bot, amb_top, sqrt(hf)) * mix(1.0, 0.45, cloud_dark);
			vec3 s = lcol * beer * powder * 1.9 + amb;
			float tr = exp(-d * sicht * small * (1.0 + 2.5 * (1.0 - T)));
			acc += T * (1.0 - tr) * s;
			T *= tr;
			if (T < 0.012) {
				T = 0.0;
				break;
			}
		} else {
			empty++;
			if (float(empty) * small > big * 1.2) {
				in_cloud = false;
				fertig = t;
			}
		}
		t += small * (1.0 + 2.5 * (1.0 - T));
	}
	return vec4(acc, T);
}

float n2(vec2 p) {
	return textureLod(cloud_noise, p, 0.0).r;
}

// Rauschen ohne feine Anteile (Stufe 3 = 64 Punkte, bikubisch geglättet) zum Verbiegen: Feines Rauschen knickte die
// Eisfasern zu Zickzacklinien.
float n2s(vec2 p) {
	vec2 q = p * 64.0 - 0.5;
	vec2 f = fract(q);
	q -= f;
	vec2 g = 1.0 - f;
	vec2 w0 = g * g * g / 6.0;
	vec2 w1 = (4.0 - 6.0 * f * f + 3.0 * f * f * f) / 6.0;
	vec2 w3 = f * f * f / 6.0;
	vec2 w2 = 1.0 - w0 - w1 - w3;
	vec2 a = (q - 0.5 + w1 / (w0 + w1)) / 64.0;
	vec2 b = (q + 1.5 + w3 / (w2 + w3)) / 64.0;
	vec2 m = w2 + w3;
	return mix(mix(textureLod(cloud_noise, a, 3.0).r, textureLod(cloud_noise, vec2(b.x, a.y), 3.0).r, m.x),
		mix(textureLod(cloud_noise, vec2(a.x, b.y), 3.0).r, textureLod(cloud_noise, b, 3.0).r, m.x), m.y);
}

// Federwolken: Felder von rund 20 km, deren Eisfasern mit dem Höhenwind ziehen und sich dabei verbiegen. Die Fasern
// fressen das Feld von den Rändern her an, statt es als gleichmäßiger Kamm zu überdecken.
float cirrus(vec2 p) {
	// zwei unabhängige Verschiebungen: die Rauschtextur hat nur einen Kanal
	vec2 w = vec2(n2s(p * 0.0090 + 0.13), n2s(p.yx * 0.0090 + 0.61)) - 0.5;
	vec2 w2 = vec2(n2s(p * 0.037 + 0.29), n2s(p.yx * 0.037 + 0.83)) - 0.5;
	vec2 q = p + w * 3.6 + w2 * 0.40;        // klein gegen die Wellenlänge, sonst faltet sich das Muster zu Kringeln
	vec2 f = vec2(q.x * 0.92 + q.y * 0.39, q.y * 0.92 - q.x * 0.39);
	float fib = n2(f * vec2(0.0100, 0.041) + 0.40) * 0.54 + n2(f * vec2(0.0230, 0.103) + 0.70) * 0.31 + n2(f * vec2(0.054, 0.231) + 0.15) * 0.15;
	float field = n2(p * 0.0046 + w * 0.05) * 0.72 + n2(p * 0.0170 + 0.52) * 0.28 + (cloud_cover - 0.42) * 0.2;
	float d = smoothstep(0.46, 1.02, field + (fib - 0.5) * 0.95);
	return d * (0.20 + 0.40 * d);
}

// Tiefe Wolkenfetzen unter einer Regendecke (500 m über Grund): zerrissen, dunkler als die Decke
float scud(vec2 p) {
	vec2 q = p + (vec2(n2(p * 0.11 + 0.21), n2(p.yx * 0.11 + 0.77)) - 0.5) * 0.28;
	float f = n2(q * 0.052 + 0.08) * 0.56 + n2(q * vec2(0.17, 0.21) + 0.35) * 0.28 + n2(q * vec2(0.51, 0.62) + 0.66) * 0.16;
	return smoothstep(0.50, 0.70, f);
}


void main() {
	ivec2 px = pc.tile.xy + ivec2(gl_GlobalInvocationID.xy);
	vec2 e = (vec2(px) + 0.5) / par.misc.z * 2.0 - 1.0;
	vec2 h = vec2(e.x + e.y, e.x - e.y) * 0.5;
	vec3 dir = normalize(vec3(h.x, 1.0 - abs(h.x) - abs(h.y), h.y));
	if (dir.y <= 0.012) {
		imageStore(out_map, ivec3(px, pc.tile.z), vec4(0.0, 0.0, 0.0, 1.0));
		return;
	}
	float sh = sun_dir.y;
	float nt = 1.0 - smoothstep(-0.14, 0.08, sh);
	vec3 trans;
	// reine Luft: in diese Farbe tauchen ferne Wolken ein
	vec3 air = atmosphere(dir, sun_dir, sun_e0, 12, trans);
	if (nt > 0.001) {
		air += nt * vec3(0.0030, 0.0033, 0.0046) * (0.6 + 0.4 * dir.y);
		air += nt * night_glow * vec3(0.0180, 0.0125, 0.0082) * exp(-dir.y * 4.0);
	}
	vec3 st0 = transmit(2.2, sh) * sun_e0;
	vec3 zen = atmosphere(vec3(0.0, 1.0, 0.0), sun_dir, sun_e0, 6, trans);
	vec3 hor = atmosphere(normalize(vec3(-sun_dir.x, 0.35, -sun_dir.z) + 1e-4), sun_dir, sun_e0, 6, trans);
	vec3 amb_t = mix(zen, hor, 0.55) * 1.05 + nt * vec3(0.0010, 0.0014, 0.0024);
	// Unterseite: Bodenlicht der besonnten Stadt, nachts Laternenlicht
	vec3 amb_b = mix(zen, hor, 0.5) * 0.52 + st0 * max(sh, 0.0) * 0.016;
	const vec3 LUM = vec3(0.2126, 0.7152, 0.0722);
	float lum = dot(amb_t, LUM) + dot(st0, LUM) * max(sh, 0.0) * 0.030;
	float grey = clamp(cloud_dark * 1.6 + max(cloud_cover - 0.55, 0.0), 0.0, 0.92);
	amb_t = mix(amb_t, vec3(0.97, 0.99, 1.04) * lum * 1.25, grey);
	amb_b = mix(amb_b, vec3(0.97, 0.99, 1.04) * lum * 0.95, grey);
	// Nachts strahlt die Stadt die Wolken von unten an: je dichter die Decke, desto heller
	amb_b += nt * night_glow * vec3(0.0085, 0.0062, 0.0042) * (1.0 + 1.8 * smoothstep(0.5, 1.0, cloud_cover));
	vec3 lc = st0;
	vec3 ld = sun_dir;
	if (sh < -0.09) {
		ld = moon_dir;
		lc = vec3(0.010, 0.012, 0.015) * smoothstep(-0.02, 0.1, moon_dir.y);
	}
	// Schleierwolken in 8 km Höhe; ziehen am Himmel gleich schnell wie die Haufenwolken, damit der Ausgleich im
	// Himmel-Shader (cloud_drift) für beide stimmt
	vec2 cv = dir.xz / (dir.y + 0.09) * 8.0 + vec2(0.0062, 0.0027) * cloud_time * 5.0;
	float ci = cirrus(cv) * smoothstep(0.03, 0.22, dir.y);
	vec3 cicol = lc * (0.085 + 0.55 * hg(dot(dir, ld), 0.62)) + amb_t * 0.7;
	// Haufenwolken, in der Ferne in den Dunst getaucht
	float ign = fract(52.9829189 * fract(dot(vec2(px), vec2(0.06711056, 0.00583715))) + par.misc.w);
	vec4 cl = clouds(dir, ld, lc, amb_t, amb_b, ign, int(par.misc.y));
	float dist = sphere_exit(RG + 0.12, dir.y, RG + CB);
	float lid = smoothstep(0.30, 0.80, cloud_dark);
	float relief = smoothstep(0.06, 0.34, cloud_dark);
	if (relief > 0.0) {
		// geschlossene Decke: Ihre Helligkeit hängt davon ab, wie dick sie über einem Punkt ist. Große Felder, darin weiche Ballen
		vec2 gp = dir.xz * dist + vec2(0.0062, 0.0027) * cloud_time;
		vec2 gw = gp + (vec2(n2(gp * 0.040 + 0.17), n2(gp.yx * 0.040 + 0.57)) - 0.5) * 0.7;
		float ball = textureLod(shape_noise, vec3(gw * 0.105, 0.37), 0.0).r * 0.62 + textureLod(shape_noise, vec3(gw * 0.29, 0.71), 0.0).r * 0.38;
		float thick = n2(gw * 0.0125) * 0.50 + ball * 0.34 + n2(gw * 0.058 + 0.3) * 0.16;
		cl.rgb *= mix(1.0, exp((0.5 - thick) * 2.3), relief);
		float low = sphere_exit(RG + 0.12, dir.y, RG + 0.55);
		float fz = scud(dir.xz * low + vec2(0.0062, 0.0027) * 0.28 * cloud_time) * lid * 0.62 * exp(-low * 0.10);
		cl.rgb = mix(cl.rgb, amb_b * 0.52, fz);
		cl.a *= 1.0 - fz;
	}
	float haze = 1.0 - exp(-dist * (0.030 + 0.030 * cloud_dark) * (0.6 + 0.16 * turbidity));
	float vis = mix(smoothstep(0.012, 0.07, dir.y), 1.0, lid);       // Regendecke bis zum Horizont, dort ist sie nur noch Dunst
	// unter einer geschlossenen Decke trifft keine Sonne die Luft am Horizont: dort zählt das zerstreute Licht des ganzen Himmels
	// nachts trägt der Dunst das Licht der Stadt, zum Horizont hin am meisten
	vec3 far = mix(air, hor * 1.5 + nt * night_glow * vec3(0.0190, 0.0138, 0.0094), lid * 0.8);
	cl.rgb = mix(cl.rgb, mix(far, vec3(dot(far, LUM)), cloud_dark * (1.0 - 0.7 * nt)) * (1.0 - cl.a), haze);
	float through = mix(1.0, cl.a, vis);
	vec3 add = cicol * ci * through + cl.rgb * vis;
	imageStore(out_map, ivec3(px, pc.tile.z), vec4(max(add, vec3(0.0)), through * (1.0 - ci)));
}
