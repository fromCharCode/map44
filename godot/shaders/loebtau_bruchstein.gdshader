shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Ufermauern der Weißeritz in Löbtau und Plauen: Bruchstein aus unregelmäßigen Vielecken, rötlich braun bis grau, mit hellen,
// leicht vortretenden Mörtelfugen und einer Abdeckung aus hellen Steinplatten (Fotos vom 30.4.2024 und 12.6.2022).
// Bauteilkoordinaten wie bridge_stone.gdshader: UV in Metern, UV2 = (unter der Krone, über dem Fuß), COLOR = (Verdeckung, Bauteil / 16).

global uniform float wetness;

uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float stein_m = 0.36;         // mittlere Steingröße
uniform float rot = 1.0;              // 1 = alte rötliche Mauer, 0 = neue graue Mauer

varying vec3 wpos;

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
}

void fragment() {
	bool platte = COLOR.g > 0.2;
	float px = max(length(fwidth(UV)), 1e-4);
	float gross = vnoise(UV * vec2(0.11, 0.35) + 3.0);
	float mittel = vnoise(UV * 0.9 + 11.0);
	float fein = vnoise(UV * 9.0);
	vec3 col;
	vec2 bend;
	float rauh;
	float fuge;
	if (platte) {
		// Abdeckplatten, 1 m lang, hell und fleckig von Flechten
		float x = UV.x / 1.02;
		float nr = floor(x);
		float k = min(fract(x), 1.0 - fract(x)) * 1.02;
		fuge = (1.0 - smoothstep(0.004, 0.012 + px, k)) * (1.0 - smoothstep(0.05, 0.3, px));
		col = mix(vec3(0.270, 0.245, 0.205), vec3(0.385, 0.350, 0.290), hash22(vec2(nr, 4.0)).x);
		col *= mix(0.72, 1.12, mittel * 0.6 + fein * 0.4);
		col = mix(col, vec3(0.080, 0.080, 0.062), fuge * 0.8);
		bend = (vec2(fein, vnoise(UV * 9.0 + 40.0)) - 0.5) * 0.25;
		rauh = 0.9;
	} else {
		// etwas breiter als hoch, in den Zellen leicht verzogen, damit keine Wabe entsteht
		vec2 q = UV / (vec2(1.18, 0.92) * stein_m) + (vec2(mittel, vnoise(UV * 0.9 + 60.0)) - 0.5) * 0.9;
		vec2 ci = floor(q);
		vec2 cf = q - ci;
		vec2 best = vec2(0.0);
		vec2 id = vec2(0.0);
		float d1 = 8.0;
		for (int j = -1; j <= 1; j++) {
			for (int i = -1; i <= 1; i++) {
				vec2 g = vec2(float(i), float(j));
				vec2 r = g + 0.08 + 0.84 * hash22(ci + g) - cf;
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
				vec2 r = g + 0.08 + 0.84 * hash22(ci + g) - cf;
				vec2 w = r - best;
				if (dot(w, w) > 1e-4) {
					kante = min(kante, dot(0.5 * (best + r), normalize(w)));
				}
			}
		}
		kante *= stein_m;
		vec2 rnd = hash22(id + 9.0);
		fuge = 1.0 - smoothstep(0.010, 0.020 + px, kante + (fein - 0.5) * 0.010);
		fuge = mix(fuge, 0.16, smoothstep(0.05, 0.20, px));
		// Porphyr und Syenit: rotbraun, rosagrau, einzelne graue und dunkle Steine
		vec3 alt = mix(vec3(0.150, 0.092, 0.070), vec3(0.290, 0.195, 0.155), rnd.x);
		alt = rnd.y > 0.80 ? vec3(0.185, 0.165, 0.145) * mix(0.8, 1.3, rnd.x) : (rnd.y < 0.10 ? alt * 0.6 : alt);
		vec3 neu = mix(vec3(0.085, 0.080, 0.076), vec3(0.200, 0.185, 0.170), rnd.x);
		vec2 tq = UV * 0.5 + rnd * 3.0;
		float gk = dot(texture(face_albedo, tq).rgb, vec3(0.5, 0.9, 1.1));
		col = mix(neu, alt, rot) * clamp(gk, 0.5, 1.45);
		vec3 moertel = mix(vec3(0.230, 0.205, 0.170), vec3(0.330, 0.300, 0.250), mittel);
		col = mix(col, moertel, fuge * 0.85);
		// Ruß und Algen: oben unter der Platte dunkel, am Fuß grün und feucht, großräumig fleckig
		col *= mix(0.62, 1.0, smoothstep(0.0, 0.35 + 0.5 * mittel, UV2.x));
		col *= mix(0.72, 1.12, gross);
		float feucht = 1.0 - smoothstep(0.0, 0.5 + 0.7 * mittel, UV2.y - 0.15);
		col = mix(col, col * vec3(0.55, 0.62, 0.42), feucht * 0.8);
		vec2 nt = texture(face_normal, tq).rg * 2.0 - 1.0;
		bend = (rnd - 0.5) * 0.35 + nt * 0.6 - normalize(best + 1e-5) * 0.55 * (1.0 - smoothstep(0.0, 0.05, kante));
		bend *= clamp(0.05 / px, 0.12, 1.0);
		rauh = 0.92;
	}
	float wet = wetness * 0.75;
	ALBEDO = col * mix(1.0, 0.62, wet);
	ROUGHNESS = mix(rauh, 0.42, wet);
	SPECULAR = 0.35;
	AO = COLOR.r * (1.0 - 0.25 * fuge);
	AO_LIGHT_AFFECT = 0.3;
	NORMAL = normalize(NORMAL + TANGENT * bend.x + BINORMAL * bend.y);
}
