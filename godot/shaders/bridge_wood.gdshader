shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Holz am Blauen Wunder nach Fotos von 2025. deck = true: Bohlenbelag der Gehwege, Bohlen quer zur Gehrichtung,
// 14,5 cm breit mit offenen Fugen, drei Schraubenreihen, Moos an den Rändern. deck = false: Kanthölzer und Bohlen der
// Schranke an der Fahrbahn (UV in Metern entlang der Faser und quer dazu).

global uniform float wetness;
uniform bool deck = true;
uniform vec4 axis = vec4(5603.19, -235.63, 0.8585, -0.5128);   // Brückenmitte x/z, Längsrichtung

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

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 wn = normalize(wnorm);
	const float W = 0.145;
	vec2 d = wpos.xz - axis.xy;
	float along = dot(d, axis.zw);
	float across = dot(d, vec2(-axis.w, axis.z));
	bool top = deck && wn.y > 0.5;
	// q = Meter entlang der Faser / quer zur Faser
	vec2 q = top ? vec2(across, along) : UV;
	float px = max(max(length(dFdx(q)), length(dFdy(q))), 1e-4);
	float id = top ? floor(along / W) : floor(dot(wpos, vec3(3.1, 7.3, 1.7)) * 0.2);
	float f = top ? fract(along / W) * W : q.y;
	float h1 = hash21(vec2(id, 3.0));
	float h2 = hash21(vec2(id, 11.0));
	float h3 = hash21(vec2(id, 29.0));
	float fine = clamp(0.004 / px, 0.0, 1.0);

	// Faser: lange Streifen, einzelne Trockenrisse, Äste
	vec2 g = vec2(q.x + h1 * 47.0, q.y + h2 * 9.0);
	float bow = (vnoise(vec2(g.x * 0.9, h2 * 40.0)) - 0.5) * 0.05;
	float streak = vnoise(vec2(g.x * 2.2, (g.y + bow) * 130.0)) * 0.6 + vnoise(vec2(g.x * 5.0, (g.y + bow) * 330.0)) * 0.4;
	float broad = vnoise(vec2(g.x * 1.1, (g.y + bow) * 24.0));
	float crack = smoothstep(0.80, 0.90, vnoise(vec2(g.x * 1.4 + 5.0, (g.y + bow) * 75.0))) * fine;
	vec2 kn = vec2(fract(g.x * 0.42) - 0.5, (f / W - 0.3 - 0.4 * h3)) * vec2(2.4, W);
	float knot = (1.0 - smoothstep(0.006, 0.020, length(kn * vec2(0.55, 1.0)))) * step(0.62, hash21(vec2(floor(g.x * 0.42), id))) * fine;

	vec3 fresh = vec3(0.235, 0.158, 0.112);
	vec3 grey = vec3(0.225, 0.190, 0.158);
	vec3 col = mix(fresh, grey, clamp(h1 * 0.7 + broad * 0.5 - 0.1, 0.0, 1.0));
	if (!deck) {
		col = mix(vec3(0.190, 0.122, 0.086), vec3(0.255, 0.220, 0.185), clamp(broad * 0.8 + h1 * 0.4 - 0.1, 0.0, 1.0));
	}
	col *= mix(0.80, 1.16, h2) * mix(1.0, mix(0.74, 1.20, streak), mix(0.35, 1.0, fine));
	col = mix(col, vec3(0.045, 0.030, 0.022), max(crack * 0.75, knot * 0.7));

	vec3 n = vec3(0.0);
	float ao = 1.0;
	float rough = 0.86;
	float wide = abs(across);
	if (top) {
		// offene Fuge 9 mm, in der Ferne als Flächenanteil
		float e = min(f, W - f);
		float cover = clamp(0.0095 / px, 0.0, 1.0);
		float gap = (1.0 - smoothstep(0.0045, 0.0045 + max(px, 0.0015), e)) * cover;
		float mean = (1.0 - cover) * 0.062;
		float round_ = (1.0 - smoothstep(0.004, 0.016, e)) * clamp(0.012 / px, 0.0, 1.0);
		n.y += (f < W * 0.5 ? -1.0 : 1.0) * round_ * 0.55;
		// jede Bohle ist leicht geschüsselt und liegt minimal schief
		n.y += (f / W - 0.5) * 0.10 * clamp(0.05 / px, 0.0, 1.0) + (h3 - 0.5) * 0.035;
		// Laufspur in der Mitte heller, Moos und Schmutz an den Geländern
		float edge = max(1.0 - smoothstep(6.75, 7.15, wide), smoothstep(9.35, 9.80, wide));
		float moss = edge * smoothstep(0.35, 0.75, vnoise(vec2(across * 6.0, along * 2.2)) * 0.6 + broad * 0.5);
		col *= mix(1.0, 1.12, 1.0 - smoothstep(0.2, 0.9, abs(wide - 8.3)));
		col = mix(col, vec3(0.060, 0.064, 0.026), moss * 0.62);
		float dirt = smoothstep(0.60, 0.85, vnoise(vec2(across * 1.7, along * 1.1) + 7.0));
		col *= 1.0 - 0.28 * dirt;
		// Schrauben: drei Reihen, je Bohle zwei
		float r = 1.0;
		for (int k = 0; k < 3; k++) {
			float x0 = 6.98 + 1.31 * float(k);
			vec2 s = vec2(wide - x0 - (h1 - 0.5) * 0.02, abs(f - W * 0.5) - 0.043);
			r = min(r, length(s));
		}
		float screw = (1.0 - smoothstep(0.0065, 0.0075 + px * 0.7, r)) * clamp(0.011 / px, 0.0, 1.0);
		col = mix(col, vec3(0.42, 0.42, 0.41), screw * 0.85);
		rough = mix(rough, 0.42, screw);
		float stain = (1.0 - smoothstep(0.007, 0.022, r)) * (1.0 - screw) * fine;
		col *= 1.0 - 0.35 * stain;
		col = mix(col, vec3(0.012, 0.010, 0.008), max(gap * 0.93, mean));
		ao = 1.0 - 0.75 * gap;
	} else if (deck) {
		col *= 0.45;                                              // Stirn und Unterseite: nass und dunkel
	} else {
		n.y += (streak - 0.5) * 0.10 * fine;
	}
	n.y += (streak - 0.5) * 0.22 * fine;
	n.y -= crack * 0.25;

	vec3 tw = top ? vec3(-axis.w, 0.0, axis.z) : vec3(0.0);
	vec3 bw = top ? vec3(axis.z, 0.0, axis.w) : vec3(0.0);
	vec3 T = top ? (VIEW_MATRIX * vec4(tw, 0.0)).xyz : TANGENT;
	vec3 B = top ? (VIEW_MATRIX * vec4(bw, 0.0)).xyz : BINORMAL;
	float w = wetness * (wn.y > 0.5 ? 1.0 : (wn.y < -0.3 ? 0.05 : 0.6));
	ALBEDO = col * mix(1.0, 0.50, w);
	ROUGHNESS = clamp(mix(rough - 0.08 * streak, 0.30, w * 0.8), 0.15, 1.0);
	SPECULAR = mix(0.28, 0.5, w);
	AO = ao;
	AO_LIGHT_AFFECT = 0.4;
	NORMAL = normalize(NORMAL + T * n.x + B * n.y);
}
