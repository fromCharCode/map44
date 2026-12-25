// Wechselmauerwerk aus bossierten Quadern (Autobahnbrücke A 4, gemessen am Foto des Pfeilers im Vorland Kemnitz):
// Schichten von 0,25, 0,405 und 0,405 m im Wechsel, Steine rund 0,85 m lang, dazwischen stehende Steine über zwei
// Schichten. Koordinaten in Metern: x am Pfeiler entlang, y Höhe. Mauerwerk und Sprühfarbe rechnen damit dasselbe Muster.

float bs_hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

vec2 bs_dir(vec2 p) {
	float a = bs_hash(p) * 6.2832;
	return vec2(cos(a), sin(a));
}

float bs_noise(vec2 p) {
	// Gradientenrauschen, rund -0,7 bis 0,7, ohne sichtbares Raster
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float a = dot(bs_dir(i), f);
	float b = dot(bs_dir(i + vec2(1.0, 0.0)), f - vec2(1.0, 0.0));
	float c = dot(bs_dir(i + vec2(0.0, 1.0)), f - vec2(0.0, 1.0));
	float d = dot(bs_dir(i + vec2(1.0, 1.0)), f - vec2(1.0, 1.0));
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

vec3 bs_joints(float x, float len, float row, float jit) {
	// Stoßfugen einer Schicht: Steinnummer, Abstand zur linken und zur rechten Fuge in m
	float xs = x / len + bs_hash(vec2(row, 3.7)) * 13.0;
	float i = floor(xs);
	float b0 = i + (bs_hash(vec2(i, row)) - 0.5) * jit;
	float b1 = i + 1.0 + (bs_hash(vec2(i + 1.0, row)) - 0.5) * jit;
	if (xs < b0) {
		i -= 1.0;
		b1 = b0;
		b0 = i + (bs_hash(vec2(i, row)) - 0.5) * jit;
	} else if (xs > b1) {
		i += 1.0;
		b0 = b1;
		b1 = i + 1.0 + (bs_hash(vec2(i + 1.0, row)) - 0.5) * jit;
	}
	return vec3(i, (xs - b0) * len, (b1 - xs) * len);
}

const float BS_THIN = 0.25;
const float BS_THICK = 0.405;
const float BS_STAND = 0.37;                 // Breite der stehenden Steine

vec4 bs_stones(vec2 uv, out vec2 id) {
	// Abstand zur Fugenmitte links, rechts, unten, oben in m
	float per = BS_THIN + 2.0 * BS_THICK;
	float row = floor(uv.y / per);
	float f = uv.y - row * per;
	if (f < BS_THIN) {
		vec3 j = bs_joints(uv.x, 0.95, row * 3.0, 0.45);
		id = vec2(j.x, row * 3.0);
		return vec4(j.y, j.z, f, BS_THIN - f);
	}
	float g = f - BS_THIN;
	vec3 s = bs_joints(uv.x, 2.75, row * 3.0 + 1.0, 0.55);
	if (s.y < BS_STAND) {
		id = vec2(s.x * 7.0 + 0.5, row * 3.0 + 1.5);
		return vec4(s.y, BS_STAND - s.y, g, 2.0 * BS_THICK - g);
	}
	float c = step(BS_THICK, g);
	float w = s.y + s.z - BS_STAND;
	float n = max(floor(w / 0.85 + 0.5), 1.0);
	float r = row * 3.0 + 1.0 + c;
	float xs = (s.y - BS_STAND) / w * n;
	float k = min(floor(xs), n - 1.0);
	vec2 q = vec2(s.x * 11.0 + k, r);
	float b0 = k > 0.0 ? k + (bs_hash(q) - 0.5) * 0.5 : 0.0;
	float b1 = k + 1.0 < n ? k + 1.0 + (bs_hash(q + vec2(1.0, 0.0)) - 0.5) * 0.5 : n;
	if (xs < b0) {
		k -= 1.0;
		b1 = b0;
		b0 = k > 0.0 ? k + (bs_hash(vec2(s.x * 11.0 + k, r)) - 0.5) * 0.5 : 0.0;
	} else if (xs > b1) {
		k += 1.0;
		b0 = b1;
		b1 = k + 1.0 < n ? k + 1.0 + (bs_hash(vec2(s.x * 11.0 + k + 1.0, r)) - 0.5) * 0.5 : n;
	}
	id = vec2(s.x * 11.0 + k + 0.25, r);
	return vec4((xs - b0) * w / n, (b1 - xs) * w / n, g - c * BS_THICK, BS_THICK - (g - c * BS_THICK));
}

vec4 bs_panel(vec2 uv, out vec2 id) {
	// ausgemauertes Mittelfeld: kleinere, glattere Steine ohne Mörtelband
	float row = floor(uv.y / 0.295);
	float f = uv.y - row * 0.295;
	vec3 j = bs_joints(uv.x, 0.47, row + 57.0, 0.6);
	id = vec2(j.x, row + 0.3);
	return vec4(j.y, j.z, f, 0.295 - f);
}

vec2 bs_relief(vec2 uv, vec4 e, vec2 id, float px, float rough) {
	// Neigung der Oberfläche: Bosse wölbt sich zur Mitte auf, darauf grobe Bruchflächen
	float vis = clamp(0.06 / px, 0.0, 1.0);
	const float R = 0.075;
	vec2 g = vec2(1.0 - smoothstep(0.0, R, e.y - 0.012) - 1.0 + smoothstep(0.0, R, e.x - 0.012),
			1.0 - smoothstep(0.0, R, e.w - 0.012) - 1.0 + smoothstep(0.0, R, e.z - 0.012)) * 0.75 * rough;
	vec2 p = uv + vec2(bs_hash(id), bs_hash(id + 5.1)) * 9.0;
	const float D = 0.012;
	float h0 = bs_noise(p * vec2(5.0, 9.0)) * 0.05 + bs_noise(p * vec2(17.0, 25.0)) * 0.014;
	float hx = bs_noise((p + vec2(D, 0.0)) * vec2(5.0, 9.0)) * 0.05 + bs_noise((p + vec2(D, 0.0)) * vec2(17.0, 25.0)) * 0.014;
	float hy = bs_noise((p + vec2(0.0, D)) * vec2(5.0, 9.0)) * 0.05 + bs_noise((p + vec2(0.0, D)) * vec2(17.0, 25.0)) * 0.014;
	g -= vec2(hx - h0, hy - h0) / D * 0.62 * rough;
	return g * vis;
}
