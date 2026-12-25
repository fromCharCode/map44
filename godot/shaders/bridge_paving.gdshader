shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Belag der Augustusbrücke nach der Sanierung 2017 bis 2021 (Fotos 2022): Fahrbahn aus hellem Granitgroßpflaster in Reihen
// quer zur Fahrt, Gehwege aus geflammten Granitplatten. Reihen folgen der Brückenachse.

global uniform float wetness;
uniform bool slabs = false;
uniform vec4 axis = vec4(668.6, -542.1, 0.4146, -0.9100);      // Mitte x/z, Längsrichtung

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
	vec2 d = wpos.xz - axis.xy;
	vec2 q = vec2(dot(d, vec2(-axis.w, axis.z)), dot(d, axis.zw));   // quer, längs
	float px = max(max(length(dFdx(q)), length(dFdy(q))), 1e-4);
	// Bordstein: 28 cm breiter Streifen aus rötlich braunem Granit an der Kante des Gehwegs. Die Fahrbahn der Karte liegt um
	// 0,4 % gegen die Brückenachse gedreht, die Kanten sind 7,93 m auseinander.
	float kd = abs(q.x + 0.035 - 0.00413 * q.y) - 3.965;
	bool kerb = slabs && kd < 0.28;
	float H = slabs ? (kerb ? 1.0 : 0.60) : 0.168;
	float L = slabs ? (kerb ? 60.0 : 1.05) : 0.205;
	float jw = slabs ? 0.0035 : 0.0075;
	// Reihen des Großpflasters schwanken leicht
	float yy = q.y + (slabs ? 0.0 : (vnoise(vec2(q.x * 0.7, q.y * 0.4)) - 0.5) * 0.05);
	float row = floor(yy / H);
	float fy = yy - row * H;
	float xs = q.x / L + hash21(vec2(row, 5.0)) * 9.0;
	float i = floor(xs);
	float jit = slabs ? 0.45 : 0.40;
	float b0 = i + (hash21(vec2(i, row)) - 0.5) * jit;
	float b1 = i + 1.0 + (hash21(vec2(i + 1.0, row)) - 0.5) * jit;
	if (xs < b0) { i -= 1.0; b1 = b0; b0 = i + (hash21(vec2(i, row)) - 0.5) * jit; }
	else if (xs > b1) { i += 1.0; b0 = b1; b1 = i + 1.0 + (hash21(vec2(i + 1.0, row)) - 0.5) * jit; }
	float x0 = (xs - b0) * L;
	float x1 = (b1 - xs) * L;
	if (kerb) {
		x0 = 1.0;
		x1 = 1.0;
	}
	// abgerundete Ecken des Großpflasters
	float ex = min(x0, x1);
	float ey = min(fy, H - fy);
	float r = slabs ? 0.002 : 0.028;
	vec2 c = max(vec2(r) - vec2(ex, ey), 0.0);
	float e = min(min(ex, ey), r - length(c) + max(min(ex, ey) - r, 0.0));
	float h1 = hash21(vec2(i, row) + 0.5);
	float h2 = hash21(vec2(i, row) + 21.7);
	float cover = clamp(jw * 1.6 / px, 0.0, 1.0);
	float joint = (1.0 - smoothstep(jw, jw + max(px, 0.003), e)) * cover;
	float mean = (1.0 - cover) * (slabs ? 0.02 : 0.11);

	float speck = vnoise(q * 190.0) * 0.6 + vnoise(q * 420.0) * 0.4;
	float fine = clamp(0.005 / px, 0.0, 1.0);
	float blot = vnoise(q * vec2(0.35, 0.22) + 4.0) * 0.6 + vnoise(q * 1.3) * 0.4;
	vec3 a = slabs ? vec3(0.335, 0.300, 0.268) : vec3(0.300, 0.306, 0.288);
	vec3 b = slabs ? vec3(0.270, 0.252, 0.236) : vec3(0.225, 0.235, 0.225);
	vec3 col = mix(b, a, h1) * mix(0.90, 1.08, h2);
	if (kerb) {
		col = vec3(0.225, 0.174, 0.142) * mix(0.86, 1.12, hash21(vec2(row, 3.0)));
		joint = max(joint, (1.0 - smoothstep(jw, jw + max(px, 0.003), 0.28 - kd)) * cover);
	}
	col *= mix(1.0, mix(0.72, 1.26, speck), fine * (slabs ? 0.7 : 0.9));
	// Reifen- und Laufspuren, Kaugummi und Flecken
	col *= 1.0 - 0.26 * smoothstep(0.45, 0.85, blot);
	if (slabs) {
		vec2 gi = floor(q * 2.6);
		vec2 gp = (fract(q * 2.6) - 0.5 - (vec2(hash21(gi), hash21(gi + 3.0)) - 0.5) * 0.7) / 2.6;
		col *= 1.0 - 0.45 * (1.0 - smoothstep(0.010, 0.015 + px, length(gp))) * step(0.72, hash21(gi + 9.0)) * clamp(0.02 / px, 0.0, 1.0);
	}
	vec3 jcol = slabs ? vec3(0.10, 0.092, 0.080) : mix(vec3(0.085, 0.080, 0.070), vec3(0.17, 0.16, 0.14), smoothstep(0.4, 0.8, blot));
	col = mix(col, jcol, clamp(joint * 0.9 + mean, 0.0, 1.0));

	vec2 g = vec2(0.0);
	float bev = slabs ? 0.006 : 0.030;
	float vis = clamp(bev * 1.5 / px, 0.0, 1.0);
	g.x += ((1.0 - smoothstep(0.0, bev, x1)) - (1.0 - smoothstep(0.0, bev, x0))) * 0.55;
	g.y += ((1.0 - smoothstep(0.0, bev, H - fy)) - (1.0 - smoothstep(0.0, bev, fy))) * 0.55;
	g *= vis;
	g += (vec2(h1, h2) - 0.5) * (slabs ? 0.012 : 0.07) * clamp(0.12 / px, 0.0, 1.0);
	g += (vec2(speck, vnoise(q * 210.0 + 9.0)) - 0.5) * 0.10 * fine;

	// Regen: Wasserfilm auf den Köpfen, Pfützen in den Fugen
	float w = wetness;
	float film = w * smoothstep(0.55, 0.80, blot + joint * 0.3);
	ALBEDO = col * mix(1.0, 0.58, w);
	ROUGHNESS = clamp(mix(slabs ? 0.72 : 0.66, mix(0.34, 0.08, film), w), 0.06, 1.0);
	SPECULAR = 0.5;
	AO = 1.0 - 0.45 * joint;
	vec3 T = (VIEW_MATRIX * vec4(-axis.w, 0.0, axis.z, 0.0)).xyz;
	vec3 B = (VIEW_MATRIX * vec4(axis.z, 0.0, axis.w, 0.0)).xyz;
	g *= 1.0 - 0.8 * film;
	NORMAL = normalize(NORMAL + T * g.x + B * g.y);
}
