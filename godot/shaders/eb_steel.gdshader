shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Beschichteter Stahl der neueren Elbbrücken (geschweißt) und der instandgesetzten alten (Bauart 1 und 4 mit Nieten). Koordinaten wie bridge_steel: UV in Metern,
// UV2 = (unter der Oberkante, über dem Fuß), COLOR = (Verdeckung, Bauart / 16, Blechbreite / 2, im Wasser).
// Gegenüber bridge_steel weniger Rost, dafür Werkstattstöße mit Nahtraupe, Farbnebel der Beschichtung, Wasserläufer
// unter Kanten und Staub auf den Gurtüberständen. metal > 0 macht daraus verzinkten oder nichtrostenden Stahl.

global uniform float wetness;
global uniform float night;
uniform vec3 paint : source_color = vec3(0.6);
uniform float metal = 0.0;
uniform float rough = 0.46;
uniform float age = 0.35;
uniform float seam_len = 10.0;
uniform float brushed = 0.0;
uniform float rusty = 0.0;                    // Roststellen in der Fläche, nur an alten Brücken
uniform float bounce = 0.17;                  // Licht vom Boden und vom Wasser an Flächen unter dem Deck
uniform float deck_glow = 0.0;                // nachts Streulicht der Lichtleisten im Geländer auf Bogen und Hängern
uniform float deck_y = 8.6;
uniform vec3 deck_lamp : source_color = vec3(1.0, 0.80, 0.52);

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

// Nietkopf (Ø 34 mm): Neigung um den Mittelpunkt, z = Maske
vec3 rivet(vec2 d, float px) {
	float r = length(d);
	float m = 1.0 - smoothstep(0.015, 0.018 + px * 0.6, r);
	return vec3(d / 0.017 * m, m);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 wn = normalize(wnorm);
	int kind = int(COLOR.g * 16.0 + 0.5);
	float wd = max(COLOR.b * 2.0, 0.02);
	vec2 uv = UV;
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	float edge = min(uv.y, max(wd - uv.y, 0.0));
	float up = smoothstep(0.35, 0.9, wn.y);
	float down = smoothstep(-0.35, -0.9, wn.y);
	float wall = 1.0 - smoothstep(0.45, 0.85, abs(wn.y));
	float n1 = vnoise(uv * vec2(0.45, 1.1) + 3.0);
	float n2 = vnoise(uv * vec2(3.7, 5.3) + 11.0);
	float n3 = vnoise(uv * vec2(21.0, 26.0) + 5.0);
	float n4 = vnoise(uv * 115.0);
	float f3 = clamp(0.03 / px, 0.0, 1.0);
	float f4 = clamp(0.0055 / px, 0.0, 1.0);
	// Bauteile werden einzeln gespritzt: jeder Schuss hat einen etwas anderen Ton
	bool big = kind == 0 && wd > 0.35;
	float shot = big ? floor(uv.x / seam_len) : 0.0;
	vec3 col = paint * (0.965 + 0.07 * hash21(vec2(shot, floor(wd * 7.0)))) * mix(0.93, 1.05, n1 * 0.55 + n2 * 0.45);
	vec2 g = vec2(0.0);
	float dark = 0.0;
	if (big) {
		// Montagestoß: überschliffene Naht, 12 mm breit, mit leichtem Einzug der Bleche
		float sx = (fract(uv.x / seam_len) - 0.5) * seam_len;
		float bead = (1.0 - smoothstep(0.003, 0.007 + px, abs(sx))) * clamp(0.012 / px, 0.0, 1.0);
		g.x += clamp(sx / 0.006, -1.0, 1.0) * bead * 0.45;
		dark += bead * 0.18;
		g.x += sx * exp(-abs(sx) * 9.0) * 0.10;
		// Quersteifen zeichnen sich auf großen Blechen als kaum sichtbare Beulen ab
		g += vec2(cos(uv.x * 2.1) * 0.0035, sin(uv.y * 2.7) * 0.0035);
	}
	float heads = 0.0;
	if (kind == 1 || kind == 4) {
		// Nietreihen 5 cm vom Rand im Abstand von 12 cm, auf Knotenblechen ein Nietfeld im selben Raster
		float rim = wd > 0.13 ? min(0.05, wd * 0.3) : wd * 0.5;
		vec2 c = vec2((fract(uv.x / 0.12) - 0.5) * 0.12, edge - rim);
		if (uv.y > wd * 0.5) {
			c.y = -c.y;
		}
		if (kind == 4) {
			c = (fract(uv / 0.12) - 0.5) * 0.12;
		}
		float fr = clamp(0.020 / px, 0.0, 1.0);
		vec3 rv = rivet(c, px);
		g += rv.xy * fr * 1.05;
		heads = rv.z * fr;
		// Schattenkranz und Schmutz am Fuß der Nietköpfe
		dark += (smoothstep(0.026, 0.017, length(c)) - rv.z * smoothstep(1.0, 0.72, length(rv.xy))) * 0.22 * fr;
	}
	// Farbnebel (Orangenhaut) und Staubkörner in der Beschichtung
	g += (vec2(n4, vnoise(uv * 115.0 + 37.0)) - 0.5) * 0.05 * f4 * (1.0 - brushed);
	g += (vec2(n3, vnoise(uv * 23.0 + 19.0)) - 0.5) * 0.018 * f3;
	if (brushed > 0.0) {
		float br = vnoise(vec2(uv.x * 6.0, uv.y * 900.0));
		g.y += (br - 0.5) * 0.10 * f4 * brushed;
		col *= mix(1.0, 0.94 + 0.12 * br, f4 * brushed);
	}
	// Wasserläufer: senkrecht, unabhängig von der Lage des Blechs, aus der Oberkante heraus
	float hor = dot(wpos.xz, normalize(vec2(-wn.z, wn.x) + vec2(1e-4)));
	float r1 = vnoise(vec2(hor * 5.5, wpos.y * 0.22 + 7.0));
	float r2 = vnoise(vec2(hor * 19.0 + 4.0, wpos.y * 0.45));
	float below = max(UV2.x, 0.0);
	float run = smoothstep(0.52, 0.92, r1 * 0.62 + r2 * 0.38) * wall;
	float grime = run * (0.55 * exp(-below * 0.45) + 0.12) + exp(-below * 5.0) * wall * 0.12;
	// Saum über dem Boden, Staub und Spinnweben an Untersichten
	float foot = (1.0 - smoothstep(0.0, 1.3, UV2.y + (n1 - 0.5) * 0.9)) * (0.4 + 0.6 * n2);
	grime += foot * 0.45 + down * (0.08 + 0.22 * n1);
	col = mix(col, vec3(0.066, 0.060, 0.050), clamp(grime * age * 1.25 + dark, 0.0, 0.85));
	col = mix(col, vec3(0.30, 0.285, 0.25), up * (0.10 + 0.30 * n1) * age);
	// Vogelkot auf waagerechten Flächen
	vec2 bc = floor(wpos.xz * 3.1);
	float bh = hash21(bc + 91.0);
	vec2 bp = fract(wpos.xz * 3.1) - 0.3 - 0.4 * vec2(hash21(bc + 3.0), hash21(bc + 8.0));
	float bird = step(0.90, bh) * (1.0 - smoothstep(0.05, 0.12, length(bp) + (n3 - 0.5) * 0.09)) * smoothstep(0.6, 0.95, wn.y) * age;
	col = mix(col, vec3(0.50, 0.49, 0.45), bird * 0.75);
	// Rost nur an Kanten und Fehlstellen
	float er = (1.0 - smoothstep(0.0, 0.012 + 0.02 * n1, edge)) * smoothstep(0.62, 0.82, n2 * 0.55 + n1 * 0.5) * mix(0.35, 1.0, rusty);
	float spot = smoothstep(0.80, 0.86, n3 * 0.72 + n2 * 0.28) * smoothstep(0.45, 0.75, n1) * rusty;
	float rust = clamp((er * 0.8 + spot * 0.7 + heads * smoothstep(0.80, 0.93, hash21(floor(uv / 0.12) + 5.0)) * 0.5) * age * (1.0 - metal * 0.8), 0.0, 0.8);
	col = mix(col, mix(vec3(0.20, 0.080, 0.028), vec3(0.09, 0.040, 0.020), n3), rust);
	float w = wetness * mix(0.45, 1.0, up) * (1.0 - 0.9 * down);
	ALBEDO = col * mix(1.0, 0.78, w * (1.0 - metal * 0.6));
	METALLIC = metal * (1.0 - clamp(grime * age + rust, 0.0, 1.0));
	ROUGHNESS = clamp(mix(rough + 0.14 * (n2 - 0.5) + 0.10 * (n3 - 0.5) * f3 + 0.35 * clamp(grime * age + rust, 0.0, 1.0) + 0.12 * up, 0.15, w * 0.8), 0.10, 1.0);
	SPECULAR = 0.5;
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.15;
	// Untersichten: Licht vom Boden, das die groben Beleuchtungsvoxel unter dem Deck verschlucken (wie bridge_steel)
	// Senkrechte Bleche bekommen ihren Teil nur, wenn etwas über ihnen liegt (Verdeckung aus dem Modell).
	float under = smoothstep(-0.2, -0.9, wn.y) * AO + wall * smoothstep(0.98, 0.62, AO) * sqrt(AO) * 0.75;
	EMISSION = ALBEDO * vec3(1.0, 0.96, 0.88) * bounce * (1.0 - night) * under;
	if (deck_glow > 0.0) {
		float above = wpos.y - deck_y;
		float lit = smoothstep(-0.3, 0.5, above) * mix(1.0, 0.42, smoothstep(0.5, 10.0, above));
		EMISSION += ALBEDO * deck_lamp * deck_glow * night * lit * (0.55 + 0.45 * down + 0.10 * wall) * mix(1.0, 0.35, up);
	}
	NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
}
