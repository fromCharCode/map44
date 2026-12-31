shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Fensterscheiben der modellierten Altstadtbauten. Rahmen und Sprossen sind Geometrie, hier entstehen nur Spiegelung,
// Vorhänge und der Raum dahinter. Jede Scheibe trägt ihre Maße (tools/blender/altstadt/stadtlib.py, Geo.between):
//   UV.x ab Fenstermitte + 64 x Kennung, UV.y ab Unterkante + 64 x Raumart, COLOR.g = Breite / 8 m, COLOR.b = Höhe / 12 m
// Raumbilder und Leuchtdichten wie in facade.gdshader, damit Ständehaus und Nachbarhäuser abends zusammenpassen.

global uniform float night;
global uniform float lit_frac;
global uniform float wetness;

uniform sampler2DArray room_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float belegt = 1.0;                           // Anteil der Räume, in denen abends noch Licht brennt, je Bauwerk

varying flat float v_id;
varying flat float v_art;
varying flat vec2 v_gr;                               // Breite, Höhe in Metern
varying vec2 v_p;
varying vec3 v_w;
varying vec3 v_n;

float hash11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

float hash21(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void vertex() {
	v_id = floor(UV.x / 64.0 + 0.5);
	v_art = floor(UV.y / 64.0 + 0.01);
	v_p = UV - vec2(v_id, v_art) * 64.0;
	v_gr = vec2(COLOR.g * 8.0, COLOR.b * 12.0);
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(v_n);
	vec3 rdw = normalize(v_w - CAMERA_POSITION_WORLD);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	// Blick im Fenstersystem: x nach rechts, y nach oben, z in den Raum
	vec3 rd = vec3(dot(rdw, t), rdw.y, max(-dot(rdw, n), 0.02));
	bool ohne = v_gr.x < 0.05;                         // Ochsenaugen: nur dunkles Glas
	vec2 gr = max(v_gr, vec2(0.3));
	vec2 fwv = fwidth(v_p);
	float fw = max(max(fwv.x, fwv.y), 0.0004);

	// vier Scheiben im Kreuzstock, jede sitzt minimal schief, altes Glas zieht Schlieren
	vec2 pane = vec2(step(0.0, v_p.x), step(gr.y * 0.5, v_p.y));
	vec2 pid = vec2(v_id * 7.0 + pane.x * 3.0, v_art * 5.0 + pane.y + v_id);
	vec2 tilt = (vec2(hash21(pid), hash21(pid.yx + 3.7)) - 0.5) * 0.026;
	vec2 wv = v_p * vec2(2.3, 1.7) + pid * 1.37;
	tilt += vec2(sin(wv.y * 1.9 + 1.7 * sin(wv.x * 1.1)) + 0.5 * sin(wv.x * 3.7 + wv.y), sin(wv.x * 1.6 + 1.3 * sin(wv.y * 1.3)) + 0.5 * sin(wv.y * 3.1 - wv.x)) * 0.0045;

	// Raum hinter der Scheibe, Brüstung rund 80 cm
	float id = hash11(v_id * 3.7 + 1.3);
	bool saal = v_art > 0.5 && v_art < 1.5;
	bool dunkel = v_art > 1.5 && v_art < 2.5;
	bool halle = v_art > 5.5;
	vec3 rs = saal ? vec3(9.0, gr.y + 2.2, 9.0) : vec3(max(gr.x + 2.3, 3.6), max(gr.y + 1.25, 3.2), mix(4.4, 6.0, hash11(id * 91.0)));
	float seit = saal ? (id - 0.5) * 3.0 : (id - 0.5) * 1.1;
	vec3 o = vec3((v_p.x + rs.x * 0.5 + seit) / rs.x, (v_p.y + 0.80) / rs.y, 0.0);
	vec3 dirr = rd / rs;
	vec3 tb = vec3(((dirr.x > 0.0 ? 1.0 : 0.0) - o.x) / (abs(dirr.x) < 1e-4 ? 1e-4 : dirr.x), ((dirr.y > 0.0 ? 1.0 : 0.0) - o.y) / (abs(dirr.y) < 1e-4 ? 1e-4 : dirr.y), 1.0 / dirr.z);
	vec3 hp = o + dirr * max(min(tb.z, min(tb.x, tb.y)), 0.0);
	float dz = clamp(hp.z, 0.0, 1.0);
	vec2 ruv = vec2(0.5) + (clamp(hp.xy, 0.0, 1.0) - 0.5) / (1.0 + dz);
	if (id > 0.5) {
		ruv.x = 1.0 - ruv.x;
	}
	float wahl = hash11(id * 57.0);
	float ri = 9.0 + floor(wahl * 3.999);                 // Büro
	if (v_art < 0.5 && wahl > 0.8) { ri = 8.0; }
	if (saal) { ri = 23.0; }
	else if (v_art > 4.5) { ri = 23.0; }
	else if (v_art > 3.5) { ri = wahl < 0.6 ? 18.0 : 21.0; }
	else if (v_art > 2.5) { ri = floor(wahl * 5.999); }
	else if (dunkel) { ri = 22.0; }
	float lod = log2(max(fw * 768.0 / rs.x, 1.0));
	vec3 room = textureLod(room_tex, vec3(ruv.x, 1.0 - ruv.y, ri), lod).rgb;

	// Vorhänge 7 cm hinter dem Glas
	vec2 cq = v_p + rd.xy * (0.09 / rd.z);
	vec2 cr = vec2(cq.x / gr.x + 0.5, cq.y / gr.y);
	float ck = hash11(id * 31.0 + 0.7);
	float cloth = 0.0;
	float sheer = 0.0;
	vec3 cloth_c = vec3(0.60, 0.585, 0.55);
	float fold = 0.80 + 0.20 * sin(cq.x * 46.0 + 3.0 * sin(cq.x * 9.0 + id * 20.0)) * (1.0 - smoothstep(0.01, 0.05, fw));
	if (saal) {
		float wd = 0.13 + 0.05 * id;
		cloth = 1.0 - step(wd, cr.x) * step(cr.x, 1.0 - wd);
		cloth_c = vec3(0.30, 0.22, 0.13);
	} else if (!dunkel && !ohne && !halle) {
		if (ck < 0.24) {                                   // Rollo, verschieden weit unten
			cloth = step(1.0 - hash11(ck * 71.0) * 0.75, cr.y);
			fold = 1.0;
			sheer = 0.10;
		} else if (ck < 0.40) {                            // Store
			cloth = 1.0;
			sheer = 0.42;
		} else if (ck < 0.62 || v_art > 2.5) {
			float wd = mix(0.12, 0.26, hash11(ck * 21.0));
			cloth = 1.0 - step(wd, cr.x) * step(cr.x, 1.0 - wd);
			cloth_c = ck < 0.52 ? vec3(0.50, 0.46, 0.38) : vec3(0.36, 0.36, 0.33);
		}
	}

	// abends brennt nur in einem Teil der Räume Licht
	float lp = hash11(id * 113.0 + 5.1);
	float anteil = lit_frac * belegt * (v_art < 0.5 ? 0.45 : (saal ? 0.5 : (dunkel ? 0.05 : 1.0)));
	float on = ohne ? 0.0 : step(1.0 - anteil, lp);
	float br = mix(0.35, 1.25, pow(hash11(lp * 191.0), 1.6));
	float wh = hash11(lp * 77.0);
	vec3 lamp = v_art < 0.5 ? vec3(0.80, 0.72, 0.60) : (wh < 0.7 ? vec3(1.0, 0.68, 0.38) : vec3(1.0, 0.80, 0.56));
	float day = 1.0 - night;
	float fres = 0.10 + 0.90 * pow(max(1.0 - clamp(rd.z, 0.0, 1.0), 0.0), 5.0);
	float through = 0.84 * (1.0 - fres);
	vec3 hinten = room * (mix(0.16, 0.030, sqrt(dz)) * day + lamp * on * br * night * 2.0) * through;
	vec3 stoff = cloth_c * fold * lamp * on * br * night * mix(0.32, 0.66, sheer * 2.0) * through;
	if (ohne) {
		hinten = vec3(0.004) * day;
	}
	if (halle) {
		// durchgehende Halle hinter einer Glaswand: Die Scheiben teilen sich einen Raum, UV.x läuft deshalb über die ganze Wand weiter.
		// Eigene Räume je Scheibe sähen hier wie eine Reihe schmaler Zellen aus
		float hoch = gr.y;
		float tw = 9.0 / rd.z;
		float tu = rd.y < -0.0001 ? -v_p.y / rd.y : 1e5;
		float to = rd.y > 0.0001 ? (hoch - v_p.y) / rd.y : 1e5;
		float ts = 3.2 / rd.z;
		float tt = min(tw, min(tu, to));
		vec2 hq = vec2(UV.x, v_p.y) + rd.xy * tt;
		float hz = rd.z * tt;
		float feld = floor(hq.x / 5.06);
		float hw = hash11(feld + 11.0);
		vec3 hc = hw < 0.45 ? vec3(0.46, 0.45, 0.42) : (hw < 0.7 ? vec3(0.20, 0.095, 0.060) : vec3(0.10, 0.13, 0.13));
		// Türen und Fugen der Rückwand, in der Ferne zum Mittelwert ausgeblendet
		vec2 tq = vec2(fract(hq.x / 5.06) * 5.06 - 2.53, hq.y);
		float tuer = step(abs(tq.x), 0.95) * step(tq.y, 2.3) * step(0.35, fract(hw * 7.0));
		hc = mix(hc, vec3(0.055, 0.050, 0.046), tuer * (1.0 - smoothstep(0.10, 0.40, fw)));
		float leucht = 0.0;
		if (tu <= min(tw, to)) {
			hc = vec3(0.200, 0.190, 0.175);
		} else if (to <= tw) {
			hc = vec3(0.50, 0.49, 0.46);
			vec2 lq = abs(fract(vec2(hq.x / 2.53, hz / 2.4)) - 0.5) * 2.45;
			leucht = mix(1.0 - smoothstep(0.08, 0.12, length(lq)), 0.006, smoothstep(0.03, 0.16, fw));
		}
		if (ts < tt) {
			float sx = (fract((UV.x + rd.x * ts) / 7.6) - 0.5) * 7.6;
			float sk = 1.0 - smoothstep(0.24, 0.27, abs(sx));
			hc = mix(hc, vec3(0.26, 0.25, 0.245) * (0.75 + 0.9 * sx * sign(rd.x)), sk);
			hz = mix(hz, 3.2, sk);
			leucht *= 1.0 - sk;
		}
		float brennt = step(1.0 - lit_frac * belegt, hash11(floor(UV.x / 15.2) * 3.1 + 0.4));
		vec3 warm = vec3(1.0, 0.80, 0.58);
		hinten = (hc * (mix(0.22, 0.035, sqrt(clamp(hz / 9.0, 0.0, 1.0))) * day + warm * brennt * night * 0.62) + warm * leucht * brennt * (1.6 * night + 0.25 * day)) * through;
	}
	// Staub und Regenspuren unten an der Scheibe
	float staub = 0.012 + 0.03 * smoothstep(0.35, 0.0, v_p.y) * (ohne ? 0.0 : 1.0);
	ALBEDO = mix(vec3(0.008), cloth_c * fold * through * 0.5 * (1.0 - sheer * 0.7), cloth) + staub * vec3(0.5, 0.45, 0.38);
	EMISSION = mix(hinten, hinten * sheer + stoff, cloth);
	ROUGHNESS = mix(0.05, 0.03, wetness);
	SPECULAR = 0.85;
	vec3 gn = normalize(n + t * tilt.x + vec3(0.0, tilt.y, 0.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(gn, 0.0)).xyz);

	// Spiegelbild: Himmel aus der Umgebung, darunter ein vereinfachtes Haus gegenüber
	vec3 R = reflect(rdw, gn);
	float weg = 24.0 + 16.0 * hash11(floor(v_w.x * 0.02 + v_w.z * 0.03) + 3.0);
	float rz = max(dot(R, n), 0.05);
	vec2 op = vec2(dot(v_w, t) + dot(R, t) * weg / rz, v_w.y + R.y * weg / rz);
	float hb = hash11(floor(op.x / 19.0) + 7.0);
	float dach = 15.0 + 7.0 * hb;
	float mk = 1.0 - smoothstep(dach - 0.6, dach + 0.6, op.y);
	mk *= 1.0 - smoothstep(70.0, 180.0, length(R - n * dot(R, n)) * weg / rz);
	vec3 oc = mix(vec3(0.42, 0.36, 0.27), vec3(0.30, 0.27, 0.22), hash11(hb * 31.0));
	vec2 ow = abs(fract(op / vec2(3.2, 4.1)) - 0.5) - vec2(0.20, 0.29);
	oc *= 1.0 - 0.75 * (1.0 - smoothstep(0.0, 0.04, max(ow.x, ow.y)));
	oc = mix(vec3(0.16, 0.155, 0.15), oc, smoothstep(-0.3, 0.3, op.y));
	RADIANCE = vec4(oc * (0.42 * day + 0.006), mk * 0.78);
}
