shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_disabled;
// Dampf und Rauch beschädigter Wagen (scripts/damage_fx.gd). Jedes Teilchen ist eine weiche Kugel mit eigener Normale und
// wird von Sonne, Laternen und Scheinwerfern beleuchtet: nachts ist er dunkel, im Lichtkegel leuchtet er auf.
// COLOR = Rauchfarbe und Dichte, INSTANCE_CUSTOM.x = Drehung, .y = Alter 0..1
#include "res://shaders/damage_flame.gdshaderinc"

global uniform float night;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float glow = 0.0;                  // Brand darunter: glühender Ruß im jungen Rauch, Widerschein von unten
uniform float cool = 0.16;                 // Alter, bei dem die Glut verloschen ist
uniform float thick = 0.0;                 // 0 Dampf, reißt früh auf; 1 dichter Qualm
uniform vec4 fire = vec4(0.0, 0.0, 0.0, 1.0);          // Mitte der Flammen in der Welt und ihre Reichweite (m)
uniform float heat = 0.0;                  // so hell scheint dieses Feuer in den Qualm. Hängt am Ort, nicht am einzelnen Teilchen
uniform float still = 0.0;                 // 1: Säule steht am Ort. Dann bekommen alle Teilchen dieselbe Zeichnung und verschmelzen
uniform float rise = 2.0;                  // m/s, so schnell steigt die Säule und mit ihr die Zeichnung

varying vec2 q;
varying vec2 vq;                           // Lage im Teilchen, aufrecht im Bild
varying float age;
varying float rnd;
varying flat vec2 turn;                    // Kosinus und Sinus der Drehung
varying vec3 wp;                           // Lage zur Mitte der Flammen, Achsen der Welt

void vertex() {
	mat4 mw = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	float a = INSTANCE_CUSTOM.x;
	mw = mw * mat4(vec4(cos(a), -sin(a), 0.0, 0.0), vec4(sin(a), cos(a), 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
	mw = mw * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0), vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * mw;
	wp = (mw * vec4(VERTEX, 1.0)).xyz - fire.xyz;
	q = UV * 2.0 - 1.0;
	vq = vec2(cos(a) * q.x - sin(a) * q.y, -sin(a) * q.x - cos(a) * q.y);
	turn = vec2(cos(a), sin(a));
	age = INSTANCE_CUSTOM.y;
	rnd = fract(INSTANCE_CUSTOM.x * 0.71 + float(INSTANCE_ID) * 0.137);
}

// x große Ballen, y mit feiner Zeichnung
vec2 puff(vec2 p) {
	vec2 o = vec2(rnd, rnd * 1.7) + age * vec2(0.05, 0.11);
	vec2 w = vec2(textureLod(noise_tex, p * 0.12 + o.yx, 2.0).r, textureLod(noise_tex, p * 0.12 + o + 0.41, 2.0).r) - 0.5;
	float a = textureLod(noise_tex, p * 0.17 + o + w * 0.10, 2.5).r;
	return vec2(a, a * 0.66 + texture(noise_tex, p * 0.46 + rnd * 3.0 - age * 0.12 + w * 0.20).r * 0.34);
}

// Zeichnung der ganzen Säule: große Ballen und feinere Fetzen, die mit dem Qualm aufsteigen. p in m
float column(vec2 p) {
	p.y -= TIME * rise;
	float w = textureLod(noise_tex, p * 0.045 + 0.37, 2.0).r - 0.5;
	float a = textureLod(noise_tex, p * vec2(0.17, 0.13) + w * 0.16, 1.5).r;
	return a * 0.62 + texture(noise_tex, p * vec2(0.52, 0.42) - w * 0.22 + 0.19).r * 0.38;
}

void fragment() {
	float r = length(q);
	vec2 pf = puff(q);
	float n = pf.y;
	float one = still * mix(0.7, 1.0, thick);
	vec2 cp = vec2(dot(wp, INV_VIEW_MATRIX[0].xyz), wp.y);
	float cn = one > 0.01 ? column(cp) : n;
	n = mix(n, cn, 0.75 * one);
	float body = smoothstep(1.0, mix(0.0, 0.25, thick), r + (0.5 - n) * mix(1.15, 0.95, one));
	float cut = 0.12 + 0.55 * age - 0.34 * thick;
	float dens = body * smoothstep(1.0, 0.72, r) * COLOR.a * smoothstep(cut, cut + 0.43 - 0.10 * age, n + 0.35 * (1.0 - age));
	// weich auslaufen, wo das Teilchen in Karosserie oder Straße steckt
	float d = texture(depth_tex, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	float gap = VERTEX.z - v.z / v.w;
	dens *= smoothstep(0.0, mix(0.08, 0.35, smoothstep(0.0, 0.3, age)), gap);      // frischer Dampf klebt am Blech, sonst klaffte über der Haube eine Lücke
	dens *= smoothstep(0.25, 1.2, -VERTEX.z);
	// Ballen mit eigener Wölbung: die Steigung des Rauschens kippt die Normale, dadurch bekommt dichter Qualm Zeichnung
	vec2 sl = vec2(puff(q + vec2(0.16, 0.0)).y - n, puff(q + vec2(0.0, 0.16)).y - n) * -5.0;
	vec2 nv = vq + vec2(turn.x * sl.x - turn.y * sl.y, -turn.y * sl.x - turn.x * sl.y) * (0.35 + 0.65 * thick);
	if (one > 0.01) {
		// Wölbung der ganzen Säule statt der einzelnen Kugel, sonst zeichnet das Licht jedes Teilchen als Ball nach
		vec2 cs = vec2(column(cp + vec2(0.22, 0.0)), column(cp + vec2(0.0, 0.22))) - cn;
		vec2 cv = vec2(clamp(cp.x / (0.8 + 0.30 * max(cp.y, 0.0)), -1.0, 1.0) * 0.8, 0.10) - cs * 5.5;
		nv = mix(nv, cv, 0.85 * one);
	}
	NORMAL = normalize(vec3(nv, 0.75));
	ALBEDO = COLOR.rgb * (0.75 + 0.5 * n);
	BACKLIGHT = COLOR.rgb * 0.35;
	ROUGHNESS = 1.0;
	if (glow > 0.001) {
		// Glut nur in den großen Ballen, die feine Zeichnung ergäbe Leopardenflecken
		float hot = glow * smoothstep(cool, 0.0, age) * 1.7 - pf.x * 0.9 - r * 0.25;
		float under = glow * smoothstep(0.34, 0.0, age) * smoothstep(0.45, -0.75, vq.y);
		vec3 e = damage_flame(clamp(hot, 0.0, 1.0)) * smoothstep(0.0, 0.45, hot) * 1.8;
		EMISSION = (e + vec3(0.17, 0.045, 0.008) * under) * mix(1.0, 0.30, night);
	}
	if (heat > 0.001) {
		// Widerschein der Flammen: in ihrer Nähe rotbraun, ein bis zwei Meter darüber nur noch Rauch. Die dem Feuer zugewandten Seiten
		// der Ballen und die dünnen Stellen dazwischen leuchten stärker
		vec3 fd = wp * vec3(1.0, 0.72, 1.0) / fire.w;
		float lit = heat * exp(-1.6 * dot(fd, fd)) * (0.45 + 0.75 * smoothstep(0.35, -0.65, NORMAL.y)) * (0.55 + 0.9 * smoothstep(0.62, 0.36, n));
		EMISSION += mix(vec3(0.30, 0.060, 0.008), vec3(0.62, 0.205, 0.036), clamp(lit, 0.0, 1.0)) * lit * mix(1.0, 0.30, night);
	}
	ALPHA = clamp(dens, 0.0, 1.0);
}
