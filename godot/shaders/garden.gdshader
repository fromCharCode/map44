shader_type spatial;
// Lauben, Zäune, Beete der Kleingärten: ein Material für alles Feste. COLOR = Anstrich, UV in Metern entlang der Fläche,
// UV2.x = Bauteil (0 glatt, 1 Stülpschalung, 2 Dachpappe/Schindel, 3 Fenster, 4 Beeterde, 5 Wellplatte, 6 Lattenzaun, 7 Tür,
// 8 Maschendraht).

global uniform float wetness;
global uniform float night;
uniform sampler2D noise_tex : filter_linear_mipmap_anisotropic, repeat_enable;

varying flat float kind;

float h1(float x) { return fract(sin(x * 127.1) * 43758.5453); }

void vertex() {
	kind = floor(UV2.x + 0.5);
}

void fragment() {
	vec2 p = UV;
	float fw = max(fwidth(p.x), fwidth(p.y));
	float n1 = texture(noise_tex, p * vec2(0.21, 0.17) + UV2.y).r;
	float n2 = texture(noise_tex, p * vec2(0.9, 1.3) + 0.4).r;
	vec3 c = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));      // Anstriche sind wie Farbmuster (sRGB) angegeben
	float ao = 1.0;
	float rough = 0.85;
	vec2 bump = vec2(0.0);           // Steigung der Fläche in u und v
	if (kind == 1.0) {
		// waagerechte Bretter, 14 cm sichtbar, unten vorstehend; Lasur blättert, Maserung längs
		float v = p.y / 0.14;
		float b = floor(v);
		float f = fract(v);
		float fade = clamp(1.0 - fw / 0.05, 0.0, 1.0);
		float seg = floor(p.x / 3.1 + h1(b) * 3.0);
		c *= mix(1.0, 0.82 + 0.34 * h1(b * 7.0 + seg * 3.0), 0.8);
		float grain = texture(noise_tex, vec2(p.x * 0.35 + h1(b), p.y * 9.0)).r;
		c *= 1.0 + (grain - 0.5) * 0.55 * fade;
		c = mix(c, vec3(0.20, 0.175, 0.15) * (0.7 + 0.6 * grain), smoothstep(0.62, 0.86, n1 * 0.6 + grain * 0.45) * 0.55);
		float groove = smoothstep(0.10, 0.0, f);
		c *= 1.0 - 0.75 * groove * fade;
		ao = 1.0 - 0.5 * groove * fade;
		bump.y = (-0.16 + groove * 0.8) * fade;
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.45, p.y + (n2 - 0.5) * 0.3));      // Spritzwasser am Sockel
	} else if (kind == 2.0) {
		float row = floor(p.y / 0.18);
		float x = p.x / 0.30 + mod(row, 2.0) * 0.5;
		float fade = clamp(1.0 - fw / 0.06, 0.0, 1.0);
		float e = max(smoothstep(0.08, 0.0, fract(p.y / 0.18)), smoothstep(0.03, 0.0, abs(fract(x) - 0.5) - 0.47) * 0.0 + smoothstep(0.04, 0.0, fract(x)));
		c *= (0.8 + 0.4 * h1(row * 13.0 + floor(x))) * (1.0 - 0.55 * e * fade);
		c *= 0.8 + 0.5 * n2;
		c = mix(c, vec3(0.075, 0.085, 0.030), smoothstep(0.55, 0.75, n1) * 0.7);         // Moos
		bump.y = (e - 0.15) * 0.35 * fade;
		rough = 0.95;
	} else if (kind == 3.0) {
		// Sprossenfenster mit Gardine
		vec2 q = UV;
		vec2 g = abs(fract(q * vec2(1.0, 1.0)) - 0.5);
		float frame = step(0.44, max(g.x, g.y)) + step(g.x, 0.025);
		float cur = smoothstep(0.42, 0.5, q.y + 0.10 * abs(q.x - 0.5)) * (0.75 + 0.25 * sin(q.x * 70.0));
		c = mix(mix(vec3(0.018, 0.020, 0.022), vec3(0.30, 0.29, 0.26), cur * 0.65), COLOR.rgb, clamp(frame, 0.0, 1.0));
		rough = mix(0.06, 0.6, clamp(frame, 0.0, 1.0));
		SPECULAR = 0.6;
	} else if (kind == 4.0) {
		float cl = texture(noise_tex, p * 3.1).r * 0.6 + texture(noise_tex, p * 7.7).r * 0.4;
		c = vec3(0.062, 0.043, 0.029) * (0.45 + 1.2 * cl) * (UV2.y > 1.5 ? 0.55 : 1.0);      // UV2.y = 2: Zierbeet, mit Kompost gemulcht und gegossen (Kleingärten: 0 bis 1)
		bump = vec2(dFdx(cl), dFdy(cl)) / max(fw, 1e-4) * 0.05;
		ao = 0.5 + 0.5 * cl;
		rough = 1.0;
	} else if (kind == 5.0) {
		float w = sin(p.x / 0.13 * 6.2832);
		float fade = clamp(1.0 - fw / 0.05, 0.0, 1.0);
		c *= (0.9 + 0.12 * w * fade) * (0.75 + 0.5 * n1);
		c = mix(c, vec3(0.085, 0.080, 0.045), smoothstep(0.5, 0.72, n2 * 0.5 + n1 * 0.5) * 0.6);
		bump.x = cos(p.x / 0.13 * 6.2832) * 0.7 * fade;
	} else if (kind == 6.0) {
		// senkrechte Latten 9 cm mit 5 cm Lücke, oben gerundet; die Querriegel liegen dahinter
		float x = p.x / 0.14;
		float f = fract(x);
		float id = floor(x);
		float top = UV2.y - 0.05 - 0.05 * h1(id) - pow(abs(f / 0.64 - 0.5) * 2.0, 3.0) * 0.04;
		bool lath = f < 0.64 && p.y < top;
		bool rail = (abs(p.y - 0.25) < 0.035 || abs(p.y - UV2.y * 0.74) < 0.035);
		if (!lath && !rail) {
			discard;
		}
		float grain = texture(noise_tex, vec2(p.x * 9.0, p.y * 0.35 + h1(id))).r;
		c *= (0.7 + 0.5 * h1(id * 3.0)) * (0.7 + 0.6 * grain);
		c = mix(c, vec3(0.17, 0.155, 0.135) * (0.6 + 0.8 * grain), 0.55);
		c *= lath ? 1.0 : 0.6;
		c *= mix(0.6, 1.0, smoothstep(0.0, 0.3, p.y));
	} else if (kind == 8.0) {
		// Drahtgeflecht 5 cm, 3 mm stark; in der Ferne deckt es nur noch anteilig (Punktmuster, TAA glättet)
		vec2 q = vec2(p.x + p.y, p.x - p.y) / 0.0707;
		vec2 g = abs(fract(q) - 0.5);
		float w = fw / 0.0707;
		float wire = clamp((0.5 + 0.03 + w * 0.5 - max(1.0 - max(g.x, g.y), 0.5)) / max(w, 0.02), 0.0, 1.0) * clamp(0.10 / max(w, 0.10), 0.12, 1.0);
		float post = step(abs(fract(p.x / 2.5) - 0.5), 0.012) + step(UV2.y - 0.03, p.y);
		float n = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))) + fract(TIME * 41.7));
		if (max(wire, post) <= n) {
			discard;
		}
		rough = 0.5;
	} else if (kind == 7.0) {
		float x = p.x / 0.12;
		float gr = smoothstep(0.08, 0.0, fract(x));
		float grain = texture(noise_tex, vec2(p.x * 9.0, p.y * 0.35 + h1(floor(x)))).r;
		c *= (0.85 + 0.3 * h1(floor(x))) * (0.75 + 0.5 * grain) * (1.0 - 0.6 * gr);
		bump.x = gr * 0.5;
	} else {
		c *= 0.8 + 0.4 * n2;
	}
	ALBEDO = c * mix(1.0, kind == 3.0 ? 1.0 : 0.62, wetness);
	ROUGHNESS = mix(rough, rough * 0.45, wetness);
	AO = ao;
	// Tangenten aus den Ableitungen: die Netze haben keine
	vec3 dx = dFdx(VERTEX);
	vec3 dy = dFdy(VERTEX);
	vec2 ux = dFdx(UV);
	vec2 uy = dFdy(UV);
	float det = ux.x * uy.y - ux.y * uy.x;
	if (abs(det) > 1e-12 && dot(bump, bump) > 0.0) {
		vec3 tu = (dx * uy.y - dy * ux.y) / det;
		vec3 tv = (dy * ux.x - dx * uy.x) / det;
		NORMAL = normalize(NORMAL - normalize(tu) * bump.x - normalize(tv) * bump.y);
	}
}
