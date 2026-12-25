shader_type spatial;
// Bäume, Sträucher und Hecken als Netz (assets/models/vegetation/*.glb, tools/blender/veg_trees.py): Rinde und Laub in
// einer Oberfläche (UV2.x < 64 Laubschicht, sonst 64 + Rindenschicht). COLOR: R Himmelssicht, G Zufall je Karte,
// B Windphase, A Auslenkung (Rinde: G 0 Stamm bis 1 Zweig). Drei Detailstufen blenden über die Entfernung zur Kamera ineinander (Punktmuster + TAA).
render_mode cull_disabled;

#include "res://shaders/veg.gdshaderinc"

uniform sampler2DArray leaf_col : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray leaf_nrm : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray bark_col : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray bark_nrm : filter_linear_mipmap_anisotropic, repeat_enable;
// Einblenden von x bis y, Ausblenden von z bis w (Meter); y <= 0: immer da
uniform vec4 band = vec4(0.0, 0.0, 1e6, 1e6);
// Schattenwurf dieser Stufe von x bis y (die gröbere Stufe wirft auch für die feinste)
uniform vec2 shadow_band = vec2(0.0, 1e6);
// 1 = Schnitthecke: Der Farbton wechselt weich etwa je Meter statt je Stück, sonst sähe man die Fugen
uniform float gleich = 0.0;
// 1 = Heckenkörper für die Ferne (TreeModels.hecken_koerper): glatter Quader, das Laub entsteht hier aus Rauschen
uniform float koerper = 0.0;
// Freiwachsende Hecke: Anteil der Höhe, in dem die Oberkante des Körpers ausfranst (0 = Schnitthecke), und Angleich an das Laubnetz
uniform float koerper_kante = 0.0;
uniform vec3 koerper_ton = vec3(1.0);
uniform float blattzahl = 16.0;          // Blätter längs einer Karte, je Detailstufe (tree_models.gd BLATTZAHL)
uniform float korn_staerke = 1.0;

// Heiligenkraut ist durch seinen Filz hell graugrün, dunkle Ziersorten (Perilla) sind purpurn: Faktoren auf die Blattkarte
const vec3 SILBER = vec3(5.4, 4.1, 7.4);
const vec3 PURPUR = vec3(0.95, 0.19, 1.30);

varying flat float v_layer;
varying flat float v_kern;
varying flat vec3 v_tint;
varying vec2 v_fade;
varying vec3 v_n;
varying float v_thin;
varying float v_gloss;
varying float v_sky;
varying float v_ast;                 // Rinde: 0 am freien Stamm, 1 in der Krone
varying float v_weg;                 // Meter bis zum Rand der Krone in Richtung Sonne
varying vec2 v_quer;                // Lage quer zur Sonne in Metern (veg_quer)
varying vec3 v_durch;               // Farbe des Durchlichts (veg_durch)
varying vec3 v_ln;                  // Normale fürs direkte Licht; NORMAL ist fürs Himmelslicht zum Himmel geneigt

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	float d = distance(cam_pos, root);
	v_fade = vec2(band.y > 0.0 ? clamp((d - band.x) / (band.y - band.x), 0.0, 1.0) : 1.0, clamp((d - band.z) / (band.w - band.z), 0.0, 1.0));
	v_layer = floor(UV2.x + 0.5);
	vec3 baumton = veg_baumton(root.xz);
	v_tint = baumton * LAUBFARBE;
	if (gleich > 0.5) {
		vec3 ort = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float reihe = koerper > 0.5 ? 0.5 : veg_rauschen(ort.xz * 0.9 + ort.y * 0.6);
		v_tint = mix(baumton, vec3(1.0), koerper > 0.5 ? 0.8 : 0.9) * vec3(1.05, 0.92, 1.10) * mix(vec3(0.84, 0.92, 0.88), vec3(1.16, 1.08, 1.12), reihe);
	}
	if (koerper > 0.5) {
		// Lage auf der Fläche in Metern, je Körper verschoben
		vec3 m = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
		UV = (abs(NORMAL.y) > 0.5 ? m.xz : (abs(NORMAL.x) > 0.5 ? m.zy : m.xy)) + 40.0 * veg_hash(floor(root.xz * 8.0));
	}
	// Nachkomma der Laubschicht: 0,1 Heiligenkraut, 0,2 purpurnes Laub, 0,3 Weide; ab 0,4 Kern der Hecke (0,4 + Farbton * 0,4)
	float mark = v_layer < 63.5 ? UV2.x - v_layer : 0.0;
	v_kern = step(0.35, mark);
	float ton = v_kern > 0.5 ? (mark - 0.4) * 2.5 : mark;
	if (ton > 0.05 && ton < 0.15) {
		v_tint = mix(baumton, vec3(0.98), 0.7) * SILBER / LAUBART[int(v_layer)];
	} else if (ton > 0.15 && ton < 0.25) {
		v_tint = mix(baumton, vec3(0.98), 0.7) * PURPUR / LAUBART[int(v_layer)];
	} else if (ton > 0.25) {
		v_tint = mix(baumton, vec3(1.0), 0.6) * vec3(1.35, 1.22, 2.10);        // Weide: graugrün, die Blattunterseiten sind silbrig (veg_trees.py, silber)
	}
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float h = max(wp.y - root.y, 0.0);
	// UV2.y ist die Höhe im Baum von 0 bis 1, daraus folgt seine Größe. Krone: Mitte auf 0,56 der Höhe, so breit wie die Eiche
	vec3 halb = vec3(0.38, 0.48, 0.38) * h / max(UV2.y, 0.05);
	v_weg = veg_ausgang((wp - root - vec3(0.0, 0.56 * h / max(UV2.y, 0.05), 0.0)) / max(halb, vec3(0.1)), sonne / max(halb, vec3(0.1)));
	v_quer = veg_quer(wp - root, sonne, vec3(0.0, 1.0, 0.0), veg_hash(floor(root.xz * 8.0)));
	wp += veg_wind(root, wp, h, COLOR.a, COLOR.b, TIME);
	bool off = v_fade.x <= 0.0 || v_fade.y >= 1.0;
	if (IN_SHADOW_PASS) {
		off = d < shadow_band.x || d >= shadow_band.y;
	}
	// nicht zuständige Stufe: Dreiecke auf einen Punkt zusammenziehen
	VERTEX = off ? vec3(0.0) : (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
	v_n = normalize((VIEW_MATRIX * vec4(mat3(MODEL_MATRIX) * NORMAL, 0.0)).xyz);
}

void fragment() {
	float t = fract(TIME * 41.7) * jitter;
	float dit = veg_dither(FRAGCOORD.xy, t);
	if (!IN_SHADOW_PASS) {
		if (dit >= v_fade.x || dit < v_fade.y) {
			discard;
		}
	}
	vec3 n = normalize(v_n);
	vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	if (v_layer < 63.5) {
		vec4 c;
		vec2 m;
		float r = COLOR.g;
		float korn = 1.0;
		if (koerper > 0.5) {
			// Aus dieser Entfernung ist eine Schnitthecke eine fast gleichmäßige Fläche: feines Korn aus Blättern, Büschel von 18 cm nur
			// schwach, sonst sähe sie aus wie Tarnstoff. Was kleiner als ein Bildpunkt wird, geht in seinen Mittelwert über
			float punkt = length(fwidth(UV));
			float da = 1.0 - smoothstep(0.03, 0.09, punkt);
			float blatt = mix(0.5, veg_rauschen(UV * 14.0), da);
			float dicht = mix(0.5, veg_rauschen(UV * vec2(6.0, 5.0) + 3.7), 1.0 - smoothstep(0.10, 0.35, punkt));
			float weit = veg_rauschen(UV * vec2(0.9, 1.4) + 9.1);
			float hell = 1.0;
			if (koerper_kante > 0.0) {
				// Die Oberkante schwankt in Büscheln von 20 cm bis 1 m. COLOR.r steigt mit der Höhe (hecken_koerper), 1 = Oberkante
				float oben = (COLOR.r / 0.92 - 0.42) * 2.0;
				float rand = 0.5 * veg_rauschen(UV * vec2(1.6, 0.5) + 5.3) + 0.5 * veg_rauschen(UV * vec2(5.0, 2.5) + 17.9);
				float grenze = 1.0 - koerper_kante * (1.0 - smoothstep(0.15, 0.85, rand));
				if (oben > grenze + 0.012) {
					discard;
				}
				// Oben stehen junge Triebe im Licht, das Laubnetz ist dort in 100 m fast doppelt so hell wie unten. Dazu Büschel von
				// 20 bis 50 cm mit dunklen Lücken. Sie liegen quer: Schräg gesehen staucht die Perspektive die Länge der Hecke, hohe
				// Flecken würden dabei zu senkrechten Schlieren wie an einem Vorhang
				float trieb = mix(0.5, veg_rauschen(vec2(UV.x * 4.6 - UV.y * 2.2, UV.y * 4.8 + UV.x * 1.7) + 17.9), 1.0 - smoothstep(0.15, 0.45, punkt));
				float busch = 0.5 * trieb + 0.5 * veg_rauschen(vec2(UV.x * 2.1 + UV.y * 1.3, UV.y * 2.9 - UV.x * 0.9) + 31.4);
				hell = mix(0.64, 1.36, smoothstep(0.25, 0.75, oben + (busch - 0.5) * 0.6)) * mix(0.84, 1.16, weit) * mix(0.58, 1.42, smoothstep(0.22, 0.78, busch));
			}
			c = vec4(textureLod(leaf_col, vec3(0.25, 0.33, v_layer), 4.0).rgb * (0.75 + 0.30 * blatt + 0.12 * dicht) * mix(0.90, 1.06, weit), 1.0);
			m = (vec2(veg_rauschen(UV * 13.0 + 11.0), veg_rauschen(UV * 13.0 + 29.0)) * 2.0 - 1.0) * da;
			c.rgb *= koerper_ton * hell;
			r = blatt;
		} else {
			c = texture(leaf_col, vec3(UV, v_layer));
			if (v_kern > 0.5) {
				// Kern der Schnitthecke: geschlossene Lage aus tiefer sitzenden Blättern, zwischen ihnen kaum dunkler, sonst zeichnen sich die Felder als Gitter ab
				c.rgb *= mix(0.88, 1.0, smoothstep(0.15, 0.6, c.a));
			} else {
				if (!IN_SHADOW_PASS && gleich < 0.5) {
					vec2 zelle = UV * blattzahl + COLOR.g * 61.0;
					// Auf schräg gesehenen Karten würde das Korn zu Streifen gestaucht, dort läuft es aus
					float schraeg = abs(dot(normalize(cross(dFdx(VERTEX), dFdy(VERTEX))), VIEW));
					korn = mix(1.0, veg_korn(zelle, max(length(dFdx(zelle)), length(dFdy(zelle)))), korn_staerke * smoothstep(0.30, 0.65, schraeg));
				}
				// Helle Blätter stehen vor, zwischen dunklen bleibt eine Lücke: Der Umriss franst in Blattgröße aus
				if (c.a < 0.5 - (korn - 1.0) * 0.22) {
					discard;
				}
			}
			m = texture(leaf_nrm, vec3(UV, v_layer)).xy * 2.0 - 1.0;
		}
		// Blattnormale auf die weiche Kronennormale setzen; Tangenten aus den Ableitungen
		vec3 dx = dFdx(VERTEX);
		vec3 dy = dFdy(VERTEX);
		if (!IN_SHADOW_PASS) {
			// Karten, die fast von der Kante gesehen werden, ausblenden: sonst stehen lang gezogene Streifen in der Krone
			// Aus der Nähe ist die Karte groß und das Punktmuster stünde als durchscheinendes Tuch im Bild. Dort verschwindet
			// sie Blatt für Blatt: Jede Stelle von Blattgröße hat ihren eigenen Winkel zwischen 9 und 28 Grad. Zur sichtbaren Fläche der
			// Krone tragen so schräge Karten nur ein Zehntel bei
			float edge = abs(dot(normalize(cross(dx, dy)), VIEW));
			float nah = 1.0 - smoothstep(8.0, 16.0, -VERTEX.z);
			float grenze = 0.28;
			if (nah > 0.0 && edge < 0.52) {
				grenze = mix(0.28, 0.15 + 0.32 * veg_rauschen(UV * 26.0 + COLOR.g * 61.0), nah);
			}
			float breit = mix(0.14, 0.025, nah);
			if (v_kern < 0.5 && veg_dither(FRAGCOORD.yx + 11.0, t) > smoothstep(grenze - breit, grenze + breit, edge)) {
				discard;
			}
		}
		vec2 ux = dFdx(UV);
		vec2 uy = dFdy(UV);
		vec3 tx = dx * uy.y - dy * ux.y;
		vec3 ty = dy * ux.x - dx * uy.x;
		float s = 1.0 / max(sqrt(max(dot(tx, tx), dot(ty, ty))), 1e-9);
		float det = sign(ux.x * uy.y - ux.y * uy.x);
		n = normalize(n + (tx * m.x - ty * m.y) * s * det * 0.55);
		vec3 tint = v_tint * mix(vec3(0.90, 0.93, 0.97), vec3(1.11, 1.07, 0.95), r);
		ALBEDO = c.rgb * tint * LAUBART[int(v_layer + 0.5)] * korn * mix(1.0, 0.8, wetness);
		float ao = COLOR.r;
		v_sky = ao;
		v_thin = v_layer > 6.5 && v_layer < 8.5 ? 0.35 : 1.0;      // Nadeln lassen kaum Licht durch
		vec3 amb;
		float sicht;
		veg_sky(n, up, ao, v_thin, amb, sicht);
		AO = sicht;
		AO_LIGHT_AFFECT = 0.3;
		NORMAL = amb;
		vec3 sv = (VIEW_MATRIX * vec4(sonne, 0.0)).xyz;
		float fleck = veg_luecke(v_quer, r + (korn - 1.0) * 1.2, ao, sv, VIEW, 0.0);
		// Der Schatten hat je Bildpunkt nur einen Ort: Am weichen Rand wechselt er im Punktmuster, TAA mittelt es
		if (veg_dither(FRAGCOORD.xy + vec2(23.0, 5.0), t) < fleck) {
			LIGHT_VERTEX = VERTEX + sv * v_weg;
		}
		v_durch = veg_durch(fleck, c.g) * v_thin;
		v_gloss = mix(0.30, 0.6, wetness);
		ROUGHNESS = mix(0.62, 0.48, wetness);
		SPECULAR = mix(veg_glanz(amb, VIEW), 0.13, wetness) * ao;       // nasse Blätter spiegeln einzeln; als Fläche gäbe der graue Himmel einen Schleier
	} else {
		float lay = v_layer - 64.0;
		vec3 c = texture(bark_col, vec3(UV, lay)).rgb * mix(RINDE[int(lay + 0.5)], 0.75, smoothstep(0.1, 0.9, COLOR.g));   // Zweige sind dunkler als die Borke
		vec2 m = texture(bark_nrm, vec3(UV, lay)).xy * 2.0 - 1.0;
		vec3 dx = dFdx(VERTEX);
		vec3 dy = dFdy(VERTEX);
		vec2 ux = dFdx(UV);
		vec2 uy = dFdy(UV);
		vec3 tx = dx * uy.y - dy * ux.y;
		vec3 ty = dy * ux.x - dx * uy.x;
		float s = 1.0 / max(sqrt(max(dot(tx, tx), dot(ty, ty))), 1e-9);
		float det = sign(ux.x * uy.y - ux.y * uy.x);
		n = normalize(n + (tx * m.x - ty * m.y) * s * det * 1.1);
		if (lay > 4.5 && lay < 5.5) {
			// Kiefer: unten graubraune Borke, ab der Stammmitte die dünne fuchsrote Spiegelrinde
			c = mix(c * vec3(0.92, 1.05, 1.15), c * vec3(1.75, 1.22, 0.86), smoothstep(0.28, 0.62, UV2.y));
		}
		// Stammfuß dunkler und leicht grün (Spritzwasser, Algen)
		float foot = 1.0 - smoothstep(0.0, 0.05, UV2.y);
		c *= mix(vec3(1.0), vec3(0.62, 0.68, 0.55), foot);
		ALBEDO = c * mix(1.0, 0.55, wetness);
		v_sky = COLOR.r;
		// Auslenkung im Wind statt Höhe: Sie steigt am Stamm stetig, die untersten Äste haben sie schon ab dem Ansatz
		v_ast = smoothstep(0.008, 0.028, COLOR.a) * (1.0 - smoothstep(0.22, 0.80, COLOR.r));
		// Stamm und starke Äste (G = 0 ab 5,5 cm Halbmesser) nur wenig: Mit dem vollen Wert der Zweige stand der Stamm in der Krone
		// fünfmal so hell da wie darunter
		v_ast *= mix(0.2, 0.8, COLOR.g);
		AO = veg_ao(COLOR.r);
		AO_LIGHT_AFFECT = 0.25;
		// In der Krone kommt das Himmelslicht aus dem Laub ringsum. Ohne die Spiegelung nach oben sähe die Unterseite eines
		// Asts nur den dunklen Boden und stünde schwarz vor den durchscheinenden Blättern
		NORMAL = normalize(n + up * (0.55 + 2.0 * clamp(-dot(n, up), 0.0, 1.0)) * v_ast);
		ROUGHNESS = mix(0.92, 0.5, wetness);
		SPECULAR = 0.25;
		v_thin = -1.0;
		v_gloss = 0.0;
	}
	v_ln = n;
}

void light() {
	if (v_thin < 0.0) {
		DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * 0.31831 * clamp(dot(v_ln, LIGHT), 0.0, 1.0);
		if (LIGHT_IS_DIRECTIONAL) {
			// Durch das Laub gestreutes Licht erreicht nur die Äste in der Krone. Am freien Stamm darunter hellte es die
			// abgewandte Seite mit warmem Sonnenlicht auf, obwohl dort nur der blaue Himmel hinkommt
			veg_scatter(LIGHT_COLOR, v_sky, 0.5 * v_ast, DIFFUSE_LIGHT);
		}
	} else {
		veg_leaf_light_farbe(v_ln, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION, v_gloss, v_durch * veg_trans(LIGHT_IS_DIRECTIONAL), DIFFUSE_LIGHT, SPECULAR_LIGHT);
		if (LIGHT_IS_DIRECTIONAL) {
			veg_scatter(LIGHT_COLOR, v_sky, v_thin, DIFFUSE_LIGHT);
		}
	}
}
