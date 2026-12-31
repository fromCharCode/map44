shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Mittelstufe der Pkw (rund 20 bis 60 m): ein Netz, ein Material, dunkle Scheiben. Netze aus tools/cars/stages.py.
// UV.x: 0 Lack, 1 + Teilnummer (wie car_detail.gdshader), 40 + Glasart, 60 + Leuchtenart. UV2.x: Verdeckung.
#include "res://shaders/car_stage.gdshaderinc"
#include "res://shaders/car_sky.gdshaderinc"

uniform sampler2D plates : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

varying vec3 mpos;
varying vec3 mnrm;
varying float code;
varying flat vec3 fwd;
varying float pk;
varying flat vec3 hide;                                      // helle Innenausstattung, durch die Scheiben zu ahnen; sonst schwarz

// Gleiche Werte wie ALB und RM in car_detail.gdshader: dort geändert heißt auch hier ändern
const vec3 ALB[20] = vec3[](
	vec3(0.022, 0.022, 0.023), vec3(0.008, 0.008, 0.009), vec3(0.62, 0.62, 0.63), vec3(0.72, 0.72, 0.69), vec3(0.02, 0.06, 0.30),
	vec3(0.030, 0.030, 0.032), vec3(0.036, 0.035, 0.036), vec3(0.50, 0.51, 0.53), vec3(0.34, 0.33, 0.32), vec3(0.018, 0.018, 0.018),
	vec3(0.012, 0.012, 0.012), vec3(0.80, 0.80, 0.80), vec3(0.24, 0.010, 0.010), vec3(0.42, 0.43, 0.44), vec3(0.26, 0.25, 0.235),
	vec3(0.72, 0.74, 0.76), vec3(0.16, 0.16, 0.17), vec3(0.010, 0.010, 0.011), vec3(0.035, 0.036, 0.040), vec3(0.45, 0.44, 0.43));
const vec2 RM[20] = vec2[](
	vec2(0.52, 0.0), vec2(0.06, 0.0), vec2(0.09, 1.0), vec2(0.42, 0.0), vec2(0.42, 0.0),
	vec2(0.72, 0.0), vec2(0.86, 0.0), vec2(0.24, 0.85), vec2(0.30, 0.9), vec2(0.82, 0.0),
	vec2(0.94, 0.0), vec2(0.10, 1.0), vec2(0.16, 0.0), vec2(0.34, 0.9), vec2(0.92, 0.0),
	vec2(0.03, 1.0), vec2(0.50, 0.5), vec2(0.30, 0.0), vec2(0.20, 0.3), vec2(0.22, 0.95));
// Ausstattung (CC_TRIM) zur Modellzeile aus CarStages.ORDER
const int TRIM_OF[9] = int[](6, 7, 4, 3, 1, 5, 8, 9, 2);
const vec3 LAMP_ALB[7] = vec3[](
	vec3(0.075, 0.082, 0.092), vec3(0.34, 0.31, 0.27), vec3(0.17, 0.006, 0.005), vec3(0.19, 0.007, 0.006), vec3(0.34, 0.35, 0.37), vec3(0.38, 0.37, 0.37),
	vec3(0.55, 0.38, 0.03));

void vertex() {
	mpos = VERTEX;
	mnrm = NORMAL;
	code = UV.x;
	base = st_paint(COLOR.rgb);
	metal_amt = st_metallic(base);
	seed = INSTANCE_CUSTOM.x;
	state = INSTANCE_CUSTOM.y;
	int hue = cc_hue(TRIM_OF[clamp(int(INSTANCE_CUSTOM.z + 0.5), 0, 8)], seed);
	hide = hue == 0 ? vec3(0.0) : CC_HIDE[hue];
	fwd = normalize((MODELVIEW_MATRIX * vec4(0.0, 0.0, -1.0, 0.0)).xyz);
	vis = st_vis(distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD), INSTANCE_CUSTOM.w);
	if (vis.x >= 1.0 || vis.y <= 0.0) {
		VERTEX = vec3(0.0);                                     // außerhalb der Stufe: alle Dreiecke fallen auf einen Punkt
	}
}

void fragment() {
	float h = st_dither(FRAGCOORD.xy);
	if (h < vis.x || h >= vis.y) {
		discard;
	}
	int k = int(floor(code + 0.01));
	float px = length(VERTEX) * 0.0011;
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	vec3 n = normalize(mnrm);
	float ao = UV2.x;
	float g = st_grime(mpos, n, seed, px);
	vec3 col;
	vec3 glow = vec3(0.0);
	float rough = 0.0;                                           // Klarlack wie in car_paint.gdshader
	float metal = 0.0;
	float spec = 0.5;
	float paint = 0.0;
	float direct = 0.45;
	if (k == 0) {
		paint = 1.0;
		col = base * st_flop(ndv, up, metal_amt);
		metal = 0.62 * metal_amt * (1.0 - smoothstep(0.07, 0.45, g));
		col = mix(col, CC_DUST * mix(1.0, 0.55, wetness), g * 0.82);
		rough = mix(mix(rough, 0.03, wetness), mix(0.75, 0.32, wetness), smoothstep(0.07, 0.60, g));
	} else if (k >= 60) {
		int lk = min(k - 60, 6);
		col = LAMP_ALB[lk];
		rough = 0.12;
		spec = 0.6;
		ao = 1.0;
		glow = st_lamp(lk, mpos.x, int(state + 0.5), dot(VIEW, fwd), ndv, night, TIME);
	} else if (k >= 40) {
		// Der Innenraum fehlt hier. Was durch die Scheiben an Licht zurückkommt, ist oben mehr als unten
		col = vec3(0.016, 0.017, 0.018) * (k == 43 ? 0.4 : 1.0) + vec3(0.012) * smoothstep(0.95, 1.35, mpos.y);
		col += vec3(0.30, 0.28, 0.25) * 0.03 * (0.4 + fract(seed * 7.31)) * (1.0 - wetness);
		col += hide * 0.22 * (k == 43 ? 0.4 : 1.0) * (1.0 - smoothstep(1.05, 1.35, mpos.y));    // Lehnen und Türverkleidung in der unteren Hälfte
		rough = 0.0;
		spec = 0.70;
		ao = 1.0;
	} else {
		int part = clamp(k - 1, 0, 19);
		col = ALB[part];
		rough = RM[part].x;
		metal = RM[part].y;
		if (part == 3) {
			vec2 c = vec2(clamp((code - 4.02) / 0.45, 0.0, 1.0), 1.0 - clamp(UV.y, 0.0, 1.0));
			float q = floor(fract(seed * 13.137) * 120.0);
			vec2 s = vec2(0.992, 0.976) / vec2(8.0, 16.0);
			vec2 uv = (vec2(mod(q, 8.0), floor(q / 8.0)) + vec2(0.004, 0.012)) / vec2(8.0, 16.0) + c * s;
			col = textureGrad(plates, uv, dFdx(c) * s, dFdy(c) * s).rgb * 0.80;
			g *= 0.6;
			glow = col * vec3(1.0, 0.94, 0.82) * 0.10 * float((int(state + 0.5) >> 3) & 1) * step(0.0, mpos.z);
		} else if (part == 9) {
			g = 0.16 * fract(seed * 5.3) + 0.05;
			col *= mix(1.0, 0.55, wetness);                      // nasser Reifen wie in car_detail.gdshader
			g *= 1.0 - 0.7 * wetness;
			rough = mix(0.86, 0.62, wetness);
			spec = mix(0.40, 0.26, wetness);
		} else if (part == 7 || part == 18) {
			g = 0.10 + 0.30 * fract(seed * 5.3) * 0.6 + 0.35 * (1.0 - ao);
		} else if (part == 10) {
			g = 0.45;
		}
		g = clamp(g, 0.0, 1.0) * (1.0 - 0.4 * wetness);
		col = mix(col, vec3(0.105, 0.090, 0.076) * mix(1.0, 0.5, wetness), g * 0.75);
		rough = mix(rough, 0.85, g * 0.8);
		metal *= 1.0 - g * 0.8;
		rough = mix(rough, min(rough, 0.22), part == 9 ? 0.0 : wetness * 0.75 * smoothstep(0.35, 0.8, ao));
		if (part == 7 || part == 8 || part == 18) {
			// Felge wie in car_detail.gdshader, hier als flache Scheibe
			vec4 low = car_rim((INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz, col, metal, rough, ndv);
			glow = low.rgb * ao;
			col *= mix(1.0, mix(1.0, ao, direct), low.a);
			direct *= 1.0 - low.a;
			ao *= 1.0 - low.a;
		}
	}
	if (k == 0 || (k >= 40 && k < 60)) {
		// Häuser gegenüber wie in car_paint.gdshader, der Himmel kommt aus Godots Umgebung
		vec4 house = car_town((INV_VIEW_MATRIX * vec4(reflect(-VIEW, NORMAL), 0.0)).xyz);
		house.a *= smoothstep(0.35, 0.8, ao) * (1.0 - smoothstep(0.07, 0.35, paint * g));
		vec3 f0 = mix(vec3(0.16 * spec * spec), col, metal);
		glow += house.rgb * house.a * (f0 + (1.0 - f0) * pow(max(1.0 - ndv, 0.0), 5.0));
		spec *= 1.0 - house.a;
	}
	pk = paint;
	ALBEDO = col;
	EMISSION = glow;
	ROUGHNESS = clamp(rough, k == 0 || (k >= 40 && k < 60) ? 0.0 : 0.03, 1.0);
	METALLIC = metal;
	SPECULAR = spec;
	AO = ao;
	AO_LIGHT_AFFECT = mix(direct, 0.25, paint);
}

#include "res://shaders/car_stage_light.gdshaderinc"
