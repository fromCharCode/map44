shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Zyklopenmauerwerk (vieleckig zugerichteter Sandstein) der Bismarckbrücke. UV in Metern (s, Höhe), UV2 = (unter Oberkante,
// über Fuß), COLOR = (Verschattung, Bauart, Breite, im Wasser) wie bei bridge_stone.gdshader. Die Steine entstehen aus einem
// Voronoi-Netz mit echtem Kantenabstand, so bleiben die Fugen überall gleich breit.

global uniform float wetness;
global uniform float night;

uniform sampler2D face_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_m = 2.0;
uniform float stone = 0.46;                                   // mittlere Steingröße in m
uniform vec3 light_col = vec3(0.500, 0.390, 0.265);
uniform vec3 dark_col = vec3(0.300, 0.205, 0.130);
uniform vec3 crust_col = vec3(0.075, 0.066, 0.058);
uniform vec3 mortar = vec3(0.430, 0.375, 0.295);
uniform float age = 0.35;

const vec3 FACE_MEAN = vec3(0.63, 0.352, 0.171);

varying vec3 wpos;

vec2 hash22(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

float hash21(vec2 p) {
	return hash22(p).x;
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x), mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = UV;
	float below = max(UV2.x, 0.0);
	float above = UV2.y;
	vec2 dx = dFdx(uv);
	vec2 dy = dFdy(uv);
	float px = max(max(length(dx), length(dy)), 1e-4);
	// Voronoi: nächster Kern, dann Abstand zur nächsten Zellkante samt ihrer Richtung
	vec2 p = uv / vec2(stone * 1.12, stone * 0.92);
	vec2 ip = floor(p);
	vec2 fp = fract(p);
	vec2 mr = vec2(0.0);
	vec2 mg = vec2(0.0);
	float md = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 r = g + 0.5 + (hash22(ip + g) - 0.5) * 0.78 - fp;
			float d = dot(r, r);
			if (d < md) {
				md = d;
				mr = r;
				mg = g;
			}
		}
	}
	float ed = 8.0;
	vec2 en = vec2(0.0);
	for (int j = -2; j <= 2; j++) {
		for (int i = -2; i <= 2; i++) {
			vec2 g = mg + vec2(float(i), float(j));
			vec2 r = g + 0.5 + (hash22(ip + g) - 0.5) * 0.78 - fp;
			vec2 df = r - mr;
			if (dot(df, df) > 1e-5) {
				vec2 n = normalize(df);
				float d = dot(0.5 * (mr + r), n);
				if (d < ed) {
					ed = d;
					en = n;
				}
			}
		}
	}
	float e = ed * stone;                                       // Abstand zur Fugenmitte in m
	vec2 id = ip + mg;
	vec2 h = hash22(id + 7.3);
	float h3 = hash21(id + 31.7);
	float jw = 0.008;
	float joint = (1.0 - smoothstep(jw, jw + max(px, 0.004), e)) * clamp(jw * 2.0 / px, 0.0, 1.0);

	// je Stein ein anderer, gedrehter Ausschnitt der Oberfläche
	float a = h3 * 6.2832;
	mat2 rot = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	vec2 tuv = rot * uv / tile_m + h * 5.0;
	vec3 face = textureGrad(face_albedo, tuv, rot * dx / tile_m, rot * dy / tile_m).rgb / FACE_MEAN;
	vec3 fn = textureGrad(face_normal, tuv, rot * dx / tile_m, rot * dy / tile_m).rgb * 2.0 - 1.0;
	fn.xy = transpose(rot) * fn.xy;
	float rough = textureGrad(face_rough, tuv, rot * dx / tile_m, rot * dy / tile_m).r;
	float grain = dot(face, vec3(0.3, 0.45, 0.25));

	float blot = vnoise(uv * vec2(0.16, 0.28) + 3.0) * 0.65 + vnoise(uv * vec2(0.5, 0.8) + 9.0) * 0.35;
	float mott = vnoise(uv * vec2(1.4, 2.0) + 11.0);
	float t = clamp(0.10 + h.x * 0.75 + (blot - 0.5) * 0.35 + (1.0 - grain) * 0.35, 0.0, 1.0);
	vec3 col = mix(light_col, dark_col, t * t * 0.9);
	// einzelne Steine grau, rötlich oder gelb
	col *= h.y > 0.72 ? vec3(1.08, 0.93, 0.84) : (h.y < 0.22 ? vec3(0.88, 0.96, 1.05) : vec3(1.0));
	col *= mix(0.74, 1.26, clamp(grain * 0.5, 0.0, 1.0));
	// Kruste unter dem Gesims, Läufer
	float under = exp(-below * 2.2) * (0.35 + mott);
	float run = smoothstep(0.58, 0.90, vnoise(vec2(uv.x * 1.7, uv.y * 0.12 + 4.0))) * exp(-below * 0.55);
	col = mix(col, crust_col, clamp((under * 0.75 + run * 0.65) * (0.5 + age), 0.0, 0.85));
	float lime = smoothstep(0.72, 0.93, vnoise(vec2(uv.x * 2.3 + 9.0, uv.y * 0.25 + 2.0))) * exp(-below * 0.5);
	col = mix(col, vec3(0.52, 0.49, 0.42), lime * 0.35);
	vec3 jcol = mix(mortar, mortar * 0.32, smoothstep(0.42, 0.72, blot + (mott - 0.5) * 0.3));
	col = mix(col, jcol, joint * 0.85);
	// Fuß: Algen an der Wasserlinie
	float ac = above + (mott - 0.5) * 0.5;
	float algae = COLOR.a * (1.0 - smoothstep(0.35, 1.25, ac)) * smoothstep(-0.6, 0.1, ac);
	col = mix(col, vec3(0.036, 0.052, 0.020) * (0.6 + grain * 0.5), algae * 0.8);

	float w = clamp(wetness * 0.55 * (0.7 + 0.6 * run), 0.0, 1.0);
	ALBEDO = col * mix(1.0, 0.58, w);
	ROUGHNESS = clamp(mix(mix(0.80, 1.0, rough), 0.36, w * 0.85), 0.2, 1.0);
	SPECULAR = mix(0.32, 0.5, w);
	AO = COLOR.r * (1.0 - 0.45 * joint);
	AO_LIGHT_AFFECT = 0.25;
	// Relief: Steine leicht gewölbt aus der Flucht, Kanten gebrochen
	float vis = clamp(0.05 / px, 0.0, 1.0);
	vec2 g = en * (1.0 - smoothstep(0.0, 0.035, e - jw)) * 0.75 * vis;
	g += (h - 0.5) * 0.12;
	g += fn.xy * 0.5 * clamp(0.05 / px, 0.15, 1.0);
	NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
}
