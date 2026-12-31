shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_back, ambient_light_disabled, diffuse_burley, specular_schlick_ggx;

// Elbe, Bäche und Teiche mit eigener Spiegelung. Die Motorspiegelung taugt hier nicht: Auf undurchsichtigen Flächen
// ersetzt SDFGI das Himmelslicht durch seine groben Sonden, das Wasser wurde fast schwarz, und eine Ausgabe über
// RADIANCE wird davon überschrieben. Deshalb: Strahl im Bildraum verfolgen, sonst Himmelspanorama
// (scripts/water.gd tastet es ab), am Horizont vom Ufer verdeckt.

global uniform float wetness;
global uniform float night;

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D sky_tex : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D ripple_tex : filter_linear_mipmap_anisotropic, repeat_enable;   // Kachel 4 m
uniform sampler2D chop_tex : filter_linear_mipmap_anisotropic, repeat_enable;     // Kachel 26 m

uniform vec3 body_color = vec3(0.034, 0.037, 0.023);     // Rückstreuung der Trübung, grünbraun
uniform vec3 absorb = vec3(2.1, 1.9, 2.6);               // je Meter
uniform vec3 sky_avg = vec3(0.3, 0.35, 0.42);            // mittlere Leuchtdichte des oberen Halbraums
uniform float ripple_rms = 0.050;
uniform float chop_rms = 0.045;
uniform vec2 wind = vec2(0.86, 0.51);
uniform float bank_height = 9.0;
uniform int ssr_steps = 18;                              // 0 = nur Himmel (niedrige Qualität)
// Laternen am Fluss (scripts/water.gd): Lage, w = Stärke. Im Bildraum sind die Lampen nur zwei, drei Punkte groß, der
// verfolgte Strahl trifft sie nie. Ihre langen Spiegelbilder werden deshalb gerechnet.
const int LAMPS = 64;
uniform vec4 lamp_pos[LAMPS];
uniform vec3 lamp_col[LAMPS];
uniform int lamp_n = 0;
uniform float lamp_gain = 46.0;
const float LAMP_BACK = 40.0;                            // Abstand der Lampen von der Uferkante, am Fluss selten größer
const float LAMP_POLE = 4.0;                             // Höhe der Leuchten über dem Boden, Kandelaber als kleinste häufige
uniform float jitter = 0.22;                              // Streuung des Strahls, nur mit TAA

varying vec3 wpos;
varying vec2 flow;

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	flow = UV2;
}

vec2 slope(sampler2D tex, vec2 uv) {
	return (texture(tex, uv).rg * 2.0 - 1.0) * 3.2;
}

mat2 rot(float a) {
	float c = cos(a);
	float s = sin(a);
	return mat2(vec2(c, s), vec2(-s, c));
}

// Einschlagringe: je Zelle ein Tropfen mit eigener Startzeit
vec2 rain_rings(vec2 p, float t) {
	vec2 g = vec2(0.0);
	for (int k = 0; k < 2; k++) {
		vec2 q = p * (k == 0 ? 2.1 : 3.4) + float(k) * 17.3;
		vec2 id = floor(q);
		float h = hash21(id + float(k) * 5.0);
		float ph = fract(t * (0.9 + 0.5 * h) + h * 7.0);
		vec2 c = fract(q) - 0.5 - 0.22 * (vec2(hash21(id + 3.0), hash21(id + 8.0)) - 0.5);
		float r = length(c) + 1e-4;
		float w = r - ph * 0.42;
		g += c / r * sin(w * 62.0) * exp(-abs(w) * 26.0) * (1.0 - ph) * (1.0 - smoothstep(0.34, 0.46, r));
	}
	return g;
}

// Rauschen, das mit der Strömung zieht. Ein Versatz strömung * TIME wächst ohne Grenze: Weil die Strömung zum Ufer hin abnimmt, scherte er
// das Muster nach Minuten zu dichten Streifen entlang der Uferlinie. Deshalb zwei Phasen, die nach T Sekunden neu ansetzen.
float drifting(vec2 p, vec2 v, float scale, float T, vec2 off) {
	float a = TIME / T;
	float f0 = fract(a);
	float f1 = fract(a + 0.5);
	float w1 = abs(f0 * 2.0 - 1.0);
	float n0 = texture(noise_tex, (p - v * (f0 - 0.5) * T) * scale + off + floor(a) * vec2(0.37, 0.71)).r;
	float n1 = texture(noise_tex, (p - v * (f1 - 0.5) * T) * scale + off + floor(a + 0.5) * vec2(0.37, 0.71) + 0.5).r;
	// das Mittel zweier Muster ist flacher als jedes einzelne
	return (mix(n0, n1, w1) - 0.5) / sqrt(w1 * w1 + (1.0 - w1) * (1.0 - w1)) + 0.5;
}

float view_z(vec2 uv, mat4 ip) {
	float d = textureLod(depth_tex, uv, 0.0).r;
	if (d <= 0.0) {
		return -1.0e6;                     // Himmel
	}
	vec4 v = ip * vec4(uv * 2.0 - 1.0, d, 1.0);
	return v.z / v.w;
}

vec3 sky_at(vec3 r, float lod) {
	vec2 uv = vec2(atan(-r.x, -r.z) / TAU, acos(clamp(r.y, -1.0, 1.0)) / PI);
	return min(textureLod(sky_tex, uv, lod).rgb, vec3(8.0));
}

// Trefferfarbe und Deckung. Schrittweite wächst mit der Entfernung, der Treffer wird durch Halbieren verfeinert.
vec4 trace(vec3 o, vec3 r, mat4 pm, mat4 ip, float dither, float lod) {
	float t = 0.5 + 0.5 * dither;
	float prev = 0.0;
	// Reichweite rund 1500 m bei 22 Schritten, 450 m bei 14: Die Altstadt am anderen Ufer liegt 300 bis 900 m weit weg
	float grow = pow(max(ssr_steps > 18 ? 3000.0 : 900.0, 0.0), 1.0 / float(ssr_steps));
	for (int i = 0; i < ssr_steps; i++) {
		vec3 p = o + r * t;
		vec4 c = pm * vec4(p, 1.0);
		if (c.w <= 0.0) {
			break;
		}
		vec2 uv = c.xy / c.w * 0.5 + 0.5;
		if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
			break;
		}
		float dz = view_z(uv, ip) - p.z;
		if (dz > 0.0 && dz < 0.6 + (t - prev) * 1.3) {
			float a = prev;
			float b = t;
			for (int k = 0; k < 5; k++) {
				float m = 0.5 * (a + b);
				vec4 cm = pm * vec4(o + r * m, 1.0);
				vec2 um = cm.xy / cm.w * 0.5 + 0.5;
				if (view_z(um, ip) > (o + r * m).z) {
					b = m;
					uv = um;
				} else {
					a = m;
				}
			}
			vec2 e = min(uv, 1.0 - uv);
			float fade = smoothstep(0.0, 0.07, e.x) * smoothstep(0.0, 0.05, e.y);
			return vec4(textureLod(screen_tex, uv, lod).rgb, fade);
		}
		prev = t;
		t *= grow;
	}
	return vec4(0.0);
}

// Spiegelbilder der Laternen: Glanz einer Punktlampe auf rauem Wasser. g = aufgelöste Wellenneigung, m2 = Streuung der
// nicht aufgelösten. Flach gesehen zieht sich der Glanz von selbst zu einer langen Bahn auf den Betrachter zu.
// shore = Richtung zum nächsten Ufer, d = Abstand dorthin, bh = Uferhöhe, off = Breite der Böschung
vec3 lamp_glitter(vec3 pos, vec3 V, vec2 g, float m2, vec2 shore, float d, float width, float bh, float off) {
	vec3 sum = vec3(0.0);
	float nv = max(V.y, 0.04);
	for (int i = 0; i < lamp_n; i++) {
		vec3 l = lamp_pos[i].xyz - pos;
		float d2 = dot(l, l);
		l /= sqrt(d2);
		vec3 H = normalize(l + V);
		vec2 s = H.xz / max(H.y, 0.02) + g;
		float e = dot(s, s) / m2;
		if (e < 9.0 && l.y > 0.0) {
			float f = 0.02 + 0.98 * pow(max(1.0 - clamp(dot(V, H), 0.0, 1.0), 0.0), 5.0);
			// Hinter dem Ufer verdeckt die Böschung tief stehende Lampen, gerechnet wie der Uferhorizont des Himmels
			float lh = max(length(l.xz), 1e-4);
			float side = dot(l.xz / lh, shore);
			float run = (mix(max(width - d, 1.0), d, smoothstep(-0.25, 0.25, side)) + off) / max(abs(side), 0.20);
			// Jenseits der Flussmitte ist der Weg zum Ufer der Lampe nur aus der mittleren Breite geschätzt, die Bahn riss dort ab.
			// Fest steht: Die Uferkante liegt höchstens LAMP_BACK vor der Lampe und nicht höher als ihr Fuß.
			float far = sqrt(d2) * lh;
			run = max(run, far - LAMP_BACK);
			float edge = clamp(l.y * sqrt(d2) - LAMP_POLE, 0.5, bh);
			float rise = l.y - edge / sqrt(edge * edge + run * run);
			f *= max(smoothstep(-0.004, 0.012, rise), 1.0 - smoothstep(run * 0.85, run, far));
			sum += lamp_col[i] * (lamp_pos[i].w * exp(-e) / (PI * m2) * f / (4.0 * nv * max(d2, 60.0)));
		}
	}
	return sum;
}

void fragment() {
	float kind = COLOR.b;
	float d = max(UV.x, 0.0);
	float width = UV.y;
	float river = smoothstep(0.25, 0.5, kind);
	float wild = 1.0 - COLOR.a;            // Weißwasser an Wehren und Schwellen (stream_level.gd)
	vec3 V = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	vec2 p = wpos.xz;
	vec2 fx = dFdx(p);
	vec2 fy = dFdy(p);
	// Fußabdruck des Bildpunkts auf dem Wasser: Mittel aus langer und kurzer Achse
	float px = sqrt(max(length(fx) * length(fy), 1e-8));

	// Windfelder und glatte Bahnen: Böen laufen mit dem Wind, Quellwirbel mit der Strömung
	float gust = texture(noise_tex, (p - wind * TIME * 1.6) * 0.0041).r * 0.6 + texture(noise_tex, (p * 1.7 - wind * TIME * 1.1) * 0.0093 + 0.37).r * 0.4;
	float boil = drifting(p, flow * 0.8, 0.017, 24.0, vec2(0.13));
	float calm = mix(0.30, 1.0, smoothstep(0.0, 9.0, d));
	float amp = mix(0.45, 1.45, smoothstep(0.36, 0.64, gust)) * calm;
	float ramp = amp * mix(1.15, 0.45, smoothstep(0.52, 0.66, boil) * river);
	amp *= mix(0.22, 1.0, river);
	// Bäche sind flach und schnell: feine Kräuselung auf der ganzen Breite, Teiche bleiben glatt
	float brook = 1.0 - smoothstep(0.12, 0.30, abs(kind - 0.5));
	ramp *= mix(mix(0.35, 1.0, river), 1.15 / calm, brook);
	amp *= 1.0 - 0.45 * brook;
	amp *= 1.0 + 0.35 * wetness;
	// nachts schläft der Wind ein
	amp *= 1.0 - 0.30 * night * (1.0 - wetness);
	ramp *= 1.0 - 0.30 * night * (1.0 - wetness);
	ramp *= 1.0 + 1.6 * wild;

	// Kräuselung in zwei Phasen mit der Strömung verschoben, damit das Muster nicht ausleiert
	const float T = 5.0;
	float t0 = fract(TIME / T);
	float t1 = fract(TIME / T + 0.5);
	float w1 = abs(t0 * 2.0 - 1.0);
	float w0 = 1.0 - w1;
	vec2 q0 = (p - flow * (t0 - 0.5) * T) * 0.25 + floor(TIME / T) * vec2(0.37, 0.71);
	vec2 q1 = (p - flow * (t1 - 0.5) * T) * 0.25 + floor(TIME / T + 0.5) * vec2(0.37, 0.71) + 0.5;
	vec2 drift = wind * TIME * 0.055;
	vec2 rs = (slope(ripple_tex, q0 - drift) * w0 + slope(ripple_tex, q1 - drift) * w1) / sqrt(w0 * w0 + w1 * w1);
	mat2 r2 = rot(0.65);
	rs = rs * 0.75 + (slope(ripple_tex, r2 * p * 0.093 + drift.yx * 0.7) * r2) * 0.65;
	mat2 r3 = rot(-0.5);
	vec2 cs = slope(chop_tex, p * 0.0385 - wind * TIME * 0.050) * 0.7
			+ (slope(chop_tex, r3 * p * 0.0215 - wind * TIME * 0.036) * r3) * 0.7;
	vec2 g = rs * ripple_rms * ramp + cs * chop_rms * amp;
	float ring_fade = smoothstep(0.86, 1.0, wetness) * (1.0 - smoothstep(0.010, 0.040, px));
	if (ring_fade > 0.0) {
		g += rain_rings(p, TIME) * 0.32 * ring_fade;
	}

	// Was die Mipstufen wegmitteln, geht in die Rauheit: fernes Wasser wird matt statt zu flimmern
	float lost_r = 1.0 - 1.0 / (1.0 + pow(abs(px / 0.16), 2.0));
	float lost_c = 1.0 - 1.0 / (1.0 + pow(abs(px / 1.1), 2.0));
	float var_r = pow(abs(ripple_rms * ramp), 2.0) * 2.0;
	float var_c = pow(abs(chop_rms * amp), 2.0) * 2.0;
	float lost = var_r * lost_r + var_c * lost_c + 0.010 * smoothstep(0.86, 1.0, wetness) * smoothstep(0.010, 0.040, px);
	// Flach gesehen sind vor allem die zum Betrachter geneigten Wellenseiten sichtbar
	float graze = 1.0 - clamp(V.y, 0.0, 1.0);
	g -= V.xz / max(length(V.xz), 0.01) * sqrt(lost) * graze * graze * 0.9;
	vec3 n = normalize(vec3(-g.x, 1.0, -g.y));

	// --- Durchsicht: echte Wassertiefe aus dem Tiefenpuffer, dadurch weiche Uferlinie --------------------------
	float ray = length(VERTEX) / max(-VERTEX.z, 0.01);
	vec2 ruv = clamp(SCREEN_UV + g * 0.35 / max(-VERTEX.z, 1.5), vec2(0.001), vec2(0.999));
	float zr = view_z(ruv, INV_PROJECTION_MATRIX);
	if (zr > VERTEX.z) {
		ruv = SCREEN_UV;                   // liegt vor dem Wasser: nicht verzerren
		zr = view_z(ruv, INV_PROJECTION_MATRIX);
	}
	float path = max(VERTEX.z - zr, 0.0) * ray;
	vec3 trans = exp(-absorb * path * (1.0 + 0.4 * river));
	vec3 below = textureLod(screen_tex, ruv, 0.0).rgb * mix(vec3(1.0), vec3(0.62, 0.64, 0.60), smoothstep(0.0, 0.12, path));
	vec3 body = body_color * mix(0.85, 1.18, drifting(p, flow * 0.9, 0.006, 40.0, vec2(0.0)));
	body = mix(body * vec3(0.70, 0.85, 0.85), body, river);
	// Bach: klares, dünnes Wasser über braunem Grund (Fotos der Weißeritz), keine grüne Trübung
	body = mix(body, vec3(0.0165, 0.0135, 0.0085), brook * 0.85);
	float opaque_part = 1.0 - dot(trans, vec3(0.3333));

	// --- Spiegelung ---------------------------------------------------------------------------------------
	float sig = sqrt(lost);
	float cv = clamp(dot(n, V), 0.0, 1.0);
	// Fresnel für raue Wasserflächen (Näherung nach Bruneton): Wellen dämpfen den streifenden Anteil
	float fr = 0.02 + 0.98 * pow(max(1.0 - cv, 0.0), 5.0 * exp(-2.69 * sig)) / (1.0 + 22.7 * pow(max(sig, 0.0), 1.5));
	// Zufällige Neigung in Blickrichtung zieht Spiegelbilder in die Länge, TAA mittelt sie
	float ign = fract(52.9829189 * fract(dot(FRAGCOORD.xy + fract(TIME * 7.31) * vec2(47.0, 17.0), vec2(0.06711056, 0.00583715))));
	vec2 away = V.xz / max(length(V.xz), 0.01);
	vec3 nr = normalize(n + vec3(away.x, 0.0, away.y) * (ign - 0.5) * sig * 2.4 * jitter);
	vec3 R = reflect(-V, nr);
	R.y = abs(R.y) + 0.002;
	R = normalize(R);
	float rough = clamp(pow(max(0.0009 + 2.0 * lost, 0.0), 0.25), 0.10, 0.60);
	vec3 env = sky_at(R, 0.5 + rough * 5.0);
	// Der Himmel spiegelt nur oberhalb der Uferlinie: Höhe des Ufers über Entfernung in Spiegelrichtung
	vec2 to_shore = COLOR.rg * 2.0 - 1.0;
	to_shore /= max(length(to_shore), 0.2);
	float side = dot(R.xz / max(length(R.xz), 1e-4), to_shore);
	// das Ufer steigt erst einige Meter hinter der Wasserlinie auf volle Höhe
	float across = mix(max(width - d, 1.0), d, smoothstep(-0.25, 0.25, side));
	float run = (across + mix(3.0, 14.0, river)) / max(abs(side), 0.20);
	float bh = mix(3.5, bank_height, river);
	float horizon = bh / sqrt(bh * bh + run * run);
	float soft = 0.02 + rough * 0.12;
	env = mix(env, sky_avg * vec3(0.150, 0.155, 0.110), 1.0 - smoothstep(horizon - soft, horizon + soft, R.y));
	if (ssr_steps > 0 && fr > 0.028) {      // steil von oben spiegelt Wasser fast nichts
		vec4 hit = trace(VERTEX, normalize((VIEW_MATRIX * vec4(R, 0.0)).xyz), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, ign, rough * 4.0);
		env = mix(env, min(hit.rgb, vec3(8.0)), hit.a);
	}

	// Schaumreste und Schwebstoffe am Saum
	float lap = texture(noise_tex, p * 0.21 + vec2(TIME * 0.02, 0.0)).r;
	// An senkrechten Pfeilern ist der Saum nur ein Strich breit: Mit einer einzigen groben Maske standen dort weiße, gleich
	// lange Striche. Breite und Deckung schwanken jetzt fein und unabhängig voneinander.
	float lap2 = texture(noise_tex, p * 1.13 + vec2(0.31, TIME * 0.035)).r;
	float lap3 = texture(noise_tex, p * 3.7 - vec2(TIME * 0.05, 0.17)).r;
	float reach = mix(0.03, 0.30, smoothstep(0.35, 0.70, lap2));
	float foam = (1.0 - smoothstep(0.0, reach, path)) * smoothstep(0.42, 0.75, lap * 0.45 + lap2 * 0.30 + lap3 * 0.25) * river * 0.22;
	if (wild > 0.01) {
		// zwei Lagen, die mit der Strömung laufen: aufgerissene Schaumbahnen statt einer weißen Fläche
		float froth = drifting(p, flow, 0.31, 6.0, vec2(0.0)) * 0.55 + drifting(p, flow * 0.6, 0.83, 4.0, vec2(0.4)) * 0.45;
		foam = max(foam, wild * smoothstep(0.62 - 0.22 * wild, 0.74 - 0.16 * wild, froth) * 0.85);
	}

	vec3 inner = below * trans + body * sky_avg * (1.0 - trans);
	EMISSION = mix(env * fr + inner * (1.0 - fr), sky_avg * 0.30, foam);
	if (lamp_n > 0 && night > 0.02) {
		EMISSION += min(lamp_glitter(wpos, V, g, lost + 0.0014, to_shore, d, width, bh, mix(3.0, 14.0, river)) * lamp_gain * night, vec3(3.0)) * (1.0 - foam);
	}
	ALBEDO = mix(body * (1.0 - fr) * opaque_part, vec3(0.30, 0.29, 0.25), foam);
	METALLIC = 0.0;
	SPECULAR = 0.354;                   // F0 = 0,16 * s² = 2 %
	ROUGHNESS = rough;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// direkt an der Kante auslaufen lassen, sonst bleibt dort eine harte Linie
	ALPHA = smoothstep(0.0, 0.05, path);
}
