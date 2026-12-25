shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;

// Gusseinbauten in der Fahrbahn, bündig aufgelegt (scripts/dressing.gd spawn_iron):
// INSTANCE_CUSTOM = Art, Zufall, Breite, Länge in m. Art 0 Schachtdeckel, 1 Straßenablauf, 2 ovale Hydrantenkappe
// (Unterflurhydrant), 3 Schieberkappe. Form, Tiefe und Schmutz werden gerechnet: aus jeder Nähe scharf, keine Textur.

global uniform float wetness;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying flat vec4 cd;
varying vec3 wpos;
varying vec3 w_n;
varying vec3 w_x;
varying vec3 w_z;

void vertex() {
	cd = INSTANCE_CUSTOM;
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_n = normalize((MODEL_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	w_x = normalize((MODEL_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
	w_z = normalize((MODEL_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
	vec3 to = CAMERA_POSITION_WORLD - wpos;
	vec3 vp = (VIEW_MATRIX * vec4(wpos + to * clamp(0.005 + 0.025 / max(length(to), 1.0), 0.0, 0.035), 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(vp, 1.0);
}

float sat(float x) { return clamp(x, 0.0, 1.0); }

float box_d(vec2 p, vec2 b, float r) {
	vec2 q = abs(p) - b + r;
	return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

// Höhe in m (0 = Oberkante) und Stoff: x = Eisen, y = Beton, z = tiefer Schacht, w = Deckung
float surf(vec2 p, int kind, float rnd, vec2 size, float w, out vec4 m) {
	float h = 0.0;
	m = vec4(1.0, 0.0, 0.0, 1.0);
	if (kind == 0) {
		float r = length(p);
		float a = atan(p.y, p.x);
		m.w = 1.0 - smoothstep(-w, w, r - 0.392);
		float gap = 1.0 - smoothstep(0.003, 0.003 + w, abs(r - 0.3125));
		h -= 0.012 * gap;
		m.z = gap * 0.8;
		if (rnd < 0.6) {
			// Betonfüllung mit Eisenrand und Lüftungslöchern
			float inner = 1.0 - smoothstep(-w, w, r - 0.262);
			float ha = (fract(a / 6.2831853 * 16.0) - 0.5) * 6.2831853 / 16.0 * 0.285;
			float hole = 1.0 - smoothstep(0.011 - w, 0.011 + w, length(vec2(ha, r - 0.285)));
			float bar = 1.0 - smoothstep(0.012 - w, 0.012 + w, min(abs(p.x), abs(p.y)));
			bar *= step(0.09, r);
			float hub = 1.0 - smoothstep(-w, w, r - 0.055);
			m.y = inner * (1.0 - max(bar, hub));
			h -= 0.003 * m.y;
			m.z = max(m.z, hole);
			h -= 0.02 * hole;
		} else {
			// Vollguss mit Noppen
			vec2 q = p * mat2(vec2(0.7071, 0.7071), vec2(-0.7071, 0.7071)) / 0.034;
			vec2 f = abs(fract(q) - 0.5);
			float st = 1.0 - smoothstep(0.26, 0.36 + w * 12.0, max(f.x, f.y));
			float in_ = 1.0 - smoothstep(-0.004, 0.004, r - 0.272);
			h += in_ * (st * 0.004 - 0.004);
			vec2 e = vec2(abs(p.x) - 0.2, p.y);
			float key = 1.0 - smoothstep(-w, w, box_d(e, vec2(0.022, 0.010), 0.008));
			m.z = max(m.z, key);
			h -= 0.02 * key;
		}
	} else if (kind == 1) {
		vec2 b = size * 0.5 - 0.012;
		m.w = 1.0 - smoothstep(-w, w, box_d(p, b, 0.008));
		vec2 q = vec2(abs(p.x), p.y);
		float inner = box_d(p, b - 0.022, 0.004);
		// zwei Reihen Schlitze quer zur Fahrtrichtung (Fahrradsicher), Mittelsteg
		float px = p.y / 0.036;
		float sl = abs(fract(px) - 0.5) * 0.036;
		float slot = (1.0 - smoothstep(0.011 - w, 0.011 + w, sl)) * (1.0 - smoothstep(-w, w, inner + 0.008));
		slot *= smoothstep(0.012 - w, 0.012 + w, q.x);
		m.z = slot;
		h -= 0.03 * slot;
		h -= 0.008 * (1.0 - smoothstep(0.002, 0.002 + w, abs(inner)));
	} else if (kind == 2) {
		vec2 e = size * 0.5 - 0.012;
		float r = length(p / e);
		float d = (r - 1.0) * min(e.x, e.y);
		m.w = 1.0 - smoothstep(-w, w, d);
		float gap = 1.0 - smoothstep(0.0025, 0.0025 + w, abs(d + 0.026));
		h -= 0.012 * gap;
		m.z = gap * 0.8;
		vec2 q = p / 0.022;
		vec2 f = abs(fract(q + vec2(floor(q.y) * 0.5, 0.0)) - 0.5);
		float in_ = 1.0 - smoothstep(-0.003, 0.003, d + 0.045);
		// glatter Steg mit der Aufschrift in der Mitte
		float plate = 1.0 - smoothstep(0.0, 0.004, box_d(p, vec2(e.x * 0.6, 0.026), 0.01));
		h += in_ * (1.0 - plate) * ((1.0 - smoothstep(0.24, 0.36, max(f.x, f.y))) * 0.003 - 0.003);
		float key = 1.0 - smoothstep(-w, w, box_d(p - vec2(0.0, e.y - 0.062), vec2(0.018, 0.008), 0.007));
		m.z = max(m.z, key);
		h -= 0.02 * key;
	} else {
		float r = length(p);
		m.w = 1.0 - smoothstep(-w, w, r - 0.088);
		float gap = 1.0 - smoothstep(0.002, 0.002 + w, abs(r - 0.066));
		m.z = gap * 0.8;
		h -= 0.01 * gap;
	}
	return h;
}

void fragment() {
	vec2 p = (UV - 0.5) * cd.zw;
	int kind = int(cd.x + 0.5);
	float w = max(max(length(dFdx(p)), length(dFdy(p))) * 0.6, 0.0008);
	vec4 m;
	vec4 mm;
	float h = surf(p, kind, cd.y, cd.zw, w, m);
	const float DH = 0.0016;
	float hx = surf(p + vec2(DH, 0.0), kind, cd.y, cd.zw, w, mm);
	float hz = surf(p + vec2(0.0, DH), kind, cd.y, cd.zw, w, mm);
	float n4 = texture(noise_tex, wpos.xz * 0.9).r;
	float n1 = texture(noise_tex, wpos.xz * 5.3 + cd.y).r;
	float fade = 1.0 - smoothstep(0.004, 0.03, w);
	// Guss: überrollte Kuppen blank und dunkelgrau, Vertiefungen rostig und verschmutzt
	float top = smoothstep(-0.003, 0.0005, h);
	vec3 iron = mix(vec3(0.060, 0.044, 0.032), vec3(0.140, 0.136, 0.130), top * mix(0.5, 1.0, n4));
	iron = mix(iron, vec3(0.085, 0.052, 0.030), smoothstep(0.55, 0.8, n1) * 0.5);
	vec3 conc = vec3(0.088, 0.084, 0.077) * mix(0.65, 1.15, n1);
	vec3 col = mix(iron, conc, m.y);
	col = mix(col, vec3(0.008), m.z * 0.92);
	float metal = 0.55 * top * (1.0 - m.y) * (1.0 - m.z);
	float rough = mix(mix(0.85, 0.46, top), 0.88, m.y);
	float film = smoothstep(0.1, 0.8, wetness);
	// Nass steht ein Wasserfilm auf dem Guss: er spiegelt wie der Asphalt daneben. Als blankes Metall wäre der Deckel
	// nachts ein schwarzes Loch, weil er nur den dunklen Himmel zeigte
	ALBEDO = col * (1.0 - 0.22 * film);
	METALLIC = metal * (1.0 - 0.85 * film);
	ROUGHNESS = mix(rough, max(rough * 0.72, 0.36), film);
	SPECULAR = 0.4 * (1.0 - m.z);
	AO = 1.0 - 0.8 * m.z;
	AO_LIGHT_AFFECT = 0.7;
	vec2 g = vec2(h - hx, h - hz) / DH * 0.45 * fade;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(w_n + w_x * g.x + w_z * g.y), 0.0)).xyz);
	ALPHA = m.w;
}
