// Letzter Schritt des Lack-Shaders am beschädigten Wagen (steht am Ende von fragment()): Falten, Kratzer bis auf
// Grundierung und Blech, Lackabrieb des Gegners, Ruß und verbrannter Lack. Quelle ist die Schadensmaske, nicht eine Abdunklung überall.
{
	float d_px = length(VERTEX) * 0.0011;
	vec3 d_n = normalize(dmg_n);
	int d_part = dmg_id.x;
	bool d_in = dmg_id.z > 0;
	bool d_plastic = d_part == 7 || d_part == 8 || d_part == 13 || d_part == 14;
	float d_fold = clamp(dmg_f.x, 0.0, 1.0);
	if (d_plastic && dmg_torn(dmg_p, d_n, dmg_flag[d_part].y * smoothstep(0.05, 0.45, d_fold + dmg_flag[d_part].w), d_px)) {
		discard;
	}
	vec3 d_slit = vec3(1.0, 0.0, 1.0);
	if (d_part == 1 && dmg_rip[0].z > 0.01) {
		d_slit = dmg_slit(dmg_p);
		if (d_slit.x < 0.0) {
			discard;
		}
	}
	vec3 d_dx = dFdx(dmg_p);
	vec3 d_dy = dFdy(dmg_p);
	float d_cr = 0.0;
	if (d_fold > 0.004) {
		float d_near = (1.0 - smoothstep(0.004, 0.016, d_px)) * smoothstep(0.02, 0.30, d_fold) * (d_plastic ? 0.35 : 1.0);
		float d_lod = max(log2(d_px * 45.0), 0.0);
		vec4 d_fo = dmg_folds(dmg_p, dmg_f, d_near, d_lod);
		// wo sich die Steigung auf anderthalb Zentimetern stark ändert, liegt eine scharfe Falte. Die Knicklinien zählen hier nicht mit:
		// Am Fuß des Grats ändert sich die Steigung am stärksten, der Lack platzte sonst in zwei Reihen neben dem Knick ab
		if (!d_plastic && d_px < 0.02) {
			d_cr = smoothstep(0.10, 0.42, length(dmg_folds(dmg_p + vec3(0.009, 0.011, 0.010), dmg_f, d_near, d_lod).xyz - d_fo.xyz));
		}
		if (dmg_kinks > 0) {
			d_fo += dmg_creases(dmg_p, d_part, 0.003 + 1.4 * d_px);
		}
		d_fo.x -= d_slit.z * 0.45 * d_slit.y;              // beide Lippen des Risses stehen etwas hoch
		float d_h = max(dot(dmg_out(dmg_p), d_n), 0.25);
		NORMAL = dmg_bump(NORMAL, dFdx(VERTEX), dFdy(VERTEX), dot(d_fo.xyz, d_dx) * d_h, dot(d_fo.xyz, d_dy) * d_h);
		AO = min(AO, 1.0 - 0.45 * clamp(-d_fo.w * 40.0, 0.0, 1.0) * d_fold);
		// Schatten der Sonne etwas vor dem Blech abfragen, sonst zeichnen sich an Beulen die ebenen Dreiecke des Netzes ab
		LIGHT_VERTEX += NORMAL * 0.035 * smoothstep(0.02, 0.30, d_fold);
	}
	vec4 d_m = dmg_marks(dmg_p, d_n);
	dmg_bare = 0.0;
	// Heiler Lack fern der Trefferstelle bleibt, wie ihn der Lack-Shader gerechnet hat
	if (d_in || d_fold > 0.004 || dmg_burn > 0.005 || dot(d_m, vec4(1.0)) > 0.008) {
		vec2 d_q = dmg_plane(dmg_p, d_n);
		vec4 d_t = texture(dmg_tex, d_q * 1.9 + dmg_seed);
		vec4 d_u = texture(dmg_tex, d_q * 6.7 + dmg_seed * 3.0);
		float d_grain = 0.62 * d_t.r + 0.38 * d_u.r;
		float d_blob = 0.65 * d_t.g + 0.35 * d_u.g;
		// Klarlack verschrammt, darunter Farbe, Grundierung und in der Mitte tiefer Spuren blankes Blech
		float d_haze = d_m.r * smoothstep(1.02 - d_m.r, 1.25 - d_m.r, d_grain + 0.25);
		float d_prime = smoothstep(1.10 - 0.80 * d_m.r, 1.18 - 0.80 * d_m.r, d_grain);
		// abgeplatzte Kanten liegen in Abschnitten beisammen, sonst wirkt der Rand wie genäht
		float d_run = smoothstep(0.52, 0.80, texture(dmg_tex, d_q * 0.9 + dmg_seed * 2.3).b);
		// schmaler Streifen, dessen Breite sich nur langsam ändert: Mit dem feinen Rauschen in der Breite sah der Rand aus wie Fell.
		// Der Randabstand steht an den Ecken des Netzes. Liegen alle drei Ecken eines großen Dreiecks am Rand, ist er überall null, obwohl
		// die Mitte weit weg ist. Daran zu erkennen, dass er sich entlang der Fläche nicht ändert (muss 1 m je m sein)
		float d_edge = 0.0;
		if (dmg_edge < 0.012 && d_run > 0.05) {
			vec2 d_ge = vec2(dFdx(dmg_edge), dFdy(dmg_edge));
			vec3 d_mm = vec3(dot(d_dx, d_dx), dot(d_dx, d_dy), dot(d_dy, d_dy));
			float d_slope = sqrt(max(d_mm.z * d_ge.x * d_ge.x - 2.0 * d_mm.y * d_ge.x * d_ge.y + d_mm.x * d_ge.y * d_ge.y, 0.0) / max(d_mm.x * d_mm.z - d_mm.y * d_mm.y, 1e-16));
			float d_wide = 0.0012 + 0.0065 * smoothstep(0.30, 0.75, d_t.g) * d_run;
			d_edge = (1.0 - smoothstep(0.65, 1.0, dmg_edge / d_wide)) * smoothstep(0.10, 0.45, d_fold) * smoothstep(0.05, 0.25, d_run) * smoothstep(0.35, 0.65, d_slope);
		}
		float d_flake = smoothstep(0.93, 1.04, d_cr * smoothstep(0.12, 0.7, d_fold) * 0.62 + d_blob * 0.62);
		if (dmg_kinks > 0 && !d_plastic && d_px < 0.02) {
			// Auf der Oberkante des Knicks reißt der Lack als schmaler Strich, der stellenweise breiter wird und dazwischen aussetzt
			vec2 d_top = dmg_crest(dmg_p, d_part);
			float d_w = (0.0010 + 0.0060 * smoothstep(0.35, 0.80, d_blob)) * d_top.y + 0.35 * d_px;
			float d_gap = smoothstep(0.40, 0.58, texture(dmg_tex, d_q * 1.3 + dmg_seed * 4.1).b);
			d_flake = max(d_flake, (1.0 - smoothstep(0.6, 1.0, d_top.x / d_w)) * smoothstep(0.15, 0.45, d_top.y) * d_gap * min(1.0, 0.004 / d_px));
		}
		d_flake = max(d_flake, (1.0 - smoothstep(0.6, 1.0, d_slit.x / (0.0025 + 0.009 * d_blob * d_blob + 0.4 * d_px))) * step(0.02, d_slit.y));
		float d_chip = max(max(smoothstep(1.0 - d_m.a, 1.05 - d_m.a, d_blob * 0.96), d_flake), d_edge);
		d_prime = max(d_prime, d_chip);
		float d_bare = max(smoothstep(1.24 - 0.78 * d_m.r, 1.32 - 0.78 * d_m.r, d_grain), smoothstep(1.13 - d_m.a, 1.20 - d_m.a, d_blob) * step(0.05, d_m.a));
		d_bare = max(d_bare, d_flake * smoothstep(0.72, 0.82, d_blob) * 0.6);
		if (d_plastic) {
			d_bare = 0.0;
		}
		float d_rub = d_m.g * smoothstep(0.95 - d_m.g * 0.8, 1.15 - d_m.g * 0.8, 0.5 * d_grain + 0.5 * d_t.b + 0.18);
		vec3 d_c = ALBEDO;
		float d_r = ROUGHNESS;
		float d_me = METALLIC;
		if (d_in) {
			// Blechinnenseite: dünn überlackiert, matt, mit Staub
			d_c = mix(d_c * 0.72, vec3(0.10, 0.095, 0.088), 0.25 + 0.25 * d_t.b);
			d_r = 0.48;
			d_me *= 0.3;
			d_rub = 0.0;
		}
		d_c = mix(d_c, d_c * 0.80 + vec3(0.045), d_haze * 0.75);
		d_r = mix(d_r, 0.46, clamp(d_haze * 1.2, 0.0, 1.0));
		d_c = mix(d_c, dmg_rub, clamp(d_rub, 0.0, 1.0) * 0.82);
		d_r = mix(d_r, 0.52, clamp(d_rub, 0.0, 1.0));
		// an Knicken springt der Lack bis auf die dunkle Tauchgrundierung ab, Schrammen zeigen erst den hellen Füller
		vec3 d_pc = d_plastic ? vec3(0.030, 0.030, 0.032) : mix(vec3(0.33, 0.335, 0.34), vec3(0.048, 0.052, 0.057), max(step(0.52, d_u.b), step(d_m.r * 0.6, d_chip)));
		d_c = mix(d_c, d_pc, d_prime);
		d_r = mix(d_r, 0.62, d_prime);
		d_me *= 1.0 - d_prime;
		d_c = mix(d_c, vec3(0.50, 0.495, 0.485) * (0.75 + 0.4 * d_u.r), d_bare);
		d_r = mix(d_r, 0.36, d_bare);
		d_me = mix(d_me, 0.92, d_bare);
		// Ruß aus der Maske (Verpuffung, Reifenabrieb) und Brandspuren vom Brandherd aus
		float d_so = clamp(d_m.b * 1.25 + (d_t.b - 0.5) * 0.7 * step(0.02, d_m.b), 0.0, 1.0);
		vec3 d_ch = dmg_char(dmg_p, d_n);
		d_so = max(d_so, d_ch.x);
		// dünner Rußfilm bräunt den Lack, dichter deckt ihn schwarz ab
		d_c = mix(d_c, d_c * vec3(0.50, 0.41, 0.33), smoothstep(0.02, 0.35, d_so));
		d_c = mix(d_c, vec3(0.026, 0.024, 0.022), smoothstep(0.18, 0.85, d_so) * 0.94);
		d_r = mix(d_r, 0.86, smoothstep(0.05, 0.55, d_so));
		d_me *= 1.0 - smoothstep(0.05, 0.5, d_so);
		if (d_ch.y > 0.002) {
			// Der Lack wirft Blasen, verkohlt und blättert ab; darunter Zunder und Rost, wo es am heißesten war
			vec2 d_bq = d_q * 5.3 + dmg_seed;
			float d_h0 = texture(dmg_tex, d_bq).a;
			float d_fine = 1.0 - smoothstep(0.0025, 0.0085, d_px);
			if (d_fine > 0.01 && !d_plastic) {
				vec2 d_g = vec2(texture(dmg_tex, d_bq + vec2(0.012, 0.0)).a, texture(dmg_tex, d_bq + vec2(0.0, 0.012)).a) - d_h0;
				// 1,3 mm hohe Blasen, Steigung über 0,012/5,3 m
				d_g *= 0.0013 / (0.012 / 5.3) * d_ch.y * d_fine * (1.0 - 0.6 * d_ch.z);
				// Blasen stehen in Feldern beisammen, dazwischen liegt der Lack fast glatt an. Überall gleich stark sah es aus wie Schuppen
				d_g *= 0.15 + 0.85 * smoothstep(0.42, 0.66, 0.7 * d_t.b + 0.3 * d_t.g);
				NORMAL = dmg_bump(NORMAL, dFdx(VERTEX), dFdy(VERTEX), dot(d_g, dFdx(d_q)), dot(d_g, dFdy(d_q)));
			}
			float d_pop = smoothstep(0.66, 0.82, d_h0 + (d_t.g - 0.5) * 0.25);
			vec3 d_bk = mix(vec3(0.019, 0.018, 0.018), vec3(0.060, 0.052, 0.046), d_pop * 0.8);
			vec3 d_rust = mix(vec3(0.120, 0.046, 0.020), vec3(0.062, 0.028, 0.017), d_u.b);
			vec3 d_zun = mix(d_rust, vec3(0.092, 0.086, 0.080), smoothstep(0.30, 0.78, 0.75 * d_t.b + 0.25 * d_u.g));
			// weiche Übergänge: harte Schwellen über feinem Rauschen sahen aus wie Tarnstoff
			float d_ox = d_plastic ? 0.0 : d_ch.z * 0.85 * smoothstep(0.25, 0.85, 0.50 * d_t.b + 0.32 * d_t.g + 0.18 * d_h0 + 0.10 * d_ch.z);
			d_c = mix(d_c, mix(d_bk, d_zun, d_ox), d_ch.y * 0.97);
			d_r = mix(d_r, mix(0.80, 0.94, d_ox), d_ch.y);
			d_me *= 1.0 - d_ch.y;
		}
		float d_dull = max(smoothstep(0.1, 0.6, d_so), d_ch.y);
		ALBEDO = d_c;
		ROUGHNESS = d_r;
		METALLIC = d_me;
		SPECULAR = mix(SPECULAR, 0.12, d_dull);
		dmg_bare = d_bare * (1.0 - d_dull);
#ifdef DMG_SKY
		{
			// Der Lack hat Häuser und Himmel für das glatte Blech gespiegelt: hier noch einmal mit Beulen, Knicken und stumpfen Stellen
			vec3 d_dir = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz;
			vec4 d_sky = own_sky > 0.0 ? car_sky(d_dir) : car_town(d_dir);
			d_sky.a *= smoothstep(0.35, 0.8, AO) * (1.0 - smoothstep(0.07, 0.35, ROUGHNESS));
			vec3 d_f0 = mix(vec3(0.04), ALBEDO, METALLIC);
			EMISSION = d_sky.rgb * d_sky.a * (d_f0 + (1.0 - d_f0) * pow(max(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 0.0), 5.0));
			SPECULAR = mix(0.5, 0.12, d_dull) * (1.0 - d_sky.a);
		}
#endif
	}
}
