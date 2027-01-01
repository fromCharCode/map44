// Beleuchtung der Fußgänger, gemeinsam für ped.gdshader, ped_real.gdshader und ped_hair.gdshader.
// Der einbindende Shader setzt flesh (1 Haut, 0,5 Stoff, 0,25 Übriges) und gloss (Glanzanteil) in fragment().
varying float flesh;
varying float gloss;

// 1 = sitzender Fahrgast in Bahn, Bus oder Bergbahn (scripts/fahrgast.gd): Dach und Wände halten den Himmel ab, dafür leuchten die
// Deckenlampen. Echte Lichter je Wagen wären zu teuer, der Fahrgastraum rechnet sie auf dieselbe Weise (tram_inner.gdshader)
uniform float innen = 0.0;
global uniform float night;

// Licht der Deckenlampen auf einer Fläche, n und up im Blickraum
vec3 lampen(vec3 c, vec3 n, vec3 up, float frei) {
	return c * vec3(1.0, 0.95, 0.86) * (innen * mix(0.15, 0.46, smoothstep(0.25, 0.8, night)) * (0.30 + 0.70 * (dot(n, up) * 0.5 + 0.5)) * (0.35 + 0.65 * frei));
}

// Haut lässt Licht rötlich über die Schattengrenze laufen, Stofffasern streuen etwas zurück. Dazu kommt das Licht, das
// der besonnte Boden von unten zurückwirft: Ohne diesen Anteil standen Kinn, Nase und Ärmelunterseiten schwarz da.
void light() {
	vec3 col = LIGHT_COLOR / PI;
	float nl = dot(NORMAL, LIGHT);
	float nv = max(dot(NORMAL, VIEW), 1e-3);
	bool skin = flesh > 0.9;
	vec3 wrap = skin ? vec3(0.22, 0.13, 0.10) : vec3(0.08);
	// Am Schattenrand auslaufen lassen: Die Schattenkarte zeigt auf abgewandten Flächen ein Punktmuster
	vec3 dif = clamp((nl + wrap) / ((1.0 + wrap) * (1.0 + wrap)), 0.0, 1.0) * smoothstep(-wrap, vec3(0.18), vec3(nl));
	DIFFUSE_LIGHT += dif * ATTENUATION * col;
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
		float down = 0.5 - 0.5 * dot(NORMAL, up);
		float high = max(dot(LIGHT, up), 0.0);
		DIFFUSE_LIGHT += col * vec3(0.19, 0.18, 0.165) * down * high * smoothstep(0.15, 0.55, high) * mix(0.35, 1.0, ATTENUATION);
	} else {
		DIFFUSE_LIGHT += col * ATTENUATION * 0.06;
	}
	float a = ROUGHNESS * ROUGHNESS;
	vec3 hv = normalize(LIGHT + VIEW);
	float nh = max(dot(NORMAL, hv), 0.0);
	float d = nh * nh * (a * a - 1.0) + 1.0;
	float ndl = max(nl, 0.0);
	float g = 0.5 / max(mix(2.0 * ndl * nv, ndl + nv, a), 1e-3);
	float f0 = 0.16 * gloss * gloss;
	float fr = f0 + (1.0 - f0) * pow(max(1.0 - max(dot(LIGHT, hv), 0.0), 0.0), 5.0);
	SPECULAR_LIGHT += col * ATTENUATION * ndl * (a * a / (PI * d * d)) * g * fr * PI * SPECULAR_AMOUNT * (skin ? 0.8 : 0.5);
}
