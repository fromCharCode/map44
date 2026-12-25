shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

// Bemalte, gekratzte und gemeißelte Flächen der Wahrzeichen (Residenzschloss: Sgraffito, Inschriften, Loggiamalerei, Reliefs).
// Eckpunktfarbe wie in landmark_stone.gdshader: R Umgebungsverdeckung, B Alter, A gebackene Anstrahlung (als Wurzel).
//   relief = false: bild ist die Farbe der Fläche
//   relief = true:  relief_tex trägt R Vertiefung (0,5 = Grund) sowie G und B Neigung, die Farbe kommt aus drei Steintönen

global uniform float wetness;

uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform bool relief = false;
uniform vec3 c_hell = vec3(0.60, 0.51, 0.385);
uniform vec3 c_mittel = vec3(0.40, 0.338, 0.258);
uniform vec3 c_dunkel = vec3(0.125, 0.114, 0.100);
uniform float jung = 0.24;
uniform float hell = 0.86;                            // Tünche ist nicht reinweiß
uniform float tiefe = 1.0;                            // Stärke der Reliefneigung
uniform float rau = 0.9;
uniform float flut = 0.0;                             // Anstrahlung 0..1 (Landmarks.set_night)
uniform vec3 flut_farbe : source_color = vec3(1.0, 0.69, 0.39);      // wie landmark_stone.gdshader
uniform float flut_kraft = 0.013;

varying vec3 wpos;
varying vec3 wnorm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(wnorm);
	if (!FRONT_FACING) {
		n = -n;
	}
	float ao = COLOR.r;
	float alter = COLOR.b;
	vec3 wdx = dFdx(wpos);
	vec3 wdy = dFdy(wpos);
	// Wandrichtung auf acht Stufen gerastet, damit das Muster auch auf runden Türmen ruhig bleibt
	float a = floor(atan(n.z, n.x + 0.0001) * 1.2732395 + 0.5) / 1.2732395;
	vec3 t = vec3(-sin(a), 0.0, cos(a));
	vec2 p = vec2(dot(wpos, t), wpos.y);
	vec2 px = vec2(dot(wdx, t), wdx.y);
	vec2 py = vec2(dot(wdy, t), wdy.y);
	float wolke = textureGrad(noise_tex, p * 0.045, px * 0.045, py * 0.045).r;
	float fein = textureGrad(noise_tex, p * 0.41 + 0.3, px * 0.41, py * 0.41).r;
	vec2 fs = vec2(0.23, 0.014);
	float fahne = smoothstep(0.50, 0.74, textureGrad(noise_tex, p * fs + 0.17, px * fs, py * fs).r);

	vec3 wn = n;
	vec3 col;
	if (relief) {
		vec3 r = texture(relief_tex, UV).rgb;
		float pat = alter - jung + (wolke - 0.5) * 0.9 + (fein - 0.5) * 0.4 + fahne * 0.2;
		// Regen wäscht die vorstehenden Teile, in den Tiefen bleibt der Ruß
		pat = clamp(pat + (0.5 - r.r) * 0.75, 0.0, 1.0);
		col = pat < 0.5 ? mix(c_hell, c_mittel, pat * 2.0) : mix(c_mittel, c_dunkel, pat * 2.0 - 1.0);
		col *= mix(0.42, 1.12, smoothstep(0.12, 0.80, r.r));
		vec2 hang = (r.gb * 2.0 - 1.0) * vec2(1.0, -1.0) * tiefe * 1.6;       // v läuft im Bild nach unten
		vec2 dux = dFdx(UV);
		vec2 duy = dFdy(UV);
		vec3 cx = cross(wdy, n);
		vec3 cy = cross(n, wdx);
		vec3 tu = cx * dux.x + cy * duy.x;
		vec3 tv = cx * dux.y + cy * duy.y;
		tu *= inversesqrt(max(dot(tu, tu), 1e-20));
		tv *= inversesqrt(max(dot(tv, tv), 1e-20));
		wn = normalize(n + tu * hang.x + tv * hang.y);
	} else {
		col = texture(bild, UV).rgb * hell;
		col *= 0.90 + 0.20 * wolke;
		col *= 1.0 - alter * (0.35 * fahne + 0.25 * smoothstep(0.45, 0.75, fein));
	}
	col *= mix(0.72, 1.0, smoothstep(0.05, 0.75, ao));
	ALBEDO = col * mix(1.0, 0.74, wetness);
	ROUGHNESS = rau * mix(1.0, 0.62, wetness);
	SPECULAR = 0.35;
	AO = mix(1.0, ao, 0.65);
	AO_LIGHT_AFFECT = 0.12;
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);

	if (flut > 0.001) {
		vec3 l = normalize(vec3(n.x, 0.0, n.z) * 0.55 + vec3(0.0, -0.85, 0.0) + n * 0.45);
		float rel = clamp(max(dot(wn, l), 0.0) / max(dot(n, l), 0.25), 0.25, 1.8);
		float e = min(-log(1.0 - 0.985 * COLOR.a * COLOR.a) / 1.6, 1.3);
		EMISSION = col * flut_farbe * (e * rel * flut * flut_kraft * 14.0);
	}
}
