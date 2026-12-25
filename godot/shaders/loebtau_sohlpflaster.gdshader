shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Sohlen- und Bermenpflaster der Weißeritz in Löbtau: große, gesetzte Wasserbausteine aus hellem Gestein mit offenen Fugen, je nach
// Abschnitt mehr oder weniger überwachsen. COLOR.r = Steinanteil aus dem Luftbild, COLOR.g > 0.5 = kleinteiliges Pflaster (Freiberger
// Straße), COLOR.b = 1 nur Bewuchs (Böschungen), UV2.x = Abstand zur Wasserkante in Metern.

global uniform float wetness;

uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float stein_m = 0.95;           // mittlere Kantenlänge der Steine

varying vec3 wpos;
varying vec3 wn;

vec2 hash22(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash22(i).x, hash22(i + vec2(1.0, 0.0)).x, f.x), mix(hash22(i + vec2(0.0, 1.0)).x, hash22(i + vec2(1.0, 1.0)).x, f.x), f.y);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float pf = step(0.5, COLOR.g);
	float sm = mix(stein_m, 0.42, pf);
	vec2 q = wpos.xz / sm;
	float px = max(length(fwidth(wpos.xz)), 1e-4);
	// Zellen: nächster Stein und Abstand zur Kante gegen den Nachbarn
	vec2 ci = floor(q);
	vec2 cf = fract(q);
	vec2 best = vec2(0.0);
	vec2 id = vec2(0.0);
	float d1 = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 r = g + 0.12 + 0.76 * hash22(ci + g) - cf;
			float d = dot(r, r);
			if (d < d1) {
				d1 = d;
				best = r;
				id = ci + g;
			}
		}
	}
	float kante = 8.0;
	for (int j = -2; j <= 2; j++) {
		for (int i = -2; i <= 2; i++) {
			vec2 g = id - ci + vec2(float(i), float(j));
			vec2 r = g + 0.12 + 0.76 * hash22(ci + g) - cf;
			vec2 w = r - best;
			if (dot(w, w) > 1e-4) {
				kante = min(kante, dot(0.5 * (best + r), normalize(w)));
			}
		}
	}
	kante *= sm;
	vec2 rnd = hash22(id + 17.0);
	float n1 = vnoise(wpos.xz * 0.23);
	float n2 = vnoise(wpos.xz * 1.3 + 7.0);
	float n3 = vnoise(wpos.xz * 8.0);
	float fuge = (0.030 + 0.045 * rnd.y) * mix(1.0, 0.45, pf);
	float joint = 1.0 - smoothstep(fuge * 0.5, fuge + 0.02 + px, kante + (n3 - 0.5) * 0.03);
	joint = mix(joint, 0.22, smoothstep(0.12, 0.45, px));
	// Gestein: hell gelbgrau bis grau, einzelne rötliche und dunkle Steine
	vec2 tq = wpos.xz * 0.40 + rnd;
	float gk = dot(texture(face_albedo, tq).rgb, vec3(0.5, 0.9, 1.1));
	vec3 st = mix(vec3(0.200, 0.186, 0.160), vec3(0.385, 0.355, 0.295), rnd.x) * clamp(gk, 0.55, 1.4);
	st = rnd.y > 0.90 ? st * vec3(0.98, 0.76, 0.66) : (rnd.y < 0.08 ? st * 0.62 : st);
	st *= mix(1.0, 0.80 + 0.35 * n2, 0.7);
	// Bewuchs: erst die Fugen, dann ganze Flächen, Schwelle nach dem gemessenen Anteil
	float m = n1 * 0.62 + n2 * 0.38;
	// Das Kraut kriecht aus den Fugen über die Steine, deren Mitte bleibt am längsten frei
	float gruen = 1.0 - smoothstep(-0.05, 0.05, mix(0.24, 0.80, COLOR.r) - m + (min(kante / sm, 0.5) - 0.22) * 0.42 * clamp(0.25 / px, 0.0, 1.0));
	gruen = max(gruen, COLOR.b);
	// Grundfarbe wie die Halme in loebtau_ufergras.gdshader, etwas dunkler, weil man zwischen sie hineinsieht
	vec3 kraut = mix(vec3(0.044, 0.060, 0.020), vec3(0.098, 0.118, 0.040), n3 * 0.55 + n2 * 0.45);
	vec3 erde = mix(vec3(0.060, 0.050, 0.036), vec3(0.120, 0.100, 0.072), n2);
	float fgruen = smoothstep(0.35, 0.75, n2 + (0.5 - COLOR.r) * 0.6);
	vec3 col = mix(st, mix(erde, kraut, fgruen), joint * 0.92);
	float n4 = mix(0.5, vnoise(wpos.xz * 23.0), clamp(0.02 / px, 0.0, 1.0));
	col = mix(col, mix(kraut * (0.72 + 0.56 * n4) * mix(0.75, 1.20, n1), erde, 0.30 * n2), gruen * 0.97);
	// Feiner Schwemmsand über dem bündigen Pflaster
	col = mix(col, vec3(0.300, 0.262, 0.200) * (0.85 + 0.3 * n3), pf * 0.62 * smoothstep(0.30, 0.62, n1 * 0.5 + n2 * 0.5));
	// Wasserkante: nass und veralgt
	float nass = 1.0 - smoothstep(0.05, 0.75 + 0.5 * n2, UV2.x);
	col *= mix(1.0, 0.42, nass);
	col = mix(col, col * vec3(0.92, 1.0, 0.78), nass);
	float wet = max(wetness * 0.8, nass);
	ALBEDO = col * mix(1.0, 0.58, wetness * 0.8);
	ROUGHNESS = mix(mix(0.86, 0.96, gruen), 0.48, wet);
	SPECULAR = mix(0.35, 0.5, wet);
	AO = 1.0 - 0.55 * joint * (1.0 - gruen);
	AO_LIGHT_AFFECT = 0.35;
	// Jeder Stein liegt etwas anders, zur Fuge hin rund
	vec3 n = normalize(wn);
	vec2 nt = texture(face_normal, tq).rg * 2.0 - 1.0;
	vec2 kipp = (rnd - 0.5) * 0.22 + normalize(best + 1e-5) * -0.45 * (1.0 - smoothstep(0.0, 0.16, kante));
	kipp *= mix(1.0, 0.40, pf);
	vec2 bend = mix(kipp + nt * 0.45, (vec2(n3, n2) - 0.5) * 0.8, gruen) * clamp(0.14 / px, 0.10, 1.0);
	bend *= 1.0 - 0.72 * wet;            // ein Wasserfilm glättet, sonst glitzerte die Kante in weißen Schlieren
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + vec3(bend.x, 0.0, bend.y)), 0.0)).xyz);
}
