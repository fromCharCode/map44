shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Gestrichener Brückenstahl. COLOR.g = Bauart (0 geschweißt, 1 genietet, 2 Guss, 3 Geländer, 4 Knotenblech), COLOR.b * 2 =
// Blechbreite in Metern. Lack ist ein Nichtleiter (metallic 0) mit Alterung: ausgeblichen auf der Oberseite,
// Schmutzläufer von der Oberkante, Rost an Kanten und Nietköpfen, Staub auf waagerechten Flächen.

global uniform float wetness;
global uniform float night;
uniform vec3 paint : source_color = vec3(0.4);
// Teilstück mit neuem Anstrich (Blaues Wunder, Mittelteil 2022 bis 2025): Mitte x/z, Achsrichtung, halbe Länge (0 = keins)
uniform vec4 zone = vec4(0.0, 0.0, 1.0, 0.0);
uniform float zone_half = 0.0;
uniform vec3 zone_paint : source_color = vec3(0.4);
uniform float lamp_part = 1.0;                                // Masten: Anteil des Laternenlichts, der den eigenen Mast trifft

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

// Nietkopf (Ø 36 mm): Höhe und Neigung um den Mittelpunkt
vec3 rivet(vec2 d, float px) {
	float r = length(d);
	float m = 1.0 - smoothstep(0.016, 0.019 + px * 0.6, r);
	return vec3(d / 0.018 * m, m);
}

void fragment() {
	vec3 wn = normalize(wnorm);
	int kind = int(COLOR.g * 16.0 + 0.5);
	float wd = max(COLOR.b * 2.0, 0.02);
	vec2 uv = UV;
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	float edge = min(uv.y, wd - uv.y);
	float n1 = vnoise(uv * vec2(0.8, 1.7) + 3.0);
	float n2 = vnoise(uv * vec2(6.0, 9.0) + 11.0);
	float n3 = vnoise(uv * 31.0);
	// verwitterter Lack ist fleckig und kreidig, der neue gleichmäßig
	float renewed = zone_half > 0.0 ? 1.0 - smoothstep(-0.1, 0.1, abs(dot(wpos.xz - zone.xy, zone.zw)) - zone_half) : 0.0;
	vec3 col = mix(paint * mix(0.82, 1.12, n1 * 0.6 + n2 * 0.4), zone_paint * mix(0.95, 1.04, n1), renewed);
	float up = smoothstep(0.4, 0.9, wn.y);
	float wall = 1.0 - smoothstep(0.4, 0.8, abs(wn.y));
	vec2 g = vec2(0.0);
	float rust = 0.0;
	float dark = 0.0;
	float fine = clamp(0.018 / px, 0.0, 1.0);
	if (kind == 1) {
		// Nietreihen 6 cm von den Blechrändern, Teilung 11 cm; Stöße alle 5 m mit doppelter Reihe
		vec3 rv = vec3(0.0);
		if (wd > 0.16) {
			vec2 c = vec2((fract(uv.x / 0.11) - 0.5) * 0.11, edge - 0.06);
			if (uv.y > wd * 0.5) { c.y = -c.y; }
			rv = rivet(c, px);
			float sx = (fract(uv.x / 5.0) - 0.5) * 5.0;
			if (abs(sx) < 0.16) {
				vec2 s = vec2(abs(sx) - 0.06, (fract(uv.y / 0.10) - 0.5) * 0.10);
				if (sx < 0.0) { s.x = -s.x; }
				vec3 rs = rivet(s, px);
				rv = rs.z > rv.z ? rs : rv;
				dark += (1.0 - smoothstep(0.001, 0.003 + px, abs(abs(sx) - 0.15))) * 0.4 * fine;
			}
		} else {
			vec2 c = vec2((fract(uv.x / 0.13) - 0.5) * 0.13, uv.y - wd * 0.5);
			rv = rivet(c, px);
		}
		g += rv.xy * fine;
		dark += rv.z * smoothstep(0.55, 1.0, length(rv.xy)) * 0.35 * fine;
		rust += rv.z * smoothstep(0.62, 0.85, hash21(floor(uv / 0.11))) * 0.5 * fine;
	} else if (kind == 4) {
		// Knotenblech: Nietfeld im Raster 12 cm, am Blechrand eine dichtere Reihe
		vec2 c = (fract(uv / 0.12) - 0.5) * 0.12;
		vec3 rv = rivet(c, px) * step(0.05, edge);
		g += rv.xy * fine;
		dark += rv.z * smoothstep(0.55, 1.0, length(rv.xy)) * 0.35 * fine;
		rust += rv.z * smoothstep(0.66, 0.88, hash21(floor(uv / 0.12))) * 0.5 * fine;
	} else if (kind == 0) {
		// Montagestöße: Schweißnaht alle 8 m, schwache Beulen der Bleche zwischen den Steifen
		float sx = (fract(uv.x / 8.0) - 0.5) * 8.0;
		float seam = (1.0 - smoothstep(0.004, 0.010 + px, abs(sx))) * clamp(0.012 / px, 0.0, 1.0);
		dark += seam * 0.25;
		g.x += clamp(sx / 0.008, -1.0, 1.0) * seam * 0.5;
		g += vec2(cos(uv.x * 2.6), sin(uv.y * 3.1)) * 0.006;
	} else if (kind == 2) {
		g += (vec2(n3, vnoise(uv * 29.0 + 7.0)) - 0.5) * 0.12 * fine;
	}
	// Rost: Kanten, dann einzelne Pusteln
	float er = (1.0 - smoothstep(0.0, 0.02 + 0.05 * n1, edge)) * smoothstep(0.50, 0.75, n2 * 0.6 + n1 * 0.5);
	// Gussteile haben keine Blechkante, uv.y läuft dort über den Umriss: Der Abstand wurde negativ und der ganze Sockel rostrot
	rust += er * (kind == 2 ? 0.0 : (kind == 3 ? 0.35 : 0.55));
	rust += smoothstep(0.80, 0.90, n2 * 0.65 + n1 * 0.4) * (kind == 0 ? 0.25 : (kind == 2 ? 0.12 : 0.6));
	// Läufer: senkrecht nach unten, unabhängig von der Lage des Blechs
	float hor = dot(wpos.xz, normalize(vec2(-wn.z, wn.x) + vec2(1e-4)));
	float run = smoothstep(0.50, 0.90, vnoise(vec2(hor * 9.0, wpos.y * 0.45 + 7.0)) * 0.6 + vnoise(vec2(hor * 27.0, wpos.y * 0.7)) * 0.4) * wall;
	rust *= 1.0 - 0.85 * renewed;
	run *= 1.0 - 0.6 * renewed;
	float grime = run * exp(-max(UV2.x, 0.0) * 0.6) * 0.55 + (wn.y < -0.5 ? 0.30 : 0.0);
	col = mix(col, vec3(0.045, 0.042, 0.037), clamp(grime + dark, 0.0, 0.9));
	col = mix(col, mix(vec3(0.17, 0.066, 0.024), vec3(0.075, 0.034, 0.018), n3), clamp(rust, 0.0, 0.85));
	col = mix(col, vec3(0.20, 0.185, 0.16), up * (0.18 + 0.30 * n1) * (kind == 3 ? 0.4 : 1.0));
	float w = wetness * mix(0.45, 1.0, up) * (wn.y < -0.3 ? 0.1 : 1.0);
	ALBEDO = col * mix(1.0, 0.72, w);
	METALLIC = 0.0;
	ROUGHNESS = clamp(mix(0.42 + 0.22 * n2 + 0.35 * clamp(rust, 0.0, 1.0) + 0.15 * up, 0.16, w * 0.8), 0.12, 1.0);
	SPECULAR = 0.5;
	AO = COLOR.r;
	// Untersichten: Licht vom Boden (siehe bridge_concrete.gdshader)
	EMISSION = ALBEDO * vec3(1.0, 0.95, 0.85) * 0.16 * (1.0 - night) * smoothstep(-0.3, -0.9, wn.y);
	NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
}

void light() {
	// Die Leuchten strahlen auf die Fahrbahn, zum eigenen Mast hin sind sie abgeblendet. Ohne diesen Anteil stand der
	// helle Mast nachts weiß überstrahlt neben seiner Lampe.
	float att = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? 1.0 : lamp_part);
	// Diffus nach Burley, Glanz nach GGX (wie im Standardmaterial, siehe facade.gdshader)
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 H = normalize(LIGHT + VIEW);
	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0) + 1e-4;
	float lh = clamp(dot(LIGHT, H), 0.0, 1.0);
	float nh = clamp(dot(NORMAL, H), 0.0, 1.0);
	float f90 = 2.0 * lh * lh * ROUGHNESS - 0.5;
	float fd = (1.0 + f90 * pow(max(1.0 - nv, 0.0), 5.0)) * (1.0 + f90 * pow(max(1.0 - nl, 0.0), 5.0));
	DIFFUSE_LIGHT += LIGHT_COLOR * (att * nl * fd / PI);
	float a = ROUGHNESS * ROUGHNESS;
	float k = nh * a;
	k = a / max(1.0 - nh * nh + k * k, 1e-6);
	float D = k * k / PI;
	float G = 0.5 / max(mix(2.0 * nl * nv, nl + nv, a), 1e-4);
	float f0 = 0.16 * 0.25;
	float F = f0 + (1.0 - f0) * pow(max(1.0 - lh, 0.0), 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * (min(D * G * F, 64.0) * nl * att * SPECULAR_AMOUNT);
}
