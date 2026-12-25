shader_type spatial;
// Einzelne Pflanzenkarten (Blumen und Kräuter in Beeten) aus dem Grasatlas oder dem Kartenpaar der Beetpflanze (veg_beet.py);
// INSTANCE_CUSTOM.x = Schicht, dazu UV2.x je Karte im Netz, y = Zufall, z = Blütenfarbe (0 = wie im Atlas, sonst BLUETE), w = Sichtweite in Metern (0 = unbegrenzt).
render_mode cull_disabled;

#include "res://shaders/veg.gdshaderinc"

global uniform float night;

uniform sampler2DArray grass_col : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// 1 = Karten von veg_beet.py: Rot und Grün tragen das Laub, Blau über LAUB_BLAU * Grün die Helligkeit der Blüten. So mischen auch die
// kleinen Mip-Stufen richtig und ein fernes Beet behält seine Farbe
uniform float getrennt = 0.0;
const float LAUB_BLAU = 0.26;
varying flat float v_kind;
varying flat float v_farbe;
varying flat vec3 v_tint;
varying vec3 v_n;
varying float v_hoch;               // 0 am Boden, 1 an der Spitze (Einheitshöhe des Netzes)

// Violett, Rot, Gelb, Weiß, Orange (linear). Rot bleibt dunkel: Heller zieht es die Tonwertkurve ins Lachsfarbene
const vec3 BLUETE[5] = {vec3(0.23, 0.07, 0.36), vec3(0.34, 0.012, 0.016), vec3(0.60, 0.40, 0.02), vec3(0.58, 0.57, 0.52), vec3(0.62, 0.16, 0.015)};

void vertex() {
	v_kind = INSTANCE_CUSTOM.x + UV2.x;
	v_hoch = clamp(VERTEX.y, 0.0, 1.0);
	v_farbe = INSTANCE_CUSTOM.z;
	vec3 root = MODEL_MATRIX[3].xyz;
	if (INSTANCE_CUSTOM.w > 0.0) {
		VERTEX *= 1.0 - smoothstep(INSTANCE_CUSTOM.w - 20.0, INSTANCE_CUSTOM.w, distance(CAMERA_POSITION_WORLD, root));
	}
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wp += veg_wind(root, wp, (wp.y - root.y) * 4.0, v_hoch * 0.5, INSTANCE_CUSTOM.y, TIME);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(wp, 1.0)).xyz;
	v_tint = mix(vec3(0.85, 0.92, 1.0), vec3(1.2, 1.08, 0.9), INSTANCE_CUSTOM.y);
	v_n = (VIEW_MATRIX * vec4(normalize(mat3(MODEL_MATRIX) * NORMAL * 0.6 + vec3(0.0, 1.0, 0.0)), 0.0)).xyz;
}

void fragment() {
	vec4 c = texture(grass_col, vec3(UV, v_kind));
	if (c.a < 0.5) {
		discard;
	}
	// Blüten nachts geschlossen, siehe grass.gdshader
	float bloom = smoothstep(0.05, 0.16, max(c.r - c.g * 0.92, c.b - c.g * 0.6));
	if (getrennt > 0.5) {
		bloom = clamp(c.b - LAUB_BLAU * c.g, 0.0, 1.0);
		c.rgb = vec3(c.rg, LAUB_BLAU * c.g) + BLUETE[int(max(v_farbe - 0.5, 0.0))] * bloom * 1.1;
	} else if (v_farbe > 0.5) {
		// Beete sind sortenrein: Zeichnung der Blüte bleibt, die Farbe kommt aus der Pflanzung
		c.rgb = mix(c.rgb, BLUETE[int(v_farbe - 0.5)] * clamp(max(c.r, max(c.g, c.b)) / 0.55, 0.45, 1.1), bloom);
	}
	c.rgb = mix(c.rgb, vec3(0.045, 0.060, 0.022), bloom * night * 0.85);
	ALBEDO = c.rgb * v_tint * mix(KRAUTFARBE, vec3(1.0), bloom) * mix(1.0, 0.75, wetness);
	NORMAL = normalize(v_n);
	AO = mix(0.35, 1.0, v_hoch);
	AO_LIGHT_AFFECT = 0.6;
	ROUGHNESS = 0.7;
	SPECULAR = 0.2;
}

void light() {
	veg_leaf_light(NORMAL, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION, 0.25, 0.8 * veg_trans(LIGHT_IS_DIRECTIONAL), DIFFUSE_LIGHT, SPECULAR_LIGHT);
}
