shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Überströmter Wehrrücken nach Fotos des Bienertwehrs: nasse Steinplatten mit ausgebrochenen Fugen und Algen, darauf ein
// dünner Film, der sich zu weißen Bahnen sammelt. Stein und Wasser sind eine Fläche: Eine zweite durchsichtige Lage
// wenige Zentimeter darüber würde flimmern. Koordinaten siehe scripts/weir.gd:
//   UV = Meter entlang der Krone / flussab, COLOR.g * 16 = Bauart (0 Rücken, 1 überlaufende Kante, 2 Becken), COLOR.b * 2 = Durchfluss

uniform float tail = 17.35;                                   // Unterwasser, dort beginnt der Schaum

varying vec3 wpos;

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
}

// laufende Zeichnung im Film: schmale Zungen, die mit rund 2 bis 3 m/s abwärts ziehen
float strands(vec2 p) {
	return vnoise(vec2(p.x * 6.5, p.y * 0.9 - TIME * 2.1)) * 0.6 + vnoise(vec2(p.x * 14.0 + 5.0, p.y * 2.1 - TIME * 4.6)) * 0.4;
}

void fragment() {
	int kind = int(COLOR.g * 16.0 + 0.5);
	float flow = COLOR.b * 2.0;
	vec2 uv = UV;
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	float fine = clamp(0.07 / px, 0.0, 1.0);                    // jenseits der Auflösung zählt nur der Mittelwert
	float mov = mix(0.5, strands(uv), fine);
	vec3 col;
	float white = 0.0;
	float rough = 0.16;
	vec2 g = vec2(0.0);
	if (kind == 0) {
		// Platten in Lagen quer zum Hang, Fugen wellig und stellenweise ausgebrochen
		vec2 q = uv + (vec2(vnoise(uv * 0.9), vnoise(uv * 0.9 + 31.0)) - 0.5) * 0.40;
		const float H = 1.45;
		const float L = 2.9;
		float row = floor(q.y / H);
		float fy = q.y - row * H;
		float xs = q.x / L + hash21(vec2(row, 5.0)) * 7.0;
		float i = floor(xs);
		float fx = (xs - i) * L;
		float h1 = hash21(vec2(i, row) + 0.5);
		float up_e = fy;
		float e = min(min(fx, L - fx), min(fy, H - fy));
		float jw = 0.012 + 0.075 * smoothstep(0.52, 0.80, vnoise(uv * 2.3 + 7.0));
		float joint = (1.0 - smoothstep(jw, jw + max(px, 0.012), e)) * clamp(jw * 2.0 / px, 0.0, 1.0);
		float blot = vnoise(uv * vec2(0.55, 0.30) + 9.0) * 0.6 + vnoise(uv * 1.7) * 0.4;
		float grain = mix(0.5, vnoise(uv * 23.0) * 0.6 + vnoise(uv * 61.0) * 0.4, clamp(0.03 / px, 0.0, 1.0));
		// dunkler Schiefer unter dem Film: nur in der Sonne graubraun, sonst fast schwarz (Fotos 2014 bis 2017)
		col = mix(vec3(0.046, 0.045, 0.041), vec3(0.104, 0.099, 0.086), clamp(h1 * 0.6 + grain * 0.6 - 0.1, 0.0, 1.0));
		float algae = smoothstep(0.42, 0.72, blot) * mix(0.80, 0.55, flow);
		col = mix(col, vec3(0.040, 0.050, 0.022) * (0.6 + 0.8 * grain), algae);
		col = mix(col, vec3(0.020, 0.019, 0.016), joint * 0.85);
		// Bahnen: Das Wasser sammelt sich an denselben Stellen und reißt an den Lagerfugen neu auf
		float bend = (vnoise(vec2(uv.y * 0.33, floor(uv.x * 0.16) + 3.0)) - 0.5) * 0.7;
		float lane = vnoise(vec2((uv.x + bend) * 1.25, uv.y * 0.07 + 5.0)) * 0.34 + vnoise(vec2((uv.x + bend * 0.6) * 4.6, uv.y * 0.22 + 11.0)) * 0.36
			+ mix(0.5, vnoise(vec2((uv.x + bend * 0.3) * 13.0, uv.y * 0.55 + 23.0)), clamp(0.05 / px, 0.0, 1.0)) * 0.30;
		float step_in = 1.0 - smoothstep(0.0, 0.55, up_e);        // unterhalb jeder Lagerfuge
		// schmale Strähnen, dazwischen klarer Film; im unteren Drittel läuft das Wasser glatt ab
		// Bahnen in Gruppen, dazwischen meterbreit nur nasser Stein
		float group = smoothstep(0.34, 0.66, vnoise(vec2(uv.x * 0.31 + 2.0, uv.y * 0.05)));
		float body = smoothstep(0.55, 0.86, lane + 0.08 * step_in + 0.10 * (group - 0.6) - 0.07 * smoothstep(5.5, 10.5, uv.y));
		white = flow * body * smoothstep(0.34, 0.92, mov + 0.10) * 0.72;
		// Schaum, wo der Film ins Unterwasser schießt
		float hgt = wpos.y - tail;
		float belt = 1.0 - smoothstep(0.02, 0.26, hgt + (vnoise(vec2(uv.x * 1.7, TIME * 0.8)) - 0.5) * 0.35);
		white = max(white, flow * belt * smoothstep(0.40, 0.86, mov + 0.08) * 0.75);
		float cut = 1.0 - smoothstep(0.0, 0.05, abs(e - jw));
		g.y += cut * 0.35 * clamp(0.05 / px, 0.0, 1.0);
		g += (vec2(mov, vnoise(vec2(uv.x * 9.0 + 3.0, uv.y * 1.3 - TIME * 2.9))) - 0.5) * vec2(0.55, 0.30) * fine * mix(0.25, 1.0, flow);
		rough = mix(0.14, 0.30, grain) + 0.10 * (1.0 - flow);
	} else if (kind == 1) {
		// überlaufende Kante: glatter Film, der in einzelne Strähnen zerfällt
		// Ohne den dunklen Rand oben: Er stand von unten gesehen als Zackenreihe vor dem Himmel
		float s = vnoise(vec2(uv.x * 9.0, uv.y * 0.6)) * 0.50 + vnoise(vec2(uv.x * 27.0, uv.y * 1.6 - TIME * 3.4)) * 0.50;
		s = mix(0.5, s, clamp(0.04 / px, 0.0, 1.0));
		col = vec3(0.070, 0.066, 0.054);
		// flache Unterschiede: Als Schwarz-Weiß-Muster stand die Krone vor dem Himmel wie ein Strichcode
		white = mix(0.24, 0.52, smoothstep(0.25, 0.75, s + 0.15 * smoothstep(0.05, 0.5, uv.y)));
		g.x += (s - 0.5) * 0.35 * fine;
	} else {
		// Becken der Fischtreppe: dunkles Wasser, Schaum unter dem Durchlass
		float n = vnoise(uv * 5.0 + vec2(0.0, -TIME * 0.7)) * 0.6 + vnoise(uv * 13.0 - vec2(TIME * 0.4, TIME * 1.1)) * 0.4;
		col = vec3(0.030, 0.034, 0.022);
		white = smoothstep(0.55, 0.80, n + 0.45 * (1.0 - smoothstep(0.05, 0.75, uv.y)) - 0.10);
		g += (vec2(n, vnoise(uv * 6.0 + 4.0 + TIME * 0.6)) - 0.5) * 0.30 * fine;
		rough = 0.08;
	}
	ALBEDO = mix(col, vec3(0.42, 0.43, 0.41), clamp(white, 0.0, 0.88));
	ROUGHNESS = mix(rough, 0.62, white);
	// Unter 0,25 begrenzt Godot auch den streifenden Glanz: Mit 0,5 spiegelte der nasse Hang den ganzen Himmel und war hellgrau
	SPECULAR = kind == 0 ? mix(0.17, 0.35, white) : 0.5;
	AO = COLOR.r;
	NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
}
