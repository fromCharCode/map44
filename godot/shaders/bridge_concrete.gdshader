shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Sichtbeton der Brücken: Schalbretter, Ankerlöcher, Schaltafelstöße, Ablaufspuren unter der Oberkante,
// Kalkaussinterungen an Untersichten, Spritzwassersaum am Fuß. Koordinaten siehe scripts/bridge_pen.gd.

global uniform float wetness;
global uniform float night;

uniform sampler2D board_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D board_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D board_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool world_mode = false;
uniform bool wall_uv = false;            // Rampenwände (walls.gd): UV = Abstand zur Abdeckung, Abdeckung ja/nein. UV2 = Strecke, gültig ja/nein
uniform bool panels = false;             // Wiener Platz: helle glatte Brüstung, darunter dunkle Schallschluckplatten
uniform vec3 tint = vec3(1.18, 1.14, 1.05);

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

void fragment() {
	vec3 wn = normalize(wnorm);
	vec2 uv = UV;
	int kind = int(COLOR.g * 16.0 + 0.5);
	float below = max(UV2.x, 0.0);
	float above = UV2.y;
	float ao = COLOR.r;
	float in_water = COLOR.a;
	vec3 T = TANGENT;
	vec3 B = BINORMAL;
	if (world_mode) {
		vec3 tw = vec3(1.0, 0.0, 0.0);
		vec3 bw = vec3(0.0, 0.0, 1.0);
		kind = wn.y > 0.6 ? 3 : (wn.y < -0.6 ? 2 : 0);
		ao = wn.y < -0.6 ? 0.6 : 1.0;
		if (abs(wn.y) < 0.6) {
			vec2 h = normalize(wn.xz + vec2(0.0001));
			tw = vec3(-h.y, 0.0, h.x);
			bw = vec3(0.0, 1.0, 0.0);
		}
		uv = vec2(wall_uv && UV2.y > 0.5 ? UV2.x : dot(wpos, tw), dot(wpos, bw));
		below = wall_uv ? UV.x : 1.5;
		if (wall_uv && UV.y > 0.5) {
			kind = 3;                        // Abdeckung: glatt, ohne Schaltafeln
		}
		above = 30.0;
		in_water = 0.0;
		T = (VIEW_MATRIX * vec4(tw, 0.0)).xyz;
		B = (VIEW_MATRIX * vec4(bw, 0.0)).xyz;
	}
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	bool kerb = kind == 4;
	bool smooth_part = kind == 3 || kerb;
	// Bretter: im Bild waagerecht; am Pfeiler stehen sie senkrecht
	vec2 bv = kind == 1 ? uv.yx : uv;
	vec2 panel = floor(bv / vec2(2.7, 1.2));
	vec2 off = vec2(hash21(panel + 3.0), floor(hash21(panel + 9.0) * 10.0) * 0.1);
	vec2 tuv = bv * 0.5 + off;
	vec2 tdx = dFdx(bv) * 0.5;
	vec2 tdy = dFdy(bv) * 0.5;
	vec3 tex = textureGrad(board_albedo, tuv, tdx, tdy).rgb;
	vec3 nt = textureGrad(board_normal, tuv, tdx, tdy).rgb * 2.0 - 1.0;
	float rough = textureGrad(board_rough, tuv, tdx, tdy).r;
	bool plate = panels && kind == 0 && below > 1.1;
	smooth_part = smooth_part || (panels && kind == 0);
	if (smooth_part) {
		tex = mix(tex, vec3(0.205, 0.198, 0.182), 0.6) * 1.25;
		nt.xy *= 0.4;
	}
	float wall = 1.0 - smoothstep(0.4, 0.75, abs(wn.y));
	float blot = vnoise(uv * vec2(0.17, 0.23)) * 0.6 + vnoise(uv * vec2(0.7, 0.9) + 5.0) * 0.4;
	vec3 col = tex * tint * mix(0.80, 1.20, blot) * mix(0.93, 1.07, hash21(panel));

	// Schaltafelstoß: 3 mm Grat
	vec2 pf = fract(bv / vec2(2.7, 1.2)) * vec2(2.7, 1.2);
	vec2 pe = min(pf, vec2(2.7, 1.2) - pf);
	float seam = (1.0 - smoothstep(0.003, 0.003 + max(px, 0.004), min(pe.x, pe.y))) * clamp(0.005 / px, 0.0, 1.0) * (smooth_part ? 0.0 : 1.0);
	col *= 1.0 - 0.35 * seam;
	if (wall_uv) {
		// Dehnfugen: Wand alle 8 m, Abdeckung alle 2 m
		float field = kind == 3 ? 2.0 : 8.0;
		float gap = min(fract(uv.x / field), 1.0 - fract(uv.x / field)) * field;
		float open = (1.0 - smoothstep(0.010, 0.010 + max(px, 0.004), gap)) * clamp(0.02 / px, 0.0, 1.0);
		col *= (1.0 - 0.72 * open) * mix(0.94, 1.06, hash21(vec2(floor(uv.x / field + 0.5), 41.0)));
	}
	if (panels && !plate) {
		col = mix(col, vec3(0.40, 0.395, 0.38) * mix(0.90, 1.08, blot), 0.75);
	}
	// Ankerlöcher (Ø 28 mm) mit kleiner Fahne darunter
	vec2 ag = vec2(1.35, 1.2);
	vec2 ac = fract(bv / ag + 0.5) - 0.5;
	float ad = length(ac * ag);
	float near = clamp(0.03 / px, 0.0, 1.0) * (smooth_part || kind == 2 ? 0.0 : 1.0);
	float hole = (1.0 - smoothstep(0.012, 0.016 + px, ad)) * near;
	col *= 1.0 - 0.75 * hole;

	// Ablaufspuren: dunkle Fahnen aus der Oberkante (Kappe, Entwässerung), dazwischen helle Kalkbahnen
	float run = smoothstep(0.50, 0.90, vnoise(vec2(uv.x * 2.3, uv.y * 0.13))) * exp(-below * 0.55);
	float run2 = smoothstep(0.62, 0.95, vnoise(vec2(uv.x * 0.8 + 31.0, uv.y * 0.05))) * exp(-below * 0.18);
	float lip = exp(-below * 6.0);
	float dirt = clamp(run * 0.75 + run2 * 0.45 + lip * 0.35, 0.0, 1.0) * wall;
	col = mix(col, vec3(0.050, 0.047, 0.040), dirt * 0.72);
	float lime = smoothstep(0.80, 0.97, vnoise(vec2(uv.x * 3.1 + 17.0, uv.y * 0.3))) * exp(-below * 0.8) * wall;
	if (kind == 2) {
		// Untersicht: Risse mit Aussinterung, Wasserflecken, Ruß
		float cr = abs(vnoise(uv * vec2(0.35, 0.9) + 2.0) - 0.5);
		lime = (1.0 - smoothstep(0.0, 0.03 + px * 0.5, cr)) * smoothstep(0.45, 0.8, vnoise(uv * 0.4 + 8.0)) * 0.9;
		float stain = smoothstep(0.55, 0.8, vnoise(uv * vec2(0.25, 0.5) + 14.0));
		col *= 1.0 - 0.38 * stain;
	}
	col = mix(col, vec3(0.46, 0.45, 0.42), lime * 0.55);
	// Rostfahnen einzelner Bewehrungsstellen
	vec2 rc = floor(uv / vec2(3.3, 2.1));
	float rh = hash21(rc + 77.0);
	vec2 rp = (fract(uv / vec2(3.3, 2.1)) - vec2(0.2 + 0.6 * hash21(rc + 5.0), 0.75)) * vec2(3.3, 2.1);
	float rust = step(0.86, rh) * smoothstep(0.05 + 0.03 * vnoise(uv * 9.0), 0.0, abs(rp.x)) * step(rp.y, 0.0) * exp(rp.y * 1.6) * wall;
	col = mix(col, vec3(0.16, 0.070, 0.028), rust * 0.6);

	float rib = 0.0;
	if (plate) {
		// Blechkassetten, 1,4 m breit, fein waagerecht gerippt, mit Randleisten und Nieten (Foto vom 13. Februar 2016)
		float cx = fract(uv.x / 1.4) * 1.4;
		float ex = min(cx, 1.4 - cx);
		float no = hash21(vec2(floor(uv.x / 1.4), 23.0));
		float show = clamp(0.02 / px, 0.0, 1.0);
		float frame = 1.0 - smoothstep(0.035, 0.035 + max(px, 0.004), min(ex, below - 1.1));
		float slit = (1.0 - smoothstep(0.004, 0.004 + max(px, 0.003), ex)) * clamp(0.008 / px, 0.0, 1.0);
		float rivet = (1.0 - smoothstep(0.006, 0.008 + px, length(vec2(ex - 0.018, (fract(uv.y / 0.35) - 0.5) * 0.35)))) * clamp(0.012 / px, 0.0, 1.0);
		rib = sin(uv.y * TAU / 0.055) * (1.0 - frame) * clamp(0.012 / px, 0.0, 1.0);
		col = vec3(0.056, 0.056, 0.057) * mix(0.86, 1.14, no) * mix(0.88, 1.12, blot) * (1.0 + 0.30 * rib) * mix(1.0, 1.25, frame * show);
		col = mix(col, vec3(0.012), slit * 0.8);
		col = mix(col, vec3(0.17), rivet * 0.7);
		col = mix(col, vec3(0.13, 0.125, 0.115), smoothstep(0.70, 0.95, vnoise(vec2(uv.x * 1.7 + 5.0, uv.y * 0.12))) * 0.22);   // Staubläufe
		rough = 0.35;
		nt = vec3(0.0, rib * 0.35, 1.0);
	}

	if (kerb) {
		// Bordstein aus Granit in 1 m langen Stücken. Die Ablaufspuren oben reichen über die ganzen 15 cm und machten ihn schwarz.
		// Augustusbrücke: rötlich brauner Granit (Foto vom 4. Februar 2022)
		float aug = 1.0 - smoothstep(228.0, 232.0, distance(wpos.xz, vec2(667.0, -538.0)));
		float ej = min(fract(uv.x), 1.0 - fract(uv.x));
		float j = (1.0 - smoothstep(0.004, 0.004 + max(px, 0.003), ej)) * clamp(0.006 / px, 0.0, 1.0);
		float sp = vnoise(uv * 150.0) * 0.6 + vnoise(uv * 340.0) * 0.4;
		col = mix(vec3(0.235, 0.228, 0.215), vec3(0.225, 0.174, 0.142), aug) * mix(0.86, 1.12, hash21(vec2(floor(uv.x), 3.0)));
		col *= mix(1.0, mix(0.72, 1.28, sp), clamp(0.006 / px, 0.0, 1.0)) * mix(0.92, 1.08, blot);
		col = mix(col, vec3(0.070, 0.064, 0.055), j * 0.8);
		col *= 1.0 - 0.34 * smoothstep(0.08, 0.17, below);      // Schmutz in der Rinne
		nt.xy *= 0.3;
	}

	// Fuß
	float a = above + (blot - 0.5) * 0.6;
	float wet_line = in_water * (1.0 - smoothstep(0.10, 0.42, a));
	float algae = in_water * (1.0 - smoothstep(0.35, 1.2, a));
	float splash = (1.0 - in_water) * (1.0 - smoothstep(0.05, 0.8, a));
	col = mix(col, vec3(0.038, 0.052, 0.022), algae * 0.75);
	col = mix(col, vec3(0.085, 0.078, 0.062), splash * 0.5);

	float shelter = kind == 2 ? 0.04 : mix(0.5, 1.0, smoothstep(0.3, 0.7, wn.y));
	float w = max(wetness * shelter * (0.6 + 0.8 * run), wet_line);
	ALBEDO = col * mix(1.0, 0.58, w);
	ROUGHNESS = clamp(mix(mix(0.72, 1.0, rough), 0.30, w * 0.85), 0.2, 1.0);
	SPECULAR = mix(0.35, 0.5, w);
	AO = ao * (1.0 - 0.6 * hole);
	AO_LIGHT_AFFECT = 0.2;
	if (kind == 2) {
		// vom Boden zurückgeworfenes Licht, das die groben Beleuchtungsvoxel unter der Platte verschlucken
		EMISSION = ALBEDO * vec3(1.0, 0.95, 0.85) * 0.20 * (1.0 - night) * AO;
	} else if (!world_mode) {
		// Himmelslicht an senkrechten Flächen (siehe bridge_stone.gdshader)
		EMISSION = ALBEDO * vec3(0.97, 0.98, 1.0) * 0.13 * wall * (1.0 - night) * (1.0 - 0.55 * wetness) * AO;
	}
	vec2 g = nt.xy * 0.9 * clamp(0.04 / px, 0.1, 1.0);
	if (kind == 1) {
		g = g.yx;
	}
	g += (ac * ag) / 0.02 * hole * 0.8;
	NORMAL = normalize(NORMAL + T * g.x + B * g.y);
}
