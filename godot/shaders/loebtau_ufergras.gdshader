shader_type spatial;
render_mode cull_disabled, world_vertex_coords;

// Rohrglanzgras und Stauden auf den Bermen der Weißeritz in Löbtau (Fotos vom Mai 2022 und 2024): Halmkarten aus dem Grasatlas. Eine
// Instanz ist eine Teilfläche der Berme von etwa 1,5 x 1,5 m, ihre Achsen folgen der Neigung. UV = Ecke der Karte, UV2 = Fußpunkt in der
// Teilfläche, COLOR = Rang, Zufall, Drehung. INSTANCE_CUSTOM = Dichte, Zufall, Abstand zum Wasser.

#include "res://shaders/veg.gdshaderinc"

uniform sampler2DArray grass_col : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float weit = 150.0;

// Schichten wie in grass.gdshader: 2 Wiese, 3 Rispen, 4 Kraut, 5 Nessel, 6 Ampfer. Maße in Metern, mittlere Farbe der grünen Teile (linear)
const vec2 MASS[7] = { vec2(0.0), vec2(0.0), vec2(0.72, 0.78), vec2(0.66, 1.05), vec2(0.62, 0.80), vec2(0.66, 0.92), vec2(0.56, 0.52) };
const vec3 MITTEL[7] = { vec3(1.0), vec3(1.0), vec3(0.062, 0.078, 0.022), vec3(0.067, 0.088, 0.025), vec3(0.055, 0.082, 0.023), vec3(0.028, 0.049, 0.012), vec3(0.040, 0.066, 0.016) };

varying flat float v_art;
varying flat vec3 v_grund;
varying flat float v_fern;
varying vec3 v_n;

void vertex() {
	vec3 fuss = (MODEL_MATRIX * vec4(UV2.x, 0.0, UV2.y, 1.0)).xyz;
	float r1 = fract(COLOR.g + INSTANCE_CUSTOM.y);
	float r2 = fract(COLOR.b * 5.3 + INSTANCE_CUSTOM.y * 3.7);
	float r3 = veg_hash(fuss.xz * 7.3);
	float wasser = INSTANCE_CUSTOM.z + UV2.y * length(MODEL_MATRIX[2].xyz);
	float gross = veg_rauschen(fuss.xz * 0.16 + 3.0);
	float klein = veg_rauschen(fuss.xz * 0.75);
	float d = distance(CAMERA_POSITION_WORLD, fuss);
	// Dichte: Lücken in Flecken, am Wasser schauen die Steine heraus
	float voll = INSTANCE_CUSTOM.x * smoothstep(0.02, 0.42, gross * 0.55 + klein * 0.45) * mix(0.45, 1.0, smoothstep(0.0, 0.9, wasser));
	float q = d / 34.0;
	float zeig = voll / (1.0 + q * q) * (1.0 - smoothstep(weit * 0.72, weit, d));
	float da = smoothstep(0.0, 0.22, 1.0 - COLOR.r / max(zeig, 1e-4));
	// Rispengras vorn am Wasser, zur Mauer hin Nesseln, Ampfer und Kräuter in Horsten
	float hin = smoothstep(0.8, 2.6, wasser);
	int art = r3 < mix(0.42, 0.20, hin) ? 3 : 2;
	if (r3 > mix(0.94, 0.66, hin) && klein > 0.42) {
		art = r2 < 0.55 ? 5 : (r2 < 0.80 ? 4 : 6);
	}
	vec2 g = MASS[art] * mix(0.70, 1.18, r1) * mix(0.72, 1.15, gross);
	g.x *= clamp(sqrt(voll / max(zeig, 1e-3)), 1.0, 2.4);
	g.y *= da;
	vec3 wp = fuss;
	if (da > 0.0) {
		float w = fract(COLOR.b + INSTANCE_CUSTOM.y) * TAU;
		vec2 e = vec2((UV.x - 0.5) * g.x, (1.0 - UV.y) * g.y);
		vec3 quer = vec3(cos(w), 0.0, sin(w));
		vec3 neig = vec3(-quer.z, 0.0, quer.x) * (r2 - 0.5) * 0.55;
		wp += quer * e.x + (vec3(0.0, 1.0, 0.0) + neig) * e.y;
		wp.y -= 0.05;
		wp += veg_wind(fuss, wp, e.y * 5.0, clamp(e.y * 1.5, 0.0, 1.0) * 0.8, r1, TIME) * vec3(1.0, 0.4, 1.0);
		v_n = normalize(vec3(-quer.z, 0.0, quer.x) * 0.45 * (1.0 - smoothstep(20.0, 80.0, d)) + vec3(0.0, 1.0, 0.0));
	} else {
		v_n = vec3(0.0, 1.0, 0.0);
	}
	VERTEX = wp;
	v_n = (VIEW_MATRIX * vec4(v_n, 0.0)).xyz;
	v_art = float(art);
	v_fern = smoothstep(25.0, weit * 0.8, d);
	// dieselbe Grundfarbe wie der Bewuchs in loebtau_sohlpflaster.gdshader
	v_grund = mix(vec3(0.052, 0.072, 0.022), vec3(0.112, 0.138, 0.044), klein * 0.55 + gross * 0.45) * mix(vec3(0.92, 0.98, 1.0), vec3(1.10, 1.02, 0.92), r1);
}

void fragment() {
	vec4 c = texture(grass_col, vec3(UV, v_art));
	if (c.a < 0.5) {
		discard;
	}
	vec3 rel = c.rgb / MITTEL[int(v_art + 0.5)];
	rel = mix(vec3(dot(rel, vec3(0.2126, 0.7152, 0.0722))), rel, 0.45);
	vec3 a = rel * v_grund * mix(1.0, 0.78, step(4.5, v_art));
	a = mix(a, v_grund, v_fern * 0.7);
	ALBEDO = a * mix(1.0, 0.75, wetness);
	NORMAL = normalize(v_n);
	AO = mix(mix(0.32, 1.0, smoothstep(0.0, 0.7, 1.0 - UV.y)), 0.9, v_fern);
	AO_LIGHT_AFFECT = 0.65;
	ROUGHNESS = mix(0.72, 0.45, wetness);
	SPECULAR = 0.2 * (1.0 - UV.y);
}

void light() {
	veg_leaf_light(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION, 0.25, 0.7 * veg_trans(LIGHT_IS_DIRECTIONAL), DIFFUSE_LIGHT, SPECULAR_LIGHT);
}
