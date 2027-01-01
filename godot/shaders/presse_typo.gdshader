shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Vorgehängte Glastafeln des Hauses der Presse (2003): kupfergrün hinterlegte Scheiben, darauf lose verstreute Buchstaben und Zeichen.
// UV in Metern ab der linken unteren Ecke der Fläche. Jede Tafel zieht ein anderes Feld aus dem Zeichenvorrat (tools/blender/presse/typo.py),
// deshalb wiederholt sich die Fassade nicht. Fugen und Klemmhalter sind gezeichnet, 4000 Tafeln als Netz wären zu viel.
//   COLOR.r Verdeckung, COLOR.b Startwert der Fläche

global uniform float wetness;

uniform sampler2D zeichen : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 tafel = vec2(1.3167, 1.1167);
uniform vec3 glas = vec3(0.055, 0.215, 0.188);
uniform vec3 schrift = vec3(0.020, 0.070, 0.066);
uniform vec2 vorrat = vec2(12.0, 6.0);

float h21(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void fragment() {
	vec2 g = UV / tafel;
	vec2 c = floor(g + 0.0001);
	vec2 f = g - c;
	vec2 fw = max(fwidth(UV), vec2(0.0005));
	float px = max(fw.x, fw.y);
	float start = floor(COLOR.b * 255.0 + 0.5);
	float h = h21(c + start * 7.3);
	float h2 = h21(c.yx + start * 3.1 + 19.0);
	vec2 feld = floor(vec2(h, h2) * vorrat);
	vec2 tuv = (feld + vec2(f.x, 1.0 - f.y)) / vorrat;
	vec2 sk = 1.0 / (tafel * vorrat);
	float z = textureGrad(zeichen, tuv, dFdx(UV) * sk, dFdy(UV) * sk).r;
	// Aus der Ferne verschwimmen die Zeichen zum Mittelwert, das hält die Fassade ruhig
	z = mix(z, 0.30, smoothstep(0.10, 0.35, px));
	vec3 col = glas * (0.90 + 0.20 * h21(c + 5.0 + start));
	// Einzelne ersetzte Scheiben sind bläulicher
	col = mix(col, col * vec3(0.95, 0.88, 1.45), step(0.975, h21(c * 1.7 + start + 3.0)));
	col = mix(col, schrift, z * 0.82);
	// Offene Fugen, schmaler als ein Bildpunkt werden sie blasser
	vec2 e = min(f, 1.0 - f) * tafel;
	vec2 b = max(vec2(0.007, 0.014), fw * 0.7);
	vec2 k = (vec2(1.0) - smoothstep(b * 0.6, b * 1.4, e)) * (vec2(0.007, 0.014) / b);
	float fuge = max(k.x, k.y);
	// Klemmhalter an den Stößen der waagerechten Fugen
	float halter = step(e.x, 0.055) * step(e.y, 0.035) * (1.0 - smoothstep(0.02, 0.05, px));
	col = mix(col, vec3(0.012, 0.016, 0.016), max(fuge * 0.85, halter));
	ALBEDO = col * COLOR.r;
	float glatt = 1.0 - max(fuge, halter);
	// Jede Tafel hängt um Bruchteile eines Grads anders, so zerfällt das Spiegelbild wie am Bau in Felder
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 t = normalize(vec3(n.z, 0.0001, -n.x));
	n = normalize(n + t * (h - 0.5) * 0.012 + vec3(0.0, (h2 - 0.5) * 0.012, 0.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ROUGHNESS = mix(0.7, 0.10, glatt);
	SPECULAR = mix(0.2, 0.5, glatt);
	AO = COLOR.r;
}
