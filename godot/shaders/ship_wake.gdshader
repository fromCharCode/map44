shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;

// Kielwasser der Weißen Flotte: Bugwelle, Schaumbahnen hinter den beiden Schaufelrädern, Schraubenwasser der Salonschiffe und
// die auseinanderlaufenden Wellenkämme (Winkel 19,5 Grad, unabhängig von der Geschwindigkeit). Netz im Schiffsraum, Bug bei z = 0,
// achtern positiv. Schaum hängt am Wasser: Das Muster wandert mit dem zurückgelegten Weg nach achtern.

uniform sampler2D ripple_tex : filter_linear_mipmap_anisotropic, repeat_enable;
global uniform float night;
instance uniform vec4 rumpf = vec4(68.7, 3.45, 33.1, 3.6);   // Länge, halbe Rumpfbreite, Radachse ab Bug, Radmitte quer
instance uniform vec2 fahrt = vec2(3.0, 0.0);                 // Fahrt durchs Wasser (m/s), zurückgelegter Weg (m)
instance uniform float bogen = 0.0;                           // Krümmung der Bahn (1/m), Steuerbord positiv; nur beim selbst gesteuerten Schiff

varying vec2 p;

void vertex() {
	p = VERTEX.xz;
	// In der Kurve liegt das Kielwasser auf dem Kreisbogen, den das Schiff gefahren ist
	float a = max(p.y - rumpf.x * 0.5, 0.0);
	if (abs(bogen) > 0.0002 && a > 0.0) {
		float g = min(a, 2.4 / abs(bogen)) * bogen;
		VERTEX.x = (1.0 - cos(g)) / bogen + p.x * cos(g);
		VERTEX.z = rumpf.x * 0.5 + sin(g) / bogen - p.x * sin(g);
	}
}

float bahn(float quer, float breite) {
	return exp(-quer * quer / (breite * breite));
}

void fragment() {
	float x = p.x;
	float a = p.y;                       // Abstand achtern vom Bug
	float y = abs(x);
	float L = rumpf.x;
	float hw = rumpf.y;
	float v = abs(fahrt.x);
	float kraft = smoothstep(0.3, 2.6, v);
	vec2 q = vec2(x, a - fahrt.y);
	// Kanäle des Wellenbilds liegen um 0,5: grobe Schwaden, mittlere Flocken, feine Blasen
	float n1 = texture(ripple_tex, q * vec2(0.145, 0.060)).b;
	float n2 = texture(ripple_tex, q * vec2(0.31, 0.19) + vec2(0.0, 0.37)).r;
	float n3 = texture(ripple_tex, q * vec2(1.13, 0.83) + vec2(0.11, 0.0)).g;
	float v1 = texture(ripple_tex, q * vec2(0.23, 0.12) + vec2(0.5, 0.2)).b;
	float v2 = texture(ripple_tex, q * vec2(0.62, 0.40) + vec2(0.13, 0.71)).r;
	// Schaumadern: helle Linien um offene Wasserflecken, so zerfällt altes Radwasser
	float ader = 1.0 - min(abs(v1 * 2.0 - 1.0) * 1.15, abs(v2 * 2.0 - 1.0));
	float px = length(fwidth(p));
	float schaum = 0.0;
	// Bugwelle: schmaler Kamm am Vorsteven, der an der Bordwand entlang ausläuft
	float lauf = clamp(a / 14.0, 0.0, 1.0);
	float bord = hw * (1.0 - pow(max(1.0 - lauf, 0.0), 2.2)) + 0.05;
	schaum += bahn(y - bord - 0.12 - a * 0.012, 0.16 + a * 0.012) * exp(-max(a, 0.0) / 17.0) * smoothstep(-0.4, 0.3, a) * 0.8;
	// feine Linie an der Bordwand
	schaum += bahn(y - hw - 0.10, 0.14) * smoothstep(5.0, 9.0, a) * (1.0 - smoothstep(L * 0.55, L * 0.92, a)) * 0.30;
	if (rumpf.z > 0.0) {
		// Radwasser: dicht und weiß direkt hinter dem Rad, dann breiter und löchrig; die Bahnen wabern leicht
		float d = a - rumpf.z - 0.6 + (n1 - 0.5) * 2.4 + (n2 - 0.5) * 1.2;
		float dp = max(d, 0.0);
		float w = max(1.0 + dp * 0.034 + (n2 - 0.5) * 0.9, 0.4);
		float mitte = rumpf.w + dp * 0.014 + (n1 - 0.5) * min(dp * 0.06, 2.2);
		float s = bahn(y - mitte, w) * smoothstep(-0.8, 0.8, d);
		schaum += s * (0.52 * exp(-dp / 6.0) + 0.40 * exp(-dp / 42.0));
		// vom Rad nach vorn gedrückter Schwall
		schaum += bahn(y - rumpf.w, 1.1) * bahn(d + 2.6, 0.7) * 0.45;
	}
	// Heckwasser
	float h = a - L + 1.5;
	float hs = bahn(x + (n1 - 0.5) * 2.0, (rumpf.z > 0.0 ? 1.6 : 2.9) + max(h, 0.0) * 0.035) * smoothstep(-0.5, 2.5, h);
	schaum += hs * (rumpf.z > 0.0 ? 0.36 : 0.72) * exp(-max(h, 0.0) / (rumpf.z > 0.0 ? 45.0 : 34.0));
	// Kelvinwinkel: Kämme schräg zur Fahrtrichtung, Abstand wächst mit dem Quadrat der Fahrt
	float yk = sqrt(x * x + 1.2);            // über der Mittellinie gerundet, sonst stoßen beide Seiten mit einem Knick aneinander
	float lam = max(6.2832 * v * v / 9.81 * 0.67, 1.2);
	float arm = hw * 0.6 + max(a, 0.0) * 0.354;
	float huelle = bahn(yk - arm, 1.0 + max(a, 0.0) * 0.045) * exp(-max(a, 0.0) / 70.0) * smoothstep(0.0, 4.0, a);
	float heck = a - L * 0.9;
	float arm2 = hw * 0.5 + max(heck, 0.0) * 0.354;
	float huelle2 = bahn(yk - arm2, 1.0 + max(heck, 0.0) * 0.05) * exp(-max(heck, 0.0) / 60.0) * smoothstep(0.0, 6.0, heck);
	float phase = (a * 0.574 + yk * 0.819) * 6.2832 / lam;
	float fein = 1.0 - smoothstep(lam * 0.12, lam * 0.4, px);
	float welle = cos(phase) * (huelle + huelle2 * 0.8) * fein * kraft;
	schaum *= kraft;
	// Schaum reißt auf: Die Schwelle sinkt mit der Dichte, dichter Schaum ist geschlossen, dünner zerfällt in Flocken und Adern
	float dichte = clamp(schaum, 0.0, 1.0);
	float muster = (n1 * 0.38 + n2 * 0.37 + n3 * 0.25) * (0.35 + 0.65 * dichte) + (ader - 0.35) * 0.62 * (1.0 - 0.65 * dichte);
	float weich = 0.13 + min(px * 0.6, 0.35);
	float schwelle = 0.94 - 0.64 * pow(max(dichte, 0.0), 0.8);
	float f = smoothstep(schwelle - weich, schwelle + weich, muster) * smoothstep(0.0, 0.10, dichte);
	float blasen = 0.12 + n3 * 0.85 + n2 * 0.60;
	float rand = (1.0 - smoothstep(18.0, 23.5, y)) * (1.0 - smoothstep(150.0, 220.0, a));
	// aufgewühltes Wasser unter dem Schaum ist heller und trüber
	float trueb = clamp(schaum * 0.55, 0.0, 0.42);
	vec3 col = mix(vec3(0.10, 0.12, 0.085), vec3(0.60, 0.61, 0.57) * blasen, f);
	float glanz = abs(welle) * 0.42;
	ALBEDO = mix(col, vec3(0.035, 0.045, 0.035), clamp(glanz - f - trueb, 0.0, 1.0));
	ROUGHNESS = mix(0.10, 0.75, f);
	SPECULAR = mix(0.5, 0.25, f);
	vec2 g = vec2(x / yk * 0.819, 0.574) * -sin(phase) * (huelle + huelle2 * 0.8) * 0.22 * fein * kraft;
	g += (vec2(n2, n3) - 0.5) * 0.35 * clamp(f + trueb, 0.0, 1.0);
	NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(normalize(vec3(-g.x, 1.0, -g.y)), 0.0)).xyz);
	ALPHA = clamp(max(f * 0.92, max(trueb, glanz)) * rand, 0.0, 0.95);
}
