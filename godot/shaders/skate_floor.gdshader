shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Geglätteter Beton der Skateanlagen. UV in Metern (Fläche: längs und quer zur Anlage, Kanten: Strecke und Tiefe),
// COLOR.rgb mittlere Farbe, COLOR.a = 0 unter einer Brücke: Dort bleibt es trocken.

global uniform float wetness;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile = 2.0;
uniform float field = 5.0;               // Abstand der geschnittenen Fugen

const vec3 MEAN = vec3(0.120, 0.110, 0.101);      // mittlere Farbe der Textur "concrete"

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

// Linie der Breite w um den Wert 0, in der Ferne blasser statt flimmernd
float line(float d, float w, float px) {
	return (1.0 - smoothstep(w * 0.5, w * 0.5 + max(px, 0.002), abs(d))) * clamp(w / px, 0.0, 1.0);
}

void fragment() {
	float px = max(max(length(dFdx(UV)), length(dFdy(UV))), 1e-4);
	vec2 t = UV / tile;
	// zweite, gedrehte Lage in anderem Maßstab, sonst sieht man auf der großen Fläche die Kacheln
	vec2 t2 = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * t * 0.43 + 0.37;
	vec3 grain = texture(albedo_tex, t).rgb / MEAN;
	vec3 grain2 = texture(albedo_tex, t2).rgb / MEAN;
	float blot = vnoise(UV * 0.21) * 0.55 + vnoise(UV * 0.83 + 7.0) * 0.30 + vnoise(UV * 2.9 + 3.0) * 0.15;
	vec3 col = COLOR.rgb * mix(grain, grain2, 0.45) * mix(0.78, 1.22, blot);

	// Fugen: 5 mm breit geschnitten, jedes Feld aus einer anderen Mischung
	vec2 cell = floor(UV / field);
	vec2 rest = (fract(UV / field + 0.5) - 0.5) * field;
	float joint = max(line(rest.x, 0.006, px), line(rest.y, 0.006, px));
	col *= mix(0.94, 1.06, hash21(cell + 11.0));
	col *= 1.0 - 0.10 * exp(-min(abs(rest.x), abs(rest.y)) * 14.0);       // Staub neben der Fuge
	col *= 1.0 - 0.65 * joint;

	// Abrieb der Rollen: lange, leicht gebogene dunkle Striche, dichter in den Fahrlinien
	float lane = smoothstep(0.42, 0.72, vnoise(UV * vec2(0.13, 0.27) + 41.0));
	float scuff = 0.0;
	for (int i = 0; i < 2; i++) {
		float w = float(i) * 1.9 + 0.35;
		vec2 q = mat2(vec2(cos(w), sin(w)), vec2(-sin(w), cos(w))) * UV;
		q.y += (vnoise(q * 0.23 + float(i) * 13.0) - 0.5) * 2.4;
		float row = floor(q.y / 0.55);
		float along = q.x / 3.7 + hash21(vec2(row, 3.0));
		float on = step(0.58, hash21(vec2(floor(along), row + float(i) * 57.0)));
		on *= smoothstep(0.0, 0.30, fract(along)) * (1.0 - smoothstep(0.55, 1.0, fract(along)));      // läuft an beiden Enden aus
		scuff = max(scuff, line(fract(q.y / 0.55) * 0.55 - 0.27, 0.022, px) * on * smoothstep(0.35, 0.65, vnoise(q * vec2(1.3, 5.0) + 23.0)));
	}
	col *= 1.0 - (0.10 * lane + 0.34 * scuff * mix(0.35, 1.0, lane));

	float rough = clamp(texture(rough_tex, t).r * 0.85 - 0.14 * lane, 0.42, 0.95);
	float w = wetness * COLOR.a;
	float pool = smoothstep(0.56, 0.72, vnoise(UV * 0.35 + 61.0)) * w;     // Wasser bleibt in flachen Mulden stehen
	col *= mix(1.0, 0.58, w);
	rough = mix(rough, mix(0.34, 0.06, pool), w);

	vec3 nt = texture(normal_tex, t).rgb * 2.0 - 1.0;
	nt.xy *= 0.45 * (1.0 - 0.9 * pool);
	nt.z = sqrt(max(1.0 - dot(nt.xy, nt.xy), 0.0));
	ALBEDO = col;
	ROUGHNESS = rough;
	SPECULAR = 0.45;
	NORMAL_MAP = nt * 0.5 + 0.5;
	AO = 1.0 - 0.5 * joint;
}
