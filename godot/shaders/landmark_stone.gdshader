shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Oberflächen der handmodellierten Wahrzeichen: Elbsandstein mit Quaderfugen, Putz, patiniertes Kupfer, Blech, Schiefer.
// Die Modelle (tools/blender/landmarks/) liefern je Eckpunkt
//   COLOR.r Umgebungsverdeckung, COLOR.g Fugen an/aus, COLOR.b Alter/Patina, COLOR.a gebackene Anstrahlung bei Nacht
//   UV in Metern (u entlang der Wand, v nach oben).
// Elbsandstein bildet an beregneten Flächen eine fast schwarze Kruste, geschützte Flächen bleiben warm graubraun, ausgetauschte
// Steine sind hell. Dieses Nebeneinander macht die Dresdner Altstadt aus, deshalb drei Farben statt einer getönten Textur.

global uniform float wetness;
global uniform float night;

uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D fleck_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;     // Flecken (Betonstruktur)
uniform sampler2D korn_tex : filter_linear_mipmap_anisotropic, repeat_enable;                    // Normalen (nur XY, BC5)
uniform vec3 c_hell = vec3(0.60, 0.51, 0.385);        // Austauschstein, geschützte Fläche (linear)
uniform vec3 c_mittel = vec3(0.40, 0.338, 0.258);
uniform vec3 c_dunkel = vec3(0.125, 0.114, 0.100);    // Kruste
uniform vec3 c_schwarz = vec3(0.026, 0.027, 0.030);   // fast schwarze Kruste der ältesten Steine, derselbe Wert wie an den Kirchen
uniform float schwarz = 0.0;                          // Anteil dieser Kruste an den dunkelsten Stellen
uniform vec2 quader = vec2(1.15, 0.46);               // Steinlänge, Schichthöhe in Metern
uniform float fuge = 0.007;                           // halbe Fugenbreite in Metern, 0 = keine
uniform float fugen_hell = 0.0;                      // > 0: heller Mörtel auf dunklem Stein (1 = voll), sonst dunkeln Fugen ab
uniform vec3 fugen_farbe = vec3(0.42, 0.375, 0.30);   // Mörtelfarbe dazu (linear)
uniform float bosse = 0.0;                            // > 0: Bossenquader mit so breiter Rundung zur Fuge (Meter), bis 4 mm glatter Klinker
uniform float neu = 0.06;                             // Anteil heller Austauschsteine
uniform float alt = 0.0;                              // Anteil schwarzer Altsteine in neuem Mauerwerk (Frauenkirche)
uniform float jung = 0.24;                            // zieht vom Alter ab: hellt das ganze Bauwerk auf
uniform float ton = 0.20;                             // Streuung von Stein zu Stein
uniform float streu = 0.0;                            // Helligkeit und Farbton von Stein zu Stein, unabhängig vom Alter
uniform float unruhe = 0.0;                           // > 0: Bruchstein, Lager wellig und verschieden hoch (Ausschlag in Metern)
uniform float wolken = 1.0;                           // Stärke der meterbreiten Altersflecken
uniform float fahnen = 0.30;                          // Stärke der dunklen Ablauffahnen auf steilen Flächen
uniform float kipp = 0.0;                             // Quader sitzen leicht verkippt, Streiflicht trifft jeden etwas anders
uniform float ruhe = 0.0;                            // > 0: Fasen verlieren sich, wenn eine Schicht nur noch wenige Pixel hat (gegen Moiré auf Ziegeln)
uniform vec2 band = vec2(0.0);                        // > 0: farbige Bänder, Abstand und Breite in Metern (Yenidze)
uniform vec3 band_farbe = vec3(0.50, 0.255, 0.185);
uniform float schar = 1.0;                            // Stärke der Scharrierung auf glatten Quadern
uniform float ziegel = 0.0;                           // > 0: Biberschwanzdeckung mit so hohen sichtbaren Reihen (Meter), Breite in quader.x
uniform float falz = 0.0;                             // > 0: Stehfalze im Abstand falz (Blechdächer)
uniform float rau = 0.88;
uniform float metall = 0.0;
uniform float korn = 0.55;
uniform bool figur = false;                           // Figur aus der Bibliothek: fig_tex gilt (tools/blender/landmarks/figurstufen.py)
uniform sampler2D fig_tex : filter_linear_mipmap_anisotropic;      // RGB Normale im Raum der Figur, A Verschattung der Falten
// Abgenommen am 24.12.2026 an den Nachtbildern von Oper, Theaterplatz, Hofkirche und Georgentor, im laufenden Spiel ausgelesen:
// flut 1.0, flut_kraft 0.013, flut_farbe (1.0, 0.69, 0.39). Wer hier dreht, ändert alle diese Bilder
uniform float flut = 0.0;                             // Anstrahlung 0..1 (Landmarks.set_night)
uniform vec3 flut_farbe : source_color = vec3(1.0, 0.69, 0.39);      // rund 2850 K
uniform float flut_kraft = 0.013;

varying vec3 wpos;
varying vec3 wnorm;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

// Muster einer ebenen Projektion: m = Wolken, Flecken, Kornfarbe, Fahnen; d.xy = Kornnormale, d.w = Feinkorn für die Nähe.
// Ableitungen kommen aus der Weltlage, weil p an den Richtungsgrenzen springt und sonst helle Pixelsäume entstünden
void muster(vec2 p, vec2 gx, vec2 gy, vec2 vers, float nahk, out vec4 m, out vec4 d) {
	vec2 s1 = vec2(0.021, 0.026);
	vec2 s4 = vec2(0.19, 0.012);
	m.x = textureGrad(noise_tex, p * s1 + vers, gx * s1, gy * s1).r;
	m.y = textureGrad(noise_tex, p * 0.11 + 0.37, gx * 0.11, gy * 0.11).r;
	m.z = textureGrad(fleck_tex, p * 0.27, gx * 0.27, gy * 0.27).g;
	m.w = textureGrad(noise_tex, p * s4 + vec2(0.0, 0.21), gx * s4, gy * s4).r;
	d = vec4(textureGrad(korn_tex, p * 0.55, gx * 0.55, gy * 0.55).xy * 2.0 - 1.0, 0.0, 0.16);
	if (nahk > 0.0) {
		vec2 f = textureGrad(korn_tex, p * 2.3 + 0.41, gx * 2.3, gy * 2.3).xy * 2.0 - 1.0;
		d.xy += f * 0.8 * nahk;
		d.w = mix(0.16, textureGrad(fleck_tex, p * 1.7 + 0.13, gx * 1.7, gy * 1.7).g, nahk);
	}
}

void muster_seite(float k, vec3 w, vec3 wx, vec3 wy, float nahk, out vec4 m, out vec4 d) {
	float a = k / 1.2732395;
	vec3 t = vec3(-sin(a), 0.0, cos(a));
	vec2 p = vec2(dot(w, t) + mod(k + 8.0, 8.0) * 2.9, w.y);
	muster(p, vec2(dot(wx, t), wx.y), vec2(dot(wy, t), wy.y), w.zx * 0.004, nahk, m, d);
	d.xyz = t * d.x + vec3(0.0, d.y, 0.0);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(wnorm);
	vec3 ng = n;                                       // Richtung des Netzes: Sie wählt die Projektion, Falten ließen das Muster springen
	float falten = 1.0;
	if (figur) {
		vec4 q = texture(fig_tex, UV);
		n = normalize(mat3(MODEL_MATRIX) * (q.xyz * 2.0 - 1.0));
		falten = q.w;
	}
	if (!FRONT_FACING) {
		n = -n;
		ng = -ng;
	}
	vec3 vpos = wpos - CAMERA_POSITION_WORLD;
	float dist = length(vpos);
	float ao = COLOR.r * mix(1.0, falten, 0.8);
	float mitfuge = COLOR.g;
	float alter = COLOR.b;
	vec3 an = abs(n);
	// Projektion in Weltkoordinaten: Wände seitlich, waagerechte Flächen von oben
	vec3 wdx = dFdx(wpos);
	vec3 wdy = dFdy(wpos);
	float nahk = 1.0 - smoothstep(5.0, 22.0, dist);
	vec4 m;
	vec4 dn;
	if (abs(ng.y) < 0.72) {
		// auf acht Richtungen gerastet, damit runde Säulen und Figuren keine verzerrte Textur bekommen. An den Grenzen der
		// Richtungen wird überblendet, sonst laufen aus der Nähe senkrechte Nähte über jede Säule
		vec2 h = normalize(ng.xz + vec2(0.0001));
		float q = atan(h.y, h.x) * 1.2732395;
		float k = floor(q + 0.5);
		float r = q - k;
		muster_seite(k, wpos, wdx, wdy, nahk, m, dn);
		float misch = smoothstep(0.30, 0.5, abs(r)) * 0.5;
		if (misch > 0.001) {
			vec4 m2;
			vec4 dn2;
			muster_seite(k + (r > 0.0 ? 1.0 : -1.0), wpos, wdx, wdy, nahk, m2, dn2);
			m = mix(m, m2, misch);
			dn = mix(dn, dn2, misch);
		}
	} else {
		muster(wpos.xz, wdx.xz, wdy.xz, wpos.zx * 0.004, nahk, m, dn);
		dn.xyz = vec3(dn.x, 0.0, dn.y);
	}
	float g1 = m.x;                                    // große Wolken, ein bis drei Meter
	float g2 = m.y;
	float fl = m.z;
	float fahne = m.w;                                 // senkrechte Ablauffahnen
	float fein = dn.w;
	float steil = 1.0 - smoothstep(0.35, 0.75, an.y);

	// Quader mit wechselnder Steinlänge je Schicht
	float stein = 0.5;
	float frisch = 0.0;
	float krust = 0.0;
	float linie = 0.0;
	vec2 hang = vec2(0.0);
	float hieb_f = 0.0;
	float ocker = 0.0;
	vec3 eigen = vec3(1.0);                            // eigene Farbe des Steins
	vec2 fw = fwidth(UV);
	if (fuge > 0.0 && mitfuge > 0.01) {
		vec2 lage = UV;
		if (unruhe > 0.0) {
			vec2 wl = textureGrad(noise_tex, UV * vec2(0.23, 0.61), dFdx(UV) * vec2(0.23, 0.61), dFdy(UV) * vec2(0.23, 0.61)).rg - 0.5;
			vec2 wk = textureGrad(noise_tex, UV * vec2(1.3, 1.9) + 0.31, dFdx(UV) * vec2(1.3, 1.9), dFdy(UV) * vec2(1.3, 1.9)).rg - 0.5;
			lage += (wl * vec2(1.0, 2.2) + wk * vec2(1.2, 0.7)) * unruhe;
		}
		float row = floor(lage.y / quader.y);
		float hr = hash21(vec2(row, 7.0));
		float lang = quader.x * (0.75 + 0.55 * hr);
		float u = lage.x / lang + hash21(vec2(row, 3.0)) * 7.0;
		vec2 cell = vec2(floor(u), row);
		vec2 f = vec2(fract(u) * lang, fract(lage.y / quader.y) * quader.y);
		vec2 rest = vec2(lang, quader.y) - f;
		vec2 e = min(f, rest);
		// abgestoßene Kanten: die Fuge wirkt aus der Nähe unregelmäßig breit
		e -= vec2(0.011) * nahk * clamp((fein - 0.17) * 7.0, 0.0, 1.0) * step(0.0001, kipp);
		vec2 px = max(fw, vec2(0.0005));
		// Fuge pixelgenau mitteln: schmaler als ein Pixel wird sie blasser statt zu flimmern
		vec2 breit = max(vec2(fuge), px * 0.7);
		vec2 k = (vec2(1.0) - smoothstep(breit * 0.6, breit * 1.4, e)) * (vec2(fuge) / breit);
		linie = max(k.x, k.y) * mitfuge;
		float weit = bosse > 0.0 ? 5.0 : 1.0;
		// Verblendklinker und Bretter (Rundung bis 4 mm) sind glatt: ohne Hiebspuren und mit schmaler Kante, sonst wirken sie im
		// Streiflicht wie Bruchstein
		float roh = smoothstep(0.004, 0.006, bosse);
		float nah = (1.0 - smoothstep(14.0 * weit, 45.0 * weit, dist)) * mitfuge;
		// Anteil, zu dem das Fugennetz im Bild noch aufgelöst ist: ab acht Pixeln je Schicht ganz, unter drei gar nicht mehr
		float klar = ruhe > 0.0 ? 1.0 - ruhe * smoothstep(0.12, 0.34, max(px.x / lang, px.y / quader.y)) : 1.0;
		nah *= klar;
		vec2 fase = (vec2(1.0) - smoothstep(vec2(fuge), vec2(fuge + max(bosse > 0.0 ? mix(0.005, 0.014, roh) : 0.014, bosse)), e)) * nah;
		hang = fase * mix(vec2(-1.0), vec2(1.0), step(rest, f)) * (bosse > 0.0 ? mix(0.30, 1.15, roh) : 0.42);
		if (bosse > 0.0) {
			// roh behauener Spiegel: Buckel im Stein, Schatten sammelt sich in der tiefen Fuge
			// zwei Größen von Hiebspuren, die Sprünge zwischen den Steinen verdeckt die tiefe Fuge
			vec2 vs = vec2(hash21(cell), hash21(cell + 5.1)) * 3.1;
			vec2 b = textureGrad(noise_tex, UV * vec2(0.55, 0.7) + vs, dFdx(UV) * 0.6, dFdy(UV) * 0.6).rg - 0.5;
			vec2 b2 = textureGrad(noise_tex, UV * vec2(2.1, 2.7) + vs, dFdx(UV) * 2.4, dFdy(UV) * 2.4).rg - 0.5;
			hang += (b * 0.35 + b2 * 0.45) * mix(0.10, 1.0, roh) * nah * (1.0 - max(fase.x, fase.y));
			linie = max(linie, max(fase.x, fase.y) * mix(0.20, 0.45, roh) * mitfuge * (1.0 - smoothstep(0.12, 0.3, px.y)));
			// unaufgelöst bleibt der Mittelwert der dunklen Fasen, sonst hellte die Wand mit dem Abstand auf
			linie = mix(clamp((2.0 * fuge + bosse) * (1.0 / lang + 1.0 / quader.y) * mix(0.20, 0.45, roh), 0.0, 0.45) * mitfuge * (1.0 - smoothstep(14.0 * weit, 45.0 * weit, dist)), linie, klar);
		}
		if (bosse <= 0.0 && nahk > 0.0) {
			// Scharrierung: feine Hiebreihen des Steinmetzen, je Stein etwas anders geneigt, an verwitterten Stellen verloren.
			// Ein Teil der Steine ist mit dem Breiteisen grob überarbeitet, ein Teil glatt geschliffen oder abgewittert
			float art = hash21(cell + 31.3);
			float grob = step(0.62, art) * step(art, 0.82);
			float neig = (hash21(cell + 9.7) - 0.5) * mix(0.7, 2.2, grob);
			float hieb = mix(0.011 + 0.006 * hash21(cell + 2.9), 0.034, grob);
			float tiefe = kipp > 0.0 ? (art > 0.82 ? 0.12 : 0.65 + 0.7 * hash21(cell + 13.1)) : 1.0;
			float bild = max(px.x, px.y) / hieb;
			float welle = sin((UV.x + UV.y * neig) / hieb * 6.2831853 + g2 * 9.0);
			float st = nahk * (1.0 - smoothstep(0.18, 0.42, bild)) * smoothstep(0.62, 0.40, g2) * mitfuge * schar * tiefe * (1.0 - max(fase.x, fase.y));
			hang.x += welle * 0.22 * st;
			hieb_f = welle * 0.045 * st;
		}
		// Eisenbänder und Schichtung im Sandstein, je Stein versetzt
		ocker = smoothstep(0.52, 0.78, textureGrad(noise_tex, UV * vec2(0.16, 0.9) + hash21(cell + 23.0) * 5.0, dFdx(UV) * 0.5, dFdy(UV) * 0.5).r) * mitfuge;
		float sicht = 1.0 - smoothstep(0.25, 0.8, max(px.x / lang, px.y / quader.y));
		stein = mix(0.5, hash21(cell), sicht);
		frisch = step(1.0 - neu, hash21(cell + 17.3)) * sicht * mitfuge;
		if (streu > 0.0) {
			float hs = hash21(cell + 53.9) + hash21(cell + 3.7) - 1.0;                   // Dreiecksverteilung, Ausreißer bleiben selten
			float ts = hash21(cell + 71.2) - 0.5;
			eigen += (vec3(hs) + vec3(0.35, 0.0, -0.75) * ts) * streu * sicht * mitfuge;
			// Schmutz sammelt sich entlang der Fugen, nach unten hin breiter
			float saum = smoothstep(0.07, 0.0, min(e.x, min(rest.y, f.y * 0.55))) * (0.4 + 0.6 * smoothstep(0.35, 0.65, g2));
			eigen *= 1.0 - 0.16 * saum * mitfuge * (1.0 - smoothstep(12.0, 40.0, dist));
		}
		hang += (vec2(hash21(cell + 61.0), hash21(cell + 67.0)) - 0.5) * kipp * 2.0 * sicht * mitfuge * (1.0 - smoothstep(60.0, 160.0, dist));
		// Altsteine sitzen in Nestern und dort dichter, wo das Modell mehr Alter trägt; aus der Ferne bleibt ihr Mittelwert
		// je Stein nur ein Wert, sonst wechselt die Farbe mitten im Stein
		vec2 mitte = (vec2(cell.x + 0.5, cell.y + 0.5) - vec2(hash21(vec2(row, 3.0)) * 7.0, 0.0)) * vec2(lang, quader.y);
		float gz = textureLod(noise_tex, mitte * 0.11 + 0.37, 0.0).r;
		float anteil = clamp(alt * (0.25 + 3.0 * alter) * smoothstep(0.30, 0.68, gz), 0.0, 0.9);
		krust = mix(anteil, step(1.0 - anteil, hash21(cell + 41.7)), sicht) * mitfuge * step(0.0001, alt);
	}
	if (ziegel > 0.0 && mitfuge > 0.01) {
		// UV.y läuft die Dachneigung hinauf. Jede Reihe endet unten in Segmentbögen und liegt auf der Reihe darunter, darum gehört
		// ein Punkt unter dem Bogen schon zum tieferen Ziegel und liegt dort im Schatten der Kante
		vec2 px = max(fw, vec2(0.0005));
		float row = floor(UV.y / ziegel);
		float y = UV.y - row * ziegel;
		float u = UV.x / quader.x + 0.5 * mod(row, 2.0);
		float q = fract(u) - 0.5;
		if (y < 0.12 * q * q) {
			row -= 1.0;
			y += ziegel;
			u = UV.x / quader.x + 0.5 * mod(row, 2.0);
			q = fract(u) - 0.5;
		}
		vec2 cell = vec2(floor(u), row);
		float qo = fract(u + 0.5) - 0.5;
		float bis = ziegel + 0.12 * qo * qo - y;       // Abstand zur Unterkante der Reihe darüber
		// Schattenfuge pixelgenau mitteln: Aus der Ferne bleiben die Reihen als blasser werdende Linien stehen
		float br = max(0.017, px.y * 0.9);
		float kante = (1.0 - smoothstep(br * 0.45, br * 1.35, bis)) * (0.017 / br);
		float bs = max(0.0025, px.x * 0.7);
		float stoss = (1.0 - smoothstep(bs * 0.5, bs * 1.5, (0.5 - abs(q)) * quader.x)) * (0.0025 / bs);
		linie = clamp(max(kante * 1.35, stoss * 0.9), 0.0, 1.35) * mitfuge;
		float nah = (1.0 - smoothstep(20.0, 60.0, dist)) * mitfuge;
		hang.y = -0.75 * (1.0 - smoothstep(0.003, 0.016, y - 0.12 * q * q)) * nah;       // gerundete Unterkante fängt Licht
		hang.x = q * 0.10 * nah;                       // Ziegel sind leicht gewölbt
		float sicht = 1.0 - smoothstep(0.25, 0.8, max(px.x / quader.x, px.y / ziegel));
		stein = mix(0.5, hash21(cell), sicht);
		float hs = hash21(cell + 53.9) + hash21(cell + 3.7) - 1.0;
		float ts = hash21(cell + 71.2) - 0.5;
		eigen += (vec3(hs) + vec3(0.25, 0.0, -0.30) * ts) * streu * sicht;
		// Moos und Staub sitzen oben unter der Kante der nächsten Reihe
		eigen *= 1.0 - 0.18 * smoothstep(0.07, 0.0, bis) * sicht;
		hang += (vec2(hash21(cell + 61.0), hash21(cell + 67.0)) - 0.5) * kipp * 2.0 * sicht;
	}
	if (falz > 0.0) {
		float q = abs(fract(UV.x / falz) - 0.5) * falz;
		float br = max(0.018, fw.x * 0.8);
		float k = (1.0 - smoothstep(br * 0.5, br * 1.5, q)) * (0.018 / br);
		linie = k * 0.75;
		hang.x = (fract(UV.x / falz) - 0.5 > 0.0 ? 1.0 : -1.0) * k * 1.2;
		stein = hash21(vec2(floor(UV.x / falz + 0.5), floor(UV.y / 3.1)));
	}

	// Patina: beregnete, vorspringende und oben liegende Flächen dunkel, geschützte Flächen heller
	float pat = alter - jung + ((g1 - 0.5) * 1.05 + (g2 - 0.5) * 0.42) * wolken + (fl - 0.16) * 0.8;
	pat += (stein - 0.5) * ton * 2.0;
	pat += smoothstep(0.50, 0.72, fahne) * fahnen * steil;
	pat += smoothstep(0.2, 0.8, n.y) * 0.22;
	pat -= (1.0 - ao) * 0.22;
	if (figur) {
		// Bildwerke im Freien: Was nach oben und zur Regenseite (West) zeigt, trägt die schwarze Kruste, unter Armen, Bart und Helm
		// bleibt der Stein hell und warm. So zeigen es die Fotos der Krieger am Georgentor
		float oben = smoothstep(-0.10, 0.80, n.y);
		float regen = dot(normalize(ng.xz + vec2(0.0001)), vec2(-0.93, 0.36));
		pat += oben * (0.22 + 0.40 * g2) + regen * 0.09 * steil - 0.07;
	}
	pat = mix(pat, pat * 0.30 - 0.05, frisch);
	pat = clamp(mix(pat, 0.78 + 0.22 * stein, krust), 0.0, 1.0);
	vec3 col = pat < 0.5 ? mix(c_hell, c_mittel, pat * 2.0) : mix(c_mittel, c_dunkel, pat * 2.0 - 1.0);
	col = mix(col, c_schwarz, schwarz * smoothstep(0.80, 1.0, pat));
	col *= eigen;
	col *= 0.86 + 0.9 * fl;                            // Kornstruktur
	col *= mix(1.0, 0.78 + 1.37 * fein, min(korn * 1.8, 1.0)) + hieb_f;
	if (nahk > 0.0 && korn > 0.4) {
		// aus der Nähe offenporig: einzelne Körner heller, Poren und Bröckellöcher dunkel, sonst wirkt der Stein wie glatter Putz
		col *= 1.0 + clamp((fein - 0.11) * 7.0, -0.30, 0.22) * nahk;
		if (!figur) {
			vec2 pg = vec2(4.3, 3.7);
			float po = textureGrad(fleck_tex, UV * pg + 0.2, dFdx(UV) * pg, dFdy(UV) * pg).g;
			col *= 1.0 - 0.42 * smoothstep(0.100, 0.082, po) * nahk * (0.5 + 0.5 * smoothstep(0.38, 0.62, g2));
		}
	}
	col *= mix(vec3(1.0), vec3(1.06, 0.95, 0.78), ocker * 0.6 * (1.0 - pat));
	if (band.x > 0.0) {
		// Kante auf Pixelbreite geglättet, aus der Ferne bleibt der Mittelwert
		float b = abs(fract(UV.y / band.x) - 0.5) * band.x;
		float s = max(fw.y, 0.004);
		float an_b = mix(1.0 - smoothstep(band.y * 0.5 - s, band.y * 0.5 + s, b), band.y / band.x, smoothstep(0.25, 0.7, s / band.x));
		col = mix(col, band_farbe * (col.g / max(c_hell.g, 0.01)), an_b * mitfuge);
	}
	col = mix(col * mix(1.0, 0.42, linie), fugen_farbe * (0.80 + 0.9 * fl), linie * fugen_hell * (0.45 + 0.55 * smoothstep(0.34, 0.60, g2)));
	col *= mix(0.72, 1.0, smoothstep(0.05, 0.75, ao)); // Ruß in Ecken und Unterschneidungen
	if (figur) {
		// Staub und Ruß sitzen in den Falten, die Grate sind abgewittert und heller
		col *= mix(0.46, 1.10, smoothstep(0.15, 0.95, falten));
	}
	ALBEDO = col * mix(1.0, 0.70, wetness);
	ROUGHNESS = clamp((rau - 0.10 * (1.0 - pat)) * mix(1.0, 0.58, wetness * (0.5 + 0.5 * steil)), 0.12, 1.0);
	METALLIC = metall;
	SPECULAR = 0.35;
	if (figur && metall < 0.05) {
		// offenporiger Sandstein ohne Glanz, sonst wirken Körper und Tuch poliert
		ROUGHNESS = mix(1.0, 0.62, wetness * (0.5 + 0.5 * steil));
		SPECULAR = mix(0.12, 0.35, wetness);
	}
	AO = mix(1.0, ao, 0.65);
	AO_LIGHT_AFFECT = 0.12;

	// Oberflächenkorn und Fugenfasen im Weltraum (die Modelle tragen keine Tangenten)
	float kn = korn * (1.0 - smoothstep(25.0, 90.0, dist));
	vec3 wn = n + dn.xyz * kn * (figur && metall < 0.05 ? 1.5 : 1.0);
	if (linie > 0.0 || dot(hang, hang) > 0.0000001) {
		// Richtungen von u und v aus den Bildschirmableitungen
		vec3 dpx = dFdx(wpos);
		vec3 dpy = dFdy(wpos);
		vec2 dux = dFdx(UV);
		vec2 duy = dFdy(UV);
		vec3 cx = cross(dpy, n);
		vec3 cy = cross(n, dpx);
		vec3 tu = cx * dux.x + cy * duy.x;
		vec3 tv = cx * dux.y + cy * duy.y;
		float im = inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-20));
		wn += (tu * hang.x + tv * hang.y) * im;
	}
	wn = normalize(wn);
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);

	// Anstrahlung von unten: gebackener Verlauf mit Schatten, Fugen und Korn wirken über die gestörte Normale mit
	if (flut > 0.001) {
		vec3 l = normalize(vec3(n.x, 0.0, n.z) * 0.55 + vec3(0.0, -0.85, 0.0) + n * 0.45);
		float rel = clamp(max(dot(wn, l), 0.0) / max(dot(n, l), 0.25), 0.25, 1.8);
		// In der Farbe liegt die Wurzel von 1 - exp(-1,6 x), x = 1 ist die hellste Zone am Boden. Zurückgerechnet fällt das Licht
		// nach oben und in den Nischen so ab wie gebacken, gestaucht leuchtete die Wand gleichmäßig bis unters Dach
		float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
		EMISSION = col * flut_farbe * (e * rel * flut * flut_kraft * 14.0);
	}
}
