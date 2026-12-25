// Fernbaum, gemeinsamer Teil für Bild (tree_far.gdshader) und Schatten (tree_far_schatten.gdshader, SCHATTEN gesetzt)

#include "res://shaders/veg.gdshaderinc"

const float GRID = 8.0;
const float FRAME = 192.0;                // Bildpunkte je Ansicht

uniform sampler2DArray far_col : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray far_nrm : filter_linear_mipmap, repeat_disable;
uniform vec4 dims[24];                    // je Schicht: Mittelpunkt y, Radius, Nadelbaum, Rindenschicht + 10 * Laubschicht
uniform vec4 band = vec4(0.0, 0.0, 1e6, 1e6);
uniform vec2 shadow_band = vec2(0.0, 1e6);
uniform float korn_staerke = 1.0;
uniform float eigen = 0.85;               // Licht im Inneren der Krone, das die grobe Schattenkarte zu hell ließe
// Das Fernbild ist aus gemittelten Blättern aufgenommen, die Glanzseiten einzelner Blätter fehlen ihm. Am selben Baum in 110 m
// war es mit der Sonne im Rücken 18 % und gegen sie 11 % dunkler als das Netz
uniform float fern_hell = 1.14;

varying flat float v_layer;
varying flat vec2 v_grid;
varying flat vec3 v_vd;
varying flat vec3 v_tint;
varying flat vec2 v_fade;
varying flat mat3 v_mv;
varying flat vec3 v_ctr;
varying vec3 v_p;
varying float v_thin;
varying vec3 v_ln;
varying float v_sky;
varying vec3 v_durch;
varying flat float v_baum;               // Zufall je Baum, wie im Netz

vec2 oct_enc(vec3 d) {
	d /= abs(d.x) + abs(d.y) + abs(d.z);
	return vec2(d.x + d.z, d.z - d.x);
}

vec3 oct_dec(vec2 e) {
	vec2 t = vec2(e.x - e.y, e.x + e.y) * 0.5;
	return normalize(vec3(t.x, 1.0 - abs(t.x) - abs(t.y), t.y));
}

void basis(vec3 d, out vec3 r, out vec3 u) {
	r = normalize(cross(vec3(0.0, 1.0, 0.0001), d));
	u = cross(d, r);
}

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	v_layer = floor(INSTANCE_CUSTOM.x + 0.5);
	vec4 dm = dims[int(v_layer)];
	float dist = distance(cam_pos, root);
	v_fade = vec2(clamp((dist - band.x) / (band.y - band.x), 0.0, 1.0), clamp((dist - band.z) / (band.w - band.z), 0.0, 1.0));
	vec3 c = vec3(0.0, dm.x, 0.0);
#ifdef SCHATTEN
	bool off = dist < shadow_band.x || dist >= shadow_band.y;
	vec3 wd = INV_VIEW_MATRIX[2].xyz;            // Sonne: Viereck zur Lichtrichtung drehen
#else
	bool off = v_fade.x <= 0.0 || v_fade.y >= 1.0;
	vec3 wd = CAMERA_POSITION_WORLD - (MODEL_MATRIX * vec4(c, 1.0)).xyz;
#endif
	mat3 inv = inverse(mat3(MODEL_MATRIX));
	vec3 vd = normalize(inv * wd);
	vec3 r;
	vec3 u;
	basis(vd, r, u);
	v_p = r * (UV.x * 2.0 - 1.0) + u * (1.0 - UV.y * 2.0);
	v_vd = vd;
	v_grid = (oct_enc(normalize(vec3(vd.x, max(vd.y, 0.015), vd.z))) * 0.5 + 0.5) * (GRID - 1.0);
	v_tint = veg_tree_tint(root.xz);
	v_baum = veg_hash(floor(root.xz * 8.0));
	v_mv = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX);
	v_ctr = (VIEW_MATRIX * MODEL_MATRIX * vec4(c, 1.0)).xyz;
	VERTEX = off ? vec3(0.0) : c + v_p * dm.y;
}

void fragment() {
	float t = fract(TIME * 41.7) * jitter;
	float dit = veg_dither(FRAGCOORD.xy, t);
	vec2 j = vec2(0.5);
#ifndef SCHATTEN
	if (dit >= v_fade.x || dit < v_fade.y) {
		discard;
	}
	j = vec2(veg_dither(FRAGCOORD.yx + 7.0, t * 1.7), veg_dither(FRAGCOORD.xy + 31.0, t * 2.3));
#endif
	vec2 cell = clamp(floor(v_grid + j), vec2(0.0), vec2(GRID - 1.0));
	vec3 d = oct_dec(cell / (GRID - 1.0) * 2.0 - 1.0);
	vec3 r;
	vec3 u;
	basis(d, r, u);
	float k = 1.0 / max(dot(v_vd, d), 0.2);
	vec3 q = v_p - v_vd * dot(v_p, d) * k;
	vec2 uv = clamp(vec2(dot(q, r), -dot(q, u)) * 0.5 + 0.5, vec2(0.004), vec2(0.996));
	// Mip-Stufe aus der stetigen Kartenlage: die Ansicht wechselt von Bildpunkt zu Bildpunkt, Ableitungen von uv springen
	float lod = max(log2(max(length(dFdx(v_p)), length(dFdy(v_p))) * 0.5 * FRAME) - 0.35, 0.0);
	float z = textureLod(far_nrm, vec3((cell + uv) / GRID, v_layer), lod).a * 2.0 - 1.0;
	// Tiefe des Modells berücksichtigen: sonst entstehen zwischen zwei Ansichten Doppelbilder
	q = v_p + v_vd * (z - dot(v_p, d)) * k;
	uv = vec2(dot(q, r), -dot(q, u)) * 0.5 + 0.5;
	if (any(lessThan(uv, vec2(0.003))) || any(greaterThan(uv, vec2(0.997)))) {
		discard;
	}
	vec3 at = vec3((cell + uv) / GRID, v_layer);
	vec4 c = textureLod(far_col, at, lod);
	if (c.a < 0.5) {
		discard;
	}
#ifdef SCHATTEN
	// Tiefe der aufgenommenen Oberfläche statt der des Vierecks: Es steht in der Kronenmitte, die ganze Sonnenseite bliebe
	// sonst ohne Schatten der Äste untereinander und die Krone erschiene um ein Drittel zu hell
	vec4 lp = PROJECTION_MATRIX * vec4(v_ctr + v_mv * q * dims[int(v_layer)].y, 1.0);
	DEPTH = clamp(lp.z / lp.w, 0.0, 1.0);
#else
	vec4 nr = textureLod(far_nrm, at, lod);
	vec2 e = nr.xy * 2.0 - 1.0;
	vec3 n = vec3(e.x, 1.0 - abs(e.x) - abs(e.y), e.y);
	if (n.y < 0.0) {
		n.xz = (1.0 - abs(n.zx)) * sign(n.xz);
	}
	n = normalize(v_mv * n);
	v_ln = n;
	v_sky = nr.b;
	// Rinde lässt kein Licht durch. In der Aufnahme ist sie nur an der Farbe zu erkennen: Laub ist grüner als rot
	float laub = smoothstep(0.98, 1.14, c.g / max(c.r, 0.002));
	v_thin = (dims[int(v_layer)].z > 0.5 ? 0.35 : 1.0) * laub;
	// Blattkorn wie im Netz, in Blättern von 8 cm auf dem Viereck: läuft mit der Entfernung aus, der Wechsel vom Netz bleibt unauffällig
	vec2 zelle = UV * 2.0 * dims[int(v_layer)].y / 0.08 + v_baum * 61.0;
	float korn = mix(1.0, veg_korn(zelle, max(length(dFdx(zelle)), length(dFdy(zelle)))), laub * korn_staerke);
	int schicht = int(dims[int(v_layer)].w + 0.5);
	ALBEDO = c.rgb * mix(vec3(RINDE[schicht % 10]), v_tint * LAUBART[schicht / 10] * fern_hell, laub) * korn * mix(1.0, 0.8, wetness);
	vec3 amb;
	float sicht;
	veg_sky(n, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, nr.b, v_thin, amb, sicht);
	AO = sicht;
	AO_LIGHT_AFFECT = 0.3;
	NORMAL = amb;
	ROUGHNESS = 0.7;
	SPECULAR = mix(veg_glanz(amb, VIEW), 0.12, wetness) * nr.b;
	// Schatten an der wahren Oberfläche abfragen: die Rückseite der Krone liegt dann hinter dem schattenwerfenden Viereck
	LIGHT_VERTEX = v_ctr + v_mv * q * dims[int(v_layer)].y;
	// Lücken wie im Netz und an derselben Stelle, damit beim Wechsel kein Fleck springt. In der Ferne nur ihr Mittel
	vec3 sv = (VIEW_MATRIX * vec4(sonne, 0.0)).xyz;
	vec3 halb = vec3(0.74, 0.94, 0.74);       // Krone im Aufnahmekreis, Mitte etwas über dessen Mitte
	vec3 sm = sv * v_mv / (dot(v_mv[1], v_mv[1]) * dims[int(v_layer)].y);
	vec3 hoch = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	vec3 fuss = v_mv * (q * dims[int(v_layer)].y + vec3(0.0, dims[int(v_layer)].x, 0.0));
	float fleck = laub * veg_luecke(veg_quer(fuss, sv, hoch, v_baum), 0.5, nr.b, sv, VIEW, smoothstep(90.0, 200.0, -v_ctr.z));
	if (veg_dither(FRAGCOORD.xy + vec2(23.0, 5.0), t) < fleck) {
		LIGHT_VERTEX += sv * veg_ausgang((q - vec3(0.0, 0.12, 0.0)) / halb, sm / halb);
	}
	v_durch = veg_durch(fleck, c.g) * v_thin;
#endif
}

#ifndef SCHATTEN
void light() {
	// Zweige beschatten sich gegenseitig feiner, als die Schattenkarte es hier zeigt: Ersatz aus der Himmelssicht
	float self = mix(eigen, 1.0, smoothstep(0.15, 0.95, v_sky));
	veg_leaf_light_farbe(v_ln, LIGHT, VIEW, LIGHT_COLOR, ATTENUATION * self, 0.2, v_durch * veg_trans(LIGHT_IS_DIRECTIONAL), DIFFUSE_LIGHT, SPECULAR_LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		veg_scatter(LIGHT_COLOR, v_sky, v_thin, DIFFUSE_LIGHT);
	}
}
#endif
