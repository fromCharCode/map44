shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;

// Beläge von 1895 nach Klette: gepresste Asphaltplatten auf der Fahrbahn, Gussasphalt zwischen den Gleisen, Zementplatten auf dem Gehweg.
// UV in Metern (x längs, y quer). platte = 0 ergibt eine fugenlose Fläche. COLOR.r = Verdeckung.
global uniform float wetness;
uniform sampler2D korn : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 ton : source_color = vec3(0.5);
uniform vec2 platte = vec2(0.30, 0.30);
uniform float verband = 0.0;              // Versatz jeder zweiten Reihe
uniform float fuge = 0.004;
uniform float streuung = 0.10;            // Unterschied von Platte zu Platte
uniform float rau = 0.86;
uniform float spur = 0.0;                 // Radspuren: glatter und dunkler, 1,65 und 3,15 m neben der Achse
uniform float splitt = 0.0;               // Körnung des Asphalts

float hash21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float rausch(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x), mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 uv = UV;
	float px = max(max(length(dFdx(uv)), length(dFdy(uv))), 1e-4);
	float n1 = rausch(uv * vec2(0.35, 0.8) + 3.0);
	float n2 = rausch(uv * vec2(2.3, 3.1) + 17.0);
	float n3 = mix(0.5, rausch(uv * 31.0 + 5.0), clamp(0.02 / px, 0.0, 1.0));
	float k = dot(texture(korn, uv / 1.7).rgb, vec3(0.3, 0.5, 0.2)) / max(dot(textureLod(korn, uv / 1.7, 9.0).rgb, vec3(0.3, 0.5, 0.2)), 0.02);
	vec3 col = ton * mix(0.86, 1.12, n1 * 0.55 + n2 * 0.45) * mix(1.0, clamp(k, 0.6, 1.5), 0.6);
	vec2 g = vec2(0.0);
	float glatt = 0.0;
	float naht = 0.0;
	if (platte.x > 0.0) {
		vec2 q = uv / platte;
		q.x += verband * mod(floor(q.y), 2.0);
		vec2 id = floor(q);
		vec2 f = (fract(q) - 0.5) * platte;
		vec2 e = platte * 0.5 - abs(f);
		float d = min(e.x, e.y);
		float h = hash21(id + 0.5);
		float sicht = clamp(platte.x * 0.35 / px, 0.0, 1.0);
		col *= mix(1.0, mix(1.0 - streuung, 1.0 + streuung, h), sicht);
		// einzelne Platten sind erneuert oder abgetreten
		col *= mix(1.0, h > 0.96 ? 1.16 : (h < 0.05 ? 0.80 : 1.0), sicht);
		naht = (1.0 - smoothstep(fuge * 0.5, fuge * 0.5 + max(px, 0.0025), d)) * clamp(fuge / px, 0.0, 1.0);
		float kante = (1.0 - smoothstep(0.0, 0.010 + px, d)) * clamp(0.008 / px, 0.0, 1.0);
		g += (e.x < e.y ? vec2(sign(f.x), 0.0) : vec2(0.0, sign(f.y))) * kante * 0.22;
		g += (vec2(h, hash21(id + 9.0)) - 0.5) * 0.022 * sicht;        // jede Platte liegt etwas anders
		col = mix(col, vec3(0.040, 0.037, 0.032), naht * 0.75);
	}
	if (splitt > 0.0) {
		float s = rausch(uv * 190.0) * clamp(0.004 / px, 0.0, 1.0);
		col *= 1.0 + (s - 0.4 * clamp(0.004 / px, 0.0, 1.0)) * splitt;
		g += (vec2(rausch(uv * 160.0), rausch(uv * 160.0 + 40.0)) - 0.5) * 0.20 * splitt * clamp(0.005 / px, 0.0, 1.0);
	}
	if (spur > 0.0) {
		float a = abs(uv.y);
		float w = exp(-pow((a - 1.65) / 0.26, 2.0)) + exp(-pow((a - 3.15) / 0.28, 2.0));
		glatt = clamp(w, 0.0, 1.0) * spur * mix(0.6, 1.0, n1);
		col *= 1.0 - 0.14 * glatt;
		// Tropfspur in der Mitte der Fahrspur, Schmutz in der Rinne
		col *= 1.0 - 0.10 * spur * exp(-pow((a - 2.4) / 0.30, 2.0)) * smoothstep(0.35, 0.75, n2);
		col = mix(col, vec3(0.085, 0.078, 0.065), 0.35 * smoothstep(4.35, 4.8, a) * mix(0.5, 1.0, n2));
	}
	// Flecken und verwehter Staub
	col *= 1.0 - 0.16 * smoothstep(0.62, 0.86, rausch(uv * vec2(0.9, 1.3) + 61.0));
	float nass = wetness * mix(0.75, 1.0, n1);
	float pfuetze = smoothstep(0.55, 0.85, n1 * 0.7 + n2 * 0.3) * wetness;
	ALBEDO = col * mix(1.0, 0.58, nass);
	ROUGHNESS = clamp(mix(rau - 0.16 * glatt + (n3 - 0.5) * 0.08, 0.22, clamp(nass * 0.7 + pfuetze * 0.5, 0.0, 0.95)), 0.08, 1.0);
	SPECULAR = 0.45;
	AO = COLOR.r * (1.0 - 0.35 * naht);
	AO_LIGHT_AFFECT = 0.2;
	NORMAL = normalize(NORMAL + (TANGENT * g.x + BINORMAL * g.y) * (1.0 - 0.7 * pfuetze));
}
