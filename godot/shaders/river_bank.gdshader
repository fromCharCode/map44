shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

// Deckwerk am Elbufer. UV = (Meter längs, Meter quer ab Uferlinie; 9 = loser Stein),
// UV2 = (Höhe über dem Wasserspiegel, Anteil Pflasterböschung, negativ: Anteil Kiesstrand).

global uniform float wetness;

uniform sampler2D rock_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool stream = false;          // Steine an einem Bach: Ihr Ursprung liegt auf dem Wasserspiegel
uniform bool dry = false;             // Kies auf einer Bank neben dem Bach: liegt auf dem Boden, ohne nassen Saum und Algen
const vec3 ELBE = vec3(0.00028535, 0.00010877, -8.4754);

varying vec3 wpos;
varying vec3 wn;
varying vec3 lpos;
varying flat vec3 stone_id;
varying flat float stone_y;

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

// Foto-Oberfläche ohne Wiederholung: zwei gedrehte Ausschnitte, an einer Rauschkante hart gewechselt statt gemittelt
// (Mitteln macht aus Steinen Brei)
void bed(vec2 p, float tile, float seed, out vec3 col, out vec2 nt, out float rough) {
	float m = smoothstep(0.46, 0.54, vnoise(p * 0.55 + seed) * 0.7 + vnoise(p * 2.3 + seed) * 0.3);
	vec2 ua = p / tile;
	vec2 ub = vec2(-p.y, p.x) / (tile * 1.13) + 0.37 + seed;
	vec2 na = texture(rock_normal, ua).rg * 2.0 - 1.0;
	vec2 nb = texture(rock_normal, ub).rg * 2.0 - 1.0;
	nb = vec2(-nb.y, nb.x);
	col = mix(texture(rock_albedo, ua).rgb, texture(rock_albedo, ub).rgb, m);
	nt = mix(na, nb, m);
	rough = mix(texture(rock_rough, ua).r, texture(rock_rough, ub).r, m);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Steine sind je Achse verschieden gestreckt: Normale durch das Quadrat der Streckung teilen
	mat3 m3 = mat3(MODEL_MATRIX);
	wn = normalize(m3 * (NORMAL / vec3(dot(m3[0], m3[0]), dot(m3[1], m3[1]), dot(m3[2], m3[2]))));
	lpos = VERTEX;
	vec2 o = MODEL_MATRIX[3].xz;
	stone_y = MODEL_MATRIX[3].y;
	stone_id = vec3(hash21(o * 7.3), hash21(o * 7.3 + 19.0), hash21(o * 7.3 + 41.0));
}

void fragment() {
	bool loose = UV.y > 8.0;
	float over = dry ? 0.42 : stream ? wpos.y - stone_y + 0.02 : wpos.y - (ELBE.x * wpos.x + ELBE.y * wpos.z + ELBE.z);
	vec2 p = wpos.xz;
	float px = max(length(fwidth(p)), 1e-4);
	float n1 = vnoise(p * 0.45);
	float n2 = vnoise(p * 1.9 + 7.0);
	float beach = loose ? 0.0 : clamp(-UV2.y, 0.0, 1.0);
	// oberer Rand läuft unregelmäßig ins Gras aus, am Kiesstrand in einzelnen Flecken
	float rim = 2.4 + 1.9 * (n1 * 0.6 + n2 * 0.4) + max(UV2.y, 0.0) * 1.5;
	rim += beach * (vnoise(p * 3.7 + 23.0) * 1.6 + vnoise(p * 9.0) * 0.6 - 1.3);
	if (!loose && UV.y > rim) {
		discard;
	}
	vec3 col;
	vec2 nt;
	float rough;
	vec3 bend = vec3(0.0);
	if (loose) {
		// Bruchstein: Oberflächentextur auf der jeweils größten Achse, jeder Stein mit eigenem Ausschnitt und Ton
		vec3 an = abs(normalize(lpos));
		vec2 q = an.y > max(an.x, an.z) ? lpos.xz : (an.x > an.z ? lpos.zy : lpos.xy);
		q = q * 0.16 + stone_id.xy;
		float g = dot(texture(face_albedo, q).rgb, vec3(0.5, 0.9, 1.1));
		nt = texture(face_normal, q).rg * 2.0 - 1.0;
		vec3 tone = mix(vec3(0.120, 0.112, 0.100), vec3(0.255, 0.225, 0.180), stone_id.z);
		tone = stone_id.x > 0.94 ? vec3(0.185, 0.118, 0.082) : tone;
		if (stream) {
			// Plauenscher Grund: Syenodiorit, im Bruch hell rosagrau, sonst dunkel graubraun (Fotos vom Bienertwehr)
			tone = mix(vec3(0.082, 0.075, 0.066), vec3(0.205, 0.174, 0.146), stone_id.z * stone_id.z * 0.7 + stone_id.x * 0.3);
		}
		if (dry) {
			// Ausgeblichenes Geröll, hell graubeige (Foto der Kiesbank unterhalb der Hamburger Straße, 12. Mai 2024)
			tone = mix(vec3(0.150, 0.136, 0.116), vec3(0.330, 0.300, 0.255), stone_id.z * 0.7 + stone_id.x * 0.3);
		}
		col = tone * clamp(g * 1.05, 0.35, 1.7);
		rough = 0.85;
		bend = vec3(nt.x, 0.0, nt.y) * 0.7;
	} else {
		// am Wasser grobe Schüttung, nach oben feiner Kies
		vec3 cb;
		vec2 nb;
		float rb;
		bed(p, 4.6, 0.0, col, nt, rough);
		bed(p, 2.3, 5.0, cb, nb, rb);
		float up = smoothstep(0.42, 0.58, clamp((UV.y - 0.6) / 2.4, 0.0, 1.0) * 0.8 + n2 * 0.35);
		col = mix(col, cb, up);
		nt = mix(nt, nb, up);
		rough = mix(rough, rb, up);
		if (beach > 0.01) {
			// Kiesstrand: Gerölle von 3 bis 8 cm
			bed(p, 1.1, 11.0, cb, nb, rb);
			col = mix(col, cb * 1.08, beach);
			nt = mix(nt, nb * 0.8, beach);
			rough = mix(rough, rb, beach);
		}
		// getrockneter Schlick zwischen den Steinen, großräumig hellere und dunklere Partien
		col *= mix(0.78, 1.22, n1);
		bend = vec3(nt.x, 0.0, -nt.y) * 1.15;
	}
	// Pflasterböschung: Bruchsteine 0,42 x 0,28 m im Verband
	float pave = loose ? 0.0 : max(UV2.y, 0.0);
	if (pave > 0.01) {
		vec2 b = vec2(UV.x / 0.42, (UV.y + over) / 0.40);
		float row = floor(b.y);
		b.x += hash21(vec2(row, 3.0));
		vec2 id = floor(b);
		vec2 e = min(fract(b), 1.0 - fract(b)) * vec2(0.42, 0.40);
		float joint = 1.0 - smoothstep(0.012, 0.030 + px, min(e.x, e.y) + (n2 - 0.5) * 0.012);
		vec3 st = mix(vec3(0.16, 0.145, 0.12), vec3(0.29, 0.25, 0.195), hash21(id)) * (0.8 + 0.4 * vnoise(p * 9.0));
		st = mix(st, vec3(0.050, 0.055, 0.028), joint * clamp(0.05 / px, 0.2, 1.0) * 0.8);
		col = mix(col, st, pave);
		vec2 pn = (fract(b) - 0.5) * vec2(-0.25, 0.25) * (1.0 - joint) + nt * 0.35;
		bend = mix(bend, vec3(pn.x, 0.0, -pn.y), pave);
	}
	// Höhenzonen: nasser Saum, Algen, Schlammschleier, Gras in den Fugen
	float a = over + (n2 - 0.5) * 0.10 + 0.012 * sin(TIME * 1.3 + p.x * 0.8 + p.y * 0.6);
	float wet = 1.0 - smoothstep(0.03, 0.15, a);
	float alg = (1.0 - smoothstep(0.02, 0.34, a)) * (0.45 + 0.55 * n1);
	float silt = smoothstep(0.10, 0.35, a) * (1.0 - smoothstep(0.5, 1.4, a));
	col = mix(col, vec3(0.040, 0.050, 0.020), alg * 0.62);
	col = mix(col, vec3(0.205, 0.180, 0.135), silt * 0.35 * n1);
	float moss = smoothstep(0.45, 0.9, a) * smoothstep(0.42, 0.72, n1 * 0.5 + n2 * 0.5);
	col = mix(col, vec3(0.055, 0.075, 0.024), moss * (loose ? 0.25 : 0.65));
	wet = max(wet, wetness * 0.8);
	ALBEDO = col * mix(1.0, 0.50, wet);
	ROUGHNESS = mix(clamp(rough + 0.1, 0.6, 1.0), 0.34, wet);
	SPECULAR = mix(0.35, 0.5, wet);
	// lose Steine liegen im Kies: unten dunkler
	AO = loose ? smoothstep(-0.9, 0.5, lpos.y) * 0.6 + 0.4 : mix(1.0, 0.72, smoothstep(0.35, 0.0, a));
	AO_LIGHT_AFFECT = 0.35;
	float k = clamp(0.06 / px, 0.15, 1.0);
	vec3 nw = normalize(normalize(wn) + bend * k);
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
}
