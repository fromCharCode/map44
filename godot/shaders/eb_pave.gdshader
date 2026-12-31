shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Sandsteinpflaster der Uferterrassen und Böschungen: Pflastertextur in Weltkoordinaten auf drei Achsen, große helle und
// dunkle Felder, Laufspuren, Moos in den Fugen. Zum Wasser hin nasser Saum, Algen, darüber der graue Schlickfilm der
// Hochwasser mit einer blassen Trockenlinie. water_y = Höhe des Wasserspiegels in Weltkoordinaten.

global uniform float wetness;

uniform sampler2D tex_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_m = 3.0;
uniform vec3 tint = vec3(1.0, 0.84, 0.63);
uniform float moss = 0.35;                    // Anteil des Grüns der Textur, der stehen bleibt
uniform float water_y = -9999.0;
uniform float roof = 0.0;                     // halbe Breite des Decks darüber (UV.x = Abstand von der Brückenachse), 0 = ohne Dach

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
	vec3 w = pow(abs(wn), vec3(6.0));
	w /= w.x + w.y + w.z;
	vec2 ux = wpos.zy / tile_m;
	vec2 uy = wpos.xz / tile_m;
	vec2 uz = wpos.xy / tile_m;
	vec3 tex = texture(tex_albedo, ux).rgb * w.x + texture(tex_albedo, uy).rgb * w.y + texture(tex_albedo, uz).rgb * w.z;
	float rt = texture(tex_rough, ux).r * w.x + texture(tex_rough, uy).r * w.y + texture(tex_rough, uz).r * w.z;
	vec2 nx = texture(tex_normal, ux).xy * 2.0 - 1.0;
	vec2 ny = texture(tex_normal, uy).xy * 2.0 - 1.0;
	vec2 nz = texture(tex_normal, uz).xy * 2.0 - 1.0;
	// Bildhöhe läuft nach unten, der Grünkanal zeigt nach oben
	vec3 bump = vec3(0.0, -nx.y, nx.x) * w.x + vec3(ny.x, 0.0, -ny.y) * w.y + vec3(nz.x, -nz.y, 0.0) * w.z;

	float n1 = vnoise(wpos.xz * 0.16 + 3.0);
	float n2 = vnoise(wpos.xz * 0.9 + 11.0);
	float n3 = vnoise(wpos.xz * 5.0 + wpos.y * 3.0 + 7.0);
	// Grün der Fugen von den Steinen trennen
	float green = smoothstep(0.015, 0.09, tex.g - max(tex.r, tex.b * 1.15));
	float lum = dot(tex, vec3(0.30, 0.55, 0.15));
	vec3 joint = vec3(0.115, 0.095, 0.068);
	vec3 base = mix(tex * tint, joint, green * (1.0 - moss * smoothstep(0.35, 0.65, n1 * 0.5 + n2 * 0.5)));
	vec3 col = base * mix(0.80, 1.14, n1 * 0.55 + n2 * 0.45);
	// Sand und Staub in den Vertiefungen der ebenen Fläche
	col = mix(col, vec3(0.30, 0.235, 0.155), smoothstep(0.55, 0.85, n2 * 0.6 + n1 * 0.4) * smoothstep(0.7, 1.0, wn.y) * 0.30);

	float wet = 0.0;
	if (water_y > -9000.0) {
		float h = wpos.y - water_y + (n3 - 0.5) * 0.10 + (n2 - 0.5) * 0.22;
		float silt = 1.0 - smoothstep(0.9, 2.1, h);
		col = mix(col, vec3(0.150, 0.135, 0.105) * mix(0.75, 1.25, lum * 2.0), silt * 0.62);
		float line = exp(-pow(abs((h - 1.15) / 0.07), 2.0)) * smoothstep(0.30, 0.55, n2);
		col = mix(col, vec3(0.36, 0.33, 0.27), line * 0.45);
		float alg = (1.0 - smoothstep(0.25, 0.75, h)) * mix(0.55, 1.0, n3);
		col = mix(col, vec3(0.045, 0.056, 0.022) * mix(0.7, 1.5, lum * 2.0), alg * 0.80);
		wet = 1.0 - smoothstep(0.05, 0.28, h);
	}
	// Unter dem Deck bleibt es trocken bis auf einen unregelmäßigen Saum: Bei 8 bis 10 m Höhe treibt der Wind den Regen
	// einige Meter weit darunter. Daneben steht Wasser in Fugen und Mulden
	float open = roof > 0.0 ? smoothstep(roof - 6.0, roof - 1.5, abs(UV.x) + (n2 - 0.5) * 3.0 + (n3 - 0.5) * 0.8) : 1.0;
	float rainy = wetness * mix(0.10, 1.0, open);
	float rain = rainy * (0.70 + 0.30 * smoothstep(0.35, 0.65, n2 * 0.5 + (1.0 - lum) * 0.5));
	wet = clamp(max(wet, rain), 0.0, 1.0);
	float pud = 0.0;
	if (rainy > 0.2) {
		float th = mix(0.62, 0.16, smoothstep(0.25, 1.0, rainy));
		float lvl = (n1 - 0.5) * 1.1 + (n2 - 0.5) * 0.35 + (0.22 - lum) * 0.55 + green * 0.10 - (1.0 - wn.y) * 9.0;
		pud = smoothstep(th - 0.03, th + 0.05, lvl);
	}
	ALBEDO = col * mix(1.0, 0.44, wet) * (1.0 - 0.15 * pud);
	ROUGHNESS = clamp(mix(mix(mix(0.78, 1.0, rt), 0.30, wet), 0.03, pud), 0.03, 1.0);
	SPECULAR = mix(0.35, 0.28, wet);
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.2;
	vec3 n = normalize(wn + bump * 0.85 * (1.0 - 0.35 * wet) * (1.0 - pud));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
